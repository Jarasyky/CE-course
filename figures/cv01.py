# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv1: Torricelli's experiment, work of a gas."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

import scheme as sch
from style import COLD, GREY, HOT, INK, num, save
from style import WATER as DARK

HG, t = "#9AA3AD", sch.label


def force(a, p, q, color, lw=3):
    a.annotate("", q, p, arrowprops=dict(arrowstyle="-|>,head_width=.3,head_length=.6", color=color, lw=lw, shrinkA=0, shrinkB=0), zorder=8)


def torricelli():
    """1 m long tube, mercury column of 760 mm at 101 325 Pa; heights to scale."""
    pb, rho, g = 101325, 13595, 9.80665; h = pb / (rho * g); k = 3.5; L, w, S = 1.0 * k, .17, .8    # inches per metre, tube width, mercury surface in the dishes
    fig, a = sch.canvas(6.2, 5.0)

    def tube(x0, y0, angle, fill):
        """Tube with the closed end up (or down, angle < 0); fill = length of mercury from the open end."""
        u = np.array([np.cos(np.radians(angle)), np.sin(np.radians(angle))]); n = np.array([-u[1], u[0]]) * w / 2; o = np.array([x0, y0])
        a.add_patch(Polygon([o - n, o + n, o + n + u * fill, o - n + u * fill], fc=HG, lw=0, zorder=3))
        a.plot(*np.array([o - n, o - n + u * L, o + n + u * L, o + n]).T, color=INK, lw=2.2, zorder=4, solid_joinstyle="round")
        return o + u * fill, o + u * L

    def dish(x0, x1):
        a.add_patch(Rectangle((x0, .35), x1 - x0, S - .35, fc=HG, lw=0, zorder=2)); a.plot([x0, x0, x1, x1], [S + .25, .35, .35, S + .25], color=INK, lw=2.5, zorder=4)
        for x in np.linspace(x0 + .2, x1 - .2, 3):
            force(a, (x, S + .45), (x, S + .03), GREY, 2)

    tube(.55, 4.35, -90, L)                              # 1: full, open end up
    t(a, .55, 4.65, "1  naplnit", 15, weight="bold")
    dish(1.75, 3.25); top, end = tube(2.25, .55, 90, S + h * k - .55); t(a, 2.5, 4.65, "2  převrátit", 15, weight="bold")
    t(a, 2.25 + .2, (top[1] + end[1]) / 2, "vakuum", 15, ha="left")
    dish(3.65, 5.95); top3, end3 = tube(3.9, .55, 60, (S + h * k - .55) / np.sin(np.radians(60))); t(a, 4.8, 4.65, "3  naklonit", 15, weight="bold")
    a.plot([1.6, 6.12], [S + h * k] * 2, color=INK, lw=1.2, ls=(0, (6, 4)), zorder=5)
    a.annotate("", (6.05, S + h * k), (6.05, S), arrowprops=dict(arrowstyle="<|-|>,head_width=.18,head_length=.4", color=INK, lw=1.3, shrinkA=0, shrinkB=0))
    t(a, 5.95, 2.1, f"h =\n{num(h * 1000)} mm", 16, ha="right"); t(a, 2.1, 2.0, "rtuť", 15, ha="right")
    t(a, 3.45, 1.3, "$p_b$", 16, color=GREY)
    t(a, 3.1, .13, f"h = $p_b$ / (ρ·g) = {num(pb)} / ({num(rho)} · 9,81) = {num(h, 3)} m; trubice 1 m, výšky v měřítku", 11, color=GREY)
    save(fig, 1, "torricelli")


def prace_plynu():
    fig, a = sch.canvas(6.2, 5.0); cx, cy, R, hw = 1.95, 2.45, 1.3, .48; X0, X1, dl = 3.95, 5.2, .55   # piston at X0, neck to X1
    q0 = np.arcsin(hw / R); q = np.linspace(q0, 2 * np.pi - q0, 120); arc = np.c_[cx + R * np.cos(q), cy + R * np.sin(q)]
    gas = np.r_[arc, [(X0, cy - hw), (X0, cy + hw)]]; a.add_patch(Polygon(gas, fc="#F6DEDB", lw=0, zorder=1))
    a.add_patch(Rectangle((X0, cy - hw), dl, 2 * hw, fc="none", ec=HOT, lw=0, hatch="///", zorder=1.5)); a.plot([X0 + dl] * 2, [cy - hw, cy + hw], color=INK, lw=1.5, ls=(0, (4, 3)), zorder=5)
    a.plot(*np.r_[[(X1, cy + hw)], arc, [(X1, cy - hw)]].T, color=INK, lw=3, zorder=4)
    a.add_patch(Rectangle((X0 - .16, cy - hw + .02), .16, 2 * hw - .04, fc="#A9AFB5", ec=INK, lw=1.5, zorder=6))
    for v in np.linspace(.3, 2 * np.pi - .3, 9):                     # gas pushes on the walls from inside
        d = np.array([np.cos(v), np.sin(v)]); force(a, (cx, cy) + d * (R - .55), (cx, cy) + d * (R - .1), INK, 1.6)
    for v in [w for w in np.linspace(.55, 2 * np.pi - .55, 8) if abs(np.degrees(w) - 135) > 30]:   # atmosphere from outside
        d = np.array([np.cos(v), np.sin(v)]); force(a, (cx, cy) + d * (R + .5), (cx, cy) + d * (R + .08), GREY, 1.6)
    t(a, cx, cy, "p, V, T", 22, weight="bold")
    force(a, (X0 + .05, cy), (X0 + .95, cy), HOT, 3.5); t(a, X0 + .6, cy + hw + .3, "F = p·S", 16, color=HOT)
    force(a, (X1 + .75, cy - .02), (X1 + .02, cy - .02), GREY, 3.5); t(a, 6.15, cy + .3, "$F_0$ = $p_0$·S", 16, ha="right", color=GREY)
    a.annotate("", (X0 + dl, cy - hw - .22), (X0, cy - hw - .22), arrowprops=dict(arrowstyle="<|-|>,head_width=.15,head_length=.35", color=INK, lw=1.2, shrinkA=0, shrinkB=0)); t(a, X0 + dl + .1, cy - hw - .22, "dl", 17, ha="left")
    t(a, X0 + dl + .1, cy - hw - .62, "dV = S·dl", 16, ha="left", color=HOT); t(a, X0 - .1, .75, "pohyblivá stěna\nplocha S", 15)
    a.plot([X0 - .08, X0 - .1], [cy - hw - .05, 1.05], color=INK, lw=1)
    u = -np.array([np.cos(np.radians(135)), np.sin(np.radians(135))]); n = np.array([-u[1], u[0]])   # heat in, towards the centre
    for o in (-.35, 0, .35):
        end = np.array([cx, cy]) - u * (R + .06) + n * o * .9; L = 1.0; k = np.linspace(0, 1, 60)
        p = end - np.outer(1 - k, u * L) + np.outer(.06 * np.sin(k * 5 * np.pi) * (k < .8), n)
        a.plot(*p.T, color=HOT, lw=2.4, zorder=6); sch.arrow(a, *(end - u * .1), np.degrees(np.arctan2(u[1], u[0])), HOT, .1)
    t(a, .45, 4.6, "dQ", 20, color=HOT, weight="bold"); t(a, 4.9, 4.4, "$p_0$ … atmosférický tlak", 16, color=GREY)
    save(fig, 1, "prace-plynu")


torricelli(); prace_plynu()
