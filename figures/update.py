"""Yearly check of the measured data: `make update`. Downloads, compares and suggests; never edits slides or commits.

1. A27 (cv10): new years from Eurostat into cz-vodni.csv; redraws the figure and rebuilds the deck.
2. A24, A25 (cv9): looks for better example days in the last 365 days and only prints them.
3. Every link in the decks: prints the ones that no longer answer.
The rest of the yearly check is by hand, from YEARLY.md.
"""
import csv
import re
import subprocess
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta

from fetch import CZ_DAYS, DE_DAY, HERE, ZONE, cv10, get, power


def table(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(line for line in f if line[0] != "#"))


def rebuild(n):
    """Redraw the figures of a deck and build it. Silent unless it fails."""
    for target in ("figures", "deck"):
        r = subprocess.run(["make", target, f"N={n}"], cwd=HERE.parent, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"make {target} N={n} failed:\n{r.stdout[-2000:]}\n{r.stderr[-3000:]}")


def hydro():
    old = {r["year"]: r for r in table("cz-vodni.csv")}; cv10(); new = {r["year"]: r for r in table("cz-vodni.csv")}; rebuild(10)
    print("\n=== cv10, slide 6: hydropower production (Eurostat) ===")
    changes = [f"  {y}: classic {float(r['hydro']):.0f}, pumped {float(r['pumped']):.0f} GWh" + ("  NEW YEAR" if y not in old else "  revised by Eurostat")
               for y, r in new.items() if old.get(y) != r]
    print("\n".join(changes) or f"  no change, the last year is {max(new)}")
    for key, name in (("hydro", "classic"), ("pumped", "pumped ")):
        v = {y: float(r[key]) for y, r in new.items()}; lo, hi = min(v, key=v.get), max(v, key=v.get); last = list(v.values())[-5:]
        print(f"  {name}: min {v[lo]:.0f} ({lo}), max {v[hi]:.0f} ({hi}), mean of the last 5 years {sum(last) / 5:.0f} GWh")
    deck = (HERE.parent / "decks/10/deck.qmd").read_text(); i = deck.index("## Výroba: klasické"); part = deck[i:deck.index("\n## ", i + 5)]
    print("  Sentences with numbers in the slide and notes, check them:")
    for line in re.split(r"(?<=[.:]) (?=[A-ZÚČŘŠŽ])|\n", part):
        if re.search(r"\d", line) and "![" not in line:
            print("   -", line.strip())


def by_day(seconds):
    days = defaultdict(list)
    for i, u in enumerate(seconds):
        days[datetime.fromtimestamp(u, ZONE).date()].append(i)
    return days


def examples():
    end = date.today() - timedelta(days=3); start = end - timedelta(days=365)
    print(f"\n=== cv9: example days, searched {start} to {end} ===")
    p = get(f"https://api.energy-charts.info/price?bzn=DE-LU&start={start}&end={end}"); days = by_day(p["unix_seconds"])
    low = sorted((min(p["price"][i] for i in ix if p["price"][i] is not None), d) for d, ix in days.items() if any(p["price"][i] is not None for i in ix))[:3]
    now = min(float(r["price"]) for r in table("de-prebytek.csv"))
    print(f"  slide 13 shows Germany {DE_DAY}, lowest price {now:.0f} EUR/MWh. Lowest found:"); print("\n".join(f"   - {d}: {v:.0f} EUR/MWh" for v, d in low))
    t, s = power("cz", start, end); days = by_day(t); found = []; wind, sun = s["Wind onshore"], s["Solar"]
    top_w, top_s = max(wind), max(sun)
    for d in days:
        three = [d + timedelta(days=k) for k in range(3)]
        if all(len(days.get(q, ())) == 96 for q in three):                                      # skips missing data and clock changes
            w = [wind[i] for q in three for i in days[q]]; peaks = [max(sun[i] for i in days[q]) for q in three]
            found.append(((max(w) - min(w)) / top_w + (max(peaks) - min(peaks)) / top_s, d, min(w), max(w), peaks))
    print(f"  slide 11 shows Czechia {CZ_DAYS[0]} to {CZ_DAYS[1]}. Three most varied days found:")
    for _, d, lo, hi, peaks in sorted(found, reverse=True)[:3]:
        print(f"   - {d} to {d + timedelta(days=2)}: wind {lo:.0f}-{hi:.0f} MW, solar peaks {', '.join(f'{x:.0f}' for x in peaks)} MW")
    print("  To use other days: change CZ_DAYS or DE_DAY in figures/fetch.py, then\n    python3 figures/fetch.py 9 && make figures N=9 && make N=9\n  and rewrite the notes of the slide.")


def links():
    """Asks every URL in the decks for its headers; prints those that fail. A site that refuses robots shows up too: open it by hand."""
    import urllib.request
    found = {}
    for qmd in sorted((HERE.parent / "decks").glob("*/deck.qmd")):
        for url in re.findall(r"https?://[^\s)>\]]+", qmd.read_text()):
            found.setdefault(url.rstrip(".,"), qmd.parent.name)
    print(f"\n=== links: {len(found)} in the decks ===")
    bad = 0
    for url, deck in found.items():
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0 (link check)"})
            urllib.request.urlopen(req, timeout=15)
        except Exception as e:
            code = getattr(e, "code", None)
            if code in (403, 405, 429):                     # refuses HEAD or robots, not necessarily dead
                continue
            bad += 1; print(f"  cv{int(deck)}: {url}  ({code or type(e).__name__})")
    print("  all answer" if not bad else "  Open these by hand and replace the dead ones.")


hydro(); examples(); links()
print("\nThen go through YEARLY.md.")
print("\nNew deck: _output/decks/10. Nothing is committed; git diff shows what changed.")
