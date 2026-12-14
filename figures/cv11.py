# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv11: monthly heat demand against the gain of solar collectors (data: fetch.py), solar heating schemes."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import scheme as sch
from style import CAPTION, COLD, GREY, HOT, INK, axes, num, save, values

SUN = "#E8A200"
AREA, EFF = 12, .40                 # collectors for heating support [m2], mean efficiency of the whole system
HEATING, WATER = 9000, 2800         # family house [kWh per year]
DAYS = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])


def bilance():
    d = np.genfromtxt(Path(__file__).parent / "plzen-slunce.csv", delimiter=",", skip_header=2, names=True); m = d["month"]
    dd = np.where(d["temperature"] < 13, (19 - d["temperature"]) * DAYS, 0)                      # degree days, heating below 13 C
    heat, water = HEATING * dd / dd.sum(), WATER * DAYS / DAYS.sum(); need = heat + water; gain = d["irradiation"] * AREA * EFF
    used = np.minimum(gain, need); over = gain - used
    print("need", need.round(), "gain", gain.round(), "over", over.round(), f"cover {used.sum() / need.sum():.0%}, unused {over.sum() / gain.sum():.0%}")
    fig, a = plt.subplots(figsize=CAPTION, layout="constrained"); fig.get_layout_engine().set(rect=(0, .055, 1, .945)); w = .4
    axes(a, "", "teplo [kWh/měsíc]", (.4, 12.6), (0, need.max() * 1.08))
    a.bar(m - w / 2, water, w, color=COLD, label="potřeba: teplá voda"); a.bar(m - w / 2, heat, w, bottom=water, color=COLD, alpha=.35, label="potřeba: vytápění")
    a.bar(m + w / 2, used, w, color=SUN, label="solární zisk: využitý"); a.bar(m + w / 2, over, w, bottom=used, color=HOT, label="solární zisk: přebytek")
    a.legend(loc="upper center", frameon=False, fontsize=17, bbox_to_anchor=(.5, 1.02))
    j = int(gain.argmax()); values(a, [(i + 1, "", t) for i, t in enumerate(("led", "úno", "bře", "dub", "kvě", "čvn", "čvc", "srp", "zář", "říj", "lis", "pro"))],
                                   [(0, "", "0"), (water[0], "", num(water[0])), (gain[j], "", num(gain[j])), (need[0], "", num(need[0]))])
    a.grid(False, axis="x"); a.tick_params(axis="x", length=0)
    fig.text(.005, .012, f"Výpočet: dům {num(HEATING + WATER)} kWh/rok, kolektory {AREA} m², sklon 45°, účinnost soustavy {num(EFF * 100)} %. Záření a teploty: Plzeň, průměr 2005–2023, PVGIS (Evropská komise, JRC)", size=12, color=GREY)
    save(fig, 11, "sezonni-bilance")


SIZE = (6.2, 4.5)                    # a column under one line of text


def snake(x0, x1, x2, y1, y2):
    """Coil entered and left at x0, between x1 and x2."""
    y = np.linspace(y1, y2, 4); return [(x0, y[0]), (x2, y[0]), (x2, y[1]), (x1, y[1]), (x1, y[2]), (x2, y[2]), (x2, y[3]), (x0, y[3])]


def solar(a, X, hot=1.35, cold=.75, x=2.3, name=(1.55, 2.35)):
    """Sun, collector and the solar circuit up to X; pump in the return."""
    sch.sun(a, .5, 3.95); lo, up = sch.collector(a, .3, 2.25, 1.75)
    sch.pipe(a, [up, (x, up[1]), (x, hot), (X, hot)], HOT, arrows=(.55,)); sch.pipe(a, [(X, cold), (lo[0], cold), lo], COLD, arrows=((X - 1.95) / (X - lo[0] + lo[1] - cold), .85)); sch.pump(a, 1.25, cold, 180)
    sch.label(a, *name, "kolektor", 16)


def store(a, x, w=1.3):
    """Tank with the solar coil at the bottom, hot water out at the top, cold water in."""
    sch.tank(a, x, .42, w, 3.15); sch.tube(a, snake(x, x + .3, x + w - .25, 1.35, .75), INK, 2.6)
    sch.tube(a, [(x, 1.35), (x + .3, 1.35)], HOT); sch.tube(a, [(x, .75), (x + .3, .75)], COLD)


def tap(a, x):
    sch.pipe(a, [(x, 3.57), (x, 4.2), (6.1, 4.2)], HOT, arrows=(.75,)); sch.pipe(a, [(6.1, .15), (x, .15), (x, .42)], COLD, arrows=(.45,), z=1)
    sch.label(a, x + .15, 3.95, "teplá voda", 16, ha="left", color=HOT); sch.label(a, 6.1, .36, "studená voda", 16, ha="right", color=COLD)


