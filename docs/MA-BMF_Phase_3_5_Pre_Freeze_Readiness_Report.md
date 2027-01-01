# MA-BMF Phase 3.5 — Pre-freeze readiness report

**Ready for researcher review. Freeze withheld.** The corrected development implementation reproduces the archived service results. The main scientific decision remains open. Is the reduction in immediate false adoption worth a substantial loss of responsiveness to genuine successors? The development evidence cannot set the acceptable trade-off.

## Findings and scope

| Finding | Status | Evidence or implication |
|---|---|---|
| One-day endpoint subtraction | Resolved | Half-open deadlines, final service and detection by deadline now respect subdaily episodes. Six counters changed on one authored case. |
| Joint grouping and withdrawal mask | Resolved | Four public-information interventions reproduce and separate the mechanisms. Direct targeting remains operative. Grouping masks also suppress copy tie preference. |
| Material distortion of the historical masking results | Not reproduced | With grouping masked, restoring dependencies changed no trace in the three controls. Panel B lacks explicit public withdrawals, so its null comparison is uninformative about real withdrawal propagation. |
| G3 count interpretation | Resolved | Minimum support counts eligible positions. The diagnostic now distinguishes evaluator-labeled copies from resolver-visible links. |
| G3 independence and coordination | Remaining methodological limitation | Repeated roots can meet a position minimum. Separate apparent origins can coordinate and hidden links evade grouping. |
| Reduced adoption of genuine successors | Remaining methodological limitation | Latest newly adopted 163/189, G3 only 52/189. The difference persists among reports neither already held. |
| Archived code mismatch | Not reproduced | All 26 hashes match the starting revision. The old commit field identified an earlier revision. |
| Dirty-run identity | Resolved | Source hashes, working-tree status and a nullable executed commit distinguish the code actually run. |
| Clean release verification | Partially resolved | Verification passes on the reviewed working files. The clean revision remains contingent on an approved commit. |
| Scientific framing, primary comparison and safety limits | Requires researcher decision | Independent evaluation, live baselines and publication claims remain open. |

The [correction record](MA-BMF_Phase_3_5_Audit_Corrections_and_Verification.md), [paired analysis](MA-BMF_Phase_3_5_Genuine_Change_and_False_Adoption_Analysis.md) and [reproducibility report](MA-BMF_Phase_3_5_Reproducibility_Report.md) separate implementation fixes, controls and interpretation. The original 80 configurations and [Phase 3.4 proposal](MA-BMF_Phase_3_4_Proposed_Methodology_Freeze.md) remain unchanged. The old proposal's implementation hashes refer only to that version.

## Scientific claims

Claims 1–8 concern the investigated structured development conditions. Evidence comes from the [replayed contrasts](../results/phase3/refinement_development/20261231T220027.989625Z/paired.csv), [position summaries](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/evidence_positions.csv), [comparative study](MA-BMF_Phase_3_4_Comparative_Development_Report.md) and Phase 3.5 diagnostics. All intervals are exploratory or post-selection. A negative result on these histories cannot exclude future benefits elsewhere.

| # | Claim | Classification | Assessment |
|---|---|---|---|
| 1 | Origin-aware grouping can reduce known duplication | Supported within the investigated development conditions | In the equal window comparison G0 to G2 reduced evaluator-labeled copy positions from 1,723 to 718 across 3,890 decision records. Public root links collapse known copies on authored cases. Counts are repeated eligible positions across decisions, independent of how many documents were ingested. |
| 2 | Bounded origin contribution can reduce immediate false adoption | Partially supported | It limits repeated-origin mass mathematically. G3 adopted 94 incorrect and 40 stale reports versus latest's 205 and 90. Matched uncapped G2_W1 adopted 92 and 44. The intervals for both cap contrasts include zero. Attribution to the cap alone is inconclusive. |
| 3 | Temporal weighting improves service under some reporting conditions | Supported within the investigated development conditions | G2_W1 gained 4.29 correct points [1.86, 6.79] over G2_W0. Wrong time also rose 6.46 points while abstention fell. Moving from a hard window to decay also changes evidence lifetime. The hybrid gain of 0.40 [−0.65, 1.41] is uncertain. |
| 4 | Retention can enable later correction and recovery | Supported within the investigated development conditions | Reusing eligible G2 equal-weight evidence recovered 22/29 initial errors versus 16/29 with discard and gained 5.88 correct points [3.06, 8.81]. Incorrect adoption increased from 47 to 62. Both policies retain the raw ledger. |
| 5 | Hard-window mutability adaptation performed poorly | Supported within the investigated development conditions | M1 minus M0 lost 5.00 correct points [−7.22, −2.69]. The D3 adaptive window lost 6.26 [−9.41, −3.21]. Earlier expiry can remove the only useful support. |
| 6 | Adaptive decay and thresholds have shown no reliable improvement | Supported within the investigated development conditions | Correct-time changes were −0.12 [−1.43, +1.13] for adaptive decay, +0.95 [−0.95, +2.77] for D2 thresholds and +0.55 [−0.43, +1.45] for D3 thresholds. Equivalence and absence of information in the ranking remain unproven. |
| 7 | G3_W1 improves correct service time over latest | Inconclusive | The observed gain was 2,607 days or 1.24 points [−1.84, +4.26]. G3 lost in the neutral regime and at the 90-day endpoint. |
| 8 | G3_W1 improves robustness to coordinated misinformation | Contradicted by observed evidence | In the coordinated stress history, G3 and uncapped G2_W1 each served truth 2.12% of the time versus 93.63% for latest. One counterexample limits the claim without estimating frequency. |
| 9 | The framework generalizes to real-world RAG ingestion | Not yet evaluated | Structured synthetic reports omit end-to-end extraction and linking errors, realistic source selection, drift and downstream retrieval effects. |
| 10 | The framework outperforms Graphiti and Mem0 | Not yet evaluated | No matched end-to-end Phase 3 comparison has been executed. Historical experiments use different inputs and readouts. |

