# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv10: monthly heat demand against the gain of solar collectors (data: fetch.py), solar heating schemes."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import scheme as sch
from style import ALT, CAPTION, COLD, GREY, HOT, INK, PRIMARY, axes, num, save, values
from style import WATER as FEED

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
    save(fig, 10, "sezonni-bilance")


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
    save(fig, 10, "ohrev-tuv")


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
    save(fig, 10, "ohrev-tuv-vytapeni")


def samotizny():
    fig, a = sch.canvas(*SIZE); sch.sun(a, .5, 3.95); lo, up = sch.collector(a, .55, .75, 2.1, 35)
    sch.pipe(a, [up, (2.75, up[1]), (2.75, 3.6), (3.2, 3.6)], HOT, arrows=(.6,)); sch.pipe(a, [(4.3, 2.95), (4.3, .4), (lo[0], .4), lo], COLD, arrows=(.2, .7)); sch.tank(a, 3.2, 2.95, 2.2, .95)
    sch.label(a, 4.3, 3.43, "zásobník", 17, weight="bold"); sch.label(a, 2.05, 1.13, "kolektor", 16)
    sch.pipe(a, [(5.4, 3.7), (6.15, 3.7)], HOT, arrows=(.6,)); sch.pipe(a, [(6.15, 3.15), (5.4, 3.15)], COLD, arrows=(.5,)); sch.label(a, 6.15, 4.15, "teplá voda", 15, ha="right", color=HOT); sch.label(a, 6.15, 2.72, "studená voda", 15, ha="right", color=COLD)
    sch.label(a, 2.62, 2.95, "teplá kapalina\nje lehčí, stoupá", 15, ha="right", color=HOT); sch.label(a, 4.45, 1.45, "chladná je těžší,\nklesá", 15, ha="left", color=COLD)
    save(fig, 10, "samotizny")


def nuceny():
    fig, a = sch.canvas(*SIZE); X = 3.2; solar(a, X, x=2.6, name=(1.2, 2.3)); store(a, X); tap(a, X + .65); dash = dict(color=GREY, lw=2, ls=(0, (3, 2)), zorder=2)
    a.plot([1.45, 1.95, 1.95], [3.2, 3.2, 1.95], **dash); a.plot([2.1, X + .12], [1.7, 1.7], **dash); a.plot([1.25, 1.25], [1.45, .98], **dash)
    for x, y, t, dx, dy in ((1.42, 3.2, "$t_1$", -.25, .42), (X + .15, 1.7, "$t_2$", .3, .1)):
        a.plot(x, y, "o", color=INK, ms=9, zorder=9); sch.label(a, x + dx, y + dy, t, 18)
    sch.box(a, .8, 1.43, 1.3, .54, fc="white"); sch.label(a, 1.45, 1.7, "regulace", 16); sch.label(a, 1.25, .33, "čerpadlo", 15)
    sch.label(a, 4.7, 2.3, "$t_1 > t_2$", 20, ha="left"); sch.label(a, 4.7, 1.82, "čerpadlo\nběží", 16, ha="left")
    save(fig, 10, "nuceny")


def bazen():
    fig, a = sch.canvas(*SIZE); solar(a, 2.85, 1.65, .85); sch.box(a, 2.85, .65, .55, 1.2)
    for x in np.linspace(2.95, 3.3, 5):
        a.plot([x, x], [.75, 1.75], color=GREY, lw=2, zorder=5)
    sch.pipe(a, [(3.4, 1.65), (4.2, 1.65)], HOT, arrows=(.55,)); sch.pipe(a, [(4.2, .85), (3.4, .85)], COLD, arrows=()); sch.pump(a, 3.8, .85, 180)
    a.add_patch(plt.Rectangle((4.2, .5), 1.85, 1.35, fc=COLD, alpha=.3, lw=0, zorder=2)); a.plot([4.2, 4.2, 6.05, 6.05], [2.1, .5, .5, 2.1], color=INK, lw=3, zorder=4); a.plot([4.2, 6.05], [1.85] * 2, color=COLD, lw=2)
    sch.label(a, 5.12, 1.2, "bazén", 18, weight="bold"); sch.label(a, 3.12, 2.2, "deskový\nvýměník", 15); sch.label(a, 1.25, .4, "solární okruh\n(nemrznoucí směs)", 14, va="top"); sch.label(a, 4.6, .3, "bazénová voda", 14, va="center")
    save(fig, 10, "bazen")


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
    save(fig, 10, "tuv-pritapeni")


