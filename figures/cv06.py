# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*", "CoolProp==7.*"]
# ///
"""Figures for cv6: ideal Rankine cycles from the steam tables. Condenser 6 kPa (36 °C) except in example 2."""
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import scheme as sch
from steam import PC, SC, T_SAT, TC, Rankine, isobar, w
from style import CAPTION, WIDE, COLD, COLUMN, GREY, HOT, INK, WATER, WORK, WORK2, axes, curve, num, point, save, values

DECKS = Path(__file__).parent.parent / "decks"
PK = .006
SAT, SUP = Rankine(5, PK), Rankine(5, PK, 500)
# fills: two-phase region blue, work green on top of it, grid and guide lines still visible
NOTE = dict(size=14, color=GREY, va="center")


def same(t):
    return np.asarray(t, float)


def sat_below(x, t, y):
    """Entropy where the saturation curve (x = 0 or 1), prolonged straight from t, reaches the height y."""
    s0, s1 = float(w("s", t=t, x=x)), float(w("s", t=t + 5, x=x))
    return s0 + (s1 - s0) / 5 * (y - t)


def frame(a, smax, tmax, tmin=-95, low=0):
    axes(a, "s [kJ/(kg·K)]", "t [°C]", (-.45, smax), (tmin, tmax))
    ts = np.r_[max(low, T_SAT[0]), T_SAT[T_SAT > low + .1]]                  # saturation curve from `low` up
    l, g = w("s", t=ts, x=0), w("s", t=ts, x=1)
    s, t = [*l, *g[::-1]], [*ts, *ts[::-1]]
    if low:                                                         # run on smoothly to the frame
        s = [sat_below(0, low, tmin), *s, sat_below(1, low, tmin)]; t = [tmin, *t, tmin]
    a.fill(s, t, color=COLD, alpha=.15, lw=0, zorder=.6); a.plot(s, t, color=GREY, lw=2, zorder=2)


def cycle(a, c, f=same):
    """Heat in red, pump and turbine black, heat out blue."""
    line = lambda s0, t0, s1, t1: (np.linspace(s0, s1, 50), np.linspace(t0, t1, 50))
    a.fill(c.outline[0], f(c.outline[1]), color=WORK, lw=0, zorder=.8)
    curve(a, c.heat[0], f(c.heat[1]), HOT, arrow=.3)
    curve(a, *line(c.s1, f(c.t1), c.s1, f(c.t2_drawn)), INK, arrow=0)
    if c.reheat:
        curve(a, *line(c.s3, c.t3, c.s3, c.reheat[1][0]), INK, arrow=.6); curve(a, *c.reheat, HOT, arrow=.6)
        curve(a, *line(c.s4, c.reheat[1][-1], c.s4, c.t1), INK)
    else:
        curve(a, *line(c.s4, f(c.t3), c.s4, f(c.t1)), INK)
    curve(a, *line(c.s4, f(c.t1), c.s1, f(c.t1)), COLD)


def ends(a, c, f=same, n=""):
    point(a, c.s1, f(c.t1), "1", -2, -16); point(a, c.s1, f(c.t2_drawn), "2", -14, 8, guides=False)
    point(a, c.s4, f(c.t1), "4" + n, 15, -13)


def rc_ts():
    fig, ax = plt.subplots(1, 2, figsize=WIDE, layout="constrained")
    for a, c, n, title in zip(ax, (SAT, SUP), ("", "'"), ("sytá pára", "přehřátá pára")):
        frame(a, 9.8, 700); a.set(xlim=(-.8, 9.8), box_aspect=1); cycle(a, c); ends(a, c, n=n)
        point(a, c.s3, c.t3, "3" + n, 14, 10)
        a.text(-.5, 650, title, weight="bold", va="center"); a.text(-.5, 590, f"η = {num(100 * c.eta, 1)} %", va="center")
        a.text(1.4, 190, "$Q_{in}$", color=HOT, ha="right", size=20)
        a.text((c.s1 + c.s3) / 2, -28, "$Q_{out}$", color=COLD, ha="center", va="center", size=20)
        a.text(c.s3 + .35, 225, "$W_{turbine}$", size=17); a.text(4.2, 150, "W", weight="bold", size=20, ha="center")
        a.annotate("$W_{pump}$", (c.s1 + .03, 60), (1.5, 66), va="center", size=16, arrowprops=dict(arrowstyle="-", color=INK, lw=1.2, shrinkA=0))
        yt = [(c.t1, "$t_1$", num(c.t1)), (SAT.t3, "$t_3$", num(SAT.t3))]
        if n:
            yt.append((c.t3, "$t_{3'}$", "500")); point(a, SAT.s3, SAT.t3, "3", -2, 17, guides=False)
        values(a, [(c.s1, "$s_1$", num(c.s1, 2)), (c.s3, "$s_3$" if not n else "$s_{3'}$", num(c.s3, 2))], yt)
    fig.text(.005, .03, "děj 1–2 není v měřítku", **NOTE)
    save(fig, 6, "rc-ts")


