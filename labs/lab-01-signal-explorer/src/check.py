#!/usr/bin/env python3
"""Check your Lab 01 notebook.

    python3 src/check.py                  # checks lab-01.ipynb
    python3 src/check.py my-copy.ipynb    # checks another notebook

The checker runs a copy of the saved notebook from the top in a fresh kernel,
as Restart and then Run All in the notebook's toolbar do, except that it
doesn't stop at a cell with an error. It checks the code you filled in by
what that code produces, and each measurement by comparing it with the value
the lab's own code computes. Predictions only have to be filled in, except in
Part 3, step 5, where your predictions for your own A and f are checked
against the formulas. Your notebook file isn't changed.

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
from nb_explorers import FS, f1_values, f2_wave, f3_values

LAB = Path(__file__).resolve().parents[1]


def _pulse_on_ms(duty):
    """How long F2's pulse stays high in one 10 ms period, from its samples."""
    one_period = f2_wave("pulse", 1.0, duty)[: int(FS / 100.0)]
    return 1000.0 * np.count_nonzero(one_period > 0.5) / FS


start, dc = f1_values(), f1_values(dc=0.5)
sum0, sum180 = float(f3_values(0.0)["sum"].max()), float(f3_values(180.0)["sum"].max())


# ---------------------------------------------------------------------------
# Checks on the code cells, by what they produce
# ---------------------------------------------------------------------------
# Each gets the names recorded just after its cell ran, and returns None if
# they're right, or else what's wrong.


def check_first_signal(p):
    t, v = array(p, "t"), array(p, "v")
    if t is None or t.ndim != 1 or len(t) < 2:
        return "t isn't an array of times. The np.arange line should make one."
    step = np.diff(t)
    if not np.allclose(step, 1 / 10_000, rtol=1e-6):
        return (f"t's samples are {step.mean():.3g} s apart, so the 50 ms window has {len(t)} of them. "
                "At 10,000 samples per second, how far apart in time are two samples?")
    if v is None or v.shape != t.shape or not np.allclose(v, np.sin(2 * np.pi * 440 * t)):
        return "v isn't a 440 Hz sine of t any more. Put the v line back as it was."
    return None


def check_measure_sine(p):
    a, f = number(p, "A"), number(p, "f")
    t, v = array(p, "t"), array(p, "v")
    if a is None or f is None or t is None or v is None or f == 0:
        return "the cell should still set A and f and build t and v from them, as it did at the start."
    if not np.allclose(v, a * np.sin(2 * np.pi * f * t)):
        return "v isn't A·sin(2πft) any more. Put the v line back as it was."
    msgs = []
    period_s, pp, r = number(p, "period_s"), number(p, "peak_to_peak"), number(p, "rms")
    if period_s is None or not math.isclose(period_s, 1 / f, rel_tol=1e-6):
        msgs.append(f"period_s is {p.get('period_s')}. A sine at f = {f:g} Hz repeats {f:g} times a second, "
                    "so how many seconds does one repeat take?")
    if pp is None or not math.isclose(pp, float(v.max() - v.min()), rel_tol=1e-9, abs_tol=1e-12):
        msgs.append(f"peak_to_peak is {p.get('peak_to_peak')}, but the samples in v run from "
                    f"{v.min():.3f} V to {v.max():.3f} V.")
    if r is None or not math.isclose(r, float(np.sqrt(np.mean(v**2))), rel_tol=1e-9, abs_tol=1e-12):
        msgs.append(f"rms is {p.get('rms')}, which isn't the RMS of the samples in v: the square root of the mean "
                    "of v squared.")
    return " ".join(msgs) or None


def check_waveform_zoo(p):
    duty, phase, pulse = number(p, "duty"), array(p, "phase"), array(p, "pulse")
    if duty is None or phase is None:
        return "the cell should still set duty and phase, as it did at the start."
    if pulse is None or pulse.shape != phase.shape:
        return "pulse should be an array with one value for every sample in t, like square."
    if not np.array_equal(pulse, np.where(phase < duty, 1.0, 0.0)):
        return (f"pulse is high for {np.mean(pulse > 0.5):.0%} of the samples, but duty is {duty:g}. It should be 1 "
                "while phase is below duty, and 0 for the rest of each cycle.")
    return None


