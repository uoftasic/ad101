"""Lab 02 explorers F4/F5 and F6 for the notebook, lab-02.ipynb.

fourier_assembler() and duty_cycle_spectrum() each show a plot with
controls under it, built from the parts in labs/common/explorers.py. The
signals and readouts come from common.adsig, as in explore.py (the same
explorers in their own windows), with the same slider ranges, starting
values and readout text.
"""

from __future__ import annotations

import _path  # noqa: F401  (adds labs/ to sys.path)

import ipywidgets as widgets
import numpy as np
from IPython.display import display

from common.adsig import COLORS, harmonic_sum, house_style, pulse_train, spectrum, square, time_axis  # noqa: E402
from common.explorers import connect, new_figure, readout_box, slider, stack  # noqa: E402

FS = 10_000.0
T = time_axis(0.05, FS)  # 50 ms at 10,000 samples per second, as in explore.py
F0 = 100.0               # both explorers' fundamental (Hz)

HARMONICS = [1, 3, 5, 7, 9]
AMP_STEP = 0.02
# Each A slider starts at 4/(nπ), rounded to the slider's 0.02 steps, as
# matplotlib's Slider in explore.py rounds it: 1.28, 0.42, 0.26, 0.18, 0.14.
START_AMPS = {n: round(round(4.0 / (n * np.pi) / AMP_STEP) * AMP_STEP, 2) for n in HARMONICS}


# ---------------------------------------------------------------------------
# Traces and readouts (check.py uses f4_values and f6_values too)
# ---------------------------------------------------------------------------


def f4_values(on=HARMONICS, amps=None):
    """F4's sum and F5's stems, with the harmonics in `on` ticked.

    amps maps each harmonic n to its A slider's value; it defaults to the
    starting values.
    """
    amps = START_AMPS if amps is None else amps
    ns = [n for n in HARMONICS if n in on]
    heights = [amps[n] for n in ns]
    y = harmonic_sum(T, F0, ns, heights) if ns else np.zeros_like(T)
    return {"y": y, "ns": ns, "amps": heights}


def f6_values(duty=0.5):
    """F6's pulse train, the heights of its harmonics 0 to 10, and its readout text."""
    # The slider can send 0.7500000000000001 for 0.75, which would add a
    # sample to every pulse.
    duty = round(float(duty), 2)
    y = pulse_train(T, amplitude=1.0, frequency=F0, duty=duty)
    freqs, mag = spectrum(y, FS)
    n = np.arange(0, 11)
    heights = np.array([mag[int(np.argmin(np.abs(freqs - k * F0)))] for k in n])
    tip = "even harmonics GONE (50% duty)" if abs(duty - 0.5) < 0.01 else "even harmonics PRESENT"
    return {"y": y, "n": n, "amps": heights, "text": f"duty = {duty:.0%}   →   {tip}"}


# ---------------------------------------------------------------------------
# Widgets
# ---------------------------------------------------------------------------


def _two_axes(figsize):
    """A figure with a time plot on the left and a spectrum on the right."""
    fig = new_figure(figsize)
    ax_t, ax_s = fig.subplots(1, 2, gridspec_kw={"width_ratios": [2, 1]})
    house_style(ax_t)
    house_style(ax_s)
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.15, top=0.9, wspace=0.25)
    return fig, ax_t, ax_s


def _stems(ax, n, heights):
    return ax.stem(n, heights, linefmt=COLORS["spectrum"], markerfmt="o", basefmt=" ")


def build_f4():
    """F4/F5, the Fourier assembler and its spectrum. Returns (widget, figure, controls)."""
    fig, ax_t, ax_s = _two_axes((8, 3.6))
    ax_t.plot(T * 1e3, square(T, amplitude=1.0, frequency=F0), color=COLORS["ref"], lw=1.0, alpha=0.55,
              label="ideal square")
    (l_sum,) = ax_t.plot(T * 1e3, f4_values()["y"], color=COLORS["signal"], lw=1.8, label="sum")
    ax_t.set_xlabel("Time (ms)")
    ax_t.set_ylabel("Voltage (V)")
    ax_t.set_title("F4 — Fourier assembler")
    ax_t.set_ylim(-1.6, 1.6)
    ax_t.legend(loc="upper right", fontsize=7)

    n_guide = np.arange(1, 10)
    ax_s.plot(n_guide, 4.0 / (n_guide * np.pi), color=COLORS["marker"], ls="--", lw=1.0, alpha=0.7, label="4/(nπ)")
    ax_s.legend(fontsize=7)
    ax_s.set_xlabel("Harmonic #")
    ax_s.set_ylabel("Amplitude")
    ax_s.set_title("F5 — Spectrum")
    ax_s.set_xlim(0, 10)
    ax_s.set_ylim(0, 1.5)
    stems = [_stems(ax_s, HARMONICS, [START_AMPS[n] for n in HARMONICS])]

    ticks = {n: widgets.Checkbox(value=True, description=f"n={n}", indent=False,
                                 layout=widgets.Layout(width="70px")) for n in HARMONICS}
    amps = {n: slider(f"A{n}", 0.0, 1.5, START_AMPS[n], AMP_STEP) for n in HARMONICS}

    def update(_=None):
        v = f4_values([n for n in HARMONICS if ticks[n].value], {n: amps[n].value for n in HARMONICS})
        l_sum.set_ydata(v["y"])
        stems[0].remove()
        stems[0] = _stems(ax_s, v["ns"] or [0], v["amps"] or [0.0])
        stems[0].markerline.set_visible(bool(v["ns"]))
        fig.canvas.draw_idle()

    controls = [*ticks.values(), *amps.values()]
    connect(update, *controls)
    rows = [widgets.HBox([ticks[n], amps[n]]) for n in HARMONICS]
    return stack(fig, *rows), fig, controls


def build_f6():
    """F6, the duty cycle and the spectrum. Returns (widget, figure, sliders)."""
    fig, ax_t, ax_s = _two_axes((8, 3.6))
    v = f6_values()
    (line,) = ax_t.plot(T * 1e3, v["y"], color=COLORS["signal"], lw=1.6)
    ax_t.set_xlabel("Time (ms)")
    ax_t.set_ylabel("Voltage (V)")
    ax_t.set_title("F6 — Pulse train (duty cycle)")
    ax_t.set_ylim(-0.2, 1.4)
    readout = readout_box(ax_t)

    ax_s.set_xlabel("Harmonic #")
    ax_s.set_ylabel("Amplitude")
    ax_s.set_title("Spectrum")
    ax_s.set_xlim(-0.5, 10.5)
    ax_s.set_ylim(0, 1.1)
    ax_s.set_xticks(range(0, 11))
    stems = [_stems(ax_s, v["n"], v["amps"])]

    s_duty = slider("Duty", 0.05, 0.95, 0.50, 0.05)

    def update(_=None):
        v = f6_values(s_duty.value)
        line.set_ydata(v["y"])
        stems[0].remove()
        stems[0] = _stems(ax_s, v["n"], v["amps"])
        readout.set_text(v["text"])
        fig.canvas.draw_idle()

    connect(update, s_duty)
    return stack(fig, s_duty), fig, [s_duty]


def fourier_assembler():
    """Show F4/F5: odd harmonics added up into a square wave, and their spectrum."""
    display(build_f4()[0])


def duty_cycle_spectrum():
    """Show F6: a pulse train, and how its duty cycle changes its spectrum."""
    display(build_f6()[0])
