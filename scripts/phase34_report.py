"""Build the development-only V4 data and figures from the verified Phase 3.4 run."""
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path
from random import Random
from statistics import mean
import json

from experiments.phase3.refinement.runner import (
    OLD,
    OUT,
    digest,
    read_csv,
    table,
    write_json,
)
from experiments.phase3.refinement.analysis import SEED
from experiments.phase3.refinement.fixtures import at, report
from experiments.phase3.resolver.engine import decisions
from experiments.phase3.resolver.policy import Config
from experiments.phase3.resolver.statistics import blocks, bootstrap
from experiments.phase3.schemas import validate_observations

RUN = OUT / "20261231T220027.989625Z"
TARGET = OUT / "v4"
SHORTLIST = ("latest", "G3_W1", "G2_D0_hybrid")
REFERENCES = ("latest", "M0", "unit_documents", "decay_0", "hybrid_0", "w1", "annual")


def paired_shortlist():
    data = defaultdict(dict)
    for row in read_csv(RUN / "per_history.csv"):
        if row["panel"] == "B":
            data[row["method"]][row["history"]] = row
    groups = blocks(data["latest"].values())
    rng = Random(SEED)
    draws = [
        tuple(k + rng.randrange(8) for k in range(0, 48, 8) for _ in range(8))
        for _ in range(5000)
    ]
    results = []
    for candidate in SHORTLIST[1:]:
        for ref in REFERENCES:
            for metric in (
                "correct_fraction",
                "wrong_fraction",
                "unresolved_fraction",
                "recall",
                "incorrect_rate",
                "outdated_rate",
            ):
                # Recompute event rates on the resampled denominators, including zero-event blocks.
                fields = {
                    "recall": ("deadline_correct", "transitions"),
                    "incorrect_rate": ("incorrect_adopted", "incorrect_reports"),
                    "outdated_rate": ("outdated_adopted", "outdated_reports"),
                }
                if metric in fields:
                    num, den = fields[metric]
                    nums, dens = [], []
                    for group in groups.values():
                        items = [
                            (data[candidate][h], data[ref][h]) for h in group.values()
                        ]
                        nums.append(
                            sum(
                                int(x.get(num) or 0) - int(y.get(num) or 0)
                                for x, y in items
                            )
                        )
                        dens.append(sum(int(x.get(den) or 0) for x, y in items))

                    def effect(indices):
                        return sum(nums[i] for i in indices) / sum(
                            dens[i] for i in indices
                        )

                    delta = effect(range(48))
                    samples = sorted(effect(indices) for indices in draws)
                    lower, upper = samples[125], samples[4874]
                else:
                    matrix = [
                        mean(
                            float(data[candidate][h][metric])
                            - float(data[ref][h][metric])
                            for h in group.values()
                        )
                        for group in groups.values()
                    ]
                    delta, lower, upper = bootstrap(matrix, draws)
                results.append(
                    dict(
                        candidate=candidate,
                        reference=ref,
                        metric=metric,
                        delta=delta,
                        lower=lower,
                        upper=upper,
                        blocks=48,
                        draws=len(draws),
                        seed=SEED,
                    )
                )
    return results


