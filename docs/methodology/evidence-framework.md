# The evidence framework for competing claims

[Results](../reports/conflict-resolution.md) · [Reproduction instructions](../../README.md)

## 1. What changes when claims disagree?

Suppose a record names Alice as CEO. How likely is she to remain CEO for another year? That is the [persistence question](../reports/wikidata-scores.md). Now a website names Bob. Alice might have left, the first record might have been wrong, or the website might be mistaken. Even if Alice left, someone else might have replaced her.

**Mutability estimates how often a value changes. Evidence tells us which candidate the available reports support.** We test whether combining these signals improves the answer we store.

## 2. How the resolver works

An **item** pairs an entity with a property, such as a recurring flight and its departure gate. A **snapshot** is one observation round. An update to a different flight or a different property cannot replace the stored gate for this item.

### Collect one vote per site

For each item, keep the latest value reported by each site. A new report replaces that site's earlier vote. A silent site retains its previous vote. Recompute the decision when a fresh report arrives for the item. Otherwise keep the stored answer.

For candidate $v$ at snapshot $t$, sum the weights of sites whose latest report supports $v$.

$$
E_t(v) = \sum_{s:\,v_s=v} 2^{-(t-t_s)/365}\,T_{s,p}
$$

Here $t_s$ is the snapshot of site $s$'s latest report for the item, and $p$ is the property. A fresh vote has weight 1 before trust weighting. The half-life is 365 **snapshots**, so even a vote 30 snapshots old retains about 94.5% of its original weight. Repeated reports by one site cannot accumulate votes. Sites sharing a feed can still repeat the same error.

### Optionally weight votes by past agreement

Evidence alone uses $T_{s,p}=1$. With trust enabled, a site that agreed with the resolver on $a$ of its $n$ earlier reports for this property receives

$$
T_{s,p} = \frac{a+1}{n+2}.
$$

A new site starts at 0.5. After deciding every item in a snapshot, update the counts using only fresh reports for items with a resolved answer. Skip abstentions. The resolver never sees reference values. Agreement can reward a widely shared mistake.

Both trust conditions use the same weights learned from the **trust-weighted answers without a persistence bonus**. This keeps a decision influenced by persistence from reinforcing itself through future trust updates.

### Decide and preserve earlier versions

Choose the unique highest score. If leaders tie, keep the previous answer if any site still supports it, even if it trails the tied leaders. If no site supports it, abstain. The revision experiments save each change of answer and its snapshot. If Alice is replaced by Bob and later returns, the history contains three versions. The earlier decision does not count as another source.

## 3. Where mutability enters

During the first ten snapshots, count changes between adjacent snapshots only when each has fresh reports and a unique vote winner. Freeze the estimates afterward. A change in the majority serves as a proxy for a change in the fact.

- **Property estimate.** Use the fraction $r$ of eligible transitions that changed across items with this property.
- **Individual estimate.** For an item with $k$ changes in $n$ eligible transitions, use $m=(k+5r)/(n+5)$. Without individual history this gives $r$. Without a property estimate, use evidence alone.

For an answer accepted $d$ snapshots ago, estimate persistence as $B=(1-m)^d$. Repeated agreement leaves its original acceptance time intact. The experiment compares three decision rules.

| Rule | What happens when a challenger leads? |
|---|---|
| Evidence alone | Accept the unique leader. |
| Hard rejection | Keep the stored answer while $1-B<0.25$, regardless of the challenger's lead. Otherwise apply the evidence rule. |
| Soft influence | Add $B$ to the stored candidate's score and decide again. Even with zero site support, the stored answer may win or tie for first on the bonus alone. |

The bonus is at most one unweighted vote. It can outweigh a single trust-discounted vote. These scores rank candidates. They are not calibrated probabilities of correctness.

### Worked example

Suppose Alice is stored and her estimated persistence is 0.90. The following scores are illustrative.

| Evidence for Alice | Evidence for Bob | Evidence alone | Hard rejection | Soft influence |
|---:|---:|---|---|---|
| 1.4 | 1.8 | Bob | Alice | Alice (2.3 vs 1.8) |
| 1.4 | 2.6 | Bob | Alice | Bob (2.6 vs 2.3) |

Only Bob's support changes. The hard rule blocks both updates because the estimated chance of change is 10%. The soft rule allows the larger lead to prevail. The evaluator checks the decision against the reference afterward.

## 4. How the original Phase 3 design became the benchmark

The [Stock and Flight results](../reports/conflict-resolution.md) cover the snapshot resolver above. The original design answered a broader question about which records were eligible to vote. The distinction matters when describing our contribution.

| Design decision | Original Phase 3 | Stock and Flight |
|---|---|---|
| What is preserved? | An append-only ledger of reports, corrections and withdrawals, separate from decisions | Latest vote per site and a history of accepted answers in revision experiments |
| When does a claim apply? | Explicit validity periods, with future starts and known ends respected. A report about a past CEO need not conflict with a current CEO. | Arrival snapshot and vote age. Explicit validity intervals are unavailable. |
| What counts as independent support? | G3 groups traceable copies by original assertion and caps the total weight per visible origin. | One latest vote per site, closer to G1. The datasets do not identify copy chains. |
| When can a challenger replace a value? | The G3/W1 candidate requires a unique challenger with a positive lead over a supported answer. | Compare evidence, hard rejection and soft influence. Evaluate trust separately. |

<details>
<summary>Original alternatives, rationale and source files</summary>

G0 counted eligible documents. G1 selected the latest applicable assertion per visible origin, cancelling incompatible simultaneous assertions. G2 counted distinct traceable original assertions. G3 scaled each origin's G2 weights so that their sum equalled the strongest weight in the group. For example, two weights of 1 and 0.5 become 2/3 and 1/3. This preserves both positions while limiting repetition. A disclosed correction removed the target and dependent copies from subsequent votes without erasing earlier decisions.

For open-ended observations, W0 used a 365-day expiry, W1 used exponential decay with a 365-day half-life and W2 combined both. In the simulated development replay, G3/W1 immediately adopted fewer outdated reports and fewer genuine successors than the latest eligible reference policy. That trade-off motivated testing how strongly to resist a proposed update. The simulation did not establish an optimal policy for the two datasets.

The release runs independently of the original implementation, archived at commit `e759463` on the phase3-evidence-resolution branch. With that history available locally, inspect the design and implementation with these commands.

```sh
git show e759463:docs/MA-BMF_Phase_3_4_Refined_Resolver_Methodology.md
git show e759463:docs/MA-BMF_Phase_3_5_Genuine_Change_and_False_Adoption_Analysis.md
git show e759463:experiments/phase3/resolver/ledger.py
git show e759463:experiments/phase3/resolver/policy.py
```

</details>

## 5. Where to check the claims

| Question | Code | Output |
|---|---|---|
| How does evidence compare with Latest, Majority, TruthFinder and CRH? | [Evidence](../../src/resolution/evidence.py) and [baselines](../../src/baselines) | [Eight-method comparison](../../results/resolution/baselines.csv) |
| Does persistence improve decisions? | [Resolver](../../src/resolution/revision.py) | [Paired differences](../../results/resolution/differences.csv) |
| Does it help after weighting sources by trust? | [Trust weights](../../src/resolution/trust.py) and [experiment](../../experiments/resolution/trust.py) | [Trust comparison](../../results/resolution/trust.csv) |
| Was the stored value already wrong, or did it become stale? | [Failure analysis](../../experiments/resolution/comparison.py) | [Loss counts](../../results/resolution/losses.csv) |
