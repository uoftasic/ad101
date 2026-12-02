"""Lab 01 explorers F1, F2 and F3 for the notebook, lab-01.ipynb.

sine_explorer(), signal_zoo() and two_signal_comparator() each show a plot
with controls next to it, built from the parts in labs/common/explorers.py.
The signals and readouts come from common.adsig, as in explore.py (the same
explorers in their own windows), with the same slider ranges, starting
values and readout text.
"""

from __future__ import annotations

import _path  # noqa: F401  (adds labs/ to sys.path)

import ipywidgets as widgets
from IPython.display import display

from common.adsig import (  # noqa: E402
    COLORS,
    noise,
    peak_to_peak,
    pulse_train,
    rms,
    sine,
    square,
    time_axis,
    triangle,
)
from common.explorers import connect, plot, readout_box, slider, stack  # noqa: E402

FS = 10_000.0
T = time_axis(0.05, FS)  # 50 ms at 10,000 samples per second, as in explore.py


# ---------------------------------------------------------------------------
# Traces and readouts (check.py uses f1_values, f2_wave and f3_values too)
# ---------------------------------------------------------------------------


def f1_values(amplitude=1.0, frequency=100.0, phase_deg=0.0, dc=0.0):
    """F1's trace and readout numbers for one set of slider values."""
    y = sine(T, amplitude, frequency, phase_deg, dc)
    return {
        "y": y,
        "period_ms": 1000.0 / frequency,
        "pk_pk": peak_to_peak(y),
        "rms": rms(y),
    }


def f1_text(values, frequency):
    return (
        f"T = {values['period_ms']:.2f} ms   f = {frequency:.0f} Hz\n"
        f"pk-pk = {values['pk_pk']:.2f} V   RMS = {values['rms']:.3f} V"
    )


def f2_wave(kind, amplitude=1.0, duty=0.25):
    """F2's trace: every shape at 100 Hz, as in explore.py."""
    if kind == "sine":
        return sine(T, amplitude=amplitude, frequency=100.0)
    if kind == "square":
        return square(T, amplitude=amplitude, frequency=100.0, duty=0.5)
    if kind == "triangle":
        return triangle(T, amplitude=amplitude, frequency=100.0)
    if kind == "pulse":
        return pulse_train(T, amplitude=amplitude, frequency=100.0, duty=duty)
    return noise(T, amplitude=amplitude, seed=42)


def f3_values(phase_deg=60.0, frequency=100.0):
    """F3's two traces, their sum and the delay between them."""
    y1 = sine(T, 1.0, frequency, 0.0)
    y2 = sine(T, 1.0, frequency, phase_deg)
    return {
        "a": y1,
        "b": y2,
        "sum": y1 + y2,
        "delay_ms": (phase_deg / 360.0) * (1000.0 / frequency),
        "period_ms": 1000.0 / frequency,
    }


def f3_text(values, phase_deg, frequency):
    return (
        f"Δφ = {phase_deg:.0f}°   delay = {values['delay_ms']:.3f} ms\n"
        f"(at {frequency:.0f} Hz, one period = {values['period_ms']:.2f} ms)"
    )


# ---------------------------------------------------------------------------
# Widgets
# ---------------------------------------------------------------------------


def build_f1():
    """F1, the sine explorer. Returns (widget, figure, sliders)."""
    fig, ax = plot("F1 — Sine explorer", (-3.5, 3.5))
    v = f1_values()
    (line,) = ax.plot(T * 1e3, v["y"], color=COLORS["signal"], lw=1.8)
    period_line = ax.axvline(10.0, color=COLORS["marker"], ls="--", lw=1.2, alpha=0.8)
    readout = readout_box(ax)

    s_a = slider("Amplitude", 0.1, 3.0, 1.0, 0.05)
    s_f = slider("Freq (Hz)", 20.0, 400.0, 100.0, 5.0, ".0f")
    s_p = slider("Phase (°)", 0.0, 360.0, 0.0, 5.0, ".0f")
    s_d = slider("DC offset", -1.5, 1.5, 0.0, 0.05)

    def update(_=None):
        v = f1_values(s_a.value, s_f.value, s_p.value, s_d.value)
        line.set_ydata(v["y"])
        period_line.set_xdata([v["period_ms"], v["period_ms"]])
        readout.set_text(f1_text(v, s_f.value))
        fig.canvas.draw_idle()

    sliders = [s_a, s_f, s_p, s_d]
    connect(update, *sliders)
    return stack(fig, *sliders), fig, sliders


def build_f2():
    """F2, the signal zoo. Returns (widget, figure, controls)."""
    fig, ax = plot("F2 — Signal zoo", (-2.5, 2.5))
    (line,) = ax.plot(T * 1e3, f2_wave("sine"), color=COLORS["signal"], lw=1.6)

    shape = widgets.RadioButtons(
        options=["sine", "square", "triangle", "pulse", "noise"],
        value="sine",
        layout=widgets.Layout(width="110px"),
    )
    s_duty = slider("Duty", 0.05, 0.95, 0.25, 0.05)
    s_amp = slider("Amplitude", 0.2, 2.0, 1.0, 0.1, ".1f")

    def update(_=None):
        line.set_ydata(f2_wave(shape.value, s_amp.value, s_duty.value))
        fig.canvas.draw_idle()

    controls = [shape, s_duty, s_amp]
    connect(update, *controls)
    return (
        widgets.HBox([shape, stack(fig, s_duty, s_amp)]),
        fig,
        controls,
    )


def build_f3():
    """F3, the two-signal comparator. Returns (widget, figure, sliders)."""
    fig, ax = plot("F3 — Two-signal comparator (phase = delay)", (-3.0, 3.0))
    v = f3_values()
    (l1,) = ax.plot(T * 1e3, v["a"], color=COLORS["signal"], lw=1.4, label="signal A", alpha=0.85)
    (l2,) = ax.plot(T * 1e3, v["b"], color=COLORS["signal2"], lw=1.4, label="signal B", alpha=0.85)
    (ls,) = ax.plot(T * 1e3, v["sum"], color=COLORS["sum"], lw=2.0, label="sum A+B")
    ax.legend(loc="upper right", fontsize=8)
    readout = readout_box(ax)

    s_ph = slider("Phase Δ (°)", 0.0, 360.0, 60.0, 5.0, ".0f")
    s_f = slider("Freq (Hz)", 40.0, 300.0, 100.0, 5.0, ".0f")

    def update(_=None):
        v = f3_values(s_ph.value, s_f.value)
        l1.set_ydata(v["a"])
        l2.set_ydata(v["b"])
        ls.set_ydata(v["sum"])
        readout.set_text(f3_text(v, s_ph.value, s_f.value))
        fig.canvas.draw_idle()

    sliders = [s_ph, s_f]
    connect(update, *sliders)
    return stack(fig, *sliders), fig, sliders


def sine_explorer():
    """Show F1: amplitude, frequency, phase and DC offset of a sine."""
    display(build_f1()[0])


def signal_zoo():
    """Show F2: sine, square, triangle, pulse and noise."""
    display(build_f2()[0])


def two_signal_comparator():
    """Show F3: two sines, their sum, and phase as a time delay."""
    display(build_f3()[0])
