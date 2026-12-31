# MA-BMF Phase 3.3 — Initial experimental specification

**Development study, written before comparative replay.** Starting revision `ca453325f079f51e4380de8564f129081af96b68`. Inputs are dataset v1.0 fixtures and development. The [independent investigation](MA-BMF_Phase_3_3_Independent_Scientific_Investigation.md) and [dataset report](MA-BMF_Phase_3_2_Dataset_Report.md) take precedence over the [preliminary protocol](MA-BMF_Phase_3_2_Preliminary_Experimental_Protocol.md). Preserve this design and record deviations separately.

## Questions and estimands

Does adapting snapshot lifetime to the supplied mutability ranking increase correct service time? Does adjusting the switching requirement add value? Which effects depend on reporting density, error rate, provenance or temporal assumptions? Can a simple policy match the more complex candidates?

Primary development contrast is M1 minus M0 on 144 independent B histories, equal weight per history. The 48 histories per regime receive equal aggregate weight. This is a robustness mixture. The aligned and reversed signals cancel in expectation. Report each regime, the aligned-minus-reversed contrast, and comparison with the average of all 20 balanced assignments of the six predicates. A has 48 input streams with three identical-input worlds each. Replay once per stream and use the probe for a diagnostic of indistinguishability. C and the 26 fixtures are descriptive. Keep all panels separate.

For each slot, divide correct, wrong and unresolved service duration by known-truth duration, counting unknown truth separately. Use daily reads plus changes at visible effective boundaries, and measure piecewise-constant service by merging served and true boundaries in the evaluator. Aggregate slot fractions. Track answered coverage and conditional accuracy. No hidden transitions trigger decisions.

## Mechanisms and comparison order

Apply half-open explicit validity first. Historical, ambiguous and withdrawn reports supply no current vote. Use reference, then publication for current snapshots. Treat missing both as ineligible. Full bounded intervals carry unit weight until their end. For a future appointment use the effective start as the earliest activation and age anchor. Reconsider after every external event, known boundary and scheduled read. Order reports before amendments and serve the last state at each timestamp. Record every intermediate event.

One latest applicable position per origin, with publisher fallback and one anonymous group per slot. Collapse known copies and prevent superseded snapshots from returning. Conflicting values from the same origin at equal reference time contribute nothing. Resolve ties without ID-based preferences. With a supported incumbent, require a unique strongest challenger and a sufficient positive lead. With no supported incumbent, initialize provisionally from the unique positive leader or abstain. Reuse losing reports by default.

| Stage | Prespecified settings |
|---|---|
| E0 | Latest eligible by reference, retain supported incumbent, document counting, unit origin counts at one-vote lead and M0 at two. Include structured W1 and annual-rate diagnostics with pinned historical formulas and cutoffs. |
| E1 | Raw lead at 1, 2, 3 votes. Log difference at 0, 0.25, 0.5. Relative lead at 0, 0.2, 0.4 using pair or total support. Compare at common positive-lead ranking and across attainable risk points. |
| E2 | T0 hard window at 180, 365, 730 days. T1 exponential half-life at the same scales with fractional raw leads 0, 0.25, 0.5 at the central half-life. T2 hybrid at 365-day cutoff and half-life, compared with both single mechanisms. T3 explicit intervals override age in all arms. Test age discount of bounded reports as an adverse control. |
| E3 | Raw and relative pair margins, binary M0–M3. Compare constant, noisy, reversed, continuous and balanced permutations. Run adaptive windows with smooth weighting as an interaction check. |
| E4 | Documents versus origins, masked lineage on the same observations, strict exclusion and liberal document fallback, reuse versus discard at fixed parent settings. Include the one-vote reference for reuse. |
| E5 | Analyze likelihood identifiability. If feasible compare a separate privileged source-accuracy diagnostic with equal support and a common-skill control. Exclude it from selection. |
| E6 | Stress cases, missing timestamps, alternative initialization, abstention on ties, atomic same-time processing, source quality and density strata. Examine interactions and failure examples. |

Use $E_v=\sum_g w_g$ for eligible positions. Raw margin is $E_v-E_u$, log margin is $\ln(1+E_v)-\ln(1+E_u)$, relative is the raw difference over $E_v+E_u$ or $\sum_x E_x$. A zero denominator gives zero and a tie never authorizes a switch. Use $w=1$ under T0 and $2^{-a/H}$ under T1 with age $a$ and half-life $H$ in days. T2 applies both decay and a cutoff. Positive thresholds are inclusive within numerical tolerance. At zero threshold require strictly greater support.

For high, low and neutral indices $q=1,0,0.5$, use $W=365\,2^{1-2q}$ and $k=2+1-2q$ when adaptive. M0 fixes both, M1 changes window, M2 changes threshold and M3 changes both. Relative thresholds are $0.2+0.1(1-2q)$ when adaptive. Continuous sensitivity interpolates the annual cache range [0.01,0.33] to [0,1] as an index. Treat all as contextual scores. Compare $J_3-J_1-J_2+J_0$ and the effects of switching versus loss of incumbent support. A statistical interaction does not identify a duplicated prior.

## Outcomes and uncertainty

Use 90 days as an exploratory transition and correction deadline, truncated before the next episode or horizon. Distinguish correct state at deadline, first detection, correct state and new adoption at the first qualifying report, silent events, missing true reports and censored cases. Report restricted delay including failures and successful delays separately. For wrong and stale current reports, count adoption at the report, already-held values and any exposure during the remaining episode up to 90 days. Measure final accuracy, wrong switches, incorrect initializations, unsupported retention, oscillatory returns inside an episode and correction of initially wrong reports. Report numerators and denominators. Compare per-document accuracy with duration. Use actual achieved trade-offs and a Pareto comparison of correctness, false exposure, recall and unresolved time.

Estimate paired differences using 5,000 bootstrap draws, seed 33017. Resample the eight density × quality × dependence blocks within each predicate, retaining all three regime histories in each block. This is conditional on six predicates, with limited replication within cells. Report point estimates and percentile intervals. The primary contrast is prespecified. Treat other intervals as exploratory and avoid significance claims across the large comparison set. Legacy pooled history is descriptive because resampling stored decisions cannot reconstruct the shared history.

Use four grouped development folds keeping each three-regime block intact. Within each predicate allocate two blocks to each fold with seed 33017. Compare fixed candidates out of fold and examine raw-window selection on training folds for two illustrative costs, wrong time weighted twice unresolved time and the reverse. Include all rate and coverage outcomes. Prefer simple, stable, interpretable mechanisms with low false exposure and reasonable recovery. No universal deployment loss or numerical approval threshold is assumed.

## Budget and stopping

Use one deterministic pass per configuration, at most 80 configurations including placebo assignments, and fixture verification before replay. Reuse unchanged temporal states between events and compress repeated reads. Save full decision diagnostics at each input and state-changing boundary, with reproducible scheduled answers. Record configuration, source and dataset hashes, test results and resources. Stop once the planned comparisons and failure checks are complete. If tests fail, correct the defect and rerun in a fresh directory. Select representative positive and negative cases by paired duration differences and specified failure types, retaining the underlying traces. No tuning on stress or protected data. Final methodological approval belongs to the researchers.
