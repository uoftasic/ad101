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

AD101's labs are Jupyter notebooks, and a new lab is written as one. Lab 01 is the one to copy: [`labs/lab-01-signal-explorer/`](labs/lab-01-signal-explorer/) and its page, [`docs/labs/lab-01-signal-explorer-overview.md`](docs/labs/lab-01-signal-explorer-overview.md). This section lists what a notebook lab has, and the conventions that the shared checker depends on.

Students run the notebooks in the UofT ASIC workbench, which IC101's [The workbench in VS Code](https://uoftasic.com/ic101/guide/workbench.html) explains: VS Code attached to the Dev Container of their `workspace` folder. The container runs `hpretl/iic-osic-tools-devcontainer:2026.11`, the IIC-OSIC-TOOLS image `hpretl/iic-osic-tools:2026.11` with a user added, and both images have every package the notebooks need. The workspace folder is `/foss/designs` in the container, and `mod add ad101` clones this course into its `modules/ad101` folder. VS Code saves a notebook about a second after the student stops typing, and the checker reads that saved file.

### Files

| Path | What it holds |
|---|---|
| `labs/<id>/lab-NN.ipynb` | The student's notebook |
| `labs/<id>/solutions/lab-NN-solution.ipynb` | The same notebook with every blank and answer filled in, for after the lab |
| `labs/<id>/src/check.py` | The lab's list of checks, which `labs/common/checker.py` runs |
| `labs/<id>/src/nb_explorers.py` | The lab's explorers, and the functions that compute what they show. `check.py` uses the same functions for its expected values |
| `labs/<id>/src/blanks.py` | Lets the setup cell import `___` from `labs/common/blanks.py`. Copy Lab 01's and change the notebook's name in its docstring |
| `labs/<id>/src/kernel_fix.py` | Lets the setup cell apply `labs/common/kernel_fix.py`. Copy Lab 01's and change the notebook's name in its docstring |
| `labs/<id>/src/_path.py` | Adds `labs/` to `sys.path`, so that the files in `src/` that import it can use `common`. Copy Lab 01's |
| `labs/<id>/requirements.txt` | Copy Lab 01's: numpy and matplotlib, ipywidgets and ipympl for the explorers, nbclient for the checker, and jupyterlab |
| `labs/<id>/README.md` | A link to the page, the commands, and the file list |
| `labs/<id>/results/` | Only a `.gitkeep` in git. The checker writes `check-attempts.json` here |

Every lab shares the files in `labs/common/`:

| File | What it holds |
|---|---|
| `adsig.py` | Signal generators, spectra, the RC filter and the plot style |
| `blanks.py` | The `___` blank and `BlankError` |
| `explorers.py` | Parts for explorers: an ipympl figure made without pyplot, the readout box, a slider, and the layout with the controls under the plot. Its docstring shows how an explorer fits together |
| `kernel_fix.py` | A fix for a bug in ipykernel 7.0 to 7.3 that can leave a cell running while the kernel sits idle. It does nothing with 7.4 or later, so it does nothing in the 2026.11 image, which has ipykernel 7.4.0; the 2026.08 image has 7.3.0 |
| `notebook.py` | Runs a copy of a notebook in a fresh kernel and records the values that the checks need |
| `checker.py` | The kinds of check, the tolerances for plot readings, the hints and the report |

Explorers are numbered across the course (Lab 01 has F1 to F3, Lab 02 starts at F4), and the numbers stay with the explorers when a lab changes. The notebook doesn't use `src/explore.py`, which opens the same explorers in their own windows, or `src/export_figures.py`, which makes the site's PNGs of them. A lab can keep both, with the same slider ranges, starting values and readout text as `nb_explorers.py`.

In `nb_explorers.py`, as in Lab 01's:

- Import `_path` first, then `common`.
- Write one plain function for each explorer that computes what it shows, such as `f1_values()`. The explorer's `update()` calls it, and so does `check.py`, for its expected values.
- Build each explorer from the parts in `common.explorers`, and show it with a function that the notebook calls, such as `sine_explorer()`.
- Make nothing and show nothing when the file is imported, because `check.py` imports it outside the notebook.

### The notebook

Start from a copy of Lab 01's notebook and replace its content. In order, it has:

1. A title cell, `# Lab NN: Title`, with a link to the lab page on the published site (`https://uoftasic.com/ad101/labs/<id>-overview.html`) and Lab 01's list of how to run a cell, fill in a blank and write an answer.
2. `## Setup` and the setup cell. Keep Lab 01's lines, and change only the names imported from `nb_explorers`, or drop that line if the lab has no explorers:

   ```python
   %matplotlib widget
   import matplotlib.pyplot as plt
   plt.ioff()                      # each plot appears where plt.show() is, as in a script

   import sys
   sys.path.insert(0, "src")       # the lab's explorer code is in src/
   import kernel_fix               # works around a kernel bug that can hang a cell (src/kernel_fix.py)
   from nb_explorers import sine_explorer, signal_zoo, two_signal_comparator
   from blanks import ___          # lets a cell with an unfilled blank stop with a clear message
   ```