def chart(rows, paired):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    methods = [
        "latest",
        "M0",
        "unit_documents",
        "decay_0",
        "hybrid_0",
        "G3_W1",
        "G2_D0_hybrid",
    ]
    labels = [
        "Latest reference",
        "M0",
        "Documents",
        "Origin decay",
        "Origin hybrid",
        "G3_W1",
        "G2_D0_hybrid",
    ]
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(11, 7.7),
        layout="constrained",
        gridspec_kw={"height_ratios": [2, 1]},
    )
    fig.suptitle("MA-BMF · Phase 3.4 development results", fontsize=17, weight="bold")
    ax = axes[0]
    ax.set_title(
        "Known service time across 144 process histories", loc="left", fontsize=13
    )
    left = [0.0] * len(methods)
    for outcome, color in zip(
        ("correct", "wrong", "unresolved"), ("#18675e", "#af4328", "#b8c7d3")
    ):
        vals = [float(rows[m][outcome + "_fraction"]) * 100 for m in methods]
        bars = ax.barh(labels, vals, left=left, label=outcome.capitalize(), color=color)
        ax.bar_label(
            bars,
            labels=[f"{v:.1f}%" if v > 5 else "" for v in vals],
            label_type="center",
            color="#132838" if outcome == "unresolved" else "white",
            fontsize=10,
        )
        left = [v + offset for v, offset in zip(vals, left)]
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(PercentFormatter())
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.27), frameon=False)
    ax = axes[1]
    ax.set_title(
        "Change from latest reference · 95% paired block bootstrap intervals",
        loc="left",
        fontsize=13,
    )
    ax.axvline(0, color="#5f6774", lw=1, ls="--")
    for row in paired:
        if row["reference"] != "latest" or row["metric"] not in (
            "correct_fraction",
            "recall",
        ):
            continue
        label = row["candidate"] + (
            " · Correct time"
            if row["metric"] == "correct_fraction"
            else " · 90-day recall"
        )
        x, lo, hi = (row[k] * 100 for k in ("delta", "lower", "upper"))
        ax.errorbar(
            x,
            label,
            xerr=[[x - lo], [hi - x]],
            fmt="o",
            capsize=4,
            color="#18675e" if row["metric"] == "correct_fraction" else "#3d568c",
        )
    ax.set_xlabel("Percentage points")
    ax.invert_yaxis()
    for ax in axes:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    fig.savefig(TARGET / "service.png", dpi=170)
    plt.close(fig)


def provenance_checks():
    """Small public-only checks for branching copies and missing publishers."""
    cache = json.loads(
        Path("data/phase3/v1/fixtures/visible/mutability.json").read_text()
    )
    scenarios = {
        "two_copies": [
            report(1),
            report(2, source="first_copy", copied_from="R1"),
            report(3, source="second_copy", copied_from="R1"),
            report(4, day=2, assertion="retraction", corrects="R1"),
        ],
        "unknown_publisher": [report(1, source=None)],
        "anonymous": [report(1, origin=None, source=None)],
    }
    checks = []
    for name, stream in scenarios.items():
        validate_observations(stream)
        trace = decisions(stream, [at(1), at(2)], cache, Config(name, grouping="root"))
        for record in trace:
            record.pop("cost_ns")
        last = trace[-1]
        if name == "two_copies":
            if last["value"] is not None or any(
                last["excluded"].get(key) != "withdrawn_ancestor"
                for key in ("R2", "R3")
            ):
                raise ValueError(name)
        else:
            group = "root:R1" if name == "unknown_publisher" else "publisher:anonymous"
            if last["eligible"]["R1"]["group"] != group:
                raise ValueError(name)
        checks.append(
            dict(case=name, events=[asdict(event) for event in stream], trace=trace)
        )
    return checks


