#!/usr/bin/env python3
"""Check your Lab 03 notebook.

    python3 src/check.py                  # checks lab-03.ipynb
    python3 src/check.py my-copy.ipynb    # checks another notebook

The checker runs a copy of the saved notebook from the top in a fresh kernel,
as Restart and then Run All in the notebook's toolbar do, except that it
doesn't stop at a cell with an error. It checks the code you filled in by
what that code produces, and each measurement by comparing it with the value
the lab's own code computes. Every prediction in this lab only has to be
filled in. Part 5 is optional, and nothing in it is checked. Your notebook
file isn't changed.

How many times each check has failed since it last passed is kept in
results/check-attempts.json. From the second such failure on, the message
for a wrong measurement or wrong code adds a hint.

The checks themselves are listed at the end of this file. The code that runs
them is in labs/common/checker.py and labs/common/notebook.py.
"""

from __future__ import annotations

import math
from pathlib import Path

import _path  # noqa: F401  (adds labs/ to sys.path)

import numpy as np

from common.checker import Code, Custom, Measure, Predict, Row, array, fmt, is_number, main, number, plot_reading, plot_time
from nb_explorers import HIDDEN_TONE_HZ, f7_values, f9_values, f11_values

LAB = Path(__file__).resolve().parents[1]


def _chord_peaks_db():
    """The tips of the A4 and E5 peaks that the Part 1, step 2 cell plots (dB)."""
    fs = 10_000
    t = np.arange(0, 0.2, 1 / fs)
    v = np.sin(2 * np.pi * 440 * t) + 0.5 * np.sin(2 * np.pi * 659 * t)
    db = 20 * np.log10(np.maximum(np.abs(np.fft.rfft(v - v.mean())), 1e-12))
    freqs = np.fft.rfftfreq(len(v), d=1 / fs)
    e5 = (freqs > 600) & (freqs < 700)
    return float(db[np.argmin(np.abs(freqs - 440))]), float(db[e5].max())


def _am_sidebands():
    """The frequencies of the two peaks either side of F7's AM carrier."""
    v = f7_values("AM", db=False)
    top3 = np.sort(v["freqs"][np.argsort(v["mag"])[-3:]])
    return float(top3[0]), float(top3[2])


def _thd_pct(y, fs, f0):
    """THD in %, from harmonics 2 to 5, as the Part 3, step 3 cell computes it."""
    spec = np.abs(np.fft.rfft(y - y.mean()))
    freqs = np.fft.rfftfreq(len(y), d=1 / fs)

    def amp_at(f_hz):
        return spec[np.argmin(np.abs(freqs - f_hz))]

    return 100.0 * math.sqrt(sum(amp_at(f0 * n) ** 2 for n in (2, 3, 4, 5))) / amp_at(f0)


def _seems_hz(f, fs):
    """The frequency a tone at f seems to have when sampled at fs, folded into 0 to fs/2."""
    return abs(((f + fs / 2.0) % fs) - fs / 2.0)


A4_DB, E5_DB = _chord_peaks_db()
AM_LOW, AM_HIGH = _am_sidebands()
ALIAS_PERIOD_MS = 1000.0 / _seems_hz(900.0, 1000.0)


# ---------------------------------------------------------------------------
# Checks on the code cells, by what they produce
# ---------------------------------------------------------------------------
# Each gets the names recorded just after its cell ran, and returns None if
# they're right, or else what's wrong.


def check_first_fft(p):
    fs, v = number(p, "fs"), array(p, "v")
    spec, freqs, db = array(p, "spectrum"), array(p, "freqs"), array(p, "spectrum_db")
    if fs is None or fs <= 0 or v is None or v.ndim != 1 or len(v) < 2:
        return "the cell should still set fs and build v, as it did at the start."
    want = np.abs(np.fft.rfft(v - v.mean()))
    if spec is None or spec.shape != want.shape:
        return ("spectrum should hold one value for each frequency in freqs: np.abs() of the FFT of v - v.mean(), "
                "which np.fft.rfft() computes.")
    if not np.allclose(spec, want, rtol=1e-6, atol=1e-9):
        if np.allclose(spec[1:], want[1:], rtol=1e-6, atol=1e-9):
            return ("spectrum's first value, at 0 Hz, is the average of v. Take the FFT of v - v.mean(), which "
                    "removes the average first.")
        return "spectrum isn't np.abs() of the FFT of v - v.mean()."
    if freqs is None or freqs.shape != spec.shape or not np.allclose(freqs, np.fft.rfftfreq(len(v), d=1 / fs)):
        return "freqs isn't what np.fft.rfftfreq() gives any more. Put the freqs line back as it was."
    if db is None or db.shape != spec.shape:
        return "spectrum_db should hold one value in dB for each value in spectrum."
    big = spec > 1e-6  # leave out the 0 Hz value, which v - v.mean() makes almost 0
    if not np.allclose(db[big], 20 * np.log10(spec[big]), rtol=1e-6, atol=1e-6):
        if np.allclose(db[big], 10 * np.log10(spec[big]), rtol=1e-6, atol=1e-6):
            return ("spectrum_db is 10 times the log10 of spectrum. For an amplitude, such as a voltage or this "
                    "spectrum, dB is 20 times the log10.")
        if np.allclose(db[big], 20 * np.log(spec[big]), rtol=1e-6, atol=1e-6):
            return "spectrum_db uses np.log, which is the natural log. dB uses the log to base 10, np.log10."
        return "spectrum_db isn't 20 times the log10 of spectrum."
    return None


