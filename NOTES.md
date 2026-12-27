# MA-BMF project notes

This file is the place to look up what each dataset, method and result is, and why each decision was made. When something changes:
1. Add a dated entry at the top of the **Experiment log** or the **Decision log**.
2. Update the **Datasets** or **Methods** section if it changed.
3. For a method's exact settings, see `src/mabmf/methods.py`. For results in detail, see `reports/`.

The guiding document is `docs/Phase_2_Solution_Design_and_Methodology_v6.docx` (v6). Its main idea and initial steps are fixed; details may change, and each change is recorded here.

---

## 1. Layout

```
NOTES.md            this file: datasets, methods, experiment log, decision log
README.md           short entry point
src/mabmf/          the Python package
  belief.py           OUR METHOD: the chance that a fact has changed by now, plain Python
  approach.py         OUR METHOD as one block: what it knows about a fact, and its decision on a new value
  graphiti_policy.py  connects approach.py to Graphiti
  fact_types.py       the declared relation types (used by MA-BMF and by one Graphiti baseline)
  methods.py          every dataset and method (baselines and MA-BMF) with its settings
  common.py           small helpers for the scripts
  frameworks/         plumbing: run Graphiti / Mem0 on the Claude CLI and a local embedder
    llm.py, graphiti.py, mem0.py
scripts/            command-line steps (fetch data, build streams, run, evaluate)
tests/              checks of our method, without Neo4j or Claude
simulator/          a page to try MA-BMF on one made-up fact: points (time, correct or false) and settings in,
                    decisions and the belief line out; runs the real code (approach.py); no dataset
data/raw/           downloads exactly as fetched, one folder per source and fetch date
data/processed/     streams the experiments read, one folder per dataset (and dev/test split)
results/<dataset>/<method>/   one folder per run (trace, final graph, LLM cache, run_info.json)
results/<dataset>/metrics.md  generated metrics for all methods on that dataset
reports/            written findings per step and dataset
edge-cases/         side investigation, kept apart from the main work: small invented
                    streams that probe one pitfall each; findings in edge-cases/FINDINGS.md
docs/               proposal (latest version), figures; docs/older/ has earlier versions
```

Rule kept in the code: `belief.py` never imports a framework, so the calculation can be checked by hand.

## 2. How to run

Setup:
- Main environment: `.venv` (uv, `pyproject.toml`), with Graphiti 0.32.1 and Mem0 2.2.1.
- First-time setup on a new computer: see README.md.
- Second environment for Mem0 1.0.11: `.venvs/mem0-1.0.11` (packages in `requirements-mem0-1.0.11.txt`).
- Neo4j Community 2026.11.0 and Java 21 are unpacked in `.tools/` (git-ignored) on Mohammad's computer. Start Neo4j with (adjust the paths to yours):
  ```bat
  set JAVA_HOME=E:\MA-BMF\.tools\jdk-21.0.13.1+2
  E:\MA-BMF\.tools\neo4j-community-2026.11.0\bin\neo4j.bat console
  ```
- `.env` (git-ignored, never commit) holds `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `MABMF_LLM` (`claude-cli` or `replay`), `MABMF_CLAUDE_MODEL`, `MABMF_CLAUDE_EFFORT`, `MABMF_EMBED_MODEL`, and the two telemetry switches.

Commands, from the repository root:

```bash
# data
.venv/Scripts/python scripts/fetch_wikidata.py                 # missing files of the current snapshot
.venv/Scripts/python scripts/fetch_wikidata.py --snapshot 2027-01-10 P169   # a new snapshot
.venv/Scripts/python scripts/build_wikidata_stream.py          # -> data/processed/wikidata-synthetic-v2/
.venv/Scripts/python scripts/build_hoh_stream.py               # -> data/processed/hoh-edited/

# runs: one method on one dataset -> results/<dataset>/<method>/
.venv/Scripts/python scripts/run_graphiti.py --dataset wikidata-synthetic-v2/dev --method graphiti-0.32.1-edgetypes
.venv/Scripts/python scripts/run_graphiti.py --dataset wikidata-synthetic-v2/dev --method mabmf-graphiti-t0.25
.venv/Scripts/python scripts/run_mem0.py --dataset handwritten-ceo --method mem0-2.2.1-default
.venvs/mem0-1.0.11/Scripts/python scripts/run_mem0.py --dataset handwritten-ceo --method mem0-1.0.11-graph

# checks of our method (seconds, no Neo4j or Claude)
.venv/Scripts/python tests/test_mabmf.py
.venv/Scripts/python tests/test_simulator.py   # the simulator gives the real run's decisions

# simulator: starts a page on this computer (http://127.0.0.1:8765) and opens it; Ctrl+C to stop
.venv/Scripts/python simulator/serve.py

