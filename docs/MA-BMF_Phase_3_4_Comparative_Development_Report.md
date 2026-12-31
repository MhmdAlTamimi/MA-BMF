# MA-BMF Phase 3.4 — Comparative development report

**Recommendation for review.** Retain latest eligible reference, G3_W1 and G2_D0_hybrid. G3_W1 reduced incorrect adoption from 70.21% to 32.19% at the same coverage as latest. Its advantage in correct time is uncertain, and its 90-day recall is lower. The hybrid reduced wrong time further at the cost of more unresolved days. The observed results favor fixed temporal parameters and eligible reuse.

[Specification](MA-BMF_Phase_3_4_Experimental_Specification.md) · [Audit and amendments](MA-BMF_Phase_3_4_Audit_Findings_and_Resolutions.md) · [Methodology](MA-BMF_Phase_3_4_Refined_Resolver_Methodology.md) · [Decisions](MA-BMF_Phase_3_4_Research_Decisions.md) · [Proposed freeze](MA-BMF_Phase_3_4_Proposed_Methodology_Freeze.md)

![Shares of correct, wrong and unresolved service time and paired changes in correct time and deadline recall relative to latest](../results/phase3/refinement_development/v4/service.png)

## E0–E1. Scope, reproduction and corrections

The [historical archive](../results/phase3/resolver_development/20261231T184526.660858Z/manifest.json) and [new run](../results/phase3/refinement_development/20261231T220027.989625Z/manifest.json) contain 80 configurations each. The new grid includes 14 references, 47 additional ordinary configurations and 19 additional balanced ranking assignments. The original adaptive assignment completes the 20-way placebo comparison. The budget ended at the specified 80. All 3,051 documents in 228 observable streams were processed per configuration. Truth was joined after replay.

The [reference check](../results/phase3/refinement_development/20261231T220027.989625Z/reference_check.csv) matched every common historical field across 4,536 comparisons. All 14 traces matched after omitting run identity, latency and the new path annotations. I01 added explicit subdaily scheduling. All development times were on the daily grid. I02 removed support from known withdrawn chains. Neither of the two retractions affected such a chain. I06 separated arrival and learning. All 2,389 B reports shared those clocks. I05 affects verification and I07 affects selection. The policy differences below therefore have a common corrected reference. Exact fractional inferred expiry separately changed M1 from 56.19% to 56.15% correct.

The first run failed while exporting an authored regression with inconsistent missing-field flags. The [audit](MA-BMF_Phase_3_4_Audit_Findings_and_Resolutions.md) records the fix and additional test. All ten non-timing CSVs matched between the incomplete attempt and the second run. The final consistency check then exposed a fractional-duration aggregation error in M1_exact. A third run corrected that sensitivity using the same grid. Only the M1_exact duration totals, conditional accuracy and delay summaries changed in the aggregate and frontier tables. The other eight non-timing CSVs were byte-identical to the second run. The reporting supplement added shortlist contrasts for event rates and structured V4 exports after replay. No further grid search occurred.

## Primary panel and measurement

Panel B has 144 independent synthetic histories, 2,389 documents and 210,240 known slot-days. All 324 development truth histories have zero unknown-truth duration. The three service fractions sum to one within each history. Their means also equal pooled ratios in B because each horizon is 1,460 days. Coverage is correct plus wrong. Conditional accuracy uses answered time only. The evaluator uses the last state at each timestamp for service and the ordered post-report state for adoption.

There are 313 transitions, including 77 silent episodes and 124 without a true current report. The latter count includes the silent episodes. First-report acceptance measures a new adoption at the first true current report among 189 opportunities. Deadline recall measures correct service on day 90 or the last included day of a shorter tenure. It includes unreported transitions. Detection measures ever reaching the correct state during the episode. A transient success can therefore count toward detection and fail at the deadline. Among the 313 episodes, 242 have complete 90-day follow-up. A later transition precludes detection for the preceding episode. The horizon censors remaining failures. Restricted detection delay stops at the earliest of detection, episode end and day 90. Recovery delay includes time to episode end for the unrecovered cases.

