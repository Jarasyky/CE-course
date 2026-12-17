# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv12: Beaufort scale, flow around a blade profile, forces on the profile, the turbine, drive train, grid connection, wind profile."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle, Polygon, Rectangle

import scheme as sch
from style import CAPTION, COLD, COLUMN, GREY, HOT, INK, WIDE, WORK, num, save

BEAUFORT = (("bezvětří", 0, "kouř stoupá kolmo vzhůru"), ("vánek", .3, "vítr vychyluje kouř"), ("větřík", 1.6, "je cítit ve tváři, listí šelestí"),
            ("slabý vítr", 3.4, "napíná praporky, čeří vodu"), ("mírný vítr", 5.5, "zvedá prach a papírky"), ("čerstvý vítr", 8, "hýbou se keře"),
            ("silný vítr", 10.8, "hýbou se silné větve, sviští dráty"), ("prudký vítr", 13.9, "hýbou se celé stromy, těžko se jde"), ("bouřlivý vítr", 17.2, "láme větve"),
            ("vichřice", 20.8, "strhává střešní tašky"), ("silná vichřice", 24.5, "vyvrací stromy"), ("mohutná vichřice", 28.5, "rozsáhlé škody"), ("orkán", 32.7, "odnáší střechy"))


def beaufort():
    """Lower limits of the degrees as used by the WMO; the bar of a degree reaches to the next limit."""
    fig, a = sch.canvas(*WIDE); h, top = .335, 4.5; X = lambda v: 3.35 + v * .132; lim = [v for _, v, _ in BEAUFORT] + [37]
    a.add_patch(Rectangle((X(4), .12), X(25) - X(4), 4.42, fc=WORK, lw=0, zorder=0)); sch.label(a, X(14.5), 4.82, "větrná elektrárna\nvyrábí 4–25 m/s", 15, va="center", color="#2E7D32", weight="bold")
    sch.label(a, .1, 4.82, "stupeň", 15, ha="left", va="center", color=GREY); sch.label(a, 8.5, 4.82, "co vidíme na souši", 15, ha="left", va="center", color=GREY); sch.label(a, 8.3, 4.82, "m/s", 15, ha="right", va="center", color=GREY)
    for n, (name, v, effect) in enumerate(BEAUFORT):
        y = top - (n + .5) * h + .0; run = 3 <= n <= 10
        if n % 2 == 0:
            a.add_patch(Rectangle((0, y - h / 2), 12.7, h, fc="#000000", alpha=.04, lw=0, zorder=.5))
        sch.label(a, .42, y, str(n), 17, va="center", weight="bold"); sch.label(a, .8, y, name, 16, ha="left", va="center")
        a.add_patch(Rectangle((X(v), y - .1), X(lim[n + 1]) - X(v), .2, fc=COLD, lw=0, zorder=3))
        t = "pod 0,3" if n == 0 else "od 32,7" if n == 12 else None
        a.text(X(lim[n + 1]) + .08 if n < 9 else X(v) - .08, y, t or f"{num(v, 1)}–{num(lim[n + 1] - .1, 1)}", size=14, ha="left" if n < 9 else "right", va="center", zorder=9)
        sch.label(a, 8.5, y, effect, 16, ha="left", va="center")
    save(fig, 12, "beaufort")


class Profile:
    """Joukowski profile in an ideal flow from the left; exact solution. Chord = 1, leading edge at 0, 0."""
    def __init__(self, alpha=8, eps=.085, kappa=.11):
        self.al = np.radians(alpha); self.c = complex(-eps, kappa); self.R = abs(1 - self.c); self.beta = np.arcsin(kappa / self.R)
        z = self.z(self.c + self.R * np.exp(1j * np.linspace(0, 2 * np.pi, 2001))); self.lead, self.trail = z[z.real.argmin()], z[0]; self.b = abs(self.trail - self.lead)

    z = staticmethod(lambda s: s + 1 / s)

    def place(self, z):
        w = (z - self.lead) / self.b * np.exp(-1j * self.al); return w.real, w.imag

    def flow(self, s):
        """Stream function and pressure coefficient at points s of the circle plane."""
        t = s - self.c; e = np.exp(1j * self.al); G = 4 * np.pi * self.R * np.sin(self.al + self.beta)
        W = t / e + self.R ** 2 * e / t + 1j * G / (2 * np.pi) * np.log(t / self.R)
        with np.errstate(all="ignore"):
            v = (1 / e - self.R ** 2 * e / t ** 2 + 1j * G / (2 * np.pi * t)) / (1 - 1 / s ** 2)
        return W.imag, 1 - abs(v) ** 2

    def surface(self, n=721):
        th = np.linspace(0, 2 * np.pi, n) - self.beta; s = self.c + self.R * np.exp(1j * th); x, y = self.place(self.z(s)); return x, y, self.flow(s)[1]


