# MA-BMF Solution Design: Mutability-Aware Belief Maintenance on Graphiti

*Phase 2 working document. It defines the end goal (v1 system) and the path to it. The [last section](#7-changes-to-the-phase-2-docx) lists the matching changes to the Phase 2 docx.*

**Status:** design, nothing built yet. All external claims were checked on 2026-11-21 against the sources pinned in [Section 1](#1-what-we-build-on-verified). Numbers in worked examples were recomputed by script (see [Appendix A](#appendix-a-reference-implementation-of-the-belief-math)).

---

## 0. Summary

We do not build a new memory system. We build on **Graphiti** (`getzep/graphiti`, the open-source engine behind Zep), which already stores facts as bi-temporal edges, detects contradictions at ingestion and never deletes history. Graphiti resolves every contradiction with one fixed, certain rule: *the edge with the later valid time wins*. We change two things:

1. **Replace** that rule, for a declared set of single-valued relations, with a **belief** that the disagreement is a genuine change. The belief comes from the relation's **mutability**: an LLM prior refined by the fact's observed history.
2. **Add** a deterministic **slot lookup**, so that two claims about the same entity and relation are always compared. Graphiti's own candidate retrieval does not guarantee this (see [1.1](#11-graphiti-what-it-actually-does)).

Everything else in Graphiti stays as it is: extraction, entity resolution, storage, search. Stock Graphiti is therefore the most direct baseline, and all other components are identical.

---

## 1. What we build on (verified)

| Source | Version read |
|---|---|
| Graphiti code | `getzep/graphiti` @ [`9b8a463`](https://github.com/getzep/graphiti/tree/9b8a4630092084734b080f2e6f409c2c23bdcc3a) (graphiti-core 0.31.2, 2026-11-20) |
| Zep paper | Rasmussen et al., arXiv:2501.13956 v1 |
| TG-RAG paper and code | Han et al., arXiv:2510.13590 v1; `hanjiale/Temporal-GraphRAG` @ [`58a57e0`](https://github.com/hanjiale/Temporal-GraphRAG/tree/58a57e0bc173064fa0ad7ccf595cf6e266523619) |
| CONFLICTS | Cattan et al., arXiv:2506.08500 v2 |
| HoH dataset | Hugging Face `russwest404/HoH-QAs` (current release) |
| Wikidata constraints | Live Wikidata API (`P2302` on each property) |

### 1.1 Graphiti: what it actually does

Code paths are in `graphiti_core/utils/maintenance/edge_operations.py` unless stated otherwise.

**Candidates.** For each newly extracted edge, Graphiti runs two hybrid searches (BM25 + cosine, RRF reranking, default limit **10**; `search/search_config.py`):
- (a) *duplicate candidates*: edges between the **same pair of entities**, in either direction (`_pair_search_filter`, L404–426);
- (b) *invalidation candidates*: the top-10 text-similar edges anywhere in the graph group, with no filter, minus those already in (a) (L552–579).

**Decision.** One LLM call (`decide_edge_against_candidates`, L928–1032, prompt `prompts/dedupe_edges.py::resolve_edge`) returns two index lists: `duplicate_facts` and `contradicted_facts`. The result is binary. It carries no conflict type and no confidence.

**Resolution rule.** `_apply_temporal_invalidation` and `resolve_edge_contradictions` (L762–830) apply a deterministic rule:
- If a contradicted candidate has a **later** `valid_at` than the new edge, the **new edge** is expired. A late-arriving old fact loses.
- Otherwise each contradicted candidate with an earlier `valid_at` gets `invalid_at = new.valid_at` and `expired_at = now`.
- If either edge has **no `valid_at`**, nothing is invalidated, and both remain valid.
- Edges whose validity intervals do not overlap are skipped.

So the rule is **"later valid time wins, and the contradiction is certain"**. The Zep paper (§2.2.3) describes the policy as "prioritizes new information" along transaction time. The current code orders by valid time instead.

**History.** Invalidated edges are kept, with `invalid_at` and `expired_at` set. Nothing is deleted.

**Consequence for us.** "Acme –CEO→ Ben" and "Acme –CEO→ Cara" connect **different entity pairs**, so they are never duplicate candidates. They are compared only if Ben's edge happens to rank in the top-10 text-similar edges for Cara's. Graphiti has **no notion of a slot** (entity + relation), and the Zep paper reports **no evaluation of invalidation correctness**, only end-task QA (DMR, LongMemEval).

**Reusable pieces:**
- **Relation canonicalization**: custom edge types (Pydantic models) plus `edge_type_map` plus `strict_edge_types=True` force extraction into a fixed relation vocabulary (`prompts/extract_edges.py` L96–116; `enforce_edge_type_signatures`, L718–759).
- **Structured injection**: `Graphiti.add_triplet` (`graphiti.py` L2362–2520) runs the same dedupe → contradiction → invalidation path without text extraction.
- **Logging**: `ingestion/change_set.py::ResolutionTrace` records candidates and every edge operation.
- **Single patch point**: `_apply_temporal_invalidation` is called at exactly two sites, L644 (`resolve_extracted_edges`, used by `add_episode`) and L907 (`resolve_extracted_edge`, used by `add_triplet`).

### 1.2 TG-RAG: how it connects and chooses facts

Confirmed in the paper (§III, §V-D):
- Facts are quadruples `(v1, v2, r, τ)`. Entity nodes are shared across time.
- Facts between the same pair at different times are kept as parallel temporal edges.
- A time hierarchy (year → quarter → month → day) links time nodes to the edges active at that time. Each time node gets an LLM report built bottom-up from its facts and its children's reports.
- Incremental updates add new quadruples and regenerate only the affected reports along ancestor paths.
- At query time an LLM maps the question's explicit or implicit time to time nodes. The top-K = 20 relations by cosine similarity are kept, then filtered to the question's period.
- Personalized PageRank runs from the filtered seeds, and edges outside the period score zero. Top chunks plus time reports go to the generator.

**Not in the paper, but in the code** (`tgrag/src/core/building.py` L306–334, L544–612): each entity pair has one stored edge whose description is a dict keyed by timestamp, merged with `dict.update`. A second extraction with the same pair and timestamp **silently overwrites** the first. Two facts are never compared. Change is handled only by time filtering at query time.

### 1.3 Other checks

| Claim | Finding |
|---|---|
| "Only Graphiti compares two facts directly" | **Overstated.** Mem0 (Apache-2.0, `mem0ai/mem0` @ [`fff8a64`](https://github.com/mem0ai/mem0/tree/fff8a6472512d1bc1a4bccab8c645b65a1df7fe5)) also compares a new fact with retrieved memories, but differently from what our Phase 1 review describes. The **paper version** had an LLM choose ADD / UPDATE / DELETE / NONE (`DEFAULT_UPDATE_MEMORY_PROMPT`, still in `mem0/configs/prompts.py`). The **current code** uses an add-only prompt (`ADDITIVE_EXTRACTION_PROMPT`, `mem0/memory/main.py` L944): a contradicting memory is added and **linked** (`linked_memory_ids`) to the old one, and both stay, with no resolution and no valid time. Deletion now happens only through an explicit delete call, which removes the memory from the vector store and keeps its text in a SQLite `history` table (`is_deleted = 1`). What is unique to Graphiti is **bi-temporal, non-destructive** invalidation that stays searchable. |
| "Wikidata marks CEO-like relations single-value" | **No.** CEO (P169), chairperson (P488) and head coach (P286) have no cardinality constraint. Head of state (P35), head of government (P6) and capital (P36) use *single-best-value* (Q52060874), not *single-value* (Q19474404); so does date of birth (P569). Constraints are not a reliable cardinality source, so **we declare cardinality ourselves**. |
| CONFLICTS taxonomy | Five classes with counts: No conflict (161), Complementary (115), Conflicting opinions/research (115), **Outdated / Freshness (62)**, **Misinformation (5)**; n = 458. The setting is query time (query + retrieved documents), not ingestion. |
| HoH dataset | Current release: **111,972 rows** (the docx says 96,124; the benchmark is refreshed). Monthly snapshots **2024-06 to 2024-12**. Fields: `question`, `answer`, `evidence`, `outdated_infos[]` (answer, evidence, date), `document{id,title}`. **No subject or relation fields, no revision IDs.** |

---

## 2. End goal: the v1 system

### 2.1 Architecture

![MA-BMF v1 architecture: grey = Graphiti unchanged, coral = new or replaced](figures/architecture.svg)

*Figure 1. Grey boxes are Graphiti unchanged; coral boxes are new or replace a Graphiti step. A PNG copy for the docx is at [figures/architecture.png](figures/architecture.png).*

**Integration.** Pin graphiti-core 0.31.2 as a thin fork. At the two call sites of `_apply_temporal_invalidation` (L644, L907), send edges whose type is in scope to an async `BeliefPolicy.resolve(edge, candidates, episode)`. Other edges keep the stock path.

Belief data is stored in a **SQLite sidecar keyed by edge uuid**, not in `edge.attributes`. Graphiti re-extracts and replaces attributes during dedupe, and clears them when a schema map has no model for the edge (L1136–1171).

### 2.2 Scope of v1

- **Single-valued, entity-valued, time-varying relations only.** For each relation we declare its cardinality and its *functional endpoint*: the side that holds one value at a time.
- Relation set, chosen to span the mutability range:

| Relation | Wikidata | Slot side | Expected mutability |
|---|---|---|---|
| place of birth | P19 | person | immutable (control) |
| capital | P36 | country | rare |
| head of state | P35 | country | years |
| head of government | P6 | country | years |
| chief executive officer | P169 | organization | years |
| chairperson | P488 | organization | years |
| head coach | P286 | team | fast |
| member of sports team | P54 | person | fast |

- Slots whose Wikidata timeline contains overlapping values (for example, co-heads of state) are removed during cleaning.
- Multi-valued relations, literal values (dates, numbers), opinions and anything else go through **stock Graphiti**, unchanged.

### 2.3 Slots and conflict typing

A **slot** is (functional-endpoint entity, relation type), for example `(Acme, CEO_OF)`. It is the unit the whole method reasons about. Its **timeline** is every edge in the slot, with source documents, valid time and record time.

**Value overlap.** With single-valued, entity-valued relations, two claims either name the same entity node or a different one. Partial value overlap (granularity such as "April 1912" vs "10 April 1912", or partially overlapping lists) only occurs with literal or multi-valued relations, which are outside v1. The open "partial vs full overlap" question therefore reduces, in v1, to **time overlap**.

**Valid time** is the edge's `valid_at`. When that is missing, it falls back to the document's publication (reference) date. This also closes the stock-Graphiti gap where a missing date means nothing is invalidated.

Let `o_ref` be the slot's reference value, and `τ_conf` the latest valid time at which `o_ref` was observed. A new claim `(o_new, τ_new)` is typed as follows.

| New claim vs `o_ref` | Outcome | CONFLICTS analogue |
|---|---|---|
| Same value | **Support**: add provenance, advance `τ_conf` | No conflict |
| Different value; both intervals explicitly bounded and disjoint | **Transition**: recorded history, counts as one change, no conflict | Different time scopes |
| Different value; `τ_new > τ_conf` | **Update-type conflict** → belief that a genuine change happened | **Freshness vs Misinformation** |
| Different value; `τ_new ≤ τ_conf` (disputes an already-confirmed period) | **Revision-type conflict** → status `disputed`; no change belief in v1, counted and reported | Misinformation on one side |

The last two rows are the update vs revision distinction from Katsuno & Mendelzon (1991), already in our background section. An update-type conflict asks *did the world change?* A revision-type conflict asks *which record is wrong?*, which a change rate cannot answer. For a single-valued fact the belief is exactly CONFLICTS' **Freshness vs Misinformation** split. Opinions and complementary information fall outside slot logic by construction.

### 2.4 Mutability model: an LLM prior refined by history

Mutability is modelled as a **rate of change** λ (changes per year), with a Gamma–Poisson model.

**1. LLM prior per relation type.** One call per relation type asks for the typical number of years between changes. This gives the prior rate `m_r` (for example, CEO about 8 years, so `m_r = 0.125`). Answers like "never" are floored at `m_r = 0.001` per year so the arithmetic stays defined. Prompt, model and answer are stored in `relation_prior`.

**2. Pooled history at the relation-type level** (empirical-Bayes style). The prior is combined with the history of *other* slots of the same type, up to the current time only:

$$\mu_r = \frac{\kappa\, m_r + N_r}{\kappa + T_r}$$

`N_r` and `T_r` are the changes counted and the years observed across those slots. κ is a single global setting: how many pseudo-years of trust the LLM prior gets.

**3. Slot posterior.**

$$\lambda_s \sim \text{Gamma}(a', b'),\qquad a' = \kappa\,\mu_r + n_s,\qquad b' = \kappa + T_s$$

- `T_s` is the valid-time span of the slot's observations.
- `n_s` is the number of recorded transitions plus the **sum of beliefs of the slot's closed conflicts**. Using the expected count avoids a threshold and avoids feeding hard, possibly wrong, labels back into the rate.

With κ = 16 and `m_r` = 0.125, the prior is Gamma(2, 16), which is the LLM's guess worth 2 pseudo-changes over 16 pseudo-years.

### 2.5 Belief for an update-type conflict

**Prior: will the value have changed in the gap?** Integrating over the uncertainty in λ (the posterior predictive of the Gamma–Poisson model):

$$P(\text{change in }\Delta) = 1 - \left(\frac{b'}{b'+\Delta}\right)^{a'},\qquad \Delta = \tau_{new} - \tau_{conf}$$

Δ is the time since `o_ref` was last **confirmed**, not the time since the last change. The exponential model is memoryless, so time since the last change carries no information. What matters is the unobserved gap in which a change could have happened. *(A Weibull hazard, where tenure length matters, is a v2 extension.)*

**Evidence: how much do the claims shift it?** In odds form:

$$\text{posterior odds} = \text{prior odds} \times L_{new}^{\,k_{new}} \times L_{old}^{\,k_{old}}$$

- `k_new` is the number of distinct documents claiming `o_new` (including the one that opened the conflict). `k_old` is the number of distinct documents claiming `o_ref` with valid time after `τ_new`.
- There are two global error rates and no source-reliability model:
  - ε_m: the misinformation rate, i.e. a never-true value is reported;
  - ε_s: the stale rate, i.e. the previous value is restated after a change.
- `L_new = (1 − ε_s − ε_m) / ε_m` and `L_old = ε_s / (1 − ε_s − ε_m)`.
- A new value is **strong** evidence for change, because misinformation is rare: CONFLICTS has 5 of 458. Seeing the old value again is only **weak** evidence against change, because stale documents are common, which is HoH's premise.
- This is the component that answers the docx's open question on *repeated erroneous observations*. It is isolated and replaceable. Its known weakness is that copied sources are not independent.

**Slot state.** A slot has at most one open conflict (`o_ref` vs `o_cand`). It is updated as observations of either value arrive. A third value closes it at its current belief and opens a new conflict.

**Worked example** (the docx's CEO case). Person X was observed in January 2023 and confirmed in January 2024. A document in January 2025 names Person Y.

Settings: `m_r = 1/8`, κ = 16, `T_s` = 1 year, `n_s` = 0, Δ = 1 year, ε_m = 0.05, ε_s = 0.2 (illustrative values; the real ones are fitted on validation data).

| Relation (m_r) | Prior | After 1 claim of Y | After 2 independent claims | 1 claim, then stale "X is CEO" |
|---|---|---|---|---|
| CEO (0.125/yr) | 0.108 | **0.645** | 0.965 | 0.326 |
| Place of birth (0.001/yr) | 0.001 | **0.014** | 0.171 | — |
| Head coach (0.4/yr) | 0.306 | **0.869** | — | — |

The same evidence yields different beliefs depending on mutability. This is the central hypothesis, made testable.

### 2.6 Statuses and storage

| Status | Meaning |
|---|---|
| `current` | The slot's reference value `o_ref` |
| `candidate` | Open conflict, belief < 0.5 |
| `superseded` | Former `o_ref` after the belief crossed 0.5 |
| `disputed` | Revision-type conflict |

When a conflict's belief crosses 0.5, `o_ref` switches. This is internal bookkeeping only: later claims need one value to be compared against. Only at that switch do we set Graphiti's `invalid_at` on the old edge, so stock time-filtered retrieval keeps working. The switch is reversible: the conflict keeps updating and can flip back. **Applications read the belief, not the status.** Decision thresholds stay with the application, as the docx decided.

SQLite sidecar:

```
relation_prior(relation, m_r, prompt, model, created_at)
slot(slot_id, entity_uuid, relation, o_ref_edge, tau_conf, n_s, T_s)
conflict(conflict_id, slot_id, edge_ref, edge_new, type, delta, a_post, b_post,
         prior, k_new, k_old, eps_m, eps_s, belief, status, updated_at)
```

### 2.7 Retrieval output: the explanation is the calculation

For each in-scope edge returned by Graphiti search, the sidecar join adds:
- relation type, LLM prior rate `m_r`, pooled rate `μ_r`
- slot changes `n_s` and years `T_s`
- Δ, prior, `k_new`/`k_old`, final belief, status
- the competing edge(s) with their source documents and dates

No separate explanation module exists. These are the terms of the computation, so every number is inspectable, testable and replaceable on its own.

---

## 3. Path to the end goal

Each step ends with a gate that must pass before the next step starts.

| Step | Work | Gate |
|---|---|---|
| **0. Reproduce stock Graphiti** | Neo4j (Docker) + graphiti-core 0.31.2. Run ~20 hand-written CEO episodes covering a change, a stale restatement, a wrong value, a missing date and a distractor-heavy entity. Log with `ResolutionTrace`. | Every invalidation is predicted in advance, including the missing-`valid_at` and top-10-miss cases. |
| **1. Data** | Wikidata Query Service (SPARQL, per property, start/end qualifiers P580/P582, sampled entities; no full dumps) → cleaned slot timelines → **split by slot** (train/val/test). A **stream generator** samples dated observations from the true intervals, adds stale restatements after changes and wrong values drawn from the same relation's value pool. Labels are known by construction. | Enough slots with ≥ 1 change for each relation. The pilot reports the counts. |
| **2. Core library** `mabmf/` | Pure Python, no Graphiti dependency: slot timeline, conflict typing, mutability model, belief update, explanation record. | Unit tests reproduce the worked example in 2.5. |
| **3. Offline experiments (RQ1–RQ4)** | Replay the stream in global time order, using only past information. Fit κ, ε_m and ε_s on validation slots only. Costs about 8 LLM prior calls, plus the LLM-judge baseline on a subsample. | Results table and reliability diagrams for all baselines. |
| **4. Graphiti integration** | Strict custom edge types for the 8 relations, slot lookup (Cypher on functional endpoint + edge name), the patch at the two call sites, the sidecar and the retrieval join. | On the Step 0 stream, plus a Step 1 sample injected via `add_triplet`, integrated decisions **equal** the offline library's. |
| **5. Text and downstream (RQ5)** | HoH items whose extracted edges map to in-scope types. Measure slotting coverage and precision on a manual sample. Then run QA with stock Graphiti vs MABMF-annotated retrieval. | Coverage reported honestly, even if low; QA comparison complete. |

Steps 2–3 carry the research claim and do not depend on Graphiti. Step 4 is the systems contribution. Step 5 tests real text and downstream value.

---

## 4. Evaluation

### 4.1 Baselines and ablations

| ID | Configuration | Docx mapping |
|---|---|---|
| B0 | **Stock Graphiti rule**: belief ∈ {0, 1}, later valid time wins | new; most direct comparison |
| B1 | LLM prior only (static mutability, no history) | E1; Zhang & Choi-style |
| B2 | History only (`μ_r` without `m_r`) | E5 |
| B3 | LLM judge given both claims and dates, returns a probability | Baseline 2; Wallat-style |
| Full | LLM prior + pooled history + slot history + evidence | E4 |
| A1 | Full with Δ fixed (no temporal-gap feature) | E6 |
| A2 | Full with symmetric ε (single likelihood ratio) | new |
| A3 | Full without type-level pooling | new |

E2 (history refinement) and E3 (history-agnostic handling) correspond to the B1-vs-Full and B0/B3 comparisons.

### 4.2 Research questions → measurements

| RQ | Measurement |
|---|---|
| RQ1: does history improve mutability estimates? | Predictive log-likelihood of held-out future change counts per slot: B1 vs B2 vs Full |
| RQ2: does history improve belief calibration? | Brier score, ECE, log loss and reliability diagrams for B0–B3 and Full. Precision, recall and F1 at 0.5, to compare with B0's binary decisions |
| RQ3: how does quality change with more observations? | All metrics bucketed by slot history length, plus a history-truncation experiment (hide early history) |
| RQ4: which components matter? | Ablations A1–A3, plus B1 and B2 |
| RQ5: does it help downstream RAG? | HoH QA: accuracy against the current answer, and **outdated-answer rate** (answers matching `outdated_infos`) |

**Label for a conflict:** Y = 1 if and only if Wikidata shows `o_new` true at τ_new and a different value true at τ_conf (a real change happened in the gap). Conflicts where `o_ref` itself was wrong at τ_conf are counted and reported separately.

**Leakage rule:** every belief is computed only from what was ingested before τ_new. Pooled type-level history uses only other slots' past.

---

## 5. Risks specific to this design

| Risk | Mitigation |
|---|---|
| Graphiti's top-10 candidate search misses same-slot facts | That is why the slot lookup (A) exists; Step 0 measures how often stock Graphiti misses. |
| Missing `valid_at` in extracted edges | Fall back to the publication date; report how often the fallback is used. |
| Stream generator may not reflect real error patterns | Report results per error type; Step 5 tests real text; real Wikidata revert history is a v2 source of genuine errors. |
| Correlated (copied) sources break the independence assumption | Count distinct documents only; report sensitivity to ε; flag as a known limitation. |
| Low HoH coverage of in-scope relations | Report coverage as a finding; RQ1–RQ4 do not depend on it. |
| Graphiti upstream changes | Pin 0.31.2; keep the patch to the two call sites. |

---

## 6. Deliberately left for v2

- Weibull hazard, so that tenure length (time since the last change) matters.
- LLM priors conditioned on the entity (for example startup CEO vs large-company CEO), not just the relation type.
- Multi-valued and literal-valued relations, where partial value overlap and granularity matter.
- A belief for revision-type conflicts.
- Real erroneous observations from Wikidata revert history (Pellissier Tanon & Suchanek, 2019).

---

## 7. Changes to the Phase 2 docx

| Docx section | Change |
|---|---|
| §1.1 Proposed solution | State that the framework is built on Graphiti: one step replaced (resolution rule), one added (slot lookup). Introduce the slot. |
| §2.1 Figure 1 | Replace with the grey/coral diagram from 2.1. |
| §2.2 comp. 2 (matching) | Slot definition; relation canonicalization via strict custom edge types; declared cardinality. |
| §2.2 comp. 3 (conflict detection) | Conflict-typing matrix from 2.3. |
| §2.2 comp. 4–6 | Replace the logistic-regression formula with 2.4–2.5. The new model needs no training labels, every term is readable, and the "time since most recent change" feature becomes "time since last confirmation". |
| §2.3 CEO example | Use Δ = 1 year (since the January 2024 confirmation) and the numbers from 2.5. |
| §3 Technology | graphiti-core 0.31.2 + Neo4j + SQLite sidecar. Drop the Mem0, LightRAG and RAGFlow options and the "relational database only" rationale. |
| §4 Baselines | Add B0 (stock Graphiti) as the most direct baseline. |
| §5.2 Datasets | Wikidata via SPARQL is primary. HoH: 111,972 rows in the current release, a 6-month window and no relation fields; used only in Step 5. ECT-QA and CRAG are dropped from v1: neither gives per-fact change outcomes, and CRAG labels questions rather than facts. |
| §5.5 Experiments | Map E1–E6 to the table in 4.1. |
| §6 Risks | Add the rows from Section 5. |
| Phase 1 lit review (Agent Memory) | Mem0 sentence: add that the current open-source release is add-only, linking contradicting memories instead of updating or deleting them; the ADD/UPDATE/DELETE behaviour is the paper version (Chhikara et al., 2025). |

---

## Appendix A. Reference implementation of the belief math

This is the specification Step 2's unit tests check against. It reproduces the table in 2.5.

```python
def change_prior(m_r, kappa, n_s, T_s, delta):
    """Gamma-Poisson posterior predictive P(at least one change in delta years)."""
    a, b = kappa * m_r + n_s, kappa + T_s
    return 1 - (b / (b + delta)) ** a

def belief(prior, k_new, k_old, eps_m, eps_s):
    """Odds update with misinformation (eps_m) and stale (eps_s) rates."""
    l_new = (1 - eps_s - eps_m) / eps_m
    l_old = eps_s / (1 - eps_s - eps_m)
    odds = prior / (1 - prior) * l_new ** k_new * l_old ** k_old
    return odds / (1 + odds)

p = change_prior(m_r=1/8, kappa=16, n_s=0, T_s=1, delta=1)    # 0.108
belief(p, k_new=1, k_old=0, eps_m=0.05, eps_s=0.2)            # 0.645
belief(p, k_new=2, k_old=0, eps_m=0.05, eps_s=0.2)            # 0.965
belief(p, k_new=1, k_old=1, eps_m=0.05, eps_s=0.2)            # 0.326
```
