# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Figure for cv11: monthly heat demand of a house against the gain of solar collectors. Data: fetch.py."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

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


bilance()
