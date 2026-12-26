"""Phases 1 and 2. Offline, deterministic, development split only."""
import csv
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import permutations
from statistics import mean, median

from probe_mutability_dev import DEV, ESTIMATES, ROOT
from mabmf.history_probe import History, POLICIES
from mabmf.belief import belief_of_change, normal_pace

OUT = ROOT / "results/history-dev"
SHARED = mean(ESTIMATES.values())
MODELS = ["latest", "retain", "shared", *POLICIES[:-2]]
TH = .25


def save(name, rows):
    with (OUT / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def load():
    folder = ROOT / "data/processed" / DEV
    events = json.loads((folder / "stream.json").read_text("utf8"))["episodes"]
    timelines = json.loads((folder / "timelines.json").read_text("utf8"))
    for e in events:
        day = e["published"]
        e["now"] = datetime.fromisoformat(day)
        e["truth"] = next((p["value"] for p in timelines[e["slot"]]["periods"]
                           if e["relation"] == "P19" or
                           (p["start"] <= day and (not p["end"] or day < p["end"]))), None)
        assert (e["truth"] == e["value"]) == e["true_at_publication"]
    return events


def predict(h, model, value, now):
    if model == "shared":
        return belief_of_change(normal_pace(SHARED), h.score("initial", value, now)["elapsed"])
    if model in ("latest", "retain"):
        return float(model == "latest")
    return h.score(model, value, now)["score"]


def fixed(events):
    histories, rows = {}, []
    for e in events:
        slot, v, now = e["slot"], e["value"], e["now"]
        if slot not in histories:
            assert e["true_at_publication"]
            histories[slot] = History.start(v, now, ESTIMATES[e["relation"]])
            continue
        h = histories[slot]
        if v != h.fact.value:
            info = h.score("initial", v, now)
            rows.append(dict(id=e["id"], entity=e["subject"], relation=e["relation"],
                             day=e["published"], old=h.fact.value, new=v, case=e["case"],
                             target=int(e["true_at_publication"]),
                             neither=e["truth"] not in (None, v, h.fact.value),
                             missing=e["truth"] is None,
                             **{"input_" + k: x for k, x in info.items() if k not in ("score", "factor", "prior")},
                             **{m: predict(h, m, v, now) for m in MODELS}))
        # Oracle state is updated only after scoring the common example.
        h.record(v, now, "", e["true_at_publication"])
    return rows


def metrics(rows, model, threshold):
    yes = [r for r in rows if r[model] >= threshold]
    tp = sum(r["target"] for r in yes)
    neg = sum(1 - r["target"] for r in rows)
    return dict(correct=tp + neg - len(yes) + tp, n=len(rows), tp=tp, positives=len(rows)-neg,
                wrong=sum(r["case"] == "wrong value" for r in yes),
                stale=sum(r["case"] == "outdated restatement" for r in yes))


def interval(rows, model, baseline):
    groups = defaultdict(list)
    for r in rows:
        def correct(m):
            return int((r[m] >= TH) == r["target"])
        groups[r["entity"]].append(correct(model) - correct(baseline))
    blocks = [(sum(g), len(g)) for g in groups.values()]
    rng = random.Random(42)
    samples = []
    for _ in range(5000):
        diffs, counts = zip(*rng.choices(blocks, k=len(blocks)))
        samples.append(100 * sum(diffs) / sum(counts))
    samples.sort()
    return round(samples[125], 2), round(samples[4874], 2)


def compare(rows):
    summary, sweep, relations = [], [], []
    matched = metrics(rows, "initial", TH)["tp"]
    for m in MODELS:
        base = metrics(rows, m, TH)
        thresholds = [TH] if m in ("latest", "retain") else sorted({0., TH, 1., *(r[m] for r in rows)})
        curve = [dict(model=m, threshold=t, **metrics(rows, m, t)) for t in thresholds]
        sweep.extend(curve)
        best = max(curve, key=lambda s: (s["correct"], s["tp"], s["threshold"]))
        same = min((s for s in curve if s["tp"] >= matched),
                   key=lambda s: (s["tp"], s["wrong"] + s["stale"]), default=None)
        lo, hi = interval(rows, m, "shared" if m == "initial" else "initial")
        summary.append(dict(model=m, **base, best=best["correct"], best_t=best["threshold"],
                            matched_tp=same["tp"] if same else None,
                            matched_false=same["wrong"] + same["stale"] if same else None,
                            lower_pp=lo, upper_pp=hi))
        for rel in ESTIMATES:
            sub = [r for r in rows if r["relation"] == rel]
            relations.append(dict(model=m, relation=rel, **metrics(sub, m, TH)))
    save("summary", summary)
    save("sweep", sweep)
    save("relations", relations)
    pairs = []
    for m in MODELS:
        ref = "shared" if m == "initial" else "initial"
        for r in rows:
            if (r[m] >= TH) != (r[ref] >= TH):
                pairs.append(dict(id=r["id"], case=r["case"], relation=r["relation"],
                                  model=m, reference=ref, score=r[m], reference_score=r[ref],
                                  winner=m if (r[m] >= TH) == r["target"] else ref))
    save("disagreements", pairs)
    save("decisions", [dict(id=r["id"], model=m, score=r[m], threshold=TH,
                            accept=r[m] >= TH, target=r["target"]) for r in rows for m in MODELS])
    counts = Counter()
    for rates in set(permutations(ESTIMATES.values())):
        lookup = dict(zip(ESTIMATES, rates))
        counts[sum((belief_of_change(normal_pace(lookup[r["relation"]]), r["input_elapsed"]) >= TH)
                   == r["target"] for r in rows)] += 1
    save("shuffled", [dict(correct=k, assignments=v) for k, v in sorted(counts.items())])


def sequential(events, model):
    histories, errors, delays, trace = {}, {}, [], []
    for e in events:
        slot, v, now = e["slot"], e["value"], e["now"]
        score = None
        if slot not in histories:
            histories[slot] = History.start(v, now, ESTIMATES[e["relation"]])
            action = "first"
        else:
            h = histories[slot]
            if h.fact.value == v:
                action = "confirm"
            else:
                score = predict(h, model, v, now)
                action = "accept" if score >= TH else "refuse"
            h.record(v, now, "", action == "accept")
        current = histories[slot].fact.value
        ok = None if e["truth"] is None else current == e["truth"]
        if ok is False:
            errors.setdefault(slot, now)
        elif ok and slot in errors:
            delays.append((now - errors.pop(slot)).days)
        trace.append(dict(id=e["id"], entity=e["subject"], model=model, score=score, action=action,
                          current=current, correct=ok, case=e["case"]))
    return dict(model=model, correct=sum(r["correct"] is True for r in trace),
                n=sum(r["correct"] is not None for r in trace), recovered=len(delays),
                median_days=median(delays) if delays else None, unresolved=len(errors)), trace


def fixtures():
    # (year, claim, truth, optional provenance, quality, effective year)
    scenarios = {
        "repeat": [(.3,"B","B"), (.5,"B","B")],
        "different": [(.3,"B","B"), (.5,"C","B")],
        "copied": [(.1,"B","A","x"), (.2,"B","A","x"), (.4,"B","A","x")],
        "independent": [(.1,"B","B","x"), (.2,"B","B","y"), (.4,"B","B","z")],
        "confirmed": [(.8,"A","A"), (1,"B","A")],
        "unconfirmed": [(1,"B","A")],
        "quiet": [(8,"B","B"), (9,"B","B"), (20,"B","B")],
        "sparse": [(10,"C","C")],
        "wrong_initial": [(.1,"B","B"), (.5,"B","B"), (1,"B","B")],
        "rapid": [(.2,"B","B"), (.4,"C","C"), (.6,"D","D"), (1,"D","D")],
        "stable": [(1,"A","A"), (2,"A","A"), (3,"B","B"), (3.7,"C","C")],
        "turnover": [(1,"D","D"), (2,"E","E"), (3,"B","B"), (3.7,"C","C")],
        "reliable": [(.3,"B","B","x",.9,.2)],
        "unreliable": [(.3,"B","A","x",.1,.2)],
        "old_date": [(1,"B","A","x",.5,-1)],
        "future_date": [(1,"B","A","x",.5,2)],
    }
    def at(t):
        return datetime(2000,1,1) + timedelta(days=365.25*t)
    rows = []
    for name, events in scenarios.items():
        for m in POLICIES:
            h = History.start("A", at(0), .33)
            since = 0 if name == "wrong_initial" else None
            for event in events:
                t, v, truth, *extra = event
                source, quality, date = (extra + ["", None, None][len(extra):])
                s = h.score(m, v, at(t), source, quality=quality,
                            effective=at(date) if date is not None else None)
                action = "confirm" if v == h.fact.value else "accept" if s["score"] >= TH else "refuse"
                h.record(v, at(t), source, action == "accept")
                ok = h.fact.value == truth
                delay = t - since if ok and since is not None else None
                since = None if ok else t if since is None else since
                rows.append(dict(scenario=name, model=m, year=t, claim=v, truth=truth, action=action,
                                 current=h.fact.value, correct=ok, recovery_years=delay,
                                 locked=m=="lookback" and s["pace"]==0, **s))
    return rows


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    events = load()
    rows = fixed(events)
    save("conflicts", rows)
    compare(rows)
    summaries, traces = zip(*(sequential(events, m) for m in MODELS))
    state_rows = [dict(entity=group[0]["entity"], target=1,
                       **{r["model"]: int(r["correct"]) for r in group})
                  for group in zip(*traces) if group[0]["correct"] is not None]
    for summary in summaries:
        lo, hi = interval(state_rows, summary["model"], "latest")
        summary.update(vs_latest_low_pp=lo, vs_latest_high_pp=hi)
    save("sequential", summaries)
    save("trace", [r for trace in traces for r in trace])
    save("fixtures", fixtures())
    print(len(rows), "shared conflicts", Counter(r["case"] for r in rows), OUT)
