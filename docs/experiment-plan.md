# Does mutability improve replacement decisions?

**Phases 1–3 completed.** See [development replay](../reports/history-dev.md), [Phase 3 model comparisons](../reports/phase3.md) and [dataset adequacy and sampling plan](../reports/phase3-data.md). The [training-free comparison](../reports/training-free.md) used the reserved v2 test split after freezing the rules. Treat that split as used in future research. Production integration remains separate.

The primary question is whether initial mutability improves **accept/refuse accuracy on conflicting claims**, especially for rarely changing facts. Then ask which observations improve that decision and whether mutability still helps once those observations are available. Interpretability is a secondary design consideration.

Scope is one current value per subject and relation. A replacement can be correct because reality changed or because memory was wrong. An accurate decision today can still leave the system vulnerable to a later stale report, so evaluate both individual decisions and complete streams.

## Starting point

Commit `c251c7a` preserves the simulator and the look-back rule in [approach.py](../src/mabmf/approach.py). The saved Graphiti run named `mabmf-graphiti-t0.25` predates that rule. Reproduce the separate offline diagnostic from the repository root with Python 3.11.

```powershell
.venv/Scripts/python.exe scripts/probe_mutability_dev.py
```

The diagnostic uses known slot and value IDs, frozen annual estimates and each policy's own past decisions on Wikidata synthetic v2 dev. The two time-based policies use 0.25. Each case column counts when the incoming value is current after the document, including when it was already current.

| Policy | Genuine / 61 | Wrong / 10 | Stale / 21 | Correct state / 317 |
| --- | ---: | ---: | ---: | ---: |
| Latest | 61 | 10 | 21 | 286 |
| Initial mutability and elapsed time | 48 | 2 | 8 | 285 |
| Simulator with accepted-change history | 50 | 2 | 11 | 287 |
| Only unseen replacements | 60 | 10 | 0 | 287 |

These are exploratory state results. The one-document advantage over latest is inconclusive. DEV0107 and DEV0267 have no active timeline value and count as misses for all four policies here. In future analyses report such cases separately and exclude them from state accuracy. Keep them as labeled negative claims where the incoming value is known to be stale.

## Experiment 1 — Isolate the effect of initial mutability

1. Build a fixed set of decision examples from the dev stream. Before each claim, provide every policy the same stored value from the most recent earlier verified observation. Use earlier labels only to construct this controlled fixture. Exclude first observations and matching values from decision accuracy. Keep matching reports in history. Score the incoming claim against the timeline at publication. Tag cases where neither side is correct separately.
2. Compare always replace, always retain, elapsed time with one shared rate, and elapsed time with the seven frozen relation rates. For annual probability M and gap t in years, use `1 - (1 - M)^t`. Include the current simulator as a reference in the sequential replay. Shuffle rates across relations as a control for whether the assigned ordering matters.
3. Report the original threshold first. Sweep thresholds on development data with the same selection rule for every policy. Compare false acceptance at matched genuine-change recall as well as the best dev accuracy. Compare time since replacement with time since last credible confirmation using the same examples.
4. Save one row per decision and a paired disagreement table. Inspect every missed genuine change and every accepted falsehood before adding inputs.

**First deliverable** is a reproducible table showing whether relation-specific rates beat one common waiting period. A tie or loss is a useful result. Investigate which relations drive it before choosing a more complex formula.

## Experiment 2 — Which history helps?

Extend the simulator to accept named values, observation dates and optional source IDs. Keep refused observations separate from accepted state. Preserve the existing anonymous-point mode for regression tests. Append observations only after scoring them. Never pass correctness labels to the live policy.

| Add one input at a time | Contrast to test |
| --- | --- |
| Previously superseded value and time since supersession | A stale return versus a genuine return, including Hungary DEV0053 and DEV0100 |
| Recent support for the candidate | A → B → B versus A → B → C at identical times |
| Recent support for the incumbent | A → A → B versus an equally long gap with no confirmation |
| Independent provenance | Three copies of one report versus three independent reports |
| Individual change rate | Two entities of the same type with different verified turnover |

Start with value identity and repeated claims. The current data lacks reliable provenance. Test independence, source quality and explicit effective dates in separate fixtures with those fields supplied. Avoid inferring independence from distinct document IDs.

For individual rates compare the frozen prior, existing look-back rule and a smoothed rate `(k * initial_rate + changes) / (k + exposure_years)`. Vary prior strength k on dev. Separate verified changes as an oracle comparison from accepted changes available online. Test a full quiet window followed by a real change, sparse coverage, an incorrect initial value and a rapid succession. Record permanent refusal and recovery time.

## Experiment 3 — Does evidence explain the gains?

Build training streams disjoint by entity from development and test. Vary misinformation independently of mutability, then correlate it with turnover. Vary observation density, copied errors, true returns and initial estimate errors. Save seeds and generation settings. Ten wrong claims on dev cannot establish a stable false acceptance rate.

Fit a small regularized logistic model for incoming correctness on training conflicts. Compare time alone, time plus mutability, time plus evidence, and time plus both. Hold evidence features fixed when removing mutability. Test whether any gains survive within relation types and when observation history is sparse. Retain the simpler rule if extra inputs do not improve held-out decisions.

## Evaluation and integration

- **Primary metric** is correct acceptances plus correct refusals divided by scored conflicts on the shared examples. Report counts, per-relation accuracy, genuine-change recall, wrong and stale acceptance rates separately. Use paired bootstrap intervals by entity to account for repeated observations.
- **Sequential check** replays all documents with each policy maintaining its own memory. Report current-value accuracy after each scorable observation, time to recovery after errors and unresolved errors at stream end. Keep the detector out of this comparison.
- **Interpretability check** logs both accepted and refused claims with the score's meaning, inputs, threshold and decision. For example, a 13% modeled chance of any change over one year falls below 25%. It does not imply an 87% chance the document is false. For candidate correctness probabilities, check calibration with reliability bins, counts and Brier score, including rejected claims later verified true. Keep outcome labels separate from decision-time explanations.
- **Final evaluation** freezes features, thresholds and metrics before opening the held-out split. Verify split overlap and prior use first. Run the selected rule through Graphiti alongside unchanged Graphiti with the same relation configuration. Report detector coverage separately. Include literal latest and the pinned Mem0 graph baseline as distinct comparisons. Report model versions and run variability.

The planned order is fixed-conflict replay, named-value simulator, evidence comparisons, then integration. Keep the baseline formula unchanged while running these experiments.