CLASSES = (("podkriticky", SUP), ("nadkriticky", Rankine(25, PK, 560, (5, 560))),
           ("ultranadkriticky", Rankine(32, PK, 620, (6, 620))))


def under(fig, text):
    """Grey remark on its own line under the diagram."""
    fig.supxlabel(text, x=.01, ha="left", size=15, color=GREY)


def deleni():
    """One figure per class, all with the same axes so they can be compared."""
    for name, c in CLASSES:
        fig, a = plt.subplots(figsize=COLUMN, layout="constrained")
        frame(a, 10.4, 830); a.set(xlim=(-.8, 10.4), box_aspect=1)
        a.plot(*isobar(PC + .01, TC - 60, 720), color=GREY, lw=1.6, ls=(0, (5, 3)))
        a.text(6.95, 735, "22,1 MPa", color=GREY, size=16, va="center")
        cycle(a, c); ends(a, c)
        point(a, SC, TC, "K", -2, 16 if not c.reheat else -16, guides=False); point(a, c.s3, c.t3, "3", 14 if not c.reheat else -14, 10)
        if c.reheat:
            point(a, c.s4, c.t3, "", guides=False)
            a.text(c.s4 + .25, c.t3 - 60, "přihřátí", color=HOT, size=17)
        a.text(-.5, 775, f"{num(c.p)} MPa, {num(c.t3)} °C", va="center"); a.text(-.5, 705, f"η = {num(100 * c.eta, 1)} %", va="center", weight="bold")
        a.text(3.9, 150, "W", ha="center", va="center", weight="bold", size=22)
        x = [(c.s1, "$s_1$", num(c.s1, 2)), (c.s3, "$s_3$", num(c.s3, 2) + ("" if c.reheat else "\n"))]     # same height for all three
        if c.reheat:
            x.append((c.s4, "$s_4$", num(c.s4, 2), "low"))
        values(a, x, [(c.t1, "$t_1$", num(c.t1)), (TC, "$t_K$", "374"), (c.t3, "$t_3$", num(c.t3))])
        under(fig, "děj 1–2 není v měřítku")
        save(fig, 6, f"rc-{name}")


def leto_zima():
    """Example 2. Boiler pressure isn't given; 10 MPa is used for the drawing only.

    Everything from 25 °C up is to scale. The winter line is drawn 5x further below, otherwise 15 and 25 °C
    would merge into one line; the saturation curve is prolonged straight down there.
    """
    L, Z = (Rankine(10, float(w("p", t=t, x=0)), 540) for t in (25, 15))
    f = lambda t: np.where(np.asarray(t) < 25, 25 - 5 * (25 - np.asarray(t, float)), t)
    fig, a = plt.subplots(figsize=COLUMN, layout="constrained"); frame(a, 10.4, 640, -105, 25); a.set_xlim(-1.3, 10.4)
    left = sat_below(0, 25, float(f(15)))
    y1, y2, Y1 = 25, L.t2_drawn, float(f(15)); Y2 = Y1 + y2 - y1          # summer 1, 2; winter 1', 2'
    a.fill([left, Z.s4, Z.s4, L.s1, L.s1, left], [Y1, Y1, y1, y1, y2, Y2], color=WORK2, lw=0, zorder=.8)
    cycle(a, L)
    dash = dict(ls=(0, (3, 1.5)), arrow=0)
    curve(a, np.linspace(Z.s4, left, 50), np.full(50, Y1), COLD, **dash)
    curve(a, np.linspace(left, L.s1, 50), np.linspace(Y2, y2, 50), HOT, **dash)
    a.plot([L.s4] * 2, [y1, Y1], color=INK); a.plot([left] * 2, [Y1, Y2], color=INK)
    point(a, L.s3, 540, "3", 14, 8)
    for x, y, name, dx, dy in ((L.s1, y1, "1", 11, -12), (L.s1, y2, "2", -8, 14), (left, Y1, "1'", 0, -16), (left, Y2, "2'", -15, 6),
                               (L.s4, y1, "", 0, 0), (Z.s4, Y1, "", 0, 0)):
        point(a, x, y, name, dx, dy, guides=False)
    a.text(L.s4 + .2, y1 - 1, "4 léto", va="center", weight="bold", size=17); a.text(L.s4 + .2, Y1 - 4, "4' zima", va="center", weight="bold", size=17)
    a.text(3.6, Y1 - 38, "práce navíc v zimě", ha="center", va="center", size=17)
    a.text(3.9, 150, "W", weight="bold", size=22, ha="center")
    under(fig, "děje 1–2, 1'–2' a rozdíl 15–25 °C nejsou v měřítku")
    values(a, [(L.s3, "$s_3$", num(L.s3, 2))], [(Y1, "$t_{4'}$", "15"), (y1, "$t_4$", "25"), (540, "$t_3$", "540")])
    save(fig, 6, "rc-leto-zima")
    return L, Z



