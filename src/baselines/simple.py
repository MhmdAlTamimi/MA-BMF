"""Recency and voting baselines."""
import random
from collections import Counter


def latest(days):
    """Believe the newest report. The data has no order within a day, so pick one site at random."""
    pick = random.Random(0)
    stored = {}
    for reports in days:
        for item, by_site in reports.items():
            stored[item] = pick.choice(list(by_site.values()))
        yield dict(stored)


def majority(days):
    """Store the value most sites report. Keep the old value on a tie."""
    stored = {}
    for reports in days:
        for item, by_site in reports.items():
            stored[item] = most_common(by_site.values(), stored.get(item))
        yield dict(stored)


def most_common(values, old):
    top = Counter(values).most_common(2)
    if len(top) == 2 and top[0][1] == top[1][1]:
        return old
    return top[0][0]
