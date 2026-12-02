"""The ___ blank in the code cells of the AD101 lab notebooks.

A cell with a blank left in it stops at the first line that calculates
with the blank's value, in arithmetic, a comparison such as <, a numpy
function or an f-string, for example. Instead of a long error message from numpy, it
prints which lines of the cell still have a ___ in them, and the first of
those lines. (The kernel normally uses the name ___ for an earlier cell's
output. Once the setup cell has imported this ___, it leaves the name
alone.)

Each lab's setup cell imports ___ from its src/blanks.py, which takes it
from here.
"""

from __future__ import annotations

import linecache
import sys


class BlankError(Exception):
    """A ___ in a code cell hasn't been filled in yet."""

    def __init__(self, where, line=""):
        self.lines = [where] + ([f"    {line}"] if line else []) + [
            "Replace each ___ as its # TODO comment says, then run the cell again."]
        super().__init__("  ".join(s.strip() for s in self.lines))

    def _render_traceback_(self):
        # IPython shows these lines in place of a traceback.
        return [f"BlankError: {self.lines[0]}", *self.lines[1:]]


def _stop(*_args, **_kwargs):
    frame = sys._getframe(1)
    while frame is not None and frame.f_globals.get("__name__") != "__main__":
        frame = frame.f_back
    if frame is None:
        raise BlankError("This cell has a blank (___) to fill in.")
    # A function defined in an earlier cell runs that cell's code, so its
    # blank is in that cell, not in the cell that called the function.
    cell, outer = "this cell", frame.f_back
    while outer is not None:
        if outer.f_globals is frame.f_globals and outer.f_code.co_filename != frame.f_code.co_filename:
            cell = f"the cell that defines {frame.f_code.co_name}()"
        outer = outer.f_back
    # The line that used the blank may not be the blank itself (period_s = ___
    # only fails at the print below it), so name every line that still has one.
    lines = linecache.getlines(frame.f_code.co_filename)
    blanks = [(n, text.strip()) for n, text in enumerate(lines, 1) if "___" in text]
    if not blanks:
        blanks = [(frame.f_lineno, lines[frame.f_lineno - 1].strip() if lines else "")]
    numbers = [str(n) for n, _ in blanks]
    if len(blanks) == 1:
        where = f"Line {numbers[0]} of {cell} has a blank (___) to fill in:"
    else:
        listed = ", ".join(numbers[:-1]) + " and " + numbers[-1]
        where = f"Lines {listed} of {cell} have blanks (___) to fill in. The first is:"
    raise BlankError(where, blanks[0][1])


class _Blank:
    def __repr__(self):
        return "___"

    __str__ = __repr__

    # Arithmetic, <, <=, >, >=, float(), int(), bool(), format() and f-strings,
    # indexing, calls and numpy all stop here. == and != don't (unless a numpy
    # array is on the other side), and neither do print(), str() and
    # list.append(). An attribute such as ___.max stops the cell with a plain
    # AttributeError instead.
    __add__ = __radd__ = __sub__ = __rsub__ = __mul__ = __rmul__ = _stop
    __truediv__ = __rtruediv__ = __floordiv__ = __rfloordiv__ = _stop
    __mod__ = __rmod__ = __pow__ = __rpow__ = __neg__ = __pos__ = __abs__ = _stop
    __lt__ = __le__ = __gt__ = __ge__ = _stop
    __float__ = __int__ = __index__ = __bool__ = __len__ = __iter__ = _stop
    __call__ = __getitem__ = __format__ = __round__ = _stop
    __array__ = __array_ufunc__ = __array_function__ = _stop


___ = _Blank()
