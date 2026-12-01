#!/usr/bin/env python3
"""Check your Lab 01 notebook.

    python3 src/check.py                  # checks lab-01.ipynb
    python3 src/check.py my-copy.ipynb    # checks another notebook

The checker runs a copy of the saved notebook from the top in a fresh kernel,
as Restart and then Run All in the notebook's toolbar do. It checks the code
you filled in by what that code produces, and each measurement by comparing it
with the value the lab's own code computes. Predictions only have to be filled
in. Your notebook file isn't changed.

How many times each check has failed in a row is kept in
results/check-attempts.json. From the second failure on, the message adds a
hint.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "src"))
import _path  # noqa: E402, F401

import numpy as np  # noqa: E402

from nb_explorers import FS, f1_values, f2_wave, f3_values  # noqa: E402

GUARD = "AD101_LAB01_CHECKING"
PLACEHOLDER = "*Write your answer here.*"
MARK = "@@AD101-ANSWERS@@"
ATTEMPTS = LAB / "results" / "check-attempts.json"


def plot_time(ms):
    """Tolerance for a time read off a plot: 5 %, but never under 0.15 ms."""
    return max(0.05 * abs(ms), 0.15)


def plot_volts(v):
    """Tolerance for a voltage read off a plot: 5 %, but never under 0.05 V."""
    return max(0.05 * abs(v), 0.05)


def _pulse_on_ms(duty):
    """How long F2's pulse stays high in one 10 ms period, from its samples."""
    one_period = f2_wave("pulse", 1.0, duty)[: int(FS / 100.0)]
    return 1000.0 * np.count_nonzero(one_period > 0.5) / FS


start, dc = f1_values(), f1_values(dc=0.5)
sum0, sum180 = float(f3_values(0.0)["sum"].max()), float(f3_values(180.0)["sum"].max())

# ---------------------------------------------------------------------------
# What gets checked, in the notebook's order
# ---------------------------------------------------------------------------
# ("code", cell id, where, variables to capture after the cell, hint)
# ("measure", name, where, expected, tolerance, look again, hint)
# ("predict", name, where, how many numbers)
# ("own", where): Part 3, step 5's predictions, for the A and f in the step 4 cell

