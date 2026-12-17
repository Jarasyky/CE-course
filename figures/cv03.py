# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv3: work, heat, heat engine, Carnot cycle. Units: V [l], p [kPa], T [K]."""
from math import log

import matplotlib.pyplot as plt
import numpy as np

from style import ALT, COLD, COLUMN, GREY, HOT, INK, WORK, WORK2, axes, curve, num, point, save, values

R = 8.314                       # J/(mol K); l * kPa = J

# One Carnot cycle for both diagrams: 1 mol of helium, T1 = 450 K, T2 = 300 K.
CV = 1.5 * R; K = 5 / 3
T1, T2 = 450, 300
V = [10, 40]; V += [V[1] * (T1 / T2)**(1 / (K - 1)), V[0] * (T1 / T2)**(1 / (K - 1))]
P = [R * T / v for T, v in zip((T1, T1, T2, T2), V)]
S1 = 126.15 + 2.5 * R * log(T1 / 298.15) - R * log(P[0] / 100)      # from S°(He) at 298,15 K, 100 kPa
S2 = S1 + R * log(V[1] / V[0])
Q1, Q2 = T1 * (S2 - S1) / 1e3, T2 * (S2 - S1) / 1e3                 # kJ


def cesty():
    """Two ways from 1 to 2. Both ends have the same T, so dU = 0 and Q = W on each.

    The paths are called a and b: indexes 1 and 2 belong to the states only.
    """
    fig, a = plt.subplots(figsize=COLUMN, layout="constrained")
    axes(a, "V [l]", "p [kPa]", (0, 38), (0, 350))
    v = np.linspace(10, 30, 100); hi, lo = 400 - 10 * v, 3000 / v
    a.fill_between(v, lo, color=WORK, lw=0, zorder=.8)
    a.fill_between(v, hi, lo, color=WORK2, lw=0, zorder=.8)
    curve(a, v, hi, INK, arrow=.72); curve(a, v, lo, ALT, arrow=.72)
    point(a, 10, 300, "1", 12, 14); point(a, 30, 100, "2", 14, 12)
    a.text(18, 251, f"cesta a\n$A_a$ = {num(3 * log(3), 1)} + {num(4 - 3 * log(3), 1)} = {num(4, 1)} kJ", weight="bold")
    a.text(17.4, 197, f"+{num(4 - 3 * log(3), 1)}", size=16, weight="bold", ha="center", va="center")
    a.text(20, 50, f"cesta b\n$A_b$ = {num(3 * log(3), 1)} kJ", color=ALT, weight="bold", ha="center", va="center")
    values(a, [(10, "$V_1$", "10"), (30, "$V_2$", "30")], [(300, "$p_1$", "300"), (100, "$p_2$", "100")])
    save(fig, 3, "cesty")


def carnot_pv():
    fig, a = plt.subplots(figsize=COLUMN, layout="constrained")
    axes(a, "V [l]", "p [kPa]", (0, 84), (0, 420))
    X, Y = [], []
    for i, j, n, col in ((0, 1, 1, HOT), (1, 2, K, INK), (2, 3, 1, COLD), (3, 0, K, INK)):
        x = np.linspace(V[i], V[j], 100); y = P[i] * (V[i] / x)**n
        curve(a, x, y, col); X += [*x]; Y += [*y]
    a.fill(X, Y, color=WORK, lw=0, zorder=.8)
    for i, d in enumerate(((14, 10), (10, 14), (8, 15), (-13, -11))):
        point(a, V[i], P[i], str(i + 1), *d)
    a.text(22, 225, "izoterma $T_1$ = 450 K", color=HOT); a.text(49, 92, "adiabata")
    a.text(37, 15, "izoterma $T_2$ = 300 K", color=COLD, size=17, ha="center", bbox=dict(fc="white", ec="none", pad=1))
    a.annotate("adiabata", (12.4, 262), (30, 310), va="center", arrowprops=dict(arrowstyle="-", color=INK, lw=1.2))
    values(a, [(v, f"$V_{n}$", num(v, 0 if n < 3 else 1), "low" if n == 4 else "") for v, n in zip(V, (1, 2, 3, 4))],
           [(p, f"$p_{n}$", num(p)) for p, n in zip(P, (1, 2, 3, 4))])
    save(fig, 3, "carnot-pv")


