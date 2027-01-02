# Wikidata persistence and validity

**Knowing the kind of fact helps a little. The language model's estimate alone does not.** A property's own recorded rate (Historical) predicts slightly better than one rate for all properties (Global). Whether adding the language model to it (Combined) helps is not settled: the answer depends on which cases are counted.

## Main comparison

8,103 cases with both labels, from 3,059 entities. 5,782 holders stayed unchanged (71.4%) and 5,804 were correct at the target (71.6%). The difference is 22 returns.

| Condition | Persistence Brier | Validity Brier | Persistence ECE | Validity ECE |
|---|---:|---:|---:|---:|
| Global | 0.182 | 0.181 | 0.014 | 0.011 |
| Semantic | 0.208 | 0.209 | 0.167 | 0.170 |
| Historical | **0.177** | **0.176** | 0.014 | 0.011 |
| Combined | 0.185 | 0.185 | 0.084 | 0.086 |

Lower is better in every column.

- **Persistence:** the holder stayed without a break. **Validity:** the original holder is the holder at the target.
- **Brier:** the average squared distance between the predicted chance and what happened (1 or 0). This is the main measure.
- **ECE:** how far the predicted chances are from the shares that happened, on average over ten equal bins.

| Brier difference | Persistence (95% interval) | Validity (95% interval) |
|---|---:|---:|
| Semantic − Global | +0.0260 (+0.0198 to +0.0320) | +0.0278 (+0.0216 to +0.0337) |
| Historical − Global | -0.0054 (-0.0073 to -0.0034) | -0.0050 (-0.0070 to -0.0031) |
| Combined − Semantic | -0.0235 (-0.0260 to -0.0209) | -0.0241 (-0.0265 to -0.0215) |
| Combined − Historical | +0.0079 (+0.0048 to +0.0109) | +0.0087 (+0.0057 to +0.0117) |

Below zero means the first one is better.

## The order changes when more known changes are counted

The main comparison leaves out 908 cases where the holder was certainly replaced but the holder at the target is unknown. All of them are changes, so leaving them out favours conditions that expect few changes. With them, 9,011 cases can be scored for persistence. The cleaning plan keeps these cases for that use, but we decided to score them only after seeing the main results:

| Condition | Persistence Brier | Persistence ECE |
|---|---:|---:|
| Global | 0.203 | 0.074 |
| Semantic | 0.206 | 0.113 |
| Historical | 0.199 | 0.073 |
| Combined | **0.193** | **0.030** |

- **Holds in both:** Historical is better than Global (here -0.0043, -0.0063 to -0.0025), and Combined is better than Semantic (-0.0127, -0.0150 to -0.0103).
- **Turns around:** Combined is now better than Historical (-0.0060, -0.0088 to -0.0031).
- **No longer clear:** Semantic against Global (+0.0024, -0.0035 to +0.0082).

## Calibration, main comparison

![Predicted chance of staying against what happened, for the four conditions](../../results/mutability/wikidata-calibration.png)

Points above the line stayed more often than predicted. Semantic mostly expects too many changes in these cases, and Combined inherits half of that. Global looks well calibrated only because its errors cancel out: after five years it predicts 0.550 for everyone, while 0.684 of CEOs and 0.357 of head coaches stayed.

## Rebuild

`uv run python -m experiments.mutability.persistence` rebuilds everything from the snapshot and the saved language model answers. Add `--details` for all tables. Only the plot needs `uv`; the other steps run with plain Python.

<details>
<summary>By property and years, and limits</summary>

## Persistence Brier by property and years

Each condition has one prediction per case, so the number of predictions equals the number of cases.

