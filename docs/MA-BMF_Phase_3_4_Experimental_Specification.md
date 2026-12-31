# MA-BMF Phase 3.4 — Development specification

**Local plan recorded before comparative replay.** Starting revision `1e7fb55cdcfd5942e03a00edf7b1e3fccf0bbc8e`. The separate timestamp and digest record identifies this version. The team has already examined the development data. This is an exploratory refinement study.

## Questions and tests

Does preserving distinct original assertions while collapsing known copies improve service over the latest-origin and document rules? Does guarding re-entry reduce wrong service enough to justify extra abstention? Can smooth temporal weighting preserve coverage while reducing exposure to errors? Does the cached ranking add value once the decision path is considered?

Use the frozen Phase 3 v1 development and fixtures, plus separately authored regression cases. No protected inputs. Replay 228 observable streams once per configuration. Join the 48 matched streams to three worlds each for information-limit diagnostics. Use the 144 independent process histories as primary units and the 36 stress histories descriptively. Preserve Phase 3.3 logs and reports. Use the original 90-day deadline and the existing report-level measures alongside learning-time outcomes.

## Staged design

| Stage | Comparisons and hypotheses |
|---|---|
| E0 | Verify the 12 reference rows, stored hashes, historical per-history scores and selected regenerated traces. Preserve W1 and annual approximations for descriptive comparison. |
| E1 | Retest all 12 references and both historical approximations under exact observable boundary scheduling, known-lineage withdrawal and separate learning-time scoring. Report per-history deltas. Isolate individual corrections on regression inputs and inspect whether each has opportunities to affect the frozen streams. |
| E2 | G0 documents, G1 latest origin, G2 distinct observable roots. Hold D0 and unit lead fixed. Compare masked and unmasked attribution. Test strict unknown exclusion and permissive document fallback. Include G3 bounded origin contributions because repeat publisher positions can dominate G2. |
| E3 | Compare D0, D1 minimum two positions, D2 require the ordinary margin over the runner-up at re-entry, and D3 allow a first answer but require two positions thereafter when unsupported. Include supported switching and distinguish immediate from later entry. Compare G1 and G2 at lead two. |
| E4 | Compare G0–G3 under W0 equal weights in a 365-day window, W1 exponential decay with 365-day half-life, W2 their combination. Match D0 and the positive-lead ranking. Probe G2 with D3 and weighted lead 0.25, plus pair-relative 0.2 and log 0.25 sensitivities. Check 180 and 730-day half-lives. |
| E5 | Historical M0–M3 plus adaptive half-life on G2 with D3, fixed 0.25 lead, binary $H=365\,2^{1-2q}$ days and a milder square-root scaling. Compare reversed and noisy ranks and all 20 balanced assignments. Reassess threshold adaptation centered on two votes with D2 and D3, and adaptive hard expiry. |
| E6 | Reuse versus discard at identical G1 and G2 settings for unit and decayed evidence, including D3. Preserve raw observations. |
| E7 | Report grouping × weighting, expiry × entry, ranking × weighting, ranking × decision policy and reuse × grouping differences. Compare matched hidden-world actions, stress failures and paired changes in reliance on copies. Inspect mixed-skill oracle snapshot counts as a privileged diagnostic only. |
| E8 | Compare with historical latest, M0, unit documents, decay and hybrid, retaining the simple baseline. Recommend two to four options, subject to review. |

Current scope requires explicit coverage or an eligible open snapshot. Use exact explicit boundaries, with inferred expiry on the next daily grid point for the historical comparison. Test exact inferred expiry separately where fractional windows matter. Decay uses $2^{-a/H}$. Reconsider at public events, boundaries and scheduled reads. Treat each known pure-copy link as an assertion dependency. Withdrawing an original disables its dependent chain. Withdrawing a copy leaves the original independently eligible. Preserve all events and earlier snapshots.

A positive lead is mandatory for contested switching. For equal support a positive lead equals at least one vote. Fractional weighted thresholds use their own scale. D2 compares the leader to the runner-up including zero when alone. D3 guards re-entry after any prior acceptance, including an intervening empty period. Group uncertainty is handled separately from source skill.

## Outcomes, uncertainty and selection

Use per-history correct, wrong and unresolved fractions of known time as a joint composition. Report coverage, conditional accuracy, report adoption and exposure by error class, first-report acceptance, change detection, deadline recall, recovery, wrong switches, oscillation and unsupported service. Count decision paths and wrong entries. Include 30, 60 and 180-day sensitivity, truncating at the episode end or study horizon and reporting complete follow-up separately. Evaluate active trace multiplicity with privileged root and origin information only after replay.

Primary exploratory contrast is G2 versus G1 with equal weights, D0 and a one-vote lead. Report both against document counting. Evaluate the full performance profile, including explicit wrong duration in dominance. Use six illustrative wrong-day costs 0.5, 1, 2, 3, 5 and 10 with unresolved cost one. Examine coverage floors of 90% and 95%, recall floors of 20% and 30%, and a separate 35% incorrect and 25% stale adoption screen. These are sensitivity screens. Compare nearest attainable operating points with absolute gaps visible. No single cost or score determines the recommendation.

Pair across the same 48 predicate × frequency × quality × dependence blocks, retaining each three-regime block. Resample eight blocks within each predicate 5,000 times using seed 34017. Report percentile intervals and all three regimes. Use four grouped development folds with two blocks per predicate per fold and evaluate cost-based selection on the remaining blocks. Keep stress cases and matched triples outside tuning. Fixed historical pooled diagnostics are descriptive. Multiple and adaptive comparisons are exploratory. Avoid claims of independent confirmation.

Budget up to 80 unique configurations, one replay each, plus verification and regression cases. Stop after the planned comparisons and targeted failure checks. Save new unique runs, code and file digests, all decision logs, timings, grouped tables and case traces. Record amendments separately. Keep the final evaluation and any methodology freeze subject to explicit researcher approval.
