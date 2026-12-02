# AD101 — Signals

Use notes and chords to learn to read signals in time and in frequency, and to see what a filter does to them.

AD101 is the first course in the UofT ASIC Team's analog track, published at https://uoftasic.com/ad101/. It's for students who have finished [IC101](https://uoftasic.com/ic101/), and it covers three plots: the waveform (voltage against time), the spectrum (how strong each frequency is) and the Bode plot (what a circuit does to each frequency).

The course uses music as its running example. A held note is a sine wave, a chord is several sines added together, an instrument's timbre is the recipe of harmonics it adds on top of a note, and a tone knob is a filter. You don't need any musical background to follow it.

## Before you start

| | |
|---|---|
| Prerequisite | [IC101](https://uoftasic.com/ic101/): the shared `workspace` repo from IC101 cloned and open in VS Code in its IIC-OSIC-TOOLS Dev Container. The labs run inside that workspace. |
| Math | High-school level: sines, logarithms and basic algebra. You won't need calculus. |
| Tools | Jupyter notebooks in VS Code, with Python, numpy and matplotlib. IIC-OSIC-TOOLS already has every package the notebooks need. |
| Time | About 10 hours 5 minutes: 2 hours 50 minutes of reading and 7 hours 15 minutes of labs, not counting the optional spectral-leakage part at the end of Lab 03, which takes about 10 minutes more |

## What you'll learn

1. Read a voltage against time the way you'd read an oscilloscope: amplitude, frequency, phase, DC offset
2. Build complicated waveforms from simple sines, and see their spectra
3. Use the frequency domain to find tones that time plots hide
4. Read a Bode plot and watch an RC filter reshape a square wave
5. Write a small signal-analysis program of your own, one function at a time, and listen to what a filter does to a chord

## Course path

The guide pages are grouped into four units, which the course calls movements, and each movement is followed by a lab. A capstone lab comes last. Work down this table in order. The Read rows are guide pages, with concepts, figures and worked examples but nothing for you to run; the Do rows are labs, which is where you run everything. The times are estimates, and they add up to the total above.

| # | | What | Time |
|---|---|---|---|
| 1 | Read | [Getting started](guide/getting-started.md), then Movement I, a single note: [What is a signal?](guide/what-is-a-signal.md) · [Pitch and loudness](guide/pitch-and-loudness.md) · [A family of waveforms](guide/a-family-of-waveforms.md) · [Two voices in time](guide/two-voices-in-time.md) | 50 min |
| 2 | Do | [Lab 01: Signal explorer](labs/lab-01-signal-explorer-overview.md). Load AD101 and open your first notebook, then predict and measure a sine's period, peak-to-peak, RMS and phase delay, and compare waveform shapes. | 1.5 h |
| 3 | Read | Movement II, chords and timbre: [Adding signals](guide/adding-signals.md) · [Timbre and harmonics](guide/timbre-and-harmonics.md) · [Rhythm and duty cycle](guide/rhythm-and-duty-cycle.md) | 30 min |
| 4 | Do | [Lab 02: Harmonic builder](labs/lab-02-harmonic-builder-overview.md). Add three notes into a chord, build a square wave from sines and work out its harmonic amplitudes, and watch the duty cycle switch a pulse train's even harmonics on and off. | 1.25 h |
| 5 | Read | Movement III, the mixing board: [The FFT as an equalizer](guide/the-fft-as-an-equalizer.md) · [Finding a quiet note](guide/finding-a-quiet-note.md) · [Distortion and THD](guide/distortion-and-thd.md) · [Sampling fast enough](guide/sampling-fast-enough.md) | 45 min |
| 6 | Do | [Lab 03: Spectrum detective](labs/lab-03-spectrum-detective-overview.md). Compute your first FFT, find a tone hidden under noise, measure total harmonic distortion (THD), and sample a tone too slowly, so that it aliases. | 1.5 h |
| 7 | Read | Movement IV, tone controls: [Filters are tone knobs](guide/filters-are-tone-knobs.md) · [Reading a Bode plot](guide/reading-a-bode-plot.md) · [Filtering a beat](guide/filtering-a-beat.md) · [More filter shapes](guide/more-filter-shapes.md) | 45 min |
| 8 | Do | [Lab 04: RC filter and Bode](labs/lab-04-rc-bode-overview.md). Predict an RC low-pass's cutoff, gain and phase, read them off a Bode plot, filter a square wave, and compare low-pass, high-pass and band-pass shapes. | 1.5 h |
| 9 | Do | [Lab 05: Signal workshop](labs/lab-05-signal-workshop-overview.md). Write the functions that build a chord, plot its waveform and spectrum, and filter it, then listen to the chord before and after the filter. | 1.5 h |

Three reference pages are worth keeping open while you work: [Reading plots](reference/reading-plots.md) is a cheat sheet for the three plots, [Music and signals](reference/music-and-signals.md) translates each musical term and lists note frequencies, and [Python in the workbench](reference/python-in-the-workbench.md) covers where the notebooks are, how to run them and what to do when a cell stops with an error.

## After AD101

- [AD102](https://uoftasic.com/ad102/): Linear Circuits & Fabrication
- [AD103](https://uoftasic.com/ad103/): Nonlinear Circuits (XSchem)
- [AD104](https://uoftasic.com/ad104/): Layout (Magic or KLayout)
