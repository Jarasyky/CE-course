# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv10: hydropower production in Czechia (data: fetch.py), the Vltava cascade."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import scheme as sch
from style import ALT, CAPTION, COLD, COLUMN, GREY, INK, axes, num, save, values


def vyroba():
    d = np.genfromtxt(Path(__file__).parent / "cz-vodni.csv", delimiter=",", skip_header=2, names=True)
    fig, ax = plt.subplots(1, 2, figsize=CAPTION, layout="constrained"); fig.get_layout_engine().set(wspace=.06, rect=(0, .05, 1, .95))
    x = d["year"]
    for a, key, color, name in zip(ax, ("hydro", "pumped"), (COLD, ALT), ("klasické vodní", "přečerpávací")):
        y = d[key]; axes(a, "", "výroba [GWh/rok]", (x[0] - .7, x[-1] + .7), (0, 3800))       # the same scale in both
        lo, hi = y.argmin(), y.argmax(); a.bar(x, y, .72, color=color, alpha=.45); a.bar(x[[lo, hi]], y[[lo, hi]], .72, color=color)
        for i in (lo, hi):
            a.text(x[i] + (.5 if x[i] == x[-1] else 0), y[i] + 60, num(y[i]), ha="right" if x[i] == x[-1] else "center", va="bottom", size=16, weight="bold")
        a.text(x[0] - .4, 3480, name, weight="bold", size=18, va="center")
        values(a, [(v, "", str(v)) for v in range(int(x[-1]), int(x[0]) - 1, -4)], [(v, "", num(v)) for v in (0, 1000, 2000, 3000)]); a.grid(False, axis="x")
    fig.text(.005, .012, "Data: Eurostat (nrg_bal_peh), Česko, hrubá výroba", size=12, color=GREY)
    save(fig, 10, "vyroba")


# dam: river km, top water level [m n. m.], max depth [m], reservoir length [km], installed power [MW]
# cs.wikipedia: Vltavská kaskáda (levels from Povodí Vltavy) and the articles of the power plants; Kořensko: ČEZ
KASKADA = (("Lipno I", 329.54, 725.6, 21.5, 48.0, 120), ("Lipno II", 319.12, 563.4, 11.5, 7.0, 1.5),
           ("Hněvkovice", 210.39, 370.1, 27.0, 17.0, 9.6), ("Kořensko", 200.41, 353.6, 8.0, 0, 3.8),
           ("Orlík", 144.70, 353.6, 74.0, 68.0, 364), ("Kamýk", 134.73, 284.6, 17.0, 10.0, 40),
           ("Slapy", 91.69, 270.6, 58.0, 43.0, 144), ("Štěchovice", 84.44, 219.4, 22.5, 9.4, 22.5), ("Vrané", 71.33, 200.1, 9.7, 13.0, 13.9))


