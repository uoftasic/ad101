#!/usr/bin/env python3
"""Check your Lab 02 notebook.

    python3 src/check.py                  # checks lab-02.ipynb
    python3 src/check.py my-copy.ipynb    # checks another notebook

The checker runs a copy of the saved notebook from the top in a fresh kernel,
as Restart and then Run All in the notebook's toolbar do, except that it
doesn't stop at a cell with an error. It checks the code you filled in by
what that code produces, and each measurement by comparing it with the value
the lab's own code computes. The prediction in Part 1, step 1 only has to be
filled in. The amplitudes you work out from 4/(nπ) in Part 2, step 5 and the
frequencies you predict in Part 3, step 3 are checked. Your notebook
file isn't changed.

How many times each check has failed since it last passed is kept in
results/check-attempts.json. From the second such failure on, the message
for a wrong answer or wrong code adds a hint.

The checks themselves are listed at the end of this file. The code that runs
them is in labs/common/checker.py and labs/common/notebook.py.
"""

from __future__ import annotations

import math
from pathlib import Path

import _path  # noqa: F401  (adds labs/ to sys.path)

import numpy as np

from common.checker import (
    Code,
    Custom,
    Measure,
    Predict,
    Row,
    array,
    fmt,
    is_number,
    main,
    number,
    plot_time,
    plot_volts,
)
from nb_explorers import f4_values, f6_values

LAB = Path(__file__).resolve().parents[1]

TRIAD_HZ = [261.6, 329.6, 392.0]   # C4, E4 and G4, as the Part 1 cell starts


def _chord_repeat_ms():
    """The time between the two tallest crests of the Part 1 chord, from its samples."""
    t = np.arange(0, 0.02, 1 / 10_000)
    chord = sum(np.sin(2 * np.pi * f * t) for f in TRIAD_HZ)
    crests = [k for k in range(1, len(chord) - 1) if chord[k - 1] < chord[k] >= chord[k + 1]]
    first, second = sorted(sorted(crests, key=lambda k: chord[k])[-2:])
    return 1000.0 * (t[second] - t[first])


def _duty_sweep(t, f0, duty):
    """The Part 3, step 3 cell's pulse and spectrum for one duty cycle."""
    pulse = np.where((f0 * t) % 1.0 < duty, 1.0, 0.0)
    return pulse, np.abs(np.fft.rfft(pulse - pulse.mean())) * 2 / len(t)


def _stems_50_hz():
    """The frequencies from 0 to 2000 Hz with a stem in the step 3 cell's 0.50 panel."""
    t = np.arange(0, 0.05, 1 / 20_000)
    spectrum = _duty_sweep(t, 200.0, 0.5)[1]
    freqs = np.fft.rfftfreq(len(t), d=1 / 20_000)
    return [float(f) for f, a in zip(freqs[:101], spectrum[:101]) if a > 0.01]


AMPS_4_OVER_N_PI = [4.0 / (n * math.pi) for n in (1, 3, 5, 7, 9)]
OVERSHOOT_N3 = float(f4_values([1, 3])["y"].max())
OVERSHOOT_ALL = float(f4_values()["y"].max())
MISSING_25 = [int(n) for n, a in zip(f6_values(0.25)["n"], f6_values(0.25)["amps"]) if n >= 1 and a < 1e-6]
STEMS_50 = _stems_50_hz()


# ---------------------------------------------------------------------------
# Checks on the code cells, by what they produce
# ---------------------------------------------------------------------------
# Each gets the names recorded just after its cell ran, and returns None if
# they're right, or else what's wrong.


def _sines(t, freqs, amps=None):
    amps = [1.0] * len(freqs) if amps is None else amps
    return sum((a * np.sin(2 * np.pi * f * t) for f, a in zip(freqs, amps)), np.zeros_like(t))


def check_chord(p):
    t, notes, chord = array(p, "t"), array(p, "notes_Hz"), array(p, "chord")
    if t is None or notes is None or notes.ndim != 1 or len(notes) == 0:
        return "the cell should still set t and notes_Hz, a list of frequencies, as it did at the start."
    if chord is None or chord.shape != t.shape:
        return "chord should be an array with one value for each time in t, as np.zeros_like(t) makes it."
    if np.allclose(chord, _sines(t, notes)):
        return None
    if np.allclose(chord, _sines(t, notes[-1:])):
        return (f"chord holds only the last note, {notes[-1]:g} Hz. Each time round the loop, add note to what chord "
                "already holds.")
    if np.allclose(chord, 0.0):
        return "chord is still all zeros. Each time round the loop, add note to it."
    return (f"chord isn't the sum of 1 V sines at the frequencies in notes_Hz ({', '.join(f'{f:g}' for f in notes)} Hz). "
            "Check the note line: it should be a sine of t at the frequency freq.")