SPEC = [
    ("predict", "predicted_cycles", "Part 2, step 1", 1),
    ("code", "first-signal", "Part 2, step 2", ["t", "v"],
     "Write it as a fraction of a second: one second divided by the number of samples in it."),
    ("measure", "period_ms", "Part 2, step 3", 1000.0 / 440.0, plot_time(1000.0 / 440.0),
     "Zoom in on the first few milliseconds of the Part 2 plot, put the pointer on two neighbouring crests, "
     "and read their times from the (x, y) = readout under the plot. The period is the difference.",
     "Read the 1st and the 11th crest instead, and divide the time between them by 10. Check the unit: ms, not s."),
    ("measure", "cycles_in_window", "Part 2, step 3", 440.0 * 0.05, 0.0,
     "Count the crests across the whole 0 to 50 ms window. Zoom in on 10 ms at a time so you don't skip or count any twice.",
     "Your period from the same step gives a second answer: how many periods fit in 50 ms?"),
    ("measure", "f1_period_ms", "Part 3, step 2", start["period_ms"], plot_time(start["period_ms"]),
     "With every F1 slider at its starting value, zoom in and read the times of two neighbouring crests.",
     "The dashed orange line marks one period from t = 0. Your crest-to-crest time should match where it sits."),
    ("measure", "f1_pkpk_V", "Part 3, step 2", start["pk_pk"], plot_volts(start["pk_pk"]),
     "Read the highest and the lowest point of the F1 trace off the y axis, with the sliders at their starting values, and subtract.",
     "Peak-to-peak is the whole swing from the bottom of the wave to the top, not the height above 0 V."),
    ("measure", "f1_rms_V", "Part 3, step 2", start["rms"], 0.005,
     "Read RMS from the box in the top-left corner of F1, with every slider at its starting value.",
     "If you moved a slider, put it back first: Amplitude 1.00, Freq 100, Phase 0, DC offset 0.00."),
    ("predict", "pred_period_200Hz_ms", "Part 3, step 3", 1),
    ("predict", "pred_rms_A2_V", "Part 3, step 3", 1),
    ("measure", "f1_period_200Hz_ms", "Part 3, step 3", 1000.0 / 200.0, plot_time(1000.0 / 200.0),
     "Set Freq (Hz) to 200, with the other sliders at their starting values, and measure crest to crest on the plot again.",
     "Zoom in on two crests near the start of the plot, and check that Freq reads exactly 200."),
    ("measure", "f1_rms_A2_V", "Part 3, step 3", f1_values(amplitude=2.0)["rms"], 0.005,
     "Set Amplitude to 2.00, with the other sliders at their starting values, and read RMS from the box.",
     "Put Freq, Phase and DC offset back to 100, 0 and 0.00 before you read the box."),
    ("measure", "f1_pkpk_dc_V", "Part 3, step 3", dc["pk_pk"], 0.01,
     "Set DC offset to 0.50 with the other sliders at their starting values (Amplitude 1.00, Freq 100, Phase 0), "
     "and read pk-pk from the box.",
     "Compare the box with the plot: how far is the top of the wave from its bottom?"),
    ("measure", "f1_rms_dc_V", "Part 3, step 3", dc["rms"], 0.005,
     "Set DC offset to 0.50 with the other sliders at their starting values (Amplitude 1.00, Freq 100, Phase 0), "
     "and read RMS from the box.",
     "Check that Amplitude still reads 1.00: RMS depends on both sliders."),
    ("predict", "pred_T_ms", "Part 3, step 4", 1),
    ("predict", "pred_pkpk_V", "Part 3, step 4", 1),
    ("predict", "pred_rms_V", "Part 3, step 4", 1),
    ("code", "measure-sine", "Part 3, step 4", ["A", "f", "t", "v", "period_s", "peak_to_peak", "rms"],
     "Build each one from the inside out. The period is 1/f. v.max() is the highest sample, and arrays have a "
     "matching method for the lowest. For RMS: v**2, then np.mean(...) of that, then np.sqrt(...) of that."),
    ("own", "Part 3, step 5"),
    ("measure", "pulse_on_ms", "Part 4, step 2", _pulse_on_ms(0.25), plot_time(_pulse_on_ms(0.25)),
     "In F2, pick pulse with Duty at 0.25. Zoom in on one pulse and read the times where it switches on and where it switches off.",
     "Measure only the time the pulse spends at its high level, not the whole cycle."),
    ("measure", "pulse_period_ms", "Part 4, step 2", 1000.0 / 100.0, plot_time(1000.0 / 100.0),
     "Read the times where two neighbouring pulses switch on. The difference is the period.",
     "F2 makes all five shapes at the same frequency, so the sine in F2 has this period too."),
    ("code", "waveform-zoo", "Part 4, step 3", ["t", "f", "duty", "phase", "pulse"],
     "The square on the line above uses phase < 0.5 to be high for half of each cycle. Use duty in the same place."),
    ("predict", "pred_delay_90_ms", "Part 5, step 2", 1),
    ("measure", "delay_90_ms", "Part 5, step 3", f3_values(90.0)["delay_ms"], plot_time(f3_values(90.0)["delay_ms"]),
     "Set Phase Δ to 90° in F3. Zoom in, read the time of a crest of signal B (red) and of the next crest of signal A (blue), "
     "and subtract.",
     "B runs ahead of A, so B's crest comes first. Measure from it to the very next crest of A, not to the one before."),
    ("measure", "sum_peak_0_V", "Part 5, step 4", sum0, plot_volts(sum0),
     "Set Phase Δ to 0° and read the top of the green sum off the y axis.",
     "Zoom in on one crest of the green trace to read it more precisely."),
    ("measure", "sum_peak_180_V", "Part 5, step 4", sum180, plot_volts(sum180),
     "Set Phase Δ to 180° and read how high the green sum reaches.",
     "Check that Phase Δ reads exactly 180, then zoom in around 0 V."),
    ("code", "two-voices", "Part 5, step 5", ["t", "f", "phase_deg", "voice_a", "voice_b", "delay_ms"],
     "np.deg2rad(phase_deg) converts degrees to radians. For the delay, phase_deg / 360 is the fraction of a period, "
     "and one period at f hertz is 1000 / f milliseconds."),
    ("predict", "pred_delays_ms", "Part 5, step 6", 4),
    ("code", "delay-loop", "Part 5, step 6", ["f", "delays_ms"],
     "Inside the loop, use the loop's phase_deg in the same expression you wrote for delay_ms in step 5."),
]

ANSWER_NAMES = ["my_T_ms", "my_pkpk_V", "my_rms_V"] + [s[1] for s in SPEC if s[0] in ("measure", "predict")]


# ---------------------------------------------------------------------------
# Checks on the code cells, by what they produce
# ---------------------------------------------------------------------------


def _arr(p, name):
    x = p.get(name)
    return np.asarray(x, dtype=float) if isinstance(x, list) else None


