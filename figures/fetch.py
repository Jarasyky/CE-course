"""Download the measured data for the figures: python3 figures/fetch.py <deck number>. The CSV files are committed.

cv9 Energy-Charts, cv10 Eurostat, cv11 PVGIS. Free, no key needed; the licence is written in each CSV.
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen
from zoneinfo import ZoneInfo

HERE, ZONE = Path(__file__).parent, ZoneInfo("Europe/Prague")
# not generation: consumption, trade and derived series
SKIP = ("Hydro pumped storage consumption", "Cross border electricity trading", "Load", "Residual load", "Renewable share of load", "Renewable share of generation")


# example days shown in cv9; `make update` suggests newer ones. After a change rewrite the notes of slides 11 and 13.
CZ_DAYS, DE_DAY = ("2026-04-03", "2026-04-05"), "2026-05-01"          # three days in a row; one day
CHARTS = "energy-charts.info (Fraunhofer ISE), CC BY 4.0"


def get(url):
    for attempt in range(4):
        try:
            with urlopen(url, timeout=90) as r:
                return json.load(r)
        except HTTPError as e:
            if e.code != 429 or attempt == 3:
                raise
            time.sleep(min(int(e.headers.get("Retry-After") or 30), 120) + 1)          # too many requests


def power(country, start, end):
    d = get(f"https://api.energy-charts.info/public_power?country={country}&start={start}&end={end}")
    return d["unix_seconds"], {s["name"]: [v or 0 for v in s["data"]] for s in d["production_types"]}


def write(name, head, source, rows):
    today = datetime.now(ZONE).date()
    (HERE / name).write_text(f"# {head}\n# Source: {source}, downloaded {today}.\n" + "\n".join(",".join(map(str, r)) for r in rows) + "\n")


local = lambda u: datetime.fromtimestamp(u, ZONE).strftime("%Y-%m-%d %H:%M")


def cv9():
    t, s = power("cz", *CZ_DAYS)
    write("cz-vitr-fv.csv", "Czechia, public net generation [MW], local time", CHARTS, [("time", "wind", "solar")] + [(local(u), *(round(s[k][i], 1) for k in ("Wind onshore", "Solar"))) for i, u in enumerate(t)])
    t, s = power("de", DE_DAY, DE_DAY); p = get(f"https://api.energy-charts.info/price?bzn=DE-LU&start={DE_DAY}&end={DE_DAY}"); price = dict(zip(p["unix_seconds"], p["price"]))
    write("de-prebytek.csv", "Germany, public net generation and load [MW], day-ahead price DE-LU [EUR/MWh] (Bundesnetzagentur | SMARD.de), local time", CHARTS,
          [("time", "other", "solar", "load", "price")] + [(local(u), round(sum(v[i] for k, v in s.items() if k not in SKIP) - s["Solar"][i], 1), round(s["Solar"][i], 1), round(s["Load"][i], 1), price[u]) for i, u in enumerate(t)])


def cv10():
    d = get("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_bal_peh?geo=CZ&nrg_bal=GEP&siec=RA100&siec=RA130&unit=GWH&sinceTimePeriod=2009")
    years = d["dimension"]["time"]["category"]["index"]; n = len(years)
    assert d["dimension"]["siec"]["category"]["index"] == {"RA100": 0, "RA130": 1}
    write("cz-vodni.csv", "Czechia, gross electricity production [GWh]: hydro without pumped storage (RA100), pumped storage (RA130)",
          "Eurostat, nrg_bal_peh, CC BY 4.0", [("year", "hydro", "pumped")] + [(y, d["value"][str(i)], d["value"][str(n + i)]) for y, i in years.items() if str(i) in d["value"] and str(n + i) in d["value"]])


def cv11():
    d = get("https://re.jrc.ec.europa.eu/api/v5_3/MRcalc?lat=49.747&lon=13.378&selectrad=1&angle=45&avtemp=1&outputformat=json")["outputs"]["monthly"]
    mean = lambda m, k: round(sum(x[k] for x in d if x["month"] == m) / sum(x["month"] == m for x in d), 2)
    write("plzen-slunce.csv", f"Plzen, means {d[0]['year']}-{d[-1]['year']}: irradiation of a south-facing plane tilted 45 deg [kWh/m2 per month], air temperature [C]",
          "PVGIS 5.3 (European Commission, JRC)", [("month", "irradiation", "temperature")] + [(m, mean(m, "H(i)_m"), mean(m, "T2m")) for m in range(1, 13)])


if __name__ == "__main__":
    {"9": cv9, "10": cv10, "11": cv11}[sys.argv[1]]()