def schema(name, values, deck=6):
    """Rankine cycle scheme, points 1-4 as in the t-s diagram; optionally with the values of SAT."""
    fig, a = sch.canvas(6.2, 5.0)
    L, R, T, B, E = .55, 4.5, 4.3, .72, 1.95                         # left, right, top, condensate, exhaust steam
    sch.pipe(a, [(2.2, B), (L, B), (L, T), (1.7, T)], WATER, arrows=(.15, .64))
    sch.pipe(a, [(3.5, T), (R, T), (R, 3.02)], HOT, arrows=(.25, .72))
    sch.pipe(a, [(5.2, 2.5), (5.2, E), (3.0, E), (3.0, 1.55)], WATER, arrows=(.55,))
    sch.box(a, 1.7, 3.9, 1.8, .8); sch.label(a, 2.6, T, "Kotel", 20)
    for x in (2.2, 2.6, 3.0):
        sch.pipe(a, [(x, 3.2), (x, 3.68)], HOT, arrows=()); sch.arrow(a, x, 3.72, 90, HOT, .13)
    sch.label(a, 3.35, 3.4, "$q_{in}$", 20, color=HOT)
    sch.turbine(a, R, 2.75); sch.generator(a, 5.35, 5.82, 2.75)
    sch.label(a, 4.3, 2.65, "Turbína", 18, ha="right"); sch.label(a, 4.3, 2.32, "$W_{turbine}$", 17, ha="right")
    sch.pump(a, L, 2.55, 90); sch.label(a, .95, 2.72, "Napájecí čerpadlo", 18, ha="left"); sch.label(a, .95, 2.36, "$W_{pump}$", 17, ha="left")
    sch.condenser(a, 2.2, .55, 1.6, 1.05, color=WATER); sch.label(a, 3.0, .3, "Kondenzátor", 18)
    # cooling water: in at the bottom right, out warmer at the top right
    sch.pipe(a, [(4.6, 1.0), (3.8, 1.0)], COLD, arrows=(.45,)); sch.pipe(a, [(3.8, 1.42), (4.5, 1.42)], COLD, arrows=()); sch.arrow(a, 4.55, 1.42, 0, COLD, .13)
    sch.tube(a, [(3.8, 1.0), (2.45, 1.0), (2.45, 1.14), (3.5, 1.14), (3.5, 1.28), (2.45, 1.28), (2.45, 1.42), (3.8, 1.42)])
    sch.label(a, 4.75, 1.42, "$q_{out}$", 20, ha="left", color=COLD); sch.label(a, 4.7, 1.0, "chladicí voda", 15, ha="left", color=COLD)
    v = lambda t, p: f"{num(t)} °C, {p}" if values else ""
    for x, y, n, dx, dy, t, tx, ty, ha in ((L, B, "1", -.25, -.05, v(SAT.t1, "6 kPa"), .3, .3, "left"), (L, T, "2", -.25, .05, v(SAT.t2, "5 MPa"), .3, 4.68, "left"),
                                           (R, T, "3", .22, .18, v(SAT.t3, "5 MPa"), 6.12, 4.1, "right"), (5.2, E, "4", .26, -.02, v(SAT.t1, "6 kPa"), 6.15, 1.67, "right")):
        sch.state(a, x, y, n, dx, dy); sch.label(a, tx, ty, t, 15, ha=ha, color=GREY)
    save(fig, deck, name)


def left_half(src, dst):
    """Cut the left diagram out of a full-width figure, unchanged."""
    svg = (DECKS / src).read_text()
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups()); w2 = w * .43
    svg = re.sub(r'width="[\d.]+pt" height="[\d.]+pt" viewBox="[^"]+"', f'width="{w2:.2f}pt" height="{h}pt" viewBox="0 0 {w2:.2f} {h}"', svg, count=1)
    (DECKS / dst).write_text(svg)


schema("rc-schema", False, 7); schema("rc-schema", False, 4)
schema("rc-schema", False); schema("rc-schema-hodnoty", True)
rc_ts(); left_half("06/img/rc-ts.svg", "07/img/rc-ts-syta.svg"); left_half("06/img/rc-ts.svg", "04/img/rc-ts-syta.svg"); deleni(); L, Z = leto_zima()
for n, c in (("sat", SAT), *((t, c) for t, c in CLASSES), ("leto", L), ("zima", Z)):
    print(f"{n}: t1 {c.t1:.1f} t2 {c.t2:.2f} s1 {c.s1:.2f} s3 {c.s3:.2f} s4 {c.s4:.2f} x4 {c.x4:.2f} wt {c.w_t:.0f} wp {c.w_p:.1f} eta {c.eta:.4f}")
