"""Idealised power curve of a 2 MW, 80 m turbine (as at Janov) -> SVG on stdout.

P = 1/2 rho Cp A v^3, capped at rated power, zero outside 4-25 m/s.
    python3 tools/plot_power_curve.py | rsvg-convert -w 1600 -o decks/12/img/vykonova-krivka.png
"""
from math import pi

RHO, CP, D, RATED, V_IN, V_OUT = 1.2, 0.4, 80, 2000, 4, 25
A = pi * D**2 / 4
BLUE, GREY, INK = "#008ECF", "#8a8a8a", "#222222"
X0, Y0, W, H = 90, 430, 680, 360          # plot area, origin bottom left


def wind(v): return 0.5 * RHO * A * v**3 / 1000
def power(v): return min(CP * wind(v), RATED) if V_IN <= v <= V_OUT else 0
def x(v): return X0 + W * v / 30
def y(p): return Y0 - H * p / 2500
def path(pts): return "M" + " L".join(f"{x(v):.1f},{y(p):.1f}" for v, p in pts)


def text(tx, ty, s, size=21, color=INK, anchor="middle", extra=""):
    return (f'<text x="{tx:.0f}" y="{ty:.0f}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" {extra}>{s}</text>')


v_rated = (RATED / (CP * wind(1))) ** (1 / 3)
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" font-family="Liberation Sans, Arial">',
       '<rect width="800" height="500" fill="white"/>']
for p in range(0, 2501, 500):
    out.append(f'<path d="M{X0},{y(p)} H{X0+W}" stroke="#dddddd"/>')
    out.append(text(X0 - 10, y(p) + 7, f"{p/1000:.1f}".replace(".", ","), anchor="end"))
for v in (V_IN, v_rated, V_OUT):
    out.append(f'<path d="M{x(v):.1f},{Y0} V{y(2500)}" stroke="{GREY}" stroke-dasharray="5 5"/>')
for v in range(0, 31, 5):
    out.append(text(x(v), Y0 + 24, v))
pts = [(0, 0), (V_IN, 0)] + [(V_IN + i * 0.1, power(V_IN + i * 0.1)) for i in range(211)] + [(V_OUT, 0), (30, 0)]
# wind power itself, until it leaves the plot
w = [(i * 0.1, wind(i * 0.1)) for i in range(94)]
out.append(f'<path d="{path(w)}" fill="none" stroke="{GREY}" stroke-width="3"/>')
out.append(f'<path d="{path(pts)}" fill="none" stroke="{BLUE}" stroke-width="5" stroke-linejoin="round"/>')
out += [text(x(8.1), y(1850), "výkon větru", color="#666666", anchor="end"),
        text(x(18.4), y(2000) - 12, "jmenovitý výkon 2 MW", color=BLUE, extra='font-weight="bold"'),
        text(x(V_IN), 60, "start 4 m/s"), text(x(v_rated) + 8, 60, "cca 12 m/s"),
        text(x(V_OUT), 60, "odstavení 25 m/s"),
        text(X0 + W / 2, 488, "rychlost větru v [m/s]"),
        text(28, Y0 - H / 2, "výkon P [MW]", extra=f'transform="rotate(-90 28 {Y0-H/2})"'), "</svg>"]
print("\n".join(out))
