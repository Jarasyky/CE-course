# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv9: wind and solar output, midday surplus, energy management cycle. Data: fetch.py."""
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import scheme as sch
from style import ALT, CAPTION, COLD, COLUMN, GREY, HOT, INK, axes, num, save, values

SUN = "#E8A200"


SOURCE = dict(size=12, color=GREY)


def load(name):
    return np.genfromtxt(Path(__file__).parent / name, delimiter=",", skip_header=2, names=True, dtype=None, encoding="utf-8")


WEEKDAY = ("po", "út", "st", "čt", "pá", "so", "ne")
czech = lambda q: f"{q.day}. {q.month}. {q.year}"


def vitr_fv():
    d = load("cz-vitr-fv.csv"); t = np.arange(len(d)) / 4; days = [date.fromisoformat(d["time"][i][:10]) for i in (0, 96, 192)]
    fig, ax = plt.subplots(1, 2, figsize=CAPTION, layout="constrained"); fig.get_layout_engine().set(wspace=.06, rect=(0, .05, 1, .95))
    for a, key, color, name, top in zip(ax, ("wind", "solar"), (COLD, SUN), ("větrné elektrárny v ČR", "fotovoltaika v ČR"), (340, 3700)):
        y = d[key]; k = y.argmax(); axes(a, "", "výkon [MW]", (0, 72), (0, top))
        a.fill_between(t, y, color=color, alpha=.18, lw=0); a.plot(t, y, color=color, lw=2.4)
        a.text(1.5, top * .91, name, weight="bold", size=18, va="center")
        marks = [(0, "", "0")]
        for k in ([y.argmin(), y.argmax()] if key == "wind" else [96 + y[96:192].argmax(), y.argmax()]):
            a.plot([0, t[k]], [y[k]] * 2, color=GREY, lw=1.2, ls=(0, (5, 4)), zorder=1); a.plot(t[k], y[k], "o", color=INK, ms=7, zorder=6); marks.append((y[k], "", num(y[k])))
        values(a, [(12 + 24 * i, "", f"{WEEKDAY[q.weekday()]} {q.day}. {q.month}.") for i, q in enumerate(days)], marks); a.tick_params(axis="x", length=0); a.grid(False, axis="x")
        for x in (24, 48):
            a.axvline(x, ymax=.84, color="#C8C8C8", lw=1.2, zorder=0)
    fig.text(.005, .012, f"Data: energy-charts.info (Fraunhofer ISE), {czech(days[0])} – {czech(days[-1])}, CC BY 4.0", **SOURCE)
    save(fig, 9, "vitr-fv")


def prebytek():
    d = load("de-prebytek.csv"); t = np.arange(len(d)) / 4; other, gen, use, price = d["other"] / 1e3, (d["other"] + d["solar"]) / 1e3, d["load"] / 1e3, d["price"]
    fig, (a, b) = plt.subplots(2, 1, figsize=COLUMN, height_ratios=(2.1, 1), sharex=True, layout="constrained"); fig.get_layout_engine().set(hspace=.02, rect=(0, .05, 1, .95))
    k, m = (gen - use).argmax(), price.argmin(); print(f"surplus max {gen[k] - use[k]:.1f} GW at {t[k]} h ({gen[k]:.1f} / {use[k]:.1f}); price min {price[m]} at {t[m]} h, negative {(price < 0).sum() / 4} h")
    axes(a, "", "výkon [GW]", (0, 24), (0, 68))
    a.fill_between(t, other, color="#DADADA", lw=0); a.fill_between(t, other, gen, color=SUN, alpha=.45, lw=0)
    a.fill_between(t, use, gen, where=gen > use, interpolate=True, color=HOT, alpha=.6, lw=0); a.plot(t, use, color=INK, lw=3)
    a.text(3.6, 12, "ostatní zdroje", ha="center", size=16); a.text(13, 25, "fotovoltaika", ha="center", size=16)
    a.text(.4, 48.5, "spotřeba", size=16, weight="bold"); a.text(13, 60.5, "přebytek", ha="center", size=17, weight="bold", color=HOT)
    a.plot([t[k]] * 2, [use[k], gen[k]], "o", color=INK, ms=6, zorder=6)
    for y in (use[k], gen[k]):
        a.plot([0, t[k]], [y, y], color=GREY, lw=1.1, ls=(0, (5, 4)), zorder=1.5)
    values(a, [(h, "", str(h)) for h in (0, 6, 12, 18, 24)], [(0, "", "0"), (use[k], "", num(use[k])), (gen[k], "", num(gen[k]))]); a.grid(False); a.tick_params(labelbottom=False)
    axes(b, "denní doba [h]", "", (0, 24), (-580, 290)); b.step(t, price, where="post", color=ALT, lw=2.6)
    b.fill_between(t, price, 0, where=price < 0, step="post", color=ALT, alpha=.2, lw=0); b.axhline(0, color=INK, lw=1.2)
    b.text(.4, -300, "cena\n[€/MWh]", size=16, va="center", color=ALT, weight="bold")
    values(b, [(h, "", str(h)) for h in (0, 6, 12, 18, 24)], [(price.max(), "", num(price.max())), (0, "", "0"), (price[m], "", "−" + num(-price[m]))]); b.grid(False)
    fig.text(.005, .01, f"Německo {czech(date.fromisoformat(d['time'][0][:10]))}, data: energy-charts.info (Fraunhofer ISE), SMARD.de, CC BY 4.0", size=11, color=GREY)
    save(fig, 9, "prebytek")


def pdca():
    fig, a = sch.canvas(*COLUMN); w, h = 2.5, .86; c, d = 3.1, 2.5
    fills = dict(P=COLD, D="#3E8E41", C=SUN, A=ALT)
    steps = (("P", 0, 2.05, "měření spotřeby"), ("P", 1.75, .74, "stanovení\npotenciálu úspor"), ("D", 1.75, -.74, "realizace\nopatření"),
             ("C", 0, -2.05, "vyhodnocení\nspotřeby"), ("C", -1.75, -.74, "porovnání\nvelikosti úspor"), ("A", -1.75, .74, "aktualizace\nkoncepce"))
    for k, dx, dy, t in steps:
        x, y = c + dx, d + dy
        sch.box(a, x - w / 2, y - h / 2, w, h, .14, ec=fills[k], lw=3)
        sch.box(a, x - w / 2, y - h / 2, .5, h, .14, fc=fills[k], ec=fills[k], lw=3); sch.letter(a, x - w / 2 + .25, y, k, 22); a.patches[-1].set_color("white")
        sch.label(a, x + .25, y, t, 15, va="center")
    for x, y, ang in ((1.0, 1.4, -35), (1.75, 0, -90), (1.0, -1.4, -145), (-1.0, -1.4, 145), (-1.75, 0, 90), (-1.0, 1.4, 35)):
        sch.arrow(a, c + x, d + y, ang, GREY, .13)
    sch.label(a, c, d, "PDCA", 26, va="center", weight="bold", color=GREY)
    save(fig, 9, "pdca")


vitr_fv(); prebytek(); pdca()
