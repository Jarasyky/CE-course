# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*", "CoolProp==7.*"]
# ///
"""Figures for cv4: phase diagram of water from the steam tables."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from steam import K0, PC, PT, TC, TT, w
import scheme as sch
from style import CAPTION, COLD, GREY, HOT, INK, axes, num, point, save, values
from style import WATER as DARK


def pvt_pt():
    fig = plt.figure(figsize=CAPTION)
    a = fig.add_axes([.02, .02, .4, .96]); a.axis("off")                # the old shaded render, a flat drawing reads badly
    a.imshow(plt.imread(Path(__file__).parent / "pvt-plocha.png"))
    b = fig.add_axes([.575, .2, .415, .69])
    axes(b, "t [°C]", "p [MPa]", (-75, 460), (1e-4, 400)); b.set_yscale("log")
    t = np.linspace(TT, TC - 1e-3, 200); p = w("p", t=t, x=0)
    ti = np.linspace(-75, 0, 60) + K0                               # IAPWS sublimation curve
    th = ti / 273.16
    sub = PT * np.exp((-21.2144006 * th**.00333333333 + 27.3203819 * th**1.20666667 - 6.1059813 * th**1.70333333) / th)
    tm = np.linspace(273.16, 251.165, 60); z = tm / 273.16          # IAPWS melting curve of ice I
    pml = PT * (1 + .119539337e7 * (1 - z**3) + .808183159e5 * (1 - z**25.75) + .33382686e4 * (1 - z**103.75))
    b.fill([*ti - K0, *(tm - K0), -22, -75], [*sub, *pml, 400, 400], color=GREY, alpha=.25, lw=0)
    b.fill([*(tm[::-1] - K0), *t, TC, -22], [*pml[::-1], *p, 400, 400], color=COLD, alpha=.2, lw=0)
    b.fill([*ti - K0, *t, TC, 460, 460, -75], [*sub, *p, 400, 400, 1e-4, 1e-4], color=GREY, alpha=.1, lw=0)
    b.plot(ti - K0, sub, color=INK); b.plot(tm - K0, pml, color=INK); b.plot(t, p, color=INK)
    point(b, TT, PT, ""); point(b, 100, .101325, ""); point(b, TC, PC, "")
    b.text(14, 2.3e-4, "trojný bod", size=17, va="center"); b.text(116, .035, "var při 0,1 MPa", size=17, va="center")
    b.text(TC - 8, 90, "kritický bod", size=17, ha="right", va="center")
    b.text(-52, 1, "led", ha="center", weight="bold"); b.text(60, 2.2, "voda", ha="center", weight="bold")
    b.text(300, .7, "pára", ha="center", weight="bold")
    b.minorticks_off()
    values(b, [(TT, "$t_T$", "0"), (100, "$t$", "100"), (TC, "$t_K$", "374")], [(PT, "$p_T$", "0,0006"), (.101325, "$p$", "0,1"), (PC, "$p_K$", "22,1")])
    save(fig, 4, "voda-pvt")


OIL, LIQ, G = "#F0C08A", (.66, .85, .94), 9.81
t = sch.label


def force(a, x, y0, y1, color, lw=3.5):
    a.annotate("", (x, y1), (x, y0), arrowprops=dict(arrowstyle="-|>,head_width=.35,head_length=.7", color=color, lw=lw, shrinkA=0, shrinkB=0), zorder=8)


def dim(a, x, y0, y1, text, ha="left", dx=.1, color=INK):
    """Dimension line with arrows at both ends and its value beside it."""
    a.annotate("", (x, y1), (x, y0), arrowprops=dict(arrowstyle="<|-|>,head_width=.18,head_length=.4", color=color, lw=1.3, shrinkA=0, shrinkB=0), zorder=7)
    t(a, x + (dx if ha == "left" else -dx), (y0 + y1) / 2, text, 16, ha=ha, color=color)


def vessel(a, pts, lw=3):
    a.plot(*np.array(pts).T, color=INK, lw=lw, zorder=5, solid_joinstyle="miter")


def blob(area, aspect, waves, seed):
    """Irregular closed outline of a given area, centred on its centre of gravity."""
    rng = np.random.default_rng(seed); q = np.linspace(0, 2 * np.pi, 240, endpoint=False); r = np.ones_like(q)
    for k, amp in waves:
        r += amp * np.cos(k * q + rng.uniform(0, 2 * np.pi))
    p = np.c_[aspect * r * np.cos(q), r * np.sin(q)]
    def props(p):
        x, y = p.T; x1, y1 = np.roll(x, -1), np.roll(y, -1); c = x * y1 - x1 * y; A = c.sum() / 2
        return A, np.array([((x + x1) * c).sum(), ((y + y1) * c).sum()]) / (6 * A)
    A, g = props(p); p = (p - g) * np.sqrt(area / A); return p, props


def below(p, c):
    """Part of polygon p under the line y = c (Sutherland–Hodgman)."""
    out = []
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        ia, ib = a[1] <= c, b[1] <= c
        if ia: out.append(a)
        if ia != ib: out.append(a + (b - a) * (c - a[1]) / (b[1] - a[1]))
    return np.array(out)


def texture(a, patch, kind, p, x, y):
    from matplotlib.collections import PolyCollection
    rng = np.random.default_rng(7); (x0, y0), (x1, y1) = p.min(0) + (x, y), p.max(0) + (x, y)
    if kind == "wood":                               # wavy grain along the longer side
        for k, v in enumerate(np.linspace(y0 - .1, y1 + .1, 14)):
            u = np.linspace(x0 - .1, x1 + .1, 80); w = v + .035 * np.sin(u * 7 + k * 1.7) + .02 * np.sin(u * 17 + k)
            l, = a.plot(u, w, color="#8A5A2B" if k % 3 else "#6B4220", lw=1.6 if k % 3 else 2.4, zorder=4.1); l.set_clip_path(patch)
        return
    n, cols, pr, size = (900, ["#3C3C3C", "#6E6E6E", "#9A9A9A", "#D9B85C", "#E6E2DA"], [.3, .2, .15, .25, .1], (.012, .035)) if kind == "rock" else (260, ["#A9BFD0", "#DCE8F0"], [.6, .4], (.008, .02))
    c = rng.choice(cols, n, p=pr)
    q = [np.c_[cx + r * np.cos(t), cy + r * np.sin(t)] for cx, cy, r, t in zip(rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), rng.uniform(*size, n), np.sort(rng.uniform(0, 2 * np.pi, (n, 5)), axis=1))]
    a.add_collection(PolyCollection(q, facecolors=c, lw=0, zorder=4.1)).set_clip_path(patch)


def archimedes():
    from matplotlib.patches import Polygon
    fig, a = sch.canvas(6.2, 5.0); K = .72; AREA = .7                # arrow length of the weight of the same volume of water
    W = 3.55; a.add_patch(plt.Rectangle((.2, .35), 5.8, W - .35, fc=LIQ, lw=0, zorder=1)); a.plot([.2, 6.0], [W, W], color=COLD, lw=2, zorder=2); vessel(a, [(.2, 4.15), (.2, .35), (6.0, .35), (6.0, 4.15)])
    bodies = ((1.05, 2.45, 2600, "#C9C9C9", "rock", "kámen", "klesá", 1.0, ((2, .1), (3, .08), (5, .05), (7, .03)), 3),
              (3.1, 2.2, 1000, "#C9DCEB", "plain", "těleso", "vznáší se", 1.25, ((2, .12), (3, .04)), 5),
              (5.05, None, 600, "#D2A679", "wood", "dřevo", "plave", 1.55, ((2, .06), (3, .1), (4, .05), (6, .03)), 11))
    for x, yc, rho, fc, kind, name, what, asp, waves, seed in bodies:
        p, props = blob(AREA, asp, waves, seed)
        if yc is None:                                    # floating: the part under water must weigh as much as the body
            lo, hi = p[:, 1].min(), p[:, 1].max()
            for _ in range(60):
                c = (lo + hi) / 2; lo, hi = (c, hi) if props(below(p, c))[0] < rho / 1000 * AREA else (lo, c)
            yc = W - c
        sub = 1.0 if yc + p[:, 1].max() < W else props(below(p, W - yc))[0] / AREA
        patch = a.add_patch(Polygon(p + (x, yc), fc=fc, lw=0, zorder=4)); texture(a, patch, kind, p, x, yc); a.add_patch(Polygon(p + (x, yc), fc="none", ec=INK, lw=2, zorder=4.2))
        force(a, x, yc, yc - K * rho / 1000, HOT); force(a, x, yc, yc + K * sub, DARK); a.plot(x, yc, "o", color=INK, ms=8, zorder=9)
        for tip, lab, color, side, edge in ((yc - K * rho / 1000, "$F_G$", HOT, -1, p[:, 1].min()), (yc + K * sub, "$F_{VZ}$", DARK, 1, p[:, 1].max())):
            out = side * (tip - yc - edge) > .1               # label next to the arrow tip, or beside the body if the tip is inside
            dx = .15 if out else p[:, 0].max() + .08; side_x = -1 if side > 0 and x + dx + .5 > 5.9 else side
            t(a, x + side_x * dx, tip - side * .12, lab, 16, ha="left" if side_x > 0 else "right", color=color)
        t(a, x, 4.55, f"{name} – {what}", 16, weight="bold"); t(a, x, 4.22, f"ρ = {num(rho)} kg/m³", 14)
    t(a, 3.1, .13, "Stejný objem, voda ρ = 1 000 kg/m³; síly působí v těžišti, délka šipky odpovídá síle.", 11, color=GREY)
    save(fig, 4, "archimedes")


def press(a, x1, w1, x2, w2, y1, y2, base=.55, top=4.0):
    """Two cylinders joined at the bottom, oil under the pistons at y1, y2."""
    c = .2
    a.add_patch(plt.Polygon([(x1, base + c), (x1, y1), (x1 + w1, y1), (x1 + w1, base + c + .3), (x2, base + c + .3), (x2, y2), (x2 + w2, y2), (x2 + w2, base), (x1 - 0, base)], fc=OIL, lw=0, zorder=1))
    vessel(a, [(x1, top - 1.0 + (y1 - 2.0) * 0), (x1, base)] if False else [(x1, max(y1, y2) + .9), (x1, base), (x2 + w2, base), (x2 + w2, max(y1, y2) + .4)]); vessel(a, [(x1 + w1, max(y1, y2) + .9), (x1 + w1, base + c + .3), (x2, base + c + .3), (x2, max(y1, y2) + .4)])
    for x, w, y in ((x1, w1, y1), (x2, w2, y2)):
        a.add_patch(plt.Rectangle((x + .02, y), w - .04, .18, fc="#A9AFB5", ec=INK, lw=1.5, zorder=4))


def pascal():
    fig, a = sch.canvas(6.2, 5.0); S1, S2, F1 = 10, 100, 100; p = F1 / S1 * 10   # cm2, N; p in kPa
    w1 = .5; w2 = w1 * (S2 / S1) ** .5; press(a, .9, w1, 3.9, w2, 2.9, 2.1); k = .02      # arrow inches per 1 N / 10
    force(a, .9 + w1 / 2, 3.08 + .6, 3.08, HOT); t(a, .9 + w1 / 2, 4.12, f"$F_1$ = {F1} N", 16, color=HOT)
    force(a, 3.9 + w2 / 2, 2.28, 2.28 + .6 * S2 / S1 * .3, DARK); t(a, 3.9 + w2 / 2, 4.42, f"$F_2$ = {num(F1 * S2 / S1)} N", 16, color=DARK)
    t(a, 1.55, 2.95, f"$S_1$ = {S1} cm²", 15, ha="left"); t(a, 3.9 + w2 / 2, 1.6, f"$S_2$ = {S2} cm²", 15)
    a.plot([2.6, 2.6], [1.05, 1.35], color=INK, lw=3, zorder=3); a.add_patch(plt.Circle((2.6, 1.65), .3, fc="white", ec=INK, lw=2, zorder=5))
    q = np.radians(np.linspace(225, -45, 7))
    for v in q:
        a.plot(2.6 + np.cos(v) * np.array([.22, .27]), 1.65 + np.sin(v) * np.array([.22, .27]), color=INK, lw=1.2, zorder=6)
    a.plot([2.6, 2.6 + .2 * np.cos(np.radians(90))], [1.65, 1.65 + .2], color=HOT, lw=2, zorder=6); t(a, 2.6, 2.22, f"p = {num(p)} kPa", 16, weight="bold")
    t(a, 3.1, .2, "Šipka F₂ je zkrácená na 3/10, je 10× větší než F₁.", 11, color=GREY)
    save(fig, 4, "pascal")


def nadrz():
    fig, a = sch.canvas(6.2, 5.0); pv, h, rho = 150, 2.0, 1000; ps = pv + rho * G * h / 1000; Y0, Y1 = 1.35, 3.75
    sch.box(a, .35, Y0, 2.1, Y1 - Y0 + .75, .12, fc="none", z=5); a.add_patch(plt.Rectangle((.35, Y0), 2.1, Y1 - Y0, fc=LIQ, lw=0, zorder=1)); a.add_patch(plt.Rectangle((.35, Y1), 2.1, .75, fc="#ECECEC", lw=0, zorder=1)); a.plot([.35, 2.45], [Y1, Y1], color=COLD, lw=2, zorder=2)
    t(a, 1.25, Y1 + .38, f"plyn\n$p_v$ = {pv} kPa", 15); t(a, 1.0, 3.15, "voda", 17, weight="bold"); dim(a, 2.15, Y0, Y1, "h = 2 m", ha="right"); a.plot(1.25, Y0 + .02, "o", color=INK, ms=8, zorder=8); t(a, 1.25, Y0 + .25, "$p_s$", 16)
    b = fig.add_axes([3.15 / 6.2, Y0 / 5, 2.3 / 6.2, (Y1 - Y0) / 5]); axes(b, "p [kPa]", "hloubka h [m]", (0, 180), (h, 0))
    b.fill_betweenx([0, h], 0, pv, color=GREY, alpha=.18, lw=0); b.fill_betweenx([0, h], pv, [pv, ps], color=COLD, alpha=.35, lw=0); b.plot([pv, ps], [0, h], color=INK)
    b.text(pv / 2, 1.1, "$p_v$", ha="center", size=17); b.text(184, 1.55, "ρ·g·h", ha="left", size=15, color=DARK, clip_on=False)
    b.xaxis.set_label_coords(1, -.3); values(b, [(0, "", "0"), (pv, "", num(pv)), (ps, "", num(ps, 1), "low")], [(0, "", "0"), (h, "", "2")])
    t(a, 3.1, .2, f"$p_s$ = $p_v$ + ρ·g·h = {pv} + 1 000 · 9,81 · 2 / 1 000 = {num(ps, 1)} kPa", 12, color=GREY)
    save(fig, 4, "tlak-nadrz")


def proudnice():
    fig, a = sch.canvas(6.2, 5.0); x = np.linspace(.25, 5.95, 200); w = lambda x: .75 + .28 * np.cos(np.pi * (x - .25) / 5.7); yc = 2.45
    for k in np.linspace(-1, 1, 9):
        y = yc + 1.6 * k * w(x); a.plot(x, y, color=GREY, lw=1.8, zorder=2); i = 60; a.annotate("", (x[i + 1], y[i + 1]), (x[i - 1], y[i - 1]), arrowprops=dict(arrowstyle="-|>,head_width=.25,head_length=.5", color=GREY, lw=1), zorder=2)
    lo, hi = yc + 1.6 * .25 * w(x), yc + 1.6 * .75 * w(x); a.fill_between(x, lo, hi, color=COLD, alpha=.3, lw=0, zorder=1); a.plot(x, lo, color=COLD, lw=2.4, zorder=3); a.plot(x, hi, color=COLD, lw=2.4, zorder=3)
    for q, name in ((1.0, "$S_1$"), (5.3, "$S_2$")):
        y0, y1 = yc + 1.6 * .25 * w(q), yc + 1.6 * .75 * w(q); a.add_patch(plt.matplotlib.patches.Ellipse((q, (y0 + y1) / 2), .14, y1 - y0, fc=COLD, ec=INK, lw=1.5, zorder=4)); t(a, q, y1 + .22, name, 17)
    k = -.5
    for q, name, d in ((1.2, "1", .3), (4.8, "2", .3)):
        y = yc + 1.6 * k * w(q); dy = 1.6 * k * (w(q + .01) - w(q - .01)) / .02; L = .45 * 1.03 / w(q); u = np.array([1, dy]) / np.hypot(1, dy)
        a.plot(q, y, "o", ms=11, color=HOT, zorder=6); force(a, q, 0, 0, HOT) if False else a.annotate("", (q + u[0] * L, y + u[1] * L), (q, y), arrowprops=dict(arrowstyle="-|>,head_width=.3,head_length=.6", color=HOT, lw=3, shrinkA=0, shrinkB=0), zorder=7)
        t(a, q + u[0] * L / 2, y - .3, f"$v_{name}$", 17, color=HOT)
    t(a, 3.1, 4.65, "proudová trubice", 17, color=COLD, weight="bold"); a.plot([3.1, 3.1], [4.45, yc + 1.6 * .7 * w(3.1)], color=COLD, lw=1.3)
    t(a, 3.1, .5, "proudnice – tečna ke směru rychlosti", 16, color=GREY)
    t(a, 3.1, .15, "Kde se proudnice zhušťují, proudí tekutina rychleji.", 12, color=GREY)
    save(fig, 4, "proudnice")


def vana():
    """Mass balance of a bathtub, as in the original figure."""
    from matplotlib.patches import Polygon
    fig, a = sch.canvas(6.2, 5.0); m_in, m_out = 50, 30; L = 2.75
    q = np.linspace(np.pi, 1.5 * np.pi, 12); r = .4
    inner = [(.45, 3.35)] + [(.85 + r + r * np.cos(v), 1.15 + r + r * np.sin(v)) for v in q] + [(5.25 - r + r * np.cos(v), 1.15 + r + r * np.sin(v)) for v in q + np.pi / 2] + [(5.65, 3.35)]
    tub = Polygon(inner, closed=True, transform=a.transData)
    w = a.add_patch(plt.Rectangle((0, 0), 6.2, L, fc=LIQ, lw=0, zorder=1)); w.set_clip_path(tub); l, = a.plot([0, 6.2], [L, L], color=COLD, lw=2, zorder=2); l.set_clip_path(tub)
    vessel(a, inner, 4)
    for x in (1.5, 3.4):
        a.plot([x, x], [1.15, .7], color=INK, lw=4, zorder=4); a.plot([x - .15, x + .15], [.7, .7], color=INK, lw=4, zorder=4, solid_capstyle="round")
    sch.pipe(a, [(.15, 4.55), (1.55, 4.55), (1.55, 4.15)], INK, arrows=(), lw=7); a.plot([1.55, 1.55], [4.1, L], color=COLD, lw=7, zorder=2, alpha=.8)
    force(a, 1.8, 3.95, 3.15, DARK); t(a, 1.95, 3.55, f"$m_{{in}}$ = {m_in} kg", 17, ha="left", color=DARK)
    sch.pipe(a, [(4.5, 1.15), (4.5, .45), (6.1, .45)], INK, arrows=(), lw=7); force(a, 4.65, .85, .55, DARK) if False else None
    a.annotate("", (5.95, .45), (5.1, .45), arrowprops=dict(arrowstyle="-|>,head_width=.35,head_length=.7", color=DARK, lw=3.5, shrinkA=0, shrinkB=0), zorder=8)
    t(a, 5.35, .75, f"$m_{{out}}$ = {m_out} kg", 17, color=DARK)
    t(a, 3.05, 1.9, "$Δm_{vana}$ = $m_{in}$ − $m_{out}$ = " + f"{m_in} − {m_out} = {m_in - m_out} kg", 17, weight="bold")
    a.add_patch(plt.Rectangle((.75, 1.0), 4.65, 2.3, fc="none", ec=GREY, lw=1.5, ls=(0, (5, 4)), zorder=6) if False else plt.Rectangle((0, 0), 0, 0))
    t(a, 3.1, .15, "Co do vany přiteče a neodteče, v ní zůstane.", 12, color=GREY)
    save(fig, 4, "vana")


def zvedak():
    """Example 1: both pistons on one level, so the pressure under them is the same."""
    fig, a = sch.canvas(6.2, 5.0); r1, r2, F1 = 4, 48, 80; S1 = np.pi * (r1 / 100) ** 2; p = F1 / S1; F2 = p * np.pi * (r2 / 100) ** 2; k = .035
    xb, wb, xs, ws, base, y, top = .45, 2 * r2 * k, 4.6, 2 * r1 * k, .55, 2.55, 3.35
    a.add_patch(plt.Polygon([(xb, base), (xb, y), (xb + wb, y), (xb + wb, base + .5), (xs, base + .5), (xs, y), (xs + ws, y), (xs + ws, base)], fc=OIL, lw=0, zorder=1))
    vessel(a, [(xb, top), (xb, base), (xs + ws, base), (xs + ws, top)]); vessel(a, [(xb + wb, top), (xb + wb, base + .5), (xs, base + .5), (xs, top)])
    for x, w in ((xb, wb), (xs, ws)):
        a.add_patch(plt.Rectangle((x + .02, y), w - .04, .2, fc="#A9AFB5", ec=INK, lw=1.5, zorder=4))
    for x in np.linspace(xb + .35, xb + wb - .35, 5):
        force(a, x, y + 1.0, y + .2, DARK, 2.5)
    t(a, xb + wb / 2, y + 1.3, f"$F_2$ = p·$S_2$ = {num(F2)} N", 17, color=DARK, weight="bold")
    force(a, xs + ws / 2, y + 1.0, y + .2, HOT); t(a, xs + ws / 2, y + 1.3, f"$F_1$ = p·$S_1$ = {F1} N", 17, color=HOT, ha="center")
    for x in (xb + wb / 2, xs + ws / 2):
        a.plot([x, x], [base - .15, top + .1], color=INK, lw=1, ls=(0, (8, 3, 1.5, 3)), zorder=6)
    a.annotate("", (xb + wb / 2, 2.1), (xb + wb - .02, 2.1), arrowprops=dict(arrowstyle="<|-|>,head_width=.18,head_length=.4", color=INK, lw=1.3, shrinkA=0, shrinkB=0), zorder=7); t(a, xb + .75 * wb, 2.3, f"$r_2$ = {r2} cm", 16)
    t(a, xs + ws + .1, 2.3, f"$r_1$ = {r1} cm", 16, ha="left"); t(a, 1.3, 1.2, f"p = {num(p / 1000, 1)} kPa", 17, weight="bold")
    t(a, 3.1, .2, f"$F_1$ / $F_2$ = $S_1$ / $S_2$ = 1 / {(r2 // r1) ** 2}; průměry v měřítku", 12, color=GREY)
    save(fig, 4, "zvedak")


def manometr():
    """Example 3 as in the original: tube from the vessel at the reference level, solution h0 and mercury h2 in it."""
    fig, a = sch.canvas(6.2, 5.0); h1, h2, h0, r1, r2, pb = 1.2, .45, .3, 1150, 13600, 102; k = 2.3; R = .95; S = R + h1 * k
    HG, SOL = "#9AA3AD", "#F3D7A8"; X, w = 3.95, .22
    sch.box(a, .3, .55, 2.6, 4.25, .12, fc="none", z=5); a.add_patch(plt.Rectangle((.3, .55), 2.6, S - .55, fc=SOL, lw=0, zorder=1)); a.add_patch(plt.Rectangle((.3, S), 2.6, 4.8 - S, fc="#ECECEC", lw=0, zorder=1)); a.plot([.3, 2.9], [S, S], color="#B07A2A", lw=2, zorder=2)
    a.add_patch(plt.Polygon([(1.6, S + .03), (1.45, S + .22), (1.75, S + .22)], fc="none", ec=INK, lw=1.5, zorder=6))   # free surface mark
    a.add_patch(plt.Rectangle((2.9, R - w / 2), X - 2.9 + w, w, fc=SOL, lw=0, zorder=1)); a.add_patch(plt.Rectangle((X, R), w, h0 * k, fc=SOL, lw=0, zorder=1)); a.add_patch(plt.Rectangle((X, R + h0 * k), w, h2 * k, fc=HG, lw=0, zorder=1))
    A, T = 3.15, 4.3                                   # comparison tube: left wall, lower edge of the top connection
    a.add_patch(plt.Rectangle((2.9, T), A + w - 2.9, w, fc="#ECECEC", lw=0, zorder=1)); a.add_patch(plt.Rectangle((A, R), w, S - R, fc=SOL, lw=0, zorder=1)); a.add_patch(plt.Rectangle((A, S), w, T - S, fc="#ECECEC", lw=0, zorder=1))
    a.plot([A, A + w], [S, S], color="#B07A2A", lw=1.5, zorder=2)
    vessel(a, [(2.9, T), (A, T), (A, R + w / 2), (2.9, R + w / 2)], 2.5); vessel(a, [(2.9, T + w), (A + w, T + w), (A + w, R + w / 2), (X, R + w / 2), (X, 4.35)], 2.5)
    t(a, (A + w + X) / 2, 2.75, "srovnávací trubice", 14, rotation=90); vessel(a, [(2.9, R - w / 2), (X + w, R - w / 2), (X + w, 4.35)], 2.5)
    a.plot([.1, 4.4], [R, R], color=INK, lw=1.4, ls=(0, (6, 4)), zorder=6); t(a, .4, R - .2, "srovnávací hladina", 13, ha="left")
    dim(a, 2.6, R, S, f"$h_1$ = {num(h1, 1)} m", ha="right"); dim(a, 4.45, R, R + h0 * k, f"$h_0$ = {num(h0, 1)} m", dx=.08); dim(a, 4.45, R + h0 * k, R + (h0 + h2) * k, "", dx=.08)
    t(a, 4.53, R + (h0 + h2 / 2) * k, f"$h_2$ = {num(h2, 2)} m", 16, ha="left");
    for v in (R + h0 * k, R + (h0 + h2) * k):
        a.plot([X + w, 4.55], [v, v], color=GREY, lw=1, zorder=1)
    t(a, 1.6, 4.3, "$p_v$ = ?", 18, weight="bold"); force(a, 1.0, 4.0, S + .05, INK, 2); t(a, 1.4, 3.25, "roztok\n$ρ_1$ = 1 150 kg/m³", 15)
    t(a, X + w / 2, 4.75, f"$p_b$ = {num(pb / 100, 2)} bar", 16); force(a, X + w / 2, 4.55, 4.3, INK, 2)
    t(a, X + w + .15, R + (h0 + h2) * k + .5, "rtuť\n$ρ_2$ = 13 600 kg/m³", 14, ha="left")
    t(a, 3.1, .2, "Výšky v měřítku.", 12, color=GREY)
    save(fig, 4, "manometr")


def stavy():
    """States of matter: an everyday object and its particles; to the right fluid / not fluid."""
    from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
    fig, a = sch.canvas(6.2, 5.0); B, X = 1.2, 3.25                # particle box size and left edge
    rows = ((4.05, "pevná látka", "silné vazby", "#E8C547"), (2.5, "kapalina", "slabé vazby", DARK), (.95, "plyn", "velmi slabé vazby", HOT))
    rng = np.random.default_rng(3)
    for y, name, bond, col in rows:
        t(a, .1, y + .15, name, 17, ha="left", weight="bold"); t(a, .1, y - .2, bond, 14, ha="left", color=GREY)
        frame = a.add_patch(Rectangle((X, y - B / 2), B, B, fc="white", ec=INK, lw=2, zorder=3)); x0, y0 = X + .1, y - B / 2 + .1
        r = .06
        def spring(p, q, n=3, amp=.04):
            p, q = np.array(p), np.array(q); u = (q - p) / np.hypot(*(q - p)); v = np.array([-u[1], u[0]]); p, q = p + u * r, q - u * r
            k = np.linspace(0, 1, 2 * n + 1); z = np.r_[0, [(-1) ** m * amp for m in range(2 * n - 1)], 0]
            a.plot(*(p + np.outer(k, q - p) + np.outer(z, v)).T, color=INK, lw=.9, zorder=3.5)
        if col == "#E8C547":                                       # lattice, neighbours held by springs
            g = np.linspace(.1, B - .3, 4)
            for i in g:
                for j in g:
                    if i < g[-1]: spring((x0 + i, y0 + j), (x0 + i + g[1] - g[0], y0 + j))
                    if j < g[-1]: spring((x0 + i, y0 + j), (x0 + i, y0 + j + g[1] - g[0]))
                    a.add_patch(Circle((x0 + i, y0 + j), r, fc=col, ec=INK, lw=1, zorder=4))
        elif col == DARK:                                          # close, no order, weak bonds to some neighbours
            g = np.linspace(.12, B - .32, 4); p = [np.array((i, j)) + rng.uniform(-.06, .06, 2) + (x0, y0) for i in g for j in g][:15]
            for m, c in enumerate(p):
                for q in p[m + 1:]:
                    d = np.hypot(*(q - c))
                    if d < .34 and rng.random() < .75:
                        u = (q - c) / d; a.plot(*np.array([c + u * .085, q - u * .085]).T, color=INK, lw=1, ls=(0, (1.5, 1.5)), zorder=3.5)
                a.add_patch(Circle(tuple(c), .085, fc=col, ec=INK, lw=1, zorder=4))
        else:                                                       # few particles far apart, no bonds; marks show their motion
            for c, d in (((.2, .8), (.9, -.4)), ((.75, .85), (-.6, -.7)), ((.45, .4), (.8, .5)), ((.85, .2), (-.9, .3)), ((.15, .15), (.3, .95))):
                c = np.array(c) * (B - .2) + (x0, y0); d = np.array(d) / np.hypot(*d); n = np.array([-d[1], d[0]])
                for o in (-.03, .03):
                    l, = a.plot(*np.array([c - d * .14 + n * o, c - d * .26 + n * o]).T, color=GREY, lw=1.4, zorder=3.5); l.set_clip_path(frame)
                a.add_patch(Circle(tuple(c), .085, fc=col, ec=INK, lw=1, zorder=4))
        a.plot([2.95, X], [y, y], color=INK, lw=1.2, zorder=2); a.plot(2.95, y, "o", color=INK, ms=5, zorder=6)
    # the objects
    y = rows[0][0]; d = np.array([.22, .16]); f = [(2.1, y - .42), (2.8, y - .42), (2.8, y + .28), (2.1, y + .28)]
    a.add_patch(Polygon(f, fc="#E8C547", ec=INK, lw=1.8, zorder=4)); a.add_patch(Polygon([f[3], f[2], tuple(f[2] + d), tuple(f[3] + d)], fc="#F2D978", ec=INK, lw=1.8, zorder=4)); a.add_patch(Polygon([f[1], tuple(f[1] + d), tuple(f[2] + d), f[2]], fc="#C9A830", ec=INK, lw=1.8, zorder=4))
    y = rows[1][0]; cup = [(2.1, y + .45), (2.2, y - .45), (2.9, y - .45), (3.0, y + .45)]
    xl, xr = 2.1 + .1 * .35 / .9, 3.0 - .1 * .35 / .9                       # walls at the height of the surface
    q = np.linspace(xl, xr, 60); wave = y + .1 + .025 * np.sin((q - xl) / (xr - xl) * 6 * np.pi)   # whole waves, ends on the walls
    a.add_patch(Polygon(np.r_[[(2.2, y - .45)], np.c_[q, wave], [(2.9, y - .45)]], fc=DARK, alpha=.85, lw=0, zorder=3.8)); a.plot(*np.array(cup).T, color=INK, lw=2, zorder=4)
    a.plot(q, wave, color=INK, lw=1.2, zorder=4)
    y = rows[2][0]; a.add_patch(Ellipse((2.6, y + .15), .62, .74, fc=HOT, ec=INK, lw=1.8, zorder=4)); a.add_patch(Polygon([(2.6, y - .22), (2.53, y - .3), (2.67, y - .3)], fc=HOT, ec=INK, lw=1.2, zorder=4))
    v = np.linspace(0, 1, 30); a.plot(2.6 + .06 * np.sin(v * 9), y - .3 - .45 * v, color=INK, lw=1.2, zorder=3)
    # fluid / not fluid
    for y0, y1, name in ((rows[0][0] - .65, rows[0][0] + .65, "netekutina"), (rows[2][0] - .65, rows[1][0] + .65, "tekutina")):
        a.plot([4.6, 4.75, 4.75, 4.6], [y0, y0, y1, y1], color=INK, lw=1.8); t(a, 4.85, (y0 + y1) / 2, name, 16, ha="left", weight="bold")
    a.plot([.1, 6.1], [3.27, 3.27], color=GREY, lw=1, ls=(0, (5, 4)))
    save(fig, 4, "skupenstvi")


pvt_pt(); stavy(); archimedes(); pascal(); nadrz(); proudnice(); vana(); zvedak(); manometr()
