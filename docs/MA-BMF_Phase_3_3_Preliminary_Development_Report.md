# MA-BMF Phase 3.3 — Preliminary development experiments

**Decision for researcher review.** Keep the fixed-window control, a simple latest-reference baseline and a decay candidate. The adaptive-window hypothesis lost correct service time in the primary comparison. Decay improved coverage but increased wrong service time. The preferred policy depends on the cost of a wrong answer versus withholding one.

The [initial specification](MA-BMF_Phase_3_3_Experimental_Specification.md) precedes the comparisons. The [methodology](MA-BMF_Phase_3_3_Resolver_Methodology.md) defines the mechanisms and the [decision log](MA-BMF_Phase_3_3_Research_Decisions.md) records unresolved choices. All findings below concern development data. No protected evaluation files were accessed.

## Scope and verification

The 80 configurations each processed the same 3,051 documents in 228 streams. There were 324 separate truth histories per configuration. The primary panel B contains 144 independently generated histories, 2,389 documents and 210,240 known slot-days. Its 313 known transitions include 77 silent episodes and 124 without a current true report. The latter group includes the silent cases. There are 189 first-report opportunities, 292 incorrect reports, 210 outdated reports and 29 histories with an initially wrong report.

Each method was scored after recording its decisions. The primary quantity is the mean share of known time with the correct value, using the final served state after all same-time operations. In B all horizons are equal, so the macro fraction equals the pooled duration ratio. Report-level metrics preserve the ordered post-report action. The final state is read on the last included day. The evaluator can see true boundaries for integration. The resolver can see only dates stated in public records.

The [run manifest](../results/phase3/resolver_development/20261231T184526.660858Z/manifest.json) pins the code, input hashes, test summary, seeds, configurations and output digests. The [per-history table](../results/phase3/resolver_development/20261231T184526.660858Z/per_history.csv) contains 25,920 rows. The [aggregate table](../results/phase3/resolver_development/20261231T184526.660858Z/aggregate.csv) includes regime, predicate, reporting, source-quality, dependence, initial-error and transition-availability strata. The [paired contrasts](../results/phase3/resolver_development/20261231T184526.660858Z/paired.csv), [folds](../results/phase3/resolver_development/20261231T184526.660858Z/folds.csv), [frontier](../results/phase3/resolver_development/20261231T184526.660858Z/frontier.csv), [logs](../results/phase3/resolver_development/20261231T184526.660858Z/decisions/) and [case archive](../results/phase3/resolver_development/20261231T184526.660858Z/failure_cases.jsonl.gz) support independent inspection.

![Known-time outcomes and paired mutability contrasts](MA-BMF_Phase_3_3_Development_Results.png)

## 1. Reference methods and time costs

| Method | Correct days | Wrong days | Unresolved days | Correct % | Deadline recall % | Wrong adoption % | Stale adoption % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Latest eligible reference | 140,791 | 68,347 | 1,102 | 66.97 | 35.46 | 70.21 | 42.86 |
| Retain supported incumbent | 119,489 | 88,651 | 2,100 | 56.83 | 25.88 | 13.70 | 4.76 |
| Lifetime origin support | 127,582 | 80,648 | 2,010 | 60.68 | 25.56 | 16.10 | 8.10 |
| Fixed window, document count, lead 1 | 132,818 | 53,802 | 23,620 | 63.17 | 21.41 | 20.89 | 12.86 |
| Fixed window, origin count, lead 1 | 129,197 | 56,654 | 24,389 | 61.45 | 22.68 | 27.74 | 19.05 |
| M0, origin count, lead 2 | 128,633 | 57,497 | 24,110 | 61.18 | 22.04 | 21.58 | 12.38 |
| W1 structured approximation | 140,300 | 68,838 | 1,102 | 66.73 | 33.87 | 65.41 | 42.86 |
| Annual-rate structured approximation | 121,764 | 87,374 | 1,102 | 57.92 | 29.39 | 21.58 | 10.00 |

A wrong or stale adoption is a new adoption of the named report value at its arrival. The denominator includes initial reports. A correct state already held counts as success in state recall but does not count as a new adoption. These distinctions matter for the annual adapter, which has low false adoption and considerable wrong time. Its veto blocks recovery as well as errors. A correct value at a deadline can also arise from expiry and reinitialization. The two historical adapters share structured inputs and approximate branch behavior. They supply no direct comparison with historical Graphiti or Mem0 results.

