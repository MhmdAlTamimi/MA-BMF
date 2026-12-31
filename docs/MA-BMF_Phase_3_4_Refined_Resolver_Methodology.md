# MA-BMF Phase 3.4 — Refined resolver methodology

The reference is the [Phase 3.3 resolver](MA-BMF_Phase_3_3_Resolver_Methodology.md). The [Phase 3.4 specification](MA-BMF_Phase_3_4_Experimental_Specification.md) defines the new comparisons. The [data dictionary](MA-BMF_Phase_3_Dataset_Data_Dictionary.md) remains the public contract.

## Input and state

The [engine](../experiments/phase3/resolver/engine.py) receives typed observations and disclosures in learning order, a query clock and the cached predicate index. The evaluator supplies no labels to this path. A slot has an append-only ledger, current metadata view, last served value, flag for any previous acceptance, and a pending loss-of-support cause. An accepted state supplies no independent support. Internal graph changes and decisions fail the evidence-type guard. A duplicate ID with identical payload is idempotent. A different payload under that ID fails.

The [ledger](../experiments/phase3/resolver/ledger.py) records external evidence and separates a voting exclusion from deletion. Amendments change the as-known view from their learning instant onward. Earlier decisions remain reproducible using the original prefix. The resolver sees only visible source and copy relations. Ground truth, simulated source skills, actual lineages and regimes enter the evaluator after all candidate traces are saved.

## I01 — Clock and validity

A min-heap holds distinct observable boundary times. A map from time to slots deduplicates wake-ups. At each input or scheduled read, drain all due boundaries in order and evaluate each slot at the boundary's own UTC timestamp. Then process observations in sequence order and disclosures after observations. The last state at the timestamp is served. An obsolete wake-up can repeat a decision. Its evidence is recomputed from the current ledger, so cancellation and supersession remain effective.

An explicit interval is active on $[a,b)$. A historical point does not supply current support. Ambiguous and month-precision records are withheld. Future claims activate at their stated start and age from that start. Current snapshots age from reference time, falling back to publication. Missing both excludes them by default. Full explicit continuing coverage overrides snapshot aging. A known end is binding even for a recently published claim.

The historical relevance window uses the next whole day for a fractional expiry. `M1_exact` tests the actual fractional instant. Explicit boundaries always use exact timestamps. Decay is reconsidered at public events and scheduled decision times. With only decaying observations all weights scale by the same factor between events. Rankings are invariant, and a positive raw lead cannot grow. The engine can skip redundant daily scans in that case. Mixed bounded and decaying support is checked at scheduled reads. No claim is made about exact continuous score-crossing times.

## I02 and I03 — Lineage and evidence units

A visible copy edge means pure derivation. Following the chain to a withdrawn ancestor excludes the dependent assertion. A withdrawal of a copied document leaves its root and other independent reports eligible. A correction supersedes its explicit target and disables dependent copies of that target. Retracting the correction does not revive the original. A late link affects only subsequent decisions. A cycle, unknown root or conflicting visible value, origin or reference is rejected. The current format cannot express partial quotation, independent verification inside a syndication, or a publisher's intent to withdraw only a document while affirming the underlying claim. These cases need richer metadata.

| Unit | Definition | Main limitation |
|---|---|---|
| G0 | One eligible document per contribution. Known withdrawn chains are still excluded. | Repetition can multiply a single source's influence. |
| G1 | Latest applicable assertion per visible origin. Equal-time incompatible statements from that group cancel. | Different observations of the same source can be discarded. |
| G2 | One position per traceable original assertion. Follow explicit links to the root. Distinct originals from a recurring origin remain distinct. | A missing link can split copies. A repeated publisher can dominate. |
| G3 | G2 with origin-level mass capped at the strongest active contribution. | The publisher or origin proxy can be inaccurate. The cap can suppress repeated accurate reports. |

