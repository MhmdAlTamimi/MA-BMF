# MA-BMF Phase 3.1 — Experimental protocol

**Status** — Proposed for research-team approval · 30 December 2026  
**Scope** — Ingestion-time resolution of a single-valued fact in an evolving RAG knowledge base  
**Evidence base** — [Phase 3 investigation](MA-BMF_Phase_3_Research_Investigation.md), combined Phase 1–2 research design, repository snapshots and recorded artifacts in §8

## 1. Executive summary

**Research question.** Given the same incoming claims, does a predicate-level estimate of mutability improve the trade-off between accepting genuine changes and avoiding false or outdated values, beyond temporal evidence alone?

**Proposed decision.** Compare a temporal evidence rule with a version that lowers the switching threshold for more mutable predicates. Require a unique challenger with positive support and a strictly positive lead. Use a fixed, rescaled annual estimate from the existing cache. A challenger can win even for a nearly immutable fact. The output is a heuristic decision margin in log-evidence units. Its sign determines whether the evidence clears the switching boundary.

**Minimum experiment.** Run four reference rules (E0), evidence alone (E1), temporal evidence (E2), temporal evidence with mutability (E3) and a paired rejected-evidence ablation (E5). Use 432 independent synthetic slots for development and 432 fresh slots for locked evaluation, plus 36 targeted cases per split. Keep the original Wikidata streams intact. Compare E2 and E3 on the same slots, with identical evidence, timing, eligibility, state readout and tuning budget. Use the 216 heterogeneous slots as the primary test and the other 216 as a negative control.

**Critical design choice.** Half the slots deliberately make predicate type uninformative about the outcome. The other half allow different change frequencies across predicate groups. A gain in the second setting would establish conditional usefulness under that assumed relationship. A gain in the first setting deserves investigation for imbalance, leakage or chance. Neither setting establishes natural-world prevalence.

**Verified finding.** The existing streams favor waiting for corroboration. In development, 36 of 61 genuine changes have another report of the same value, compared with zero of 31 wrong or outdated reports. The supplement crosses repetition and copying with all three outcomes. It also tests cases where the system starts wrong.

**Proposed stopping rule.** Require a practically meaningful paired benefit with uncertainty and separate recall, error and recovery safeguards (§7). A null result, a harmful trade-off or insufficient precision is an acceptable outcome. Defer historical refinement (E4) until independent, dated evidence about transitions and observation coverage exists. Treat Graphiti integration as conditional.

**Status of evidence.** The numerical checks below use invented inputs or existing artifacts. The proposed dataset, replay and locked evaluation remain future work. The recommendations and numerical decision limits require approval.

### How to read the evidence

- **Verified finding** identifies something checked against source, records or the supplied documents. Historical numbers attributed to the investigation retain its definitions.
- **Literature-supported conclusion** identifies a conceptual or methodological result from a cited source.
- **Mathematical observation** follows from the equations or a constructed example.
- **Assumption** specifies a condition of the experiment. **Hypothesis** states a prediction that can fail.
- **Proposed decision** specifies a rule to freeze. **Unverified explanation**, **missing information** and **unresolved question** identify different sources of uncertainty.

## 2. What the existing evidence establishes

The combined Phase 1–2 design distinguishes general changeability from a particular claim, proposes revisiting decisions, and separates conflict decisions from downstream QA. Its Phase 2 methodology describes a weighted sigmoid and probability calibration. The executable W1 score adds log-transformed history terms. For a numerical baseline, the pinned implementation and run settings take precedence over the schematic equation in the paper.

