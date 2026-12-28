"""Plot a single comparison run, averaging the two equally sampled inputs."""
import csv
import sys
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

folder = Path(sys.argv[1])
with (folder / "rates.csv").open() as file:
    rows = list(csv.DictReader(file))

angles = sorted({float(r["ancilla_pi"]) for r in rows})
distances = sorted({r["distance"] for r in rows})
fig, panels = plt.subplots(len(distances), 1, figsize=(8, 2.3 * len(distances) + 1),
                           sharex=True, sharey=True, squeeze=False)
for d, (ax,) in zip(distances, panels):
    for key, label, color, marker in [
        ("vote", "Majority vote", "#b84b25", "o"),
        ("data_lookup", "Data lookup", "#435aaa", "s"),
        ("full_lookup", "Data + ancilla lookup", "#007664", "^"),
    ]:
        rates = [100 * mean(float(r[key]) for r in rows
                            if r["distance"] == d and float(r["ancilla_pi"]) == a)
                 for a in angles]
        ax.plot(angles, rates, marker=marker, color=color, label=label)
    ax.set_title(f"Distance {d}", loc="left", fontsize=11)
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.2)
    ax.set_ylabel("Error (%)")
    ax.set_xticks(angles)

fig.suptitle("Decoding error by ancilla rotation", fontsize=16)
fig.legend(*panels[0, 0].get_legend_handles_labels(), loc="upper center",
           bbox_to_anchor=(0.5, 0.965), ncol=3, frameon=False)
ax.set_xlabel("Ancilla rotation per layer (multiples of π)")
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(folder / "comparison.png", dpi=160)