def check_square(p):
    t, f0, harmonics, built = array(p, "t"), number(p, "f0"), array(p, "harmonics"), array(p, "built")
    n_last, amp = number(p, "n"), number(p, "amplitude")
    if t is None or f0 is None or harmonics is None or harmonics.ndim != 1 or len(harmonics) == 0:
        return "the cell should still set t, f0 and the list harmonics, as it did at the start."
    if amp is None or n_last is None or not math.isclose(amp, 4 / (n_last * math.pi), rel_tol=1e-4):
        return (f"amplitude is {p.get('amplitude')} for n = {fmt(n_last)}. It should be the square-wave recipe, "
                "4/(nπ), for that n, with np.pi for π.")
    if built is None or built.shape != t.shape:
        return "built should be an array with one value for each time in t."
    recipe = [4 / (n * math.pi) for n in harmonics]
    if np.allclose(built, _sines(t, harmonics * f0, recipe), rtol=1e-4, atol=1e-6):
        return None
    if np.allclose(built, _sines(t, harmonics * f0)):
        return "built adds every harmonic at 1 V. Multiply each one by its amplitude."
    if np.allclose(built, _sines(t, [f0] * len(harmonics), recipe)):
        return "built adds every harmonic at f0. Harmonic n is a sine at n times f0."
    return ("built isn't the sum of the harmonics in the list, each a sine at n times f0 with amplitude 4/(nπ). "
            "Check the line inside the loop.")


def check_duty_sweep(p):
    t, f0, duties = array(p, "t"), number(p, "f0"), array(p, "duties")
    pulse, spectra = array(p, "pulse"), array(p, "spectra")
    if t is None or f0 is None or duties is None or duties.ndim != 1 or len(duties) == 0:
        return "the cell should still set t, f0 and duties, as it did at the start."
    want_pulse, _ = _duty_sweep(t, f0, duties[-1])
    if pulse is None or pulse.shape != t.shape:
        return "pulse should be an array with one value for every sample in t, like phase."
    if np.array_equal(pulse, np.where((f0 * t) % 1.0 <= duties[-1], 1.0, 0.0)):
        return ("pulse stays on at the samples where phase equals duty, one sample too long in each cycle. "
                "It should be off from the moment phase reaches duty.")
    if not np.array_equal(pulse, want_pulse):
        return (f"pulse is high for {np.mean(pulse > 0.5):.0%} of the samples, but the last duty is {duties[-1]:g}. "
                "It should be 1 while phase is below duty, and 0 for the rest of each cycle.")
    want = np.array([_duty_sweep(t, f0, d)[1] for d in duties])
    if spectra is None or spectra.shape != want.shape or not np.allclose(spectra, want, atol=1e-9):
        return "spectra should hold one spectrum for each duty in duties. Put the lines after the pulse line back."
    return None


# ---------------------------------------------------------------------------
# Answers that hold a list
# ---------------------------------------------------------------------------


def _numbers(answers, name, where, what):
    """The list in answer `name`, or a Row saying why it can't be checked yet."""
    got = answers.get(name, "missing")
    if got == "missing":
        return None, Row("FAIL", name, "isn't defined. Its answer cell may be deleted, or not run.")
    values = got if isinstance(got, list) else [got]
    # The checker records None inside a list as nan.
    if got is None or any(x is None or (isinstance(x, float) and math.isnan(x)) for x in values):
        state = "is still None" if got is None else "still has None in it"
        return None, Row("EMPTY", name, f"{state}. Put {what} in the {where} answer cell.")
    if not values or not all(is_number(x) for x in values):
        return None, Row("FAIL", name, f"is {got}. It should be {what}, in square brackets.")
    return [float(x) for x in values], None


def _shown(values):
    return "[" + ", ".join(fmt(x) for x in values) + "]"


def check_amps(run):
    """Part 2, step 5: 4/(nπ) for n = 1, 3, 5, 7 and 9, worked out by hand."""
    name = "amps_by_hand_V"
    got, row = _numbers(run.answers, name, "Part 2, step 5", "five numbers")
    if row:
        yield row
        return
    if len(got) != 5:
        yield Row("FAIL", name, f"has {len(got)} numbers. It needs five, for n = 1, 3, 5, 7 and 9, in that order.")
        return
    off = [n for n, g, want in zip((1, 3, 5, 7, 9), got, AMPS_4_OVER_N_PI) if abs(g - want) > max(0.01 * want, 0.001)]
    if not off:
        yield Row("PASS", name, _shown(got))
    else:
        n = off[0]
        yield Row("FAIL", name, f"is {_shown(got)}. Work out 4/(nπ) again for n = {n}, to three decimal places.",
                  "Multiply n by π (3.1416), then divide 4 by the result.")


