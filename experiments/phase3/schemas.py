"""Public contract. No evaluator imports or truth-dependent transformations."""
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import re

VERSION = "1.0"
RELATIONS = {
    "P36": "capital",
    "P35": "head of state",
    "P169": "chief executive officer",
    "P488": "chairperson",
    "P6": "head of government",
    "P286": "head coach",
    "P19": "birthplace",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def timestamp(date):
    return date.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(value):
    parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    require(timestamp(parsed) == value, "noncanonical UTC")
    return parsed


def encode(value):
    return json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    )


def read_rows(path):
    with Path(path).open() as stream:
        for line in stream:
            yield json.loads(line)


@dataclass(frozen=True, slots=True)
class Observation:
    version: str
    observation_id: str
    document_id: str
    entity: str
    predicate: str
    slot: str
    value: str
    assertion: str
    source: str | None
    origin: str | None
    copied_from: str | None
    corrects: str | None
    published_at: str | None
    reference_at: str | None
    valid_from: str | None
    valid_to: str | None
    precision: str
    ambiguous: bool
    raw_dates: list[str]
    missing: list[str]
    arrival_at: str
    learned_at: str
    sequence: int
    text: str


@dataclass(frozen=True, slots=True)
class Disclosure:
    version: str
    update_id: str
    target: str
    learned_at: str
    origin: str | None
    copied_from: str | None
    reference_at: str | None


@dataclass(frozen=True, slots=True)
class Decision:
    slot: str
    at: str
    value: str | None
    trigger: str


@dataclass(frozen=True, slots=True)
class GraphChange:
    slot: str
    at: str
    operation: str
    value: str


def missing_fields(row):
    return [
        k
        for k in (
            "source",
            "origin",
            "published_at",
            "reference_at",
            "valid_from",
            "valid_to",
        )
        if getattr(row, k) is None
    ]


def render(o):
    relation = RELATIONS[o.predicate]
    if o.assertion == "retraction":
        body = f"The report {o.corrects} naming {o.value} as {relation} of {o.entity} is withdrawn."
    else:
        lead = {
            "historical": "Historical record",
            "future": "Scheduled appointment",
            "current": "Current report",
            "ambiguous": "Time scope uncertain",
            "correction": f"Correction of report {o.corrects}",
        }[o.assertion]
        body = f"{lead}. The {relation} of {o.entity} is {o.value}."
    for label, value in (
        ("Reference", o.reference_at),
        ("Effective from", o.valid_from),
        ("Until, exclusive", o.valid_to),
        ("Source", o.source),
        ("Origin", o.origin),
        ("Copied from report", o.copied_from),
    ):
        if value is not None:
            body += f" {label} {value}."
    if o.raw_dates:
        body += " Source dates as printed " + " and ".join(o.raw_dates) + "."
    if o.ambiguous:
        body += " Dates uncertain."
    if o.corrects and o.assertion not in ("correction", "retraction"):
        body += f" Revises report {o.corrects}."
    return f"{body} Precision {o.precision}. Received {o.arrival_at}. Available {o.learned_at}."


