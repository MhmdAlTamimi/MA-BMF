"""Compare the predictions with what happened. The only step that reads the labels."""
import random
from collections import defaultdict
from statistics import mean, quantiles

from src.datasets.wikidata.cases import write
from src.datasets.wikidata.clean import STUDIED, lines
from src.datasets.wikidata.data import PROPERTIES, arguments
from src.datasets.wikidata.explore import HORIZONS
from src.formatting import table
from src.mutability.predictions import CONDITIONS

OUTCOMES = ("persistence", "validity")
COMPARED = (("semantic", "global"), ("historical", "global"), ("combined", "semantic"), ("combined", "historical"))
SAMPLES, SEED = 2000, 42


def join(cases, labels, predictions, outcomes):
    """The cases with these outcomes known, each with its outcomes and four predictions."""
    labels = {x["case"]: x for x in labels}
    beliefs = defaultdict(dict)
    for x in predictions:
        beliefs[x["case"]][x["condition"]] = float(x["B"])
    return [{"entity": c["entity"], "property": c["property"], "years": int(c["years"]),
             **{outcome: int(labels[c["case"]][outcome]) for outcome in outcomes}, **beliefs[c["case"]]}
            for c in cases if all(labels[c["case"]][outcome] not in ("", None) for outcome in outcomes)]


def brier(rows, condition, outcome):
    """Mean squared difference between the prediction and the 0/1 outcome."""
    return mean((r[condition] - r[outcome]) ** 2 for r in rows)


def bins(rows, condition, outcome):
    """Ten equal-width bins as {bin: (cases, mean prediction, share of ones)}, without the empty ones."""
    found = defaultdict(list)
    for r in rows:
        found[min(int(r[condition] * 10), 9)].append(r)
    return {i: (len(rs), mean(r[condition] for r in rs), mean(r[outcome] for r in rs))
            for i, rs in sorted(found.items())}


def ece(rows, condition, outcome):
    """Gap between the mean prediction and the share of ones in each bin, weighted by its cases."""
    gaps = (n * abs(predicted - share) for n, predicted, share in bins(rows, condition, outcome).values())
    return sum(gaps) / len(rows)


def score(rows, outcomes):
    """One line per property, years, outcome and condition, and for all of them together."""
    for p in ("all", *STUDIED):
        for years in ("all", *HORIZONS):
            found = [r for r in rows if p in ("all", r["property"]) and years in ("all", r["years"])]
            for outcome in outcomes:
                for condition in CONDITIONS:
                    yield {"property": p, "years": years, "outcome": outcome, "condition": condition,
                           "cases": len(found), "entities": len({r["entity"] for r in found}),
                           "ones": sum(r[outcome] for r in found),
                           "brier": brier(found, condition, outcome), "ece": ece(found, condition, outcome)}


def differences(rows, outcomes, compared=COMPARED):
    """Brier differences with 95% intervals. Whole entities are drawn, the same ones for every comparison."""
    pairs = [(outcome, a, b) for outcome in outcomes for a, b in compared]
    sums = defaultdict(lambda: [0] * (1 + len(pairs)))  # per entity: its cases, then each summed difference
    for r in rows:
        mine = sums[r["entity"]]
        mine[0] += 1
        for i, (outcome, a, b) in enumerate(pairs, 1):
            mine[i] += (r[a] - r[outcome]) ** 2 - (r[b] - r[outcome]) ** 2
    counts, *columns = zip(*sums.values())
    drawn = [[] for _ in pairs]
    pick = random.Random(SEED)
    for _ in range(SAMPLES):
        sample = pick.choices(range(len(counts)), k=len(counts))
        size = sum(counts[i] for i in sample)
        for values, column in zip(drawn, columns):
            values.append(sum(column[i] for i in sample) / size)
    for (outcome, a, b), column, values in zip(pairs, columns, drawn):
        cuts = quantiles(values, n=40, method="inclusive")  # every 2.5%
        yield {"outcome": outcome, "comparison": f"{a} - {b}", "difference": sum(column) / len(rows),
               "low": cuts[0], "high": cuts[-1]}


def report(scores, compared):
    found = {(x["used"], x["property"], x["years"], x["outcome"], x["condition"]): x for x in scores}

    def cells(used, p, years, *wanted):
        return [f"{found[used, p, years, outcome, c][name]:.3f}" for c, outcome, name in wanted]

    table("All cases with both labels", ["Condition", "Persistence Brier", "Validity Brier", "Persistence ECE",
                                         "Validity ECE"],
          [[c, *cells("both labels", "all", "all", *((c, o, name) for name in ("brier", "ece") for o in OUTCOMES))]
           for c in CONDITIONS])
    table("All cases with persistence known", ["Condition", "Persistence Brier", "Persistence ECE"],
          [[c, *cells("persistence known", "all", "all", *((c, "persistence", name) for name in ("brier", "ece")))]
           for c in CONDITIONS])
    table("Brier differences", ["Cases", "Outcome", "Comparison", "Difference", "95% interval"],
          [[x["used"], x["outcome"], x["comparison"], f"{x['difference']:+.4f}", f"{x['low']:+.4f} to {x['high']:+.4f}"]
           for x in compared])
    rows = []
    for p in ("all", *STUDIED):
        for years in ("all", *HORIZONS):
            stayed, valid = (found["both labels", p, years, outcome, "global"] for outcome in OUTCOMES)
            rows.append([PROPERTIES.get(p, p), str(years), stayed["entities"], stayed["cases"],
                         f"{stayed['ones'] / stayed['cases']:.3f}", valid["ones"] - stayed["ones"],
                         *cells("both labels", p, years, *((c, "persistence", "brier") for c in CONDITIONS))])
    table("Persistence Brier by property and years", ["Property", "Years", "Entities", "Cases", "Stayed", "Returned",
                                                      *CONDITIONS], rows)


def main(details=False):
    data = lines("cases"), lines("labels"), lines("predictions")
    both = join(*data, OUTCOMES)
    used = {"both labels": (both, OUTCOMES), "persistence known": (join(*data, OUTCOMES[:1]), OUTCOMES[:1])}
    scores = [{"used": name, **x} for name, group in used.items() for x in score(*group)]
    compared = [{"used": name, **x} for name, group in used.items() for x in differences(*group)]
    write("scores", scores)
    write("differences", compared)
    write("bins", [{"outcome": outcome, "condition": c, "bin": i / 10,
                    "cases": n, "predicted": predicted, "share": share}
                   for outcome in OUTCOMES for c in CONDITIONS
                   for i, (n, predicted, share) in bins(both, c, outcome).items()])
    print(f"{len(both):,} cases scored. Persistence Brier:",
          ", ".join(f"{c} {brier(both, c, 'persistence'):.3f}" for c in CONDITIONS))
    if details:
        report(scores, compared)


if __name__ == "__main__":
    main(**arguments(snapshot=False))
