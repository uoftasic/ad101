# Contributing

Thanks for improving materials for the UofT ASIC Team.

## After creating a course from this template

1. Run `scripts/init-template.py` with `--id`, `--title`, and `--description` (org is always `uoftasic`).
2. Enable GitHub Pages with Source set to GitHub Actions, so that `.github/workflows/site.yml` can build `docs/` with Quarto and deploy it.
3. Prefer repo names that match course ids (`dd103`, `ic101`, …).

See [TEMPLATE.md](TEMPLATE.md).

## Course fields

The init script fills only these three fields. This repo's values, with an example from another course:

| This repo | Example |
|-------|---------|
| `ad101` | `dd103` |
| `AD101 — Signals` | `DD103 — RTL on FPGAs & ASICs` |
| `Use notes and chords to learn to read signals in time and in frequency, and to see what a filter does to them.` | `RTL synthesis intro with Yosys` |

## Conventions

| Item | Convention |
|------|------------|
| Org | `uoftasic` |
| Default branch | `main` |
| Docs pages | kebab-case `.md` under `docs/` |
| Lab IDs | `lab-NN-short-name` |
| Adding a doc page | add `.md` under `docs/`, add it to the sidebar in `docs/_quarto.yml` and the chapters in `docs/_quarto-pdf.yml` |
| Adding a lab | `labs/<id>/` + `docs/labs/<id>-overview.md` + sidebar entry in `docs/_quarto.yml` + chapter in `docs/_quarto-pdf.yml` + a Do row in the Course path on `docs/index.md` (`[Lab NN: Title](labs/...). One sentence on what you'll do.`) |
| Links between pages | relative to the page they are written in (`../guide/x.md` from a lab) |
| Binaries | small images in `docs/assets/`; large data → Git LFS or external |

## Docs vs labs

- `docs/` is the published site. Guide pages in `docs/guide/` are for reading only; every command a student runs belongs in a lab writeup in `docs/labs/`.
- Lab writeups follow the shape in [AGENTS.md](AGENTS.md): numbered parts, at least one where the student produces something, optional parts last, and a Finishing section with "You're done when", Questions (collapsed answers) and Submit, in that order, then the "Next on the Course path" line.
- Course path rows on `docs/index.md` use the shared format `| # | | What | Time |`, plain Read and Do, and row times that add up to the course total.
- `labs/` holds runnable HDL, Python and data. Each `labs/<id>/README.md` links to its writeup on the site.
- `scripts/` holds utilities; list entry points in `scripts/README.md`.

Do not put grades, solution keys, or PII under `docs/`. Prefer `labs/**/solutions/` and gitignore them on student forks when needed.

## Notebook labs

Every AD101 lab is a Jupyter notebook that students open and run in VS Code, in the workspace's Dev Container. Lab 01 is the one to copy: [`labs/lab-01-signal-explorer/`](labs/lab-01-signal-explorer/) and its page, [`docs/labs/lab-01-signal-explorer-overview.md`](docs/labs/lab-01-signal-explorer-overview.md). This section lists what a notebook lab has, and the conventions that the shared checker depends on.

### Files

| Path | What it holds |
|---|---|
| `labs/<id>/lab-NN.ipynb` | The student's notebook |
| `labs/<id>/solutions/lab-NN-solution.ipynb` | The same notebook with every blank and answer filled in |
| `labs/<id>/src/check.py` | The lab's list of checks, which `labs/common/checker.py` runs |
| `labs/<id>/src/nb_explorers.py` | The lab's explorers, and the functions that compute what they show. `check.py` uses the same functions for its expected values |
| `labs/<id>/src/blanks.py` | Lets the setup cell import `___` from `labs/common/blanks.py`. Copy Lab 01's and change the notebook's name in its docstring |
| `labs/<id>/src/_path.py` | Adds `labs/` to `sys.path`. Copy Lab 01's |
| `labs/<id>/requirements.txt` | Copy Lab 01's: the notebook needs jupyterlab, ipywidgets, ipympl and nbclient as well as numpy and matplotlib |
| `labs/<id>/README.md` | A link to the page, the commands, and the file list |
| `labs/<id>/results/` | Only a `.gitkeep` in git. The checker writes `check-attempts.json` here |

A lab can keep its Qt explorers in `src/explore.py`, and `src/export_figures.py`, which makes the site's PNGs.

Every lab shares the files in `labs/common/`:

| File | What it holds |
|---|---|
| `adsig.py` | Signal generators, spectra, the RC filter and the plot style |
| `blanks.py` | The `___` blank and `BlankError` |
| `explorers.py` | Parts for explorers: an ipympl figure made without pyplot, the readout box, a slider, and the layout with the controls under the plot |
| `notebook.py` | Runs a copy of a notebook in a fresh kernel and records what its cells hold |
| `checker.py` | The kinds of check, the tolerances for plot readings, the hints and the report |

