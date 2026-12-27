"""Reconstruct the fresh comparison panel and export readable examples."""
import argparse
import csv
from pathlib import Path

import numpy as np

from compare_baselines import FRESH
from phase3 import replay
from phase3_data import YEARS, simulate

OUT = Path(__file__).resolve().parents[1] / "results" / "synthetic-audit"


def audit(panel):
    p = panel
    observed = p.observed
    before = np.ones_like(p.truth)
    for t in range(1, len(before)):
        before[t] = np.where(observed[t-1], p.truth[t-1], before[t-1])
    changed = np.zeros_like(observed)
    changed[1:] = p.truth[1:] != p.truth[:-1]
    conflicts = observed & (before != p.claim)
    correct = p.claim == p.truth
    stale = observed & ~correct & (p.claim <= YEARS + 1)
    fake = observed & ~correct & ~stale
    # Cross-check against the scoring implementation instead of assuming all errors clash.
    i, _, target, years = replay(p)
    ti, ii = np.nonzero(conflicts)
    np.testing.assert_array_equal(ii, i)
    np.testing.assert_array_equal(ti, years)
    np.testing.assert_array_equal(target, correct[conflicts])
    counts = dict(entities=observed.shape[1], opportunities=observed[1:].size,
                  transitions=changed.sum(), hidden_transitions=(changed & ~observed).sum(),
                  observed=observed.sum(), earlier=(observed & (p.provenance > 0)).sum(),
                  copies=(observed & (p.provenance == 2)).sum(),
                  correct_final=(observed & correct).sum(), stale_final=stale.sum(),
                  invented_final=fake.sum(), matches=(observed & ~conflicts).sum(),
                  conflicts=conflicts.sum(), true_conflicts=target.sum(),
                  stale_conflicts=(stale & conflicts).sum(), invented_conflicts=(fake & conflicts).sum(),
                  false_matches=(observed & ~conflicts & ~correct).sum())
    return counts, before, changed, conflicts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="Export all 2.7 million annual rows")
    args = parser.parse_args()
    panel = simulate(FRESH)
    counts, before, changed, conflicts = audit(panel)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT/"counts.csv").open("w", newline="", encoding="utf8") as f:
        csv.writer(f).writerows(counts.items())
    # Deliberately illustrative, never used to estimate frequencies.
    examples = ((panel.group[:,0] == .01) & (changed & ~panel.observed).any(axis=0)
                & (conflicts & (panel.claim != panel.truth)).any(axis=0)
                & (conflicts & (panel.claim == panel.truth)).any(axis=0))
    ids = range(len(panel.entity)) if args.all else np.flatnonzero(examples)[:3]
    with (OUT/("all.csv" if args.all else "examples.csv")).open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(["entity","group_M","observation_probability","year","truth","changed",
                         "observed","reference_before","earlier","origin","final","fixed_decision_target"])
        for j in ids:
            for t in range(1, YEARS+1):
                observed = panel.observed[t,j]
                claim = panel.claim[t,j]
                label = "accept" if claim == panel.truth[t,j] else "refuse"
                writer.writerow([panel.entity[j], *panel.group[j], t, panel.truth[t,j],
                                 int(changed[t,j]), int(observed), before[t,j],
                                 panel.earlier[t,j] if observed and panel.provenance[t,j] else "",
                                 ["single","independent","copy"][panel.provenance[t,j]] if observed else "",
                                 claim if observed else "", label if conflicts[t,j] else "match" if observed else ""])
    print(OUT)


if __name__ == "__main__":
    main()