Relative to M0, latest gained 5.78 percentage points of correct time [3.41, 8.10], increased wrong time by 5.16 points and reduced unresolved time by 10.94 points. M0's conditional accuracy among answered days was 69.11% with 88.53% coverage. Comparing conditional accuracy alone would obscure missing service. Retain reduced immediate contamination but generated 42.17% wrong time. This is a counterexample to treating a low adoption rate as sufficient safety.

## 2. Evidence transformations and margins

The raw one-vote and two-vote rules differ by just 0.27 correct-time points [−0.67, 1.21]. At lead one, a 2–1 majority can displace an incumbent. At lead two it cannot. The latter reduced incorrect adoption from 81 to 63 and outdated adoption from 40 to 26. Its wrong duration nevertheless rose by 843 days. These decisions are path-dependent.

| Margin | Thresholds tested | Correct time % in threshold order |
|---|---|---|
| Raw | 1, 2, 3 | 61.45, 61.18, 60.68 |
| Log | 0, 0.25, 0.50 | 61.45, 61.45, 61.18 |
| Pair relative | 0, 0.20, 0.40 | 61.45, 61.45, 61.16 |
| All-candidate relative | 0, 0.20, 0.40 | 61.45, 61.45, 61.16 |

The log transform at 0.25 produced the same aggregate as a one-vote lead. The process has only four recurring publishers and relatively small vote counts. It gives limited leverage to distinguish the transforms. A log threshold of 0.5 and M0 have identical aggregate correctness. Pairwise normalization and all-candidate normalization also agree on the displayed outcomes. The mathematical lock-in result for large counts still applies. All raw, log and relative arms retain a 100-vote incumbent against two challengers. The current stress panel has no nearly balanced 100-versus-98 history, so it cannot quantify that particular compression effect.

## 3. Temporal mechanisms

| Method | Correct % | Wrong % | Unresolved % | Recall % | Incorrect adoption % | Stale adoption % |
|---|---:|---:|---:|---:|---:|---:|
| Hard 180, lead 2 | 47.92 | 19.34 | 32.74 | 20.77 | 35.27 | 26.19 |
| Hard 365, lead 2 | 61.18 | 27.35 | 11.47 | 22.04 | 21.58 | 12.38 |
| Hard 730, lead 2 | 63.09 | 34.38 | 2.53 | 24.60 | 17.12 | 7.14 |
| Decay 180, lead 0.25 | 66.75 | 32.73 | 0.52 | 30.99 | 41.10 | 24.76 |
| Decay 365, positive lead | 67.01 | 32.46 | 0.52 | 30.99 | 47.26 | 26.67 |
| Decay 365, lead 0.25 | 66.10 | 33.37 | 0.52 | 29.39 | 33.22 | 20.00 |
| Decay 365, lead 0.50 | 66.28 | 33.19 | 0.52 | 29.07 | 26.03 | 15.24 |
| Decay 730, lead 0.25 | 65.93 | 33.55 | 0.52 | 28.43 | 27.05 | 19.05 |
| Hybrid 365, lead 0.25 | 62.24 | 26.82 | 10.93 | 26.84 | 39.04 | 24.76 |

Decay with a positive lead gained 5.83 points [4.14, 7.58] over M0. Its 67.01% correct time is only 99 correct days above latest. It adopted 138 incorrect and 56 stale reports versus 205 and 90 for latest. The 0.50 decay margin reduced those counts further to 76 and 32. Its first-report new-adoption rate fell to 16.40%. The 0.25 hybrid lost 3.86 points [−6.11, −1.71] against the same decay without a cutoff. The hybrid reduced wrong days but increased unsupported time. The comparison spans distinct scales and operating points. It does not isolate decay from threshold by comparing 0.25 weighted units directly with two votes.

Under M0, sparse histories had 54.2% correct time and 19.9% unresolved, versus 68.2% and 3.0% for frequent histories. The 365-day decay at 0.25 reached 60.3% correct in sparse cases and 71.9% in frequent cases. Its wrong fractions were 39.2% and 27.6%. Long retention therefore trades missing answers for exposure to wrong answers. Strict reference-only interpretation reduced correct service to 58.41%. Arrival fallback had no effect in B because publication is always present. Explicit interval override was uninformative in B, which lacks bounded report intervals. The durable fixture and stress cases test it separately.

## 4. Mutability and interactions

