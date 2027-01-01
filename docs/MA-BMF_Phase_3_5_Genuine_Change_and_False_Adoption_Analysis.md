# MA-BMF Phase 3.5 — Genuine change and false adoption

**G3_W1 responds less often to true and false reports alike.** Compared with latest eligible reference, it immediately adopted 111 fewer incorrect reports, 50 fewer outdated reports and 111 fewer genuine first reports. These are different sets of opportunities. Counting the events alone cannot tell us whether the trade was worthwhile. Over 210,240 known service days G3 gained 2,607 correct days at unchanged coverage. The paired interval still allows a loss in correct time.

This is a development diagnostic. I summed the [archived per-history observations](../results/phase3/refinement_development/20261231T220027.989625Z/per_history.csv) and reconstructed first-report decisions and detection times from the ordered action logs. The [full replay](MA-BMF_Phase_3_5_Reproducibility_Report.md) separately checks those observations against the public inputs and corrected evaluator. Only the evaluator uses synthetic truth, hidden provenance, simulated accuracy and change intensity.

## Immediate decisions and sustained service

Each policy saw the same 144 Panel B histories. The first three columns partition known time. Of 313 successive truth episodes, 189 had a first genuine report. Correct immediately after that action equals already serving the value and keeping it plus adopting it anew. Detection requires serving the successor for a positive interval anywhere in its tenure, even before its first report.

| Archived policy | Correct days | Wrong days | Unresolved days | First correct /189 | Already /189 | New /189 | Detected /313 |
|---|---:|---:|---:|---:|---:|---:|---:|
| latest | 140,791 | 68,347 | 1,102 | 188 | 25 | 163 | 211 |
| G3_W1 | 143,398 | 65,740 | 1,102 | 87 | 35 | 52 | 173 |
| G2_D0_hybrid | 135,136 | 52,117 | 22,987 | 85 | 20 | 65 | 185 |
| M0 | 128,633 | 57,497 | 24,110 | 64 | 22 | 42 | 176 |
| decay_0 | 140,890 | 68,248 | 1,102 | 109 | 32 | 77 | 186 |
| half_180 | 143,274 | 65,864 | 1,102 | 88 | 31 | 57 | 186 |
| G2_W1 | 141,275 | 67,863 | 1,102 | 78 | 32 | 46 | 171 |

M0 uses a fixed hard window and a two-vote lead. `decay_0` keeps one position per apparent origin with a 365-day half-life. `half_180` uses roots, a 0.25 lead and guarded D3 re-entry. Its comparison with G3 changes several mechanisms. G2_W1 is included specifically to isolate the G3 cap under otherwise matched settings.

Of G3's 102 first-report misses, the incumbent stayed in front 100 times. Twice G3 switched to another wrong value. In 52 cases first detection came later, in four it had already occurred and in 46 it never occurred. Latest newly adopted on 98 of those 102 misses. One of latest's immediate successes was overwritten at the same timestamp and never became sustained service. The [episode records](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/transitions.csv) retain these distinctions.

| First genuine report | Episodes | Latest new | G3 new | Latest ever detected | G3 ever detected |
|---|---:|---:|---:|---:|---:|
| By day 90 | 85 | 73 | 16 | 83 | 59 |
| Later | 104 | 90 | 36 | 104 | 84 |
| None | 124 | — | — | 24 | 30 |

Only 85 of 313 episodes had an early true report. Of those without one at any time, 77 were labeled silent. Recurrent values and existing beliefs can earn detection credit even without new evidence. A missing report and a rejected report are distinct failure modes.

### Deadline state, detection and recovery

All-tenure counts use the state at the deadline or immediately before an earlier or coincident endpoint. Complete counts require the tenure to extend strictly beyond the deadline. Columns within each tuple follow 30, 60, 90 and 180 days. Detection by day 90 also credits an earlier detection that was subsequently lost.

