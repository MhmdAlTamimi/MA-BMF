# Does mutability help resolve conflicting reports?

**Trust helped on Stock and hurt on Flight. Adding persistence to either evidence method did not improve overall accuracy in any run.** Soft influence consistently did better than hard rejection.

## How evidence compares with other methods

We excluded airline votes on Flight. Standard Stock includes Nasdaq votes. The sensitivity run removes them before grouping claims and keeps the same reference values. Accuracy gives each property equal weight.

| Method | Flight | Stock | Stock without Nasdaq |
|---|---:|---:|---:|
| Latest | 84.13% | 76.28% | 75.25% |
| Majority | 83.86% | 88.45% | 86.11% |
| TruthFinder | 83.14% | 88.26% | 85.38% |
| CRH | 82.69% | 88.53% | 86.33% |
| Evidence only | 83.14% | 88.30% | 84.42% |
| Evidence + trust | 81.73% | 91.38% | 85.24% |

Latest led Flight, trust-weighted evidence led standard Stock, and CRH led Stock without Nasdaq. These rankings describe the observed scores. Removing Nasdaq narrowed the gain from trust from 3.08 to 0.82 percentage points.

The [full comparison](../../results/resolution/baselines.csv) labels our methods Ours and Ours+trust. Its two older waiting rules are separate from the experiment below.

## Adding persistence to evidence

The [evidence framework](../methodology/evidence-framework.md) gives each site one age-discounted vote. Hard rejection can block a leading challenger. Soft influence gives the stored value up to one extra vote. We estimate persistence from the property alone or refine it with the individual item's history.

### Flight (10,470 scored answers)

| Method | Accuracy | Real changes right | Errors prevented | Right answers lost | Recovery |
|---|---:|---:|---:|---:|---:|
| Evidence only | 83.14% | 2,736 of 3,504 (78.1%) | 0 | 0 | 396 of 1,534 (25.8%) |
| Hard individual | 82.05% | 2,680 of 3,504 (76.5%) | 7 | 129 | 421 of 1,636 (25.7%) |
| Soft property | 82.97% | 2,717 of 3,504 (77.5%) | 17 | 32 | 407 of 1,547 (26.3%) |
| Soft individual | 83.07% | 2,726 of 3,504 (77.8%) | 17 | 23 | 407 of 1,541 (26.4%) |

### Stock (16,174 scored answers)

| Method | Accuracy | Real changes right | Errors prevented | Right answers lost | Recovery |
|---|---:|---:|---:|---:|---:|
| Evidence only | 88.30% | 9,238 of 10,167 (90.9%) | 0 | 0 | 643 of 1,438 (44.7%) |
| Hard individual | 86.20% | 9,195 of 10,167 (90.4%) | 29 | 269 | 621 of 1,638 (37.9%) |
| Soft property | 87.04% | 9,226 of 10,167 (90.7%) | 19 | 120 | 623 of 1,524 (40.9%) |
| Soft individual | 87.04% | 9,226 of 10,167 (90.7%) | 19 | 120 | 623 of 1,524 (40.9%) |

### Stock without Nasdaq (16,174 scored answers)

| Method | Accuracy | Real changes right | Errors prevented | Right answers lost | Recovery |
|---|---:|---:|---:|---:|---:|
| Evidence only | 84.42% | 9,133 of 10,167 (89.8%) | 0 | 0 | 670 of 1,757 (38.1%) |
| Hard individual | 83.37% | 9,092 of 10,167 (89.4%) | 22 | 180 | 660 of 1,887 (35.0%) |
| Soft property | 83.99% | 9,120 of 10,167 (89.7%) | 9 | 54 | 669 of 1,798 (37.2%) |
| Soft individual | 83.99% | 9,120 of 10,167 (89.7%) | 9 | 54 | 669 of 1,798 (37.2%) |