| Rule | Correct % | Wrong % | Unresolved % | Deadline correct /313 | First-report new adoption /189 | Final correct /144 |
|---|---:|---:|---:|---:|---:|---:|
| M0 fixed | 61.18 | 27.35 | 11.47 | 69 | 42 | 87 |
| M1 window | 56.19 | 25.69 | 18.12 | 75 | 54 | 74 |
| M2 threshold | 60.73 | 27.80 | 11.47 | 69 | 43 | 88 |
| M3 combined | 55.77 | 26.17 | 18.05 | 76 | 53 | 76 |

The **primary M1 minus M0 difference was −5.00 points [−7.27, −2.76]**. M1 saved 3,483 wrong days and lost 10,506 correct days, with 13,989 additional unresolved days. It increased immediate incorrect adoptions from 63 to 69 and stale adoptions from 26 to 38. It also increased known support losses from 292 to 394. The shorter window can remove incumbent protection before a false report arrives. Its improved transition recall is real within this design, but provides an incomplete account of the cost.

| Contrast, correct-time points | All | Aligned | Neutral | Reversed |
|---|---:|---:|---:|---:|
| M1 − M0 | −5.00 | −2.74 | −4.80 | −7.45 |
| M2 − M0 | −0.45 | +0.51 | −0.35 | −1.51 |
| M3 − M0 | −5.41 | −2.83 | −5.09 | −8.32 |
| M1 − balanced assignment mean | +0.45 | +3.28 | +0.50 | −2.44 |
| M3 − M1 − M2 + M0 | +0.04 | −0.60 | +0.06 | +0.64 |

The aligned M1 comparison with M0 spans [−6.55, +1.57]. Its comparison against the 20-assignment mean spans [+1.05, +5.59]. The ranking can improve the allocation of long and short windows when it agrees with the generator, yet the common window still performs better on the observed aligned sample. The aligned-minus-reversed difference is +4.71 [0.17, 9.27]. The all-regime placebo contrast spans [−1.24, +2.14]. These development intervals condition on the chosen six predicates.

The M2 effect spans [−1.32, +0.32], and the M3 effect spans [−8.02, −2.79]. The combined interaction spans [−0.79, +0.88]. There is little evidence of an additional interaction on this outcome. The relative pair analysis gives window, threshold and combined effects of −4.49, −0.10 and −4.64 points against its own fixed control. The neutral index reproduces M0. Swapping P35 and P6 yields 57.37% with M1. Reversing the ranking yields 55.29%. Continuous index scaling yields 59.52%. Adaptive decay changes the fixed 0.25 decay result by −0.38 points [−1.78, +0.92]. The adaptive hybrid loses 5.03 points [−7.01, −2.98]. The main loss tracks hard expiry more closely than it tracks the switching margin.

## 5. Provenance, evidence reuse and privileged reliability

At lead one, document counting gained 1.72 correct-time points over origin counting. The reverse contrast is −1.72 [−2.99, −0.62]. Document counting also reduced wrong time by 1.36 points. This result challenges a blanket performance claim for deduplication. The document rule retains earlier reports from the same publisher, while the origin rule replaces them. In the independent subgroup, document counting achieved 66.5% correct versus 63.6% for origin grouping. In dependent histories the results were 59.9% versus 59.3%. This suggests a role for within-source memory. It cannot isolate copying because dependent streams have extra reports.

Masking known lineage changed the two-vote reference from 61.18% to 61.12%. The known-minus-masked interval was [−0.69, +0.79] points. The one-vote masked rule reached 61.60%. Excluding unknown origins yielded 61.18%, and liberal document fallback yielded 61.02%. The small effects reflect this design's particular provenance gaps and limited copy bursts. The targeted copy case demonstrates why an aggregate difference alone is insufficient.

Retaining rejected votes improved the one-vote rule by 2.77 points [1.08, 4.47], the two-vote rule by 2.50 [1.26, 3.69], and M1 by 2.77 [1.36, 4.19]. The one-vote rule recovered 22/29 wrong initial reports versus 18/29 under discard. Its mean time to recovery or censoring was 284 versus 400 days. Reuse also increased wrong time from 25.82% to 26.95% and raised incorrect adoptions from 72 to 81. For decay at 0.25, the reuse contrast was +1.23 [−0.48, +2.95]. Reuse helps recovery but cannot establish independence.

