"""Lab 04 explorers F12, F13, F14 and F15 for the notebook, lab-04.ipynb.

bode_explorer(), bode_point(), square_through_rc() and filter_types() each
show a plot with controls under it, built from the parts in
labs/common/explorers.py. The curves and readouts come from common.adsig, as
in explore.py (the same explorers in their own windows), with the same slider
ranges, starting values and readout text.
"""

from __future__ import annotations

import _path  # noqa: F401  (adds labs/ to sys.path)

import numpy as np
from IPython.display import display

from common.adsig import (  # noqa: E402
    COLORS,
    apply_rc_lowpass,
    house_style,
    rc_cutoff,
    rc_response,
    sine,
    spectrum,
    square,
    time_axis,
    to_db,
)
from common.explorers import connect, new_figure, readout_box, slider, stack  # noqa: E402

F = np.logspace(1, 5, 500)  # F12 and F15: 10 Hz to 100 kHz
F13_F = np.logspace(1, 5, 400)
R0, C0_NF = 1_000.0, 100.0  # F12, F13 and F15 start at 1 kΩ and 100 nF

F14_FS = 500_000.0  # fast enough that the filtered square barely rings, even at C = 10 nF
F14_T = time_axis(0.04, F14_FS)  # 40 ms, eight periods of the 200 Hz square
F14_F0 = 200.0
F14_R = 1_000.0
F14_IN = square(F14_T, amplitude=1.0, frequency=F14_F0)
HARMONICS = np.arange(1, 10, 2)  # 1, 3, 5, 7 and 9


# ---------------------------------------------------------------------------
# Curves and readouts (check.py uses these too)
# ---------------------------------------------------------------------------


def lowpass_at(f, R=R0, c_nF=C0_NF):
    """The RC low-pass's magnitude (dB) and phase (°) at one frequency f (Hz)."""
    mag, phase = rc_response(np.array([float(f)]), R, c_nF * 1e-9, "lowpass")
    return float(to_db(mag)[0]), float(phase[0])


def f12_values(R=R0, c_nF=C0_NF):
    """F12's curves for one R (Ω) and C (nF): magnitude, phase, cutoff and asymptote."""
    C = c_nF * 1e-9
    mag, phase = rc_response(F, R, C, "lowpass")
    fc = rc_cutoff(R, C)
    asym_f = np.array([fc, F[-1]])
    return {
        "mag_db": to_db(mag),
        "phase_deg": phase,
        "fc": fc,
        "asym_f": asym_f,
        "asym_db": np.array([0.0, -20.0 * np.log10(asym_f[1] / fc)]),
    }


def f12_text(values):
    return f"fc = {values['fc']:.0f} Hz   (= 1/(2πRC))"


def f13_values(log_f=3.2):
    """F13 with the slider at log_f: the marker's frequency, |H|, phase, and the two sines."""
    f_mark = 10.0**log_f
    m, p = rc_response(np.array([f_mark]), R0, C0_NF * 1e-9, "lowpass")
    gain, phase = float(m[0]), float(p[0])
    duration = min(0.02, 8.0 / f_mark)  # eight periods, or 20 ms at low frequencies
    t = time_axis(duration, max(50.0 * f_mark, 5_000.0))
    return {
        "f": f_mark,
        "gain": gain,
        "gain_db": float(to_db(np.array([gain]))[0]),
        "phase_deg": phase,
        "duration": duration,
        "t": t,
        "input": sine(t, 1.0, f_mark),
        "output": sine(t, gain, f_mark, phase_deg=phase),
    }


def f13_text(values):
    return (
        f"f = {values['f']:.0f} Hz\n"
        f"|H| = {values['gain']:.3f} ({values['gain_db']:.1f} dB)   phase = {values['phase_deg']:.0f}°"
    )


def harmonic_amplitudes(x):
    """The heights of F14's stems: x's spectrum at 200 Hz times 1, 3, 5, 7 and 9."""
    freqs, mag = spectrum(x, F14_FS)
    return np.array([mag[int(np.argmin(np.abs(freqs - n * F14_F0)))] for n in HARMONICS])


def f14_values(c_nF=200.0):
    """F14 with C at c_nF: the filtered square, the cutoff, and the stems in and out."""
    C = c_nF * 1e-9
    y = apply_rc_lowpass(F14_IN, F14_FS, F14_R, C)
    return {
        "output": y,
        "fc": rc_cutoff(F14_R, C),
        "in_amps": harmonic_amplitudes(F14_IN),
        "out_amps": harmonic_amplitudes(y),
    }


def f14_text(values):
    return f"fc = {values['fc']:.0f} Hz"


def f15_values(R=R0, c_nF=C0_NF):
    """F15's three curves in dB for one R (Ω) and C (nF), and the cutoff."""
    C = c_nF * 1e-9
    curves = {kind: to_db(rc_response(F, R, C, kind)[0]) for kind in ("lowpass", "highpass", "bandpass")}
    return {"curves": curves, "fc": rc_cutoff(R, C)}