**Literature-supported conclusion.** A world transition requires an update. Correcting a mistaken description of a stable world requires revision. Both can change the accepted value, so their denominators must stay separate. [Katsuno and Mendelzon, *On the difference between updating a knowledge base and revising it*](https://doi.org/10.1017/CBO9780511526664.007)

**Literature-supported conclusion.** Copying and stale reports can propagate the same error across sources. Counting distinct publishers as independent votes can therefore be misleading. This motivates controlled dependence tests and a provenance ablation. [Dong, Berti-Équille and Srivastava, *Truth Discovery and Copying Detection in a Dynamic World*](https://www.vldb.org/pvldb/vol2/vldb09-335.pdf)

### 2.1 Historical data audit

**Verified findings.** I counted later observations sharing the exact slot and value ID in the committed v2 streams, strictly after the index row in stream order. A later report can itself be wrong. I also checked the publication date against the stored periods.

| Historical diagnostic | Development | Historical test |
|---|---:|---:|
| Documents | 317 | 318 |
| Observed slots / timeline entries | 54 / 55 | 63 / 63 |
| Genuine changes with any later same-value report | 36/61 | 30/57 |
| Genuine changes with a later true same-value report | 28/61 | 24/57 |
| Wrong claims with later same-value report | 0/10 | 0/19 |
| Outdated claims with later same-value report | 0/21 | 0/19 |
| Unknown current truth at publication | 2 | 0 |

The two gaps are DEV0107 and DEV0267. Both are labeled outdated in the original stream. Keep the labels for historical reproduction and flag the two rows as unknown for new truth-dependent metrics. The 92-row history diagnostic includes both. Only 16 observed development slots contribute the 61 changes, according to the investigation. Repeated text is common and the stream lacks a source-independence field.

**Verified mechanism.** The v2 builder samples true confirmations at 0.25 per year, outdated restatements with probability 0.30 after changes, and wrong claims at 0.05 per true document. It draws wrong values outside the slot's known history. These rules make outcome, frequency and novelty dependent. A repeated value may even be an outdated restatement. The historical test already has recorded outputs. Use its counts only to diagnose construction.

**Historical results from the investigation, §2.** The original E4/W1 run accepted 9/61 genuine changes and 1/31 wrong or outdated claims, with 192/317 correct state snapshots. The second run accepted 37/61 and 3/31, with 255/317 correct. The original used its accepted store. Applying the graph readout to that trace gave 166/317. The second used graph edges. The selected first-judgment sets were 87 and 64, with seven negatives in each. These historical numbers combine extraction, conflict detection, policy and readout. They provide context for the replay and cannot identify the contribution of mutability.

**Verified finding.** Across 87 original conflict inputs, mean initial mutability was 0.639425 and refined mutability was 0.166836. All 87 decreased. Forty-nine conflicts had recomputations, with 11 decision flips. The export preserves initial inputs but updates the top-level belief and decision. Use the original inputs for first judgments and the last recomputation for final beliefs.

**Unverified explanation.** Pooling elapsed spans from other slots while recording few changes can suppress the original score. The average decrease contributes about −2.36 to the W1 logit with other terms held fixed. The size of its effect on sequential recall remains unknown because changing a decision also changes subsequent history.

## 3. Mathematical verification

### 3.1 Change propensity and claim truth

Let $C$ denote a world transition in an interval, $R$ an incoming conflict and $V$ the event that the challenger is currently true. Even the simpler target

$$
P(C\mid R)=\frac{P(R\mid C)P(C)}{P(R\mid C)P(C)+P(R\mid\neg C)(1-P(C))}
$$

requires an observation model. For $P(C)=0.2$ and $P(R\mid C)=0.8$, a false-conflict probability of 0.05 gives 0.80, while 0.40 gives 0.333. Both use the same change propensity. A true correction can occur under $\neg C$, and an incorrect report can arrive after a real change. A third value may be true. Thus even a calibrated transition prior would leave $P(V\mid R)$ unidentified here.

**Assumptions.** Each slot has one current value or an unknown state. Reports are positive assertions. A report supporting one value competes with the others only when it concerns the same current slot. Equal weight per distinct origin is a simplifying assumption. Source accuracy, independence and truth are separate properties.

### 3.2 Evidence and temporal eligibility

At arrival time $t$, use only the observed prefix for the affected slot. Let $I_t$ be its eligible, reusable observations. For each distinct origin group $g$ and value $v$ use

$$
E_v(t)=\sum_g \max_{i\in I_t\,\colon\, g_i=g,\,v_i=v} w_i(t),
\qquad S_v=\log(1+E_v),\qquad M=S_{v^*}-S_u.
$$

An empty maximum is zero. Membership in the eligible set follows the stated intervals, independent of numerical decay. If all effective scores are zero, retain an eligible incumbent or leave the state unknown. $u$ is the incumbent and $v^*$ is the strongest eligible nonincumbent. Use natural logs. Each assertion enters one value's support. Its competing effect is expressed through comparison. Subtracting the same reports again as explicit contradictions would duplicate their influence. A third value competes for selection through its own score. With several plausible rivals, a unique leader can win by a small gap over the runner-up. Report the winner–runner-up gap and the frequency of such ambiguous switches.

**Proposed temporal rules.**

1. Arrival controls availability. Process by UTC arrival and a preassigned stable sequence number. Evaluate after every row. No decisions between arrivals. A delayed document cannot revise a previously recorded state.
2. A stated validity interval is half-open $[a,b)$. Exclude a claim from current evidence when a known start is in the future or a known end has passed. Retain it in the audit. A future start may become eligible at the next slot arrival. A known end invalidates only the corresponding assertion. Use only boundaries stated by the source.
3. Use the assertion's reference time $r_i$ for freshness, falling back to publication and then arrival. Record the fallback. A historical point assertion explicitly scoped to a past date is archival only. An old observation presented as current can still be eligible. A validity start can describe a long tenure and is a poor substitute for the date of a fresh confirmation. Quarantine impossible timestamps and malformed intervals before scoring, with counts. Require reference ≤ publication ≤ arrival when present, except for explicitly scheduled future validity. Use arrival as the upper bound when publication is missing. A future validity start is allowed for an advance announcement. The announcement's reference time is the date of the report.
4. E1 uses $w_i=1$. E2 and later use $w_i=2^{-(t-r_i)/H}$ with age in days, initially $H=365$ days. A smooth half-life avoids arbitrary window-boundary jumps. One year is a convenient scale for multi-month and multi-year examples, with a shared sensitivity check. A hard window would drop all support at its boundary. E1 supplies the no-decay control. It is an assumption about relevance. A fresh report about an old fact can still be false.
5. Canonicalize known copies to their original reference time. Republication alone cannot refresh support. With a repeated origin and a genuinely newer observation, the maximum replaces the old contribution. Distinct reports from that origin still count at most once per value. A group asserting different values can support both at different times. Flag this in the trace. Unknown origin falls back to source ID, then observation ID with an explicit missingness flag.
6. Keep all eligible history for revisable variants. Returning values can gain new support, but expired reports remain excluded. An old unbounded report can still influence a return. Record its age and contribution. A newly accepted value receives no synthetic vote.

**Mathematical observation.** With no new reports, a common decay factor preserves raw evidence ordering but shrinks the log margin toward zero. A long gap alone cannot manufacture support. If an old incumbent has one report ten half-lives ago, its weight is $1/1024$. One fresh challenger has margin 0.692. A long silence is not a verified period of stability.

### 3.3 Formulations A, B and C

| Formulation | Switching rule, after candidate selection | Interpretation |
|---|---|---|
| A — additive adjustment | $D=M+\alpha(2q-1)>0$ | Shift the decision boundary by up to $\alpha$ in either direction. |
| B — threshold | $M>\tau(q)$, where $\tau(q)=\tau_0+\alpha(1-2q)$ and $0\le\alpha\le\tau_0$ | Charge a bounded switching cost and require a positive lead. |
| C — evidence control | $M>\tau_0$ | Same comparison with $\alpha=0$. |

**Mathematical observations.**

- A is exactly a threshold rule with threshold $\alpha(1-2q)$. For $q>0.5$ it permits a negative margin. At $q=0.9$, $\alpha=0.25$ and $E_u=1.4,E_{v^*}=1$, the challenger wins with $D=0.0177$. A tied incumbent and challenger would also switch. Requiring support alone prevents a zero-evidence switch but leaves both behaviors possible.
- B and an additive score with a common intercept $-\tau_0$ are algebraically identical. The substantive choice is the nonnegative threshold and the strict comparison. A positive lead sacrifices some genuine changes with sparse support. It prevents a generic estimate from selecting a value with weaker evidence. An incumbent and one fresh challenger can have equal support even when the world changed. A tie-breaking policy favoring the newest report would improve recall in those cases and accept an observationally identical false claim. Record tied genuine and false cases separately.
- A high prior could justify acting on weaker evidence when missed updates are disproportionately costly or when a calibrated observation model supports the decision. Under equal costs and unknown source reliability, the positive-lead constraint is a conservative starting point. An additive prior term would have a probabilistic justification for calibrated log likelihood ratios and log prior odds under a specified model. Here $M$ is a log ratio of smoothed effective counts. The bounded shift is a policy choice. It applies equally to every challenger and cannot rank two challengers.
- $\log(1+E)$ is increasing and concave. Its derivative is $1/(1+E)$ and its second derivative is $-1/(1+E)^2$. It has no finite ceiling, but an extra unit adds 0.693 at zero and 0.00985 at 100. The transformation dampens volume and preserves ranking. For equally reliable, conditionally independent binary reports, a likelihood model could instead accumulate a constant log likelihood ratio per report. The log of a count has a different interpretation. It cannot distinguish ten independent errors from ten accurate reports.
- B requires $E_{v^*}-E_u>(e^{\tau(q)}-1)(1+E_u)$. With $\tau=0.25$ and $E_u=100$, a lead above 28.69 is required. With $E_u=1$ the required lead is above 0.568. This creates genuine lock-in risk in E1 and in high-volume bursts. At zero threshold, log and raw evidence give identical ordering.
- With $E_u=1$ and $E_{v^*}=2$, $M=0.4055$. At $\tau_0=0.25,\alpha=0.10$, even $q=0$ permits recovery. A single equally recent correction ties and fails. A truthful report cannot always overcome a well-supported false incumbent. Track recovery by incumbent support and the fraction of changes blocked by ties or the threshold.
- Using $q(t)=1-e^{-\lambda\Delta t}$ alongside decay would let the same gap both reduce old support and lower the switching threshold. Those effects might represent different processes in a fitted model. Their joint interpretation is unidentified here. Hold $q$ fixed per predicate in E3 and vary only evidence age.

**Recommendation.** Use B with C as its nested control. Keep the log for continuity with Candidate C and to limit marginal sensitivity to count inflation. Record raw leads as well. As a prespecified sensitivity, replace the log margin by a raw lead in both arms. This tests whether saturation causes failures. Use the grid in §7.1 to select thresholds on development only. This is a transformation check, so a fourth model family is unnecessary. The output $M-\tau(q)$ is a signed decision margin. A score or threshold of 0.25 has no direct interpretation as a 25% probability of truth. A positive margin authorizes a switch after eligibility and uniqueness checks.

### 3.4 Isolated numerical checks

The table uses A with $\alpha=0.25$, B with $\tau_0=0.25,\alpha=0.10$ and C with $\tau_0=0.25$. These are illustrative values. Decisions use full precision. A assumes a unique supported challenger except for the diagnostic zero row.

| Case | $E_u$ | $E_{v^*}$ | $q$ | $M$ | A score | B threshold | A / B / C |
|---|---:|---:|---:|---:|---:|---:|---|
| Equal support, high mutability | 1 | 1 | .9 | .000 | .200 | .17 | switch / hold / hold |
| Stronger incumbent | 2 | 1 | .9 | −.405 | −.205 | .17 | hold / hold / hold |
| Weak challenger, high mutability | 1.4 | 1 | .9 | −.182 | .018 | .17 | switch / hold / hold |
| Modest positive lead | 1 | 1.3 | .9 | .140 | .340 | .17 | switch / hold / hold |
| Same evidence, low mutability | 1 | 1.3 | .1 | .140 | −.060 | .33 | hold / hold / hold |
| One fresh report versus one half-life-old report | .5 | 1 | .9 | .288 | .488 | .17 | switch / switch / switch |
| Same gap, low mutability | .5 | 1 | .1 | .288 | .088 | .33 | switch / hold / switch |
| Two independent reports, immutable correction | 1 | 2 | 0 | .405 | .155 | .35 | switch / switch / switch |
| Three genuine reports or three independent errors | 1 | 3 | .1 | .693 | .493 | .33 | switch / switch / switch |
| One report and two known copies | 1 | 1 | .1 | .000 | −.200 | .33 | hold / hold / hold |
| No evidence for either value | 0 | 0 | .9 | .000 | .200 | .17 | no candidate in all three |
| Fresh report after ten half-lives | .000977 | 1 | .1 | .692 | .492 | .33 | switch / switch / switch |
| Large counts, one extra report | 100 | 101 | .9 | .010 | .210 | .17 | switch / hold / hold |

**Additional checks.** With incumbent A at 1 and rivals B at 2 and C at 2, defer because the rivals tie. With C at 1.5, B wins under B at $q=0.1$. If B is incumbent and a former A has expired support, two fresh A reports against one B give $M=0.4055$ and permit A → B → A. If A has only one new report, the tie holds. A new report from a previously rejected candidate can cross the threshold on its second distinct origin. A copy cannot do so through count inflation. If no reports arrive, the last decision stands. At the next readout an explicitly expired incumbent is cleared if it has no remaining eligible support.

**Unresolved question.** Is the conservative behavior acceptable for single reports? Measure immediate recall, recovery, and the number of genuine changes that never acquire a positive lead. A high rate of these failures would motivate revisiting the rule before integration.

## 4. Sequential replay and configurations

### 4.1 Common contract

**Proposed decision.** Each method receives the same immutable prefix in arrival order. It owns its state, history and evidence view. A slot has at most one accepted value. The evaluator reads that value after every arrival, with a separate action and reason. Initialization accepts the first eligible value without counting a switch. If only historical claims have arrived, the state is unknown. When all eligible support for an incumbent expires, clear it and initialize from the unique strongest eligible value, if any. Record expiry and reinitialization separately from a contested switch. Use the same eligibility wrapper for E0. For future-start assertions, add them to the eligible set on the next slot arrival at or after the start. If several become eligible simultaneously, process them in original arrival order before the new report, with one final state readout.

- **Accept** initializes or switches to the winning value. An accepted challenger can be an earlier observation. Record which report triggered the decision and which value won.
- **Retain** keeps the incumbent on confirmation, an ineligible arrival or insufficient margin. An eligible challenger below threshold is rejected for this decision.
- **Defer** records a tie for strongest challenger, or insufficient information to initialize. Keep the incumbent if eligible. A tie with the incumbent is a retain. Unknown state counts as incorrect at known-truth checkpoints. Retain and defer both count as missed opportunities when the state is wrong.
- Compare all eligible nonincumbents on each eligible arrival, including confirmations. If the leading challenger ties another challenger within $10^{-12}$ in score, defer only when it would otherwise win. Switch only if $M-\tau>10^{-12}$. Ignore ineligible arrivals as triggers except for scheduled eligibility changes. Read current eligibility at each arrival. Preserve earlier outputs as recorded.
- In E0, a current assertion is compared only with the incumbent. Initialization after expiry uses the most recent eligible assertion by arrival, then sequence number. For the retain rule, keep the initial value while eligible. These conventions affect only the expiry stress tests. The core has one initial incumbent and no explicit expiry.

**Controlled variables for every row below.** Same streams, inputs, time unit, order, validity gate, copy metadata, initial-state convention, check points, missingness policy and evaluator. Use the same paired slots and frozen labels. E0 has its own historical state updates. E1–E3 and E5 share the evidence definition, winner selection and tie policy. Each experiment reports the entire metric panel in §6. The table highlights the diagnostic of greatest interest.

| Configuration and question | Independent variable, inputs and action | Hypothesis and potential failure | Comparison and diagnostic |
|---|---|---|---|
| E0-L — How far does recency go? | Latest eligible arrival wins, even when its reference date is old. | Immediate response to changes. Vulnerable to false reports and delayed arrivals. | Reference for recall, false adoption and switches. |
| E0-R — What does inertia buy? | Keep first eligible value until explicit expiry. | Few false switches. Persistent initial errors and missed transitions. | Reference for state accuracy and recovery. |
| E0-W — Does the original history score help? | Apply W1 to current conflict with five-year cache, pooled history and latest-pair reconsideration (§4.2). | Relevant tenure may help. Pooled exposure can suppress genuine changes. | Compare with E0-L/R on recall and score terms. |
| E0-P — Does time since acceptance suffice? | Use annual cache, accepted changes and elapsed publication time (§4.2). | Rare changes may be screened out. Early corrections can be blocked. | Compare with E0-W on recovery and false adoption. |
| E1 — Does accumulated support help? | C, unit weights, distinct origins, eligible history, retain rejected support. | Corroboration may improve recovery. Old evidence and repeated errors can dominate. | E0 references. Inspect burst-end recall and persistent false adoption. |
| E2 — Does freshness help? | E1 with exponential age weights, same threshold for the component contrast. | Less inertia after long gaps. Fresh misinformation may displace accurate history. | E2−E1 by reference age, delay and stale reports. |
| E3 — Does initial mutability help? | E2 with B, frozen predicate index and bounded threshold shift. | Better discrimination when predicate predicts genuine change. Possible harm under unrelated or reversed priors. | **Primary E3−E2**, paired balanced accuracy, recall, false and stale adoption, recovery. |
| E4 — Would additional history help? | Deferred. Replace the fixed index using independent historical audits under §4.4. | Additional information could improve a poor prior. Sparse or selected coverage could mislead. | E4−E3 at fixed settings, by audit coverage and correction rate. |
| E5 — Does retaining rejected support help? | For E2 and E3 separately, turn off future reuse of rejected evidence. Freeze all parameters. | Reconsideration may recover missed changes and compound misinformation. | Reuse minus discard within each arm. Measure later acceptance, wrong-state duration, switches and repeat errors. |

The E labels here are Phase 3 configurations. The historical E4/W1 label refers to the original full sigmoid.

### 4.2 E0 baseline fidelity

**Verified implementation.** Both branches provide pure Python scoring functions in different versions of `src/mabmf/belief.py`. Pin each by commit and load under separate module names. Preserve their mathematical definitions, settings and units. Report the following as **structured adaptations**. The original policies depend on extracted edges, graph invalidation, UUIDs and episode hooks. A structured row supplies a different conflict trigger.

**E0-W — original W1.** Use `FactHistory`, `compute_belief`, `CONFIGS["E4"]`, `WEIGHT_SETS["W1"]`, `belief_stated`, zero starting count and threshold 0.50. Let $T$ be the sum of elapsed years for the slot and other already observed slots with the same predicate. Let $n_f,n_p$ be their credited changes. For $T>0$,

$$
m_{obs}=1-e^{-5(n_f+n_p)/T},\qquad m=\frac{5m_0+Tm_{obs}}{T+5}.
$$

Use $m=m_0$ at zero exposure. With $c$ years since the last accepted change and $s$ years since the incumbent was last seen, apply

$$
b=\sigma[-3+5m+0.5\log(1+n_f)+0.25\log(1+\max(0,c))+0.75\log(1+\max(0,s))].
$$

Accept at $b\ge0.50$. Use 365.25 days per year. Preserve the original `FactStore.history_numbers` and `ended_periods` behavior, including maximum credit per ended value, unit credit for a stated end, otherwise the maximum recorded belief of a conflict away from that value. Exclude the current value's inferred ending from its own history. Preserve first-seen fallbacks and latest-pair recomputation on later mentions of either value, excluding that conflict during recomputation. A new conflict retires the previous live pair. Use the original store's change activation and flip semantics. Record credited counts, dates and every recomputation.

**Adapter decisions.** Map slots and values to stable keys. Use publication as the document clock, falling back to arrival. Use a stated start for the change date when available, otherwise document time. Insert only observed past-period ends. Reproduce the branch's order of judging and recording a report. Compare the incoming value with the accepted value on every eligible structured disagreement, including repeats. On a later mention of either live value, record the observation and recompute that pair before comparing the trigger with the resulting incumbent. For a new third value, judge it before recording the observation. This structured ordering replaces Graphiti's distinction between a flagged edge and a re-mention. The original policy also suppresses some earlier or nonoverlapping periods. Here the common eligibility gate controls those cases. Record these differences explicitly. Allow same-predicate pooling only over ingested prefixes within the split. A late document needs explicit tests for time filters and negative durations. For full fidelity, use the original store in memory or a temporary path and verify it against the exported history inputs. Report any adapter divergence separately.

**E0-P — second approach.** Use `chance_of_change` with strength $k=1$ and threshold 0.25. Clamp the annual estimate $p$ to $[0,0.999]$. A zero prior returns zero speed and zero score. Otherwise, for $N$ accepted replacements, exposure $T$ since the first document and $\delta$ since the last acceptance in years,

$$
\lambda_0=-\log(1-p),\qquad
\hat\lambda=\frac{k+N}{k/\lambda_0+\max(0,T)},\qquad
b=1-e^{-\hat\lambda\max(0,\delta)}.
$$

Apply the same publication clock and first-document initialization. Accept at $b\ge0.25$, then increment $N$ and reset the last-change date. Otherwise retain and discard the challenger from the policy state. Confirmations do not reset this clock. Every eligible disagreement substitutes for Graphiti's same-fact invalidation trigger. Test the zero prior, negative durations and the VimpelCom and Canada examples from the branch tests.

**Mathematical observation.** With $N=0$, $T=\delta$ and $k=1$, the limiting score is $1-e^{-1}\approx0.632$ for positive $p$. At $p=0.01$ it takes about 40 years to reach 0.25. These scores use accepted decisions as history. The E3 rule can correct a low-mutability incumbent using new evidence without requiring an accepted transition first.

**Verification gate.** Match saved function inputs and outputs to $10^{-12}$ and test decisions at equality. Check the adapter against hand-worked histories, including a flip and a repeated rejection. Report historical end-to-end figures in a separate table. A successful arithmetic check establishes score reproduction only. Keep fixed historical settings for E0. A development-only threshold sweep is a secondary comparison and must replay from the start at each cutoff.

### 4.3 Initial mutability and the primary contrast

**Verified finding.** Both development caches contain seven predicate-only responses tagged by relation with model label `claude-opus-5-5`. The prompts request at least one change in five years and in the next year, respectively. The exact scores below come from `mutability_cache.jsonl` under the two recorded MA-BMF runs.

| Predicate | Five-year E0-W | Annual E0-P and E3 input | E3 index $q$ |
|---|---:|---:|---:|
| P36 capital | .02 | .01 | 0 |
| P19 birthplace | .02 | .01 | 0 |
| P35 head of state | .60 | .12 | .34375 |
| P169 CEO | .60 | .13 | .375 |
| P488 chairperson | .65 | .22 | .65625 |
| P6 head of government | .72 | .25 | .75 |
| P286 head coach | .85 | .33 | 1 |

**Proposed decision.** Use $q=\operatorname{clip}((p-0.01)/0.32,0,1)$ for E3. This stretches the recorded annual range to a relative index. It amplifies differences and depends on this predicate vocabulary. Freeze the endpoints, cache digest, prompt, model label, tag-to-predicate mapping and exact output fields before generation. The annual cache is Git blob `3533772f9807e78b0fc26eddff22730fc7d0458f` and the five-year cache is `492ad637b550500f51a629a3746ae32b482b72ea`. No entity, value, future history or labels enter the mapping. Converting the five-year estimates to annual values would require an additional hazard assumption. Keep both horizons separate. Use a neutral $q=0.5$ for an unmapped predicate in E3 outside the core and report it. Require full coverage for E0-W/P and the core. Log missing priors and halt the affected comparison.

**Hypothesis.** The relative ordering carries information about when a conflicting report is a genuine transition. The cached numbers are uncalibrated and vary across seven kinds of facts only. Compare a constant index, a frozen permutation of the six predicate scores and the unscaled annual scores as sensitivity checks. A constant index of 0.5 must exactly reproduce E2 decisions at the same threshold. An unscaled index shifts most thresholds upward, so report its mean threshold as well as its performance. The primary estimate concerns the cached predicate signal in these domains.

### 4.4 Historical refinement and evidence retention

**Proposed decision — postpone E4.** The existing v2 timelines provide evaluator truth. Reports and accepted histories alone do not establish observation coverage or verified transitions. The auxiliary tables lack documented historical feature construction. A long gap, repeated claim, stated end or accepted switch cannot establish the numerator and exposure needed for a rate estimate.

**Conditional future E4.** If independent audits become available, use only completed, nonoverlapping one-year coverage intervals with an audit published before the decision. Count $n$ covered years and $k$ years with at least one independently verified transition. Deduplicate events by episode and count returns as separate transitions when verified. Exclude corrections, unknown coverage and incomplete intervals. A simple shrinkage check is

$$
p'=p+\min\{0.25,n/(n+5)\}(k/n-p)
$$

for $n>0$, otherwise $p'=p$. Map $p'$ using the frozen E3 transform and cap the change in $q$ at ±0.15. Keep the original E3 threshold parameters. This is a bounded heuristic for an annual indicator. Even verified audits can be selectively sampled. Measure coverage, prior displacement and performance on audited and unaudited slots. Require a predeclared independent audit source before activating this experiment.

**E5 — exact evidence boundary.** Append every arrival to the audit ledger. In the reuse arm all eligible observations remain available. In the discard arm, include an incoming eligible report for the current decision. If its value differs from the resulting accepted value, remove that report from future scoring, including after deferral. On a switch keep prior accepted evidence and the winning report. Never restore a discarded report through a later query. Ineligible records follow the common temporal gate. Keep a minimal origin registry in both arms so an identified copy cannot masquerade as a new independent source. A copy of discarded support contributes zero in the discard arm. A genuinely new report from the same source can contribute on its own. Preserve audit IDs, timestamps and reasons outside the resolver's evidence view. A previously rejected value can still win from fresh evidence.

**Ablation check.** With a unit incumbent and two simultaneous independent challenger reports, the first ties. Reuse gives the second report a margin of 0.4055. Discard gives another tie. Under a common threshold of 0.25, the outcomes differ. This is desirable for genuine corroboration and harmful for a shared error. Use the same observation schedules for both outcomes.

## 5. Controlled supplement and leakage prevention

### 5.1 Minimum design

**Proposed decision.** Keep v2 development for diagnostics. Generate a new structured supplement under a separate namespace. A unit is one independent entity–predicate sequence with its own truth history, sources and values. Use one primary incident per slot. Sample synthetic schedules and source lineages independently across slots. The only shared inputs are the fixed predicate vocabulary, cache and declared design parameters.

| Factor | Levels per split |
|---|---|
| Predicate | Six changing-capable relations in §4.3. P19 reserved for correction stress tests. |
| Outcome regime | Balanced control and heterogeneous change frequencies. |
| Report pattern | Single, three independently originated reports, one original plus two copies. |
| Timing | Short and long gaps since the incumbent report. |
| Replication | Six independent slots per predicate × regime × pattern × gap block. |

This yields $6\times2\times3\times2\times6=432$ core slots per split. Assign the six outcomes in a block before the observation generator draws arrival times and identifiers. Randomize the assignment independently within blocks.

| Regime | Genuine change | Wrong value | Outdated value | Purpose |
|---|---:|---:|---:|---|
| Balanced, each predicate | 2 | 2 | 2 | Negative control for predictive value of predicate. |
| Heterogeneous, P36/P35/P169 | 1 | 3 | 2 | Lower transition frequency. |
| Heterogeneous, P488/P6/P286 | 3 | 1 | 2 | Higher transition frequency. |

Each regime contributes 72 cases per outcome. Every predicate has true changes, wrong claims and stale reports, including all three report patterns. The two groups are a **simulation assumption** based on broad domain categories. They align with the cached ranking, so a gain under heterogeneity is conditional on that alignment. Use fixed group assignments, independent of any resolver output. A reversed assignment is a recommended stress test. The balanced regime makes the outcome independent of the predicate within each report-pattern and gap block. With the same conditional distribution of observations across outcomes, a method has no population-level information for distinguishing them beyond the design's prevalence. A positive effect under heterogeneity tests whether the resolver can exploit a useful signal. A null or adverse effect remains possible.

**Construction rules.**

1. Assign an opaque slot, initial value U and candidate V. Give the resolver one current report of U. For a genuine transition, move world truth from U to V before the first conflicting observation. For a wrong claim, U remains true and V has never been true. For a stale report, V was true in an earlier period before U. Keep that earlier period in evaluator truth only. The report presents V as current. A return with visible prior history is a separate stress test.
2. Draw the first conflict reference gap from 30–180 or 270–730 days after the initial report. Draw an arrival lag from 0–7 or 30–90 days. Assign three prompt and three delayed slots per block by a random permutation independent of outcome. Check that both delays occur for all outcomes in aggregate. Draw the world transition before the reference time and after the initial assertion. Keep truth fixed through the follow-up. No schedule uses a score or a threshold.
3. For repeated reports, draw two distinct follow-up offsets within 1–21 days after the first report. Independent reports have distinct source and origin IDs and fresh references. Copies have distinct publisher IDs, a shared origin and the original reference. Use the same publication and arrival schedule distribution for all outcome classes. Randomize values and IDs before serialization. Reports of an error can be independently produced under a common wrong assumption. Source independence alone carries no correctness guarantee.
4. Give each sequence two later reports of the actual current value from fresh origins at 30–60 and 90–120 days after the last burst arrival. Use these to evaluate correction and persistence only. The burst is the first conflicting report and its zero or two repetitions. In the core, the first and second follow-ups occur after every burst arrival, with publication and reference at arrival. Never expose burst boundaries or follow-up roles. A single-report incident has one report during the decision window. The later checkpoints distinguish immediate performance from eventual recovery.
5. Match observable fields across outcomes, including delay, missingness, source count and interval visibility. For the core, use current assertions without explicit validity bounds. Set the first publication equal to the reference time. For a burst, draw increasing publication offsets and use a common delivery lag, so the first original precedes every copy. Use the same lag distribution for the two additional reports across all outcomes. Preserve an archival truth timeline to classify stale claims. A delayed claim can still be true at arrival. Supplementary cases vary that condition.
6. Represent sources and values as opaque IDs, with no shared IDs across splits. Generate every slot independently of other slots' truth and source errors. Keep independent reports, exact copies and correlated reports distinct. A correlated group can share a latent mistake without sharing a visible origin. Only the evaluator sees that dependence.

**Mathematical observation — information limit.** A false report and a genuine transition with the same visible prefix are indistinguishable to any deterministic policy. Assume independent slots and equal conditional distributions of visible prefixes across outcomes within each block. At burst end, the balanced control then has expected balanced accuracy of at most 0.50. In the heterogeneous regime, 54/72 genuine cases and 54/144 negative cases belong to the high-frequency group. Accepting just that group gives recall 0.75, false adoption 0.375 and balanced accuracy 0.6875. For the high-frequency group, the share of positive incidents exceeds the share of negatives. The reverse holds for the low-frequency group. This is the optimal group-based classification under those assumptions. The equal-weight mixture has an expected ceiling of 0.59375. These bounds concern the design distribution, not realized samples. They assume the resolver has no access to the outcome allocation of other slots.

**Proposed decision.** Use the heterogeneous regime as the primary test of whether the rule exploits an informative predicate signal. Use the balanced control to test the cost of an uninformative signal. Report the pooled estimate as a sensitivity. A 5-point gain in the pooled mixture would require over half of its 9.375-point headroom over chance. A 5-point gain in the heterogeneous regime is about 27% of the 18.75-point headroom. The experiment measures conditional usefulness under the declared simulation. It cannot establish predictive validity of actual predicate frequencies.

### 5.2 Targeted cases and scale

| Priority | Cases per split | Purpose |
|---|---:|---|
| Essential | 12 corrections | Six P19 and six mutable slots start with an incorrect incumbent. Cross one or three corrective reports with short or long delays. Include strong misleading support for the initial value. Test recovery without a world change. |
| Essential | 12 temporal cases | Pair delayed current reports with delayed reports that were true when written but stale at arrival. Include explicit past intervals, end-boundary arrivals, missing reference times and advance announcements. Balance eligible and ineligible examples. |
| Essential | 12 returns and competing values | Six A → B → A histories with distinct episodes and six A/B/C conflicts. Include rival ties, a third value becoming true, and a previously rejected genuine claim gaining new support. |
| Recommended | Same core slots, masked origin | Remove origin IDs and copy links for every method. Keep source IDs and reference times. Compare with known provenance and report copy inflation. |
| Recommended | 36 additional cases | Cross true and false bursts with two or more sources sharing an upstream error or signal. Compare visible common origin with hidden dependence. Include noisy prior and reversed frequency checks. |
| Optional | Four independent replications of the core | Use 1,728 core slots per split with independent entity pools and timing draws. Add a separately sourced, naturally occurring panel if available. |

**Minimum viable size.** Each split contains 468 sequences, including 216 primary slots, 216 negative-control slots and 36 stress cases. Core slots have four or six reports, totaling 2,304 rows per split. Use four to eight rows per targeted sequence. The 36 stress sequences are descriptive and excluded from the primary estimate. Each core outcome has 144 independent slots across regimes and 72 within each. One incident changes a pooled class rate by 0.69 percentage points and a primary class rate by 1.39 points. Use individual cells as diagnostics because their estimates are highly variable.

This is a coverage calculation. Formal power would require assumptions about paired disagreements and effect sizes. The design is large enough to expose repeated-report asymmetry, observe paired disagreements and estimate a preliminary operating point. The effective number of predicate types is six. More simulated entities cannot establish generalization to new predicates. With time for expansion, prioritize new independently authored histories and additional predicate types with frozen, auditable priors over additional copies of a template.

### 5.3 Resolver-visible schema

Use a strict allowlist and a separate, frozen predicate lookup. Store one JSON object per observation. IDs are opaque strings. Use UTC timestamps at declared precision. The table distinguishes required fields from optional metadata.

| Field | Purpose and availability | Missing or invalid handling |
|---|---|---|
| `observation_id` | Required ingestion identifier, unique even for a copy. | Reject duplicates or missing IDs. |
| `entity_id`, `predicate`, `slot_id` | Required canonical fact identity from structured extraction. Derive slot from the pair. | Reject inconsistent keys. No name matching. |
| `value_id` | Required asserted value from the report. | Quarantine missing values. Represent an explicit end without a successor as a separate future extension. |
| `arrival_at`, `sequence_no` | Required ingestion clock and stable tie order. | Reject missing or ambiguous order. Never sort by truth or case. |
| `source_id` | Optional publisher or reporting identity when available. | Fall back to observation ID and log missingness. |
| `origin_group`, `copied_from_id` | Optional attribution to a shared original report, documented syndication or known duplicate. | Use source fallback when unknown. A copy link can refer only to a previously ingested report. |
| `published_at` | Optional publication timestamp provided by document metadata. | Use arrival for the publication-clock baseline and freshness fallback. |
| `reference_at`, `assertion_scope` | Optional date the assertion concerns and whether it describes current or explicitly historical information. | Use publication then arrival for freshness. Unknown scope defaults to a current assertion with a flag. |
| `valid_from`, `valid_to` | Optional boundaries stated by the source, available as of arrival. | Null means unspecified. Use only stated bounds. Reject inconsistent intervals. |
| `initial_mutability` | Predicate lookup for E3 and E0, with separate horizon and cache version in the run manifest. | Neutral fallback for E3 outside the core. Require the appropriate cache for historical adapters. |

**Assumption.** Known provenance is a best-case ingestion condition. In a real collection, attribution, citation chains or explicit syndication metadata may reveal a common origin. A simulator's hidden dependency graph is not observable by default. Run the masked condition on the exact same observations with provenance removed. In that condition do not reconstruct the link from a hidden ID or the copy label. A reference date visible in the document may remain. Source reliability estimation is unnecessary for the primary comparison.

### 5.4 Evaluation-only schema

Store truth in a separate directory with a separate access path. The evaluator joins traces after the replay completes. The generator can use future events to construct annotations. The resolver receives only the current prefix.

| Record | Required fields and meaning |
|---|---|
| World timeline | `slot_id`, `episode_id`, true `value_id`, half-open start/end, coverage status, transition ID. Represent unknown intervals explicitly. Distinguish the two A episodes in A → B → A. |
| Observation annotation | `observation_id`, truth at reference and arrival, role, first report of transition, current correctness, stale/wrong status, confirmation, repeat, correction, return, hidden origin and shared-error group. |
| Incident | `incident_id`, slot, initial state target, probe ID, ordered burst IDs, checkpoint IDs, target episode, next transition and censoring deadline. |
| Design manifest | Split, independent unit, regime, template family, timing stratum, source-generation parameters, seed lineage, generator version, hashes and exclusions. |

A transition belongs to the world timeline. A correction is evidence for the existing world value after a wrong initial report. A confirmation restates the current truth. A repeated claim can be true, wrong or stale. A wrong claim asserts a value never true for that slot in the relevant history. A stale claim asserts a former value that is false at arrival. Use orthogonal flags for repetition, copying, delayed arrival and return. A past assertion with explicit expired validity is a historical report. Score it separately from a misleading current assertion. A previously true value that has returned is current.

**Adapter for v2 development.** Project `id`, `subject`, `relation`, `slot`, `value` and `published` into the allowlist. Use publication as the declared arrival proxy and original row order for ties. Treat source, origin and explicit validity as missing. Keep `case`, `true_at_publication`, timeline periods and any inferred labels evaluator-only. Never derive provenance from identical template wording. Report any difference caused by fallback to one origin per observation. Use exact value IDs. This is a diagnostic of the recorded synthetic stream.

### 5.5 Split construction and lock

**Proposed decision.** Use a separate custodian for evaluation. Before tuning, agree on the design, generator version, development seed, private evaluation seed, predicate lookup and blocked split manifest. The custodian generates and validates both partitions, publishes digests and releases only development inputs and labels. Keep the evaluation inputs, labels, generator seed and results in a separate location with restricted access. The development runner should have no path to them.

- Partition entity, value, source, provenance and history namespaces before generation. Keep related variations of a history together. Share only the declared factor levels and cache. Assign whole sequences to one split.
- Reserve disjoint schedule and history template families before sampling. For example, use different follow-up spacing families and independent time origins within the same declared ranges. Balance the families across outcome and predicate. Hold out entire families for evaluation. Check for duplicate normalized sequences after removing IDs, absolute dates and labels. Include relative gaps, report order, origin structure and validity patterns in the fingerprint. Resample collisions before freezing. Measure overlap of coarser patterns separately. Shared factor definitions are necessary for the paired comparison.
- Use an independent random stream for labels, clocks, IDs and report origins. Check that ordering, ID patterns, missingness and source metadata cannot reveal the outcome. Compare timing and missingness by class. Verify no cross-split IDs, history fragments, copied-from links or exact sequence fingerprints. Validate clock order, interval boundaries, truth coverage, class counts and per-slot uniqueness. Do not use resolver performance to accept or reject a generated sequence.
- Freeze hashes for the generator, data, cache and evaluation script. Record the seed commitments and access log. The evaluator must reject extra observation fields. A prefix-invariance test changes future inputs and checks that all earlier decision records are identical. A separate test changes labels while holding inputs fixed and checks that resolver traces remain identical.
- After development, sign off the code revision, threshold choices, metric definitions, comparisons and success criteria. Run all frozen methods together once in the custodian's environment. Release paired estimates and traces with the manifest. Log any execution defect. A change affecting outcomes requires a fresh locked sample for confirmatory use.

**Unresolved question.** Can a team member hold the evaluation data independently? If access separation is infeasible, use a preregistered fresh seed after the configuration freeze and log the run. Describe that result as a prospective synthetic replication with weaker access controls. If development has already seen those scores, report exploratory evidence only. Even a successful lock tests new synthetic histories under a shared design, with limited generalization to real entities.

## 6. Evaluation protocol

### 6.1 Common units and outcomes

Let $a_{si}$ be the accepted value for slot $s$ immediately after arrival $i$, $y_{si}$ the true current value at that arrival, and $x_{si}$ the incoming value. Use $a_{s0}=\varnothing$. A switch is a change between two nonempty accepted values. A new adoption of the incoming claim requires $a_{si}=x_{si}$ and $a_{s,i-1}\ne x_{si}$. A resolver can also adopt an older challenger. Distinguish these events in traces.

Each core incident has one incumbent U and one challenger V. The probe is the first eligible report of V. Its label is fixed by the generator before any resolver runs. Let $G,W,O$ be the sets of genuine, wrong and outdated incidents. The burst ends at the last scheduled report of V in the incident, before corrective follow-up. Denominators are common across methods. Confirmations, copies and disagreements selected by the method never create extra primary incidents.

**Proposed primary metric.** Use the 216 heterogeneous core incidents. For $s\in G$, success means $a_{s,\mathrm{end}}=V_s$ at burst end. For $s\in W\cup O$, a false adoption means $a_{si}=V_s$ at any burst checkpoint. Count it once even if subsequently reversed. Define

$$
R=\frac{\#\text{successful genuine incidents}}{|G|},\qquad
F_W=\frac{\#\text{wrong incidents with adoption}}{|W|},\qquad
F_O=\frac{\#\text{outdated incidents with adoption}}{|O|}.
$$

$$
F=(F_W+F_O)/2,\qquad BA=\tfrac12[R+(1-F)],\qquad
\Delta BA=BA_{E3}-BA_{E2}.
$$

The false classes have equal weight. With 72 per class in the primary comparison, $F$ is also the pooled negative incident rate. This is an incident-level balanced utility using correct state at burst end for genuine changes and any exposure for errors. Report standard pointwise balanced accuracy at the first and last burst checkpoints as well. The primary metric values genuine recovery during corroboration and penalizes even a transient false adoption. Equal weighting is a research choice, independent of production costs.

**Why this comparison.** Overall document accuracy gives more weight to long histories and easy confirmations. Fixed-probe recall alone misses later recovery. A balanced metric can conceal offsetting costs, so report all three component rates, a matched-recall comparison and absolute counts. For the two regimes, report separate paired differences and the equal-weight pooled estimate. The pooled estimate describes this mixture only. Report the heterogeneous-minus-balanced difference in the E3−E2 effect as a diagnostic of prior informativeness.

### 6.2 Required secondary metrics

| Metric | Numerator and denominator | Interpretation |
|---|---|---|
| Immediate genuine recall | Genuine incidents current at the first probe / all genuine incidents. | Credit correct state even if already accepted. Report new adoption separately. |
| Immediate wrong and stale acceptance | Incidents with new adoption of the probe value / all incidents of the corresponding negative class. | Separate the two classes. Also show the fraction already holding the false value. |
| Pointwise balanced accuracy | At probe or burst end, half of genuine current-state recall plus half of negative rejection, averaging negative classes equally. | Use the same checkpoint for all outcomes. A negative rejection requires retaining the correct U. |
| Incident precision, recall, F1 | TP = genuine successes, FP = negative incidents with any adoption, FN = genuine failures. Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN). | Report the designed class mixture. Undefined denominators are NA with counts. |
| Current-state accuracy | Known-truth checkpoints with $a_{si}=y_{si}$ / all known-truth checkpoints. | Include initialization and follow-up. Report core and stress sets separately. |
| Per-slot macro accuracy | Mean of each slot's correct fraction over its known checkpoints, across slots with at least one known checkpoint. | Equal weight per slot. Also report the last known checkpoint per slot. |
| Correction rate | Initially wrong slots corrected by the first corrective report, by burst end and by the final checkpoint / all deliberately wrong initial slots. | Separate P19 from mutable predicates. Never label a correction as a transition. |
| Recovery after rejection | Genuine incidents missed at the probe and correct at a later burst checkpoint / genuine probe misses. | Show counts and the unconditional fraction of all genuine incidents recovered. Compare E5 on common probe misses as well. |
| Recovery from false acceptance | Negative incidents with a false adoption that return to correct state by final checkpoint / negative incidents with a false adoption. | Also report all-negative incidence of an error still present at the final checkpoint. |
| Time and arrivals to recovery | From first missed genuine probe or first false adoption to first subsequent correct state, in elapsed days and same-slot arrivals. | Report median among recovered with counts, plus fraction unresolved at the deadline. Censor at next transition, unknown interval or end of follow-up. |
| Incorrect-state persistence | Incorrect known checkpoints from probe through final follow-up / all known checkpoints in that window, first within slot, then averaged over slots. | Also sum elapsed time spent wrong between checkpoints with known constant truth, divided by total such observed time. Stop at the final checkpoint. |
| False switches | Switches ending in a wrong value / all known-truth post-initial arrivals. Also give count per 100 arrivals and fraction of switches that are false. | Count switches to older challengers as well as incoming values. |
| Unnecessary switches | Switches during a constant-truth interval that move away from a correct state / all known post-initial arrivals in constant-truth intervals. | Report total switches and reversals per slot. A correction is beneficial even under constant truth. |
| Deferral and unresolved cases | Deferred actions / all eligible post-initial arrivals. Unresolved = wrong or empty state at final known checkpoint / slots with known final truth. | Show retained and empty states separately. An unresolved decision remains in the denominator. |
| Decision latency | Arrival-to-first-correct-state delay for genuine incidents, including zero for immediate success. Also record median and p95 wall-clock processing time per arrival. | Separate logical delay from compute time. Use the same hardware and warm-up, exclude file I/O, record runtime versions. |

For longer or multi-transition sequences, start each opportunity at the first eligible report of the new true episode. End it at the next transition or the fixed observation deadline, whichever comes first. Attribute an A return to its new episode. Report transitions with no eligible report separately. Count historical intervals and unknown-truth checkpoints explicitly. Exclude unknown truth only from truth-dependent denominators. Keep observations in replay and operational counts. Never drop a slot because a method abstains or fails to detect a conflict.

**E5 interpretation.** Report the paired difference in recovery among common initial misses, the change in incorrect-state persistence over all slots and false adoption under independently repeated errors and copies. Count a previously rejected value as recovered only if subsequently adopted while true. Separate recovery due to a new report from recovery triggered by another value's arrival. Conditional subsets can differ between methods, so retain the unconditional comparison.

### 6.3 Uncertainty and matched recall

**Proposed decision.** Use 5,000 paired bootstrap draws of whole slots, with a frozen evaluation seed. Resample within regime × predicate × outcome strata. The smallest primary strata contain 12 slots. Carry every observation, incident and method result for a slot together. Recompute differences on each draw. Report 2.5th and 97.5th percentiles and a paired disagreement table for the primary outcome. Preserve fixed stratum sizes. Report pattern and gap results descriptively. The intervals condition on the six predicates, the simulator and the chosen configurations. Small subgroups and rare events may yield coarse or degenerate intervals. Report raw counts, including zero errors, and never claim zero population risk.

If an expanded experiment shares sources or template instances across slots, resample the highest independent group or use independent replicated simulations. For E0-W, same-predicate pooling creates additional dependence. Report its fixed-run results descriptively and use full independent reruns for uncertainty about that policy. Slot resampling of its stored outputs alone would miss the effect of changing the pooled history. E2 and E3 do not pool histories.

**Matched recall.** On the heterogeneous development regime only, select one operating point per arm closest to 75% burst-end recall, breaking ties by lower $F$, then larger threshold. Freeze both before evaluation. If held-out recalls differ by at most 5 percentage points and each is within 10 points of the target, report the difference in $F$ as a near-matched comparison. Otherwise show both points and label the comparison unmatched. Report the development frontier and each frozen point. A sequential resolver can have nonmonotone recall as the threshold changes. Re-run each configuration from the beginning. Keep the frozen cutoffs for the locked run.

## 7. Parameter selection and interpretation

### 7.1 Development-only choices

**Proposed decision.** Use the heterogeneous development core for operating-point choices. Keep the balanced development regime as a diagnostic. Use v2 development to audit historical behavior, field compatibility and edge cases. Exclude the historical test and the evaluation supplement from tuning. Freeze all candidate settings before reading development outcomes.

| Component | Selection rule |
|---|---|
| Evidence thresholds | $\tau_0\in\{0.10,0.25,0.40\}$ for E1, E2 and E3. Three full runs per arm. The grid spans small leads through roughly two independent reports against one. |
| Temporal relevance | Fixed $H=365$ days for E2 and E3. Recommended shared development sensitivity at 180 and 730 days. Report all results, with no substitution after lock. |
| Mutability | E3 fixes $\alpha=0.10$ in log units. The threshold varies by at most 0.10 and remains nonnegative. E2 sets $\alpha=0$. Report a matched zero-influence run as an identity check. |
| Historical refinement | Deferred. If independent audits become available, freeze the shrinkage and cap in §4.4 before a new study. |
| Rejection memory | E5 inherits each parent operating point and changes only future evidence access. |
| E0 | Use recorded historical thresholds and strengths. A separate equal-budget sweep at 0.25, 0.50 and 0.75 is optional for the two legacy formulas. |

For the **primary component comparison**, select the common $\tau_0$ maximizing the average development BA of E2 and E3. Break exact ties by higher minimum recall across arms, then lower mean false adoption, then larger threshold. This gives both methods identical operating conditions and equal influence over the common choice. Freeze E1 at this threshold for the temporal ablation. For a **secondary operating-point comparison**, separately select each arm's best development BA using the same three runs and the same tie rules applied per arm. Also freeze the matched-recall points. Every selected configuration is evaluated with fresh method state.

**Sensitivity to a global threshold shift.** The six-predicate mean of $q$ is about 0.521. E3 therefore changes the average threshold slightly. As a negative control, apply a uniform threshold equal to E3's mean threshold with the same $\tau_0$. A gain that disappears against this control is consistent with a global operating-point change. Require a positive E3 advantage over the uniform-shift control for full support. Prespecify any permutation before evaluation and keep it diagnostic. Compare the raw-margin sensitivity using a shared grid of 0.20, 0.50 and 0.80 evidence units and a bounded shift of 0.20, with the same selection rule.

### 7.2 Predeclared interpretation

**Assumption requiring approval.** An absolute 5 percentage point increase in balanced accuracy is a useful preliminary effect. With 72 genuine and 144 negative incidents, one extra success contributes 0.69 points and one extra false adoption costs 0.35 points. The proposed recall and risk limits are research tolerances for this study. Define every difference as E3 minus E2, expressed in percentage points. Use the fixed common-threshold comparison and the heterogeneous core unless otherwise specified. For example, the 5-point BA criterion corresponds to a difference of 0.05 on the unit scale.

| Finding | Interpretation |
|---|---|
| **Support** | $\Delta BA\ge0.05$ and its paired 95% interval excludes zero on the positive side. E3 burst recall is at least 60%, its loss is at most 5 points, and neither wrong nor stale adoption increases by more than 5 points. Immediate recall and final correction rate each fall by at most 10 points. The balanced control shows no loss above 5 points and E3 beats the uniform-shift control. |
| **Partial support** | The trade-off improves in the heterogeneous regime or near matched recall, but the primary benefit is smaller than 5 points, uncertain or accompanied by a cost. State exactly which conditions hold. A gain confined to a constructed prior alignment supports conditional usefulness only. |
| **Weakened hypothesis** | Little paired separation, a broad interval spanning benefit and harm, a gain explained by uniform threshold adjustment, or a gain driven mainly by rejecting genuine changes. Call a broad interval inconclusive. A narrow interval inside ±5 points suggests limited practical value under the design. |
| **Contradiction** | The paired interval lies wholly below zero with a loss of at least 5 points, or a rise of at least 10 points in wrong or stale adoption has a paired interval entirely above zero with no recall gain, or a recall loss of at least 10 points has a paired interval entirely below zero with no reduction in pooled false adoption. Report the affected regime and uncertainty. |

Apply the harm criteria first, then the support conditions. Treat the 12 correction cases as a descriptive guardrail. A two-case loss exceeds the proposed 10-point limit and triggers explicit review. Report uncertainty around all safeguards and distinguish point estimates from evidence of equivalence. If E3 never switches or fails the recall floor, a low false acceptance rate cannot qualify as success. If E2 and E3 are identical, inspect how many margins fall between their thresholds. A null contrast with no affected decisions is a weak test of the component.

**Additional hypotheses.** E2 should reduce persistence of an old incumbent compared with E1 in long-gap cases. E5 reuse should increase recovery after independent corroboration, with a possible increase in repeated-error exposure. Report the direction and size of both effects. Negative results are informative. Keep E3−E2 as the only primary statistical comparison. Treat all subgroup, E5 and transformation results as exploratory.

## 8. Repository inspection and reproducibility

### 8.1 Search scope

**Verified finding.** The attached investigation and the copy in `docs/` have the same SHA-256 digest. The local checkout is a non-shallow clone. GitHub branch discovery returned the same three branch names as the local references. The two research branches diverge from `1c57bf1`.

| Snapshot | Role |
|---|---|
| [phase2-experiments at 0cc8c5f](https://github.com/MhmdAlTamimi/MA-BMF/tree/0cc8c5f5200d81e835c9e540bfccbffeeb1d323e) | Original sigmoid and SQLite policy, plus the investigation. The preceding `b0e98ba` added results. |
| [ma-bmf at faf8e12](https://github.com/MhmdAlTamimi/MA-BMF/tree/faf8e125fdc080a6694d370aae4c5d3b5900d6c0) | Second policy, tests and two design reports. The implementation change is `2540dc6`. |
| [main at 8b4ed78](https://github.com/MhmdAlTamimi/MA-BMF/tree/8b4ed787063841b3a8e0d9728dbc26b75ed00c2c) | README and ignore rules. |

I inspected the full working tree, all reachable filenames and changes across seven commits, the redesigned branch by Git object, and the result directories on both branches. The history contains 22 distinct Python paths, including the ten scripts, the package and the second branch's test. No notebooks or separate simulator source were found. Searches for output paths and distinctive terms including `log_mutability`, `independent_repeat`, `time_H`, `noisy_prior`, `shared_error` and `no_provenance` found no generating implementation outside the artifacts and investigation. Both result commits contain the exploratory outputs. The five named result directories match between the branch tips. This search covers available Git history. Uncommitted research code on another machine remains possible.

### 8.2 Verified implementations and reuse

The table summarizes the inspected script bodies. The four scripts marked **different** changed on the redesigned branch. The remaining six are identical between the two tips.

| Script under `scripts/` | Existing function and recommended reuse |
|---|---|
| `fetch_wikidata.py` | Queries dated SPARQL histories, resolves labels and saves snapshot files. The 2026-12-14 snapshot is present. Use frozen inputs for inspection. |
| `build_wikidata_stream.py` | Cleans periods, splits entities by relation and change status, samples synthetic claims, labels truth and writes v2 streams. Reuse half-open periods, deterministic sampling and validation concepts. Its file outputs target the original dataset. |
| `build_hoh_stream.py` | Reads HoH parquet, selects usable versions and adds confirmations and outdated restatements. Processed streams exist. Raw input is missing. Useful for later text evaluation. |
| `run_graphiti.py` **different** | Runs ingestion and logs graph deltas, caches and policy decisions. Original exports SQLite tables and accepted values. Second exports in-memory facts and conflicts. Reuse the trace convention and run metadata. |
| `run_mem0.py` | Captures memory events, graph snapshots and optional retrieval from version-specific Mem0 configurations. Historical end-to-end reference. |
| `evaluate_wikidata.py` **different** | Reconstructs states, matches names, computes conflict and current-value metrics and historical snapshots. Original uses accepted-store readout for MA-BMF. Second uses graph edges. Reuse timeline lookup and before/after acceptance logic with exact IDs. |
| `evaluate_handwritten.py` **different** | Scores handwritten CEO and birthplace cases with custom aliases and checkpoints. Second uses graph readout for the Graphiti method. Reuse boundary examples. |
| `summarize_handwritten.py` **different** | Formats recorded traces into a human-readable record. Policy fields differ. Reuse the idea of a decision history for debugging. |
| `evaluate_hoh.py` | Computes conflict metrics, reads retrieval outputs and uses cached Claude answers and judgments. Relevant to downstream QA. |
| `ask_graphiti_summaries.py` | Queries a finished graph with entity summaries and writes final retrieval records. Relevant to later retrieval experiments. |

**Reusable components.** `src/mabmf/methods.py` maps datasets and run parameters. `fact_types.py` supplies the relation descriptions and orientation. The predicate mapping in `evaluate_wikidata.py` connects Wikidata properties to cached estimates. Reuse both pure belief functions, original `store.py` history logic and second-branch calculation examples. The original SQLite tables illustrate a useful distinction between observations and accepted state. The original store's mutable conflicts and latest-pair tracking require a separate append-only decision trace for the new study. `edge-cases/FINDINGS.md` supplies delayed, out-of-order, unknown-date and ending-without-successor cases.

**Leakage risk.** `common.py` loads `case` and `true_at_publication` into `Episode`. The historical evaluator can also match names against the entire truth timeline. Use an explicit projection at the data boundary. Keep the historical evaluator for trace diagnostics and implement the new evaluation on canonical IDs. The original `methods.py` registry omits the second method from its v2 method list, while the current metrics file lists the second run and omits W1. Use the pinned branch and per-run metadata to interpret each artifact.

### 8.3 What can be reproduced

**Verified numerical reproduction.** I recalculated the 87 original initial scores from the saved history inputs and checked final beliefs against each conflict's last recomputation or initial inputs. I also recalculated all 64 second-method beliefs from their saved inputs. The largest absolute discrepancy was below $2\times10^{-16}$. These are arithmetic checks against recorded histories. The branch policies can still differ in how histories arise.

**Verified partial reproduction of the newer work.** The two Phase 3 archives contain 12-column feature matrices and eight score vectors. In the stored JSON weight order, let $x_i$ be the feature row, $b_j$ the intercept and $w_j$ the weights for model $j$. I checked every saved score against

$$
s_{ij}=\sigma(b_j+x_i^\top w_j).
$$

| Archive | Rows | Models checked | Maximum absolute difference |
|---|---:|---:|---:|
| `results/phase3/base.npz` | 191,108 | 8 | $3.33\times10^{-16}$ |
| `results/phase3/wikidata.npz` | 7,763 | 8 | $2.22\times10^{-16}$ |

The models are `time`, `time_M`, `time_H`, `full`, `no_value`, `no_reports`, `no_turnover` and `no_past`. This recovers the scoring layer from `models.json` and the saved features. For example, the nonzero coefficients for `time_M` are on `log_elapsed` and `log_mutability`. The `time` model uses elapsed time alone. The two models also have different intercepts and elapsed-time coefficients. Their difference therefore combines mutability with other parameter changes. The labels, feature extraction, model fitting, threshold selection and online state updates remain unverified.

| Artifact | Verified output and possible reuse | Reproducibility boundary |
|---|---|---|
| `history-dev/` | 92 conflicts, 1,196 decisions, 4,121 trace rows, 432 fixture rows and threshold sweeps. Recounting at 0.25 gives 51/61 genuine, 1/10 wrong and 7/21 stale accepted by `initial`. The `candidate` and `sources` columns equal `initial` on all 92. | Reproduce fixed counts and inspect fixtures. The 92 rows include two unknown-truth dates. Score-generation rules and sequential updates are missing. |
| `baselines/` | 95 historical test conflicts, 318 online rows and 584 aggregate rows. Includes latest, retain, wait, initial, novel, vote, rule and full. | Recorded outputs support comparisons under their own definitions. Method names alone do not specify policies. |
| `training-free/` | 95 historical test conflict rows, 1,908 online rows and a 191,124-row archive with 12 features and stored scores. | The archive differs by 16 rows from Phase 3 base. Require a row mapping and exclusion rules before combining them. |
| `recorded-splits/` | 4,778 decision rows and 52 summaries, including accurate-report and recorded streams. | Existing dev and test outputs establish prior exposure. The transformation and split construction need source code. |
| `phase3/` | 645 online aggregates, 1,032 fixed rows, 1,099 interval rows, operating points, calibration, rates, transfer and audit tables. Scenario tags include correlated, copies, returns, noisy_prior, reversed, no_provenance, one_report, shared_error, replication and wikidata. | Reproducible score arithmetic from saved matrices. Aggregate rows lack the event-level histories needed to rerun the scenarios and verify the uncertainty or state metrics. |

**Reproducible experiment at limited scope.** The stored numerical scoring and fixed-count checks above are reproducible from the pinned inputs. The original v2 builder and raw snapshot provide a documented reconstruction path. A fresh build would require comparison in an isolated directory against recorded checksums. The framework runs are partially reproducible from their traces, pinned dependencies and caches. The original notes identify candidate-order ties that can change cached prompts. Neither a framework rerun nor a complete rebuild was performed for this protocol.

**Unverified experimental provenance.** The exploratory artifacts overlap substantially with the proposed study. The saved time, mutability and history models suggest incremental comparisons. The report-related ablations, scenario tags and recovery columns suggest tests of corroboration, dependence and revision. The available records leave open the intervention, causal timing, denominator or training boundary. Treat them as leads for reuse and independent checks. No existing code identified in the two branches implements the proposed strict-margin E2/E3 comparison or the exact E5 evidence boundary.

### 8.4 Questions for Mohammad

**Missing information.** Request the following in priority order. A source archive with its commit and run manifest would be sufficient to begin reviewing reuse.

1. Where are the generator, feature construction, training and replay scripts for the five result directories? Which versions and commands produced each table? Are there notebooks, local scripts or another repository?
2. Can you provide configurations, random seeds, dependency versions, raw data identifiers, development and evaluation membership, and the reason for the 16-row difference between the two base archives?
3. How were the 12 feature columns ordered, transformed and censored at decision time? What are the exact definitions of turnover, previous recency, independent repeat, copied, unknown origin and the historical priors?
4. How were labels, competing values, time delays, shared errors, copy groups and unavailable provenance generated? Which information was visible to each policy?
5. How were coefficients fitted, thresholds chosen and paired intervals computed? Which results were seen before model or scenario selection? Can you provide the per-observation ledger, state traces and scripts behind `online.csv`?
6. Do we have independent pre-ingestion transition audits, verifiable coverage intervals or additional predicate estimates? Can we reuse the cached responses for new synthetic entities under the same predicate descriptions?

**Proposed decision.** Proceed with the independent protocol after approval even if these materials remain unavailable. If recovered, check their inputs and semantics against §§3–7 before adopting them. Reuse a compatible generator or evaluator only after a prefix-invariance and split audit.

## 9. Implementation plan after approval

### 9.1 Isolated research structure

**Proposed future implementation.** Start `phase3-evidence-resolution` from `phase2-experiments` at the reviewed documentation snapshot. Keep the second approach available by pinned source reference. Use a self-contained Python package under `experiments/phase3/`. The core can use the standard library, including JSON, dataclasses, math, datetime, random and unittest. Add a numerical dependency only if the bootstrap or reporting requires it. Pin interpreter, dependency versions and seeds.

```text
experiments/phase3/
  protocol.json       frozen inputs, configurations, selection and metric rules
  schema.py           visible observation contract and validation
  generate.py         supplement, split manifest and audit checks
  baselines.py        E0 policies and adapters for pinned belief functions
  evidence.py         E1–E3 scoring and E5 evidence access
  replay.py           ordered input, method-local state and decision trace
  evaluate.py         truth join, metrics and paired comparisons
  tests/              arithmetic, causality, split and state fixtures
```

Use a run directory outside historical results. Store development data, locked inputs and evaluator truth under separate access controls. Keep one append-only observation ledger and a decision JSONL per configuration. Record the input digest, code revision, method, slot, observation ID, prior and resulting state, action, reason, eligibility, time fallback, source groups, evidence IDs and weights, per-value scores, challenger, threshold, margin and any history terms. Write evaluation annotations in a separate joined output. Keep timing in a separate file so deterministic decisions can be compared byte for byte.

```text
Generator ──► visible observations ──► isolated sequential policies ──► decision traces
    │                                                                    │
    └──────► private truth and incident records ────────────────────────► evaluator
                                                                            │
                                                                paired metrics and audit
```

**Required tests.** Check the worked examples, exact threshold equality, empty evidence, ties, immutability corrections, repeated origins, hidden provenance, stale and future intervals, expiry, delayed delivery, missing timestamps, returning values, competing candidates and E5 discard. Test zero-influence identity, prefix invariance, label isolation, split disjointness and deterministic replay. Test every metric on a hand-labeled sequence containing a missed genuine report, a deferred decision, a false switch and a recovery. Verify the legacy formulas against saved inputs before integrating adapters.

### 9.2 Prioritized roadmap

| Stage | Priority and completion condition |
|---|---|
| 3.1 — Protocol | **Essential.** Team approves the mathematical rule, synthetic assumptions, evaluation and lock. Record decisions before implementation. |
| 3.2 — Contract and data | **Essential.** First implement the observation allowlist and evaluation-only record contract. Validate a small hand-worked fixture. Then generate the supplement, audit balance and causality, and seal the evaluation split. |
| 3.3 — Replay and baselines | **Essential.** Implement isolated replay, the common readout and evaluator. Verify E0-L/R and both pinned formula adapters. Establish trace determinism and denominator tests. |
| 3.4 — Evidence and ablations | **Essential.** Implement E1, then E2, E3 and E5. Prove identity at zero influence and test rejected-evidence access. **Deferred** E4 requires separate audit inputs. |
| 3.5 — Development | **Essential.** Run the fixed grid on development. Inspect failures, compare operating points and freeze configurations. **Recommended** provenance, prior permutation and half-life sensitivities. |
| 3.6 — Locked evaluation | **Essential.** Run frozen methods once under the agreed lock. Publish counts, paired estimates, failure cases, uncertainty, manifests and scope of inference. |
| 3.7 — Integration | **Optional.** Consider Graphiti only if the isolated results meet the agreed criteria, errors are interpretable and time remains. First test whether the graph can supply the required dates and provenance and expose the authoritative accepted state. |

**Smallest next task after approval.** Implement the strict observation projection and separate truth schema with one hand-authored fixture. Verify that adding a future truth interval, case label or hidden origin cannot change the visible prefix. This establishes the data boundary before a generator or resolver depends on it.

### 9.3 Minimum contribution and limitations

**Essential.** A controlled comparison of E2 and E3 with fixed evidence semantics, common thresholds, a protected evaluation set and explicit error costs. Include E0 references, E1 for the temporal increment and E5 for revision. The deliverable is a reproducible test of the hypothesis, including an interpretable negative result.

**Recommended.** Mask provenance, inspect shared errors, compare uniform and shuffled mutability, and repeat the temporal sensitivity checks. These address whether the effect depends on privileged metadata, a particular ranking or an arbitrary half-life.

**Optional.** Expand the number of independent histories, run alternative scoring transformations and test an ingestion adapter. Retain the phase boundary between structured resolver evidence and end-to-end RAG performance.

**Future work.** Independent historical audits for E4, latent source reliability and dependency models, event-driven changes and external shocks, adaptive thresholds, temporal state-space inference, calibrated truth probabilities and downstream QA. Multiple simultaneously true values and explicit vacancies require a different state representation.

**Limitations.** The experiment assumes reliable slot and value extraction, a single current value, observable clocks and simple positive assertions. Strong false corroboration can win. Missing dates, shared errors and returns can mislead the rule. The annual index reflects only seven cached predicate descriptions. The locked sample is synthetic and its informative regime imposes a relation between predicate and outcomes. The design can show how a policy uses that signal and where it fails. A claim about natural-world effectiveness requires independently sourced observations and truth.

## 10. Decisions for team approval

| Decision | Proposed choice |
|---|---|
| Evidence rule | Log-transformed distinct-origin support, unique winner, strictly positive margin, no additional elapsed-time prior. |
| Temporal semantics | Reference → publication → arrival fallback, explicit validity gate and a 365-day half-life. |
| Mutability | Frozen annual cache rescaled to the documented range, maximum threshold shift 0.10, separate five-year inputs for W1. |
| Dataset | 432 core and 36 targeted sequences per split, with equal balanced and heterogeneous regimes. Approve the assumed frequencies and source visibility. |
| Evaluation | Primary comparison on the 216 heterogeneous cases. Use burst-end genuine recall versus any false adoption, equal negative-class weights, immediate and recovery safeguards, and paired slot uncertainty. |
| Selection and success | Shared three-point grid, 75% matched-recall target, 5-point practical benefit and §7.2 guardrails. |
| Lock | Name a custodian, agree on access separation and freeze the manifest before tuning. |
| Scope | Adopt E0–E3 and E5. Defer E4 pending independent audits. Make integration conditional on evidence and time. |

**Unresolved questions.** Which errors are most costly for the intended application? Can the ingestion pipeline expose reliable origin and reference metadata? Is there an independent source of observed transition frequencies to replace the constructed heterogeneous regime in a later study? These answers determine how far the proof of concept can generalize.
