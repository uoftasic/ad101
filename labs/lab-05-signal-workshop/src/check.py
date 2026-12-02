#!/usr/bin/env python3
"""Check your Lab 05 notebook.

    python3 src/check.py                  # checks lab-05.ipynb
    python3 src/check.py my-copy.ipynb    # checks another notebook

The checker runs a copy of the saved notebook from the top in a fresh kernel,
as Restart and then Run All in the notebook's toolbar do, except that it
doesn't stop at a cell with an error. It checks each function you wrote by
what it makes from the inputs in its cell, each measurement by comparing it
with the value the lab's own code computes, and the numbers you work out
from the formulas in Part 3, steps 1 and 2. The predictions in Part 2,
step 1 only have to be filled in. Your notebook file isn't changed, but the
run saves the two WAV files in results/ again.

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

from common.adsig import apply_rc_lowpass, harmonic_sum
from common.checker import Code, Custom, Measure, Predict, Row, array, fmt, is_number, main, number, plot_reading

LAB = Path(__file__).resolve().parents[1]

# The lab's settings, as the notebook sets them.
FS = 20_000
T = np.arange(0, 2.5, 1 / FS)
NOTES_HZ = [261.6, 329.6, 392.0]
R, C = 1_000.0, 150e-9
HARMONICS = [1, 3, 5, 7, 9]


def chord_of(t, notes_hz):
    """What synthesize_chord() should make: each note with odd harmonics 1 to 9 at 4/(nπ), averaged."""
    return sum(harmonic_sum(t, fundamental=f, harmonics=HARMONICS) for f in notes_hz) / len(notes_hz)


def spectrum_of(v, fs):
    """What compute_spectrum() should make: (freqs, 2·|rfft(v)| / len(v))."""
    return np.fft.rfftfreq(len(v), d=1 / fs), 2 * np.abs(np.fft.rfft(v)) / len(v)


def gain_db(f, fc):
    """The RC low-pass's gain at f, in dB."""
    return 20 * math.log10(1 / math.sqrt(1 + (f / fc) ** 2))


def _db_at(v, f_hz):
    """The height in dB of v's spectrum at the bin nearest f_hz, as plot_spectrum() draws it."""
    freqs, mag = spectrum_of(v, FS)
    return float(20 * np.log10(mag[int(np.argmin(np.abs(freqs - f_hz)))]))


CHORD = chord_of(T, NOTES_HZ)
FILTERED = apply_rc_lowpass(CHORD, FS, R, C)
FC = 1 / (2 * math.pi * R * C)
TOP_HZ = 9 * max(NOTES_HZ)              # G4's 9th harmonic, the peak furthest to the right


# ---------------------------------------------------------------------------
# Checks on the code cells, by what they make
# ---------------------------------------------------------------------------
# Each gets the names recorded just after its cell ran, and returns None if
# they're right, or else what's wrong.


def check_synth(p):
    t, notes, chord = array(p, "t"), array(p, "notes_hz"), array(p, "chord")
    if t is None or t.ndim != 1 or notes is None or notes.ndim != 1 or len(notes) == 0:
        return "the cell should still set t and notes_hz, as it did at the start."
    if chord is None or chord.shape != t.shape:
        return "chord should be an array with one value for each time in t. Check what synthesize_chord() returns."
    want = chord_of(t, notes)
    if np.allclose(chord, want):
        return None
    if np.allclose(chord, want, rtol=1e-2, atol=1e-2):
        return ("chord is close to the right result, but not exact. Write π as np.pi, and work everything out in "
                "the function rather than typing in rounded numbers.")
    if np.allclose(chord, want * len(notes)):
        return (f"chord is the sum of the notes, so it's {len(notes)} times too big. Divide it by the number "
                "of notes.")
    plain = sum(np.sin(2 * np.pi * n * f * t) for f in notes for n in HARMONICS)
    if np.allclose(chord, plain / len(notes)) or np.allclose(chord, plain):
        return "every harmonic in chord has an amplitude of 1. Harmonic n should have an amplitude of 4/(nπ)."
    return ("chord isn't the notes in notes_hz, each with harmonics 1, 3, 5, 7 and 9 at amplitude 4/(nπ), added "
            "together and divided by the number of notes.")


