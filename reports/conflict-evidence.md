# Evidence for conflict assessment and resolution

27 December 2026 · [Research questions, method and protocol](conflict-research.md)

## Literature and release inspection

Targeted review of temporal conflicts, truth discovery, knowledge revision and memory benchmarks. Counts below come from parsing released files at the revisions pinned in [review_conflicts.ps1](../scripts/review_conflicts.ps1). Only selected records were read qualitatively. These counts describe files, not independent subjects or official evaluation splits. Comparators below are relevant adaptations. Published scores with different inputs and outputs cannot be compared directly.

| Work and resources | Task and released evidence | Comparator and measurement | Limits for this study |
|---|---|---|---|
| Wallat et al., [When Facts Change](https://aclanthology.org/2026.findings-acl.103/), [code and data](https://github.com/jwallat/knowledge-conflicts-mutability) | Reconcile internal knowledge with context. Final CSVs have 2,330 mutable and 2,381 stable questions with answers, counterfactuals and paired contexts. | Reuse direct vs explicit mutability prompts and answer accuracy. Their prompt increased temporal reasoning without improving factual accuracy. | Close RQ1 comparator. Split membership would leak the treatment. A stable example asks party affiliation, so stable cannot mean immutable. No sequential action gold. |
| Cattan et al., [CONFLICTS](https://arxiv.org/abs/2506.08500), [release](https://github.com/google-research-datasets/rag_conflicts) | Query with retrieved passages and expert conflict type. Of 458 records, 161 no conflict, 115 complementary, 115 opinions or research, 62 outdated and 5 misinformation. | Direct vs explicit conflict reasoning. Score type and answer separately. | RQ1 external taxonomy test. Labels apply to a passage set. Outdated evidence and misinformation cannot be mapped automatically to incoming vs stored errors. Only five misinformation examples. |
| Marjanović et al., [DYNAMICQA](https://aclanthology.org/2024.findings-emnlp.838/), [code and data](https://github.com/copenlu/dynamicqa) | Context uptake under internal conflict. CSVs contain 2,495 temporal, 2,500 static and 694 disputable questions. Temporal rows include property IDs, possible answers and edit counts. | Compare with and without context, stratify answer changes by type. | Edit count does not identify actual transitions. Occupation can be multi-valued. No dated claim-by-claim action labels. |
| Ouyang et al., [HoH](https://aclanthology.org/2025.acl-long.301/), [release](https://huggingface.co/datasets/russwest404/HoH-QAs) | QA against Wikipedia snapshots with outdated passages. Local dev has 168 original observations on 80 questions and 78 added documents. | Latest snapshot and retrieval QA, answer agreement and harmful answers. | Best local starting point for manual assessment. Snapshot date is not effective date. A changed answer can be an error. |
| [MemConflict](https://arxiv.org/abs/2605.20926), [code and data](https://github.com/TaoZhen1110/MemConflict) | Controlled multi-session memory. Step4_4 contains 30 profiles and 3,750 nested questions, 2,946 dynamic, 360 static and 444 conditional. | Answer accuracy and evidence retrieval/ranking. Assess query-time use after updates. | Relevant RQ2 stress test. A question about whether residence changed illustrates query-level labels. Generated dialogues and repeated profiles limit independence. |
| Dong et al., [Truth Discovery and Copying Detection in a Dynamic World](https://www.lunadong.com/publication/lifespan_vldb.pdf) | Infer evolving values and source copying from source histories. Paper reviewed, no release inspected. | Compare recency with source-aware aggregation where histories permit. Measure true-value recovery. | Addresses evolving truth directly. Our edited streams lack independent source histories. Avoid treating repeated copies as corroboration. |
| [Project Graphiti and Mem0 adapters](../src/mabmf/frameworks), [evaluation](../scripts/evaluate_wikidata.py) | Ingest documents and inspect changes to graph or memory. | Stock Graphiti, declared edge types, Mem0 graph and frozen MA-BMF. Score state and actions. | Instruments differ. A deletion cannot identify the explanation a system inferred. |

CONFLICTS has 237 nonblank answer strings after trimming whitespace, including 7 complementary and 2 opinion examples. The first complementary record stores a space. Evaluate type independently of answer availability and audit the answer key before QA scoring. Restrict original benchmark comparisons to their published units.

**Gap worth testing.** Existing work already considers mutability, explicit conflict reasoning, changing truth and memory validity. The specific comparison still needed here is whether a history-informed explanation improves treatment of the earlier assertion when both policies might select the same current answer. This review does not establish priority. None of the inspected files alone supplies the required sequence, independent validity of both sides and desired write operation for all categories.

## Local dataset suitability

| Data | Observable | Valid use | Unsupported inference |
|---|---|---|---|
| [Recorded Wikidata](recorded-splits.md) | Dev 43 dated slots and 62 updates, test 51 and 57. Value periods, gaps, rounded dates. | Missed succession and preservation of recorded periods | Natural false report prevalence, source error or negative-class specificity |
| HoH original subset | Dated snapshots, question, passage and answer | Revision pairs with manual evidence and explicit uncertainty | Every answer change reflects a real transition |
| HoH edited | Adds 51 confirmations and 27 stale copies in dev | Robustness to repetition | Natural arrival or copying rates |
| Wikidata synthetic v2 dev | 317 reports, 61 genuine, 10 wrong, 21 stale, 171 confirmations, 54 first | Controlled action errors and sequential recovery | Real reporting behavior, corrections of stored errors as a separately labeled cause |
| [Simulation](phase3.md) | Known generated dynamics and reports | Sensitivity to assumptions | Real-world calibration |

## Five adjacent revisions

[Machine-readable labels](conflict-pilot.csv) are a single retrospective assessment of selected examples. Read the two original HoH passages identified by each pair. Added copies are excluded from the pairs. The dated references below support labels and are never fed to the baselines. No independent second review has been performed.

| IDs, earlier then later | Evidence and interpretation | Intended history |
|---|---|---|
| HD0006 → HD0012 | [Colorado acquisition](https://www.nhl.com/avalanche/news/avalanche-acquire-d-sean-walker-in-exchange-for-f-ryan-johansen) and [Carolina signing](https://www.nhl.com/hurricanes/news/canes-sign-walker-to-five-year-contract) support Sean Walker's team succession. | Advance to Carolina, preserve Colorado. Evaluate at snapshot granularity. |
| HD0102 → HD0133 | [American National Biography](https://academic.oup.com/american-national-biography/reference/63042/reference-article-abstract/570371636) supports 1919 for Malcolm Forbes. The earlier answer used 1917. | Correct the birth year, retain the erroneous document as provenance only. |
| HD0054 → HD0083 → HD0144 | The same departure year goes 2005 → 2001 → 2005. A [band biography, p. 138](https://www.ibew.org.uk/dvarch/DV04090.pdf#page=138) places Webster's return at the end of 2000. [Contemporary reporting](https://4barsrest.com/articles/2005/art523l.asp?l=du) describes his 2005 playing and departure. Both project passages describe a five-year stay. Treat the two labels as provisional pending independent adjudication. | Retain 2005 at HD0083. On the fixed HD0083 prior, correct 2001 at HD0144. In a sequential run that retained 2005, HD0144 corroborates it. |
| HD0089 → HD0109 | Both passages identify Andy Jones as American. The revised answer adds career descriptors to a nationality question. No external biographical claim is needed to establish agreement. | Merge the nationality assertion. Either answer conveys the same nationality. |

### Executed scoring check

Every fixed pair starts from its preceding original snapshot, even when that answer is incorrect. The policies are deliberately simple diagnostics. Latest always predicts succession and advances. Retain reports unresolved and keeps the old value. Scope uses question-specific keyword rules written after inspecting these items, merges the nationality expansion and defers on the fixed historical facts, keeping the old value pending review. Deferral gets no exact action credit here. The current score compares the chosen side to the preferred side, allowing either for equivalence.

| Policy | Explanation matches / 5 | Operation matches / 5 | Current matches / 5 | Deferred |
|---|---:|---:|---:|---:|
| Latest | 1 | 1 | 4 | 0 |
| Retain | 0 | 1 | 2 | 0 |
| Scope | 2 | 2 | 3 | 3 |

These five rows cover four subjects. Two provisional judgments concern one departure. The rules are illustrative and the items selected after inspection. No estimate of comparative performance follows. The two inspected episodes HD0012 and HD0133 alone show why answer accuracy cannot distinguish advancement from correction.

## Saved-run failure analysis

### HoH edited development

The full edited run accepted 57/88 original revisions for Graphiti and 26/88 for Mem0. For a closer look, selected 15 team, role or title questions and 13 fixed-event or biographical revisions by question wording, plus the nationality case. The remaining 59 revisions were left unclassified. This grouping describes what the question refers to. It does not establish why any revision occurred.

| Subset | Graphiti accepted / snapshot correct | Mem0 accepted / snapshot correct |
|---|---:|---:|
| Roles, 15 | 14 / 14 | 10 / 10 |
| Fixed events, 13 | 5 / 5 | 2 / 4 |
| Wording, 1 | 0 / 0 | 0 / 0 |

Acceptance requires a move to the revised answer. Already returning that answer can count as correct without a move. These are saved QA judgments with inserted copies present in memory, not a new clean replay. Different retrieval, extraction, question complexity and judge behavior could explain differences. Graphiti returned American on HD0109 and was scored outdated. Mem0 returned 2005 on HD0083 and was scored not yet true. Graphiti returned unknown on both Webster revisions. These examples motivate separate semantic and evidence review before interpreting model errors.

### Wikidata synthetic v2 development

The evaluator's decisions table selects a single different prior answer. That prior is the last recorded answer for this slot, potentially stale after intervening graph activity. Across each run separately, Graphiti default had 85 such decisions, edge types 80, Mem0 106 and MA-BMF 90. Respectively 12, 11, 15 and 16 were labeled confirmations by the generator. A confirmation can disagree with a system that previously went wrong.

Intersecting by episode and identical prior answer across all four leaves 53 cases. This conditions on prior system behavior and can favor easier examples. Internal graphs and candidate retrieval can differ. The following numbers are **adoptions**, defined as the incoming value becoming the sole answer.

| Saved run | Genuine / 36 | Stale / 13 | Wrong / 4 |
|---|---:|---:|---:|
| Graphiti 0.32.1 default | 33 | 0 | 2 |
| Graphiti 0.32.1 edge types | 32 | 0 | 1 |
| Mem0 1.0.11 graph | 32 | 12 | 4 |
| MA-BMF Graphiti t0.25 | 28 | 0 | 1 |
| Latest by definition | 36 | 13 | 4 |
| Retain by definition | 0 | 0 | 0 |

Compared with Graphiti default the saved MA-BMF variant traded five fewer genuine adoptions for one fewer wrong adoption in aggregate. DEV0022 kept Ottawa against a fabricated Kolonia at score 0.007. DEV0023 kept Lucinschi against a recorded Voronin update at 0.066. Both were below 0.25 in the saved trace. The scores belong to the early policy, not the later training-free formula. The stream's dates and labels are benchmark inputs, not independently established event dates.

In the shared sample the MA-BMF logs flagged 35 genuine cases and adopted 28. Graphiti default flagged four wrong cases and adopted two. The Graphiti flag uses a recorded contradiction reply, MA-BMF a logged conflict and Mem0 a mutation proxy. Matching an existing fact can bypass a new reply. Zero stale adoptions therefore cannot establish correct assessment. The prior full-stream results remain in [the original report](step2-wikidata-synthetic-v2-dev.md).

## Reproduction

From the repository root with PowerShell 7.5 or later run

```powershell
./scripts/score_conflict_pilot.ps1
./scripts/review_conflicts.ps1 -Download
./scripts/review_conflicts.ps1
```

The first command needs only tracked files. The second fetches seven public files pinned to commits. Omit it to stay offline. The third reads cached files and exports hoh-pairs.csv and, when available, decisions.csv under results/conflict-review. Framework comparisons need the ignored metrics.json in results/hoh-edited/dev and results/wikidata-synthetic-v2/dev. Missing inputs produce warnings. The two trace examples come from the latter directory's mabmf-graphiti-t0.25/trace.jsonl. No model calls or database writes are required.