Incorrect and outdated adoption use 292 and 210 reports, respectively. They count the first switch to that report's value at the report action. Exposure also counts holding or later serving that value within the episode through day 90. Initial-error recovery uses 29 histories. A wrong switch includes direct changes from a served value to an incorrect value. A wrong re-entry after an empty period is tracked separately. Oscillation counts returns to a previously served value within an episode.

The [aggregate results](../results/phase3/refinement_development/20261231T220027.989625Z/aggregate.csv) include predicate, regime, frequency, quality, dependence, initial error and reporting-availability strata. [Per-history metrics](../results/phase3/refinement_development/20261231T220027.989625Z/per_history.csv) preserve denominators and individual outcomes. Absent sparse counters represent zero. Undefined rates have no denominator.

## E2–E4. Evidence units and temporal policies

All entries below are percentages. D0 uses a unique positive leader for unsupported entry. Supported switches require a positive lead. W0 uses a 365-day window. W1 uses decay with a 365-day half-life. W2 combines both. G0 counts documents, G1 uses the latest origin position, G2 retains distinct observable roots and G3 limits total origin mass.

| Policy | Correct | Wrong | Unresolved | 90-day recall | Incorrect adoption | Outdated adoption |
|---|---:|---:|---:|---:|---:|---:|
| G0_W0 | 63.17 | 25.59 | 11.23 | 21.41 | 20.89 | 12.86 |
| G0_W1 | 67.03 | 32.45 | 0.52 | 27.48 | 31.16 | 19.05 |
| G0_W2 | 63.35 | 25.72 | 10.93 | 25.56 | 39.38 | 24.29 |
| G1_W0 | 61.45 | 26.95 | 11.60 | 22.68 | 27.74 | 19.05 |
| G1_W1 | 67.01 | 32.46 | 0.52 | 30.99 | 47.26 | 26.67 |
| G1_W2 | 62.92 | 26.15 | 10.93 | 29.07 | 53.77 | 30.95 |
| G2_W0 | 62.91 | 25.82 | 11.27 | 20.13 | 21.23 | 13.33 |
| G2_W1 | 67.20 | 32.28 | 0.52 | 26.52 | 31.51 | 20.95 |
| G2_W2 | 63.31 | 25.76 | 10.93 | 25.88 | 38.36 | 23.81 |
| G3_W0 | 61.94 | 26.84 | 11.22 | 21.41 | 24.66 | 12.86 |
| G3_W1 | 68.21 | 31.27 | 0.52 | 29.07 | 32.19 | 19.05 |
| G3_W2 | 63.08 | 25.99 | 10.93 | 25.24 | 42.12 | 21.43 |

At equal weights, G2 gained 1.46 correct-time points over G1 and reduced wrong time by 1.13. Its correct-time change against documents was −0.27 points. The G2 gain over G1 was concentrated in independent histories (66.49% versus 63.64%). In dependent histories, the difference was 59.33% versus 59.27%. Frequency and quality vary with the synthetic streams. These strata alone cannot isolate the effect of dependence.

The [multiplicity audit](../results/phase3/refinement_development/20261231T220027.989625Z/multiplicity.csv) uses true lineage only after replay. Across 3,890 B snapshots, the position counts below sum all active groups. Repeated root and origin counts refer to snapshots with at least one duplication. Copy positions use the evaluator's underlying assertion identifier and can include copies with hidden links.

| Unit | Positions | Effective mass | Copy positions | Repeated root | Repeated origin | Repeated cause |
|---|---:|---:|---:|---:|---:|---:|
| G0 | 17,391 | 17,391 | 1,723 | 1,200 | 2,663 | 1,169 |
| G1 | 10,221 | 10,221 | 718 | 416 | 621 | 658 |
| G2 | 16,386 | 16,386 | 718 | 621 | 2,542 | 1,169 |
| G3 | 16,386 | 10,221 | 718 | 621 | 2,542 | 1,169 |
| G2 masked | 10,033 | 10,033 | 905 | 575 | 804 | 607 |
| G2 strict exclusion | 15,668 | 15,668 | 0 | 0 | 2,449 | 1,169 |