| Property | Years | Entities | Cases | Stayed | Returned | Global | Semantic | Historical | Combined |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | All | 3,059 | 8,103 | 0.714 | 22 | 0.182 | 0.208 | 0.177 | 0.185 |
| All | 1 | 2,968 | 3,067 | 0.888 | 0 | 0.099 | 0.110 | 0.098 | 0.101 |
| All | 3 | 2,608 | 2,696 | 0.682 | 10 | 0.217 | 0.250 | 0.210 | 0.220 |
| All | 5 | 2,268 | 2,340 | 0.521 | 12 | 0.250 | 0.288 | 0.241 | 0.253 |
| CEO | All | 574 | 1,479 | 0.830 | 2 | 0.141 | 0.150 | 0.131 | 0.134 |
| CEO | 1 | 566 | 566 | 0.949 | 0 | 0.052 | 0.055 | 0.049 | 0.051 |
| CEO | 3 | 492 | 492 | 0.817 | 1 | 0.164 | 0.175 | 0.150 | 0.155 |
| CEO | 5 | 421 | 421 | 0.684 | 1 | 0.234 | 0.251 | 0.218 | 0.222 |
| Head coach | All | 511 | 1,232 | 0.601 | 14 | 0.218 | 0.246 | 0.201 | 0.211 |
| Head coach | 1 | 462 | 462 | 0.840 | 0 | 0.137 | 0.163 | 0.135 | 0.142 |
| Head coach | 3 | 397 | 397 | 0.554 | 8 | 0.268 | 0.311 | 0.248 | 0.263 |
| Head coach | 5 | 373 | 373 | 0.357 | 6 | 0.267 | 0.279 | 0.233 | 0.242 |
| Head of state | All | 93 | 264 | 0.701 | 0 | 0.177 | 0.176 | 0.182 | 0.178 |
| Head of state | 1 | 93 | 93 | 0.925 | 0 | 0.071 | 0.072 | 0.070 | 0.071 |
| Head of state | 3 | 89 | 89 | 0.685 | 0 | 0.216 | 0.216 | 0.219 | 0.216 |
| Head of state | 5 | 82 | 82 | 0.463 | 0 | 0.256 | 0.253 | 0.270 | 0.259 |
| Chairperson | All | 1,902 | 4,896 | 0.715 | 6 | 0.183 | 0.217 | 0.182 | 0.192 |
| Chairperson | 1 | 1,867 | 1,867 | 0.884 | 0 | 0.102 | 0.113 | 0.102 | 0.105 |
| Chairperson | 3 | 1,639 | 1,639 | 0.683 | 1 | 0.217 | 0.260 | 0.217 | 0.228 |
| Chairperson | 5 | 1,390 | 1,390 | 0.527 | 5 | 0.250 | 0.306 | 0.249 | 0.266 |
| Head of government | All | 82 | 232 | 0.543 | 0 | 0.247 | 0.221 | 0.218 | 0.216 |
| Head of government | 1 | 79 | 79 | 0.785 | 0 | 0.179 | 0.170 | 0.170 | 0.169 |
| Head of government | 3 | 79 | 79 | 0.481 | 0 | 0.297 | 0.253 | 0.255 | 0.250 |
| Head of government | 5 | 74 | 74 | 0.351 | 0 | 0.267 | 0.241 | 0.228 | 0.231 |

- **Head coach and CEO gain** from their own rate. **Chairperson does not**, because it makes up two thirds of the training years and so nearly sets the global rate.
- **Head of state and head of government** have only 93 and 82 entities. Their differences are uncertain.

Validity and ECE for the same groups are in `outputs/mutability/scores.csv`, and the count of every bin is in `bins.csv`.

## Limits

- **Persistence and validity cannot be told apart here.** They differ in 22 of 8,103 cases. Their similar scores do not show that one can stand in for the other.
- **The cases are not a fair sample of the world.** A holder gets a case only if an end date was recorded later, which leaves out many people still in office. The training years were selected in a similar way, which may help Historical look calibrated.
- **The intervals** come from 2,000 redraws of whole entities (seed 42). They do not cover the choice of 2012 as the only cutoff, the single language model answer per property, or errors in Wikidata.
- **Every company gets the same prediction.** The study tests kinds of facts, not single facts.

</details>
