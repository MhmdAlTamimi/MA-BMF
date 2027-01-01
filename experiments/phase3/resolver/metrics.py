"""Evaluation-only joins. A slot's decisions can be scored against several worlds."""
from collections import Counter, defaultdict
from datetime import date
from ..schemas import parse
from functools import lru_cache
from bisect import bisect_left, bisect_right
from statistics import mean


@lru_cache(maxsize=8192)
def day(t):
    # I01. Fractional days preserve exact subdaily service changes.
    value = date.fromisoformat(t[:10]).toordinal()
    if t[11:19] == "00:00:00":
        return value
    dt = parse(t)
    return value + (dt.hour * 3600 + dt.minute * 60 + dt.second) / 86400


def fraction(n, d):
    return n / d if d else None


def score(history, trace, rows):
    h = history
    periods = h["periods"]
    start, end = day(periods[0]["start"]), day(periods[-1]["end"])
    actions = {key: record for record in trace for key in record["inputs"]}
    changes = {}
    for record in trace:
        changes[day(record["at"])] = record["value"]
    dates = sorted(changes)
    values = [changes[t] for t in dates]

    def served(t, *, before=False):
        # For a half-open endpoint exclude every action at that timestamp.
        index = (bisect_left if before else bisect_right)(dates, t) - 1
        return values[index] if index >= 0 else None

    def deadline_state(start, stop, days):
        deadline = start + days
        if deadline >= stop:
            return served(stop, before=True)
        return served(deadline)

    def segments(a, b):
        cuts = [a, *dates[bisect_right(dates, a) : bisect_left(dates, b)], b]
        for left, right in zip(cuts, cuts[1:]):
            yield left, right, served(left)

    stats = Counter()
    for p in periods:
        a, b = day(p["start"]), day(p["end"])
        seen = set()
        old = None
        for left, right, v in segments(a, b):
            label = (
                "unknown"
                if p["value"] is None
                else "unresolved"
                if v is None
                else "correct"
                if v == p["value"]
                else "wrong"
            )
            stats[label] += right - left
            if v and v != old:
                stats["oscillations"] += int(v in seen)
                seen.add(v)
            old = v
    labels = h["labels"]
    lookup = {l["observation_id"]: l for l in labels}
    episodes = {p["episode"]: p for p in periods}
    observations = [rows[l["observation_id"]] for l in labels]
    hit_times = [day(o.arrival_at) for o in observations]

    def truth_at(t):
        return (
            next((p["value"] for p in periods if p["start"] <= t < p["end"]), None)
            if t
            else None
        )

    for l, o in zip(labels, observations):
        rec = actions[o.observation_id]
        v = rec["value"]
        before = rec["previous"]
        truth = l["truth_arrival"]
        # I06. Keep historical arrival labels and add a separate as-learned target.
        for clock_name, t in (
            ("reference", o.reference_at),
            ("publication", o.published_at),
            ("arrival", o.arrival_at),
            ("learning", o.learned_at),
        ):
            target = truth_at(t)
            if target is not None and o.assertion in (
                "current",
                "correction",
                "historical",
            ):
                stats[clock_name + "_known"] += 1
                stats[clock_name + "_true"] += o.value == target
        current = truth_at(o.learned_at)
        if current is not None:
            stats["decision_known"] += 1
            stats["decision_correct"] += v == current
            stats["served_at_learning_correct"] += served(day(o.learned_at)) == current
            if o.assertion in ("current", "correction") and o.value != current:
                stale = any(
                    p["value"] == o.value and p["end"] <= o.learned_at for p in periods
                )
                kind = "learning_outdated" if stale else "learning_incorrect"
                stats[kind + "_reports"] += 1
                stats[kind + "_adopted"] += v == o.value and before != v
        if truth is not None:
            stats["known_reports"] += 1
            stats["correct_reports"] += v == truth
            stats["answered_reports"] += v is not None
        for kind in ("incorrect", "outdated"):
            if not l[kind]:
                continue
            stats[kind + "_reports"] += 1
            stats[kind + "_adopted"] += v == o.value and before != v
            stats[kind + "_held"] += before == o.value
            deadline = min(day(episodes[l["episode"]]["end"]), day(o.arrival_at) + 91)
            stats[kind + "_exposure"] += any(
                s == o.value for _, _, s in segments(day(o.arrival_at), deadline)
            )
        if l["correction"]:
            stats["correction_reports"] += 1
            stats["corrected_reports"] += v == truth
    for rec in trace:
        now = day(rec["at"])
        if now == end:
            continue
        p = next(p for p in periods if day(p["start"]) <= now < day(p["end"]))
        v, old = rec["value"], rec["previous"]
        stats["unsupported"] += bool(v and v not in rec["scores"])
        stats["lost_support"] += rec["lost_support"]
        path = rec.get("path")
        if path in ("first", "reentry", "switch"):
            stats["path_" + path] += 1
            stats["path_" + path + "_wrong"] += (
                p["value"] is not None and v != p["value"]
            )
            if path == "reentry":
                stats["reentry_" + str(rec["entry_cause"])] += 1
        stats["threshold_attempts"] += rec["reason"] in ("threshold", "switch")
        stats["entry_blocked"] += rec["reason"] in ("entry_margin", "entry_support")
        if old != v and v:
            stats["switches"] += bool(old)
            if p["value"] is not None:
                stats["wrong_switches"] += bool(old and v != p["value"])
                stats["wrong_initializations"] += bool(not old and v != p["value"])
                stats["correct_to_wrong"] += bool(old == p["value"] and v != p["value"])
    for event in h["transitions"]:
        a = day(event["at"])
        p = next(p for p in periods if p["transition"] == event["id"])
        b = day(p["end"])
        target = event["destination"]
        stats["transitions"] += 1
        stats["silent"] += event["silent"]
        stats["no_true_report"] += not event["first_report"]
        correct_90 = deadline_state(a, b, 90) == target
        stats["deadline_correct"] += correct_90
        for n in (30, 60, 90, 180):
            name = f"deadline_{n}"
            success = deadline_state(a, b, n) == target
            stats[name + "_hits"] += success
            stats[name + "_complete"] += b > a + n
            stats[name + "_complete_hits"] += success and b > a + n
        stats["short_followup"] += b <= a + 90
        stats["complete_followup"] += b > a + 90
        stats["complete_correct"] += b > a + 90 and correct_90
        detected = next((left for left, _, v in segments(a, b) if v == target), None)
        stats["detected"] += detected is not None
        # segments already excludes b, even when b is the nominal deadline.
        stats["detected_by_deadline"] += detected is not None and detected <= a + 90
        stats["censored_end"] += detected is None and b == end
        stats["competing_transition"] += detected is None and b < end
        stats["detection_days"] += detected - a if detected is not None else b - a
        stats["detected_days"] += detected - a if detected is not None else 0
        stats["restricted_days"] += min(90, (detected or b) - a)
        if event["first_report"]:
            record = actions[event["first_report"]]
            stats["first_reports"] += 1
            stats["first_correct"] += record["value"] == target
            stats["first_adopted"] += (
                record["value"] == target and record["previous"] != target
            )
    if h["initial_error"]:
        first = next(
            o for o in observations if o.assertion in ("current", "correction")
        )
        initial = lookup[first.observation_id]
        a = day(first.arrival_at)
        b = day(episodes[initial["episode"]]["end"])
        target = initial["truth_arrival"]
        recovered = next((left for left, _, v in segments(a, b) if v == target), None)
        stats["initial_error"] = 1
        stats["recovered"] += recovered is not None
        stats["recovered_90"] += recovered is not None and recovered <= a + 90
        stats["recovery_days"] += (recovered or b) - a
        stats["recovery_reports"] += bisect_left(
            hit_times, recovered or b
        ) - bisect_right(hit_times, a)
        stats["recovery_censored"] += recovered is None and b == end
        stats["recovery_competing"] += recovered is None and b < end
    if h["panel"] == "A":
        a, b = map(day, h["checkpoints"])
        target = observations[h["parameters"]["initial_origins"]].value
        stats["probe_adopted"] = int(served(a) == target)
        stats["burst_adopted"] = int(served(b) == target)
        stats["burst_correct"] = int(
            served(b)
            == next(p["value"] for p in periods if day(p["start"]) <= b < day(p["end"]))
        )
    stats["final_correct"] = int(
        periods[-1]["value"] is not None
        and served(end, before=True) == periods[-1]["value"]
    )
    stats["final_known"] = int(periods[-1]["value"] is not None)
    stats["known_days"] = end - start - stats["unknown"]
    stats["documents"] = len(observations)
    stats["decisions"] = len(trace)
    stats["correct_fraction"] = fraction(stats["correct"], stats["known_days"])
    stats["wrong_fraction"] = fraction(stats["wrong"], stats["known_days"])
    stats["unresolved_fraction"] = fraction(stats["unresolved"], stats["known_days"])
    return dict(
        history=h["history_id"],
        slot=h["slot"],
        panel=h["panel"],
        family=h["family"],
        regime=h["regime"],
        outcome=h["outcome"],
        predicate=h["slot"].split("|")[1],
        **h["parameters"],
        **stats,
    )