The other columns count item-snapshots. Real changes are consecutive reference values that differ under the benchmark tolerances. Prevented and lost counts compare each method with evidence alone. Recovery measures correctness on the next consecutive snapshot after an error. Each method starts from its own errors.

## Accuracy differences in percentage points

| First method minus second | Flight | Stock | Stock without Nasdaq |
|---|---:|---:|---:|
| Soft individual - Evidence only | -0.07 (-0.21 to +0.09) | -1.26 (-2.03 to -0.54) | -0.43 (-0.85 to -0.10) |
| Soft individual - Hard individual | +1.02 (+0.50 to +1.56) | +0.84 (+0.46 to +1.25) | +0.62 (+0.30 to +0.99) |
| Soft individual - Soft property | +0.09 (+0.02 to +0.17) | +0.00 (+0.00 to +0.00) | +0.00 (+0.00 to +0.00) |
| Soft property - Evidence only | -0.16 (-0.33 to +0.04) | -1.26 (-2.03 to -0.54) | -0.43 (-0.85 to -0.10) |

Positive differences favour the first method. Paired 95% intervals use 2,000 bootstrap draws of whole flights or stocks, seed 42, without adjustment for multiple comparisons.

## With source trust

We compare trust-weighted votes with and without the soft individual bonus. Each site earns weight through past agreement on that property. Agreement is counted against the trust answers without the bonus, so the bonus cannot strengthen itself.

**The bonus does not improve trust-weighted evidence.** It slightly lowers accuracy on both Stock runs and makes no observable difference on Flight. The Stock conclusion is the same with and without Nasdaq.

| | Flight | Stock | Stock without Nasdaq |
|---|---:|---:|---:|
| Evidence only, accuracy | 83.14% | 88.30% | 84.42% |
| Evidence + soft, accuracy | 83.07% | 87.04% | 83.99% |
| Evidence + trust, accuracy | 81.73% | 91.38% | 85.24% |
| Evidence + trust + soft, accuracy | 81.72% | 91.24% | 85.07% |
| Adding the bonus to trust, points | -0.01 (-0.08 to +0.07) | -0.14 (-0.24 to -0.06) | -0.16 (-0.32 to -0.04) |
| Adding trust to the bonus, points | -1.35 (-2.03 to -0.74) | +4.20 (+3.18 to +5.31) | +1.09 (+0.27 to +1.86) |
| Answers the bonus changes, with trust | 16 of 10,470 | 63 of 16,174 | 71 of 16,174 |
| Errors prevented | 7 | 10 | 13 |
| Right answers lost | 8 | 32 | 34 |
| Change in right answers | -1 | -22 | -21 |

Brackets show paired 95% intervals from the same 2,000 draws. The last four rows compare trust with and without the bonus on the same answers. They count answers, while accuracy weights properties equally.

- **Few decisions change.** The bonus alters at most 71 answers in a run, so it has little room to help or hurt.
- **Most lost answers are delayed changes.** 8 of 8, 29 of 32 and 27 of 34 kept a value that was right when stored and outdated later. No dividend answer changes, so the large Dividend loss seen without trust does not occur here.
- **Trust matters more than the bonus, in both directions.** With the bonus active, it helps on Stock, less so without Nasdaq, and hurts on Flight. It measures agreement with the resolver's own answers, not verified reliability.

Rebuild with `python -m experiments.resolution.trust`, which writes `outputs/resolution/trust.csv`.

## Answers to the research questions

**Did persistence improve accuracy here?** None of the three mutability methods beat evidence alone in any run. Compared with it, soft individual corrected 17, 19 and 9 answers (Flight, Stock, Stock without Nasdaq) and lost 23, 120 and 54. On Flight the loss is too small to be certain.

**Is soft influence better than hard rejection? Yes, because it does less harm.** Soft individual was 0.62 to 1.02 points more accurate, and all three intervals exclude zero. The bonus can only overturn a lead of up to one vote, while hard rejection can block any majority, however large.

