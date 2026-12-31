# MA-BMF Phase 3.4 — Audit findings and resolutions

The audit started from a clean `phase3-evidence-resolution` checkout at `1e7fb55cdcfd5942e03a00edf7b1e3fccf0bbc8e`. The 41 original tests passed before changes. The legacy verifier recalculated 25,920 history rows and repeated four traces. The [Phase 3.3 manifest](../results/phase3/resolver_development/20261231T184526.660858Z/manifest.json) and [historical aggregates](../results/phase3/resolver_development/20261231T184526.660858Z/aggregate.csv) are preserved. The 12 rounded reference rows match the request. The [Phase 3.4 comparison](../results/phase3/refinement_development/20261231T220027.989625Z/reference_check.csv) covers those 12 plus the W1 and annual diagnostics.

The [regression suite](../experiments/phase3/refinement/test_refinement.py) and [authored inputs](../experiments/phase3/refinement/fixtures.py) are separate from the frozen dataset. The [regression archive](../results/phase3/refinement_development/20261231T220027.989625Z/regressions.json) contains public timelines, evaluator-only worlds and decisions. The [comparative report](MA-BMF_Phase_3_4_Comparative_Development_Report.md) contains paired effects and failure cases.

## I01 — Confirmed and corrected

The [before-and-after traces](../results/phase3/refinement_development/v4/boundary_and_withdrawal.json) replay the same public inputs with the starting Git revision and the completed refinement. They include the missed expiry, missed activation and surviving copy. The original engine was extracted into a temporary directory and given only the authored records and fixture cache.

The old engine used `self.next.pop(now, set())`. A report ending at noon stayed served at the next midnight when there was no intervening event. The old trace for an initial report valid until 2000-01-01 12:00 contained only its initial acceptance. The corrected trace has an empty decision at noon. A future appointment starting at noon now activates at noon even when the first scheduled read after it is the following day.

