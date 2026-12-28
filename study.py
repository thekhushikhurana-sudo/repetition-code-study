"""Sample the Q# circuit once per setting, then compare matched decoder runs."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import qsharp

ANGLES = (0.0, 0.058, 0.116, 0.174, 0.232)
SIZES = (512, 1024, 2048, 4096, 8192)
TEST = 8192
SEEDS = range(100, 120)
DATA = 0.116
METRICS = ("reference", "vote", "partial", "full", "unseen",
           "vote_minus_full", "partial_minus_full", "small_minus_full")


def probabilities(d, bit, ancilla, data=DATA):
    qsharp.init(project_root=".")
    qsharp.eval(f"use reg = Qubit[{2*d}]; Repetition.PrepareRound(reg, {bit}, {d}, {data}, {ancilla});")
    p = np.abs(qsharp.dump_machine().as_dense_state()) ** 2
    qsharp.eval("ResetAll(reg);")
    if len(p) != 4**d or not np.isclose(p.sum(), 1, atol=1e-9, rtol=0):
        raise ValueError("Unexpected state size or normalization")
    return p / p.sum()


def features(d):
    # Q# dump order: first qubit is the high bit, reference is the low bit.
    register = np.arange(4**d)
    data = np.zeros_like(register)
    ones = np.zeros_like(register)
    for shift in range(2*d-1, 0, -2):
        bit = (register >> shift) & 1
        data = 2*data + bit
        ones += bit
    return data, register >> 1, 2*ones - d


def lookup(train, test, size, fallback):
    zero, one = (np.bincount(row, minlength=size) for row in train)
    margin = one[test] - zero[test]
    return np.where(margin == 0, fallback, margin > 0), (one[test] + zero[test]) == 0


def evaluate(d, maps, train, test, ties, sizes=SIZES):
    data, code, margin = maps
    vote = np.where(margin[test] == 0, ties, margin[test] > 0)
    labels = np.array([[0], [1]])
    for n in sizes:
        subset = train[:, :n]
        partial, _ = lookup(data[subset], data[test], 2**d, vote)
        full, unseen = lookup(code[subset], code[test], 2**(2*d-1), vote)
        errors = [(guess != labels).mean(axis=1) for guess in (test & 1, vote, partial, full)]
        if n == sizes[0]:
            baseline = errors[3]
        values = np.array([*errors, unseen.mean(axis=1), errors[1]-errors[3],
                           errors[2]-errors[3], baseline-errors[3]])
        for bit in (0, 1):
            yield n, bit, *values[:, bit]
        yield n, "both", *values.mean(axis=1)


def run(folder):
    folder.mkdir(parents=True, exist_ok=False)
    config = dict(seeds=list(SEEDS), test=TEST, training=SIZES, data_pi=DATA,
                  ancilla_pi=ANGLES, numpy=np.__version__, python=sys.version)
    (folder / "config.json").write_text(json.dumps(config, indent=2))
    with (folder / "runs.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["distance", "ancilla_pi", "seed", "training", "input", *METRICS])
        for d in range(3, 9):
            maps = features(d)
            for i, angle in enumerate(ANGLES):
                p = [probabilities(d, bit, angle) for bit in (0, 1)]
                samples = []
                flips = []
                for seed in SEEDS:
                    rng = np.random.default_rng([seed, d, i])
                    rows = np.stack([rng.choice(len(x), SIZES[-1]+TEST, p=x) for x in p]).astype(np.uint16)
                    ties = rng.integers(2, size=(2, TEST), dtype=np.uint8)
                    samples.append(rows)
                    flips.append(ties)
                    for result in evaluate(d, maps, rows[:, :-TEST], rows[:, -TEST:], ties):
                        writer.writerow([d, angle, seed, *result])
                np.savez_compressed(folder / f"d{d}_a{i}.npz", register=samples, ties=flips)
            print(f"Distance {d} finished", flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
