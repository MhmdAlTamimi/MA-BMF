"""Fit on simulated histories, freeze, then evaluate on independent panels."""
import csv
import json
import os
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from phase3_data import (TRAIN_SEED, EVAL_SEED, CALIBRATION_SEED, REPLICATION_SEED,
                         SCENARIOS, YEARS, simulate, wikidata)

OUT = Path(__file__).resolve().parents[1] / "results/phase3"
FEATURES = ["log_elapsed", "log_mutability", "log_confirmation_gap", "turnover",
            "previous_value", "previous_recency", "repeat", "independent_repeat",
            "earlier_incumbent", "other_claim", "copied", "unknown_origin"]
MODELS = {"time": [0], "time_M": [0, 1], "time_H": [0, *range(2, 12)],
          "full": list(range(12)), "no_value": [0,1,2,3,*range(6,12)],
          "no_reports": list(range(6)), "no_turnover": [0,1,2,*range(4,12)],
          "no_past": [0, 1, *range(6,12)]}
CORE = ["time", "time_M", "time_H", "full"]
COMPARISONS = [("time_M", "time"), ("time_H", "time"), ("full", "time_H"),
               ("full", "time_M"), ("full", "no_value"), ("full", "no_reports"),
               ("full", "no_turnover"), ("full", "no_past")]


