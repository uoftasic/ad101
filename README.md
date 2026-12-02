# AD101 — Signals

Use notes and chords to learn to read signals in time and in frequency, and to see what a filter does to them.

Docs: https://uoftasic.com/ad101/ · Hub: https://edu.uoftasic.com/

Part of the UofT ASIC Team (`uoftasic`) Internal Education Initiative. Prerequisite: [IC101](https://github.com/uoftasic/ic101).

Students should start at the docs site: its home page has the Course path, which lists every reading and lab in order. IC101 sets up the workbench, and [Lab 01](docs/labs/lab-01-signal-explorer-overview.md), Part 1, loads AD101 into it.

## Quick start

```bash
# In a VS Code terminal in the workbench's Dev Container: clone the course into modules/ad101
mod add ad101
# Then open modules/ad101/labs/lab-01-signal-explorer/lab-01.ipynb from VS Code's Explorer.

# Check a lab's solution notebook (from the lab's folder)
cd labs/lab-01-signal-explorer
python3 src/check.py solutions/lab-01-solution.ipynb

# Docs preview (host machine, needs Quarto 1.11)
quarto preview docs
# → http://localhost:4200
# The whole course as one PDF, in docs/_book/
quarto render docs --profile pdf --to typst
```

## Layout

| Path | On Pages? | Purpose |
|------|-----------|---------|
| `docs/` | Yes | Quarto course site (`docs/_quarto.yml`); `docs/index.md` holds the Course path |
| `docs/guide/` | Yes | Guide pages for reading: getting started and Movements I–IV |
| `docs/labs/` | Yes | Lab writeups: every hands-on step, with checks |
| `docs/reference/` | Yes | Plot cheat sheet, music glossary, workbench Python notes |
| `labs/` | No | The lab notebooks, with their explorers, checkers and solution notebooks |
| `scripts/` | No | `check_env.py`, `build_figures.py`, `check_site.py` |

## Labs

| Lab | Notebook | Explorers |
|-----|----------|-----------|
| `lab-01-signal-explorer` | `lab-01.ipynb` | F1–F3 time-domain waveforms |
| `lab-02-harmonic-builder` | `lab-02.ipynb` | F4–F6 Fourier / duty cycle |
| `lab-03-spectrum-detective` | `lab-03.ipynb` | F7–F11 spectra, THD, aliasing |
| `lab-04-rc-bode` | `lab-04.ipynb` | F12–F15 Bode / RC filter |
| `lab-05-signal-workshop` | `lab-05.ipynb` | None. The capstone: write the functions that build a chord, plot its waveform and spectrum, and filter it, then listen to it before and after the filter |

Regenerate the site's PNGs of the explorers: `python3 scripts/build_figures.py`, in the workbench or in the IIC-OSIC-TOOLS image.

## Publishing

Set Settings → Pages → Source to GitHub Actions. On every push to `main` that touches `docs/`, `scripts/check_site.py` or the workflow itself, `.github/workflows/site.yml` renders `docs/` with Quarto, adds the course PDF, checks the rendered links with `scripts/check_site.py`, and deploys `docs/_site`, which includes a PDF of every page.

## License

[MIT](LICENSE). Copyright UofT ASIC Team / `uoftasic`.