3. A `## Part N: Title` heading for each part of the page that happens in the notebook, with the page's number and title. A part done outside the notebook, such as Lab 01's Part 1, has no heading. Each step starts with `**Step N.**`, numbered as on the page.
4. Code cells with blanks. The first line is a comment that says where the cell is, such as `# Part 3, step 4: build a sine and measure it from its samples`. Give a step no more than one code cell that starts this way. Each blank is a `___` with a `# TODO:` comment on the same line that says what goes there. A blank only stops the cell when a line of the same cell uses its value: in arithmetic, `<`, `<=`, `>` or `>=` (but not `==`), `float()`, indexing, a numpy function or an f-string. A line such as `period_s = ___` doesn't stop it, so a later line of the cell must use `period_s`, as Lab 01's `print` line does. `d.append(___)` never stops it. A blank inside a function stops the cell that calls the function, and the message then names the cell that defines it. When a cell stops, the message lists every line of the cell with `___` in it, so don't write `___` in a comment or a string.
5. Answer cells. An answer cell is a code cell whose first line is `# Your answer (Part 3, step 2: ...)`, followed by one line for each number, such as `f1_rms_V = None    # RMS, read from the box (V)`, with the unit in the comment and at the end of the name. Don't use an answer's name anywhere else in the notebook: the checker reads the answers after the whole notebook has run, so a later cell that sets the same name would replace the answer.
6. Predictions. A prediction goes in its own answer cell, before the step or cell that would give it away. When any number counts, the first line ends `so any number counts)`, as in `# Your answer (Part 2, step 1: a prediction, so any number counts)`. When the checker marks it, as Lab 01's Part 3, step 5 does, the first line says how: `# Your answer (Part 3, step 5: predictions for your own A and f, from the formulas)`. Several predictions can share one list, such as `[None, None, None, None]`.
7. Written answers. A Markdown cell with the question, then a Markdown cell that holds only `*Write your answer here.*`.
8. Explorers. A code cell that calls one function from `nb_explorers`, such as `sine_explorer()`, under a step that says "Run this cell to open …".
9. The check, last: a Markdown cell headed `## Part N: Check your work`, which tells the student to click Restart, then Run All, followed by the check cell, `!python3 src/check.py`, as the notebook's last cell.

Every cell needs an id (the notebook is nbformat 4.5). The checker finds a code cell that it checks by its id first, and by its first line if the id has changed, so only those ids matter to it. VS Code doesn't show cell ids or let you choose them, so write them into the `.ipynb` file. Lab 01 gives each cell a short name: `setup`, `measure-sine`, `f1`, `answer-p3s2`, `written-p3s2`. Save the notebook with no outputs and no execution counts: `jupyter nbconvert --clear-output --inplace lab-NN.ipynb` clears them and keeps the ids.

Draw plots as Lab 01 does. With `%matplotlib widget` in the setup cell, each `plt.show()` makes an interactive ipympl figure, which the student can zoom and read times off with the pointer readout, and the explorers are ipympl figures too. Each of these figures sends the kernel messages of its own while Run All goes on, so don't add a plot that the step doesn't need.

