# MA-BMF Phase 3.5 — Reproducibility report

**Scope.** This verification covers the fixed structured development experiment and authored fixtures. The [starting snapshot](../results/phase3/pre_freeze_verification/baseline_036e8a4/manifest.json) and the [corrected run](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/manifest.json) are different implementations. The latter is explicitly uncommitted. No release or methodology freeze has occurred.

## Source verification and baseline

The checkout began clean on `phase3-evidence-resolution` at `036e8a4e72e1999aa240d6d6125c8132a010bdff`. The audit followed the [dataset report](MA-BMF_Phase_3_2_Dataset_Report.md), [initial methodology](MA-BMF_Phase_3_3_Resolver_Methodology.md), [earlier findings](MA-BMF_Phase_3_4_Audit_Findings_and_Resolutions.md), [development specification](MA-BMF_Phase_3_4_Experimental_Specification.md) and the actual scheduler, ledger, policy, evaluator and analysis code under `experiments/phase3`. The only external project module required for this computation is the local `src/mabmf/belief.py`.

The [archived run](../results/phase3/refinement_development/20261231T220027.989625Z/manifest.json) recorded `1e7fb55cdcfd5942e03a00edf7b1e3fccf0bbc8e` as its commit because execution preceded the Phase 3.4 commit. All 26 implementation hashes matched their Git blobs at `036e8a4`. The source mismatch hypothesis was not reproduced. The commit field alone was insufficient. All 95 output hashes and four inputs matched, including the development and fixture manifests and the Phase 3.3 manifest and history table. We checked the files listed in both permitted data manifests, the serialized configuration list and the specification. No historical output was rewritten.

| Verified item | SHA-256 |
|---|---|
| Phase 3.4 manifest | `188f68737b301f456972615b6683cacd26f9c820fd82bd7c3fc061c3d70075a9` |
| Configurations | `deb651303b10f539e4a9e84962edcbb385a76f9da6ee93ec48a5b34694ea33e7` |
| Phase 3.4 specification | `4aaf62e9b42aee11b516a15d02099ab90d69d895d97e6fe70e9e6b7afef48c44` |
| Development manifest | `94e648a0a13350ed4abf4771e46fbe962688f2dfc1366f34f738708ec2239b49` |
| Fixture manifest | `c87c68abd615eff135e9b285d52a8d6381abedae627d4968ef8f3db7be2c9a0d` |

**Baseline order deviation.** Before editing, [64 tests passed and two were withheld](../results/phase3/pre_freeze_verification/baseline_036e8a4/baseline.log) pending permission for the in-memory builders. After permission arrived, while working-tree changes were underway, the [complete original suite](../results/phase3/pre_freeze_verification/baseline_036e8a4/original66.log) ran against an isolated pristine snapshot of the starting revision verified by the 26 hashes. All 66 passed in 4.598 seconds. This preserves the original implementation for comparison, although the full run finished after editing had begun. [Independent pre-correction probes](../results/phase3/pre_freeze_verification/baseline_036e8a4/before.txt) reproduced the short-episode error and the masking confound despite the passing suite.

Environment for both runs was Python 3.11.9 with its matching standard library on macOS 27.2.1 arm64. No third-party Python dependency, graph service, model or plotting package participates in the verification. Git must have the starting commit locally. Run commands from the repository root. The original suite used the following invocation.

```sh
python3.11 -m unittest -v experiments.phase3.test_data experiments.phase3.resolver.test_resolver experiments.phase3.refinement.test_refinement
```

## Researcher-authorized in-memory exception

