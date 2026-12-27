# Can we replace the fitted classifier with a formula?

**The hand-specified rule is worth keeping as a research candidate.** It rejected more stale reports than the frozen logistic classifier. It also missed more real changes. On the small reserved stream its two extra correct conflict decisions did not translate into better memory. On fresh simulated rare facts the difference in accuracy was less than a tenth of a percentage point.

Commit `5979de6` froze the [protocol](../docs/training-free-protocol.md), [formula](../src/mabmf/training_free.py), [coefficients](../scripts/frozen_phase3.json) and [runner](../scripts/compare_training_free.py) before scoring. No fitting, threshold tuning or coefficient changes were done on the evaluation sets. **The v2 test split has now been used.** Future design changes need new validation.

## How to calculate the score

Let M be the estimated probability of at least one change in one year, n the number of past replacements, T the elapsed years from the first observation through the last confirmation, and d the years since that confirmation. A replacement counts as a confirmation. Exclude the current unobserved gap from T.

**1. Estimate the chance of any change.**

$$q=1-\left(\frac{1-M+MT}{1-M+M(T+d)}\right)^{1+n}$$

This is the posterior predictive probability of at least one Poisson event using a Gamma prior with shape 1 and rate (1−M)/M in years. It reproduces M for a fresh fact after one year. Each observed replacement increments the shape. With positive M, long stability lowers the rate without making further changes impossible. If M is zero the rule assumes changes are impossible. This model assumes the incumbent was credible. Corrections of wrong memories need a separate path. Sparse observation can miss changes and treating accepted replacements as real can reinforce earlier mistakes.

**2. Compare explanations for the incoming claim.**

Let e be the assumed error probability of a report, 0.10 by default. Give the incoming claim a genuine weight G = q(1−e)g and an error weight F = ef.

| Candidate type | g, share of genuine transitions | f, share of errors |
| --- | ---: | ---: |
| No previous replacement | 1 | 1 |
| New value after turnover | .90 | .50 |
| Previously superseded value | .10 | .50 |

For an additional independent current report let c = e for a previously held candidate, or e/10 otherwise. Use L = (1−e)/c for agreement and L = e/(1−c) for disagreement. Set L = 1 if there is no extra report, its origin is unknown, or it is a copy. This assumes agreement on a particular fabricated value is rarer than agreement on a real former value.

**3. Decide.**

$$B=\frac{GL}{GL+F}\qquad \text{replace if }B\geq 0.50$$

For M = 1%, n = T = 0 and d = 1, q = 1%. The first claim gets 0.009/(0.009 + 0.10) = **8.26%**. A copy leaves that unchanged. Independent agreement makes L = 90, so B becomes 0.81/(0.81 + 0.10) = **89.01%**. The large swing comes directly from assuming only a 1% chance of independently matching a novel error. It is a modeling judgment. These scores are conditional on the assumed reporting process and lack real-world calibration.

## Same unseen claims, two ways to score

For fixed decisions all methods start each conflict with the same earlier verified history. A simulated year ends in an audit after scoring. In the dated benchmark, only earlier true claims enter the fixed reference memory. The online replay instead uses each method's decisions, with no access to correctness labels. It checks the current value after every observation. Each comparison uses identical value IDs, timestamps and available evidence. No extraction system is involved.

### Wikidata synthetic v2 test

The previously reserved 318-document stream has 95 fixed conflicts across 27 subjects, with no subject overlap with v2 dev. Value histories come from Wikidata, with generated dates of reporting and generated errors. The original M estimates are used for both methods. There are no within-window corroboration or source fields. For logistic features, subannual gaps are outside the annual training range. Log inputs have a one-day minimum.

