"""Compare simple policies and the frozen formula on shared fixed and live streams."""
from functools import partial

import numpy as np
from threadpoolctl import threadpool_limits

import compare_training_free as frozen
from history_dev import SHARED, TH
import phase3
from phase3_data import simulate

OUT = frozen.ROOT / "results/baselines"
METHODS = ("latest", "retain", "wait", "initial", "novel", "vote", "rule", "full")
FRESH = 908133


def decide(name, x, years):
    """Binary decisions. Last column indicates a second vote for the incoming claim."""
    if name == "latest":
        return np.ones(len(x), bool)
    if name == "retain":
        return np.zeros(len(x), bool)
    if name == "vote":
        return x[:,12] > 0
    if name == "novel":
        return x[:,4] == 0
    if name in ("wait", "initial"):
        # Phase 1 thresholds, no tuning. Tolerance restores exact ties after log roundtrip.
        m = SHARED if name == "wait" else np.maximum(0., np.exp(x[:,1]) - .001)
        return -np.expm1(np.exp(x[:,0]) * np.log1p(-m)) >= TH - 1e-12
    return frozen.score(name, x[:,:12], years) >= .5


def summarize(tables, scenario, group, ids, y, decisions, online_ids, states):
    correct = {}
    for name, accept in decisions.items():
        correct[name] = (accept == y).astype(int)
        right, n = states[name].sum(axis=0)
        tp, fp = accept[y].sum(), accept[~y].sum()
        recall = tp/y.sum() if y.any() else None
        fpr = fp/(~y).sum() if (~y).any() else None
        tables["summary"].append(dict(scenario=scenario, group=group, method=name,
            true=y.sum(), false=(~y).sum(), tp=tp, fp=fp, correct=correct[name].sum(),
            accuracy=correct[name].mean(), recall=recall, fpr=fpr,
            balanced=(1+recall-fpr)/2 if recall is not None and fpr is not None else None,
            right=right, observations=n, online=right/n))
    if group not in ("all", "rare", "common"):
        return
    refs = [m for m in METHODS if m != "rule"]
    for metric, entity, data, den in [
        ("fixed", ids, correct, np.ones(len(ids))),
        ("online", online_ids, {k:s[:,0] for k,s in states.items()}, states["rule"][:,1])]:
        diffs = [data["rule"] - data[k] for k in refs]
        for name, (delta,lo,hi) in zip(refs, phase3.paired(entity, diffs, den)):
            tables["paired"].append(dict(scenario=scenario, group=group, metric=metric,
                baseline=name, rule_minus_baseline_pp=delta, low=lo, high=hi))


def synthetic(tables, scenario, seed):
    p = simulate(seed, scenario="base" if scenario == "fresh" else scenario)
    i, x, y, years = phase3.replay(p, vote=True)
    decisions = {k:decide(k, x, years) for k in METHODS}
    states = {k:phase3.replay(p, partial(decide,k), vote=True)[:,:2] for k in METHODS}
    for group, slots in phase3.slices(p, scenario):
        mask = slots[i]
        summarize(tables, scenario, group, p.entity[i[mask]], y[mask],
                  {k:v[mask] for k,v in decisions.items()}, p.entity[slots],
                  {k:v[slots] for k,v in states.items()})
    print(scenario, len(y), flush=True)


def benchmark(tables):
    events, _ = frozen.benchmark_inputs()
    conflicts, _ = frozen.benchmark(events, vote=True)
    items, x, years = zip(*conflicts)
    ids = np.array([e["subject"] for e in items])
    y = np.array([e["true_at_publication"] for e in items])
    decisions = {m:decide(m, np.array(x), np.array(years)) for m in METHODS}
    states, traces = {}, {}
    for name in METHODS:
        _, trace = frozen.benchmark(events, partial(decide,name), vote=True)
        traces[name] = trace
        states[name] = np.array([[int(r["correct"]), 1] for r in trace if r["correct"] is not None])
    online_ids = np.array([e["subject"] for e in events if e["truth"] is not None])
    summarize(tables, "v2", "all", ids, y, decisions, online_ids, states)
    for j,e in enumerate(items):
        tables["conflicts"].append(dict(id=e["id"], subject=e["subject"], case=e["case"],
                                        target=int(y[j]), **{m:int(d[j]) for m,d in decisions.items()}))
    for j,e in enumerate(events):
        tables["online"].append(dict(id=e["id"], subject=e["subject"], case=e["case"],
                                     **{m:r[j]["correct"] for m,r in traces.items()}))


def main():
    import csv
    tables = {k:[] for k in ("summary", "paired", "conflicts", "online")}
    benchmark(tables)
    for scenario in ("base", "fresh", "one_report", "copies", "returns", "shared_error"):
        synthetic(tables, scenario, FRESH if scenario == "fresh" else frozen.SEED)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (OUT / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