The G0 to G2 difference removes 1,005 copy positions. G1 to G2 restores distinct reports from recurring publishers and changes how conflicting positions coexist. In G2 the remaining 718 copy positions are a warning about incomplete attribution. Strict exclusion removed repeated roots here and reached 62.82% correct. Counting unknown documents individually reached 62.78%. Masking origins and copy links changed G2 by −1.31 points [−2.74, 0.00]. G3's cap reduces mass without removing distinct positions. It cannot identify coordination among apparent independent origins.

### Entry safeguards

The [path counts](../results/phase3/refinement_development/20261231T220027.989625Z/paths.csv) distinguish the original reason and the actual history of service. M0's 262 initializations and 153 reinitializations included 144 first entries and 271 later entries. The latter included 193 window losses and 78 origin-position changes. Only 46 of 461 accepted changes were threshold-controlled switches. Of 248 threshold attempts, 202 failed to switch. The four entry comparisons below use G2, a two-vote lead and equal weighting.

| Rule | First / wrong | Re-entry / wrong | Supported switch / wrong | Blocked entries | Correct % | Wrong % | Unresolved % | Recall % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D0 | 144 / 29 | 200 / 62 | 83 / 19 | 0 | 61.78 | 27.03 | 11.19 | 19.49 |
| D1 | 142 / 27 | 99 / 22 | 67 / 14 | 347 | 48.66 | 19.53 | 31.80 | 15.97 |
| D2 | 144 / 29 | 121 / 28 | 72 / 15 | 253 | 54.05 | 22.33 | 23.62 | 15.65 |
| D3 | 144 / 29 | 127 / 32 | 77 / 17 | 188 | 54.94 | 23.37 | 21.69 | 16.61 |

D2 required a two-vote lead after prior service. D3 required two positions after prior service. Their wrong-duration reductions were 4.69 and 3.65 points, with unresolved increases of 12.43 and 10.50. Guarding entry controls more decisions than adjusting supported switching alone. A safeguard can also delay correct restoration. With continuous G2 decay and a 0.25 lead, D3 and D0 had identical outcomes because no unsupported re-entry occurred. The hybrid version of D3 blocked 189 entries. A known expiry or withdrawal removes eligibility immediately. An inferred age cutoff indicates reduced relevance. A continuously decayed answer remains exposed to full wrong-time penalties.

### Weighting and operating points

G2 decay gained 4.29 correct points [1.86, 6.79] over equal weights. It also added 6.46 wrong points [3.82, 9.11] and cut unresolved time by 10.75 points. The hybrid gain was 0.40 [−0.65, 1.41]. Against latest, G2 decay gained 0.23 points with lower recall. The [nearest operating points](../results/phase3/refinement_development/20261231T220027.989625Z/nearest.csv) show signed residual gaps. At the same 99.48% coverage, G2_D0_decay lost 0.29 correct points and 8.95 recall points, while reducing incorrect and outdated adoption by 48.63 and 25.24 points. G2_W1 matched wrong time within 0.23 points. Even the nearest G2 decay recall was 7.67 points below latest. The nearest adoption comparison used the sum of the absolute gaps for the two error classes. Simultaneous matching was unavailable.

With G2, D3 and decay, raw 0.25 reached 66.68% correct and 26.52% recall. Pair-relative 0.2 reached 64.99% and 24.92%. Log 0.25 reached 65.08% and 24.92%. Their incorrect adoption rates were 21.58%, 19.18% and 18.15%. Their outdated rates were 17.62%, 9.05% and 10.48%. All had 99.48% coverage. The 180, 365 and 730-day half-lives yielded 68.15%, 66.68% and 65.22% correct time at this raw threshold. A shorter half-life increased response to recent reports. The stress cases include large pools with wide margins, leaving close high-volume races underexplored.

The [historical oracle](../results/phase3/resolver_development/20261231T184526.660858Z/oracle_snapshot.csv) found 275/675 correct unique leaders under equal weights and 420/675 under privileged skill weights in heterogeneous snapshots. Uniform skills produced 187/416 in both conditions. These are point-in-time outcomes with simulated accuracy available. They motivate an externally grounded reliability study. The current resolver has no such evidence.

