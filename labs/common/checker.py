"""The checker behind the last cell of every AD101 lab notebook.

A lab's src/check.py lists what to check, in the notebook's order, and hands
the list to main(). There are four kinds of check:

    Predict(name, where)            a prediction: any number passes
    Measure(name, where, expected, tolerance, look_again, hint)
                                    a number you read off a plot or a readout
    Code(cell_id, where, names, check, hint)
                                    a code cell, checked by what it makes
    Custom(where, check, answers)   anything else, written in the lab's check.py

`where` is the step that the check belongs to, such as "Part 3, step 2".

main() runs a copy of the notebook (see notebook.py) and prints its report:

- an ERROR line for each cell that stopped with an error;
- a line for each check (a Custom check can print several): PASS, FAIL, or
  EMPTY when an answer hasn't been filled in yet;
- how many written answers still say "Write your answer here.", if any;
- the result, PASS only when every line is PASS and there are no ERROR
  lines:

    Result: PASS (31 passed, 0 failed, 0 still empty)

How many times each check has failed since it last passed is kept in the
lab's results/check-attempts.json. From the second such failure on, a FAIL
line that has a hint adds it. A PASS resets the count; an EMPTY leaves it as
it is.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

import numpy as np

from common.notebook import GUARD, NotebookRun, run_copy


# ---------------------------------------------------------------------------
# One line of the report
# ---------------------------------------------------------------------------


@dataclass
class Row:
    """One line of the report: PASS, FAIL or EMPTY, what it's about, and a message.

    A FAIL with a hint gets the hint added if the same check has failed
    since it last passed.
    """

    status: str
    name: str
    message: str
    hint: str = ""


# ---------------------------------------------------------------------------
# Tolerances
# ---------------------------------------------------------------------------


def plot_reading(value, floor, fraction=0.05):
    """Tolerance for a number read off a plot by eye: 5 % of it, but never under floor."""
    return max(fraction * abs(value), floor)


def plot_time(ms):
    """Tolerance for a time read off a plot: 5 %, but never under 0.15 ms."""
    return plot_reading(ms, 0.15)


def plot_volts(v):
    """Tolerance for a voltage read off a plot: 5 %, but never under 0.05 V."""
    return plot_reading(v, 0.05)


# ---------------------------------------------------------------------------
# Reading recorded values
# ---------------------------------------------------------------------------


def is_number(x):
    """True for a finite int or float (and not True or False)."""
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def fmt(x):
    """A number as the report shows it, such as 2.27 or 10; anything else as text."""
    return f"{x:g}" if is_number(x) else str(x)


def number(values, name):
    """values[name] as a float, or None if it isn't a single number."""
    x = values.get(name)
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def array(values, name):
    """values[name] as a numpy array, or None if it isn't a list of numbers."""
    x = values.get(name)
    return np.asarray(x, dtype=float) if isinstance(x, list) else None


# ---------------------------------------------------------------------------
# The four kinds of check
# ---------------------------------------------------------------------------

_MISSING = "isn't defined. Its answer cell may be deleted, or not run."


@dataclass
class Predict:
    """A prediction in an answer cell.

    Any number passes. None, or anything else that isn't a number, is EMPTY,
    and a name that isn't defined at all is a FAIL. count is how many numbers
    it holds, for a list such as [None, None].
    """

    name: str
    where: str
    count: int = 1

    def answer_names(self):
        return [self.name]

    def grade(self, run: NotebookRun):
        got = run.answers.get(self.name, "missing")
        values = got if isinstance(got, list) else [got]
        if got == "missing":
            yield Row("FAIL", self.name, _MISSING)
        elif len(values) != self.count or not all(is_number(v) for v in values):
            what = f"{self.count} numbers" if self.count > 1 else "a number"
            yield Row("EMPTY", self.name,
                      f"needs {what}. Write your prediction in the {self.where} answer cell. Any number counts.")
        else:
            yield Row("PASS", self.name, f"{fmt(got)} (a prediction, so it isn't marked)")


@dataclass
class Measure:
    """A number read off a plot or a readout, in an answer cell.

    It passes within tolerance of expected. look_again says where to look
    when it fails; hint is added once it has failed since it last passed.
    """

    name: str
    where: str
    expected: float
    tolerance: float
    look_again: str
    hint: str

    def answer_names(self):
        return [self.name]

    def grade(self, run: NotebookRun):
        got = run.answers.get(self.name, "missing")
        if got == "missing":
            yield Row("FAIL", self.name, _MISSING)
        elif got is None:
            yield Row("EMPTY", self.name, f"is still None. Measure it and put the number in the {self.where} answer cell.")
        elif not is_number(got):
            yield Row("FAIL", self.name, f"is {got}, not a number. Write just the number, without the unit.")
        elif abs(got - self.expected) <= self.tolerance + 1e-9:
            yield Row("PASS", self.name, fmt(got))
        else:
            yield Row("FAIL", self.name, f"is {fmt(got)}. {self.look_again}", self.hint)


