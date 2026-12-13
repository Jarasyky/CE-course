"""Download the measured data for cv09.py from Energy-Charts (run once; the CSV files are committed)."""
import json
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen
from zoneinfo import ZoneInfo

API, HERE, ZONE = "https://api.energy-charts.info/", Path(__file__).parent, ZoneInfo("Europe/Prague")
# not generation: consumption, trade and derived series
SKIP = ("Hydro pumped storage consumption", "Cross border electricity trading", "Load", "Residual load", "Renewable share of load", "Renewable share of generation")


def get(query):
    with urlopen(API + query, timeout=90) as r:
        return json.load(r)


def power(country, start, end):
    d = get(f"public_power?country={country}&start={start}&end={end}")
    return d["unix_seconds"], {s["name"]: [v or 0 for v in s["data"]] for s in d["production_types"]}


def write(name, head, rows):
    today = datetime.now(ZONE).date()
    (HERE / name).write_text(f"# {head}\n# Source: energy-charts.info (Fraunhofer ISE), CC BY 4.0, downloaded {today}; local time.\n" + "\n".join(",".join(map(str, r)) for r in rows) + "\n")


local = lambda u: datetime.fromtimestamp(u, ZONE).strftime("%Y-%m-%d %H:%M")
t, s = power("cz", "2026-04-03", "2026-04-05")
write("cz-vitr-fv.csv", "Czechia, public net generation [MW]", [("time", "wind", "solar")] + [(local(u), *(round(s[k][i], 1) for k in ("Wind onshore", "Solar"))) for i, u in enumerate(t)])
t, s = power("de", "2026-05-01", "2026-05-01"); p = get("price?bzn=DE-LU&start=2026-05-01&end=2026-05-01"); price = dict(zip(p["unix_seconds"], p["price"]))
write("de-prebytek.csv", "Germany, public net generation and load [MW], day-ahead price DE-LU [EUR/MWh] (Bundesnetzagentur | SMARD.de)",
      [("time", "other", "solar", "load", "price")] + [(local(u), round(sum(v[i] for k, v in s.items() if k not in SKIP) - s["Solar"][i], 1), round(s["Solar"][i], 1), round(s["Load"][i], 1), price[u]) for i, u in enumerate(t)])