The [privileged diagnostic](../results/phase3/resolver_development/20261231T184526.660858Z/oracle_snapshot.csv) evaluates the M0 active positions at 1,091 contested report snapshots. It multiplies each position by the known synthetic accuracy of the original publisher. Counting ties as unsuccessful, unit weights gave 462 correct unique leaders and privileged weights gave 607. In the uniform-skill group both gave 187/416. In the mixed group the result rose from 275/675 to 420/675. Ties there fell from 243 to three. This diagnostic measures the value of additional information and tie breaking. It lacks sequential state feedback and cannot stand in for a deployed reliability model.

## 6. Detection, correction and censoring

| Method | Detected during tenure /313 | First-report correct /189 | New adoption /189 | Recovered /29 | Within 90 days /29 | Wrong switches | Within-tenure returns |
|---|---:|---:|---:|---:|---:|---:|---:|
| M0 | 176 | 64 | 42 | 21 | 1 | 69 | 92 |
| M1 | 166 | 80 | 54 | 18 | 1 | 77 | 175 |
| Unit | 180 | 69 | 46 | 22 | 3 | 97 | 120 |
| Unit, discard | 156 | 73 | 52 | 18 | 1 | 39 | 78 |
| Latest | 211 | 188 | 163 | 22 | 7 | 266 | 256 |
| Decay, positive lead | 186 | 109 | 77 | 22 | 7 | 168 | 141 |
| Decay, lead 0.50 | 174 | 64 | 31 | 21 | 3 | 80 | 39 |

A detection is the first served occurrence of the true successor during its tenure, including a value already served at the transition. It is an evaluator outcome. A report opportunity is a separate condition. A deadline is the earlier of day 90 or the last day of the episode. M0 has 54/242 complete-follow-up successes and 69/313 truncated successes. Its 137 undetected episodes include 36 administrative endings and 101 competing transitions. The mean restricted delay, capped at 90 days or the episode end, is 64.54 days for M0, 63.79 for M1 and 57.10 for latest. Successful detection delays alone would remove the missed episodes. Recovery uses the first wrong report and ends at correction, next transition or end of observation. In M0, eight of the 29 initial errors ended with a competing transition. The reported recovery rates are conditional on initial report error, including errors that a policy could abstain on.

A return within one true episode is counted when the served state revisits a nonempty value after a different answer or abstention. Wrong switches are direct nonempty replacements. Wrong reinitializations are counted separately. No scored trace retained an unsupported value. Unresolved periods can still precede a wrong reinitialization, so the switch count alone understates risk.

## 7. Matched diagnostics and targeted failures

In A each configuration yields the same 48 probe paths for each of the three worlds. At burst end M0 adopted B on 27/48 genuine worlds, 27/48 incorrect worlds and 27/48 outdated worlds. Latest adopted it on all 48 in every class. The unit rule adopted 5/12 copy challenges versus 7/12 under document counting. It adopted 8/12 independent challenges and 8/12 shared-cause challenges. Under the balanced binary diagnostic, identical action probabilities imply 50% balanced accuracy. This is an information limit, with no claim of comparative superiority.

The case archive preserves full observable timelines, evaluation-only periods, eligible and excluded IDs, group keys, weights, margins, thresholds, mutability, decisions and alternative paths. The following examples use leading characters of fictional names for readability. “High” and “low” in the archive are extrema of paired correct-time differences. The named error examples are the first qualifying histories in deterministic archive order. They illustrate mechanisms and do not estimate prevalence.

