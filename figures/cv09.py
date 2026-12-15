# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv9: wind and solar output, midday surplus, energy management cycle (data: fetch.py), schemes."""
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


def teplovodni():
    """Two-pipe hot water heating."""
    fig, a = sch.canvas(*COLUMN); p, t = sch.pipe, sch.label; xs, ys, w, h = (1.75, 3.95), (3.85, 2.5), 1.35, .62
    for y in ys:
        p(a, [(.85, y + .95), (xs[1] + .15, y + .95), (xs[1] + .15, y + h)], HOT, arrows=(.22,)); p(a, [(xs[0] + .15, y + .95), (xs[0] + .15, y + h)], HOT, arrows=())
        p(a, [(xs[0] + w - .15, y), (xs[0] + w - .15, y - .2), (5.95, y - .2)], COLD, arrows=(.45,)); p(a, [(xs[1] + w - .15, y), (xs[1] + w - .15, y - .2)], COLD, arrows=())
        for x in xs:
            sch.box(a, x, y, w, h); [a.plot([q, q], [y + .1, y + h - .1], color="#B5B5B5", lw=2, zorder=5) for q in np.linspace(x + .15, x + w - .15, 8)]
    p(a, [(.85, 1.3), (.85, ys[0] + .95)], HOT, arrows=(.5,)); p(a, [(5.95, ys[0] - .2), (5.95, .55), (1.6, .55)], COLD, arrows=(.25, .62))
    sch.box(a, .1, .25, 1.5, 1.1); t(a, .85, .8, "kotel", 18, weight="bold"); sch.pump(a, .85, 1.85, 90)
    p(a, [(3.15, .55), (3.15, .85)], COLD, arrows=()); sch.condenser(a, 2.85, .85, .6, .85, .42, COLD, .28)
    t(a, 1.2, 1.85, "oběhové čerpadlo", 15, ha="left"); t(a, 3.58, 1.28, "expanzní\nnádoba", 15, ha="left")
    t(a, .42, 3.1, "přívod\n70 °C", 16, color=HOT, weight="bold"); t(a, 4.75, .28, "zpátečka 50 °C", 16, color=COLD, weight="bold")
    t(a, 3.52, ys[0] + .31, "otopná\ntělesa", 14)
    save(fig, 9, "teplovodni-soustava")


def chlazeni():
    """Numbers are those of the example on the slide."""
    fig, a = sch.canvas(*COLUMN); p, t = sch.pipe, sch.label; l, r, b, tp = 1.15, 4.55, 1.35, 3.65; m = (b + tp) / 2
    p(a, [(r, m), (r, tp), (l, tp), (l, m)], HOT, arrows=(.16, .9)); p(a, [(l, m), (l, b), (r, b), (r, m)], COLD, arrows=(.1, .84))
    for y, name, c in ((tp, "kondenzátor", HOT), (b, "výparník", COLD)):
        sch.box(a, 1.85, y - .42, 2.0, .84, .08); t(a, 2.85, y + .2, name, 16, weight="bold"); a.plot([1.85, 2.05, 2.2, 2.4, 2.6, 2.8, 3.0, 3.2, 3.4, 3.6, 3.7, 3.85], y - .14 + np.array([.14, .14, .14, -.12, .12, -.12, .12, -.12, .12, -.12, .14, .14]) * 1, color=c, lw=2.6, zorder=5, solid_joinstyle="round")
    sch.valve(a, l, m, vertical=True, s=.24); a.add_patch(plt.Circle((r, m), .34, fc=sch.BODY, ec=INK, lw=2, zorder=5))
    a.plot([r - .3, r - .17], [m - .15, m + .29], color=INK, lw=2, zorder=6); a.plot([r + .3, r + .17], [m - .15, m + .29], color=INK, lw=2, zorder=6)
    t(a, l + .35, m, "škrticí\nventil", 16, ha="left"); t(a, r - .45, m, "kompresor", 16, ha="right")
    for x in (2.35, 2.85, 3.35):
        p(a, [(x, tp + .46), (x, tp + .78)], HOT, arrows=()); sch.arrow(a, x, tp + .82, 90, HOT, .11); p(a, [(x, b - .85), (x, b - .58)], COLD, arrows=()); sch.arrow(a, x, b - .55, 90, COLD, .11)
    p(a, [(5.75, m), (5.1, m)], "#2E7D32", arrows=()); sch.arrow(a, 5.04, m, 180, "#2E7D32", .12)
    t(a, 3.75, tp + .72, "125 kW do okolí", 16, ha="left", color=HOT, weight="bold"); t(a, 3.65, b - .78, "100 kW z procesu", 16, ha="left", color=COLD, weight="bold"); t(a, 5.5, m + .36, "25 kW\nelektřina", 15, color="#2E7D32", weight="bold")
    for x, y, n, dx, dy in ((r, b, "1", .25, -.05), (r, tp, "2", .25, .05), (l, tp, "3", -.25, .05), (l, b, "4", -.25, -.05)):
        sch.state(a, x, y, n, dx, dy)
    t(a, .42, tp - .55, "vysoký\ntlak", 15, color=HOT); t(a, .42, b + .5, "nízký\ntlak", 15, color=COLD)
    save(fig, 9, "chladici-okruh")


