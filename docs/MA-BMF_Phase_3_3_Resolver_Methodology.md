# MA-BMF Phase 3.3 — Resolver methodology and implementation

## Scope and provenance

The initial [specification](MA-BMF_Phase_3_3_Experimental_Specification.md) fixes the design before replay. The [dataset report](MA-BMF_Phase_3_2_Dataset_Report.md) and [dictionary](MA-BMF_Phase_3_Dataset_Data_Dictionary.md) define the input contract. The [original investigation](MA-BMF_Phase_3_1_Research_Investigation.md) documents the legacy implementations. The [preliminary protocol](MA-BMF_Phase_3_2_Preliminary_Experimental_Protocol.md) proposed a log margin and an adaptive threshold. The [independent investigation](MA-BMF_Phase_3_3_Independent_Scientific_Investigation.md) subsequently prioritized an equal-origin reference, adaptive persistence, a factorial study and time-weighted service. The present study treats each choice as a testable mechanism.

The checkout started clean at `ca453325f079f51e4380de8564f129081af96b68` on `phase3-evidence-resolution`. The module directory is [experiments/phase3/resolver](../experiments/phase3/resolver). Only the development and fixture trees are inputs. The frozen generator hashes cover the parent package's Python files. The resolver lives in a subpackage. The dataset checker and all 20 existing tests passed before implementation. The supplied split has 3,051 documents, 228 distinct slots, 324 world histories and no development disclosures. The separate fixture suite provides two disclosures. Each development report's learning date equals its arrival date.

## Architecture

| Component | Responsibility |
|---|---|
| [engine.py](../experiments/phase3/resolver/engine.py) | Read public files, process external events in learning order, schedule visible boundaries and emit decision snapshots. |
| [ledger.py](../experiments/phase3/resolver/ledger.py) | Preserve external records, interpret amendments, apply explicit scope and grouping, and calculate eligible positions. |
| [policy.py](../experiments/phase3/resolver/policy.py) | Parameter mapping, evidence weights, margins, winner selection and fallback decisions. |
| [legacy.py](../experiments/phase3/resolver/legacy.py) | Historical scoring diagnostics on the public stream. |
| [design.py](../experiments/phase3/resolver/design.py) | Freeze the candidate list and the balanced assignments. |
| [metrics.py](../experiments/phase3/resolver/metrics.py) | Evaluator-only truth joins, time integration and event counts. |
| [statistics.py](../experiments/phase3/resolver/statistics.py) | Paired block uncertainty, grouped validation and operating frontier. |
| [diagnostics.py](../experiments/phase3/resolver/diagnostics.py) | Privileged snapshot analysis and representative case traces. |
| [command module](../experiments/phase3/resolver/__main__.py) | Verify input hashes, run tests, replay, persist, score and verify results. |

The resolver takes only public observations, disclosures, a public calendar and a predicate lookup. It receives no outcome or simulator fields. `inputs` uses the frozen typed loaders. The engine consumes one event at a time, records the ledger by slot and indexes previously seen IDs for disclosures. Future events are unavailable to the decision function. The evaluator opens development histories only after all candidate logs are written. A history ID identifies the evaluated world. A slot identifies a unique public stream. The same single trace is joined to three matched worlds.

## Evidence integrity and timing

External observations and metadata amendments are append-only. A repeated identical ID is idempotent. A conflicting duplicate fails. The source document and observation IDs remain distinct. An amendment updates the current interpretation of an existing record. `as_known` reconstructs a historical ledger by replaying only events learned by the cutoff. Decision logs hold already computed snapshots. An internal decision or graph operation fails the ledger type guard. A discarded vote remains in the external ledger.

For time $t$, evidence must be learned, in scope and unwithdrawn. The start is inclusive and the end exclusive. Historical points, ambiguous or coarse dates and retraction records do not vote. A retraction or correction supersedes its explicit target. An appointment becomes eligible at the announced start, which is also its age anchor. For ordinary current assertions, use the reference date, then publication when permitted. Strict and arrival-fallback policies probe missing dates. A bounded assertion covering $t$ has full weight even if its original report is old. A one-sided interval still needs a relevance policy. Neither elapsed silence nor a freshness cutoff establishes a world event.

