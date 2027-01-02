"""Count how often a bonus of at most one vote could change a decision. Scores nothing."""
import sys
from collections import Counter

from src.resolution.evidence import WARM_UP
from src.mutability.predictions import belief
from src.datasets.stock_flight.scenarios import datasets
from src.resolution.revision import conditions, daily, speeds, weigh


def replacements(versions, weights):
    """Each replacement after the warm-up: the item, its lead in votes and the age of the replaced value."""
    for item, history in versions.items():
        for (since, old), (today, new) in zip(history, history[1:]):
            if today >= WARM_UP and old is not None and new is not None:
                votes = weights[today][item]
                yield item, votes[new] - votes[old], today - since


def main(details):
    for name, days, truths in datasets():
        of_property, of_item = speeds(days)
        versions = conditions(days)
        answers = {condition: daily(versions[condition], len(days)) for condition in versions}
        # The true values only say which answers are scored.
        scored = [(t, item) for t in range(WARM_UP, len(days)) for item in truths[t]]

        def differ(a, b):
            return Counter(item[1] for t, item in scored if answers[a][t].get(item) != answers[b][t].get(item))

        found = list(replacements(versions["Evidence only"], list(weigh(days))))
        close = sum(lead < 1 for _, lead, _ in found)
        within = sum(lead <= belief(of_item.get(item, of_property.get(item[1], 1)), age)
                     for item, lead, age in found)
        changed = differ("Evidence only", "Soft individual")
        print(f"{name}: {len(found)} replacements, {close} led by less than one vote, {within} by at most the bonus."
              f" The bonus changes {changed.total()} of {len(scored)} scored answers."
              f" Property and individual bonus differ on {differ('Soft property', 'Soft individual').total()}.")
        if details:
            total = Counter(item[1] for _, item in scored)
            for p, n in changed.most_common():
                print(f"  {p:20} {n:4} of {total[p]}")
            most = 100 * sum(n / total[p] for p, n in changed.items()) / len(total)
            print(f"  Accuracy can move by at most {most:.1f} points")


if __name__ == "__main__":
    main("--details" in sys.argv)
