# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*", "CoolProp==7.*"]
# ///
"""Figures for cv4: phase diagram of water from the steam tables."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from steam import K0, PC, PT, TC, TT, w
from style import CAPTION, COLD, GREY, INK, axes, point, save, values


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


pvt_pt()
