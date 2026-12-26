"""MA-BMF: the belief that a fact has really changed since its last accepted change.

Design: reports/ma-bmf-first-version.md and NOTES.md (decision log, 2026-12-27).
Plain functions, no framework code, so every number can be checked by hand.
Times are in years.

1. Normal pace: Claude's chance that this kind of fact changes within a year,
   turned into changes per year, so it can be added to counted changes.
2. Look-back time: the time in which this kind of fact normally changes
   LOOKBACK_CHANGES times.
3. The fact's pace: the changes counted within the look-back time, plus the
   changes the normal pace expects in the part of it not watched yet, divided
   by the look-back time.
4. Belief: the chance of at least one change, at the fact's pace, in the time
   since the last accepted change.
"""

from __future__ import annotations

import math

THRESHOLD = 0.25        # the lowest belief at which a new value is accepted
LOOKBACK_CHANGES = 3    # look back over the time of this many normal changes


def normal_pace(estimate: float) -> float:
    """Changes per year for a kind of fact, from Claude's chance (0 to 1) of a change within one year."""
    estimate = min(max(estimate, 0.0), 0.999)  # 1 would mean an infinite pace
    return -math.log(1.0 - estimate)


def fact_pace(estimate: float, changes_in_lookback: int, years_watched: float,
              lookback_changes: float = LOOKBACK_CHANGES) -> dict:
    """The fact's own pace in changes per year, and the numbers it came from.

    changes_in_lookback: changes counted within the look-back time.
    years_watched: years since the first document about the fact.
    """
    normal = normal_pace(estimate)
    if normal == 0.0:  # a kind of fact that never changes
        return {"normal_pace": 0.0, "lookback_years": math.inf, "years_watched_in_lookback": max(years_watched, 0.0),
                "expected_changes_not_watched": 0.0, "fact_pace": 0.0}
    lookback = lookback_changes / normal
    watched = min(max(years_watched, 0.0), lookback)
    expected = normal * (lookback - watched)
    return {"normal_pace": normal, "lookback_years": lookback, "years_watched_in_lookback": watched,
            "expected_changes_not_watched": expected, "fact_pace": (changes_in_lookback + expected) / lookback}


def belief_of_change(pace: float, years_since_last_change: float) -> float:
    """Chance of at least one change, at ``pace`` changes per year, in the time since the last change."""
    return 1.0 - math.exp(-pace * max(years_since_last_change, 0.0))
