"""Independent decision, weighting and contextual strategies."""
from dataclasses import dataclass
from math import isclose, isfinite, log1p
from typing import Literal

EPS = 1e-12


@dataclass(frozen=True, slots=True)
class Config:
    name: str
    method: str = "lead"
    margin: str = "raw"
    threshold: float = 2
    temporal: str = "window"
    days: float = 365
    half_life: float = 365
    adaptive_window: bool = False
    adaptive_threshold: bool = False
    ranking: str = "binary"
    high: tuple[str, ...] = ()
    grouping: str = "origin"
    unknown: str = "publisher"
    masked: bool = False
    reuse: bool = True
    minimum: int = 1  # Eligible positions per value, before any origin cap.
    abstain_tie: bool = False
    missing: str = "publication"
    honor_interval: bool = True
    atomic: bool = False
    entry: str = "D0"
    half_scale: float = 1.0
    exact_expiry: bool = False
    # masked controls grouping. Older archives used it for both roles.
    mask_dependencies: bool | None = None

    @property
    def dependencies_visible(self):
        return not (
            self.masked if self.mask_dependencies is None else self.mask_dependencies
        )

    def __post_init__(self):
        for value, choices in (
            (self.method, ("lead", "latest", "retain", "w1", "annual")),
            (self.margin, ("raw", "log", "pair", "total")),
            (self.temporal, ("window", "decay", "hybrid", "lifetime")),
            (self.grouping, ("origin", "document", "root", "bounded_root")),
            (self.entry, ("D0", "D1", "D2", "D3")),
            (self.unknown, ("publisher", "exclude", "document")),
            (
                self.ranking,
                ("binary", "neutral", "noisy", "reverse", "continuous", "custom"),
            ),
            (self.missing, ("strict", "publication", "arrival")),
        ):
            if value not in choices:
                raise ValueError(value)
        if not all(
            isfinite(x) and x > 0 for x in (self.days, self.half_life, self.minimum)
        ):
            raise ValueError("positive scales required")
        if not 0 <= self.half_scale <= 1:
            raise ValueError("invalid adaptation scale")
        if not isfinite(self.threshold) or self.threshold < 0:
            raise ValueError("invalid threshold")

    def parameters(self, predicate, cache):
        p = cache["annual"][predicate]
        q = 0.5
        if self.adaptive_threshold or self.adaptive_window:
            if self.ranking == "continuous":
                q = max(0, min(1, (p - 0.01) / 0.32))
            elif self.ranking == "noisy":
                q = float(cache["noisy"][predicate] >= 0.22)
            elif self.ranking == "custom":
                q = float(predicate in self.high)
            elif self.ranking != "neutral":
                q = float(predicate in cache["high"])
                if self.ranking == "reverse":
                    q = 1 - q
        shift = 1 - 2 * q
        factor = 2**shift if self.adaptive_window else 1
        step = 0.1 if self.margin in ("pair", "total") else 1
        threshold = (
            max(0, self.threshold + step * shift)
            if self.adaptive_threshold
            else self.threshold
        )
        return dict(
            index=q,
            annual=p,
            window=self.days * factor,
            half_life=self.half_life * factor**self.half_scale,
            threshold=threshold,
        )


def weight(age, mode, window, half_life, covered=False):
    if age < 0:
        raise ValueError("future evidence")
    if covered:
        return 1.0
    if mode in ("window", "hybrid") and age >= window:
        return 0.0
    return 2 ** (-age / half_life) if mode in ("hybrid", "decay") else 1.0


def lead(a, b, total, kind):
    if kind == "log":
        return log1p(a) - log1p(b)
    if kind == "raw":
        return a - b
    denominator = a + b if kind == "pair" else total
    return (a - b) / denominator if denominator else 0.0


def decide(
    scores, counts, incumbent, config, threshold, latest=(), previously_served=False
):
    """Return a value, action reason, strongest rivals and signed margin."""
    others = {v: s for v, s in scores.items() if v != incumbent}
    best = max(others.values(), default=0)
    rivals = sorted(
        v for v, s in others.items() if isclose(s, best, abs_tol=EPS, rel_tol=EPS)
    )
    current = scores.get(incumbent, 0)
    margin = (
        lead(best, current, sum(scores.values()), config.margin) if rivals else None
    )

    def response(value, reason):
        return value, reason, rivals, margin

    if not scores:
        return response(None, "empty")
    if config.method == "latest":
        if len(latest) == 1:
            return response(next(iter(latest)), "latest")
        return response(
            incumbent if current and incumbent in latest else None, "latest_tie"
        )
    if current and config.method == "retain":
        return response(incumbent, "retain")
    if not current:
        if len(rivals) != 1:
            return response(None, "initial_tie")
        if config.entry == "D1" or (config.entry == "D3" and previously_served):
            if counts[rivals[0]] < 2:
                return response(None, "entry_support")
        if config.entry == "D2" and previously_served:
            runner = max((s for v, s in scores.items() if v != rivals[0]), default=0)
            margin = lead(best, runner, sum(scores.values()), config.margin)
            if margin <= EPS or margin + EPS < threshold:
                return response(None, "entry_margin")
        if counts[rivals[0]] < config.minimum:
            return response(None, "minimum")
        return response(rivals[0], "reinitialize" if incumbent else "initialize")
    if not rivals or best < current - EPS:
        return response(incumbent, "leader")
    if len(rivals) > 1 or isclose(best, current, abs_tol=EPS, rel_tol=EPS):
        return response(None if config.abstain_tie else incumbent, "contested")
    if (
        margin > EPS
        and margin + EPS >= threshold
        and counts[rivals[0]] >= config.minimum
    ):
        return response(rivals[0], "switch")
    return response(incumbent, "threshold")
