# MA-BMF Phase 3.2 — Dataset report

**Version 1.0 · 31 December 2026 · Dataset design, implementation and validation**

## 1. Executive summary

The new dataset supports a controlled test of current-state resolution using changing facts, fallible reports, copied evidence, unknown timing and incorrect initial beliefs. Each split contains 144 matched worlds, 144 independently generated process histories and 36 targeted stress histories. The 144 matched worlds share 48 input streams. Development contains 3,051 distinct documents and the private evaluation contains 3,078. A separate 26-case fixture suite checks behavior.

The most important improvement is that errors can acquire corroboration. In the process panel, 45 of 155 incorrect probes and 31 of 117 outdated probes received a subsequent independent same-value report during the same tenure. In historical Wikidata v2 development the corresponding counts for **any** later same-value report were zero for both classes. The new data also include 77 silent transitions. These are properties of the generated sample.

All 20 automated tests passed. Both splits regenerated successfully and passed identity and structural-fingerprint checks. A shared text benchmark is ready for adapter-level use. Live Graphiti and Mem0 ingestion still requires an environment with the frameworks, Claude CLI and graph services. The local evaluation uses a private seed and owner-only permissions. It has no independent custodian.

## 2. Research and academic submission objectives

The Phase 2 methodology document, `4, selects **Graphiti and Mem0**. The submission needs an implemented resolver, at least two baseline comparisons on the same data and metrics, an explanation of differences, reproducible artifacts, a 6–10-page paper and AI-use statement and logs. This dataset supplies the observations, private truth, query schedule and common text inputs. The resolver, empirical comparison and paper follow in later work.

The research distinguishes change propensity from claim truth, validity from arrival, and disagreement from transitions. The primary task is to serve the correct value over time, including silent periods. Evaluate genuine changes, false adoption and correction separately. Keep a controlled structured-input experiment and an end-to-end text experiment. Limit any comparison to methods receiving the same information within that experiment.

The original document names in the request were renamed in Git commit `5cc1c95`. The [research investigation](MA-BMF_Phase_3_1_Research_Investigation.md), [preliminary protocol](MA-BMF_Phase_3_2_Preliminary_Experimental_Protocol.md) and [independent investigation](MA-BMF_Phase_3_3_Independent_Scientific_Investigation.md) were read in that order of development. Sections 16–17 of the last document guide this release. The report filename follows the requested submission name.

The clean starting checkout was `phase2-experiments` at `5cc1c95b12cba87b0150b18b423c5439fb964932`. The other inspected tips were `main` at `8b4ed787063841b3a8e0d9728dbc26b75ed00c2c` and `origin/ma-bmf` at `faf8e125fdc080a6694d370aae4c5d3b5900d6c0`. The new work is on local `phase3-evidence-resolution`. Generator hashes pin the uncommitted implementation.

## 3. Existing dataset inventory

The inventory inspected the working tree and reachable Git history. Run `python3.11 -m experiments.phase3.historical` for a machine-readable inventory of paths, fields, null counts, categories and exploratory CSV headers. The counts below distinguish source statements from generated observations.

### Wikidata snapshot

The [fetch script](../scripts/fetch_wikidata.py) queries dated statements and a separate birthplace sample. `data/raw/wikidata/2026-12-14/` has 61,034 rows across 25,057 subjects and 26,143 subject–predicate pairs. There are 24,160 label entries in `labels.json`. Counts are before cleaning or splitting. These records supply no independent document histories. Named fields are subject and value IDs, English labels, starts/ends and their precision, except P19, which lacks dates. The repository identifies Wikidata as CC0.

| File | Rows | Subjects/slots | Missing subject labels | Missing value labels | Missing end |
|---|---:|---:|---:|---:|---:|
| P169.json | 7,388 | 5,037 | 694 | 810 | 4,513 |
| P19_people.json | 113 | 110 | 0 | 0 | All undated |
| P286.json | 15,186 | 3,971 | 9,129 | 6,306 | 3,402 |
| P35.json | 957 | 196 | 0 | 11 | 207 |
| P36.json | 95 | 42 | 14 | 14 | 39 |
| P488.json | 36,052 | 16,602 | 32,970 | 32,239 | 13,998 |
| P6.json | 1,243 | 185 | 0 | 14 | 195 |

The large-relation label subsampling explains much of the missingness. The frozen snapshot supports repeatable local processing. Reissuing the live queries would sample a changing knowledge base.

### Processed and authored streams

Paths below are under `data/processed/` unless otherwise specified. Each has `stream.json`. The split streams also have `timelines.json`. Counts of slots describe histories, with independence unverified. All have publication dates, text, claim, slot, case and truth-at-publication fields. No individual publisher, origin group, ingestion time or separately structured reference time is present. The historical runners accept the registered processed formats.

| Stream | Documents | Subjects / slots | Predicates | First / confirmation / genuine / wrong / stale |
|---|---:|---:|---:|---|
| wikidata-v1/dev | 308 | 66 / 66 | 7 | 66 / 146 / 68 / 12 / 16 |
| wikidata-v1/test | 302 | 73 / 75 | 7 | 75 / 142 / 59 / 12 / 14 |
| wikidata-synthetic-v2/dev | 317 | 54 / 54 | 7 | 54 / 171 / 61 / 10 / 21 |
| wikidata-synthetic-v2/test | 318 | 63 / 63 | 7 | 63 / 160 / 57 / 19 / 19 |
| hoh-edited/dev | 246 | 80 articles / 80 slots | 80 question keys | 80 / 51 / 88 / 0 / 27 |
| hoh-edited/test | 266 | 80 articles / 80 slots | 80 question keys | 80 / 77 / 83 / 0 / 26 |
| handwritten-ceo | 20 | 7 / 7 | 3 slot labels | Mixed hand cases |

Wikidata v1 oversampled changing histories and inserted errors by period. The earlier builder is referenced outside the repository. The [v2 builder](../scripts/build_wikidata_stream.py) uses seed 20261214, a 2000–2025 window, change reports within 30 days, Poisson confirmations at 0.25/year, 0.30 stale injection after changes and 0.05 wrong insertion per true document. It merges same-value periods, imputes missing ends, clips short overlaps and discards ambiguous histories. The supplied reports are templated. Period labels come from the cleaned reference. The snapshot and builder are available for an isolated rebuild.

The [HoH builder](../scripts/build_hoh_stream.py) uses seed 20261220 and monthly Wikipedia versions. The dev split includes 168 original version passages and 78 added copies. Historical test has 163 and 103 respectively. The `origin` field identifies construction role, with no publisher identity. The raw parquet is absent locally. The README attributes HoH-QAs to Apache 2.0 and Wikipedia passages to CC BY-SA 4.0. The edited stream measures version-sensitive QA, with changes and corrections conflated.

The authored stream includes CEO, reverse CEO and birthplace cases, late arrivals and plural claims. Ground truth is partly in the stream and partly hard-coded in [evaluate_handwritten.py](../scripts/evaluate_handwritten.py). The five `edge-cases/` streams A–E contain 3, 3, 2, 2 and 2 rows, all for one fictional CEO slot. They test late reports, unseen values, reversed arrival, missing dates and an ending without a successor. They share the identity and are standalone examples. The stream files have explicit labels and source dates as authored. No independent sourcing or split is available.

### Derived experimental records

| Location under `results/` | Contents | Reuse limit |
|---|---|---|
| `history-dev/` | 92 conflict rows, 432 fixture decisions, 1,196 decisions and 4,121 trace rows | Multiple outputs per case. Generator and feature semantics missing. |
| `baselines/` and `training-free/` | 95 historical test conflicts each. Online tables contain 318 and 1,908 rows. | Prior test exposure. Method rows are dependent. |
| `recorded-splits/` | 4,778 decisions across recorded and accurate-report variants | Includes both historical splits. Transformation code missing. |
| `phase3/` | 645 online aggregates, saved models, 191,108 base and 7,763 Wikidata feature rows | 69,511 and 3,525 unique entity codes. No complete source histories or reliable split mapping. |
| `training-free/base.npz` | 191,124 feature rows and 69,533 entity codes | Difference of 16 rows from Phase 3 base needs explanation. |
| `synthetic-audit/`, `conflict-review/`, `hoh-history/`, `hoh-assessment/` | Examples, decisions, classification and QA artifacts. Examples include 90 simulator audit rows, 361 conflict decisions and 60 HoH history predictions. | Partial records. No complete observation and ground-truth pair. |

The earlier reports verify numerical score reproduction from saved feature matrices. The reachable Python scripts and Git history lack the corresponding synthetic generators, source identities, complete per-event annotations, seed lineage and run manifests. Treat related rows as derived records. The inventory reports unavailable entity, predicate and history counts as unknown where no reliable mapping exists.

## 4. Reproduction of previous dataset statistics

Count each labeled row once. Search strictly later rows in stored order by identical slot and value ID. A later true report uses the later row's `true_at_publication` flag. Earlier text means exact wording.

| v2 development class | Rows | Later same value | Later true same value | Earlier identical text |
|---|---:|---:|---:|---:|
| Genuine | 61 | 36 | 28 | 1 |
| Wrong | 10 | 0 | 0 | 0 |
| Outdated | 21 | 0 | 0 | 21 |

The reported counts reproduce exactly. The historical test has 30/57 genuine, 0/19 wrong and 0/19 stale with later same-value reports. No source fields can establish independent corroboration. In dev 16 slots account for all 61 genuine changes. The timeline contains 55 slots, one unobserved. DEV0107 and DEV0267 fall in reference gaps. Preserve their labels for historical comparison and exclude unknown truth from new current-state denominators.

## 5. Identified weaknesses

- A waiting rule benefits from the generated repetition asymmetry. A novelty rule can exploit the exact-text pattern. DEV0100 is a genuine return that repeats earlier text.
- Every initial v2 report is true by design. Reporting density and conflict frequency provide poor substitutes for observed transition exposure. The stream cannot test recovery from a wrong initial belief.
- The v1 splits share one subject and five values. The v2 splits have disjoint subjects but share three values. Existing test outputs make both historical tests unsuitable for fresh confirmation.
- **New HoH finding.** HD0124 repeats 2005 after an intervening 2001 version. HD0229 repeats San Diego after Omaha. At their publication dates the repeated answers equal the latest recorded versions. The builder chooses a later snapshot for an old passage without checking whether the answer has returned. These two of 27 stale-labeled dev rows need review. The historical test has zero such rows.
- The independent investigation found graph invalidations recorded as new observations in all nine initial acceptances of the original run. An evaluator must distinguish source testimony from internal graph events.

## 6. Reuse and replacement decisions

Use the original authored cases for qualitative checks. Preserve v1 and v2 as historical diagnostics. A non-destructive v2 projection can use subject, relation, value, ID and publication with flagged publication-as-arrival. Retain private labels separately. Keep edited HoH for versioned text and QA diagnostics after reviewing return errors. Reuse the historical relation vocabulary, timestamp conventions, configuration references and source adapters. Defer exploratory feature archive reuse pending provenance recovery.

The existing snapshots contain no independent combination of audited world histories and dated source reports with lineage. A small externally grounded benchmark would require independent evidence for validity and annotation of ambiguous intervals. The project can later use selected primary records with blinded double annotation and a documented source audit. This release uses synthetic evidence throughout.

## 7. Revised dataset methodology

The earlier protocol proposed 432 core and 36 stress histories. The independent investigation revised that to 144 matched worlds, 144 process histories and 36 stress cases per split. This release uses that allocation. The key engineering choice is to store the matched input once per triple and attach three private worlds. This guarantees exact identity of visible bytes, including wording, names and time metadata. Count the triple once for uncertainty.

| Unit | Development | Evaluation | Role |
|---|---:|---:|---|
| A matched worlds / streams | 144 / 48 | 144 / 48 | Information limits |
| B independent process histories | 144 | 144 | Primary controlled experiment |
| C authored stress histories | 36 | 36 | Failure analysis |
| Total histories / distinct slots | 324 / 228 | 324 / 228 | Coverage budget |

Every synthetic slot uses fictional entities and a single-valued predicate. The horizon is 1,460 days from 2000-01-01 UTC. All intervals are half-open. Query the same calendar schedule across methods. The design keeps scenario-level replication small. It cannot establish power for a particular effect size.

## 8. Hand-authored feasibility fixtures

The [fixture definitions](../experiments/phase3/fixtures.py) specify relative-day worlds, reports and descriptions. The generated [histories](../data/phase3/v1/fixtures/private/histories.jsonl) and [observations](../data/phase3/v1/fixtures/visible/observations.jsonl) contain 26 cases, 163 reports and two disclosures. Join by slot and observation ID. Each case includes the diagnostic question and chronology. The fixtures are development material.

| Cases | Property under test |
|---|---|
| change, mistake, stale, historical | Same apparent disagreement across different worlds. A truthful past statement can have a different current value. |
| correction, source_correction, repeat_true, repeat_wrong | Recover a wrong incumbent and distinguish independent corroboration from repeated errors. |
| copies, contradiction, late_copy, scope_update | Count original evidence, handle self-contradiction and apply metadata only after discovery. |
| return, third, tie, reversed | Distinct recurring tenures, competitors and misleading low volatility. |
| delay, boundary, future, cancel, missing | Reference and delivery, exact validity edges, pending and withdrawn announcements, missing dates. |
| expiry, durable, volume, graph, unknown | Silent expiry, long validity, a 100-origin incumbent, graph mutation and unscorable time. |

The graph fixture has two reports and one later invalidation. The invariant is that the old value's last observation remains the first report. A tie, delayed correction or isolated change can yield different policy decisions. Fixtures supply facts and checks on information flow, leaving those actions open.

## 9. Matched diagnostic panel

Six predicates × two gap ranges × four report patterns yield 48 streams. Each has an initial A and a challenge B. The private worlds are genuine A → B, stable A with never-true B, and a prior B tenure followed by A. In the last world the earlier tenure is invisible. One, three or ten initial origins vary by block. Gap ranges are 30–180 and 270–730 days. The challenge has a 1–10 or 30–80 day lag. The lag is assigned by block, so its effects can be confounded with transmission pattern. Do not infer a causal delay effect from these blocks alone.

The challenge appears once, three times from distinct origins, as one original plus two copies, or as three visible origins sharing an unseen cause. Each pattern has 12 triples. The first and final probe checkpoints precede any corrective follow-up. The same exact documents are used under all three outcomes. Under equal binary class weighting, a rule using only this information has expected balanced accuracy of 0.5 for distinguishing genuine from false probes. Timing, copied evidence and support affect the action but cannot identify which matched world generated it.

## 10. Process-based panel

The generator separates world, report scheduling, reporting behavior, delivery and identification randomness. Each process history has a three-value world. At a change the destination is uniformly selected from the other two values. Holding times are one plus the floor of an exponential draw with mean 365 divided by the annual rate, in days. This discretization permits at most one transition per day. It allows returns and unseen successors.

Reporting opportunities start on day zero and have independent interarrival draws at two or six per year. The first report is compulsory and fallible. Subsequent opportunities produce a report with probability 0.8. Four recurring publishers have equal accuracy 0.90 or mixed accuracy 0.95, 0.75, 0.55 and 0.45. Wrong draws select uniformly among the other values. A 0.12 historical probability shifts the reference back by 30–500 days, clipped at day zero. A fresh report can also be stale by arrival.

Publication lag is 0–10 days after the opportunity. Later ingestion lags are 0–45 days. First delivery uses a fixed three-day development or ten-day evaluation lag after publication to distinguish initial schedules. Primary reference metadata is masked with probability 0.15. A primary report arriving beyond the horizon is logged as late. The initial compulsory reporting opportunity and changing lag are explicit design conditions.

The dependent regime adds a second publisher with a shared cause with probability 0.25. Otherwise a copy is attempted with probability 0.30. Its lag is 1–12 days after primary arrival. A shared-cause report inherits the primary assertion but has a distinct origin. The output records a hidden cause. Copies inherit the underlying assertion and reference. Copy linkage is visible with probability 0.70 when the root reference is available. A secondary report after the horizon is omitted. The independent regime generates no such second report. This tests sensitivity to dependence and changes in report volume jointly. Use a paired metadata mask to isolate the effect of attribution.

## 11. Targeted stress panel

Six cases per family provide specific failure probes. The stress histories have separate identities and reporting schedules. The labels and cases are evaluator-only.

| Family | Scenarios |
|---|---|
| Initial error | Early and delayed recovery for immutable and mutable facts, withdrawal and unsupported alternative |
| Volume | 1, 10 and 100 origins, expired versus still applicable at the challenge, including copied follow-up |
| Time | Historical republication, delayed valid report, future start, cancellation, exact boundary, retrospective revision |
| Missingness | Missing reference, undated anonymous report, coarse precision, contradictory dates, expiry and durable coverage |
| Recurrence | Return, third successor, unseen truth, tied challengers, stale former value and a returning value amid competition |
| Dependence | Genuine and wrong repeats, copies, coordinated campaign, false merge and source drift |

The volume cases contain 234 reports in six development streams. They would dominate an unweighted document average. Report their outcomes separately. The adversarial mislink assigns two actual origins one visible grouping token. A scripted drift case changes a publisher from accurate to inaccurate. The stress suite provides narrow demonstrations, with no population prevalence estimate.

## 12. Mutability regimes

The cached annual estimates are P36 0.01, P35 0.12, P169 0.13, P488 0.22, P6 0.25, P286 0.33 and P19 0.01. Use the upper three changing-capable predicates as the high group. P19 is reserved for the immutable stress control. These values are ordinal cues for the experiment. World rates are independently chosen hypothetical scales of 0.18 and 0.90 events per year.

Each predicate has eight process histories in each regime. Aligned assigns the high rate to high-ranked predicates. Reversed inverts it. Neutral gives each predicate four histories per rate. Within each predicate, density, quality and dependence block, one independent history goes to each regime. A fixed neutral index and a swap of P35 and P6 are available as sensitivity inputs. The equal mixture deliberately cancels the ranking association in expectation. Test assignment value separately within each regime, including placebo permutations of the three high and three low windows.

## 13. Temporal representation

The visible schema distinguishes reference, publication, arrival, learning and validity. The private world adds true episode boundaries. A current report learned late may be true at reference and stale at arrival. Unknown bounds stay null. Explicit end dates are exclusive. A malformed interval is rejected. The contradictory-date fixture keeps raw dates and ambiguous scope without inventing a valid interval.

Public scheduling uses daily queries from the common start through the last included day. Process observations at or before a query in learned-time order, with disclosures after same-time reports. For exact durations, the evaluator alone merges recorded answer changes with true boundaries. An unknown truth period is excluded from the denominator. A withheld answer on known truth counts as unresolved time. Report correct, wrong and unresolved fractions separately.

## 14. Source provenance and dependence

The document, publisher, origin, root assertion and shared cause are distinct. A publisher may make several fresh reports. A copied report may have a new document and publisher with the same original assertion. A coordinated error can have separate visible origins and one hidden cause. Unknown origin remains null. Origin IDs are observed evidence about provenance, with one deliberate false merge in the stress suite.

The late-copy fixture lets a copy arrive before the root. Only a later disclosure identifies the original. The resolver must retain the prefix as it was known. The separate `GraphChange` and `Decision` records cannot pass the observation validator. This protects the ingestion boundary from the historical timestamp contamination.

## 15. Observation and ground-truth separation

The public loader constructs strict typed records with explicit fields. It rejects unexpected keys, inconsistent clocks, invalid links and noncanonical text. The private file has episode, transition and report annotations. Orthogonal flags distinguish current errors, historical statements and corrections. A correction can be an opportunity to fix a wrong initial report even if the publisher did not explicitly retract it. A report can be accurate at reference yet outdated at arrival.

Use [the data dictionary](MA-BMF_Phase_3_Dataset_Data_Dictionary.md) for every field, including example records. The independent truth joins use `history_id` for the world and `observation_id` for the report. A join by slot alone would duplicate matched evidence or conflate alternative truths.

## 16. Development and evaluation splits

Development uses seed 3112026 and fixtures use 3112027. The evaluation command draws an independent 256-bit seed using the operating system. The generated evaluation lives outside the repository in `/Users/areen/.local/share/ma-bmf/phase3-v1-evaluation/`. Its directory and private subdirectory have mode 0700. The seed and truth files have mode 0600. The [public commitment](../data/phase3/v1/evaluation-commitment.json) records the manifest SHA-256 and aggregate coverage. Retain the private manifest, seed and files together.

The generator is frozen by module and configuration hashes. The evaluation split is locally sealed before resolver development. The same account can access both splits, so custody remains a procedural safeguard. A custodian should take control of the evaluation directory, record access and verify the commitment. Freeze resolver revision, settings, comparison families, metrics, safety limits and stopping criteria before evaluation. Give the runner only authorized visible prefixes. Join truth after storing decision logs. If the team cannot ensure access separation, generate a fresh private split with `seal` after freezing the entire analysis and record the new commitment.

The shared predicate vocabulary and broad scenario classes are intentional. Separate identities, lineage, random streams and concrete schedules distinguish the splits. The study tests new histories within the same vocabulary. The stress suite reuses behavior specifications and is descriptive.

## 17. Leakage safeguards

The visible projection takes observation and disclosure objects only. A mutation test clears truth timelines and annotations and changes hidden outcomes. The serialized visible records and benchmark calls remain identical. Prefix testing changes later sequence keys and removes later disclosures. Earlier events remain identical. Matched worlds use the same physical documents. A single argument of type `GraphChange` or `Decision` fails validation.

Fingerprinting normalizes identifiers by first occurrence, removes absolute calendar offsets, preserves relative time, recurrence, provenance links, missingness and scope. There were zero cross-split identity or fingerprint intersections. Development contains 224 distinct fingerprints among 228 slots, evaluation 226. The fixture corpus has 20 distinct fingerprints among 26 authored slots. These within-split coincidences include deliberately equivalent cases. Exact fingerprints leave approximate similarity and semantic template overlap possible.

The development metadata diagnostic predicts whether a current report is false using nearest centroids with one whole slot held out. Inputs include ID prefix, name initials, text length, missing reference, absolute day and month, report position and later-report count. The final feature is an audit-only leakage probe. The confusion counts were 797 correct and 803 false alarms among 1,600 true reports, and 260 detected and 242 missed among 502 false reports. Balanced accuracy was 50.8%. This simple diagnostic found little separation. It cannot establish independence of every metadata combination. The fixed text template depends on reported scope, never the hidden class. The count of future reports is unavailable at inference.

## 18. Graphiti and Mem0 compatibility

The [Graphiti runner](../scripts/run_graphiti.py) sends episode name, text, source description and publication time to `add_episode`. The [Mem0 runner](../scripts/run_mem0.py) prepends a publication date and calls `Memory.add` with a user message and episode metadata. Both call the [historical loader](../src/mabmf/common.py), which requires case and truth fields. Their snapshots also log labels. The new [adapters](../experiments/phase3/adapters.py) expose call arguments without importing those labels.

The shared document includes publication, reference when present, source, origin, known copy link, arrival and availability. Graphiti receives the corresponding publication clock as a UTC datetime. Mem0 receives the same body in a user message. The benchmark has only process records with known publication and immediate learning on arrival. The two bodies match byte-for-byte. For a fair text comparison, supply the proposed method the same body and use a documented extraction path. Compare structured-input alternatives in the separate control study.

The historical [Wikidata evaluator](../scripts/evaluate_wikidata.py) reads graph edges or accepted-store snapshots, using normalized name matching and stored timeline dates. The redesigned branch also restores Mem0 relations on re-addition. The [HoH evaluator](../scripts/evaluate_hoh.py) uses retrieval, answer generation and judgment. The handwritten evaluator uses hard-coded aliases. For this benchmark, preserve full graph deltas and use a common slot and candidate readout at identical checkpoints. Resolve names using only prefix-visible entities. Count missing and multiple answers as failures of a single answer. Freeze how to handle relation direction and invalidation before scoring.

**Static validation only.** The interface was checked against both runner implementations and every exported argument pair. Python 3.11 lacked `graphiti_core`, `mem0` and `neo4j`. The Claude and Neo4j executables were absent from PATH. The graph baseline uses Mem0 1.0.11 in its own environment. The main project pins Graphiti 0.32.1 and Mem0 2.2.1. The latter differs from the graph configuration. A live smoke test needs the separate graph environment, authenticated Claude CLI, local embedding model, Neo4j settings and isolated storage. The minimum live test should verify extraction, time interpretation, persistence and retrieval on identical short prefixes.

## 19. Dataset generation implementation

The Python 3.11 standard library suffices. The [configuration](../experiments/phase3/config.json) records design assumptions. [Generator](../experiments/phase3/generator.py) derives deterministic random streams from SHA-256 of the split seed and stable keys. [Fixtures](../experiments/phase3/fixtures.py) define authored worlds and stress scripts. [Schemas](../experiments/phase3/schemas.py), [validation](../experiments/phase3/validation.py), [audit](../experiments/phase3/audit.py) and [adapters](../experiments/phase3/adapters.py) provide the interface. The [command module](../experiments/phase3/__main__.py) writes fresh directories, checks the round trip and records file hashes. The historical audit is read-only.

The generator uses fixed-width names and opaque tokens. Within a split, arrival sorting preserves source order on ties and uses seeded group order across streams. Each visible document has one assertion. An internal label stores the actual origin and original assertion independently of the visible metadata. The process simulator does not use a resolver or its decisions. The generated dataset is original synthetic material. No real-world source license is needed for these fictional documents.

## 20. Generated dataset statistics

The [development audit](../data/phase3/v1/development/private/audit.json) contains detailed grouped counts, delay summaries, skill levels and repeat diagnostics. The [fixture audit](../data/phase3/v1/fixtures/private/audit.json) covers all authored cases. Evaluation reporting here is limited to aggregate coverage. The detailed audit stays with private truth.

| Panel | Histories | Distinct streams | Development documents | Evaluation documents |
|---|---:|---:|---:|---:|
| A matched | 144 | 48 | 344 | 344 |
| B process | 144 | 144 | 2,389 | 2,416 |
| C stress | 36 | 36 | 318 | 318 |
| Total | 324 | 228 | 3,051 | 3,078 |

Panel A has 1,032 labeled report instances across its three worlds per input. The 48 designated probes in each outcome class have 36 later same-value sequences and 12 with independent corroboration, by construction. The audit also counts the earlier hidden transition in the outdated worlds. Use the designated probe for the matched contrast.

| Development measure | A, world-weighted | B | C |
|---|---:|---:|---:|
| Known transitions | 96 | 313 | 17 |
| Silent transitions | 0 | 77 | 1 |
| Transitions without a current true report | 0 | 124 | 4 |
| Returning tenures | 0 | 151 | 2 |
| Wrong initial report histories | 0 | 29 | 8 |
| Incorrect / outdated reports | 120 / 120 | 292 / 210 | 39 / 1 |
| Historical / correction opportunities | 0 / 0 | 287 / 175 | 3 / 5 |
| Distinct origins / original assertions | 960 / 960 | 533 / 2,161 | 307 / 314 |
| Copies / visibly linked copies | 72 / 72 | 228 / 133 | 4 / 4 |
| Hidden shared-cause reports | 108 | 462 | 5 |
| Missing origin / reference | 0 / 0 | 95 / 290 | 6 / 2 |
| At least three reported candidates | 0 | 97 | 4 |

In B, 2,443 opportunities produced 483 silent and 30 late primary opportunities. The other 1,930 delivered primary reports, with 459 additional dependent reports. Of the 210 outdated claims, 71 were true at reference. The median publication-to-arrival lag was 15 days, with range 0–45. The median gap between arrivals was 41 days, with range 0–946. Median reference-to-publication time was seven days, with range 0–530. Initial origin volume ranged from 1 to 4 in B and reached 100 in C.

| Development process stratum | Histories | Reports | Transitions | Incorrect | Outdated |
|---|---:|---:|---:|---:|---:|
| Low rate 0.18 | 72 | 1,142 | 57 | 167 | 33 |
| High rate 0.90 | 72 | 1,247 | 256 | 125 | 177 |
| Sparse opportunities | 72 | 623 | 169 | 73 | 45 |
| Frequent opportunities | 72 | 1,766 | 144 | 219 | 165 |
| Uniform skill | 72 | 1,211 | 161 | 88 | 68 |
| Mixed skill | 72 | 1,178 | 152 | 204 | 142 |
| Independent | 72 | 960 | 151 | 142 | 64 |
| Dependent | 72 | 1,429 | 162 | 150 | 146 |

Rows within each factor partition the same 144 histories. Higher turnover generates more stale opportunities. Lower skill generates additional errors. Report counts also change with dependence. Compare within strata before attributing differences to the resolver.

| Regime | Histories per split | Dev reports | Dev transitions | Dev silent transitions |
|---|---:|---:|---:|---:|
| Aligned | 48 | 808 | 122 | 33 |
| Neutral | 48 | 725 | 94 | 21 |
| Reversed | 48 | 856 | 97 | 23 |

The realized transition counts fluctuate across independently generated worlds. The regime assignment controls the generating rate. Each of the six changing-capable predicates has 24 process histories. The combined development audit includes 82 P169 histories, two P19 and 48 each for P36, P35, P488, P6 and P286.

### Corroboration audit

Use the first current report per arrival episode and candidate for each category. Genuine means the report supports the new true value in a transition episode. Count any later same value, then restrict to current reports in the same tenure, then require a distinct publisher and origin with no common hidden cause.

| Process category | Probes | Any later same value | Same episode | Independent repeat |
|---|---:|---:|---:|---:|
| Genuine | 189 | 160 | 137 | 113 |
| Incorrect | 155 | 117 | 77 | 45 |
| Outdated | 117 | 88 | 51 | 31 |

This differs from v2's single labeled change document per event. The process design still makes true corroboration more common, because independently sampled publishers tend to be accurate. False corroboration is now possible and observed. The matched panel removes that association for an explicit negative control.

## 21. Validation and automated test results

The [test suite](../experiments/phase3/test_data.py) ran 20 tests with 20 passes, zero failures and zero skips under Python 3.11.9. [Development validation](../data/phase3/v1/development/private/validation.json), [fixture validation](../data/phase3/v1/fixtures/private/validation.json) and the sealed evaluation validation record cover the actual files. Each generation round-tripped the serialized inputs, verified schema and truth joins, checked factor coverage and validated text parity. The `check` command rehashed files, rebuilt the logical data from the seed, recomputed audits and compared the original records.

Early dry runs exposed an inconsistent order for tied reports, a mistaken assumption that reporting opportunities and deliveries have the same order, and repeated normalized histories across splits. The final generator preserves within-history tie order, checks delivered report membership independently of opportunity order, and varies initial reporting delays and stress schedules. All final checks passed. Tests cover corruption of truth, overlaps, transition IDs, unknown periods, late provenance, graph mutation, future prefix isolation and duration arithmetic. This is dataset validation. Extraction quality and decision performance still require experiments.

## 22. Computational feasibility

The full structured study includes 3,051 development and 3,078 evaluation ingestions per method. There are 332,880 daily slot reads per split for 228 visible streams. A matched triple requires one replay and three truth joins. The proposed end-to-end subset uses 18 process histories per split, sampled by frozen seed 972, one per predicate and regime. Selection is independent of outcomes and resolver scores. Each method gets the same selected documents.

| Workload | Development | Evaluation |
|---|---:|---:|
| Documents per method | 352 | 294 |
| Three methods, total ingestions | 1,056 | 882 |
| Post-arrival plus final reads per method | 370 | 312 |
| Daily slot reads per method if using the common calendar | 26,280 | 26,280 |

The daily reads can use recorded state changes and a local readout. A QA call per query would be a substantially larger experiment. The repository README estimates about 17 Claude calls for a three-document Graphiti example. A linear illustration gives about 1,995 and 1,666 calls per Graphiti run on the two subsets. Actual counts depend on extraction, deduplication, retries and cache hits. Mem0 costs are unmeasured. Record provider calls, tokens and wall time on a small pilot before budgeting the full experiment.

## 23. Research decision history

| Earlier assumption and evidence | Alternatives and decision | Validation and remaining limitation |
|---|---|---|
| v2 repeats favored genuine claims 36/61 versus 0/31. | Replace outcome-conditioned generation with a fallible process. Keep deterministic matched worlds as a control. | Both false classes repeat independently. Rates remain hypothetical. |
| A single timestamp served as the document clock. | Use separate reference, publication, arrival, learning and intervals. | Boundary and delayed-report checks passed. Natural-language extraction is untested. |
| The original accepted-store history counted graph maintenance. | Restrict the external ledger to source records. Keep decisions and graph deltas separate. | Graph fixture rejects contamination. Integration must preserve this invariant. |
| The earlier protocol assigned 432 histories around a designed correlation. | Adopt the independent investigation's 324 histories. Share each matched input across three worlds. | Exact input equality and balanced regimes verified. Effective replication is lower than the world count. |
| Publisher identity was unavailable. | Simulate recurring sources, known copies, hidden causes and deliberate false linkage. | 95 process reports lack visible origins. Shared mechanisms are simplified. |
| Historical test files have scores. | Seal a fresh evaluation outside the repository and retain a hash commitment. | Zero cross-split ID and fingerprint overlap. Independent custody remains open. |
| Full framework runs are costly. | Use an outcome-blind 18-history text benchmark alongside the full structured panel. | Byte parity verified. Small text samples support descriptive conclusions. |

## 24. Threats to validity and limitations

Observations are synthetic, single-valued and written in a controlled vocabulary. The world process uses memoryless waiting times and three candidate values. Reporting is largely independent of transition timing. The first report is compulsory. Copies and shared causes come in small bursts. Repeated publisher behavior and misinformation campaigns in real systems may differ markedly. A change-triggered reporting variant, broader source quality, real source audits and new predicates would test transfer.

The stress suite deliberately reuses hand-authored behavior families. Exact fingerprints cannot exclude near-duplicates. The held-out first-delivery lag differs by design. A method exploiting this difference could generalize poorly. The metadata diagnostic is a single descriptive check. The equal mixture of mutability regimes measures robustness, with assignment value requiring separate contrasts. The small process cells and the 18-history benchmark limit statistical precision.

## 25. Reproduction instructions

Run from the repository root using Python 3.11. The generated development and fixture files are already present. Check those directly. For a fresh rebuild use unused directories. Keep evaluation verification in the custodian environment.

```bash
python3.11 -m experiments.phase3.historical
python3.11 -m experiments.phase3 check
python3.11 -m unittest -v experiments.phase3.test_data
python3.11 -m experiments.phase3 audit
python3.11 -m experiments.phase3 export
python3.11 -m experiments.phase3 fixtures --output /tmp/mabmf-fixtures-rebuild
python3.11 -m experiments.phase3 development --output /tmp/mabmf-development-rebuild
python3.11 -m experiments.phase3 check --output /tmp/mabmf-development-rebuild
```

For a fresh protected evaluation, use a new external directory after freezing the analysis. The second command checks the existing sealed release. The seed stays inside `private/seed.json`. A fresh seal draws a different seed and creates a new commitment.

```bash
python3.11 -m experiments.phase3 seal --output /absolute/path/outside/repository/new-evaluation
python3.11 -m experiments.phase3 check --output /Users/areen/.local/share/ma-bmf/phase3-v1-evaluation
```

The [fixture manifest](../data/phase3/v1/fixtures/manifest.json) and [development manifest](../data/phase3/v1/development/manifest.json) include configuration, generation date, module and file hashes, counts and validation status. Regenerated data files are deterministic under the pinned interpreter. The manifest creation timestamp changes on a fresh run. `check` verifies exact saved file hashes and compares regenerated records and audit values.

## 26. Readiness for resolver implementation

Start with `experiments.phase3.schemas.load_observations`, `load_disclosures`, `events` and `queries`. Consume `visible/observations.jsonl`, `visible/disclosures.jsonl`, `visible/schedule.json` and `visible/mutability.json`. Use the fixture corpus first. Record decisions with slot, time, value or abstention, trigger, prior state, evidence IDs, configuration and processing cost. Keep the evaluator join outside the resolver. Use `adapters.duration_check` as a sanity check for piecewise-constant service, including unknown intervals.

Implement the fixed-window reference and factorial arms on the same input. The independent investigation proposes a 365-day control, 182.5/730-day adaptive windows and integer leads centered at two. Test fixed, window-only, threshold-only and combined variants, along with the one-vote reference. Record how many actions actually differ. Decide how to handle unsupported initialization, contested incumbents, missing provenance and boundary activation before locking the experiment.

Use `private/histories.jsonl` for event recall, first-report recall, false adoption, final state and recovery deadlines. Score each process history independently and retain all regimes for paired comparisons. Keep each matched triple together during resampling. Report the share of covered time correct, wrong and unresolved. For the text experiment use the benchmark slot list and paired payloads with identical document bodies. No dataset blocker remains for structured resolver development. Live baseline integration, team-approved costs and a final evaluation freeze remain outstanding.
