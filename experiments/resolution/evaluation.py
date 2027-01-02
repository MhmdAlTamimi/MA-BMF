"""Score the four conditions. The only step that compares their answers with the true values."""
import csv
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, quantiles

from src.datasets.stock_flight.data import same
from src.resolution.evidence import WARM_UP
from src.formatting import table
from src.datasets.stock_flight.scenarios import datasets
from src.resolution.revision import conditions, daily

OUT = Path("outputs/resolution")
COMPARED = (("Soft individual", "Evidence only"), ("Soft individual", "Hard individual"),
            ("Soft individual", "Soft property"), ("Soft property", "Evidence only"))
SAMPLES, SEED = 2000, 42


def check(answers, truths):
    """Say for each snapshot after the warm-up and each item with a true value if the stored value is right."""
    return {(t, item): answers[t].get(item) is not None and same(answers[t][item], true, item[1])
            for t in range(WARM_UP, len(truths)) for item, true in truths[t].items()}


def real_changes(truths):
    """The scored snapshots and items whose true value differs from the snapshot before."""
    return [(t, item) for t in range(WARM_UP, len(truths)) for item, true in truths[t].items()
            if item in truths[t - 1] and not same(truths[t - 1][item], true, item[1])]


def recoveries(right):
    """For each wrong answer whose item is scored again at the next snapshot: is that next answer right?"""
    return [right[t + 1, item] for (t, item), ok in right.items() if not ok and (t + 1, item) in right]


def property_accuracy(right):
    found = defaultdict(list)
    for (_, item), ok in right.items():
        found[item[1]].append(ok)
    return {p: 100 * mean(oks) for p, oks in found.items()}


def score(rights, changes, baseline="Evidence only"):
    """One line per condition. Errors prevented and answers lost are counted against the baseline."""
    before = rights[baseline]
    for condition, right in rights.items():
        next_answers = recoveries(right)
        yield {"condition": condition, "answers": len(right), "right": sum(right.values()),
               "accuracy": mean(property_accuracy(right).values()),
               "changes": len(changes), "changes_right": sum(right[key] for key in changes),
               "prevented": sum(right[key] and not before[key] for key in right),
               "lost": sum(before[key] and not right[key] for key in right),
               "wrong_before": len(next_answers), "recovered": sum(next_answers)}


def differences(rights, compared=COMPARED):
    """Accuracy differences in points, with 95% intervals. Every comparison uses the same draws of whole entities."""
    totals = defaultdict(Counter)  # {(property, condition): {entity: right answers}}, and the number of answers
    for condition, right in rights.items():
        for (_, (entity, p)), ok in right.items():
            totals[p, condition][entity] += ok
    for _, (entity, p) in rights["Evidence only"]:
        totals[p, "answers"][entity] += 1
    properties = {p for p, _ in totals}

    def compare(drawn):
        size = {key: sum(n * found[entity] for entity, n in drawn.items()) for key, found in totals.items()}
        accuracy = {c: 100 * mean(size[p, c] / size[p, "answers"] for p in properties) for c in rights}
        return [accuracy[a] - accuracy[b] for a, b in compared]

    entities = sorted({entity for _, (entity, _) in rights["Evidence only"]})
    pick = random.Random(SEED)
    samples = zip(*(compare(Counter(pick.choices(entities, k=len(entities)))) for _ in range(SAMPLES)))
    for (a, b), difference, values in zip(compared, compare(Counter(entities)), samples):
        cuts = quantiles(values, n=40, method="inclusive")  # every 2.5%
        yield {"comparison": f"{a} - {b}", "difference": difference, "low": cuts[0], "high": cuts[-1]}


def write(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"{name}.csv", "w", newline="") as file:
        out = csv.DictWriter(file, rows[0])
        out.writeheader()
        out.writerows(rows)


def report(name, scores, compared, properties):
    def share(x, part, whole):
        return f"{x[part]:,} of {x[whole]:,} ({x[part] / x[whole]:.1%})"

    table(name, ["Method", "Accuracy", "Real changes right", "Errors prevented", "Right answers lost", "Recovery"],
          [[x["condition"], f"{x['accuracy']:.2f}%", share(x, "changes_right", "changes"), x["prevented"], x["lost"],
            share(x, "recovered", "wrong_before")] for x in scores])
    table(f"{name}, accuracy differences in points", ["Comparison", "Difference", "95% interval"],
          [[x["comparison"], f"{x['difference']:+.2f}", f"{x['low']:+.2f} to {x['high']:+.2f}"] for x in compared])
    table(f"{name}, accuracy by property", ["Property", "Answers", *(x["condition"] for x in scores)],
          [[x["property"], x["answers"], *(f"{x[s['condition']]:.2f}" for s in scores)] for x in properties])


def main(details):
    results = defaultdict(list)
    for name, days, truths in datasets():
        rights = {condition: check(daily(versions, len(days)), truths)
                  for condition, versions in conditions(days).items()}
        scores = list(score(rights, real_changes(truths)))
        compared = list(differences(rights))
        answers = Counter(item[1] for _, item in rights["Evidence only"])
        accuracy = {condition: property_accuracy(right) for condition, right in rights.items()}
        properties = [{"property": p, "answers": n, **{c: accuracy[c][p] for c in rights}} for p, n in answers.items()]
        for key, rows in (("scores", scores), ("differences", compared), ("properties", properties)):
            results[key] += [{"dataset": name, **row} for row in rows]
        print(f"{name}:", ", ".join(f"{x['condition']} {x['accuracy']:.2f}%" for x in scores))
        if details:
            report(name, scores, compared, properties)
    for key, rows in results.items():
        write(key, rows)


if __name__ == "__main__":
    main("--details" in sys.argv)
