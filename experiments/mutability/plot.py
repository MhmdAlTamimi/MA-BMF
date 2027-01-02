"""Draw the calibration plot of the report from bins.csv. The only step that needs matplotlib."""
import matplotlib
import matplotlib.pyplot as plt

from src.datasets.wikidata.clean import lines
from src.mutability.predictions import CONDITIONS

FILE = "outputs/mutability/wikidata-calibration.png"
INK, MUTED, GRID, BLUE, ORANGE = "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230"


def main():
    matplotlib.use("Agg")
    plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": GRID,
                         "xtick.color": MUTED, "ytick.color": MUTED})
    bins = lines("bins")
    figure, axes = plt.subplots(2, 4, figsize=(10, 4.2), sharex=True, sharey="row", height_ratios=(3, 1),
                                layout="constrained")
    for condition, above, below in zip(CONDITIONS, *axes):
        stayed, valid = ([x for x in bins if x["condition"] == condition and x["outcome"] == outcome]
                         for outcome in ("persistence", "validity"))
        predicted = [float(x["predicted"]) for x in stayed]
        above.plot((0, 1), (0, 1), color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
        above.scatter(predicted, [float(x["share"]) for x in stayed], s=36, color=BLUE, zorder=3,
                      label="Stayed unchanged")
        above.scatter(predicted, [float(x["share"]) for x in valid], s=90, facecolors="none", edgecolors=ORANGE,
                      linewidths=1.5, zorder=3, label="Still correct at the target")
        above.set_title(condition.capitalize(), fontsize=10, color=INK)
        below.bar([float(x["bin"]) + 0.05 for x in stayed], [int(x["cases"]) for x in stayed], width=0.085, color=BLUE)
        for axis in (above, below):
            axis.grid(color=GRID, linewidth=0.6)
            axis.set_axisbelow(True)
            axis.spines[["top", "right"]].set_visible(False)
            axis.tick_params(length=0)
    axes[0, 0].set(xlim=(0, 1), ylim=(0, 1), xticks=(0, 0.5, 1), ylabel="What happened (share)")
    axes[1, 0].set_ylabel("Cases")
    axes[1, 0].yaxis.set_major_formatter("{x:,.0f}")
    figure.supxlabel("Predicted chance of staying", fontsize=9, color=MUTED)
    figure.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside upper left", ncols=2, frameon=False)
    figure.savefig(FILE, dpi=150)
    print(f"Calibration plot written to {FILE}.")


if __name__ == "__main__":
    main()