def obtekani():
    p = Profile(alpha=4, eps=.1, kappa=.12); fig, (a, b) = plt.subplots(1, 2, figsize=CAPTION, width_ratios=(1.25, 1)); fig.subplots_adjust(0, 0, 1, 1, .02)
    r, th = np.meshgrid(p.R * np.geomspace(1.0005, 9, 500), np.linspace(0, 2 * np.pi, 1201)); s = p.c + r * np.exp(1j * th); psi, _ = p.flow(s); x, y = p.place(p.z(s))
    a.contour(x, y, psi, levels=np.arange(-12, 12) * .27 + 0, colors=[COLD], linewidths=2, linestyles="solid")
    q = np.column_stack([x.ravel(), y.ravel(), psi.ravel()]); q = q[np.abs(q[:, 0] - 1.42) < .03]      # flow direction at the right edge
    q = q[np.argsort(q[:, 2])]
    for level in np.arange(-12, 12) * .27:
        if q[0, 2] < level < q[-1, 2]:
            sch.arrow(a, 1.42, np.interp(level, q[:, 2], q[:, 1]), -7, COLD, .026)
    for yy, word in ((.3, "rychleji"), (-.3, "pomaleji")):
        a.text(.45, yy, word, size=18, weight="bold", ha="center", va="center", zorder=9, bbox=dict(fc="white", ec="none", pad=3))
    X, Y, cp = p.surface()
    for q in (a, b):
        q.add_patch(Polygon(np.c_[X, Y], fc="#D9D9D9", ec=INK, lw=2.2, zorder=5)); q.set_aspect("equal"); q.axis("off")
    a.set(xlim=(-.62, 1.5), ylim=(-.62, .64)); b.set(xlim=(-.4, 1.4), ylim=(-.62, .64))
    # pressure on the surface: arrows from the wall for suction, towards the wall for overpressure
    nx, ny = np.gradient(Y), -np.gradient(X); l = np.hypot(nx, ny); nx, ny = nx / l, ny / l; k = .24
    ok = np.isfinite(cp); X, Y, cp, nx, ny = (v[ok] for v in (X, Y, cp, nx, ny))
    top = np.arange(len(X)) < X.argmin(); print("cp min", cp.min().round(2))
    neg = np.where(cp < 0, -cp, 0); pos = np.where(cp > 0, cp, 0); dx = -np.gradient(X)                      # dx > 0 on the upper side
    up, low = (neg * dx)[dx > 0].sum() - (pos * dx)[dx > 0].sum(), (pos * -dx)[dx < 0].sum() - (neg * -dx)[dx < 0].sum(); print(f"lift: upper side {up:.2f}, lower side {low:.2f}, ratio {up / low:.1f}")
    neg, pos = neg * (X < .97), pos * (X < .97)
    for v, color in ((neg, COLD), (pos, HOT)):
        b.add_patch(Polygon(np.r_[np.c_[X, Y], np.c_[X + nx * v * k, Y + ny * v * k][::-1]], fc=color, alpha=.18, lw=0, zorder=2)); m = (v > .02) & (X < .97)
        b.plot(np.where(m, X + nx * v * k, np.nan), np.where(m, Y + ny * v * k, np.nan), color=color, lw=2, zorder=3)
    arc = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]
    for d in np.arange(.06, arc[-1], .075):
        i = np.searchsorted(arc, d); v = cp[i] * k
        if abs(v) > .035 and X[i] < .95:
            tail, tip = ((X[i], Y[i]), (X[i] - nx[i] * v, Y[i] - ny[i] * v)); tail, tip = (tail, tip) if v < 0 else ((X[i] + nx[i] * v, Y[i] + ny[i] * v), tail)
            b.annotate("", tip, tail, arrowprops=dict(arrowstyle="-|>,head_width=.2,head_length=.35", color=COLD if v < 0 else HOT, lw=1.3, shrinkA=0, shrinkB=0), zorder=4)
    kw = dict(size=18, weight="bold", ha="center", va="center")
    b.text(.98, .33, "podtlak", color=COLD, **kw); b.text(.5, -.3, "přetlak", color=HOT, **kw)
    save(fig, 12, "obtekani-tlaky")


def sily():
    p = Profile(alpha=12); X, Y, _ = p.surface(); fig, a = sch.canvas(*COLUMN); L, ox, oy = 4.6, .75, 2.1
    P = lambda x, y: (ox + x * L, oy + y * L); a.add_patch(Polygon(np.c_[P(X, Y)], fc="#E4E4E4", ec=INK, lw=2.4, zorder=3))
    tx, ty = P(*p.place(p.trail)); lx, ly = P(0, 0); arrow = dict(arrowstyle="-|>,head_width=.4,head_length=.8", lw=3, shrinkA=0, shrinkB=0)
    def force(x, y, x2, y2, color):
        a.annotate("", (x2, y2), (x, y), arrowprops=dict(color=color, **arrow), zorder=6)
    cx, cy = P(.25, .0); cy += .02; Fx, Fy = .95, 2.35
    force(cx, cy, cx, cy + Fy, COLD); force(cx, cy, cx + Fx, cy, HOT); force(cx, cy, cx + Fx, cy + Fy, INK); a.plot(cx, cy, "o", color=INK, ms=8, zorder=7)
    a.plot([cx, cx + Fx, cx + Fx], [cy + Fy, cy + Fy, cy], color=GREY, lw=1.4, ls=(0, (4, 4)), zorder=2)
    t = lambda x, y, s, c=INK, **k: a.text(x, y, s, color=c, size=21, ha="center", va="center", zorder=9, **k)
    t(cx - .85, cy + Fy - .3, "vztlak $F_y$", COLD); t(cx + Fx + .82, cy + .3, "odpor $F_x$", HOT); t(cx + Fx + .25, cy + Fy - .1, "$F$")
    for y in (ly + .55, ly + .05, ly - .45):
        force(.0, y, .6, y, GREY)
    t(.3, ly + .88, "$v$", GREY)
    # chord, its angle to the wind, its length
    a.plot([lx, tx], [ly, ty], color=INK, lw=1.5, ls=(0, (8, 3, 2, 3)), zorder=4); a.plot([lx, tx + .1], [ly, ly], color=GREY, lw=1.4, ls=(0, (4, 4)), zorder=4)
    a.add_patch(Arc((lx, ly), 7.6, 7.6, theta1=-12, theta2=0, color=INK, lw=1.8, zorder=5)); t(lx + 4.08, ly - .4, "$α$")
    n = np.array([ty - ly, -(tx - lx)]) / np.hypot(tx - lx, ty - ly); q = n * .75; q2 = n * .85
    for x, y in ((lx, ly), (tx, ty)):
        a.plot([x, x + q2[0]], [y, y + q2[1]], color=INK, lw=1.2, zorder=2)
    a.annotate("", (tx + q[0], ty + q[1]), (lx + q[0], ly + q[1]), arrowprops=dict(arrowstyle="<|-|>,head_width=.25,head_length=.6", color=INK, lw=1.5, shrinkA=0, shrinkB=0))
    t((lx + tx) / 2 + n[0] * 1.02, (ly + ty) / 2 + n[1] * 1.02, "$b$"); a.text(.05, .1, "odpor není v měřítku, ve skutečnosti je mnohem menší", size=13, color=GREY, va="center")
    save(fig, 12, "sily-na-profil")