An ordered schedule or merged stream could handle this issue. The [heap in wake](../experiments/phase3/resolver/engine.py#L202) allows new boundaries to be discovered online. It drains due timestamps before same-time inputs. The evaluator preserves subday service changes. Tests cover multiple boundaries, simultaneous expiry and observation, disclosure and activation, cancellation, fractional expiry and silent intervals. An obsolete scheduled boundary can still cause a harmless recomputation. Continuous decay is evaluated at decision times, with the documented optimization for uniformly scaling scores.

The frozen development records are midnight-based. All 14 corrected references reproduced the historical paths and common metrics. Exact fractional window expiry is a separate sensitivity, since the older rule deliberately rounded age cutoffs to the next day.

## I02 — Confirmed and corrected for observable pure copies

In the original R1 → R2 example, a withdrawal naming R1 removed R1 but left R2 eligible. A late-discovered link could similarly preserve support for an invalidated root. The old exclusion was keyed only to the withdrawn document. The [lineage check](../experiments/phase3/resolver/ledger.py#L106) follows the known assertion chain and excludes a report with a withdrawn ancestor. Retracting a copy leaves its upstream root eligible. An independent confirmation survives. Correcting a root supersedes it, and withdrawing the correction does not automatically restore the original.

The alternative of invalidating every report of a value would erase unrelated testimony. The selected rule uses explicit links only. Tests exercise multiple levels, copy-only withdrawal, root withdrawal, a correction, late attribution, malformed links and cycles. The R1 example now yields no eligible report after withdrawal. Hidden and partial lineage remain unidentifiable. The schema cannot distinguish a pure reprint from a copy that independently verified the content. The two development retractions do not affect a known copy chain. The correction therefore leaves reference outcomes unchanged.

## I03 — Confirmed and experimentally investigated

The [additional public checks](../results/phase3/refinement_development/v4/provenance_checks.json) confirm that two parallel copies lose support together on root withdrawal. With a known origin and missing publisher, G2 uses the root ID. With neither, it uses the anonymous fallback. These three small checks supplemented the regression suite after replay.

The historical M0 audit reproduced 621/3,890 records with duplicated actual origins, 416 with duplicated underlying roots and 40 affected histories. A hidden copy with publisher metadata can receive its own fallback group while the original uses a visible origin. A second distinct report from the same publisher may instead replace the first. These mechanisms are different.

The new G2 rule groups by known assertion root, while G3 caps total mass by origin. In the distinct-assertion regression, two A reports from one source and one B from another produce A support of one under G1 and two under G2. The G3 cap reduces it to one. In the known-copy example G2 counts one position. On the process panel, G2 retains 16,386 unit positions versus 17,391 documents. The evaluator still identifies 621 repeated roots across G2 snapshots. Strict unknown exclusion removes those root duplicates at the cost of withholding evidence. The [multiplicity table](../results/phase3/refinement_development/20261231T220027.989625Z/multiplicity.csv) records the counts. True lineage is confined to the evaluator.

Masked provenance, unknown exclusion and permissive fallback probe the grouping assumptions. G2 gained 1.46 correct-time points over G1 with equal weights, with a 95% paired interval of +0.28 to +2.79. It trailed G0 by 0.27 points. Root grouping alone does not identify independent testimony. The best policy under unobserved coordination remains open.

## I04 — Confirmed and experimentally investigated

M0's 461 new-value decisions comprised 262 initializations, 153 reinitializations and 46 supported switches. The original branch treated an empty state as a new start even after prior service. The [entry history](../experiments/phase3/resolver/engine.py#L106) distinguishes 144 first entries, 271 subsequent entries and 46 supported switches. Of the 271, 193 followed window loss and 78 followed position changes. The original threshold governed only 10% of accepted new-value decisions. There were 248 threshold attempts, including rejected switches.

In `I04_gap`, A ends before B arrives. D0 accepts the single B. D1 requires two positions for every entry. D2 requires the configured lead over the runner-up after prior service. D3 allows the first assertion but then requires two positions for re-entry. The new entry checks persist across empty intervals. The tests also confirm recovery with a second position. The [path distribution](../results/phase3/refinement_development/20261231T220027.989625Z/paths.csv) distinguishes these actions.

On G2 with a two-vote lead, D2 reduced wrong re-entries from 62 to 28 and D3 to 32. Correct time fell from 61.78% to 54.05% and 54.94%. Under continuous G2 decay with a 0.25 lead, D3 had no additional effect because there were no unsupported re-entries. The safeguards change coverage and the conditions under which thresholds matter. Their final use requires an application loss decision.

## I05 — Confirmed and corrected

The old code stored machine-specific paths in `manifest.code`. A relocated checkout would interpret the paths as references to the former machine. The [legacy verifier](../experiments/phase3/resolver/__main__.py) maps historical paths to repository suffixes and checks the original Git blobs when the current module changed. The new run uses repository-relative code/input keys and run-relative output keys. Absolute paths and parent traversal in the new manifest fail verification. The old manifest was preserved. A relocation test and verification in a separate temporary clone establish portability. The legacy fallback requires access to the original Git object. New manifests record configuration, code, data, artifact digests, interpreter version and standard-library dependencies.

## I06 — Confirmed and corrected with separate targets

Arrival truth can differ from decision truth. In `I06_learning`, A is reported on day one, the world changes to B on day two and the system learns A on day three. The correction arrives on day four and is learned on day five. Both assertions are true at arrival. Only one is true at learning. The original arrival-based stale-adoption count is zero, while learning-time stale adoption is one.

The [clock-specific scoring](../experiments/phase3/resolver/metrics.py#L82) preserves arrival labels and adds reference, publication, arrival, learning and served-state checks with their own denominators. The regression tests exercise this delayed case. The development stream has zero arrival-to-learning differences. M0 has 1,652 correct post-report decisions out of 2,389 at either clock. The old measures remain comparable. Arrival-based recovery and first-report targets retain their historical interpretation. Delayed-learning applications need separate opportunity definitions for these events.

## I07 — Confirmed and corrected

The previous frontier omitted wrong duration explicitly. A policy with the same correct fraction and greater coverage can expose more wrong information. The [frontier](../experiments/phase3/resolver/statistics.py#L163) now includes both wrong and unresolved time. The added dimension can break prior dominance because these fractions trade off at fixed correctness. The regression test checks the separate objective independently. The [rankings](../results/phase3/refinement_development/20261231T220027.989625Z/rankings.csv) include cost ratios and safeguard screens. The revised frontier retains 54 of 59 ordinary options, including ties. The number of objectives and compositional dependence make frontier membership a weak selection rule by itself.

## I08 — Experimentally investigated, unresolved

Unit voting assumes comparable evidence quality. The same 2–1 tally can represent independent measurements or two copies. The same two-vote lead can correspond to 3–1 or 100–98, for which a log margin differs greatly. Compare equal, decayed and hybrid support, raw and normalized margins, and origin, assertion and bounded grouping. The numerical tests and archived traces expose weights and margins.

G3 with continuous decay reached 68.21% correct time. Its difference against latest reference was +1.24 points with a paired interval of −1.84 to +4.26. G2 with hybrid weighting and a 0.25 lead reduced wrong time to 24.79% with 10.93% unresolved. The original privileged mixed-skill check improved correct unique leaders from 275/675 to 420/675. This is a snapshot result with additional information. No skill estimation was introduced. The source-level assumptions and operational costs require review.

## Reproduction and corrections during execution

The second archive at `results/phase3/refinement_development/20261231T213213.689668Z` exposed an additional I01 evaluation defect during the V4 composition check. The per-history scorer generated fractional days correctly. The aggregate collector accepted only integral counters, omitting contributions stored as floats. For `M1_exact` it reported 69,435 correct, 33,934 wrong and 2,230 unresolved days. Summing the individual histories gave 118,058, 53,971 and 38,211, totaling 210,240. The [duration collector](../experiments/phase3/resolver/metrics.py#L234) now sums all duration fields independently of numeric representation. The [fractional aggregation test](../experiments/phase3/refinement/test_refinement.py#L70) requires 0.5 correct and 5.5 unresolved days, with unit conditional accuracy. The runner also checks the composition of every aggregate row. The corrected run supersedes the second archive for reporting. The second archive remains available for audit.

Initial tests identified a missing sparse counter in the test assertion and a historical verifier that expected newly added metric columns in legacy CSVs. The fixes use a zero default for absent event counts and compare existing historical fields. The first refinement run stopped after its tables were produced because the authored `I01_multiple` fixture changed a validity bound without refreshing its missing-field flags. The fixture now uses the canonical builder. A new test validates every authored record. The incomplete run remains at `results/phase3/refinement_development/20261231T212914.069965Z`. The new run uses a unique directory and the same experimental grid. No candidate was changed in response to performance. The final run included all 41 original tests and 25 additional tests with zero failures and zero skips.