def validate_observations(rows):
    seen, docs = {}, set()
    previous = None
    for row in rows:
        require(type(row) is Observation, "external observations only")
        o = row
        require(
            o.version == VERSION and o.predicate in RELATIONS, "schema or predicate"
        )
        require(
            type(o.sequence) is int and o.sequence > 0 and type(o.ambiguous) is bool,
            "types",
        )
        require(
            type(o.raw_dates) is list and (not o.raw_dates or o.ambiguous), "raw dates"
        )
        for raw in o.raw_dates:
            parse(raw)
        require(
            type(o.missing) is list and o.missing == missing_fields(o), "missing flags"
        )
        for key, value in asdict(o).items():
            if key not in ("sequence", "ambiguous", "missing", "raw_dates"):
                require(
                    (
                        value is None
                        and key
                        in (
                            "source",
                            "origin",
                            "copied_from",
                            "corrects",
                            "published_at",
                            "reference_at",
                            "valid_from",
                            "valid_to",
                        )
                    )
                    or (type(value) is str and value.strip()),
                    key,
                )
        require(o.slot == o.entity + "|" + o.predicate, "slot")
        require(o.observation_id not in seen and o.document_id not in docs, "duplicate")
        require(
            o.assertion
            in (
                "current",
                "historical",
                "future",
                "ambiguous",
                "correction",
                "retraction",
            ),
            "scope",
        )
        require(o.precision in ("day", "month", "unknown"), "precision")
        for t in (
            o.arrival_at,
            o.learned_at,
            o.published_at,
            o.reference_at,
            o.valid_from,
            o.valid_to,
        ):
            if t:
                parse(t)
        require(
            o.arrival_at <= o.learned_at
            and (not o.published_at or o.published_at <= o.arrival_at),
            "clock",
        )
        require(
            not previous
            or (o.arrival_at, o.sequence) > previous
            and o.sequence > previous[1],
            "order",
        )
        previous = o.arrival_at, o.sequence
        require(
            not o.reference_at or o.reference_at <= (o.published_at or o.arrival_at),
            "reference",
        )
        require(
            not o.valid_from or not o.valid_to or o.valid_from < o.valid_to, "interval"
        )
        require(o.assertion != "future" or bool(o.valid_from), "future start")
        require(
            o.assertion not in ("correction", "retraction") or bool(o.corrects),
            "correction",
        )
        for link in (o.corrects, o.copied_from):
            if link:
                require(
                    link in seen
                    and seen[link].slot == o.slot
                    and seen[link].learned_at <= o.learned_at,
                    "future link",
                )
        if o.copied_from:
            root = seen[o.copied_from]
            require(
                root.value == o.value
                and root.origin == o.origin
                and bool(o.origin)
                and root.reference_at == o.reference_at,
                "copy mismatch",
            )
        require(o.text == render(o), "noncanonical text")
        seen[o.observation_id] = o
        docs.add(o.document_id)
    return seen


def load_observations(path):
    rows = [Observation(**r) for r in read_rows(path)]
    validate_observations(rows)
    return rows


def load_disclosures(path, observations):
    seen = validate_observations(observations)
    updates = [Disclosure(**r) for r in read_rows(path)]
    ids = set()
    for u in updates:
        require(
            u.version == VERSION and u.target in seen and u.update_id not in ids,
            "update",
        )
        require(
            all(v is None or type(v) is str and v for v in asdict(u).values()),
            "update types",
        )
        ids.add(u.update_id)
        parse(u.learned_at)
        target = seen[u.target]
        require(target.learned_at < u.learned_at, "disclosure time")
        if u.reference_at:
            parse(u.reference_at)
            require(
                u.reference_at <= (target.published_at or target.arrival_at),
                "disclosure reference",
            )
        if u.copied_from:
            root = seen[u.copied_from]
            require(
                root.learned_at <= u.learned_at
                and root.slot == target.slot
                and root.value == target.value
                and u.origin == root.origin
                and u.reference_at == root.reference_at,
                "disclosure lineage",
            )
        require(bool(u.origin or u.reference_at), "empty disclosure")
    return updates


def events(observations, disclosures=()):
    """Learned-time stream. Disclosures amend metadata, never create votes."""
    validate_observations(observations)
    return sorted(
        [*observations, *disclosures],
        key=lambda x: (
            x.learned_at,
            x.sequence if isinstance(x, Observation) else float("inf"),
        ),
    )


def queries(schedule):
    """Independent daily read events. At equal times apply all evidence first."""
    time = parse(schedule["start"])
    while time < parse(schedule["end"]):
        yield timestamp(time)
        time += timedelta(days=schedule["query_days"])


def last_observed(observations, slot, value, cutoff):
    validate_observations(observations)
    return max(
        (
            o.learned_at
            for o in observations
            if o.slot == slot
            and o.value == value
            and o.learned_at <= cutoff
            and o.assertion != "retraction"
        ),
        default=None,
    )