def save(name, rows):
    with (OUT / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def replay(p, model=None, *, vote=False):
    """Fixed mode audits each sampled year after prediction. Online receives
    only observed values, never an audit. Earlier reports are context only.
    """
    n = len(p.rate)
    current = np.ones(n, dtype=int)
    if vote:
        older = np.zeros(n, dtype=int)
        latest = current.copy()
    last, confirmed, count = np.zeros((3, n), dtype=int)
    ended = np.zeros((n, 3*YEARS + 4), dtype=np.int8)
    records = []
    state = np.zeros((n, 6), dtype=int)
    since = np.zeros(n, dtype=int)
    for t in range(1, len(p.truth)):
        observed = np.flatnonzero(p.observed[t])
        i = observed[current[observed] != p.claim[t, observed]]
        v = p.claim[t, i]
        prior = p.earlier[t, i]
        src = p.provenance[t, i]
        end = ended[i, v]
        prev = end > 0
        x = np.column_stack([
            np.log(t - last[i]), np.log(.001 + p.rate[i]), np.log(t - confirmed[i]),
            count[i] / (t + 4), prev, prev / (1 + t - end),
            prior == v, (prior == v) & (src == 1), prior == current[i],
            (src > 0) & (prior != current[i]) & (prior != v), src == 2, src == 3])
        if vote:
            # Does the final report have another vote among the last three
            # observed reports? Include same-window context and copies.
            previous = np.where(src > 0, prior, older[i])
            x = np.column_stack([x, (v == latest[i]) | (v == previous)])
            older[observed] = np.where(p.provenance[t, observed] > 0,
                                       p.earlier[t, observed], latest[observed])
            latest[observed] = p.claim[t, observed]
        if model is None:
            y = v == p.truth[t, i]
            records.append((i, x, y, t * np.ones_like(i)))
            replace = observed[current[observed] != p.truth[t, observed]]
            new = p.truth[t, replace]
        else:
            if callable(model):
                accept = model(x, t) >= .5
            else:
                accept = np.ones(len(i), bool) if model == "latest" else predict(model, x) >= .5
            replace, new = i[accept], v[accept]
            confirmed[observed[current[observed] == p.claim[t, observed]]] = t
        ended[replace, current[replace]] = t
        current[replace] = new
        last[replace] = t
        count[replace] += 1
        confirmed[observed if model is None else replace] = t
        if model is not None:
            ok = current[observed] == p.truth[t, observed]
            state[observed, 0] += ok
            state[observed, 1] += 1
            recovered = observed[ok & (since[observed] > 0)]
            state[recovered, 2] += t - since[recovered]
            state[recovered, 3] += 1
            since[recovered] = 0
            since[observed[~ok & (since[observed] == 0)]] = t
            state[observed, 4] = ~ok
            state[observed, 5] += (current[observed] != p.truth[t, observed]) & (p.claim[t, observed] == p.truth[t, observed])
    if model is not None:
        return state
    return tuple(np.concatenate(col) for col in zip(*records))


def fit(x, y):
    models = {}
    for name, cols in MODELS.items():
        mu, sd = x[:, cols].mean(axis=0), x[:, cols].std(axis=0)
        sd[sd == 0] = 1
        clf = LogisticRegression(C=1, max_iter=500, tol=1e-8)
        clf.fit((x[:, cols] - mu) / sd, y)
        assert clf.n_iter_[0] < 500
        w = np.zeros(x.shape[1])
        w[cols] = clf.coef_[0] / sd
        models[name] = dict(intercept=float(clf.intercept_[0] - mu @ w[cols]),
                            weights=dict(zip(FEATURES, w.tolist())))
    return models


def predict(model, x):
    return expit(model["intercept"] + x @ np.array([model["weights"][k] for k in FEATURES]))


def slices(panel, scenario):
    yield "all", np.ones(len(panel.rate), dtype=bool)
    if scenario == "wikidata":
        for r in np.unique(panel.group):
            yield str(r), panel.group == r
        return
    rate, density = panel.group.T
    rare = (rate > 0) & (rate <= .02)
    yield "rare", rare
    yield "common", rate > .02
    for d in (.25, .85):
        yield f"rare_{d}", rare & (density == d)
    for m in np.unique(rate):
        yield f"m{m}", rate == m
        if scenario in ("base", "replication") and 0 < m <= .02:
            for d in (.25, .85):
                yield f"m{m}_{d}", (rate == m) & (density == d)


def ratio(a, b):
    return float(a / b) if b else None


def paired(entity, numerators, denominator, seed=891):
    """Paired entity bootstrap using counts of identical contribution vectors."""
    _, indices = np.unique(entity, return_inverse=True)
    sums = np.column_stack([np.bincount(indices, weights=a) for a in [denominator, *numerators]])
    blocks, freq = np.unique(sums, axis=0, return_counts=True)
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(20):
        draws = rng.multinomial(len(sums), freq / len(sums), size=100) @ blocks
        valid = draws[:, 0] > 0
        out.append(100 * draws[valid, 1:] / draws[valid, :1])
    lo, hi = np.quantile(np.concatenate(out), [.025, .975], axis=0)
    return zip(100 * sums[:, 1:].sum(axis=0) / sums[:, 0].sum(), lo, hi)


def recall_cutoffs(panel, models):
    """Lock thresholds on separate rare positives, keeping all ties."""
    i, x, y, _ = replay(panel)
    rare = (panel.rate[i] > 0) & (panel.rate[i] <= .02) & y
    return {m: float(np.quantile(predict(models[m], x[rare]), .4, method="lower"))
            for m in CORE}


def evaluate(panel, scenario, models, tables, cutoffs):
    i, x, y, years = replay(panel)
    probs = {name: predict(model, x) for name, model in models.items()}
    online = {name: replay(panel, models.get(name, "latest")) for name in [*CORE, "latest"]}
    if scenario in ("base", "wikidata"):
        np.savez_compressed(OUT / (scenario + ".npz"), entity=panel.entity[i],
                            group=panel.group[i], year=years, features=x, correct=y, **probs)
    for group, slots in slices(panel, scenario):
        mask = slots[i]
        entity = panel.entity[i[mask]]
        target = y[mask]
        repeat = x[mask, 4].astype(bool)
        pos, neg = int(target.sum()), int((~target).sum())
        prefix = dict(scenario=scenario, group=group)
        entities = len(np.unique(entity[target]))
        false_entities = len(np.unique(entity[~target]))
        if scenario in ("base", "replication") and group.startswith("m") and "_" in group:
            assert min(entities, false_entities) >= 1000, (group, entities, false_entities)
        correct = {}
        for name, prob in probs.items():
            p = prob[mask]
            accept = p >= .5
            correct[name] = (accept == target).astype(int)
            tp, fp = int((accept & target).sum()), int((accept & ~target).sum())
            ret = target & repeat
            stale = ~target & repeat
            tables["fixed"].append(dict(**prefix, model=name, slots=int(slots.sum()),
                positive_entities=entities, negative_entities=false_entities, positives=pos, negatives=neg,
                accuracy=correct[name].mean(), tp=tp, fp=fp, recall=ratio(tp,pos), fpr=ratio(fp,neg),
                balanced=(tp/pos + 1-fp/neg)/2 if pos and neg else None, brier=np.mean((p-target)**2),
                returns=ret.sum(), returns_accepted=(ret & accept).sum(),
                stale=stale.sum(), stale_accepted=(stale & accept).sum()))
            if group in ("all", "rare") and name in CORE:
                alt = p >= cutoffs[name]
                tables["operating"].append(dict(**prefix, model=name, threshold=cutoffs[name],
                    recall=ratio((alt & target).sum(),pos), fpr=ratio((alt & ~target).sum(),neg),
                    accuracy=(alt == target).mean()))
                bins = np.minimum(9, (p*10).astype(int))
                for k in np.unique(bins):
                    use = bins == k
                    tables["calibration"].append(dict(**prefix, model=name, lower=k/10,
                        n=use.sum(), predicted=p[use].mean(), actual=target[use].mean()))
        for name, s in online.items():
            right, n, delay, recovered, unresolved, missed = s[slots].sum(axis=0)
            tables["online"].append(dict(**prefix, model=name, observations=n, accuracy=right/n,
                recovered=recovered, mean_delay=ratio(delay,recovered), unresolved=unresolved,
                missed_true=missed))
        if group in ("rare","all") or scenario in ("base","wikidata"):
            for label, subset in [("accuracy", np.ones(len(target), bool)), ("recall", target),
                                  ("specificity", ~target)]:
                if len(np.unique(entity[subset])) < 30:
                    continue
                diffs = [(correct[a] - correct[b])[subset] for a,b in COMPARISONS]
                estimates = paired(entity[subset], diffs, np.ones(subset.sum()))
                for (a,b), (diff, lo, hi) in zip(COMPARISONS, estimates):
                    tables["intervals"].append(dict(**prefix, metric=label, model=a, reference=b,
                                                   delta_pp=diff, low=lo, high=hi))
            comparisons = [("full","latest"), ("full","time_H"), ("full","time_M")]
            diffs = [(online[a][slots,0] - online[b][slots,0]) for a,b in comparisons]
            if len(np.unique(panel.entity[slots])) >= 30:
                estimates = paired(panel.entity[slots], diffs, online["full"][slots,1])
                for (a,b), (diff,lo,hi) in zip(comparisons, estimates):
                    tables["intervals"].append(dict(**prefix, metric="online", model=a,
                                               reference=b, delta_pp=diff, low=lo, high=hi))
    print(scenario, len(y), "conflicts", flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    train = simulate(TRAIN_SEED, train=True)
    _, x, y, _ = replay(train)
    print("train", len(y), int(y.sum()), flush=True)
    models = fit(x, y)
    (OUT / "models.json").write_text(json.dumps(models, indent=2), "utf8")
    calibration = simulate(CALIBRATION_SEED, train=True)
    cutoffs = recall_cutoffs(calibration, models)
    assert not np.intersect1d(train.entity, calibration.entity).size
    tables = {t: [] for t in ("fixed", "online", "calibration", "intervals", "operating")}
    for scenario in (*SCENARIOS, "wikidata"):
        seed = REPLICATION_SEED if scenario == "replication" else EVAL_SEED
        panel = wikidata() if scenario == "wikidata" else simulate(seed, scenario=scenario)
        assert not np.intersect1d(train.entity, panel.entity).size
        assert not np.intersect1d(calibration.entity, panel.entity).size
        evaluate(panel, scenario, models, tables, cutoffs)
        for name, rows in tables.items():
            save(name, rows)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
