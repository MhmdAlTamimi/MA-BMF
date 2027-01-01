"""One slot, with immutable external events and a replaceable as-known index."""
from copy import deepcopy
from dataclasses import replace
from functools import lru_cache
from datetime import timedelta
from math import ceil
from collections import defaultdict
from ..schemas import (
    Observation,
    Disclosure,
    parse,
    timestamp,
    require,
    missing_fields,
    validate_observations,
    VERSION,
)
from .policy import weight


@lru_cache(maxsize=8192)
def clock(s):
    return parse(s)


class Ledger:
    def __init__(self, slot):
        self.slot = slot
        self._events = []
        self._ids = {}
        self.current = {}
        self.documents = set()
        self.retracted = set()
        self.discarded = set()

    @property
    def records(self):
        return tuple(deepcopy(self._events))

    def append(self, event):
        require(type(event) in (Observation, Disclosure), "external records only")
        key = event.observation_id if type(event) is Observation else event.update_id
        if key in self._ids:
            require(self._ids[key] == event, "conflicting duplicate")
            return False
        require(
            event.version == VERSION
            and (not self._events or self._events[-1].learned_at <= event.learned_at),
            "chronology",
        )
        if type(event) is Observation:
            if event.copied_from:
                require(event.copied_from in self.current, "unknown copy")
                root = self.current[event.copied_from]
                require(
                    root.value == event.value
                    and root.origin == event.origin
                    and bool(event.origin)
                    and root.reference_at == event.reference_at,
                    "inconsistent copy",
                )
            require(
                event.slot == self.slot and event.document_id not in self.documents,
                "slot or duplicate document",
            )
            for link in (event.corrects, event.copied_from):
                if link:
                    require(link in self.current, "unknown link")
            self.documents.add(event.document_id)
            self.current[key] = event
            if event.corrects:
                self.retracted.add(event.corrects)
        else:
            require(event.target in self.current, "unknown target")
            target = self.current[event.target]
            require(target.learned_at < event.learned_at, "premature disclosure")
            require(
                not event.reference_at
                or event.reference_at <= (target.published_at or target.arrival_at),
                "future reference",
            )
            if event.copied_from:
                require(event.copied_from in self.current, "unknown disclosure root")
                root = self.current[event.copied_from]
                require(
                    root.value == target.value
                    and root.origin == event.origin
                    and root.reference_at == event.reference_at,
                    "inconsistent copy",
                )
            amended = replace(
                target,
                origin=event.origin or target.origin,
                copied_from=event.copied_from or target.copied_from,
                reference_at=event.reference_at or target.reference_at,
            )
            # I02. Validate the entire proposed chain before publishing the amendment.
            self.lineage(amended)
            self.current[event.target] = replace(
                amended, missing=missing_fields(amended)
            )
        self._events.append(event)
        self._ids[key] = event
        return True

    def lineage(self, observation):
        """Return the as-known assertion chain, rejecting cyclic links."""
        chain = [observation.observation_id]
        link = observation.copied_from
        while link:
            require(
                link not in chain and link in self.current, "cyclic or missing lineage"
            )
            chain.append(link)
            link = self.current[link].copied_from
        return chain

    def as_known(self, at):
        view = Ledger(self.slot)
        for event in self._events:
            if event.learned_at <= at:
                view.append(event)
        return view


def anchor(obs, config):
    if obs.assertion == "future":
        return obs.valid_from
    if obs.reference_at:
        return obs.reference_at
    if config.missing != "strict" and obs.published_at:
        return obs.published_at
    if config.missing == "arrival":
        return obs.arrival_at
    return None


def group(obs, config):
    if config.grouping == "document":
        return "document:" + obs.document_id
    if obs.origin and not config.masked:
        return "origin:" + obs.origin
    if config.unknown == "exclude":
        return None
    if config.unknown == "document":
        return "document:" + obs.document_id
    return "publisher:" + (obs.source or "anonymous")


def bounded(obs, config):
    return bool(obs.valid_from and obs.valid_to and config.honor_interval)