def _num(p, name):
    x = p.get(name)
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def check_first_signal(p):
    t, v = _arr(p, "t"), _arr(p, "v")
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
    a, f = _num(p, "A"), _num(p, "f")
    t, v = _arr(p, "t"), _arr(p, "v")
    if a is None or f is None or t is None or v is None or f == 0:
        return "the cell should still set A and f and build t and v from them, as it did at the start."
    if not np.allclose(v, a * np.sin(2 * np.pi * f * t)):
        return "v isn't A·sin(2πft) any more. Put the v line back as it was."
    msgs = []
    period_s, pp, r = _num(p, "period_s"), _num(p, "peak_to_peak"), _num(p, "rms")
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
    duty, phase, pulse = _num(p, "duty"), _arr(p, "phase"), _arr(p, "pulse")
    if duty is None or phase is None:
        return "the cell should still set duty and phase, as it did at the start."
    if pulse is None or pulse.shape != phase.shape:
        return "pulse should be an array with one value for every sample in t, like square."
    if not np.array_equal(pulse, np.where(phase < duty, 1.0, 0.0)):
        return (f"pulse is high for {np.mean(pulse > 0.5):.0%} of the samples, but duty is {duty:g}. It should be 1 "
                "while phase is below duty, and 0 for the rest of each cycle.")
    return None


def check_two_voices(p):
    f, phase, t = _num(p, "f"), _num(p, "phase_deg"), _arr(p, "t")
    b, delay = _arr(p, "voice_b"), _num(p, "delay_ms")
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
    f, d = _num(p, "f"), p.get("delays_ms")
    if f is None or f == 0:
        return "f isn't set. Run the step 5 cell first."
    want = [(ph / 360.0) * (1000.0 / f) for ph in (0, 60, 180, 360)]
    if not isinstance(d, list) or len(d) != 4 or not np.allclose(np.asarray(d, dtype=float), want, atol=1e-9):
        shown = [round(x, 3) if isinstance(x, (int, float)) else x for x in d] if isinstance(d, list) else d
        return (f"delays_ms is {shown}. It should hold four delays, one for each phase in the loop, at f = {f:g} Hz, "
                "in milliseconds.")
    return None


CODE_CHECKS = {"first-signal": check_first_signal, "measure-sine": check_measure_sine,
               "waveform-zoo": check_waveform_zoo, "two-voices": check_two_voices, "delay-loop": check_delay_loop}


# ---------------------------------------------------------------------------
# Running the notebook
# ---------------------------------------------------------------------------


def _label(nb, index):
    """'the Part 3, step 4 code cell' for a cell, from its first line or the heading above it."""
    first = (nb.cells[index].source.strip().splitlines() or [""])[0]
    for prefix, kind in (("# Your answer (", "answer"), ("# ", "code")):
        if first.startswith(prefix) and first[len(prefix):].startswith("Part "):
            return f"the {first[len(prefix):].split(':')[0]} {kind} cell"
    for cell in reversed(nb.cells[:index]):
        if cell.cell_type == "markdown" and cell.source.startswith("## "):
            return f"the cell under {cell.source.splitlines()[0][3:]} that starts `{first}`"
    return f"cell {index + 1}"


def order_note(nb):
    """Say so if the saved notebook's cells were run out of order."""
    ran = [(i, c.execution_count) for i, c in enumerate(nb.cells)
           if c.cell_type == "code" and c.get("execution_count")]
    for (i, a), (j, b) in zip(ran, ran[1:]):
        if b < a:
            return (f"NOTE: in your saved notebook, {_label(nb, i)} was last run after {_label(nb, j)}, which is below it. "
                    "The checker runs every cell from the top, so if a result here differs from what you see, "
                    "click Restart, then Run All, in the notebook's toolbar and look again.")
    return None


def _find(nb, cell_id, where):
    for i, c in enumerate(nb.cells):
        if c.cell_type == "code" and c.get("id") == cell_id:
            return i
    for i, c in enumerate(nb.cells):  # a copied or re-made cell gets a new id
        if c.cell_type == "code" and c.source.lstrip().startswith(f"# {where}:"):
            return i
    return None


GRAB = '''import numpy as _np
_ad101_probes = {}
def _ad101_grab(key, names):
    out = {}
    for n in names:
        if n in globals():
            v = globals()[n]
            if v is None:
                out[n] = None
                continue
            try:
                out[n] = _np.asarray(v, dtype=float).tolist()
            except Exception:
                out[n] = repr(v)
    _ad101_probes[key] = out
'''


