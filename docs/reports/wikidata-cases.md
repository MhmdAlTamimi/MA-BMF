# Wikidata data summary (Tasks 1-3)

**8,103 of 10,191 cases have both labels.** The 2012 cutoff covers 3,397 entity-property pairs across 3,286 distinct entities. Each pair has three targets. Only 22 cases have a documented return, so similar scores on the two outcomes would provide little evidence that they are equivalent.

| Years after cutoff | Both labels | Stayed | Changed to another | Returned | Persistence only | Validity only | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3,067 | 2,724 | 343 | 0 | 66 | 2 | 262 |
| 3 | 2,696 | 1,840 | 846 | 10 | 272 | 7 | 422 |
| 5 | 2,340 | 1,218 | 1,110 | 12 | 570 | 6 | 481 |

**Cleaning:** 60,921 raw rows produced 60,324 timeline records after exclusions, deduplication and merging continuous terms. All source rows were accounted for. We excluded capitals because only one had confirmed coverage at the cutoff.

<details>
<summary>Label rules, limitations and rebuild commands</summary>

## What counts

Start with a single known holder on 31 December 2012. Check 31 December 2013, 2015 and 2017. A missing label means unknown. Never turn blanks into zeros.

- **Persistence** is 1 for continuous coverage and 0 for a documented replacement or a different confirmed holder at the target. Gaps alone prove neither. We allow up to 31 days of overlap for handovers under the [audit conventions](wikidata-exploration.md). If the original tenure still spans the target and another holder overlaps it, persistence stays unknown. For Q910798 a second chair started on 13 December 2013 while the original term lasted until 13 January 2014. Both labels are unknown at year-end 2013.
- **Validity** compares the original holder with the sole confirmed holder at the target. A return gives persistence 0 and validity 1. If the target holder is uncertain, validity is unknown even after a change.
- **Training** uses 33,965 annual windows ending in 2000?2012. Use only the 32,424 known windows (28,765 unchanged and 3,659 changed). Skip 1,541 blanks. A year with several replacements counts as one changed year. Later starts and departure dates are hidden. The given cutoff holder is treated as confirmed through that day.

## Rebuild and use

After [cleaning](wikidata-cleaning.md), run `python -m src.datasets.wikidata.cases`. The command reads the local timelines, prints a short summary and writes three files under `outputs/mutability/`. Predictors may use `cases.csv` and `training.csv`. Join `labels.csv` by case ID only for scoring. Run `python -m unittest discover -s tests` for checks.

Add `--details` to any of the three commands for full tables.

These are retrospective histories. Later documentation affects which holders can be confirmed. Missing end dates can exclude long tenures. All 908 persistence-only cases are changes, so restricting the comparison to both labels also omits known changes. Keep repeated horizons and properties together by entity when calculating uncertainty.

</details>
