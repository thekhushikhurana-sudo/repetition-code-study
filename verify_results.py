"""Replay the archived measurements without preparing any quantum states."""
import csv
import sys
from pathlib import Path

import numpy as np

from study import ANGLES, TEST, SEEDS, SIZES, evaluate, features


def verify(folder):
    with (folder / "runs.csv").open() as file:
        rows = csv.reader(file)
        next(rows)
        count = 0
        for d in range(3, 9):
            maps = features(d)
            for i, angle in enumerate(ANGLES):
                with np.load(folder / f"d{d}_a{i}.npz") as raw:
                    samples, ties = raw["register"], raw["ties"]
                if samples.shape != (len(SEEDS), 2, SIZES[-1]+TEST) or ties.shape != (len(SEEDS), 2, TEST):
                    raise ValueError("Unexpected archive shape")
                for seed, sample, coins in zip(SEEDS, samples, ties):
                    results = evaluate(d, maps, sample[:, :-TEST], sample[:, -TEST:], coins)
                    for result in results:
                        count += 1
                        if next(rows) != list(map(str, [d, angle, seed, *result])):
                            raise ValueError(f"Mismatch in run {count}")
        if next(rows, None) is not None:
            raise ValueError("Unexpected extra data")
    print(f"Verified {count} rows from saved shots.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
