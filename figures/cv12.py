# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figures for cv12: Beaufort scale, flow around a blade profile, forces on the profile."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Polygon, Rectangle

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


beaufort(); obtekani(); sily(); list_rez(); zivotni_cyklus(); hluk()
