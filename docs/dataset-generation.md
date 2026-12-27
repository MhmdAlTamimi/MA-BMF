# How the latest-wins comparison data were made

The [baseline report](../reports/baselines.md) uses two different sources. **191,670 conflicts** came from a fully simulated population. **95 conflicts** came from a smaller stream of generated reports based on Wikidata timelines. Both experiments supply value identifiers directly to the policies. Neither measures extraction, entity matching, or Graphiti's actual conflict detection. Latest-wins is a reference policy.

## A. Fully simulated population

[Generator](../scripts/phase3_data.py) · [Scoring](../scripts/phase3.py) · [Baseline run](../scripts/compare_baselines.py) · [Count audit and example export](../scripts/audit_synthetic.py)

### 1. Assign each fact a type and observation frequency

NumPy's default_rng with seed **908133** produced the fresh comparison. Each entity has one single-valued fact. Values are integer IDs local to that fact. No articles or person names were generated. The types are artificial rate groups, not assigned to specific Wikidata predicates.

| Annual group mutability M | 25% chance of observing a year | 85% chance of observing a year | Total |
| --- | ---: | ---: | ---: |
| 0% | 3,000 | 3,000 | 6,000 |
| 0.5% | 12,000 | 12,000 | 24,000 |
| 1% | 12,000 | 12,000 | 24,000 |
| 2% | 12,000 | 12,000 | 24,000 |
| 13% | 3,000 | 3,000 | 6,000 |
| 33% | 3,000 | 3,000 | 6,000 |
| Total | 45,000 | 45,000 | 90,000 |

We deliberately allocated 80% of entities to the three rare groups to obtain many true changes. This weighting does not estimate how common rare facts are in a deployment. The immutable control is separate.

### 2. Generate the hidden truth

Every entity starts with correct value 1 at year 0. Draw one permanent multiplier, either 0.5 or 1.5 with equal probability. The annual probability of transition for that entity is M times this multiplier. The policy gets M, never the multiplier. A 1% group thus has individual probabilities of 0.5% and 1.5%.

For years 1 through 30, draw one independent transition indicator per entity per year. At most one change can happen per year. On a transition, return to the immediately preceding true value with probability 12% if it exists. Otherwise assign a never-used true value, ID year + 1. Keep the current value if no transition occurs. This is a discrete annual process. The rule's Gamma–Poisson equation was not used to generate individual changes.

Independently sample whether each year will be observed using the group's 25% or 85% probability. The code draws this mask before the transition loop, but it does not affect transitions. Unobserved years can change the truth. A later report can therefore reveal a change well after it occurred.

### 3. Generate noisy reports separately from truth

The generator draws two potential reports for every year, including masked years, to keep the random sequence reproducible across scenarios. Only observed years reach the policies.

1. Each independent report gives the current true value with probability 92%. The 8% error probability is constant across fact types in this run.
2. If a report is wrong and a previous true value exists, use that value with probability 50%. Otherwise invent a value never true for this fact. If no previous value exists, every error is invented. The two fabricated IDs are 31 + 2 × year and 32 + 2 × year. Distinct independent fabrications cannot coincide.
3. Keep an earlier context report with probability 65%. When present, the final report copies it exactly with probability 30%, including errors. Otherwise the final report is the second independent draw. The base run exposes whether the earlier report was independent or copied. This is a supplied flag, not inferred provenance.
4. Only the final report requests replacement. The earlier report provides evidence. Without context the final report stands alone. The final claim's label is the equality of its ID and the hidden truth.

The 8% error probability is a **generator setting**. The training-free rule assumes 10% error when scoring. None of the generator probabilities were measured from a corpus of conflicting reports.

### 4. Form the two evaluations

**Fixed conflicts.** Start with value 1. Compare the final report with the most recent earlier observed year's verified truth. If they differ, record a conflict. A claim equal to current truth should be accepted. Every other candidate should be refused. After scoring, reveal that year's truth to the reference history, even when the report was wrong. Every policy gets the same next reference state. This is an idealized audit.

**Online memory.** Start each policy at value 1 and give it the same observed reports. It makes its own replacements, with no truth updates. Score whether its stored value equals truth after every observed year including matches. The number of actual challenges can differ by policy. In particular, a refusal can cause the next correct repetition to become a challenge.

### 5. Reconcile the counts

| Step | Observed count |
| --- | ---: |
| Entity-years (90,000 × 30) | 2,700,000 |
| Actual transitions, including those unseen | 108,172 |
| Transitions in unobserved years | 48,789 |
| Observed years with a final report | 1,485,247 |
| Of those, with an earlier report | 966,867 |
| Of those pairs, copied | 289,849 |
| Final reports matching the fixed incumbent | 1,293,577 |
| Final reports challenging the fixed incumbent | 191,670 |
| Correct challengers | 75,883 |
| Stale challengers | 10,511 |
| Invented challengers | 105,276 |

