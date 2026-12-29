# MA-BMF: Critical research investigation and Phase 3 direction

**Mutability-Aware Belief Maintenance for Evolving RAG Knowledge**  
Research decision report | 28 December 2026

**Purpose:** Decide what deserves the limited Phase 3 development time. This is a research audit and proposed experiment, not an implementation, a new experimental result, or a publication-ready novelty claim.

## 1. Executive summary

**Recommendation:** Start a new, small, framework-independent resolution experiment. Preserve the original proposal's evidence ledger, fact-level mutability hypothesis, and reversible decisions. Do not continue either existing mathematical formulation unchanged. Use a lightweight claim-evidence score as the primary hypothesis test; add mutability as a separately ablated, bounded influence. Use the enhanced sigmoid and the existing change-rate calculation as comparisons. A Bayesian formulation provides the scientific explanation of why these components must be separate, but a fully estimated probabilistic model is not necessary for the initial proof of concept.

The two existing implementations answer different questions inadequately:

- The original weighted sigmoid combines estimated volatility and history. Its inputs do not explicitly assess whether the *particular* incoming value has credible supporting evidence. It severely underestimates its selected conflicts' truth frequency.
- The second implementation more cleanly models the chance of at least one change over elapsed time, conditional on a simplified change process. But this chance says neither **which** value is now correct nor whether a document is erroneous. Its accepted-change feedback is self-reinforcing and its veto can operate only after Graphiti has proposed replacement.
- Both conflate a world-state process with an observation process. A genuine new state can be observed incorrectly, and an immutable fact can be corrected after a mistaken first observation.
- Both are evaluated with upstream extraction and conflict-detection limitations. Their existing end-to-end scores are not clean tests of the mathematical resolver.
- The existing Wikidata Synthetic v2 is useful, but cannot establish the value of independent corroboration: in **both** splits, no false or outdated case has a later observation of its same value for that slot, whereas genuinely changed values repeatedly receive subsequent observations. Sources are not represented. The generator makes important assumptions that must be stress-tested.

### Independently recomputed development results

The following is based on the 317-document raw traces, original accepted-store snapshots or reconstructed graph states, and the processed reference timelines. Results are historical, not newly run experiments.

| Method | Genuine changes accepted (61) | Wrong claims accepted (10) | Outdated claims accepted (21) | Current correct (317) | Final correct (54) | Acceptance F1 |
|---|---:|---:|---:|---:|---:|---:|
| Graphiti 0.32.1 default | 43 | 7 | 0 | 257 | 46 | 0.775 |
| Graphiti with declared edge types | 41 | 5 | 0 | 257 | 46 | 0.766 |
| Original E4/W1, threshold 0.50 | 9 | 0 | 1 | 192 | 40 | 0.254 |
| Second time-dependent, threshold 0.25 | 37 | 3 | 0 | 255 | 47 | 0.733 |
| Mem0 1.0.11 graph, corrected evaluation | 53 | 10 | 18 | 260 | 40 | 0.746 |

**Interpretation:** The second method is a substantial practical improvement over the particular original run, not proof that the change-only formulation is superior. It accepts fewer false values than Graphiti but sacrifices genuine updates. The original's low recall, however, is a real failure, not just an aesthetic problem with sigmoid mathematics.

**Minimal scientific contribution:** Test whether a bounded, history-informed prior adds incremental value to temporally relevant, provenance-aware support for competing values in an online, evidence-preserving resolver. Measure current-state correctness, genuine-update recall, false/outdated acceptance, recovery and delay, and the effect of removing each component. A negative result is scientifically useful.

**Evidence labels throughout:**

- **VERIFIED:** inspected repository code/files or recomputed from saved raw data.
- **REPORTED:** existing repository authors' findings, not independently replayed from underlying model calls.
- **LITERATURE:** conclusion supported by cited research; not necessarily established for MA-BMF.
- **HYPOTHESIS:** candidate research claim requiring an experiment.
- **ASSUMPTION:** modeling or scope choice.
- **MISSING / UNVERIFIED:** unavailable evidence or inference that has not been tested.

## 2. Verified current research status

### 2.1 Sources and snapshot

**VERIFIED:** The supplied DOCX contains both Phase 1 (problem selection, literature review and dataset) and Phase 2 (solution design and methodology). Both were read. It explicitly distinguishes general mutability from the belief concerning a particular conflict. Phase 2 proposes an ingestion-time resolver, initial LLM estimate, historical refinement, weighted sigmoid, preserved claims and uncertainty, reversible decisions, and Graphiti/Mem0 comparisons. It proposes Brier/ECE and decision metrics, with downstream QA as a second stage. The research design, not the original equation, is the important commitment.

GitHub connector read-only access succeeded. Repository tree listings were complete (not truncated):

