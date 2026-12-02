# Python in the workbench

Each AD101 lab is a Jupyter notebook, which you run in VS Code with your `workspace` folder open in its Dev Container, the workbench you set up in IC101. This page collects what the lab pages say about the notebooks, so that you can look something up without going back to the lab that explained it. [Lab 01](../labs/lab-01-signal-explorer-overview.md), Part 1, adds the course to your workspace and opens your first notebook.

## Where the notebooks are

In Lab 01, Part 1, `mod add ad101` clones the course into your workspace's `modules/ad101` folder. Each lab has its own folder under `modules/ad101/labs/`, which you open in VS Code's Explorer, and its notebook is in that folder:

| Lab | Folder | Notebook |
|---|---|---|
| [Lab 01: Signal explorer](../labs/lab-01-signal-explorer-overview.md) | `lab-01-signal-explorer` | `lab-01.ipynb` |
| [Lab 02: Harmonic builder](../labs/lab-02-harmonic-builder-overview.md) | `lab-02-harmonic-builder` | `lab-02.ipynb` |
| [Lab 03: Spectrum detective](../labs/lab-03-spectrum-detective-overview.md) | `lab-03-spectrum-detective` | `lab-03.ipynb` |
| [Lab 04: RC filter and Bode](../labs/lab-04-rc-bode-overview.md) | `lab-04-rc-bode` | `lab-04.ipynb` |
| [Lab 05: Signal workshop](../labs/lab-05-signal-workshop-overview.md) | `lab-05-signal-workshop` | `lab-05.ipynb` |

If a lab's notebook isn't in its folder, your copy of AD101 is older than the lab. Update it as in [Lab 01, Part 1, step 2](../labs/lab-01-signal-explorer-overview.md#part-1-load-the-course-and-open-the-notebook).

A notebook is a file in your `workspace` folder, which is `/foss/designs` in the container. VS Code saves your changes to it about a second after you stop typing, so your work is on your laptop, and it survives a rebuild of the container.

## Running a notebook

[How the notebook works](../labs/lab-01-signal-explorer-overview.md#how-the-notebook-works), in Lab 01, explains cells, blanks, answer cells and the kernel. In short:

- When you open a notebook, run the setup cell, the code cell under Setup, before any other. If you click **Restart** on its own, run the setup cell again.
- **Shift+Enter** runs the cell you're in and moves on to the next one.
- The kernel remembers only the cells you've run since it started, in the order you ran them. If you've edited a cell above, or run cells out of order, click **Restart** and then **Run All** in the toolbar at the top of the notebook.
- When you come back to a notebook another day, it still shows its outputs, but the kernel starts with nothing in memory, so click **Run All**.

## The checker

The last cell of every notebook, `!python3 src/check.py`, runs the lab's checker. The checker reads the saved notebook, runs a copy of it from the top in a fresh kernel, and prints a line for each check, starting `PASS`, `FAIL` or `EMPTY`. `EMPTY` means an answer still holds `None`. An `ERROR` line names a cell that stopped with an error in the checker's run, and makes the result `FAIL`. If the same check fails a second time, its line adds a hint. The "Check your work" part of each lab says what its checker marks, and how close each reading has to be.

## Common errors

| What you see | What to do |
|---|---|
| `BlankError: Line 5 of this cell has a blank (___) to fill in:` | Fill in the blank on the line that the message names, and run the cell again |
| `NameError: name '…' is not defined` | A cell that this one needs hasn't run since the kernel started. Click **Restart**, then **Run All**, or run the setup cell and then the cells above this one |
| The checker's report has `ERROR` lines | Fix the cell named in the first one, and run the check cell again. A later line such as `needs the Part 1, step 1 cell to run without an error first` goes away with it |
| The check cell's output is in a box with its own scroll bar | The box is scrolled to the end. Scroll up in it to see the first lines |

For anything else about VS Code, Docker or `mod`, see IC101's [Troubleshooting](https://uoftasic.com/ic101/reference/troubleshooting.html) page.

## Related

- [IC101: The workbench in VS Code](https://uoftasic.com/ic101/guide/workbench.html)
- [Getting started](../guide/getting-started.md)
