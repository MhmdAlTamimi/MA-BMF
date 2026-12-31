# MA-BMF Phase 3 — Independent Scientific and Methodological Investigation

**Research decision report · 31 December 2026 · Proposed for review by Mohammad and the professor**

## 1. Executive summary

**Make the current value of a single-valued fact the primary target.** A system can correctly replace an erroneous birthplace without a single world transition. Conversely, a government can change while a report naming the successor is false. Evaluate correction, genuine transition, and truth of the incoming value separately. Keep an explicit “unresolved” outcome. This changes the primary question in the original proposal and needs approval.

**Start with a transparent evidence rule.** Preserve source assertions and decision versions. Resolve temporal scope before counting support. Give each identifiable origin one active position per slot, compare all supported values, and use a strictly positive raw lead to change a supported incumbent. Give equal weight to applicable evidence in the reference rule. Honor explicit intervals and use a common finite freshness window for unbounded current reports. Withhold the current answer when support lapses. This is an auditable research control, with no claim of calibrated truth or optimal duration.

**Make mutability earn its place.** Test a bounded change in window length against that control. Test a change in the required lead and the combination separately. Keep the initial language-model estimate frozen. Use no historical refinement or additional uncertainty penalty in the first study. If the estimate adds no benefit against a common window, a simple predicate baseline and a smooth decay rule at comparable risk, omit it. A useful negative result would delimit when mutability helps.

Three findings change the research priorities.

- **Historical audit.** Of 61 genuine development changes, the original decision hook saw 44 and initially rejected 35 of those. Holding all other recorded terms fixed, replacing pooled mutability with the initial estimate raises the number above the cutoff from 9 to 43 of 44, but also admits three of seven wrong claims. These arithmetic checks cannot forecast an alternative trajectory.
- **Historical audit.** All nine initial acceptances also logged the displaced graph edge as an observation. Three later confirmations of the *new* value reversed the decision. Using the last actual report of the old value changes all three local calculations back across the cutoff. Separate graph maintenance from evidence before attributing failures to the sigmoid.
- **Design limit.** In v2 development no wrong or outdated report gets a later same-value report. Conversely, the proposed Phase 3.1 balanced bursts deliberately hide the difference between true and false repetitions. The first setting rewards a shortcut. The second tests an information limit. Add an experiment where independently fallible sources observe a changing world, including when they disagree or remain silent.

The strongest scientific alternative is a categorical continuous-time hidden Markov model with a fallible initial state and explicit reporting errors. Use it first as a model with **known synthetic parameters**. The available histories cannot establish its transition rates, reporting errors and dependence simultaneously. Whether this model would improve real ingestion remains open.