| Policy | Hits /313 each | Complete hits /292, 267, 242, 181 | Detected by 90 /313 | Undetected, competing / administrative | Mean detected / restricted days | Recovered ever / by 90, each of 29 | Mean recovery follow-up days |
|---|---|---|---:|---|---|---|---:|
| latest | 61, 88, 111, 150 | 59, 81, 97, 98 | 126 | 74 / 28 | 101.77 / 57.10 | 22 / 7 | 182.69 |
| G3_W1 | 68, 81, 91, 113 | 62, 70, 71, 69 | 101 | 97 / 43 | 118.38 / 58.48 | 22 / 7 | 183.69 |
| G2_D0_hybrid | 53, 62, 76, 107 | 48, 55, 63, 71 | 91 | 94 / 34 | 126.86 / 62.78 | 22 / 3 | 234.38 |
| M0 | 54, 61, 69, 95 | 49, 52, 54, 59 | 77 | 101 / 36 | 149.84 / 64.54 | 21 / 1 | 330.55 |
| decay_0 | 65, 80, 97, 125 | 60, 71, 81, 81 | 104 | 89 / 38 | 119.70 / 59.59 | 22 / 7 | 183.17 |
| half_180 | 63, 72, 88, 121 | 56, 62, 71, 78 | 98 | 91 / 36 | 126.73 / 60.43 | 22 / 3 | 245.17 |
| G2_W1 | 65, 74, 83, 104 | 60, 63, 65, 64 | 95 | 97 / 45 | 128.29 / 59.98 | 22 / 7 | 206.52 |

Detected delay conditions on a method-specific subset. Restricted delay uses all 313 episodes and stops at detection, 90 days, a competing transition or administrative end, whichever comes first. Short tenures can lower it even without detection. The recovery denominator is the 29 histories with an erroneous initial report, independent of the policy's decision. Recovery follow-up ends at recovery or that episode's end. These are descriptive durations without censoring adjustment.

## Harmful decisions and exposure

Adoption requires changing to the reported wrong value at ingestion. Exposure counts a report if its value receives service at any point from arrival up to the earlier of episode end and arrival plus 91 days, exclusive. This includes immediate service, pre-existing beliefs and later adoption. Exposure windows may overlap. The wrong-day column above measures duration without counting overlapping harm twice. Individual reports cannot be assigned all subsequent wrong time.

| Policy | Incorrect adopted / exposed, each of 292 | Outdated adopted / exposed, each of 210 | Wrong re-entries / all | Wrong switches | Oscillations |
|---|---|---|---|---:|---:|
| latest | 205 / 276 | 90 / 199 | 11 / 37 | 266 | 256 |
| G3_W1 | 94 / 142 | 40 / 148 | 0 / 0 | 108 | 87 |
| G2_D0_hybrid | 81 / 138 | 44 / 147 | 34 / 126 | 108 | 135 |
| M0 | 63 / 121 | 26 / 127 | 90 / 271 | 69 | 92 |
| decay_0 | 138 / 201 | 56 / 170 | 7 / 20 | 168 | 141 |
| half_180 | 89 / 139 | 39 / 143 | 0 / 0 | 99 | 77 |
| G2_W1 | 92 / 140 | 44 / 150 | 0 / 0 | 107 | 90 |

Re-entry records the return to an answer after losing service. Zero opportunities give no conditional risk estimate. Oscillations count returns to a previously served value within the same truth period. The hybrid's 13,623 fewer wrong days than G3 accompany 21,885 additional unresolved days. Its lower wrong duration comes with lower correct duration.

To remove differences in how often the report was already held, the [joint opportunity check](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/joint_opportunities.csv) restricts each class to reports whose value neither method held just before ingestion. Latest and G3 adopted 147 versus 49 of 148 genuine successors, 205 versus 80 of 221 incorrect reports and 73 versus 24 of 83 outdated reports. The pattern persists. This subset depends on both policies' previous actions, so it is descriptive. It cannot identify the fraction of false-adoption reduction due to general inertia.

## Paired uncertainty

The [Phase 3.4 specification](MA-BMF_Phase_3_4_Experimental_Specification.md) prespecified G2 versus G1 under equal window weights and a one-vote lead as the primary **exploratory** contrast. The replay reproduces +1.46 percentage points of correct time [0.28, 2.79]. Other grid contrasts were exploratory. The comparisons below are **post-selection diagnostics** on those same histories. The proposed future primary comparison has no independent confirmation here.

Each draw sampled eight blocks with replacement within each of six predicates. Each of the 48 blocks retains its frequency, quality and dependence cell and all three independent regime histories. Both methods share each draw. We recomputed event ratios as sums of numerators divided by sums of denominators, including the separate detected counts for conditional delays. Equal known duration makes the pooled service fraction equivalent to the historical mean here. Seed 34017 gave 5,000 valid draws per contrast. The intervals are pointwise 95% percentile intervals without selection or multiplicity adjustment.