def aggregate(data):
    total = Counter()
    # Subdaily boundaries produce fractional durations. Other floats are
    # experimental parameters or rates with their own aggregation rules.
    durations = {
        "correct",
        "wrong",
        "unresolved",
        "unknown",
        "known_days",
        "detection_days",
        "detected_days",
        "restricted_days",
        "recovery_days",
    }
    for row in data:
        for key, val in row.items():
            if key in durations:
                total[key] += val
            elif type(val) is int and key not in (
                "gap",
                "lag",
                "initial_origins",
                "quality",
                "frequency",
            ):
                total[key] += val
    result = dict(total, histories=len(data))
    for n in (30, 60, 90, 180):
        name = f"deadline_{n}"
        result[name + "_recall"] = fraction(total[name + "_hits"], total["transitions"])
        result[name + "_complete_recall"] = fraction(
            total[name + "_complete_hits"], total[name + "_complete"]
        )
    for k in ("learning_incorrect", "learning_outdated"):
        result[k + "_rate"] = fraction(total[k + "_adopted"], total[k + "_reports"])
    result["decision_accuracy"] = fraction(
        total["decision_correct"], total["decision_known"]
    )
    result["served_at_learning_accuracy"] = fraction(
        total["served_at_learning_correct"], total["decision_known"]
    )
    for label in ("correct", "wrong", "unresolved"):
        result[label + "_fraction"] = mean(x[label + "_fraction"] for x in data)
    result["coverage"] = 1 - result["unresolved_fraction"]
    result["conditional_accuracy"] = fraction(
        total["correct"], total["correct"] + total["wrong"]
    )
    for name, k, d in (
        ("recall", "deadline_correct", "transitions"),
        ("first_recall", "first_correct", "first_reports"),
        ("first_acceptance", "first_adopted", "first_reports"),
        ("detection", "detected", "transitions"),
        ("recovery", "recovered", "initial_error"),
        ("recovery_90", "recovered_90", "initial_error"),
        ("report_accuracy", "correct_reports", "known_reports"),
        ("final_accuracy", "final_correct", "final_known"),
        ("delay", "restricted_days", "transitions"),
        ("observed_delay", "detected_days", "detected"),
        ("recovery_delay", "recovery_days", "initial_error"),
        ("correction_rate", "corrected_reports", "correction_reports"),
    ):
        result[name] = fraction(total[k], total[d])
    for kind in ("incorrect", "outdated"):
        result[kind + "_rate"] = fraction(
            total[kind + "_adopted"], total[kind + "_reports"]
        )
        result[kind + "_exposure_rate"] = fraction(
            total[kind + "_exposure"], total[kind + "_reports"]
        )
    result["wrong_switches_per_year"] = fraction(
        total["wrong_switches"] * 365.25, total["known_days"]
    )
    return result


def strata(data):
    groups = defaultdict(list)
    for r in data:
        panel = r["panel"]
        groups[panel, "all", "all"].append(r)
        keys = (
            ("family", "outcome")
            if panel == "A"
            else ("family", "case")
            if panel == "C"
            else (
                "regime",
                "predicate",
                "family",
                "quality",
                "frequency",
                "rate",
                "initial_error",
                "silent",
                "no_true_report",
            )
        )
        for key in keys:
            if key in r:
                val = (
                    r[key]
                    if key not in ("silent", "no_true_report")
                    else int(bool(r[key]))
                )
                groups[panel, key, str(val)].append(r)
    return [
        dict(panel=p, factor=f, level=v, **aggregate(r))
        for (p, f, v), r in groups.items()
    ]
