"""Optional publication figure from development summaries."""
import argparse
import csv
from pathlib import Path


def draw(folder, target):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    with (folder / "aggregate.csv").open() as stream:
        data = {
            r["method"]: r
            for r in csv.DictReader(stream)
            if r["panel"] == "B" and r["factor"] == "all"
        }
    with (folder / "paired.csv").open() as stream:
        contrasts = {
            (r["contrast"], r["regime"]): r
            for r in csv.DictReader(stream)
            if r["metric"] == "correct_fraction"
        }
    fig, axes = plt.subplots(
        1, 2, figsize=(12, 5.4), gridspec_kw={"width_ratios": [1.45, 1]}
    )
    names = [
        "latest",
        "decay_0",
        "decay_0.5",
        "unit_documents",
        "unit",
        "M0",
        "M1",
        "M2",
        "M3",
    ]
    labels = [
        "Latest reference",
        "Decay, positive lead",
        "Decay, lead 0.5",
        "Document count",
        "Origin count",
        "M0 fixed",
        "M1 window",
        "M2 threshold",
        "M3 both",
    ]
    ax = axes[0]
    left = [0.0] * len(names)
    for column, label, color in [
        ("correct_fraction", "Correct", "#17736c"),
        ("wrong_fraction", "Wrong", "#b54d39"),
        ("unresolved_fraction", "Unresolved", "#c9d4df"),
    ]:
        vals = [100 * float(data[n][column]) for n in names]
        ax.barh(labels, vals, left=left, label=label, color=color, height=0.63)
        if label == "Correct":
            for i, v in enumerate(vals):
                ax.text(
                    v - 1,
                    i,
                    f"{v:.1f}%",
                    va="center",
                    ha="right",
                    fontsize=9,
                    color="white",
                )
        left = [a + b for a, b in zip(left, vals)]
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(PercentFormatter())
    ax.set_title("Share of known time by served state", loc="left", fontsize=12)
    ax.legend(
        ncol=3, loc="upper left", bbox_to_anchor=(0, -0.12), frameon=False, fontsize=9
    )
    ax = axes[1]
    keys = [
        ("M1-M0", "all"),
        ("M1-M0", "aligned"),
        ("M1-M0", "neutral"),
        ("M1-M0", "reversed"),
        ("M2-M0", "all"),
        ("M3-M0", "all"),
        ("M1-placebo", "aligned"),
    ]
    labels = [
        "M1 overall",
        "M1 aligned",
        "M1 neutral",
        "M1 reversed",
        "M2 overall",
        "M3 overall",
        "M1 vs placebo, aligned",
    ]
    for i, key in enumerate(keys):
        r = contrasts[key]
        v, lo, hi = [100 * float(r[k]) for k in ("delta", "lower", "upper")]
        ax.errorbar(
            v, i, xerr=[[v - lo], [hi - v]], fmt="o", capsize=3, color="#184761"
        )
    ax.axvline(0, color="#596675", ls="--", lw=1)
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    ax.set_title("Change in correct service time", loc="left", fontsize=12)
    ax.set_xlabel("Percentage points vs M0 unless indicated")
    for ax in axes:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color="#e7ebee", lw=0.6)
        ax.set_axisbelow(True)
    fig.suptitle(
        "MA-BMF development results  ·  144 process histories",
        x=0.05,
        ha="left",
        fontsize=15,
        weight="bold",
    )
    fig.text(
        0.05,
        0.02,
        "Paired 95% percentile intervals from 5,000 block resamples. Synthetic development data.",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.065, 1, 0.95))
    fig.savefig(target, dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    draw(args.run, args.target)
