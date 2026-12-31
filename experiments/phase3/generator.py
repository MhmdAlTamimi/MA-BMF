"""Synthetic histories. Separate random streams for the world, reports and identifiers."""
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
import json
from .schemas import (
    Observation,
    Disclosure,
    VERSION,
    render,
    missing_fields,
    timestamp,
    require,
)

CONFIG = json.loads(Path(__file__).with_name("config.json").read_text())
PREDICATES = list(CONFIG["annual_estimates"])[:-1]
HORIZON = CONFIG["horizon_days"]
START = datetime(2000, 1, 1, tzinfo=timezone.utc)


def rng(seed, *keys):
    return Random(sha256(json.dumps([seed, *keys]).encode()).digest())


def token(random):
    return f"{random.getrandbits(96):024x}"


def name(random):
    # Fixed-length opaque pronounceable tokens, independent of the world.
    return "".join(
        random.choice("bcdfghjklmnprstvz") + random.choice("aeiou") for _ in range(7)
    ).title()


def at(day):
    return timestamp(START + timedelta(days=day)) if day is not None else None


def value_at(periods, time):
    return next((p["value"] for p in periods if p["start"] <= time < p["end"]), None)


def timeline(identity, changes, values):
    periods = []
    for i, (day, label) in enumerate(changes):
        end = changes[i + 1][0] if i + 1 < len(changes) else HORIZON
        periods.append(
            dict(
                start=at(day),
                end=at(end),
                value=values.get(label),
                episode=f"{identity}.{i}",
                transition=f"{identity}.t{i}" if i else None,
            )
        )
    return periods


