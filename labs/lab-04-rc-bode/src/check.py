#!/usr/bin/env python3
"""Check your Lab 04 notebook.

    python3 src/check.py                  # checks lab-04.ipynb
    python3 src/check.py my-copy.ipynb    # checks another notebook

The checker runs a copy of the saved notebook from the top in a fresh kernel,
as Restart and then Run All in the notebook's toolbar do, except that it
doesn't stop at a cell with an error. It checks the code you filled in by
what that code produces, and each measurement by comparing it with the value
the lab's own code computes. Predictions only have to be filled in, except in
Part 1, step 6, where your prediction for your own R and C is checked against
the formula. Your notebook file isn't changed.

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

from common.adsig import apply_rc_lowpass, rc_cutoff, rc_response, to_db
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
    plot_reading,
    plot_volts,
)
from nb_explorers import C0_NF, R0, f12_values, f13_values, f14_values, lowpass_at

LAB = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# Tolerances for readings off a Bode plot
# ---------------------------------------------------------------------------
# F12's magnitude panel is 242 pixels high for 65 dB, about 0.27 dB a pixel,
# and its phase panel 162 pixels for 100°, about 0.6° a pixel. Reading the
# middle of a curve by eye, with the pointer, is good to 2 or 3 pixels either
# way, as Lab 01's floors are: 0.5 dB is about 2 pixels, and 2° about 3. A
# percentage of a value in dB or in degrees means nothing (0 dB would get no
# tolerance at all), so these are fixed amounts.


def plot_db(db):
    """A magnitude read off F12 by eye: within 0.5 dB."""
    return plot_reading(db, 0.5, fraction=0.0)


def plot_deg(deg):
    """A phase read off F12 by eye: within 2°."""
    return plot_reading(deg, 2.0, fraction=0.0)


# On a log axis, one pixel is the same fraction of the frequency anywhere:
# F15 has 170 pixels a decade, so one pixel is 1.4 %. The band-pass meets the
# dotted -3 dB line at 22 dB a decade, so one pixel of height (0.23 dB) moves
# the crossing by 2.3 %. So 5 % of the frequency is 3 to 4 pixels along the
# axis, or about 2 pixels of height where the curve meets the line.


def plot_log_hz(hz):
    """A frequency read off a log axis by eye: within 5 %."""
    return plot_reading(hz, 0.0)


def plot_stem(v):
    """A stem's height read off F14's stem plot, 285 pixels for 1.4 V: within 5 %, but never under 0.02 V."""
    return plot_reading(v, 0.02)


# ---------------------------------------------------------------------------
# Expected values, from the same code as the explorers
# ---------------------------------------------------------------------------

mag_10k, phase_10k = lowpass_at(10_000.0)
mag_100k, _ = lowpass_at(100_000.0)
f13_start, f13_below, f13_above = f13_values(3.2), f13_values(2.2), f13_values(4.2)
f14_800 = f14_values(800.0)


def _bandpass_crossings():
    """Where F15's band-pass curve crosses the dotted -3 dB line, below and above fc."""
    f = np.logspace(1, 5, 200_001)
    db = to_db(rc_response(f, R0, C0_NF * 1e-9, "bandpass")[0])
    k = np.flatnonzero(np.diff(np.sign(db + 3.0)))
    out = []
    for i in k:
        lo, hi = np.log10(f[i]), np.log10(f[i + 1])
        out.append(10 ** (lo + (hi - lo) * (-3.0 - db[i]) / (db[i + 1] - db[i])))
    return out


bp_low, bp_high = _bandpass_crossings()


# ---------------------------------------------------------------------------
# Checks on the code cells, by what they produce
# ---------------------------------------------------------------------------
# Each gets the names recorded just after its cell ran, and returns None if
# they're right, or else what's wrong.


def _lowpass(f, fc):
    """|H| and the phase in radians at frequencies f, for a cutoff fc."""
    u = np.asarray(f, dtype=float) / fc
    return 1 / np.sqrt(1 + u**2), -np.arctan(u)