## E5. Mutability after refinement

The contextual index changes half-life from 365 days to 182.5 for high and 730 for low. The mild variant uses half the log-scale shift. The threshold variant moves a two-vote lead to one or three. The adaptive window changes the hard cutoff instead. The index is a ranking. The true regime and simulated transition intensity are evaluator-only attributes.

| Correct-time change in points | All [95% interval] | Aligned | Neutral | Reversed |
|---|---:|---:|---:|---:|
| M1 − M0 | −5.00 [−7.22, −2.69] | −2.74 | −4.80 | −7.45 |
| D3 adaptive window − fixed | −6.26 [−9.41, −3.21] | −2.80 | −5.49 | −10.48 |
| D3 adaptive decay − fixed | −0.12 [−1.43, +1.13] | −0.36 | +1.16 | −1.15 |
| D3 adaptive decay − balanced assignment mean | −0.13 [−1.07, +0.83] | +0.68 | +0.01 | −1.07 |
| D2 adaptive threshold − fixed | +0.95 [−0.95, +2.77] | +2.11 | +2.45 | −1.72 |
| D3 adaptive threshold − fixed | +0.55 [−0.43, +1.45] | −0.01 | +2.03 | −0.37 |

The [paired output](../results/phase3/refinement_development/20261231T220027.989625Z/paired.csv) includes regime-specific intervals. M2 lost 0.45 points [−1.32, +0.30] and M3 lost 5.41 [−7.97, −2.73]. Mild, noisy and reversed decay changed correct service by −0.38, +0.18 and +0.14 points. The adaptive half-life effect was identical for D0 and D3. A ranking may carry context, as suggested by the original aligned M1 advantage over placebo. The fixed control still won in that regime. The threshold tests increase the opportunities for an adjustment to matter, especially for D2, yet the resulting gains are uncertain. Coarse lead changes, dominance of entry decisions and expiry interact. These experiments leave the information content of the ranking open. They provide little reason to add it to an operational policy.

## E6. Reuse and recovery

| Reuse versus discard | Correct change [95% interval] | Wrong change | Recovery | Incorrect adoptions | Outdated adoptions |
|---|---:|---:|---:|---:|---:|
| G1 equal | +2.77 [1.13, 4.47] | +1.13 | 22 vs 18 | 81 vs 72 | 40 vs 33 |
| G2 equal | +5.88 [3.06, 8.81] | −0.37 | 22 vs 16 | 62 vs 47 | 28 vs 22 |
| G2 D3 decay | +5.58 [2.09, 9.19] | −5.58 | 22 vs 19 | 63 vs 52 | 37 vs 11 |

G2 equal reuse reduced wrong service by 768 days, with an interval of [−2.99, +2.24] points. The D3 decay improvement came entirely from reduced wrong service. G2 equal recovery delay averaged 279 days with reuse and 487 with discard, including censored cases. Immediate false adoption increased in both G2 comparisons. The distinction between a harmful switch and the duration of its consequences matters. Discard removes the voting rights of eligible losing observations, keeping the raw ledger intact. A second report may eventually make a previously rejected value the correct leader.

## E7. Interactions and uncertainty

The estimator averages within-history differences across 48 predicate × frequency × quality × dependence blocks, containing three regimes each. Five thousand paired bootstrap draws with seed 34017 resample eight blocks within each of six predicates. For event rates, the [shortlist supplement](../results/phase3/refinement_development/v4/shortlist_pairs.csv) recomputes numerator and denominator within each resample. Daily queries and documents are correlated observations. The intervals are pointwise 95% percentile intervals. The prespecified E2 contrast is the G2 versus G1 comparison under W0. Remaining contrasts, conditional rankings and post-replay summaries are exploratory. The intervals do not adjust for multiple comparisons or selection and describe this design's variation. The previous study's different seed explains small changes in historical interval endpoints.

