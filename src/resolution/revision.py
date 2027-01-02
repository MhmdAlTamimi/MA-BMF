"""One resolver for all four conditions. They share the evidence and differ only in how they treat the stored value.

No function here receives the true values.
"""
from collections import Counter, defaultdict
from math import isclose

from .evidence import HALF_LIFE, MIN_CHANCE, WARM_UP, heaviest
from src.baselines.simple import most_common
from src.mutability.predictions import belief


def speeds(days):
    """Estimate change only between adjacent, fresh, unambiguous warm-up votes."""
    known, changed = Counter(), Counter()
    totals, changes = Counter(), Counter()
    previous = {}
    for reports in days[:WARM_UP]:
        current = {item: most_common(sites.values(), None) for item, sites in reports.items() if sites}
        for item, value in current.items():
            if value is None or previous.get(item) is None:
                continue
            known[item] += 1
            changed[item] += value != previous[item]
        previous = current
    for item, n in known.items():
        totals[item[1]] += n
        changes[item[1]] += changed[item]
    prop = {p: changes[p] / totals[p] for p in totals}
    own = {i: (changed[i] + 5 * prop[i[1]]) / (n + 5) for i, n in known.items()}
    return prop, own


def weigh(days):
    """Each day, give the votes behind every value of the items reported that day, as in ours()."""
    newest = {}
    for today, reports in enumerate(days):
        weights = {}
        for item, by_site in reports.items():
            votes = newest.setdefault(item, {})
            votes.update({site: (value, today) for site, value in by_site.items()})
            weights[item] = Counter()
            for value, day in votes.values():
                weights[item][value] += 0.5 ** ((today - day) / HALF_LIFE)
        yield weights


def evidence(votes, old, stay):
    return heaviest(votes, old)


def hard(votes, old, stay):
    """Refuse a change of the stored value while the chance that it has changed is below 25%."""
    if old is not None and 1 - stay < MIN_CHANCE:
        return old
    return heaviest(votes, old)


def soft(votes, old, stay):
    """An unsupported incumbent can win or tie for first on its bonus alone."""
    if old is not None and stay > 0:
        if old not in votes:
            best = max(votes.values())
            if stay > best or isclose(stay, best):
                return old
        else:
            votes = {**votes, old: votes[old] + stay}
    return heaviest(votes, old)


def resolve(weights, decide, chance):
    """Return every accepted version of each item as (snapshot, value), oldest first.

    chance gives an item's chance of a change per snapshot, or None when it is unknown.
    """
    versions = defaultdict(list)
    for today, by_item in enumerate(weights):
        for item, votes in by_item.items():
            history = versions[item]
            since, old = history[-1] if history else (today, None)
            m = chance(item) if today >= WARM_UP else None
            # Without an estimate, stay = 0: no votes are added and nothing is refused.
            new = decide(votes, old, 0 if m is None else belief(m, today - since))
            if not history or new != old:
                history.append((today, new))
    return versions


def conditions(days):
    """Return the versions that each condition accepts."""
    weights = list(weigh(days))
    of_property, of_item = speeds(days)

    def by_property(item):
        return of_property.get(item[1])

    def by_item(item):
        return of_item.get(item, by_property(item))

    return {
        "Evidence only": resolve(weights, evidence, by_item),
        "Hard individual": resolve(weights, hard, by_item),
        "Soft property": resolve(weights, soft, by_property),
        "Soft individual": resolve(weights, soft, by_item),
    }


def daily(versions, snapshots):
    """The values stored after each snapshot, in the form that ours() gives."""
    answers = [{} for _ in range(snapshots)]
    for item, history in versions.items():
        ends = [day for day, _ in history[1:]] + [snapshots]
        for (start, value), end in zip(history, ends):
            for stored in answers[start:end]:
                stored[item] = value
    return answers
