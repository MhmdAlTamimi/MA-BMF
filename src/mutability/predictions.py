"""Predict how likely the holder of each case is to stay. Reads the cases and rates, never the labels."""
from src.datasets.wikidata.cases import write
from src.datasets.wikidata.clean import lines

CONDITIONS = ("global", "semantic", "historical", "combined")


def belief(m, t):
    """B(m, t): the chance of no change in t years, if m is the chance of a change in one year."""
    return (1 - m) ** t


def make_predictions(cases, rates):
    """One line per case and condition. Only the property and the years make a difference."""
    rates = {rate["property"]: rate for rate in rates}
    for case in cases:
        for condition in CONDITIONS:
            m, t = float(rates[case["property"]][condition]), int(case["years"])
            yield {"case": case["case"], "condition": condition, "m": m, "t": t, "B": belief(m, t)}


def main():
    cases = lines("cases")
    predictions = list(make_predictions(cases, lines("rates")))
    write("predictions", predictions)
    print(f"{len(predictions):,} predictions for {len(cases):,} cases.")


if __name__ == "__main__":
    main()