def check_bode_plot(p):
    r, c, fc, f = number(p, "R"), number(p, "C"), number(p, "fc"), array(p, "f")
    if r is None or c is None or r <= 0 or c <= 0 or f is None or f.ndim != 1:
        return "the cell should still set R and C and build f, as it did at the start."
    want_fc = rc_cutoff(r, c)
    if fc is None or not math.isclose(fc, want_fc, rel_tol=1e-6):
        got = f"fc is {fc:.7g} Hz" if fc is not None else f"fc is {p.get('fc')}"
        extra = ""
        if fc is not None and math.isclose(fc, want_fc, rel_tol=1e-3):
            extra = " That's close, but not exact: write π as np.pi, not 3.14 or 3.1416."
        elif fc is not None and math.isclose(fc, 1 / (r * c), rel_tol=1e-6):
            extra = " That's 1/(RC): the formula has 2π in it as well."
        elif fc is not None and math.isclose(fc, 2 * np.pi * r * c, rel_tol=1e-6):
            extra = " That's 2πRC: the cutoff is 1 divided by it."
        return f"{got}, but 1/(2πRC) for R = {fmt(r)} Ω and C = {c * 1e9:g} nF is {want_fc:.7g} Hz.{extra}"
    want_mag, want_rad = _lowpass(f, fc)
    mag, mag_db, phase = array(p, "mag"), array(p, "mag_db"), array(p, "phase_deg")
    msgs = []
    if mag is None or mag.shape != f.shape or not np.allclose(mag, want_mag):
        if mag is not None and mag.shape == f.shape and np.allclose(mag, want_mag**2):
            msgs.append("mag is 1/(1 + (f/fc)²): it's missing the square root.")
        else:
            msgs.append("mag isn't 1/√(1 + (f/fc)²) at each f.")
    elif mag_db is None or mag_db.shape != f.shape or not np.allclose(mag_db, 20 * np.log10(want_mag)):
        msgs.append("mag_db isn't 20·log10(mag) any more. Put that line back as it was.")
    if phase is None or phase.shape != f.shape or not np.allclose(phase, np.rad2deg(want_rad)):
        if phase is not None and phase.shape == f.shape and np.allclose(phase, want_rad):
            msgs.append("phase_deg is in radians. np.rad2deg(...) turns radians into degrees.")
        elif phase is not None and phase.shape == f.shape and np.allclose(phase, -np.rad2deg(want_rad)):
            msgs.append("phase_deg has the wrong sign: a low-pass's output lags, so its phase is negative.")
        else:
            msgs.append("phase_deg isn't −arctan(f/fc), in degrees, at each f.")
    return " ".join(msgs) or None


def check_bode_point(p):
    fc, freqs = number(p, "fc"), array(p, "test_freqs")
    gains, phases = array(p, "gains"), array(p, "phases_deg")
    t, output = array(p, "t"), array(p, "output")
    if fc is None or fc <= 0 or freqs is None or freqs.shape != (3,) or t is None:
        return "the cell should still set fc, test_freqs and t, as it did at the start."
    if gains is None or phases is None or gains.shape != (3,) or phases.shape != (3,):
        return "gains and phases_deg should each hold three numbers, one for each test frequency."
    want_gain, want_rad = _lowpass(freqs, fc)
    msgs = []
    if not np.allclose(gains, want_gain):
        shown = ", ".join(f"{g:.3f}" for g in gains)
        msgs.append(f"gains are {shown}, but |H| = 1/√(1 + (f/fc)²) at these three frequencies is "
                    + ", ".join(f"{g:.3f}" for g in want_gain) + ".")
    if not np.allclose(phases, np.rad2deg(want_rad)):
        if np.allclose(phases, np.rad2deg(np.rad2deg(want_rad))):
            msgs.append("phase_rad is in degrees. The sine needs radians, which np.arctan gives, so leave out "
                        "np.rad2deg here.")
        elif np.allclose(phases, -np.rad2deg(want_rad)):
            msgs.append("phase_rad has the wrong sign: a low-pass's output lags, so its phase is negative.")
        else:
            shown = ", ".join(f"{x:.1f}°" for x in phases)
            msgs.append(f"phases_deg are {shown}, but −arctan(f/fc) at these three frequencies is "
                        + ", ".join(f"{x:.1f}°" for x in np.rad2deg(want_rad)) + ".")
    if not msgs and (output is None or output.shape != t.shape
                     or not np.allclose(output, gains[-1] * np.sin(2 * np.pi * freqs[-1] * t + np.deg2rad(phases[-1])))):
        msgs.append("output isn't gain · sin(2π·test_freq·t + phase_rad) any more. Put that line back as it was.")
    return " ".join(msgs) or None


def _filtered(x, fs, r, c, mag_of, phase_of):
    n = len(x)
    freqs = np.fft.rfftfreq(n, d=1 / fs)
    u = freqs / rc_cutoff(r, c)
    return np.fft.irfft(np.fft.rfft(x) * mag_of(u) * np.exp(1j * phase_of(u)), n=n)