def zasobnik():
    """Cutaway of a tank with two coils. Dimensions in mm: Regulus R2DC 250 (manual R2DC 160-300, p. 5)."""
    from matplotlib.patches import Ellipse, PathPatch, Rectangle
    from matplotlib.path import Path
    fig, a = sch.canvas(6.2, 5.0); K, X, Y = .0028, 3.02, .42; t = sch.label
    px, py = (lambda v: X + K * np.asarray(v)), (lambda v: Y + K * np.asarray(v))

    def shell(r, lo, hi, dome):
        """Outline of a vessel with domed ends."""
        q = np.linspace(0, np.pi, 60); return np.r_[px(r * np.cos(q)), px(-r * np.cos(q))], np.r_[py(hi - dome + dome * np.sin(q)), py(lo + dome - dome * np.sin(q))]

    def rod(x, y, d, color, light, z):
        """Shaded bar or tube: outline, body, highlight."""
        w = d * K * 72
        for c, k in ((INK, w + 1.6), (color, w), (light, w * .3)):
            a.plot(x, y, color=c, lw=k, zorder=z, solid_capstyle="butt", solid_joinstyle="round")

    # feet, casing, insulation in section
    for x in (-190, 0, 190):
        a.add_patch(Rectangle((px(x - 22), py(0)), 44 * K, 40 * K, fc="#555555", ec=INK, lw=1, zorder=1))
    a.add_patch(plt.matplotlib.patches.FancyBboxPatch((px(-292 + 40), py(25 + 40)), (584 - 80) * K, (1535 - 80) * K, boxstyle=f"round,pad={40 * K}", fc="#F3DE9B", ec=INK, lw=2.2, zorder=2))
    rng = np.random.default_rng(1); a.scatter(px(rng.uniform(-284, 284, 900)), py(rng.uniform(38, 1550, 900)), s=1.6, color="#C9A94A", lw=0, zorder=2.1)
    # steel vessel: warm water at the top, cold at the bottom, shaded as the inside of a cylinder
    x, y = shell(250, 50, 1500, 95); a.fill(x, y, fc="#8C9196", ec=INK, lw=1.6, zorder=3); x, y = shell(241, 59, 1491, 92); clip = PathPatch(Path(np.c_[x, y]), transform=a.transData)
    cold, warm, n = np.array([.55, .79, .92]), np.array([.95, .60, .55]), 60
    for i in range(n):
        a.add_patch(Rectangle((px(-245), py(59 + 1432 * i / n)), 490 * K, 1432 * K / n * 1.2, fc=cold + (warm - cold) * i / (n - 1), lw=0, zorder=3.2)).set_clip_path(clip)
    for i in range(n):
        u = (i + .5) / n * 2 - 1
        a.add_patch(Rectangle((px(-241 + 482 * i / n), py(50)), 482 * K / n, 1460 * K, fc="black" if abs(u) > .45 else "white", alpha=.42 * (abs(u) - .45) ** 1.3 if abs(u) > .45 else .30 * (.45 - abs(u)), lw=0, zorder=3.3)).set_clip_path(clip)
    a.plot(x, y, color=INK, lw=1, zorder=3.4)

    # coils: back halves of the turns, then the front ones
    def helix(lo, hi, turns, color, light, dark):
        R = 185; q = np.linspace(0, 2 * np.pi * turns, 120 * turns + 1); h = lo + (hi - lo) * q / q[-1]; cx, cy, front = px(R * np.cos(q)), py(h - 26 * np.sin(q)), np.sin(q) >= -1e-9
        for side, z in ((~front, 4), (front, 5)):
            idx = np.flatnonzero(side)
            for g in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1):
                g = np.arange(max(g[0] - 1, 0), min(g[-1] + 2, len(q))); rod(cx[g], cy[g], 33, color if z == 5 else dark, light if z == 5 else color, z + g[0] * 1e-5)
        for v in (lo, hi):
            rod(px([R - 4, 335]), py([v, v]), 33, color, light, 5.5)

    helix(884, 1324, 8, "#A9AFB5", "#F2F4F5", "#767C82"); helix(204, 774, 9, "#A9AFB5", "#F2F4F5", "#767C82")
    # anode, heating element, sensors, water connections
    rod(px([0, 0]), py([1130, 1505]), 30, "#C9CDD1", "white", 4.5); a.add_patch(Rectangle((px(-45), py(1500)), 90 * K, 62 * K, fc="#555555", ec=INK, lw=1.2, zorder=6))
    for d in (-14, 14):
        rod(px([-300, 120]), py([835 + d] * 2), 13, "#E07B00", "#FFC27A", 5.8)
    a.add_patch(Ellipse((px(120), py(835)), 34 * K, 42 * K, fc="#E07B00", ec=INK, lw=.8, zorder=5.7)); a.add_patch(Rectangle((px(-372), py(795)), 80 * K, 80 * K, fc="#555555", ec=INK, lw=1.4, zorder=6))
    for v in (349, 1096):
        rod(px([-330, -205]), py([v, v]), 16, "#3C3C3C", "#8A8A8A", 5.9)
    for v in (74 + 16, 1454):
        rod(px([150, 335]), py([v, v]), 33, "#A9AFB5", "#F2F4F5", 5.5)
    # connections on the right
    for v, name, color, out in ((1454, "teplá voda", HOT, 1), (1324, "z kotle", HOT, 0), (884, "do kotle", COLD, 1), (774, "z kolektorů", HOT, 0), (204, "do kolektorů", COLD, 1), (90, "studená voda", COLD, 0)):
        a.annotate("", (px(335 + (125 if out else 5)), py(v)), (px(335 + (5 if out else 125)), py(v)), arrowprops=dict(arrowstyle="-|>,head_width=.28,head_length=.5", color=color, lw=2.6, shrinkA=0, shrinkB=0), zorder=7)
        t(a, px(475), py(v), name, 15, ha="left", color=color)
    # parts on the left
    for name, ty, x, v in (("hořčíková anoda", 1440, -8, 1400), ("horní výměník\n1,0 m²", 1235, -165, 1225), ("čidlo teploty", 1070, -330, 1096), ("elektrické\ntopné těleso", 835, -372, 835), ("dolní výměník\n1,2 m²", 560, -165, 520), ("čidlo teploty", 349, -330, 349), ("izolace 42 mm", 150, -272, 150)):
        a.plot([1.66, px(x)], [py(ty), py(v)], color=INK, lw=1.2, zorder=8); a.plot(px(x), py(v), "o", color=INK, ms=4, zorder=8.1); t(a, 1.6, py(ty), name, 15, ha="right")
    t(a, 3.1, .17, "Výška 1,56 m, průměr 0,58 m, objem vody 242 l. Rozměry: Regulus R2DC 250.", 11, color=GREY)
    save(fig, 10, "zasobnik")