| Difference of paired differences | Correct points [95% interval] | Interpretation |
|---|---:|---|
| Grouping × weighting | −1.27 [−3.17, +0.60] | G2's advantage over G1 was smaller with decay. |
| Expiry × re-entry | −5.88 [−7.55, −4.28] | D3's cost appeared when hybrid expiry created re-entries. |
| Mutability × weighting | +6.14 [+3.18, +9.12] | Adaptive decay lost less than adaptive expiry. This comparison also changes the lead scale. |
| Mutability × entry | 0.00 [0.00, 0.00] | D3 had no opportunity to change decay entry. |
| Reuse × grouping | +3.11 [+1.05, +5.10] | The gain from reuse was larger for roots than for latest-origin positions. |

### Information limits and stress

Panel A uses 48 public streams, each with three evaluator worlds. All 80 configurations produced identical probe and burst actions within each triple. At burst end latest accepted 48/48, G2_W0 27/48, G3_W1 26/48 and the hybrid 31/48 in each of the genuine, incorrect and stale classes. The same action can be right in one world and wrong in another. The trials test observability and action consistency. The count of independent inputs is 48.

Panel C has 36 targeted histories. In `copies`, document counting reached 2.26% correct and G2_W0 reached 24.93%. G3_W1 reached 2.19% because a single fresh wrong position outweighed an older correct one. In `coordinated`, G3_W1 scored 2.12% and latest 93.63%. The five distinct false sources outvoted the two valid ones. In `mislinked`, collapsing two genuinely distinct reports can suppress support. The outcome depends on which value is true. In `active100`, continuous capped decay preserved 96.10% correct time versus 24.93% under G2_W0. In `obsolete100`, explicit expiry removed the old support, leaving G3_W1 at 45.62% correct. The unreported successor cannot be recovered from these observations. These cases carry no selection weight.

### Failure timelines

The [authored regressions](../results/phase3/refinement_development/20261231T220027.989625Z/regressions.json), [58 development timelines](../results/phase3/refinement_development/20261231T220027.989625Z/failure_cases.jsonl.gz) and [original case archive](../results/phase3/resolver_development/20261231T184526.660858Z/failure_cases.jsonl.gz) preserve visible records and evaluator truth separately. Each trace links report IDs to groups, eligibility, exclusions, weights, scores, margin, threshold, prior value, decision path and outcome. The paired archive includes both ends of 11 contrasts and all 36 stress histories. The named cases below are mechanism illustrations. Fictional values are abbreviated. Historical examples use the original Phase 3.3 names.