def check_find_peak(p):
    v, spec, freqs, peak = array(p, "v"), array(p, "spectrum"), array(p, "freqs"), number(p, "peak_Hz")
    if v is None or spec is None or freqs is None or spec.shape != freqs.shape or len(spec) < 2:
        return "the cell should still build v, spectrum and freqs, as it did at the start."
    if not np.allclose(spec, np.abs(np.fft.rfft(v - v.mean())), rtol=1e-6, atol=1e-9):
        return "spectrum isn't np.abs(np.fft.rfft(v - v.mean())) any more. Put that line back as it was."
    k = int(np.argmax(spec))
    if peak is None:
        return f"peak_Hz is {p.get('peak_Hz')}, not a number."
    if math.isclose(peak, freqs[k], abs_tol=1e-9):
        return None
    if math.isclose(peak, k, abs_tol=1e-9):
        return ("peak_Hz is the index of the biggest value in spectrum, not its frequency. freqs holds the "
                "frequency that goes with each index.")
    return "peak_Hz isn't the frequency where spectrum is biggest."


def check_clip_thd(p):
    fs, f0, clean, got = number(p, "fs"), number(p, "f0"), array(p, "clean"), p.get("thd_pct")
    if fs is None or f0 is None or f0 <= 0 or clean is None or len(clean) < 2:
        return "the cell should still set fs and f0 and build clean, as it did at the start."
    want = np.array([_thd_pct(np.tanh(g * clean), fs, f0) for g in (1.0, 3.0, 8.0)])
    if not isinstance(got, list) or len(got) != 3 or not all(isinstance(x, (int, float)) for x in got):
        return f"thd_pct is {got}. It should hold three THDs in %, one for each gain in the loop."
    got = np.asarray(got, dtype=float)
    if np.allclose(got, want, rtol=1e-6):
        return None
    if np.allclose(got, 100 * want, rtol=1e-6):
        return "the THDs are 100 times too big. thd should be a fraction, and the loop turns it into %."
    shown = ", ".join(f"{x:.1f}" for x in got)
    return (f"the cell prints THDs of {shown} %. THD is the square root of the power in harmonics 2 to 5, "
            "divided by the amplitude of the fundamental.")


def check_aliasing(p):
    f, fs, seems = number(p, "true_freq"), number(p, "fs"), p.get("seems_Hz", "missing")
    if f is None or fs is None or fs <= 0:
        return "the cell should still set true_freq and loop over the two sample rates, as it did at the start."
    if seems == "missing":
        return "seems_Hz isn't set. The loop should still sample at 5000 Hz and then at 1000 Hz."
    s = number(p, "seems_Hz")
    if s is None or not math.isclose(s, _seems_hz(f, fs), rel_tol=1e-9, abs_tol=1e-9):
        return (f"seems_Hz is {fmt(seems)} for a {fmt(f)} Hz tone sampled at {fmt(fs)} Hz. Use the rule from "
                "step 4, and check which of the two numbers comes first.")
    return None


# ---------------------------------------------------------------------------
# Part 2, step 2: the hidden tone
# ---------------------------------------------------------------------------

HIDDEN_LOOK_AGAIN = ("Set Noise amp in F8 to 0.1, where the tone's peak stands well clear of the noise. Zoom in on its "
                     "tip and read x.")
HIDDEN_HINT = ("The answer is a frequency in Hz, the x of the peak's tip, not its height in dB. At high Noise amp, peaks "
               "of noise can be as tall as the tone, so read it with the noise low.")


def check_hidden_tone(run):
    """The F8 reading, within 5 Hz, as a Measure would check it.

    A Measure's PASS line repeats the number, and the lab page shows a
    screenshot of a PASS report, so this one says only that it's close.
    """
    name, got = "hidden_tone_Hz", run.answers.get("hidden_tone_Hz", "missing")
    if got == "missing":
        yield Row("FAIL", name, "isn't defined. Its answer cell may be deleted, or not run.")
    elif got is None:
        yield Row("EMPTY", name, "is still None. Measure it and put the number in the Part 2, step 2 answer cell.")
    elif not is_number(got):
        yield Row("FAIL", name, f"is {got}, not a number. Write just the number, without the unit.")
    elif abs(got - HIDDEN_TONE_HZ) <= 5.0 + 1e-9:
        yield Row("PASS", name, "within 5 Hz of the tone")
    else:
        yield Row("FAIL", name, f"is {fmt(got)}. {HIDDEN_LOOK_AGAIN}", HIDDEN_HINT)