def run(path):
    import nbformat
    from nbclient import NotebookClient

    nb = nbformat.read(path, as_version=4)
    note = order_note(nb)
    blank = sum(1 for c in nb.cells if c.cell_type == "markdown" and c.source.strip() == PLACEHOLDER)

    # In the checker's copy only: after each code cell it checks, capture what that cell made.
    found = {}
    for kind, cell_id, where, names, _hint in [s for s in SPEC if s[0] == "code"]:
        i = _find(nb, cell_id, where)
        if i is not None:
            nb.cells[i].metadata["ad101_check"] = cell_id
            nb.cells.insert(i + 1, nbformat.v4.new_code_cell(f"_ad101_grab({cell_id!r}, {names!r})"))
    nb.cells.insert(0, nbformat.v4.new_code_cell(GRAB))
    nb.cells.append(nbformat.v4.new_code_cell(
        "import json as _json\n"
        f"_ad101_grab('answers', {ANSWER_NAMES!r})\n"
        f"print({MARK!r} + _json.dumps(_ad101_probes))\n"))

    os.environ[GUARD] = "1"
    client = NotebookClient(nb, timeout=180, kernel_name="python3", allow_errors=True,
                            resources={"metadata": {"path": str(Path(path).resolve().parent)}})
    client.execute(stderr=subprocess.DEVNULL)

    errors, failed_cells = [], set()
    for i, cell in enumerate(nb.cells[1:-1], start=1):
        for out in cell.get("outputs", []):
            if out.output_type == "error":
                if cell.metadata.get("ad101_check"):
                    failed_cells.add(cell.metadata["ad101_check"])
                label = _label(nb, i)
                label = label[0].upper() + label[1:]
                if out.ename == "BlankError":
                    errors.append(f"{label}: {out.evalue.split('  Replace each')[0]}")
                else:
                    errors.append(f"{label}: {out.ename}: {out.evalue}")
        if cell.metadata.get("ad101_check"):
            found[cell.metadata["ad101_check"]] = True
    probes = {}
    for out in nb.cells[-1].get("outputs", []):
        text = out.get("text", "")
        if MARK in text:
            probes = json.loads(text.split(MARK, 1)[1])
    return probes, found, failed_cells, errors, note, blank


# ---------------------------------------------------------------------------
# Grading
# ---------------------------------------------------------------------------


def _number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _fmt(x):
    return f"{x:g}" if _number(x) else str(x)


def grade(probes, found, failed_cells, attempts):
    """Yield (status, name, where, message) for every check, in the notebook's order."""
    answers = probes.get("answers", {})

    def with_hint(key, msg, hint):
        return msg + (f" Hint: {hint}" if attempts.get(key, 0) >= 1 else "")

    for item in SPEC:
        kind = item[0]
        if kind == "code":
            _, cell_id, where, _names, hint = item
            key = f"code:{cell_id}"
            if not found.get(cell_id):
                yield "FAIL", key, where, f"can't find the code cell that starts `# {where}:`. Check that its first line is still that comment."
            elif cell_id in failed_cells:
                yield "FAIL", key, where, "stopped with an error (see above), so its results can't be checked yet."
            else:
                problem = CODE_CHECKS[cell_id](probes.get(cell_id, {}))
                yield ("PASS", key, where, "your code gives the right result") if problem is None else \
                      ("FAIL", key, where, with_hint(key, problem, hint))
        elif kind == "measure":
            _, name, where, expected, tol, look, hint = item
            got = answers.get(name, "missing")
            if got == "missing":
                yield "FAIL", name, where, "isn't defined. Its answer cell may be deleted, or not run."
            elif got is None:
                yield "EMPTY", name, where, f"is still None. Measure it and put the number in the {where} answer cell."
            elif not _number(got):
                yield "FAIL", name, where, f"is {got}, not a number. Write just the number, without the unit."
            elif abs(got - expected) <= tol + 1e-9:
                yield "PASS", name, where, _fmt(got)
            else:
                yield "FAIL", name, where, with_hint(name, f"is {_fmt(got)}. {look}", hint)
        elif kind == "predict":
            _, name, where, count = item
            got = answers.get(name, "missing")
            values = got if isinstance(got, list) else [got]
            if got == "missing":
                yield "FAIL", name, where, "isn't defined. Its answer cell may be deleted, or not run."
            elif len(values) != count or not all(_number(v) for v in values):
                what = f"{count} numbers" if count > 1 else "a number"
                yield "EMPTY", name, where, f"needs {what}. Write your prediction in the {where} answer cell. Any number counts."
            else:
                yield "PASS", name, where, f"{_fmt(got)} (a prediction, so it isn't marked)"
        elif kind == "own":
            yield from grade_own(item[1], answers, probes.get("measure-sine", {}), "measure-sine" in failed_cells)