GLUE, GREEN = "#E07B00", "#2E7D32"


def list_rez():
    """Two shells and a spar, glued together. A thick profile, as near the root of a blade."""
    p = Profile(alpha=0, eps=.2, kappa=.09); X, Y, _ = p.surface(1441); fig, a = sch.canvas(6.2, 3.7); L, ox, oy = 5.9, .15, 1.75
    k = X.argmin(); up, low = np.c_[X[:k + 1], Y[:k + 1]][::-1], np.c_[X[k:], Y[k:]]                 # both from the leading edge
    P = lambda q: np.c_[ox + q[:, 0] * L, oy + q[:, 1] * L]; U, D = P(up), P(low)
    yu, yd = (lambda x, q=q: np.interp(x, q[:, 0], q[:, 1]) for q in (U, D))
    a.plot(*U.T, color=COLD, lw=7, zorder=4, solid_capstyle="butt"); a.plot(*D.T, color="#1F3F77", lw=7, zorder=4, solid_capstyle="butt")
    x1, x2, t = 1.55, 2.6, .1
    a.add_patch(Polygon([(x1, yd(x1) + t), (x2, yd(x2) + t), (x2, yu(x2) - t), (x1, yu(x1) - t)], fc="#EDEDED", ec=INK, lw=4, zorder=3, joinstyle="miter"))
    for x in (x1 + .13, x2 - .13):                                                                  # glue on the spar
        for y, dy in ((yu(x), -.09), (yd(x), .09)):
            a.plot([x - .14, x + .14], [y + dy] * 2, color=GLUE, lw=6, zorder=5, solid_capstyle="round")
    tail = (D[:, 0] > 5.15) & (D[:, 0] < 5.9); xs = D[tail, 0]; a.fill_between(xs, D[tail, 1], yu(xs), color=GLUE, lw=0, zorder=5)
    a.plot(U[0, 0] + .03, U[0, 1], "o", color=GLUE, ms=13, zorder=5)
    t_ = lambda x, y, s, c=INK, **kw: a.text(x, y, s, size=17, color=c, va="center", zorder=9, **kw)
    t_(3.5, 3.45, "horní polovina", COLD, ha="center", weight="bold"); t_(3.5, .3, "spodní polovina", "#1F3F77", ha="center", weight="bold"); t_((x1 + x2) / 2, (yu(2) + yd(2)) / 2, "hlavní\nnosník", ha="center")
    t_(3.75, 1.85, "lepidlo", GLUE, ha="center", weight="bold")
    for x, y, x0, y0 in ((x2 + .05, yu(x2) - .12, 3.35, 2.0), (x2 + .05, yd(x2) + .12, 3.35, 1.7), (5.12, (yu(5.3) + yd(5.3)) / 2, 4.2, 1.85)):
        a.plot([x0, x], [y0, y], color=GLUE, lw=1.6, zorder=6)
    for x, y, y0 in ((3.5, yu(3.5) + .07, 3.25), (3.5, yd(3.5) - .07, .5)):
        a.plot([x, x], [y0, y], color=GREY, lw=1.4)
    save(fig, 12, "list-rez")


def zivotni_cyklus():
    fig, a = sch.canvas(*CAPTION); w, h, tip, top = 3.1, .95, .3, 3.85
    steps = (("výroba", COLD, ("listy a hlava rotoru", "gondola se strojovnou", "stožár", "betonový základ")),
             ("doprava a montáž", "#1F3F77", ("díly jedou jako\nnadměrný náklad", "montáž trvá 3–5 dnů,\nzáleží na počasí")),
             ("provoz a údržba", GREEN, ("hodnoty hlásí online,\nstálý dohled", "kontrola technikem\nasi jednou za půl roku")),
             ("demontáž a recyklace", "#7A3E9D", ("ocel a měď se\nrecyklují dobře", "sklolaminát z listů\nobtížně", "základ se odstraní,\nmísto se obnoví")))
    for i, (name, color, items) in enumerate(steps):
        x = .05 + i * w; left = 0 if i == 0 else tip
        a.add_patch(Polygon([(x, top), (x + w - .08, top), (x + w - .08 + tip, top - h / 2), (x + w - .08, top - h), (x, top - h), (x + left, top - h / 2)], fc=color, lw=0))
        a.text(x + w / 2 + (.12 if i else .05), top - h / 2, name.replace(" a ", "\na ") , size=18, weight="bold", color="white", ha="center", va="center", linespacing=1.1)
        y = top - h - .38
        for t in items:
            n = t.count("\n"); a.plot(x + .2, y, "o", color=color, ms=7); a.text(x + .4, y + .13, t, size=16.5, va="top", linespacing=1.15); y -= .42 + n * .29
    save(fig, 12, "zivotni-cyklus")