**Does individual history add anything beyond property history? Only a small gain on Flight.** There it gained 0.09 points (+0.02 to +0.17). That rests on 22 answers from 15 flights, and the interval included zero before the review changes. On Stock the two were equally accurate. In neither case did individual history beat evidence alone.

## Why persistence can protect a wrong answer

A value can be stable and still be reported incorrectly. The [failure counts](../../results/resolution/losses.csv) distinguish two ways the bonus can cost a correct answer.

- **A wrong value is protected.** 101 of the 120 answers that soft individual lost on Stock, and 30 of 54 without Nasdaq, kept a value that was already wrong when it was stored. Most are dividends (94 and 22). The reference dividend changed in only 1 of 433 scored comparisons, so expecting stability was correct, but the stored value was wrong. In all 94 Stock cases it is about a quarter of the reference, which fits quarterly against yearly figures. We have not verified this.
- **A real change is delayed.** On Flight, 19 of the 23 answers lost by soft individual and 121 of the 129 lost by hard rejection were right when stored and outdated later. Most of the hard losses are scheduled times, where the estimated rates were close to the true ones (3.5% and 3.7% estimated, 2.8% and 3.6% observed).

In the [Wikidata study](wikidata-entity.md), individual history lowered the prediction error from 0.177 to 0.157 in the main comparison. The gain disappeared when ended terms without a known successor counted as changes. We did not test item-level prediction on Flight or Stock, so this study judges the two decision rules, not the estimates themselves.

## Limits

- **Few chances to act.** Evidence alone made 4,366, 9,996 and 9,930 replacements. The individual bonus could have stopped 60, 61 and 50 of them.
- **Short warm-up.** Ten snapshots can miss later behaviour. Earnings per share showed no majority change in the warm-up, so its estimated rate is zero, but the reference then changed in 58 of 1,087 comparisons.
- **Narrow data.** There are 100 flights over 31 snapshots and 100 stocks over 21. Applying a yearly formula to snapshots is an assumption. The Stock reference is Nasdaq's own data, and the Flight reference matches the airlines' own reports.
- **Exploratory.** The two rules below were corrected after the first scores were known. The conclusions for the first two research questions are unchanged.

<details>
<summary>What changed after review</summary>

- Warm-up now counts only adjacent snapshots with fresh reports and a unique vote winner on both days. A missing report or tied vote breaks the sequence. Stored values still carry forward during resolution.
- A stored value with no remaining site support can now win or tie for first on persistence alone. If no site supports the stored value and competing values tie above its bonus, the resolver abstains.
- Evidence-only answers are unchanged. Soft individual accuracy moved from 83.02% to 83.07% on Flight, 87.09% to 87.04% on Stock and 84.06% to 83.99% without Nasdaq.
- On Flight, individual refinement improved on the property bonus by 0.09 points (previously 0.06 with an interval crossing zero). The two soft methods differed on only 22 answers. In Stock they differed on one answer, and without Nasdaq on none. Their Stock accuracies were identical.
- Dividend accounts for 1.16 of the 1.26 points lost by soft individual on Stock and 0.29 of 0.43 without Nasdaq. Scheduled departure and arrival account for 0.90 of the 1.09 points lost by hard rejection on Flight.

</details>

<details>
<summary>Feasibility and reproduction</summary>

| Diagnostic | Flight | Stock | Stock without Nasdaq |
|---|---:|---:|---:|
| Evidence-only replacements | 4,366 | 9,996 | 9,930 |
| Lead below one vote | 96 | 62 | 51 |
| Lead at or below individual bonus | 60 | 61 | 50 |
| Scored answers differing from evidence only with individual bonus | 48 | 151 | 80 |

A single decision can affect several snapshots. Replacements use the evidence-only history, while scored answers use each method's own history.

```
python -m experiments.resolution.feasibility
python -m experiments.resolution.evaluation
python -m unittest tests.test_resolution
```

Add `--details` to either experiment command for breakdowns. See `outputs/resolution/properties.csv` for property scores.

</details>
