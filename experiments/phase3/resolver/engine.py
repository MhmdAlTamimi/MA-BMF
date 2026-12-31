"""Observable-prefix replay. This module has no evaluation or dataset-generator imports."""
from collections import defaultdict
from heapq import heappop, heappush
from dataclasses import asdict
from pathlib import Path
from time import perf_counter_ns
import json
from ..schemas import (
    Observation,
    Disclosure,
    events,
    queries,
    load_observations,
    load_disclosures,
    require,
)
from .ledger import Ledger, positions, deadlines
from .policy import decide
from .legacy import History


def inputs(visible):
    folder = Path(visible)
    rows = load_observations(folder / "observations.jsonl")
    updates = load_disclosures(folder / "disclosures.jsonl", rows)
    schedule = json.loads((folder / "schedule.json").read_text())
    cache = json.loads((folder / "mutability.json").read_text())
    return events(rows, updates), tuple(queries(schedule)), cache


class Resolver:
    def __init__(self, config, cache):
        self.config = config
        self.cache = cache
        self.ledgers = {}
        self.states = {}
        self.params = {}
        self.legacy = History() if config.method in ("w1", "annual") else None
        self.by_id = {}
        self.next = defaultdict(set)
        self.queue = []
        self.seen_answer = set()
        self.lapse = {}
        self.boundary_kind = defaultdict(set)
        self.trace = []
        self.last_wake = None

    def ingest(self, event):
        require(type(event) in (Observation, Disclosure), "external records only")
        slot = event.slot if type(event) is Observation else self.by_id[event.target]
        if slot not in self.ledgers:
            self.ledgers[slot] = Ledger(slot)
            self.params[slot] = self.config.parameters(slot.split("|")[1], self.cache)
        ledger = self.ledgers[slot]
        if not ledger.append(event):
            return None
        key = event.observation_id if type(event) is Observation else event.target
        self.by_id[key] = slot
        for t in deadlines(ledger.current[key], self.config, self.params[slot]):
            if t > event.learned_at:
                if t not in self.next:
                    heappush(self.queue, t)
                self.next[t].add(slot)
                obs = ledger.current[key]
                kind = (
                    "valid_end"
                    if t == obs.valid_to
                    else "activation"
                    if t == obs.valid_from
                    else "window"
                )
                self.boundary_kind[t, slot].add(kind)
        return slot

    def evaluate(self, slot, now, trigger, incoming=()):
        start = perf_counter_ns()
        ledger = self.ledgers[slot]
        old = self.states.get(slot)
        params = self.params[slot]
        scores, counts, eligible, excluded, latest = positions(
            ledger, now, self.config, params
        )
        answer = decide(
            scores,
            counts,
            old,
            self.config,
            params["threshold"],
            latest,
            slot in self.seen_answer,
        )
        details = {}
        if self.legacy:
            answer, details = self.legacy.judge(
                slot,
                now,
                incoming[-1] if incoming else None,
                old,
                scores,
                answer,
                self.config.method,
                params["annual"],
                eligible,
            )
        value, reason, rivals, margin = answer
        # I04. Preserve prior acceptance across empty intervals.
        if old and old not in scores:
            causes = {
                excluded.get(key) for key, o in ledger.current.items() if o.value == old
            }
            if "superseded" in causes or "withdrawn_ancestor" in causes:
                self.lapse[slot] = "withdrawal"
            elif "ended" in causes and "valid_end" in self.boundary_kind.get(
                (now, slot), ()
            ):
                self.lapse[slot] = "valid_end"
            elif "window" in causes and trigger == "boundary":
                self.lapse[slot] = "window"
            else:
                self.lapse[slot] = "position_change"
        origin = self.lapse.get(slot)
        path = "unchanged"
        if value and value != old:
            path = (
                "first"
                if slot not in self.seen_answer
                else "switch"
                if old in scores
                else "reentry"
            )
            self.seen_answer.add(slot)
            self.lapse.pop(slot, None)
        elif not value:
            path = "unresolved"
        self.states[slot] = value
        discarded = []
        if not self.config.reuse:
            for o in incoming:
                if o.observation_id in eligible and o.value != value:
                    ledger.discarded.add(o.observation_id)
                    discarded.append(o.observation_id)
        record = dict(
            config=self.config.name,
            slot=slot,
            at=now,
            trigger=trigger,
            inputs=[o.observation_id for o in incoming],
            previous=old,
            value=value,
            reason=reason,
            path=path,
            entry_cause=origin,
            lost_support=bool(old and old not in scores),
            eligible=eligible,
            excluded=excluded,
            scores=scores,
            counts=counts,
            rivals=rivals,
            margin=margin,
            parameters=params,
            discarded=discarded,
            legacy=details,
        )
        record["cost_ns"] = perf_counter_ns() - start
        self.trace.append(record)
        return record

    def replay(self, stream, days):
        """One pass over sorted events. Unchanged reads are represented by the last decision."""
        iterator = iter(stream)
        pending = next(iterator, None)
        for now in days:
            while pending and pending.learned_at <= now:
                moment = pending.learned_at
                self.wake(moment)
                batch = defaultdict(list)
                while pending and pending.learned_at == moment:
                    event = pending
                    pending = next(iterator, None)
                    slot = self.ingest(event)
                    if not slot:
                        continue
                    if type(event) is Observation:
                        if self.config.atomic:
                            batch[slot].append(event)
                        else:
                            self.evaluate(slot, moment, event.observation_id, [event])
                    else:
                        if batch:
                            self.flush(batch, moment)
                        self.evaluate(slot, moment, event.update_id)
                self.flush(batch, moment)
            self.wake(now)
        require(pending is None, "events outside schedule")
        return self.trace

    def flush(self, batch, now):
        for slot, rows in batch.items():
            self.evaluate(slot, now, "batch", rows)
        batch.clear()

    def wake(self, now):
        if self.last_wake == now:
            return
        self.last_wake = now
        # I01. Drain every due boundary before a same-time observation or query.
        while self.queue and self.queue[0] <= now:
            due = heappop(self.queue)
            for slot in sorted(self.next.pop(due)):
                self.evaluate(slot, due, "boundary")
        # With only decaying positions every weight scales by the same factor.
        # A positive raw or log lead can only shrink, so no new switch is possible.
        # Recheck mixed interval/snapshot support on each calendar read.
        if self.config.temporal in ("decay", "hybrid"):
            for slot, ledger in self.ledgers.items():
                if any(o.valid_from and o.valid_to for o in ledger.current.values()):
                    self.evaluate(slot, now, "daily")


def decisions(stream, days, cache, config):
    return Resolver(config, cache).replay(stream, days)
