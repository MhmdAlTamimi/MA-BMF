"""Structured diagnostics using the two historical score definitions."""
from math import exp, log
from collections import defaultdict
from src.mabmf.belief import FactHistory, compute_belief, CONFIGS, WEIGHT_SETS
from .ledger import clock

FIVE_YEAR = {
    "P36": 0.02,
    "P19": 0.02,
    "P35": 0.60,
    "P169": 0.60,
    "P488": 0.65,
    "P6": 0.72,
    "P286": 0.85,
}


def annual_score(p, n, exposure, elapsed):
    p = min(max(0, p), 0.999)
    if not p:
        return 0.0
    speed = (1 + n) / (1 / (-log(1 - p)) + max(0, exposure))
    return 1 - exp(-speed * max(0, elapsed))


def years(a, b):
    return max(0, (clock(b) - clock(a)).total_seconds() / 86400 / 365.25)


class History:
    def __init__(self):
        self.first = {}
        self.last = {}
        self.last_seen = {}
        self.changes = defaultdict(int)
        self.credits = defaultdict(dict)
        self.live = {}

    def judge(
        self, slot, now, observation, previous, scores, base, method, p, eligible
    ):
        """Use the public ingestion prefix, including same-predicate slots for W1."""
        pred = slot.split("|")[1]
        self.first.setdefault(slot, now)
        self.last.setdefault(slot, now)
        details = {}
        chosen, reason, rivals, margin = base
        if observation is not None and observation.observation_id in eligible:
            new = observation.value
            date = observation.published_at or now
            if previous in scores and new != previous:
                exposure = years(self.first[slot], date)
                elapsed = years(self.last[slot], date)
                if method == "annual":
                    score = annual_score(p, self.changes[slot], exposure, elapsed)
                    threshold = 0.25
                    details = dict(
                        exposure=exposure, elapsed=elapsed, accepted=self.changes[slot]
                    )
                else:
                    others = [
                        s for s in self.first if s != slot and s.endswith("|" + pred)
                    ]
                    own = sum(v for k, v in self.credits[slot].items() if k != previous)
                    history = FactHistory(
                        FIVE_YEAR[pred],
                        own,
                        exposure,
                        sum(sum(self.credits[s].values()) for s in others),
                        sum(years(self.first[s], date) for s in others),
                        elapsed,
                        years(
                            self.last_seen.get((slot, previous), self.first[slot]), date
                        ),
                    )
                    result = compute_belief(history, CONFIGS["E4"], WEIGHT_SETS["W1"])
                    score = result.belief
                    details = result.inputs
                    threshold = 0.5
                    self.credits[slot][previous] = max(
                        self.credits[slot].get(previous, 0), score
                    )
                chosen = new if score >= threshold else previous
                reason = "legacy_accept" if chosen != previous else "legacy_veto"
                rivals = [new]
                margin = score - threshold
                details.update(score=score, threshold=threshold)
            elif previous in scores:
                chosen = previous
                reason = "confirmation"
            self.last_seen[slot, new] = date
        elif previous in scores:
            chosen = previous
            reason = "legacy_hold"
        if chosen and chosen != previous:
            if previous:
                self.changes[slot] += 1
            self.last[slot] = observation.published_at or now if observation else now
        return (chosen, reason, rivals, margin), details