def check_plot_wave(p):
    t, chord, fs = array(p, "t"), array(p, "chord"), number(p, "fs")
    n, x, y = number(p, "n_20ms"), array(p, "x"), array(p, "y")
    if t is None or chord is None or fs is None or chord.shape != t.shape:
        return "t, fs and chord aren't set as the step 1 cell sets them. Run that cell first."
    want_n = int(round(0.02 * fs))
    if n is None or n != want_n:
        return (f"n_20ms is {fmt(p.get('n_20ms'))}. At fs = {fmt(fs)} samples per second, how many samples does 20 ms "
                "(0.02 s) hold?")
    if x is None or y is None or x.shape != (want_n,) or y.shape != (want_n,):
        return "the line your function drew should have one point for each sample in v. Plot all of v against t."
    if not np.allclose(y, chord[:want_n]):
        return "the line's y values aren't v. Plot v on the y axis."
    if np.allclose(x, t[:want_n]):
        return "the line's x values run from 0 to 0.02, so they're still in seconds. Convert t to milliseconds."
    if not np.allclose(x, t[:want_n] * 1000):
        return (f"the line's x values run from {x[0]:g} to {x[-1]:g}, but t in milliseconds runs from 0 to "
                f"{t[want_n - 1] * 1000:g}.")
    return None


def check_compute_spectrum(p):
    fs, v = number(p, "fs"), array(p, "test")
    freqs, mag = array(p, "test_freqs"), array(p, "test_mag")
    if fs is None or fs <= 0 or v is None or v.ndim != 1:
        return "the cell should still build test from t, as it did at the start."
    want_f, want_m = spectrum_of(v, fs)
    msgs = []
    if freqs is None or freqs.shape != want_f.shape:
        msgs.append("freqs should hold one frequency for each bin of np.fft.rfft(v).")
    elif not np.allclose(freqs, want_f):
        msgs.append(f"freqs runs from {freqs[0]:g} to {freqs[-1]:g}, but at fs = {fmt(fs)} samples per second the "
                    f"bins run from 0 to {fs / 2:g} Hz. np.fft.rfftfreq's d is the time between samples, in seconds.")
    # Bin 0 (DC) is left out, so that taking v's mean off first also passes.
    if mag is None or mag.shape != want_m.shape:
        msgs.append("mag should hold one value for each bin of np.fft.rfft(v).")
    elif not np.allclose(mag[1:], want_m[1:], atol=1e-9):
        raw = np.abs(np.fft.rfft(v))
        if np.allclose(mag[1:], (2 * np.fft.rfft(v) / len(v)).real[1:]):
            msgs.append("mag still holds complex numbers, so the printout has a j in it. Take np.abs of the bins of "
                        "np.fft.rfft(v) for their size.")
        elif np.allclose(mag[1:], raw[1:]):
            msgs.append("mag is the plain size of each bin, so the 0.5 V test tone doesn't peak at 0.5. Multiply by 2 "
                        "and divide by the number of samples.")
        elif np.allclose(mag[1:], want_m[1:] / 2):
            msgs.append("mag peaks at half the test tone's amplitude. Multiply by 2 as well as dividing by the "
                        "number of samples.")
        else:
            msgs.append("mag isn't 2 times the size of each bin of np.fft.rfft(v), divided by the number of samples.")
    return " ".join(msgs) or None


def check_plot_spectrum(p):
    fs, chord = number(p, "fs"), array(p, "chord")
    freqs, mag, x, y = array(p, "freqs"), array(p, "mag"), array(p, "x"), array(p, "y")
    if fs is None or fs <= 0 or chord is None:
        return "fs and chord aren't set. Run the Part 1 cells first."
    want_f, want_m = spectrum_of(chord, fs)
    if (freqs is None or mag is None or freqs.shape != want_f.shape or mag.shape != want_m.shape
            or not np.allclose(freqs, want_f) or not np.allclose(mag[1:], want_m[1:], atol=1e-9)):
        return ("freqs and mag aren't the chord's spectrum. Fix compute_spectrum() in the step 2 cell, run it, then "
                "run this cell again.")
    if x is None or y is None or x.shape != freqs.shape or y.shape != mag.shape:
        return "the line your function drew should have one point for each value in freqs and mag."
    if not np.allclose(x, freqs):
        return "the line's x values aren't freqs. Plot freqs on the x axis."
    # Only where the plot shows it: a floor under -80 dB also passes.
    shown = mag > 1e-4
    want_db = 20 * np.log10(mag[shown])
    if np.allclose(y[shown], want_db, atol=1e-6):
        return None
    if np.allclose(y[shown], mag[shown]):
        return "the plot shows mag itself rather than mag in dB. Convert it with 20·log10."
    if np.allclose(y[shown], want_db / 2):
        return "the plot shows 10·log10(mag). For an amplitude, such as a voltage, dB is 20·log10."
    if np.allclose(y[shown], 20 * np.log(mag[shown])):
        return "the plot uses the natural log, np.log. dB uses log10, np.log10."
    return "the line's y values aren't mag in dB, 20·log10(mag)."