def clanek():
    """Cutaway of a silicon cell with inverted pyramids; oblique projection, cut through the middle of the pits."""
    from matplotlib.patches import Polygon
    fig, a = sch.canvas(6.2, 5.0); U, NX, NY, H, PIT = .33, 11.5, 5.5, 2.0, .27; O, V = np.array([.3, 1.05]), np.array([.235, .165])
    P = lambda x, y, z=0: tuple(O + (x * U, H + z) + y * V)
    bars = (2, 8)                                   # cells with a contact instead of a pit
    def face(pts, fc, z, ec=INK, lw=.7):
        a.add_patch(Polygon(pts, fc=fc, ec=ec, lw=lw, zorder=z, joinstyle="round"))
    def facet(pts, fc, z):
        q = np.array(pts); area = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
        if area > 1e-6: face(pts, fc, z)            # only the facets turned to the viewer
    for j in range(5, -1, -1):                      # back to front; row 0 is cut in half
        y1 = j + .5; y0, yc = max(y1 - 1, 0), y1 - .5; z = 3 + (5 - j) * .1
        for k in range(12):
            x1 = min(k + 1, NX)
            if k in bars: face([P(k, y0), P(x1, y0), P(x1, y1), P(k, y1)], "#2F6FA8", z); continue
            c = P(k + .5, yc, -PIT)
            facet([P(k, y1), c, P(k + 1, y1)] if k < 11 else [P(k, y1), c, P(k + .5, y1)], "#3E86C4", z)
            facet([P(k, y0), c, P(k, y1)], "#1F4F80", z)
            if k < 11: facet([P(k + 1, y1), c, P(k + 1, y0)], "#8DBEE6", z)
            if j and k < 11: facet([P(k, y0), P(k + 1, y0), c], "#14395E", z)
    # cut faces: profile of the surface, layers below it
    front = []
    for k in range(12):
        front += [(k, 0)] if k in bars else [(k, 0), (k + .5, -PIT)]
    front = np.array(front, float); side = np.array([(0, -PIT)] + [p for j in range(5) for p in ((j + .5, 0), (j + 1, -PIT))] + [(5.5, 0)], float)
    side[-1] = (5.5, 0)
    BULK, N, ARC = "#E3E6EA", "#F2B27A", "#2F6FA8"
    for prof, at, dark in ((front, lambda t, z: P(t, 0, z), 1), (side, lambda t, z: P(NX, t, z), .88)):
        shade = lambda c: tuple(np.array(plt.matplotlib.colors.to_rgb(c)) * dark)
        band = lambda d0, d1: [at(t, z - d0) for t, z in prof] + [at(t, z - d1) for t, z in prof[::-1]]
        t0, t1 = prof[0][0], prof[-1][0]
        face([at(t, z) for t, z in prof] + [at(t1, -H), at(t0, -H)], shade(BULK), 4, lw=1.6)
        face(band(0, .2), shade(N), 4.1, lw=0); a.plot(*np.array([at(t, z - .2) for t, z in prof]).T, color=HOT, lw=2.2, zorder=4.2)
        face(band(0, .055), shade(ARC), 4.3, lw=.5)
        face([at(t0, -H), at(t1, -H), at(t1, -H + .2), at(t0, -H + .2)], shade("#A9AFB5"), 4.3, lw=1.2); face([at(t0, -H + .2), at(t1, -H + .2), at(t1, -H + .26), at(t0, -H + .26)], shade(ARC), 4.3, lw=.5)
    for k in (1.5, 5.5, 9.5):                       # local contacts at the back
        face([P(k - .3, 0, -H + .2), P(k + .3, 0, -H + .2), P(k + .3, 0, -H + .27), P(k - .3, 0, -H + .27)], "#A9AFB5", 4.4, lw=0)
        q = np.linspace(0, np.pi, 30); face([P(k + .62 * np.cos(v), 0, -H + .26 + .2 * np.sin(v)) for v in q], "#B9C6D8", 4.35, lw=1)
    for k in bars:                                  # front contacts
        l, r, t = k + .12, k + .88, .2
        face([P(l, 0, t), P(r, 0, t), P(r, NY, t), P(l, NY, t)], "#E4E7EA", 5, lw=1.2); face([P(r, 0), P(r, NY), P(r, NY, t), P(r, 0, t)], "#8C9196", 5, lw=1.2); face([P(l, 0, -.055), P(r, 0, -.055), P(r, 0, t), P(l, 0, t)], "#B8BDC2", 5.1, lw=1.2)
    t = sch.label
    def line(p, q):
        a.plot(*np.array([p, q]).T, color=INK, lw=1.3, zorder=8); a.plot(*q, "o", color=INK, ms=4.5, zorder=8)
    t(a, 1.35, 4.62, "kontakt (sběrnice)", 16); line((1.5, 4.45), P(2.5, 4.4, .2))
    t(a, 4.35, 4.62, "inverzní pyramidy s\nantireflexní vrstvou", 16); line((4.0, 4.33), P(6.5, 4.15, -.04))
    t(a, *P(6.1, 0, -.72), "oblast N", 17, weight="bold", color="#A85A10"); line(P(4.6, 0, -.72), P(3.5, 0, -PIT - .12))
    t(a, *P(6.1, 0, -1.04), "PN přechod", 17, weight="bold", color=HOT); line(P(8.15, 0, -1.04), P(8.5, 0, -.2))
    t(a, *P(6.1, 0, -1.36), "substrát typu P", 17, weight="bold")
    t(a, 1.0, .62, "zadní kontakt", 16); line((1.0, .78), P(2.3, 0, -H + .1)); t(a, 3.75, .62, "pasivace (SiO₂)", 16); line((3.6, .78), P(7.9, 0, -H + .23))
    t(a, 3.1, .18, "Tloušťky vrstev nejsou v měřítku.", 12, color=GREY)
    save(fig, 10, "stavba-clanku")


