# Phases 1 and 2 · Mutability and claim history

**Keep the initial relation rate as the baseline. Test the age of a previously held value further.** The relation rate saved nine decisions over a common waiting period on the same 92 conflicts. Remembering superseded values saved another four on balance, but the improvement is uncertain. Counting past replacements alone gave no consistent gain. No production rule has been changed.

## What was measured

The Wikidata synthetic v2 development stream has 317 observations. Perfect fact and value IDs remove extraction and conflict detection from both experiments. No held-out evaluation or Graphiti run is included.

- **Fixed decisions.** Before every report, all rules see the same last verified value, its earlier verified transitions and the previous reports, including rejected ones. Earlier labels update this reference state only after scoring. Skip 54 initial observations and 171 matching reports. The remaining 92 conflicts span 19 subjects. A correct decision accepts a true incoming value or refuses a false one.
- **Sequential memory.** Each rule starts with the first observed value and lives with its own decisions. Only matching reports confirm the incumbent. The scorer checks the stored value after each document about that fact. A policy can correctly refuse a false claim and still have the wrong answer.
- **Exceptions.** DEV0257 has neither value correct. DEV0107 and DEV0267 have no active timeline value. All three are labeled negative claims. Only the latter two are excluded from state scoring, giving 315 scorable observations. Dropping all three from the fixed comparison yields shared 63/89, initial 72/89 and previous value penalty 76/89.
- **Uncertainty.** Paired percentile intervals resample subjects with replacement 5,000 times using seed 42. These are exploratory estimates from one small generated stream. They omit uncertainty from dataset generation, prior estimates and model selection.

## Phase 1 · Does the type of fact help?

For elapsed years t, the score is 1 − (1 − M)^t. Replace at 25% or more. The shared baseline uses the unweighted mean of the seven annual probabilities, 15.29%. The initial rule uses the original per-relation estimates. Both measure elapsed time since the last observed replacement, starting at the first observation.

| Rule | Correct / 92 | True accepted / 61 | Wrong accepted / 10 | Stale accepted / 21 | Best dev correct | Correct state / 315 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Latest | 61 | 61 | 10 | 21 | 61 | 286 |
| Retain | 31 | 0 | 0 | 0 | 31 | 176 |
| Shared rate | 65 | 43 | 3 | 6 | 69 | 283 |
| Initial relation rate | 74 | 51 | 1 | 7 | 75 | 285 |
| Initial rate since confirmation | 63 | 37 | 1 | 4 | 66 | 268 |

At 25%, the relation rate improved fixed accuracy by 9.8 percentage points over the shared rate (paired 95% interval +2.33 to +19.70). It won 12 disagreements and lost three. Even allowing each rule its best development threshold, the difference was six decisions. At equal recall of 51/61, the shared rate accepted 16 false claims and the relation rate accepted eight. The shared threshold there was 14.85%, versus 25% for the initial rate.

All 2,520 distinct assignments of the seven estimates to relations were scored at 25%. The original ordering alone reached 74. This checks ordering on these examples. It cannot establish that the LLM's numerical probabilities are calibrated or that other streams will behave similarly.

| Relation | Annual M | Shared correct | Initial correct | With previous value penalty |
| --- | ---: | ---: | ---: | ---: |
| Head coach | 33% | 10/20 | 16/20 | 16/20 |
| CEO | 13% | 7/9 | 7/9 | 8/9 |
| Chairperson | 22% | 12/14 | 12/14 | 12/14 |
| Head of government | 25% | 16/23 | 17/23 | 18/23 |
| Head of state | 12% | 16/20 | 17/20 | 19/20 |
| Capital | 1% | 3/4 | 3/4 | 3/4 |
| Birthplace | 1% | 1/2 | 2/2 | 2/2 |

Six of the nine net gains came from head coaches. The two rarest relations contain only six conflicts. On capitals, the initial rule prevented a wrong replacement but also blocked the only genuine move. The evidence is too thin for a claim about rare facts.

**Error audit at 25%.** All ten genuine changes missed by the initial rule were below their relation's waiting period. These were DEV0023, 0024, 0063, 0085, 0134, 0211, 0225, 0244, 0259 and 0296. DEV0063 scored 5.55% despite 5.68 years passing. DEV0225 was just below threshold at 24.33%. The fabricated value DEV0113 passed at 59.64% after 3.15 years. The seven stale acceptances were DEV0070, 0167, 0242, 0261, 0267, 0271 and 0300. Time alone cannot tell a stale report from a genuine return.

## Phase 2 · Which history helps?

Each row changes one part of the initial rule. The fixed history uses verified transitions. The sequential history uses accepted transitions. Differences across the two columns also reflect the change of outcome being measured.

| Rule | Correct / 92 | True accepted | Wrong accepted | Stale accepted | Best dev correct | Correct state / 315 | Unresolved at end |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial rate | 74 | 51 | 1 | 7 | 75 | 285 | 5 |
| Previous value penalty | 78 | 50 | 1 | 2 | 79 | 290 | 2 |
| Candidate repeats | 74 | 51 | 1 | 7 | 75 | 287 | 5 |
| Incumbent support | 72 | 47 | 1 | 5 | 76 | 283 | 5 |
| Independent sources | 74 | 51 | 1 | 7 | 75 | 285 | 5 |
| Original look-back | 72 | 53 | 3 | 9 | 73 | 287 | 5 |
| Smoothed, 1 prior year | 61 | 43 | 3 | 10 | 68 | 190 | 14 |
| Smoothed, 5 prior years | 71 | 53 | 3 | 10 | 74 | 284 | 6 |
| Smoothed, 20 prior years | 74 | 53 | 2 | 8 | 75 | 286 | 5 |

