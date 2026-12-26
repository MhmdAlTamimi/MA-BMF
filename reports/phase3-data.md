# Dataset assessment · What can Phase 3 establish?

**Stop expanding the base simulation for now.** Its sampling uncertainty is already small relative to the changes caused by different source and error assumptions. The most valuable next data are independently adjudicated claims, especially real changes to low-turnover facts and false reports about those same facts. More simulation is useful when it tests a different assumption that might invalidate the conclusion.

See [Phase 3 measurements](phase3.md) for the model comparisons.

## Coverage

| Sample | Independent units or clusters | What it supports |
| --- | --- | --- |
| Original development benchmark | 19 subjects with 92 fixed conflicts, just 10 never-true claims | Debugging and case studies |
| Simulated training | 48,000 entities, 108,635 conflicts, 46,812 correct candidates | Fit the eight logistic models |
| Separate simulated cutoff selection | 48,000 new entities | Set an illustrative recall target without fitting to evaluation labels |
| Base simulated evaluation | 90,000 new entities, 191,108 conflicts | Controlled tests with known dynamics |
| Independent replication | 90,000 new entities, 192,331 conflicts | Recheck sampling variability under the same assumptions |
| Additional Wikidata histories | 6,292 slots, 3,525 subjects with 7,763 conflicts | Transfer to recorded value sequences with synthetic claims |
| Ten prior years unchanged | 958 Wikidata subjects, 262 true and 1,145 false candidates | A stability subgroup, not a separate test set |

The baseline rare slice contains 72,000 generated entities. Of these, 53,702 have at least one conflict, 17,373 have a true replacement candidate and 47,584 have a false one. Subjects can appear in both columns. We did not count multiple documents about one subject as independent subjects.

| Group M | Years observed in expectation | Subjects with true candidates | Subjects with false candidates |
| --- | ---: | ---: | ---: |
| 0.5% | 25% | 1,368 | 5,407 |
| 0.5% | 85% | 1,491 | 10,509 |
| 1% | 25% | 2,557 | 5,347 |
| 1% | 85% | 2,745 | 10,495 |
| 2% | 25% | 4,394 | 5,302 |
| 2% | 85% | 4,818 | 10,524 |

Each cell starts with 12,000 independent entities and must have at least 1,000 subjects of each outcome in both evaluation draws. This is an adequacy check for estimating rates, not a universal power guarantee. A simple proportion near 50% from 1,000 independent observations has an approximate 95% margin of ±3.1 points. Actual model contrasts use paired subject resampling.

The base rare slice contains 453 correct returns across 440 subjects versus 6,027 false previously held values across 4,685 subjects. Wikidata contains only 80 such true returns across 69 subjects. There were **zero genuine capital changes** among the 22 extra capital histories. A 100% rejection result on their 43 false claims says nothing about recognizing a real capital change. Birthplace is an immutable control. A corrected birthplace should have its own event label.

## What the simulation assumes

- Seeds are 73121 for training, 51371 for cutoff selection, 91023 for base and paired stresses, 26703 for replication, and 411 for Wikidata reports. Entity namespaces are disjoint across independent panels. Stresses share entities and are never pooled as additional independent data.
- There are 30 annual opportunities after a correct starting value. Group rates are 0%, 0.5%, 1%, 2%, 13% and 33%. Each entity draws a permanent 0.5× or 1.5× multiplier with equal probability. Observation availability is an independent 25% or 85% annual draw. Truth may change when no report is available. A transition returns to the previous true value with probability 12% when possible, otherwise it creates a fresh value.
- Each sampled year has a final report and a 65% chance of earlier context. Each independent report has an 8% chance of error. Half the errors reuse the preceding true value if available. Other errors invent fresh values. A second report copies the first with probability 30% given context. Provenance is known in the base panel. No source is inferred from document IDs.
- Stress conditions separately use error probability 0.02 + 0.5 × individual rate, 90% copying, 60% returns, reversed rate ranking, unknown provenance, no earlier context, or a 50% chance of inheriting an earlier error for an ostensibly independent follow-up. The noisy estimate is clip((M + .001) × exp(Z) − .001, 0, .95) with Z normal of standard deviation 1.5. Shared-error stress changes both dependence and marginal error frequency.
- Models use standardized features, an intercept and L2-regularized logistic regression, C = 1. The stored coefficients are converted back to original feature units. Inputs are log years since replacement, log(M + .001), log years since confirmation, transitions divided by elapsed year plus four, prior occurrence and reciprocal age since supersession, plus current-window agreement with the candidate, independent agreement, incumbent support, third-value disagreement, copying and unknown provenance. Unknown provenance has no learned weight in the base fit. All feature removals refit on the same conflicts.
- Intervals use 2,000 paired subject bootstrap draws, seed 891. Each sampled subject contributes all its cases. Suppress intervals below 30 relevant subjects. Intervals describe uncertainty from the evaluated entities, conditional on this training run. They omit training and generator uncertainty. Comparisons are exploratory with no correction for multiple testing.
- Additional histories use the local 2026-12-14 raw snapshot. Replay the original seeded selection to exclude both benchmark subject pools, plus birthplace candidates, without loading the held-out files. Retain the longest contiguous run of at least two known July 1 values during 2000–2025 per slot. Start at the first recorded value and use annual observations. This selection uses the whole snapshot, which can contain retrospective information or incomplete end dates. The earlier-years estimator restricts rate counts by calendar year and subject, but this is still a retrospective benchmark.

