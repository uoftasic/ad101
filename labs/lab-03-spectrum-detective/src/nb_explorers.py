"""Lab 03 explorers F7 to F11 for the notebook, lab-03.ipynb.

twin_panel(), hidden_tone_hunt(), distortion_meter(), aliasing_explorer()
and leakage_explorer() each show a plot with controls next to it, built
from the parts in labs/common/explorers.py. The signals and readouts come
from common.adsig, as in explore.py (the same explorers in their own
windows), with the same control ranges, starting values and readout text.
hidden_signal() gives the Part 2, step 3 cell F8's samples.

explore.py and export_figures.py take recipe() and F8's hidden tone from
here, so that the three files can't disagree about them.
"""

from __future__ import annotations

import _path  # noqa: F401  (adds labs/ to sys.path)

import ipywidgets as widgets
import numpy as np
from IPython.display import display

from common.adsig import (  # noqa: E402
    COLORS,
    house_style,
    noise,
    sine,
    soft_clip,
    spectrum,
    square,
    thd,
    time_axis,
    to_db,
)
from common.explorers import connect, new_figure, readout_box, slider, stack  # noqa: E402

FS = 10_000.0
T = time_axis(0.1, FS)  # 100 ms at 10,000 samples per second, as in explore.py

# F8's tone. Students find it in the spectrum, and check.py checks their reading.
HIDDEN_TONE_HZ = 237.0
HIDDEN_AMP = 0.15
HIDDEN_SEED = 7
F8_NOISE = 1.2  # Noise amp's starting value

RECIPES = ("pure tone", "two tones", "tone + noise", "AM", "square")

F9_F0 = 100.0
F11_TONE = 200.0


def _readout_below(fig):
    """An empty text box centred under the plots, for a readout too long to sit on them."""
    return fig.text(
        0.5,
        0.03,
        "",
        ha="center",
        fontsize=9,
        family="monospace",
        bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.8),
    )


# ---------------------------------------------------------------------------
# Signals, spectra and readouts (check.py uses these too)
# ---------------------------------------------------------------------------


def recipe(name: str, t: np.ndarray, fs: float) -> np.ndarray:
    """One of F7's five test signals."""
    if name == "pure tone":
        return sine(t, amplitude=1.0, frequency=200.0)
    if name == "two tones":
        return sine(t, 1.0, 150.0) + 0.6 * sine(t, 1.0, 350.0)
    if name == "tone + noise":
        return sine(t, 0.5, 200.0) + noise(t, amplitude=1.5, seed=42)
    if name == "AM":
        carrier = sine(t, 1.0, 500.0)
        envelope = 1.0 + 0.5 * sine(t, 1.0, 40.0)
        return envelope * carrier
    if name == "square":
        return square(t, amplitude=1.0, frequency=100.0)
    raise ValueError(name)


def f7_values(name="pure tone", db=True):
    """F7's trace and spectrum for one signal: magnitude in dB, or linear."""
    y = recipe(name, T, FS)
    freqs, mag = spectrum(y, FS)
    return {"y": y, "freqs": freqs, "mag": to_db(mag) if db else mag}


def hidden_signal(seconds=0.1, noise_amp=F8_NOISE):
    """F8's signal: the hidden tone under noise, `seconds` long, at 10,000 samples per second."""
    t = time_axis(seconds, FS)
    return HIDDEN_AMP * sine(t, 1.0, HIDDEN_TONE_HZ) + noise(t, amplitude=noise_amp, seed=HIDDEN_SEED)


def f8_values(noise_amp=F8_NOISE):
    """F8's trace and its spectrum in dB."""
    y = hidden_signal(0.1, noise_amp)
    freqs, mag = spectrum(y, FS)
    return {"y": y, "freqs": freqs, "db": to_db(mag)}


def f9_values(gain=1.5):
    """F9's clipped sine, its first 8 harmonics and its THD (harmonics 2 to 7)."""
    clean = sine(T, 1.0, F9_F0)
    y = soft_clip(clean, gain=gain)
    freqs, mag = spectrum(y, FS)
    ns = np.arange(1, 9)
    amps = np.array([mag[int(np.argmin(np.abs(freqs - n * F9_F0)))] for n in ns])
    return {"clean": clean, "y": y, "ns": ns, "amps": amps, "thd_pct": 100.0 * thd(y, FS, F9_F0, n_harmonics=7)}