| Case and time | Observable evidence, action and evaluator result |
|---|---|
| I01_expiry and I01_activation, Jan 1 2000 | A ends at noon. The former exact-match queue kept it through the next read. With the ordered queue its score disappears at noon. In the future-start case, B activates at noon with unit weight and the true state changes to B. No new report is needed. |
| I02_root and I02_late, Jan 2–3 2000 | R1 and its pure copy supply A. Withdrawal previously left the copy eligible. The new rule removes both when the link is visible. A remains true in the authored world. A late link removes support on day three only. |
| I03_unknown and I03_distinct | The same visible value with origin O and a publisher-only report yields two positions. Strict exclusion leaves one. In the distinct case, two original A assertions from O and one B from O2 give 1–1 under latest-origin grouping. G2 gives 2–1. The cap restores 1–1. |
| Mirebamenadako, Oct 27 2001 | G1 drops earlier Dume statements. Keku and Kuki tie at one, leaving the answer empty. G2 preserves four Dume positions and holds the correct value. Masking loses the benefit. |
| Vikinatigediza, Jan 10 and 17 2000 | Fezi initializes on a single false report despite lead two. Sefe is true. The later Sefe report from the same origin replaces Fezi in G1. G2 retains both, holds Fezi on a tie and loses 20.3 points across the history. |
| Cikasatukonuru, Jan 7 2002 | With the incumbent expired, a lone Viju report has margin one. D0 bypasses lead two and accepts the wrong value. D3 blocks re-entry. Hesu is true. D3 gains 23.9 points over the history. |
| Nenogobizonuda, Mar 19 2001 | The same one-position re-entry after a gap is correct for Duda. D2 and D3 both withhold it. Each loses 50.2 points versus D0. |
| Lidizoputebuje, Oct 2 2000 | M0 holds Puna with two positions against two Vado and one Rece. Rece is true. A supported incumbent can persist through a tie despite a correct report. |
| Sitasujerugohi, Dec 31 2000 | The last correct Kago report expires. G2_W0 abstains. G2_W1 retains the original position, gaining 51.8 points over the history. |
| Kulubonesicaco, Apr 21 2000 | One Gise and one Zije position tie under equal weighting. Decay gives 0.810 and 0.916. The positive lead switches away from true Gise. Decay loses 25.4 points. |
| Coordinated, Mar 6 2000 | G3_W1 replaces true Cuto at 0.941 with false Dere at 1.000. Further false origins reinforce Dere. Latest returns to Cuto on May 4 despite a 5–2 vote against it. |
| Vasidofabuvage, Feb 20 2003 | Fixed decay gives Ribe 1.877 versus Bega 1.651. The 0.226 lead fails the 0.25 threshold. Adaptive decay gives 1.762 versus 0.999 and switches to true Ribe. The adaptive rule gains 21.5 points. |
| Pagaruvelapozo, Apr 6 2002 | Adaptive decay correctly accepts Vuha at 0.930 versus Dede at 0.323. Fixed decay keeps Dede. Dede becomes true again on June 15. The adaptive policy persists with Vuha and loses 36.1 points overall. |
| Jopehajoherogo, Jul 2 2000 | A 182.5-day window drops the only correct Nava position. The fixed 365-day rule retains it. The adaptive loss reaches 87.5 points. The 730-day window helps Kago in Sitasujerugohi by 49.1 points. |
| Nulepehovicaci, Jun 19 2001 | Reuse restores three Bako positions against two each for Relo and Toja. The one-vote lead switches to true Bako. Discard retains only Toja and loses 58.2 points. |
| Vecunibaherisi, Apr 5 2000 | Reuse gives Sele two positions against one each for Rofo and Lelu. It switches away from true Rofo. Discard holds Rofo on a tie. Reuse loses 33.3 points. |
| I06_learning, Jan 1–5 2000 | A is true on arrival. The truth changes to B before A is learned. The original arrival measure misses the stale adoption. The learning measure counts it. The correction restores B on day five. |

The [original and corrected traces](../results/phase3/refinement_development/v4/boundary_and_withdrawal.json) support the I01 and I02 comparisons directly. The [supplementary checks](../results/phase3/refinement_development/v4/provenance_checks.json) exercise parallel copies and the two missing-publisher cases. On Panel C, reuse in the repeated true-report case improved correct time from 2.05% to 27.05%. In the repeated false-report case it reduced correct time from 24.93% to 2.26%. Both use G2 equal weighting.

## E8. Candidate comparison

| Policy | Correct days | Wrong days | Unresolved days | Coverage % | Conditional accuracy % | 90-day recall % | Incorrect % | Outdated % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| latest | 140,791 | 68,347 | 1,102 | 99.48 | 67.32 | 35.46 | 70.21 | 42.86 |
| decay_0 | 140,890 | 68,248 | 1,102 | 99.48 | 67.37 | 30.99 | 47.26 | 26.67 |
| decay_0.5 | 139,354 | 69,784 | 1,102 | 99.48 | 66.63 | 29.07 | 26.03 | 15.24 |
| unit_documents | 132,818 | 53,802 | 23,620 | 88.77 | 71.17 | 21.41 | 20.89 | 12.86 |
| unit | 129,197 | 56,654 | 24,389 | 88.40 | 69.52 | 22.68 | 27.74 | 19.05 |
| hybrid_0 | 132,278 | 54,975 | 22,987 | 89.07 | 70.64 | 29.07 | 53.77 | 30.95 |
| M0 | 128,633 | 57,497 | 24,110 | 88.53 | 69.11 | 22.04 | 21.58 | 12.38 |
| M1 | 118,127 | 54,014 | 38,099 | 81.88 | 68.62 | 23.96 | 23.63 | 18.10 |
| M2 | 127,688 | 58,443 | 24,109 | 88.53 | 68.60 | 22.04 | 25.00 | 14.76 |
| M3 | 117,256 | 55,030 | 37,954 | 81.95 | 68.06 | 24.28 | 25.34 | 18.57 |
| abstain_tie | 118,522 | 42,897 | 48,821 | 76.78 | 73.43 | 19.81 | 27.74 | 20.48 |
| two_origins | 94,682 | 38,227 | 77,331 | 63.22 | 71.24 | 17.57 | 11.99 | 11.43 |
| w1 | 140,300 | 68,838 | 1,102 | 99.48 | 67.08 | 33.87 | 65.41 | 42.86 |
| annual | 121,764 | 87,374 | 1,102 | 99.48 | 58.22 | 29.39 | 21.58 | 10.00 |
| G3_W1 | 143,398 | 65,740 | 1,102 | 99.48 | 68.57 | 29.07 | 32.19 | 19.05 |
| G2_D0_hybrid | 135,136 | 52,117 | 22,987 | 89.07 | 72.17 | 24.28 | 27.74 | 20.95 |