# evaluation
.venv/Scripts/python scripts/evaluate_wikidata.py wikidata-synthetic-v2/dev
.venv/Scripts/python scripts/evaluate_hoh.py hoh-edited/dev    # asks Claude for answers and verdicts (cached)
.venv/Scripts/python scripts/evaluate_handwritten.py
.venv/Scripts/python scripts/summarize_handwritten.py          # per-document record for step 1
```

Running notes:
- **Order of MA-BMF runs.** An MA-BMF run reuses the LLM replies recorded by the methods listed in its `reuse_llm_cache_from`. Run `graphiti-0.32.1-edgetypes` first.
- **Running out of Claude usage or sign-in.** A run that stops for this reason can simply be started again: its own recorded replies are reused.

### Known limits when re-running from recorded replies (`MABMF_LLM=replay`)

- **Graphiti.** When search scores tie, Neo4j can return candidate facts in a different order. Graphiti's prompts then differ from the recorded ones and replay stops at the first new prompt. Found 2026-12-19; the code from before the restructure behaves the same way. Recorded results are unaffected, but re-running a Graphiti method may need some live calls.
- **Mem0.** Mem0 writes today's date into its own prompt, so recorded Mem0 replies only replay on the day they were recorded.

---

## 3. Datasets

| Dataset | What it is | Built by | Size | Status |
|---|---|---|---|---|
| `handwritten-ceo` | 20 hand-written dated sentences about 7 real facts (CEOs of Microsoft, Google, OpenAI, Apple, Tesla, SpaceX; Nadella's birthplace), checked in Wikidata on 2026-12-13. Each document is labelled with its case (first value, genuine change, confirmation, outdated restatement, wrong value, out-of-order past period, rapid changes, change back, change after the LLM's training data, two values at once, never-changing fact, no date in text). | by hand (step 1) | 20 documents | used in step 1 |
| raw `wikidata/2026-12-14` | Wikidata statements with start/end dates for P169 CEO (7388), P6 head of government (1243), P35 head of state (957), P488 chairperson (36052), P286 head coach (15186), P36 capital (95); birthplaces P19 of people in the streams; English labels. P488 and P286 are labelled only for a seeded sample of 1,500 subjects. | `scripts/fetch_wikidata.py` | 12 MB | source of both Wikidata streams |
| `wikidata-v1` | Template sentences ("X is the head of state of Y.") from the raw snapshot. Half of each relation's facts have a change (oversampled). Wrong value in about 10% of value periods; outdated restatement after about 30% of changes. Dev: 308 documents, 68 facts, 25 that change (68 changes, 16 outdated, 12 wrong). Test: 302 documents, 75 facts. | earlier version of `build_wikidata_stream.py` | dev and test | **superseded**: by construction, mutability could not help (see decision 2026-12-14 "stream v2") |
| `wikidata-synthetic-v2` | **Real facts and dates, synthetic documents** (see "What is real and what we added" below). Same templates and raw data. Facts at their natural change rate. Wrong value with probability 0.05 per true document; outdated restatement after about 30% of changes; confirmations Poisson(0.25 per year), not capped. Dev: 317 documents, 55 facts, 17 that change (61 changes, 21 outdated, 10 wrong). Test: 318 documents, 63 facts, 18 that change (57, 19, 19). Labels checked against the timelines: 0 mismatches. | `scripts/build_wikidata_stream.py` | dev and test | **current**; test not run yet |
| raw `hoh/2026-12-20` | HoH-QAs release from Hugging Face (`russwest404/HoH-QAs`, commit 8f12fd3): 111,972 questions from monthly English-Wikipedia snapshots 2024-06-01 to 2024-12-01, each with its current answer and evidence passage and the earlier answers and passages, with snapshot dates. | downloaded (`pyarrow` added to read it) | 29 MB | source of the HoH streams |
| `hoh-edited` | **HoH edited by us, not the original benchmark** (see "What is real and what we added" below). Real Wikipedia passages. One question = one fact; its versions (earlier answers, then the current one) become first value and genuine changes at their snapshot dates. Added by us, at the wikidata-synthetic-v2 rates: confirmation (the newest passage again at a later snapshot, 0.3 per snapshot) and outdated restatement (the previous passage again at a later snapshot, after 0.3 of changes). No wrong values (HoH has none). Text: `From the Wikipedia article "<title>": <passage>`; each document carries its question (with the same title prefix), asked after it. 80 questions per split, split by page-id parity. Dev: 246 documents (80 first values, 88 changes, 51 confirmations, 27 outdated). Test: 266. | `scripts/build_hoh_stream.py` | dev and test | dev run 2026-12-20; test not run |
| ECT-QA | Real documents and questions for steps 4-5 (v6 §5.2). | not yet | | planned |

### What is real and what we added

No dataset here is a natural stream of documents labelled right or wrong. Any report must say which part is real:

| | `wikidata-synthetic-v2` | `hoh-edited` |
|---|---|---|
| Real, from the source | the facts, their values, their start and end dates | the passages, questions, answers and snapshot dates |
| Text of the documents | written by us from templates | real Wikipedia sentences, with the article title put in front by us (also in the questions) |
| Real changes (dev) | 61, real changes at real dates | 88, HoH's own; some are corrected errors rather than changes in the world |
| Confirmations (dev) | added by us | 51 added by us: copies of the newest passage at later snapshot dates, assuming it was still true (Wikipedia not checked) |
| Outdated restatements (dev) | 21 added by us | 27 added by us: copies of the previous passage after the change |
| Wrong values (dev) | 10 added by us | none |
| Documents from the source itself (dev) | none (all text is ours) | 168 of 246; the other 78 are added |

In hoh-edited every document carries this as `origin`: "HoH" or "added by us".

Split rule (v6 §5.3): facts are assigned to dev or test per relation, alternating within facts with and without a change. Settings are chosen on dev only; test is run once at the end.

---

## 4. Methods

Exact settings: `src/mabmf/methods.py`. Every method uses Claude (`claude -p`, model `claude-opus-5-5`, effort low) as its LLM and the local `all-MiniLM-L6-v2` embedder, because neither framework can use a Claude subscription directly.

### Baselines

| Method | Kind | What it is | Run on |
|---|---|---|---|
| `graphiti-0.32.1-default` | baseline | Graphiti as shipped. A conflict its LLM flags is settled by its fixed rule: the later valid date wins; the old fact is ended, not deleted. | all |
| `graphiti-0.32.1-edgetypes` | edited | Plus the dataset's relation types declared with Graphiti's own `edge_types` option (not strict), so a fact's history is not split across names like IS_CEO_OF / LEADS. The base for MA-BMF. | all except hoh-edited (no relation types) |
| `mem0-2.2.1-default` | baseline | Current Mem0: only adds memories, never settles a conflict; no graph. Not in the main comparison. | handwritten-ceo; one run on wikidata-synthetic-v2/dev kept as the record |
| `mem0-1.0.11-vector` | baseline | Mem0 as in its paper: the LLM decides ADD / UPDATE / DELETE. | handwritten-ceo |
| `mem0-1.0.11-vector-factprompt` | edited | Plus a neutral fact-extraction prompt (the default keeps only personal facts about the user). | handwritten-ceo |
| `mem0-1.0.11-graph` | baseline | Plus Mem0's graph memory on Neo4j (marks conflicting relations invalid). | handwritten-ceo, wikidata-synthetic-v2/dev, hoh-edited/dev |
| `mem0-1.0.11-graph-factprompt` | edited | Graph memory plus the neutral fact prompt. | handwritten-ceo |

Mem0 has no date argument, so the document date is written into the text ("Published on YYYY-MM-DD.").

**Baselines for the main comparison** (decided 2026-12-19): `graphiti-0.32.1-default` and `mem0-1.0.11-graph`, both unchanged. `mem0-2.2.1-default` was dropped the same day (see Decision log). `graphiti-0.32.1-edgetypes` is reported next to them because MA-BMF builds on it. The other Mem0 methods are step-1 side notes. Both Mem0 baselines were run on wikidata-synthetic-v2/dev on 2026-12-19.

What we run differently from each framework's defaults (nothing in their code is changed):
1. **LLM.** Claude (`claude-opus-5-5`, effort low) through the `claude -p` command-line tool and our adapter in `src/mabmf/frameworks/llm.py`, for every system. Defaults are OpenAI models (Mem0 1.0.11: `gpt-4.1-nano-2025-04-14`). Kept until the team has an OpenAI project.
2. **Embedder.** Local `all-MiniLM-L6-v2` for every system. Both frameworks default to OpenAI `text-embedding-3-small`.
3. **Mem0 document date.** Written into the text, as above, because Mem0 2.2.1 refuses a date argument.
4. **Mem0 graph memory.** Installed Mem0 2.2.1 has no graph module (1.0.11 has `mem0/graphs`), so that version is used for it, on the same local Neo4j.
5. **Mem0 prompt.** The default fact-extraction prompt (personal facts about the user) is kept for the baselines, although it extracts little from news-style text.

### Evaluation metrics (proposed 2026-12-19, conflict-focused)

Each document is one case. A document is a **clash** when it is labelled genuine change, wrong value or outdated restatement in the stream: its value differs from the fact's true value as last established. This is fixed by the stream, so it is the same for every system. Computed by `conflict_metrics` in `scripts/evaluate_wikidata.py` (section "Conflict metrics" of each `metrics.md`).

| Metric | Unit and positive class | Source for the metric |
|---|---|---|
| **Conflict detection**: precision, recall, F1 | Clash documents are positive. "Detected" means the system flagged the document as conflicting with an existing fact of the same fact. Graphiti: in Claude's recorded reply for a fact the document created, a fact naming the subject or a value is marked contradicted (a document attached to an existing fact, e.g. by the exact-sentence shortcut, has no reply and is not detected). MA-BMF: the document raised a conflict about its value. Mem0: a graph relation of this kind of fact about the subject invalidated or removed, a memory naming the subject deleted, or a memory updated so that a value named before is gone (an update that only adds a date does not count). | Wang et al. 2023, *Resolving Knowledge Conflicts in LLMs* (arXiv 2310.00935), Task 1: "We use Precision, Recall, and F1" |
| **Change acceptance**: precision, recall, F1 | Clash documents only. Genuine changes are positive. "Accepted" means that right after the document the system's current value is exactly the new value, and was not just before. Also reported: share of wrong values accepted, share of outdated restatements accepted. | standard binary classification measures, as above |
| **Current-value accuracy** | One question per fact, "what is the value now?", at the end of the stream (54 facts on wikidata-synthetic-v2/dev; the 55th has no document). | accuracy, as for the knowledge-update questions of LongMemEval reported in the Zep paper (arXiv 2501.13956, Table 3) |

**On hoh-edited** (proposed 2026-12-20, `scripts/evaluate_hoh.py`). Values are free text, so a system's current value is read by asking the question, as the HoH paper does (generative question answering, current date and document dates given):
1. After every document the runner searches the system's memory with that document's question (the system's own search, default settings; nothing is written). Every question is asked once more at the end.
2. Claude answers from the retrieved memory only. Claude then acts as judge and maps the answer to one of the question's versions, or "several", "none" or "other".
3. Detection uses where a fact came from: the document made the system end or remove a fact that an earlier document of the *same question* created (Graphiti: Claude's recorded reply marks it contradicted; Mem0: a relation invalidated or removed, a memory updated or deleted). Contradictions against another question's facts are counted separately (false clashes).
4. Acceptance and current-value accuracy as above, read from the answers. Also HoH's own score: perfect (current version), missing (no answer), harmful (anything else); score = perfect% − harmful% (HoH paper §4.4, judge following CRAG).

Not used: token-overlap F1 and BLEU-1 (Mem0 paper, LOCOMO), because our answers are names, so exact match is enough; LLM-as-judge for the same reason. Calibration measures (Brier, ECE) apply only to methods that output a belief.

### Ours: MA-BMF on Graphiti (`mabmf-graphiti-t0.25`, first version agreed 2026-12-21)

The design, with examples, is in `reports/ma-bmf-first-version.md`. In the code:

1. Graphiti extracts facts, detects conflicts and applies its own rule, all unchanged. `MabmfPolicy.hook` wraps that rule (`edge_operations._apply_temporal_invalidation`).
2. When a new value replaced the stored value of a declared fact, `chance_of_change` in `belief.py` gives the chance that the fact has changed by now.
3. At or above the threshold (0.25) Graphiti's result stays. Below it the stored value is put back and the new one is deleted from the graph.

- **Why a refused value is deleted.** Graphiti attaches a repeated sentence to the edge it already has, without looking for a conflict. A refused value left in the graph would never be judged again.
- **Scoring.** MA-BMF's answer is read from the graph, exactly as for Graphiti.
- **It can only refuse.** It never accepts a change that Graphiti did not make, so it cannot accept more real changes than Graphiti's detection allows.
- **Not judged:** relation types that are not declared, and a conflict Graphiti does not detect (both values then stay, as in Graphiti). A declared fact ended by a relation with another name would also not be judged; this did not happen in the recorded `graphiti-0.32.1-edgetypes` run, where all 56 replacements were a new value of a declared fact.
- **Left in Graphiti after a refusal:** the document itself and the entity (e.g. "Kolonia"). Whether entity summaries mention the refused value was not checked.
- **Upload time as the date** when a document has none is agreed but not coded, because every document in our dataset has a date.

The earlier version (weighted belief, configurations E1-E6b, SQLite store) is in git at `1c57bf1`; its runs are in `results/` and its scores in `reports/step2-wikidata-synthetic-v2-dev.md`. The current scripts do not read those runs.

E3 (LLM judge baseline) is not implemented yet.

---

## 5. Experiment log (newest first)

**2026-12-27 — [Historical observations pilot](reports/hoh-history.md).** Dated pairs and longer original HoH histories each scored 7/10 by majority across three orders. History helped one correction and hurt one incoming error. Archived predictions support offline replay.

**2026-12-27 — [Blinded HoH assessment pilot](reports/hoh-assessment.md).** On seven selected original revision pairs, plain, dated and dated plus explicit mutability each matched five retrospective labels. Dates changed two predictions, explicit mutability changed none. One batch per condition.

**2026-12-27 — Conflict assessment and resolution feasibility.** [Research decision and protocol](reports/conflict-research.md) and [literature, released data and failure analysis](reports/conflict-evidence.md). Five selected original HoH revisions illustrate why an updated answer can require different treatment of prior history. A matched subset of 53 synthetic v2 dev cases compares adoption across four saved runs. These are exploratory diagnostics. No new framework run or threshold changes.

**2026-12-23 · wikidata-synthetic-v2/dev · first full MA-BMF run (`mabmf-graphiti-t0.25`)** → `results/wikidata-synthetic-v2/dev/metrics.md`
- 317 documents, 190 live Claude calls, 724 recorded replies reused, no errors. Code at `2540dc6`.

| | Stock Graphiti | Graphiti, edge types (MA-BMF's base) | MA-BMF |
|---|---|---|---|
| Real changes accepted, of 61 | 43 | 41 | 37 |
| False claims accepted, of 10 | 7 | 5 | 3 |
| Outdated repeats accepted, of 21 | 0 | 0 | 0 |
| Final value correct, of 54 facts | 46 | 46 | 47 |

- **Goal not met:** fewer false claims than Graphiti (3 vs 7), but 6 fewer real changes (37 vs 43).
- MA-BMF judged 64 replacements: 47 real changes (37 accepted, 10 refused), 7 false claims (3 accepted, 4 refused) and 10 repeats of a real change it had refused earlier (4 accepted, 6 refused). Graphiti noticed 47 real changes here instead of 44, because the graph it compares against differs after refusals.
- **The 10 refused real changes:** 8 came less than a year after the last accepted value (two of them after an accepted false claim: Ismail Ould Bedde after Gorbach, Paunović after Cocca). The other 2 are slow kinds of fact: Naypyidaw (capital, 0.05) and Izosimov (CEO, 0.22).
- **Refusals that were later put right** by a repeat of the new value: Voronin (refused 2001, accepted 2008), Izosimov (2003, 2005), Moulaye Ould Mohamed Laghdaf (2008, 2009), Óscar García Junyent (2024, 2025). Naypyidaw was refused 5 times (2005 to 2024) and is never accepted.
- **The 3 accepted false claims** arrived at a normal time for facts that change often: Hannibal Sehested and Alfons Gorbach for Mauritania's head of government (after 5 and 6 accepted changes), Diego Cocca for Guadalajara's head coach.
- The offline replay of 2026-12-21 predicted 35 real changes and fewer false claims; it assumed the same detection as the recorded Graphiti run.

**2026-12-21 · first-version MA-BMF, checks before the full run (no full run yet)**
- **Tests:** `tests/test_mabmf.py`, 6 checks without Neo4j or Claude, all pass.
- **25-document check on Neo4j:** works. Kolonia (capital of Canada, a false claim) refused at 0.007 and removed from the graph. Two real changes refused: Voronin for Moldova (0.07, 0.6 years after the stored value) and Mentouri (0.16, 0.8 years). Output removed; Claude's replies kept.
- **Claude's estimates for one year**, by kind of fact: capital 0.01, CEO 0.13, head of government 0.25, head of state 0.12, chairperson 0.22, head coach 0.33.
- **Offline replay of the recorded dev documents** (an estimate, not a run; it assumes Graphiti detects the same conflicts, and detects a refused value again when it comes back). Threshold 0.25, Claude's real estimates:

| | Count accepted changes (the code now) | Count every arrived value |
|---|---|---|
| Real changes accepted, of the 43 that Graphiti accepted | 35 | 35 |
| False claims accepted, of the 5 that reached MA-BMF | 1 | 3 |

  - Capital of Canada: Kolonia (2000) and Yogyakarta (2022) are both false. Counting accepted: Yogyakarta gets 0.17, refused. Counting arrived: Kolonia counts as a change, Yogyakarta gets 0.30, accepted.
  - Capital of Myanmar: Naypyidaw (2005) is a real change and is refused. A second document in 2013 gets 0.11 counting accepted (refused again) and 0.30 counting arrived (accepted). With an estimate of 0.01, a capital's first change needs about 40 years to be accepted.
  - So the first version would accept about 35 real changes instead of Graphiti's 43, which misses the goal of not losing real changes.
- **A price that changes every day for a year** (a calculation, not our data): asking for a chance within a year, 181 of 365 changes are accepted counting accepted (the first after 22 days) and 352 of 365 counting arrived (the first after 5 days). Our dataset has no daily facts.

**2026-12-21 · baseline results organized by dataset (no new runs)** → `reports/baseline-results.md`
- 16 of Graphiti's 18 missed changes on wikidata-synthetic-v2/dev come from two facts (Q2867818 chairperson, Q1025 head of government); it accepts 39/41 on the rest.

**2026-12-20/21 · hoh-edited/dev (run under its first name, `hoh/dev`) · the two main baselines** → `results/hoh-edited/dev/metrics.md`

| | Stock Graphiti | Mem0 1.0.11 graph |
|---|---|---|
| Detection P / R / F1 | 0.98 / 0.54 / 0.70 | 0.78 / 0.70 / 0.74 |
| Acceptance P / R / F1 | 0.98 / 0.65 / 0.78 | 0.90 / 0.30 / 0.44 |
| Genuine changes / outdated accepted | 57/88, 1/27 | 26/88, 3/27 |
| Current value correct (per document) | 170/246 | 89/246 |
| Final answer correct / outdated / several / missing / other | 53 / 12 / 5 / 10 / 0 of 80 | 25 / 25 / 0 / 26 / 4 of 80 |
| HoH-style score (not comparable with the HoH paper) | 0.45 | -0.05 |

- **Mem0's result depends on our embedder; do not quote it as Mem0's quality yet.** Mem0 reuses an existing graph node when embedding similarity is at least 0.7 (`graph_memory.py`, `_add_entities`). With all-MiniLM-L6-v2, "135_stations" and "134_stations" score 0.89 and "1866" and "1868" 0.72, so Claude extracts the new value and Mem0 stores the old one. In 42 of 88 changes at least part of the new value was not stored under its own name (rough word match; 5 of 61 on wikidata-synthetic-v2/dev). Changes accepted: 8/51 when the new value contains a number, 18/37 otherwise. Not tested with Mem0's default embedder.
- Mem0's search returns at most 5 relations, so a value stored correctly is sometimes not returned (e.g. HD0012, HD0029). It stored no text memories at all (default prompt, personal facts only).
- **Graphiti loses changed values of a single thing.** Facts are links between two things. "MBTA runs to 135 stations" gives no link; the value goes only into the entity summary, and a short summary is kept as is when no new link arrives (`node_operations.py`, `_extract_entity_summaries_batch`). 16 of 88 changes created no link; none of them was answered correctly afterwards.
- Side check, final questions with entity summaries added (`scripts/ask_graphiti_summaries.py`): missing 10 -> 1, but outdated 12 -> 23, correct 52/80.
- Caveats: Claude writes and judges the answers (14 verdicts checked by hand, all fine). HoH does not separate a change in the world from a corrected error (Province of Hanover, 1868 -> 1866).
- Both runs stopped once at the Claude usage limit and were restarted from recorded replies.

**2026-12-19 · wikidata-synthetic-v2/dev · Mem0 baselines** → `results/wikidata-synthetic-v2/dev/metrics.md`
- Runs: `mem0-2.2.1-default` (317 Claude calls, about 3 s per document) and `mem0-1.0.11-graph` (1,452 calls, about 11 s per document). Unchanged Mem0; providers as in §4.

| | Stock Graphiti | Mem0 1.0.11 graph | Mem0 2.2.1 |
|---|---|---|---|
| Detection P / R / F1 | 1.00 / 0.59 / 0.74 | 0.84 / 1.00 / 0.92 | - / 0.00 / - |
| Acceptance P / R / F1 | 0.86 / 0.70 / 0.78 | 0.65 / 0.87 / 0.75 | n/a |
| Genuine changes / wrong values / outdated accepted | 43/61, 7/10, 0/21 | 53/61, 10/10, 18/21 | n/a |
| Current value correct (per document) | 257/317 | 260/317 (5 missing) | n/a |
| Final value correct (per fact) | 46/54 | 40/54 | n/a |

- Mem0 2.2.1 adds one memory per document ("User shared reference content published on 2000-01-01 stating that Bern is the capital of Switzerland") and never updates or deletes, so it has no current value and detects nothing by design. Scoring it would need a question-answering step (search, then an LLM answer), as in the Mem0 and Zep papers.
- Mem0 1.0.11 graph notices every clash and accepts every wrong value. Its 17 flagged confirmations are mostly (15) clashes with a value it held wrongly at the time. It stores no dates, so there is no history.
- **Corrected 2026-12-21** (see Decision log): this table first showed 3/21 outdated accepted, F1 0.84 and 41 missing, and said Mem0 "sometimes loses a fact". That was our scoring bug. Mem0 stores the repeated value again, so it accepts 18 of 21 outdated restatements and behaves almost like "believe every document".

**2026-12-19 · conflict metrics computed for wikidata-synthetic-v2/dev (no new runs)** → `results/wikidata-synthetic-v2/dev/metrics.md`, section "Conflict metrics"

| | Stock Graphiti | Graphiti, edge types | MA-BMF E4 W1 t0.5 |
|---|---|---|---|
| Detection P / R / F1 | 1.00 / 0.59 / 0.74 | 1.00 / 0.55 / 0.71 | 0.59 / 0.55 / 0.57 |
| Acceptance P / R / F1 | 0.86 / 0.70 / 0.78 | 0.89 / 0.67 / 0.77 | 0.90 / 0.15 / 0.25 |
| Genuine changes / wrong values / outdated accepted | 43/61, 7/10, 0/21 | 41/61, 5/10, 0/21 | 9/61, 0/10, 1/21 |
| Final value correct (per fact) | 46/54 | 46/54 | 40/54 |

- Graphiti never flags a confirmation as a clash (precision 1.00) but misses about 40% of clashes: all 21 outdated restatements (exact-sentence shortcut, F0) and 16-17 of 61 genuine changes.
- MA-BMF's lower detection precision comes from 36 confirmations: having kept old values, it meets later confirmations of the true value as conflicts. Against its own state these are real clashes; against the stream labels they count as false detections.
- All earlier numbers in `metrics.json` are unchanged (checked field by field).

**2026-12-19 · edge cases A-E (dates), stock Graphiti** → `edge-cases/FINDINGS.md`
- C (out of order) and E (ending, no successor) are handled correctly. Two current CEOs in A (clash not flagged) and D (equal start dates end nothing); wrong replacement in B (undated text takes the document date).
- On wikidata-synthetic-v2/dev, 20 of the 21 outdated restatements were caught by Graphiti's exact-sentence shortcut, not by Claude or the date rule (F0).

**2026-12-19 · restructure, no new results.**
- Moved to the layout above. One `methods.py` replaces the two `variants.json` files.
- Checks:
  - Both Wikidata v2 streams rebuild identically.
  - All evaluations reproduce the earlier `metrics.json` files exactly. The exception is wikidata-v1, where only the "several values" category moved, because of the scoring fix.
  - The runners load datasets, methods and recorded replies correctly.
- Replay limits found: see Known limits above.
- Backup of the state before the move: `E:/MA-BMF_backups/before-restructure-2026-12-19.tgz`.

**2026-12-14 · wikidata-synthetic-v2/dev · 3 methods** → `reports/step2-wikidata-synthetic-v2-dev.md`, `results/wikidata-synthetic-v2/dev/metrics.md`

| | Stock Graphiti | Graphiti, edge types | MA-BMF E4 W1 t0.5 |
|---|---|---|---|
| Current value correct | 257/317 | 257/317 | 192/317 |
| Several values given as current | 37 | 40 | 0 |
| Genuine changes accepted | 41/47 | 37/44 | 9/61 |
| Wrong values accepted | 7/9 | 5/8 | 0/10 |

- MA-BMF belief AUC is 0.75 when first judged and 0.87 after recomputation. The beliefs now separate true from false conflicts, mostly by kind of fact.
- The belief level is still too low (0.08–0.61): refined mutability falls far below the LLM estimate.
- Graphiti's errors come from wrong values it cannot undo and from missed conflicts.

**2026-12-14 · wikidata-v1/dev · 3 methods** → `reports/step2-wikidata-v1-dev.md` (superseded)
- Stock and edge-types Graphiti both got 269/308 current values right; MA-BMF got 193/308.
- MA-BMF belief AUC was 0.41, and the LLM mutability estimate alone 0.29.
- This led to stream v2.

**2026-12-13/14 · handwritten-ceo · 30 methods** → `reports/step1-handwritten-ceo.md`, `results/handwritten-ceo/metrics.md`, `record.md`
- Current value correct: stock Graphiti 21/21, Graphiti with edge types 19/21, Mem0 1.0.11 graph 18/21, MA-BMF E4 t0.5 20/21.
- Mem0 2.2.1 and the vector-only Mem0 methods cannot be scored.
- The two false claims in this stream never reached the belief step.

---

## 6. Decision log (newest first)

Each entry: the decision, why, and who decided. "Team" means the user (Mohammad) and Areen; "proposed" means suggested by Claude and not yet confirmed.

Every question asked about MA-BMF, with its options and the exact answers, is in `reports/ma-bmf-questions-and-answers.md`.

- **2026-12-27 · Belief from the fact's pace, with a look-back time (team).** Agreed step by step in conversation. When a new value arrives: (1) normal pace = Claude's chance that this kind of fact changes within a year, turned into changes per year (`-ln(1 - chance)`), so it can be added to counted changes; (2) look-back time = the time for 3 normal changes of this kind (coach 7.5 years, CEO 21, capital 300), because history that is too short may be chance and history that is too old may no longer fit; (3) the fact's pace = the changes MA-BMF accepted within the look-back time, plus the changes the normal pace expects in the part of it not watched yet, divided by the look-back time; (4) belief = `1 - e^(-fact's pace x years since the last change)`; (5) accept at 25% or more. Counting accepted changes is for now; arrived or weighted counting is for later. Left out for now: support for the new value, support for the current value, how sure we are in the current value. Example (coach, watched 2 years, 2 changes, new coach 1 year after the last change): pace 0.56 a year, belief 43%, accepted. Replaces the simple model below. Code: `belief.py`, `approach.py`; checks in `tests/test_mabmf.py`. Not yet run on data.
- **2026-12-26 · Simple belief model (team).** The belief now uses only Claude's chance per year for the kind of fact and the time since the last accepted change: `belief = 1 - e^(-speed x years since the last accepted change)`, `speed = -ln(1 - Claude's chance)`. Dropped: the number of accepted changes, the years the fact has been watched, and the weight of Claude's estimate (the fact's own pace). Why: the team found these inputs hard to follow, and on the first half of wikidata-synthetic-v2 they changed almost nothing. In the simulator (every clash noticed), with and without them: true values accepted / refused 55 / 15 both, false values 2 / 8 both, facts right at the end 51 vs 52 of 54; only 6 decisions differed, 3 each way. The fact's own pace may come back with data where facts differ from their kind. Next, as agreed: test it in the simulator, then add the count of earlier documents with the same new value. The real run of 2026-12-23 used the earlier model (code `2540dc6`); no real run of the simple model yet.
- **2026-12-26/27 · Simulator (team).** It runs MA-BMF's real code (`src/mabmf/approach.py`) as one block; it holds no copies or variants of the approach. Agreed on 2026-12-27: one made-up fact per simulation (first value at time 0); each point is a new value with a time in years and a correct or false label (no names); the label only colours points and fills four counts (correct accepted, correct refused, false accepted, false refused); sliders for initial mutability (with buttons for Claude's six real answers), threshold, and the number of normal changes to look back over; one line showing the belief a new value would get at each moment; nothing from our dataset.

- **2026-12-21 · Questions raised after the code change (open unless stated).** Details in `reports/ma-bmf-questions-and-answers.md`, Part 2.
  - **Graphiti is what we measure against, not a structure to keep (team).** "my idea was to compare scientifically not to stick to something". MA-BMF may change any step; detection stays Graphiti's only for the first version.
  - **A. Current formula or the sigmoid with weights: open.** Claude replaced v6's sigmoid as a result of the answers on speed and history, but never asked about it directly. Claude suggests the current formula for the first run.
  - **B. Count accepted changes or every arrived value: open.** Counting only accepted changes was on the design page but never asked as its own question. It brings back the loop found on 2026-12-14 (a refused real change is never counted, so the next one is refused too), which was solved then by counting belief plus stated changes; Claude did not point this out. Mohammad agrees with accepted "if MABMF can fix that", and sees a gap in arrived: a batch of values on one fact would change it. Numbers in the experiment log above.
  - **C. Remember refused values: open.** Suggested by Claude: keep a refused value and raise its belief when a later document repeats it; if it is then accepted it counts as a change. This would change the earlier answer that refused values are not kept. Limit: a real change that only one document mentions can still be refused, and it does not help prices, where each value is new.
  - **D. Ask Claude "how many times a year" instead of a chance: no (team).** "it just doesn't make sense to be a mutability question." The question stays a chance from 0 to 1 within a year. For daily or monthly facts, a period that fits the fact (a day, a year, ten years) is on the later list.
  - **E. Full run on the dev half: not started**, waiting for the team.

- **2026-12-21 · MA-BMF code rewritten for the first version (team asked; code choices by Claude).** The decision now follows Graphiti's own rule instead of replacing it, and MA-BMF is scored from the graph like Graphiti. Removed: weights, configurations E1-E6b, changing old decisions, confirmations, history of similar facts, SQLite store. Checks: the recomputed scores of Graphiti and Mem0 on wikidata-synthetic-v2/dev equal the saved ones. A 25-document check on Neo4j worked (output removed, Claude's replies kept). The full run has not been done.
- **2026-12-21 · What MA-BMF is, first version (team).** Every fact has a normal speed of change; a new value that comes much too soon is refused. Claude estimates the chance of a change within one year, and the fact's own accepted changes soon count more, because relying on history is the premise. Threshold 0.25, a setting to adjust on dev. Refused values are not kept. Detection stays Graphiti's, so the comparison with the baseline is fair. Works if it accepts fewer false claims than Graphiti (7 of 10) without losing real changes (43 of 61). Differs from v6 in the formula, in using only the fact's own history, and in not keeping refused values. For later: wait for a second document, confirmations, history of similar facts, better detection, daily or monthly facts, conflict types.
- **2026-12-21 · `wikidata-synthetic-v2` is the only dataset for now (team).** It has real changes, outdated repeats and false claims with known answers, a long history, and facts that never change. HoH is set aside. Known limits: we wrote the sentences, and there are only 10 false claims. To check again if the research question changes.
- **2026-12-21 · Mem0 on hoh-edited dropped from the results (Claude, after the team asked to drop unreliable results).** Our substitute embedding model may cause its errors, so it does not measure Mem0 fairly. The run is kept but not reported.
- **2026-12-21 · Scoring fix for Mem0 graph (Claude, bug).** Mem0 1.0.11 sets an ended relation valid again when the same relation is stored again. The runner's log does not list that, so the scoring treated the relation as still ended. `mem0_restored` in `common.py` now reads it from Mem0's own reply. Check: the reconstructed valid relations equal `graph_final.csv` on all three datasets (86, 507, 757; before the fix 2, 14 and 19 were missing). Changed: Mem0 graph scores on wikidata-synthetic-v2/dev and two documents (E05, E12) on handwritten-ceo. HoH is unaffected, because it asks Mem0 directly.
- **2026-12-21 · `wikidata-v2` renamed `wikidata-synthetic-v2` (team).** We wrote all of its sentences and added its confirmations, outdated restatements and wrong values, and the old name did not show that. Data and results are unchanged. The report file was renamed too. The saved `run_info.json` files and the Neo4j groups keep the old name, because they record the original runs. `wikidata-v1` (superseded) is synthetic in the same way and keeps its name.
- **2026-12-21 · HoH stream kept with our additions, renamed `hoh-edited` (team).** A proof of concept may use synthetic documents, but it must say so. The name, each document's `origin`, the metrics report and the table in §3 now do. No document text, date or result changed. The raw download keeps the name `hoh`. Neo4j still holds the run's graph under the old group `hoh-dev-...`, so `ask_graphiti_summaries.py` needs a new run first; its saved output is unaffected.
- **2026-12-20 · HoH added (team); stream and scoring design (proposed).** Chosen by Claude while the team was away, to confirm: 80 questions per split; article title put in front of each passage and question; confirmations and outdated restatements placed by us; no wrong values; current value read by asking the question. MA-BMF and `graphiti-0.32.1-edgetypes` were not run: both need declared relation types and HoH's questions are open-domain (see Open questions 8).

- **2026-12-19 · Mem0 2.2.1 dropped from the main comparison (team).** On wikidata-synthetic-v2/dev it stored one memory per document and never updated or deleted one, so it has no current value and handles no conflict. Kept: its run in `results/wikidata-synthetic-v2/dev/mem0-2.2.1-default/` and this reason, because "why not the latest Mem0?" is a fair question. Mem0's conflict handling is represented by 1.0.11 with graph memory.
- **2026-12-19 · Scoring fix (Claude, bug).** A value never true for the fact (a wrong value) was compared by its exact spelling, so Mem0's lower-case names ("kolonia") never matched the claim ("Kolonia") and accepted wrong values counted as rejected. Such names are now compared normalized. Checked: no earlier Graphiti or MA-BMF score or decision changed.
- **2026-12-19 · Understand the baselines before changing anything (team).**
  - First measure the existing systems unchanged, test their pitfalls, then make careful changes.
  - LLM is Claude for every system until there is an OpenAI project.
  - Main baselines: `graphiti-0.32.1-default`, `mem0-1.0.11-graph` (and at first `mem0-2.2.1-default`, dropped the same day), unchanged; every swapped part listed under Methods.
  - Focus on conflict metrics, named after common published measures (see Evaluation metrics; the exact definitions are proposed by Claude).
  - Edge cases: small invented streams, styled on Wikidata facts, kept in `edge-cases/` so they do not mix with the main work. Started with the date cases. Not now: two values both true (co-CEOs), Mem0 history after an update.
  - Later, possibly: a fixed list of relation names where Claude may also create a new name. Graphiti already does this (the non-strict `edge_types` option used by `graphiti-0.32.1-edgetypes`).

- **2026-12-19 · Project layout (team).**
  - Raw vs processed data, with dev/test only in processed. There is no "train" split, because nothing is trained.
  - Results grouped by dataset; reports separate.
  - Baselines and MA-BMF listed in one `methods.py` rather than config files, to avoid over-engineering.
  - Framework plumbing in `src/mabmf/frameworks/`.
  - This NOTES.md as the single log.
- **2026-12-14 · Scoring fix (Claude, bug).** The evaluation's "several values given as current" category could never be reached; such answers were counted as wrong or outdated. Fixed in `evaluate_wikidata.py`. Correct counts are unaffected.
- **2026-12-14 · Stream v2 (team).**
  - What: facts sampled at their natural change rate; wrong values per document (0.05); confirmations not capped.
  - Why: v1's oversampling, together with wrong values per period, made the chance that a conflict is real about the same for every relation. Mutability could therefore not help by construction (AUC of the LLM estimate 0.29).
  - Data-design change; v1 is kept as `wikidata-v1`.
- **2026-12-14 · Removing the weights considered, not pursued (analysis by Claude).**
  - With all weights set to 1, every belief is ≥ 0.78. Every conflict is accepted at every threshold, and mutability barely matters.
  - v6's weights are kept; they are to be chosen on dev (v6 §5.3).
- **2026-12-14 · Pause and discuss after the first dev results (team).** No tuning or new inputs until the team decides.
- **2026-12-14 · Step-2 runs (team).** Dev only, three methods (stock Graphiti, edge types, MA-BMF E4 t0.5). Test waits until settings are fixed on dev.
- **2026-12-14 · Step-2 data (team).**
  - Six relations plus place of birth as a never-changing control.
  - False claims added at documented rates.
  - Template sentences, ingested as text through Graphiti.
  - About 600 claims across dev and test.
  - v1 also oversampled changing facts ("half with changes"); reversed by stream v2.
- **2026-12-14 · Wikidata access (Claude, technical).**
  - The query service refuses Python's urllib under its outage rule (1 request per minute), so curl is used.
  - Its label service times out on big queries, so labels come from the `wbgetentities` API, at 10 requests a minute for a User-Agent without contact details.
  - The User-Agent stays generic for privacy.
  - Large relations are labelled for a seeded sample of 1,500 subjects.
- **2026-12-14 · Deferred (team).** Graphiti sometimes does not flag a different value of a declared fact as a conflict. Proposed: treat any different value of a declared single-valued fact as a conflict. Deferred; Graphiti's detection is kept. On wikidata-synthetic-v2 this now causes most of Graphiti's errors and leaves MA-BMF with outdated values.
- **2026-12-14 · Counting past changes = belief + stated (team).** The first rule ("accepted only") fed back on itself: rejected changes were never counted. Kept as comparison methods `-accepted` and `-start1`.
- **2026-12-14 · Initial mutability sees only the kind of fact (team).** With the entity name included, the LLM used what it knew about the person (e.g. "succession planning around John Ternus").
- **2026-12-14 · Weights (team).** Documented starting values (W1); several sets tried as methods; one set fixed on dev before test.
- **2026-12-14 · Declare relation types (team).** Graphiti's own `edge_types` option is used, so a fact's history is not split across relation names.
- **2026-12-14 · Build MA-BMF on Graphiti only; Mem0 versions are baselines (team).**
  - Why, from the step-1 findings:
    - Mem0 2.2.1 only adds memories.
    - Mem0 1.0.11's default prompt keeps only personal facts, and its graph has no dates.
    - Graphiti keeps two time axes and ends old facts instead of deleting them.
  - This matches v6's reasoning for choosing Graphiti.
- **2026-12-13 · Step-1 set-up (team).**
  - Run both Graphiti and Mem0 unmodified, with only model providers swapped.
  - LLM = Claude through `claude -p` on the subscription, with a reply cache and a replay mode.
  - Graph database = Neo4j (portable Community).
  - Test documents use real entities checked in Wikidata, focused on ingestion rather than answer generation.
- **2026-12-13 · v6 is the guide (team).** The main idea and initial methodology steps must stay. The earlier design in `docs/older/solution-design.md` (Gamma–Poisson belief, 2026-11-21) is superseded by v6's fixed-weight sigmoid.

---

## 7. Open questions

0. **MA-BMF design questions A, B, C, E** from 2026-12-21 (Decision log): formula or sigmoid, what to count as a past change, remembering refused values, starting the full run. Claude suggests deciding A first.
1. **Threshold.** Start value 0.25. Adjust on dev only (v6 §5.3). (The strength of Claude's estimate was dropped with the simple model, 2026-12-26.)
2. **Real changes that come quickly.** In the 25-document check, two real changes less than a year after the stored value were refused. The offline replay suggests about 8 of Graphiti's 43 accepted real changes would be refused. The full run will show the real number.
3. **Missed conflicts for declared facts** (deferred above). Should any different value of a declared fact count as a conflict? This would change component 3.
4. **Size of the false-claim sample.** Dev has 10 wrong values and 21 outdated restatements. Options: a larger stream, or a higher wrong-value rate as a variant.
5. **How to frame the contribution.** The user's framing is interpretability plus better or equal conflict detection. Proposed instead: a calibrated, revisable belief per conflict, with its explanation, since MA-BMF does not change Graphiti's detection. Not decided.
6. **Housekeeping.** Merge the two evaluation scripts into one. Committed to git on 2026-12-21, without results and reports (see README). The first MA-BMF version, its tests and its two design reports are on branch `ma-bmf`.
7. **Template wording in the Wikidata stream.** Repeated sentences are identical, so Graphiti's exact-sentence shortcut handles outdated restatements and confirmations without Claude (edge-cases F0). Should the stream vary its wording? This would be a data-design change. **Team, 2026-12-26: yes, vary the wording so repeats say the same thing in different words; do it when we reach the data step, before the design is fixed.**
8. **MA-BMF on HoH (blocker).** HoH has no relation types, and many of its facts are numbers about one thing, which Graphiti does not store as links. Options: a HoH subset that fits our declared relations, or a way to define a fact without a declared relation (a method change).
9. **Embedder for Mem0.** Its graph merges similar numbers with our local embedder. A fair Mem0 result on HoH needs its default embedder (OpenAI) or an agreed substitute.
