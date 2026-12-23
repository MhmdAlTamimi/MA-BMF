"""MA-BMF on Graphiti: decide whether a new value may replace the stored one.

Design: reports/ma-bmf-first-version.md. Graphiti detects conflicts and applies
its own rule in ``edge_operations._apply_temporal_invalidation``. ``hook`` runs
in its place: it lets Graphiti's rule run unchanged, then looks at what the rule
did. If a new value ended a stored value of the same fact, MA-BMF calculates the
chance that the fact has really changed by now:

* chance >= threshold: Graphiti's result stays, and the change is added to the
  fact's history;
* chance < threshold: the stored value is put back, and the new value is deleted
  from the graph after the document. It has to be deleted: Graphiti attaches a
  repeated sentence to the edge it already has, without looking for a conflict,
  so a refused value left in the graph would never be judged again.

Only the declared relation types (fact_types.py) are judged. Everything else is
left to Graphiti, including a declared fact ended by a relation with another name.

All times are document dates. Facts and decisions are kept in memory and written
out by the runner.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from graphiti_core.edges import EntityEdge

from mabmf.belief import STRENGTH, THRESHOLD, chance_of_change
from mabmf.fact_types import FACT_TYPES

ESTIMATE_SYSTEM = (
    "You estimate how often a kind of fact changes. Judge the kind of fact, not whether any particular "
    "value is correct. Give the probability that the value of a fact of this kind changes at least once "
    "within the next year, as a number between 0 and 1, and a one-sentence explanation."
)
ESTIMATE_SCHEMA = {
    "type": "object",
    "properties": {"score": {"type": "number", "minimum": 0, "maximum": 1}, "explanation": {"type": "string"}},
    "required": ["score", "explanation"],
}


def years_between(a: datetime, b: datetime) -> float:
    return (b - a).total_seconds() / (365.25 * 24 * 3600)


@dataclass
class Fact:
    """What MA-BMF knows about one fact, e.g. the CEO of VimpelCom."""

    subject: str
    predicate: str
    estimate: float            # Claude's chance of a change within one year
    explanation: str           # Claude's reason for it
    first_document: datetime
    last_change: datetime      # when the current value was accepted
    accepted_changes: int = 0
    value: str | None = None   # node uuid of the current value


class MabmfPolicy:
    def __init__(self, cli, original_rule, threshold: float = THRESHOLD, strength: float = STRENGTH):
        self.cli = cli                  # asks Claude for the estimates
        self.original = original_rule   # Graphiti's own rule
        self.threshold = threshold
        self.strength = strength
        self.facts: dict[str, Fact] = {}
        self.conflicts: list[dict] = []  # every decision, in order
        self.names: dict[str, str] = {}  # node uuid -> name
        self.episode: str = ""
        self.now: datetime | None = None
        self.refused: list[str] = []     # edges to delete after this document

    def start_episode(self, episode_id: str, published: datetime) -> None:
        self.episode, self.now, self.refused = episode_id, published, []

    @staticmethod
    def split(edge) -> tuple[str, str] | None:
        """(fact id, value node uuid) of an edge, or None if its relation type is not declared."""
        ft = FACT_TYPES.get(edge.name)
        if ft is None:
            return None
        subject, value = edge.source_node_uuid, edge.target_node_uuid
        if ft.subject_side == "target":
            subject, value = value, subject
        return f"{subject}|{edge.name}", value

    # ------------------------------------------- called by Graphiti
    def hook(self, new_edge, candidates):
        before = {c.uuid: (c.invalid_at, c.expired_at) for c in candidates}
        ended = self.original(new_edge, candidates)
        key = self.split(new_edge)
        if key is None:
            return ended
        fact_id, new_value = key
        replaced = [e for e in ended if (k := self.split(e)) and k[0] == fact_id and k[1] != new_value]
        if not replaced or new_value == self.facts[fact_id].value:
            return ended
        if self._judge(fact_id, new_edge, replaced):
            return ended
        for e in replaced:
            e.invalid_at, e.expired_at = before[e.uuid]
        self.refused.append(new_edge.uuid)
        return [e for e in ended if e not in replaced]

    def _judge(self, fact_id: str, new_edge, replaced) -> bool:
        """Decide one conflict and record it. Returns True if the new value is accepted."""
        fact = self.facts[fact_id]
        new_value = self.split(new_edge)[1]
        old_values = [self.split(e)[1] for e in replaced]
        old_value = fact.value if fact.value in old_values else old_values[0]
        observed = years_between(fact.first_document, self.now)
        elapsed = years_between(fact.last_change, self.now)
        chance, speed = chance_of_change(fact.estimate, fact.accepted_changes, observed, elapsed, self.strength)
        accept = chance >= self.threshold
        self.conflicts.append({
            "id": len(self.conflicts) + 1, "episode": self.episode, "time": self.now.isoformat(),
            "fact_id": fact_id, "subject": fact.subject,
            "old_value_uuid": old_value, "new_value_uuid": new_value,
            "old_value": self.names.get(old_value), "new_value": self.names.get(new_value),
            "belief": chance, "threshold": self.threshold, "decision": "accept_new" if accept else "keep_old",
            "inputs": {"estimate": fact.estimate, "accepted_changes": fact.accepted_changes,
                       "years_since_first_document": observed, "years_since_last_change": elapsed,
                       "strength": self.strength, "speed": speed}})
        if accept:
            fact.value, fact.last_change = new_value, self.now
            fact.accepted_changes += 1
        return accept

    # ------------------------------------------- after each document
    async def after_episode(self, res, driver) -> list[dict]:
        """Delete refused values, register facts seen for the first time, return this document's decisions."""
        if self.refused:
            await EntityEdge.delete_by_uuids(driver, self.refused)
        self.names.update({n.uuid: n.name for n in res.nodes})
        for edge in res.edges:
            key = self.split(edge)
            if key is None or edge.uuid in self.refused:
                continue
            fact_id, value = key
            if fact_id not in self.facts:
                estimate, why = await self.estimate(edge.name)
                self.facts[fact_id] = Fact(self.names.get(fact_id.split("|")[0], ""), edge.name, estimate, why,
                                           first_document=self.now, last_change=self.now)
            fact = self.facts[fact_id]
            if fact.value is None and (edge.invalid_at is None or edge.invalid_at > self.now):
                fact.value, fact.last_change = value, self.now
        mine = [c for c in self.conflicts if c["episode"] == self.episode]
        for c in mine:  # names of values first seen in this document are only known now
            c["old_value"] = c["old_value"] or self.names.get(c["old_value_uuid"])
            c["new_value"] = c["new_value"] or self.names.get(c["new_value_uuid"])
        return mine

    async def estimate(self, predicate: str) -> tuple[float, str]:
        """Claude's estimate for a kind of fact. Only the kind is shown, not the subject or the value."""
        out = await self.cli.complete(ESTIMATE_SYSTEM, f"Fact: the {FACT_TYPES[predicate].description}.",
                                      ESTIMATE_SCHEMA, tag=f"mutability:{predicate}")
        return float(out["score"]), str(out["explanation"])