# ---------------------------------------------------------------------------
# Widgets
# ---------------------------------------------------------------------------


def _r_and_c_sliders():
    return (
        slider("R (Ω)", 100.0, 10_000.0, R0, 100.0, ".0f"),
        slider("C (nF)", 10.0, 500.0, C0_NF, 5.0, ".0f"),
    )


def _bottom_left(box):
    """Move a readout box from the top-left corner of its axes to the bottom-left."""
    box.set_position((0.02, 0.05))
    box.set_verticalalignment("bottom")
    return box


def build_f12():
    """F12, the Bode explorer. Returns (widget, figure, sliders)."""
    fig = new_figure((8, 5))
    gs = fig.add_gridspec(2, 1, height_ratios=(3, 2), hspace=0.08)
    ax_m = fig.add_subplot(gs[0])
    ax_p = fig.add_subplot(gs[1], sharex=ax_m)
    for ax in (ax_m, ax_p):
        house_style(ax)
    v = f12_values()
    (lm,) = ax_m.semilogx(F, v["mag_db"], color=COLORS["signal"], lw=2.0)
    (lp,) = ax_p.semilogx(F, v["phase_deg"], color=COLORS["signal2"], lw=1.8)
    fc_m = ax_m.axvline(v["fc"], color=COLORS["marker"], ls="--", lw=1.2)
    fc_p = ax_p.axvline(v["fc"], color=COLORS["marker"], ls="--", lw=1.2)
    ax_m.axhline(-3, color=COLORS["ref"], ls=":", lw=1.0, alpha=0.8)
    ax_p.axhline(-45, color=COLORS["ref"], ls=":", lw=1.0, alpha=0.8)
    (asym,) = ax_m.semilogx(v["asym_f"], v["asym_db"], color=COLORS["ref"], ls="--", lw=1.0, alpha=0.7)
    ax_m.set_xlim(F[0], F[-1])
    ax_m.set_ylim(-60, 5)
    ax_m.set_ylabel("Magnitude (dB)")
    ax_m.set_title("F12 — Bode explorer (RC low-pass)")
    ax_m.tick_params(labelbottom=False)
    ax_p.set_ylim(-95, 5)
    ax_p.set_ylabel("Phase (°)")
    ax_p.set_xlabel("Frequency (Hz)")
    fig.subplots_adjust(left=0.135, right=0.97, bottom=0.1, top=0.94)
    readout = _bottom_left(readout_box(ax_m))

    s_r, s_c = _r_and_c_sliders()

    def update(_=None):
        v = f12_values(s_r.value, s_c.value)
        lm.set_ydata(v["mag_db"])
        lp.set_ydata(v["phase_deg"])
        fc_m.set_xdata([v["fc"], v["fc"]])
        fc_p.set_xdata([v["fc"], v["fc"]])
        asym.set_data(v["asym_f"], v["asym_db"])
        readout.set_text(f12_text(v))
        fig.canvas.draw_idle()

    sliders = [s_r, s_c]
    connect(update, *sliders)
    return stack(fig, *sliders), fig, sliders


def build_f13():
    """F13, one Bode point as two sines in time. Returns (widget, figure, sliders)."""
    fig = new_figure((9, 3.8))
    ax_b = fig.add_subplot(1, 2, 1)
    ax_t = fig.add_subplot(1, 2, 2)
    for ax in (ax_b, ax_t):
        house_style(ax)
    mag, _ = rc_response(F13_F, R0, C0_NF * 1e-9, "lowpass")
    ax_b.semilogx(F13_F, to_db(mag), color=COLORS["signal"], lw=2.0)
    ax_b.axhline(-3, color=COLORS["ref"], ls=":", alpha=0.7)
    marker = ax_b.axvline(1585.0, color=COLORS["marker"], lw=1.5)
    ax_b.set_xlim(F13_F[0], F13_F[-1])
    ax_b.set_ylim(-60, 5)
    ax_b.set_xlabel("Frequency (Hz)")
    ax_b.set_ylabel("Magnitude (dB)")
    ax_b.set_title("F13 — Bode magnitude, with the marker")
    readout = _bottom_left(readout_box(ax_b))

    (lin,) = ax_t.plot([], [], color=COLORS["ref"], lw=1.2, label="input")
    (lout,) = ax_t.plot([], [], color=COLORS["signal"], lw=1.8, label="output")
    ax_t.set_ylim(-1.4, 1.4)
    ax_t.set_xlabel("Time (ms)")
    ax_t.set_ylabel("Voltage (V)")
    ax_t.set_title("The sines in and out at the marker")
    ax_t.legend(loc="upper right", fontsize=7, ncols=2)
    fig.subplots_adjust(left=0.12, right=0.98, bottom=0.15, top=0.9, wspace=0.3)

    s_f = slider("log10(f)", 1.5, 4.5, 3.2, 0.02)

    def update(_=None):
        v = f13_values(s_f.value)
        marker.set_xdata([v["f"], v["f"]])
        lin.set_data(v["t"] * 1e3, v["input"])
        lout.set_data(v["t"] * 1e3, v["output"])
        ax_t.set_xlim(0, v["duration"] * 1e3)
        readout.set_text(f13_text(v))
        fig.canvas.draw_idle()

    connect(update, s_f)
    return stack(fig, s_f), fig, [s_f]