### The notebook

Start from a copy of Lab 01's notebook and replace its content. In order, it has:

1. A title cell, `# Lab NN: Title`, with a link to the lab page and Lab 01's list of how to run a cell, fill in a blank and write an answer.
2. `## Setup` and the setup cell. Keep Lab 01's lines, and change only the names imported from `nb_explorers`:

   ```python
   %matplotlib widget
   import matplotlib.pyplot as plt
   plt.ioff()                      # each plot appears where plt.show() is, as in a script

   import sys
   sys.path.insert(0, "src")       # the lab's explorer code is in src/
   from nb_explorers import sine_explorer, signal_zoo, two_signal_comparator
   from blanks import ___          # lets a cell with an unfilled blank stop with a clear message
   ```

3. A `## Part N: Title` heading for each part of the page that happens in the notebook, with the page's number and title. A part done outside the notebook, such as Lab 01's Part 1, has no heading. Each step starts with `**Step N.**`, numbered as on the page.
4. Code cells with blanks. The first line is a comment that says where the cell is, such as `# Part 3, step 4: build a sine and measure it from its samples`. Each blank is a `___` with a `# TODO:` comment on the same line that says what goes there.
5. Answer cells. An answer cell is a code cell whose first line is `# Your answer (Part 3, step 2: ...)`, followed by one line for each number, such as `f1_rms_V = None    # RMS, read from the box (V)`, with the unit in the comment and at the end of the name. Don't use an answer's name anywhere else in the notebook: the checker reads the answers after the whole notebook has run, so a later cell that sets the same name would replace the answer.
6. Predictions. A prediction goes in its own answer cell, before the step or cell that would give it away, and the cell's first line says it's a prediction, so any number counts. Several predictions can share one list, such as `[None, None, None, None]`.
7. Written answers. A Markdown cell with the question, then a Markdown cell that holds only `*Write your answer here.*`.
8. Explorers. A code cell that calls one function from `nb_explorers`, such as `sine_explorer()`, under a step that says "Run this cell to open …".
9. The check, last: a Markdown cell headed `## Part N: Check your work`, which tells the student to click Restart, then Run All, followed by the check cell, `!python3 src/check.py`, as the notebook's last cell.

Give every cell a readable id. The checker finds a checked code cell by its id, and by its first line if the id has changed. Lab 01 uses a short name for each code cell (`measure-sine`), `answer-p3s2` for an answer cell, and `ask-p3s2` and `written-p3s2` for a question and its written answer. Save the notebook with no outputs and no execution counts.

> **TODO: how plots that don't need sliders are drawn (pyplot inline or ipympl).** Lab 01's setup cell runs `%matplotlib widget`, so every `plt.show()` in the notebook makes an interactive ipympl figure, as the explorers do. Whether those plots should use pyplot's inline backend instead waits on an investigation of a stall at plot cells during Restart, then Run All in VS Code. Until this note is replaced with the rule, copy Lab 01's setup cell and draw plots as Lab 01 does.

### What the checker checks

`src/check.py` lists the checks, in the notebook's order, and hands them to `main()` from `common.checker`. Lab 01's starts:

```python
CHECKS = [
    Predict("predicted_cycles", "Part 2, step 1"),
    Code("first-signal", "Part 2, step 2", ["t", "v"], check_first_signal,
         hint="Write it as a fraction of a second: one second divided by the number of samples in it."),
    Measure("period_ms", "Part 2, step 3", 1000.0 / 440.0, plot_time(1000.0 / 440.0),
            look_again="Zoom in on the first few milliseconds of the Part 2 plot, ...",
            hint="Read the 1st and the 11th crest instead, and divide the time between them by 10. ..."),
    ...
]

if __name__ == "__main__":
    raise SystemExit(main(CHECKS, LAB, "lab-01.ipynb", title="Lab 01", seconds=10))
```

Each check's second argument, `where`, is its step, written `Part N, step M`, the same as in the first line of its cell. When the checker can't find a code cell by its id, it looks for the cell that starts `# Part N, step M:`, and the report tells the student which answer cell to fill in by its `where`.

- `Code(cell_id, where, names, check, hint)` checks a code cell by what it makes rather than by its text, so any code that gives the right result passes. The checker records the variables in `names` right after the cell runs, as numbers or lists of numbers. `check(values)` gets them as a dict, can read them with `number()` and `array()` from `common.checker`, and returns `None` if they're right or a sentence that says what's wrong. Compare them with what correct code makes from the cell's own inputs, so a cell that the student changes on purpose still passes: Lab 01's step 5 has the student change `A` and `f` in the step 4 cell.
- `Measure(name, where, expected, tolerance, look_again, hint)` is a number read off a plot or a readout. Compute `expected` with the functions the explorer itself uses, as Lab 01 does with `f1_values()` from `nb_explorers`, so it always matches what the student sees.
- `Predict(name, where, count=1)` passes with any number, so a prediction only has to be filled in. `count` is how many numbers a list of predictions holds.
- `Custom(where, check, answers)` runs a check function written in the lab's `check.py`. Lab 01 uses one for its step 5 predictions, which depend on the `A` and `f` that the student chose.

