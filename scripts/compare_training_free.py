"""Frozen comparison. Never fit or select a threshold in this runner."""
import csv
import json
from datetime import date
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

import phase3
from phase3_data import simulate, TRAIN_SEED, CALIBRATION_SEED, EVAL_SEED, REPLICATION_SEED
from probe_mutability_dev import ROOT, ESTIMATES
from mabmf.training_free import assess

SEED = 608417
OUT = ROOT / "results/training-free"
LR = json.loads(Path(__file__).with_name("frozen_phase3.json").read_text("utf8"))
ERRORS = {"rule": .10, "rule05": .05, "rule20": .20}
METHODS = ["rule", "full", "time_H", "latest", "rule05", "rule20"]


def score(method, x, years):
    if method in LR:
        return phase3.predict(LR[method], x)
    if method == "latest":
        return np.ones(len(x))
    # Invert the same lossless feature transforms used by the logistic models.
    annual = np.maximum(0., np.exp(x[:,1]) - .001)
    annual[annual < 1e-12] = 0
    gap = np.exp(x[:,2])
    n = np.rint(x[:,3] * (years + 4))
    extra = ((x[:,7] > 0) | (x[:,8] > 0) | (x[:,9] > 0)) & (x[:,10] == 0) & (x[:,11] == 0)
    return assess(annual, n, np.maximum(0, years-gap), gap, x[:,4] > 0, extra,
                  x[:,6] > 0, error=ERRORS[method])["score"]


def benchmark_inputs():
    folder = ROOT / "data/processed/wikidata-synthetic-v2"
    dev = json.loads((folder / "dev/stream.json").read_text("utf8"))
    previous = {r["subject"] for r in dev["episodes"]}
    events = json.loads((folder / "test/stream.json").read_text("utf8"))["episodes"]
    timelines = json.loads((folder / "test/timelines.json").read_text("utf8"))
    for e in events:
        day = e["published"]
        e["day"] = date.fromisoformat(day).toordinal()
        e["truth"] = next((r["value"] for r in timelines[e["slot"]]["periods"]
                           if e["relation"] == "P19" or
                           (r["start"] <= day and (not r["end"] or day < r["end"]))), None)
        assert (e["truth"] == e["value"]) == e["true_at_publication"]
    return events, previous


def benchmark(events, method=None, *, vote=False):
    """Fixed mode advances only on verified reports. Online ignores labels."""
    histories, trace, conflicts = {}, [], []
    recent = {}
    for e in events:
        key, now, value = e["slot"], e["day"], e["value"]
        if key not in histories:
            histories[key] = dict(value=value, start=now, last=now, confirmed=now,
                                  ended={}, n=0)
        h = histories[key]
        p = None
        if value != h["value"]:
            old = value in h["ended"]
            years = (now - h["start"])/365.25
            annual = e["annual"] if "annual" in e else ESTIMATES[e["relation"]]
            x = np.array([np.log(max(1, now-h["last"])/365.25),
                          np.log(.001+annual),
                          np.log(max(1, now-h["confirmed"])/365.25),
                          h["n"]/(years+4), old,
                          1/(1+(now-h["ended"][value])/365.25) if old else 0,
                          0, 0, 0, 0, 0, 0])
            if vote:
                x = np.append(x, float(value in recent[key]))
            if method is None:
                conflicts.append((e, x, years))
                replace = e["true_at_publication"]
            else:
                p = float((method(x[None,:], years) if callable(method)
                           else score(method, x[None,:], years))[0])
                replace = p >= .5
            if replace:
                h["ended"][h["value"]] = now
                h.update(value=value, last=now, confirmed=now, n=h["n"]+1)
        elif method is not None or e["true_at_publication"]:
            h["confirmed"] = now
        if vote:
            recent[key] = (recent.get(key, []) + [value])[-2:]
        trace.append(dict(id=e["id"], method=method, subject=e["subject"], score=p,
                          stored=h["value"], correct=None if e["truth"] is None
                          else h["value"] == e["truth"]))
    return conflicts, trace