def boiler(a, x, y):
    """Back-up heating: coil in the upper part of a tank that ends at x."""
    sch.tube(a, [(x, y + .62), (x - .95, y + .62), (x - .95, y + .41), (x - .3, y + .41), (x - .3, y + .2), (x - .95, y + .2), (x - .95, y), (x, y)], INK, 2.6)
    sch.pipe(a, [(5.0, y + .62), (x, y + .62)], HOT, arrows=(.5,)); sch.pipe(a, [(x, y), (5.0, y)], COLD, arrows=(.5,)); sch.box(a, 5.0, y - .15, 1.05, .92); sch.label(a, 5.52, y + .31, "kotel", 17, weight="bold")


def ohrev():
    fig, a = sch.canvas(*SIZE); X = 2.95
    solar(a, X); store(a, X); tap(a, X + .65); boiler(a, X + 1.3, 2.2); sch.label(a, 1.25, .33, "čerpadlo", 15)
    save(fig, 11, "ohrev-tuv")


def ohrev_vytapeni():
    """The tank holds heating water; tap water only passes through it in its own coil."""
    fig, a = sch.canvas(*SIZE); X = 2.95; R = X + 1.3; solar(a, X); store(a, X); sch.label(a, 1.25, .33, "čerpadlo", 15); sch.label(a, X + .65, .18, "zásobník topné vody", 14)
    x1, x2, xc = X + .25, X + .78, X + 1.05; ys = np.linspace(1.75, 3.2, 8); pts = [(xc, 1.75)]
    for k, y in enumerate(ys):
        pts += [(x2, y), (x1, y)] if k % 2 == 0 else [(x1, y), (x2, y)]
    sch.tube(a, pts + [(x2, 3.4)], INK, 2.6)
    sch.pipe(a, [(6.1, 3.82), (xc, 3.82), (xc, 1.75)], COLD, arrows=(.2,), z=5); sch.pipe(a, [(x2, 3.38), (x2, 4.25), (6.1, 4.25)], HOT, arrows=(.75,), z=5)
    sch.label(a, 4.2, 4.04, "teplá voda", 14, ha="left", color=HOT); sch.label(a, 6.1, 3.6, "studená voda", 14, ha="right", color=COLD)
    sch.pipe(a, [(5.0, 3.1), (R, 3.1)], HOT, arrows=(.5,)); sch.pipe(a, [(R, 2.5), (5.0, 2.5)], COLD, arrows=(.5,)); sch.box(a, 5.0, 2.35, 1.05, .92); sch.label(a, 5.52, 2.81, "kotel", 17, weight="bold")
    sch.pipe(a, [(R, 2.0), (5.25, 2.0), (5.25, 1.6)], HOT, arrows=(.35,)); sch.pipe(a, [(5.8, 1.1), (5.8, .85), (R, .85)], COLD, arrows=(.6,)); sch.radiator(a, 5.0, 1.05); sch.label(a, 5.65, 1.84, "topení", 15)
    save(fig, 11, "ohrev-tuv-vytapeni")


def samotizny():
    fig, a = sch.canvas(*SIZE); sch.sun(a, .5, 3.95); lo, up = sch.collector(a, .55, .75, 2.1, 35)
    sch.pipe(a, [up, (2.75, up[1]), (2.75, 3.6), (3.2, 3.6)], HOT, arrows=(.6,)); sch.pipe(a, [(4.3, 2.95), (4.3, .4), (lo[0], .4), lo], COLD, arrows=(.2, .7)); sch.tank(a, 3.2, 2.95, 2.2, .95)
    sch.label(a, 4.3, 3.43, "zásobník", 17, weight="bold"); sch.label(a, 2.05, 1.13, "kolektor", 16)
    sch.pipe(a, [(5.4, 3.7), (6.15, 3.7)], HOT, arrows=(.6,)); sch.pipe(a, [(6.15, 3.15), (5.4, 3.15)], COLD, arrows=(.5,)); sch.label(a, 6.15, 4.15, "teplá voda", 15, ha="right", color=HOT); sch.label(a, 6.15, 2.72, "studená voda", 15, ha="right", color=COLD)
    sch.label(a, 2.62, 2.95, "teplá kapalina\nje lehčí, stoupá", 15, ha="right", color=HOT); sch.label(a, 4.45, 1.45, "chladná je těžší,\nklesá", 15, ha="left", color=COLD)
    save(fig, 11, "samotizny")