@dataclass
class Code:
    """A code cell, checked by what it makes rather than by its text.

    names are recorded just after the cell runs, and check(values) gets them
    as a dict. It returns None if they're right, or else what's wrong, which
    the report shows with hint added once it has failed since it last passed.
    """

    cell_id: str
    where: str
    names: list
    check: Callable[[dict], str | None]
    hint: str

    def answer_names(self):
        return []

    def grade(self, run: NotebookRun):
        key = f"code:{self.cell_id}"
        if self.cell_id not in run.found:
            yield Row("FAIL", key, f"can't find the code cell that starts `# {self.where}:`. "
                                   "Check that its first line is still that comment.")
        elif self.cell_id in run.failed:
            yield Row("FAIL", key, "stopped with an error (see above), so its results can't be checked yet.")
        else:
            problem = self.check(run.values.get(self.cell_id, {}))
            if problem is None:
                yield Row("PASS", key, "your code gives the right result")
            else:
                yield Row("FAIL", key, problem, self.hint)


@dataclass
class Custom:
    """A check written in the lab's own check.py.

    check(run) gets the NotebookRun and yields a Row for each line of the
    report. answers lists the answer names it reads from run.answers, so that
    the checker records them. It can also read run.values[cell_id], which
    holds the names that the Code check for that cell lists, and it should
    look at run.failed first, in case that cell stopped with an error.
    """

    where: str
    check: Callable[[NotebookRun], Iterable[Row]]
    answers: list

    def answer_names(self):
        return list(self.answers)

    def grade(self, run: NotebookRun):
        yield from self.check(run)


# ---------------------------------------------------------------------------
# Failed attempts and hints
# ---------------------------------------------------------------------------


class Attempts:
    """How many times each check has failed since it last passed, kept in a JSON file."""

    def __init__(self, path: Path):
        self.path = path
        try:
            self.counts = json.loads(path.read_text())
        except (OSError, ValueError):
            self.counts = {}

    def failed_before(self, name):
        return self.counts.get(name, 0) >= 1

    def record(self, row):
        # Only a FAIL that has a hint counts. The others, such as "stopped
        # with an error", aren't a wrong answer, and counting them would show
        # a hint with the first real wrong answer.
        if row.status == "FAIL" and row.hint:
            self.counts[row.name] = self.counts.get(row.name, 0) + 1
        elif row.status == "PASS":
            self.counts.pop(row.name, None)

    def save(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.counts, indent=1) + "\n")
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Running the checks
# ---------------------------------------------------------------------------


def main(checks, lab: Path, notebook: str, title: str, seconds=10, timeout=180, argv=None) -> int:
    """Check a notebook in the lab folder `lab` and print the report.

    notebook is the file checked when none is given on the command line, and
    title names the lab in --help. seconds is how long the run takes, roughly,
    for the message at the start, and timeout is how many seconds a single
    cell may run in the checker's copy. Returns 0 when the result is PASS.
    """
    parser = argparse.ArgumentParser(description=f"Check your {title} notebook")
    parser.add_argument("notebook", nargs="?", type=Path, default=lab / notebook,
                        help=f"the notebook to check (default: {notebook} in the lab folder)")
    args = parser.parse_args(argv)

    if os.environ.get(GUARD):
        print("(The checker is running this notebook, so this cell does nothing.)")
        return 0
    if not args.notebook.is_file():
        print(f"Can't find {args.notebook}. Run this from the lab folder, or give the notebook's path.")
        return 2

    print(f"Checking {args.notebook.name}: running a copy of the saved file from the top in a fresh kernel.")
    print(f"Your notebook isn't changed. This takes about {seconds} seconds.\n")
    record_after = [(c.cell_id, c.where, c.names) for c in checks if isinstance(c, Code)]
    answers = [name for c in checks for name in c.answer_names()]
    run = run_copy(args.notebook, record_after, answers, timeout)

    for e in run.errors:
        print(f"ERROR  {e}")
    if run.errors:
        print()

    attempts = Attempts(lab / "results" / "check-attempts.json")
    lines = []
    rows = []
    for check in checks:
        for row in check.grade(run):
            message = row.message
            if row.status == "FAIL" and row.hint and attempts.failed_before(row.name):
                message += f" Hint: {row.hint}"
            lines.append((row.status, check.where, row.name, message))
            rows.append(row)
    where_width = max((len(w) for _, w, _, _ in lines), default=0)
    name_width = max((len(n) for _, _, n, _ in lines), default=0)
    for status, where, name, message in lines:
        print(f"{status:5}  {where:{where_width}}  {name:{name_width}}  {message}")
    for row in rows:
        attempts.record(row)
    attempts.save()

    counts = {s: sum(1 for line in lines if line[0] == s) for s in ("PASS", "FAIL", "EMPTY")}
    print()
    if run.unwritten:
        print(f"Written answers: {run.unwritten} still say \"Write your answer here.\" "
              "They aren't marked, but write them before you finish.")
    ok = counts["FAIL"] == 0 and counts["EMPTY"] == 0 and not run.errors
    print(f"Result: {'PASS' if ok else 'FAIL'} ({counts['PASS']} passed, {counts['FAIL']} failed, "
          f"{counts['EMPTY']} still empty)")
    return 0 if ok else 1