def check_apply_lowpass(p):
    fs, chord, r, c = number(p, "fs"), array(p, "chord"), number(p, "R"), number(p, "C")
    filtered = array(p, "filtered")
    if fs is None or fs <= 0 or chord is None or r is None or c is None or r <= 0 or c <= 0:
        return "the cell should still set R and C, and chord and fs should be set by Part 1."
    if filtered is None or filtered.shape != chord.shape:
        return "filtered should be an array with one value for each sample of chord. Check what apply_lowpass() returns."
    want = apply_rc_lowpass(chord, fs, r, c)
    if np.allclose(filtered, want, atol=1e-9):
        return None
    f = np.fft.rfftfreq(len(chord), d=1 / fs)
    spec = np.fft.rfft(chord)

    def through(fc, sign=-1.0, with_phase=True):
        h = 1 / np.sqrt(1 + (f / fc) ** 2)
        if with_phase:
            h = h * np.exp(1j * sign * np.arctan(f / fc))
        return np.fft.irfft(spec * h, n=len(chord))

    fc = 1 / (2 * np.pi * r * c)
    if np.allclose(filtered, want, rtol=1e-2, atol=1e-2):
        return ("filtered is close to the right result, but not exact. Work fc out from R and C inside the "
                "function, with np.pi, rather than typing in a rounded number.")
    if np.allclose(filtered, through(1 / (r * c)), atol=1e-9):
        return "fc looks like 1/(RC), which is in radians per second. Divide by 2π for hertz."
    if np.allclose(filtered, through(fc, with_phase=False), atol=1e-9):
        return "filtered uses |H| but not its phase. The phase should be -arctan(f/fc), in radians."
    if np.allclose(filtered, through(fc, sign=1.0), atol=1e-9):
        return "the phase has the wrong sign. A low-pass makes the output lag, so its phase is -arctan(f/fc)."
    return f"filtered isn't chord through an RC low-pass with R = {fmt(r)} Ω and C = {fmt(c)} F."


def check_export_wav(p):
    fs, filtered = number(p, "fs"), array(p, "filtered")
    rate, samples = number(p, "wav_rate"), array(p, "wav_samples")
    if fs is None or filtered is None or len(filtered) == 0:
        return "fs and filtered aren't set. Run the Part 1 and Part 3 cells first."
    if rate is None or samples is None:
        return "the cell should still read the filtered file back into wav_rate and wav_samples, as it did at the start."
    if rate != fs:
        return f"the file says {fmt(rate)} samples per second, but fs is {fmt(fs)}."
    if len(samples) != len(filtered):
        return f"the file holds {len(samples)} samples, but filtered has {len(filtered)}."
    want = (filtered / np.max(np.abs(filtered)) * 32767).astype(np.int16)
    if np.max(np.abs(samples)) == 32768:
        return ("the file has a sample at -32768, the very bottom of the 16-bit range, so the number you multiply "
                "by is one too big. A sample at +1, which the unfiltered chord has, would go past the top of the "
                "range and wrap round to the bottom.")
    if np.max(np.abs(samples - want)) <= 1:
        return None
    if np.max(np.abs(samples)) < 1000:
        return (f"the samples in the file only run from {samples.min():g} to {samples.max():g}, far from full scale. "
                "Multiply the scaled signal by the largest number a 16-bit sample can hold. (In Python, a power is "
                "written **, not ^.)")
    return ("the samples in the file aren't filtered scaled to full scale. Divide v by its largest absolute value, "
            "then multiply by the largest positive number a 16-bit sample holds.")


# ---------------------------------------------------------------------------
# Part 3, steps 1 and 2: numbers worked out from the formulas
# ---------------------------------------------------------------------------


def from_formula(where, items):
    """A Custom check for answers worked out by hand: (name, value, tolerance, look_again, hint) each."""

    def check(run):
        for name, value, tol, look_again, hint in items:
            got = run.answers.get(name, "missing")
            if got == "missing":
                yield Row("FAIL", name, "isn't defined. Its answer cell may be deleted, or not run.")
            elif got is None:
                yield Row("EMPTY", name, f"is still None. Work it out from the formula and put the number in the "
                                         f"{where} answer cell.")
            elif not is_number(got):
                yield Row("FAIL", name, f"is {got}, not a number. Write just the number, without the unit.")
            elif abs(got - value) <= tol + 1e-9:
                yield Row("PASS", name, fmt(got))
            elif value < 0 and abs(got + value) <= tol + 1e-9:
                yield Row("FAIL", name, f"is {fmt(got)}, which has the wrong sign. The filter turns this frequency "
                                        "down, so |H| is below 1 and the gain in dB is negative.")
            else:
                yield Row("FAIL", name, f"is {fmt(got)}. {look_again}", hint)

    return Custom(where, check, answers=[item[0] for item in items])


def _gain_item(name, f):
    want = gain_db(f, FC)
    return (name, want, max(0.01 * abs(want), 0.05),
            f"Work out |H| = 1/√(1 + (f/fc)²) at f = {f:g} Hz again, with fc from step 1, then take 20·log10 of it.",
            "A gain below 1 is negative in dB. Square f/fc before you add 1, and use log10, not the natural log.")