For G1–G3, absent origin uses the publisher, then a shared anonymous group. The strict variant excludes unknown origins and the liberal variant counts each document. A visible origin can be used without a publisher. Masking hides both origin and copy links and retains the publisher. It changes only the evidence interpretation, keeping the same reports. A hidden dependence graph is unavailable to the policy. The G2 rule treats a root as an assertion unit, with no claim of statistical independence.

For G3 let $w_i$ be the pre-cap weight of a distinct root and $C_g$ the roots attributed to origin $g$. The contribution becomes $w_i\max_{j\in C_g}w_j/\sum_{j\in C_g}w_j$. Total group support equals its maximum original weight. This preserves the distribution of conflicting positions within a recurring source. A group with one report is unchanged.

## I08 — Weighting and margins

For age $a$ in days, the open-snapshot weights are W0 $1[a<365]$, W1 $2^{-a/H}$ and W2 $1[a<365]2^{-a/H}$. $H$ is normally 365 days. W1 here names the decay condition. The historical weighted sigmoid is identified separately as `w1`. The [policy](../experiments/phase3/resolver/policy.py) computes raw support $E_v$ as the sum of active weights. The tested leads are $E_v-E_u$, $(E_v-E_u)/(E_v+E_u)$ and $\ln(1+E_v)-\ln(1+E_u)$. A zero denominator returns zero. An integer one-vote lead and a strict positive lead coincide for unit evidence. A fractional threshold has different meaning under decay. No margin is interpreted as a probability.

The ranking is a context index. For binary high/low $q$ the adaptive half-life is $365\cdot 2^{1-2q}$, bounded by 182.5 and 730 days. The milder mapping halves the exponent. The threshold sensitivity uses $2+1-2q$ votes. These are separate tests. The supplied estimates do not identify the true transition process. The simulator's skill values remain evaluator-only. Inferring reliability from agreement can reward a coordinated error and feed a mistaken incumbent back into trust.

## I04 — Entry and replacement

A supported incumbent changes only for a unique strongest challenger with positive margin meeting the threshold. Ties retain the supported incumbent unless abstention is enabled. With no supported incumbent, tied leaders and empty evidence yield unknown.

D0 initializes from a unique positive leader. D1 requires two eligible positions for entry and re-entry. D2 permits first entry but requires the configured margin over the runner-up for subsequent unsupported entry. A lone candidate faces zero. D3 permits first entry but requires two positions thereafter. These checks retain their history across a silent empty period. For G2 the count is a number of distinct assertion positions. It can include repeated reports from the same publisher. Evidence loss can follow window expiry, a known end, withdrawal or a changed origin position. The original reason codes are preserved for comparison. The new path field distinguishes first acceptance, supported switch, re-entry, unresolved and unchanged states.

Discard removes future voting rights for an incoming eligible losing position. The underlying ledger survives. Reuse permits reconsideration under the same scope and provenance rules. Neither policy trusts a prior decision as testimony.

## I06 and I07 — Evaluation

Service integration uses the actual boundary instant. Fractional durations contribute to pooled service counts, conditional accuracy and delay measures. Each stratum must satisfy the known-duration identity $C+W+U=T_{known}$. The means of history-level fractions are computed separately.

The [metrics module](../experiments/phase3/resolver/metrics.py) retains the historical arrival-label measures and adds public reference, publication, arrival and learning truth comparisons. Unknown times are excluded from their individual denominators. The post-report decision is scored against truth at learning. The final served state at that timestamp is measured separately. Known-time fractions use piecewise-constant service, including subdaily boundary changes. The 90-day deadline is retained with 30, 60 and 180-day sensitivities. The daily dataset uses the last included day before a short episode ends. A transition without a report stays in the denominator. A first-report metric uses only episodes with a qualifying report. Recovery and detection durations include censoring and competing transitions as documented in the previous study.

The [analysis module](../experiments/phase3/refinement/analysis.py) computes paired block differences, illustrative loss rankings, grouped folds and nearest attained operating points. Dominance explicitly includes wrong duration, unresolved duration, correct duration, recall and both false-adoption rates. The three duration proportions sum to one. They describe a joint outcome. The privileged audit measures repeated underlying origins and assertions without influencing replay.