def trough(a, x, y, w=.95, f=.3):
    """Parabolic mirror in section, focus (absorber tube) at x, y, with rays."""
    u = np.linspace(-w / 2, w / 2, 40); v = y - f + u**2 / (4 * f); a.plot(x + u, v, color=INK, lw=5, zorder=4, solid_capstyle="round"); a.plot([x, x], [y - f, y - f - .35], color=INK, lw=3, zorder=3)
    for q in (-.36, -.18, .18, .36):
        a.plot([x + q, x + q, x], [y + .95, y - f + q**2 / (4 * f), y], color=SUN, lw=1.8, zorder=2.5)
    a.add_patch(plt.Circle((x, y), .085, fc=ALT, ec=INK, lw=1.5, zorder=6))


def store_tank(a, x, y, w, h, hot, text):
    sch.condenser(a, x, y, w, h, h * .9, PRIMARY if hot else "#F0C08A", .08); sch.label(a, x + w / 2, y + h / 2, text, 14, weight="bold")


def zlab():
    fig, a = sch.canvas(*CAPTION); t, p = sch.label, sch.pipe; T, B = 3.2, .62
    sch.sun(a, .55, 3.25, .2)
    p(a, [(5.3, B), (.3, B), (.3, 1.85), (4.1, 1.85), (4.1, T), (5.3, T)], ALT, arrows=(.25, .78, .93))
    for x in (1.0, 2.15, 3.3):
        trough(a, x, 1.85)
    t(a, 2.15, .9, "parabolická zrcadla", 15); t(a, 3.95, 3.02, "horký olej", 15, ha="right", color=ALT)
    # storage: oil heats the salt
    p(a, [(5.3, T), (5.3, B)], ALT, arrows=(.14, .88)); sch.box(a, 5.02, 1.3, .56, 1.3)
    sch.tube(a, [(5.3, 2.6), (5.3, 2.45), (5.15, 2.3), (5.45, 2.1), (5.15, 1.9), (5.45, 1.7), (5.3, 1.5), (5.3, 1.3)], ALT, 2.6)
    p(a, [(5.58, 2.4), (6.15, 2.4)], PRIMARY, arrows=(.6,)); p(a, [(6.15, 1.5), (5.58, 1.5)], PRIMARY, arrows=(.6,))
    store_tank(a, 6.15, 2.02, 1.3, .8, True, "horká sůl\n390 °C"); store_tank(a, 6.15, 1.08, 1.3, .8, False, "chladná sůl\n290 °C")
    # steam generator
    p(a, [(5.3, T), (7.85, T), (7.85, 1.95), (8.15, 1.95)], ALT, arrows=(.4,)); p(a, [(8.15, 1.35), (7.85, 1.35), (7.85, B), (5.3, B)], ALT, arrows=(.6,))
    sch.condenser(a, 8.15, 1.1, .85, 1.55, 1.1, FEED, .2); sch.tube(a, [(8.15, 1.95), (8.75, 1.95), (8.75, 1.75), (8.3, 1.75), (8.3, 1.55), (8.75, 1.55), (8.75, 1.35), (8.15, 1.35)], ALT, 2.8)
    t(a, 9.12, 1.75, "parní\ngenerátor", 14, ha="left")
    p(a, [(8.57, 2.65), (8.57, T), (9.95, T), (9.95, 2.75)], HOT, arrows=(.55,)); t(a, 9.2, 2.97, "pára", 15, color=HOT)
    sch.turbine(a, 9.95, 2.6, .8, .42, 1.0); sch.generator(a, 10.75, 11.25, 2.6); p(a, [(10.55, 2.15), (10.55, 1.55)], HOT, arrows=())
    sch.condenser(a, 10.1, 1.0, .9, .58, .16, FEED); sch.tube(a, [(11.0, 1.45), (10.3, 1.45), (10.3, 1.27), (11.0, 1.27)]); p(a, [(11.0, 1.45), (11.75, 1.45)], COLD, arrows=(.6,)); p(a, [(11.75, 1.27), (11.0, 1.27)], COLD, arrows=(.6,), z=3)
    sch.tower(a, 12.05, .8, 1.15, 1.45); p(a, [(10.55, 1.0), (10.55, B), (8.57, B), (8.57, 1.1)], FEED, arrows=(.35,)); sch.pump(a, 9.35, B, 180, .2)
    for x, name in ((2.15, "solární pole"), (6.3, "zásobníky tepla"), (10.3, "výroba páry a elektřiny")):
        t(a, x, 3.68, name, 17, weight="bold")
    t(a, 6.35, .17, "Den: olej nabíjí zásobníky. Noc: sůl proudí opačně a ohřívá olej. Andasol 1 (Španělsko): 28 500 t soli, 50 MW po dobu 7,5 h. Zdroj: Solar Millennium, 2008.", 12, color=GREY)
    save(fig, 10, "zlab-schema")