def hluk():
    """Levels read from the old picture, rounded to 5 dB."""
    fig, a = sch.canvas(*COLUMN); Y = lambda db: .3 + db * 4.4 / 140; x0, x1 = 2.75, 3.15
    for k in range(140):
        g = k / 140; a.add_patch(Rectangle((x0, Y(k)), x1 - x0, Y(1.15) - Y(0), fc=plt.matplotlib.colors.LinearSegmentedColormap.from_list("", ["#F3F3F3", "#F2C9A0", HOT])(g), lw=0))
    a.add_patch(Rectangle((x0, Y(0)), x1 - x0, Y(140) - Y(0), fc="none", ec=INK, lw=1.6, zorder=4))
    sch.label(a, (x0 + x1) / 2, 4.88, "dB", 17, va="center", weight="bold")
    def mark(db, text, side, color=INK, dy=0, **kw):
        x, d = (x0, -1) if side == "l" else (x1, 1); a.plot([x, x + d * .15, x + d * .24], [Y(db), Y(db), Y(db) + dy], color=color, lw=1.8)
        a.text(x + d * .3, Y(db) + dy, f"{db} {text}" if side == "r" else f"{text} {db}", size=15.5, color=color, ha="left" if d > 0 else "right", va="center", **kw)
    for db, t in ((140, "start tryskáče (25 m)"), (100, "sbíječka"), (80, "rušná ulice"), (15, "les v bezvětří")):
        mark(db, t, "l")
    mark(40, "obývací pokoj", "l"); mark(55, "u paty elektrárny", "l", GREEN, weight="bold")
    for db, t in ((110, "rockový koncert"), (85, "tovární hala"), (65, "rušná kancelář"), (0, "práh slyšení")):
        mark(db, t, "r")
    a.add_patch(Rectangle((x1, Y(35)), .12, Y(45) - Y(35), fc=GREEN, lw=0, zorder=5)); a.text(x1 + .3, Y(33), "35–45 elektrárna\nve vzdálenosti 350 m", size=15.5, color=GREEN, weight="bold", va="center", linespacing=1.1)
    mark(50, "limit u domů ve dne", "r", HOT)
    save(fig, 12, "hluk")


BLUE, TOWER = "#1F3F77", "#5B7DB1"


def vte(a, x, y0, H, D, k, angle=100, base=4.5, top=3.0, color=BLUE, nacelle=True):
    """Turbine seen from the front, to scale: k inches per metre, hub height H, rotor diameter D."""
    from matplotlib.patches import Circle
    a.add_patch(Polygon([(x - base / 2 * k, y0), (x + base / 2 * k, y0), (x + top / 2 * k, y0 + H * k), (x - top / 2 * k, y0 + H * k)], fc=TOWER, ec=color, lw=1, zorder=3))
    hx, hy = x, y0 + H * k; R = D / 2 * k
    for q in np.radians(angle + np.array([0, 120, 240])):
        u, n = np.array([np.cos(q), np.sin(q)]), np.array([-np.sin(q), np.cos(q)]); c = np.array([hx, hy])
        w = np.array([.0, .075, .07, .045, .02]) * R; r = np.array([.05, .2, .45, .8, 1.0]) * R
        pts = [c + u * rr + n * ww for rr, ww in zip(r, w)] + [c + u * R] + [c + u * rr - n * ww * .45 for rr, ww in zip(r[::-1], w[::-1])]
        a.add_patch(Polygon(pts, fc=color, ec=color, lw=.6, zorder=4))
    a.add_patch(Circle((hx, hy), max(2.2 * k, .035), fc=color, ec=INK, lw=.8, zorder=5))
    return hx, hy


def note(a, txt, xy, xt, yt, ha="left", size=12, **kw):
    a.annotate(txt, xy, (xt, yt), size=size, ha=ha, va="center", zorder=9, arrowprops=dict(arrowstyle="-", color=GREY, lw=.8, shrinkA=2, shrinkB=0), **kw)


def dim(a, p, q, txt, off=(0, 0), rot=0, size=12, color=INK):
    a.annotate("", q, p, arrowprops=dict(arrowstyle="<|-|>,head_width=.18,head_length=.32", color=color, lw=1.1), zorder=6)
    a.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], txt, size=size, rotation=rot, ha="center", va="center", color=color, zorder=9,
           bbox=dict(fc="white", ec="none", pad=1))


def bok(a, x, y0, H, D, k, color=BLUE):
    """Turbine seen from the side, to scale: rotor upwind on the left, one blade up, the other two overlap below (each R/2 in this view)."""
    from matplotlib.patches import Ellipse, FancyBboxPatch
    a.add_patch(Polygon([(x - 2.25 * k, y0), (x + 2.25 * k, y0), (x + 1.5 * k, y0 + H * k), (x - 1.5 * k, y0 + H * k)], fc=TOWER, ec=color, lw=1, zorder=3))
    hy = y0 + H * k; L, h = 12 * k, 4 * k
    a.add_patch(FancyBboxPatch((x - 3 * k, hy - h / 2), L, h, boxstyle=f"round,pad=0,rounding_size={h / 3}", fc="#DDE4F0", ec=color, lw=1.2, zorder=4))
    hx = x - 5 * k; R = D / 2 * k
    a.add_patch(Ellipse((hx, hy), 4 * k, 3.4 * k, fc=color, ec=INK, lw=.8, zorder=5))
    for sgn, l, dx in ((1, R, 0), (-1, R / 2, .3 * k), (-1, R / 2, -.3 * k)):                 # blades, chord seen edge-on
        w = np.array([1.6, 1.4, 1.0, .5, .2]) * k; r = np.array([.05, .2, .45, .8, 1.0]) * l
        xs = hx + dx - r * .05 * sgn * 0; pts = [(hx + dx + ww, hy + sgn * rr) for rr, ww in zip(r, w)] + [(hx + dx, hy + sgn * l)] + [(hx + dx - ww, hy + sgn * rr) for rr, ww in zip(r[::-1], w[::-1])]
        a.add_patch(Polygon(pts, fc=color, ec=color, lw=.6, zorder=4.5, alpha=1 if dx >= 0 else .7))
    a.plot([x + 7 * k, x + 7 * k], [hy + h / 2, hy + h / 2 + 3 * k], color=INK, lw=1.2, zorder=5)    # anemometer mast
    a.plot([x + 6 * k, x + 8 * k], [hy + h / 2 + 3 * k] * 2, color=INK, lw=1.2, zorder=5)
    return hx, hy


