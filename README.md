# When do extra qubit measurements help?

A Q# and Python study of a 15-qubit repetition code. This project asks whether
reading the extra qubits that flag disagreements between neighbors helps recover
a stored bit more reliably than reading the data qubits alone.

**Main finding:** At distance 8, the full decoder beat majority voting, but
the data-only lookup table had slightly lower average error than the full table.
The benefit of the extra measurements depended on the noise setting.

## Project background and credit

This is Khushi Khurana’s independent extension of the MIT Beaver Works Summer
Institute 2026 Quantum Software [team project](https://github.com/BWSI-Quantum-Software-2026/repetition)
(private, based on commit `fb93769`). The original contributors are
danialdol, porth-bot, Likhith Reddy Nimmanapalli and thekhushikhurana-sudo.
The team built the circuit, simulator, majority-vote experiment and initial tests.
The [original project notes](TEAM_NOTES.md) are preserved for context.

This separate repository adds controlled ancilla rotations, two trained decoders,
matched training-size experiments, uncertainty estimates and raw-data replay.
It has independent Git history. The source team's work is not being relicensed.

The starting point was James R. Wootton and Daniel Loss,
[*A repetition code of 15 qubits*](https://arxiv.org/abs/1709.00990).
Their experiment used IBM hardware. These results come from simulation.

## How it works

At distance d, the circuit stores a logical 0 or 1 in d data qubits.
Between each neighboring pair, an ancilla records whether the pair disagrees.
At distance 8 that means eight data qubits and seven ancillas, plus a separate
reference qubit that never enters the decoders. The circuit performs one round
of parity checks. This protects classical bit values, not arbitrary quantum states.

Each decoder sees the same held-out shots:

| Method | Prediction |
| --- | --- |
| Bare reference | Read the unprotected qubit. |
| Majority vote | Choose the more common data bit, breaking ties with a seeded coin flip. |
| Data-only lookup | Choose the input most often associated with the observed data pattern in training. |
| Full lookup | Use the same rule with the data and ancilla measurements together. |

Both lookup tables fall back to the same majority vote for unseen or tied
patterns. Comparing the two tables separates the effect of adding ancillas
from the effect of learning a decision rule.

## Results

Mean logical error, averaged equally across both inputs and all five ancilla
angles, with 8,192 training shots per input. Lower is better.

| Distance | Bare | Vote | Data-only | Full |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 27.023% | 8.761% | 8.761% | 5.060% |
| 4 | 27.009% | 7.888% | 6.643% | 2.654% |
| 5 | 27.007% | 4.034% | 4.033% | 1.725% |
| 6 | 27.028% | 3.766% | 2.946% | 1.508% |
| 7 | 26.986% | 2.022% | 2.041% | 1.418% |
| 8 | 26.990% | 1.913% | 1.486% | 1.508% |

![Error by distance, logical input, ancilla angle and training size](study_results/study.png)

At distance 8, full lookup reduced error relative to voting by 0.405 percentage
points (95% interval: 0.390–0.420). Compared with data-only lookup, it increased
error by 0.023 points (0.007–0.039). About 9.94% of full patterns were unseen.
That may help explain the result, but this experiment does not establish the cause.

## Experimental design

- Data and reference rotations: 0.116π per layer for both logical inputs.
- Ancilla rotations: 0, 0.058π, 0.116π, 0.174π and 0.232π per layer.
- Training shots per input: 512, 1,024, 2,048, 4,096 and 8,192, using nested subsets.
- Test shots: 8,192 per input per setting per seed, held fixed across training sizes.
- Seeds: 100–119. Paired differences use pointwise 95% Student t intervals across seeds.

The rotations are coherent Y-axis rotations, not independent flip probabilities.
All gates before measurement are deterministic, so the full study samples the
Q# state probabilities with NumPy. Tests compare this shortcut with direct Q#
measurements. The intervals measure simulation variability, not uncertainty
about real hardware. See [methods and limitations](EXPERIMENT.md).

## Run locally

Use Python 3.13 (tested on 3.13.11). In a macOS or Linux terminal:

```bash
git clone https://github.com/thekhushikhurana-sudo/repetition-code-study.git
cd repetition-code-study
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python verify_results.py study_results
```

The last command replays the archived measurements and checks 9,000 result
rows without rerunning the quantum simulation. The pinned Q# package may
show a deprecation warning. To generate a fresh study, use an unused folder:

```bash
python study.py new_run
python verify_results.py new_run
python analyze.py new_run
```

## Where to look

| Files | Purpose |
| --- | --- |
| [Circuit](src/RepetitionCode.qs), [manifest](qsharp.json) | Q# preparation, noise, parity gates and readout |
| [Team demo](simulate.py), [legacy decoder](decoder.qs) | Original work; the root-level decoder is outside the active Q# source folder |
| [Direct shots](compare.py), [pilot plots](plot_compare.py) | Smaller checks in [pilot_42](pilot_42/) and [smoke_78](smoke_78/) |
| [Study](study.py), [analysis](analyze.py), [replay](verify_results.py) | Full experiment, plots and consistency checks |
| [Configuration](study_results/config.json), [archives](study_results/) | Seeds, settings and 30 compressed measurement files |
| [Runs](study_results/runs.csv), [summary](study_results/summary.csv) | Per-seed results and intervals, stored as fractions |
| [Circuit tests](test_repetition.py), [decoder tests](test_compare.py), [study tests](test_study.py) | Encoding, errors, tie handling, sampling and statistical checks |