## What is still missing?

1. **Real reporting errors and timing.** Generated errors cannot establish how often a contradiction is genuine in the target system. One decision per year also hides changes that occur and reverse between snapshots. Coverage, attention and source quality may depend on the event.
2. **Independent evaluation of the prior.** Training hands the model a correctly ordered rate by design. A second seed tests repeatability, not realism. The reversal on Wikidata is a reason to measure the rate independently, including uncertainty about missing transitions.
3. **Rare real successes.** Many stable records can supply negatives without providing any positive changes. The real timelines have just 254 subjects with genuine candidates after ten stable years. Around 50% recall, that is roughly ±6 percentage points at 95% confidence for one independent event per subject. The 69 subjects with true returns allow only about ±12 points.
4. **Real corrections and provenance.** This generator starts correct and audits the fixed history. It cannot establish performance on an initially incorrect immutable fact, persistent fabricated values across years, or unknown syndication networks. A stable fact is not necessarily a well-supported stored belief.

## A defensible next collection target

Decide the target application and costs before selecting a cutoff. For an initial validation of rare facts, plan around three quantities.

| Objective | Approximate independent sample needed | Assumption |
| --- | ---: | --- |
| Recall within ±5 pp | 385 true replacements | Worst case near 50%, 95% interval |
| Recall within ±3 pp | 1,068 true replacements | Same, tighter precision |
| False acceptance within ±1 pp | 1,825 false candidates | Expected false acceptance near 5% |
| Detect a 2 pp paired accuracy difference | About 2,170 independent conflicts | 80% power, two-sided 5% level, 11.1% disagreement |

These are planning approximations. For a proportion use 1.96² × p(1−p) / margin². For paired binary decisions, use approximately (1.96 + 0.84)² × disagreement / difference². The disagreement estimate comes from one seeded random conflict per subject comparing earlier-years rates with history alone, 390/3,525 disagreements on the transfer pilot. It could differ greatly for real sources. At 20% disagreement the same target needs about 3,920. The stable subset had 42/958 disagreements, which is too narrow a pilot to generalize across domains. Re-estimate from a pilot of real reports and allow for shared sources, clustering, label disputes and missing dates. The goals overlap and should not be added together.

**Collection design.** Sample consecutive conflicts from a defined population to estimate prevalence and operating accuracy. Separately enrich genuine rare changes, genuine returns, corrections, stale reports and repeated fabrications to measure failure modes. Record the inclusion probability and use prevalence weights for population metrics if combining samples. Split by subject and source family, reserve a later time window, and have two reviewers independently assess effective date, prior validity, source origin and correct value against dated evidence. Resolve disagreements before evaluating predictions. Log source uncertainty and genuinely ambiguous cases rather than treating them as false. Freeze the model, threshold and primary outcome before opening this new validation set.

**When to synthesize more.** Add targeted adversarial scenarios for wrong initial memories, persistent false values across years, event-driven reporting and multiple rapid changes. Match the number of true changes across conditions and perturb a single mechanism at a time. Include cases where mutability should fail. A larger draw from the current process would narrow already small intervals without resolving these uncertainties.