def schema():
    """A typical 2 MW turbine to scale, front and side view (rotor 90 m, hub 100 m, as in the example on the slides); masses from the original picture."""
    fig, a = sch.canvas(*COLUMN); k = .027; g = .55; H, D = 100, 90; R = D / 2 * k
    a.plot([0, 6.2], [g, g], color=INK, lw=1.2, zorder=2); a.add_patch(Rectangle((0, .05), 6.2, g - .05, fc="#E9E1D3", lw=0, zorder=1))
    xf, xs = 1.45, 3.75
    for x in (xf, xs):
        a.add_patch(Rectangle((x - 8 * k, g - 2 * k - .04), 16 * k, 2 * k + .04, fc="#BDBDBD", ec=INK, lw=1.2, zorder=3))   # foundation (thickness exaggerated)
    hx, hy = vte(a, xf, g, H, D, k, 90)
    sx, sy = bok(a, xs, g, H, D, k)
    sch.label(a, xf, .3, "zepředu", 12, color=GREY); sch.label(a, xs, .3, "z boku", 12, color=GREY)
    from matplotlib.patches import Circle as _C
    a.add_patch(_C((hx, hy), R, fc="none", ec=GREY, lw=.8, ls=(0, (4, 3)), zorder=2))                    # swept circle
    dim(a, (hx - R, hy + R + .1), (hx + R, hy + R + .1), "rotor D = 90 m", (0, .14))
    for xx in (hx - R, hx + R):
        a.plot([xx, xx], [hy - .05, hy + R + .17], color=GREY, lw=.6, zorder=2)
    dim(a, (.12, g), (.12, hy), "výška osy 100 m", (0, 0), 90); a.plot([.04, hx - R - .03], [hy, hy], color=GREY, lw=.6, zorder=2)
    a.plot([hx + R + .03, sx - .05], [hy, hy], color=GREY, lw=.6, ls=(0, (4, 3)), zorder=2)
    a.annotate("", (sx - .12, hy + .6), (2.6, hy + .6), arrowprops=dict(arrowstyle="-|>,head_width=.2,head_length=.35", color=GREEN, lw=1.8), zorder=6)
    sch.label(a, 2.95, hy + .82, "vítr 4–25 m/s", 11, color=GREEN, weight="bold")
    X = 4.3
    note(a, "list 44 m, ≈ 6,5 t\nkonec listu 71 m/s\npři 15 ot/min", (sx, hy + .75 * R), X, hy + .95, "left", 11)
    note(a, "anemometr a směrovka", (xs + 7 * k, hy + 5 * k), X, hy + .38, "left", 11)
    note(a, "rotor ≈ 40 t", (sx - .05, hy - .03), sx - .3, hy - .35, "right", 11)
    note(a, "strojovna ≈ 70 t", (xs + 5 * k, hy), X, hy + .05, "left", 11)
    note(a, "stožár 150–225 t, ø 4,5 m\ndole; stěna 15–20 mm\nnahoře, až 70 mm dole;\naž 5 segmentů", (xs + .03, g + .45 * H * k), X, g + .45 * H * k, "left", 11)
    note(a, "základ 16 × 16 m, 2 m\n500 m³ betonu, 40 t\nvýztuže, ≈ 1 150 t", (xs + 8 * k, g - .03), X, g + .4, "left", 11)
    sch.label(a, .05, .12, "Typický stroj 2 MW v měřítku 1 : 900 (tloušťka základu zvětšena). Hmotnosti podle původního obrázku.", 9.5, ha="left", color=GREY)
    save(fig, 12, "elektrarna-schema")


def gear(a, x, y, h, w=.09, color=BLUE):
    """Spur gear in a kinematic scheme: a rectangle across the shaft, height = pitch diameter."""
    a.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="white", ec=color, lw=2, zorder=5))