def carnot_ts():
    fig, a = plt.subplots(figsize=COLUMN, layout="constrained")
    axes(a, "S [J/K]", "T [K]", (S1 - 4, S2 + 4), (0, 540))
    a.fill([S1, S2, S2, S1], [T2, T2, T1, T1], color=WORK, lw=0, zorder=.8)
    a.fill([S1, S2, S2, S1], [0, 0, T2, T2], color=GREY, alpha=.12, lw=0)
    c = [(S1, T1), (S2, T1), (S2, T2), (S1, T2)]
    for i, col in enumerate((HOT, INK, COLD, INK)):
        (x0, y0), (x1, y1) = c[i], c[(i + 1) % 4]
        curve(a, np.linspace(x0, x1, 50), np.linspace(y0, y1, 50), col)
    for i, d in enumerate(((-12, 14), (12, 14), (14, -12), (-14, -12))):
        point(a, *c[i], str(i + 1), *d)
    m = (S1 + S2) / 2
    a.text(m, T1 + 25, f"$Q_p = T_1·(S_2 - S_1)$ = {num(Q1, 2)} kJ", color=HOT, ha="center", size=17)
    a.text(m, 375, f"W = {num(Q1 - Q2, 2)} kJ", ha="center", va="center", weight="bold")
    a.text(m, 150, f"$Q_o = T_2·(S_2 - S_1)$\n= {num(Q2, 2)} kJ", color=COLD, ha="center", va="center", size=17)
    values(a, [(S1, "$S_1$", num(S1, 1)), (S2, "$S_2$", num(S2, 1))], [(T1, "$T_1$", "450"), (T2, "$T_2$", "300"), (0, "", "0")])
    save(fig, 3, "carnot-ts")


def ts_teplo():
    """1 kg of helium heated at constant 100 kPa from 300 to 1200 K (its cp really is constant)."""
    M = 4.0026                                                      # g/mol
    cp, Ta, Tm, Tb = 2.5 * R / M, 300, 500, 1200
    s = lambda T: 126.15 / M + cp * np.log(T / 298.15)              # from S°(He) at 298,15 K, 100 kPa
    sa, sm, sb = s(Ta), s(Tm), s(Tb)
    fig, a = plt.subplots(figsize=COLUMN, layout="constrained")
    axes(a, "s [kJ/(kg·K)]", "T [K]", (sa - 1.6, sb + 1.2), (0, 1450))
    T = np.linspace(Ta, Tb, 200)
    a.fill_between(s(T), T, color=HOT, alpha=.13, lw=0)
    w = .25; d = Tm * np.exp(np.linspace(-w, w, 20) / cp)
    a.fill_between(s(d), d, color=HOT, alpha=.55, lw=0)
    curve(a, s(T), T, HOT, arrow=.7)
    point(a, sa, Ta, "1", -4, 16); point(a, sb, Tb, "2", -4, 17)
    a.plot([a.get_xlim()[0], sm], [Tm, Tm], color=GREY, lw=1.2, ls=(0, (5, 4)), zorder=1)
    a.annotate("dq = T·ds", (sm, 390), (sm + .75, 390), va="center", arrowprops=dict(arrowstyle="-", color=INK, lw=1.2))
    a.text((sm + w + sb) / 2, 150, f"q = {num(cp * (Tb - Ta))} kJ/kg", color=HOT, ha="center", va="center", weight="bold", size=17)
    a.text(sa - 1.3, 1340, "ohřev helia, p = 100 kPa", va="center", size=17)
    # width of the strip, marked under the axis
    under = a.get_xaxis_transform()
    for x in (sm - w, sm + w):
        a.plot([x, x], [0, -.05], transform=under, color=INK, lw=1.3, clip_on=False)
    a.text(sm, -.065, "ds", transform=under, ha="center", va="top", size=18)
    values(a, [(sa, "$s_1$", num(sa, 1)), (sb, "$s_2$", num(sb, 1))],
           [(Ta, "$T_1$", "300"), (Tm, "$T$", num(Tm)), (Tb, "$T_2$", num(Tb)), (0, "", "0")])
    save(fig, 3, "ts-teplo")