# ---------------------------------------------------------------------------
# What gets checked, in the notebook's order
# ---------------------------------------------------------------------------

# A peak's height in dB, zoomed in on its tip. dB is already a ratio, so a
# percentage of it means nothing; 0.3 dB is about what a zoomed reading gets,
# and it's tight enough to tell the measured gap from the table's 6 dB.
DB_TOL = 0.3

CHECKS = [
    Predict("pred_gap_dB", "Part 1, step 1"),
    Code("first-fft", "Part 1, step 2", ["fs", "t", "v", "spectrum", "freqs", "spectrum_db"], check_first_fft,
         hint="The FFT is np.fft.rfft(v - v.mean()), inside the np.abs() that's already there. For dB, use "
              "20 * np.log10(spectrum)."),
    Measure("a4_peak_dB", "Part 1, step 3", A4_DB, DB_TOL,
            look_again="Zoom in on the tip of the 440 Hz peak in the frequency plot, put the pointer on the tip, and "
                       "read y from the (x, y) = readout under the plot.",
            hint="Zoom in more than once, until the tip fills the plot. y is in dB."),
    Measure("e5_peak_dB", "Part 1, step 3", E5_DB, DB_TOL,
            look_again="Zoom in on the tip of the E5 peak, the smaller one near 659 Hz, and read its y.",
            hint="Read the plot rather than the table: the gap between the peaks isn't exactly 6 dB. Zoom in until "
                 "the tip fills the plot."),
    Measure("am_low_Hz", "Part 1, step 5", AM_LOW, plot_reading(AM_LOW, 5.0),
            look_again="In F7, pick AM, with dB scale on and log freq off. Zoom in around 500 Hz and read the x of the "
                       "smaller peak just below the carrier.",
            hint="The tallest peak is the carrier, at 500 Hz. The sidebands are the two smaller peaks nearest to it, "
                 "one on each side."),
    Measure("am_high_Hz", "Part 1, step 5", AM_HIGH, plot_reading(AM_HIGH, 5.0),
            look_again="In F7, pick AM and read the x of the smaller peak just above the 500 Hz carrier.",
            hint="The two sidebands sit the same distance from the carrier, one on each side."),
    Custom("Part 2, step 2", check_hidden_tone, answers=["hidden_tone_Hz"]),
    Code("find-peak", "Part 2, step 3", ["seconds", "v", "spectrum", "freqs", "loudest", "peak_Hz"], check_find_peak,
         hint="np.argmax(spectrum) gives the index of the biggest value. freqs[...] at that index gives its "
              "frequency."),
    Measure("f9_thd_gain1_pct", "Part 3, step 2", f9_values(1.0)["thd_pct"], 0.1,
            look_again="Set Gain (into tanh) to 1.0 in F9 and read THD from the box in the top-left corner of the "
                       "plot.",
            hint="The slider starts at 1.5. Check that the number to its right reads exactly 1.0, and write THD "
                 "without the % sign."),
    Predict("pred_thd_pct", "Part 3, step 3", count=3),
    Code("clip-thd", "Part 3, step 3", ["fs", "t", "f0", "clean", "thd_pct"], check_clip_thd,
         hint="a1 is amp_at(spectrum, freqs, f0), as in the harmonics_power line. THD is np.sqrt(harmonics_power) "
              "/ a1."),
    Predict("pred_alias_fs_Hz", "Part 4, step 2"),
    Measure("f11_alias_250_Hz", "Part 4, step 3", f11_values(250.0)["aliased"], 1.0,
            look_again="Set Sample rate (Hz) in F11 to 250 and read the frequency after `appears as` in the box under "
                       "the plots.",
            hint="Check that the number to the right of the slider reads exactly 250."),
    Predict("pred_alias_900_Hz", "Part 4, step 4"),
    Code("aliasing", "Part 4, step 4", ["true_freq", "duration", "fs", "t", "v", "seems_Hz"], check_aliasing,
         hint="The rule from step 4 is the sample rate minus the tone's frequency. In the loop, those are fs and "
              "true_freq."),
    Measure("alias_period_ms", "Part 4, step 5", ALIAS_PERIOD_MS, plot_time(ALIAS_PERIOD_MS),
            look_again="On the step 4 plot, follow the fs = 1000 Hz points (the second colour in the legend). Each "
                       "crest of the slow wave they make is two points at the same height. Read x at the first point of "
                       "one crest and at the first point of the next, and take the difference.",
            hint="Ignore the fast wave that the fs = 5000 Hz points trace. Measure the slow one, crest to crest, in ms."),
]


if __name__ == "__main__":
    raise SystemExit(main(CHECKS, LAB, "lab-03.ipynb", title="Lab 03", seconds=10))