**Reading guide.** Sections 2–4 establish [what happened](#4-historical-experimental-findings-and-comparability-limitations). Sections 5–13 examine [why the alternatives differ](#5-fundamental-conceptual-problems). Sections 14–17 give the [proposed rule](#14-recommended-core-methodology), [dataset handoff](#16-dataset-design-requirements-for-codex) and [analysis plan](#17-evaluation-metrics-and-statistical-methodology). Sections 18–22 record risks, [decision history](#19-decision-history-and-justification-matrix) and [approval points](#22-open-questions-requiring-team-approval). Section 23 identifies the [publications](#23-verified-references). The report contains no new resolver, generated data, test-set tuning or new performance experiment.

## 2. Sources inspected and evidence limitations

### 2.1 Scope and provenance

GitHub branch resolutions matched the local Git objects. The analysis used the following snapshots, including the redesigned branch by Git object without changing the checkout.

| Source | What was checked | Evidentiary use |
|---|---|---|
| Supplied `Phase_1_2_Solution_Design_and_Methodology.docx` | Phase 1 problem, commitments, comparison and data choices. Phase 2 components 4–8, worked example, evaluation and limitations in sections 5–6 | Historical hypothesis and scope. The original commitments are hypotheses under review. |
| [phase2-experiments · 6a9192d](https://github.com/MhmdAlTamimi/MA-BMF/tree/6a9192dcf99b33cda48a2049cd08ea0a71adbe1b) | [Investigation](MA-BMF_Phase_3_Research_Investigation.md), [proposed protocol](MA-BMF_Phase_3_1_Experimental_Protocol.md), scoring, store, Graphiti policy, stream builder, evaluators, traces and exports | Primary historical artifacts. The earlier reports are interpretations and proposals. |
| [ma-bmf · faf8e12](https://github.com/MhmdAlTamimi/MA-BMF/tree/faf8e125fdc080a6694d370aae4c5d3b5900d6c0) | [First-version design](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/reports/ma-bmf-first-version.md), [decision history](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/reports/ma-bmf-questions-and-answers.md), rate, veto, restored relation and evaluation code | The full recorded run supersedes earlier notes about a pending run. |
| [main · 8b4ed78](https://github.com/MhmdAlTamimi/MA-BMF/tree/8b4ed787063841b3a8e0d9728dbc26b75ed00c2c) | README and ignore file | Setup only. |
| Primary papers, publisher records and an identified survey | Targeted search on evolution, source dependence, revision, monitoring, filtering, calibration and evaluation | External support for particular distinctions and methods. This is a targeted review, with no claim to exhaustive coverage or novelty. |

**Evidence convention.** “Verified” means checked against code or saved records. “Reported” identifies a statement taken from a design or account. “Published” refers to §23. “Deduction” follows under stated assumptions. Numerical scenarios outside historical tables are constructed calculations, with inputs given locally. “Proposed” identifies a choice for evaluation. Performance predictions are hypotheses. No synthetic observations were generated for this report.

### 2.2 Reproduction boundary

The two research branches have identical `results/` trees (Git tree `9d4fbbea849725aeb74bb89834afa13ffeb2f122`). A branch name cannot identify which evaluator produced a number.

1. Use [development stream and timelines](../data/processed/wikidata-synthetic-v2/dev/) and the [five run directories](../results/wikidata-synthetic-v2/dev/) named in §4. Read `run_info.json` and `trace.jsonl`. Verify episode order, publication and text against the 317 input rows. Use the variant metadata, `Truth` and `evaluate_run` from [the original evaluator](../scripts/evaluate_wikidata.py#L348-L420) for E4 and [the second evaluator](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/scripts/evaluate_wikidata.py#L337-L408) for the other four. Aggregate returned records in memory. No model call or database rerun is required to rescore these records. The current summary omits E4.
2. For initial judgments use each arrival's `mabmf.conflicts`, decoding string-valued `inputs` where necessary. For reversals use `mabmf.recomputed` and compare `previous` with `decision`. The final stored belief can differ from the first one. Check actual mentions against the source text, changed edges and recorded observations. Use both `mutability_cache.jsonl` files for the horizon check.
3. In [history-dev/conflicts.csv](../results/history-dev/conflicts.csv), `initial`, `candidate` and `sources` match on all 92 rows. In [phase3](../results/phase3/), for each of eight models, applying the sigmoid to the saved intercept plus the feature matrix times the coefficients in JSON order recovers the stored vector. Maximum absolute errors were $3.33\times10^{-16}$ for `base.npz` (191,108 × 12) and $2.22\times10^{-16}$ for `wikidata.npz` (7,763 × 12). This verifies numerical scoring only. The training-free archive has 191,124 rows, a difference of 16 requiring a row map.

**Unavailable or unverified.** The reachable scripts do not establish how those later features, fitted coefficients, 645 Phase 3 online aggregates, threshold selections and intervals were generated. The missing inputs include run commands, generator versions, seed lineage, splits, observation-level decisions and feature availability times. Obtain these from Mohammad before reusing the results. Historical test artifacts already exist. Neither old split is a fresh confirmation set.

The local edited HoH development stream contains 168 records marked HoH and 78 added by the team. Raw HoH parquet, the original live SQLite database and an ECT-QA end-to-end run were not located in the checked trees. The edited text stream is unsuitable as an independent source-lineage benchmark. No external record-by-record adjudication of Wikidata, replication of extraction calls, or validation of original source independence was performed. Missing evidence does not imply an adverse result.

## 3. Original research objective and previous approaches

Mutability-Aware Belief Maintenance for evolving retrieval-augmented generation (MA-BMF) was proposed to decide how a knowledge store should respond to a disagreement before a later query retrieves it. Phase 1 distinguished general changeability from belief in a particular change. Phase 2 proposed preserving alternatives, refining an LLM estimate, exposing a numerical belief and comparing decisions and eventual answers with Graphiti and Mem0. It explicitly left publisher authority outside scope. That was a reasonable starting simplification. It limits what repeated reports can establish.

### 3.1 Weighted sigmoid

The [original score](../src/mabmf/belief.py#L48-L165) uses a five-year estimate $m_0$. Let $T_f,T_p$ be elapsed years since first observation for the slot and summed over other slots with the same predicate. Let $n_f,n_p$ be credited changes, $T=T_f+T_p$, $c$ years since last accepted change or first observation, and $s$ years since the old value was seen. Time in logarithms is measured in units of one year. Negative elapsed inputs are clamped at zero. The recorded E4/W1 rule is

$$
m_{\rm obs}=1-\exp[-5(n_f+n_p)/T],\qquad
m=\frac{5m_0+Tm_{\rm obs}}{5+T},\qquad m(0)=m_0,
$$

$$
z=-3+5m+0.5\ln(1+n_f)+0.25\ln(1+c)+0.75\ln(1+s),\qquad
b=\frac1{1+e^{-z}}.
$$

It switches for $b\ge0.50$. The weights were chosen manually. The [store](../src/mabmf/store.py#L113-L176) gives a stated end unit credit, otherwise taking the maximum conflict belief away from a value, including rejected conflicts. Inferred endings of the incumbent are excluded from its own history. This is the recorded `belief_stated` mode. Treating it as simple accepted-only counting would misdiagnose this run. Keying endings by value UUID can merge separate tenures in A → B → A → C. Only the latest conflict for a slot remains live.

### 3.2 Simplified rule

The [revised score](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/src/mabmf/belief.py#L18-L31) starts from an annual estimate $p$ clipped to $[0,0.999]$. For $p>0$, let $N$ count accepted changes, $T$ be years since the first document, $\delta$ years since the last accepted change, and $k=1$ the prior strength in event units.

$$
\lambda_0=-\ln(1-p)/(1\ {\rm year}),\qquad
\widehat\lambda=\frac{k+N}{k/\lambda_0+T},\qquad
b=1-e^{-\widehat\lambda\delta}.
$$

The [policy](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/src/mabmf/graphiti_policy.py#L91-L154) sees a proposed graph replacement on a declared same-slot relation. At $b\ge0.25$ it permits the replacement. Otherwise it restores the prior edge and removes the proposed edge after the episode, allowing a repeat to be judged afresh. A decision trace survives. Accumulated structured challenger support does not. Confirmations do not reset the change clock.

**Deduction.** At $p=0$ the code returns zero, even for an erroneous initial value. With $N=0$ and $\delta=T$, the exponent magnitude tends to $k$, so the score tends to $1-e^{-1}=0.6321$ for any positive $p$ at $k=1$. Solving $T/(1/\lambda_0+T)=-\ln(0.75)$ gives 40.18 years for $p=0.01$. A tenfold change in source quality leaves this number unchanged.

### 3.3 What evolved

The earlier investigation proposed bounded mutability plus log support. Phase 3.1 chose a nonnegative threshold shift with a shared exponential half-life. The current discussion prefers changing eligibility windows and equal eligible weights. Each is a plausible response to excessive inertia. None has a controlled performance advantage established by the repository. The next study should distinguish evidence quality, persistence and willingness to switch.

## 4. Historical experimental findings and comparability limitations

### 4.1 Verified development outcomes

| Historical system and run directory | Genuine adopted /61 | Wrong /10 | Outdated /21 | Current correct /317 | Final correct /54 |
|---|---:|---:|---:|---:|---:|
| Graphiti `graphiti-0.32.1-default` | 43 | 7 | 0 | 257 | 46 |
| Graphiti `graphiti-0.32.1-edgetypes` | 41 | 5 | 0 | 257 | 46 |
| Original `mabmf-graphiti-E4-W1-t0.50` | 9 | 0 | 1 | 192 | 40 |
| Simplified `mabmf-graphiti-t0.25` | 37 | 3 | 0 | 255 | 47 |
| Corrected `mem0-1.0.11-graph` | 53 | 10 | 18 | 260 | 40 |

A [fixed clash](../scripts/evaluate_wikidata.py#L268-L345) is one of 92 stream-labeled genuine, wrong or outdated cases. Adoption means the answer set after ingestion is exactly the claimed singleton and the previous recorded answer for this slot was different. This can occur without a new hook judgment. Current correctness is read for the touched slot at its running latest publication date, using timeline-based canonicalization and normalized word matching. Final means each observed slot's last recorded snapshot. Neither is a simultaneous query of every slot at a common end date.

The original readout uses accepted-store records. Applying graph-only readout to its trace gives 166 correct, 151 multivalued answers and 153 answers differing from the store. The [corrected Mem0 reconstruction](https://github.com/MhmdAlTamimi/MA-BMF/blob/faf8e125fdc080a6694d370aae4c5d3b5900d6c0/scripts/evaluate_wikidata.py#L186-L199) restores previously invalidated relations on re-addition. This changes 241 to 260 correct and 3 to 18 stale adoptions. These are readout effects. Graphiti extraction, relation declarations, exact matches, graph history, different intercepts and thresholds, and conditional hooks preclude assigning the table differences to a mathematical formula. Cache reuse also limits latency comparisons.

| First judgment diagnostic | Original | Simplified |
|---|---:|---:|
| Genuine / confirmation / wrong / stale documents judged | 44 / 36 / 7 / 0 | 47 / 10 / 7 / 0 |
| True incoming value at that time | 80/87 | 57/64 |
| Mean recorded score | 0.3614 | 0.3460 |
| Mean squared probability error if interpreted as current truth | 0.3814 | 0.4257 |
| Genuine documents outside the hook | 17/61 | 14/61 |

Only 53 episode IDs overlap, and just 29 of those have identical recorded old and new value strings. Both samples have seven negatives. A confirmation can be a legitimate challenge to a wrong incumbent. The scores are far below the positive frequencies for this selected **current-truth** target. That says little about calibration for world transitions and cannot rank models on a common population.

### 4.2 Verified mechanism and local arithmetic checks

**Pooling.** All 87 initial scores had $m<m_0$. Means were 0.639425 initially and 0.166836 after refinement. Median pooled span was 55.41 fact-years, median weight on observed history 0.9172 and median share of span from other slots 0.7627. Seventy judgments had $n_f=0$. No observation in the recorded arrivals was classified as a past period. Elapsed spans grow through silence while numerator credits depend on previous model scores and capped per-value endings. The mean logit shift $5\overline{(m-m_0)}=-2.3629$ is large relative to the zero decision boundary.

Holding every other term and every selected row fixed, recompute $z'=z+5(m'-m)$ and count $z'\ge0$.

| Substitution in W1 only | Genuine /44 | Confirmations /36 | Wrong /7 |
|---|---:|---:|---:|
| Recorded pooled $m$ | 9 | 0 | 0 |
| Recalculate $m$ with $T_p=n_p=0$ | 32 | 17 | 3 |
| Use $m_0$ | 43 | 33 | 3 |

The last row keeps the other W1 terms, unlike legacy E1. The substitution demonstrates sensitivity and a specificity cost. Changing earlier acceptances would change later inputs and even which conflicts exist. These counts are **not alternative run totals**.

**Graph changes entered the observation history.** In the [original trace](../results/wikidata-synthetic-v2/dev/mabmf-graphiti-E4-W1-t0.50/trace.jsonl), lines match the numeric episode suffixes. In all nine initial acceptances, the old edge appears in the changed edges with an invalidation date. Its displaced name is absent from the incoming text, yet the old value is recorded as `different value, no conflict flagged`. The [episode handler](../src/mabmf/graphiti_policy.py#L230-L285) processes returned edges and [last_seen](../src/mabmf/store.py#L84-L88) excludes only past periods. There were 63 recomputations across 49 pairs, with seven reversals to accept and four back to the old value.

For each reversal back, replace only $s$ by $s_{\rm src}$, days since the latest actual same-slot report naming the old value through that row divided by 365.25. The adjusted logit is $z+0.75\ln[(1+s_{\rm src})/(1+s)]$.

| Trigger in original trace | Last source row naming old | Recorded → source age in years | Recorded → adjusted score |
|---|---|---:|---:|
| DEV0079, confirmation | DEV0060 | 0.687 → 2.390 | 0.4231 → 0.5531 |
| DEV0125, confirmation | DEV0017 | 0.621 → 12.444 | 0.2070 → 0.5605 |
| DEV0236, confirmation | DEV0137 | 0.950 → 7.548 | 0.3607 → 0.6309 |
| DEV0196, outdated report | DEV0196 | 0 → 0 | 0.1986 → 0.1986 |

In Moldova, DEV0120 names Nicolae Timofti alone. The trace also logs Petru Lucinschi. DEV0125 confirms Timofti but the system reverts to Lucinschi. In Aruba, DEV0196 actually repeats Mike Eman. Reconsideration of conflict 46 explains the single stale adoption despite zero stale first judgments. The first three threshold crossings isolate a specific bookkeeping mechanism. The fourth illustrates why a clean ledger alone cannot guarantee truth. A new sequential comparison must isolate the logging correction, refinement, candidate evidence, conflict gate and readout.

### 4.3 Verified data limitations

The [v2 generator](../scripts/build_wikidata_stream.py#L1-L55) cleans and merges Wikidata periods, infers some ends, cuts small overlaps and excludes other overlaps. It generates templated start reports, confirmations at 0.25 per year, potential stale restatements with probability 0.30 after a change and wrong insertions with probability 0.05 per true document, subject to eligibility. Wrong values are drawn outside the slot's true history. The result is a retrospective synthetic reference, including assumptions about precision and single-valuedness.

- The 317 rows cover 54 of 55 timeline slots. All first values are true by construction. There are 171 confirmations. Just 16 slots contribute all 61 genuine changes. Two stale-labeled rows, DEV0107 and DEV0267, fall in timeline gaps. Keep the historical denominators above. Exclude unknown truth from new truth-dependent metrics and report coverage. This leaves 315/317 supported checkpoints and 53/54 last-row targets because DEV0267 is the last row for its slot.
- Search strictly later stream rows by exact slot and value ID. A repeat exists for 36/61 genuine changes, 0/10 wrong and 0/21 stale. Only 28/61 have a true repeat before that tenure ends. Of the 61, four have one within 90 days and 13 within 365. The median lag among the 28 observed repeats is 458 days. This is a conditional description of generated reporting, unsuitable for estimating a population survival curve.
- Looking backward, **21/21 stale, 1/61 genuine and 0/10 wrong** repeat earlier same-slot, same-value text. The genuine return is DEV0100. A novelty rule can exploit a second shortcut and still fail on legitimate returns. Include observable prior tenures for both returns and stale claims.
- Publication is the stream clock. Independent arrival, reference, source identity, origin, coverage and asserted interval fields are absent. Retrospective labels and complete timelines are available to historical evaluation. [The common loader](../src/mabmf/common.py#L24-L49) also carries labels, making a separate resolver projection essential. Their presence in a record alone does not prove leakage into a historical score.

## 5. Fundamental conceptual problems

### 5.1 Four targets and a decision

Let $X_s(t)$ be the real value of slot $s$ at valid time $t$. Let $\mathcal F_l$ contain only reports and metadata available by knowledge time $l$. For current ingestion decisions set $t=l$ unless a historical query is explicitly requested. Let $u$ be the operational incumbent, $v$ the named challenger, $t_0$ a prior reference instant and $N(t_0,t]$ the true event count. Suppress the slot subscript below.

| Quantity | Question | What would establish it |
|---|---|---|
| $P(N(t_0,t]\ge1\mid\mathcal F_{l_0})$ | Did any transition occur after an anchor, as forecast there? | Transition process and horizon |
| $P(X(t)\ne X(t_0),X(t)=v\mid\mathcal F_l)$ | Did the endpoint change to this candidate? | Joint state history and reports |
| $P(X(t)=v\mid\mathcal F_l)$ | Is this value true now? | Prior state uncertainty, transitions and report likelihoods |
| $P(X(t_0)=X(t)=v,N=0,u\ne v\mid\mathcal F_l)$ | Would switching correct a stable mistaken incumbent? | Fallible initial belief, covered interval and current evidence |
| Action $a$ | Which value should be exposed, or should the system defer? | Estimated risk, application costs and an abstention policy |

A → B → A gives two events with identical endpoints. A claim true at reference but false at arrival can be historically accurate. A challenger false during an actual transition could be a third value C. A change in the accepted answer is an operational event. These distinctions extend the logical separation of revision and update [1] to a noisy observation process.

### 5.2 Why change propensity is insufficient

Let $C$ be any world change, $h=P(C)$, $R_v$ a particular report, and $\pi_v^-=P(X(t)=v\mid\mathcal F_{l^-})$. Suppress prefix conditioning. Total probability gives

$$
\pi_v^-=hP(X(t)=v\mid C)+(1-h)P(X(t)=v\mid\neg C).
$$

If $P(X(t)=v\mid\neg C)=0$, as with a certainly correct different incumbent at the anchor, this simplifies to $h\,g(v)$ for $g(v)=P(X(t)=v\mid C)$. The endpoint distribution $g$ can include returns. Substituting the first-jump destination law requires an additional assumption, such as at most one jump. Given a report likelihood $L_x=P(R_v\mid X(t)=x,\mathcal F_{l^-})$,

$$
P(X(t)=v\mid R_v,\mathcal F_{l^-})=\frac{L_v\pi_v^-}{\sum_x L_x\pi_x^-}.
$$

The likelihood may need to include **who chose to report**, delay, reference time and the conflict-selection mechanism. A report about a past state requires a likelihood for that state. Conditioning on a conflict-only sample changes base rates. An annual change probability cannot be used as the fraction of conflicts that are genuine.

**Constructed check.** Even $h=0.8$ spread uniformly over 20 alternative destinations gives $\pi_v^-=0.04$. A likelihood ratio of 4 against the prior-weighted alternatives yields $0.16/(0.16+0.96)=0.143$. Conversely, an immutable slot with initial mass 0.1 on the true alternative reaches $9.9/(9.9+0.9)=0.917$ with a likelihood ratio of 99. A structural zero for changes permits correction if the initial distribution is fallible. If only two states exist, the incumbent was certainly correct, there is at most one transition and the report is uninformative, change probability and candidate probability can coincide. This restrictive exception explains the appeal of the simplified rule.

### 5.3 What disagreement identifies

For two conditionally independent binary reads with symmetric error $\epsilon$, let $d$ be the probability their true endpoints differ. Set $a=2\epsilon(1-\epsilon)$. The reports disagree with probability

$$
D=(1-d)a+d(1-a)=a+(1-2a)d.
$$

$D=0.18$ is compatible with a stable world and $\epsilon=0.1$, or error-free observations and $d=0.18$. With known error below 0.5, independent timing and adequate sampling, $d=(D-a)/(1-2a)$ is identifiable in this model. As $\epsilon$ approaches 0.5 the denominator vanishes. Unknown copying and informative timing add ambiguity. Even exact $d$ misses returns. Thus disagreement can update an explicit measurement model. Counting disagreements as transitions silently assumes away the hardest part of the problem.

## 6. Evidence aggregation investigation

### 6.1 What each margin assumes

Let $E_v,E_u\ge0$ denote active support measured in origin votes, $D=E_v-E_u$, $R=E_v/E_u$, $S=E_v/(E_v+E_u)$ and $M=\ln[(1+E_v)/(1+E_u)]$. The unit pseudocount in $M$ has the scale of one vote. These are **decision statistics**. A ratio with zero denominator is undefined, and both-zero evidence requires an explicit unknown outcome.

| Challenger vs incumbent | Raw lead $D$ | Ratio $R$ | Pair share $S$ | Smoothed log margin $M$ |
|---|---:|---:|---:|---:|
| 3 vs 1 | 2 | 3.00 | 0.7500 | 0.6931 |
| 12 vs 10 | 2 | 1.20 | 0.5455 | 0.1671 |
| 102 vs 100 | 2 | 1.02 | 0.5050 | 0.0196 |

Raw lead treats an additional comparable independent report as a fixed increment. A relative margin is useful if the process governing errors scales with total volume, or the target is a reporting share. $S$ and $R$ encode the same ordering where defined. Normalizing over only the top two hides a third candidate. Normalizing over all candidates lets irrelevant entries affect the threshold. Neither normalization identifies source accuracy.

For $f(E)=\ln(1+E)$, $f'=1/(1+E)$ and $f''=-1/(1+E)^2$. Compression dampens incremental volume. It neither identifies copies nor changes who ranks first. For a positive threshold $\tau$,

$$
M>\tau\ \Longleftrightarrow\ D>(e^\tau-1)(1+E_u).
$$

At $\tau=0.25$, 100 incumbent votes require at least 129 challenger votes compared with 101 for a one-vote lead. Even raw counting locks in a historically popular incumbent if obsolete votes never expire. If 100 obsolete observations are inapplicable, the meaningful comparison may instead be two current reports against none. Eligibility and provenance address that problem directly. Arbitrary rescaling of fractional weights changes $M$ because the pseudocount stays fixed.

### 6.2 When raw differences have a likelihood interpretation

For exhaustive binary alternatives, suppose queried sources report once about the same state, conditionally independently, with known symmetric accuracy $r_g$. Let $y_g$ be $+1$ for $v$ and $-1$ for $u$. Multiplying likelihood ratios gives

$$
\ln\frac{P(v\mid R)}{P(u\mid R)}
=\ln\frac{\pi_v^-}{\pi_u^-}+\sum_g y_g\ln\frac{r_g}{1-r_g}.
$$

At common $r=0.8$ and equal prior odds, all three rows imply odds $4^2=16$ and model probability $16/17$. A sigmoid is exactly the inverse log-odds map here. A nearly even 202-report split would also invite a **model check** under independent 80%-accurate reporting. If skill is uncertain, the large split can reduce confidence in the assumed reliability. For example with equal prior weight on $r=0.5$ and $0.8$, equal state odds and $m,n$ votes, compare $0.5^{m+n}+0.8^m0.2^n$ with $0.5^{m+n}+0.2^m0.8^n$. Dividing the first quantity by the sum of both gives model probabilities of 0.7053, 0.5068 and approximately 0.5000 in the table’s order. The same unknown skill is shared by all reports in this example. Near an even split the uninformative component increasingly dominates. A relative discount can have a rationale without making the log margin a likelihood.

- One 99%-accurate source favoring $v$ versus ten independent 55%-accurate sources favoring $u$ gives odds $99/(0.55/0.45)^{10}=13.31$, or about 0.930 for $v$. Majority voting fails. Reliability must be assessed for the relevant predicate, time and claim type. At $r=0.5$ a report contributes zero. At known $r<0.5$ the sign reverses in this binary model. Infinite weights at 0 or 1 demand certainty that ordinary provenance cannot provide.
- With $\pi_v^-=0.05$ and $r=0.8$, one report yields $4/23=0.174$. Three independent reports yield $64/83=0.771$. Three verbatim copies of one origin convey one factual draw if copying depends only on the original report. If a publisher independently checks before reprinting, that check needs its own evidence.
- Three independent 80%-accurate sources can all err with probability $0.2^3=0.008$ given the other state. If all three depend on one mistaken upstream observation, that probability can be 0.2. If a common-error branch occurs with probability $\rho$ and otherwise reports are independent, unanimous error has probability $\rho(0.2)+(1-\rho)0.008$. At $\rho=0.5$ it is 0.104. Hidden coordination can sustain a false majority indefinitely.

For $K$ mutually exclusive candidates use an emission matrix $C_g(y\mid x)$ over reported labels conditional on true state $x$. Each group adds $\ln[C_g(y\mid v)/C_g(y\mid u)]$. With symmetric uniform errors over $K-1$ alternatives, a report of a third value contributes zero to this pairwise ratio but increases that third state's relative mass. An explicit denial of A cannot be awarded as a full vote to each of B and C. Quarantine unsupported claim types in the minimal study. An absent report is neutral only when its absence is uninformative.

### 6.3 Recommendation under missing reliability

Use a single active position per observable origin and raw support as the equal-skill reference. Count only affirmative assertions of the same time-scoped slot. Comparing candidates already incorporates opposition. Subtracting the same opponents again adds no independent evidence. The earlier protocol's maximum **per origin per value** can let one source support incompatible values at once. Resolve supersession and flag unresolved within-origin contradictions (§14). Treat distinct publishers as imperfect proxies.

Repeat the comparison under documented origin grouping, masked lineage and plausible coarser merges. A flip under plausible grouping is a useful sensitivity flag. Source IDs cannot rule out coordinated fabrication. Use audited likelihoods only if independently available. A large quality-stratified loss to a reliability-aware method with realistically available data would falsify the adequacy of equal voting. A gain only with hidden simulator accuracy shows the potential value of extra information.

## 7. Temporal relevance investigation

### 7.1 Two time axes and the report clocks

Use valid time and transaction time [2,3]. Record the clocks separately, even if several coincide in an early prototype.

| Time | Meaning | Online use |
|---|---|---|
| World transition $\theta$ | Instant the underlying value changed, possibly known only within a range | Evaluator-only unless independently disclosed by then. A reported event date is still an assertion. |
| Assertion/reference $r_i$ | When the document says it observed or describes the value | Anchor for a snapshot's relevance. Distinguish “in 2018” from “since 2018”. |
| Claimed validity $[a_i,b_i)$ | Period the source asserts the value holds | Start inclusive, end exclusive. Null means unspecified. Record precision and provenance. |
| Publication $p_i$ | When the document was issued | Proxy for a clearly current assertion if reference is missing. Preserve original issue time on reprints. |
| Arrival $d_i$ | When the document entered ingestion | Earliest possible availability. Preserve a deterministic order for ties. |
| Knowledge/transaction $l_i$ | When this version of the parsed assertion became usable | Actual inclusion gate. Later corrections and provenance discoveries get new versions. Use $l_i=d_i$ only under explicitly instantaneous processing. |
| Target $t$ | World instant asked about | Current read at $t=l$ or historical read as of a stated knowledge cutoff. |

**Proposed precedence.** First restrict to $l_i\le l$. Quarantine malformed bounds, impossible clock combinations and unresolved slot ambiguity. Treat date precision explicitly. If a coarse boundary could include or exclude $t$, record indeterminacy and exclude it from the strict view. An explicit historical point supplies no direct vote for a later current state. A known future start is pending. A known end excludes that assertion at and after the end. Simultaneously applicable claims from different origins compete. One asserted end does not globally invalidate every other report.

- A 2026 article recounting a 2018 CEO goes to the historical ledger. A 2026 confirmation that someone has held office **since** 2018 has a 2026 observation anchor. A tenure start alone is a poor confirmation date.
- A delayed 2024 report ingested in 2026 ages from 2024. If it explicitly covers 2026, test that coverage directly. Do not let delivery refresh it. A report learned late can revise what is now believed about 2024 while preserving what was known then.
- A planned July appointment announced in March is pending. A definite effective-date assertion may activate in July if still valid and unrevoked. A conditional plan requires confirmation. An explicit correction can supersede its own earlier assertion for the stated period. It cannot erase independent origins.
- If scope is current and reference missing, use original publication with a flag. If both are missing, or scope is ambiguous, withhold direct support in the strict arm. Compare to a flagged arrival fallback as a sensitivity. Otherwise delayed undated reports can dominate. Report coverage lost by this choice.

### 7.2 Eligibility before age weighting

For an eligible **open-ended current observation**, let age $a=t-r_i\ge0$ be in days, using the declared fallback above. $W,H>0$ are days. For an explicit finite interval claiming continuous coverage through $t$, the reference rule assigns unit weight inside the interval. In all arms a known invalid period receives zero. Bare assertions with only a start and no end are open-ended, unless the source explicitly establishes durable coverage under a separately approved rule. Mere absence of an end is insufficient.

| Strategy after scope checks | Weight for open current reports | Rationale and main failure |
|---|---|---|
| A. Fixed equal window | $\mathbf1\{a<W_0\}$ | Transparent retention limit. Drops many reports at once near a boundary. |
| B. Adaptive equal window | $\mathbf1\{a<W(q)\}$ | Different persistence by predicate. Wrong ranking can erase reliable evidence fastest. |
| C. Continuous decay | $2^{-a/H}$ | Smooth contribution and no abrupt cutoff. A lone stale report can remain the winner indefinitely without an absolute support floor. |
| D. Window plus decay | $\mathbf1\{a<W(q)\}2^{-a/H}$ | Useful for a separate retention cap and graded relevance. Two age discounts may be indistinguishable from a single shorter horizon. |
| E. Validity only | Unit support while applicable, no age discount for unspecified end | Strong when coverage is explicit. Unbounded snapshots can accumulate past truth forever. |
| F. State tracking | Update at reference time and propagate transition probabilities | Preserves indirect information and returns. Requires credible dynamics and report models. |

A past point can inform a past state and thereby predict a future one. Its direct current vote is zero in the simple rule. A state filter can propagate the evidence once through a transition kernel. In a symmetric two-state chain with switch rate $\lambda$ per year, a certain past A implies $P(A\text{ now})=(1+e^{-2\lambda a})/2$ for age in years, including returns. The probability of **no jump** is $e^{-\lambda a}$. Neither expression is a universal multiplier on the number of reports. Independent reports of the same past state share the intervening world path.

**Equal versus smooth.** Ten accurate confirmations at age 366 days vanish with $W=365$. With $H=365$ their combined support is about 4.99. One fresh false report can win under the window and lose under decay. Reverse truth and decay can prolong the wrong state. A recently published but explicitly expired report loses under both. Equal weights make sense for a common valid interval and exchangeable quality. Decay represents declining relevance when continuing validity is uncertain. If a model already propagates state survival, discounting those same reports again requires another reason, such as measured degradation of date precision.

### 7.3 What a hazard can justify

For a nonnegative duration hazard $\lambda(z)$ per year at tenure $z$, over an additional $\Delta$ years conditional survival is

$$
S(\Delta\mid z)=\exp\left[-\int_z^{z+\Delta}\lambda(u)\,du\right].
$$

Assume a constant hazard, an accurate estimate $p_h$ of at least one transition over $h$ years, and a chosen minimum no-transition survival $c\in(0,1)$. Then $\lambda=-\ln(1-p_h)/h$ and the age at which survival reaches $c$ is

$$
W_c=h\,\frac{\ln c}{\ln(1-p_h)}.
$$

This has years as units. A hard cutoff is an additional decision approximation. At $h=1,c=0.5$, $p_h=0.01,0.13,0.33$ imply 68.97, 4.98 and 1.73 years. As $p_h\to0$ the window diverges, and as $p_h\to1$ it collapses. Scheduled elections, duration dependence, calendar effects and uncertain initial tenure violate the constant-hazard interpretation. A linear map from probability to days is at best a local approximation or a bounded engineering choice. With uncertain rates use the mixture $E[e^{-\lambda a}]$, which by convexity is at least $e^{-E[\lambda]a}$. A point-rate plug-in can overstate expiry.

Immutability of a real attribute does not make its first report infallible. A verified enduring record can remain useful indefinitely, subject to corrections and identity checks. A large pile of unverified birthplace claims should have no automatic perpetual veto. When support lapses, keep a dated last-known value for historical queries, expose **unknown** for current retrieval, and evaluate the coverage cost. Recompute eligibility at visible boundaries and query times even without new documents. Report switches caused purely by expiry separately. Do not change a window retrospectively when a cache changes.

## 8. Mutability and decision-threshold investigation

### 8.1 The LLM signal is predicate-level

Both caches have seven predicate responses. They vary by relation, with no within-relation fact-specific evidence. The annual scores for capital, birthplace, head of state, CEO, chairperson, head of government and coach are respectively 0.01, 0.01, 0.12, 0.13, 0.22, 0.25 and 0.33. Five-year scores are 0.02, 0.02, 0.60, 0.60, 0.65, 0.72 and 0.85. Under a single constant hazard the head-of-state estimates would satisfy $1-0.88^5=0.4723$ instead of 0.60. The birthplace explanations explicitly include record corrections or renaming. **The elicitation mixes targets.** The mismatch challenges interchangeability, without establishing which forecast is better.

Freeze predicate descriptions, prompt, date, model label, responses, cache digest and horizon. Use the annual ordering as an exploratory covariate. Compare with a simple expert ordering, a training-only predicate estimate where available, equal values, shuffled values and reversed ordering. No name, candidate, future history or incident label should enter the prompt. To claim a rate later, elicit a fixed-horizon physical change excluding corrections, evaluate future covered windows anchored independently of conflicts, and check reliability and discrimination against simple rates on disjoint groups. Six changing-capable relations cannot establish transfer to unseen types.

### 8.2 Why the earlier threshold can behave like a window

Phase 3.1 Formulation B uses $M>\tau_0+\alpha(1-2q)$ with $0\le\alpha\le\tau_0$ and $q=\operatorname{clip}((p-0.01)/0.32,0,1)$. This rescales 0.33 to the upper extreme. It is an index. An additive version with intercept $-\tau_0$ is identical. Dropping the intercept allows a negative lead to win when $q>0.5$. A generic volatility index supplies no candidate-specific reason to do that.

**Deduction.** Consider one fresh challenger and one incumbent report aged $a$ days with common half-life $H$. Then $M=\ln[2/(1+2^{-a/H})]$. For $0\le\tau<\ln 2$,

$$
M>\tau\quad\Longleftrightarrow\quad a>-H\log_2(2e^{-\tau}-1).
$$

For $\tau=0.15,0.25,0.35$ this is approximately $0.471H,0.843H,1.289H$. For $\tau\ge\ln2$ no finite gap suffices. In these sparse cases the threshold shift **already implements a gap cutoff**. At zero delay and with one equally weighted challenger, an incumbent-expiry rule can produce the same switch boundary up to tie and initialization conventions. Richer histories, explicit intervals, multiple candidates and lagged reports break the equivalence. Measuring only sparse pairs cannot identify which interpretation matters.

### 8.3 Four configurations with observable differences

Use letters below for the **new factorial study**. The earlier protocol's A/B/C names referred to different equations. Predeclare a neutral index $q=0.5$ and ordinal low/high values 0 and 1. For the proposed primary comparison assign low to P36, P35 and P169, high to P488, P6 and P286, the bottom and top three annual scores among changing-capable predicates. Treat the immutable correction control separately at low $q$. These groups are experimental encodings.

Let $W_0$ be a common duration, $\gamma\ge0$ a dimensionless log scaling, and $k_0$ an integer lead in votes. Define

$$
W(q)=W_0\exp[\gamma(1-2q)],\qquad
k(q)=\max\{1,k_0+1-2q\}.
$$

Use the three discrete $q$ values above. Require the winning lead to be **at least** $k$. At $W_0=365$ days, $\gamma=\ln 2$, $k_0=2$, low/high windows are 730 and 182.5 days and leads are 3 and 1. These are test scales, not learned lifetimes. Specify the timestamp precision in advance.

| Configuration | Window | Lead | What it changes |
|---|---|---|---|
| Control | $W_0$ | $k_0$ | Neither mechanism uses mutability |
| A | $W(q)$ | $k_0$ | Which snapshots still compete |
| B | $W_0$ | $k(q)$ | How much contrary support is required while the incumbent has evidence |
| C | $W(q)$ | $k(q)$ | Both, including interaction |

For the basic reference include $k_0=1$ (strict raw lead). For the factorial comparison center at 2 to allow movement both ways. A fractional threshold grid entirely inside $[0,1)$ with a strict raw comparison produces **identical decisions** on integer leads. Report which histories actually change eligibility, margins or actions. Use balanced random reassignments that preserve the distribution and pairing of window lengths and lead requirements independently of predicate. Include a common global duration and lead as a separate control.

At high $q$, one 250-day-old U and one fresh V tie under the annual window. Under A the old support disappears and V can initialize. B alone still sees a tie. With two fresh V against one fresh U, B permits a switch and A at $k_0=2$ does not. Shortening a common window can also eliminate a challenger's earlier reports. The sign of the effect is not predetermined. C can change both the support and the requirement. For instance, three V against two U yield a lead of one. If one U ages out, the lead becomes two. For a center of three and high-$q$ lead of two only the combined change would suffice.

**Assessment.** A is the most interpretable *first mutability hypothesis* because persistence is a plausible world-process link. A fixed window is the preferred starting control. B can be better when relevance is explicit but a reliable prior changes the odds of a contested transition. C deserves adoption only if two effects are independently justified or demonstrate stable incremental value. For a performance measure $J$ where higher values are better, estimate $J_C-J_A-J_B+J_0$ with paired uncertainty. This interaction alone cannot prove prior double-counting. A model that propagates volatility through prediction and then multiplies by the same prior odds again squares that factor. For odds $1:4$ and likelihood ratio 4, the correct posterior is 0.5, the duplicated-prior result 0.2. A distinct application cost or independently measured report-age error can enter separately.

### 8.4 When a weaker challenger is rational

With a genuine model posterior $\pi$, choose $a$ minimizing $\sum_x L(a,x)\pi_x$. Under a unit loss for a wrong value and additional switching cost $c_s\ge0$, moving from $u$ to $v$ requires $\pi_v-\pi_u>c_s$. Also compare with an abstention cost $c_a$. A strictly positive evidence lead follows under equal priors, independent binary reports of common symmetric accuracy above chance and symmetric loss if ties retain the incumbent. Under unknown quality it is a conservative convention.

In an exhaustive binary problem with false-switch cost $C_F$, missed-update cost $C_M$ and zero correct costs, switch if $\pi_v>C_F/(C_F+C_M)$ for positive costs. A challenger with posterior 0.35 wins at $C_F=1,C_M=3$ because the threshold is 0.25. A challenger with fewer reports can also win on source quality (§6). In a many-state setting compare all actions, including the possibility that neither named value is correct. Caller costs and the probability of a transition are different quantities. These one-step decisions [16] need a future-value term if actions affect later observations, review availability or switching costs.

## 9. Historical refinement and belief revision

### 9.1 Why the original refinement should stay off

A short local history can inherit decades of unrelated elapsed time (§4). Proportional pooling assumes exchangeable hazards and comparable ascertainment across slots. A belief-weighted pseudo-event is computed from some of the same features it is supposed to improve. Feeding accepted changes back into future change probability is still more restrictive. Neither route measures how often the world was observed. The count also enters W1 separately. Correlated inputs can be useful in a trained predictor, but an untested set of positive coefficients supplies no protection against counting the same signal repeatedly.

Maintain separate quantities for **verified transitions per covered year**, **reports per unit time**, **disagreements per comparable report pair**, and **policy changes per decision**. A lack of reports is evidence for stability only under a tested observation process. For example if every event is independently detected with probability $d$, thinning a Poisson process yields observed rate $d\lambda$. Observing 0.2 events per year fits both $(d,\lambda)=(1,0.2)$ and $(0.2,1)$. With unknown detection, even very long follow-up need not identify $\lambda$.

### 9.2 Conditional estimators and their evidence requirements

| Available historical evidence | Defensible model | Failure if the requirement is ignored |
|---|---|---|
| Fully audited event counts $N$ over covered time $T$ | Poisson rate with partial pooling by comparable predicate and exposure | Raw time since first mention counts unmonitored gaps as evidence. |
| Audited indicator of any event in each disjoint interval of length $\Delta_j$ | Bernoulli probability $1-e^{-\lambda\Delta_j}$ under homogeneous Poisson events | Unequal gaps treated as identical trials distort rates. Equal endpoints can hide returns. |
| Verified states only at irregular visits | Continuous-time multi-state likelihood using transition probabilities between visits [11] | Endpoints and true counts differ. Triggered visits need a visit model. |
| Known event-time intervals and censoring | Survival likelihood with conditional exposure, time-varying or hierarchical hazards | Ignoring left truncation, incomplete coverage or informative censoring creates biased tenure. |
| Noisy reports alone | Latent state and emission model only with informative anchors, repeated overlap and identifiable restrictions | Source error, copied mistakes, instability and wrong initialization can explain identical observations. |

For fully observed Poisson counts assume $\lambda\sim\mathrm{Gamma}(\alpha,\beta)$ with positive shape and **rate** parameter $\beta$ in years. Multiplying the prior kernel by $\lambda^N e^{-T\lambda}$ gives shape $\alpha+N$ and rate $\beta+T$. Integrating the no-event probability for a **future, disjoint** interval $\Delta$ gives

$$
P(N_{\rm future}\ge1\mid N,T)=1-\left(\frac{\beta+T}{\beta+T+\Delta}\right)^{\alpha+N}.
$$

At $\alpha=1,\beta=4$ years, $N=0,T=1,\Delta=1$ year this is $1/6$, versus $1-e^{-0.2}=0.1813$ from the posterior mean rate. To match a genuinely calibrated prior-predictive $p_h$, solve $\beta=h/[(1-p_h)^{-1/\alpha}-1]$. Setting the prior mean instead to $-\ln(1-p_h)/h$ matches a fixed-rate calculation. Reusing the elapsed interval as both verified no-event exposure and an interval containing unknown changes is incoherent without a detection model.

With a failure known only in $(L,R]$, the contribution is $S(L)-S(R)$, and for right censoring at $L$ it is $S(L)$. Condition on survival to entry where appropriate. Partial pooling can stabilize sparse estimates only across exchangeable histories. The Phase 3.1 capped annual interpolation is a safety heuristic with arbitrary strength. For audited equal full years a beta-binomial model on annual occurrence is a simpler interpretable comparator. Keep all refinements disabled until coverage is audited, the basic rule works and an added historical component improves out-of-sample prediction or decisions.

### 9.3 Reconsideration without recycling decisions

Preserve all observations, including reports that lost. Preserve the old output and its evidence snapshot separately. A claim rejected at $l_1$ may become the winner at $l_2$ through a new independent observation, retraction, expiration or corrected time scope. It is then a new decision. Acceptance supplies no extra vote and a rejection is neither a negative label nor a permanent ban.

With one U and one V, a tie holds U. A second origin for V gives 2–1 under reuse and 1–1 if the first V was discarded. The identical trajectory can rescue a real change or entrench an error. Compare both with matched schedules. Keep separate episodes for recurring A values. Old bounded A observations stay outside the new episode. Open-ended reports whose tenure is uncertain may still contaminate a return until their freshness limit. Test this explicitly instead of using hidden episode IDs to clean the input.

## 10. Conflict uncertainty investigation

Conditional on eligible votes, let $p_v^*=E_v/\sum_xE_x$ when total support is positive. The empirical disagreement $1-\sum_v(p_v^*)^2$, entropy $-\sum_v p_v^*\ln p_v^*$ in nats and top-two lead describe different aspects of the same vector. Here disagreement samples two positions with replacement and the entropy convention is $0\ln0=0$. Both normalized statistics are undefined on empty evidence. One vote and 100 unanimous votes both have zero entropy. A 1–1 and 100–100 tie both have entropy $\ln2$. An orchestrated false consensus can look certain.

A scalar margin loses information. Counts (3,1,0) and (3,1,1) have the same top-two lead but different dispersion. Entropy can add information **relative to that scalar**, while being fully determined by the full vector. It cannot independently validate truth. In a probabilistic model, report posterior entropy, probability of the best value, and sensitivity to uncertain source parameters separately. A concentrated posterior under a wrong copying assumption is still unreliable.

**Recommendation.** Log support mass, runner-up, provenance completeness, disputed scope and whether the winner changes under plausible groupings. Use flags for review. Do not feed disagreement into the hazard or add an entropy penalty by default. To justify a separate review score, compare selective error at the same coverage and review budget against the full support and provenance baseline, on disjoint groups. Improvement from a genuinely new input such as independently measured date-extraction confidence is a different hypothesis.

## 11. Alternative mathematical frameworks

### 11.1 Strongest scientific alternative

Let $K$ be the size of a candidate vocabulary including a residual **other possible value**. Other is a possible world state, distinct from declining to serve an answer. Use a row vector $\pi$ with uncertain initial state. For a continuous-time Markov chain use generator $Q$ in inverse years with off-diagonal entries $Q_{uv}=\lambda_u g(v\mid u)$, where destination probabilities sum to one over $v\ne u$, and $Q_{uu}=-\lambda_u$. At successive valid times separated by $\Delta$ years,

$$
P_\Delta=\exp(Q\Delta),\quad
\pi^-=\pi P_\Delta,\quad
\pi^+(x)=\frac{\pi^-(x)L_x}{\sum_z\pi^-(z)L_z}.
$$

$L_x$ describes observations about this valid instant (§6). Multiply emissions only for conditionally independent origins. One report asserting an entire interval is one observation about a path, never a separate independent emission at each checkpoint. Allocate an incoming unseen candidate a justified fraction of residual mass before conditioning on the report, or use a fixed synthetic vocabulary. A catalog derived from future reports leaks information. With zero prior mass and no incoming transitions, ordinary updating cannot recover a candidate. An all-zero likelihood flags model failure.

For the endpoint-change target, the two-slice joint weight is $\pi_{\rm prev}(u)P_\Delta(u,v)L_v$. Sum normalized weights over $u\ne v$ for endpoint change to $v$. For the probability of **any** jump, the corresponding no-jump mass is $\sum_u\pi_{\rm prev}(u)e^{-\lambda_u\Delta}L_u$ divided by the predictive report likelihood, assuming endpoint-only observations. Its complement includes returns. A stable correction has positive probability through the no-jump term for $v$ when the action was $u\ne v$.

The filter uses documents only after learning them. Late reports require replay from a valid-time checkpoint using only information known so far, followed by a new version of the present answer. If silence or publication is state-dependent, include the likelihood of the observation schedule. Otherwise even correct transition rates can mislead. A two-state symmetric example with $\lambda=0.2$ per year and $\Delta=1$ predicts a different endpoint with probability $(1-e^{-0.4})/2=0.165$, compared with $1-e^{-0.2}=0.181$ for any jump. A report from a symmetric 80%-accurate source naming the alternative then gives about 0.441 posterior mass to that alternative starting from a certain old state. A point error in source skill can change the selected action.

This is the strongest alternative because mutability enters the transition model once, reliability enters observation likelihood, and costs enter action selection. Its advantage depends on estimating quantities the historical data omit. A matched synthetic run with known parameters is an information-rich benchmark. Compare a misspecified version and a realistically estimated version before inferring practical usefulness.

### 11.2 What each candidate needs

Let $n$ be reports, $G$ active origin groups, $K$ possible values and $I$ fitting iterations. Costs below are indicative orders for uncomplicated dense implementations.

| Framework | State, observations and parameters | Time, revision and uncertainty | Feasibility and failure |
|---|---|---|---|
| Grouped equal support or decay | Visible candidates, origin positions, ages, $W,H,k$. No fitted reliability. | All values can return. Scoped eligibility, ties, flags and margins. | Recompute in $O(n+K)$ with indexed origins and known links. Easy to inspect. Missing provenance, unequal quality or false majorities defeat it. |
| Fixed-time Bayesian fusion | Hidden categorical truth, source confusion matrices, prior and conditional draws | Recompute by valid interval. Nonzero prior allows correction. Model posterior over $K$. | $O(GK)$ per snapshot given matrices. No dynamics between intervals. Requires externally defensible error rates and dependence. |
| Static probabilistic truth discovery [5,8,9] | Joint latent labels and repeated source accuracies, possibly copying links | Alternate source and truth estimates across shared tasks. Segment by time separately. | Basic categorical iterations roughly $O(InK)$. Source overlap and accuracy anchors matter. Label switching and a copying majority can reinforce errors. Anonymous v2 reports cannot train this. |
| Dynamic truth discovery [6,7] | Evolving values, source freshness, skill, smoothing or copying states | Maintains historical estimates and can revise them. Some methods produce point estimates. Numeric smoothness needs a categorical replacement here. | Repeated aligned snapshots and identifiable sources. Pairwise copying checks can scale quadratically in source count. Missing snapshots resemble stale behavior. |
| Continuous-time hidden state [11,12] | Categorical world, generator, emissions, initial and other-state mass | Returns, delayed evidence, corrections and model uncertainty. Add latent common causes for dependence. | $O(K^2)$ per prediction with transition matrix supplied, dense exponential typically $O(K^3)$ when recomputed. Parameters and replay costs dominate data needs. |
| Survival or semi-Markov | Duration in current state, censoring, hazard and destination model | Duration-dependent transitions. Needs noisy emissions and uncertain initialization for correction. | Simple exponential survival is cheap. Flexible tenure models require many covered episodes. Alone cannot name a successor. |
| Online change points [13] | Run length or segment boundaries, jump prior and within-segment report distribution | A categorical segment model can infer values jointly. Change-point probability by itself cannot correct a false initial report. | Exact filtering in the cited class is quadratic overall, approximations cheaper. A reporting burst or template change can look like a regime break. |
| Dependency graph over sources | Hidden original assertion and error causes, links to reports and world state | Marginalize unobserved lineage and path with uncertain dates. Can support $K$ candidates and correction. | Exact inference scales poorly with graph width. Many equivalent graphs explain short prefixes. Use known links first. |
| Regularized discriminative classifier | Candidate features, grouped evidence, age, relation, labeled targets and coefficients | Multinomial model can rank all candidates. Must recompute on arrivals and calibrate separately. | Cheap evaluation once fitted. Learns generator shortcuts, selection effects and entity identity without strong splits. |
| Expected loss or robust abstention | Observable actions, posterior or set of plausible posteriors, loss table | Select a value, retain or defer. Can correct a weaker incumbent. | A decision layer over any state model. Worst-case decisions can always defer if uncertainty sets are unrestricted. Costs and ambiguity bounds require justification. |

A useful intermediate dependency model gives a shared origin latent statement $Z_g$ and emissions $P(R_i\mid Z_g)$ for descendants. Its likelihood is $\sum_z P(Z_g=z\mid X)\prod_{i\in g}P(R_i\mid Z_g=z)$ under conditional independence of descendants given $Z_g$. Exact copies reduce to one origin. Without lineage, outcomes cannot generally distinguish one common mistake from independent agreement. Introducing belief masses for ignorance also leaves the dependence and conflict-combination assumptions unresolved. Prefer explicit abstention and sensitivity to unsupported numerical masses.

### 11.3 Decision matrix

Judgments concern this project at its present evidence level. “Support” names the kind of evidence available. No row has demonstrated controlled superiority here.

| Approach | Theory | Identifiability here | Empirical support | Implementation | Temporal consistency | Robustness | Interpretability |
|---|---|---|---|---|---|---|---|
| W1 / simplified | Score or partial hazard | Arithmetic known, truth link absent | Historical runs | Low for score, high for adapters | Limited | Feedback and veto risks | Inspectable inputs |
| Fixed grouped equal votes | Equal-skill rationale | Observable with metadata | Analogues, no matched test | Low | Explicit gate, sharp expiry | Known copies only | High |
| Smooth decay and Phase 3.1 lead | Heuristic persistence | Window and threshold can substitute | Proposal only | Low | Smooth snapshots | Long-tail inertia | Moderate to high |
| Adaptive window | Conditional survival rationale | True horizons unknown | Indirect duration evidence | Low | Cutoff depends on ranking | Prior reversal risk | High |
| Reliability-aware snapshot | Likelihood theory | Low without anchors | Source-fusion studies | Moderate | Needs valid segmentation | Good only with reliable quality and lineage | High if matrices known |
| Dynamic truth discovery | Joint estimation | Very low on v2 | Other domains | High | Explicit evolution | Fragile with sparse overlapping sources | Moderate |
| Categorical filter | Strong under model | Low outside controlled data | Established inference, no project test | Moderate to high | Coherent if correctly specified | Sensitive to emission and timing errors | Moderate |

## 12. Literature synthesis

**Temporal representation.** Katsuno and Mendelzon [1] separate correcting information from tracking change. Temporal database terminology [2] and work on evolving graphs [3] distinguish modeled reality from database history. HyTE [4] shows temporal information can inform missing-scope prediction in graph completion. Inferred scope remains uncertain. These findings support storing time and its provenance, without treating a graph edit as a new real-world observation.

**Fusion and dependence.** Dong and colleagues [5,6] explain how copying defeats independent voting and distinguish coverage, exactness and freshness. Li and colleagues [7] update both evolving truths and source weights, with different roles for smoothing truth and discounting historical source performance. These rely on repeated, identifiable observations. Dawid–Skene [8] and later identification work [9] show a constructive possibility for learning from noisy observers under structural conditions. Single-use anonymous reporters and arbitrary shared errors remove much of the necessary information. Origin grouping is a conservative project simplification.

**Monitoring and filtering.** Cho and Garcia-Molina [10] show why partial monitoring needs a model of what observations reveal. Jackson [11] treats irregularly visited, potentially misclassified states. Rabiner [12] describes hidden-state filtering. Fearnhead and Liu [13] give an alternative when segment boundaries matter. They motivate explicit latent processes and expose their assumptions. The arrival of a news article is rarely equivalent to a prescheduled sensor reading.

**Calibration and action.** Proper scoring rules [14] reward honest distributions for specified targets. Kumar and colleagues [15] show difficulties in measuring calibration with finite data. Expected-cost analysis [16] and clustered inference [17] motivate separating utility from probability quality and respecting dependence. None supplies the team's error costs, acceptable delays or accuracy margin.

**Evidence for and against mutability.** Zhang and Choi [18] show duration prediction can help discard stale knowledge in open retrieval. MuLan [19] finds representation, confidence and update differences across mutable and immutable facts. Wallat and colleagues [20] find that reasoning about mutability does not reliably translate into better factual decisions. HoH [21] shows stale material can damage RAG even when current information is available. Together these support testing volatility and measuring downstream contamination. They leave the incremental value of using an LLM prior at ingestion unresolved.

## 13. Mathematical comparison and counterexamples

### 13.1 What even an ideal resolver cannot infer

For two hypotheses with identical available prefix distributions, any fixed decision function has the same distribution of outputs under both. This holds for randomized policies with independent randomness. With equal class weights, its expected balanced accuracy on a binary decision is 0.5. An abstaining policy can lower exposure at a cost in coverage. It cannot discover a distinction missing from the observations.

In the Phase 3.1 design the first V report and its repetitions have the same observable law within each balanced block whether V is genuine, wrong or stale. Prior V tenure is hidden for stale cases. Thus at burst end only the designed heterogeneous predicate distribution can help in expectation, provided there is no leakage, other-slot allocation knowledge or informative side channel. For the high group, $P(\text{high}\mid G)=54/72$ and $P(\text{high}\mid W\text{ or }O)=54/144$. Accepting exactly that group gives

$$
\tfrac12[0.75+(1-0.375)]=0.6875.
$$

This is the best expected pointwise balanced accuracy using that grouping under the specified law. Penalizing *any* false exposure while crediting only final genuine success cannot improve the bound. A balanced-control mixture with equal weights has ceiling 0.59375. These are distributional deductions, not observed scores or finite-sample guarantees. The subsequent two reliable truth reports in the protocol supply a qualitatively different information channel. They should be a recovery intervention, with its own analysis.

### 13.2 Constructed falsification cases

All inputs below are hypothetical. Arithmetic uses one vote per active origin, $k=1$ and a 365-day window unless varied. Each pair of incompatible worlds is deliberate.

| Visible history | Consequence | Adversarial case and discriminating test |
|---|---|---|
| One U today, one V today | Tie holds U. Latest arrival would switch. | True isolated change versus isolated lie. Count genuine incidents never corroborated. |
| Three syndications of V against U | One known V origin ties U. Document counting picks V. | Three independent witnesses falsely merged produce under-updating. Vary false merge and split rates. |
| Three independent V against U | V wins even when every V report is wrong. | With hidden common error, a source majority can be anti-informative. Compare persistent error duration. |
| 100 expired U, two fresh V | Scoped window selects V. Lifetime counts keep U. | If U remains correct and V is a rumor, expiry is harmful. Match truth worlds and inspect gaps. |
| U valid until day 10, V from day 10 | U is ineligible on day 10, V can enter. | If the asserted V start was retracted before day 10, there may be no supported value. |
| U has 3, V has 5, W has 5 | No unique leader. Keep supported U as contested. | A pairwise rule could displace U with whichever challenger is processed first. Test tied batches and input permutations. |
| One incorrect U for an immutable slot, two independent V corrections | Equal votes correct to V. A zero-change veto cannot. | Two independent false corrections have the same appearance. Require quality and review tests. |
| All evidence expired, followed by one V | Unknown during the gap, provisional V on initialization. | High expiry can inflate apparent switch safety. Count unknown time and false reinitializations. |
| Last term A closes, B governs, then A returns | Fresh A may win. The former A term contributes no current vote. | A stale reprint can mimic a return if dates are lost. Compare identical visible prefixes with and without time metadata. |

These examples establish behavior conditional on supplied inputs. No conclusion about the population frequencies of these worlds follows.

## 14. Recommended core methodology

### 14.1 Reference rule for the first controlled study

Use a single canonical entity–predicate slot with stable value IDs. Model coexisting roles, disputed geography, mixtures and plural relations outside this experiment. Include multiple competing *hypotheses* for one value. Separate a missing value, an explicitly vacant office if modeled, and an unsupported current answer.

1. **Append.** Record the assertion, source span, original provenance, clocks, precision and supersession links. Record later changes as new versions with knowledge times. Graph invalidations, state changes, embeddings, retrievals and past acceptances are never fresh reports.
2. **Resolve scope.** Apply §7. For snapshots use $0\le t-r_i<W_0$. For valid bounded intervals use $a_i\le t<b_i$. Honor one-sided boundaries as constraints as well. Treat future announcements, late arrivals, retractions and uncertainty as specified there. Re-evaluate at new evidence, correction and observable boundary events and before serving a query.
3. **Resolve provenance.** Collapse known copies to the original assertion and its clock. A common upstream origin casts one position, even across different publishers. Use the latest applicable independent assertion by effective reference within a source stream, applying explicit supersession first. Never resurrect a retracted record or treat a late copy as a fresh position. A newer current assertion supersedes earlier open snapshots in the same source stream even after it expires. Only separately applicable, unsuperseded interval evidence can survive. An unresolved incompatible tie within an origin yields no vote and a dispute flag.
4. **Handle missing provenance.** Use publisher identity as a conservative proxy when no lineage is known, capping repeated positions from that publisher. For entirely anonymous eligible reports use at most one shared anonymous position per slot under the same conflict rules. Also report the liberal one-per-document and strict exclusion variants. All are bounds on assumptions, not formal bounds on accuracy. Never infer independence from IDs, wording or distinct URLs alone.
5. **Compare.** Let $Y_g(t,l)$ be the one value asserted by active group $g$, or empty. For every observed candidate $v$ compute $E_v=\sum_g\mathbf1\{Y_g=v\}$. Let $w$ be a unique positive maximizer when it exists. With supported incumbent $u$, switch only if $w\ne u$ and $E_w-E_u\ge k$. Otherwise retain, marking the answer contested if tied at the top or blocked by the required lead. A tied lead among rivals cannot choose a winner. Record the runner-up even when $u$ is third.
6. **Initialize and expire.** Without a supported incumbent, use the unique positive leader provisionally. With no evidence or a tie, expose unknown. Log loss of support and reinitialization separately even when both occur at one timestamp. A strict lead above an *unsupported* incumbent is not required. If the only source of U changes its position to V, U can lose all support without aging out. The lead requirement is then bypassed. Count the direct U → V change in every replacement and harm metric, and test a source error against a documented correction. This prevents arbitrary inertia but exposes the system to false replacement after loss of support. Test a two-origin reinitialization condition as a sensitivity.
7. **Publish one versioned answer.** Keep action, current value or unknown, last-known value with its date, contested status, scores, eligible and excluded assertion IDs with reasons, trigger type, configuration, and previous decision ID. The retrieval adapter must use this same readout. Return a historical claim only for its requested temporal scope. An audit trail must reconstruct what was known at any earlier cutoff.

At a timestamp, process visible expirations and starts under the half-open convention and incorporate newly available evidence before a scheduled read. Record a post-arrival snapshot for each ordered row. Where timestamps indicate genuinely simultaneous reports, repeat with atomic batches and check whether ordering changes conclusions. Never schedule a resolver callback from an evaluator-only transition.

**Cost and expected failure.** A transparent per-slot scan is linear in available assertions plus candidates after linkage. The raw ledger grows linearly in assertions and decisions. Copying every earlier contribution into every snapshot can cost quadratic storage. Prefer version references and reproducible deltas. Indexing active origins and expirations is an optimization for later. A high-volume coordinated campaign, a wrong interval or a missing origin can still change the answer. If the fixed rule loses to latest eligible reporting without reducing harmful exposure or increasing recovery, it has no demonstrated operational advantage. Preserve the ledger for audit even if a different rule wins.

### 14.2 Why this is the minimum

A common window is a visible decision about how long to extrapolate snapshots. No evidence establishes 365 days as best. Use the fixed rule as the anchor, smooth decay as a strong rival, and adaptive persistence as the first scientific contrast. If confirmed continuous intervals dominate, an age adjustment may add little. If good source audits become available, replace equal votes with likelihood evidence and compare against a state filter. If the team requires **calibrated probabilities of genuine change** as the principal deliverable, this heuristic cannot fulfill that claim. A separately audited event target and probabilistic study become prerequisites.

## 15. Competing approaches and necessary ablations

Use identical event prefixes, value identities, observed metadata, trigger opportunities and retrieval readout. Each method owns its state. Re-run sequentially from initialization for every setting. Fixed-score diagnostics with a reference incumbent are a different task.

| Contrast | What is held fixed or changed | Evidence against the proposed benefit |
|---|---|---|
| Retain first eligible, latest by arrival, latest by reference, wait for a second independent origin | Same hard temporal exclusions. Specify fallback after expiry. Include a no-switch and an immediate-switch extreme. | Equal or better risk and recovery with a simpler policy |
| Historical E4/W1 and annual veto | Pin §3 formulas, caches, counting and recorded thresholds. Label a common structured trigger as an adaptation. | Legacy success under a common readout would weaken the case for a new rule. |
| Original logging, source-only logging, local refinement, no refinement | One change at a time, retaining W1 features and sequential state. Include a diagnostic with the hook bypassed on identical structured claims. | If logging dominates, prioritize ingestion repair over changing the link function. |
| Lifetime grouped, fixed equal window, smooth decay, combined window and decay | Identical validity gate. Vary only the snapshot weight. Pair equal and decayed weights within the same window as well. | No reduction in wrong duration or improved coverage-adjusted correctness |
| Window and threshold factorial | Primary A minus control. B minus control, C minus A, C minus B and interaction secondary. Include the Phase 3.1 log equation in the common interface. Full protocol reproduction would additionally require its per-value origin cap, date fallbacks and arrival-only decision clock. | Benefit vanishes under matched risk, uniform changes, reversed priors or richer histories. |
| Raw lead, relative share, smoothed log | Hold groups and age weights fixed. Compare thresholds with genuinely distinct actions. Include zero-threshold identity checks. | Compression delays correction with no compensating fall in false exposure. |
| Document count, known-origin grouping, masked and imperfect provenance | Vary links accessible at ingestion. Separate true independence, hidden correlation, copies and coordinated reporting. | Benefits only with oracle links would limit deployability. |
| Reuse versus discard | Include incoming report once. In discard, remove its future voting right if its value differs from the resulting answer, including deferrals to unknown. Keep earlier accepted evidence subject to normal eligibility. | Higher false persistence without enough additional recovery |
| Candidate-aware regularized classifier and known-parameter state filter | Same observations. Disclose extra training labels or simulator parameters. Perturb rates, accuracy, lineage and delays. | Gains confined to exact generator knowledge cannot support deployment. |

**Scale check.** For one fresh V against one U aged $a$ with half-life $H$, the raw decayed lead $1-2^{-a/H}$ is strictly less than 1 for finite $a$. Requiring a full vote would prohibit every such switch. Use $D>0$ for the pure ranking comparison, and for example $D>\tau$ with $\tau\in\{0,0.25,0.5\}$ as three separately evaluated raw cutoffs for decay. Compare positive log and relative cutoffs on their own scales. Define a minimum report support or retain any positive support explicitly in decay arms, since exponential weights never reach zero mathematically. The main decay comparator retains any positive eligible support and logs its age. A separate absolute floor tests eventual abstention.

For the discard comparison keep lineage links even when voting rights are removed. A copy cannot restore a discarded root. Pending future claims are assessed when first eligible. Archived, expired or quarantined observations are distinct from live challengers that lost. Run both memory conditions at unchanged parent settings, as in the earlier E5 idea. Do not silently optimize discard on another risk criterion.

## 16. Dataset design requirements for Codex

### 16.1 Handoff and minimum design

**The next task should begin with an audit and a design specification.** Preserve v2 and earlier results. Inventory event, source, time and supervision fields in the available archives. Recover the undocumented pipeline if possible. Produce a gap matrix, proposed schemas, validation tests, split plan, parameter manifest and expected coverage table for review before building new data. Do not select scenarios by observing which resolver wins.

Use three levels. The following is a **coverage budget**, not a claim about power, independence of every row or externally realistic prevalence.

| Level | Proposed units | Purpose and stopping condition |
|---|---|---|
| 1. Hand-authored development fixtures | At least one explicit case for every behavior in §13 plus boundary, retraction, late-copy, empty-support, wrong-initialization and missing-time checks | Audit semantics, arithmetic and impossibility cases by hand. No performance inference from these fixtures. |
| 2a. Matched diagnostic panel | Six changing-capable predicates × two gap ranges × four reporting patterns × three truth worlds = **144 sequences per split** | Forty-eight matched triples. Verify information limits, repeated-error behavior, copy handling, sparse cases and leakage. |
| 2b. Process-based panel | Six predicates × two reporting intensities × two source-quality regimes × two dependence regimes × three independent base histories = **144 base histories per split** | Primary setting for studying noisy evidence. Balance or block the world-rate assignment as described below. Expand by independent histories if uncertainty or outcome coverage demands it. |
| 2c. Targeted stress panel | **36 sequences per split**, six per family below | Expose failures obscured by a mean. Descriptive only. |
| 3. Externally grounded cases | Small, independently verifiable sample if feasible | Bound transfer claims. If truth or lineage cannot be established, report that limitation and stop at conditional synthetic conclusions. |

The proposed floor is 324 sequence instances per split before paired metadata variants or extensions. Matched triples and shared variants are dependent. This revises the earlier 432 + 36 design, which spent most of its budget testing an imposed association between predicate and conflict outcome. Preserve the earlier balanced and heterogeneous constructions as optional exact controls. If resources shrink, preserve the distinct panels and reduce claims before dropping adverse scenarios. Do not call 144 histories a powered comparison.

**Panel 2a.** Use P36, P35, P169, P488, P6 and P286. Cross a short and a long reference gap with (i) one V assertion and no later corroboration, (ii) three independently originated V assertions, (iii) one root and two copies, and (iv) distinct visible sources sharing one hidden cause. Pair a genuine U → V transition, a never-true V and an old V presented as current. Match all observable fields up to the designated checkpoint modulo opaque IDs, including dates, missingness and source counts. Hide prior V tenure in this control only. Different transmission modes need distinct origin or fallback metadata where observable. Independence of *origin* in a deliberately unanimous pattern is distinct from an unbiased sample of independent errors. Keep corrective follow-up out of the diagnostic checkpoint.

**Panel 2b.** Specify independent world, observation and delivery mechanisms before considering methods.

1. Draw a fallible initial report of an underlying categorical state. Generate continuous or scheduled world changes on a fixed time horizon with a destination model allowing returns and a third candidate. Include no-change and no-report intervals. Use at least two turnover scales, distinct from observation intensity. Fix low/high rates from independently justified ranges or label them explicitly as hypothetical. Do not derive them from the LLM scores being evaluated.
2. Schedule opportunities by a separate observation clock. Include frequent and sparse regimes. Draw source observations from declared confusion probabilities, including a regime with mixed high and low quality. Allow both accurate and inaccurate observers to repeat, contradict or remain silent. A source can truthfully describe a past state. Generate its reference date, publication and delivery lag separately. Include a paired stress version with change-triggered reporting. Do not force a genuine transition to receive a report.
3. In the dependent regime sample a shared upstream observation for a subset of reports and a separate common-error mechanism for sources without an explicit copy link. Vary visibility of links. Include persistent shared falsehood, later refutation and accurate syndication. Independently reporting the same error by chance remains possible in the independent regime. Give the resolver only visible source identities and evidence of lineage. Source quality, hidden ancestry and the true state remain private.
4. Assign a neutral world-rate regime independent of predicate, an aligned regime and a reversed regime. For the minimum, rotate the three assignments randomly within each design block, one independent history per assignment, balancing the neutral rates across predicates and blocks. This gives 48 histories per regime per split. Keep the reporting clock independent of the assignment in the main experiment. Cross a masked or noisy version of the mutability input on the same histories. No regime tag is visible. The aligned and reversed conditions deliberately test assumptions. Neither can validate the real LLM ranking.
5. Follow each history to a common predetermined horizon. Include independent scheduled evaluation points between documents, so keeping a wrong answer through silence has a measurable cost. Do not supply future follow-up roles, incident boundaries or guaranteed truthful endings. If events are too rare, extend by predeclared whole blocks using development-only information. A separately stratified case-control supplement cannot estimate natural prevalence without population weights.

**Panel 2c.** Include six cases in each family, with paired true and false challenges wherever meaningful.

| Family | Required stressors |
|---|---|
| Initial error | P19 immutable correction and mutable correction, early and late, direct retraction and unsupported challenger |
| Incumbent volume | 1, 10 and 100 origins, obsolete versus still applicable, fresh independent or copied misinformation |
| Time interpretation | Historical republication, future start, cancellation, exact end, delayed valid report, late retrospective correction |
| Missingness and boundaries | Unknown reference, coarse precision, contradictory dates, complete expiry, simultaneous conflicting reports, long valid tenure |
| Recurrence and candidates | A → B → A, A → B → C, hidden third truth, tied rivals, visible old tenure with both genuine return and stale reprint |
| Recovery and dependence | Previously rejected true value, repeated independent wrong claims, sustained correlated error, source drift, false linkage and no later corroboration |

Vary delay, reporting density, origin count and incumbent age independently of truth wherever those variables are supposed to be controls. Include periods comfortably on each side of candidate age scales and exact boundary fixtures. Failure to populate a required cell is a coverage failure, not a zero-error result. Avoid redrawing difficult examples to make any model's performance look realistic.

### 16.2 Data boundary, splits and validation

| Resolver-visible, only as known | Evaluation-only |
|---|---|
| Opaque observation, slot, entity, predicate and value identifiers. Assertion type, supporting span if text is tested, source, documented origin and known correction or copy link. | True time-indexed states and episode IDs, coverage, transition times, event IDs, initial-error status and destination. |
| Arrival, stable tie order, publication, available reference and scope, stated validity bounds and precision, missingness flags, learning time and version links. | Truth at reference and at arrival, genuine change, wrong, stale, correction, return, hidden dependence, actual conditional source accuracy, lag mechanisms, censoring. |
| Frozen predicate lookup and any separately authorized pre-existing audit known at that time. No future candidate vocabulary. | Scenario family, matched set, split, regime, random seeds, intervention role, probe and end checkpoints, report opportunities, future provenance discoveries. |

For v2 diagnostics project `id, subject, relation, slot, value, published` into this interface with publication as an explicitly labeled proxy and row order as a tie key. No hidden origin may be inferred from identical templated text. Keep `case` and `true_at_publication` private. Treat an explicitly historical correct statement separately from a false assertion of present validity. A correction describes the report's relation to an erroneous belief. A world-transition label comes from the timeline. Store orthogonal flags instead of forcing a single exhaustive taxonomy.

**Required validations for the subsequent task**

- Split by connected entity, slot, shared value where identifying, source lineage, upstream cause, near-duplicate history, matched triple and generated family. Assign these before drawing rows. Use new independent families and seeds for evaluation. Shared predicate vocabulary is intentional and limits generalization. Reserve unseen predicates separately if claiming cross-predicate transfer.
- Verify half-open interval consistency, explicit unknown stretches, event and return identities, report truth at each clock, no impossible visible links, and deterministic ties. A copy arriving before its original must not reveal a future observation ID. Reconcile lineage only when learned.
- Audit by outcome the opportunities to report, observed counts, repeat lags, true and false repeats, visible versus actual origin counts, template overlap, role-specific missingness, initial errors and observation-free transitions. Check that extraneous metadata alone cannot reveal the matched outcome. In the process panel distinguish designed signal from unintended leakage.
- For each split compare fingerprints with absolute identifiers and calendar offsets stripped while preserving relative gaps, origin and value recurrence structure. Within-panel matched duplicates are intentional. Reject cross-split duplication. Test prefix invariance after changing future rows, and output invariance after changing private labels. An unrecognized visible field fails validation.
- Freeze a versioned generator, configuration, data dictionary, source licenses, seed commitments, dependency versions, hashes, exclusions, validation summary and field-level availability rules. A custodian should seal evaluation inputs and truth before tuning. If separation is infeasible, use a prospectively chosen private seed after configuration freeze and disclose the weaker safeguard.

**External validation.** Sample independently of resolver outcomes. Use primary dated records for transitions and independent reports for observations, retaining source lineage and original publication. Have two blinded reviewers annotate time scope, event versus correction, ambiguity and coverage, with adjudication and disagreement counts. Avoid using the same article as both truth and independent testimony. Wikidata revisions, edited HoH and downstream QA can suggest candidates. Without independent dates and sources, limit conclusions to text extraction or QA sensitivity. Do not require a large natural corpus to complete the feasibility study.

## 17. Evaluation metrics and statistical methodology

### 17.1 Primary estimand and safeguards

**Proposed decision.** For the process panel use the paired difference in mean fraction of known time served correctly, A minus fixed control. This directly addresses the current-state objective, avoids rewarding dense confirmations and includes silent intervals. Freeze the same observation horizon for all methods. For slot $s$, let $B_s$ be evaluated calendar time with known truth, $A_s(t)$ the served value, and $X_s(t)$ the true value.

$$
J_s=\frac{\int_{B_s}\mathbf1\{A_s(t)=X_s(t)\}\,dt}{\int_{B_s}dt},
\qquad J=\frac{1}{S}\sum_{s=1}^{S}J_s.
$$

Compute durations by merging true boundaries and recorded serving changes **in the evaluator only**, or use a common prespecified time grid and label it an approximation. For comparisons involving continuous decay, use the same external query grid for all methods, for example daily at 00:00 UTC, plus a finer-grid sensitivity. Continuous weights can cross an action boundary between reports, especially against unit interval support. Reconsider at every scheduled query, never at a hidden truth event. Evaluate the piecewise-constant answer actually served between triggers. Slots with no known duration are excluded with counts. Unknown answers earn no correct time. Report wrong-served and abstained fractions separately so an unresolved interval can be distinguished from serving a falsehood. For example, ten wrong days in a 100-day covered history with 90 correct yield $J_s=0.90$, regardless of how many reports arrive on the last day.

Use equal prespecified weights across the three design regimes for a **robustness contrast** and show each stratum separately. The pooled figure describes this artificial mixture. With mirrored rates in the aligned and reversed conditions, balanced neutral assignments and otherwise exchangeable predicates, the mixture makes turnover independent of the ranking. Its contrast then measures the consequences of varying windows, not the information in their assignment. Opposing effects can cancel. A gain only under alignment supports conditional usefulness when the ranking is right. It cannot validate that ranking. If the application provides defensible regime frequencies, use a separately frozen weighted estimate. Panel 2a is a diagnostic and 2c is a stress suite, neither belongs in the primary denominator.

**Prespecified signal diagnostic.** Let $\Delta_r=J_{A,r}-J_{0,r}$ within regime $r$. Report $\Delta_{\rm aligned}-\Delta_{\rm reversed}$ and within-regime A minus a placebo with identical window frequencies assigned independently of the ranking. For the six changing-capable predicates a transparent placebo averages over all $\binom63=20$ possible assignments of three long and three short windows. Keep every assignment paired on the same histories. A gain over a fixed duration with no separation from the placebo cannot be credited to LLM information. Use a distinct independently grounded sample to evaluate whether the real ranking predicts turnover. Neither the simulator's grouping nor the choice of a favorable regime can establish this.

Adopt no universal numerical safety cutoffs. Require a feasible recall floor, separate wrong and stale risk limits, maximum unresolved fraction and recovery tolerance to be agreed before lock. Without justified limits, report the Pareto frontier and uncertainty and withhold a deployment endorsement. A method failing to update can achieve zero false switches. Always replacing can maximize immediate recall. Neither extreme passes both types of safeguard.

### 17.2 Common metrics

| Measure | Denominator and rule |
|---|---|
| Genuine change recall | For every transition score the new value at the earlier of a fixed delay from the transition, just before the next transition, or the end of observation. Include silent episodes. Show short and administratively truncated episodes separately and a complete-follow-up estimate. First-report recall uses only transitions with a qualifying report while that value is true. Separate already correct state from new adoption. |
| Wrong and stale adoption | Separate fixed incidents. Report new adoption of the false value at probe, any exposure during its predefined burst, and persistence at deadline. Show already-held false values and mistaken reinitializations separately. A correct past-only statement used as current is a temporal error. |
| Pointwise balanced accuracy | At a **common** checkpoint average genuine success and negative correct-state retention with equal weights for wrong and stale classes. On a binary decision-only table also show sensitivity and specificity, with explicit treatment of unknowns. |
| Current and final | Micro over known checkpoints, macro over slots, scheduled end-of-horizon state and last-observed snapshot. Report unknown truth separately from model abstention. Count unsupported or multiple current answers as failures at known truth. |
| Corrections and recovery | Fraction of deliberately wrong initial states corrected by deadline, separately for immutable slots. Report unconditional recovery on shared opportunities plus conditional recovery among actual earlier rejections. Conditional sets differ by method. |
| Time to recovery | Calendar days and number of available reports from error onset or first possible corrective report. Report both clocks. Include unresolved by deadline, time wrong over a common horizon and recurrence. A new world transition ends the original recovery opportunity. |
| Instability | Incorrect switches per covered slot-year, correct-to-incorrect flips, unwarranted reversals, changes triggered solely by expiry, erroneous initializations and oscillation within one true episode. |
| Uncertainty and cost | Coverage versus error on answered queries, contested fraction, reason for deferral, review workload, per-event and query median and tail latency, active state and cumulative bytes. Separate LLM, extraction, local computation and cache effects. |

Define incident boundaries and horizons independently of decisions. For a first-report diagnostic, qualify the first assertion of the new true value learned during its episode and presented as current, independent of resolver eligibility. Report the fraction with such an opportunity. For process-panel conditional error rates, use the first report of a false target in a prespecified window, collapsing same-episode repeats into one incident. Separate wrong and stale with timeline evidence. At-risk reporting stops at the next true change or horizon. Record deadline failures, administrative censoring and competing events separately. Do not discard unresolved cases when computing average delay. Use restricted time wrong as the basic summary. Use survival curves only when their censoring assumptions are tenable, or report cumulative incidence with the next transition as a competing event. Undefined denominators are unavailable, never zero.

The earlier protocol's $\tfrac12[R_{\rm end}+1-(F_{W,\rm any}+F_{O,\rm any})/2]$ is a reasonable **asymmetric incident utility** when any contamination is costly. It uses different checkpoints for gains and harms. It can reward never serving a negative example. Report it separately with pointwise correct-state metrics. Precision and F1 depend on the constructed class mix. ROC and precision–recall summaries need a common target and population. For probability models report Brier or log score and reliability plots with bin sizes, grouped uncertainty and a development-only prevalence reference. Evaluate change occurrence and value correctness separately. A Brier score can diagnose an uncalibrated forecast. It cannot turn a heuristic margin into a probability.

### 17.3 Operating points and inference

1. **Freeze a component comparison.** A proposed reproducible setting is $W_0=365$ days, $k_0=2$, $\gamma=\ln2$ and the low/high grouping in §8.3. Keep these common settings for the factorial arms. Report the strict one-vote reference as well. The scales provide contrast, without implying empirical optimality. Equal weights use integer leads. Decayed weights need fractional thresholds (§15).
2. **Compare policies at achievable operating points.** Before development scoring, agree on costs or recall and risk constraints, plus a common small search budget. For example, evaluate three duration scales (180, 365, 730 days) by three effective lead settings per temporal family. Use $k=1,2,3$ for integer votes and prespecified distinct fractional cutoffs for decay. Check realized distinct decisions. For fixed rules show their actual point. Use grouped development folds, replay whole histories for each setting and select feasible policies maximizing $J$, breaking ties by lower harm then simpler settings. Hold out separate groups for any calibration. Freeze before evaluation.
3. **Check matching.** For a shared attainable development recall target, choose the lowest false exposure satisfying it, with the same eligibility and horizon definitions. Predefine a practically negligible recall difference based on missed incidents, then show achieved held-out recalls and their paired difference. If unmatched, label the comparison unmatched. Show both candidate points, uncertainty and development frontiers. Do not move thresholds on evaluation, claim dominance across nonoverlapping ranges, or interpolate a deployable policy without specifying randomization.
4. **Estimate paired uncertainty.** The unit is the highest independent source of variation. Keep all methods, reports, variants and outcomes together. Resample whole independent history blocks, including matched triples and source or template families, within sufficiently replicated design strata. Recompute ratios and differences on each draw, for example 5,000 paired bootstrap draws with a frozen seed and 95% percentile intervals. Show paired discordances and cluster counts. With crossed dependence use connected clusters, valid multiway methods with enough clusters or independent complete simulation runs. Never resample individual observations as independent.
5. **Recognize small designs.** A single assigned history per fine process cell cannot support a within-cell bootstrap. Use independent complete block replications for inference about the design, or resample the larger independently randomized block with all its regimes when blocks are exchangeable for the stated target. Treat the minimum as descriptive where replication is inadequate. With six predicate types report leave-one-predicate-out sensitivity and restrict inference to those types. For pooled W1 history, repeat the entire replay on independent streams. Reweighting stored outputs ignores changes to pooled inputs.
6. **Plan precision prospectively.** For independent paired differences $d_j$ at the intended analysis unit, a rough large-sample 95% half-width is $1.96\,s_d/\sqrt{n}$. Use a development pilot's variability, discordance and event availability to plan additional independent replications for a team-chosen precision. Simulate the intended clustered analysis before a later confirmatory study if necessary. This approximation supplies no power guarantee. A locked run estimates performance of the frozen procedures. To generalize over tuning, repeat development and evaluation independently.
7. **Limit claims.** Predeclare one primary contrast and the direction of benefit. Treat the other comparisons as exploratory or define a small confirmatory family and adjust, for example by Holm's procedure. Report intervals for harm and recall safeguards as well. A wide interval spanning useful benefit and meaningful harm is inconclusive. A null estimate alone does not establish equivalence.

**Review of Phase 3.1 numerical gates.** The 75% matched-recall target, five-point match tolerance and benefit requirement, 60% floor, and five- or ten-point harm limits were proposals. No deployment loss table, independent power analysis or baseline reliability justifies them here. With 72 positives one success changes recall by 1.39 points. With 12 corrections one case changes the rate by 8.33 points. A change of five points in balanced utility is not necessarily a tolerable increase in stale exposure. Elicit the maximum additional wrong, stale, missed and unresolved incidents per 100 opportunities and the value of a day of correct service. Translate these into a minimum worthwhile benefit and constraints **before** evaluation. Require uncertainty to exclude material harm for a positive safety claim.

## 18. Risks, threats to validity and failure cases

| Threat | How a misleading win arises | Control and residual limitation |
|---|---|---|
| Generator alignment | A predicate label encodes the designed outcome mix. | Reverse and neutralize it, compare non-LLM rankings and eventually external histories. Synthetic success remains conditional. |
| Corroboration and novelty shortcuts | Only true values acquire future repeats, only stale values appear before. | Cross repetition, returns and prior visibility. Score immediately as well as later. |
| Provenance errors and adversaries | Many publishers syndicate one rumor or independently follow one faulty source. | Hide or corrupt links, vary common causes and persistence. An indistinguishable campaign cannot be solved by counting. |
| Temporal extraction | A historical date becomes a fresh assertion, or an imputed boundary becomes certain. | Preserve spans, precision and unknown status. Compare structured and frozen extracted inputs later. |
| State feedback | Hooks, refusals and graph mutations change future opportunities or masquerade as reports. | Replay identical assertions, prohibit synthetic votes, check readout consistency and independently evaluate upstream recall. |
| Scope mismatch | Real co-holders or identity changes are forced into one value. | Record scope exclusions. A closed single-value result has no automatic extension to plural facts. |
| Unseen candidates | A true successor has no reports. | Report observation ceilings and separate other-state mass from abstention. No named-value rule can reliably identify an unseen value. |
| Overfitting and pseudo-replication | Thresholds are chosen after viewing test performance or many reports share one cause. | Lock a new evaluation, report effective groups, retain negative results and repeat independent worlds if needed. |
| Transfer to RAG | Correct storage fails to improve retrieval or generation. | Test matched retrieval, stale-answer rates and evidence citations in a later, separate evaluation. |

## 19. Decision history and justification matrix

This section preserves how the questions changed. Each investigation uses the same twelve entries. Evidence and derivations are given in the sections cited. Confidence refers to the recommendation under the available data, not a frequency or model posterior.

### A. Evidence aggregation (§§6 and 13)

| Decision record | Assessment |
|---|---|
| 1. Previous assumption or implementation | Volatility and elapsed history could judge the incoming replacement. |
| 2. Observed weakness | The score does not distinguish equally timed rival identities. The three history-dev columns coincide, and v2 has no observed independent sources. |
| 3. Alternatives | Raw lead, relative share, smoothed log, reliability likelihood and dependencies. |
| 4. Formulation | Compare grouped vote difference with $k$. Under common symmetric accuracy multiply the difference by log odds of accuracy for likelihood evidence. |
| 5. Numerical example | 3–1, 12–10 and 102–100 have equal differences and sharply different log margins. |
| 6. Benefits and costs | Counts are inspectable. A uniform vote cannot exploit genuine quality differences. |
| 7. Counterexample | One excellent source can outweigh ten weak sources. A shared error can overwhelm all count rules. |
| 8. Team preference | Aggregate eligible origin support, considering log compression. |
| 9. Independent assessment | Grouping is justified by known copying. Concavity alone gives no optimal threshold. |
| 10. Proposed decision | Use raw lead and one position per group. Moderate confidence for an interpretable control assuming comparable skill. |
| 11. Remaining uncertainty | Quality variation, false lineage merges and hidden coordination. |
| 12. Required experiment | Compare transformations, oracle and masked provenance, correlated errors and realistic skill estimates at matched risk. |

### B. Temporal relevance (§§7 and 13)

| Decision record | Assessment |
|---|---|
| 1. Previous assumption or implementation | Document time and then a common exponential half-life represented relevance. |
| 2. Observed weakness | The historical stream lacks independent clocks. Only 13/61 genuine reports receive a true same-tenure repeat within a year. |
| 3. Alternatives | Fixed or adaptive equal windows, exponential decay, both, interval-only support and state propagation. |
| 4. Formulation | Scope gate first, then $a<W$ for snapshots. Under constant hazard $W_c=-\ln(c)/\lambda$. |
| 5. Numerical example | A 2026 report about 2018 is archival. A 2026 confirmation of service since 2018 is current. |
| 6. Benefits and costs | Equal eligible votes avoid penalizing explicit long coverage. Sharp boundaries create sudden loss of support. |
| 7. Counterexample | Ten accurate 366-day-old snapshots lose to a single false report at a one-year cutoff. |
| 8. Team preference | Mutability-dependent equal-weight window. |
| 9. Independent assessment | Meaningful as a persistence hypothesis. No evidence identifies the age cutoff. |
| 10. Proposed decision | High confidence in the time distinction. Moderate confidence in a common-window reference. Test adaptive and smooth alternatives. |
| 11. Remaining uncertainty | Missing scope, domain-specific cadence, unreliable intervals, durability and review costs. |
| 12. Required experiment | Vary delay independently of validity, include clock-only changes and report coverage after expiry. |

### C. Where mutability enters (§§5 and 8)

| Decision record | Assessment |
|---|---|
| 1. Previous assumption or implementation | Phase 3.1 lowered the lead required for a volatile predicate. |
| 2. Observed weakness | Seven cached types, mixed elicitation targets and an imposed alignment cannot validate a hazard. |
| 3. Alternatives | Neither, window only, threshold only, both, or a transition model with separate costs. |
| 4. Formulation | Compare $W(q)$ and $k(q)$ factorially. A probabilistic model uses $\pi^-= \pi P_\Delta$. |
| 5. Numerical example | A log threshold of 0.25 with one fresh challenger behaves like a cutoff at 0.843 half-lives. |
| 6. Benefits and costs | Adaptation can release obsolete support or prematurely erase valuable evidence. |
| 7. Counterexample | A high-turnover claim can name any of many wrong successors. A stable erroneous incumbent still needs correction. |
| 8. Team preference | A, window only. The preceding protocol instead preferred a threshold adjustment. |
| 9. Independent assessment | The mechanisms partly substitute on sparse inputs. No unconditional preference can be inferred from existing outcomes. |
| 10. Proposed decision | Use no adaptive term as the reference. Put A first in testing. Low confidence in any incremental benefit. |
| 11. Remaining uncertainty | Forecast accuracy and its transfer across time, predicates and reporting processes. |
| 12. Required experiment | Paired factorial study with neutral, reversed, shuffled, simple-prior and matched operating-point comparisons. |

### D. History, conflict and revision (§§4, 9 and 10)

| Decision record | Assessment |
|---|---|
| 1. Previous assumption or implementation | Broader history should refine the prior. Original decisions could reverse, later vetoes discarded rejected edges. |
| 2. Observed weakness | All 87 estimates decreased. Three adverse confirmation flips are sensitive to graph bookkeeping. Genuine and false repeats are asymmetric. |
| 3. Alternatives | Retain or discard votes, audited shrinkage, noisy-state estimation, disagreement or posterior uncertainty. |
| 4. Formulation | Versioned evidence plus reversible action. For covered counts use a Gamma–Poisson predictive distribution. |
| 5. Numerical example | U–V tie followed by another V yields 2–1 under reuse and 1–1 under discard. |
| 6. Benefits and costs | Review and recovery improve in principle. Repeated misinformation can also persist. |
| 7. Counterexample | Disagreement of 0.18 fits both a stable noisy world and a changing error-free one. |
| 8. Team preference | Keep rejected evidence, start with the LLM alone and explore separate conflict uncertainty. |
| 9. Independent assessment | Audit retention is valuable independently of performance. Reuse is testable. Redundant uncertainty penalties risk double use. |
| 10. Proposed decision | High confidence in a separate ledger and deferred refinement. Moderate confidence in reuse. Diagnostics only for conflict. |
| 11. Remaining uncertainty | Historical ascertainment, correlated falsehood and duration of errors after a bad switch. |
| 12. Required experiment | Compare source-only logging, rejected-vote removal, review at equal coverage and future audited histories. |

### E. Alternative frameworks (§§11–12)

| Decision record | Assessment |
|---|---|
| 1. Previous assumption or implementation | A lightweight score was feasible under limited metadata. |
| 2. Observed weakness | Neither legacy rule produces a well-supported probability for the current candidate. |
| 3. Alternatives | Bayesian fusion, evolving source models, state filters, survival, change points, dependency graphs and decision theory. |
| 4. Formulation | Propagate with $\exp(Q\Delta)$, update by report likelihood, then minimize expected loss. |
| 5. Numerical example | At rate 0.2 per year, a symmetric chain has annual endpoint difference 0.165 and jump probability 0.181. |
| 6. Benefits and costs | One coherent prior and explicit uncertainty require identification of destination, emission and timing models. |
| 7. Counterexample | A reporting campaign creates a break without a world event. Zero prior mass blocks recovery. |
| 8. Team preference | Seek a scientifically justified, feasible method and defer ungrounded sophistication. |
| 9. Independent assessment | A categorical filter is the strongest mechanistic rival. It has a large information advantage if given true parameters. |
| 10. Proposed decision | High confidence in using a filter as a conditional benchmark. Defer a fitted probability claim. |
| 11. Remaining uncertainty | Whether enough independent overlapping origins and verified transitions can be acquired. |
| 12. Required experiment | Known-parameter, perturbed-parameter and estimated-parameter comparisons on identical histories, then independent external validation. |

## 20. Essential versus conditional versus future components

| Priority | Include | Defer or reject and why |
|---|---|---|
| Essential for a defensible study | Explicit single-slot scope, event versus correction labels, clock separation, origin and assertion ledger, versioned readout, all candidates, missing-support policy, matched controls, coverage and harms, protected evaluation | Reject unconditional latest-wins as a conclusion, graph changes as evidence, and self-accepted events as verified supervision. Keep simple policies as comparators. |
| Essential to test the mutability hypothesis | Frozen initial estimate and non-LLM controls, neutral and reversed assignments, four configurations, logging of effective disagreements | No mandatory adaptive mechanism in the final resolver. Null or harmful effects justify dropping it. |
| Conditional on data or resources | Smooth and quality-aware comparisons beyond the basic decay reference, known-parameter filter, reliability estimates, calibration, review prioritization, external case audit | Defer learned reliability without overlap and anchors. Do not infer benefit from oracle inputs. |
| Future extensions | Independently audited historical refinement, semi-Markov durations, latent dependencies, plural values, probabilistic scope extraction and downstream RAG integration | Require a separate evaluation for each new assumption. Defer end-to-end claims while extraction and readout vary. |

## 21. Detailed experimental roadmap

| Stage | Work product | Decision gate |
|---|---|---|
| 0. Independent review | Approve targets, error budgets, treatment of unknowns, acceptable scope and research claim. Recover missing experiment provenance. | A missing exploratory script prevents reproducing that pipeline. It need not block a separately specified study. |
| 1. Dataset audit, next Codex task | Map existing fields, validate counts and timelines, compare generator assumptions, document gaps and propose the §16 contract. | Review the visible/private separation, estimands, lineage realism, coverage, blocked splits and costs before construction. |
| 2. Later data preparation | After approval, produce hand cases, process and matched panels under a new version. Publish development manifest, preserve previous data and seal evaluation. | Audit timing, group leakage, negative controls, role balance and feasibility of every denominator. |
| 3. Later mathematical verification | Independently check historical scoring and logging paths, expiry and ties, scope, returns and rejected reuse. Freeze a common sequential evaluator. | Identity at zero adaptation, copy invariance for known copies, no graph-generated support, prefix invariance and historical as-known reconstruction. |
| 4. Development pilot | Run reference policies, ablations, diagnostic panels and paired operating-point comparisons. Estimate precision and effective independent units. | Check that variants differ in practice, determine needed replication and record which comparisons are confirmatory. |
| 5. Locked evaluation | Freeze code, hashes, parameters, safeguards and analysis. Have the custodian run all methods once on the same histories. | Report paired estimates, coverage, harms, failures and uncertainty even for negative results. A material post-lock repair requires a fresh confirmation set. |
| 6. Conditional expansion | Try the state filter under assumptions, add audited history only when available, then test real documents and retrieval. | Separate extraction, matching, time interpretation, resolution, persistence, retrieval and answer errors using the same frozen inputs. |

**Stop or redirect.** If matched indistinguishable prefixes are predicted systematically above their theoretical bound, investigate leakage and sampling variability before making claims. If a model gains only through an artificial prior correlation, report that dependence. If the methods never disagree, the experiment cannot discriminate them. If none beats a simple baseline at acceptable risk, retain that baseline and report the limit. If the event probability is the essential scientific contribution, redirect resources toward ground truth and identifiable measurement before further score engineering.

## 22. Open questions requiring team approval

1. **Mohammad and the professor.** Is the primary result current-state service with separate transition and correction metrics, or must it be a validated probability of genuine world change? The latter requires a different evidence standard.
2. **Mohammad.** Can the team recover generator, training, feature order, prior and lineage definitions, replay commands, threshold-selection logs, seeds, per-event outputs and the 16-row archive difference? Can extraction provide genuine source assertions independently of graph invalidations?
3. **Research team.** Approve the slot scope, strict undated-report treatment, provisional initialization after expiry, behavior for contested incumbents, and delivery versus learning clock. Decide whether anonymous reports may supply a provisional current answer.
4. **Professor and application owner.** What losses are acceptable per 100 genuine, wrong and stale incidents? How costly are a wrong day, a missing day, review, a false switch and a delayed correction? Which safeguards are binding?
5. **Research team.** Approve the common control, A as the primary experimental contrast, the fixed scale choices and non-LLM controls, the proposed coverage panel and the independent-replication rule. Decide whether the team can audit real source histories.
6. **Mohammad and the professor.** Who will hold the locked evaluation, what can be released, and what counts as sufficient evidence to retain mutability, revisit history, or limit the claim to synthetic feasibility?

**Conditional conclusion.** The most defensible immediate contribution is a controlled test of whether an externally supplied mutability ranking improves a time-scoped, provenance-aware and reversible evidence rule. If adaptation adds no robust benefit, retain the simpler rule only if it meets the baseline and safety criteria. Inconclusive evidence warrants a narrower claim. No existing result licenses a calibrated posterior or a claim of downstream RAG superiority.

## 23. Verified references

Numbers in the text refer to this list. Each entry gives the relevant contribution and the limit on its use here. The repository and supplied design are identified separately in §2. None of these publications evaluates the proposed MA-BMF rule.

1. Hirofumi Katsuno and Alberto O. Mendelzon (1991). [On the Difference between Updating a Knowledge Base and Revising It](https://dblp.org/db/conf/kr/kr91.html). KR 1991, 387–394. [Expanded treatment](https://www.inf.unibz.it/franconispace/lib/exe/fetch.php?media=organisation%3Asakt%3A2013%3A6.pdf). Distinguishes changed worlds from corrected descriptions in logic. It supplies no noisy reporting likelihood.
2. Christian S. Jensen, James Clifford, Ramez Elmasri, Shashi K. Gadia, Pat Hayes and Sushil Jajodia (editors), with contributors (1994). [A Consensus Glossary of Temporal Database Concepts](https://doi.org/10.1145/181550.181560). ACM SIGMOD Record 23(1). Defines valid and transaction time. It provides terminology, without deciding whether an asserted date is accurate.
3. Axel Polleres, Romana Pernisch, Angela Bonifati, Daniele Dell’Aglio, Daniil Dobriy, Stefania Dumbrava, Lorena Etcheverry, Nicolas Ferranti, Katja Hose, Ernesto Jiménez-Ruiz, Matteo Lissandrini, Ansgar Scherp, Riccardo Tommasini and Johannes Wachs (2023). [How Does Knowledge Evolve in Open Knowledge Graphs?](https://doi.org/10.4230/TGDK.1.1.11). Transactions on Graph Data and Knowledge 1(1), article 11. Survey of KG evolution and versioning. Graph edits and real events can have different timelines. It offers no validation of a vote weight.
4. Shib Sankar Dasgupta, Swayambhu Nath Ray and Partha Talukdar (2018). [HyTE: Hyperplane-based Temporally aware Knowledge Graph Embedding](https://aclanthology.org/D18-1225/). EMNLP. Demonstrates time-aware graph completion and scope inference. Inferred intervals may be wrong and require separate evaluation at ingestion.
5. Xin Luna Dong, Laure Berti-Équille and Divesh Srivastava (2009). [Integrating Conflicting Data: The Role of Source Dependence](https://www.vldb.org/pvldb/vol2/vldb09-pvldb47.pdf). PVLDB 2(1), 550–561. Models copying and truth jointly. Inference uses shared observations and assumptions about shared errors unavailable in anonymous v2.
6. Xin Luna Dong, Laure Berti-Équille and Divesh Srivastava (2009). [Truth Discovery and Copying Detection in a Dynamic World](https://www.vldb.org/pvldb/vol2/vldb09-335.pdf). PVLDB 2(1), 562–573. Distinguishes freshness, exactness and coverage and models copying over time. Requires meaningful source histories and alignment.
7. Yaliang Li, Qi Li, Jing Gao, Lu Su, Bo Zhao, Wei Fan and Jiawei Han (2015). [On the Discovery of Evolving Truth](https://doi.org/10.1145/2783258.2783277). KDD. Incremental truth and reliability estimates exploit temporal relationships. Smoothing on repeated measurements does not prescribe one decay rate for categorical succession.
8. A. P. Dawid and A. M. Skene (1979). [Maximum Likelihood Estimation of Observer Error-Rates Using the EM Algorithm](https://doi.org/10.2307/2346806). Applied Statistics, JRSS Series C 28(1), 20–28. Estimates observer errors with latent labels under a structured observation model. Changing truth and copied reports require additional modeling.
9. Shahana Ibrahim and Xiao Fu (2021). [Crowdsourcing via Annotator Co-occurrence Imputation and Provable Symmetric Nonnegative Matrix Factorization](https://proceedings.mlr.press/v139/ibrahim21a.html). ICML, PMLR 139. Shows conditions for identifying observer models from co-occurrence information. Its structural conditions must be established for a source network.
10. Junghoo Cho and Hector Garcia-Molina (2003). [Estimating Frequency of Change](https://doi.org/10.1145/857166.857170). ACM Transactions on Internet Technology 3(3), 256–290. Studies change estimation under partial monitoring. A reporting process with mistakes and returns can hide changes differently from monitored web objects.
11. Christopher Jackson (2011). [Multi-State Models for Panel Data: The msm Package for R](https://www.jstatsoft.org/article/view/v038i08). Journal of Statistical Software 38(8). Reviews continuous-time, irregular observations and misclassified states. Valid inference requires adequate state, error and observation assumptions.
12. Lawrence R. Rabiner (1989). [A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition](https://doi.org/10.1109/5.18626). Proceedings of the IEEE 77(2). Forward inference separates hidden state and emissions. Speech applications supply no ingestion-specific transition or emission estimates.
13. Paul Fearnhead and Zhen Liu (2007). [On-line inference for multiple changepoint problems](https://doi.org/10.1111/j.1467-9868.2007.00601.x). JRSS Series B 69(4), 589–605. Provides exact and approximate online filtering for a class of segment models. A detected distributional break need not be a change in the world.
14. Tilmann Gneiting and Adrian E. Raftery (2007). [Strictly Proper Scoring Rules, Prediction, and Estimation](https://doi.org/10.1198/016214506000001437). Journal of the American Statistical Association 102(477), 359–378. Establishes properties of probabilistic scoring rules. The event being scored and the target population still need definition.
15. Ananya Kumar, Percy Liang and Tengyu Ma (2019). [Verified Uncertainty Calibration](https://papers.nips.cc/paper_files/paper/2019/hash/f8c0c968632845cd133308b1a494967f-Abstract.html). NeurIPS 32. Analyzes calibration measurement and sample demands. A small binned estimate provides limited evidence, especially under selection and dependence.
16. Charles Elkan (2001). [The Foundations of Cost-Sensitive Learning](https://ijcai.org/proceedings/2001/133). IJCAI. Formulates classification decisions using costs. The actual costs of delay, abstention and repeated switches remain application choices.
17. A. Colin Cameron and Douglas L. Miller (2015). [A Practitioner’s Guide to Cluster-Robust Inference](https://doi.org/10.3368/jhr.50.2.317). Journal of Human Resources 50(2). Explains within-cluster dependence and few-cluster difficulties. The proposed replay resampling plan is a project-specific application.
18. Michael Zhang and Eunsol Choi (2023). [Mitigating Temporal Misalignment by Discarding Outdated Facts](https://aclanthology.org/2023.emnlp-main.879/). EMNLP. Uses fact-duration prediction to reduce stale information in QA. This does not demonstrate that a competing incoming value is true.
19. Constanza Fierro, Nicolas Garneau, Emanuele Bugliarello, Yova Kementchedjhieva and Anders Søgaard (2024). [MuLan: A Study of Fact Mutability in Language Models](https://aclanthology.org/2024.naacl-short.67/). NAACL-HLT, short papers. Finds mutability-related differences in representations, confidence and updating. These categories are not calibrated annual transition rates.
20. Jonas Wallat, Wolfgang Nejdl and Sandipan Sikdar (2026). [When Facts Change: Temporal Knowledge Conflict Resolution in LLMs](https://aclanthology.org/2026.findings-acl.103/). Findings of ACL. Explicit mutability reasoning did not improve factual accuracy in the studied setting. Memory–context conflict at inference differs from sequential storage.
21. Jie Ouyang, Tingyue Pan, Mingyue Cheng, Ruiran Yan, Yucong Luo, Jiaying Lin and Qi Liu (2025). [HoH: A Dynamic Benchmark for Evaluating the Impact of Outdated Information on Retrieval-Augmented Generation](https://aclanthology.org/2025.acl-long.301/). ACL, long papers. Shows that stale context can harm generation even alongside correct information. Versioned QA evidence cannot supply independent reporting lineages for this resolver by itself.
