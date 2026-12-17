# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Course map for the plan slide of every deck: the twelve lessons in a column, today's highlighted,
arrows from the lessons it builds on, each labelled with what it takes from them. cv12 also gets the whole map.

    uv run figures/mapa.py        -> decks/NN/img/mapa.svg (and decks/12/img/mapa-cela.svg)
"""
import numpy as np

import scheme as sch
from style import COLD, GREY, INK, save

LESSONS = {1: "Jednotky a veličiny", 2: "Ideální plyn, 1. věta", 3: "Tepelné stroje, 2. věta", 4: "Mechanika tekutin",
           5: "Exkurze Doosan", 6: "R-C cyklus a turbína", 7: "Jaderná elektrárna", 8: "Jaderná bezpečnost",
           9: "Podniková energetika", 10: "Vodní elektrárny", 11: "Sluneční energie", 12: "Větrné elektrárny"}
DECKS = [1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12]

# what a lesson takes from the earlier ones; the same words stand on the slides as "(N. cv.)"
LINKS = {2: {1: "tlak, teplo, práce"},
         3: {2: "1. věta, izoděje"},
         4: {1: "tlak p = F / S", 2: "ideální plyn"},
         6: {3: "Carnot, T-s diagram", 4: "voda a pára", 5: "turbína"},
         7: {6: "R-C cyklus"},
         8: {7: "reaktor, tři okruhy"},
         9: {1: "Q = m · c · Δt", 4: "sytá pára"},
         10: {4: "kontinuita", 6: "stupeň turbíny", 7: "blok Temelína", 9: "akumulace"},
         11: {3: "Carnotova účinnost", 6: "R-C cyklus (CSP)", 7: "blok Temelína", 9: "teplovodní soustava"},
         12: {4: "kontinuita, Bernoulli", 7: "blok Temelína", 11: "hodiny na plný výkon"}}

ROW, TOP, X0, W = .385, 4.78, .82, 2.45
SIZE = (5.3, 4.95)          # row pitch, first row, left edge and width of a box [in]


def y(n):
    return TOP - (n - 1) * ROW


def bracket(a, src, dst, out, dy=0, lw=1.6):
    """Arrow from lesson src to lesson dst, round the left side of the boxes; dy keeps the arrowheads apart."""
    xs = X0 - out; y0, y1 = y(src) - dy, y(dst) + dy * (1 if dst < src else -1) * 0
    a.plot([X0, xs, xs, X0 - .12], [y(src), y(src), y(dst), y(dst)], color=COLD, lw=lw, zorder=2, solid_joinstyle="round")
    sch.arrow(a, X0 - .07, y(dst), 0, COLD, .07)


def draw(today, links, name):
    fig, a = sch.canvas(*SIZE)
    for n, title in LESSONS.items():
        now, used = n == today, n in links
        fc = COLD if now else "#E3F1F9" if used else "white"
        ec = COLD if now or used else "#C8C8C8"
        sch.box(a, X0, y(n) - .15, W, .3, .08, fc=fc, ec=ec, lw=1.6 if now or used else 1)
        color = "white" if now else INK if used or n < today or today == 0 else GREY
        sch.label(a, X0 + .12, y(n), f"{n}", 12, ha="left", weight="bold", color=color)
        sch.label(a, X0 + .42, y(n), title, 12, ha="left", weight="bold" if now else "normal", color=color)
        if used:
            sch.label(a, X0 + W + .1, y(n), links[n], 11, ha="left", color=COLD)
    target = today if today else max(links, default=0)
    for i, n in enumerate(sorted(links, reverse=True)):            # brackets on the left, the nearest lesson innermost
        bracket(a, n, target, .2 + .17 * i, i * .05)
    save(fig, today if today else 12, name)


def whole(deck):
    """The whole course for the last lesson: every lesson with the one it mainly builds on."""
    fig, a = sch.canvas(*SIZE)
    main = {2: 1, 3: 2, 4: 2, 6: 3, 7: 6, 8: 7, 9: 4, 10: 4, 11: 9, 12: 4}
    why = {2: "tlak, teplo, práce", 3: "1. věta", 4: "ideální plyn", 6: "Carnot a T-s diagram", 7: "R-C cyklus", 8: "reaktor",
           9: "sytá pára", 10: "kontinuita", 11: "teplovodní soustava", 12: "kontinuita, Bernoulli"}
    for n, title in LESSONS.items():
        sch.box(a, X0, y(n) - .15, W, .3, .08, fc="#E3F1F9" if n != 5 else "white", ec=COLD if n != 5 else "#C8C8C8", lw=1.4)
        sch.label(a, X0 + .12, y(n), f"{n}", 12, ha="left", weight="bold"); sch.label(a, X0 + .42, y(n), title, 12, ha="left")
        if n in why:
            sch.label(a, X0 + W + .1, y(n), f"← {main[n]}: {why[n]}", 11, ha="left", color=COLD)
    save(fig, deck, "mapa-cela")


for d in DECKS:
    draw(d, LINKS.get(d, {}), "mapa")
whole(1); whole(12)
