"""Experimental one-feature policies. No labels or graph dependencies."""
from copy import copy
from dataclasses import dataclass, field
from datetime import datetime

from mabmf.approach import Fact, decide, years_between
from mabmf.belief import belief_of_change, normal_pace

POLICIES = ("lookback", "initial", "confirmed", "return", "candidate", "incumbent",
            "sources", "smooth1", "smooth5", "smooth20", "quality", "effective")


@dataclass
class History:
    fact: Fact
    confirmed: datetime
    reports: list[tuple[datetime, str, str]] = field(default_factory=list)
    ended: dict[str, datetime] = field(default_factory=dict)

    @classmethod
    def start(cls, value, now, estimate):
        return cls(Fact("", "", estimate, "", now, now, value), now)

    def record(self, value, now, source, replace):
        """Call after scoring. Refused reports also enter the observation log."""
        f = self.fact
        if replace and value != f.value:
            self.ended[f.value] = now
            f.changes.append(now)
            f.value, f.last_change = value, now
        if value == f.value:
            self.confirmed = now
        self.reports.append((now, value, source))

    def score(self, policy, value, now, source="", lookback=3, quality=None, effective=None):
        f = self.fact
        elapsed = years_between(f.last_change, now)
        exposure = years_between(f.first_document, now)
        gap = years_between(self.confirmed, now)
        rate = normal_pace(f.estimate)
        recent = [(v, s) for t, v, s in self.reports
                  if t >= f.last_change and years_between(t, now) <= 1]
        prior = [s for v, s in recent if v == value]
        # The report introducing the current value is not extra corroboration.
        support = sum(t > f.last_change and v == f.value and years_between(t, now) <= 1
                      for t, v, _ in self.reports)
        independent = len(set(prior) - {"", source}) if source else 0
        age = years_between(self.ended[value], now) if value in self.ended else None
        if policy == "training_free":
            from mabmf.training_free import assess

            # Only a report after the confirmation can add new evidence.
            extra = next((v for t, v, s in reversed(self.reports)
                          if source and s and source != s and self.confirmed < t
                          and years_between(t, now) <= 1), None)
            result = assess(min(.999, f.estimate), len(f.changes),
                            years_between(f.first_document, self.confirmed), gap,
                            age is not None, extra is not None, extra == value)
            return dict(score=float(result["score"]), prior=float(result["change"]),
                        factor=float(result["evidence"]), support=float(result["support"]),
                        opposition=float(result["opposition"]), gap=gap, age=age,
                        changes=len(f.changes), elapsed=elapsed, pace=None)
        factor = 1.
        if policy == "lookback":
            shadow = copy(f)
            shadow.changes = f.changes.copy()
            out = decide(shadow, value, now, lookback_changes=lookback)
            rate = out["inputs"]["fact_pace"]
            p = out["belief"]
        else:
            if policy.startswith("smooth"):
                k = int(policy[6:])
                rate = (k * rate + len(f.changes)) / (k + exposure)
            elif policy == "return" and age is not None:
                factor = 1 / (1 + 3 / (1 + age))
            elif policy == "candidate":
                factor = 2 ** min(3, len(prior))
            elif policy == "incumbent":
                factor = .5 ** min(3, support)
            elif policy == "sources":
                factor = 2 ** min(3, independent)
            elif policy == "quality" and quality is not None:
                factor = quality / (1 - quality)
            elif policy == "effective" and effective is not None:
                factor = 4 if f.last_change < effective <= now else .25
            elif policy not in POLICIES:
                raise ValueError(policy)
            p = belief_of_change(rate, gap if policy == "confirmed" else elapsed)
        score = p * factor / (1 - p + p * factor)
        return dict(score=score, prior=p, factor=factor, pace=rate, elapsed=elapsed,
                    gap=gap, exposure=exposure, changes=len(f.changes), age=age,
                    candidate=len(prior), incumbent=support, independent=independent)