def f9_text(values, gain):
    return f"THD = {values['thd_pct']:.1f}%   (gain = {gain:.1f})"


def f10_values(cycles=5.0, hann=False):
    """F10's spectrum of a 200 Hz tone, `cycles` cycles long, with or without a Hann window."""
    f0 = 200.0
    t = time_axis(cycles / f0, FS)
    x = sine(t, 1.0, f0)
    if hann:
        x = x * np.hanning(len(x))
    freqs, mag = spectrum(x, FS)
    integer = abs(cycles - round(cycles)) < 0.02
    return {
        "freqs": freqs,
        "db": to_db(mag),
        "title": f"F10 — Leakage   cycles={cycles:.1f}  ({'Hann' if hann else 'rectangular'} window)",
        "tip": "clean spike (integer cycles)" if integer else "smeared peak (leakage!)",
    }


def f11_values(fs=1000.0):
    """F11's samples of the 200 Hz tone at sample rate fs, and the frequency they seem to have."""
    n = int(0.04 * fs)
    t_s = np.arange(n) / fs
    samples = sine(t_s, 1.0, F11_TONE)
    nyquist = fs / 2.0
    signed = ((F11_TONE + nyquist) % fs) - nyquist  # folded into -fs/2 to fs/2
    freqs, mag = spectrum(samples, fs)
    return {
        "t_s": t_s,
        "samples": samples,
        "nyquist": nyquist,
        "aliased": abs(signed),
        "signed": signed,
        "ok": fs > 2 * F11_TONE,  # Nyquist: more than twice the tone, not equal to it
        "freqs": freqs,
        "mag": mag,
    }


def f11_text(values, fs):
    status = "OK (fs > 2f)" if values["ok"] else f"ALIASED → appears as {values['aliased']:.0f} Hz"
    return f"tone = {F11_TONE:.0f} Hz   fs = {fs:.0f} Hz   Nyquist = {values['nyquist']:.0f} Hz   {status}"


# ---------------------------------------------------------------------------
# Widgets
# ---------------------------------------------------------------------------


def _long_label(s):
    """Widen a slider's label, so that a name such as Gain (into tanh) isn't cut off."""
    s.style.description_width = "125px"
    return s


def _checkbox(description, value):
    return widgets.Checkbox(value=value, description=description, indent=False,
                            layout=widgets.Layout(width="130px"))


def build_f7():
    """F7, the twin panel. Returns (widget, figure, controls)."""
    fig = new_figure((7.6, 5.2))
    ax_t = fig.add_subplot(2, 1, 1)
    ax_f = fig.add_subplot(2, 1, 2)
    for ax in (ax_t, ax_f):
        house_style(ax)
    ax_t.set_title("F7 — Twin panel: time ↔ frequency")
    ax_t.set_xlabel("Time (ms)")
    ax_t.set_ylabel("Voltage (V)")
    ax_f.set_xlabel("Frequency (Hz)")
    fig.subplots_adjust(left=0.13, right=0.97, bottom=0.1, top=0.93, hspace=0.45)
    v = f7_values()
    (lt,) = ax_t.plot(T * 1e3, v["y"], color=COLORS["signal"], lw=1.2)
    (lf,) = ax_f.plot(v["freqs"], v["mag"], color=COLORS["spectrum"], lw=1.2)

    radio = widgets.RadioButtons(options=list(RECIPES), value="pure tone", layout=widgets.Layout(width="130px"))
    use_db = _checkbox("dB scale", True)
    use_log = _checkbox("log freq", False)

    def update(_=None):
        v = f7_values(radio.value, use_db.value)
        lt.set_ydata(v["y"])
        ax_t.set_ylim(v["y"].min() - 0.2, v["y"].max() + 0.2)
        if use_log.value:
            lf.set_data(np.maximum(v["freqs"], 1.0), v["mag"])
            ax_f.set_xscale("log")
            ax_f.set_xlim(10, FS / 2)
        else:
            lf.set_data(v["freqs"], v["mag"])
            ax_f.set_xscale("linear")
            ax_f.set_xlim(0, 2000)
        if use_db.value:
            ax_f.set_ylabel("Magnitude (dB)")
            ax_f.set_ylim(-80, 5)
        else:
            ax_f.set_ylabel("Magnitude")
            ax_f.set_ylim(0, 1.05 * float(v["mag"].max()))
        fig.canvas.draw_idle()

    controls = [radio, use_db, use_log]
    connect(update, *controls)
    return widgets.HBox([widgets.VBox(controls), fig.canvas]), fig, controls