def kaskada():
    """Longitudinal profile of the Vltava: reservoirs as wedges from the dam to the end of the backwater."""
    from matplotlib.patches import Polygon
    from style import COLUMN
    from style import WIDE
    fig, a = plt.subplots(figsize=WIDE, layout="constrained"); fig.get_layout_engine().set(rect=(0, .04, 1, .96)); a.invert_xaxis()
    axes(a, "říční kilometr (od soutoku s Labem)", "nadmořská výška [m]", (390, 55), (150, 1060))
    surf = [(390, 740)]                                                    # water surface, upstream to downstream
    for name, km, h, d, L, P in KASKADA:
        if L:
            surf += [(km + L, h)]
        surf += [(km, h), (km - .01, None)]
    for (name, km, h, d, L, P) in KASKADA:
        if L:
            a.add_patch(Polygon([(km + L, h), (km, h), (km, h - d)], fc=COLD, alpha=.35, lw=0, zorder=2))
        a.plot([km, km], [h - d - 8, h + 6], color=INK, lw=3.5 if P > 30 else 2.2, solid_capstyle="butt", zorder=4)
    # free-flowing river between the reservoirs (straight lines, simplified)
    river = [(390, 745), (377.5, 725.6), (329.54, 725.6), (329.4, 700), (326.1, 563.4), (319.12, 563.4), (319.0, 552), (227.4, 370.1), (210.39, 370.1),
             (210.3, 354), (200.41, 353.6), (144.70, 353.6), (144.6, 290), (134.73, 284.6), (134.6, 272), (91.69, 270.6), (91.6, 222), (84.44, 219.4),
             (84.3, 202), (71.33, 200.1), (71.2, 192), (55, 188)]
    a.plot(*np.array(river).T, color=COLD, lw=2, zorder=3)
    lab = {"Lipno I": (333, 745), "Lipno II": (316, 585), "Hněvkovice": (214, 390), "Kořensko": (199, 390), "Orlík": (148, 375),
           "Kamýk": (133, 375), "Slapy": (97, 290), "Štěchovice": (84, 290), "Vrané": (71, 290)}
    for name, km, h, d, L, P in KASKADA:
        lx, ly = lab[name]; a.plot([km, km, lx], [h + 7, ly - 22, ly - 6], color=GREY, lw=.8, zorder=3)
        a.text(lx, ly, f"{name} {num(P, 0 if P == int(P) else 1)} MW", size=12, rotation=90, ha="center", va="bottom", weight="bold" if P > 100 else None)
    values(a, [(v, "", str(v)) for v in (350, 300, 250, 200, 150, 100, 60)], [(v, "", str(v)) for v in (200, 300, 400, 500, 600, 700)])
    tot = sum(k[-1] for k in KASKADA)
    a.text(385, 168, f"celkem {num(tot)} MW + přečerpávací Štěchovice II 45 MW", size=14, va="bottom")
    fig.text(.005, .01, "Hladiny, hloubky a délky vzdutí: Povodí Vltavy (podle Wikipedie), výkony: ČEZ, Wikipedie. Úseky volné řeky zjednodušeně jako přímky.", size=11, color=GREY)
    save(fig, 10, "kaskada-profil")


WATER_FILL, CONCRETE, GROUND, DEEP = "#BFE3F5", "#CFCFCF", "#D8C3A0", "#1F6E99"


def poly(a, pts, fc, z=2, ec="none", lw=0, **kw):
    from matplotlib.patches import Polygon
    a.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=z, **kw))


def unit(a, x, y_run, y_gen, s=1.0):
    """Vertical Kaplan set: runner (hub and two blades seen from the side), shaft, generator."""
    from matplotlib.patches import Ellipse, FancyBboxPatch
    a.plot([x, x], [y_run, y_gen], color=INK, lw=3.5 * s, zorder=5)
    a.add_patch(Ellipse((x, y_run), .14 * s, .2 * s, fc="#8C8C8C", ec=INK, lw=1.5, zorder=7))
    for d in (-1, 1):
        poly(a, [(x + d * .06 * s, y_run + .06 * s), (x + d * .28 * s, y_run + .03 * s), (x + d * .28 * s, y_run - .07 * s), (x + d * .06 * s, y_run - .06 * s)], "#A8A8A8", 6.5, INK, 1.3)
    w, h = .62 * s, .38 * s
    a.add_patch(FancyBboxPatch((x - w / 2, y_gen), w, h, boxstyle="round,pad=0,rounding_size=.05", fc=sch.BODY, ec=INK, lw=2, zorder=5.5)); sch.letter(a, x, y_gen + h / 2, "G", 17 * s)


def rack(a, x0, y0, x1, y1, n=7):
    """Trash rack: inclined bars."""
    a.plot([x0, x1], [y0, y1], color=INK, lw=2.2, ls=(0, (1.2, 1.2)), zorder=6)


def flow(a, x, y, angle=0):
    sch.arrow(a, x, y, angle, DEEP, .1)


