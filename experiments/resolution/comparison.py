"""Recreate the cross-method table and count losses by the state at acceptance."""
from collections import Counter
from statistics import mean

from src.datasets.stock_flight.data import same
from .benchmark import METHODS
from src.datasets.stock_flight.scenarios import datasets
from src.resolution.revision import daily
from .evaluation import check, property_accuracy, write
from .trust import BOTH, TRUST, trust_conditions


def losses(versions, before, after, truths):
    # Count scored answers. One bad decision may persist for several snapshots.
    counts = Counter()
    for (t, item), correct in before.items():
        if not correct or after[t, item]:
            continue
        start, stored = next(pair for pair in reversed(versions[item]) if pair[0] <= t)
        original = truths[start].get(item)
        if original is None or stored is None:
            counts["unknown"] += 1
        elif same(stored, original, item[1]):
            counts["initially_right"] += 1
        else:
            counts["initially_wrong"] += 1
    return counts


def main():
    scores, breakdown = [], []
    for name, days, truths in datasets():
        row = {"dataset": name}
        for method, run in METHODS.items():
            right = check(list(run(days)), truths)
            row[method] = mean(property_accuracy(right).values())
        scores.append(row)
        print(name, " ".join(f"{key} {row[key]:.2f}" for key in METHODS))
        versions = trust_conditions(days)
        outcomes = {k: check(daily(v, len(days)), truths) for k, v in versions.items()}
        for base, augmented in (("Evidence only", "Evidence + soft"), (TRUST, BOTH)):
            counts = losses(versions[augmented], outcomes[base], outcomes[augmented], truths)
            breakdown.append({"dataset": name, "baseline": base,
                              **{k: counts[k] for k in ("initially_right", "initially_wrong", "unknown")}})
    write("baselines", scores)
    write("losses", breakdown)


if __name__ == "__main__":
    main()
