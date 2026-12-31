"""Draw the exact grading ranges beside the earlier template bootstrap intervals."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

PAPER = Path(__file__).resolve().parent
EXP = PAPER.parent / "experiments"
plt.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans", "font.size": 8})


def main():
    report = json.loads(next(EXP.glob("14_*/bounds.json")).read_text())
    original = json.loads(next(EXP.glob("12_*/out/arm12c_summary.json")).read_text())
    fig, axes = plt.subplots(1, 2, figsize=(6.73, 2.43), sharey=True)
    colors = ["#535D70", "#00716D", "#A34414"]
    labels = ["Generator bootstrap", "Disputed grades", "Grades and inclusion"]
    for ax, kind, metric, title in zip(
        axes, ("iso", "matched"), ("orig_minus_iso_v2", "orig_minus_matched"),
        ("Original − renamed", "Original − digit-matched")
    ):
        ax.set_title(title, loc="left", weight="bold", fontsize=9)
        ax.axvline(0, color="#303743", lw=.9, zorder=0)
        for cap, center in zip(report["budgets"], (1, 0)):
            cell = report[kind][str(cap)]
            boot = original["runs"][f"qwen3_8b_{cap}"]["metrics"]["MAJ3_BLIND_MATH"][metric]
            assert round(cell["majority_pp"], 2) == boot["diff_pp"]
            for i, (left, right) in enumerate(((boot["lo"], boot["hi"]),
                                               cell["bounds_pp"], cell["reference_bounds_pp"])):
                y = center + .225 * (1 - i)
                ax.plot([left, right], [y, y], color=colors[i], lw=2, marker="|", ms=6)
                if i == 0:
                    ax.plot(boot["diff_pp"], y, "o", ms=4, color=colors[i])
        ax.set(xlim=(-15, 23), ylim=(-.5, 1.48), xticks=(-10, 0, 10, 20))
        ax.set_yticks([1, 0], ["2,048 tokens", "4,096 tokens"])
        ax.grid(axis="x", color="#e1e5e8", lw=.6)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=4)
        ax.spines[:].set_visible(False)
    handles = [Line2D([], [], color=c, lw=2, marker="o" if i == 0 else "|", ms=4)
               for i, c in enumerate(colors)]
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False,
               handlelength=1.5, handletextpad=.6, columnspacing=1.45)
    fig.text(.55, .164, "Accuracy difference (percentage points)", ha="center")
    fig.subplots_adjust(left=.13, right=.99, bottom=.32, top=.84, wspace=.18)
    fig.savefig(PAPER / "fig3_adjudication.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
