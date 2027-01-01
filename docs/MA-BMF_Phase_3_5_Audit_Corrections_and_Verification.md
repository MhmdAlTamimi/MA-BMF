# MA-BMF Phase 3.5 — Audit corrections and verification

The starting revision was `036e8a4e72e1999aa240d6d6125c8132a010bdff` on `phase3-evidence-resolution`. The [baseline observations](../results/phase3/pre_freeze_verification/baseline_036e8a4/before.txt) reproduce two defects with the original implementation. The [regression suite](../experiments/phase3/verification/test_verification.py) distinguishes mandatory temporal and provenance invariants from sensitivity to policy choices. The [replay comparison](MA-BMF_Phase_3_5_Reproducibility_Report.md) covers the fixed Phase 3.4 grid.

## B. Deadline and endpoint evaluation — Resolved

The old evaluator used the earlier of the deadline and one day before the exclusive endpoint. For a six-hour B tenure from noon to 18:00, the scoring instant was 18:00 on the preceding day. The engine served B throughout those six hours. The old scorer recorded 0.25 correct days and one detection, yet zero deadline hits and zero detections by deadline. The archived four-hour `I01_multiple` fixture exposes the same error. The evaluator also sampled the final state one day before the horizon.

The [evaluator](../experiments/phase3/resolver/metrics.py#L35) now computes the following state for an episode $[a,b)$ and deadline $d=a+n$.

- If $d<b$, use the last action at or before $d$. At the same timestamp the final action determines service.
- If $d\ge b$, use the last action strictly before $b$. All actions at $b$ belong to the next interval. An earlier action may persist into the episode. The evaluation instant is inside the episode even when the underlying report predates it.
- If no such action exists, service is unresolved. The final-state check uses the same left limit at the horizon. Ordered post-report scoring still uses individual report actions.

The two binary searches express the endpoint convention directly. The clock uses canonical UTC seconds. A correction, expiry or activation at an interior deadline is observable there. A decision at the exclusive study horizon contributes no service and is omitted from in-horizon action counts.

| Path examined | Result |
|---|---|
| `deadline_30/60/90/180_hits`, `deadline_correct` | The shared lookup fixes shortened tenures and deadlines within the final fractional day. |
| Complete follow-up | Eligibility stays $b>d$. Complete hits use the corrected interior state, including an action exactly at $d$. A tenure ending exactly at $d$ uses its left limit and falls outside the complete subset. |
| Detection by deadline | First detection already searches only within the tenure. Compare that instant to $a+90$ inclusively. A competing transition at the deadline precludes credit for the next state. |
| Detection and restricted delay | Retain first detection during the episode. For undetected episodes, observed time stops at the next transition or horizon. Restricted time additionally stops at 90 days. Observed delay averages detected episodes only. |
| Initial errors | Retain recovery within the first erroneous report's arrival episode. A return after an intervening state cannot provide recovery credit. Separate competing transitions and administrative censoring remain available. |
| Exposure and final state | Preserve the historical exposure interval from arrival to the earlier of episode end and arrival plus 91 days, exclusive. This includes day 90 on the daily grid. Final service now uses the state just before the end. |
| Duration totals | Integration already used fractional segments. Tests check minute-level conservation, fractional detection and recovery. Every replayed history and stratum must conserve known time. |
| Reporting | Per-history counters feed `aggregate`, `strata`, grouped folds, recall safeguards and the frontier. Both historical entry points use the same scorer. Historical tables and the V4 export retain their original identity. |

The [cell-level comparison](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/differences.json) shows six fixture changes. In `regression / I01_multiple`, all four deadline-hit counters, `deadline_correct` and `detected_by_deadline` increased from 0 to 1. The second transition back to A stayed unresolved. No development-history metric changed. Even the fractional inferred-expiry sensitivity had identical results on these histories.

The tests cover minutes, six hours, one day, fractional endpoints, all four interior and endpoint deadlines, tied actions, recurrence, censoring, competition, no observations, unresolved service and a preceding state that would have earned spurious credit. The evaluator scores supplied decisions. If an upstream scheduler stops at the last daily query, it must provide any additional intervening actions before an arbitrary later study endpoint for the left limit to reflect them. Approval is needed to generalize the 91-day exposure convention or arrival-based recovery to asynchronous applications.

## C. Provenance masking — Resolved for the public contract

In `I02_root`, R1 and a pure copy R2 from another publisher carry A. The original unmasked policy had one position, then none after R1 was withdrawn. The masked policy had two positions, then retained R2. In `I02_late`, learning the copy relationship after withdrawal removed R2 only in the unmasked case. One flag mixed grouping with inherited invalidation.

The [configuration](../experiments/phase3/resolver/policy.py#L38) retains `masked` for grouping. `mask_dependencies` explicitly controls propagation. Omitting the latter inherits the former so archived settings replay as supplied. The [ledger](../experiments/phase3/resolver/ledger.py#L165) uses only public records available at the decision time. It retains the input ledger and validates links under every condition. These are policy-level visibility interventions. They do not redact the archived input text.

| Condition | Grouping information | Inherited invalidation | A support before → after root withdrawal |
|---|---|---|---|
| P00 | Origin and root | Available | 1 → 0 |
| P01 | Origin and root | Masked | 1 → 1 |
| P10 | Publisher fallback | Available | 2 → 0 |
| P11 | Publisher fallback | Masked | 2 → 1 |

P00 versus P10 isolates grouping. P00 versus P01 isolates the propagation rule. P11 represents unavailable attribution in both roles. P01 intentionally permits grouping by a known link while disabling inherited invalidation. It is a diagnostic intervention. Direct corrections and withdrawals always invalidate their named target. A descendant loses eligibility only when dependency visibility allows it. The same control covers the existing discarded-parent check. That check concerns immediate parents, while withdrawal follows the entire known chain.

Grouping masks suppress origin identity, root grouping, origin-level cap membership and copy-based preference between otherwise equal positions. The tie preference was an additional use of metadata in the original masked path. Publisher identity stays visible, with anonymous, exclusion or document fallback as configured. Grouping can change eligibility through position replacement or ties and can redistribute G3 weights. The time function, reference fallback, thresholds and explicit validity rules retain their original settings. Disclosures affect only later decisions. Hidden simulator IDs never enter the policy.

The [36 traces](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/factorial.json) cross all four conditions with nine authored inputs. Copy-only withdrawal preserves the original. A chain and two parallel reprints lose all dependent support with propagation enabled. Independent confirmation survives. Late discovery removes already withdrawn support at disclosure. A correction after withdrawal can coexist with the surviving copy under masked dependencies. An unattributed report remains a separate publisher position. The same-prefix tests exercise each condition.

Panel B contains 2,102 current and 287 historical observations, zero explicit `corrects` targets and zero disclosures. Its evaluator-labeled correction opportunities refer to corrective information after an initial error. They do not assert a public dependency. Panel C contains both explicit retractions, with no linked downstream copy of a targeted observation. All three grouping-only controls matched the archived fully masked traces on every panel. Phase 3.4 correct-time differences for masked minus unmasked grouping were +0.15, −1.31 and −0.34 points for G1, G2 and G3. The design cannot estimate the frequency or impact of missing withdrawal links in deployed systems.

## D. Bounded contribution — Remaining methodological limitation

For apparent origin $g$, eligible root positions $i$ have weights $w_i$. Each contributes $w_i\max_j w_j/\sum_j w_j$ within that group. The sum over the group is the largest pre-cap weight. A single position is unchanged. Conflicting values divide the same budget in proportion to their weights. The cap applies after time weighting and root selection. When a 1-day half-life gives weights 0.25 and 0.5 to competing assertions, the corresponding contributions are 1/6 and 1/3. A different origin can still contribute one.

The implementation's `counts[value]` is a count of eligible positions. G0 counts documents, G1 counts apparent origin or fallback positions, and G2/G3 count distinct visible roots with publisher fallback for missing attribution. D1, D3 and the configured minimum use this count. Two assertions from the same origin can meet a two-position minimum while their combined unit mass is one. The three proposed policies require only one position. The historical `two_origins` control uses G1 and inherits its fallback limitations. The historical multiplicity column `known_copy_positions` uses evaluator root IDs and includes hidden copies. New exports call this [`evaluator_copy_positions`](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/evidence_positions.csv). Only the temporary byte comparison restores the original header. It cannot measure the resolver's knowledge of copying.

On Panel B, G2_W1 and G3_W1 both had 23,125 eligible positions over 2,389 decisions. Summed effective weight fell from 11,502.60 to 6,014.33. These sums count repeated decisions and provide a check of scaling. They cannot estimate the number of independent witnesses.

Known pure copies collapse. Hidden copying can appear to come from multiple origins, and coordinated distinct origins each receive a separate budget. The test with two apparent origins supporting the same false challenger defeats the single incumbent. The [recognition analysis](MA-BMF_Phase_3_5_Genuine_Change_and_False_Adoption_Analysis.md) isolates the cap using archived G2_W1. Changing the minimum to count distinct apparent origins would create a different decision rule and requires researcher approval.

## F. Execution identity — Resolved

The archived commit points to the earlier starting revision. All 26 archived implementation hashes match the Phase 3.4 commit. The updated manifest records starting HEAD, status, clean execution identity when available, and content hashes. [Verification details](MA-BMF_Phase_3_5_Reproducibility_Report.md)
