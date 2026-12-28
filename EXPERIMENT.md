# Repetition code decoder study

## Full study

See README.md for commands. study.py prepares the same Q# state as the
direct circuit, once per distance, input and ancilla setting. All gates
before readout are deterministic. NumPy draws from squared amplitudes,
including the reference. This shortcut would need reconsideration for
random gates, mid-circuit measurements or hardware runs.

Seeds 100–119 each use independent streams per distance and angle index.
Each input has 8,192 training and 8,192 separate test shots. Training sets
are nested prefixes of 512, 1,024, 2,048, 4,096 and 8,192 examples.
Test shots and tie breaks stay fixed across sizes. The 30 compressed files
store registers by seed, input, then shot (training first), with qubit 0
as the highest bit. The ties array stores one coin per test shot.

runs.csv stores errors per seed. summary.csv uses fractions; multiply by
100 for percent or percentage points. Positive vote_minus_full and
partial_minus_full favor the full table. small_minus_full compares full
lookup at 512 with full lookup at the indicated training size. Each
paired difference is computed within seed before averaging. Both inputs
and the five fixed angles get equal weight in pooled estimates. Intervals
are pointwise 95% Student t intervals across seeds (19 degrees of freedom),
not simultaneous guarantees or estimates of real-device uncertainty.

At distance 8 with 8,192 training shots per input, mean errors were
1.913% for voting, 1.486% for data lookup and 1.508% for full lookup.
The full table improved on voting by 0.405 percentage points (95% interval
0.390–0.420), but trailed data lookup by 0.023 points (0.007–0.039).
About 9.94% of full patterns were unseen. This does not establish why
the difference occurred. The direction varies with ancilla rotation.

## Direct-shot pilot

Run from the project root using the environment in requirements.txt.
The original simulate.py experiment is separate. To reproduce pilot_42
in a fresh directory:

    ./.venv/bin/python -m pytest -q
    ./.venv/bin/python compare.py --out repeat_42 --shots 512 --distances 3 4 5 6
    ./.venv/bin/python plot_compare.py repeat_42

Seed 42, 512 training and 512 test measurements per input per setting.
Each shot has three Ry layers surrounding two CNOT layers. Data and
reference rotations are 0.116π regardless of input. Ancilla rotations
range from 0 to 0.232π in steps of 0.058π. These are coherent rotations,
not independent random bit flips or measured IBM noise.

shots.csv stores alternating data and ancilla bits followed by a reference.
Read register as text to keep leading zeros. Only training rows teach
the tables which input is more common for each pattern. Both use the
same majority vote for unseen or tied patterns, including its random tie
break. The full table sees all but the reference; data lookup sees only
the data. rates.csv reports error fractions by input, unseen fraction
and counts of disagreements won by each side. The plot averages both inputs.

For a matched training-size comparison, specify --train in BOTH runs:

    ./.venv/bin/python compare.py --out small --shots 1024 --train 512 --distances 3 4 5 6
    ./.venv/bin/python compare.py --out large --shots 1024 --train 2048 --distances 3 4 5 6

This mode uses separate training and test seeds per setting, unlike the
single-stream pilot. Keep --seed, --shots and angles identical within a
pair. Repeat pairs with new seeds and new output folders. Check uncertainty
across repeats before drawing conclusions. Benchmark distances 7 and 8
with small runs first; smoke_78 used --shots 16 --distances 7 8 --ancilla 0.116.

Background: https://arxiv.org/abs/1709.00990
