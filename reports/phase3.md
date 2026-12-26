# Phase 3 · What does mutability add once we have history?

**Use corroboration and past observations as the baseline. Treat the initial rate as a hypothesis to check against local records.** In a simulation with informative rates, adding mutability improved rare-fact accuracy by 1.54 percentage points. It also reduced genuine-change recall by 8.54 points at a common cutoff. With the project's original estimates on Wikidata timelines, accuracy fell by 17.40 points. The change of direction matters more than the small simulation win.

The [dataset assessment](phase3-data.md) covers sample sizes and what would count as independent validation. The original Graphiti rule and reserved benchmark test files are unchanged.

## What we measured

One decision means replacing a single stored value with a conflicting claim. All models use the same claims, with a default 0.50 cutoff for fitted candidate correctness. This is different from the simulator's 0.25 change-probability rule. The learned time models below are logistic regressions, including the two simpler controls.

In the fixed comparison, every observed year ends in a simulated audit that reveals the correct value **after** scoring. Thus each model faces the same next conflict, even when the previous observation was wrong. These audits supply more reliable history than an ordinary memory system. The online comparison removes audits and each model lives with its own decisions. Every observed year counts for state accuracy, including confirmations. An optional earlier report in the same year provides context for the final claim. Only the final claim requests replacement.

## Rare changes in simulation

Across 114,942 fixed conflicts, 21,104 candidates were correct and 93,838 false. Rare means a group annual change probability of 0.5%, 1% or 2%. The immutable control is separate. Rates below are conditional on conflicting reports.

| Features | Accuracy | Genuine accepted | False accepted | Balanced accuracy | Brier, lower is better | Online correct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Elapsed time | 70.38% | 14.89% | 17.14% | 48.88% | .200 | 87.07% |
| Time + mutability | 81.64% | 0% | 0% | 50.00% | .144 | 85.09% |
| Time + history and reports | 88.46% | 59.15% | 4.95% | 77.10% | .087 | 97.73% |
| All inputs | 90.00% | 50.61% | 1.15% | 74.73% | .077 | 97.84% |

Refusing everything would score 81.64%. The fitted time-and-mutability model did exactly that on these rare conflicts. The full model prevented 3,568 false replacements relative to history and reports alone, while missing 1,802 additional genuine changes. It caught 191/453 genuine returns and accepted 122/6,027 false claims of previously held values.

At the default cutoff, mutability added **1.54 points** of accuracy (paired 95% interval +1.42 to +1.67) and **−8.54 points** of recall (−8.93 to −8.14). In an independent simulated replication the accuracy gain was +1.41 (+1.29 to +1.54). The online gain was only +0.11 (+0.08 to +0.14) across 1,188,147 rare observations, versus +0.09 on replication. The full rule had 2,102 unresolved errors at the end versus 2,100 without mutability. Latest alone scored 92.02% online. All-rate fixed accuracy was 89.18% with all inputs and 86.33% without mutability. The deliberate oversampling of rare groups affects pooled metrics.

### Compare similar recall

As a sensitivity check after observing the default tradeoff, select a cutoff for approximately 60% rare recall on a **separate** simulated calibration panel. Keep ties and freeze the cutoffs across evaluation panels. The target is illustrative, not a deployment recommendation.

| Model | Cutoff | Base recall | Base false acceptance | Replication recall | Replication false acceptance |
| --- | ---: | ---: | ---: | ---: | ---: |
| History and reports, no mutability | .48979 | 59.61% | 5.16% | 59.43% | 5.18% |
| Full | .33407 | 59.91% | 4.00% | 59.67% | 3.96% |

At similar recall the full model still avoided about 1.2 extra false acceptances per 100 false claims. This is stronger evidence for a benefit than the default accuracy comparison alone, conditional on the generator.

### Which history matters?

Each row refits a model without one group of features. The number is the full model's gain over that reduced model, in rare fixed accuracy points. Effects overlap and should not be added.

| Removed input | Gain from including it | Paired 95% interval |
| --- | ---: | ---: |
| Current-window report, agreement and source information | +7.07 | +6.90 to +7.22 |
| All earlier-year features beyond elapsed time | +0.66 | +0.56 to +0.75 |
| Whether and when the candidate was superseded | +0.04 | +0.01 to +0.07 |
| Count of transitions adjusted for exposure | +0.03 | −0.001 to +0.061 |

Earlier years improved recall by 8.08 points compared with time, mutability and current-window evidence alone. Evidence from the same reporting window accounted for a much larger accuracy gain. The turnover count did little by itself. This study does not measure the effect of retaining every refused claim indefinitely.

### How rare and how well observed?

