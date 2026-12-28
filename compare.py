"""Compare decoders on the same held-out Q# measurements."""
import argparse
import csv
import random
from collections import Counter
from pathlib import Path

import qsharp


def key(row, full):
    # The last bit is always the independent reference.
    return tuple(row[:-1] if full else row[:-1:2])


def train(samples, full):
    counts = Counter()
    for bit, row in samples:
        counts[key(row, full)] += 1 if bit else -1
    return counts


def predict(table, pattern, fallback):
    score = table[pattern]
    return int(score > 0) if score else fallback


def sample(d, data, ancilla, shots):
    for bit in (0, 1):
        for start in range(0, shots, 128):
            size = min(128, shots - start)
            rows = qsharp.eval(
                f"Repetition.SampleRounds({bit}, {d}, {data:.12f}, {ancilla:.12f}, {size})"
            )
            for row in rows:
                yield bit, tuple(map(int, row))


def compare(training, testing, rng):
    partial = train(training, False)
    full = train(training, True)
    for bit, row in testing:
        data = key(row, False)
        margin = 2 * sum(data) - len(data)
        vote = int(margin > 0) if margin else rng.randrange(2)
        basic = predict(partial, data, vote)
        aware = predict(full, key(row, True), vote)
        yield bit, row, vote, basic, aware, key(row, True) not in full


def run(args):
    args.out.mkdir(parents=True, exist_ok=False)
    qsharp.init(project_root=".")
    qsharp.set_quantum_seed(args.seed)
    rng = random.Random(args.seed)
    with (args.out / "shots.csv").open("w", newline="") as raw, (
        args.out / "rates.csv"
    ).open("w", newline="") as summary:
        shots = csv.writer(raw)
        rates = csv.writer(summary)
        fields = ["seed", "distance", "data_pi", "ancilla_pi"]
        shots.writerow(fields + ["split", "input", "register", "vote", "data_lookup", "full_lookup"])
        rates.writerow(fields + ["input", "n", "reference", "vote", "data_lookup",
                                 "full_lookup", "unseen", "full_wins", "vote_wins"])
        for d in args.distances:
            for angle in args.ancilla:
                setting = [args.seed, d, args.data, angle]
                if args.train is not None:
                    # Independent streams keep the test shots fixed across training sizes.
                    stream = args.seed * 100000000 + d * 10000000 + round(angle * 1000000) * 2
                    qsharp.set_quantum_seed(stream)
                    rng.seed(stream)
                training = list(sample(d, args.data, angle, args.train or args.shots))
                for bit, row in training:
                    shots.writerow(setting + ["train", bit, "".join(map(str, row)), "", "", ""])
                if args.train is not None:
                    qsharp.set_quantum_seed(stream + 1)
                testing = sample(d, args.data, angle, args.shots)
                totals = [Counter(), Counter()]
                for bit, row, vote, basic, aware, unseen in compare(training, testing, rng):
                    shots.writerow(setting + ["test", bit, "".join(map(str, row)), vote, basic, aware])
                    counts = totals[bit]
                    for name, guess in zip(("ref", "vote", "basic", "full"), (row[-1], vote, basic, aware)):
                        counts[name] += guess != bit
                    counts["unseen"] += unseen
                    counts["wins"] += aware == bit and vote != bit
                    counts["losses"] += aware != bit and vote == bit
                for bit, counts in enumerate(totals):
                    errors = [counts[k] / args.shots for k in ("ref", "vote", "basic", "full", "unseen")]
                    rates.writerow(setting + [bit, args.shots] + errors + [counts["wins"], counts["losses"]])
                print(f"d={d}, ancilla={angle} pi complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--shots", type=int, default=256)
    parser.add_argument("--train", type=int, help="Training shots per input; enables fixed test streams")
    parser.add_argument("--distances", nargs="+", type=int, choices=range(3, 9), default=[3, 4, 5])
    parser.add_argument("--data", type=float, default=0.116)
    parser.add_argument("--ancilla", nargs="+", type=float, default=[0.0, 0.058, 0.116, 0.174, 0.232])
    args = parser.parse_args()
    if args.train is not None and args.train < 1:
        parser.error("Training size must be positive.")
    if args.shots < 1 or not all(0 <= x <= 1 for x in [args.data, *args.ancilla]):
        parser.error("Use positive shots and angles between 0 and 1 (units of pi).")
    run(args)
