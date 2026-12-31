"""Private development-only analysis of saved resolver outputs."""
from collections import Counter, defaultdict
from math import isclose


def reliability(history, records):
    """Privileged snapshot diagnostic. No state feedback or policy selection."""
    annotations = {r["observation_id"]: r for r in history["labels"]}
    count = Counter()
    for rec in records:
        if not rec["inputs"] or len(rec["scores"]) < 2:
            continue
        truth = annotations[rec["inputs"][-1]]["truth_arrival"]
        raw = rec["scores"]
        weighted = defaultdict(float)
        for key, position in rec["eligible"].items():
            label = annotations[key]
            source = annotations[label["root"]]["source"]
            skill = history["sources"][source]
            weighted[position["value"]] += position["weight"] * skill
        count["contests"] += 1
        for name, scores in (("unit", raw), ("oracle", weighted)):
            leaders = [
                v
                for v, s in scores.items()
                if isclose(max(scores.values()), s, abs_tol=1e-12)
            ]
            count[name + "_ties"] += len(leaders) > 1
            count[name + "_correct"] += leaders == [truth]
    return dict(
        history=history["history_id"],
        slot=history["slot"],
        quality=history["parameters"]["quality"],
        **count,
    )


def examples(histories, results, load_slots, rows):
    """Select extremes by paired duration, plus explicit observation errors."""
    by_method = {m: {r["history"]: r for r in data} for m, data in results.items()}
    B = [h for h in histories if h["panel"] == "B"]
    cases = []
    logs = {}

    # Keep only the traces selected for case review. Never retain a full grid of logs.
    def add(kind, h, names, at=None):
        slot = h["slot"]
        subset = {m: logs[m][slot] for m in names}
        if at is None:
            times = sorted({r["at"] for trace in subset.values() for r in trace})
            at = next(
                (
                    t
                    for t in times
                    if len({state(trace, t)["value"] for trace in subset.values()}) > 1
                ),
                times[0],
            )
        cases.append(
            dict(
                case=kind,
                slot=slot,
                history=h["history_id"],
                time=at,
                truth=h["periods"],
                observations=[
                    {
                        k: getattr(rows[l["observation_id"]], k)
                        for k in (
                            "observation_id",
                            "value",
                            "source",
                            "origin",
                            "copied_from",
                            "corrects",
                            "reference_at",
                            "published_at",
                            "arrival_at",
                            "valid_from",
                            "valid_to",
                            "assertion",
                        )
                    }
                    for l in h["labels"]
                ],
                decisions={m: state(trace, at) for m, trace in subset.items()},
                correct_fraction={
                    m: by_method[m][h["history_id"]]["correct_fraction"] for m in names
                },
                paths={
                    m: [
                        dict(at=r["at"], value=r["value"], reason=r["reason"])
                        for r in trace
                    ]
                    for m, trace in subset.items()
                },
            )
        )

    def state(trace, t):
        return next((r for r in reversed(trace) if r["at"] <= t), {"value": None})

    contrasts = [
        ("M1", "M0"),
        ("M2", "M0"),
        ("M3", "M0"),
        ("unit", "unit_discard"),
        ("unit", "unit_documents"),
        ("unit", "unit_masked"),
        ("decay_0.25", "M0"),
        ("hybrid_0.25", "decay_0.25"),
        ("pair_0.2", "unit"),
        ("log_0.5", "unit"),
        ("abstain_tie", "M0"),
        ("two_origins", "M0"),
        ("latest", "M0"),
        ("annual", "M0"),
        ("w1", "M0"),
    ]
    selected = {h["slot"] for h in histories if h["panel"] == "C"}
    comparisons = []
    for a, b in contrasts:

        def difference(h):
            return (
                by_method[a][h["history_id"]]["correct_fraction"]
                - by_method[b][h["history_id"]]["correct_fraction"]
            )

        ordered = sorted(B, key=lambda h: (difference(h), h["history_id"]))
        for suffix, h in (("low", ordered[0]), ("high", ordered[-1])):
            selected.add(h["slot"])
            comparisons.append((a + "-" + b + "_" + suffix, h, [a, b]))
    for name in ("M0", "decay_0.25"):
        logs[name] = load_slots(name, None)
    for name in {m for pair in contrasts for m in pair} | {"lifetime"}:
        if name not in logs:
            logs[name] = load_slots(name, selected)
    for args in comparisons:
        add(*args)
    for kind in (
        "incorrect",
        "outdated",
        "missed_genuine",
        "wrong_incumbent",
        "decay_false",
    ):
        found = False
        for h in B:
            for l in h["labels"]:
                obs = rows[l["observation_id"]]
                rec = state(logs["M0"][h["slot"]], obs.learned_at)
                decay = state(logs["decay_0.25"][h["slot"]], obs.learned_at)
                if kind in ("incorrect", "outdated"):
                    target = (
                        l[kind]
                        and rec["value"] == obs.value
                        and rec["previous"] != obs.value
                    )
                elif kind == "missed_genuine":
                    target = (
                        any(
                            e["first_report"] == obs.observation_id
                            for e in h["transitions"]
                        )
                        and rec["value"] != obs.value
                    )
                elif kind == "wrong_incumbent":
                    target = (
                        h["initial_error"]
                        and l["correction"]
                        and rec["value"] != l["truth_arrival"]
                    )
                else:
                    target = (
                        (l["incorrect"] or l["outdated"])
                        and decay["value"] == obs.value
                        and rec["value"] == l["truth_arrival"]
                    )
                if target:
                    for name in ("unit", "latest"):
                        if h["slot"] not in logs[name]:
                            logs[name].update(load_slots(name, {h["slot"]}))
                    add(kind, h, ["M0", "unit", "decay_0.25", "latest"], obs.learned_at)
                    found = True
                    break
            if found:
                break
    for h in histories:
        if h["panel"] == "C":
            add(
                h["parameters"]["case"],
                h,
                [
                    "unit",
                    "M0",
                    "latest",
                    "lifetime",
                    "unit_documents",
                    "unit_discard",
                    "decay_0.25",
                ],
                rows[h["labels"][-1]["observation_id"]].learned_at,
            )
    return cases