def prevod():
    """Drive train in the nacelle (kinematic scheme): rotor 15 rpm, two-stage gearbox 1 : 100, disc brake, coupling, generator 1 500 rpm; torques for 2 MW."""
    from matplotlib.patches import FancyBboxPatch
    fig, a = sch.canvas(*COLUMN); t = sch.label; y = 2.75; sh = dict(color=INK, solid_capstyle="butt", zorder=4)
    a.add_patch(FancyBboxPatch((1.05, y - 1.45), 4.95, 2.25, boxstyle="round,pad=0,rounding_size=.25", fc="#F4F4F4", ec=GREY, lw=1.5, zorder=1))
    t(a, 5.95, y + .95, "strojovna", 13, ha="right", color=GREY)
    for yy in (y - 1.0, y - .5, y, y + .5, y + 1.0):
        a.annotate("", (.5, yy), (.0, yy), arrowprops=dict(arrowstyle="-|>,head_width=.2,head_length=.35", color=GREEN, lw=1.8), zorder=2)
    for d in (1, -1):                                                         # blade roots and hub
        a.add_patch(Polygon([(.72, y + d * .15), (.98, y + d * .15), (1.0, y + d * 1.25), (.82, y + d * 1.3)], fc=TOWER, ec=BLUE, lw=1, zorder=3))
    a.add_patch(FancyBboxPatch((.6, y - .3), .55, .6, boxstyle="round,pad=0,rounding_size=.28", fc=BLUE, ec=INK, lw=1.2, zorder=4))
    # slow shaft with two bearings
    a.plot([1.15, 2.75], [y, y], lw=7, **sh)
    for xb in (1.45, 1.85):
        for d in (1, -1):
            a.add_patch(Polygon([(xb - .08, y + d * .07), (xb + .08, y + d * .07), (xb + .08, y + d * .2), (xb - .08, y + d * .2)], fc="#9E9E9E", ec=INK, lw=1, zorder=5))
        a.plot([xb - .1, xb + .1], [y - .27, y - .27], color=INK, lw=1.2, zorder=5); [a.plot([xx, xx - .05], [y - .27, y - .35], color=INK, lw=.8, zorder=5) for xx in np.linspace(xb - .08, xb + .1, 4)]
    t(a, 1.65, y - .6, "hřídel\nrotoru", 12)
    # gearbox: housing, two stages (large wheel drives small pinion), 1 : 10 each
    gx0, gx1, y2, y3 = 2.25, 3.65, y - .45, y - .78
    a.add_patch(Rectangle((gx0, y - 1.15), gx1 - gx0, 1.75, fc="white", ec=INK, lw=2, zorder=3))
    a.plot([2.55, 3.3], [y2, y2], lw=4, **sh); a.plot([3.15, 4.85], [y3, y3], lw=3, **sh)
    D1, d1 = .7, .2; D2, d2 = .5, .16                                         # symbols: wheel and pinion touch (ratio written, not to scale)
    gear(a, 2.75, y, D1, .11); gear(a, 2.75, y2, d1, .11)                     # stage 1: wheel on the rotor shaft, pinion on the intermediate shaft
    gear(a, 3.15, y2, D2, .11); gear(a, 3.15, y3, d2, .11)                    # stage 2
    t(a, (gx0 + gx1) / 2, y + .9, "převodovka 1 : 100", 13, weight="bold")
    t(a, 2.75, y + .47, "1 : 10", 11, color=BLUE); t(a, 3.15, y - .07, "1 : 10", 11, color=BLUE)
    # disc brake: disc on the fast shaft, caliper gripping its top edge
    bx = 4.05; a.add_patch(Rectangle((bx - .03, y3 - .3), .06, .6, fc="#B0B0B0", ec=INK, lw=1.2, zorder=5))
    a.add_patch(Polygon([(bx - .11, y3 + .1), (bx - .11, y3 + .4), (bx + .11, y3 + .4), (bx + .11, y3 + .1), (bx + .05, y3 + .1), (bx + .05, y3 + .3),
                         (bx - .05, y3 + .3), (bx - .05, y3 + .1)], fc=HOT, ec=INK, lw=1.2, zorder=6))
    t(a, bx, y3 + .7, "kotoučová\nbrzda", 12, color=HOT)
    # coupling and generator
    a.add_patch(Rectangle((4.45, y3 - .14), .06, .28, fc="#9E9E9E", ec=INK, lw=1, zorder=5)); a.add_patch(Rectangle((4.53, y3 - .14), .06, .28, fc="#9E9E9E", ec=INK, lw=1, zorder=5))
    t(a, 4.52, y3 - .32, "spojka", 12)
    a.add_patch(FancyBboxPatch((4.85, y3 - .42), .95, .84, boxstyle="round,pad=0,rounding_size=.1", fc=sch.BODY, ec=INK, lw=2, zorder=4)); sch.letter(a, 5.32, y3, "G", 22)
    t(a, 5.32, y3 + .65, "generátor", 12)
    rows = (("rotor", "15 ot/min", "1 270 kN·m"), ("generátor", "1 500 ot/min", "12,7 kN·m"))
    t(a, .1, .95, "příklad 2 MW", 13, ha="left", weight="bold"); t(a, 2.6, .95, "otáčky", 13, weight="bold"); t(a, 4.5, .95, "moment M = P / ω", 13, weight="bold")
    for i, (n, o, m) in enumerate(rows):
        yy = .62 - i * .3; t(a, .1, yy, n, 13, ha="left"); t(a, 2.6, yy, o, 13); t(a, 4.5, yy, m, 13)
    t(a, .1, 4.7, "Rotor se točí pomalu a s velkým momentem,\ngenerátor potřebuje rychlé otáčky.", 13, ha="left")
    save(fig, 12, "prevod")