def main():
    TARGET.mkdir(exist_ok=True)
    manifest = json.loads((RUN / "manifest.json").read_text())
    for name in (
        "per_history.csv",
        "aggregate.csv",
        "configurations.json",
        "rankings.csv",
    ):
        if digest(RUN / name) != manifest["artifacts"][name]:
            raise ValueError(name)
    rows = {
        r["method"]: r
        for r in read_csv(RUN / "aggregate.csv")
        if r["panel"] == "B" and r["factor"] == "all"
    }
    pairs = paired_shortlist()
    table(TARGET / "shortlist_pairs.csv", pairs)
    table(
        TARGET / "service.csv",
        [dict(row, unknown_days=row.get("unknown") or 0) for row in rows.values()],
    )
    write_json(TARGET / "provenance_checks.json", provenance_checks())
    chart(rows, pairs)
    configs = json.loads((RUN / "configurations.json").read_text())
    selected = [c for c in configs if c["name"] in SHORTLIST]
    proposal = dict(
        status="proposal_only",
        source_run=str(RUN),
        run_manifest_sha256=digest(RUN / "manifest.json"),
        code_sha256=manifest["code"],
        source_grid_sha256=manifest["config_sha256"],
        candidates=selected,
        primary=["G3_W1", "latest"],
        secondary=["G2_D0_hybrid", "latest"],
        activation="explicit researcher approval required",
    )
    write_json(Path("docs/MA-BMF_Phase_3_4_Proposed_Methodology_Freeze.json"), proposal)
    issues = [
        (
            "I01",
            "Missed subdaily boundary",
            "Ordered timestamp queue",
            "corrected",
            "I01_expiry, I01_activation",
        ),
        (
            "I02",
            "Dependent copy still eligible",
            "Exclude known withdrawn ancestors",
            "corrected for known pure copies",
            "I02_root, I02_late",
        ),
        (
            "I03",
            "Mixed provenance and repeated origin",
            "Root positions and origin cap",
            "investigated",
            "I03_unknown, I03_distinct",
        ),
        (
            "I04",
            "Re-entry bypassed switching threshold",
            "Track first entry and guard later entry",
            "investigated",
            "I04_gap",
        ),
        (
            "I05",
            "Absolute source paths",
            "Relative hashes and historical Git fallback",
            "corrected",
            "relocated verification",
        ),
        (
            "I06",
            "Arrival truth used for decisions",
            "Separate learning and served-state metrics",
            "corrected",
            "I06_learning",
        ),
        (
            "I07",
            "Wrong duration omitted",
            "Explicit wrong and unresolved axes",
            "corrected",
            "frontier.csv",
        ),
        (
            "I08",
            "Equal evidence assumed",
            "Temporal and margin sensitivities",
            "open",
            "paired.csv",
        ),
    ]
    table(
        TARGET / "issues.csv",
        [
            dict(issue=i, before=b, after=a, status=s, evidence=e)
            for i, b, a, s, e in issues
        ],
    )
    views = {
        "reference_check.csv": "Show matched histories and changed paths before and after corrections.",
        "aggregate.csv": "Filter B and factor=all for primary comparisons. Facet by grouping, temporal mode and regime using configurations.json. Plot 30, 60, 90 and 180-day recall separately.",
        "multiplicity.csv": "Sum positions and effective support by method. Show repeated hidden roots and origins as evaluator-only diagnostics.",
        "paths.csv": "Stack decision counts by path and loss cause. Show entry, re-entry and switch separately.",
        "paired.csv": "Plot paired differences and intervals in percentage points. Filter by regime for adaptive decay and hard expiry.",
        "rankings.csv": "Plot rank against wrong-day cost, with coverage, recall and adoption filters.",
        "frontier.csv": "Plot wrong versus unresolved duration, color by recall. Overlay all 59 candidates from rankings.csv at cost 1 and mark nondominated rows.",
        "nearest.csv": "Show signed gaps from the closest attained operating point.",
        "folds.csv": "Compare training selections and held-out loss across four grouped folds.",
        "regressions.json": "Plot public events and eligibility above the served state. Overlay evaluator truth separately. Highlight expiry, activation and withdrawal.",
        "failure_cases.jsonl.gz": "Show each side of the paired contrast. Link event IDs to weights, exclusions, scores, thresholds and paths. Keep stress cases separate.",
        "per_history.csv": "Inspect first-report adoption, wrong entries, detection and recovery by history.",
        "timing.csv": "Compare elapsed replay time with decisions and latency per decision.",
        "v4/boundary_and_withdrawal.json": "Compare the original and corrected event traces at noon and after withdrawal.",
        "v4/provenance_checks.json": "Inspect parallel copies, a missing publisher and anonymous fallback.",
        "v4/shortlist_pairs.csv": "Compare shortlist deltas and paired intervals in percentage points.",
        "v4/issues.csv": "Display each issue, original behavior, action and evidence.",
    }
    index = dict(
        scope="development only",
        source=str(RUN),
        historical=str(OLD),
        historical_cases=str(OLD / "failure_cases.jsonl.gz"),
        shortlist=dict(
            latest="simple reference",
            G3_W1="high coverage",
            G2_D0_hybrid="lower wrong duration",
        ),
        status="researcher review required",
        units="Service fractions and rates use [0,1]. Multiply these and signed differences by 100 for percent or percentage points.",
        report_code_sha256=digest(Path(__file__)),
        figures={
            str((OUT if name.startswith("v4/") else RUN) / name): description
            for name, description in views.items()
        },
        data={
            p.name: digest(p)
            for p in sorted(TARGET.iterdir())
            if p.name != "index.json"
        },
        proposal="docs/MA-BMF_Phase_3_4_Proposed_Methodology_Freeze.json",
    )
    write_json(TARGET / "index.json", index)


if __name__ == "__main__":
    main()