def check_filter_square(p):
    fs, r, square = number(p, "fs"), number(p, "R"), array(p, "square")
    caps, outputs = array(p, "caps"), array(p, "outputs")
    if fs is None or fs <= 0 or r is None or r <= 0 or square is None or square.ndim != 1:
        return "the cell should still set fs and R and build square, as it did at the start."
    if caps is None or caps.ndim != 1 or len(caps) == 0 or np.any(caps <= 0):
        return "caps should still be a list of capacitors in farads, such as [10e-9, 100e-9, 1e-6]."
    if outputs is None or outputs.shape != (len(caps), len(square)):
        return "outputs should hold one filtered signal for each capacitor in caps. Check that the loop still appends y."
    def lp_mag(u):
        return 1 / np.sqrt(1 + u**2)
    variants = [
        (lambda u: 1 / (1 + u**2), lambda u: -np.arctan(u),
         "mag is 1/(1 + (f/fc)²): it's missing the square root."),
        (lp_mag, lambda u: np.arctan(u),
         "phase has the wrong sign: a low-pass's output lags, so its phase is negative."),
        (lp_mag, lambda u: -np.rad2deg(np.arctan(u)),
         "phase is in degrees. np.exp(1j * phase) needs radians, which np.arctan gives."),
        (lp_mag, lambda u: 0 * u,
         "phase is 0, so the output doesn't lag. It should be −arctan(f/fc), in radians."),
    ]
    for k, c in enumerate(caps):
        if np.allclose(outputs[k], apply_rc_lowpass(square, fs, r, c), atol=1e-9):
            continue
        for mag_of, phase_of, msg in variants:
            if np.allclose(outputs[k], _filtered(square, fs, r, c, mag_of, phase_of), atol=1e-9):
                return msg
        return (f"outputs[{k}], for C = {c * 1e9:g} nF, isn't the square through an RC low-pass. In rc_lowpass_filter, "
                "mag should be 1/√(1 + (f/fc)²) and phase −arctan(f/fc), in radians, at each of freqs.")
    return None


def check_filter_shapes(p):
    fc, f, u = number(p, "fc"), array(p, "f"), array(p, "u")
    q = number(p, "Q")
    lp, hp, bp = array(p, "lowpass"), array(p, "highpass"), array(p, "bandpass")
    if fc is None or fc <= 0 or f is None or f.ndim != 1 or q is None or q <= 0:
        return "the cell should still set fc, f and Q, as it did at the start."
    want_u = f / fc
    if u is None or u.shape != f.shape or not np.allclose(u, want_u):
        if u is not None and u.shape == f.shape and np.allclose(u, fc / f):
            return "u is fc/f, upside down: it should be each frequency divided by the cutoff."
        return "u isn't each frequency divided by the cutoff, f/fc."
    msgs = []
    if hp is None or hp.shape != f.shape or not np.allclose(hp, u / np.sqrt(1 + u**2)):
        msgs.append("highpass isn't u/√(1 + u²) at each frequency.")
    if lp is None or lp.shape != f.shape or not np.allclose(lp, 1 / np.sqrt(1 + u**2)):
        msgs.append("lowpass isn't 1/√(1 + u²) any more. Put that line back as it was.")
    if bp is None or bp.shape != f.shape or not np.allclose(bp, (u / q) / np.sqrt((1 - u**2) ** 2 + (u / q) ** 2)):
        msgs.append("bandpass isn't the band-pass formula any more. Put that line back as it was.")
    return " ".join(msgs) or None


# ---------------------------------------------------------------------------
# Part 1, step 6: the prediction for the R and C in the step 5 cell
# ---------------------------------------------------------------------------