def deadlines(obs, config, params):
    """Observable wake-ups only. Fractional window expiry is read on the next day."""
    for date in (obs.valid_from, obs.valid_to):
        if date:
            yield date
    start = anchor(obs, config)
    if start and not bounded(obs, config) and config.temporal in ("window", "hybrid"):
        days = params["window"] if config.exact_expiry else ceil(params["window"])
        yield timestamp(clock(start) + timedelta(days=days))


def positions(ledger, now, config, params):
    excluded, groups, eligible = {}, defaultdict(list), {}
    for key, o in ledger.current.items():
        ref = anchor(o, config)
        gid = group(o, config)
        chain = (
            ledger.lineage(o)
            if config.dependencies_visible or not config.masked
            else [key]
        )
        if (
            config.grouping in ("root", "bounded_root")
            and o.origin
            and not config.masked
        ):
            gid = "root:" + chain[-1]
        if o.assertion in ("historical", "retraction"):
            excluded[key] = o.assertion
        elif o.ambiguous or o.precision == "month" or o.assertion == "ambiguous":
            excluded[key] = "uncertain_scope"
        elif key in ledger.retracted:
            excluded[key] = "superseded"
        elif config.dependencies_visible and any(
            parent in ledger.retracted for parent in chain[1:]
        ):
            excluded[key] = "withdrawn_ancestor"
        elif o.valid_from and o.valid_from > now:
            excluded[key] = "pending"
        elif o.valid_to and o.valid_to <= now:
            excluded[key] = "ended"
        elif not ref and not bounded(o, config):
            excluded[key] = "missing_time"
        elif not gid:
            excluded[key] = "unknown_origin"
        else:
            ref = ref or o.valid_from
            if ref > now:
                excluded[key] = "future_reference"
                continue
            groups[gid].append((ref, o))
    scores, counts, latest = defaultdict(float), defaultdict(int), defaultdict(set)
    for gid, claims in groups.items():
        most_recent = max(ref for ref, o in claims)
        top = [o for ref, o in claims if ref == most_recent]
        for ref, o in claims:
            if ref < most_recent:
                excluded[o.observation_id] = "older_position"
        if len({o.value for o in top}) > 1:
            for o in top:
                excluded[o.observation_id] = "origin_dispute"
            continue
        # Prefer the root and explicit continuing coverage, never select a value by ID.
        top.sort(
            key=lambda o: (
                not bounded(o, config),
                not config.masked and bool(o.copied_from),
                o.sequence,
            )
        )
        chosen = top[0]
        for o in top[1:]:
            excluded[o.observation_id] = "same_position"
        key = chosen.observation_id
        if key in ledger.discarded or (
            config.dependencies_visible and chosen.copied_from in ledger.discarded
        ):
            excluded[key] = "discarded"
            continue
        age = (clock(now) - clock(most_recent)).total_seconds() / 86400
        w = weight(
            age,
            config.temporal,
            params["window"],
            params["half_life"],
            bounded(chosen, config),
        )
        if w <= 0:
            excluded[key] = "window"
            continue
        eligible[key] = dict(
            group=gid,
            value=chosen.value,
            weight=w,
            anchor=most_recent,
            fallback=not chosen.reference_at,
            covered=bounded(chosen, config),
        )
        scores[chosen.value] += w
        # One selected evidence position. G3 scales mass, never position counts.
        counts[chosen.value] += 1
        latest[most_recent].add(chosen.value)
    if config.grouping == "bounded_root":
        # A recurring origin has at most the weight of its strongest active assertion.
        per_origin = defaultdict(list)
        for key, item in eligible.items():
            per_origin[group(ledger.current[key], config)].append(item)
        scores.clear()
        for items in per_origin.values():
            scale = max(x["weight"] for x in items) / sum(x["weight"] for x in items)
            for item in items:
                item["weight"] *= scale
                scores[item["value"]] += item["weight"]
    return (
        dict(scores),
        dict(counts),
        eligible,
        excluded,
        latest[max(latest)] if latest else set(),
    )
