# When should a revision change memory?

Research decision, 27 December 2026 · Base commit c974514 · [Evidence and dataset audit](conflict-evidence.md) · [Pilot labels](conflict-pilot.csv)

**Keep both questions, with a narrower target.** Two systems can agree on today's answer while disagreeing about whether the old answer was ever valid. That distinction makes assessment independently testable and gives resolution a consequence beyond choosing the latest string. We have examples supporting feasibility. We have insufficient independent labels to claim that mutability improves either task.

Consider two revisions in the project's HoH development sample.

| Revision | What explains the difference? | What should memory say about the past? |
|---|---|---|
| Sean Walker, Colorado to Carolina | A move between teams | Keep Colorado as a former team. Avoid inventing an exact transition time from a snapshot. |
| Malcolm Forbes, birth year 1917 to 1919 | A correction | Keep the old statement for provenance. Never present 1917 as a formerly valid birth year. |

Both require adopting the new answer. In contrast, replacing 2005 with 2001 for Roger Webster's departure appears to introduce an error. All three revisions were labeled genuine changes in the project. [Evidence and qualifications](conflict-evidence.md#five-adjacent-revisions) accompany each judgment.

## Research questions

1. **Assessment.** Given a disagreement about the same subject and property, do explicit mutability information and the history available before ingestion improve identification of the explanation supported by the evidence, beyond text and dates alone?
2. **Resolution.** With the same claims, evidence and action options, does providing that assessment improve current answers and preserve valid history compared with choosing actions directly?

Candidate matching is upstream. Log failures there separately. No forecasting of unseen future changes is required. A single observation is a valid cold start. Mutability means whether this property can vary over the time in question. Treat it as a fallible semantic input. A fixed event date can be misreported. Repeated statements can copy one error.

## Annotation and action guide

First align entity, property, units, qualifiers and time reference. A different property exits the task. For a multi-valued relation, check whether the values can coexist. Use three clocks where available — when the fact applied, when it was reported and when it entered memory. Record unknowns explicitly.

| Evidence-supported explanation | Minimum evidence | Target operation on a fixed prior |
|---|---|---|
| Succession | Both states supported in successive periods | Advance current and retain the earlier valid period |
| Correction | Prior unsupported or disproved, incoming value supported for the same referent | Correct current and mark old assertion erroneous |
| Incoming error | Prior supported and candidate refuted for that time | Retain current and log rejection |
| Stale current assertion | Earlier period supported, present applicability refuted | Keep current and link evidence to the earlier period |
| Explicit retrospective statement | Document describes an earlier period without asserting currency | Insert or corroborate historical information |
| Equivalent or compatible | Same proposition after normalization, or coexistence supported | Merge equivalent claims or add a compatible value |
| Insufficient evidence | Competing interpretations remain credible | Defer and keep both sources with uncertainty |

Record two labels separately. Reviewers first see exactly the evidence available to the system and mark supported explanations or uncertainty. In a second pass use independent dated sources to adjudicate factual validity, including neither value correct and unknown. A later source can validate a label but must never leak into the earlier input. The five examples below use retrospective adjudication only. Their snapshot texts alone may warrant deferral.

## Proposed method

Keep an append-only claim log containing value, scope, source, publication, ingestion, effective interval and evidence links. Maintain a separate view of accepted intervals. Every assessment receives the previous view, new text and accessible earlier claims, including rejected ones with status. Flag copies. Store the explanation, alternatives, cited evidence and any missing dates. For sparse history use an explicit unknown indicator. Start with categorical mutability supplied independently of the test outcomes. Compare the existing numeric prior separately.

Resolution checks which actions are justified in the actual state. A correction already applied needs only corroboration. A prior invalidated by mistake may need restoration. A missing effective date stays unknown. Preserve provenance for every action. Never create a valid historical interval solely because memory once contained a claim. A proposed explanation can be plausible while evidence for a destructive update remains insufficient.

## Experiment plan and decision criteria

| Test | Controlled comparison | Primary outcome |
|---|---|---|
| H1, explicit mutability | Same model and evidence with text only, then text plus dates, then dates plus mutability | Difference in explanation macro-F1 vs dates alone |
| H3, incremental history | Dates plus history, dates plus mutability, both, and a shuffled mutability control | Full vs history alone for mutability, full vs static for history |
| H2, value to action | Direct action vs assessment followed by the same action model. Include a token-matched second pass without the assessment and a reviewer-assessment upper bound | Paired change in joint current and historical correctness |
| Sequential robustness | Replay each policy with its own state, latest, retain, frozen MA-BMF and framework baselines | Correct state after each observation, recovery delay and final state |

Use the same evidence cutoff, retrieval budget, model version and action vocabulary. Compare an explicit mutability feature to what the model already infers. Include one prior vs multiple observations and within-property comparisons. A relation label can otherwise solve an artificially easy dataset. The prompts below are specifications for a future frozen run.

- Assessment asks which explanations the available evidence supports, requires evidence IDs and permits uncertainty. It never asks for a write.
- Direct resolution asks what to store as current, what remains historically valid and which assertion to mark erroneous, using the same evidence.
- Assisted resolution adds the model's assessment. Never pass the adjudicator's answer except in the labeled upper bound.

For RQ1 publish per-class recall, confusion matrices, coverage and selective error. Report factual accuracy separately on resolvable cases. Use Brier scores only for probabilistic outputs with independent labels. For RQ2 require both the correct present answer and correct status of the prior assertion on adjudicable pairs. Report each component, action accuracy, unsupported overwrites and abstentions separately. Compare at matched coverage. Where a prior was already wrong, retaining it is a current-state error even when deferral was reasonable. Do not score unknown truth as false.

### Validation design

1. Draw a new consecutive sample of revisions from a defined source and time window, recording excluded cases. HoH selects changing answers, so its rates cannot describe all incoming documents. Keep a separate enriched challenge set of corrections, false revisions, returns, compatible changes and stale assertions. Never pool these rates unweighted.
2. Have two independent reviewers record scope, evidence IDs, earlier validity, current validity, support at ingestion, action and uncertainty. Inspect disagreements, measure agreement before adjudication and preserve unresolved cases. Estimate class support and paired sample requirements from the pilot before collecting the final sample. See [precision planning](phase3-data.md).
3. Separate entities and source families across splits and reserve later dates. Freeze inputs, prompts, exclusions, thresholds and outcome definitions before new test labels are opened. Bootstrap paired differences by subject, checking source dependence. Existing v2 test and recorded replays are spent.
4. If evidence cannot distinguish correction from succession, narrow RQ1 to supported temporal compatibility with abstention. If even reviewer explanations fail to improve history or current correctness, drop the claim that an intermediate assessment helps resolution. If mutability loses to dates plus history, report the negative result.

## Decision

Proceed with annotation feasibility and matched assessment experiments. Pause formula tuning and production integration. The current evidence justifies studying the distinction. It does not establish novelty, a winning method or the prevalence of reporting errors. Existing Graphiti and Mem0 results establish observed behavior only. The direct and time-aware LLM comparisons and prospective two-reviewer study remain unrun.