def check_missing(run):
    """Part 3, step 2: the harmonics with no stem at 25% duty."""
    name = "missing_at_25"
    got, row = _numbers(run.answers, name, "Part 3, step 2", "a list of harmonic numbers")
    if row:
        yield row
        return
    if sorted(got) == MISSING_25:
        yield Row("PASS", name, _shown(got))
    else:
        yield Row("FAIL", name, f"is {_shown(got)}. Set Duty to 0.25 in F6 and look again at harmonics 1 to 10: a "
                                "harmonic with no stem has only a dot on the axis.",
                  "Zoom in on the bottom of the spectrum, so that a short stem shows as a line and not a dot.")


def check_stems(run):
    """Part 3, step 3: the frequencies of the stems in the 0.50 panel, predicted."""
    name = "stems_50_Hz"
    got, row = _numbers(run.answers, name, "Part 3, step 3", "a list of frequencies in Hz")
    if row:
        yield row
        return
    if len(got) == len(STEMS_50) and all(abs(g - w) <= 1.0 for g, w in zip(sorted(got), STEMS_50)):
        yield Row("PASS", name, _shown(got))
    else:
        yield Row("FAIL", name, f"is {_shown(got)}. Compare it with the stems in the 0.50 panel of the step 3 plot, "
                                "from 0 to 2000 Hz.",
                  "At 0.50, F6 had stems only at odd harmonics. These pulse trains are at 200 Hz, so harmonic n is at "
                  "n × 200 Hz.")


# ---------------------------------------------------------------------------
# What gets checked, in the notebook's order
# ---------------------------------------------------------------------------

CHECKS = [
    Predict("pred_chord_peak_V", "Part 1, step 1"),
    Code("chord", "Part 1, step 2", ["t", "notes_Hz", "chord"], check_chord,
         hint="Write the note line like v = np.sin(2 * np.pi * 440 * t) in Lab 01, Part 2, with freq in place of 440. "
              "The chord line is chord + note."),
    Measure("chord_repeat_ms", "Part 1, step 3", _chord_repeat_ms(), plot_time(_chord_repeat_ms()),
            look_again="Find the two tallest crests of the black chord, one near the start of the plot and one near "
                       "the end. Zoom in on each, read its time, and subtract.",
            hint="Run the step 2 cell with only the three notes C4, E4 and G4 in notes_Hz, and measure on that plot."),
    Measure("overshoot_n3_V", "Part 2, step 3", OVERSHOOT_N3, plot_volts(OVERSHOOT_N3),
            look_again="In F4, tick only n=1 and n=3, with A1 and A3 at their starting values, and read the top of the "
                       "blue sum.",
            hint="Zoom in on one crest of the blue trace and read y under the plot. The gray square stays at 1.0."),
    Measure("overshoot_all_V", "Part 2, step 3", OVERSHOOT_ALL, plot_volts(OVERSHOOT_ALL),
            look_again="In F4, tick all five harmonics, with every A slider at its starting value, and read the top of "
                       "the blue sum, at the overshoot next to an edge.",
            hint="If you moved an A slider, set it back: 1.28, 0.42, 0.26, 0.18 and 0.14, or run the Part 2 cell again."),
    Custom("Part 2, step 5", check_amps, answers=["amps_by_hand_V"]),
    Code("square", "Part 2, step 5", ["t", "f0", "harmonics", "n", "amplitude", "built"], check_square,
         hint="np.pi is π, so the recipe is 4 / (n * np.pi), with the brackets. Harmonic n is a sine like v in Lab 01, "
              "Part 2, at the frequency n * f0, multiplied by amplitude."),
    Custom("Part 3, step 2", check_missing, answers=["missing_at_25"]),
    Custom("Part 3, step 3", check_stems, answers=["stems_50_Hz"]),
    Code("duty-sweep", "Part 3, step 3", ["t", "f0", "duties", "pulse", "spectra"], check_duty_sweep,
         hint="phase runs from 0 to 1 in each cycle, and the pulse is on while phase is still below duty. Lab 01's "
              "Part 4, step 3 cell built its pulse the same way."),
]


if __name__ == "__main__":
    raise SystemExit(main(CHECKS, LAB, "lab-02.ipynb", title="Lab 02", seconds=10))