For equal timestamps, process known boundaries, then ordered observations, then amendments. The atomic sensitivity batches same-time reports within the slot. The final answer after these operations is the served state. Internal event logs preserve intermediate decisions. An expiry can cause abstention or reinitialization without a document. The dataset uses midnight timestamps. An adaptive 182.5-day snapshot first fails the day-grid age test at day 183. Query times drive reconsideration of mixed decay and bounded support. With only decaying snapshots, all weights shrink by the same factor between events. Rankings and relative leads are invariant, while positive raw and log leads shrink. A previously blocked switch cannot become permissible solely through this common scaling. The engine skips redundant recalculation and retains the last state for these reads.

## Source grouping and evidence weight

The reference groups by visible origin, then by publisher, with a shared anonymous position when both are absent. Masking removes origin and copy information from the rule while retaining publisher and reference. Strict exclusion and document fallback bound the consequences of provenance assumptions. The document count diagnostic gives each eligible document its own group. A known copy shares the original position and age. A later disclosure can reduce the number of distinct votes.

Within a group the latest applicable reference wins. Contradictory values at the same reference time cancel that position. A repeated report of the same value at the same anchor supplies one contribution. A later snapshot from the same group supersedes older open snapshots. An expired newer bounded claim can leave independently applicable earlier coverage. The resolver chooses a representative of equivalent reports by coverage, copy status and sequence. Value ties never use lexical ordering. A false linkage can suppress genuine independent testimony. An unseen common cause can still create an apparent majority.

For open snapshots, let $a$ be age in days and $W,H>0$ the window and half-life. T0 uses $\mathbf1\{0\le a<W\}$, T1 uses $2^{-a/H}$ and T2 multiplies the two. The lifetime comparator gives unit weight to eligible snapshots indefinitely. T3 is the common explicit-interval override, with an age-bounded sensitivity. T2 adds a discontinuity to decay and may discount the same aging process twice. T1 permits long-lived weak support from a single source. T0 can switch solely because the incumbent's final report lapses. These effects are measured separately.

## From support to decisions

For candidate $v$, the score $E_v$ is the sum of active position weights. For challenger $v$ against incumbent $u$, let $D=E_v-E_u$. The margins are $D$, $\ln(1+E_v)-\ln(1+E_u)$, $D/(E_v+E_u)$ and $D/\sum_x E_x$. A zero denominator returns zero. The latter two distinguish pairwise comparison from dilution by other candidates. The scores have no calibration claim.

| Challenger vs incumbent | Raw | Log | Pair relative |
|---|---:|---:|---:|
| 3 vs 1 | 2 | 0.6931 | 0.5000 |
| 12 vs 10 | 2 | 0.1671 | 0.0909 |
| 100 vs 98 | 2 | 0.0200 | 0.0101 |
| 1 vs 100 | −99 | −3.9220 | −0.9802 |

At a positive log threshold $\tau$, the raw lead must reach $(e^\tau-1)(1+E_u)$. With 100 incumbent origins and threshold 0.25, the challenger needs at least 129 votes. A larger pool therefore strengthens inertia. At zero margin all monotone transformations agree on the winner. With equal votes, thresholds of one and zero also agree under the positive-lead rule.

A unique positive leader initializes a provisional state when the incumbent has no eligible support. No evidence or a tied unsupported lead yields unknown. A supported incumbent survives a tied challenger, a tie among stronger rivals or an insufficient margin. A threshold crossing requires a strictly positive lead and equality is sufficient at the configured positive threshold. A minimum-origin alternative also constrains initialization. The abstention sensitivity withholds a contested answer. Latest eligible uses the freshest reference and retains a tied incumbent only if it belongs to the freshest set. Retain holds while supported. No state is retained after all its evidence lapses.

The reuse arm keeps rejected claims eligible. The discard arm removes future voting rights for an incoming eligible position that lost its decision. It preserves provenance and the report. Pending, historical and excluded claims are outside this comparison. The discard diagnostic uses the same threshold as its parent. It can prevent later recovery and suppress accumulated misinformation.