def build_f14():
    """F14, a square wave through the RC. Returns (widget, figure, sliders)."""
    fig = new_figure((9, 3.8))
    gs = fig.add_gridspec(1, 2, width_ratios=(2, 1), wspace=0.22)
    ax_t = fig.add_subplot(gs[0])
    ax_s = fig.add_subplot(gs[1])
    for ax in (ax_t, ax_s):
        house_style(ax)
    v = f14_values()
    ax_t.plot(F14_T * 1e3, F14_IN, color=COLORS["ref"], lw=1.0, alpha=0.5, label="input square")
    (lout,) = ax_t.plot(F14_T * 1e3, v["output"], color=COLORS["signal"], lw=1.8, label="filtered")
    ax_t.set_ylim(-1.4, 1.4)
    ax_t.set_xlabel("Time (ms)")
    ax_t.set_ylabel("Voltage (V)")
    ax_t.set_title("F14 — Square wave through RC")
    ax_t.legend(loc="upper right", fontsize=7, ncols=2)
    readout = readout_box(ax_t)
    fig.subplots_adjust(left=0.12, right=0.98, bottom=0.15, top=0.9)

    s_c = slider("C (nF)", 10.0, 800.0, 200.0, 10.0, ".0f")

    def update(_=None):
        v = f14_values(s_c.value)
        lout.set_ydata(v["output"])
        ax_s.cla()
        house_style(ax_s)
        ax_s.stem(HARMONICS - 0.15, v["in_amps"], linefmt=COLORS["ref"], markerfmt="o", basefmt=" ", label="in")
        ax_s.stem(HARMONICS + 0.15, v["out_amps"], linefmt=COLORS["signal"], markerfmt="s", basefmt=" ", label="out")
        ax_s.set_xticks(HARMONICS)
        ax_s.set_xlabel("Harmonic number")
        ax_s.set_ylabel("Amplitude (V)")
        ax_s.set_title("Harmonics")
        ax_s.set_ylim(0, 1.4)
        ax_s.legend(loc="upper right", fontsize=7)
        readout.set_text(f14_text(v))
        fig.canvas.draw_idle()

    connect(update, s_c)
    return stack(fig, s_c), fig, [s_c]


def build_f15():
    """F15, low-pass, high-pass and band-pass together. Returns (widget, figure, sliders)."""
    fig = new_figure((8, 3.8))
    ax = fig.add_subplot()
    house_style(ax)
    v = f15_values()
    lines = {}
    for kind, color, label in (
        ("lowpass", COLORS["signal"], "low-pass"),
        ("highpass", COLORS["signal2"], "high-pass"),
        ("bandpass", COLORS["sum"], "band-pass"),
    ):
        (lines[kind],) = ax.semilogx(F, v["curves"][kind], color=color, lw=2.0, label=label)
    fc_line = ax.axvline(v["fc"], color=COLORS["marker"], ls="--", lw=1.2)
    ax.axhline(-3, color=COLORS["ref"], ls=":", alpha=0.7)
    ax.set_xlim(F[0], F[-1])
    ax.set_ylim(-60, 5)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude (dB)")
    ax.set_title("F15 — Filter-type comparison")
    fig.subplots_adjust(left=0.13, right=0.98, bottom=0.14, top=0.9)

    s_r, s_c = _r_and_c_sliders()

    def update(_=None):
        v = f15_values(s_r.value, s_c.value)
        for kind, line in lines.items():
            line.set_ydata(v["curves"][kind])
        fc_line.set_xdata([v["fc"], v["fc"]])
        fc_line.set_label(f"fc={v['fc']:.0f} Hz")
        ax.legend(loc="lower center", fontsize=8)
        fig.canvas.draw_idle()

    sliders = [s_r, s_c]
    connect(update, *sliders)
    return stack(fig, *sliders), fig, sliders


def bode_explorer():
    """Show F12: an RC low-pass's Bode plot, with R and C sliders."""
    display(build_f12()[0])


def bode_point():
    """Show F13: one point on the Bode curve, and what it does to a sine."""
    display(build_f13()[0])


def square_through_rc():
    """Show F14: a 200 Hz square wave through an RC low-pass, and its harmonics."""
    display(build_f14()[0])


def filter_types():
    """Show F15: low-pass, high-pass and band-pass curves around the same cutoff."""
    display(build_f15()[0])
