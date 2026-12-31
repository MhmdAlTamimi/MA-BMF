"""Checks for an entire split and for disjointness of two splits."""
from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
from .generator import CONFIG, PREDICATES, HORIZON, at, value_at
from .schemas import encode, parse, require, validate_observations
from .fixtures import CASES, STRESS


def fingerprint(rows):
    """Normalize identities and absolute time, preserving recurrence, lags and links."""
    keys = {}
    start = parse(rows[0].arrival_at)
    result = []
    for row in rows:
        record = asdict(row)
        for field in ("slot", "entity", "text", "sequence", "document_id"):
            del record[field]
        for field, value in record.items():
            if value is None:
                continue
            if field in (
                "value",
                "source",
                "origin",
                "observation_id",
                "copied_from",
                "corrects",
            ):
                record[field] = keys.setdefault(value, len(keys))
            elif field.endswith("_at") or field in ("valid_from", "valid_to"):
                record[field] = (parse(value) - start).total_seconds()
            elif field == "raw_dates":
                record[field] = [(parse(t) - start).total_seconds() for t in value]
        result.append(record)
    return sha256(encode(result).encode()).hexdigest()


def validate(rows, histories, updates, fixture=False):
    seen = validate_observations(rows)
    groups = defaultdict(list)
    for row in rows:
        groups[row.slot].append(row)
    ids, episodes, matched = set(), set(), defaultdict(list)
    panel = Counter()
    counts = Counter()
    actual = {}
    for h in histories:
        slot = h["slot"]
        require(h["history_id"] not in ids, "history identity")
        ids.add(h["history_id"])
        panel[h["panel"]] += 1
        period = h["periods"]
        require(
            period[0]["start"] == at(0) and period[-1]["end"] == at(HORIZON), "coverage"
        )
        for i, p in enumerate(period):
            require(
                parse(p["start"]) < parse(p["end"])
                and p["episode"] == f'{h["history_id"]}.{i}',
                "period",
            )
            require(p["episode"] not in episodes, "episode")
            episodes.add(p["episode"])
            if i:
                require(
                    period[i - 1]["end"] == p["start"]
                    and period[i - 1]["value"] != p["value"],
                    "overlap or gap",
                )
                require(
                    p["transition"] == f'{h["history_id"]}.t{i}', "transition identity"
                )
            else:
                require(p["transition"] is None, "initial state")
        reports = sorted(groups[slot], key=lambda o: o.learned_at)
        labels = h["labels"]
        require(
            [o.observation_id for o in reports]
            == [l["observation_id"] for l in labels],
            "truth join",
        )
        links = {l["observation_id"]: l for l in labels}
        eligible = [o for o in reports if o.assertion in ("current", "correction")]
        first = eligible[0] if eligible else None
        initial = bool(
            first and value_at(period, first.arrival_at) not in (None, first.value)
        )
        require(initial == h["initial_error"], "initial error")
        for o, l in zip(reports, labels):
            current = o.assertion in ("current", "correction")
            ref = value_at(period, l["reference_at"])
            active = next(p for p in period if p["start"] <= o.arrival_at < p["end"])
            require(
                o.learned_at < at(HORIZON)
                and at(0) <= l["reference_at"] <= (o.published_at or o.arrival_at),
                "private time",
            )
            require(
                l["truth_reference"] == ref
                and l["truth_arrival"] == active["value"]
                and l["episode"] == active["episode"],
                "clock truth",
            )
            require(
                not o.reference_at or o.reference_at == l["reference_at"], "reference"
            )
            require(
                o.source in (None, l["source"])
                and (o.origin in (None, l["origin"]) or l["false_link"]),
                "origin",
            )
            require(
                not l["false_link"] or (o.origin and o.origin != l["origin"]),
                "false linkage",
            )
            root = links[l["root"]]
            require(
                root["root"] == l["root"]
                and root["origin"] == l["origin"]
                and seen[l["root"]].value == o.value
                and root["reference_at"] == l["reference_at"],
                "root",
            )
            require(not o.copied_from or o.copied_from == l["root"], "copy")
            require(l["historical"] == (o.assertion == "historical"), "historical")
            for field, truth in (
                ("true_at_reference", ref),
                (
                    "true_at_effective",
                    value_at(period, o.valid_from) if o.assertion == "future" else ref,
                ),
            ):
                expected = (
                    None
                    if truth is None or o.assertion in ("retraction", "ambiguous")
                    else truth == o.value
                )
                require(l[field] == expected, "assertion truth")
            wrong = current and active["value"] not in (None, o.value)
            stale = wrong and any(
                p["value"] == o.value for p in period[: period.index(active)]
            )
            require(
                l["outdated"] == stale and l["incorrect"] == (wrong and not stale),
                "wrong or stale",
            )
            require(
                l["correction"]
                == (
                    initial
                    and current
                    and not active["transition"]
                    and active["value"] == o.value
                ),
                "correction",
            )
            require(l["accuracy"] is None or 0 <= l["accuracy"] <= 1, "accuracy")
            actual[o.observation_id] = l
        real = [
            p for prior, p in zip(period, period[1:]) if prior["value"] and p["value"]
        ]
        require(len(real) == len(h["transitions"]), "transition count")
        for p, event in zip(real, h["transitions"]):
            relevant = [o for o in reports if p["start"] <= o.arrival_at < p["end"]]
            first_report = next(
                (
                    o.observation_id
                    for o in relevant
                    if o.value == p["value"]
                    and o.assertion in ("current", "correction")
                ),
                None,
            )
            require(
                event
                == dict(
                    id=p["transition"],
                    at=p["start"],
                    destination=p["value"],
                    silent=not relevant,
                    first_report=first_report,
                ),
                "transition or silence",
            )
        if h["panel"] == "A":
            matched[h["matched"]].append(h)
            probe = reports[h["parameters"]["initial_origins"]]
            label = links[probe.observation_id]
            require(
                {
                    "genuine": probe.value == label["truth_arrival"]
                    and len(period) == 2,
                    "incorrect": label["incorrect"],
                    "outdated": label["outdated"],
                }[h["outcome"]],
                "matched outcome",
            )
            counts[
                probe.predicate, h["parameters"]["gap"], h["family"], h["outcome"]
            ] += 1
        if h["panel"] == "B":
            params = h["parameters"]
            counts[
                reports[0].predicate,
                params["frequency"],
                params["quality"],
                h["family"],
                h["regime"],
            ] += 1
            require(
                sorted(id for op in h["opportunities"] for id in op["reports"])
                == sorted(o.observation_id for o in reports),
                "opportunities",
            )
            for op in h["opportunities"]:
                require(
                    op["source"] in h["sources"]
                    and bool(op["reports"]) == (op["status"] == "delivered"),
                    "report opportunity",
                )
            if h["family"] == "independent":
                require(
                    all(
                        l["root"] == l["observation_id"] and l["cause"] is None
                        for l in labels
                    ),
                    "independence",
                )
    require(set(groups) == {h["slot"] for h in histories}, "slot coverage")
    for u in updates:
        l = actual[u.target]
        require(
            u.origin == l["origin"]
            and (not u.copied_from or u.copied_from == l["root"])
            and u.reference_at == l["reference_at"],
            "disclosure truth",
        )
    if fixture:
        require(
            Counter(h["family"] for h in histories) == Counter(k for k, _, _ in CASES),
            "fixture coverage",
        )
    else:
        require(
            panel == {"A": 144, "B": 144, "C": 36} and len(groups) == 228, "panel size"
        )
        require(len(counts) == 288 and set(counts.values()) == {1}, "factor coverage")
        require(len(matched) == 48, "triple count")
        for triple in matched.values():
            require(
                len({h["slot"] for h in triple}) == 1
                and {h["outcome"] for h in triple}
                == {"genuine", "incorrect", "outdated"},
                "matched worlds",
            )
        require(
            Counter(h["parameters"]["case"] for h in histories if h["panel"] == "C")
            == Counter(c for cases in STRESS.values() for c in cases),
            "stress coverage",
        )
        for predicate in PREDICATES:
            worlds = [
                h
                for h in histories
                if h["panel"] == "B" and h["slot"].endswith("|" + predicate)
            ]
            for regime in ("aligned", "neutral", "reversed"):
                rates = Counter(
                    h["parameters"]["rate"] for h in worlds if h["regime"] == regime
                )
                high = predicate in CONFIG["high"]
                expected = (
                    4
                    if regime == "neutral"
                    else 8
                    if high == (regime == "aligned")
                    else 0
                )
                require(rates[CONFIG["annual_rates"][1]] == expected, "rate assignment")
    return dict(panel)


def identities(rows, histories, updates):
    groups = defaultdict(list)
    identifiers = set()
    for row in rows:
        groups[row.slot].append(row)
        identifiers.update(
            [
                row.entity,
                row.slot,
                row.value,
                row.source,
                row.origin,
                row.document_id,
                row.observation_id,
            ]
        )
    for h in histories:
        identifiers.update([h["history_id"], h["matched"]])
        for p in h["periods"]:
            identifiers.update([p["episode"], p["transition"], p["value"]])
        for l in h["labels"]:
            identifiers.update([l["source"], l["origin"], l["cause"]])
        identifiers.update(h["sources"])
    identifiers.update(u.update_id for u in updates)
    return identifiers - {None}, {fingerprint(g) for g in groups.values()}


def disjoint(left, right):
    a, fa = identities(*left)
    b, fb = identities(*right)
    require(not a & b, "cross-split identifiers")
    require(not fa & fb, "cross-split fingerprint")
    return {
        "identifier_overlap": 0,
        "fingerprint_overlap": 0,
        "unique_fingerprints": [len(fa), len(fb)],
    }