- [phase2-experiments, commit b0e98ba619fd9e83bacdfe65a9c757633144a729](https://github.com/MhmdAlTamimi/MA-BMF/tree/b0e98ba619fd9e83bacdfe65a9c757633144a729) — weighted formulation, SQLite store, Graphiti policy, E1–E6b configurations.
- [ma-bmf, commit faf8e125fdc080a6694d370aae4c5d3b5900d6c0](https://github.com/MhmdAlTamimi/MA-BMF/tree/faf8e125fdc080a6694d370aae4c5d3b5900d6c0) — reduced belief functions, modified policy, tests and design discussion.
- [main, commit 8b4ed787063841b3a8e0d9728dbc26b75ed00c2c](https://github.com/MhmdAlTamimi/MA-BMF/tree/8b4ed787063841b3a8e0d9728dbc26b75ed00c2c) — only README and gitignore; not the research implementation.

Both research branches contain many identical results, including those for the **second** implementation even on the original branch. The README/NOTES statements that runs were not included or the second full run had not occurred are stale relative to the committed artifacts. Use run metadata rather than branch labels or narrative dates.

### 2.2 What was actually recomputed

**VERIFIED:** All five development traces contained 317 records. The original run's metadata identifies E4/W1, threshold 0.5, counting belief_stated, started 14 December; the second identifies threshold 0.25, strength 1, started 23 December. Both use Graphiti 0.32.1, seven declared edge types, Claude CLI and cache reuse from the edge-types run for identical requests. The recorded second run is not merely the 25-document check or offline projection described in NOTES.

Audit procedure: read the source evaluator, restore the states from the raw trace's created/changed/removed edges (or Mem0 graph event stream), resolve the label using the evaluator's normalized name matching, and aggregate each document's current answer and each slot's last answer. For the original, reproduce its prescribed accepted-store scoring via the trace's accepted records. For Mem0, apply the later evaluator's restored-relation correction. Independently sum true accepted changes, false acceptances and first-judgment Brier/ECE/AUC; cross-check the current stored metrics for the other four runs. No model calls or graph/database runs were issued. All figures are reproducible from the pinned artifacts, subject to the existing evaluator's name matching and definitions.

| First judgment within the resolver's own selected conflicts | Original E4 | Second |
|---|---:|---:|
| Conflict judgments | 87 | 64 |
| New claim matches truth at decision time | 80 | 57 |
| Mean score | 0.361 | 0.346 |
| Score range | 0.082–0.612 | 0.007–0.899 |
| Brier | 0.381 | 0.426 |
| ECE (10 equal-width bins) | 0.560 | 0.568 |
| ROC-AUC | 0.748 | 0.574 |

These are **different selected populations**, each with 7 negative judgments, so AUC or Brier cannot be used as a head-to-head same-sample model comparison. The target here is new-value truth at the conflict time, not necessarily genuine transition. The first-judgment positive rate is around 92% and 89%, respectively; an in-sample constant set to that rate would have Brier approximately 0.074 and 0.097 (an explanatory lower-complexity reference, not a valid held-out model). Thus these scores are very poorly calibrated for the recorded targets. No claim of calibrated probability is warranted.

The current [metrics.md and metrics.json](https://github.com/MhmdAlTamimi/MA-BMF/tree/b0e98ba619fd9e83bacdfe65a9c757633144a729/results/wikidata-synthetic-v2/dev) omit the older E4 run; the E4 raw artifacts remain present. Earlier and later Mem0 reported scores differ because the branch's evaluator was corrected to restore relations when a previously invalidated value was re-added. I reproduced both 241/317 (old scoring) and 260/317 (corrected); outdated accepted moved from 3/21 to 18/21. Use the corrected numbers.

**Important scoring mismatch:** Original MA-BMF's accepted-store score is 192/317. Applying the same graph-edge current-answer readout used for the second method to the original *trace* yields 166 correct and 151 several-valued answers, with 153 document snapshots where the graph readout differs from the accepted-store readout. This does not mean the SQLite-aware retrieval design is invalid; it means the graph alone is not authoritative and cross-version comparisons require an explicitly identical readout or a documented accepted-state adapter.

### 2.3 Other experimental artifacts

**VERIFIED:** [results/history-dev/conflicts.csv and summary.csv](https://github.com/MhmdAlTamimi/MA-BMF/tree/b0e98ba619fd9e83bacdfe65a9c757633144a729/results/history-dev) are structured conflict diagnostics (92 rows). At the recorded 0.25 score cutoff, direct re-aggregation gives:

| Recorded model name | Correct fixed conflict decisions / 92 | True changes accepted / 61 | Wrong / outdated accepted |
|---|---:|---:|---:|
| latest | 61 | 61 | 10 / 21 |
| retain | 31 | 0 | 0 / 0 |
| shared | 65 | 43 | 3 / 6 |
| lookback | 72 | 53 | 3 / 9 |
| initial | 74 | 51 | 1 / 7 |
| confirmed | 63 | 37 | 1 / 4 |
| return | 78 | 50 | 1 / 2 |
| candidate | 74 | 51 | 1 / 7 |
| incumbent | 72 | 47 | 1 / 5 |
| sources | 74 | 51 | 1 / 7 |
| smooth1 | 61 | 43 | 3 / 10 |
| smooth5 | 71 | 53 | 3 / 10 |
| smooth20 | 74 | 53 | 2 / 8 |

Do not interpret these shorthand model names as verified mathematical definitions. I verified the CSV scores at that cutoff and their summary, not the provenance of the uncommitted computation, nor the data-dependent best cutoffs. The candidate/source columns are exactly equal to initial on all 92 rows. This is especially revealing: those recorded features did not generate an independent signal in this particular diagnostic. This does not prove that independent corroboration is useless.

**VERIFIED:** [results/baselines](https://github.com/MhmdAlTamimi/MA-BMF/tree/b0e98ba619fd9e83bacdfe65a9c757633144a729/results/baselines) contains a 95-row TEST conflict table and 318-row TEST online table (latest, retain, wait, initial, novel, vote, rule, full). [results/training-free](https://github.com/MhmdAlTamimi/MA-BMF/tree/b0e98ba619fd9e83bacdfe65a9c757633144a729/results/training-free) includes a 95-row TEST score table and 1,908 online rows across methods. [results/recorded-splits/summary.csv](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/results/recorded-splits/summary.csv) contains comparisons on edited versus accurate/recorded streams for both dev and test. [results/phase3/online.csv](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/results/phase3/online.csv) contains 645 aggregate rows with scenario names including correlated, copies, returns, noisy_prior, reversed, no_provenance, one_report, shared_error, replication, and wikidata; methods time, time_M, time_H, full, latest. Their existence matters: they are NOT equivalent to a raw event trace, and the corresponding generators/evaluation implementations for these newer tabulations are not identifiable in either pinned tree. They are leads to request from Mohammad, not reproducible evidence for adopting a model. I have deliberately not selected or tuned the recommendation using the previous TEST result columns.

**MISSING / UNVERIFIED:** The newer simulation/structured replay source scripts, exact feature definitions, threshold-selection logs, random seeds, per-observation results behind the large phase3 aggregate, dependency/reliability assumptions, and full run commands need to be recovered from the experiment author. Original historical reports named in NOTES (e.g. step2-wikidata-synthetic-v2-dev.md, baseline-results.md) and local SQLite .db are not in the pinned branch trees, though E4 exported facts/observations/conflicts are. The original large underlying Wikidata files and raw model-response caches are listed in the tree; I examined the generation code and processed data, but did not replay the entire raw snapshot or independently validate all Wikidata records against external primary sources. HoH raw parquet is not committed. Full HoH model traces and all exploratory handwritten runs were not independently re-scored; their reported metrics and code/edge-case findings were inspected. There is no ECT-QA end-to-end result identified. These distinctions limit causal claims.

## 3. Critical analysis of both approaches

### 3.1 Original weighted sigmoid: what works and what fails

**VERIFIED:** [belief.py](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/src/mabmf/belief.py), [store.py](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/src/mabmf/store.py), and [graphiti_policy.py](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/src/mabmf/graphiti_policy.py).

Let m0 be Claude's estimate of a relation changing within five years. Pooling the fact and all other observed facts with the same predicate:

- T = T_fact + T_predicate (elapsed observed spans in years).
- r = (n_fact + n_predicate) / T.
- m_obs = 1 − exp(−5r).
- a = T / (T + 5).
- m = (1 − a)m0 + a m_obs.
- b = sigmoid(z), where
  z = −3 + 5m + 0.5 log(1 + n_fact) + 0.25 log(1 + t_change) + 0.75 log(1 + t_old_seen).
- Replace the incumbent if b ≥ 0.50 in the recorded E4 run. Recompute the latest pair as observations arrive.

W1 is hand-chosen, not fitted. E1 initial only; E2 refined only; E4 full; E5 without initial estimate; E6 without both elapsed times; E6a/b remove one time feature.

**Strengths:** explicit intercept, interpretable inputs, scale-bounded response, pooling for cold start, preservation and recomputation, configurable thresholds and ablations. Original policy identifies candidate via Graphiti conflict flags and compares against accepted value even if the flagged historical value is not accepted. It tries to separate stated ends from inferred invalidation.

**VERIFIED weaknesses:**

1. **Numerical suppression.** Across all 87 original conflict inputs, mean initial mutability was 0.639 but mean refined mutability only 0.167, and every refined value was below the initial estimate. Pooled elapsed exposure grows rapidly; a short history on one fact inherits many years across other same-predicate facts. Sparse reports and predominantly uncertain/rejected events contribute much less to the numerator. The large weight on m and intercept −3 leave many z below zero. This is strong evidence of a mechanism for low recall, not evidence that changing one weight will cure the task.
2. **Wrong target.** Candidate A and candidate B with identical incumbent, time and prior receive the same score regardless of independent corroboration. A new current-valued report, a correction of a previously wrong incumbent, and a genuine transition can receive indistinguishable inputs. There is no likelihood/evidence term for the actual claim.
3. **Redundancy.** Change count enters both the pooled rate and the sigmoid. t_change and t_old_seen are often correlated; t_old_seen depends on reporting, not necessarily on true stability. Treating a long absence as strong evidence ignores informative missingness and uneven reporting. All positive coefficients assume monotonicity that need not hold for real tenure/hazard patterns.
4. **History is partly self-generated.** Default belief_stated credits stated end dates as one change and conflicts by their current belief, regardless of decision. These are not independent verified events. A confidently mistaken observation can feed the next estimate. The accepted-only variant creates an even clearer lock-in: rejection lowers future counts and rates. Pooling transfers errors across entities.
5. **Period identity.** ended_periods keys by value UUID, not by tenure/episode. A → B → A → C need not count two distinct ended A periods. If a stated end date is itself wrong, giving it unit weight is also unjustified.
6. **Limited revision.** SQLite preserves observations and conflicts and records reversals (49 of 87 conflicts have recomputations; 11 flip events in the exported store). However, adding a newer conflict marks all older conflicts non-live, so only one latest pair is reconsidered. Revising a pair is not the same as jointly comparing all viable values. Acceptance is not evidence. The store mutates latest belief/decision and filters change records by active; reconstructing historical as-known decisions requires the append-only recomputation logs rather than querying current fields. Re-activating and adding a change for the same conflict on successive flips could duplicate transition counts (code-level risk, not shown as a cause of the measured failures).
7. **Storage/readout mismatch.** Rejected edges can remain graph-valid. The original intended accepted-only retrieval can work only when every retrieval path honors the separate store. The independently reconstructed graph/store discrepancy in §2 quantifies why comparison against the second method is not controlled.
8. **Threshold dependence.** The observed 0.5 threshold is not a probability threshold with validated calibration. Applying 0.25 to the *same* 87 first judgments yields 67/80 true and 4/7 false judgments above threshold, but this is a post-hoc fixed-score exercise, not a sequential run at 0.25. Lowering the threshold changes accepted state, exposure, future candidate set and history. Do not claim that it recovers the original automatically.

**UNVERIFIED explanations:** How much of the low recall would vanish after removing the rate suppression, adjusting thresholds, fixing state bookkeeping, or adding claim evidence? This requires a controlled structured replay and ablation. The original sigmoid is not mathematically discredited as a classifier. Its hand-selected features and interpretation are the issue.

### 3.2 Second approach: what changed

**VERIFIED:** [belief.py](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/src/mabmf/belief.py), [graphiti_policy.py](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/src/mabmf/graphiti_policy.py), [first-version report](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/reports/ma-bmf-first-version.md) and [design Q&A](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/reports/ma-bmf-questions-and-answers.md).

Let p0 be Claude's probability of at least one change in one year. Under a homogeneous Poisson change process, lambda0 = −ln(1 − p0). With strength k = 1, accepted count N and years T since first document:

  lambda_hat = (k + N) / (k/lambda0 + T)  
  q = 1 − exp(−lambda_hat × delta), where delta is time since last accepted change.

The rate expression resembles a Gamma-Poisson posterior mean if lambda has a Gamma(shape k, rate k/lambda0) prior and N is an observed Poisson event count over known exposure. Plugging in the mean is **not** the full Bayesian posterior-predictive change probability (see §5 D). Here N is the system's accepted decisions, not an observed true event count. The rate is therefore a heuristic even if its algebra resembles a conjugate model.

The policy allows Graphiti's invalidation to occur first. If an ended edge represents the same declared fact and a different value, it judges q. On rejection it restores the earlier edge and deletes the new edge after the episode. It stores decision records, but does not maintain the earlier complete observation ledger or jointly assess candidates. The second version may reconsider an incoming repeated assertion through Graphiti because it deleted a rejected edge, but it cannot accumulate its corroboration as independent evidence.

**What improved:** simplicity, units and time horizon, fewer arbitrary weights, and a recorded end-to-end recall increase from 9/61 to 37/61. False acceptance increases from 1/31 to 3/31; online correctness recovers substantially. The policy no longer requires SQLite-aware retrieval.

**What it did not fix:**

- q is candidate-independent and not P(new claim true | conflict).
- No explicit support/contradiction aggregation, reliability, temporal validity check independent of Graphiti, or recoverable competing hypotheses. Decisions replace evidence; a false refusal can freeze the system.
- Accepted-only history confounds system conservatism with world stability: false rejection lowers rate, false acceptance inflates it. There is no hierarchical pooling for sparse individual histories.
- Zero initial score hard-returns (0,0). A supposedly immutable birthplace can still be *corrected* after a wrong initial value; p0=0 never allows it. Also if N=0 and delta=T, the plug-in q approaches at most 1 − exp(−k); with k=1, about 0.632 even after arbitrarily long gaps because the estimated rate shrinks. With p0=.01 and no accepted changes, a threshold .25 requires about 40 years (assuming delta=T); real rare changes can be rejected for decades. Threshold 0.75 would never be reached on that particular cold-start trajectory. These are mathematical consequences, not dataset estimates.
- The code uses document date for elapsed time and clamps negative durations; it does not solve retroactive corrections or missing/uncertain validity times. The hook is conditional on a prior Graphiti replacement. There is also a code-level unguarded facts[fact_id] access in the replacement path: a missing state could cause an error, but no such crash was verified in the complete dev run.
- Seven declared relation types only; undeclared relations and missed conflicts are bypassed. Deleting the new edge leaves source episode/entity, but does not guarantee the evidence is queryable as a complete structured claim. Source provenance is crucial for revision.

**Conclusion:** The simplification solves an engineering complexity problem and partially improves recall, but not the core scientific identifiability problem. Preserve the rate function as a baseline or a bounded prior, not the ultimate truth resolver.

### 3.3 Upstream and evaluation limitations

**VERIFIED / REPORTED as distinguished:** On dev the original policy detected 44 genuine changes, 7 wrong values, 36 confirmations, and no outdated cases at its decision hook; second detected 47, 7, 10, and zero respectively. Repeated confirmations of a true value after a missed change are legitimate conflicts against an erroneous incumbent; fixed stream labels call them false detection. This illustrates why distinguish fixed labels from actual state-relative conflicts.

Graphiti's published dev detection recall is .587 (stock) and .554 (edge types); both accepted only 43/61 and 41/61 genuine updates. Repository edge-case analysis reports numerous exact-match shortcuts, missed conflicts, equal timestamps, and late reprints. I confirmed from the processed dev data that **21/21** stale restatements repeat prior text exactly; the repo states 20/21 triggered the exact-sentence condition in its graph analysis. The difference between raw text repetitions and actual extracted edges matters. Returning to a genuine formerly held value can also be blocked by exact matching. A resolver gated by the upstream hook has limited opportunity to intervene.

Mem0 is pinned to 1.0.11 graph because the later installed 2.2.1 variant in this experiment had no graph module and did not update stored memories. Both systems substitute Claude CLI and all-MiniLM-L6-v2 for default providers. Mem0 document dates are injected in text; its personal-memory prompt is not tailored to news. The NOTES report embedding collisions (numeric names) in HoH and Graphiti entity-summary issues; these are plausible upstream errors, not verified universal limitations of either framework. Reusing identical LLM request caches is helpful but changed graph histories produce different requests; this is not a fixed-extraction causal comparison. Trace latency comparisons are affected by cache hits.

On edited HoH, reported Graphiti 170/246 online, 53/80 final; Mem0 89/246 online, 25/80 final. These are not official HoH benchmark scores. Of the 246 documents, 78 are researcher-added copies and none of the changes is independently classified as world transition vs error correction. The repository's small date edge-case study is useful as descriptive evidence, not a performance benchmark. ECT-QA remains a downstream QA option, not a resolver ground-truth dataset.

## 4. Theoretical and literature findings

This is a targeted evidence review rather than a formal systematic review. References were checked through primary or official publication records where available. Explicitly distinguish research on conflicts at query time from conflicts at ingestion.

### 4.1 What must be estimated?

Let X(t) denote the latent true value of a single-valued entity–predicate slot at world time t. Let O_i be an observation asserting a value V_i with provenance, publication time and any stated validity interval. The system's accepted value A(t) is a decision, not X(t).

Define separately:

- **Mutability:** P(at least one true transition in (t, t+h] | world-process assumptions, history).
- **Current claim truth:** P(X(t)=v | observations available by ingestion time, valid-time target t).
- **Genuine change:** P(X(t1) ≠ X(t0), X(t1)=v | evidence). Specify whether the target is endpoint change or a transition event. The latter can occur even if X(t0)=X(t1) due to A→B→A.
- **Decision:** whether to update accepted value, keep it, or defer, given scores, evidence and application costs.

Katsuno & Mendelzon [L1] distinguish revising erroneous beliefs about a world from updating beliefs when the world changes. Their logic formalization is not our algorithm, but this distinction is central. A correct incoming correction to a previously wrong value is not necessarily a change. Treating every disagreement against A(t) as a world transition mislabels recovery as change.

**Counterexample:** P(any CEO change over one year)=0.2 does not tell us whether a specific incoming named CEO is correct; P(the reported replacement | change) and P(the report occurs | no change) are required. Among possible replacements, a change may be to a third person. In a fully probabilistic approach one could include hypotheses no change, new candidate is a genuine replacement, another replacement, stale observation, erroneous observation, correction of prior belief. Phase 3 need not fit all latent causes; its primary target can be present truth and a separately scored genuine-change stratum. Never call a truth score a calibrated probability of change.

### 4.2 Literature that supports or challenges the proposal

| Reference | What it establishes | Direct implication for this project |
|---|---|---|
| Dong, Berti-Équille & Srivastava (2009), PVLDB [L2] | Dynamic truth discovery distinguishes source accuracy/freshness and dependencies; probabilistic fusion and copying detection. | This is very close prior art. Independent source evidence matters; neither voting nor time-only rule is sufficient. Novelty cannot rest on "first temporal belief maintenance." |
| Li et al. (2015), KDD [L3] | Sequential multi-source truth discovery explicitly models dynamic truths and evolving source reliability, exploiting temporal smoothness. | A temporal evidence mechanism is well-motivated, but source-free toy data cannot establish superiority to mature dynamic truth discovery. A simple temporal smoothness baseline is mandatory. |
| Zhang & Choi (2023), EMNLP [L4] | Fact-duration prediction helps detect information likely to become outdated in open-retrieval QA. | Mutability can be informative about *freshness*, not which disputed new value is true. A fixed-horizon score or typical duration is a defensible prior candidate. |
| Fierro et al. (2024), NAACL [L5] | Mutable and immutable facts differ in LLM representation, confidence and updates on MuLan. | Supports testing LLM mutability elicitation, not interpreting an arbitrary 0–1 model number as a calibrated hazard. |
| Wallat, Nejdl & Sikdar (2026), Findings ACL [L6] | On WIKIRECENTCHANGES, prompts to reason about mutability increased temporal reasoning but did not improve factual accuracy. | Direct challenge to assuming that modern LLM capacity or verbal reasoning ensures use of the right signal. Explicit numerical evidence-weighting and a no-mutability ablation are warranted. This study is parametric/context conflict, not ingestion of a multi-source stream. |
| Allein et al. (2023), Findings EACL [L7]; Qudus et al. (2023), ISWC [L8] | Time alignment changes relevance/support/refutation; TemporalFC predicts assertion veracity and temporal validity. | Dates are evidence about scope, not truth by themselves. Separate validity and ingestion times; time-aware filtering precedes or weights evidence. |
| Xu et al. (2024), EMNLP survey [L9]; Su et al. (2024), ConflictBank [L10] | Inter-context, context-memory and intra-memory conflicts differ; misinformation and temporal mismatch can have different effects. | Our study explicitly targets inter-document current-state resolution during ingestion; downstream answer benchmarks are secondary. |
| Ouyang et al. (2025), ACL, HoH [L11] | Outdated information in retrieval materially degrades RAG answer quality even when current evidence is present. | Strong downstream motivation and a future external check; snapshot differences alone do not distinguish genuine change from corrected errors. |
| Rasmussen et al. (2025), Zep/Graphiti preprint [L12]; Chhikara et al. (2025), Mem0 [L13] | Agent-memory systems integrate/update structured information and retrieve across sessions. | Useful engineering baselines but different objectives and benchmark tasks; compare with version-pinned, fair settings. |
| Tian et al. (2023), EMNLP [L14]; Guo et al. (2017), ICML [L15] | Probability calibration depends on task and model; confidence extraction and post-hoc calibration are empirical. | LLM mutability score and sigmoid-shaped number are not calibrated automatically. Evaluate calibration separately, with frozen parameters and held-out targets. |
| Rabiner (1989), IEEE [L16]; Chen et al. (2019), AAAI [L17] | Hidden-state sequences and uncertain KG representations can distinguish observations and latent states; uncertain graph embeddings retain confidence information. | A lightweight probabilistic temporal model is conceptually appropriate; graph embeddings or full dynamic models are unnecessary for a short POC. |
| Jensen et al. (1994), SIGMOD Record [L18] | Valid time and transaction time are distinct temporal database dimensions. | Represent both, plus publication/observation time when available; do not overwrite either with assumed upload date. |

**LITERATURE conclusion:** The novelty boundary is narrow. Historical mutability, temporal smoothness, evolving truth and evidence fusion are established themes. A defensible contribution for the course is a *specific tested integration* of LLM-derived mutability, history-informed refinement and reversible ingestion-time evidence scoring in RAG; not invention of the underlying probabilistic primitives.

### 4.3 Evaluate the candidate factors rather than assume them

| Factor | Legitimate information | Potential confounding | Phase 3 decision |
|---|---|---|---|
| LLM initial mutability | Relation-level volatility ranking or elicited horizon-specific prior | Uncalibrated; entity knowledge leakage; ignores duration scale | Keep cached relation-level ordinal/horizon estimate as a working hypothesis; test versus constant/no prior and simple relation-rate prior |
| Past changes and stability | Exposure-normalized transition history | Missing records, selection bias, latent errors, decisions are not truth | Use only corroborated observations or trusted pre-replay history; pool/shrink modestly; compare against fixed prior |
| Time since last change | Tenure-related change chance if duration process appropriate | Last system decision ≠ actual change; overlaps with history | Optional, use verified/corroborated transition time or clearly mark unknown |
| Time since last observation | Freshness and possible unobserved change | Observation schedule informative; different publications may be stale | For current-evidence decay; do not count silence as positive proof |
| Support and contradiction | Which value reports favor; disagreement under single-valued same-time scope | Copies, shared source, repeated falsehood, outdated claims | Core factor; group/cap sources, compare candidate and alternatives |
| Sliding window/decay | Time relevance; allows correction over long histories | Discards rare but valuable evidence; a recent old report remains old; double counts elapsed time with q | Prioritize validity eligibility, then one simple decay or window ablation |
| Accepted/rejected claims | Decision provenance and candidates for reconsideration | Acceptance history leaks predictions into facts | Retain all observations; do not weight an observation because of prior acceptance/rejection |
| Source reliability | Can distinguish trusted and error-prone reports | Source labels/reliability data absent; impossible to identify from most v2 streams | No learned source reliability in minimum scope; deduplication and source grouping suffice; explicit sensitivity to equal-credibility assumption |
| Threshold | Action cost trade-off | Global cutoff hides different base rates and risks; threshold affects sequential history | Tune globally on dev only; report sensitivity and delay/coverage |

## 5. Candidate mathematical approaches

Common scope: single-valued slots, append-only evidence, online decisions, no future labels as features. Let u denote incumbent and v a competing candidate. Let E_v(t) be effective support. For observations available by decision t, an explicit incompatible valid interval has zero support for the *current* target (it remains in history); otherwise use current assertion reference time if available, then publication as uncertain proxy. A simple decay w_i = 2^(−age_i/h) has half-life h. Observations with missing reference time receive an explicit unknown flag and conservative policy. Deduplicate exact copies by known provenance lineage, not text alone: identical wording in independent sources may be real corroboration. Where source identity is absent, use distinct document IDs as a proxy only and report its limits.

For a provenance group g, use at most one relevant vote per slot at time t (latest relevant observation, with a defined tie/unknown rule). Then E_v = sum over groups reporting v of w_g. One-source equal weight is an **assumption**, not proof of independence or reliability. Alternatives to v are contradicting only when time scope and cardinality are compatible.

### A. Enhanced original sigmoid

**Intuition:** A discriminative classifier can learn whether a particular competing claim is currently true by separating volatility from candidate evidence. A conservative, low-dimensional amendment is more meaningful than appending many redundant terms.

For the binary pairwise comparison v versus u:

  z = beta0 + beta_m M(t) + beta_e [log(1+E_v) − log(1+E_u)] + beta_r R_v(t)  
  score(v vs u) = sigmoid(z).

M(t) is a centered bounded mutability feature (possibly the hazard q below), and R_v is optional explicit time-scope evidence such as dated current assertion rather than a stale interval (omit if already reflected in E). A third candidate can be compared using a shared candidate score with a common normalization across candidates; pairwise sigmoid outputs for several candidates are not generally mutually coherent. For Phase 3 retain at most 2–3 active predictive features; one candidate per comparison or a common ranking with margin. Use a weak L2-regularized logistic model if adequately supported by development data. Fit only on training/dev subgroups; calibrate only if enough distinct fact groups. If weights are pre-specified, the result is a heuristic score. Logistic output is an estimated probability only under a validated labeled target/model, not by boundedness.

**Inputs:** grouped dated observations for competing values, prior/historical feature, current slot and candidate states, labeled conflict truth for learned coefficients.

**Strengths:** directly comparable to Phase 2, interpretable feature contributions, testable no-mutability/no-evidence ablations, avoids arbitrary raw counts. **Limits:** original dataset has near-perfect asymmetry in repeat false evidence and few false judgments, so fitting multiple coefficients is precarious. Correlated features and selection bias; coefficients won't generalize from one relation mix. Logistic fitting on a history that was produced by the model can be endogenous; do not feed labels for new validation/test claims.

**Revision:** recompute all eligible candidates from append-only observations at each event, persist score history; no feedback from prior decisions except explicitly as incumbent action reference (not source evidence). Reconsider former rejected candidates when new support arrives.

**Complexity/compatibility:** low to moderate; reuses original belief.py concept, store schema and config pattern but replaces pairwise-only live conflict and storage/readout coupling. Time-limited suitability high as a comparison, not as a many-parameter headline model.

### B. Bayesian belief updating (two hypotheses or categorical states)

**Intuition:** Separately model latent world state and noisy observation. For a simplified fixed-time binary hypothesis H = "v is current" vs not H, start with prior pi_v and observations E:

  posterior odds = prior odds × product_i LR_i  
  LR_i = P(O_i | H, E_previous) / P(O_i | not H, E_previous).

If conditionally independent sources and equal known reporting skill r > 0.5 are assumed, a supporting report for v contributes r/(1−r); an opposing report contributes (1−r)/r in a binary exhaustive case. For K candidates a simple symmetric emission is P(report j | X=k) = r if j=k, else (1−r)/(K−1). Real misinformation or staleness is not symmetric, and reports can favor unknown values.

Mutability gives a **transition prior**, not automatically pi_v. If incumbent u is certainly true at the anchor and q is probability state differs at t, prior P(v)=q × g(v | change) for v ≠ u, with transition destination distribution g. Under at-least-one-change interpretation q is only a bound/proxy for endpoint change with returns. If incumbent uncertain, mix over all prior states; include OTHER. Update using likelihood once per independent observation or group. Do not repeatedly multiply the same evidence or first use a report to create q and then multiply it as independent confirmation.

**Inputs:** rate/exposure estimates, transition destination distribution, source/error likelihoods, valid times and groups. The v2 generator's error injection rate is not a calibrated independent source accuracy r: false rates conditional on conflict differ from overall document error rate, and synthetic observations are not independent publishers.

**Strengths:** principled separation and coherent probabilities under explicit assumptions; supports correction of incumbents. **Limits:** parameters nonidentifiable from v2 alone; posterior confidence can be unjustified with correlated errors, temporal model misspecification or omitted third candidate. Bayesian probability conditional on an assumed model is not empirical calibration.

**Revision:** store observations and inference states; recompute fixed-time posterior or re-filter since late evidence time. Never use predicted labels as known truth. **Complexity:** low for a binary illustrative/sensitivity analysis, moderate for a fitted categorical temporal model; not the primary POC unless credible error/transition priors are available. Existing pure belief functions can host calculation, but stores must be adapted.

### C. Lightweight temporal evidence scoring (recommended)

**Intuition:** A useful transparent control is a contest between the observations supporting each value. Mutability modifies the evidence needed to *switch*, never directly votes for any particular alternative. This tests the central research question with the fewest estimated quantities.

Define S(v,t)=log(1+E_v(t)), where E_v sums time-weighted provenance-group support, as above. Compare the top challenger v* (max S among non-incumbent eligible candidates) to incumbent u:

  D = S(v*,t) − S(u,t) + alpha × (2q − 1).

q is a bounded time/mutability-derived feature, e.g. q=1−exp(−lambda_prior × delta) under a change-time approximation; delta is elapsed time since a prior corroborated incumbent observation, or a marked first-seen proxy for cold start, before the new observation. A constant q=0.5 or alpha=0 gives the evidence-only control. If volatility estimates are ordinal, use a pre-defined mapping to bounded centered M and call it a mutability adjustment rather than q. alpha ≥ 0 is deliberately bounded (the adjustment cannot exceed alpha). This is an illustrative formula to pre-register, not empirical optimum. Compute E for **all** active candidate values; accept only if D ≥ tau and the best challenger has a distinct sufficient current-evidence advantage relative to any other challenger (define a deterministic tie/defer rule). Require at least one eligible supporting observation; high q alone cannot elect an unseen value. A globally fixed margin delta_min between the two leading challengers or a tie rule is enough. An optional score visualization sigma(D) is only a monotone rescaling, not a probability.

For simplicity, the POC can use a single decision threshold on D; record keep/defer as not switching rather than adding many action thresholds. Use timestamp relevance to reduce old support; don't classify an old document as automatically false. Return a provisional initial incumbent with its evidence; if all current evidence is invalid/absent, report unknown or retain the last belief marked stale, not fabricated truth.

**Refining history:** Estimate relation-level lambda_prior from independent known pre-replay history or development-only trusted event/exposure counts, with a pseudocount and finite floor. To test per-slot history refinement, use only events corroborated in the available stream by a predeclared evidence rule (e.g. distinct provenance groups supporting a new value at the same reference-time episode), with capped one event per episode. Keep these labeled "inferred transitions." Shrink toward relation-level initial rate: lambda_hat=(a + N_corroborated)/(b + T_observed), with a/b chosen to encode the relation prior, T restricted to covered history rather than unobserved calendar span if measurable. Do not give the score itself credit as an independent observation. If valid exposure is not available, use initial-only primary C+M and label history feature a sensitivity experiment; a separate oracle-history diagnostic can quantify the potential but must never be a practical test feature. Include no-history and constant mutability comparisons.

**Inputs:** claim ledger, current validity/reference dates, source/provenance proxy, initial relation prior, optionally well-defined history. **Output:** signed score/margin, relative ranking and decision; not calibrated. **Strengths:** few assumptions, transparent contributions, feasible, reversible, straightforward ablation. **Risks:** arbitrary weighting, equal-source assumption, reporting rates and time scales differ, persistent coordinated false evidence still defeats the method. If a core feature (lineage) is missing, test a document-ID proxy and a correlated-copy sensitivity scenario.

**Revision:** compute from raw cumulative evidence, not prior accepted decisions; allow a previous reject or former current value to win. Record every version of the decision separately. Store raw evidence even after it decays or stops being currently relevant.

**Complexity/compatibility:** lowest useful change; a pure Python/Pandas replay using structured stream.json plus an observation/decision list or lightweight SQLite. Reuses original ledger ideas, second's rate as optional input and existing evaluator definitions after fixing target semantics. Graphiti integration is an adapter after intrinsic evaluation, not a dependency.

### D. Improved second (change-probability) approach

**Intuition:** Preserve the rate model as one transition feature but condition on evidence. Replace the final q threshold with a two-stage prior/evidence calculation. If no returns and a known initial state for a binary interval, under Poisson events and Gamma(a,b) rate posterior:

  P(no change over delta | history) = ((b+T)/(b+T+delta))^(a+N)  
  q_predictive = 1 − P(no change).

This integrates over rate uncertainty rather than exponentiating the posterior mean. It is valid only for correctly measured event counts/exposure, homogeneous rate and the specified Gamma prior. A varying rate or recurrent endpoint state requires a different transition model. The LLM's annual probability can inform a rate hyperprior or ordinal mapping, but not assert precision. Shrink to pooled relation history; never force q to exactly 0 for correctable beliefs.

Then use q_predictive as M in C/A, or combine pi_v=q_predictive × g(v|change) with LR as in B. Keep independent claim evidence and support for old/candidate values. This is substantially more than a threshold tweak; the deletion policy and accepted-only counter must change.

**Inputs/model output:** event/exposure prior, elapsed interval, candidate evidence; q is change propensity, resolver score/posterior is claim belief under its own assumptions. **Pros:** time units and a meaningful probabilistic prior; comparison with existing second code isolates whether evidence or rate improvement contributes. **Cons:** sparse and censored observations, rate misspecification, returning values, source error, and incorrect incumbent. If accepted-only counts are used, q is still policy-dependent. **Revision:** preserve the ledger and replay competing candidates with C/A/B. **Complexity:** low-moderate; reuse chance_of_change with clear documentation, but no longer tether decisions to Graphiti's replacement hook. Good secondary variant, not a standalone explanation of truth.

### E. Alternative: small categorical hidden-state temporal filter

**Intuition:** Treat the world as states X_t in the observed candidate set plus OTHER; the observed documents are noisy emissions. This handles uncertainty over incumbents and returns without declaring accepted states true. A Markov formulation:

  predicted pi_t(v) = sum_u P(X_t=v | X_previous=u, delta_t) pi_previous(u).  
  filtered pi_t(v) = P(O_t | X_t=v) predicted pi_t(v) / sum_k P(O_t | X_t=k) predicted pi_t(k).

Construct transition matrix with persistence and off-diagonal moves (possibly from a continuous-time generator); the off-diagonal probabilities sum to the probability of a different endpoint, not necessarily probability of at least one event. Add explicit unknown state and an emission model for stale versus current statements if data support it. Repeated copies are not independent emissions. Process in arrival order and re-filter the affected prefix on delayed observations with earlier valid time, without rewriting what was known at the earlier transaction time. No future smoothing output may be used as an online prediction.

**Inputs:** candidate states, times, transition rates/destination probabilities, source emission model, grouped evidence. **Output:** model-conditional current-state distribution and optionally posterior transition event. **Strengths:** strongest theoretical separation, reversible probabilistic state maintenance, multi-candidate consistency. **Limitations:** reliable emissions/transition parameters absent, unknown candidates and state-space management, sparse facts, out-of-order observations. A simplified equal-emission sensitivity example is feasible; fitting a robust HMM on current v2 alone is not. Complexity O(K²) per step for a dense transition matrix, low in small K but model design/testing overhead substantial. Defer full implementation unless C/D results justify it. The original ledger could serve as input; no need for a graph neural network.

## 6. Worked examples and failure scenarios

All numerical examples here are hypothetical mathematical illustrations, not experiment outcomes.

### 6.1 Probability of change vs truth: Bayes

Suppose q=0.05, incumbent correct at anchor, binary exhaustive possibilities and P(report v | v current)=0.8, P(report v | u current)=0.2. The prior candidate probability is 0.05 *only* under an assumption that every transition leads to v and no returns occur.

- One supporting report: posterior = (.05×.8)/(.05×.8+.95×.2) = 0.174.
- Three conditionally independent reports: odds = (.05/.95)×4³ = 3.368; posterior = 0.771.
- Three copies of one report: evidence should count once; 0.174, not 0.771.
- If q=.8 but the first observation is very unreliable, a different likelihood or prior over many destination values can substantially reduce candidate truth. High hazard does not identify v.
- For a truly immutable relation and uncertain initial incumbent, prior uncertainty must remain; forcing pi_v=0 on the correction is wrong.

This example demonstrates feasibility of Bayesian reasoning but also the consequences of assuming r, independence and a binary state. We do not know these quantities from v2.

### 6.2 Revisable evidence score: C

Assume alpha=.25 and tau=0 for illustration. Valid current support E_A=2, E_B=1, low q=.1.

  D(B,A)=ln(2)−ln(3)+.25×(−.8)=−.605.

Keep A; store B with its evidence. A's older evidence decays to E_A=.5, three independently attributed B observations give E_B=3. If q remains .1:

  D(B,A)=ln(4)−ln(1.5)−.2=0.781.

Switch to B even for a stable type. If the three B records are a copied cluster, group them as one vote; with the original E_A=2, D remains negative. If B's older publications concern a prior validity interval, their current eligibility is zero, irrespective of count. A stale A→B→A return is possible if new evidence actually supports A; never hard-ban previously seen values.

### 6.3 Failure cases to explicitly test

| Case | What should happen | Why existing methods struggle |
|---|---|---|
| Rare true change immediately after strong incumbent report | Initially cautious; corroboration can overturn incumbent | Low q or suppressed m blocks update irrespective of evidence |
| Highly mutable fact, false new value | Retain/defer unless candidate has sufficient evidence | Change likelihood may be high for any candidate |
| First recorded value wrong, true fact immutable | Correct current value, count as correction not world change | Accepted-only or p0=0 causes lock-in |
| False claim repeated from same source | One provenance-group contribution | Counting documents rewards copying |
| False claim repeated independently or coordinated across sources | May still fool equal-source methods; measure failure | No source-reliability signal guarantees correctness |
| Old article republished today | Historical evidence or uncertain relevance, never automatic latest truth | Publication/arrival date substitutes for valid time |
| A→B→A real return | Maintain distinct temporal episodes | Novelty rule or per-value ended-period count misclassifies return |
| Late corrections with explicit past interval | Preserve historical correction and current incumbent separately | Single pair and date-only gating may overwrite current |
| Conflicting A, B, C at once | Rank all; defer ties; do not accept two exclusive values | Pairwise scores can be inconsistent |
| No evidence within window | Unknown/stale status, not confident rejection or switch | Raw mutability might increase willingness despite missing support |

### 6.4 Why a sigmoid is not a problem in itself

With a log-odds model, sigmoid is exactly the inverse of logit. For Bayesian binary updating under fixed independent likelihood ratios, log odds are additive. The original architecture can therefore accommodate an appropriate sigmoid with a candidate-specific log-likelihood term or a supervised feature learning model. What is not justified is mapping any collection of positive volatility features into a probability labeled "truth" without measuring truth, calibrating, or including observation likelihood. Replacing sigmoid with an exponential does not correct this conceptual error.

## 7. Comparative decision matrix

Subjective research planning ratings: 1 weak/expensive, 5 strong/feasible. Ratings describe Phase 3 practicality under *available data and limited time*, not empirical performance. Equal-weight total is a transparent prioritization aid, not evidence. Scientific soundness assumes each candidate's limitations are explicitly reported.

| Candidate | Soundness | Gap match | Testability | Data fit | Feasibility | Interpretability | Time fit | Contribution | Total /40 | Rank |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C temporal evidence + bounded mutability | 4 | 5 | 5 | 4 | 5 | 5 | 5 | 4 | 37 | 1 |
| A enhanced sigmoid | 4 | 5 | 5 | 3 | 4 | 4 | 4 | 4 | 33 | 2 |
| D change rate + separate evidence | 4 | 4 | 5 | 3 | 4 | 4 | 4 | 4 | 32 | 3 |
| B probabilistic updating | 5 | 5 | 4 | 2 | 3 | 4 | 3 | 5 | 31 | 4 |
| E categorical temporal filter | 5 | 5 | 4 | 2 | 2 | 3 | 2 | 5 | 28 | 5 |

B/E would rank higher if independent source accuracy, event exposure and enough temporally diverse labeled histories were available. C is not intrinsically more scientifically sophisticated; it is easier to falsify without inventing probability parameters. A and C can share one ledger and scoring features, and D can reuse C's evidence layer. Do **not** implement all five. C evidence-only and C+bounded prior/history, original fixed score, and second fixed score are enough for the first experiment; add A if time permits or if probability estimation is crucial. B supplies the conceptual justification and sensitivity example; E is future work.

## 8. Dataset suitability assessment

### 8.1 Verified construction and audit

**VERIFIED:** [build_wikidata_stream.py](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/scripts/build_wikidata_stream.py), [fetch_wikidata.py](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/scripts/fetch_wikidata.py), [processed v2 data](https://github.com/MhmdAlTamimi/MA-BMF/tree/b0e98ba619fd9e83bacdfe65a9c757633144a729/data/processed/wikidata-synthetic-v2).

Wikidata snapshot from 14 December 2026, seed 20261214, generated observation window 2000–2025. Seven relations: P169 CEO, P286 head coach, P488 chairperson, P6 head of government, P35 head of state, P36 capital, P19 birthplace control. Clean with English labels and at least year-precise starts; merge consecutive same-value periods, infer missing ends from next start, clip short overlaps, reject larger overlaps (exclusive-value assumption). Among eligible facts, dev/test alternates within changing/stable groups per relation, then samples to approximate document quota. This is better than v1 oversampling changes but neither a globally natural fact distribution nor a natural document stream.

A true report follows each eligible period start; true confirmations generated with Poisson rate 0.25/year; an old value may be repeated after a true transition with probability .3; wrong values drawn at .05 per true document from relation-specific values never true for the target slot, at uniformly sampled dates. False observations are synthetic; wording is templated; the dates of generated claims are publication proxies distinct from Wikidata world-valid periods. Birthplace controls are separately sampled from people appearing in the streams. The dataset's split-level summary is internally consistent with observed documents, except 55 dev timelines vs 54 observed slots.

| Audit item | Dev | Historical test |
|---|---:|---:|
| Documents | 317 | 318 |
| Observed slots / timeline slots | 54 / 55 | 63 / 63 |
| Initial values | 54 | 63 |
| Confirmations | 171 | 160 |
| Genuine change cases | 61 | 57 |
| Wrong value cases | 10 | 19 |
| Outdated cases | 21 | 19 |
| True-at-publication mismatches against generated timeline | 0 | 0 |
| Documents with no reference value at publication time | 2 | 0 |
| Slots with exactly one document | 9 | 16 |
| Slots with ≥3 documents | 35 | 37 |
| Repeated exact text beyond first occurrence | 193 | 180 |
| Genuine change followed later by another observation of the same value | 36/61 | 30/57 |
| Genuine change followed later by a true observation of the same value | 28/61 | 24/57 |
| Wrong value followed later by another observation of same value | 0/10 | 0/19 |
| Outdated restatement followed later by another observation of same value | 0/21 | 0/19 |

Dev and historical test observed slots and subject QIDs are disjoint; three entities overlap if subject OR value QIDs are combined. All observed first reports are generated as true. Dev has an unobserved timeline Q329607|P286. Two stale dev examples (DEV0107 VimpelCom and DEV0267 International Association of Economic and Social Councils and Similar Institutions) fall in gaps without a known valid reference value. A false label still agrees with the generator's equality check when truth is None, so zero mismatches is not proof of fully observed ground truth. Explicitly classify unknown intervals; exclude from primary current-state accuracy denominator or count separately.

Relation skew: dev includes 61 true changes from just 16 observed slots (summary counts 17 timelines with changes); 15 are P6, 15 P286, 13 P35, 11 P488, 6 P169, 1 P36, none P19. Only 31 false/stale conflict cases in dev; 10 wrong values, 21 stale. Stable relations are intentionally represented. This can make relation-based classification appear to work when a dataset generation mechanism induces a relationship between type and conflict label.

### 8.2 Key validity threats

- **One-sided corroboration:** false or stale claim values never receive subsequent support, so a waiting/repetition policy enjoys an artificial advantage. More observations ≠ more independent sources; dataset has no source ID, lineage, distinct observation time, ingest arrival time or stated valid interval in individual records. You cannot evaluate a source model on mere document counts.
- **Truth by construction:** timelines are retrospectively assembled from a 2026 snapshot, not verified at every past decision. Wikidata may record incomplete, disputed, corrected, missing or overlapping periods. Cleaning chooses single values, merges same values, imputes ends and drops ambiguous facts. Year-precision dates appear as precise day boundaries. The generator can use the entire history to ensure a wrong value is never true; that knowledge must stay strictly in the labeler, not resolver. This construction systematically excludes some realistic plausible incorrect values. Explicitly distinguish synthetic ground truth from verified world truth.
- **Temporal leakage:** streams are chronologically sorted by publication, no independently simulated arrival delays. If algorithms use timelines, case labels, true_at_publication, value pools from future periods, or a known future "genuine change" case as features, evaluation is invalid. Retrospective labels are fine for scoring only. Even LLM may have memorized actual historical entities; avoid entity names in mutability prompts. Do not equate publication with event date.
- **Class imbalance:** 225/317 dev docs are initial/confirmation; overall accuracy is dominated by non-contentious states. On fixed clash cases genuine prevalence=61/92=66.3%. For policy-selected first judgments prevalence is much higher. Metrics on different populations cannot be compared directly.
- **Sparse/uneven history:** observation counts and actual tenure vary greatly; exposure measured from first document includes time with no independent coverage. Few truly rare transitions; dev only one capital change; no test capital change. Birthplace errors are corrections rather than world changes, but first source is always correct. This favors strong stability priors.
- **Template and timing shortcuts:** identical repeated sentences and generated timing patterns favor exact matching, recency, novelty and evidence counts. Real texts include corrections, paraphrases, shared sources, uncertain dates, and competing but non-conflicting validity periods.
- **Historical test reuse:** TEST score/output artifacts already exist. It is not defensible to claim this split is now pristine. No selection was based on its performance in this investigation. Treat both old splits as historical diagnostics and create a fresh locked final set. Split by subject/slot component across relations, not individual events, and keep all variants of one scenario family in the same group. Preserve chronology within each slot and consider forward-time holdout for temporal generalization.

### 8.3 What can actually be evaluated now?

| Target | V2 status | Minimal remedy |
|---|---|---|
| Genuine changes and synthetic wrong/outdated reports | Yes, within cleaned reference timelines; narrow type/timing | Keep base v2 for reproducibility |
| Repeated supporting reports | Yes for true claims, no independent source provenance | Add synthetic provenance and independent/copy alternatives |
| Repeated contradicting misinformation | Effectively absent for repeated same false value | Inject repeated false claims and stale repetitions with matched opportunities |
| Previously rejected true candidate recovers | Possible via later true confirmations (28/61 dev) but asymmetric and not guaranteed; reject labels depend on method | Controlled sequences: recover after initially ambiguous true report; false burst; return; correction |
| Temporal relevance / validity | Limited: publication only, sorted | Add arrival and reference/valid dates with delays, old text reprints, stale and genuinely late current reports |
| Historical mutability | Limited, true transitions in sparse timelines | Use causal pre-replay history / warmup; separate exposure from missingness; inspect future rate against labels only |
| Source reliability/copying | No | Simulate known group IDs; no claim of learned reliability |
| Real natural document stream | No; text synthetic | Keep optional edited HoH for downstream limits; do not require external dataset for first experiment |

### 8.4 Recommended smallest modification

Do **not** discard v2 or rebuild a large real-world corpus. Preserve unchanged historical v2 as an audit benchmark. Add a compact, predeclared evidence-stress supplement using existing Wikidata-style slots or fictitious single-valued entities. Use deliberately crossed scenarios rather than engineering a dataset to favor MA-BMF:

1. Fast/slow fact (change prior categories) × true change/false report × early/late report × one/multiple evidence groups. Ensure stable facts sometimes genuinely change and volatile facts sometimes receive false claims.
2. Within repeated scenarios, vary whether repeated evidence comes from distinct source groups, identical lineage copies, or correlated shared error. Match true and false support opportunities; include one-report authentic changes so waiting is penalized.
3. Add corrections from an initially wrong state (including an immutable attribute), real returns A→B→A, three competing values, stale republication and delayed explicit-valid-time evidence. Track current state, change events and recovery separately.
4. Each record: obs_id, slot/entity/predicate ID, asserted value, source_id, provenance_group, publication_time, observed/reference_time if stated, validity interval if stated, arrival_time. **Separate labels** true_current_value, true_at_reference, world_change event ID, stale/wrong/correction type, independent simulator lineage, ground-truth valid intervals. The resolver receives observable metadata only; simulated source-group ID is available only in the provenance-aware setting, unknown in a realistic sensitivity setting.
5. Create dev scenario families and fresh held-out families/slots with seed and exact generation parameters frozen before scoring. A feasible planning target might be ~20–40 development and ~20–40 locked held-out **independent fact/scenario sequences**, each with 4–12 events, balanced across primary conditions. This is a suggested workload (not a power calculation); adjust based on time and show confidence intervals. Generate all systems' inputs identically. Predefine scenario distributions rather than tune to produce a winner.

For a real-data validation later, select a small manually adjudicated subset of Wikidata histories and dated independent reports; HoH/WIKIRECENTCHANGES are useful external relevance checks but neither directly supplies independent multi-source ingestion labels. A complete natural multi-source stream is future work.

## 9. Recommended minimum viable Phase 3 framework

**Core proposal:** Evidence-preserving, mutability-aware current-belief selection. Two layers:

1. **Prediction / prior:** estimate volatility using a cached relation-level LLM score (ordinal or horizon-specific; record prompt/model), optionally refine with causal corroborated history and shrinkage. The prior regulates how strongly the resolver prefers stability; it does not tell which claim is true.
2. **Observation / belief:** aggregate eligible, dated evidence for each competing value; distinguish copied/repeated reports, compare candidate and incumbent, choose via bounded prior adjustment and a frozen margin. Record current provisional state and all rejected alternatives.

Recommended input/output schema:

| Entity | Required fields |
|---|---|
| Observation ledger (append-only) | obs_id, slot, value, source/document, provenance group if known, arrival, publication, reference/valid dates + missing flags |
| Per-slot summary | candidate values, effective support, elapsed/exposure information, initial/refined mutability, known/uncertain validity |
| Decision history (append-only) | decision time, previous state, candidate scores and contributions, accepted/retained/deferred, threshold/config version, supporting observation IDs, rationale |
| World-reference data (evaluation only) | latent value timeline, true transition events, labels, unknown intervals |

At each arrival: normalize the slot, store evidence even if duplicate, group/cap contributions, assess time scope and all viable values, calculate score, select candidate vs incumbent, log decision. Duplicate reports may be stored but receive no additional independent vote; a previously rejected value stays eligible for valid new evidence. Don't rewrite past decisions; a later belief revision is a new transaction event. If correcting an earlier asserted state, annotate retroactive validity without changing what the system knew earlier.

**ASSUMPTIONS:** single current value per slot in modeled intervals; observations of different values contradict only when time scope overlaps; source group independence is not guaranteed; equal-weight evidence prior is provisional; no learned reliability or deep temporal architecture. Missing valid time is unknown, not silently inferred from upload. For original v2 the target is true state at publication (arrival=publication as an explicit synthetic assumption).

**Keep:** Phase 1/2 problem/gap, initial LLM mutability hypothesis, historical refinement as ablation, temporal context, transparent scores, evidence and provenance retention, belief revision, threshold, Graphiti as integration environment, Mem0 as contextual baseline.

**Modify/remove:** change-only truth label; unfitted original W1 as headline model; accepted-only event counts; unbounded reliance on pooled spans; one-live-conflict restriction; deleting rejected evidence; store/readout inconsistency; Graphiti hook as sole gate; more than a few redundant features; default threshold 0.5 as "balanced probability." Preserve old branches as documented baselines, not implementations to repair simultaneously.

**Minimum contribution:** A causal ingestion replay showing whether evidence-aware bounded mutability improves the update versus error rejection trade-off over matched evidence-only and time-only controls, with correct preservation and recovery. No claim of novel or calibrated probability unless separately established. A result with no incremental mutability benefit is still a defensible finding.

## 10. Proposed experimental design

### 10.1 Research questions and hypotheses

- RQ1: Does temporally relevant, provenance-aware evidence improve over latest/retain/time-only on current-state and false-acceptance metrics? H1: at comparable genuine-change recall, evidence-aware resolution reduces false/outdated acceptance; quantify delay cost.
- RQ2: Does LLM-initial mutability add incremental value over the exact same temporal evidence score with a neutral/constant prior? H2: it improves false acceptance at matched recall or improves balanced performance without excessive delay. If no meaningful gain, remove or weaken it.
- RQ3: Does causal, corroboration-based historical refinement improve over fixed initial mutability? H3: benefit grows only with adequate history, not sparse/uncertain exposures. Evaluate inaccurate initial priors and cold-start separately.
- RQ4: Does retaining rejected evidence and re-evaluating it improve recovery after wrong decisions? H4: full revisable ledger improves recovery and decreases unresolved duration relative to dropping rejected evidence. Can fail under false corroboration.
- Optional RQ5: How much end-to-end error arises before resolution? Compare oracle-structured and Graphiti-extracted inputs with the same resolver.

### 10.2 Three evaluation layers

**Layer 1 — fixed decision diagnostic:** use gold structured slots with reference incumbent/known previous truth to assess original scores, original/second policy variants and evidence margins at identical conflicts. Only the diagnostic reference incumbent is oracle; do not present this as practical online performance. Use same target and eligible population. If history-of-true-events oracle diagnostic included, label it clearly.

**Layer 2 — online sequential resolver (primary):** replay observation stream arrival order. Initial incumbent is provisional first assertion, not oracle truth; each model retains its own accepted state and receives same raw evidence. Gold timeline/case labels kept out of feature generation. Full end-to-end state evaluation after each observation; same query time and readout. When resolving conflict against a wrong incumbent, reward correct current-state recovery, not just labeled first true change. Record fixed true transition event detection within a horizon and first acceptance latency. All methods get comparable provenance context when available; don't give one privileged future information.

**Layer 3 — Graphiti integration (secondary):** if Layers 1–2 pass, run a small fixed text sample through identical frozen extraction/detection; feed structured outputs/matched IDs to each policy. Log failures at extraction (missing relation/value), matching, validity parsing, candidate detection, resolver decision, storage/readout and retrieval. A correctly extracted claim that conflicts with same-slot incumbent needs a deterministic slot check (no unconditional destructive graph invalidation). Reuse stock Graphiti and declared-edge-types Graphiti for end-to-end comparisons, and Mem0 with exact version/provider/prompt/date differences disclosed if time permits; avoid claiming a resolver gain if only upstream inputs differ. Freeze extraction artifacts before comparison; if end-to-end runs differ in state and LLM requests, report that separately. A full Graphiti rerun is not prerequisite for the POC.

### 10.3 Minimal configurations / controls

| Config | Purpose |
|---|---|
| latest eligible report | Recency baseline, no mutability; do not unfairly ignore explicit historical validity |
| retain initial/incumbent | Conservative reference (poor genuine recall expected) |
| grouped temporal evidence, alpha=0 (C−M) | Tests evidence without mutability; primary comparator |
| grouped temporal evidence + LLM prior (C+M) | Incremental mutability effect |
| C+M plus causal historical refinement (C+MH) | Tests additional history, only if meaningful exposure/corroboration observable |
| original E4/W1 / second q | Fixed historical rules as controlled diagnostics; if adapted to structured replay clearly label adapter, freeze formulas and separately tune global thresholds on dev |
| C+M without source grouping and without temporal weighting | Minimal ablations: one factor at a time; group-by-document vs known lineage, time-neutral vs temporal |
| C+M without rejected-evidence retention (optional) | Direct test of belief revision benefit |
| Enhanced A (optional) | Regularized discriminative alternative if enough data, same features; no fit using held-out |

If schedule is extremely short, first four plus second q and original fixed rule as diagnostics suffice, with the history test added next. Do not launch full Cartesian hyperparameter sweeps. Existing evidence-only score is also a useful temporal truth-discovery baseline. An LLM judge against the same evidence (Phase 2 E3 not implemented) is optional only after structured baselines; do not make it the sole comparison.

### 10.4 Dev selection and held-out strategy

The two original v2 splits are historical; committed TEST artifacts have already been generated. Reserve and never inspect scores on a new locked evaluation set. Use previously unselected slots from the raw snapshot and/or new controlled scenarios, grouped by entity/scenario lineage, with separate seed. Keep historical v2 for transparent diagnostics. Record the entire protocol before new test.

For the initially tiny development set, predeclare a **small** sensitivity grid (e.g. two half-lives chosen from domain observation cadence, alpha=0, .25, .5 on the defined log-support scale, and a few margin thresholds, not a large search). Values are illustrative engineering choices and must be frozen before use. Use group-wise dev validation and sequential replay per configuration; avoid choosing winner by test metrics. If tuning logistic regression, reserve a separate calibration subgroup (or group cross-validation out-of-fold predictions) and keep locked final test untouched.

Select the single global threshold on development to maximize balanced accuracy or a predeclared cost (e.g. minimize false accepts + missed changes + delay penalty) subject to a genuine-change recall floor chosen *before* seeing candidate scores. A more informative target is lower wrong/outdated acceptance at matched genuine-change recall against evidence-only baseline. If recall floor is unattainable, report it rather than lower it post-hoc. Because decisions change the future state, run the whole stream for each candidate threshold; do not simply threshold past scores and call that an online run. Freeze tie policy, h, alpha, grouping and threshold choices before test. Probability thresholds .25/.50/.75 only have probability semantics for calibrated output; our raw D uses margin units.

### 10.5 Metrics and uncertainty

- Primary current state: per-event current-value accuracy (micro) **and per-slot macro** to avoid heavily reported slots dominating; current truth unknown reported separately. Also final-current accuracy, stale-current fraction, multiple/missing/deferred state fraction.
- Conflict decision: genuine world transitions accepted immediately and within predeclared time/event horizon (event-level recall); wrong and stale acceptance rates separately; precision, recall, F1, specificity/balanced accuracy on fixed clash events; fixed-population PR-AUC and ROC-AUC when continuous scores exist. Distinguish acceptance from correctness if the new report already equals stored value.
- Recovery: fraction of initially wrong beliefs corrected, earlier-rejected true claims accepted after support; time or number of new observations to recover; unresolved rate at stream end. Track false switches and unnecessary oscillations; report mean/median and survival/unresolved, not delay among successful recoveries only.
- Revision diagnosis: score trajectories, false-persistence and missing-date/copy cases. Separate true transition from correction; log whether accepted state was right before event.
- Mutability quality: evaluate predicted horizon-specific p or ordinal rank against **future labeled** event within specified horizon only as target, with right-censored cases excluded or handled explicitly; compare dev relation-frequency baseline. Do not validate prediction using the same events used to refine the rate.
- Probability quality: Brier and calibration plots/ECE only for an explicitly defined probability estimand on matched population. Brier = mean((p−y)²). Raw heuristic score is not probability; if a calibrated mapping is attempted, fit it on held-back dev groups. Show confidence intervals and bin counts; ECE is unstable with tiny sets. AUC/PR can rank raw score but do not establish calibration.
- Efficiency: local per-event processing time and ledger size, separated from LLM/extraction and cache latency.
- Report numerators and denominators, per-relation/scenario strata, uncertainty (paired bootstrap over whole fact/scenario groups, not individual correlated events, or exact descriptive intervals where suitable), and several prespecified failure examples. With tiny samples avoid strong significance/novelty claims.

**Success criteria (proposed, not established):** on new held-out groups, an evidence-aware model reduces wrong/outdated updates vs latest/time-only without an unacceptable reduction in event-level recall or excessive recovery latency; C+M shows a meaningful incremental gain over C−M at comparable recall; C+MH improves on C+M when independent history sufficient; copies/corrections/returns behave correctly by design. A confidence interval including no improvement or reversal warrants a qualified or negative result. If only evidence helps, report that mutability did not add measurable value. Do not claim success because online accuracy increases on a stream dominated by stable confirmations.

## 11. Prioritized implementation roadmap (proposed only; repository untouched)

| Priority | Work | Acceptance check | Indicative effort |
|---|---|---|---|
| P0 | Recover source scripts for existing later CSV runs from Mohammad, freeze branches/data/config and audit definitions | Know which results came from which runnable source; isolate historical test | 0.5 day, can proceed with new replay if unavailable |
| P1 | Agree on target: current truth vs genuine change; define common observable schema and label-only truth, unknown-time handling | One shared evaluator/ledger contract; exact labels inaccessible as features | 0.5 day |
| P2 | Structured dev replay for latest, retain, original/second fixed diagnostic, C−M, C+M | Identical input; no Neo4j/LLM except cached mutability; unit tests on synthetic failure cases | 0.5–1 day |
| P3 | Minimal evidence-stress scenarios; create new locked split and small predeclared development grid | No false-repeat asymmetry; copying, rare changes, corrections, returns evaluated | 0.5–1 day |
| P4 | Add causal history refinement and ablations only after checking exposure; run locked evaluation once | Paired comparisons and failure analysis; log all decisions and versions | 0.5–1 day |
| P5 | Optional integration into Graphiti with known extraction output/slot check and accepted readout | Tiny end-to-end experiment confirms correct current queries and evidence retention | 1+ days, defer if needed |

Time estimates are planning judgments, not known team availability. Start on P1–P3, not on a broad refactor. No repository files were modified and no new resolver was implemented in this investigation.

### Smallest next experiment to validate or invalidate the hypothesis

Use **the same** structured observations on unchanged old development stream and a small set of newly authored development-only scenario sequences (rare true vs rare false, frequent true vs frequent false, late arrival, wrong first value and independent vs copied corroboration). Expose only slot, asserted value, date, group metadata, and cached initial mutability. Replay online:

1. Latest-eligible and retain references.
2. Same grouped temporal evidence score with alpha=0.
3. Exactly the same evidence score with bounded mutability prior alpha>0, chosen only on development.
4. Time-only change propensity comparator; use historical original/second formulas as fixed diagnostics on common input.
5. If feasible, compare initial versus causal corroborated-history refinement.

Freeze thresholds by predeclared recall/cost rule. Measure false/wrong and stale acceptance at comparable true-change recall, current-state macro accuracy, recovery and delay. Check first report vs after second independent corroboration and repeated copied false claim. If C+M offers no benefit even when true/false evidence opportunities are balanced (or suppresses rapid genuine changes), the motivating hypothesis is weakened and should not be rescued by adding arbitrary weights. If C+M improves matched recall/false accept on dev, freeze and run new held-out groups to seek corroborating evidence.

**Final recommendation:** Enhance the *concept* of the original, but do not preserve either branch as the new algorithm. Create a separate research branch later only after agreeing on the evidence ledger, evaluation and prior interpretation. Reuse existing raw data, evaluator ideas and cached relation priors; treat Graphiti/Mem0 as external integration baselines. The proposed contribution is evidence-conditioned, temporal and revisable resolution, not manipulation of a sigmoid.

## 12. Limitations and future work

- **Preliminary evidence:** old dev trace results are a single run per configuration; name-matching heuristic and differing readouts limit causal comparison. The raw audit verifies outputs, not extraction correctness or model determinism. The existing TEST artifacts are contaminated as a pristine selection target. Missing newer generator source prevents reproducing their reported simulation results.
- **Scope:** one value/slot, sparse observed history, template-generated observations and constructed errors. No guaranteed real truth, source independence, or change event labels on general text. The study cannot establish that RAG ingestion improves in all domains.
- **Model limits:** bounded heuristics are not probability estimators. Equal source contribution can fail under coordinated reports, low quality, and missing provenance. Time weighting can suppress valid rare evidence; long silence is not proof of a transition. Corrections and transition events should remain distinct even if they use a common belief score.
- **Future research:** source reliability and dependency models (dynamic truth discovery), hierarchical and semi-Markov tenure/hazard processes, explicitly unknown states and missingness/censoring, state-space filtering including delayed observations, probabilistic calibration on larger independent datasets, learned/domain-sensitive decision costs, multi-valued relations/ambiguous temporal concepts, externally driven shocks and planned events, real source-stream validation, full HoH/ECT-QA downstream evaluation, scalable temporal KG integration and human override UI.

**Research integrity statement:** I did not invent or run proposed-model results, tune on the historical test outputs, modify the GitHub repository, or claim that the focused literature review proves novelty. The comparison matrix, illustrative coefficients, scenario sizes and roadmap are recommendations made without a specified Phase 3 deadline or cost function. Team agreement and empirical validation are needed.

## 13. References

### Academic sources (verified publication or official/preprint record)

- **[L1]** Katsuno, H., & Mendelzon, A. O. (1991 conference version; 1992 book chapter). On the difference between updating a knowledge base and revising it. *Belief Revision*, 183–203. [DOI: 10.1017/CBO9780511526664.007](https://doi.org/10.1017/CBO9780511526664.007).
- **[L2]** Dong, X. L., Berti-Équille, L., & Srivastava, D. (2009). Truth discovery and copying detection in a dynamic world. *PVLDB*, 2(1), 562–573. [DOI: 10.14778/1687627.1687691](https://doi.org/10.14778/1687627.1687691); [official proceedings PDF](https://www.vldb.org/pvldb/vol2/vldb09-335.pdf).
- **[L3]** Li, Y., Li, Q., Gao, J., Su, L., Zhao, B., Fan, W., & Han, J. (2015). On the discovery of evolving truth. *ACM SIGKDD*. [DOI: 10.1145/2783258.2783277](https://doi.org/10.1145/2783258.2783277); [full paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC4688022/).
- **[L4]** Zhang, M. J. Q., & Choi, E. (2023). Mitigating temporal misalignment by discarding outdated facts. *EMNLP*, 14213–14226. [DOI: 10.18653/v1/2023.emnlp-main.879](https://doi.org/10.18653/v1/2023.emnlp-main.879).
- **[L5]** Fierro, C., Garneau, N., Bugliarello, E., Kementchedjhieva, Y., & Søgaard, A. (2024). MuLan: A study of fact mutability in language models. *NAACL*, 762–771. [DOI: 10.18653/v1/2024.naacl-short.67](https://doi.org/10.18653/v1/2024.naacl-short.67).
- **[L6]** Wallat, J., Nejdl, W., & Sikdar, S. (2026). When facts change: Temporal knowledge conflict resolution in LLMs. *Findings of ACL*, 2154–2184. [DOI: 10.18653/v1/2026.findings-acl.103](https://doi.org/10.18653/v1/2026.findings-acl.103).
- **[L7]** Allein, L., Saelens, M., Cartuyvels, R., & Moens, M.-F. (2023). Implicit temporal reasoning for evidence-based fact-checking. *Findings of EACL*. [ACL Anthology official record](https://aclanthology.org/2023.findings-eacl.13/).
- **[L8]** Qudus et al. (2023). TEMPORALFC: A temporal fact checking approach over knowledge graphs. *ISWC*. [Official conference PDF](https://iswc2023.semanticweb.org/wp-content/uploads/2023/11/142650454.pdf).
- **[L9]** Xu, R., Qi, Z., Guo, Z., Wang, C., Wang, H., Zhang, Y., & Xu, W. (2024). Knowledge conflicts for LLMs: A survey. *EMNLP*, 8541–8565. [DOI: 10.18653/v1/2024.emnlp-main.486](https://doi.org/10.18653/v1/2024.emnlp-main.486).
- **[L10]** Su, Z., et al. (2024). ConflictBank: A benchmark for evaluating the influence of knowledge conflicts in LLM. [arXiv:2408.12076](https://arxiv.org/abs/2408.12076).
- **[L11]** Ouyang, J., et al. (2025). HoH: A dynamic benchmark for evaluating the impact of outdated information on retrieval-augmented generation. *ACL*, 6036–6063. [DOI: 10.18653/v1/2025.acl-long.301](https://doi.org/10.18653/v1/2025.acl-long.301).
- **[L12]** Rasmussen, P., Paliychuk, P., Beauvais, T., Ryan, J., & Chalef, D. (2025). Zep: A temporal knowledge graph architecture for agent memory. Preprint. [arXiv:2501.13956](https://arxiv.org/abs/2501.13956).
- **[L13]** Chhikara, P., Khant, D., Aryan, S., Singh, T., & Yadav, D. (2025). Mem0: Building production-ready AI agents with scalable long-term memory. [DOI: 10.3233/FAIA251160](https://doi.org/10.3233/FAIA251160); [arXiv:2504.19413](https://arxiv.org/abs/2504.19413).
- **[L14]** Tian, K., et al. (2023). Just ask for calibration: Strategies for eliciting calibrated confidence scores from language models fine-tuned with human feedback. *EMNLP*, 5433–5442. [DOI: 10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330).
- **[L15]** Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. *ICML*, PMLR 70, 1321–1330. [Official PMLR](https://proceedings.mlr.press/v70/guo17a.html).
- **[L16]** Rabiner, L. R. (1989). A tutorial on hidden Markov models and selected applications in speech recognition. *Proceedings of the IEEE*, 77(2), 257–286. [DOI: 10.1109/5.18626](https://doi.org/10.1109/5.18626).
- **[L17]** Chen, X., Chen, M., Shi, W., Sun, Y., & Zaniolo, C. (2019). Embedding uncertain knowledge graphs. *AAAI*, 3363–3370. [DOI: 10.1609/AAAI.V33I01.33013363](https://doi.org/10.1609/AAAI.V33I01.33013363).
- **[L18]** Jensen, C. S., et al. (1994). A consensus glossary of temporal database concepts. *ACM SIGMOD Record*. [PDF](https://www2.cs.arizona.edu/~rts/pubs/SIGMODRecordMarch94p52.pdf).

### Repository and project documents

- Project Phase 1 and Phase 2: supplied combined DOCX, *Phase_2_Solution_Design_and_Methodology_Submit (1)(2).docx*.
- [Original branch notes](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/NOTES.md) and [second branch notes](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/NOTES.md).
- [Original evaluator](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/scripts/evaluate_wikidata.py); [updated evaluator](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/scripts/evaluate_wikidata.py).
- [Original E4 trace + run metadata + facts](https://github.com/MhmdAlTamimi/MA-BMF/tree/b0e98ba619fd9e83bacdfe65a9c757633144a729/results/wikidata-synthetic-v2/dev/mabmf-graphiti-E4-W1-t0.50); [second trace + run metadata + facts](https://github.com/MhmdAlTamimi/MA-BMF/tree/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/results/wikidata-synthetic-v2/dev/mabmf-graphiti-t0.25).
- [Graphiti and Mem0 dev raw traces and metrics](https://github.com/MhmdAlTamimi/MA-BMF/tree/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/results/wikidata-synthetic-v2/dev).
- [Edited HoH metrics](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/results/hoh-edited/dev/metrics.md); [date edge-case findings](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/edge-cases/FINDINGS.md).
- [Wikidata v2 generator and data source](https://github.com/MhmdAlTamimi/MA-BMF/blob/b0e98ba619fd9e83bacdfe65a9c757633144a729/scripts/build_wikidata_stream.py); [processed data](https://github.com/MhmdAlTamimi/MA-BMF/tree/b0e98ba619fd9e83bacdfe65a9c757633144a729/data/processed/wikidata-synthetic-v2). HoH original dataset: [HoH-QAs](https://huggingface.co/datasets/russwest404/HoH-QAs).