## Mutability and operating points

The reference uses 365 days and a lead of two votes. A high predicate maps to 1, low to 0 and a neutral control to 0.5. The supplied annual estimates are ordinal context. M1 scales the duration by $2^{1-2q}$, M2 adds $1-2q$ to the two-vote threshold, M3 combines both. A relative margin instead uses a step of 0.1 around 0.2. Continuous interpolation and a swapped ranking probe scale sensitivity. The original high group itself supplies the twentieth balanced assignment. The implementation omits a redundant M3 neutral run and a redundant masked-liberal variant to stay within 80 configurations. The existing M1 neutral run is an identity check.

A shorter window can erase either side. A lower threshold acts only while the incumbent retains support. A change caused by expiry can bypass that threshold altogether. The factorial interaction distinguishes combined behavior from the sum of separate effects. It cannot establish that the same prior was counted twice.

## Reliability and probabilistic alternatives

For a binary, same-time, exhaustive world with prior odds $O_0$, known symmetric accuracy $r_g$ and conditionally independent reports, the posterior odds are $O_0\prod_g[r_g/(1-r_g)]^{y_g}$ with $y_g=+1$ for challenger support and −1 otherwise. Equal skill above chance leads to a raw count difference in log odds. For multiple values one needs an emission matrix $P(R_g=y\mid X=x)$ and prior mass for an unobserved value. Copied descendants share a latent source. Reports concerning different dates require a transition model between those dates. The prior probability of any change cannot specify a particular successor.

Agreement cannot distinguish independently correct publishers from shared mistakes. A stable world with binary source error 0.1 has disagreement probability 0.18. Error-free observations of a world whose endpoints differ with probability 0.18 have the same disagreement rate. Estimating source skill against the accepted answer would reinforce earlier errors. A credible extension needs independent audits or an identified repeated-observer model with overlap, temporal coverage and dependence assumptions. Historical refinement and calibrated Bayesian inference are deferred. The evaluator-only snapshot check multiplies origin support by the simulated root publisher's skill. It tests ranking sensitivity without feeding private estimates into a resolver. Common skill rescales all support equally and preserves this ranking. No separate conflict-uncertainty penalty is added because the support vector and ambiguity flags already expose the observed disagreement.

## Historical diagnostics and limits

The W1 adapter calls the original `compute_belief` function using E4/W1, the five-year cache and threshold 0.50. It pools elapsed spans and maximum prior conflict credits over known same-predicate slots. The annual adapter uses the formula from `origin/ma-bmf` at `faf8e12` with strength one and threshold 0.25. Both use the publication clock with nonnegative elapsed years and a structured disagreement trigger. These are approximations of the original systems. The graph invalidation hook, live-pair recomputation, original SQL history, stated-end credit and extraction behavior are absent. A common explicit-scope gate and lifetime support permit comparison on the same inputs. W1 pooling requires whole-stream replication for inferential comparisons.

## Validation and reproduction

The [resolver tests](../experiments/phase3/resolver/test_resolver.py) exercise every fixture, including copies, cancellation, returns, contested ties, unknown intervals, contamination, timestamp order and reuse. They also check numerical boundaries, the legacy annual examples, identical public prefixes and matched replay. The data and resolver tests run together before each comparison. The run records code hashes, configuration, input manifests, tests, runtime and file digests. Reproducibility compares logical decisions with timing and unique run identifiers excluded.

```bash
python3.11 -m experiments.phase3 check
python3.11 -m unittest -v experiments.phase3.test_data experiments.phase3.resolver.test_resolver
python3.11 -m experiments.phase3.resolver
python3.11 -m experiments.phase3.resolver --verify results/phase3/resolver_development/RUN_ID
```

Run from the repository root. Substitute the directory printed by the runner for `RUN_ID`. The resolver uses the standard library. Each new run gets a unique path. Verification reads the compressed logs, recomputes the per-history metrics and repeats four representative configurations. The evaluation split is outside this workflow.
