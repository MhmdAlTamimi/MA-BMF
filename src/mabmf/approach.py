"""MA-BMF's decision on one fact, without Graphiti or Claude.

This is the approach as one block: what MA-BMF knows about a fact (``Fact``) and
how it decides whether a new value may replace the stored one (``decide``).
The real run uses it through graphiti_policy.py; the simulator (simulator/) uses
it directly. The calculation is in belief.py.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from mabmf.belief import LOOKBACK_CHANGES, THRESHOLD, belief_of_change, fact_pace, normal_pace


def years_between(a: datetime, b: datetime) -> float:
    return (b - a).total_seconds() / (365.25 * 24 * 3600)


@dataclass
class Fact:
    """What MA-BMF knows about one fact, e.g. the CEO of VimpelCom."""

    subject: str
    predicate: str
    estimate: float            # Claude's chance that this kind of fact changes within one year
    explanation: str           # Claude's reason for it
    first_document: datetime   # date of the first document about the fact
    last_change: datetime      # date of the document whose value is current
    value: str | None = None   # the current value
    changes: list[datetime] = field(default_factory=list)  # dates of the changes MA-BMF accepted


def decide(fact: Fact, new_value: str, now: datetime, threshold: float = THRESHOLD,
           lookback_changes: float = LOOKBACK_CHANGES) -> dict:
    """Decide whether ``new_value`` replaces the fact's current value at time ``now``.

    Updates ``fact`` when the new value is accepted, and returns the decision with
    the numbers it was based on (the state before the decision).
    """
    watched = years_between(fact.first_document, now)
    normal = normal_pace(fact.estimate)
    lookback = lookback_changes / normal if normal > 0 else float("inf")
    # changes MA-BMF accepted within the look-back time
    counted = sum(1 for d in fact.changes if 0 <= years_between(d, now) < lookback)
    pace = fact_pace(fact.estimate, counted, watched, lookback_changes)
    elapsed = years_between(fact.last_change, now)
    belief = belief_of_change(pace["fact_pace"], elapsed)
    accept = belief >= threshold
    out = {"belief": belief, "threshold": threshold, "decision": "accept_new" if accept else "keep_old",
           "inputs": {"estimate": fact.estimate, "years_watched": watched, "changes_in_lookback": counted,
                      "years_since_last_change": elapsed, **pace}}
    if accept:
        fact.value, fact.last_change = new_value, now
        fact.changes.append(now)
    return out