The conflict count equals 1,485,247 − 1,293,577. The final three rows sum to 191,670. The rare subset contains 115,366 conflicts, including 21,338 correct candidates. A transition does not necessarily produce a challenge. For example, 2,833 stale final reports matched the old reference even though the world had changed.

Latest accepts every competing value. Its fixed accuracy is therefore 75,883 / 191,670 = **39.59%**. Its online accuracy is the share of correct final reports, 1,366,627 / 1,485,247 = **92.01%**. The difference is driven by conditioning on conflict. The overall 8% error setting does not mean 8% of conflicting reports are errors.

### 6. Follow one actual generated fact

Entity 908133030000 belongs to M = 1%, observation probability 25%. Selected years below come from the exported trace. We selected examples with a hidden change and both true and false challenges to illustrate the mechanics.

| Year | Truth | Earlier report | Final report | Fixed incumbent before | Expected action |
| --- | --- | --- | --- | --- | --- |
| 9 | 1 | 49 | 1 | 1 | Match |
| 10 | 1 | 1 | 52 | 1 | Refuse invented 52 |
| 19 | 20 | Unobserved | Unobserved | 1 | No decision |
| 20 | 20 | 20 | 20 | 1 | Accept 20 |
| 25 | 20 | None | 20 | 20 | Match |

The action column is the evaluation target, not a model prediction. At year 10 the latest policy takes 52. It recovers on the next observed report in year 13. The reference audit stays at 1 until year 20.

## B. Wikidata-based stream

The [v2 builder](../scripts/build_wikidata_stream.py) uses Python random.Random seed 20261214 and the local 2026-12-14 Wikidata snapshot. This benchmark already existed in the project. Its 318 test documents are separate from the 90,000 simulated entities.

1. Take dated head coach, CEO, chairperson, head of government, head of state and capital records. Restrict large relations to the stored labeled sample. Require English labels and a start with at least year precision. Merge consecutive equal values, close missing ends at the next start, trim overlaps up to 31 days and reject incompatible timelines. Use periods intersecting the 2000–2025 window. The recorded histories can be incomplete.
2. Within each relation shuffle subjects, separate stable and changing histories, then alternate each group between development and test. Take complete histories in shuffled order until the per-relation document target is reached. The target is 300 documents per split, with 8% reserved for birthplace controls. Whole histories can overshoot it.
3. Generate the first report within 180 days of the first included period's start. Report subsequent changes within 30 days, bounded by each period. Draw confirmation counts from a Poisson distribution with mean 0.25 times the remaining years in the period and place them uniformly. Periods shorter than two days are skipped.
4. For later periods, attempt a stale report of the prior value with probability 30%, dated 30–1,095 days after the change. Check validity at publication and skip invalid cases, including actual returns. Independently attempt one wrong claim per true document with probability 5%, drawing a same-relation value never true for that subject. Place it uniformly from the day after the first true report through the day before the end of the last included period, when the date range permits.
5. Add birthplace controls for people with one recorded birthplace, with one to three correct mentions and a 5% wrong-claim draw per mention. Sort all claims by publication date, drop claims before initialization, and render simple sentence templates. The comparison uses the IDs and dates directly. No independent source context is supplied.
6. Test contains 63 first values, 160 confirmations, 57 genuine changes, 19 stale reports and 19 invented values. The latter three categories give 95 fixed conflicts. The fixed reference advances only on verified incoming claims here. The online replay scores all 318 reports. There are no genuine capital or birthplace changes in this split.

A third dataset, the 6,292 extra Wikidata timelines in the [Phase 3 transfer diagnostic](phase3-data.md), used annual July snapshots with simulated reporting errors. It is separate from both datasets above.

## Reproduce and interpret

Run from the repository root with the project environment.

```powershell
.venv/Scripts/python.exe scripts/audit_synthetic.py
.venv/Scripts/python.exe scripts/compare_baselines.py
```

The first command checks the reconstructed conflict identities, years and labels against the scoring code, then writes counts.csv and examples.csv under results/synthetic-audit. Add --all to the audit command to export every annual row, including unobserved years, to all.csv. The second command reproduces the policy tables. The earlier 191,124-conflict simulation used seed 608417. Stress runs reuse that earlier seed. The [Phase 3 data assessment](../reports/phase3-data.md) lists training, calibration and replication seeds.

**Limits on interpretation.** The generator gives informative group rates to the rule, holds the error probability constant across groups, supplies provenance and makes independent novel errors distinct. This favors mutability and agreement as signals. Initial memory is always correct. Yearly sampling misses rapid transitions. These are controlled conditions for testing mechanisms. Real deployment performance requires separately validated sources, conflicts and observation patterns.
