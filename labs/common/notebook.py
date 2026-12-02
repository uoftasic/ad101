"""Read and run a lab notebook, for its checker (checker.py).

The checker never runs your notebook file itself. run_copy() reads the saved
.ipynb, adds a few cells to a copy of it in memory, and runs that copy from
the top in a fresh kernel, as Restart and then Run All do in VS Code. The
added cells only record values: right after each code cell that gets checked,
the names that cell made, and at the end, the numbers in the answer cells.

What this file expects of a notebook:

- A code cell that gets checked has a fixed cell id, and its first line is a
  comment that says where it is, such as `# Part 3, step 4: build a sine`.
  A copied or re-made cell gets a new id, so the checker also looks for a
  code cell whose first line starts with that comment.
- An answer cell is a code cell whose first line starts `# Your answer (`
  and names the step, such as `# Your answer (Part 3, step 2: ...)`. It sets
  names to numbers; a name still set to None hasn't been answered yet.
- A written answer is a Markdown cell that holds only *Write your answer
  here.* until you replace it.
"""

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

WRITTEN_PLACEHOLDER = "*Write your answer here.*"

# Set while the checker runs its copy, so that the copy's own check cell
# (!python3 src/check.py) prints one line instead of starting another check.
GUARD = "AD101_CHECKER_RUNNING"

_MARK = "@@AD101-ANSWERS@@"

# The first cell added to the copy: _ad101_grab() saves the values of some
# names as numbers (or lists of numbers) where it can, and as text otherwise.
_GRAB = '''import numpy as _np
_ad101_probes = {}
def _ad101_grab(key, names):
    out = {}
    for n in names:
        if n in globals():
            v = globals()[n]
            if v is None:
                out[n] = None
                continue
            try:
                out[n] = _np.asarray(v, dtype=float).tolist()
            except Exception:
                out[n] = repr(v)
    _ad101_probes[key] = out
'''


@dataclass
class NotebookRun:
    """What the checker learned from running a copy of the notebook."""

    values: dict = field(default_factory=dict)   # cell id -> {name: value} just after that cell ran
    answers: dict = field(default_factory=dict)  # name -> value, after the whole notebook ran
    found: set = field(default_factory=set)      # ids of the checked code cells it found
    failed: set = field(default_factory=set)     # ids of the checked code cells that stopped with an error
    errors: list = field(default_factory=list)   # one line for every cell that stopped with an error
    unwritten: int = 0                           # written answers still saying "Write your answer here."
    note: str | None = None                      # said when the saved notebook's cells ran out of order


def unwritten_answers(nb) -> int:
    """How many written-answer cells still hold the placeholder."""
    return sum(1 for c in nb.cells if c.cell_type == "markdown" and c.source.strip() == WRITTEN_PLACEHOLDER)


def cell_label(nb, index) -> str:
    """'the Part 3, step 4 code cell' for a cell, from its first line or the heading above it."""
    first = (nb.cells[index].source.strip().splitlines() or [""])[0]
    for prefix, kind in (("# Your answer (", "answer"), ("# ", "code")):
        if first.startswith(prefix) and first[len(prefix):].startswith("Part "):
            return f"the {first[len(prefix):].split(':')[0]} {kind} cell"
    for cell in reversed(nb.cells[:index]):
        if cell.cell_type == "markdown" and cell.source.startswith("## "):
            return f"the cell under {cell.source.splitlines()[0][3:]} that starts `{first}`"
    return f"cell {index + 1}"


def find_code_cell(nb, cell_id, where):
    """The index of the code cell with this id, or else of the one that starts `# {where}:`."""
    for i, c in enumerate(nb.cells):
        if c.cell_type == "code" and c.get("id") == cell_id:
            return i
    for i, c in enumerate(nb.cells):
        if c.cell_type == "code" and c.source.lstrip().startswith(f"# {where}:"):
            return i
    return None


def order_note(nb):
    """Say so if the saved notebook's cells were run out of order."""
    ran = [(i, c.execution_count) for i, c in enumerate(nb.cells)
           if c.cell_type == "code" and c.get("execution_count")]
    for (i, a), (j, b) in zip(ran, ran[1:]):
        if b < a:
            return (f"NOTE: in your saved notebook, {cell_label(nb, i)} was last run after {cell_label(nb, j)}, "
                    "which is below it. The checker runs every cell from the top, so if a result here differs "
                    "from what you see, click Restart, then Run All, in the notebook's toolbar and look again.")
    return None


def run_copy(path, record_after, answers, timeout=180) -> NotebookRun:
    """Run a copy of the notebook at path from the top in a fresh kernel.

    record_after lists (cell id, where, names) for each code cell to check:
    the names to record just after that cell runs. answers lists the names to
    record once the whole notebook has run. A cell that stops with an error
    doesn't stop the run; the cells after it still run.
    """
    import nbformat
    from nbclient import NotebookClient

    saved = nbformat.read(path, as_version=4)
    nb = nbformat.read(path, as_version=4)
    run = NotebookRun(unwritten=unwritten_answers(saved), note=order_note(saved))

    # Tag every cell with its place in the saved notebook, then add the
    # recording cells, so that error messages can name cells as you see them.
    for i, cell in enumerate(nb.cells):
        cell.metadata["ad101_index"] = i
    for cell_id, where, names in record_after:
        i = find_code_cell(nb, cell_id, where)
        if i is not None:
            nb.cells[i].metadata["ad101_check"] = cell_id
            nb.cells.insert(i + 1, nbformat.v4.new_code_cell(f"_ad101_grab({cell_id!r}, {list(names)!r})"))
    nb.cells.insert(0, nbformat.v4.new_code_cell(_GRAB))
    nb.cells.append(nbformat.v4.new_code_cell(
        "import json as _json\n"
        f"_ad101_grab('answers', {list(answers)!r})\n"
        f"print({_MARK!r} + _json.dumps(_ad101_probes))\n"))

    os.environ[GUARD] = "1"
    client = NotebookClient(nb, timeout=timeout, kernel_name="python3", allow_errors=True,
                            resources={"metadata": {"path": str(Path(path).resolve().parent)}})
    client.execute(stderr=subprocess.DEVNULL)

    for cell in nb.cells[1:-1]:
        if "ad101_index" not in cell.metadata:
            continue  # a recording cell
        checked = cell.metadata.get("ad101_check")
        if checked:
            run.found.add(checked)
        for out in cell.get("outputs", []):
            if out.output_type != "error":
                continue
            if checked:
                run.failed.add(checked)
            label = cell_label(saved, cell.metadata["ad101_index"])
            label = label[0].upper() + label[1:]
            if out.ename == "BlankError":
                # The cell's own output already said what to do about a blank.
                run.errors.append(f"{label}: {out.evalue.split('  Replace each')[0]}")
            else:
                run.errors.append(f"{label}: {out.ename}: {out.evalue}")

    for out in nb.cells[-1].get("outputs", []):
        text = out.get("text", "")
        if _MARK in text:
            probes = json.loads(text.split(_MARK, 1)[1])
            run.answers = probes.pop("answers", {})
            run.values = probes
    return run
