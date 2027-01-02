"""Rebuild everything from the raw snapshot and the saved language model answers, up to the scores and plot."""
import sys

from src.datasets.wikidata import cases, clean
from src.mutability import predictions, rates
from . import evaluation, plot
from src.datasets.wikidata.data import arguments


def main(folder, details=False):
    clean.main(folder, details)
    cases.main(details)
    rates.main()
    predictions.main()
    evaluation.main(details)
    plot.main()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(**arguments())