| G3_W1 minus latest | Estimate | 95% interval |
|---|---:|---:|
| Correct time, pp | +1.24 | −1.84 to +4.26 |
| Wrong time, pp | −1.24 | −4.26 to +1.84 |
| Unresolved time, pp | 0 | 0 to 0 |
| First correct, pp | −53.44 | −60.87 to −45.51 |
| First new adoption, pp | −58.73 | −66.67 to −50.26 |
| Ever detected, pp | −12.14 | −15.94 to −8.66 |
| Correct at 30 days, pp | +2.24 | −1.37 to +5.92 |
| Correct at 60 days, pp | −2.24 | −5.92 to +1.40 |
| Correct at 90 days, pp | −6.39 | −11.64 to −1.71 |
| Correct at 180 days, pp | −11.82 | −17.73 to −6.69 |
| Detected delay, days | +16.60 | +1.51 to +32.01 |
| Restricted delay, days | +1.38 | −1.07 to +3.78 |
| Recovery, pp | 0 | 0 to 0 |
| Incorrect adoption, pp | −38.01 | −44.66 to −31.56 |
| Outdated adoption, pp | −23.81 | −30.84 to −16.67 |
| Incorrect exposure, pp | −45.89 | −54.30 to −37.20 |
| Outdated exposure, pp | −24.29 | −30.65 to −17.92 |

Correct-time differences vary by regime. G3 and latest score 67.67% and 64.78% aligned, 64.60% and 69.20% neutral, 72.36% and 66.93% reversed. A single pooled gain obscures the neutral-regime loss. [Exact denominators](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/rates.csv) and [paired intervals](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/paired.csv) include the other four requested comparisons to latest and the matched cap check.

**Cap attribution.** G3 minus G2_W1 gives +1.01 pp correct time [−0.42, +2.54], +0.68 pp incorrect adoption [−1.64, +3.14], −1.90 pp outdated adoption [−6.55, +2.94] and +2.56 pp 90-day recall [+1.03, +4.21]. G3 newly adopted 13 genuine first reports that G2 missed and missed four that G2 newly adopted. The matched evidence does not establish that capping caused the large reduction in false adoption versus latest.

## Paired timelines

The [seven examples](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/examples.json) preserve dated public evidence and decisions alongside separate truth periods. The [selection code](../experiments/phase3/verification/recognition.py) takes the first matching examples plus a named recent error. They illustrate possible mechanisms. Names below use the first four letters of the synthetic values. Scores are rounded after deciding.

| Slot and episode | Evidence available at the decision | Paired outcome |
|---|---|---|
| Pakigomuhiceve P488, 2001-07-28 | Reni arrived 345 days later on 2002-07-08. Multiple roots from the same apparent origin shared a budget across conflicting values. | G2_W1 switched on 0.923 against Sude's 0.861. G3 held Sude at 0.564 against 0.509 and first served Reni on December 8. |
| Kacirujudosoci P169, 2001-02-13 | Gane arrived 626 days later on 2002-11-01 with weight 0.937. | G2_W1 retained Piku at 1.006. G3 reduced Piku to 0.676 and switched immediately, as did latest. |
| Dukuporatevala P286, 2000-11-01 | Vabo arrived January 5, day 65. The hybrid scored it 0.983 against Tebi at 0.775. | The 0.208 lead failed the 0.25 supported-switch requirement. G3's challenger actually trailed 0.654 to 1.105. Latest switched. |
| Fibereverepoto P36, 2003-02-04 | On July 10 five incumbent roots kept Vama ahead of Mivu under G3, 1.187 to 0.918. | The matched [G2_D3_decay trace](../results/phase3/refinement_development/20261231T220027.989625Z/decisions/G2_D3_decay.jsonl.gz) also held at 365 days, 1.361 to 0.918. At 180 days Mivu led 0.841 to 0.528, clearing the same 0.25 margin. |
| Matezecelibono P35, 2001-01-22 | A June 5 error supported Kede. On June 10 Heve arrived, with scores Kede 1.189, Jipe 1.065 and Heve 0.966. | Latest switched to Heve. G3 switched from Jipe to Kede and detected Heve on June 12. Even a missed successor can provoke a wrong switch. |
| Cidumovafisujo P488, 2001-01-19 | The February 4 Biha report carried a January 7 anchor. Its apparent origin already had Gasa anchored January 15. | Latest retained Gasa through this decision. This was its sole first-report miss. G3 also retained Gasa. |
| Tiredukepanibo P36, 2003-10-24 | No new true report arrived before the horizon. G3 already served Mabu from earlier evidence. | G3 earned instant detection when Mabu returned. Latest never detected the return. No decision recognized the change at its onset. |

The separate coordinated stress case illustrates a failure that cannot be inferred from agreement alone. Five apparent origins can outweigh two valid reporters. On March 6, 2000, G3 accepted a wrong challenger at 1.000 against 0.941. Latest recovered May 4. G3 and G2_W1 each recorded 2.12% correct time against 93.63% for latest in this case. This is a mechanism counterexample outside Panel B. Inferring collusion from hidden identities would change the problem.
