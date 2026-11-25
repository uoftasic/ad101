"""The ___ blank in lab-01.ipynb's code cells.

A cell with a blank left in it stops at the first line that uses ___ and
prints which line that is, instead of a numpy traceback. IPython leaves a
user-assigned ___ alone, so it doesn't get replaced by output history.
"""

from __future__ import annotations

import linecache
import sys


class BlankError(Exception):
    """A ___ in a code cell hasn't been filled in yet."""

    def _render_traceback_(self):
        # IPython shows these lines in place of a traceback.
        return [f"BlankError: {self}"]


def _stop(*_args, **_kwargs):
    frame = sys._getframe(1)
    while frame is not None and frame.f_globals.get("__name__") != "__main__":
        frame = frame.f_back
    where = "This cell"
    if frame is not None:
        line = linecache.getline(frame.f_code.co_filename, frame.f_lineno).strip()
        where = f"Line {frame.f_lineno} of this cell"
        where += f" ({line})" if line else ""
    raise BlankError(
        f"{where} has a blank (___) to fill in."
        "  Replace the ___ as the # TODO comment says, then run the cell again."
    )


class _Blank:
    def __repr__(self):
        return "___"

    __str__ = __repr__

    # Arithmetic, comparisons, conversions, formatting and numpy all stop here.
    __add__ = __radd__ = __sub__ = __rsub__ = __mul__ = __rmul__ = _stop
    __truediv__ = __rtruediv__ = __floordiv__ = __rfloordiv__ = _stop
    __mod__ = __rmod__ = __pow__ = __rpow__ = __neg__ = __pos__ = __abs__ = _stop
    __lt__ = __le__ = __gt__ = __ge__ = _stop
    __float__ = __int__ = __index__ = __bool__ = __len__ = __iter__ = _stop
    __call__ = __getitem__ = __format__ = __round__ = _stop
    __array__ = __array_ufunc__ = __array_function__ = _stop


___ = _Blank()
