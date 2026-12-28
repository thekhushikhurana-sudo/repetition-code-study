"""Report pointwise paired intervals across 20 independent simulation runs."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from study import ANGLES, METRICS, SEEDS, SIZES


def interval(values):
    values = np.asarray(values)
    if len(values) != 20:
        raise ValueError("Expected 20 independent seed estimates")
    mean = values.mean(axis=0)
    half = 2.093024054 * values.std(axis=0, ddof=1) / np.sqrt(20)
    return mean, mean-half, mean+half


def summarize(folder):
    groups = defaultdict(dict)
    with (folder / "runs.csv").open() as file:
        for row in csv.DictReader(file):
            d, angle = int(row["distance"]), float(row["ancilla_pi"])
            seed, n = int(row["seed"]), int(row["training"])
            values = np.array([float(row[k]) for k in METRICS])
            for a in (angle, "average"):
                key = d, a, n, row["input"]
                groups[key].setdefault(seed, []).append(values)
    if len(groups) != 6 * 6 * len(SIZES) * 3:
        raise ValueError("Incomplete study")
    stats = {}
    with (folder / "summary.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["distance", "ancilla_pi", "training", "input", "metric", "mean", "low95", "high95"])
        for key, runs in groups.items():
            expected = len(ANGLES) if key[1] == "average" else 1
            if set(runs) != set(SEEDS) or any(len(v) != expected for v in runs.values()):
                raise ValueError(f"Invalid runs at {key}")
            estimates = interval([np.mean(v, axis=0) for v in runs.values()])
            for name, triple in zip(METRICS, zip(*estimates)):
                stats[key + (name,)] = np.array(triple)*100
                writer.writerow([*key, name, *triple])
    return stats


def plot(folder, stats):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 3, figsize=(15, 8), layout="constrained")
    colors = ["#08796c", "#bf5029", "#4666ac", "#666070", "#b48108", "#334455"]
    def line(ax, x, keys, label, color):
        mean, lo, hi = np.array([stats[k] for k in keys]).T
        ax.plot(x, mean, "o-", ms=4, color=colors[color], label=label)
        ax.fill_between(x, lo, hi, color=colors[color], alpha=.16)
    distances = range(3, 9)
    for i, (metric, name) in enumerate(zip(("full", "vote", "partial", "reference"),
                                           ("Full", "Vote", "Data only", "Bare"))):
        line(axes[0,0], distances, [(d,"average",8192,"both",metric) for d in distances], name, i)
    for bit in ("0", "1"):
        line(axes[0,1], distances, [(d,"average",8192,bit,"full") for d in distances], f"Input {bit}", int(bit))
    for i, d in enumerate(distances):
        for ax, metric in zip((axes[0,2], axes[1,0]), ("vote_minus_full", "partial_minus_full")):
            line(ax, ANGLES, [(d,a,8192,"both",metric) for a in ANGLES], f"d={d}", i)
        for ax, metric in zip(axes[1,1:], ("full", "unseen")):
            line(ax, SIZES, [(d,"average",n,"both",metric) for n in SIZES], f"d={d}", i)
    for i, (ax, title) in enumerate(zip(axes.flat, [
        "Error by decoder (%)", "Full decoder error by input (%)", "Vote minus full error (pp)",
        "Data-only minus full error (pp)", "Full decoder error (%)", "Unseen patterns (%)"])):
        ax.set_title(title, loc="left", weight="bold", fontsize=11)
        ax.grid(alpha=.17)
        ax.spines[["top","right"]].set_visible(False)
        if i < 2:
            ax.set_xlabel("Distance")
        elif i < 4:
            ax.axhline(0, color="black", linewidth=.7)
            ax.set_xticks(ANGLES)
            ax.set_xlabel("Ancilla rotation (× π)")
        else:
            ax.set_xscale("log", base=2)
            ax.set_xticks(SIZES, list(map(str, SIZES)))
            ax.set_xlabel("Training shots per input")
        if i < 3:
            ax.legend(ncol=2, fontsize=8, frameon=False)
    fig.suptitle("Repetition code  |  20 seeds, pointwise 95% intervals  •  colors by distance shared across last four panels")
    fig.savefig(folder / "study.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    plot(folder, summarize(folder))