def priklad1():
    """Only the given values, in °C as in the task: converting to kelvins is up to the students.

    Drawn in kelvins, so the areas reach down to absolute zero; only the labels are in °C.
    """
    Ta, Tb, sa, sb, ds = 450 + 273.15, 100 + 273.15, 1.56, 6.85, 1.59
    fig, a = plt.subplots(figsize=COLUMN, layout="constrained")
    axes(a, "s [kJ/(kg·K)]", "t [°C]", (0, 8), (0, 850))
    c = [(sa, Tb), (sa + ds, Ta), (sb, Ta), (sb - ds, Tb)]
    a.fill(*zip(*c), color=WORK, lw=0, zorder=.8)
    a.fill([sa, sb - ds, sb, sb, sa], [Tb, Tb, Ta, 0, 0], color=GREY, alpha=.12, lw=0)
    for i, col in enumerate((HOT, HOT, INK, COLD)):
        (x0, y0), (x1, y1) = c[i], c[(i + 1) % 4]
        curve(a, np.linspace(x0, x1, 50), np.linspace(y0, y1, 50), col)
    g = dict(color=GREY, lw=1.2, ls=(0, (5, 4)), zorder=1)
    a.plot([0, sa + ds], [Ta, Ta], **g); a.plot([0, sa, sa], [Tb, Tb, 0], **g)
    a.plot([sb, sb], [Ta, 0], **g); a.plot([sb - ds] * 2, [Tb, 0], **g)
    a.annotate("", (sb, 150), (sb - ds, 150), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.3, shrinkA=0, shrinkB=0))
    a.text(sb - ds / 2, 170, "Δs = 1,59", ha="center", size=16)
    a.text((sa + sb) / 2, (Ta + Tb) / 2, "w", ha="center", va="center", weight="bold", size=22)
    values(a, [(sa, "$s_1$", "1,56"), (sb, "$s_2$", "6,85")], [(Ta, "$t_1$", "450"), (Tb, "$t_2$", "100"), (0, "", "−273")])
    save(fig, 3, "priklad1")


def tepelny_stroj():
    """Heat engine as an energy flow, widths to scale: the Carnot cycle of this deck (Q1 = W + |Q2|)."""
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon
    W_ = Q1 - Q2; k = .62 / Q1                                         # inches of arrow width per kJ
    fig = plt.figure(figsize=(4.4, 5.0)); a = fig.add_axes([0, 0, 1, 1]); a.set(xlim=(0, 4.4), ylim=(0, 5)); a.axis("off")
    for y, fc, ec, text in ((4.25, "#F8DEDB", HOT, "Ohřívač  $T_1$ = 450 K"), (.2, "#D9ECF7", COLD, "Chladič  $T_2$ = 300 K")):
        a.add_patch(FancyBboxPatch((.25, y + .1), 3.3, .5, boxstyle="round,pad=0,rounding_size=.1", fc=fc, ec=ec, lw=1.6))
        a.text(1.9, y + .35, text, ha="center", va="center", size=17, weight="bold", color=ec)
    cx, cy = 1.9, 2.5; w1, ww, w2 = Q1 * k, W_ * k, Q2 * k
    a.add_patch(Polygon([(cx - w1 / 2, 4.25), (cx + w1 / 2, 4.25), (cx + w1 / 2, cy), (cx - w1 / 2, cy)], fc=HOT, lw=0, zorder=1))
    x0 = cx - w1 / 2                                                    # |Q2| leaves on the left part, W on the right part
    a.add_patch(Polygon([(x0, cy), (x0 + w2, cy), (x0 + w2, 1.1), (x0 + w2 + .12, 1.1), (x0 + w2 / 2, .8), (x0 - .12, 1.1), (x0, 1.1)], fc=COLD, lw=0, zorder=1))
    y0 = cy - .05
    a.add_patch(Polygon([(cx, y0 + ww / 2), (3.75, y0 + ww / 2), (3.75, y0 + ww / 2 + .12), (4.15, y0), (3.75, y0 - ww / 2 - .12), (3.75, y0 - ww / 2), (cx, y0 - ww / 2)], fc="#2E7D32", lw=0, zorder=1))
    a.add_patch(Circle((cx, cy), .62, fc="white", ec=INK, lw=2, zorder=3)); a.text(cx, cy, "tepelný\nstroj", ha="center", va="center", size=15, zorder=4)
    a.text(cx + w1 / 2 + .12, 3.6, f"$Q_1$ = {num(Q1, 2)} kJ", va="center", size=16, color=HOT, weight="bold")
    a.text(3.35, y0 + ww / 2 + .3, f"W = {num(W_, 2)} kJ", ha="center", va="center", size=16, color="#2E7D32", weight="bold")
    a.text(x0 + w2 + .15, 1.45, f"$|Q_2|$ = {num(Q2, 2)} kJ", va="center", size=16, color=COLD, weight="bold")
    a.text(4.35, .02, "šířky šipek v měřítku, Carnotův cyklus\nz tohoto cvičení: η = 1/3", size=9.5, color=GREY, ha="right")
    save(fig, 3, "tepelny-stroj")


tepelny_stroj(); cesty(); carnot_pv(); carnot_ts(); ts_teplo(); priklad1()
print(f"Carnot: p {[round(x, 1) for x in P]} V {[round(x, 2) for x in V]} S {S1:.1f} {S2:.1f} Q {Q1:.3f} {Q2:.3f} eta {1 - T2 / T1:.3f}")
