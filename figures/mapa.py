# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.10.*", "numpy==2.*"]
# ///
"""Course map for the plan slide of every deck: the eleven lessons in a column, today's highlighted,
arrows from the lessons it builds on, each labelled with what it takes from them. cv1 and cv11 also get the whole map.

    uv run figures/mapa.py        -> decks/NN/img/mapa.svg (and decks/01 and 11/img/mapa-cela.svg)
"""
import numpy as np

import scheme as sch
from style import COLD, GREY, INK, save

LESSONS = {1: "Jednotky a veličiny", 2: "Ideální plyn, 1. věta", 3: "Tepelné stroje, 2. věta", 4: "Mechanika tekutin",
           5: "R-C cyklus a turbína", 6: "Jaderná elektrárna", 7: "Jaderná bezpečnost",
           8: "Podniková energetika", 9: "Vodní elektrárny", 10: "Sluneční energie", 11: "Větrné elektrárny"}
DECKS = list(LESSONS)               # the excursion to Doosan (week 5) has no number

# what a lesson takes from the earlier ones; the same words stand on the slides as "(N. cv.)"
LINKS = {2: {1: "tlak, teplo, práce"},
         3: {2: "1. věta, izoděje"},
         4: {1: "tlak p = F / S", 2: "ideální plyn"},
         5: {3: "Carnot, T-s diagram", 4: "voda a pára"},
         6: {5: "R-C cyklus"},
         7: {6: "reaktor, tři okruhy"},
         8: {1: "Q = m · c · Δt", 4: "sytá pára"},
         9: {4: "kontinuita", 5: "stupeň turbíny", 6: "blok Temelína", 8: "akumulace"},
         10: {3: "Carnotova účinnost", 5: "R-C cyklus (CSP)", 6: "blok Temelína", 8: "teplovodní soustava"},
         11: {4: "kontinuita, Bernoulli", 6: "blok Temelína", 10: "hodiny na plný výkon"}}

ROW, TOP, X0, W = .385, 4.59, .82, 2.45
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
    save(fig, today if today else 11, name)


def whole(deck):
    """The whole course for the last lesson: every lesson with the one it mainly builds on."""
    fig, a = sch.canvas(*SIZE)
    main = {2: 1, 3: 2, 4: 2, 5: 3, 6: 5, 7: 6, 8: 4, 9: 4, 10: 8, 11: 4}
    why = {2: "tlak, teplo, práce", 3: "1. věta", 4: "ideální plyn", 5: "Carnot a T-s diagram", 6: "R-C cyklus", 7: "reaktor",
           8: "sytá pára", 9: "kontinuita", 10: "teplovodní soustava", 11: "kontinuita, Bernoulli"}
    for n, title in LESSONS.items():
        sch.box(a, X0, y(n) - .15, W, .3, .08, fc="#E3F1F9", ec=COLD, lw=1.4)
        sch.label(a, X0 + .12, y(n), f"{n}", 12, ha="left", weight="bold"); sch.label(a, X0 + .42, y(n), title, 12, ha="left")
        if n in why:
            sch.label(a, X0 + W + .1, y(n), f"← {main[n]}: {why[n]}", 11, ha="left", color=COLD)
    save(fig, deck, "mapa-cela")


for d in DECKS:
    draw(d, LINKS.get(d, {}), "mapa")
whole(1); whole(11)