The first 12 rows reproduce the historical references. Lowercase `w1` and `annual` are historical approximations. The [shortlist comparisons](../results/phase3/refinement_development/v4/shortlist_pairs.csv) include their differences. G3_W1 gained 7.02 correct points against M0, 5.03 against documents, 1.19 against origin decay and 5.29 against origin hybrid. Its interval against origin decay was [−1.09, +3.43]. The hybrid gained 3.09 against M0, 1.10 against documents and 1.36 against origin hybrid. It lost 2.74 against origin decay [−5.28, −0.18].

| Difference from latest in points | G3_W1 [95% interval] | G2_D0_hybrid [95% interval] |
|---|---:|---:|
| Correct | +1.24 [−1.84, +4.26] | −2.69 [−5.71, +0.31] |
| Wrong | −1.24 [−4.26, +1.84] | −7.72 [−10.07, −5.31] |
| Unresolved | 0.00 [0.00, 0.00] | +10.41 [+7.58, +13.38] |
| Deadline recall | −6.39 [−11.64, −1.71] | −11.18 [−16.29, −6.60] |
| Incorrect adoption | −38.01 [−44.66, −31.56] | −42.47 [−49.82, −35.08] |
| Outdated adoption | −23.81 [−30.84, −16.67] | −21.90 [−28.51, −15.21] |

| Policy | Recall at 30 / 60 / 90 / 180 days % | Complete 90-day recall % | First acceptance | Detected | Wrong switches | Oscillations | Final correct |
|---|---|---:|---:|---:|---:|---:|---:|
| latest | 19.49 / 28.12 / 35.46 / 47.92 | 40.08 | 163/189 | 211/313 | 266 | 256 | 93/144 |
| G3_W1 | 21.73 / 25.88 / 29.07 / 36.10 | 29.34 | 52/189 | 173/313 | 108 | 87 | 92/144 |
| G2_D0_hybrid | 16.93 / 19.81 / 24.28 / 34.19 | 26.03 | 65/189 | 185/313 | 108 | 135 | 89/144 |

The 30, 60, 90 and 180-day complete follow-up denominators are 292, 267, 242 and 181. Latest, G3_W1 and hybrid recovered 22/29 initial errors each, including 7, 7 and 3 by day 90. Their mean restricted detection delays were 57.10, 58.48 and 62.78 days. Among detected transitions, the observed delays were 101.77, 118.38 and 126.86 days. Mean recovery delays including censoring were 182.69, 183.69 and 234.38 days. Unsupported retention was zero across all replays. Exposure to incorrect values reached 94.52%, 48.63% and 47.26%. Exposure to outdated values reached 94.76%, 70.48% and 70.00%. A lower immediate adoption rate may coexist with prolonged exposure.

G3_W1 reached 67.67%, 64.60% and 72.36% correct in aligned, neutral and reversed histories. Latest reached 64.78%, 69.20% and 66.93%. The hybrid reached 63.94%, 63.53% and 65.37%. G3_W1 reached 71.27% in independent histories and 65.14% in dependent histories. Its neutral and dependent performance weakens the case for a general advantage.