def check_own_rc(run):
    """The step 6 prediction, for the R and C the step 5 cell was left with."""
    p = run.values.get("bode-plot", {})
    r, c = p.get("R"), p.get("C")
    if "bode-plot" in run.failed or not (is_number(r) and is_number(c)):
        yield Row("FAIL", "my_fc_Hz", "needs the step 5 cell to run without an error first.")
        return
    if math.isclose(r, 1_000.0) and math.isclose(c, 100e-9):
        yield Row("EMPTY", "R, C", "are still 1 kΩ and 100 nF. Change them in the step 5 cell to values of your own.")
        return
    if r <= 0 or c <= 0:
        yield Row("FAIL", "R, C", "pick a positive resistance and capacitance.")
        return
    want = rc_cutoff(r, c)
    yield Row("PASS", "R, C", f"your values: R = {fmt(r)} Ω, C = {c * 1e9:g} nF")
    g = run.answers.get("my_fc_Hz", "missing")
    if g == "missing":
        yield Row("FAIL", "my_fc_Hz", "isn't defined. Its answer cell may be deleted, or not run.")
    elif g is None:
        yield Row("EMPTY", "my_fc_Hz", "is still None. Work out the cutoff for your R and C with fc = 1/(2πRC), and "
                                       "put it in the Part 1, step 6 answer cell.")
    elif not is_number(g):
        yield Row("FAIL", "my_fc_Hz", f"is {g}, not a number.")
    elif abs(g - want) <= max(0.01 * want, 1.0):
        yield Row("PASS", "my_fc_Hz", fmt(g))
    else:
        yield Row("FAIL", "my_fc_Hz", f"is {fmt(g)}. Work it out again with fc = 1/(2πRC) for R = {fmt(r)} Ω and "
                                      f"C = {c * 1e9:g} nF, with C in farads: 1 nF is 1e-9 F.")


# ---------------------------------------------------------------------------
# What gets checked, in the notebook's order
# ---------------------------------------------------------------------------