Keep `import kernel_fix` in the setup cell for as long as the image has ipykernel below 7.4. In ipykernel 7.3.0, a request that arrives while the kernel is sending a reply can stay unread (ipython/ipykernel#1529), so VS Code shows a cell as running while the kernel sits idle. The figures' messages make that much more likely: in testing, Restart, then Run All, stopped this way in 3 of 17 runs without the fix and in none of 20 with it.

Don't switch a cell to `%matplotlib inline` while the notebook imports ipympl, directly or through `nb_explorers`. Importing ipympl after matplotlib sets its own backend again and quietly undoes the switch.

### What the checker checks

`src/check.py` lists the checks, in the notebook's order, and hands them to `main()` from `common.checker`. Here are the start and end of Lab 01's, shortened; copy its imports in full from the file:

```python
from pathlib import Path

import _path  # noqa: F401  (adds labs/ to sys.path)

from common.checker import Code, Custom, Measure, Predict, Row, main, plot_time, plot_volts
from nb_explorers import f1_values

LAB = Path(__file__).resolve().parents[1]
...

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

Every check has a `where`, its step, written `Part N, step M` exactly as in the first line of its cell. When the checker can't find a code cell by its id, it looks for the cell that starts `# Part N, step M:`, and the report tells the student which answer cell to fill in by its `where`.

- `Code(cell_id, where, names, check, hint)` checks a code cell by what it makes rather than by its text, so any code that gives the right result passes. The checker records the variables in `names`, which must be set at the top level of the notebook, right after the cell runs. List the cell's inputs as well as its results: Lab 01's Part 3, step 4 check lists `A`, `f`, `t` and `v` as well as `period_s`, `peak_to_peak` and `rms`. `check(values)` gets them as a dict and returns `None` if they're right, or a sentence that says what's wrong. It must not raise an exception, which would stop the whole report: read the values with `number()` and `array()` from `common.checker`, which give `None` for a value that's missing or of the wrong kind, and check for `None` first. Compare with what correct code makes from the cell's own inputs, so that a cell the student changes on purpose still passes, as Lab 01's Part 3, step 5 has the student change `A` and `f` in the step 4 cell. Compare tightly, with `np.allclose()` or `math.isclose(..., rel_tol=1e-6)`, because both sides are computed.
- `Measure(name, where, expected, tolerance, look_again, hint)` is a number read off a plot or a readout. Compute `expected` from the same numbers as the code that draws what the student reads, never from your own reading of the plot. For an explorer, call the function it uses, as Lab 01 does with `f1_values()`. For a value that a setting fixes, such as a period at 200 Hz, its formula, `1000.0 / 200.0`, will do.
- `Predict(name, where, count=1)` passes with any number, so a prediction only has to be filled in. `count` is how many numbers a list of predictions holds.
- `Custom(where, check, answers)` runs a check written in the lab's `check.py`, for anything the other three can't do. `check(run)` gets the run's recorded values and yields a `Row(status, name, message)` for each line of the report. `status` is `"PASS"`, `"FAIL"` or `"EMPTY"`; `name` is shown on the line and also counts the failures for hints; an optional fourth argument is a hint. `answers` lists the answer names that it reads from `run.answers`, which the checker records only if some check lists them. `run.values[cell_id]` holds what the `Code` check for that cell recorded, and a Custom check can't record anything else. `run.failed` holds the ids of checked cells that stopped with an error. Lab 01's `check_own_values()` is the example: it checks the Part 3, step 5 numbers, which the student works out from the formulas for the `A` and `f` they chose.

Written answers aren't checked. The report only counts the ones that still say *Write your answer here.*

Choose a `Measure`'s tolerance by how the student gets the number:

- Read off a plot by eye: `plot_time(ms)`, which is 5 % but never under 0.15 ms, and `plot_volts(v)`, 5 % but never under 0.05 V. For other units, use `plot_reading(value, floor)`, with the floor at about the smallest difference a student can read after zooming in.
- Copied from a readout: about one unit in the last digit that the readout prints, a little more where a student might round. Lab 01 accepts a pk-pk shown as 2.00 to within 0.01, and an RMS shown as 0.707 to within 0.005, so 0.71 passes too.
- Counted: exact, with a tolerance of 0.
- Worked out by hand from a formula: about 1 %, enough for rounding. Lab 01's Part 3, step 5 accepts 1 %, but never less than 0.01, or 0.005 for an RMS.

Say on the lab page how close a reading has to be, in the student's words, as Lab 01's Part 6, step 2 does.

When a measurement is wrong, the report shows its `look_again`, which says where to look again. When a code cell is wrong, it shows the sentence that the check function returned. If the same check failed on an earlier run and hasn't passed since, the line also gets the check's `hint`, which says more. None of these should give the number to type in, though a hint for a code cell can name the functions to use, as Lab 01's do.

Before you commit, run the checker on the solution notebook and on the empty student notebook. In a VS Code terminal in the workbench, from the lab folder of the copy you're editing, run `python3 src/check.py solutions/lab-NN-solution.ipynb`, and `python3 src/check.py` for the student notebook. Without the workbench, run it in the image from the top of the repo, leaving out the notebook's path for the student notebook:

```bash
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w \
  -w /w/labs/lab-NN-short-name --entrypoint python3 hpretl/iic-osic-tools:2026.11 \
  src/check.py solutions/lab-NN-solution.ipynb
```

The solution has to end in `Result: PASS (N passed, 0 failed, 0 still empty)`. The student notebook should give an `ERROR` line for each cell with a blank, a `FAIL` for each check that needs one of those cells, and `EMPTY` for the answers. A later cell that stops only because a name is missing, one that a cell with a blank would have set, also gets an `ERROR` line, which says which cell has to run without an error first. The checker can only do that when the `Code` check on the cell with the blank lists the name, so list everything later cells use. There should be no other `ERROR` lines. Both runs count failures in `results/check-attempts.json`, so delete that file afterwards, or the next run will show hints. Each cell gets 180 seconds in the checker's run (`timeout=` in the `main()` call changes that), and a slower cell stops the check with a traceback. Set `seconds` in the `main()` call to about how long the whole check takes: the report's second line tells the student how long to wait.

### The solution notebook

`solutions/lab-NN-solution.ipynb` is the student notebook with every blank and answer filled in, with the same cells and ids, except that:

- The title cell's heading ends in "(worked answers)", and its text is a few sentences in place of the link and the how-to list: the notebook is for after the lab, and the student's readings can differ a little from these and still pass.
- The setup cell's path is `"../src"`, because the notebook is one folder down.
- Each blank and its `# TODO:` comment are replaced with working code. A plain comment can stay.
- The answer cells hold careful readings, as a student would read them, rather than the exact values.
- The written-answer cells hold worked answers. Where the page asks the same question in a `<details>` block, the answer says the same thing.
- Where a later step changes a cell and the page tells the student to leave the change in for the checker, the solution has the cell with that change, and the written answer under the cell says so. Lab 01's step 4 cell has the `A` and `f` from Part 3, step 5. Changes that the student tries and moves on from, such as Lab 01's `duty` in Part 4, step 4, aren't in the solution.
- It has no check part and no check cell.

The solution lives under `labs/`, never `docs/`, and the lab page links to it on GitHub.

### The lab page

`docs/labs/<id>-overview.md` takes the student through the notebook step by step, with the page open beside VS Code. Copy what Lab 01's page does, except in how it opens the notebook:

- "Before you start" tells the student to keep the page open beside VS Code. Lab 01's page also has "How the notebook works", on cells, blanks, answer cells and the kernel. Later labs link to it and explain only what's new.
- "Before you start" ends with an `### Open the notebook` subsection of two steps: open `lab-NN.ipynb` from VS Code's Explorer, under `modules/ad101/labs/<id>/`, and run the setup cell, each with what the student should see. Step 1 also says, in one sentence, what to do if the notebook isn't there: "If there's no `lab-NN.ipynb`, your copy of AD101 is older than this lab: update it as in Lab 01, Part 1, step 2." Labs 02 to 05 do this, and so does a new lab, so that the page's parts are the notebook's parts, with the same numbers. Lab 01 is different: it opens the notebook in its Part 1, because that part also adds the course to the workspace with `mod add ad101`, and so the notebook has no Part 1 heading.
- The page's parts have the same numbers and titles as the notebook's `## Part N:` headings, and the steps done in the notebook have the same numbers as its `**Step N.**` paragraphs. A step names the cell it uses ("the step 2 cell", "the Part 3, step 2 answer cell") and says what to fill in, measure or run. A step that makes something appear under a cell ends with a "You should see …" that describes it.
- A "why" question is on the page with its answer in a `<details>` block, and in the notebook with a written-answer cell under it.
- The last part, "Check your work", has the student click Restart, then Run All, and read the check cell's report. It says what the checker checks, how close a reading has to be, what the `PASS`, `FAIL` and `EMPTY` lines mean, and that a hint appears when the same check fails a second time. It also says that an `ERROR` line in the report makes the result `FAIL`. It ends with a link to the solution notebook.
- Finishing starts with "You're done when the check cell prints `Result: PASS` (Part N, step M), and none of your written-answer cells still says *Write your answer here.*", where Part N, step M is the step that describes the report (Part 6, step 2 in Lab 01). Questions and Submit follow, as in AGENTS.md.

### Optional parts

A lab can have an optional part, as Lab 03 has its Part 5, Spectral leakage. AGENTS.md has the general rules, with one exception for notebook labs: the optional part comes after the other parts but just before "Check your work", which stays last because the check cell has to be the notebook's last cell. It's marked "(optional)" in its heading (`## Part 5 (optional): Spectral leakage (F10)` in both the notebook and the page), it's left out of the time estimate or given its own time, and no required part depends on it. In a notebook lab, also:

- An optional part has no checks and no blanks.
- Its written-answer cells hold `*Optional: write your answer here.*` in place of `*Write your answer here.*`. The checker counts only cells that still say *Write your answer here.*, so it doesn't count these.
- Finishing names only the parts that aren't optional. Lab 03's says "none of your written-answer cells in Parts 1 to 4 still says *Write your answer here.*"

## Local docs preview

```bash
quarto preview docs
```

The preview runs at http://localhost:4200.

## Pull requests

Keep changes focused. For doc-only PRs, check navigation and math in the local preview when you can. Two workflows run on any PR that touches `docs/**`: `.github/workflows/site.yml` renders the site and the course PDF and runs `scripts/check_site.py` on every local link and anchor, and `.github/workflows/docs-link-check.yml` checks the links in the Markdown sources with lychee and checks that every image a page references exists.