def revoluce():
    """Christoph Roser's Industry 4.0 picture (CC BY-SA 4.0, text-free version) with the Czech text as vector text."""
    from matplotlib.patches import Rectangle
    img = plt.imread(Path(__file__).with_name("prumysl-4.0.png")); H = 470; BOX, NAVY = 165, "#17375E"
    fig = plt.figure(figsize=(7.9, 3.9)); a = fig.add_axes([0, 0, 1, 1]); a.set_axis_off()
    a.set_xlim(0, 1332); a.set_ylim(H + BOX + 40, 0); a.imshow(img, extent=(0, 1332, H, 0), zorder=1)
    items = ("mechanizace,\nvodní energie,\nparní energie", "masová produkce,\nmontážní linky,\nelektřina", "počítače,\nautomatizace", "kyberneticko-\nfyzikální systémy")
    for k, text in enumerate(items):
        x = 8 + k * 320; cx = 175 + k * 320
        a.add_patch(Rectangle((cx - 60, 345), 120, 100, fc=NAVY, lw=0, zorder=2))
        a.text(cx, 395, f"{k + 1}. průmyslová\nrevoluce", size=15, color="white", weight="bold", ha="center", va="center", linespacing=1.1, zorder=3)
        a.add_patch(Rectangle((x, H + 10), 312, BOX, fc="#DCDCDC", lw=0, zorder=2)); a.text(x + 156, H + 10 + BOX / 2, text, size=14, ha="center", va="center", color=INK, zorder=3)
    a.text(1332, H + BOX + 35, "Obrázek: Christoph Roser, AllAboutLean.com, CC BY-SA 4.0 (česky upraveno)", size=9, color=GREY, ha="right", va="bottom")
    save(fig, 9, "prumyslove-revoluce")


def flame(a, x, y, length, h=.2, sign=-1):
    """Burner flame from x, y, pointing left (sign=-1) or right: orange outside, yellow core."""
    q = np.linspace(0, 1, 50)
    for L, H, c in ((length, h, "#F08A1C"), (.6 * length, .5 * h, "#FFD23F")):
        r = H * np.sqrt(np.sin(np.pi * np.clip(q * .5 + .5 * q ** 2, 0, 1)) + 1e-9) * (1 - q) ** .3
        a.fill(np.r_[x + sign * q * L, (x + sign * q * L)[::-1]], np.r_[y + r, (y - r)[::-1]], color=c, lw=0, zorder=4.6)


def furnace(a, x0, y0, w, h, flue_x):
    """Chamber with a lined wall (refractory, hatched) and an opening in the roof at flue_x. Returns the inside."""
    from matplotlib.patches import Rectangle
    d = .2; BRICK = "#D9C3A5"
    roof = [(x0, y0 + h - d, w, d)] if flue_x is None else [(x0, y0 + h - d, flue_x - .2 - x0, d), (flue_x + .2, y0 + h - d, x0 + w - flue_x - .2, d)]
    for r in [(x0, y0, w, d), (x0, y0, d, h), (x0 + w - d, y0, d, h)] + roof:
        a.add_patch(Rectangle(r[:2], *r[2:], fc=BRICK, ec=INK, lw=1.5, hatch="////", zorder=3))
    a.add_patch(Rectangle((x0 + d, y0 + d), w - 2 * d, h - 2 * d, fc="#FFF6EC", lw=0, zorder=1))
    return x0 + d, y0 + d, x0 + w - d, y0 + h - d


def billets(a, x0, x1, y):
    """Three steel billets on piers."""
    from matplotlib.patches import Rectangle
    xs = np.linspace(x0, x1, 3)
    for x in xs:
        a.add_patch(Rectangle((x - .38, y + .18), .76, .42, fc="#7A7A7A", ec=INK, lw=1.8, zorder=5))
        for dx in (-.25, .25):
            a.add_patch(Rectangle((x + dx - .05, y), .1, .18, fc="#B0B0B0", ec=INK, lw=1, zorder=4))
    return xs


def smooth(pts, n=300):
    """Chaikin-smoothed polyline through pts, resampled evenly along its length."""
    p = np.array(pts, float)
    for _ in range(5):
        q = np.empty((2 * len(p) - 2, 2)); q[0::2] = .75 * p[:-1] + .25 * p[1:]; q[1::2] = .25 * p[:-1] + .75 * p[1:]; p = np.r_[p[:1], q, p[-1:]]
    c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, c[-1], n)
    return np.c_[np.interp(u, c, p[:, 0]), np.interp(u, c, p[:, 1])]