Written answers aren't checked. The report only counts the ones that still say *Write your answer here.*

Choose a tolerance by how the student gets the number:

- Read off a plot by eye: `plot_time(ms)`, which is 5 % but never under 0.15 ms, and `plot_volts(v)`, 5 % but never under 0.05 V. For other units, use `plot_reading(value, floor)`, with the floor at about the smallest difference a student can read after zooming in.
- Copied from a readout: about one unit in the last digit that the readout prints, a little more where a student might round. Lab 01 accepts a pk-pk shown as 2.00 to within 0.01, and an RMS shown as 0.707 to within 0.005, so 0.71 passes too.
- Counted: exact, with a tolerance of 0.
- Computed by the student's code: tight, as with `np.allclose()` or `math.isclose(..., rel_tol=1e-6)`, because both sides are computed.

Say on the lab page how close a reading has to be, in the student's words, as Lab 01's Part 6, step 2 does.

When a measurement is wrong, the report shows its `look_again`, which says where to look again. When a code cell is wrong, it shows the sentence that the check function returned. From the second failure in a row on, it adds the check's `hint`, which says more. None of them gives the answer away.

Run the checker on the solution notebook and on the empty student notebook before you commit. In a VS Code terminal in the workbench, from the lab folder, run `python3 src/check.py solutions/lab-NN-solution.ipynb`. Without the workbench, run it in the course image from the top of the repo:

```bash
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w \
  -w /w/labs/lab-NN-short-name --entrypoint python3 hpretl/iic-osic-tools:2026.08 \
  src/check.py solutions/lab-NN-solution.ipynb
```

The solution has to end in `Result: PASS (N passed, 0 failed, 0 still empty)`. The student notebook should give an `ERROR` line for each cell with a blank and no other errors, a `FAIL` for the code check of each of those cells, and `EMPTY` for each answer. Set `seconds` in the `main()` call to about how long the check takes; the report's second line tells the student.

### The solution notebook

`solutions/lab-NN-solution.ipynb` is the student notebook with every blank and answer filled in, with the same cells and ids, except that:

- The title ends in "(worked answers)", and the cell under it says, in one or two sentences, that the notebook is for after the lab and that the student's readings can differ a little from these and still pass.
- The setup cell's path is `"../src"`, because the notebook is one folder down.
- The answer cells hold careful readings, as a student would read them, rather than the exact values.
- The written-answer cells hold worked answers. Where the page asks the same question in a `<details>` block, give the same answer.
- Where a later step changes an earlier cell, as Lab 01's step 5 changes the step 4 cell, the solution has the cell as it ends up, and the written answer says so.
- It has no check part and no check cell.

### The lab page

`docs/labs/<id>-overview.md` takes the student through the notebook step by step, with the page open beside VS Code. Copy what Lab 01's page does:

- Before you start tells the student to keep the page open beside VS Code. Lab 01's page also has "How the notebook works", on cells, blanks, answer cells and the kernel. Later labs link to it and explain only what's new.
- The first steps open the notebook: where `lab-NN.ipynb` is in VS Code's Explorer, under `modules/ad101/labs/<id>/`, and running the setup cell, with what the student should see after each. Lab 01 does this in its Part 1, which also loads the course into the workspace.
- Each part in the notebook has the same number and title as on the page, and each numbered step on the page is a `**Step N.**` in the notebook. A step names the cell it uses ("the step 2 cell", "the Part 3, step 2 answer cell"), says what to fill in, measure or run, and ends with a "You should see …" that describes what appears under the cell.
- A "why" question is on the page with its answer in a `<details>` block, and in the notebook with a written-answer cell under it.
- The last part, "Check your work", has the student click Restart, then Run All, and read the check cell's report. It says what the checker checks, how close a reading has to be, what `PASS`, `FAIL` and `EMPTY` mean, and that a hint appears from the second failure in a row on. It ends with a link to the solution notebook.
- Finishing starts "You're done when the check cell prints `Result: PASS` (Part N, step 2), and none of your written-answer cells still says *Write your answer here.*"

## Local docs preview

```bash
quarto preview docs
```

The preview runs at http://localhost:4200.

## Pull requests

Keep changes focused. For doc-only PRs, check navigation and math in the local preview when you can. Two workflows run on any PR that touches `docs/**`: `.github/workflows/site.yml` renders the site and the course PDF and runs `scripts/check_site.py` on every local link and anchor, and `.github/workflows/docs-link-check.yml` checks the links in the Markdown sources with lychee and checks that every image a page references exists.
