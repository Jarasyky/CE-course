"""Shared look of all generated figures. Change it here, then `make figures N=<n>`.

Colours: HOT = heat in / hot, COLD = heat out / cold, INK = everything else.
Fills: WORK green, two-phase region light blue, heat light red or grey.
A figure is drawn at the size it has on the slide, so 18 pt here is 18 pt there.
"""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

HOT, COLD, INK, GREY, GRID = "#C8372D", "#008ECF", "#222222", "#808080", "#E2E2E2"
ALT = "#7A3E9D"           # a second curve that is neither hot nor cold
PRIMARY = "#E07B00"        # primary circuit of a nuclear plant
WATER = "#1F3F77"          # condensate and feedwater in schemes, so cooling water can be COLD
WORK, WORK2 = "#D3EBCB", "#93CF85"     # work as an area, in every figure; WORK2 = extra work
COLUMN = (6.2, 5.0)       # one column of a two-column slide [in]
WIDE = (12.7, 5.1)        # whole slide
CAPTION = (12.7, 3.9)     # whole width, under two or three lines of text
LW = 3

mpl.rcParams.update({
    "font.family": "Liberation Sans", "font.size": 18,
    "mathtext.fontset": "custom", "mathtext.rm": "Liberation Sans",
    "mathtext.it": "Liberation Sans:italic", "mathtext.bf": "Liberation Sans:bold",
    "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK, "axes.linewidth": 1.3,
    "xtick.color": INK, "ytick.color": INK, "xtick.labelsize": 17, "ytick.labelsize": 17,
    "lines.linewidth": LW, "lines.solid_capstyle": "round",
    "svg.fonttype": "path", "svg.hashsalt": "ce",      # same input -> same file
})


def num(x, d=0):
    """Czech number: decimal comma, thin space in thousands."""
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def values(a, x=(), y=()):
    """Put real values on the axes as "symbol = value". x, y: (value, symbol, text) triples.

    A fourth item "low" moves an x label one line down, where two would collide.
    """
    def label(s, t, low=""):
        return ("\n" if low else "") + (f"{s} = {t}" if s else t)
    a.set_xticks([v for v, *_ in x], [label(*r) for _, *r in x])
    a.set_yticks([v for v, *_ in y], [label(*r) for _, *r in y])
    a.tick_params(length=5, width=1.3)
    a.grid(color=GRID, lw=1)
    a.set_axisbelow(True)


def axes(a, xlabel, ylabel, xlim, ylim):
    a.set(xlim=xlim, ylim=ylim)
    a.set_xlabel(xlabel, loc="right")
    a.set_title(ylabel, loc="left", fontsize=18, pad=10)


def point(a, x, y, name, dx=0, dy=0, guides=True):
    """State point with its number and guide lines to both axes. dx, dy in points."""
    if guides:
        a.plot([a.get_xlim()[0], x, x], [y, y, a.get_ylim()[0]], color=GREY, lw=1.2, ls=(0, (5, 4)), zorder=1)
    a.plot(x, y, "o", ms=9, color=INK, zorder=8, clip_on=False)
    a.annotate(name, (x, y), (dx, dy), textcoords="offset points", ha="center", va="center",
               weight="bold", size=20, zorder=9)


def curve(a, x, y, color, arrow=.5, **kw):
    a.plot(x, y, color=color, zorder=3, **kw)
    if arrow:
        i = int(len(x) * arrow)
        a.annotate("", (x[i + 1], y[i + 1]), (x[i - 1], y[i - 1]), zorder=4,
                   arrowprops=dict(arrowstyle="-|>,head_width=.4,head_length=.75", color=color, lw=LW / 2))


def save(fig, deck, name):
    out = Path(__file__).parent.parent / "decks" / f"{deck:02d}" / "img" / f"{name}.svg"
    fig.savefig(out, transparent=True, metadata={"Date": None})
    plt.close(fig)
    print(out.relative_to(Path(__file__).parent.parent))
