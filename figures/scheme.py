"""Symbols for flow schemes. Units are inches on the slide, so a scheme is drawn 1:1.

Pipes: HOT red = hot, COLD blue = cold; in schemes with more circuits one colour per circuit.
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D

from style import COLD, GREY, HOT, INK

PIPE, BODY = 3.2, "#F4F4F4"


def canvas(w, h):
    fig = plt.figure(figsize=(w, h)); a = fig.add_axes([0, 0, 1, 1])
    a.set(xlim=(0, w), ylim=(0, h)); a.axis("off")
    return fig, a


def arrow(a, x, y, angle, color, size=.11):
    """Solid arrowhead centred on x, y; angle in degrees, 0 = right."""
    t = np.radians(angle); R = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
    a.add_patch(Polygon(np.array([[size, 0], [-size, .85 * size], [-size, -.85 * size]]) @ R.T + (x, y), color=color, lw=0, zorder=6))


def pipe(a, pts, color=INK, arrows=(.5,), lw=PIPE, z=3, **kw):
    """Polyline through pts. arrows: positions along its length (0–1)."""
    q = np.array(pts, float); a.plot(*q.T, color=color, lw=lw, zorder=z, solid_joinstyle="round", **kw)
    d = np.diff(q, axis=0); l = np.hypot(*d.T); c = np.r_[0, np.cumsum(l)]
    for f in arrows:
        i = min(np.searchsorted(c, f * c[-1], "right") - 1, len(l) - 1)
        arrow(a, *(q[i] + d[i] * (f * c[-1] - c[i]) / l[i]), np.degrees(np.arctan2(*d[i][::-1])), color)


def box(a, x, y, w, h, r=.06, fc=BODY, ec=INK, lw=2, z=4):
    """Rectangle from its lower left corner; r = h/2 makes a lying vessel, r = w/2 a standing one."""
    a.add_patch(FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r}", fc=fc, ec=ec, lw=lw, zorder=z))


def pump(a, x, y, angle, r=.24, color=INK):
    """Circle with a triangle pointing in the flow direction."""
    a.add_patch(Circle((x, y), r, fc="white", ec=color, lw=2, zorder=5))
    t = np.radians(np.array([0, 125, 235]) + angle)
    a.add_patch(Polygon(np.c_[x + .9 * r * np.cos(t), y + .9 * r * np.sin(t)], fc=BODY, ec=color, lw=2, zorder=5))


def turbine(a, x, y, w=.85, h0=.5, h1=1.15):
    """Widens to the right, in the direction the steam expands. x, y = middle of the narrow side."""
    a.add_patch(Polygon([(x, y - h0 / 2), (x, y + h0 / 2), (x + w, y + h1 / 2), (x + w, y - h1 / 2)], fc=BODY, ec=INK, lw=2, zorder=4))


def letter(a, x, y, text, size=19):
    """Letter centred by its real outline (ordinary text is centred by its line height)."""
    t = TextPath((0, 0), text, size=size / 72, prop=dict(family="Liberation Sans", weight="bold")); b = t.get_extents()
    a.add_patch(PathPatch(t.transformed(Affine2D().translate(x - (b.x0 + b.x1) / 2, y - (b.y0 + b.y1) / 2)), color=INK, lw=0, zorder=6))


def generator(a, x0, x, y, r=.27):
    """Shaft from x0 and a circle with G centred on x."""
    a.plot([x0, x - r], [y, y], color=INK, lw=4, zorder=3)
    a.add_patch(Circle((x, y), r, fc=BODY, ec=INK, lw=2, zorder=5)); letter(a, x, y, "G")


def condenser(a, x, y, w, h, level=.25, color=COLD, r=.06):
    """Vessel with water up to `level`, e.g. condenser or steam generator. Draw the tube inside with `tube`."""
    box(a, x, y, w, h, r)
    shape = FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r}", transform=a.transData)
    water = a.add_patch(Rectangle((x, y), w, level, fc=color, alpha=.3, lw=0, zorder=4.5))
    line, = a.plot([x, x + w], [y + level] * 2, color=color, lw=1.5, zorder=4.6)
    water.set_clip_path(shape); line.set_clip_path(shape)
    box(a, x, y, w, h, r, fc="none", z=4.7)


def tube(a, pts, color=COLD, lw=PIPE):
    """Cooling tube inside a vessel."""
    a.plot(*np.array(pts).T, color=color, lw=lw, zorder=5, solid_joinstyle="round", solid_capstyle="butt")


def tower(a, x, y, w, h):
    """Cooling tower standing on y, centred on x."""
    t = np.linspace(0, 1, 40); r = w / 2 * (.62 + .38 * np.abs((t - .72) / .72)**1.7)
    a.add_patch(Polygon([*zip(x - r, y + h * t), *zip((x + r)[::-1], (y + h * t)[::-1])], fc=BODY, ec=INK, lw=2, zorder=4))


def label(a, x, y, text, size=17, ha="center", va="center", **kw):
    a.text(x, y, text, size=size, ha=ha, va=va, zorder=9, **kw)


def state(a, x, y, name, dx, dy, values=""):
    """Numbered state point, optionally with its values."""
    a.plot(x, y, "o", ms=10, color=INK, zorder=8)
    label(a, x + dx, y + dy, name, 20, weight="bold")


def valve(a, x, y, vertical=False, s=.17, color=INK):
    """Two triangles tip to tip, across a pipe."""
    d = np.array([(-s, .62 * s), (-s, -.62 * s), (s, .62 * s), (s, -.62 * s)])
    d = d[:, ::-1] if vertical else d
    a.add_patch(Polygon(d + (x, y), fc="white", ec=color, lw=2, zorder=6, joinstyle="round"))


def coil(a, x, y, w, h, turns, color):
    """Heating coil from the top left to the bottom right, `turns` straight runs (odd)."""
    ys = np.linspace(y + h, y, turns); xs = np.array([x, x + w])
    pts = [(xx, yy) for i, yy in enumerate(ys) for xx in (xs if i % 2 == 0 else xs[::-1])]
    a.plot(*np.array(pts).T, color=color, lw=PIPE, zorder=5, solid_joinstyle="round"); return pts[0], pts[-1]


def sun(a, x, y, r=.26, color="#E8A200"):
    a.add_patch(Circle((x, y), r, fc=color, lw=0, zorder=4))
    for t in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        a.plot(x + np.cos(t) * np.array([1.3, 1.7]) * r, y + np.sin(t) * np.array([1.3, 1.7]) * r, color=color, lw=2.4, zorder=4, solid_capstyle="round")


def collector(a, x, y, length, angle=42, d=.2):
    """Solar collector from its lower end x, y. Returns the lower and the upper connection."""
    t = np.radians(angle); u, n = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]); o = np.array([x, y])
    a.add_patch(Polygon([o, o + u * length, o + u * length + n * d, o + n * d], fc="#4A4A4A", ec=INK, lw=2, zorder=5, joinstyle="round"))
    a.plot(*np.array([o + n * d, o + u * length + n * d]).T, color="#E8A200", lw=5, zorder=6, solid_capstyle="butt")
    return tuple(o), tuple(o + u * length)


def tank(a, x, y, w, h, r=.22):
    """Water tank with layers: warm at the top, cold at the bottom."""
    box(a, x, y, w, h, r, fc="white", z=2); shape = FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r}", transform=a.transData)
    cold, warm = np.array([.66, .85, .94]), np.array([.96, .70, .66]); n = 40
    for i in range(n):
        s = a.add_patch(Rectangle((x, y + h * i / n), w, h / n * 1.15, fc=cold + (warm - cold) * i / (n - 1), lw=0, zorder=2.5)); s.set_clip_path(shape)
    box(a, x, y, w, h, r, fc="none", z=2.8)


def radiator(a, x, y, w=1.1, h=.6):
    box(a, x, y, w, h)
    for q in np.linspace(x + .15, x + w - .15, 7):
        a.plot([q, q], [y + .1, y + h - .1], color="#B5B5B5", lw=2, zorder=5)