def check_two_voices(p):
    f, phase, t = number(p, "f"), number(p, "phase_deg"), array(p, "t")
    b, delay = array(p, "voice_b"), number(p, "delay_ms")
    if f is None or phase is None or t is None or f == 0:
        return "the cell should still set f and phase_deg and build t, as it did at the start."
    msgs = []
    if b is None or b.shape != t.shape or not np.allclose(b, np.sin(2 * np.pi * f * t + np.deg2rad(phase))):
        if b is not None and b.shape == t.shape and np.allclose(b, np.sin(2 * np.pi * f * t + phase)):
            msgs.append("voice_b adds phase_deg as if it were in radians. np.sin works in radians, so convert "
                        "phase_deg from degrees first.")
        else:
            msgs.append(f"voice_b isn't voice_a shifted by phase_deg = {phase:g}°.")
    want = (phase / 360.0) * (1000.0 / f)
    if delay is None or not math.isclose(delay, want, rel_tol=1e-6, abs_tol=1e-9):
        msgs.append(f"delay_ms is {p.get('delay_ms')} for phase_deg = {phase:g}° at f = {f:g} Hz. Check it against "
                    "the formula from step 2, and check that it's in milliseconds.")
    return " ".join(msgs) or None


def check_delay_loop(p):
    f, d = number(p, "f"), p.get("delays_ms")
    if f is None or f == 0:
        return "f isn't set. Run the step 5 cell first."
    want = [(ph / 360.0) * (1000.0 / f) for ph in (0, 60, 180, 360)]
    if not isinstance(d, list) or len(d) != 4 or not np.allclose(np.asarray(d, dtype=float), want, atol=1e-9):
        shown = [round(x, 3) if isinstance(x, (int, float)) else x for x in d] if isinstance(d, list) else d
        return (f"delays_ms is {shown}. It should hold four delays, one for each phase in the loop, at f = {f:g} Hz, "
                "in milliseconds.")
    return None


# ---------------------------------------------------------------------------
# Part 3, step 5: predictions for the A and f in the step 4 cell
# ---------------------------------------------------------------------------


def check_own_values(run):
    """The step 5 predictions, for the A and f the step 4 cell was left with."""
    answers, p = run.answers, run.values.get("measure-sine", {})
    a, f = p.get("A"), p.get("f")
    if "measure-sine" in run.failed or not (is_number(a) and is_number(f)):
        yield Row("FAIL", "my_T_ms", "needs the step 4 cell to run without an error first.")
        return
    if (a, f) == (1.5, 220.0):
        yield Row("EMPTY", "A, f", "are still 1.5 and 220. Change them in the step 4 cell to values of your own.")
        return
    if a <= 0 or f <= 0:
        yield Row("FAIL", "A, f", "pick a positive amplitude and frequency.")
        return
    t = np.arange(0, 0.05, 1 / 10_000)
    v = a * np.sin(2 * np.pi * f * t)
    formula = {"my_T_ms": (1000.0 / f, "T = 1/f"), "my_pkpk_V": (2.0 * a, "pk-pk = 2A"),
               "my_rms_V": (a / math.sqrt(2.0), "RMS = A/√2")}
    printed = {"my_T_ms": 1000.0 / f, "my_pkpk_V": float(v.max() - v.min()), "my_rms_V": float(np.sqrt(np.mean(v**2)))}
    yield Row("PASS", "A, f", f"your values: A = {fmt(a)} V, f = {fmt(f)} Hz")
    for name, (value, text) in formula.items():
        g = answers.get(name, "missing")
        tol = max(0.01 * abs(value), 0.005 if name == "my_rms_V" else 0.01)
        if g == "missing":
            yield Row("FAIL", name, "isn't defined. Its answer cell may be deleted, or not run.")
        elif g is None:
            yield Row("EMPTY", name, "is still None. Predict it from the formula before you re-run the step 4 cell.")
        elif not is_number(g):
            yield Row("FAIL", name, f"is {g}, not a number.")
        elif abs(g - value) <= tol:
            extra = ""
            if abs(printed[name] - value) > tol:
                extra = "  (The cell prints a different value here. The question at the end of step 5 asks why.)"
            yield Row("PASS", name, fmt(g) + extra)
        else:
            yield Row("FAIL", name, f"is {fmt(g)}. Work it out again with {text} for A = {fmt(a)} V "
                                    f"and f = {fmt(f)} Hz, and check the unit.")