### Selection under decision costs

The [frontier](../results/phase3/refinement_development/20261231T220027.989625Z/frontier.csv) maximizes correct time and recall while minimizing wrong time, unresolved time and both adoption rates. It contains 54 of 59 ordinary options. The five dominated methods are G2_W1, G0_W1, G2_W0, G2_unknown_document and G1_discard. The large frontier reflects competing dimensions and the dependence among service fractions. The [rankings](../results/phase3/refinement_development/20261231T220027.989625Z/rankings.csv) apply $L=cW+U$ to wrong and unresolved fractions. Costs are illustrative.

| Wrong cost | Lowest loss | Latest rank | G3_W1 rank | Hybrid rank | Four-fold selections |
|---:|---|---:|---:|---:|---|
| 0.5 | G3_W1 | 7 | 1 | 22 | G3_W1 twice, half_180 twice |
| 1 | G3_W1 | 7 | 1 | 21 | G3_W1 twice, half_180 twice |
| 2 | G2_D0_hybrid | 27 | 9 | 1 | Hybrid four times |
| 3 | abstain_tie | 44 | 32 | 2 | Tie abstention four times |
| 5 | abstain_tie | 45 | 38 | 7 | Tie abstention twice, two_origins twice |
| 10 | two_origins | 45 | 39 | 13 | two_origins three times, tie abstention once |

At cost two, the hybrid loss was 0.6051 versus 0.6306 for G3_W1 and 0.6554 for latest. The [folds](../results/phase3/refinement_development/20261231T220027.989625Z/folds.csv) hold out 36 histories each, with two blocks per predicate. Hybrid held-out losses ranged from 0.523 to 0.745. This is internal validation on previously examined development histories. With 90% coverage, 20% recall and adoption ceilings of 35% and 25%, G3_W1 ranked first at all six costs. At 95% coverage and 30% recall, G1_W1 won without adoption ceilings. Adding them left no feasible candidate. The researcher must decide which trade-offs matter before independent evaluation.

### Cost, validity and reproduction

The completed run took 127.73 seconds on Darwin with Python 3.11.9, including tests, replay, scoring and exports. Peak process memory was 809,058,304 bytes. The [timing table](../results/phase3/refinement_development/20261231T220027.989625Z/timing.csv) includes all panels. Latest took 0.130 seconds across 3,057 decisions, G3_W1 0.633 seconds across 12,913 and the hybrid 0.707 seconds across 14,819. Their 95th percentile decision times were 95.1, 86.8 and 77.5 microseconds. These measurements are single-run local structured-input costs. Continuous weighting revisits mixed bounded evidence at scheduled reads. Full ledger scans and chain traversal can become expensive in long histories.

The main constraints are sparse observations, synthetic origin behavior, few large close contests, limited retraction and delayed-learning coverage, and the team's prior access to development outcomes. Structured inputs bypass extraction variation. The sample supports claims about mechanisms under controlled inputs. Final comparative claims require an approved protocol and the shared external benchmark.

Run from the repository root with Python 3.11. The optional figure export uses Matplotlib 3.8.0. The [V4 index](../results/phase3/refinement_development/v4/index.json) describes chart sources and trace joins.

```sh
python3.11 -m experiments.phase3 check
python3.11 -m unittest -v experiments.phase3.test_data experiments.phase3.resolver.test_resolver experiments.phase3.refinement.test_refinement
python3.11 -m experiments.phase3.resolver --verify results/phase3/resolver_development/20261231T184526.660858Z
python3.11 -m experiments.phase3.refinement.runner
python3.11 -m experiments.phase3.refinement.runner --verify results/phase3/refinement_development/20261231T220027.989625Z
MPLBACKEND=Agg python3.11 -m scripts.phase34_report
```

The runner creates a fresh directory. The verifier and V4 supplement above target the documented completed archive. The [test log](../results/phase3/refinement_development/20261231T220027.989625Z/tests.log) records 66 passes. A relocated checkout verified all hashes, recomputed 25,920 history metrics and regenerated five deterministic traces. The historical archive also verified in that checkout. Access was restricted to development and fixture inputs.
