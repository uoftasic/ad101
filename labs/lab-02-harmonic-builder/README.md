# Lab 02: Harmonic builder

This package holds the Lab 02 notebook, `lab-02.ipynb`, and the code behind it: the explorers F4/F5 (a square wave built from odd harmonics, and its spectrum) and F6 (a pulse train's duty cycle and its spectrum), and the checker for the notebook.

You work through the lab from its writeup, [`docs/labs/lab-02-harmonic-builder-overview.md`](../../docs/labs/lab-02-harmonic-builder-overview.md), which is published at https://uoftasic.com/ad101/labs/lab-02-harmonic-builder-overview.html. This README only lists the commands and files, for when you need to look one up.

## How to run

With your `workspace` open in VS Code in its Dev Container, open `lab-02.ipynb` from the Explorer, under `modules/ad101/labs/lab-02-harmonic-builder`.

For the commands below, open a VS Code terminal (Terminal → New Terminal) and start from the lab folder:

```bash
mod ad101
cd labs/lab-02-harmonic-builder
```

| Command | What it does |
|---|---|
| `python3 src/check.py` | Checks `lab-02.ipynb` (the notebook's last cell runs the same command) |
| `python3 src/check.py solutions/lab-02-solution.ipynb` | Checks another notebook, here the worked answers |

## Explorers

| ID | Explorer | In the notebook |
|----|----------|-----------------|
| F4 | Fourier assembler (odd harmonics → square) | `fourier_assembler()` |
| F5 | The spectrum of F4's sum, beside it in the same plot | `fourier_assembler()` |
| F6 | Duty cycle ↔ spectrum | `duty_cycle_spectrum()` |

## Files

| Path | Contents |
|---|---|
| `lab-02.ipynb` | The lab: code cells with blanks marked `# TODO`, the explorers, and answer cells |
| `src/nb_explorers.py` | F4/F5 and F6 for the notebook (ipympl figures with ipywidgets tick boxes and sliders), built from the parts in `labs/common/explorers.py` |
| `src/blanks.py` | Gives the setup cell the `___` blank from `labs/common/blanks.py`, which stops a cell with a message naming the line still to fill in |
| `src/kernel_fix.py` | Imported by the Setup cell: applies `labs/common/kernel_fix.py`, which works around a bug in ipykernel 7.0 to 7.3 that can leave a cell running while the kernel sits idle. It does nothing with ipykernel 7.4 or later, so it does nothing in IIC-OSIC-TOOLS 2026.11, which has 7.4.0; it stays for the 2026.08 image, which has 7.3.0 |
| `src/check.py` | Lab 02's checks, with their values, tolerances and hints. `labs/common/checker.py` runs a copy of the notebook from the top and checks its code and answers against them |
| `src/explore.py` | Kept for maintainers only: an older version of the explorers, from before the notebook. The lab doesn't use it |
| `src/export_figures.py` | Draws F4/F5 and F6 as the PNGs on the course site; `scripts/build_figures.py` runs it |
| `src/_path.py` | Adds `labs/` to `sys.path` so `from common.adsig import ...` works |
| `solutions/lab-02-solution.ipynb` | Worked answers, for after the lab |
| `requirements.txt` | The Python packages that the notebook and the checker use, all already in IIC-OSIC-TOOLS |
| `results/` | `check-attempts.json`, where the checker counts failed attempts (ignored by git) |
