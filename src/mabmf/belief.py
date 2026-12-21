"""MA-BMF components 5 and 6: refined mutability and conflict belief.

Pure functions, no framework or database code, so every number can be
checked by hand. Times are in years.

Definitions used in this first version (documented starting choices, see
decisions in NOTES.md):

* Mutability = probability that the value of this kind of fact changes within
  HORIZON_YEARS (5 years). The LLM's initial estimate (component 4) is asked
  for on the same scale, so the two can be blended.
* Observed change rate: changes per year, pooled over the fact itself and the
  other facts with the same predicate (e.g. the CEOs of other companies), and
  turned into the same scale with 1 - exp(-rate * HORIZON_YEARS).
* What counts as a change (decision 2026-12-14, ``counting``):
  - "belief_stated" (default): a change a document states (a value with an end
    date, e.g. "CEO until 2014") counts 1; a conflict counts with its current
    belief, whatever the decision. Each value's period is counted once (the
    largest of these). For the fact being judged, conflicts that move away from
    its current value are left out, because that is the change being judged.
  - "accepted": only changes MA-BMF accepted count 1 (first version). This
    feeds back on itself: rejected changes are never counted, so the observed
    rate stays 0 and pulls mutability towards 0.
* ``start_count`` (comparison only): changes added to the count before any
  observation. One fixed number for every kind of fact.
* Refined mutability = (1 - a) * initial + a * observed, with a = T / (T + TAU)
  where T is the observed time (years) over the pooled facts. A short history
  gets little weight, so a short history without changes is not taken as proof
  that the fact never changes.
* Belief = sigmoid(w0 + w1*m + w2*log1p(changes) + w3*log1p(t_change) + w4*log1p(t_seen)).
  The log1p keeps counts and long gaps from dominating; it is part of the
  documented starting choice and can be changed per variant.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field

HORIZON_YEARS = 5.0
TAU_YEARS = 5.0


@dataclass(frozen=True)
class Weights:
    w0: float  # intercept
    w1: float  # refined mutability (0..1)
    w2: float  # log1p(number of past changes)
    w3: float  # log1p(years since the last change)
    w4: float  # log1p(years since the old value was last seen)
    why: str = ""


# Starting weight sets. Each is documented; none is fitted.
WEIGHT_SETS: dict[str, Weights] = {
    "W1": Weights(
        w0=-3.0, w1=5.0, w2=0.5, w3=0.25, w4=0.75,
        why=("w0=-3: with no mutability and no time evidence, a conflicting claim is most likely not a change "
             "(belief 0.05). w1=5: mutability is the main input; a fact with mutability 0.5 (e.g. a CEO) moves "
             "the belief to about 0.4 before any time evidence, a fact near 0 (place of birth) stays near 0.05. "
             "w2=0.5: each earlier change makes a new one somewhat more plausible (log scale). "
             "w3=0.25: the longer the current value has held, the more plausible a change (weak). "
             "w4=0.75: the longer the old value has gone unconfirmed, the more plausible that a change was missed "
             "(stronger than w3, as v6 2.2 argues)."),
    ),
}


@dataclass
class FactHistory:
    """What the store knows about one fact when a new claim arrives."""

    initial_mutability: float
    changes_fact: float        # past changes of this fact (see ``counting``)
    years_fact: float          # how long this fact has been observed
    changes_pred: float        # changes of other facts with the same predicate
    years_pred: float          # observed time of those other facts
    years_since_change: float  # since the last accepted change, or since first seen if none
    years_since_old_seen: float  # since the currently accepted value was last observed


def observed_mutability(h: FactHistory, start_count: float = 0.0) -> tuple[float | None, float]:
    """Observed change rate on the mutability scale, and the observed time T."""
    T = h.years_fact + h.years_pred
    if T <= 0:
        return None, 0.0
    rate = (h.changes_fact + h.changes_pred + start_count) / T
    return 1.0 - math.exp(-rate * HORIZON_YEARS), T


def refined_mutability(h: FactHistory, use_initial: bool = True, start_count: float = 0.0) -> tuple[float, dict]:
    obs, T = observed_mutability(h, start_count)
    if not use_initial:
        m = obs if obs is not None else 0.0
        return m, {"observed": obs, "observed_years": T, "blend_weight": 1.0}
    if obs is None:
        return h.initial_mutability, {"observed": None, "observed_years": 0.0, "blend_weight": 0.0}
    a = T / (T + TAU_YEARS)
    m = (1 - a) * h.initial_mutability + a * obs
    return m, {"observed": obs, "observed_years": T, "blend_weight": a}


@dataclass(frozen=True)
class BeliefConfig:
    """Which inputs a configuration uses (v6 Section 5.5)."""

    name: str
    use_refinement: bool = True      # E1: False (initial mutability only)
    use_initial: bool = True         # E5: False (no LLM estimate)
    use_changes: bool = True         # E2: False
    use_time_change: bool = True     # E2, E6: False
    use_time_seen: bool = True       # E2, E6: False
    counting: str = "belief_stated"  # or "accepted" (first version)
    start_count: float = 0.0         # comparison variant only
    description: str = ""


CONFIGS: dict[str, BeliefConfig] = {
    "E1": BeliefConfig("E1", use_refinement=False, use_changes=False, use_time_change=False, use_time_seen=False,
                       description="Initial mutability only (LLM estimate, no history)"),
    "E2": BeliefConfig("E2", use_changes=False, use_time_change=False, use_time_seen=False,
                       description="Refined mutability only, no other belief inputs"),
    "E4": BeliefConfig("E4", description="Full MABMF"),
    "E5": BeliefConfig("E5", use_initial=False, description="Full MABMF without the initial LLM estimate"),
    "E6": BeliefConfig("E6", use_time_change=False, use_time_seen=False, description="Full MABMF without the time inputs"),
    "E6a": BeliefConfig("E6a", use_time_change=False, description="Full MABMF without time since the last change"),
    "E6b": BeliefConfig("E6b", use_time_seen=False, description="Full MABMF without time since the old value was last seen"),
}


@dataclass
class Belief:
    belief: float
    inputs: dict = field(default_factory=dict)


def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))


def compute_belief(h: FactHistory, cfg: BeliefConfig, w: Weights) -> Belief:
    if cfg.use_refinement:
        m, detail = refined_mutability(h, use_initial=cfg.use_initial, start_count=cfg.start_count)
    else:
        m, detail = h.initial_mutability, {"observed": None, "observed_years": 0.0, "blend_weight": 0.0}
    n = h.changes_fact if cfg.use_changes else 0
    tc = max(h.years_since_change, 0.0) if cfg.use_time_change else 0.0
    ts = max(h.years_since_old_seen, 0.0) if cfg.use_time_seen else 0.0
    terms = {
        "intercept": w.w0,
        "mutability": w.w1 * m,
        "past_changes": w.w2 * math.log1p(n),
        "time_since_change": w.w3 * math.log1p(tc),
        "time_since_old_seen": w.w4 * math.log1p(ts),
    }
    z = sum(terms.values())
    return Belief(
        belief=sigmoid(z),
        inputs={
            "config": cfg.name, "counting": cfg.counting, "start_count": cfg.start_count, "weights": {k: v for k, v in asdict(w).items() if k != "why"},
            "initial_mutability": h.initial_mutability, "refined_mutability": m, **detail,
            "past_changes": n, "years_since_change": tc, "years_since_old_seen": ts,
            "history": asdict(h), "terms": terms, "z": z,
        },
    )