def build_f8():
    """F8, the hidden-tone hunt. Returns (widget, figure, sliders)."""
    fig = new_figure((8, 5.2))
    ax_t = fig.add_subplot(2, 1, 1)
    ax_f = fig.add_subplot(2, 1, 2)
    for ax in (ax_t, ax_f):
        house_style(ax)
    ax_t.set_title("F8 — Hidden-tone hunt (find the frequency in the spectrum)")
    ax_t.set_xlabel("Time (ms)")
    ax_t.set_ylabel("Voltage (V)")
    ax_f.set_xlabel("Frequency (Hz)")
    ax_f.set_ylabel("Magnitude (dB)")
    ax_f.set_xlim(0, 1000)
    ax_f.set_ylim(-80, 5)
    fig.text(0.5, 0.015, "Tip: look for a narrow peak above the noise floor.", ha="center", fontsize=9)
    fig.subplots_adjust(left=0.13, right=0.97, bottom=0.14, top=0.93, hspace=0.45)
    v = f8_values()
    (lt,) = ax_t.plot(T * 1e3, v["y"], color=COLORS["signal"], lw=0.8)
    (lf,) = ax_f.plot(v["freqs"], v["db"], color=COLORS["spectrum"], lw=1.0)

    s_noise = slider("Noise amp", 0.1, 3.0, F8_NOISE, 0.1, ".1f")

    def update(_=None):
        v = f8_values(s_noise.value)
        lt.set_ydata(v["y"])
        ax_t.set_ylim(v["y"].min() - 0.1, v["y"].max() + 0.1)
        lf.set_ydata(v["db"])
        fig.canvas.draw_idle()

    connect(update, s_noise)
    return stack(fig, s_noise), fig, [s_noise]


def build_f9():
    """F9, the distortion meter. Returns (widget, figure, sliders)."""
    fig = new_figure((8, 3.6))
    ax_t = fig.add_axes([0.12, 0.15, 0.53, 0.75])
    ax_f = fig.add_axes([0.73, 0.15, 0.25, 0.75])
    for ax in (ax_t, ax_f):
        house_style(ax)
    ax_t.set_title("F9 — Distortion & THD")
    ax_t.set_xlabel("Time (ms)")
    ax_t.set_ylabel("Voltage (V)")
    ax_t.set_ylim(-1.5, 1.5)
    ax_f.set_title("Spectrum")
    ax_f.set_xlabel("Harmonic #")
    ax_f.set_ylim(0, 1.4)
    v = f9_values()
    (lt,) = ax_t.plot(T * 1e3, v["y"], color=COLORS["signal"], lw=1.4)
    ax_t.plot(T * 1e3, v["clean"], color=COLORS["ref"], lw=0.8, alpha=0.5, label="input")
    ax_t.legend(fontsize=7, loc="lower right")
    stems = ax_f.stem(v["ns"], v["amps"], linefmt=COLORS["spectrum"], markerfmt="o", basefmt=" ")
    readout = readout_box(ax_t)

    s_g = _long_label(slider("Gain (into tanh)", 0.5, 8.0, 1.5, 0.1, ".1f"))

    def update(_=None):
        v = f9_values(s_g.value)
        lt.set_ydata(v["y"])
        stems.markerline.set_ydata(v["amps"])
        stems.stemlines.set_segments([[(n, 0.0), (n, a)] for n, a in zip(v["ns"], v["amps"])])
        readout.set_text(f9_text(v, s_g.value))
        fig.canvas.draw_idle()

    connect(update, s_g)
    return stack(fig, s_g), fig, [s_g]


def build_f10():
    """F10, spectral leakage. Returns (widget, figure, controls)."""
    fig = new_figure((8, 3.6))
    ax = fig.add_subplot()
    house_style(ax)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude (dB)")
    ax.set_xlim(0, 600)
    ax.set_ylim(-80, 5)
    fig.subplots_adjust(left=0.12, right=0.98, bottom=0.15, top=0.9)
    v = f10_values()
    (line,) = ax.plot(v["freqs"], v["db"], color=COLORS["spectrum"], lw=1.2)
    ax.axvline(200.0, color=COLORS["marker"], ls="--", alpha=0.6, label="200 Hz")
    ax.legend(fontsize=8, loc="upper left")
    tip = ax.text(0.98, 0.95, "", transform=ax.transAxes, ha="right", va="top", fontsize=9,
                  bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.7))

    s_cycles = _long_label(slider("Cycles in window", 3.0, 12.0, 5.0, 0.1, ".1f"))
    hann = _checkbox("Hann window", False)

    def update(_=None):
        v = f10_values(s_cycles.value, hann.value)
        line.set_data(v["freqs"], v["db"])
        ax.set_title(v["title"])
        tip.set_text(v["tip"])
        fig.canvas.draw_idle()

    controls = [s_cycles, hann]
    connect(update, *controls)
    return stack(fig, *controls), fig, controls


