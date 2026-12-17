# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figure for cv7: fault tree."""
import scheme as sch
from style import COLD, HOT, INK, WIDE, save


def strom_poruch():
    """Causes on the right, the top event on the left. Same example as in the old picture: a chemical reactor."""
    fig, a = sch.canvas(*WIDE); H = .5
    row = [4.72 - .6 * i - (.15 if i > 3 else 0) for i in range(8)]
    X = [(0.05, 1.75), (2.95, 1.9), (5.95, 2.05), (9.2, 3.45)]                    # columns: left edge, width
    G = (2.07, 5.12, 8.27)                                                       # gates between them
    def node(col, y, text, h=.74, **kw):
        x, w = X[col]; sch.box(a, x, y - h / 2, w, h, **kw); sch.label(a, x + w / 2, y, text, 16, va="center")
    def gate(col, y, kind, inputs):
        x, w = G[col], .6; yes = kind == "a"
        for yi in inputs:
            x1 = X[col + 1][0]; xm = x + w + .11
            a.plot([x1, xm, xm, x + w], [yi, yi, y, y], color=INK, lw=2, zorder=2)
        a.plot([x, X[col][0] + X[col][1]], [y, y], color=INK, lw=2, zorder=2); sch.arrow(a, X[col][0] + X[col][1] + .1, y, 180, INK, .1)
        sch.box(a, x, y - .2, w, .4, .18, fc=COLD if yes else "white", ec=COLD if yes else INK)
        sch.label(a, x + w / 2, y, kind, 16, va="center", weight="bold", color="white" if yes else INK)
    leaves = ("přeplnění reaktoru", "únik netěsnostmi", "únik přes vypouštěcí ventil", "nekontrolovatelná reakce",
              "nekontrolovatelná reakce", "chybí pojistný ventil", "příliš malý pojistný ventil", "zablokovaný pojistný ventil")
    for y, t in zip(row, leaves):
        node(3, y, t, H, r=.24, fc="white")
    b, c = (row[1] + row[3]) / 2, (row[4] + row[6]) / 2; top = (b + c) / 2
    for i in (3, 4):                                                             # single cause, no gate
        a.plot([X[3][0], X[2][0] + X[2][1]], [row[i]] * 2, color=INK, lw=2, zorder=2); sch.arrow(a, X[2][0] + X[2][1] + .1, row[i], 180, INK, .1)
    gate(2, row[1], "nebo", row[:3]); gate(2, row[6], "nebo", row[5:]); gate(1, b, "nebo", (row[1], row[3])); gate(1, c, "a", (row[4], row[6])); gate(0, top, "nebo", (b, c))
    node(2, row[1], "náhodný\núnik"); node(2, row[3], "otevření\npojistného ventilu", .68); node(2, row[4], "nárůst tlaku", H); node(2, row[6], "nefunkční\nochrana proti tlaku")
    node(1, b, "únik\njedovatých látek"); node(1, c, "výbuch\nreaktoru")
    node(0, top, "smrt nebo\nvážné zranění", .9, ec=HOT, lw=3)
    save(fig, 7, "strom-poruch")


strom_poruch()