def grade_own(where, answers, p, cell_failed):
    a, f = p.get("A"), p.get("f")
    if cell_failed or not (_number(a) and _number(f)):
        yield "FAIL", "my_T_ms", where, "needs the step 4 cell to run without an error first."
        return
    if (a, f) == (1.5, 220.0):
        yield "EMPTY", "A, f", where, "are still 1.5 and 220. Change them in the step 4 cell to values of your own."
        return
    if a <= 0 or f <= 0:
        yield "FAIL", "A, f", where, "pick a positive amplitude and frequency."
        return
    t = np.arange(0, 0.05, 1 / 10_000)
    v = a * np.sin(2 * np.pi * f * t)
    formula = {"my_T_ms": (1000.0 / f, "T = 1/f"), "my_pkpk_V": (2.0 * a, "pk-pk = 2A"),
               "my_rms_V": (a / math.sqrt(2.0), "RMS = A/√2")}
    printed = {"my_T_ms": 1000.0 / f, "my_pkpk_V": float(v.max() - v.min()), "my_rms_V": float(np.sqrt(np.mean(v**2)))}
    yield "PASS", "A, f", where, f"your values: A = {_fmt(a)} V, f = {_fmt(f)} Hz"
    for name, (value, text) in formula.items():
        g = answers.get(name, "missing")
        tol = max(0.01 * abs(value), 0.005 if name == "my_rms_V" else 0.01)
        if g == "missing":
            yield "FAIL", name, where, "isn't defined. Its answer cell may be deleted, or not run."
        elif g is None:
            yield "EMPTY", name, where, "is still None. Predict it from the formula before you re-run the step 4 cell."
        elif not _number(g):
            yield "FAIL", name, where, f"is {g}, not a number."
        elif abs(g - value) <= tol:
            extra = ""
            if abs(printed[name] - value) > tol:
                extra = "  (The cell prints a different value here. The question at the end of step 5 asks why.)"
            yield "PASS", name, where, _fmt(g) + extra
        else:
            yield "FAIL", name, where, (f"is {_fmt(g)}. Work it out again with {text} for A = {_fmt(a)} V "
                                        f"and f = {_fmt(f)} Hz, and check the unit.")


def _load_attempts():
    try:
        return json.loads(ATTEMPTS.read_text())
    except (OSError, ValueError):
        return {}


def _save_attempts(attempts):
    try:
        ATTEMPTS.parent.mkdir(parents=True, exist_ok=True)
        ATTEMPTS.write_text(json.dumps(attempts, indent=1) + "\n")
    except OSError:
        pass


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check your Lab 01 notebook")
    parser.add_argument("notebook", nargs="?", type=Path, default=LAB / "lab-01.ipynb",
                        help="the notebook to check (default: lab-01.ipynb in the lab folder)")
    args = parser.parse_args(argv)

    if os.environ.get(GUARD):
        print("(The checker is running this notebook, so this cell does nothing.)")
        return 0
    if not args.notebook.is_file():
        print(f"Can't find {args.notebook}. Run this from the lab folder, or give the notebook's path.")
        return 2

    print(f"Checking {args.notebook.name}: running a copy of the saved file from the top in a fresh kernel.")
    print("Your notebook isn't changed. This takes about 10 seconds.\n")
    probes, found, failed_cells, errors, note, blank = run(args.notebook)

    if note:
        print(note + "\n")
    for e in errors:
        print(f"ERROR  {e}")
    if errors:
        print()

    attempts = _load_attempts()
    rows = list(grade(probes, found, failed_cells, attempts))
    for status, name, where, msg in rows:
        print(f"{status:5}  {where:14}  {name:20}  {msg}")
        if status == "FAIL":
            attempts[name] = attempts.get(name, 0) + 1
        elif status == "PASS":
            attempts.pop(name, None)
    _save_attempts(attempts)

    counts = {s: sum(1 for r in rows if r[0] == s) for s in ("PASS", "FAIL", "EMPTY")}
    print()
    if blank:
        print(f"Written answers: {blank} still say \"Write your answer here.\" "
              "They aren't marked, but write them before you finish.")
    ok = counts["FAIL"] == 0 and counts["EMPTY"] == 0 and not errors
    print(f"Result: {'PASS' if ok else 'FAIL'} ({counts['PASS']} passed, {counts['FAIL']} failed, "
          f"{counts['EMPTY']} still empty)")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