| Annual group rate | True / false conflicts | Full accuracy | Full recall | False accepted | Accuracy gain from mutability |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.5% | 3,057 / 31,379 | 94.84% | 42.59% | 0.07% | +2.66 pp |
| 1% | 6,100 / 31,259 | 90.76% | 46.89% | 0.68% | +1.42 pp |
| 2% | 11,947 / 31,200 | 85.47% | 54.57% | 2.70% | +0.74 pp |

Mutability helped more when only 25% of years were observed (+4.07 points) than when 85% were observed (+0.61). Within a group, M is constant. These comparisons show how a pooled decision rule changes its cutoff across groups. They do not show that the same initial rate ranks two facts of the same type.

## Stress tests

These reuse the same simulated entities and random draws with one condition changed. They are sensitivity analyses, not independent replications.

| Condition on rare facts | Accuracy without M | Full accuracy | Full recall | Full false acceptance |
| --- | ---: | ---: | ---: | ---: |
| Base | 88.46% | 90.00% | 50.61% | 1.15% |
| Error probability increases with turnover | 80.74% | 79.28% | 52.86% | 1.31% |
| 90% copying when another report exists | 81.44% | 83.96% | 20.53% | 1.77% |
| Frequent genuine returns | 88.15% | 89.91% | 49.66% | 1.14% |
| Noisy initial estimates | 88.46% | 86.50% | 57.18% | 6.90% |
| Reversed rate ordering | 88.46% | 76.52% | 56.08% | 18.88% |
| Provenance unknown | 81.33% | 84.55% | 48.90% | 7.43% |
| Only one report | 80.19% | 82.91% | 15.43% | 1.91% |
| Seemingly independent sources share errors | 75.91% | 77.79% | 52.04% | 18.02% |

Independent corroboration is powerful partly because independent fabricated claims never coincide in the base generator. Allowing shared errors makes it far less reliable. The one-report stress removes evidence at inference. The refitted no-reports model above is the corresponding training comparison.

## Wikidata transfer check

We used 6,292 additional subject–relation timelines with 63,019 annual observation opportunities from the local snapshot. Value sequences come from recorded histories. Reporting, copying and errors are still simulated. The fitted models were frozen before this check. The later rate substitutions are exploratory diagnostics motivated by the poor transfer result.

| Fixed conflicts | Prior | Accuracy | Genuine accepted | False accepted |
| --- | --- | ---: | ---: | ---: |
| All 7,763 | History and reports only | 83.64% | 61.77% | 3.57% |
| All 7,763 | Original annual estimates | 66.24% | 96.05% | 51.19% |
| All 7,763 | Earlier years from other subjects | 85.03% | 73.08% | 7.98% |
| 1,407 after ten stable years | History and reports only | 89.34% | 42.75% | 0% |
| Same stable subset | Original annual estimates | 56.93% | 96.56% | 52.14% |
| Same stable subset | Earlier years from other subjects | 88.49% | 51.91% | 3.14% |

The original 13% CEO estimate compares with 870 recorded changes in 38,805 annual opportunities (2.24%). Chairperson was 22% versus 3.45%. Missing or open-ended records can suppress recorded turnover. These ratios describe this sample, not population rates. With original estimates, online accuracy was 92.96% versus 96.38% without mutability.

For the earlier-years diagnostic, assign subjects to five folds and exclude the target subject's entire fold. For each relation, use (100 × original M + earlier recorded transitions)/(100 + earlier observed annual intervals), counting only intervals ending before the prediction year. The 100-year weight is a sensitivity choice. A separate retrospective calculation using complete histories of other folds scored 85.02%. It is unavailable online.

Earlier-years estimates added +1.39 points overall (+0.60 to +2.13) versus history alone. After ten years of stability the difference was −0.85 (−1.95 to +0.29). They recovered 24 more genuine changes at the cost of 36 additional false replacements in that subset. Stability of a particular value and a low rate for its relation are distinct.

**Confidence warning.** In the original full model's 50–60% bin on Wikidata, mean predicted correctness was 56.4% but only 19.3% of 1,786 candidates were correct. A percentage can explain a decision without being a reliable confidence estimate. Validate calibration on the target source before displaying it as such.

## Reproduce

From the project root using Python 3.11 and the existing project environment, run

```powershell
.venv/Scripts/python.exe scripts/phase3.py
.venv/Scripts/python.exe scripts/phase3_transfer.py
.venv/Scripts/python.exe -m unittest discover -s tests
```

[Generator](../scripts/phase3_data.py) · [Model fitting and evaluation](../scripts/phase3.py) · [Transfer and sampling audit](../scripts/phase3_transfer.py)

The ignored results/phase3 directory contains fixed, online, operating, calibration, intervals, rates, transfer and audit CSVs, model coefficients in models.json and compressed base and Wikidata conflict arrays. Features follow FEATURES in phase3.py. The last two arrays record whether the final candidate is correct, along with each model's score. Use the generated artifacts for exact values. No external services are required.
