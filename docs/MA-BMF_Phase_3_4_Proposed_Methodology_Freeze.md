# MA-BMF Phase 3.4 — Proposed methodology freeze

**Proposal for explicit researcher approval.** The present development study is complete. The proposal has no operational effect. The subject of review is the structured resolver and a separate, common text benchmark for academic comparison. No protected input is needed to review this document.

## Candidate definitions

The [configuration file](MA-BMF_Phase_3_4_Proposed_Methodology_Freeze.json) gives every field for the three candidates. The [methodology](MA-BMF_Phase_3_4_Refined_Resolver_Methodology.md) defines the observable contract and [decision record](MA-BMF_Phase_3_4_Research_Decisions.md) explains the trade-offs. Use fixed parameters across slots. No candidate uses mutability, learned skill or feedback from past decisions to weight testimony.

| Configuration | Evidence | Temporal policy | Decision rule |
|---|---|---|---|
| `latest` | G1, latest position per visible origin | Lifetime subject to explicit scope | Take the value with the latest eligible reference. A tie retains a supported incumbent among the latest values. Otherwise abstain. The serialized lead of two is inactive for this method. |
| `G3_W1` | G2 roots with maximum-weight cap per visible origin | Continuous decay, half-life 365 days | D0, raw margin strictly positive for a supported switch. |
| `G2_D0_hybrid` | G2 distinct observable roots | Decay, half-life 365 days, hard window 365 days | D0, strictly positive raw lead of at least 0.25 for a supported switch. |

The two lead rules require a unique strongest challenger. With a supported incumbent, hold it when no unique challenger passes the rule. When the incumbent loses support or has never been served, accept a unique positive leader. A tied or empty pool yields unresolved. D0 permits single-report provisional service on both first and subsequent entry. The proposed candidates use one eligible position minimum, reuse eligible losing reports and preserve the complete append-only ledger. A policy action never votes.

Use the public chronology of learning times. Before each observation, disclosure or scheduled read, process all due boundaries at their exact UTC timestamps. At a shared timestamp process boundaries, ordered observations, then disclosures. Serve the final state. Decisions after each report remain separately observable. Explicit scope is half-open. Future starts activate at the stated time and age from it. A current snapshot uses reference time, then publication time. Missing both prevents use without bounded coverage. Exclude historical-only and ambiguous claims, including month precision. Full explicit active intervals carry weight one. A binding end excludes the claim. Infer open-snapshot expiry at the anchor plus 365 days in the hybrid. Reconsider decayed weights at observable events, boundaries and scheduled reads. The intended protocol samples mixed-support crossings at these decisions.

For age $a$ in days, $w_i=2^{-a/365}$ for open snapshots in G3_W1 and $w_i=1[a<365]2^{-a/365}$ in the hybrid. The latest rule uses unit eligibility. For G2, use the known root of a pure-copy chain when origin is visible. Keep separate originals even from a recurring origin. Without origin, group by publisher and finally a shared anonymous group. Within one group keep the most recent eligible position, cancel incompatible equal-time positions and prefer explicit coverage, then root, then sequence for redundant reports. In G3, for positions $C_g$ of origin $g$, use
$$
w_i^*=w_i\frac{\max_{j\in C_g} w_j}{\sum_{j\in C_g}w_j}.
$$
For the hybrid use $w_i^*=w_i$. Sum $E_v=\sum_{i:v_i=v}w_i^*$ and compare the strongest challenger to the incumbent using $E_v-E_u$. Use $10^{-12}$ absolute and relative tie tolerance, a strict positive margin above $10^{-12}$ and threshold tolerance of $10^{-12}$. The lead measures support. It has no probability calibration.

A known withdrawn or superseded ancestor disables its dependent copies. A copy-only withdrawal leaves its root eligible. An independently supported value may survive. Withdrawing a correction leaves the superseded assertion disabled. Late links take effect when learned. Reject cycles, missing referenced links and contradictory visible relationships. Log invalid inputs and apply one approved failure rule across methods. Known pure copies are the scope of this provenance assumption.

## Outcomes and analysis

Propose G3_W1 versus latest as the primary paired comparison on Panel B. The primary endpoint is the history-average fraction of known time correctly served. Integrate each piecewise constant state over known intervals. Report wrong and unresolved fractions jointly with it, unknown duration separately, coverage as $1-U$, and conditional accuracy as correct divided by answered duration. Never censor a stale answer because the system reports uncertainty about it.

Propose the hybrid versus latest and G3_W1 as secondary comparisons. Retain the historical M0 and document references as development diagnostics. Use 90-day recall across all transitions, measuring service at day 90 or the last included day of shorter tenure. Report complete follow-up separately and 30, 60 and 180-day sensitivities. Preserve first-report acceptance, detection, correction success, false switches, oscillations, unsupported retention, recovery, censored delay and final-state correctness. Report incorrect and outdated adoption per qualifying report and exposure through the earlier of the episode end and day 90. Record reference, publication, arrival and learning truth separately. For delayed learning, use immediate processing-time correctness and final same-timestamp service, preserving historical arrival targets. Approve any change to first-report or recovery denominators before use on delayed streams.

