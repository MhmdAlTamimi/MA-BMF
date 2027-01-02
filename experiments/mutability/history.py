"""Compare the entity predictions with what happened, on the cases and entity draws of the original study."""
from datetime import date

from src.datasets.wikidata.cases import write
from src.datasets.wikidata.clean import lines, load
from src.datasets.wikidata.explore import holds
from src.mutability.history import cutoff_view, make_predictions, past
from src.mutability.rates import fraction
from .evaluation import OUTCOMES, brier, differences, join

CONDITIONS = ("historical", "entity_history", "tenure", "both")
COMPARED = (("entity_history", "historical"), ("tenure", "historical"), ("both", "historical"),
            ("both", "entity_history"))


def ended_as_changed(cases, labels, entities):
    """Labels for a test of the missing ones, not for a result.

    An unknown persistence becomes a change if no recorded term of the holder can cover the target.
    """
    labels = {x["case"]: x for x in labels}
    for case in cases:
        label, target = labels[case["case"]], date.fromisoformat(case["target"])
        over = all(holds(r, target) is False for r in entities[case["property"]][case["entity"]]
                   if r.value == case["value"])
        yield {**label, "persistence": "0"} if label["persistence"] == "" and over else label


def predict():
    seen = cutoff_view(load()[0])
    own, groups = past(lines("training"), seen)
    rates = {x["property"]: x["historical"] for x in lines("rates")}
    predictions = list(make_predictions(lines("cases"), rates, own, groups, seen))
    write("entity_predictions", predictions)
    write("tenure", [{"property": p, "years_in_office": "3+" if long else "0-2", "known_years": len(changes),
                      "changed_years": sum(changes), "rate": fraction(changes)}
                     for (p, long), changes in sorted(groups.items())])
    print(f"{len(predictions):,} predictions from each entity's own past and the holder's time in office.")


def main():
    predict()
    cases, labels, predictions = lines("cases"), lines("labels"), lines("entity_predictions")
    assumed = list(ended_as_changed(cases, labels, load()[0]))
    used = {"both labels": (join(cases, labels, predictions, OUTCOMES), OUTCOMES),
            "persistence known": (join(cases, labels, predictions, OUTCOMES[:1]), OUTCOMES[:1]),
            "test, ended terms as changes": (join(cases, assumed, predictions, OUTCOMES[:1]), OUTCOMES[:1])}
    write("entity_scores", [{"used": name, "outcome": outcome, "condition": c, "cases": len(rows),
                             "brier": brier(rows, c, outcome)}
                            for name, (rows, outcomes) in used.items() for outcome in outcomes for c in CONDITIONS])
    write("entity_differences", [{"used": name, **x} for name, (rows, outcomes) in used.items()
                                 for x in differences(rows, outcomes, COMPARED)])
    both, _ = used["both labels"]
    print(f"{len(both):,} cases scored. Persistence Brier:",
          ", ".join(f"{c} {brier(both, c, 'persistence'):.3f}" for c in CONDITIONS))


if __name__ == "__main__":
    main()
