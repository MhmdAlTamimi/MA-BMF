"""Age-discounted evidence for the comparison, with optional source trust."""
from collections import Counter
from math import isclose

WARM_UP = 10  # days used to learn, not scored
MIN_CHANCE = 0.25  # a change less likely than this is refused
HALF_LIFE = 365  # snapshots until a vote counts half


def ours_with_trust(days):
    """Weight each site's latest vote by its past agreement for this property."""
    return ours(days, source_trust=True)


def ours(days, *, source_trust=False):
    """Each site has one vote: its newest report, even if it is silent today. Older votes weigh less.

    Adapted from Phase 3. Keep the latest vote per site and use W1 decay in snapshots.
    We cannot trace copies or apply the full G3 origin cap. See docs/methodology/evidence-framework.md.
    """
    newest, stored = {}, {}
    agreed, seen = Counter(), Counter()
    for today, reports in enumerate(days):
        for item, by_site in reports.items():
            votes = newest.setdefault(item, {})
            votes.update({site: (value, today) for site, value in by_site.items()})
            weights = Counter()
            for site, (value, day) in votes.items():
                weight = 0.5 ** ((today - day) / HALF_LIFE)
                if source_trust:
                    key = site, item[1]
                    # Add one match and one miss so a single miss cannot silence a site.
                    weight *= (agreed[key] + 1) / (seen[key] + 2)
                weights[value] += weight
            stored[item] = heaviest(weights, stored.get(item))
        # Finish all stocks before learning from today's actual reports.
        if source_trust:
            for item, by_site in reports.items():
                if stored[item] is None:
                    continue
                for site, value in by_site.items():
                    key = site, item[1]
                    seen[key] += 1
                    agreed[key] += value == stored[item]
        yield dict(stored)


def heaviest(weights, old):
    """On a tie, keep the old value while some site still supports it. Otherwise store nothing."""
    best = max(weights.values())
    top = [value for value, weight in weights.items() if isclose(weight, best)]
    if len(top) == 1:
        return top[0]
    return old if old in weights else None
