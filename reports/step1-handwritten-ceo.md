# Step 1, handwritten-ceo: how the unmodified frameworks detect and settle conflicts

Methodology step 1 (Phase 2 document v6, Section 5.3):

| Input | Output |
|---|---|
| The chosen framework (Graphiti or Mem0) and the hand-written stream | A record of how the unmodified framework detects and settles conflicts |

- Dataset: `data/processed/handwritten-ceo/stream.json` (see NOTES.md, Datasets).
- Methods: every Graphiti and Mem0 baseline plus the MA-BMF methods, defined in `src/mabmf/methods.py`.
- Generated outputs:
  - `results/handwritten-ceo/record.md`: per document, what each method did. Built by `scripts/summarize_handwritten.py`.
  - `results/handwritten-ceo/metrics.md`: current-value and history accuracy. Built by `scripts/evaluate_handwritten.py`.

Baselines run the frameworks **unmodified**. Only their model providers are swapped (LLM, embedder, reranker), because neither framework has a built-in way to use a Claude subscription or a local embedder. Each edited method adds one documented change, so its effect can be compared with the baseline.

## The stream

The stream has 20 short dated documents about real companies and people. Each fact was checked in Wikidata on 2026-12-13 (CEO = P169 with start and end dates; place of birth = P19). Every document carries a label: the fact, the claimed value, the case it tests, and whether the claim was true on its publication date.

Cases covered:
- first value
- genuine change, with and without an explicit date
- confirmation
- outdated restatement
- wrong value
- closed past period arriving out of date order
- rapid changes within days
- change back to an earlier value
- a change after the LLM's training data (Apple, September 2026)
- two values at once (Musk as CEO of Tesla and SpaceX)
- a fact that never changes
- a statement with no date in the text

## Main results (from metrics.md)

| Method | Current value correct | History correct |
|---|---|---|
| graphiti-0.32.1-default | 21/21 | 20/21 |
| graphiti-0.32.1-edgetypes | 19/21 | 18/21 |
| mem0-1.0.11-graph | 18/21 | n/a (no dates) |
| mem0-1.0.11-graph-factprompt | 16/21 | n/a |
| mabmf-graphiti-E4-W1-t0.50 | 20/21 | 20/21 |

Mem0 2.2.1 and the Mem0 1.0.11 vector-only methods are not scored:
- Mem0 2.2.1 only adds memories; it never updates or deletes one.
- The 1.0.11 default prompt keeps only personal facts about the user.

Both kinds of Mem0 vector memory have no notion of a current value. These findings led to building MA-BMF on Graphiti (see NOTES.md, Decisions).

The first MA-BMF run (entity name in the mutability prompt, accepted-only counting) is kept as `results/handwritten-ceo/mabmf-graphiti-E4-W1-t0.50-entityprompt-accepted`. Its method is retired and is no longer in methods.py.

## Known limits of this setup

- **The two false claims never reach the belief step.** Graphiti matches E03 (outdated) to the closed Ballmer period, and its date check closes E08 (wrong). So the stream cannot test whether a belief keeps the old value against a false claim, and "accept every change" (threshold 0.25) scores best. This is why step 2 needed false claims that arrive later.
- **The methods differ partly by LLM variance.** Different decisions change what Graphiti's later prompts contain, so 8 to 12 of its 111 calls are fresh in most MA-BMF runs.
- **MA-BMF uses Graphiti's conflict detection unchanged** (component 3).
  - When Graphiti's LLM does not flag a different value of a declared fact, the claim is stored next to the accepted value and never judged. The record marks it as "different value, no conflict flagged".
  - One run with fresh LLM replies missed "Altman returns" and "Ternus is CEO" this way. Deferred; to revisit later.
- **The belief inputs cannot tell a false claim from a real change** until later documents arrive. E08 ("Pichai CEO of Microsoft") is rejected only because it is dated before a Nadella confirmation (Graphiti's date check).
- **The model can see today's date.** Claude Code adds a short environment block to each call that includes it. Both frameworks pass the document date explicitly, so the model sees both dates.
- **The LLM is Claude,** not the OpenAI models both frameworks were tuned on, so some extraction choices may differ from their published results.
- **Each method was run once.** LLM output is not fully deterministic, so a difference between two methods can be LLM variance. The cache makes a run repeatable, not representative; repeated runs are needed before reading differences as effects.
