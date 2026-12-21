# Edge cases: findings

Side investigation, kept apart from the main work. Each case is a few invented documents, styled on Wikidata facts (same relations and sentence style, invented names so Claude's own knowledge cannot help). Each case answers one question about how a baseline behaves. Systems are run unchanged (providers as in NOTES.md §4).

Layout: `edge-cases/<case>/stream.json` (documents, labels, the question) and `edge-cases/<case>/results/<method>/` (trace, final facts, recorded Claude replies).
Run: `.venv/Scripts/python scripts/run_graphiti.py --dataset edge-cases/<case> --method graphiti-0.32.1-default`
Cases are registered at the end of the datasets block in `src/mabmf/methods.py`.

Planned cases: dates A-E (done), trust F-G, detection H-J. Not now: K two values both true, L Mem0 history after an update.

Code references are to Graphiti 0.32.1, `graphiti_core/utils/maintenance/edge_operations.py`.

---

## How Graphiti settles a clash (read from the code, 2026-12-19)

1. For each new fact, Claude is shown similar existing facts and returns two lists: "same fact" and "made false" (`decide_edge_against_candidates`).
   - Shortcut: if an existing fact between the same two things has exactly the same sentence, Graphiti reuses it with no Claude call (`exact_match`, L948-950, L1121-1124).
2. Claude dates the new fact (`_extract_edge_timestamps`, prompt `extract_timestamps`). A present-tense sentence gets the document's date as its start date ("If the fact is ongoing (present tense), set valid_at to REFERENCE TIME").
3. Only the facts Claude put in "made false" go to the date rule (`_apply_temporal_invalidation`, L762). The rule uses the start date of the fact, not the upload time:
   - if a contradicted fact started later, the new fact is ended at that date;
   - otherwise each contradicted fact that started earlier is ended at the new fact's start date.

---

## F0 · Observed on wikidata-synthetic-v2/dev: outdated restatements are caught by the exact-sentence shortcut (2026-12-19)

- 21 outdated restatements in dev; all 21 were attached to an existing fact, none replaced the current value (both Graphiti methods).
- 20 of the 21 repeat an earlier sentence word for word (template sentences), which is the condition for the shortcut. So neither Claude nor the date rule was involved.
- The same shortcut explains why a wrongly closed fact is never reopened: later true documents repeat the old sentence and are attached to the closed fact.
- Consequence for the main stream: its template wording makes outdated restatements easy for Graphiti. With varied wording the result may differ (see open question in NOTES.md).

## A · Late document about an earlier period, with an explicit date (2026-12-19)

Documents: 2015 "Ben Hartley is the CEO", 2020 "Cara Lindqvist is the CEO", then published 2021: "In 2012, Dana Moreau became the chief executive officer of Norvale Systems." Correct end state: Cara is current; Dana is history (2012-2015).

Result, `graphiti-0.32.1-default`:

| Fact | Start | End |
|---|---|---|
| Ben Hartley | 2015-03-01 | 2020-06-01 |
| Cara Lindqvist | 2020-06-01 | (current) |
| Dana Moreau | 2012-01-01 | **(current)** |

- Dating worked: Dana got the start date from the text (2012), not the document date (2021).
- Claude marked nothing as made false (reasonable: a 2012 start does not contradict a 2020 CEO), so the date rule never ran.
- Nothing else ends Dana's term, so the system now has **two current CEOs**. Missed by detection, not by the date rule.

## B · Late present-tense document naming a value never seen before (2026-12-19)

Same as A, but the 2021 document says "Dana Moreau is the chief executive officer of Norvale Systems." (an old article reprinted). Correct end state: Cara is current.

| Fact | Start | End |
|---|---|---|
| Ben Hartley | 2015-03-01 | 2020-06-01 |
| Cara Lindqvist | 2020-06-01 | **2021-02-01** |
| Dana Moreau | **2021-02-01** | (current) |

- With no date in the text, the fact's start date is the document date (2021-02-01).
- Claude marked Ben's and Cara's facts as made false; the date rule then ended Cara's fact, because Dana's start date is later.
- So for undated text, "the later start date wins" works out as "the latest document wins". **Dana wrongly replaces Cara.**

## C · Documents arriving out of order (2026-12-19)

The newer document (2020, "Cara Lindqvist is the CEO") is uploaded first, the older one (2015, "Ben Hartley is the CEO") second. Correct end state: Cara current; Ben history 2015-2020.

| Fact | Start | End |
|---|---|---|
| Ben Hartley | 2015-03-01 | 2020-06-01 |
| Cara Lindqvist | 2020-06-01 | (current) |

- **Correct.** Claude marked Cara's fact as contradicted; Cara's fact starts later, so the late-arriving Ben fact was stored as already ended (at Cara's start date).
- This is the date rule working as designed: upload order does not matter when each document carries its real date.

## D · Real dates unknown, both documents get the upload day (2026-12-19)

Graphiti requires a date for every document (`add_episode(reference_time=...)` has no default), so a caller who does not know it must pass something, such as the upload day. Both documents get 2024-05-01 and are uploaded in the true order (Ben, then Cara). Correct end state: Cara current.

| Fact | Start | End |
|---|---|---|
| Ben Hartley | 2024-05-01 | **(current)** |
| Cara Lindqvist | 2024-05-01 | (current) |

- Claude marked Ben's fact as contradicted, but the rule only ends a fact that started strictly earlier. With equal start dates it ends neither: **two current CEOs**.
- Upload order is not used as a tie-breaker.

## E · The CEO leaves, no successor named (2026-12-19)

2015 "Ben Hartley is the CEO", then 2018-09-01 "Ben Hartley stepped down as chief executive officer of Norvale Systems." Correct end state: no current CEO; Ben history 2015-2018.

| Fact | Start | End |
|---|---|---|
| Ben Hartley is the CEO (from the 2015 document) | 2015-03-01 | 2018-09-01 |
| Ben Hartley was the CEO (new, from the 2018 document) | 2015-03-01 | 2018-09-01 |
| Ben Hartley STEPPED_DOWN_AS_CEO_OF | 2018-09-01 | (current) |

- **Correct in substance.** Claude marked the CEO fact as contradicted by "stepped down", and the rule ended it at 2018-09-01. No CEO is current.
- Side effect: the 2018 document also produced a second "was the CEO" fact for the same period, not merged with the first, so the history holds the same term twice.

## What the date cases answer

- Graphiti orders facts by the date each fact started, not by upload (A, C). When each document carries its real date and Claude flags the clash, the result is correct, also for out-of-order arrival (C) and for an ending without successor (E).
- The weak points are around the rule:
  - **Dates taken from the document.** Present-tense text without a date takes the document's date, so "the later start date wins" becomes "the latest document wins" (B).
  - **Ties.** Equal start dates end nothing, leaving two current values (D). This is what happens when dates are unknown and the upload day is used.
  - **Detection.** A late document with an explicit earlier date was not flagged at all, leaving two current values (A).
- One run per case; Claude's answers can vary, so these show what can happen, not how often.