def stream(a, pts, color, at=(.35, .75), lw=2.2, z=5.5):
    """Smooth flow line with arrowheads along it."""
    p = smooth(pts); a.plot(*p.T, color=color, lw=lw, zorder=z, solid_capstyle="round")
    for f in at:
        k = int(f * (len(p) - 3)); d = p[k + 2] - p[k]; sch.arrow(a, *p[k + 1], np.degrees(np.arctan2(d[1], d[0])), color, .1)


def ohrev():
    """Direct-fired chamber furnace vs radiant-tube furnace, section."""
    fig, a = sch.canvas(*CAPTION); t = sch.label; GAS, RAD, TUBE = HOT, "#E07B00", "#F2C9C2"; Y, W = .5, 5.0
    # direct: the flue gas sweeps over the billets and leaves through the roof
    X = .2; fx = X + .8; l, b, r, top = furnace(a, X, Y, W, 2.7, fx); xs = billets(a, l + .75, r - 1.0, b)
    sch.box(a, X + W, 1.95, .75, .55); t(a, X + W + .37, 2.22, "hořák", 13); flame(a, r, 2.22, 1.4, .2)
    a.plot([r, X + W], [2.22, 2.22], color=INK, lw=7, zorder=4, solid_capstyle="butt"); f0 = r - 1.45
    for k, (yy, at) in enumerate(((2.45, (.45,)), (1.93, (.3, .65)), (1.43, (.25, .55, .8)))):
        stream(a, [(f0, 2.22 + (1 - k) * .06), (f0 - .7, yy), (xs[0] - .1 * k, yy), (l + .12 + .12 * (2 - k), min(yy + .4, top - .4)), (fx + .1 - .1 * k, top - .3), (fx + .1 - .1 * k, top - .1)], GAS, at)
    sch.pipe(a, [(fx, top - .2), (fx, top + .75)], GAS, arrows=(.8,)); t(a, fx + .2, top + .55, "spaliny do komína", 13, ha="left", color=GAS)
    t(a, xs[1] + .2, 2.78, "spaliny obtékají materiál", 13, color=GAS, weight="bold")
    t(a, X + W / 2, .15, "přímý ohřev (např. kovací pec)", 16, weight="bold")
    # indirect: the flame and the flue gas stay inside a U-shaped radiant tube
    X, W = 6.55, 4.75; l, b, r, top = furnace(a, X, Y, W, 2.7, None); xs = billets(a, l + .75, r - .75, b)
    yi, yo, R = 2.6, 2.05, .275; cx = l + .55; ch = X + W + 1.05
    q = np.linspace(np.pi / 2, 3 * np.pi / 2, 40); arc = np.c_[cx + R * np.cos(q), (yi + yo) / 2 + R * np.sin(q)]
    path = np.r_[[(X + W + .05, yi)], arc, [(ch, yo), (ch, 3.55)]]
    a.plot(*path.T, color=INK, lw=23, solid_joinstyle="round", solid_capstyle="butt", zorder=4); a.plot(*path.T, color=TUBE, lw=19.5, solid_joinstyle="round", solid_capstyle="butt", zorder=4.1)
    sch.box(a, X + W + .05, yi - .28, .75, .56, z=4.5); t(a, X + W + .42, yi, "hořák", 13); flame(a, r, yi, 1.2, .1)
    sch.pipe(a, np.r_[[(r - 1.3, yi)], arc, [(ch, yo), (ch, 3.85)]], GAS, arrows=(.15, .62, .9), lw=2, z=5)
    t(a, ch - .3, 3.45, "spaliny\ndo komína", 13, ha="right", color=GAS); t(a, (l + r) / 2 - .3, yi + .3, "sálavá trubka", 13)
    for x in xs:                                                       # heat by radiation through the tube wall
        for dx in (-.2, .2):
            qq = np.linspace(0, 1, 30); y0 = yo - .22; y1 = b + .72
            a.plot(x + dx + .045 * np.sin(qq * 5 * np.pi), y0 - qq * (y0 - y1), color=RAD, lw=1.8, zorder=5); sch.arrow(a, x + dx, y1, -90, RAD, .07)
    t(a, (xs[1] + xs[2]) / 2, (yo + b + .5) / 2, "sálání", 13, color=RAD, weight="bold")
    t(a, X + W / 2, .15, "nepřímý ohřev (pec se sálavými trubkami)", 16, weight="bold")
    save(fig, 9, "primy-neprimy-ohrev")


vitr_fv(); prebytek(); pdca(); teplovodni(); chlazeni(); revoluce(); ohrev()