def vez():
    fig, a = sch.canvas(6.2, 5.0); t, p = sch.label, sch.pipe; G = .85
    a.plot([.05, 6.15], [G, G], color=INK, lw=2, zorder=2); sch.sun(a, .45, 4.5, .22); R = np.array([2.52, 4.3]); d = np.array([.28, -1]); d /= np.hypot(*d)
    for x in (.35, .88, 1.41, 1.94):                # each mirror halves the angle between the Sun and the receiver
        c = np.array([x, G + .42]); r = (R - c) / np.hypot(*(R - c)); n = (r - d) / np.hypot(*(r - d)); m = np.array([n[1], -n[0]]) * .2
        a.plot([x, x], [G, c[1]], color=INK, lw=2.5, zorder=3); a.plot(*np.array([c - m, c + m]).T, color="#2F6FA8", lw=6, zorder=5, solid_capstyle="round")
        a.plot(*np.array([c - d * 1.25, c]).T, color=SUN, lw=1.6, zorder=2); a.plot(*np.array([c, R]).T, color=SUN, lw=2.6, zorder=2, alpha=.8)
    a.add_patch(plt.Polygon([(2.55, G), (2.95, G), (2.87, 4.05), (2.63, 4.05)], fc=sch.BODY, ec=INK, lw=2, zorder=3)); sch.box(a, 2.52, 4.02, .46, .56, fc=SUN)
    t(a, 2.75, 4.78, "absorbér", 16, weight="bold"); t(a, 1.15, .62, "heliostaty", 16, weight="bold"); t(a, 2.75, .62, "věž", 16, weight="bold")
    p(a, [(2.98, 4.42), (3.95, 4.42), (3.95, 3.5)], PRIMARY, arrows=(.4,)); store_tank(a, 3.4, 2.75, 1.1, .78, True, "horká sůl\n565 °C"); store_tank(a, 3.4, 1.0, 1.1, .78, False, "sůl\n290 °C")
    p(a, [(3.4, 1.35), (3.17, 1.35), (3.17, 4.18), (2.98, 4.18)], PRIMARY, arrows=(.85,)); sch.pump(a, 3.17, 2.2, 90, .17)
    p(a, [(4.5, 3.1), (4.7, 3.1), (4.7, 2.45), (4.85, 2.45)], PRIMARY, arrows=(.5,)); p(a, [(4.85, 1.95), (4.7, 1.95), (4.7, 1.35), (4.5, 1.35)], PRIMARY, arrows=(.5,))
    sch.condenser(a, 4.85, 1.75, .5, 1.1, .85, FEED, .14); sch.tube(a, [(4.85, 2.45), (5.2, 2.45), (5.2, 2.28), (4.98, 2.28), (4.98, 2.12), (5.2, 2.12), (5.2, 1.95), (4.85, 1.95)], PRIMARY, 2.4)
    p(a, [(5.1, 2.85), (5.1, 3.75)], HOT, arrows=(.45,)); sch.turbine(a, 5.02, 3.95, .5, .36, .8); sch.generator(a, 5.52, 5.87, 3.95, .22); p(a, [(5.42, 3.58), (5.42, 3.3), (5.83, 3.3), (5.83, 2.5)], HOT, arrows=(.75,))
    sch.condenser(a, 5.55, 2.0, .55, .52, .14, FEED); sch.tube(a, [(6.18, 2.38), (5.68, 2.38), (5.68, 2.24), (6.18, 2.24)]); p(a, [(5.83, 2.0), (5.83, 1.3), (5.1, 1.3), (5.1, 1.75)], FEED, arrows=(.3, .88)); sch.pump(a, 5.5, 1.3, 180, .15)
    t(a, 5.5, 4.55, "turbína", 15); t(a, 4.0, 2.2, "parní\ngenerátor", 14)
    t(a, 3.1, .2, "Gemasolar (Španělsko): 2 650 heliostatů, věž 140 m, 19,9 MW,\nzásoba tepla na 15 h. Zdroj: NREL SolarPACES.", 11, color=GREY)
    save(fig, 10, "vez-schema")


bilance(); ohrev(); ohrev_vytapeni(); samotizny(); nuceny(); bazen(); pritapeni(); zasobnik(); clanek(); zlab(); vez()
