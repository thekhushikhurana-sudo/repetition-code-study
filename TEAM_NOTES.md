# Repetition code in Q# and Python

The current study compares a bare reference, majority voting, data-only
lookup and lookup with parity measurements. The circuit uses one round
of parity checks. Distance 8 uses eight data qubits, seven ancillas and
one separate reference. This simulation is not an IBM hardware run.

## Reproduce the study

From the project root with Python 3.13 (tested on 3.13.11), use the existing
virtual environment or create one with `python3.13 -m venv .venv`.

    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m pytest -q
    python study.py new_run
    python verify_results.py new_run
    python analyze.py new_run

Use a fresh directory for each simulation. To check the saved run directly,
use `python verify_results.py study_results`. See [methods](EXPERIMENT.md),
[plots](study_results/study.png) and [summary](study_results/summary.csv).
The direct-shot pilot uses compare.py; simulate.py is the original team demo.

## Historical BWSI planning notes (not current instructions)

# paper name - A repetition code of 15 qubits
# paper link - https://arxiv.org/abs/1709.00990

#jul 24 (done): repo set up, README has the paper details, requirements pinned
#(qsharp, pytest, numpy, matplotlib). project structure pushed — src/, decoder.py,
#simulate.py, tests/. parth pushed the shot runner and logical error rate estimate.
#interface locked so nobody's blocked: RunShot(logicalOne, p) returns
#(syndrome, readout), decode(readout) returns 0 or 1.

#jul 27: likhith + parth: the core Q# in src/RepetitionCode.qs — Encode (CNOT the
#logical bit across the 8 data qubits), ApplyNoise (random X flips at rate p),
#MeasureData, and RunShot tying it together. this is the blocker, everything else
#waits on it so it goes first. danialdo: majority-vote decoder in decoder.py —
#take the 8 measured bits, return whichever value wins. khushi: real tests to
#replace the setup stub — encode |0> at p=0 should decode back to 0, same for |1>.
#parth: hook simulate.py up now that RunShot and decode exist, first end-to-end run.
#=
#* film clips from the TAs for the video

#jul 28: likhith: MeasureSyndrome — the 7 ancilla qubits doing ZZ parity checks on
#neighboring data pairs. this is the part that makes it real error correction
#instead of just voting. danialdo: upgrade the decoder to use the syndrome to
#locate flips instead of majority vote. parth: finish main() — the np.linspace
#sweep and the matplotlib figure with the 0.5 random-guessing baseline. khushi:
#tests for the syndrome (no noise = all-zero syndrome, one flip = two ones).

#* film our talking portions for the final video

#jul 29: full team production runs — sweep the error rates at high shot counts for
#smooth curves, save the raw numbers so we can re-plot without re-running.
#stretch goal if we're ahead: multiple rounds of syndrome measurement over time,
#which would extend the paper's single round.

#* start the video editing file and share what it looks like so far

#jul 30: code and simulation done (cleanup, push everything, pytest green, save
#high-res figures for the presentation)

#* finish up the animations

#jul 31: video editing done.

#* any final changes? all 4 of us review


# paper summary

#Wootton and Loss ran a repetition code on one of IBM's publicly accessible
#superconducting chips, using 15 qubits: 8 "code" qubits that hold the logical
#bit, and 7 "link" qubits sitting between neighboring pairs to measure parity.

#The repetition code is the simplest error-correcting code there is. Logical 0
#is all data qubits in 0, logical 1 is all of them in 1. It only protects against
#bit-flip (X) errors  a phase flip passes straight through undetected so it
#isn't a full quantum error-correcting code. That's the point though: it's a
#testbed. The goal isn't to properly protect a qubit, it's to check whether the
#machinery of QEC (encoding, repeated syndrome measurement, decoding) actually
#works on real noisy hardware.

#Each link qubit measures the ZZ parity of its two neighbors  basically "do
#these two disagree?"  which locates errors without measuring the data qubits
#directly. The experiment uses one round per shot. A classical decoder uses
#the measured pattern to estimate which logical bit was encoded.

#A useful side effect: the syndrome data doubles as a noise characterization of
#the device. You learn the hardware's error rates from the code itself. It was
#one of the larger QEC demonstrations on real hardware at the time, and it sets
#up the same workflow bigger codes like the surface code use.

# how ours differs

#We're recreating this in Q# on a simulator rather than IBM hardware. That means
#we set the noise rate ourselves instead of being stuck with whatever the device
#gives us, so we can sweep it and plot logical error rate against physical error
#rate  a curve the original paper couldn't produce.