CHECKS = [
    Predict("pred_fc_Hz", "Part 1, step 1"),
    Measure("mag_10k_dB", "Part 1, step 3", mag_10k, plot_db(mag_10k),
            look_again="With R at 1000 and C at 100, put the pointer on the blue curve where x is 10000, and read y "
                       "under the plot.",
            hint="Zoom in around 10^4 on the frequency axis first. The magnitude there is negative: the filter turns "
                 "10 kHz down."),
    Measure("phase_10k_deg", "Part 1, step 3", phase_10k, plot_deg(phase_10k),
            look_again="With R at 1000 and C at 100, put the pointer on the red phase curve where x is 10000, and "
                       "read y under the plot.",
            hint="Read the bottom panel, not the top one, and zoom in around 10^4 first."),
    Measure("mag_100k_dB", "Part 1, step 3", mag_100k, plot_db(mag_100k),
            look_again="Put the pointer on the right-hand end of the blue curve, at 100 kHz, and read y under the "
                       "plot.",
            hint="10^5 on the frequency axis is 100 kHz, where the curve stops. Zoom in on the end of the curve, "
                 "with R at 1000 and C at 100."),
    Predict("pred_fc_2k_50n_Hz", "Part 1, step 4"),
    Predict("pred_fc_2k_100n_Hz", "Part 1, step 4"),
    Measure("fc_2k_50n_Hz", "Part 1, step 4", f12_values(2000.0, 50.0)["fc"], 1.0,
            look_again="Set R to 2000 and C to 50, and copy the number after fc = in the box.",
            hint="Check the numbers to the right of the sliders: R (Ω) should read 2000, and C (nF) 50."),
    Measure("fc_2k_100n_Hz", "Part 1, step 4", f12_values(2000.0, 100.0)["fc"], 1.0,
            look_again="Set R to 2000 and C to 100, and copy the number after fc = in the box.",
            hint="Check the numbers to the right of the sliders: R (Ω) should read 2000, and C (nF) 100."),
    Code("bode-plot", "Part 1, step 5", ["R", "C", "fc", "f", "mag", "mag_db", "phase_deg"], check_bode_plot,
         hint="Write each formula from the top of Part 1 with numpy: π is np.pi, a square root is np.sqrt(...), "
              "and np.arctan(...) gives an angle in radians, which np.rad2deg(...) turns into degrees. The phase "
              "is negative."),
    Custom("Part 1, step 6", check_own_rc, answers=["my_fc_Hz"]),
    Measure("out_peak_fc_V", "Part 2, step 2", float(f13_start["output"].max()),
            plot_volts(float(f13_start["output"].max())),
            look_again="With the slider at 3.20, put the pointer on the top of a crest of the blue output on the "
                       "right-hand plot, and read y under the plot.",
            hint="Read the blue output, not the gray input, whose crests are at 1 V. Zoom in on one crest."),
    Predict("pred_gain_below", "Part 2, step 3"),
    Predict("pred_phase_below_deg", "Part 2, step 3"),
    Predict("pred_gain_above", "Part 2, step 3"),
    Predict("pred_phase_above_deg", "Part 2, step 3"),
    Measure("gain_below", "Part 2, step 3", f13_below["gain"], 0.002,
            look_again="Set the slider to 2.20 and copy |H| from the box.",
            hint="The number to the right of the slider should read 2.20 exactly."),
    Measure("phase_below_deg", "Part 2, step 3", f13_below["phase_deg"], 1.0,
            look_again="Set the slider to 2.20 and copy the phase from the box.",
            hint="The phase is negative, because the output lags."),
    Measure("gain_above", "Part 2, step 3", f13_above["gain"], 0.002,
            look_again="Set the slider to 4.20 and copy |H| from the box.",
            hint="The number to the right of the slider should read 4.20 exactly."),
    Measure("phase_above_deg", "Part 2, step 3", f13_above["phase_deg"], 1.0,
            look_again="Set the slider to 4.20 and copy the phase from the box.",
            hint="The phase is negative, because the output lags."),
    Code("bode-point", "Part 2, step 4",
         ["R", "C", "fc", "t", "test_freqs", "gains", "phases_deg", "output"], check_bode_point,
         hint="Use Part 1's formulas with test_freq where they have f. Leave the phase in radians, as np.arctan "
              "gives it, because the sine on the next line needs radians."),
    Predict("pred_pass_h1", "Part 3, step 3"),
    Predict("pred_pass_h3", "Part 3, step 3"),
    Measure("h1_in_V", "Part 3, step 3", f14_800["in_amps"][0], plot_stem(f14_800["in_amps"][0]),
            look_again="Read the top of the gray stem at harmonic 1: put the pointer on its round marker and read y "
                       "under the plot.",
            hint="The gray stem sits just left of the 1 on the axis; the blue one just right of it."),
    Measure("h1_out_V", "Part 3, step 3", f14_800["out_amps"][0], plot_stem(f14_800["out_amps"][0]),
            look_again="With C at 800, read the top of the blue stem at harmonic 1: put the pointer on its square "
                       "marker and read y under the plot.",
            hint="Check that the number to the right of the C slider reads 800, and that the box reads fc = 199 Hz."),
    Measure("h3_in_V", "Part 3, step 3", f14_800["in_amps"][1], plot_stem(f14_800["in_amps"][1]),
            look_again="Read the top of the gray stem at harmonic 3: put the pointer on its round marker and read y "
                       "under the plot.",
            hint="Zoom in on the stems at 3 to read the height more closely."),
    Measure("h3_out_V", "Part 3, step 3", f14_800["out_amps"][1], plot_stem(f14_800["out_amps"][1]),
            look_again="With C at 800, read the top of the blue stem at harmonic 3: put the pointer on its square "
                       "marker and read y under the plot.",
            hint="The filter only turns harmonics down, so each blue stem is lower than the gray one beside it."),
    Predict("pred_fcs_Hz", "Part 3, step 4", count=3),
    Code("filter-square", "Part 3, step 4", ["fs", "t", "square", "R", "caps", "outputs"], check_filter_square,
         hint="Inside rc_lowpass_filter, use Part 1's formulas with freqs where they have f. Leave the phase in "
              "radians, as np.arctan gives it, because np.exp(1j * phase) needs radians."),
    Measure("bp_low_Hz", "Part 4, step 3", bp_low, plot_log_hz(bp_low),
            look_again="With R at 1000 and C at 100, zoom in where the green curve meets the dotted −3 dB line left "
                       "of the dashed fc line, put the pointer on the crossing, and read x under the plot.",
            hint="Zoom in on a small rectangle around the crossing, so that the green curve looks steep there. Read the "
                 "green band-pass curve, not the red high-pass, which crosses −3 dB at fc."),
    Measure("bp_high_Hz", "Part 4, step 3", bp_high, plot_log_hz(bp_high),
            look_again="With R at 1000 and C at 100, zoom in where the green curve meets the dotted −3 dB line right "
                       "of the dashed fc line, put the pointer on the crossing, and read x under the plot.",
            hint="Zoom in on a small rectangle around the crossing, so that the green curve looks steep there. Read the "
                 "green band-pass curve, not the blue low-pass, which crosses −3 dB at fc."),
    Predict("pred_lp_fc_dB", "Part 4, step 4"),
    Predict("pred_hp_fc_dB", "Part 4, step 4"),
    Code("filter-shapes", "Part 4, step 4",
         ["R", "C", "fc", "f", "u", "lowpass", "highpass", "Q", "bandpass"], check_filter_shapes,
         hint="u is each frequency as a multiple of the cutoff. The high-pass line is the low-pass line with u "
              "on top in place of the 1."),
]


if __name__ == "__main__":
    raise SystemExit(main(CHECKS, LAB, "lab-04.ipynb", title="Lab 04", seconds=10))
