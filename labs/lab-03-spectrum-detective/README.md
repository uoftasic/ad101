# Lab 03: Spectrum detective

This package holds the Lab 03 notebook, `lab-03.ipynb`, and the code behind it: the explorers F7 to F11 for looking at signals in time and in frequency, and the checker for the notebook.

You work through the lab from its writeup, [`docs/labs/lab-03-spectrum-detective-overview.md`](../../docs/labs/lab-03-spectrum-detective-overview.md), which is published at https://uoftasic.com/ad101/labs/lab-03-spectrum-detective-overview.html. This README only lists the commands and files, for when you need to look one up.

## How to run

With your `workspace` open in VS Code in its Dev Container, open `lab-03.ipynb` from the Explorer, under `modules/ad101/labs/lab-03-spectrum-detective`.

For the commands below, open a VS Code terminal (Terminal → New Terminal) and start from the lab folder:

```bash
mod ad101
cd labs/lab-03-spectrum-detective
```

| Command | What it does |
|---|---|
| `python3 src/check.py` | Checks `lab-03.ipynb` (the notebook's last cell runs the same command) |
| `python3 src/check.py solutions/lab-03-solution.ipynb` | Checks another notebook, here the worked answers |
| `python3 src/explore.py --figure f7` | Opens one explorer in its own window instead, on the EDA Desktop: `f7`, `f8`, `f9`, `f10` or `f11` |
| `python3 src/explore.py --headless` | Writes the figures as PNGs into `results/` instead of opening windows (`--out DIR` to change the folder) |

## Explorers

| ID | Explorer | In the notebook |
|----|----------|-----------------|
| F7 | Twin panel: five test signals in time and in frequency | `twin_panel()` |
| F8 | Hidden-tone hunt: a quiet tone under noise | `hidden_tone_hunt()` |
| F9 | Distortion meter: a sine clipped by tanh, its harmonics and its THD | `distortion_meter()` |
| F10 | Leakage explorer, with and without a Hann window (optional Part 5) | `leakage_explorer()` |
| F11 | Aliasing explorer: a 200 Hz tone sampled at a rate you choose | `aliasing_explorer()` |

## Files

| Path | Contents |
|---|---|
| `lab-03.ipynb` | The lab: code cells with blanks marked `# TODO`, the explorers, and answer cells |
| `src/nb_explorers.py` | F7 to F11 for the notebook (ipympl figures with ipywidgets controls), built from the parts in `labs/common/explorers.py`; also F7's test signals, F8's hidden tone, and `hidden_signal()` for the Part 2, step 3 cell |
| `src/blanks.py` | Gives the setup cell the `___` blank from `labs/common/blanks.py`, which stops a cell with a message naming the line still to fill in |
| `src/kernel_fix.py` | Imported by the Setup cell: applies `labs/common/kernel_fix.py`, which works around a bug in ipykernel 7.0 to 7.3 (IIC-OSIC-TOOLS 2026.08 has 7.3.0) that can leave a cell running while the kernel sits idle. It does nothing with ipykernel 7.4 or later |
| `src/check.py` | Lab 03's checks, with their values, tolerances and hints. `labs/common/checker.py` runs a copy of the notebook from the top and checks its code and answers against them |
| `src/explore.py` | The same explorers in their own windows (Qt); `--headless` exports PNGs |
| `src/export_figures.py` | Exports F7 to F11 as PNGs; used by `--headless` and `scripts/build_figures.py` |
| `src/_path.py` | Adds `labs/` to `sys.path` so `from common.adsig import ...` works |
| `solutions/lab-03-solution.ipynb` | Worked answers, for after the lab |
| `requirements.txt` | numpy, matplotlib, JupyterLab, ipywidgets, ipympl and nbclient, already inside IIC-OSIC-TOOLS |
| `results/` | Output folder for `--headless`, and `check-attempts.json`, where the checker counts failed attempts (ignored by git) |