# ---------------------------------------------------------------------------
# What gets checked, in the notebook's order
# ---------------------------------------------------------------------------

CHECKS = [
    Predict("predicted_cycles", "Part 2, step 1"),
    Code("first-signal", "Part 2, step 2", ["t", "v"], check_first_signal,
         hint="Write it as a fraction of a second: one second divided by the number of samples in it."),
    Measure("period_ms", "Part 2, step 3", 1000.0 / 440.0, plot_time(1000.0 / 440.0),
            look_again="Zoom in on the first few milliseconds of the Part 2 plot, put the pointer on two neighbouring "
                       "crests, and read their times from the (x, y) = readout under the plot. The period is the "
                       "difference.",
            hint="Read the 1st and the 11th crest instead, and divide the time between them by 10. Check the unit: "
                 "ms, not s."),
    Measure("cycles_in_window", "Part 2, step 3", 440.0 * 0.05, 0.0,
            look_again="Count the crests across the whole 0 to 50 ms window. Zoom in on 10 ms at a time so you don't "
                       "skip or count any twice.",
            hint="Your period from the same step gives a second answer: how many periods fit in 50 ms?"),
    Measure("f1_period_ms", "Part 3, step 2", start["period_ms"], plot_time(start["period_ms"]),
            look_again="With every F1 slider at its starting value, zoom in and read the times of two neighbouring "
                       "crests.",
            hint="The dashed orange line marks one period from t = 0. Your crest-to-crest time should match where it "
                 "sits."),
    Measure("f1_pkpk_V", "Part 3, step 2", start["pk_pk"], plot_volts(start["pk_pk"]),
            look_again="Read the highest and the lowest point of the F1 trace off the y axis, with the sliders at "
                       "their starting values, and subtract.",
            hint="Peak-to-peak is the whole swing from the bottom of the wave to the top, not the height above 0 V."),
    Measure("f1_rms_V", "Part 3, step 2", start["rms"], 0.005,
            look_again="Read RMS from the box in the top-left corner of F1, with every slider at its starting value.",
            hint="If you moved a slider, put it back first: Amplitude 1.00, Freq 100, Phase 0, DC offset 0.00."),
    Predict("pred_period_200Hz_ms", "Part 3, step 3"),
    Predict("pred_rms_A2_V", "Part 3, step 3"),
    Measure("f1_period_200Hz_ms", "Part 3, step 3", 1000.0 / 200.0, plot_time(1000.0 / 200.0),
            look_again="Set Freq (Hz) to 200, with the other sliders at their starting values, and measure crest to "
                       "crest on the plot again.",
            hint="Zoom in on two crests near the start of the plot, and check that Freq reads exactly 200."),
    Measure("f1_rms_A2_V", "Part 3, step 3", f1_values(amplitude=2.0)["rms"], 0.005,
            look_again="Set Amplitude to 2.00, with the other sliders at their starting values, and read RMS from the "
                       "box.",
            hint="Put Freq, Phase and DC offset back to 100, 0 and 0.00 before you read the box."),
    Measure("f1_pkpk_dc_V", "Part 3, step 3", dc["pk_pk"], 0.01,
            look_again="Set DC offset to 0.50 with the other sliders at their starting values (Amplitude 1.00, Freq "
                       "100, Phase 0), and read pk-pk from the box.",
            hint="Compare the box with the plot: how far is the top of the wave from its bottom?"),
    Measure("f1_rms_dc_V", "Part 3, step 3", dc["rms"], 0.005,
            look_again="Set DC offset to 0.50 with the other sliders at their starting values (Amplitude 1.00, Freq "
                       "100, Phase 0), and read RMS from the box.",
            hint="Check that Amplitude still reads 1.00: RMS depends on both sliders."),
    Predict("pred_T_ms", "Part 3, step 4"),
    Predict("pred_pkpk_V", "Part 3, step 4"),
    Predict("pred_rms_V", "Part 3, step 4"),
    Code("measure-sine", "Part 3, step 4", ["A", "f", "t", "v", "period_s", "peak_to_peak", "rms"], check_measure_sine,
         hint="Build each one from the inside out. The period is 1/f. v.max() is the highest sample, and arrays have a "
              "matching method for the lowest. For RMS: v**2, then np.mean(...) of that, then np.sqrt(...) of that."),
    Custom("Part 3, step 5", check_own_values, answers=["my_T_ms", "my_pkpk_V", "my_rms_V"]),
    Measure("pulse_on_ms", "Part 4, step 2", _pulse_on_ms(0.25), plot_time(_pulse_on_ms(0.25)),
            look_again="In F2, pick pulse with Duty at 0.25. Zoom in on one pulse and read the times where it switches "
                       "on and where it switches off.",
            hint="Measure only the time the pulse spends at its high level, not the whole cycle."),
    Measure("pulse_period_ms", "Part 4, step 2", 1000.0 / 100.0, plot_time(1000.0 / 100.0),
            look_again="Read the times where two neighbouring pulses switch on. The difference is the period.",
            hint="F2 makes all five shapes at the same frequency, so the sine in F2 has this period too."),
    Code("waveform-zoo", "Part 4, step 3", ["t", "f", "duty", "phase", "pulse"], check_waveform_zoo,
         hint="The square on the line above uses phase < 0.5 to be high for half of each cycle. Use duty in the same "
              "place."),
    Predict("pred_delay_90_ms", "Part 5, step 2"),
    Measure("delay_90_ms", "Part 5, step 3", f3_values(90.0)["delay_ms"], plot_time(f3_values(90.0)["delay_ms"]),
            look_again="Set Phase Δ to 90° in F3. Zoom in, read the time of a crest of signal B (red) and of the next "
                       "crest of signal A (blue), and subtract.",
            hint="B runs ahead of A, so B's crest comes first. Measure from it to the very next crest of A, not to the "
                 "one before."),
    Measure("sum_peak_0_V", "Part 5, step 4", sum0, plot_volts(sum0),
            look_again="Set Phase Δ to 0° and read the top of the green sum off the y axis.",
            hint="Zoom in on one crest of the green trace to read it more precisely."),
    Measure("sum_peak_180_V", "Part 5, step 4", sum180, plot_volts(sum180),
            look_again="Set Phase Δ to 180° and read how high the green sum reaches.",
            hint="Check that Phase Δ reads exactly 180, then zoom in around 0 V."),
    Code("two-voices", "Part 5, step 5", ["t", "f", "phase_deg", "voice_a", "voice_b", "delay_ms"], check_two_voices,
         hint="np.deg2rad(phase_deg) converts degrees to radians. For the delay, phase_deg / 360 is the fraction of a "
              "period, and one period at f hertz is 1000 / f milliseconds."),
    Predict("pred_delays_ms", "Part 5, step 6", count=4),
    Code("delay-loop", "Part 5, step 6", ["f", "delays_ms"], check_delay_loop,
         hint="Inside the loop, use the loop's phase_deg in the same expression you wrote for delay_ms in step 5."),
]


if __name__ == "__main__":
    raise SystemExit(main(CHECKS, LAB, "lab-01.ipynb", title="Lab 01", seconds=10))