def summarize(rows, scenario, group, entities, y, scores, state_entities, states):
    ok = {}
    for name, p in scores.items():
        accept = p >= .5
        ok[name] = (accept == y).astype(int)
        right, count = states[name].sum(axis=0)
        row = dict(scenario=scenario, group=group, method=name,
                   subjects=len(np.unique(entities)), true=int(y.sum()), false=int((~y).sum()),
                   tp=int(accept[y].sum()), fp=int(accept[~y].sum()), accuracy=ok[name].mean(),
                   recall=accept[y].mean() if y.any() else None,
                   fpr=accept[~y].mean() if (~y).any() else None,
                   balanced=(accept[y].mean()+1-accept[~y].mean())/2 if y.any() and (~y).any() else None,
                   brier=np.mean((p-y)**2) if name != "latest" else None,
                   state_right=right, observed=count, online=right/count)
        rows["scores"].append(row)
    for metric, data, ids, den in [
        ("fixed", ok, entities, np.ones(len(y))),
        ("online", {k: s[:,0] for k,s in states.items()}, state_entities, states["rule"][:,1])]:
        refs = ["full","time_H","latest"]
        if len(np.unique(ids)) < 10:
            continue
        diffs = [data["rule"] - data[r] for r in refs]
        for ref, (delta, low, high) in zip(refs, phase3.paired(ids, diffs, den)):
            rows["paired"].append(dict(scenario=scenario, group=group, metric=metric,
                                       against=ref, delta_pp=delta, low=low, high=high))


def synthetic(rows, scenario):
    panel = simulate(SEED, scenario=scenario)
    i, x, y, t = phase3.replay(panel)
    scores = {m: score(m, x, t) for m in METHODS}
    online = {m: phase3.replay(panel, lambda features, year: score(m, features, year))[:,:2]
              for m in METHODS}
    for group, slots in phase3.slices(panel, scenario):
        conflict = slots[i]
        summarize(rows, scenario, group, panel.entity[i[conflict]], y[conflict],
                  {m:p[conflict] for m,p in scores.items()}, panel.entity[slots],
                  {m:s[slots] for m,s in online.items()})
    if scenario == "base":
        np.savez_compressed(OUT/"base.npz", entity=panel.entity[i], group=panel.group[i],
                            features=x, year=t, target=y, **scores)
    print(scenario, len(y), flush=True)


def reserved(rows):
    events, previous = benchmark_inputs()
    conflicts, _ = benchmark(events)
    items, x, years = zip(*conflicts)
    scores = {m:score(m, np.array(x), np.array(years)) for m in METHODS}
    ids = np.array([e["subject"] for e in items])
    y = np.array([e["true_at_publication"] for e in items])
    for j,e in enumerate(items):
        rows["test_conflicts"].append(dict(id=e["id"], subject=e["subject"], relation=e["relation"],
            case=e["case"], target=y[j], seen_dev=ids[j] in previous, **{m:p[j] for m,p in scores.items()}))
    online = {}
    for m in METHODS:
        _, trace = benchmark(events, m)
        rows["test_online"].extend(trace)
        online[m] = np.array([[int(r["correct"]),1] for r in trace if r["correct"] is not None])
    subjects = np.array([e["subject"] for e in events if e["truth"] is not None])
    overlap = previous.intersection(subjects)
    print("reserved", len(events), len(items), "conflicts, shared subjects", sorted(overlap))
    groups = {"all": set(subjects) | set(ids)}
    if overlap:
        groups["disjoint"] = groups["all"] - previous
    for group, members in groups.items():
        mask, slots = np.isin(ids, list(members)), np.isin(subjects, list(members))
        summarize(rows, "reserved", group, ids[mask], y[mask], {m:p[mask] for m,p in scores.items()},
                  subjects[slots], {m:s[slots] for m,s in online.items()})


def main():
    assert SEED not in (TRAIN_SEED, CALIBRATION_SEED, EVAL_SEED, REPLICATION_SEED)
    OUT.mkdir(exist_ok=True, parents=True)
    rows = {k:[] for k in ("scores","paired","test_conflicts","test_online")}
    for scenario in ("base","correlated","copies","returns","noisy_prior","shared_error","one_report"):
        synthetic(rows, scenario)
    reserved(rows)
    for key, records in rows.items():
        with (OUT / (key + ".csv")).open("w", newline="", encoding="utf8") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
