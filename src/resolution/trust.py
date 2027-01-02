"""Learn agreement weights independently of the persistence bonus."""
from collections import Counter

from .evidence import HALF_LIFE, heaviest


def weigh_with_trust(days):
    """Like weigh(), but each vote also counts by how often its site agreed before, as in ours_with_trust().

    Agreement is measured against the answers without the bonus, so the bonus cannot change later weights.
    """
    newest, stored = {}, {}
    agreed, seen = Counter(), Counter()
    for today, reports in enumerate(days):
        weights = {}
        for item, by_site in reports.items():
            votes = newest.setdefault(item, {})
            votes.update({site: (value, today) for site, value in by_site.items()})
            weights[item] = Counter()
            for site, (value, day) in votes.items():
                key = site, item[1]
                trust = (agreed[key] + 1) / (seen[key] + 2)
                weights[item][value] += 0.5 ** ((today - day) / HALF_LIFE) * trust
            stored[item] = heaviest(weights[item], stored.get(item))
        # Learn only after every item of the day is decided.
        for item, by_site in reports.items():
            if stored[item] is not None:
                for site, value in by_site.items():
                    seen[site, item[1]] += 1
                    agreed[site, item[1]] += value == stored[item]
        yield weights