The researcher authorized only the two [dataset tests](../experiments/phase3/test_data.py#L195) below to call the builder in memory and accepted the separate controlled verification. This permission excludes all other dataset generation, persistent dataset writes, and access to either the protected seed or the protected dataset. These two tests are already included in the 66 original tests and the 85-test total.

| Test | Enforced builder arguments | Accepted result |
|---|---|---|
| `test_reproduce` | Exactly one call using `CONFIG["development_seed"]` and `"development"`. The generated objects were compared with stored development in memory. | Passed in 0.787 s |
| `test_disjoint` | Exactly one call using the artificial constant `7352` and the existing label `"evaluation"`. The [builder](../experiments/phase3/__main__.py#L44) uses this label to select offset 7. It receives the dummy seed directly and performs no split lookup. | Passed in 1.574 s |

**Execution controls.** Python ran with `-B` to disable bytecode writes. A Python audit hook limited dataset reads to the two pinned manifests and their listed files. It rejected write, append, create and truncate opens, selected filesystem mutations and subprocess launches. A wrapper checked the seed and label before delegating each call to the original builder. The controlled run used no dataset writer. This describes the separate two-test process. The full replay uses its own data guard and writes research outputs outside the dataset tree.

**Integrity checks.** Before execution the harness matched both manifest SHA-256 values against the pins in the source verification table and checked each listed file against its stored digest. A `finally` block repeated the checks and compared the two complete file-digest maps.

| Stored input | Files matching before | Files matching after | Manifest SHA-256 before and after | Changed files |
|---|---:|---:|---|---:|
| Development | 9/9 | 9/9 | `94e648a0a13350ed4abf4771e46fbe962688f2dfc1366f34f738708ec2239b49` | 0 |
| Fixtures | 7/7 | 7/7 | `c87c68abd615eff135e9b285d52a8d6381abedae627d4968ef8f3db7be2c9a0d` | 0 |

The first direct test invocation omitted class setup and failed before calling the builder. Its before-and-after hashes also matched. Running each test through `unittest.TestSuite` restored the normal class setup. Both passed without changing the tests or stored inputs. Neither the protected seed nor protected data were accessed, including for hashing.

The [accepted command](../results/phase3/pre_freeze_verification/controlled_in_memory/command.txt) and [machine-readable record](../results/phase3/pre_freeze_verification/controlled_in_memory/verification.json) were saved retrospectively outside the timestamped replay. The record transcribes the observed results. It leaves the original run manifest intact.

## Verification and results

The following commands verify the historical archives and perform the complete audit. The last command creates a new timestamped directory.

```sh
python3.11 -m experiments.phase3.resolver --verify results/phase3/resolver_development/20261231T184526.660858Z
python3.11 -m experiments.phase3.refinement.runner --verify results/phase3/refinement_development/20261231T220027.989625Z
python3.11 -m experiments.phase3.verification
```

The [test log](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/tests.log) records 66 existing plus 19 new tests, 85 passed, zero failures or skips. Test-only invocation follows.

```sh
python3.11 -m unittest -v experiments.phase3.test_data experiments.phase3.resolver.test_resolver experiments.phase3.refinement.test_refinement experiments.phase3.verification.test_verification
```

| Check | Evidence and outcome |
|---|---|
| Historical compatibility | Each historical verifier rescored 25,920 method–history combinations. The two verifiers also replayed four and five selected configurations respectively. |
| Temporal and data isolation | All 26 data fixtures and tests for prefix consistency, future events, disclosure, deterministic replay, truth corruption, isolated labels and same-time decisions passed. The Phase 3.5 runner restricts Python file opens and directory enumeration beneath the v1 data root to development and fixtures, and rejects write opens. The rejection test uses a fictitious path. This guard supplements inspection of the call paths. It is not a process sandbox. |
| Locked grid | Each configuration from the archived grid matches the serialized definition after interpreting the previously absent dependency flag as inherited. There are 80 configurations, 3,051 documents, 228 public streams, 144 matched-world scores, 144 independent process histories and 36 stress histories per method. No search or reselection took place. |
| Decisions and service | All [787,558 decisions](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/replay.csv) matched including eligibility, weights, paths and causes. Run IDs and elapsed nanoseconds are excluded. All 25,920 scores conserve known duration and no unsupported service occurred. Fractional histories and aggregate duration tests pass. |
| Tables | [All ten deterministic CSVs](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/tables.csv) matched by bytes, including 5,920 aggregate rows, 11,520 multiplicity rows, 369 paired rows, 14 reference checks and all path, ranking, frontier, fold and nearest comparisons. The old diagnostic header is restored solely in the temporary comparison. Historical timing, images and supplementary exports were not regenerated. |
| Authored cases | All [15 Phase 3.4 regressions](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/authored.json) retained their decision traces. [Six metric corrections](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/differences.json) affect only `regression / I01_multiple`. No change in any daily-grid development score. |
| Mechanisms | [Nine cases × four visibility settings](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/factorial.json) separate public grouping from propagation. Three additional grouping-only checks matched the fully masked G1, G2 and G3 traces. These comparisons are diagnostic controls. |
| Statistical reproduction | Seed 34017 for grouped folds and paired resampling, 5,000 draws. The [recognition analysis](MA-BMF_Phase_3_5_Genuine_Change_and_False_Adoption_Analysis.md) gives the denominators, method contrasts and selected traces. |

**Numerical check.** The initial in-memory comparison flagged 1,335 differences in `effective_support`. An early comparison attributed them incorrectly to the endpoint fix. The largest absolute difference was 1.14 × 10⁻¹³. Phase 3.4 summed weights after JSON serialization had sorted the eligible keys. Summation in insertion order rounds differently. Repeating the additions in archive order after verifying trace equality removed every discrepancy. [The diagnostic](../results/phase3/pre_freeze_verification/20270101T091253.041361Z/rounding.json) records both values, method, history and cause. It is separate from the six actual corrections. No tolerance was applied to accept different CSVs.

## Execution identity and post-commit procedure

The [provenance module](../experiments/phase3/verification/provenance.py) records branch, starting HEAD and porcelain status including untracked files before creating outputs. A clean tree records HEAD in `executed_commit`. A dirty tree records null and `implementation = uncommitted`. `baseline_commit` separately pins the historical source used for comparison. The verification manifest records all 32 Python source digests, commands, environment, specification, configuration, dataset and archive identities, random seeds, test counts and artifact digests. Source hashes are checked again before completion. The manifest excludes its own digest. Timing in the test log varies, so verification checks the saved log's hash and rerun counts, with exact digest comparisons for deterministic outputs.

The pre-commit verification command used temporary output. It validated the reviewed source hashes, stored artifact hashes, historical inputs and configuration. The fresh execution passed all 85 tests and reproduced all 12 deterministic artifacts. A separate check of the transition records matched the archived first-correct, first-adopted and detected counts for all seven policies, including the cap control.

```sh
python3.11 -m experiments.phase3.verification --verify results/phase3/pre_freeze_verification/20270101T091253.041361Z
```

**After researcher review and an approved commit** including the implementation and audit files, use a clean checkout with the same environment and full Git history.

```sh
git status --short
git rev-parse HEAD
python3.11 -m experiments.phase3.verification --require-clean --verify results/phase3/pre_freeze_verification/20270101T091253.041361Z
```

Expect empty status, the new revision, 85 passing tests, six changed fixture cells and verification of all deterministic outputs at that revision. The clean check refuses a dirty checkout. A different implementation requires separate review. To retain a separate clean-execution manifest after successful verification, the optional command below creates a fresh archive. It leaves the reviewed record unchanged.

```sh
python3.11 -m experiments.phase3.verification --require-clean
```

The exact post-commit execution remains pending approval. An uncommitted development run cannot certify an eventual clean revision. These commands do not perform a methodology freeze or open protected data.
