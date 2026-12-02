# Lab 04: RC filter and Bode

This package holds the Lab 04 notebook, `lab-04.ipynb`, and the code behind it: the explorers F12 to F15, for reading Bode plots and seeing what an RC low-pass does to a signal in time, and the checker for the notebook.

You work through the lab from its writeup, [`docs/labs/lab-04-rc-bode-overview.md`](../../docs/labs/lab-04-rc-bode-overview.md), which is published at https://uoftasic.com/ad101/labs/lab-04-rc-bode-overview.html. This README only lists the commands and files, for when you need to look one up.

## How to run

With your `workspace` open in VS Code in its Dev Container, open `lab-04.ipynb` from the Explorer, under `modules/ad101/labs/lab-04-rc-bode`.

For the commands below, open a VS Code terminal (Terminal → New Terminal) and start from the lab folder:

```bash
mod ad101
cd labs/lab-04-rc-bode
```

| Command | What it does |
|---|---|
| `python3 src/check.py` | Checks `lab-04.ipynb` (the notebook's last cell runs the same command) |
| `python3 src/check.py solutions/lab-04-solution.ipynb` | Checks another notebook, here the worked answers |
| `python3 src/explore.py --figure f12` | Opens one explorer in its own window instead, on the EDA Desktop: `f12`, `f13`, `f14` or `f15` |
| `python3 src/explore.py --headless` | Writes the figures as PNGs into `results/` instead of opening windows (`--out DIR` to change the folder) |

## Explorers

| ID | Explorer | In the notebook |
|----|----------|-----------------|
| F12 | Bode explorer (R, C → magnitude and phase) | `bode_explorer()` |
| F13 | Marker explorer (one point on the Bode curve, with the input and output sines) | `bode_point()` |
| F14 | Square-wave explorer (a square wave through the RC, with its harmonics in and out) | `square_through_rc()` |
| F15 | Filter-type comparison (low-pass, high-pass and band-pass around the same cutoff) | `filter_types()` |

## Files

| Path | Contents |
|---|---|
| `lab-04.ipynb` | The lab: code cells with blanks marked `# TODO`, the explorers, and answer cells |
| `src/nb_explorers.py` | F12 to F15 for the notebook (ipympl figures with ipywidgets sliders), built from the parts in `labs/common/explorers.py` |
| `src/blanks.py` | Gives the setup cell the `___` blank from `labs/common/blanks.py`, which stops a cell with a message naming the line still to fill in |
| `src/kernel_fix.py` | Imported by the Setup cell: applies `labs/common/kernel_fix.py`, which works around a bug in ipykernel 7.0 to 7.3 (IIC-OSIC-TOOLS 2026.08 has 7.3.0) that can leave a cell running while the kernel sits idle. It does nothing with ipykernel 7.4 or later |
| `src/check.py` | Lab 04's checks, with their values, tolerances and hints. `labs/common/checker.py` runs a copy of the notebook from the top and checks its code and answers against them |
| `src/explore.py` | The same explorers in their own windows (Qt); `--headless` exports PNGs |
| `src/export_figures.py` | Exports F12 to F15 as PNGs; used by `--headless` and `scripts/build_figures.py` |
| `src/_path.py` | Adds `labs/` to `sys.path` so `from common.adsig import ...` works |
| `solutions/lab-04-solution.ipynb` | Worked answers, for after the lab |
| `requirements.txt` | numpy, matplotlib, JupyterLab, ipywidgets, ipympl and nbclient, already inside IIC-OSIC-TOOLS |
| `results/` | Output folder for `--headless`, and `check-attempts.json`, where the checker counts failed attempts (ignored by git) |