def vyvedeni():
    """Grid connection of a 2 MW turbine: voltages and the current I = P / (√3 U) at each level (power factor 1)."""
    fig, a = sch.canvas(*CAPTION); t = sch.label; g = 1.0; P = 2e6
    a.add_patch(Rectangle((0, .05), 12.7, g - .05, fc="#E9E1D3", lw=0, zorder=1)); a.plot([0, 12.7], [g, g], color=INK, lw=1.2, zorder=2)
    hx, hy = vte(a, .9, g, 100, 90, .0185)
    def box(x, w, h, title, fc="#F4F4F4"):
        from matplotlib.patches import FancyBboxPatch
        a.add_patch(FancyBboxPatch((x, g), w, h, boxstyle="round,pad=0,rounding_size=.05", fc=fc, ec=INK, lw=1.6, zorder=4)); t(a, x + w / 2, g + h / 2, title, 12)
    def trafo(x, y, txt):
        from matplotlib.patches import Circle
        for d in (-.09, .09):
            a.add_patch(Circle((x + d, y), .14, fc="none", ec=INK, lw=1.6, zorder=5))
        t(a, x, y + .32, txt, 12)
    trafo(1.55, g + .25, "0,69 / 22 kV")
    a.plot([.9, .9, 1.32], [g + .6, g + .25, g + .25], color=INK, lw=1.6, zorder=3.5)                          # from the generator down the tower
    a.plot([1.78, 1.9, 1.9, 3.55, 3.55], [g + .25, g + .25, g - .3, g - .3, g], color=COLD, lw=2.5, zorder=3)  # buried cable to the substation
    t(a, 2.7, g - .47, "zemní kabel 22 / 35 kV", 12, color="#1F6E99")
    box(3.3, 1.3, .65, "rozvodna\nochrany, měření")
    def pylon(x, h):
        a.plot([x - .15, x, x + .15], [g, g + h, g], color=INK, lw=1.6, zorder=3); a.plot([x - .22, x + .22], [g + h * .85] * 2, color=INK, lw=1.6, zorder=3)
        return g + h * .85
    def span(x0, x1, y0, y1, sag):
        xx = np.linspace(x0, x1, 40); q = (xx - x0) / (x1 - x0); a.plot(xx, y0 + (y1 - y0) * q - 4 * sag * q * (1 - q), color=INK, lw=1, zorder=3)
    # 22 kV: gantry on the substation, two pylons, down into the transforming station
    ya = pylon(5.2, 1.5); pylon(6.6, 1.5)
    a.plot([4.45, 4.45], [g + .65, ya], color=INK, lw=1.6, zorder=3); a.plot([4.35, 4.55], [ya, ya], color=INK, lw=1.6, zorder=3)
    span(4.45, 5.2, ya, ya, .06); span(5.2, 6.6, ya, ya, .12); span(6.6, 7.85, ya, g + .9, .08)
    t(a, 5.9, g + 1.75, "distribuční síť 22 / 35 kV", 12)
    box(7.6, 1.45, .9, "transformovna\n22 / 110 / 400 kV")
    # 400 kV: gantry on the station, two tall pylons, on to the right
    yb = pylon(9.7, 2.3); pylon(11.4, 2.3)
    a.plot([8.75, 8.75], [g + .9, yb], color=INK, lw=1.6, zorder=3); a.plot([8.65, 8.85], [yb, yb], color=INK, lw=1.6, zorder=3)
    for d in (0, .13):
        span(8.75, 9.7, yb - d, yb - d, .08); span(9.7, 11.4, yb - d, yb - d, .15); span(11.4, 12.7, yb - d, yb - .1 - d, .08)
    t(a, 10.55, g + 2.6, "přenosová soustava 400 kV (ČEPS)", 12)
    t(a, 2.3, 3.65, "Proud pro výkon 2 MW: I = P / (√3 · U)", 14, ha="left", weight="bold")
    for x, U in ((1.1, 690), (5.8, 22e3), (10.5, 400e3)):
        I = P / (np.sqrt(3) * U); v = num(U / 1e3, 0) + " kV" if U >= 1e3 else f"{U} V"
        t(a, x, .2, f"{v}: {num(I, 0) if I > 10 else num(I, 1)} A", 14, weight="bold", color=HOT)
    t(a, 12.65, .55, "Účiník 1. Transformátor bývá v gondole, v patě stožáru nebo vedle něj.", 10, ha="right", color=GREY)
    save(fig, 12, "vyvedeni-vykonu")


def vyska():
    """Wind speed against height, power law v = v0 (h / h0)^n, v0 measured at 10 m; two turbines and the obstacles to scale."""
    fig, a = sch.canvas(*COLUMN); k = .024; g = .55; Y = lambda h: g + h * k
    from matplotlib.patches import Circle, Ellipse
    def spruce(xx, hh):                                                         # conifer: trunk and four layers of branches
        a.add_patch(Rectangle((xx - .5 * k, g), 1 * k, .25 * hh * k, fc="#6B4F2E", lw=0, zorder=3))
        for i in range(4):
            yb, yt, w = .2 + .19 * i, .45 + .18 * i + (.37 if i == 3 else 0), (.24 - .045 * i) * hh
            a.add_patch(Polygon([(xx - w * k, Y(yb * hh)), (xx + w * k, Y(yb * hh)), (xx, Y(min(yt, 1) * hh))], fc="#2F5D3A", ec="#24472C", lw=.6, zorder=3.1 + i * .01))
    def broadleaf(xx, hh):                                                      # deciduous tree: trunk and a round crown
        a.add_patch(Rectangle((xx - .6 * k, g), 1.2 * k, .45 * hh * k, fc="#6B4F2E", lw=0, zorder=3))
        for dx, dy, r in ((0, .68, .3), (-.2, .55, .22), (.2, .55, .22), (0, .82, .2)):
            a.add_patch(Ellipse((xx + dx * hh * k, Y(dy * hh)), 2 * r * hh * k, 1.7 * r * hh * k, fc="#4E7D3A", ec="#3B5F2C", lw=.6, zorder=3.2))
    spruce(.3, 25); broadleaf(.72, 18); spruce(1.6, 20)
    a.add_patch(Rectangle((1.05, g), .3, 8 * k, fc="#E8E2D6", ec=INK, lw=1, zorder=3)); a.add_patch(Polygon([(1.02, Y(8)), (1.38, Y(8)), (1.2, Y(12))], fc="#B5523B", ec=INK, lw=1, zorder=3))
    a.add_patch(Rectangle((0, .05), 6.2, g - .05, fc="#E9E1D3", lw=0, zorder=1)); a.plot([0, 6.2], [g, g], color=INK, lw=1.2, zorder=2)
    rng = np.random.default_rng(3)
    for _ in range(14):                                                                                              # eddies behind the obstacles
        cx, cy = 1.95 + 1.0 * rng.random(), Y(10 + 30 * rng.random()); q = np.linspace(0, 1.6 * np.pi, 30); r = .03 + .05 * q / 5
        a.plot(cx + r * np.cos(q), cy + r * np.sin(q), color=GREEN, lw=1.3, alpha=.8, zorder=2)
    sch.label(a, 2.75, Y(55), "turbulence", 12, color=GREEN)
    vte(a, 3.35, g, 45, 44, k, 95); vte(a, 4.85, g, 100, 90, k, 80)
    sch.label(a, 3.35, Y(20), "45 m", 11, color="white", rotation=90); sch.label(a, 4.85, Y(40), "100 m", 11, color="white", rotation=90)
    # profile, terrain with scattered trees n = 0,20, v0 = 4 m/s at 10 m
    v0, n = 4.0, .20; h = np.linspace(2, 140, 200); v = v0 * (h / 10) ** n; X = lambda vv: .1 + vv * .3
    a.plot(X(v), Y(h), color=INK, lw=2, zorder=6)
    for hh in (10, 45, 100):
        vv = v0 * (hh / 10) ** n; a.annotate("", (X(vv), Y(hh)), (X(0) + .02, Y(hh)), arrowprops=dict(arrowstyle="-|>,head_width=.18,head_length=.3", color=GREEN, lw=1.6), zorder=6)
        a.text(X(vv) + .07, Y(hh), f"{num(vv, 1)} m/s", size=12, va="center", zorder=9, bbox=dict(fc="white", ec="none", pad=.5))
    a.plot([X(0), X(0)], [g, Y(140)], color=INK, lw=1, zorder=5)
    p45, p100 = (100 / 45) ** (3 * n), (100 / 10) ** (3 * n)
    sch.label(a, 6.15, 4.8, f"v = v₀ (h / h₀)ⁿ, n = 0,20, v₀ = 4 m/s v 10 m", 12, ha="right")
    sch.label(a, 6.15, 4.52, f"výkon ~ v³: ve 100 m {num(p45, 1)}× víc než ve 45 m", 12, ha="right", weight="bold")
    sch.label(a, 6.15, 4.27, f"a {num(p100, 1)}× víc než v 10 m", 12, ha="right", weight="bold")
    sch.label(a, .1, .2, "Výšky v měřítku. Exponent n pro krajinu s živými ploty a několika stromy (tabulka dále).", 10, ha="left", color=GREY)
    save(fig, 12, "vyska-turbulence")