Use paired differences in percentage points on identical histories. Keep the full three-regime process block intact. Resample within predicate with replacement for 5,000 seeded draws using 34017 and recompute all ratios on their sampled denominators. Report pointwise 95% intervals. Preserve matched public triples as a consistency diagnostic and stress cases as named failure reviews. Report exact counts for small or missing denominators. Predeclare one primary comparison. Treat secondary contrasts as descriptive unless a confirmatory family and multiplicity adjustment are approved. For a small text subset, use paired histories and descriptive intervals with individual outcomes visible. No pooling across input formats or treating documents as independent samples.

**Proposed safeguards for discussion.** Evaluate 90% coverage, 20% deadline recall, 35% incorrect adoption and 25% outdated adoption as one operational screen. The hybrid misses the proposed coverage floor and latest exceeds the adoption ceilings on development. Keep both for comparison. The stricter 95% coverage and 30% recall combination with the same adoption ceilings had no feasible development policy. Approve or replace all limits and determine whether they apply to point estimates or interval bounds. Report the full profile even for failed screens. Use $L=cW+U$ only as a sensitivity at $c\in\{0.5,1,2,3,5,10\}$. No application cost or minimum acceptable improvement has been approved. No candidate advances automatically from these scores.

## External baseline and computation requirements

The [baseline checklist](MA-BMF_Phase_3_4_Baseline_Readiness.md) requires Graphiti and Mem0 on an identical text subset with identical query schedule and common metric computation. Freeze the extractor for MA-BMF, entity normalization, readout, retention of invalidated knowledge and treatment of empty and conflicting outputs. Record end-to-end and structured results separately. Pin exact framework builds, graph database, CLI, provider, embedding settings, cache, token budgets and retries. Verify isolated histories on development first. Record elapsed wall time, peak memory, API usage, storage, failures and readout cost. Compare each external method against the same approved text pipeline, including extraction cost. The live adapters and provider credentials remain outstanding.

The structured runner needs Python 3.11.9 and the repository modules. The observed full development run took 128 seconds and peak RSS was about 772 MiB on Darwin. The figure export uses Matplotlib 3.8.0. Require a separate run directory, sufficient free disk and memory for all logs, and a portable verifier. Rerun the tests and verify development hashes before any custody transfer. Rehearse the approved execution harness on development data only.

## Custody and approvals

1. Obtain written approval for the candidate set, D0 entry risk, provenance interpretation, unknown metadata handling, interval and decay rules, fixed scales and margins, reuse, exclusion of mutability, and exact readout. Approve the scientific claim, primary and secondary comparisons, deadline, censoring, cost assumptions, safeguards, missing-data treatment and inference plan.
2. Approve the external benchmark subset and format, extractor, baselines, budgets, retry and failure rules. Assign an independent custodian, named operators and release authority. The development runner is restricted to development. A distinct reviewed final harness and locked environment are required.
3. After approval, create a versioned immutable release with the exact candidate JSON, approved protocol, public commitments, code, dependency locks and evaluator hashes. The custodian checks commitments and access rules. The team receives only the permitted observable prefixes. Separate the resolver and evaluator processes, stores and logs. Deny the resolver ground truth, future records, private provenance, regime labels and seed.
4. Execute the approved methods once under identical public schedules. Preserve all decisions, failures and resource records. Hash and seal logs before the evaluator joins labels. Check matched-world consistency and deterministic replay. Allow recovery from infrastructure failures only under the approved rule, with a complete incident log.
5. The custodian releases paired results together after verification. Report all outcomes and deviations. A material defect requires documented review and an explicit decision about validity and fresh independent data. Post-release tuning belongs to a new study.

## Integrity and limitations

The [run manifest](../results/phase3/refinement_development/20261231T220027.989625Z/manifest.json) contains all code, artifact and input digests. The proposal references the exact working-tree code recorded there. The starting commit alone cannot reproduce the refinement. SHA-256 values for review follow.

| Artifact | SHA-256 |
|---|---|
| Proposed JSON | `a2a187ebca31e5153b0c6b28f8229b1bb6c615107fede55293989929b04b405d` |
| Development manifest | `188f68737b301f456972615b6683cacd26f9c820fd82bd7c3fc061c3d70075a9` |
| Full development grid | `deb651303b10f539e4a9e84962edcbb385a76f9da6ee93ec48a5b34694ea33e7` |
| Local study specification | `4aaf62e9b42aee11b516a15d02099ab90d69d895d97e6fe70e9e6b7afef48c44` |

Sparse data, correlated testimony, undisclosed copies, misattributed lineage and long silent episodes remain material. A single false report can initialize every candidate. G3 can preserve coordinated misinformation. The hybrid can erase useful support. There are few large close contests and limited delayed-learning records. The current fixed policies still read the public predicate cache for trace metadata. The cache has no decision effect with adaptation disabled. Verify predicate coverage and extraction accuracy in the final harness. Independent evidence is needed for a performance claim.