| Rule | Correct decisions | Genuine accepted | Never-true accepted | Stale accepted | Correct online |
| --- | ---: | ---: | ---: | ---: | ---: |
| Training-free | 66/95 | 42/57 | 13/19 | 1/19 | 276/318 |
| Full logistic | 64/95 | 46/57 | 13/19 | 7/19 | 280/318 |
| Logistic without M | 52/95 | 33/57 | 12/19 | 7/19 | 239/318 |
| Latest | 57/95 | 57/57 | 19/19 | 19/19 | 280/318 |

The training-free advantage in fixed accuracy was +2.11 percentage points (paired subject bootstrap 95% interval −2.41 to +5.21). In online accuracy it was −1.26 points (−2.91 to +0.33). The difference in never-true acceptances was zero. **All six avoided false acceptances came from stale reports.** Capital and birthplace produced seven wrong claims combined and no genuine changes. This stream cannot establish real rare-change recall.

### Fresh simulation

A new seed, 608417, generated 90,000 entities over 30 years. The generator and its assumptions were familiar from [Phase 3](phase3-data.md). None of the entities were used to fit the classifier. Rare groups have annual mutability 0.5%, 1% or 2%, excluding the immutable control.

| Panel and rule | Fixed accuracy | Genuine accepted | False accepted | Balanced accuracy | Brier ↓ | Online accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All · training-free | 88.74% | 78.88% | 4.78% | 87.05% | .0837 | 97.09% |
| All · full logistic | 89.12% | 83.00% | 6.86% | 88.07% | .0812 | 97.31% |
| Rare · training-free | 89.66% | 47.79% | 0.83% | 73.48% | .0794 | 97.71% |
| Rare · full logistic | 89.73% | 49.27% | 1.08% | 74.10% | .0784 | 97.79% |
| Rare · logistic without M | 88.37% | 58.15% | 4.76% | 76.69% | .0881 | 97.72% |

Across all 191,124 conflicts the rule trailed full logistic by 0.38 points (95% interval −0.47 to −0.29). Among 115,056 rare conflicts it trailed by 0.072 points (−0.145 to +0.004). This is not an equivalence test. It prevented 233 false replacements and missed 316 extra genuine changes. At equal per-error costs logistic won. In this fixed rare sample the rule would have lower cost if a false replacement cost more than 316/233 ≈ 1.36 times as much as a missed change. This calculation excludes downstream recovery costs.

### Where the rule is fragile

| Rare condition | Rule accuracy | Logistic accuracy | Rule recall | Rule false acceptance |
| --- | ---: | ---: | ---: | ---: |
| Errors correlated with turnover | 78.29% | 78.82% | 50.31% | 0.94% |
| Heavy copying | 83.63% | 83.75% | 18.20% | 1.49% |
| Frequent returns | 88.97% | 89.62% | 43.55% | 0.81% |
| Noisy initial mutability | 87.71% | 86.08% | 47.42% | 3.13% |
| Shared errors across nominally independent reports | 78.50% | 77.74% | 49.11% | 16.66% |
| Single report | 82.67% | 82.78% | 13.26% | 1.56% |

These are paired stresses, not extra independent samples. The primary rule assumes 10% reporting error. At 5% assumed error its base rare recall rises to 59.26% with 3.81% false acceptance. At 20% assumed error recall drops to 39.31% with 0.11% false acceptance. No variant was selected on test. The next priority is measuring source error and dependence independently and handling corrections, especially when few reports arrive.

## Reproduce or explore

Run `.venv/Scripts/python.exe scripts/compare_training_free.py` from the project root. The script loads the saved coefficients without training. Under results/training-free it writes scores.csv, paired.csv, per-event test_conflicts.csv and test_online.csv, plus base.npz for the simulation. Intervals use 2,000 paired subject bootstrap samples.

Run `.venv/Scripts/python.exe simulator/serve.py` and select **Training-free · change and evidence**. Hover a point to see the change probability, evidence multiplier and competing weights. The simulator uses the most recent other known origin after confirmation within a year as the extra report. Source IDs should identify original reporting, including copies under the same ID. The benchmark uses supplied within-window provenance. The original simulator remains the default and Graphiti is unchanged.
