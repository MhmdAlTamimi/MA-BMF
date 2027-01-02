"""Run every method on a dataset, score it, and print the results tables."""
import csv
import random
import sys
from collections import Counter, defaultdict
from math import ceil, log
from pathlib import Path

from src.datasets.stock_flight.data import load, same
from src.resolution.evidence import MIN_CHANCE, WARM_UP, ours, ours_with_trust
from src.baselines.published import crh, truthfinder
from src.baselines.simple import latest, majority
from src.baselines.waiting import learn_speeds, with_mutability

METHODS = {
    "Latest": latest,
    "Latest+mut": with_mutability(latest),
    "Majority": majority,
    "Ours": ours,
    "Ours+mut": with_mutability(ours),
    "TruthFinder": truthfinder,
    "CRH": crh,
    "Ours+trust": ours_with_trust,
}
RANGES = ("0-20%", "20-40%", "40-60%", "60-80%", "80-100%")


def change_rates(truths):
    """How often each property's true value differs from the day before, over all days."""
    compared, changed = Counter(), Counter()
    for before, after in zip(truths, truths[1:]):
        for item in before.keys() & after.keys():
            compared[item[1]] += 1
            changed[item[1]] += not same(before[item], after[item], item[1])
    return {p: changed[p] / compared[p] for p in compared}


def score(answers, days, truths, first=WARM_UP):
    """Count right values per property and stock, and what happened on real changes and wrong reports."""
    right = defaultdict(lambda: defaultdict(list))
    changes, false_claims = [], []
    for today in range(first, len(days)):
        for item, true in truths[today].items():
            stock, p = item
            stored = answers[today].get(item)
            is_right = stored is not None and same(stored, true, p)
            right[p][stock].append(is_right)

            before = truths[today - 1].get(item)
            if before is not None and not same(before, true, p):
                changes.append(is_right)

            reported = days[today].get(item, {}).values()
            if any(not same(value, true, p) for value in reported):
                false_claims.append(not is_right and stored in reported)
    return right, changes, false_claims


def percent(results):
    return 100 * sum(results) / len(results)


def property_scores(right):
    return {p: percent([r for results in by_stock.values() for r in results]) for p, by_stock in right.items()}


def average(numbers):
    numbers = list(numbers)
    return sum(numbers) / len(numbers)


def interval(right, rounds=1000):
    """95% interval of the average over properties, from resampling stocks."""
    pick = random.Random(0)
    stocks = sorted({stock for by_stock in right.values() for stock in by_stock})
    counts = [{s: (sum(r), len(r)) for s, r in by_stock.items()} for by_stock in right.values()]
    averages = []
    for _ in range(rounds):
        sample = pick.choices(stocks, k=len(stocks))
        scores = []
        for by_stock in counts:
            found = [by_stock[s] for s in sample if s in by_stock]
            scores.append(100 * sum(r for r, _ in found) / sum(n for _, n in found))
        averages.append(average(scores))
    averages.sort()
    return averages[int(0.025 * rounds)], averages[int(0.975 * rounds)]


def main(dataset):
    days, truths = load(dataset)
    rates = change_rates(truths)
    answers = {name: list(method(days)) for name, method in METHODS.items()}
    results = {name: score(answers[name], days, truths) for name in METHODS}
    scores = {name: property_scores(right) for name, (right, _, _) in results.items()}

    print("Table 1. Right values (%), by how often a property changes")
    print(f"{'Range':10}{'Properties':>11}", *(f"{name:>11}" for name in METHODS))
    for number, label in enumerate(RANGES):
        members = [p for p, rate in rates.items() if min(int(rate * 5), 4) == number]
        if members:
            print(f"{label:10}{len(members):11}", *(f"{average(scores[m][p] for p in members):11.1f}" for m in METHODS))
    print(f"{'All':10}{len(rates):11}", *(f"{average(scores[m].values()):11.1f}" for m in METHODS))

    print("\nTable 2. How each method behaves")
    for name, (right, changes, false_claims) in results.items():
        low, high = interval(right)
        print(f"{name:11} right {average(scores[name].values()):.1f} ({low:.1f} to {high:.1f})"
              f" | real changes accepted {sum(changes)} of {len(changes)} ({percent(changes):.1f}%)"
              f" | false claims accepted {sum(false_claims)} of {len(false_claims)} ({percent(false_claims):.1f}%)")

    pairs = [(answers["Ours"][t].get(item), answers["Majority"][t].get(item))
             for t in range(WARM_UP, len(days)) for item in truths[t]]
    print(f"\nOurs differs from Majority in {sum(a != b for a, b in pairs)} of {len(pairs)} stored values")

    print("\nMutability: changes per day learned on days 1-10, and days to wait before a change is allowed")
    for p, speed in sorted(learn_speeds(days[:WARM_UP]).items(), key=lambda pair: pair[1]):
        print(f"{p:20} {speed:6.3f} {ceil(-log(1 - MIN_CHANCE) / speed) if speed else 'never allowed'}")

    path = Path("outputs/resolution") / f"{dataset}_properties.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as file:
        table = csv.writer(file)
        table.writerow(("property", "changes", *METHODS))
        for p in sorted(rates, key=rates.get):
            table.writerow((p, f"{100 * rates[p]:.1f}", *(f"{scores[m][p]:.1f}" for m in METHODS)))


if __name__ == "__main__":
    main(sys.argv[1])