# ---------------------------------------------------------------------------
# What gets checked, in the notebook's order
# ---------------------------------------------------------------------------

# Each Code check also lists the names its cell sets that later cells use,
# functions included, so that when the cell stops, the report can say which
# later cells need it.

CHECKS = [
    Code("synth", "Part 1, step 1", ["fs", "t", "notes_hz", "chord", "synthesize_chord"], check_synth,
         hint="A sine at n·f Hz is np.sin(2 * np.pi * n * f * t), and 4 / (n * np.pi) is its amplitude. "
              "len(notes_hz) is the number of notes."),
    Code("plot-wave", "Part 1, step 2", ["t", "fs", "chord", "n_20ms", "x", "y", "plot_waveform"], check_plot_wave,
         hint="There are 1000 ms in a second, so t * 1000 is t in milliseconds. 20 ms is 0.02 s, and int() turns "
              "0.02 * fs into a whole number."),
    Predict("pred_peaks", "Part 2, step 1"),
    Predict("pred_top_Hz", "Part 2, step 1"),
    Code("compute-spectrum", "Part 2, step 2", ["fs", "test", "test_freqs", "test_mag", "compute_spectrum"],
         check_compute_spectrum,
         hint="Samples come fs times a second, so the time from one to the next is 1 / fs seconds. For mag, the "
              "blank is np.abs(np.fft.rfft(v))."),
    Code("plot-spectrum", "Part 2, step 3", ["fs", "chord", "freqs", "mag", "x", "y", "plot_spectrum"],
         check_plot_spectrum,
         hint="20 * np.log10(mag) is mag in dB."),
    Measure("n_peaks", "Part 2, step 4", 3 * len(HARMONICS), 0.0,
            look_again="Count the peaks on the Part 2, step 3 plot from 0 to 4000 Hz. Zoom in on a few hundred hertz "
                       "at a time, so you don't miss one or count one twice.",
            hint="Two of the peaks stand less than 50 Hz apart, near 2300 Hz. Each note has five harmonics."),
    Measure("top_peak_Hz", "Part 2, step 4", TOP_HZ, plot_reading(TOP_HZ, 10.0),
            look_again="Zoom in on the peak furthest to the right on the Part 2, step 3 plot, put the pointer on its "
                       "tip, and read x under the plot.",
            hint="It's the highest harmonic of the highest note. Check it against that note's frequency."),
    from_formula("Part 3, step 1", [
        ("fc_Hz", FC, 0.01 * FC, "Work out fc = 1/(2πRC) again, with R = 1000 Ω and C = 150 nF.",
         "Write C in farads first: 150 nF is 150e-9 F."),
    ]),
    from_formula("Part 3, step 2", [_gain_item("gain_392_dB", 392.0), _gain_item("gain_3528_dB", 3528.0)]),
    Code("apply-lowpass", "Part 3, step 3", ["fs", "chord", "R", "C", "filtered", "apply_lowpass"], check_apply_lowpass,
         hint="fc = 1 / (2 * np.pi * R * C), mag = 1 / np.sqrt(1 + (f / fc)**2) and phase = -np.arctan(f / fc). The "
              "output's spectrum is V * H."),
    Measure("peak_before_dB", "Part 3, step 5", _db_at(CHORD, TOP_HZ), plot_reading(_db_at(CHORD, TOP_HZ), 0.5),
            look_again="On the Before the filter plot in Part 3, step 4, zoom in on a small box around the top of the "
                       "peak at 3528 Hz, put the pointer on its tip, and read y under the plot.",
            hint="The peak is a thin vertical line, and its tip is its top end. Keep the minus sign."),
    Measure("peak_after_dB", "Part 3, step 5", _db_at(FILTERED, TOP_HZ), plot_reading(_db_at(FILTERED, TOP_HZ), 0.5),
            look_again="On the After the filter plot in Part 3, step 4, zoom in on a small box around the top of the "
                       "peak at 3528 Hz, put the pointer on its tip, and read y under the plot.",
            hint="The peak is a thin vertical line, and its tip is its top end. Keep the minus sign: it should be "
                 "lower than the same peak before the filter."),
    Code("export-wav", "Part 4, step 1",
         ["fs", "filtered", "wav_rate", "wav_samples", "before_wav", "after_wav", "export_wav"], check_export_wav,
         hint="np.max(np.abs(v)) is v's largest absolute value. A 16-bit sample holds whole numbers from -32768 to "
              "32767."),
]


if __name__ == "__main__":
    raise SystemExit(main(CHECKS, LAB, "lab-05.ipynb", title="Lab 05", seconds=10))
