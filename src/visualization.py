"""Visual summaries for the reproducibility archive."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot(rows, output):
    overall = [r for r in rows if r["scope"] == "overall"]
    methods = [r["scenario"] for r in overall]
    labels = sorted({r["class"] for r in rows if r["scope"] == "class"})
    lookup = {(r["scenario"], r["class"]): r["mAP"] for r in rows}
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    pos = np.arange(5)
    for i, (key, color) in enumerate([("mAP", "#12685c"), ("P@10", "#385892")]):
        bars = left.bar(pos + (i - .5) * .4, [r[key] for r in overall], width=.38,
                        color=color, label=key)
        left.bar_label(bars, fmt="%.3f", fontsize=8, padding=3)
    codes = ["S1", "S2", "S3", "S4", "S5"]
    left.set(xticks=pos, xticklabels=codes, ylim=(0, 1), title="Overall retrieval performance")
    left.legend(frameon=False, ncol=2)
    left.spines[["top", "right"]].set_visible(False)
    grid = np.array([[lookup[m, c] for m in methods] for c in labels])
    right.imshow(grid, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    right.set(xticks=pos, xticklabels=codes, yticks=np.arange(8), yticklabels=labels,
              title="Mean average precision by query class")
    for (i, j), value in np.ndenumerate(grid):
        right.text(j, i, f"{value:.3f}", va="center", ha="center",
                   color="white" if value > .55 else "#152943")
    fig.savefig(output / "comparison.png", dpi=180)
    plt.close(fig)
