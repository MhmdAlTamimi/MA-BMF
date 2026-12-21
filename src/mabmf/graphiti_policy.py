"""MA-BMF on Graphiti: components 4-6 in place of Graphiti's conflict rule.

Graphiti (0.32.1) handles every conflict that its LLM flags in one function,
``edge_operations._apply_temporal_invalidation(resolved_edge, candidates)``,
which closes the edge with the earlier start date ("later date wins").
``MabmfPolicy.hook`` replaces that function:

* When Graphiti flags an edge of a declared fact (subject + declared relation
  type) as contradicted by a new claim, the claim is compared with the fact's
  accepted value (v6 2.2), even if Graphiti flagged a different, not accepted
  value. It gets a belief (component 6) and a decision from the user's
  threshold. Accepting closes the old edge the same way
  Graphiti would; keeping the old value leaves the new edge in the graph and
  marks it as not accepted in the fact store. Nothing is deleted.
* Graphiti's own checks are kept: claims whose periods do not overlap are not
  conflicts, and a claim about an earlier period than the accepted value is
  closed as historical (no belief needed).
* Conflicts between edges that are not the same declared fact (e.g. "board
  named X interim CEO" vs "Y CEO_OF company") go to Graphiti's rule unchanged.

``after_episode`` records what each document observed (first value, support,
conflicting value, past period), estimates the initial mutability of new facts
(component 4) and recomputes the fact's live conflict when a later document
mentions either value (v6 2.2: "the decision can change later"). If the
decision changes, the claim that triggered it is compared with the value
accepted now. Graphiti's rule never closes a declared fact; only the belief
step does.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone

from graphiti_core.utils.datetime_utils import ensure_utc

from mabmf.belief import BeliefConfig, FactHistory, Weights, compute_belief
from mabmf.fact_types import FACT_TYPES
from mabmf.frameworks.llm import ClaudeCLI
from mabmf.store import FactStore, years_between

MUTABILITY_SYSTEM = (
    "You estimate how changeable a kind of fact is. Judge the kind of fact, not whether any particular "
    "value is correct. Give the probability that the value of a fact of this kind changes at least once "
    "within 5 years, as a number between 0 and 1, and a one-sentence explanation."
)
MUTABILITY_SCHEMA = {
    "type": "object",
    "properties": {"score": {"type": "number", "minimum": 0, "maximum": 1}, "explanation": {"type": "string"}},
    "required": ["score", "explanation"],
}


def _utc(dt):
    return ensure_utc(dt) if dt is not None else None


class MabmfPolicy:
    def __init__(self, store: FactStore, cfg: BeliefConfig, weights: Weights, threshold: float,
                 mutability_cli: ClaudeCLI, original_rule):
        self.store = store
        self.cfg = cfg
        self.w = weights
        self.threshold = threshold
        self.cli = mutability_cli
        self.original = original_rule
        self.episode: str | None = None
        self.now: datetime | None = None
        self.names: dict[str, str] = {}
        self.notes: list[dict] = []  # per-episode log of what the hook did
        # End date of each declared edge as extracted from the text, before any rule sets one.
        self.stated_end: dict[str, datetime | None] = {}
        # Accepted edges to close that were not among Graphiti's candidates (closed after the document).
        self.pending_close: list[tuple[str, datetime]] = []

    # ----------------------------------------------------------- helpers
    @staticmethod
    def split(edge) -> tuple[str, str] | None:
        ft = FACT_TYPES.get(edge.name)
        if ft is None:
            return None
        if ft.subject_side == "target":
            return edge.target_node_uuid, edge.source_node_uuid
        return edge.source_node_uuid, edge.target_node_uuid

    @staticmethod
    def fact_id(subject_uuid: str, predicate: str) -> str:
        return f"{subject_uuid}|{predicate}"

    def start_episode(self, episode_id: str, published: datetime) -> None:
        self.episode, self.now, self.notes = episode_id, published, []

    async def estimate_mutability(self, subject_name: str, predicate: str) -> tuple[float, str]:
        # Only the kind of fact is shown (decision 2026-12-14): the estimate describes the kind of
        # fact (v6 comp. 4), and an entity name lets the LLM use what it knows about that entity.
        # subject_name is kept in the signature for logging only.
        user = f"Fact: the {FACT_TYPES[predicate].description}."
        out = await self.cli.complete(MUTABILITY_SYSTEM, user, MUTABILITY_SCHEMA, tag=f"mutability:{predicate}")
        return float(out["score"]), str(out["explanation"])

    def _estimate_sync(self, subject_name, predicate):
        with concurrent.futures.ThreadPoolExecutor(1) as ex:
            return ex.submit(asyncio.run, self.estimate_mutability(subject_name, predicate)).result()

    def _history(self, fact_id: str, predicate: str, old_value_uuid: str, at: datetime,
                 exclude_conflict: int | None = None) -> FactHistory:
        nums = self.store.history_numbers(fact_id, predicate, at, counting=self.cfg.counting,
                                          current_value=old_value_uuid, exclude_conflict=exclude_conflict)
        f = self.store.fact(fact_id)
        seen = self.store.last_seen(fact_id, old_value_uuid, at)
        since_seen = years_between(seen, at) if seen else nums["years_fact"]
        return FactHistory(initial_mutability=f["initial_mutability"], years_since_old_seen=since_seen, **nums)

    # -------------------------------------------- replaces Graphiti's rule
    def hook(self, resolved_edge, invalidation_candidates):
        key = self.split(resolved_edge)
        if key is not None:
            self.stated_end.setdefault(resolved_edge.uuid, _utc(resolved_edge.invalid_at))
        same, other = [], []
        for c in invalidation_candidates:
            ck = self.split(c)
            if key and ck and c.name == resolved_edge.name and ck[0] == key[0]:
                same.append(c)
            elif ck is not None:
                # A declared fact is only ever closed by the belief step, never by Graphiti's
                # rule triggered from a different fact (e.g. "X REPLACED Y" vs "Y CEO_OF Z").
                self.notes.append({"what": "declared fact flagged by a different fact, left to MA-BMF",
                                   "old_edge": c.uuid, "new_edge": resolved_edge.uuid})
            else:
                other.append(c)
        if other:
            self.notes.append({"what": "framework rule", "new_edge": resolved_edge.uuid,
                               "candidates": [c.uuid for c in other]})
        before = (resolved_edge.invalid_at, resolved_edge.expired_at)
        invalidated = self.original(resolved_edge, other)
        if key is not None and resolved_edge.invalid_at != before[0]:
            # Graphiti's rule closed this declared edge because a different fact starts later.
            # As above, only the belief step may close a declared fact.
            resolved_edge.invalid_at, resolved_edge.expired_at = before
            self.notes.append({"what": "framework rule tried to close this declared fact, undone",
                               "new_edge": resolved_edge.uuid, "candidates": [c.uuid for c in other]})
        if not same:
            return invalidated

        subject_uuid, new_value = key
        predicate = resolved_edge.name
        fid = self.fact_id(subject_uuid, predicate)
        new_start, new_end = _utc(resolved_edge.valid_at), _utc(resolved_edge.invalid_at)
        flagged = [c for c in same if self.split(c)[1] != new_value]
        if not flagged:
            return invalidated
        acc = self.store.accepted(fid)
        # v6 2.2: a new value is compared with the currently accepted value. Graphiti's flag on any
        # edge of the same fact is the detection (components 1-3); the reference is the accepted value.
        if acc is None:
            open_ = [c for c in flagged if c.invalid_at is None]
            if not open_:
                return invalidated
            ref = open_[0]
            old_value, old_uuid = self.split(ref)[1], ref.uuid
            c_start, c_end = _utc(ref.valid_at), _utc(ref.invalid_at)
        else:
            if acc["value_uuid"] == new_value:
                self.notes.append({"what": "flagged against another value, but the claim states the accepted value",
                                   "new_edge": resolved_edge.uuid, "flagged": [c.uuid for c in flagged]})
                return invalidated
            old_value, old_uuid = acc["value_uuid"], acc["edge_uuid"]
            ref = next((c for c in same if c.uuid == old_uuid), None)
            if ref is None:
                self.notes.append({"what": "flagged value is not the accepted one, compared with the accepted value",
                                   "new_edge": resolved_edge.uuid, "flagged": [c.uuid for c in flagged],
                                   "accepted_edge": old_uuid})
                c_start, c_end = datetime.fromisoformat(acc["since"]), None
            else:
                c_start, c_end = _utc(ref.valid_at), _utc(ref.invalid_at)
            # Graphiti's check, kept: a flagged edge of the accepted value that starts later than the
            # claim makes the claim historical (e.g. a 2017 claim arriving after a 2018 confirmation).
            later = [_utc(c.valid_at) for c in same
                     if self.split(c)[1] == old_value and c.valid_at is not None and c.invalid_at is None]
            if later and (c_start is None or max(later) > c_start):
                c_start = max(later)
        # Graphiti's own check, kept: periods that do not overlap are not conflicts.
        if (c_end and new_start and c_end <= new_start) or (new_end and c_start and new_end <= c_start):
            self.notes.append({"what": "no overlap, not a conflict", "old_edge": old_uuid, "new_edge": resolved_edge.uuid})
            return invalidated
        # A claim about an earlier period than the accepted value is historical (Graphiti closes it too).
        if new_start and c_start and new_start < c_start:
            resolved_edge.invalid_at = c_start
            resolved_edge.expired_at = resolved_edge.expired_at or datetime.now(timezone.utc)
            self.notes.append({"what": "earlier period, closed as historical", "old_edge": old_uuid,
                               "new_edge": resolved_edge.uuid})
            return invalidated
        change_time = new_start or self.now
        if self._judge(fid, predicate, old_uuid, resolved_edge.uuid, old_value, new_value, change_time):
            if ref is not None:
                ref.invalid_at = resolved_edge.valid_at or self.now
                ref.expired_at = ref.expired_at or datetime.now(timezone.utc)
                invalidated.append(ref)
            else:
                self.pending_close.append((old_uuid, change_time))
        return invalidated

    def _judge(self, fid, predicate, old_uuid, new_uuid, old_value, new_value, change_time) -> bool:
        """Components 4-6 for one conflict: belief, decision, record. Returns True if the new value is accepted."""
        subject_uuid = fid.split("|")[0]
        if self.store.fact(fid) is None:  # first sighting inside this same document
            self.store.add_fact(fid, subject_uuid, self.names.get(subject_uuid), predicate, self.now)
        if self.store.fact(fid)["initial_mutability"] is None:
            score, why = self._estimate_sync(self.names.get(subject_uuid, subject_uuid), predicate)
            self.store.set_mutability(fid, score, why)
        hist = self._history(fid, predicate, old_value, self.now)
        b = compute_belief(hist, self.cfg, self.w)
        accept = b.belief >= self.threshold
        cid = self.store.add_conflict(
            fact_id=fid, episode=self.episode, time=self.now, old_edge=old_uuid, new_edge=new_uuid,
            old_value_uuid=old_value, new_value_uuid=new_value, old_value=self.names.get(old_value),
            new_value=self.names.get(new_value), belief=b.belief, threshold=self.threshold,
            decision="accept_new" if accept else "keep_old", inputs=b.inputs)
        if accept:
            self.store.add_change(fid, old_value, new_value, self.names.get(old_value), self.names.get(new_value),
                                  change_time, cid)
            self.store.set_accepted(fid, new_uuid, new_value, self.names.get(new_value), change_time)
        return accept

    # ------------------------------------------------ after each document
    async def after_episode(self, res, driver) -> None:
        self.names.update({n.uuid: n.name for n in res.nodes})
        self.store.set_names(self.names)
        await self._close_pending(driver)
        conflict_new_edges = {c["new_edge"] for c in self.store.conflicts_for_episode(self.episode)}
        for edge in res.edges:
            key = self.split(edge)
            if key is None:
                continue
            subject_uuid, value = key
            fid = self.fact_id(subject_uuid, edge.name)
            if self.store.fact(fid) is None:
                self.store.add_fact(fid, subject_uuid, self.names.get(subject_uuid), edge.name, self.now)
            if self.store.fact(fid)["initial_mutability"] is None:
                score, why = await self.estimate_mutability(self.names.get(subject_uuid, subject_uuid), edge.name)
                self.store.set_mutability(fid, score, why)

            # Only an end date the document states makes a past period, not one a rule set.
            end = self.stated_end.get(edge.uuid, _utc(edge.invalid_at))
            acc = self.store.accepted(fid)
            is_accepted_edge = acc is not None and edge.uuid == acc["edge_uuid"]
            if end is not None and end <= self.now and not is_accepted_edge and edge.uuid not in conflict_new_edges:
                kind = "past period"  # the document states a value with an end date (e.g. "CEO until 2014")
            elif acc is None:
                kind = "first value"
                self.store.set_accepted(fid, edge.uuid, value, self.names.get(value), _utc(edge.valid_at) or self.now)
            elif value == acc["value_uuid"]:
                kind = "conflict, accepted" if edge.uuid in conflict_new_edges else "support"
            elif edge.uuid in conflict_new_edges:
                kind = "conflict, not accepted"
            else:
                kind = "different value, no conflict flagged"
            self.store.observe(fid, edge.uuid, value, self.names.get(value), self.now, self.episode, kind,
                               stated_end=end if kind == "past period" else None)

            if kind in ("support", "different value, no conflict flagged"):
                await self._recompute(fid, edge, driver)
        self.store.set_names(self.names)

    async def _close_pending(self, driver) -> None:
        now = datetime.now(timezone.utc)
        for uuid, t in self.pending_close:
            await driver.execute_query(
                "MATCH ()-[e:RELATES_TO {uuid: $u}]->() SET e.invalid_at = $t, e.expired_at = $now", u=uuid, t=t, now=now)
        self.pending_close = []

    async def _recompute(self, fid: str, edge, driver) -> None:
        """A later document mentions a value of a fact with a live conflict:
        recompute that conflict's belief with the inputs known now."""
        value = self.split(edge)[1]
        lc = self.store.live_conflict(fid)
        if lc is None or lc["episode"] == self.episode or value not in (lc["old_value_uuid"], lc["new_value_uuid"]):
            return
        # Inputs as if deciding the same conflict now: the conflict's own change is left out.
        self.store.deactivate_change(lc["id"])
        f = self.store.fact(fid)
        hist = self._history(fid, f["predicate"], lc["old_value_uuid"], self.now, exclude_conflict=lc["id"])
        b = compute_belief(hist, self.cfg, self.w)
        decision = "accept_new" if b.belief >= self.threshold else "keep_old"
        record = {"episode": self.episode, "time": self.now.isoformat(), "belief": b.belief,
                  "decision": decision, "previous": lc["decision"], "inputs": b.inputs}
        if decision == "accept_new":
            self.store.db.execute("UPDATE changes SET active=1 WHERE conflict_id=?", (lc["id"],))
            self.store.db.commit()
            if lc["decision"] == "keep_old":
                self.store.add_change(fid, lc["old_value_uuid"], lc["new_value_uuid"], lc["old_value"], lc["new_value"],
                                      self.now, lc["id"])
        if decision != lc["decision"]:
            await self._apply_flip(lc, decision, driver)
        self.store.update_conflict(lc["id"], b.belief, decision, record)
        # v6 2.2: after the decision changed, the claim that triggered it is compared with the value
        # accepted now (e.g. "Altman returns" after accepting Altman -> Murati).
        acc = self.store.accepted(fid)
        if acc is not None and value != acc["value_uuid"]:
            if edge.uuid == lc["old_edge"]:
                self.notes.append({"what": "decision changed; the trigger re-mentions the old edge, not compared",
                                   "edge": edge.uuid})
                return
            start = _utc(edge.valid_at) or self.now
            self.notes.append({"what": "decision changed; triggering claim compared with the accepted value",
                               "edge": edge.uuid, "accepted_edge": acc["edge_uuid"]})
            if self._judge(fid, f["predicate"], acc["edge_uuid"], edge.uuid, acc["value_uuid"], value, start):
                self.pending_close.append((acc["edge_uuid"], start))
                await self._close_pending(driver)
                if edge.invalid_at is not None:  # reopen the claim's edge if a rule had closed it
                    await driver.execute_query(
                        "MATCH ()-[e:RELATES_TO {uuid: $u}]->() SET e.invalid_at = null, e.expired_at = null", u=edge.uuid)

    async def _apply_flip(self, lc, decision: str, driver) -> None:
        now = datetime.now(timezone.utc)
        if decision == "accept_new":
            await driver.execute_query(
                "MATCH ()-[e:RELATES_TO {uuid: $u}]->() SET e.invalid_at = $t, e.expired_at = $now",
                u=lc["old_edge"], t=self.now, now=now)
            self.store.set_accepted(lc["fact_id"], lc["new_edge"], lc["new_value_uuid"], lc["new_value"], self.now)
        else:
            await driver.execute_query(
                "MATCH ()-[e:RELATES_TO {uuid: $u}]->() SET e.invalid_at = null, e.expired_at = null", u=lc["old_edge"])
            self.store.set_accepted(lc["fact_id"], lc["old_edge"], lc["old_value_uuid"], lc["old_value"],
                                    datetime.fromisoformat(lc["time"]))
