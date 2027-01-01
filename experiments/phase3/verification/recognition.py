"""Post-selection diagnostics from archived process histories and public traces."""
from collections import defaultdict
from random import Random

from ..refinement.runner import read_csv, read_lines, split_records
from ..resolver.__main__ import table, write_json
from ..resolver.metrics import day
from ..resolver.statistics import blocks
from ..schemas import read_rows, require
from .provenance import ARCHIVE, ROOT

METHODS = ("latest", "G3_W1", "G2_D0_hybrid", "M0", "decay_0", "half_180")
CAP_CONTROL = "G2_W1"
SEED = 34017
DRAWS = 5000
RATES = {
    **{
        label + "_fraction": (label, "known_days")
        for label in ("correct", "wrong", "unresolved")
    },
    "first_correct": ("first_correct", "first_reports"),
    "first_adopted": ("first_adopted", "first_reports"),
    "already_correct": ("already_correct", "first_reports"),
    "detection": ("detected", "transitions"),
    **{f"recall_{n}": (f"deadline_{n}_hits", "transitions") for n in (30, 60, 90, 180)},
    "observed_days": ("detected_days", "detected"),
    "restricted_days": ("restricted_days", "transitions"),
    "recovery": ("recovered", "initial_error"),
    "recovery_days": ("recovery_days", "initial_error"),
    **{
        f"{kind}_{event}": (f"{kind}_{event}", f"{kind}_reports")
        for kind in ("incorrect", "outdated")
        for event in ("adopted", "exposure")
    },
    "wrong_reentries_per_history": ("path_reentry_wrong", "histories"),
    "oscillations_per_history": ("oscillations", "histories"),
}


def summaries(out):
    data = defaultdict(dict)
    for row in read_csv(ARCHIVE / "per_history.csv"):
        if row["panel"] != "B" or row["method"] not in (*METHODS, CAP_CONTROL):
            continue
        row["already_correct"] = int(row["first_correct"] or 0) - int(
            row["first_adopted"] or 0
        )
        row["histories"] = 1
        data[row["method"]][row["history"]] = row
    groups = blocks(data["latest"].values())
    require(
        set(data) == {*METHODS, CAP_CONTROL}
        and all(
            len(items) == 144 and items.keys() == data["latest"].keys()
            for items in data.values()
        ),
        "incomplete process panel",
    )
    predicates = [key[0] for key in groups]
    require(
        len(set(predicates)) == 6
        and all(predicates.count(p) == 8 for p in set(predicates))
        and all(set(g) == {"neutral", "aligned", "reversed"} for g in groups.values()),
        "unexpected resampling strata",
    )
    rng = Random(SEED)
    draws = [
        [start + rng.randrange(8) for start in range(0, 48, 8) for _ in range(8)]
        for _ in range(DRAWS)
    ]
    totals = []
    paired = []
    contrasts = [(m, "latest") for m in METHODS[1:]] + [("G3_W1", CAP_CONTROL)]
    for metric, (numerator, denominator) in RATES.items():
        ratios = {}
        for method, records in data.items():

            def sums(field):
                return [
                    sum(float(records[h][field] or 0) for h in group.values())
                    for group in groups.values()
                ]

            top, bottom = sums(numerator), sums(denominator)
            ratios[method] = (top, bottom)
            totals.append(
                dict(
                    method=method,
                    metric=metric,
                    numerator=sum(top),
                    denominator=sum(bottom),
                    estimate=sum(top) / sum(bottom),
                )
            )
        for method, ref in contrasts:
            x, n = ratios[method]
            y, m = ratios[ref]
            samples = []
            for draw in draws:
                nx = sum(n[i] for i in draw)
                ny = sum(m[i] for i in draw)
                if nx and ny:
                    samples.append(
                        sum(x[i] for i in draw) / nx - sum(y[i] for i in draw) / ny
                    )
            samples.sort()
            size = len(samples)
            paired.append(
                dict(
                    method=method,
                    reference=ref,
                    metric=metric,
                    delta=sum(x) / sum(n) - sum(y) / sum(m),
                    lower=samples[int(0.025 * size)],
                    upper=samples[int(0.975 * size) - 1],
                    valid_draws=size,
                )
            )
    table(out / "rates.csv", totals)
    table(out / "paired.csv", paired)


