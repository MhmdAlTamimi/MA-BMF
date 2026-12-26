# Step 2, development stream: first results and open decisions

Date: 2026-12-14. Dataset: wikidata-v1/dev (`data/processed/wikidata-v1/dev/stream.json`). Metrics: `results/wikidata-v1/dev/metrics.md`, produced by `scripts/evaluate_wikidata.py`. Each method was run once.

**Superseded** by `reports/step2-wikidata-synthetic-v2-dev.md` (this stream could not test the hypothesis; see that report). **Scoring note (2026-12-14):** this report was written before the "several values" category was fixed in the evaluation. Its "outdated" and "wrong" counts for Graphiti include answers that gave several values; the current `metrics.md` splits them (stock: 3 outdated, 18 wrong, 18 several; edge types: 3, 19, 17). Correct counts are unchanged.

## What was run

The dev stream has 308 template sentences ("X is the head of state of Y.") about 68 facts. They come from six Wikidata relations plus place of birth as a control. 25 of the facts change at least once between 2000 and 2025.

| Kind of document | Count | Correct when published? |
|---|---|---|
| First value of a fact | 66 | yes |
| Confirmation of the current value | 146 | yes |
| Genuine change | 68 | yes |
| Outdated restatement (old value repeated 1 month to 3 years after a change) | 16 | no |
| Wrong value (a value of the same relation that never held for this fact) | 12 | no |

Variants:

- **Graphiti, edge types:** Graphiti 0.32.1 with the seven relation types declared.
- **MA-BMF E4, W1, threshold 0.5:** the full v6 belief, on top of Graphiti with edge types.
- **Stock Graphiti:** Graphiti as shipped. The first attempt stopped at document 84 when the Claude usage limit was reached; it was re-run from the cached replies.

## Results

| | Stock Graphiti | Graphiti, edge types | MA-BMF E4, W1, t = 0.5 |
|---|---|---|---|
| Current value correct after each document | **269/308 (87.3%)** | **269/308 (87.3%)** | 193/308 (62.7%) |
| Answers that give an outdated value | 13 | 13 | 104 |
| Answers that give a wrong value | 26 | 26 | 7 |
| History correct (final record, asked at each document date) | 268/305 | 268/305 | 190/305 |
| Genuine changes accepted | 56/64 | 54/62 | 14/67 |
| Wrong values accepted | 9/12 | 10/12 | 3/12 |
| Outdated restatements accepted | 1/14 | 1/15 | 2/13 |
| Seconds per document | 7.8 | 10.3 | 1.2 (most LLM replies reused) |

"Accepted" means the document's claim became the system's single current value. Denominators differ between systems because only documents that challenge the system's current answer are counted.

Stock Graphiti and Graphiti with edge types have the same totals by coincidence: 20 documents get different answers, with errors on different documents. On these template sentences, stock Graphiti mostly chooses usable relation names by itself, but not consistently: IS_CEO_OF, CHAIRPERSON_OF next to IS_CHAIRPERSON_OF, and 4 edges named LEADS. Declaring the types removes that.

## What happens

**Graphiti, edge types.**
- It accepts almost every new value, so it follows real changes well (54/62).
- It also accepts most wrong values (10/12), for example "Kaunas is the capital of Yemen".
- It rejects outdated restatements (14/15), but not by deciding against them: the claim is merged into the existing edge for the old value, which is already closed, so nothing changes.
- In a few cases it keeps both the old and the new value as current. That is the detection miss we already saw in step 1.

**MA-BMF with weights W1.**
- It rejects most genuine changes: 14 of 67 accepted.
- Its beliefs are mostly between 0.15 and 0.5, and 83 of its 93 conflicts were in fact true changes. With weights W1 the belief is therefore set too low (Brier 0.37, ECE 0.50).
- After a rejected change, later confirmations of the new value also conflict with the stale accepted value, and 32 of 40 of those are rejected too. That is where the 104 outdated answers come from.
- Main reason for the low level: the refined mutability drops quickly.
  - Example: head of state goes from 0.60 (LLM estimate) to about 0.10–0.16 within the first few years of the stream.
  - The history is pooled over all facts of a kind, so after a few documents it covers 20–30 fact-years. With the blend constant of 5 years, the observed rate then gets about 80–90% of the weight.
  - The only changes counted in that rate are conflicts at their own belief, about 0.3 each, because none have been accepted yet.
  - Rejections therefore keep the observed rate low, and the low rate keeps beliefs low.

**The larger issue: the belief does not separate wrong claims from genuine changes.**

| Belief | AUC (0.5 = no separation) |
|---|---|
| When a conflict is first judged | 0.41 |
| After later recomputation | 0.49 |

The wrong values got beliefs between 0.27 and 0.78, inside the range of the genuine changes. This follows from the inputs v6 gives the belief: refined mutability, number of past changes, time since the last change, and time since the old value was last seen.
- None of them describes the new claim itself.
- In this stream a wrong value arrives on the same kind of fact, at a similar point in time, as a genuine change.
- Only "time since the old value was last seen" can lower the belief later, and only when the old value is confirmed again after the wrong claim. In dev that happened for 3 of the 10 false claims (two beliefs fell to 0.10–0.12).
- v6 already names the problem: "repeated incorrect observations cannot be discounted using source reliability because the proposal does not assume such a model".

Changing the weights can fix the level of the belief: the intercept, and how much the history counts against the LLM estimate. It cannot fix the separation. With tuned weights, MA-BMF would most likely end up close to "accept every change", which is what Graphiti with edge types already does.

## Decisions needed

1. **Weights and blend constant.** Tune them on dev, as planned (several sets as variants, fixed before test). Each MA-BMF rerun on dev takes about 6 minutes because the LLM replies are reused.
2. **Counting of past changes.** Keep "belief + stated" (decided earlier) and let the weights compensate, or change how the pooled history counts unresolved conflicts. Changing it is a method change.
3. **Separating wrong claims from changes.** Possible routes, each a change to v6's belief:
   - **Later repetitions as an input:** how many later documents repeat the new value versus the old value since the conflict. Genuine changes get confirmed later; one-off wrong values do not.
   - **Keep v6 as it is** and report the limit as a finding: the belief can rank facts by how often they change, but it cannot spot a wrong value.
   - Other ideas from the team.
4. **Data rates.** False claims are about 9% of dev documents (28 of 308), at the documented rates. The comparison on false claims rests on 12 wrong values and 16 outdated restatements.
