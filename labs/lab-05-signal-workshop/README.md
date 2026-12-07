# Lab 05: Signal workshop

This package holds the Lab 05 notebook, `lab-05.ipynb`, and its checker. Lab 05 is the capstone and has no explorers: in the notebook you write the functions that build a chord, plot its waveform and spectrum, filter it with an RC low-pass and save it as WAV files, and then you listen to it before and after the filter.

You work through the lab from its writeup, [`docs/labs/lab-05-signal-workshop-overview.md`](../../docs/labs/lab-05-signal-workshop-overview.md), which is published at https://uoftasic.com/ad101/labs/lab-05-signal-workshop-overview.html. This README only lists the commands and files, for when you need to look one up.

## How to run

With your `workspace` open in VS Code in its Dev Container, open `lab-05.ipynb` from the Explorer, under `modules/ad101/labs/lab-05-signal-workshop`.

For the commands below, open a VS Code terminal (Terminal → New Terminal) and start from the lab folder:

```bash
mod ad101
cd labs/lab-05-signal-workshop
```

| Command | What it does |
|---|---|
| `python3 src/check.py` | Checks `lab-05.ipynb` (the notebook's last cell runs the same command) |
| `python3 src/check.py solutions/lab-05-solution.ipynb` | Checks another notebook, here the worked answers |

## Files

| Path | Contents |
|---|---|
| `lab-05.ipynb` | The lab: the functions to write, with blanks marked `# TODO`, and answer cells |
| `src/blanks.py` | Gives the setup cell the `___` blank from `labs/common/blanks.py`, which stops a cell with a message naming the line still to fill in |
| `src/check.py` | Lab 05's checks, with their values, tolerances and hints. `labs/common/checker.py` runs a copy of the notebook from the top and checks its code and answers against them |
| `src/kernel_fix.py` | Imported by the Setup cell: applies `labs/common/kernel_fix.py`, which works around a bug in ipykernel 7.0 to 7.3 that can leave a cell running while the kernel sits idle. It does nothing with ipykernel 7.4 or later, so it does nothing in IIC-OSIC-TOOLS 2026.11, which has 7.4.0; it stays for the 2026.08 image, which has 7.3.0 |
| `src/_path.py` | Adds `labs/` to `sys.path` so `from common.adsig import ...` works |
| `solutions/lab-05-solution.ipynb` | Worked answers, for after the lab. Its WAV files go into `solutions/results/` |
| `requirements.txt` | The Python packages that the notebook and the checker use, all already in IIC-OSIC-TOOLS |
| `results/` | `chord-unfiltered.wav` and `chord-filtered.wav`, which the notebook writes in Part 4, and `check-attempts.json`, where the checker counts failed attempts (ignored by git) |
