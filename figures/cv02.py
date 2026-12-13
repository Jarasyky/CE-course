# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv2: ideal gas, always 1 mol. Units: V [l], p [kPa], T [K]."""
import matplotlib.pyplot as plt
import numpy as np

from style import COLD, COLUMN, HOT, INK, WIDE, axes, curve, num, point, save, values

R = 8.314                       # J/(mol K); l * kPa = J


def izokrivky():
    fig, (a, b, c) = plt.subplots(1, 3, figsize=WIDE, layout="constrained", gridspec_kw={"wspace": .06})
    lim = dict(xlim=(0, 52), ylim=(0, 300))

    V300 = R * 300 / 100                                # 1 mol at 300 K, 100 kPa
    T = 300; V1, V2 = 10, V300; p1, p2 = R * T / V1, R * T / V2
    axes(a, "V [l]", "p [kPa]", **lim)
    v = np.linspace(R * T / 290, 49, 200); a.plot(v, R * T / v, color=INK, lw=1.3)
    v = np.linspace(V1, V2, 100); curve(a, v, R * T / v, INK)
    point(a, V1, p1, "1", 14, 10); point(a, V2, p2, "2", 8, 16)
    a.text(18.5, 190, "izoterma\n(hyperbola)"); a.text(18.5, 160, "$T$ = 300 K", size=17)
    values(a, [(V1, "$V_1$", "10"), (V2, "$V_2$", num(V2, 1), "low")], [(p1, "$p_1$", num(p1)), (p2, "$p_2$", num(p2))])

    p = 100; V1, V2 = V300, 1.6 * V300
    axes(b, "V [l]", "p [kPa]", **lim)
    curve(b, np.linspace(V1, V2, 50), np.full(50, p), INK)
    point(b, V1, p, "1", 0, 18); point(b, V2, p, "2", 0, 18)
    b.text(28, 160, "izobara (přímka)", ha="center")
    for V, n in ((V1, 1), (V2, 2)):
        b.text(V - 1, p - 25, f"$T_{n}$ = {num(p * V / R)} K", size=16, ha="right" if n == 1 else "center",
               bbox=dict(fc="white", ec="none", pad=1.5))
    values(b, [(V1, "$V_1$", num(V1, 1)), (V2, "$V_2$", num(V2, 1), "low")], [(p, "$p$", "100")])

    V = V300; p1, p2 = 100, 200
    axes(c, "V [l]", "p [kPa]", **lim)
    curve(c, np.full(50, V), np.linspace(p1, p2, 50), INK)
    point(c, V, p1, "1", 16, 0); point(c, V, p2, "2", 16, 0)
    c.text(26, 245, "izochora (přímka)", ha="center")
    for q, n in ((p1, 1), (p2, 2)):
        c.text(V - 1.5, q + 12, f"$T_{n}$ = {num(q * V / R)} K", size=16, ha="right")
    values(c, [(V, "$V$", num(V, 1))], [(p1, "$p_1$", "100"), (p2, "$p_2$", "200")])
    save(fig, 2, "izokrivky")


def stavova_rovnice():
    T0, T, p0, p = 300, 600, 100, 160
    V0, X, V = R * T0 / p0, R * T / p0, R * T / p
    fig, a = plt.subplots(figsize=COLUMN, layout="constrained")
    axes(a, "V [l]", "p [kPa]", (0, 60), (0, 200))
    curve(a, np.linspace(V0, X, 80), np.full(80, p0), HOT, arrow=.6)
    v = np.linspace(X, V, 80); curve(a, v, R * T / v, COLD)
    point(a, V0, p0, "", 0, 0); point(a, X, p0, "", 0, 0); point(a, V, p, "", 0, 0)
    a.text(V0 - 1, p0 + 8, "$T_0$ = 300 K", ha="right", size=17); a.text(X + 1, p0 + 8, "$T$", size=20)
    a.text(V + 1, p + 8, "$T$ = 600 K", size=17)
    a.text(42.5, 130, "2) izoterma", color=COLD); a.text(41, p0 - 17, "1) izobara", color=HOT, ha="center")
    values(a, [(V0, "$V_0$", num(V0, 1)), (V, "$V$", num(V, 1), "low"), (X, "$X$", num(X, 1))],
           [(p0, "$p_0$", "100"), (p, "$p$", "160")])
    save(fig, 2, "stavova-rovnice")


def adiabata():
    """Air expands from 10 l to 30 l, once isothermally, once adiabatically."""
    T1, V1, V2, k = 300, 10, 30, 1.4
    p1 = R * T1 / V1; pT, pS = p1 * V1 / V2, p1 * (V1 / V2)**k
    fig, a = plt.subplots(figsize=COLUMN, layout="constrained")
    axes(a, "V [l]", "p [kPa]", (0, 36), (0, 280))
    v = np.linspace(V1, V2, 100)
    curve(a, v, p1 * V1 / v, HOT); curve(a, v, p1 * (V1 / v)**k, INK)
    point(a, V1, p1, "1", 14, 10); point(a, V2, pT, "2", 14, 12); point(a, V2, pS, "3", 14, -8)
    a.text(18, 160, "izoterma, $T$ = 300 K\n$p·V$ = konst.", color=HOT)
    a.text(10.6, 33, "adiabata, $p·V^{\\,κ}$ = konst.", size=17, bbox=dict(fc="white", ec="none", pad=2))
    a.text(10.6, 11, f"$T_3$ = {num(T1 * (V1 / V2)**(k - 1))} K", size=17, bbox=dict(fc="white", ec="none", pad=1))
    values(a, [(V1, "$V_1$", "10"), (V2, "$V_2 = V_3$", "30")],
           [(p1, "$p_1$", num(p1)), (pT, "$p_2$", num(pT)), (pS, "$p_3$", num(pS))])
    save(fig, 2, "adiabata")


izokrivky(); stavova_rovnice(); adiabata()
