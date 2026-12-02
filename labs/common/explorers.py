"""Parts for the explorers in the AD101 lab notebooks.

An explorer is a plot with sliders (or other controls) under or beside it,
in the output of a notebook cell. Each lab's src/nb_explorers.py builds its own
explorers from these parts:

    new_figure()     an empty matplotlib figure that ipympl draws in the notebook
    plot(...)        new_figure() with one set of axes in the course's style
    readout_box(ax)  the box of numbers in the plot's top-left corner
    slider(...)      one ipywidgets slider
    connect(...)     calls update() whenever a control moves
    stack(fig, ...)  the plot with its controls under it, as one widget

The figures are made without pyplot, so a later cell's plt.plot() can't draw
on top of an explorer.

An explorer's update function, which connect() calls when a control moves,
should change the line data and the readout text and then call
fig.canvas.draw_idle(). ipympl renders one frame at a time and asks the
kernel for the next one only after the browser has shown the last, so a fast
drag can't pile up redraws.
"""

from __future__ import annotations

import ipywidgets as widgets
from ipympl.backend_nbagg import Canvas, FigureManager
from matplotlib.figure import Figure

from common.adsig import house_style


def new_figure(figsize=(8, 3.6)):
    """An empty Figure on an ipympl canvas, with the toolbar and no title bar."""
    fig = Figure(figsize=figsize)
    canvas = Canvas(fig)
    FigureManager(canvas, 0)
    canvas.header_visible = False
    canvas.toolbar_visible = True
    return fig


def plot(title, ylim, xlabel="Time (ms)", ylabel="Voltage (V)", figsize=(8, 3.6)):
    """A new figure with one set of axes in the course's style. Returns (fig, ax)."""
    fig = new_figure(figsize)
    ax = fig.add_subplot()
    house_style(ax)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.set_ylim(*ylim)
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.15, top=0.9)
    return fig, ax


def readout_box(ax):
    """An empty text box in the top-left corner of ax. Set its text with .set_text()."""
    return ax.text(
        0.02,
        0.95,
        "",
        transform=ax.transAxes,
        va="top",
        fontsize=9,
        family="monospace",
        bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.7),
    )


def slider(description, lo, hi, value, step, fmt=".2f"):
    """A slider from lo to hi in steps of step, starting at value.

    fmt is how the number to its right is shown: ".2f" for 1.00, ".0f" for 100.
    """
    return widgets.FloatSlider(
        value=value,
        min=lo,
        max=hi,
        step=step,
        description=description,
        readout_format=fmt,
        continuous_update=True,
        style={"description_width": "90px"},
        layout=widgets.Layout(width="600px"),
    )


def connect(update, *controls):
    """Call update whenever one of the controls changes, and once now to draw the start.

    A change calls update(change), with what changed, and the first call is
    update() with nothing, so write it as def update(_=None).
    """
    for control in controls:
        control.observe(update, names="value")
    update()


def stack(fig, *controls):
    """The figure with its controls under it, as one widget to display()."""
    return widgets.VBox([fig.canvas, *controls])
