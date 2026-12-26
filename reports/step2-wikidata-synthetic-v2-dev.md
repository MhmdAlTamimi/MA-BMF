# Step 2, development stream, version 2: results

Date: 2026-12-14. Dataset: wikidata-synthetic-v2/dev (`data/processed/wikidata-synthetic-v2/dev/stream.json`). Metrics: `results/wikidata-synthetic-v2/dev/metrics.md`, produced by `scripts/evaluate_wikidata.py`. Each method was run once. The version-1 stream, results and report are `data/processed/wikidata-v1/`, `results/wikidata-v1/dev/` and `reports/step2-wikidata-v1-dev.md`.

## Why the stream was rebuilt

In version 1, MA-BMF's belief did not separate false claims from genuine changes (AUC 0.41). Even the LLM's mutability estimate pointed the wrong way (AUC 0.29). Two choices in the stream caused this:

- Half of each relation's facts had a change, so the few capitals in the stream were exactly the ones that changed.
- Wrong values were drawn per value period, so facts that change often also got more wrong values.

Together, these made the chance that a conflict is a genuine change about the same for every kind of fact. The proposal's hypothesis needs that chance to differ by kind of fact, so version 1 could not test it.

Version 2 (agreed 2026-12-14) changes three things:

- Facts are sampled at their natural change rate.
- Wrong values come with probability 0.05 per true document, so they depend on time, not on the number of changes.
- Confirmations are no longer capped per period.

Everything else is unchanged.

| Relation | Facts | Genuine changes | Outdated restatements | Wrong values | Share of the three that are genuine changes |
|---|---|---|---|---|---|
| Capital (P36) | 6 | 1 | 1 | 2 | 0.25 |
| Place of birth (P19, control) | 12 | 0 | 0 | 2 | 0.00 |
| CEO (P169) | 8 | 6 | 3 | 0 | 0.67 |
| Head of state (P35) | 7 | 13 | 7 | 0 | 0.65 |
| Head of government (P6) | 4 | 15 | 5 | 3 | 0.65 |
| Chairperson (P488) | 7 | 11 | 2 | 1 | 0.79 |
| Head coach (P286) | 11 | 15 | 3 | 2 | 0.75 |

The dev stream has 317 documents on 55 facts, 17 of which change. All labels were checked against the Wikidata timelines: 0 mismatches.

## Correction to the scoring

The category "several values given as current" could never be reached in `evaluate.py`. Such answers were counted as "wrong" or "outdated". This is now fixed. The number of correct answers is unchanged; only the error categories move. On version 1, Graphiti gave answers with more than one value on 17–18 documents (6–7 facts). The version-1 findings therefore understate missed conflicts.

## Results

| | Stock Graphiti | Graphiti, edge types | MA-BMF E4, W1, t = 0.5 |
|---|---|---|---|
| Current value correct after each document | **257/317 (81.1%)** | **257/317 (81.1%)** | 192/317 (60.6%) |
| Several values given as current | 37 | 40 | 0 |
| One wrong value | 15 | 12 | 0 |
| One outdated value | 8 | 8 | 123 |
| History correct | 254/315 | 254/315 | 188/315 |
| Genuine changes accepted | 41/47 | 37/44 | 9/61 |
| Wrong values accepted | 7/9 | 5/8 | 0/10 |
| Outdated restatements accepted | 0/17 | 0/17 | 1/13 |
| Seconds per document | 9.7 | 4.9 | 0.6 (LLM replies reused) |

The two Graphiti runs again have the same total by coincidence: 8 documents score differently.

## What happens

**Graphiti (both runs) has two failure modes. Neither is a wrong decision on a detected conflict.**

1. **An accepted wrong value cannot be undone.**
   - Example: after "Kolonia is the capital of Canada" (2000), every later document saying Ottawa is merged into the closed Ottawa edge. Graphiti answers Kolonia, and later Yogyakarta, until the end of the stream.
   - This is the same merge that makes Graphiti reject outdated restatements (0/17 accepted).
2. **Missed conflicts.** 40 answers on 7 facts list several values as current.
   - Example: on the International Association of Economic and Social Councils, Graphiti never ended any chairperson, and ends with 11 current chairs.
   - The chairperson relation produced only 1 conflict in the MA-BMF run, so most chair changes were never flagged.

**MA-BMF with W1 separates true from false conflicts, but its beliefs are set too low.**

| MA-BMF belief | AUC (0.5 = no separation) | v1 for comparison |
|---|---|---|
| When a conflict is first judged | 0.75 | 0.41 |
| After later recomputation (49 of 87 conflicts recomputed) | 0.87 | 0.49 |
| LLM mutability estimate alone | 0.65 | 0.29 |
| Refined mutability alone | 0.77 | 0.40 |

- **Most of the separation comes from mutability across kinds of fact.**
  - Wrong capitals and birthplaces got beliefs of 0.08–0.38. The lowest are the two wrong values on Canada's capital (0.08 and 0.30), and MA-BMF answered Ottawa throughout.
  - Within one relation, separation is weak. For head coach, mean belief is 0.32 for genuine changes and 0.28 for wrong values. That is the expected limit of inputs that describe the fact, not the claim.
- **Recomputation helps.** When the old value is confirmed again after a wrong claim, the belief falls (Moscow → Košice: 0.38 → 0.10). That is why the AUC rises from 0.75 to 0.87.
- **The level is still too low.**
  - Beliefs run from 0.08 to 0.61, so at threshold 0.5 MA-BMF accepts only 9 of 61 genuine changes. That accounts for the 123 outdated answers.
  - The cause is the same as in v1: refined mutability falls far below the LLM estimate (CEO 0.60 → 0.11, head coach 0.85 → 0.13, head of state 0.60 → 0.17). The observed rate gets most of the weight early, and it counts conflicts at their own low beliefs.
- **MA-BMF never lists several values as current,** because it keeps one accepted value per fact. A conflict Graphiti misses still never reaches MA-BMF, though: on the chairperson fact above, MA-BMF keeps the first chair, which is outdated.

**What threshold 0.25 would have given.** These numbers come from the stored first-judged beliefs, not a run; a run at 0.25 would also change the history the later beliefs use.

| | Genuine changes accepted | False claims accepted |
|---|---|---|
| MA-BMF beliefs at 0.25 | 67/80 | 4/7 (3/7 after recomputation) |
| Graphiti, edge types (its own decisions) | 37/44 | 5/8 |

The comparison on false claims rests on 7–10 wrong values, too few for a firm conclusion.

## Decisions needed

1. **Weights and blend constant** (v6 §5.3: fixed on dev). The separation is now there; the level is not. Several weight sets and blend constants, run as dev variants, would show how close MA-BMF gets to Graphiti on genuine changes while keeping the wrong values out. Each MA-BMF dev rerun takes a few minutes, because the LLM replies are reused.
2. **Counting of past changes.** The fall of refined mutability is driven by counting conflicts at their low beliefs. Keep "belief + stated" and let the weights compensate, or change the counting (a method change).
3. **Missed conflicts for declared facts** (deferred earlier). They now account for most of Graphiti's errors (40 answers), and they also leave MA-BMF with outdated values. Treating any different value of a declared single-valued fact as a conflict would be a change to component 3.
4. **Size of the false-claim sample.** Dev has 10 wrong values and 21 outdated restatements. A larger stream, or a higher wrong-value rate as a variant, would make the comparison on false claims firmer, at the cost of more Claude usage (about 1 hour per Graphiti run).
