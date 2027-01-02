# Wikidata cleaning

**60,921 raw rows ? 60,324 timeline records.** All 60,643 retained source rows and 278 exclusions reconcile exactly once. We combined 14 duplicates and joined 305 continuous terms. The five studied properties have the same fully labelled case counts before and after cleaning.

Run `python -m src.datasets.wikidata.clean` from the project root. An optional snapshot directory overrides the default in [data.py](../../src/datasets/wikidata/data.py). The command prints a summary (add `--details` for the tables) and writes `timelines.csv` and `exclusions.csv` under `outputs/mutability/`. Each reference uses the property file and one-based raw row number.

<details>
<summary>Counts, rules and examples</summary>

## Counts

| | CEO | Head coach | Head of state | Chairperson | Head of government |
|---|---:|---:|---:|---:|---:|
| Raw rows | 7,388 | 15,186 | 957 | 36,052 | 1,243 |
| Rows in histories set aside | 38 | 56 | 0 | 89 | 0 |
| Exact duplicates merged | 1 | 0 | 0 | 12 | 1 |
| Records | 7,349 | 15,130 | 957 | 35,951 | 1,242 |
| Records joined to an earlier one | 2 | 11 | 9 | 254 | 29 |
| **Cleaned records** | **7,347** | **15,119** | **948** | **35,697** | **1,213** |
| Entities before | 5,037 | 3,971 | 196 | 16,602 | 185 |
| Entities set aside | 4 | 7 | 0 | 13 | 0 |
| **Entities after** | **5,033** | **3,964** | **196** | **16,589** | **185** |

We excluded 95 capital rows because only one country had confirmed coverage at the cutoff. We set aside 24 other histories containing 23 reversed intervals and two unreadable starts, including 158 associated rows.

## Rules and examples

- Keep date precision as ranges. Missing, unreadable and wholly future ends stay unknown. Overlaps and gaps are flagged locally. Year-only dates can allow either a gap or an overlap.
- Combine exact duplicates while retaining every reference. Chairperson rows P488:147, 150 and 152 describe the same 1907-1913 term and become one record.
- Join the same person's terms only when both ends are recorded, the latest second start is at most one day after the earliest first end, and nobody else could have started between them or at the same time. P488:6434 and 19475 meet on 31 January 2026 and become one term. P488:34483 has no end and stays separate.
- Preserve returns. CEO rows P169:549, 548 and 550 for Q3490485 remain three terms because another person held the role in between.

The [audit](wikidata-exploration.md) describes the source limitations. The [case report](wikidata-cases.md) gives the final sample and label rules.

</details>
