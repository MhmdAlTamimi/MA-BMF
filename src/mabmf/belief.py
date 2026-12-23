"""MA-BMF: the chance that a fact has really changed by now.

Design: reports/ma-bmf-first-version.md. Plain functions, no framework code, so
every number can be checked by hand. Times are in years.

The speed of a fact is its expected number of changes per year. It starts at
Claude's estimate and moves to the fact's own history as the history grows.
"""

from __future__ import annotations

import math

THRESHOLD = 0.25  # the lowest chance at which a new value is accepted
STRENGTH = 1.0    # Claude's estimate counts as much as this many changes of history


def chance_of_change(estimate: float, accepted_changes: int, years_since_first_document: float,
                     years_since_last_change: float, strength: float = STRENGTH) -> tuple[float, float]:
    """Return (chance that the fact has changed since the last accepted change, speed per year).

    estimate: Claude's chance, 0 to 1, that this kind of fact changes within one year.
    years_since_last_change: since the current value was accepted.
    """
    estimate = min(max(estimate, 0.0), 0.999)  # 1 would mean an infinite speed
    if estimate == 0.0:
        return 0.0, 0.0  # a kind of fact that never changes
    estimated_speed = -math.log(1.0 - estimate)
    observed = max(years_since_first_document, 0.0)
    speed = (strength + accepted_changes) / (strength / estimated_speed + observed)
    return 1.0 - math.exp(-speed * max(years_since_last_change, 0.0)), speed
