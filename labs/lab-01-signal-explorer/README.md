# Lab 01: Signal explorer

This package holds the Lab 01 notebook, `lab-01.ipynb`, and the code behind it: the explorers F1, F2 and F3 for looking at waveforms in the time domain, and the checker for the notebook.

You work through the lab from its writeup, [`docs/labs/lab-01-signal-explorer-overview.md`](../../docs/labs/lab-01-signal-explorer-overview.md), which is published at https://uoftasic.com/ad101/labs/lab-01-signal-explorer-overview.html. This README only lists the commands and files, for when you need to look one up.

## How to run

With your `workspace` open in VS Code in its Dev Container, open `lab-01.ipynb` from the Explorer, under `modules/ad101/labs/lab-01-signal-explorer`.

For the commands below, open a VS Code terminal (Terminal → New Terminal) and start from the lab folder:

```bash
mod ad101
cd labs/lab-01-signal-explorer
```

| Command | What it does |
|---|---|
| `python3 src/check.py` | Checks `lab-01.ipynb` (the notebook's last cell runs the same command) |
| `python3 src/check.py solutions/lab-01-solution.ipynb` | Checks another notebook, here the worked answers |

## Explorers

| ID | Explorer | In the notebook |
|----|----------|-----------------|
| F1 | Sine explorer (amplitude, frequency, phase, DC) | `sine_explorer()` |
| F2 | Signal zoo (sine / square / triangle / pulse / noise) | `signal_zoo()` |
| F3 | Two-signal comparator (phase as delay) | `two_signal_comparator()` |

## Files

| Path | Contents |
|---|---|
| `lab-01.ipynb` | The lab: code cells with blanks marked `# TODO`, the explorers, and answer cells |
| `src/nb_explorers.py` | F1, F2 and F3 for the notebook (ipympl figures with ipywidgets sliders), built from the parts in `labs/common/explorers.py` |
| `src/blanks.py` | Gives the setup cell the `___` blank from `labs/common/blanks.py`, which stops a cell with a message naming the line still to fill in |
| `src/kernel_fix.py` | Imported by the Setup cell: applies `labs/common/kernel_fix.py`, which works around a bug in ipykernel 7.0 to 7.3 that can leave a cell running while the kernel sits idle. It does nothing with ipykernel 7.4 or later, so it does nothing in IIC-OSIC-TOOLS 2026.11, which has 7.4.0; it stays for the 2026.08 image, which has 7.3.0 |
| `src/check.py` | Lab 01's checks, with their values, tolerances and hints. `labs/common/checker.py` runs a copy of the notebook from the top and checks its code and answers against them |
| `src/explore.py` | Kept for maintainers only: an older version of the explorers, from before the notebook. The lab doesn't use it |
| `src/export_figures.py` | Draws F1, F2 and F3 as the PNGs on the course site; `scripts/build_figures.py` runs it |
| `src/_path.py` | Adds `labs/` to `sys.path` so `from common.adsig import ...` works |
| `solutions/lab-01-solution.ipynb` | Worked answers, for after the lab |
| `requirements.txt` | The Python packages that the notebook and the checker use, all already in IIC-OSIC-TOOLS |
| `results/` | `check-attempts.json`, where the checker counts failed attempts (ignored by git) |
