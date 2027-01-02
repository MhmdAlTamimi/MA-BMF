"""Write the four yearly chances of change per property. Reads the training years, never the cases or labels."""
import json
from pathlib import Path

from src.datasets.wikidata.cases import write
from src.datasets.wikidata.clean import STUDIED, lines

SEMANTIC = Path("data/semantic.json")  # saved replies of the language model
HISTORY_WEIGHT = 0.5  # fixed before any prediction, see docs/reports/wikidata-rates.md


def fraction(years):
    """Share of the known years with a change, or None without any known year."""
    return sum(years) / len(years) if years else None


def make_rates(training, semantic):
    known = {p: [int(x["changed"]) for x in training if x["property"] == p and x["changed"] not in ("", None)]
             for p in STUDIED}
    pooled = fraction([changed for years in known.values() for changed in years])
    for p, years in known.items():
        historical = fraction(years)
        yield {"property": p, "known_years": len(years), "changed_years": sum(years),
               "global": pooled, "semantic": semantic[p], "historical": historical,
               "combined": None if historical is None else
               (1 - HISTORY_WEIGHT) * semantic[p] + HISTORY_WEIGHT * historical}


def main():
    replies = json.loads(SEMANTIC.read_text(encoding="utf-8"))["replies"]
    rates = list(make_rates(lines("training"), {p: reply["score"] for p, reply in replies.items()}))
    write("rates", rates)
    print(f"Yearly chances of change for {len(rates)} properties from {sum(r['known_years'] for r in rates):,} "
          "known training years.")


if __name__ == "__main__":
    main()