def timelines(out):
    histories = [
        h
        for h in read_rows(ROOT / "development/private/histories.jsonl")
        if h["panel"] == "B"
    ]
    events = []
    # Public observations identify apparent origins. Private truth enters only for scoring.
    public = {
        r["observation_id"]: r
        for r in read_rows(ROOT / "development/visible/observations.jsonl")
    }
    for h in histories:
        for event in h["transitions"]:
            period = next(p for p in h["periods"] if p["transition"] == event["id"])
            report = event["first_report"]
            start = event["at"]
            events.append(
                dict(
                    history=h["history_id"],
                    slot=h["slot"],
                    transition=event["id"],
                    start=start,
                    end=period["end"],
                    destination=event["destination"],
                    silent=event["silent"],
                    first_report=report,
                    report_lag=day(public[report]["arrival_at"]) - day(start)
                    if report
                    else None,
                )
            )
    require(len(events) == 313, "unexpected transitions")
    joint = []
    prior = {}
    for method in (*METHODS, CAP_CONTROL):
        logs = split_records(read_lines(ARCHIVE / "decisions" / (method + ".jsonl.gz")))
        # Use the same opportunities where neither system held the reported
        # value immediately before ingestion. This is a descriptive subset.
        if method in ("latest", "G3_W1"):
            actions = {
                i: r for trace in logs.values() for r in trace for i in r["inputs"]
            }
            for h in histories:
                first = {e["first_report"] for e in h["transitions"]}
                for label in h["labels"]:
                    key = label["observation_id"]
                    if key in first:
                        kind = "genuine"
                    elif label["incorrect"]:
                        kind = "incorrect"
                    elif label["outdated"]:
                        kind = "outdated"
                    else:
                        continue
                    r = actions[key]
                    value = public[key]["value"]
                    if method == "latest":
                        prior[key] = (r["previous"], r["value"])
                    elif value not in (prior[key][0], r["previous"]):
                        joint.append(
                            dict(
                                history=h["history_id"],
                                report=key,
                                kind=kind,
                                latest=int(prior[key][1] == value),
                                G3_W1=int(r["value"] == value),
                            )
                        )
        for e in events:
            trace = logs[e["slot"]]
            target = e["destination"]
            times = {r["at"]: r["value"] for r in trace if r["at"] < e["end"]}
            current = next(
                (v for t, v in reversed(times.items()) if t <= e["start"]), None
            )
            detected = (
                e["start"]
                if current == target
                else next(
                    (t for t, v in times.items() if t > e["start"] and v == target),
                    None,
                )
            )
            e[method + "_detected_at"] = detected
            if e["first_report"]:
                record = next(r for r in trace if e["first_report"] in r["inputs"])
                status = "missed"
                if record["value"] == target:
                    status = "already" if record["previous"] == target else "adopted"
                e[method + "_first"] = status
                e[method + "_reason"] = record["reason"]
    table(out / "transitions.csv", events)
    table(out / "joint_opportunities.csv", joint)
    examples = {}
    criteria = {
        "cap_delays": lambda e: e["G3_W1_first"] == "missed"
        and e["G2_W1_first"] == "adopted",
        "cap_helps": lambda e: e["G3_W1_first"] == "adopted"
        and e["G2_W1_first"] == "missed",
        "threshold": lambda e: e["G2_D0_hybrid_reason"] == "threshold"
        and e["latest_first"] == "adopted",
        "different_decay": lambda e: e["G3_W1_first"] == "missed"
        and e["half_180_first"] == "adopted",
        "latest_miss": lambda e: e["latest_first"] == "missed",
    }
    for name, condition in criteria.items():
        example = next((e for e in events if e["first_report"] and condition(e)), None)
        if example:
            examples[name] = example
    examples["silent"] = next(
        e for e in events if e["silent"] and not e["latest_detected_at"]
    )
    examples["recent_error"] = next(
        e
        for e in events
        if e["slot"] == "Matezecelibono|P35" and e["start"] == "2001-01-22T00:00:00Z"
    )
    selected = {}
    for name, e in examples.items():
        h = next(h for h in histories if h["history_id"] == e["history"])
        selected[name] = dict(
            event=e,
            truth=h["periods"],
            visible=[public[l["observation_id"]] for l in h["labels"]],
            traces={},
        )
    for method in (*METHODS, CAP_CONTROL):
        logs = split_records(read_lines(ARCHIVE / "decisions" / (method + ".jsonl.gz")))
        for case in selected.values():
            case["traces"][method] = logs[case["event"]["slot"]]
    write_json(out / "examples.json", selected)
