"""TruthFinder and CRH as adapted for the snapshot benchmark."""
from collections import Counter
from math import exp, hypot, log
from statistics import pstdev

from src.datasets.stock_flight.data import CONTINUOUS

MIN_LOSS = 0.0001  # Avoid infinite weight for a site with no errors.


def truthfinder(days):
    """Believe the sites that are usually right (Yin, Han and Yu, KDD 2007). Each day on its own.

    Left out: the step where similar values support each other.
    Keeps 1 - trust instead of trust, because trust gets so close to 1 that it would be rounded to 1.
    """
    stored = {}
    for reports in days:
        if not reports:
            yield dict(stored)
            continue
        doubt = {site: 0.1 for by_site in reports.values() for site in by_site}
        similarity = 0
        while 1 - similarity > 0.00001:
            support = {}
            for item, by_site in reports.items():
                support[item] = Counter()
                for site, value in by_site.items():
                    support[item][value] -= log(doubt[site])
            # Keep the exponential finite and the next round's log defined.
            new = mean_per_site((site, 1 / (1 + exp(min(700, 0.3 * support[item][value]))))
                                for item, by_site in reports.items() for site, value in by_site.items())
            similarity = cosine([1 - doubt[site] for site in doubt], [1 - new[site] for site in doubt])
            doubt = new
        stored.update({item: max(values, key=values.get) for item, values in support.items()})
        yield dict(stored)


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b)) / (hypot(*a) * hypot(*b))


def crh(days):
    """Give sites close to the chosen values more weight, then choose again (Li et al., SIGMOD 2014).

    Each day on its own, starting from the majority value or the median.
    """
    stored = {}
    for reports in days:
        weight = {site: 1 for by_site in reports.values() for site in by_site}
        chosen, old = choose(reports, weight), None
        while chosen != old:
            loss = mean_per_site(pair for item, by_site in reports.items()
                                 for pair in losses(item, by_site, chosen[item]))
            worst = max(loss.values(), default=0)
            if worst <= MIN_LOSS:
                break
            weight = {site: -log(max(x, MIN_LOSS) / worst) for site, x in loss.items()}
            chosen, old = choose(reports, weight), chosen
        stored.update(chosen)
        yield dict(stored)


def choose(reports, weight):
    """Weighted median for continuous properties, weighted vote for the others."""
    chosen = {}
    for item, by_site in reports.items():
        votes = Counter()
        for site, value in by_site.items():
            votes[value] += weight[site]
        if item[1] in CONTINUOUS:
            half, below = sum(votes.values()) / 2, 0
            for value in sorted(votes):
                below += votes[value]
                if below >= half:
                    break
            chosen[item] = value
        else:
            chosen[item] = max(votes, key=votes.get)
    return chosen


def losses(item, by_site, chosen):
    """How far each site is from the chosen value: in standard deviations, or 0 or 1."""
    spread = pstdev(by_site.values()) if item[1] in CONTINUOUS else 0
    for site, value in by_site.items():
        yield site, abs(value - chosen) / spread if spread else float(value != chosen)


def mean_per_site(pairs):
    total, count = Counter(), Counter()
    for site, x in pairs:
        total[site] += x
        count[site] += 1
    return {site: total[site] / count[site] for site in total}
