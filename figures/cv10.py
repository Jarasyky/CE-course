# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figure for cv10: hydropower production in Czechia. Data: fetch.py."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from style import ALT, CAPTION, COLD, GREY, INK, axes, num, save, values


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


vyroba()