**Previous values.** For a candidate last superseded a years ago, divide the initial odds by 1 + 3/(1+a). This heuristic weakens with age. It avoided five stale acceptances and lost one true return, a net +4.35 points versus initial (95% interval −1.03 to +9.62). At matched recall of 51/61, false acceptances fell from eight to three on dev. The state advantage over latest was 4/315 (95% interval −3.50 to +5.28 points). Ten error episodes recovered after a median of 730 days and two remained unresolved. Latest recovered 22 after a median of 607 days with five unresolved. Delay measures the gap between observed incorrect and next observed correct state, including recovery through subsequent real changes.

Hungary illustrates the cost. The stale DEV0053 fell from 8.44% to 2.72%, already a refusal. The genuine return DEV0100 fell from 27.20% to 21.88% and was refused even after almost eight years away. In sequential replay the rule then accepted a stale DEV0110, refused DEV0123 and recovered at DEV0153 in 2014. The score explains the rejection. It does not imply a 78.12% probability of misinformation.

**Recent support.** Convert the initial score p to an adjusted score pF/(1−p+pF). Double odds per earlier candidate report, or halve them per extra incumbent confirmation, capped at three. Count only the last year since the latest replacement. The source variant counts distinct known earlier origins other than the incoming origin, requiring known incoming provenance. All multipliers are illustrative, untrained choices. The fixed stream has zero recent candidate repeats in this window and lacks provenance. Only after earlier refusals do candidate repeats change sequential outcomes. The independent-source row therefore gives no estimate of the usefulness of provenance.

**Turnover.** The original simulator uses a three-change look-back. Smoothing uses (k × initial rate + transitions)/(k + elapsed years since first report). Sparse reporting makes elapsed years a poor exposure estimate. A positive prior prevents exact zero for positive M but does not ensure recovery. With zero transitions the smoothed score approaches 1 − exp(−k × initial rate). For a CEO at 13% and k = 1 this limit is 13%, below threshold forever. Avoid assuming smoothing fixes permanent refusal.

### Controlled scenarios

The runner also exercises 16 constructed sequences with M = 33%. These are behavior checks, separate from measured dev accuracy.

- At years 0.3 and 0.5, B followed by B raises the second score from 18.15% to 30.72%. B followed by C leaves C at 18.15%. Repeated reports also correct an initially wrong A after half a year versus one year under the initial rule.
- At years 0.1, 0.2 and 0.4, three distinct origins produce 41.00% on the third claim. One copied origin produces 14.80%. Counting reports alone accepts the copied falsehood. Changing source IDs is only meaningful when the IDs represent genuinely independent origins.
- Confirming A at year 0.8 causes the support rule to refuse B at year 1. Without that confirmation it accepts. On dev, resetting the entire clock at confirmation missed 14 additional genuine changes.
- With the same last replacement at year 3, the five-year smoother scores the next change at year 3.7 at 21.46% after one transition and 33.13% after three.
- The original look-back reaches zero after a quiet window. It refuses B at years 8, 9 and 20. The five-year smoother accepts at year 8. The same look-back failure occurs with a ten-year observation gap. In rapid succession the initial rule misses three early changes before recovering at year 1.
- Separate artificial quality and date checks use F = q/(1−q) with supplied quality 0.9 or 0.1, or F = 4 for a transition dated after the incumbent and no later than now, 0.25 otherwise. Neither signal is available for a real accuracy comparison here.

## Reproduce and inspect

From the repository root with the project Python environment, run

```powershell
.venv/Scripts/python.exe scripts/history_dev.py
.venv/Scripts/python.exe -m unittest discover -s tests
.venv/Scripts/python.exe simulator/serve.py
```

Use the printed simulator URL. Select **Try repeated reports**, then change the decision rule to **Initial rate** to compare the same claims. Blank names remain unique. Date and elapsed years share an origin of 2000-01-01 and use 365.25 days per year. Matching observations are confirmations and are excluded from replacement counts.

[Runner](../scripts/history_dev.py) writes reproducible CSVs under the ignored results/history-dev directory. Conflicts contains shared inputs and scores. Decisions and disagreements identify individual errors. Summary, relations, shuffled and sweep contain aggregate comparisons. Sweep checks observed cutoffs plus 0, 0.25 and 1, breaking accuracy ties by higher recall then higher threshold. Matched comparisons minimize false accepts at the closest attainable recall at or above 51/61. Sequential and trace contain online outcomes. Fixtures contains every synthetic step. Development-selected cutoffs are optimistic and should be frozen before independent evaluation.

**Next research decision.** Retain the time-only and relation-specific controls. Test previous-value age against actual returns, stale repeats and corrections in a larger sample before adopting a penalty. Include more rare changes and known provenance. The observed gains do not yet justify changing the deployed policy.