def build_f11():
    """F11, sampling and aliasing. Returns (widget, figure, sliders)."""
    fig = new_figure((8, 3.9))
    ax_t = fig.add_axes([0.12, 0.25, 0.53, 0.66])
    ax_s = fig.add_axes([0.73, 0.25, 0.25, 0.66])
    for ax in (ax_t, ax_s):
        house_style(ax)
    t_true = np.linspace(0, 0.04, 4000)
    ax_t.plot(t_true * 1e3, sine(t_true, 1.0, F11_TONE), color=COLORS["ref"], lw=1.0, alpha=0.4, label="true")
    (l_samp,) = ax_t.plot([], [], "o-", color=COLORS["signal"], ms=4, lw=1.2, label="samples")
    (l_recon,) = ax_t.plot([], [], color=COLORS["sum"], lw=1.6, label="apparent")
    ax_t.set_xlim(0, 40)
    ax_t.set_ylim(-1.4, 1.4)
    ax_t.set_xlabel("Time (ms)")
    ax_t.set_ylabel("Voltage (V)")
    ax_t.set_title("F11 — Sampling & aliasing")
    ax_t.legend(fontsize=7, loc="upper right")
    stems = ax_s.stem([0.0], [0.0], linefmt=COLORS["spectrum"], markerfmt=" ", basefmt=" ")
    (l_spec,) = ax_s.plot([], [], color=COLORS["spectrum"], lw=1.0)
    l_tone = ax_s.axvline(F11_TONE, color=COLORS["marker"], ls="--", alpha=0.7)
    ax_s.set_title("Spectrum of samples")
    ax_s.set_xlabel("Hz")
    readout = _readout_below(fig)

    s_fs = _long_label(slider("Sample rate (Hz)", 50.0, 1000.0, 1000.0, 10.0, ".0f"))

    def update(_=None):
        fs = s_fs.value
        v = f11_values(fs)
        l_samp.set_data(v["t_s"] * 1e3, v["samples"])
        if v["ok"]:
            l_recon.set_data([], [])
        else:
            # A negative folded frequency is the same sine upside down, which
            # is what puts the apparent curve through the samples.
            l_recon.set_data(t_true * 1e3, sine(t_true, 1.0, v["signed"]))
        # Every few bins as stems, so that a fast sample rate doesn't draw hundreds.
        step = max(1, len(v["freqs"]) // 40)
        f_st, m_st = v["freqs"][::step], v["mag"][::step]
        stems.markerline.set_data(f_st, m_st)
        stems.stemlines.set_segments([[(f, 0.0), (f, m)] for f, m in zip(f_st, m_st)])
        stems.baseline.set_data([f_st.min(), f_st.max()], [0.0, 0.0])
        l_spec.set_data(v["freqs"], v["mag"])
        l_tone.set_xdata([min(F11_TONE, v["nyquist"])] * 2)
        ax_s.set_xlim(0, max(v["nyquist"], 50))
        ax_s.relim()
        ax_s.autoscale_view(scalex=False)
        readout.set_text(f11_text(v, fs))
        fig.canvas.draw_idle()

    connect(update, s_fs)
    return stack(fig, s_fs), fig, [s_fs]


def twin_panel():
    """Show F7: five test signals in time and in frequency."""
    display(build_f7()[0])


def hidden_tone_hunt():
    """Show F8: a quiet tone under noise, and its spectrum."""
    display(build_f8()[0])


def distortion_meter():
    """Show F9: a sine soft-clipped by tanh, its harmonics and its THD."""
    display(build_f9()[0])


def leakage_explorer():
    """Show F10: spectral leakage, and what a Hann window does about it."""
    display(build_f10()[0])


def aliasing_explorer():
    """Show F11: a 200 Hz tone sampled at a rate you choose."""
    display(build_f11()[0])
