# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv7 (the three circuits are used in cv8 too)."""
import shutil

import numpy as np
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as P

import scheme as sch
from style import COLD, GREY, HOT, INK, PRIMARY, WATER, save


def okruhy():
    """VVER: pressurised-water reactor with horizontal steam generators. Colours as in the Rankine scheme of cv6: steam red, condensate and
    feedwater dark blue, cooling water light blue; the primary circuit is orange. 1-4 = states of the cycle."""
    fig, a = sch.canvas(6.2, 5.0)
    # containment
    a.add_patch(PathPatch(P([(.1, .95), (.1, 3.7), (.1, 4.9), (3.12, 4.9), (3.12, 3.7), (3.12, .95), (.1, .95)],
                            [P.MOVETO, P.LINETO, P.CURVE4, P.CURVE4, P.CURVE4, P.LINETO, P.CLOSEPOLY]), fc="none", ec=GREY, lw=5, zorder=1))
    # primary
    sch.pipe(a, [(.75, 2.88), (1.65, 2.88)], PRIMARY, arrows=(.35,))
    sch.pipe(a, [(1.28, 2.88), (1.28, 3.5)], PRIMARY, arrows=())
    sch.pipe(a, [(1.65, 2.46), (1.28, 2.46), (1.28, 1.7), (.75, 1.7)], PRIMARY, arrows=(.9,))
    sch.box(a, .3, 1.5, .62, 1.75, .28); a.add_patch(Rectangle((.42, 1.85), .38, .8, fc=PRIMARY, alpha=.35, lw=0, zorder=5))
    for x in (.5, .61, .72):
        a.plot([x, x], [2.3, 3.55], color=INK, lw=1.8, zorder=6)
    sch.condenser(a, 1.1, 3.36, .36, .66, .36, PRIMARY, .16)               # pressuriser: water below, steam cushion above
    sch.pump(a, 1.28, 2.02, -90, .2)
    sch.condenser(a, 1.6, 2.3, 1.38, 1.02, .72, WATER, .24)             # steam generator: tubes under water, steam above
    sch.tube(a, [(1.6, 2.88), (2.75, 2.88), (2.75, 2.74), (1.8, 2.74), (1.8, 2.6), (2.75, 2.6), (2.75, 2.46), (1.6, 2.46)], PRIMARY)
    # secondary
    sch.pipe(a, [(2.29, 3.3), (2.29, 3.75), (3.5, 3.75)], HOT, arrows=(.72,))
    sch.turbine(a, 3.5, 3.75, .8, .5, 1.05); sch.generator(a, 4.3, 4.85, 3.75)
    sch.pipe(a, [(4.12, 3.35), (4.12, 2.5)], WATER, arrows=(.72,))
    sch.pipe(a, [(4.12, 1.66), (4.12, 1.25), (2.8, 1.25), (2.8, 2.45)], WATER, arrows=(.78,)); sch.pump(a, 3.55, 1.25, 180, .2)
    sch.condenser(a, 3.55, 1.65, 1.15, .9, .16, WATER); sch.tube(a, [(4.7, 2.38), (3.75, 2.38), (3.75, 2.24), (4.5, 2.24), (4.5, 2.1), (3.75, 2.1), (3.75, 1.96), (4.7, 1.96)])
    # tertiary
    sch.pipe(a, [(4.7, 2.38), (5.6, 2.38)], COLD, arrows=(.35,)); sch.pipe(a, [(5.35, .95), (5.0, .95), (5.0, 1.96), (4.7, 1.96)], COLD, arrows=(.735,))
    sch.pump(a, 5.0, 1.4, 90, .2); sch.tower(a, 5.66, .8, .96, 2.0)
    for x in (5.5, 5.65, 5.8):
        a.plot(x + .04 * np.sin(np.linspace(0, 6, 30)), np.linspace(2.9, 3.25, 30), color=GREY, lw=1.8)
    for x, y, n, dx, dy in ((4.12, 1.25, "1", .2, -.12), (2.8, 1.25, "2", -.2, .02), (2.29, 3.75, "3", -.2, .04), (4.12, 3.02, "4", -.2, 0)):
        sch.state(a, x, y, n, dx, dy)
    # names
    t = sch.label
    t(a, .62, 1.3, "reaktor", 15); t(a, 1.5, 4.18, "kompenzátor objemu", 14); t(a, 2.15, 2.13, "parogenerátor", 14)
    t(a, 1.61, 4.82, "kontejnment", 14, color=GREY); t(a, 3.85, 4.5, "turbína", 15); t(a, 4.85, 4.2, "generátor", 15, ha="left")
    t(a, 4.2, 2.73, "kondenzátor", 14, ha="left"); t(a, 5.58, .6, "chladicí věž", 15)
    for x, n, c in ((1.45, "primární", PRIMARY), (3.4, "sekundární", WATER), (5.3, "terciální", COLD)):
        t(a, x, .2, n, 18, color=c, weight="bold")
    save(fig, 7, "tri-okruhy")


okruhy()
root = __import__("pathlib").Path(__file__).parent.parent / "decks"
shutil.copy(root / "07/img/tri-okruhy.svg", root / "08/img/tri-okruhy.svg")
