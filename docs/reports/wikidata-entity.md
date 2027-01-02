# Does knowing this entity's history improve prediction?

**An entity's own past carries a real signal, but we cannot say yet that it improves the predictions. Time in office added nothing here.** The gain from the entity's past is clear in the main comparison, smaller when more known changes are counted, and gone when terms that simply end are counted as changes.

This extension is exploratory, because the outcomes of the [original study](wikidata-scores.md) were already known. That study is unchanged.

## Wikidata persistence and validity

Each number is a Brier score, the average squared distance between the predicted chance and what happened. Lower is better. Persistence means the holder stayed without a break. Validity means the original holder is the holder at the target.

| Condition | Persistence, main (8,103 cases) | Validity, main (8,103) | Persistence, all known (9,011) | Test: ended terms as changes (10,139) |
|---|---:|---:|---:|---:|
| Historical | 0.1767 | 0.1764 | 0.1990 | 0.2279 |
| Entity history | 0.1570 | 0.1567 | 0.1906 | 0.2306 |
| Tenure | 0.1769 | 0.1764 | 0.1985 | 0.2271 |
| Both | 0.1575 | 0.1572 | 0.1910 | 0.2305 |

- **Historical:** the property's recorded rate, as in the original study.
- **Entity history:** the entity's own changed years out of its known years, with the property's rate counting as five more years.
- **Tenure:** the property's rate for holders with 0-2 years or 3+ years in office, moving up as the forecast goes on.
- **Both:** entity history, with the tenure rate in place of the property's rate.

Differences with 95% intervals. Below zero means the first one is better.

| Difference | Persistence, main | Validity, main | Persistence, all known | Test: ended terms as changes |
|---|---:|---:|---:|---:|
| Entity history − Historical | -0.0198 (-0.0236 to -0.0158) | -0.0197 (-0.0235 to -0.0158) | -0.0084 (-0.0125 to -0.0042) | +0.0027 (-0.0015 to +0.0065) |
| Tenure − Historical | +0.0002 (-0.0011 to +0.0015) | -0.0000 (-0.0013 to +0.0013) | -0.0005 (-0.0017 to +0.0008) | -0.0008 (-0.0021 to +0.0005) |
| Both − Historical | -0.0192 (-0.0231 to -0.0151) | -0.0192 (-0.0231 to -0.0151) | -0.0080 (-0.0122 to -0.0036) | +0.0026 (-0.0018 to +0.0066) |
| Both − Entity history | +0.0005 (-0.0001 to +0.0012) | +0.0005 (-0.0001 to +0.0011) | +0.0004 (-0.0003 to +0.0010) | -0.0001 (-0.0008 to +0.0007) |

## The two questions

**1. Do entities that changed often need different predictions?** They do behave differently. Where no past change was recorded, the holder stayed in 3,196 of 4,267 known cases. Where two or more changed years were recorded, in 1,110 of 2,353. This gap remains in the test (3,196 of 4,940 against 1,110 of 2,442).

Whether our formula predicts better is open, because of missing labels. In 1,128 cases the holder's recorded term is over by the target, but no certain record shows that somebody else took over. We leave these out, since a gap alone proves no change. But 673 of them belong to entities with no recorded change, and only 89 to those with two or more. Leaving them out makes the first group look more stable than it may be. Counting all of them as changes goes too far the other way, as some holders may have been reappointed. The truth probably lies between the last two columns.

**2. Does time in office matter?** Not for these predictions. Every interval for Tenure against Historical, and for Both against Entity history, includes zero.

<details>
<summary>Tenure groups, rules, rebuild and limits</summary>

## Tenure groups

Training years with a change, out of the known ones, by years in office at the start of the year (that year minus the start year).

| Property | 0-2 years | 3+ years |
|---|---:|---:|
| CEO | 100 of 1,997 (0.050) | 239 of 3,576 (0.067) |
| Head coach | 436 of 2,076 (0.210) | 111 of 1,325 (0.084) |
| Head of state | 19 of 328 (0.058) | 88 of 802 (0.110) |
| Chairperson | 997 of 9,197 (0.108) | 1,515 of 12,266 (0.124) |
| Head of government | 65 of 439 (0.148) | 86 of 404 (0.213) |

Head coaches change less often after three years, and the other four change more often. Neither was enough to improve the forecasts overall.

## Rules

- The five years were fixed in the plan and not tuned. No other weight was tried.
- 318 of 3,397 entity-property pairs have no known training year, so they get the property's rate. Unknown years are never counted as stable.
- The start year is unclear for 3 holders and 14 training years, where the recorded start is not one clear year. Those years are left out of the groups, and those holders get the property's rate.
- Predictions were saved before the labels were read. Changing every later event at random, three times, changed none of them.
- The test column was added after seeing the other results. It is a check, not a result.

## Rebuild

After the [original study](wikidata-scores.md), run `python -m experiments.mutability.history`. It writes `entity_predictions.csv`, `tenure.csv`, `entity_scores.csv` and `entity_differences.csv` under `outputs/mutability/`. The counts under question 1 were checked once, outside these commands.

## Limits

- The start of a term stands in for the last change. A renewed term that could not be joined starts again at zero years.
- The intervals use the 2,000 entity draws of the original study (seed 42). They do not cover the missing labels, which matter more here.
- There is one cutoff, 2012, and a holder gets a case only if an end was recorded later.

</details>
