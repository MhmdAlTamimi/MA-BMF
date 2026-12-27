# When does the training-free rule beat taking the latest claim?

See [how the datasets were generated](../docs/dataset-generation.md) for the sampling design, assumed probabilities, a worked example, and the counts behind each denominator.

**On the Wikidata-based benchmark, the rule made nine more correct replacement decisions than latest, but stored the correct value after four fewer documents.** On a fresh simulation, the rule improved both measures. The strongest simple baseline depended on whether corroboration was available.

## Wikidata synthetic v2 test replay

This is a further analysis of the [already evaluated split](training-free.md). Its timelines come from Wikidata. The reports and errors are generated. There are no independent corroboration fields. The 95 fixed conflicts involve 27 subjects. Every policy sees the same earlier verified history for these decisions. The online replay instead tracks each policy's own memory after every document, including first reports and confirmations.

| Policy | Correct decisions / 95 | True accepted / 57 | False accepted / 38 | Correct memory / 318 |
| --- | ---: | ---: | ---: | ---: |
| Always take latest | 57 | 57 | 38 | **280** |
| Keep first | 38 | 0 | 0 | 196 |
| Common waiting period | 53 | 31 | 16 | 252 |
| Initial mutability and time | 64 | 43 | 17 | 271 |
| Refuse previously superseded values | **75** | 56 | 19 | 261 |
| Two of last three reports | 27 | 0 | 11 | 238 |
| Training-free rule | 66 | 42 | 14 | 276 |
| Frozen full logistic regression | 64 | 46 | 20 | **280** |

Keep first accepts no false claims and misses every change. The training-free rule avoided 24 false acceptances compared with latest while losing 15 true replacements. The fixed accuracy difference was +9.47 percentage points (paired 95% interval +2.24 to +20.25). The online difference was −1.26 points (−4.84 to +2.31). The online data do not establish a winner.

**Where the four-document deficit came from.** In online replay the rule was correct when latest was wrong on nine stale reports and six never-true reports. Latest was correct when the rule was wrong on thirteen genuine changes and six confirmations. An earlier refusal can leave memory incorrect even when a later document repeats the truth.

The previous-value veto blocked every stale claim and only one genuine return in the fixed comparison, but accepted all 19 never-true claims. Once a false replacement supersedes the correct value, the veto can block reinstatement. The vote missed every first report of a genuine change in the fixed fixture. A repeated value can earn a second vote later online. The test had no genuine capital or birthplace changes, limiting conclusions about rare facts.

## Independent simulation draw

Seed 908133 produced 191,670 fixed conflicts and 1,485,247 online observations from 90,000 entities using the [Phase 3 generation assumptions](phase3-data.md). No method was tuned. Earlier synthetic and v2 results were known before adding these baselines. The draw is fresh, the generator is familiar.

| Policy | Fixed accuracy | True accepted | False accepted | Online accuracy |
| --- | ---: | ---: | ---: | ---: |
| Latest | 39.59% | 100% | 100% | 92.01% |
| Keep first | 60.41% | 0% | 0% | 77.52% |
| Common waiting period | 36.50% | 82.63% | 93.74% | 87.77% |
| Initial mutability and time | 75.77% | 73.43% | 22.69% | 86.91% |
| Refuse previously superseded values | 42.42% | 94.26% | 91.56% | 55.85% |
| Two of last three | 72.58% | 61.55% | 20.18% | 95.32% |
| Training-free rule | 88.75% | 78.95% | 4.83% | 97.13% |
| Full logistic | 89.26% | 83.36% | 6.87% | 97.36% |

The rule gained 5.12 online points over latest (95% interval +5.06 to +5.17). Latest has high state accuracy because most reports repeat correct information. Among conflicts alone, never-true and stale reports outnumber true replacements.

### Rare slice, 0.5% to 2% annual group mutability

Of 115,366 conflicts, 21,338 were true. The training-free rule accepted 10,488 true and 823 false candidates.

| Policy | Fixed accuracy | True accepted | False accepted | Online accuracy |
| --- | ---: | ---: | ---: | ---: |
| Latest | 18.50% | 100% | 100% | 92.01% |
| Keep first | 81.50% | 0% | 0% | 85.10% |
| Two of last three | 76.59% | 61.68% | 20.03% | 96.86% |
| Training-free rule | 89.88% | 49.15% | 0.88% | 97.77% |
| Full logistic | 89.98% | 50.82% | 1.14% | 97.85% |

The rule's low false acceptance comes with a high rate of missed genuine changes. Report both rates alongside overall accuracy.

## Sensitivity to the reporting process

Online accuracy on paired conditions using the original comparison seed 608417, across all rates.

| Reports | Latest | Vote | Rule | Full logistic |
| --- | ---: | ---: | ---: | ---: |
| Base | 92.04% | 95.33% | 97.09% | 97.31% |
| One report per observed year | 92.04% | **93.98%** | 90.76% | 92.26% |
| Heavy copying | 92.04% | 91.70% | 92.58% | 93.57% |
| Frequent genuine returns | 92.04% | 95.55% | 96.25% | 97.03% |
| Shared errors between sources | 89.35% | 92.94% | 91.20% | 93.55% |

The rule falls behind latest when corroboration is absent. Compare against both latest and voting in future work, particularly for isolated changes. A rule that can reconsider a refused candidate when a later report arrives is worth evaluating on new data.

## Definitions and reproduction

- Latest stores every incoming value. Keep first never replaces it. These are explicit reference policies. Graphiti and Mem0 were not run here.
- The common waiting period uses the Phase 1 shared annual estimate of 15.29%. Initial mutability uses the supplied annual estimate for each group. Both accept when 1 − (1 − M)^elapsed reaches 25% since last replacement.
- The previous-value veto accepts any candidate that has never been superseded in the policy's stored history. A refused observation alone does not count as supersession.
- Voting accepts a candidate only if it matches at least one of the two immediately preceding reports for that fact. Reports include refused claims, copies and any earlier context within the same window. Missing years do not vote. Start with the first stored value as one report.
- The frozen rule and logistic classifier use their existing 50% thresholds. All methods receive matched reports with known fact identity. No conflict detector or source extraction is evaluated. Intervals use 2,000 paired subject bootstrap samples.

Run `.venv/Scripts/python.exe scripts/compare_baselines.py`. The [runner](../scripts/compare_baselines.py) writes summary.csv, paired.csv, conflicts.csv and online.csv under results/baselines. Conflicts records acceptance on each v2 clash. Online records whether memory was correct after each document. The original latest, rule and full logistic counts matched across all 186 comparable rows of the earlier run.