## Candidate set retained for review

The following is the earlier proposal, with no promotion, tuning or additional selection. Percentages use equal 1,460-day histories, 313 transitions, 292 incorrect reports and 210 outdated reports.

| Role | Fixed policy | Correct | Wrong | Coverage | 90-day recall | Incorrect adoption | Outdated adoption |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference | latest eligible reference per visible origin | 66.97 | 32.51 | 99.48 | 35.46 | 70.21 | 42.86 |
| Proposed primary comparator | G3_W1, bounded roots and 365-day decay with positive lead | 68.21 | 31.27 | 99.48 | 29.07 | 32.19 | 19.05 |
| Proposed secondary comparator | G2_D0_hybrid, roots with 365-day window and decay, 0.25 margin | 64.28 | 24.79 | 89.07 | 24.28 | 27.74 | 20.95 |

None uses mutability to modify decisions. The public predicate cache can supply trace metadata while the fixed policies leave thresholds and half-lives unchanged. Simulated reliability, intensity and true lineage are evaluator-only. A single misleading report can initialize every candidate. Neither a cap nor success under known copying warrants an independence claim.

## Decisions for the researcher

1. **Claim and framing.** Keeping MA-BMF as a mutability-aware operational framework would require defensible operational use of mutability and further evidence from a separately approved study. The current fixed shortlist cannot support that claim. A broader temporal evidence-resolution framework developed through investigation of mutability preserves the engineering contribution and negative findings. A narrower empirical study of aggregation and temporal conflict-resolution trade-offs makes the fewest extrapolations. I recommend the broader description with the empirical trade-off as the central result. The name remains unchanged.
2. **Target and safeguards.** Decide whether to retain G3 minus latest in correct-time fraction as a future primary comparison with wrong and unresolved time alongside, or prioritize genuine-change responsiveness as a co-primary endpoint. A co-primary design needs an explicit joint success rule and multiplicity treatment. Approve meaningful effect sizes, wrong versus unresolved costs and a minimum acceptable change response before further evaluation. Preserve hybrid as a secondary comparator if approved.
3. **Operational limits.** The earlier illustrative floors of 90% coverage and 20% recall and ceilings of 35% incorrect and 25% stale adoption admit G3 on point estimates. Hybrid misses coverage and latest exceeds both ceilings. At 95% coverage and 30% recall with the ceilings, no policy qualified. Decide which, if any, limits have an application basis and whether to apply them to points or confidence bounds. The existing screens omit first-report responsiveness.
4. **Information and time contract.** Review D0 unsupported entry, publisher fallback, explicit corrections and transitive known-copy withdrawal, reuse, subdaily endpoints, exposure through day 90, and the distinction between ordered actions and sustained service. Retain historical arrival labels for comparison. If asynchronous ingestion becomes the target, separately specify learning-time recovery, exposure and report denominators. Switching to distinct-origin minima would change the policy and is outside this audit.
5. **Inference and reporting.** Approve one primary hypothesis or a defined family, the paired block procedure, missing and failed reads, censoring and competing-event treatment, and separate descriptive stress tests. Keep the matched worlds outside independent sample counts. Report sensitivity, adverse cases and inconclusive outcomes even if a safety screen fails.

## Integration and release prerequisites

- Follow the [external baseline checklist](MA-BMF_Phase_3_4_Baseline_Readiness.md). Pin Graphiti 0.32.1, Mem0 graph 1.0.11 in its separate environment, Neo4j, model and embedding versions, provider configuration, authenticated CLI and retry budgets. Exercise one authorized development history from fresh isolated state for each system before any live study.
- Give each method identical text, chronological prefixes, metadata and queries. Document extraction, normalization and temporal linking for MA-BMF. Agree on common readout for invalidated, missing, restored and conflicting values. Record ingestion and query failures, memory, wall time, storage, tokens and cost. Report the structured resolver separately.
- Require researcher approval of a versioned specification, reviewed source, candidate JSON, dependency locks and evaluator, followed by clean verification. Appoint an independent custodian and release authority. Rehearse the separate final harness on development only. Separate resolver and evaluator processes and stores, seal decision logs before scoring and predefine incident handling and simultaneous release. No protected evaluation is authorized by this report.
- For publication, document the synthetic process and dependence assumptions, known limits of provenance, stalled adaptation hypothesis, development reuse, full denominators and intervals, selected counterexamples, extraction errors and costs. Archive the approved protocol and reproducibility package, identify deviations and constrain the abstract to claims supported by the completed experiments.

**Readiness judgment.** Development regression verification is complete. Clean-release identity, scientific decisions, live baseline parity and independent custody remain outstanding. Protected evaluation stays closed.