def remap(a, f):
    """Move everything drawn in a along x by f (a piecewise-linear squeeze); shapes keep their own size where f has slope 1."""
    from matplotlib.patches import Polygon
    for p in a.patches:
        if isinstance(p, Polygon):
            xy = p.get_xy(); xy[:, 0] = f(xy[:, 0]); p.set_xy(xy)
        elif hasattr(p, "set_center"):
            x, y = p.get_center(); p.set_center((float(f(x)), y))
        elif hasattr(p, "get_width"):
            c = p.get_x() + p.get_width() / 2; p.set_x(p.get_x() + float(f(c)) - c)
        else:                                                        # PathPatch (letters): shift its path
            from matplotlib.path import Path as MPath
            v = p.get_path().vertices.copy(); c = (v[:, 0].min() + v[:, 0].max()) / 2; v[:, 0] += float(f(c)) - c; p.set_path(MPath(v, p.get_path().codes))
    for l in a.lines:
        l.set_xdata(f(np.asarray(l.get_xdata(), float)))
    for t in a.texts:
        x, y = t.get_position(); t.set_position((f(x), y))
        if hasattr(t, "xy"):
            t.xy = (f(t.xy[0]), t.xy[1])


def prutocna():
    """Diversion (derivation) small hydro plant along the headrace, after the original; example values. Photo of a real plant on the left."""
    fig, a = sch.canvas(*CAPTION); t = sch.label; G = 2.65
    poly(a, [(0, .25), (12.7, .25), (12.7, G), (0, G)], GROUND, 1)
    poly(a, [(0, 1.9), (1.45, 1.9), (1.45, G), (0, G)], "white", 1.5); poly(a, [(0, 1.9), (1.45, 1.9), (1.45, 2.55), (0, 2.55)], WATER_FILL, 2)   # river above the weir
    poly(a, [(2.1, 1.95), (7.7, 1.95), (7.7, G), (2.1, G)], "white", 1.5); poly(a, [(2.1, 1.95), (7.7, 1.95), (7.7, 2.43), (2.1, 2.5)], WATER_FILL, 2)  # headrace
    poly(a, [(3.7, 1.5), (4.7, 1.5), (4.9, 1.95), (3.5, 1.95)], WATER_FILL, 2)                                                       # sand trap
    for k in range(40):
        rng = np.random.default_rng(k); a.plot(3.75 + .9 * rng.random(), 1.53 + .12 * rng.random(), ".", color="#9C7A4A", ms=3, zorder=2.5)
    # intake: sill with the stone trap, coarse rack, gate, deck
    poly(a, [(1.4, 1.9), (2.15, 1.9), (2.15, G), (1.4, G)], "white", 1.5); poly(a, [(1.4, 1.9), (2.15, 1.9), (2.15, 2.51), (1.4, 2.54)], WATER_FILL, 2)
    poly(a, [(1.4, 1.6), (2.15, 1.6), (2.15, 1.95), (1.85, 1.95), (1.85, 1.68), (1.55, 1.68), (1.55, 1.95), (1.4, 1.95)], CONCRETE, 3, INK, 1.5); poly(a, [(1.55, 1.68), (1.85, 1.68), (1.85, 1.95), (1.55, 1.95)], WATER_FILL, 3.2)
    rack(a, 1.45, 1.95, 1.6, 2.75); poly(a, [(1.95, 2.18), (2.05, 2.18), (2.05, 3.0), (1.95, 3.0)], "#6E6E6E", 5, INK, 1.2)
    poly(a, [(1.35, 2.75), (2.2, 2.75), (2.2, 2.85), (1.35, 2.85)], CONCRETE, 4, INK, 1.2); a.plot([1.38, 1.38, 2.17, 2.17], [G, 2.75, 2.75, G], color=INK, lw=1.2, zorder=4)
    # powerhouse: substructure with the forebay (kašna), draft tube, tailrace
    poly(a, [(7.7, .25), (10.2, .25), (10.2, G), (7.7, G)], CONCRETE, 3, INK, 1.5)
    poly(a, [(7.75, 1.45), (9.55, 1.45), (9.55, 2.43), (7.75, 2.43)], WATER_FILL, 3.2); poly(a, [(7.75, 2.43), (9.55, 2.43), (9.55, G), (7.75, G)], "white", 3.2)
    poly(a, [(8.72, 1.46), (9.08, 1.46), (9.08, 1.25), (9.3, .95), (10.25, .95), (10.25, .55), (8.55, .55), (8.6, 1.0), (8.72, 1.25)], WATER_FILL, 3.2)
    rack(a, 7.78, 1.45, 7.95, 2.6); poly(a, [(7.65, G), (9.95, G), (9.95, 3.35), (7.65, 3.35)], "white", 3.5, INK, 2); poly(a, [(7.5, 3.35), (10.1, 3.35), (8.8, 3.8)], "#9E9E9E", 3.6, INK, 2)
    unit(a, 8.9, 1.35, 2.85)
    poly(a, [(10.2, .55), (12.7, .55), (12.7, G), (10.2, G)], "white", 1.5); poly(a, [(10.2, .55), (12.7, .55), (12.7, 1.15), (10.2, 1.15)], WATER_FILL, 2)
    for x0, x1, y in ((0, 1.45, 2.55), (2.1, 7.7, 2.5), (7.75, 9.55, 2.43), (10.2, 12.7, 1.15)):
        a.plot([x0, x1], [y, y - (.07 if x0 == 2.1 else 0)], color=COLD, lw=2, zorder=4)
    for x, y in ((.7, 2.2), (2.9, 2.2), (5.6, 2.2), (8.2, 1.9), (11.3, .85)):
        flow(a, x, y)
    flow(a, 9.6, .75)
    # spillway for surplus water (back to the river)
    a.plot([6.75, 7.25], [2.47, 2.47], color=INK, lw=4, zorder=4.5, solid_capstyle="butt")
    # head
    a.annotate("", (10.55, 1.15), (10.55, 2.43), arrowprops=dict(arrowstyle="<|-|>,head_width=.25,head_length=.45", color=INK, lw=1.5), zorder=6)
    a.plot([9.55, 10.75], [2.43, 2.43], color=INK, lw=.8, ls=(0, (4, 3)), zorder=5); t(a, 10.65, 1.8, "H = 5 m", 15, ha="left")
    knots = np.array([(0, 0), (2.3, 2.3), (7.5, 4.48), (10.4, 7.38), (12.7, 8.81)])   # headrace and tailrace shortened, structures kept
    W = 12.7 - .2 - 8.81; X = lambda x: W + .2 + np.interp(x, *knots.T); remap(a, X)     # photo width W
    for x, y, txt, xy, ha in ((X(0) + .05, 3.25, "řeka nad jezem", (X(.6), 2.55), "left"), (X(1.5), 3.65, "hrubé česle", (X(1.55), 2.5), "center"),
                              (X(2.05) + .2, 3.25, "stavidlo", (X(2.03), 2.9), "left"), (X(7.0) + .05, 3.25, "jalový přepad", (X(7.0), 2.5), "right"),
                              (X(7.5) - .1, 3.65, "jemné česle", (X(7.92), 2.45), "right"), (X(1.7), .9, "lapač kamenů", (X(1.7), 1.72), "center"),
                              (X(4.2), .9, "lapač písku", (X(4.2), 1.55), "center"), (X(7.6) - .05, .9, "kašna", (X(8.0), 1.6), "right"),
                              (X(8.75), .45, "Kaplanova turbína", (X(8.75), 1.3), "center"), (X(8.9) + .4, 3.05, "generátor", (X(8.9) + .32, 3.05), "left"),
                              (12.65, .4, "odpadní kanál", (X(11.3), .85), "right")):
        a.annotate(txt, xy, (x, y), size=13, ha=ha, va="center", arrowprops=dict(arrowstyle="-", color=GREY, lw=.8, shrinkA=2, shrinkB=0), zorder=9)
    t(a, X(4.6), 2.2, "náhon", 13, color=DEEP)
    t(a, 12.68, 3.6, "příklad: Q = 4 m³/s, η = 0,85\nP = ρ·g·Q·H·η ≈ 167 kW", 12, ha="right")
    img = plt.imread(Path(__file__).with_name("prutocna-foto.jpg")); h = W * img.shape[0] / img.shape[1]
    a.imshow(img, extent=(0, W, (3.9 - h) / 2, (3.9 + h) / 2), zorder=1, interpolation="lanczos"); a.set(xlim=(0, 12.7), ylim=(0, 3.9))
    save(fig, 10, "prutocna")


vyroba(); kaskada(); prutocna(); akumulacni()