| Case and date | Evidence and decision | Interpretation |
|---|---|---|
| `missed_genuine`, 2001-01-10 | Lafa at 2000-02-20 and Mutu at 2000-12-27 each contribute one vote. M0 holds Lafa on a tie. Decay gives 0.539 and 0.974, passing its 0.25 threshold. | Mutu is true. Recency resolves the tie. |
| `decay_false`, 2003-07-06 | Three Jipe positions against two Heve within the hard window. Decay also includes older Heve. Its Heve weights are 0.948, 0.948 and 0.364, against Jipe 0.508, 0.508 and 0.734. | The 0.51 lead switches away from correct Jipe. M0 retains it. |
| `incorrect`, 2000-01-10 | One Fezi report initializes even at lead two. | Sefe is true. A minimum-origin rule abstains. |
| `wrong_incumbent`, 2000-10-02 | Puna and Vado have two each, Rece one. M0 holds Puna. | Rece is true. A correction opportunity loses to the competing leaders. |
| `outdated`, 2003-01-25 | Three Puna positions against one Vado, lead two. | M0 adopts an outdated Puna while Rece is true. |
| `M1-M0_high`, 2001-06-28 | Three Hesu positions remain under P169's 730-day window. M0 expires its last position. | Hesu is true. Correct duration is 99.5% versus 36.7%. |
| `M1-M0_low`, 2000-07-02 | P6's 182.5-day window drops the lone Lazu snapshot. The 365-day reference still supports it. | Lazu is true. M1 loses 35.9 points over the history. |
| `unit-unit_discard_high`, 2001-02-19 | Two Nuka origins against one Devi. Discard has only Devi left. | Nuka is true. Reuse reaches 78.1% correct versus 36.2%. |
| `unit-unit_discard_low`, 2001-10-18 | Two Fuku origins against one Duda. Discard sees a tie. | Duda is true. Reuse falls to 48.8% versus 79.0%. |
| `unit-unit_documents_high`, 2000-01-17 | A publisher replaces Fezi with Sefe. Origin grouping removes the older position. Document counting retains both and holds Fezi. | Sefe is true. Grouping avoids a stale self-vote. |
| `unit-unit_documents_low`, 2001-10-27 | Dume loses its remaining origin support. Keku and Kuki tie. Four earlier Dume documents still support it under document counting. | Dume is true. Origin grouping leaves the answer unresolved. |
| `abstain_tie-M0_high` and `abstain_tie-M0_low` | Equal support yields no answer when abstention is enabled. | Withholding wrong Vico prevents a false answer. Withholding correct Lugi reduces coverage. |

Panel C underscores each mechanism's limits. In `copies` three B documents collapse to one position and the unit rule holds A. Document counting accepts false B. In `coordinated` five false origins outweigh two correct ones. In `mislinked` two independent wrong reports collapse into one apparent vote. The false merge happens to protect the incumbent here, but would suppress independent truthful support under the opposite world. In `active100` a still-correct incumbent has 100 votes against two newer false reports. The hard window eventually loses support and gives only 24.9% correct service. Decay retains it for 96.1%. In `obsolete100` explicit expiry removes all 100 old votes. The successor remains unreported for a long gap, and no method can infer its name from the empty prefix. The archive contains all 36 stress cases, including future starts, withdrawal, hidden truth, ambiguity, drift and recurrence.

## 8. Development validation, resources and limitations

The fixed grid uses grouped comparisons. Each of four folds holds 36 histories, with two complete three-regime blocks per predicate. For the three hard-window scales, all folds chose 365 days when a wrong day cost twice an unresolved day. When an unresolved day cost twice a wrong day, all chose 730 days. Mean held-fold loss was 0.662 and 0.394 respectively, on different cost scales. These are illustrative internal choices. The 180-day window reduced wrong days by withholding substantially more answers.

The paired bootstrap resampled 48 predicate-specific design blocks with all regimes together, 5,000 times. Percentile intervals describe variability across those blocks. The 80-arm search creates substantial selection risk. Only the primary contrast was specified as the main scientific comparison. Secondary contrasts and extrema are exploratory. The frontier table uses correctness, recall, incorrect adoption, stale adoption and unresolved time. Its many nondominated choices illustrate the need for a loss or constraint decision.

The implementation is deterministic except for timestamps and timing diagnostics. The run passed 20 dataset and 21 resolver tests. The saved metric rows were recalculated from the compressed logs, and M0, M1, decay 0.25 and unit discard reproduced their decision paths. The original run stored all analysis traces in memory. A second run changed only diagnostic loading and verification to reduce memory. Both runs are preserved. The second run took 69.04 seconds including testing, compression, scoring and uncertainty analysis. The measured 80 public replays took 16.60 seconds in total. M0 took 0.153 seconds with 19.8 microseconds median and 41.2 microseconds at the 95th percentile per decision. Decay 0.25 took 0.422 seconds including its daily mixed-support checks. These are local Python measurements. Peak resident memory fell from 3.01 GB to 647 MB. The final artifacts occupy 109 MB, including 505,156 diagnostic records. The seven configuration and metric tables reproduced byte for byte. The [timing file](../results/phase3/resolver_development/20261231T184526.660858Z/timing.csv) records per-method costs.

No claims about real publisher skill, real-world mutability, generalization to unseen predicates, downstream QA or end-to-end baseline superiority follow from these data. The six predicate rankings and simulated processes intentionally restrict the study. A later common-text evaluation needs real framework environments, frozen extraction and readout, and independent evaluation custody. Before any protected run, approve error costs, minimum coverage, event and correction deadlines, and the comparison family. The current study supports a narrow candidate shortlist for review.
