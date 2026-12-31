"""Summaries computed from actual observations and privately joined histories."""
from collections import Counter, defaultdict
from statistics import median
from .schemas import parse, require


def days(a, b):
    return (parse(b) - parse(a)).days


def describe(histories, rows):
    counts = Counter()
    ages, delays, gaps, volumes = [], [], [], []
    skills = Counter()
    repeats = defaultdict(Counter)
    index = {r.observation_id: r for r in rows}
    for h in histories:
        counts["histories"] += 1
        periods = h["periods"]
        counts["initial_errors"] += h["initial_error"]
        counts["opportunities"] += len(h["opportunities"])
        counts["silent_opportunities"] += sum(
            op["status"] == "silent" for op in h["opportunities"]
        )
        counts["late_opportunities"] += sum(
            op["status"] == "late" for op in h["opportunities"]
        )
        counts["multiple_candidates"] += (
            len({index[l["observation_id"]].value for l in h["labels"]}) >= 3
        )
        counts["transitions"] += sum(
            p["transition"] is not None
            and p["value"] is not None
            and periods[i - 1]["value"] is not None
            for i, p in enumerate(periods)
        )
        counts["returns"] += sum(
            p["value"] is not None
            and any(q["value"] == p["value"] for q in periods[:i])
            for i, p in enumerate(periods)
        )
        labels = h["labels"]
        observations = [index[l["observation_id"]] for l in labels]
        counts["origins"] += len({l["origin"] for l in labels})
        counts["original_assertions"] += len({l["root"] for l in labels})
        counts["sources"] += len({l["source"] for l in labels})
        counts["observations"] += len(labels)
        counts["silent_transitions"] += sum(
            not any(l["episode"] == p["episode"] for l in labels)
            for i, p in enumerate(periods)
            if i and p["value"] and periods[i - 1]["value"]
        )
        counts["without_true_report"] += sum(
            not any(
                l["episode"] == p["episode"]
                and o.value == p["value"]
                and o.assertion in ("current", "correction")
                for o, l in zip(observations, labels)
            )
            for i, p in enumerate(periods)
            if i and p["value"] and periods[i - 1]["value"]
        )
        volumes.append(
            len(
                {
                    l["origin"]
                    for o, l in zip(observations, labels)
                    if o.value == observations[0].value
                    and o.arrival_at
                    <= next(
                        (
                            q.arrival_at
                            for q in observations
                            if q.value != observations[0].value
                        ),
                        observations[-1].arrival_at,
                    )
                }
            )
        )
        probes = set()
        for i, (o, l) in enumerate(zip(observations, labels)):
            for field in (
                "incorrect",
                "outdated",
                "historical",
                "correction",
                "false_link",
            ):
                counts[field] += l[field]
            counts["copies"] += l["root"] != o.observation_id
            counts["visible_copies"] += bool(o.copied_from)
            counts["shared_cause"] += bool(l["cause"])
            counts["unknown_origin"] += o.origin is None
            counts["missing_reference"] += o.reference_at is None
            counts["missing_publication"] += o.published_at is None
            counts["bounded"] += bool(o.valid_from and o.valid_to)
            counts["ambiguous"] += o.ambiguous
            if l["accuracy"] is not None:
                skills[str(l["accuracy"])] += 1
            if o.published_at:
                delays.append(days(o.published_at, o.arrival_at))
                ages.append(days(l["reference_at"], o.published_at))
            if i:
                gaps.append(days(observations[i - 1].arrival_at, o.arrival_at))
            if o.assertion not in ("current", "correction"):
                continue
            episode = next(p for p in periods if p["episode"] == l["episode"])
            category = (
                "incorrect"
                if l["incorrect"]
                else "outdated"
                if l["outdated"]
                else "genuine"
                if episode["transition"] and o.value == episode["value"]
                else None
            )
            if category is None or (l["episode"], o.value) in probes:
                continue
            probes.add((l["episode"], o.value))
            later = [
                (t, z)
                for t, z in zip(observations[i + 1 :], labels[i + 1 :])
                if t.value == o.value
            ]
            same = [
                z
                for t, z in later
                if z["episode"] == l["episode"]
                and t.assertion in ("current", "correction")
            ]
            c = repeats[category]
            c["probes"] += 1
            c["later_any"] += bool(later)
            c["same_episode"] += bool(same)
            c["independent"] += any(
                z["origin"] != l["origin"]
                and z["source"] != l["source"]
                and not (l["cause"] and l["cause"] == z["cause"])
                for z in same
            )

    def summary(seq):
        return [min(seq), median(seq), max(seq)] if seq else None

    return dict(
        counts=dict(counts),
        skills=dict(skills),
        repeats={k: dict(v) for k, v in repeats.items()},
        lag_days=summary(delays),
        reference_to_publication_days=summary(ages),
        gap_days=summary(gaps),
        initial_origin_volume=summary(volumes),
    )


def leakage(rows, histories):
    """Leave-one-slot-out metadata-only nearest-centroid diagnostic for process probes."""
    index = {o.observation_id: o for o in rows}
    samples = []
    for h in histories:
        if h["panel"] != "B":
            continue
        for i, l in enumerate(h["labels"]):
            o = index[l["observation_id"]]
            if o.assertion != "current":
                continue
            features = [
                int(o.observation_id[:6], 16) / 2**24,
                ord(o.entity[0]) / 90,
                ord(o.value[0]) / 90,
                ord(o.source[0]) / 90,
                len(o.text) / 300,
                int(o.reference_at is None),
                days(h["periods"][0]["start"], o.arrival_at) / 1460,
                int(o.arrival_at[5:7]) / 12,
                i / 50,
                len(h["labels"][i + 1 :]) / 50,
            ]
            samples.append((h["slot"], int(l["incorrect"] or l["outdated"]), features))
    matrix = Counter()
    for slot in {s[0] for s in samples}:
        centers = []
        for y in (0, 1):
            vectors = [x for key, label, x in samples if key != slot and y == label]
            centers.append([sum(col) / len(col) for col in zip(*vectors)])
        for key, label, x in samples:
            if key == slot:
                dist = [sum((a - b) ** 2 for a, b in zip(x, c)) for c in centers]
                matrix[f"{label}->{int(dist[1]<dist[0])}"] += 1
    return dict(matrix)


def audit(rows, histories):
    result = {
        "by_panel": {},
        "by_predicate": {},
        "by_family": {},
        "by_regime": {},
        "process_factors": {},
    }
    for key, group in (
        ("by_panel", lambda h: h["panel"]),
        ("by_predicate", lambda h: h["slot"].split("|")[1]),
        ("by_family", lambda h: h["family"]),
        ("by_regime", lambda h: h["regime"]),
    ):
        for name in sorted({group(h) for h in histories if group(h)}):
            result[key][name] = describe(
                [h for h in histories if group(h) == name], rows
            )
    for key in ("rate", "frequency", "quality"):
        values = {h["parameters"][key] for h in histories if h["panel"] == "B"}
        for value in sorted(values):
            result["process_factors"][f"{key}={value}"] = describe(
                [
                    h
                    for h in histories
                    if h["panel"] == "B" and h["parameters"][key] == value
                ],
                rows,
            )
    result["metadata_diagnostic"] = leakage(rows, histories)
    return result