class History:
    def __init__(self, seed, key, predicate, panel, family, offset):
        self.ids = rng(seed, key, "identifiers")
        self.random = rng(seed, key, "observations")
        self.key = key
        self.entity = name(self.ids)
        self.slot = self.entity + "|" + predicate
        self.predicate = predicate
        self.values = {k: name(self.ids) for k in "ABCD"}
        self.publishers = {}
        self.origins = {}
        self.rows = []
        self.private = []
        self.updates = []
        self.offset = offset
        self.info = dict(
            slot=self.slot,
            panel=panel,
            family=family,
            regime=None,
            matched=None,
            parameters={},
            opportunities=[],
            sources={},
            checkpoints=[],
            graph_changes=[],
        )

    def source(self, source):
        if source not in self.publishers:
            self.publishers[source] = name(self.ids)
            self.origins[source] = token(self.ids)
        return self.publishers[source]

    def add(
        self,
        day,
        value,
        source,
        *,
        ref=None,
        publication=None,
        arrival=None,
        scope="current",
        start=None,
        end=None,
        copy=None,
        corrects=None,
        hide=False,
        anonymous=False,
        missing=False,
        undated=False,
        ambiguous=False,
        cause=None,
        wrong_link=None,
        precision="day",
        learn=None,
        probability=None,
        raw_dates=(),
    ):
        """day is the actual reference day. Copies inherit it from the root."""
        source_id = self.source(source)
        root = self.private[copy] if copy is not None else None
        origin = root["origin"] if root else self.origins[source]
        actual = root["reference_at"] if root else at(day)
        pub = day if publication is None else publication
        received = pub if arrival is None else arrival
        visible = None if hide or anonymous else origin
        if wrong_link is not None:
            visible = self.private[wrong_link]["origin"]
        link = (
            self.rows[copy].observation_id
            if root and visible and self.rows[copy].arrival_at <= at(received)
            else None
        )
        reference = None if missing or undated else actual if ref is None else at(ref)
        row = Observation(
            VERSION,
            token(self.ids),
            token(self.ids),
            self.entity,
            self.predicate,
            self.slot,
            self.values[value],
            scope,
            None if anonymous else source_id,
            visible,
            link,
            self.rows[corrects].observation_id if corrects is not None else None,
            None if undated else at(pub),
            reference,
            at(start),
            at(end),
            "unknown" if undated else precision,
            ambiguous,
            [at(t) for t in raw_dates],
            [],
            at(received),
            at(learn if learn is not None else received),
            1,
            "",
        )
        row = replace(row, missing=missing_fields(row), text=render(row))
        self.rows.append(row)
        self.private.append(
            dict(
                observation_id=row.observation_id,
                reference_at=actual,
                source=source_id,
                origin=origin,
                root=root["root"] if root else row.observation_id,
                cause=cause or (root["cause"] if root else None),
                accuracy=probability,
                false_link=wrong_link is not None,
            )
        )
        return len(self.rows) - 1

    def disclose(self, index, day, root=None):
        target = self.rows[index]
        self.updates.append(
            Disclosure(
                VERSION,
                token(self.ids),
                target.observation_id,
                at(day),
                self.private[index]["origin"],
                self.rows[root].observation_id if root is not None else None,
                self.private[index]["reference_at"],
            )
        )

    def finish(self, changes, outcome=None):
        identity = token(self.ids)
        periods = timeline(identity, changes, self.values)
        ordered = sorted(
            zip(self.rows, self.private), key=lambda pair: pair[0].learned_at
        )
        labels = []
        initial = None
        for row, private in ordered:
            reference = value_at(periods, private["reference_at"])
            arrival = value_at(periods, row.arrival_at)
            active = next(p for p in periods if p["start"] <= row.arrival_at < p["end"])
            current = row.assertion in ("current", "correction")
            historical = row.assertion == "historical"
            earlier = any(
                p["value"] == row.value and p["end"] <= row.arrival_at for p in periods
            )
            target = (
                value_at(periods, row.valid_from)
                if row.assertion == "future"
                else reference
            )
            if initial is None and current:
                initial = row.value if arrival and arrival != row.value else ""
            wrong = current and arrival is not None and row.value != arrival
            correction = bool(
                current
                and initial
                and initial != row.value
                and arrival == row.value
                and active["transition"] is None
            )
            labels.append(
                dict(
                    private,
                    truth_reference=reference,
                    truth_arrival=arrival,
                    episode=active["episode"],
                    incorrect=bool(wrong and not earlier),
                    outdated=bool(wrong and earlier),
                    historical=historical,
                    true_at_reference=None
                    if not reference or row.assertion in ("retraction", "ambiguous")
                    else reference == row.value,
                    true_at_effective=None
                    if not target or row.assertion in ("retraction", "ambiguous")
                    else target == row.value,
                    correction=correction,
                )
            )
        transitions = []
        for earlier, later in zip(periods, periods[1:]):
            if earlier["value"] is None or later["value"] is None:
                continue
            hits = [
                row
                for (row, _), label in zip(ordered, labels)
                if label["episode"] == later["episode"]
            ]
            first = next(
                (
                    row.observation_id
                    for row in hits
                    if row.assertion in ("current", "correction")
                    and row.value == later["value"]
                ),
                None,
            )
            transitions.append(
                dict(
                    id=later["transition"],
                    at=later["start"],
                    destination=later["value"],
                    silent=not hits,
                    first_report=first,
                )
            )
        return dict(
            self.info,
            history_id=identity,
            periods=periods,
            labels=labels,
            outcome=outcome,
            transitions=transitions,
            initial_error=bool(initial),
        )