def nuceny():
    fig, a = sch.canvas(*SIZE); X = 3.2; solar(a, X, x=2.6, name=(1.2, 2.3)); store(a, X); tap(a, X + .65); dash = dict(color=GREY, lw=2, ls=(0, (3, 2)), zorder=2)
    a.plot([1.45, 1.95, 1.95], [3.2, 3.2, 1.95], **dash); a.plot([2.1, X + .12], [1.7, 1.7], **dash); a.plot([1.25, 1.25], [1.45, .98], **dash)
    for x, y, t, dx, dy in ((1.42, 3.2, "$t_1$", -.25, .42), (X + .15, 1.7, "$t_2$", .3, .1)):
        a.plot(x, y, "o", color=INK, ms=9, zorder=9); sch.label(a, x + dx, y + dy, t, 18)
    sch.box(a, .8, 1.43, 1.3, .54, fc="white"); sch.label(a, 1.45, 1.7, "regulace", 16); sch.label(a, 1.25, .33, "čerpadlo", 15)
    sch.label(a, 4.7, 2.3, "$t_1 > t_2$", 20, ha="left"); sch.label(a, 4.7, 1.82, "čerpadlo\nběží", 16, ha="left")
    save(fig, 11, "nuceny")


def bazen():
    fig, a = sch.canvas(*SIZE); solar(a, 2.85, 1.65, .85); sch.box(a, 2.85, .65, .55, 1.2)
    for x in np.linspace(2.95, 3.3, 5):
        a.plot([x, x], [.75, 1.75], color=GREY, lw=2, zorder=5)
    sch.pipe(a, [(3.4, 1.65), (4.2, 1.65)], HOT, arrows=(.55,)); sch.pipe(a, [(4.2, .85), (3.4, .85)], COLD, arrows=()); sch.pump(a, 3.8, .85, 180)
    a.add_patch(plt.Rectangle((4.2, .5), 1.85, 1.35, fc=COLD, alpha=.3, lw=0, zorder=2)); a.plot([4.2, 4.2, 6.05, 6.05], [2.1, .5, .5, 2.1], color=INK, lw=3, zorder=4); a.plot([4.2, 6.05], [1.85] * 2, color=COLD, lw=2)
    sch.label(a, 5.12, 1.2, "bazén", 18, weight="bold"); sch.label(a, 3.12, 2.2, "deskový\nvýměník", 15); sch.label(a, 1.25, .4, "solární okruh\n(nemrznoucí směs)", 14, va="top"); sch.label(a, 4.6, .3, "bazénová voda", 14, va="center")
    save(fig, 11, "bazen")


def pritapeni():
    fig, a = sch.canvas(*SIZE); X = 2.75; solar(a, X, x=2.2); store(a, X); R = X + 1.3
    a.plot([X - .18, X + .85], [2.55, 2.55], color="#E07B00", lw=7, zorder=5, solid_capstyle="round"); sch.box(a, X - .32, 2.4, .24, .3, .04, fc="#E07B00")
    sch.label(a, X + .65, 2.88, "elektropatrona", 13)
    sch.pipe(a, [(X + .65, 3.57), (X + .65, 4.0), (4.7, 4.0), (4.7, 3.62), (5.0, 3.62)], HOT, arrows=(.45,)); sch.pipe(a, [(5.0, 2.95), (4.55, 2.95), (4.55, 2.5), (R, 2.5)], COLD, arrows=(.83,)); sch.box(a, 5.0, 2.8, .45, 1.0)
    for x in np.linspace(5.09, 5.36, 4):
        a.plot([x, x], [2.9, 3.7], color=GREY, lw=2, zorder=5)
    sch.pipe(a, [(5.45, 3.62), (6.15, 3.62)], HOT, arrows=(.6,)); sch.pipe(a, [(6.15, 2.95), (5.45, 2.95)], COLD, arrows=(.5,)); sch.label(a, 6.15, 4.05, "teplá voda", 15, ha="right", color=HOT); sch.label(a, 6.15, 2.52, "studená voda", 15, ha="right", color=COLD)
    sch.pipe(a, [(R, 2.0), (5.25, 2.0), (5.25, 1.6)], HOT, arrows=(.35,)); sch.pipe(a, [(5.8, 1.1), (5.8, .85), (R, .85)], COLD, arrows=(.6,)); sch.radiator(a, 5.0, 1.05); sch.label(a, 5.65, 1.84, "topení", 15)
    sch.label(a, 3.4, .18, "zásobník topné vody", 14); sch.label(a, 1.25, .33, "čerpadlo", 15)
    save(fig, 11, "tuv-pritapeni")


bilance(); ohrev(); ohrev_vytapeni(); samotizny(); nuceny(); bazen(); pritapeni()