# year, name, rated power, rotor diameter [m], hub height [m], where; data from the makers and the Czech wind farm list
TURBINES = (("1985", "Vestas V15", "55 kW", 15, 20, ""), ("1996", "Vestas V66", "1,65 MW", 66, 65, ""),
            ("2007", "Enercon E-126", "6 MW", 127, 135, "prototyp, Emden"), ("2009", "Vestas V90", "2 MW", 90, 105, "Krásná u Aše"),
            ("2019", "Vestas V150", "4,2 MW", 150, 166, "na pevnině"), ("2022", "Vestas V236", "15 MW", 236, 162, "na moři"))


def velikost():
    """Turbines from 1985 to today side by side, all to the same scale; the swept area A is shaded. Behind them, pale,
    the Žižkov TV tower (216 m, pods at 66 and 93 m) and a Temelín cooling tower (155 m, 130 m across at the foot)."""
    fig, a = sch.canvas(*CAPTION); k = .0098; g = .64; Y = lambda h: g + h * k; PALE = "#DCE6EC"
    a.add_patch(Rectangle((0, .05), 12.7, g - .05, fc="#E9E1D3", lw=0, zorder=1)); a.plot([0, 12.7], [g, g], color=INK, lw=1.2, zorder=2)
    for h in range(50, 300, 50):
        a.plot([.55, 12.7], [Y(h)] * 2, color="#EDEDED", lw=1, zorder=0); sch.label(a, .5, Y(h), f"{h} m", 12, ha="right", color=GREY)
    def cooling_tower(x):
        t = np.linspace(0, 1, 40); r = 65 * k * (.6 + .4 * np.abs((t - .75) / .75) ** 1.7)
        a.add_patch(Polygon([*zip(x - r, Y(155 * t)), *zip((x + r)[::-1], Y(155 * t)[::-1])], fc=PALE, lw=0, zorder=.5))
        sch.label(a, x, Y(155) + .12, "chladicí věž\nTemelín 155 m", 10, color=GREY, va="bottom")
    def zizkov(x):
        for dx, h in ((-6, 134), (0, 168), (6, 134)):
            a.add_patch(Rectangle((x + (dx - 3.2) * k, g), 6.4 * k, h * k, fc=PALE, lw=0, zorder=.5))
        a.add_patch(Polygon([(x - 2 * k, Y(168)), (x + 2 * k, Y(168)), (x, Y(216))], fc=PALE, lw=0, zorder=.5))
        for h in (66, 93):
            a.add_patch(Rectangle((x - 13 * k, Y(h)), 26 * k, 11 * k, fc=PALE, lw=0, zorder=.5))
        sch.label(a, x, Y(216) + .08, "Žižkovský\nvysílač 216 m", 10, color=GREY, va="bottom")
    cooling_tower(2.35)
    x = .75
    for year, name, P, D, H, where in TURBINES:
        R = D / 2 * k; x += max(R, .8); tip = H + D / 2; A = np.pi / 4 * D ** 2
        a.add_patch(Circle((x, Y(H)), R, fc=COLD, alpha=.1, lw=0, zorder=1.5))
        a.add_patch(Circle((x, Y(H)), R, fc="none", ec=COLD, lw=.8, ls=(0, (3, 3)), zorder=2))
        vte(a, x, g, H, D, k, 95)
        sch.label(a, x, Y(tip) + .27, P, 13, weight="bold", color=BLUE); sch.label(a, x, Y(tip) + .1, f"{num(tip)} m", 10, color=GREY)
        sch.label(a, x, .5, f"{year}  {name}", 11, weight="bold")
        sch.label(a, x, .32, f"rotor {D} m, A = {num(A if A < 1000 else round(A, -2))} m²", 10); sch.label(a, x, .15, where, 10, color=GREY)
        x += max(R, .8) + .1
        if name == "Enercon E-126":
            zizkov(x + .35); x += .7
    a15, a236 = np.pi / 4 * 15 ** 2, np.pi / 4 * 236 ** 2
    sch.label(a, .62, Y(282), f"Výšky v měřítku, nad stroji výkon a výška špičky listu. Rotor V236 zachytí\nvítr z {num(a236 / a15)}× větší plochy než V15. E-126 později 7,5 MW; V236: prototyp v Østerildu.", 10, ha="left", va="top", color=GREY)
    save(fig, 12, "vyvoj-velikosti")

beaufort(); obtekani(); sily(); list_rez(); zivotni_cyklus(); hluk(); schema(); prevod(); vyvedeni(); vyska(); velikost()