def matched(seed, offset):
    for i, (predicate, gap, mode) in enumerate(
        product(PREDICATES, range(2), ("single", "independent", "copy", "shared"))
    ):
        h = History(seed, f"a{i}", predicate, "A", mode, offset)
        r = h.random
        start = 120 + offset
        day = start + r.randint(*CONFIG["matched_gaps"][gap])
        count = (1, 3, 10)[(i // 8 + i % 4 + gap) % 3]
        lag = r.randint(1, 10) if i % 2 else r.randint(30, 80)
        for j in range(count):
            h.add(start - j, "A", f"initial{j}", arrival=start - j + offset)
        cause = token(h.ids) if mode == "shared" else None
        for j in range(1 if mode == "single" else 3):
            pub = day + j * 4
            h.add(
                pub,
                "B",
                f"reporter{j}",
                arrival=pub + lag,
                copy=count if j and mode == "copy" else None,
                cause=cause,
            )
        h.info.update(
            matched=token(h.ids),
            parameters=dict(gap=gap, lag=lag, initial_origins=count),
            checkpoints=[at(day + lag), at(pub + lag)],
        )
        worlds = {
            "genuine": [(0, "A"), (day - 1, "B")],
            "incorrect": [(0, "A")],
            "outdated": [(0, "B"), (start - count - 1, "A")],
        }
        yield h, [h.finish(changes, outcome) for outcome, changes in worlds.items()]


def process(seed, offset):
    for i, (predicate, density, quality, dependent) in enumerate(
        product(PREDICATES, range(2), range(2), range(2))
    ):
        regimes = ["neutral", "aligned", "reversed"]
        rng(seed, i, "assignment").shuffle(regimes)
        for j, regime in enumerate(regimes):
            key = f"b{i}.{j}"
            h = History(
                seed,
                key,
                predicate,
                "B",
                "dependent" if dependent else "independent",
                offset,
            )
            high = predicate in CONFIG["high"]
            fast = (
                (density + quality + dependent) % 2
                if regime == "neutral"
                else high == (regime == "aligned")
            )
            rate = CONFIG["annual_rates"][int(fast)]
            frequency = CONFIG["opportunities_per_year"][density]
            skills = CONFIG["accuracy"][quality]
            h.info.update(
                regime=regime,
                parameters=dict(rate=rate, frequency=frequency, quality=quality),
            )
            world = rng(seed, key, "world")
            changes = [(0, world.choice("ABC"))]
            day = 0
            while True:
                day += 1 + int(world.expovariate(rate / 365))
                if day >= HORIZON:
                    break
                changes.append(
                    (day, world.choice([v for v in "ABC" if v != changes[-1][1]]))
                )
            schedule = rng(seed, key, "schedule")
            days = [0]
            while True:
                day = days[-1] + 1 + int(schedule.expovariate(frequency / 365))
                if day >= HORIZON:
                    break
                days.append(day)
            reports = h.random
            delivery = rng(seed, key, "delivery")
            for s, skill in enumerate(skills):
                h.info["sources"][h.source(s)] = skill
            for k, day in enumerate(days):
                source = schedule.randrange(len(skills))
                opportunity = dict(day=at(day), source=h.source(source), reports=[])
                h.info["opportunities"].append(opportunity)
                opportunity["status"] = "silent"
                if k and reports.random() > CONFIG["report_probability"]:
                    continue
                historical = k and reports.random() < CONFIG["historical_probability"]
                reference = (
                    max(0, day - reports.randint(30, 500)) if historical else day
                )
                truth = next(v for t, v in reversed(changes) if t <= reference)
                skill = skills[source]
                value = (
                    truth
                    if reports.random() < skill
                    else reports.choice([v for v in "ABC" if v != truth])
                )
                pub = day + delivery.randint(0, 10)
                arrival = pub + (delivery.randint(0, 45) if k else offset + 3)
                if arrival >= HORIZON:
                    opportunity["status"] = "late"
                    continue
                opportunity["status"] = "delivered"
                shared = (
                    dependent and reports.random() < CONFIG["shared_error_probability"]
                )
                cause = token(h.ids) if shared else None
                scope = "historical" if historical else "current"
                root = h.add(
                    reference,
                    value,
                    source,
                    publication=pub,
                    arrival=arrival,
                    scope=scope,
                    missing=delivery.random() < CONFIG["missing_reference_probability"],
                    cause=cause,
                    probability=skill,
                )
                opportunity["reports"].append(h.rows[root].observation_id)
                if dependent and (
                    shared or reports.random() < CONFIG["copy_probability"]
                ):
                    other = (source + 1) % 4
                    extra = arrival + delivery.randint(1, 12)
                    if extra < HORIZON:
                        index = h.add(
                            reference,
                            value,
                            other,
                            publication=extra,
                            scope=scope,
                            copy=None if shared else root,
                            cause=cause,
                            hide=not shared
                            and (
                                h.rows[root].reference_at is None
                                or delivery.random()
                                > CONFIG["visible_copy_probability"]
                            ),
                            probability=None,
                        )
                        opportunity["reports"].append(h.rows[index].observation_id)
            yield h, [h.finish(changes)]
