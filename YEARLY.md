# Yearly update

Before the winter term, go through this list. Start with `make update`: it downloads the measured data, redraws the
figures that depend on it, suggests example days for cv9 and lists dead links. Everything below it is by hand.
Each slide that carries a number from this list names its source in italics under it; update the year there too.

Last full check: **December 2026**.

## Automatic (`make update`)

| Deck | What | Source |
|---|---|---|
| cv9 | wind and solar output on example days, German midday surplus and price (A24, A25) | [Energy-Charts](https://energy-charts.info) |
| cv10 | hydro and pumped-storage production by year (A27) | Eurostat `nrg_bal_peh` |
| all | links to videos, virtual tours and documents | – |

## By hand

| Deck | Slide | What to check | Source | Value now |
|---|---|---|---|---|
| cv3 | Příklad 4 | household electricity price with distribution and VAT | Eurostat `nrg_pc_204` (half-yearly) | 7 Kč/kWh, 1st half 2026 |
| cv9 | Rezervovaný příkon a maximum | VN/VVN tariff structure, price items | ERÚ, cenové rozhodnutí for the year | reserved input + monthly 15-min maximum since 2027 |
| cv9 | Účiník a kompenzace | cos φ limit and surcharge on VN/VVN | ERÚ, cenové rozhodnutí | 0,95 |
| cv9 | Chytré sítě v ČR | Národní akční plán pro chytré sítě, its current version | MPO | update 2025–2030 |
| cv9 | Zemní plyn: z m³ na MWh | typical gross calorific value | the distributor's monthly values | 10,6 kWh/m³ |
| cv10 | Vodní elektrárny v ČR | share of hydro in production, number and output of small hydro | ERÚ, Roční zpráva o provozu ES ČR; Eurostat | 3,5 % (2025), ≈ 1 600 MVE, 348 MW (2024) |
| cv11 | Domácí FVE: pravidla a podpora | licence limit, tax-free limit, NZÚ loan and NZÚ Light grant | ERÚ; zákon o daních z příjmů; [novazelenausporam.cz](https://novazelenausporam.cz) | 100 kW; 50 000 Kč; 400 000 Kč loan, 120 000 Kč grant (2026) |
| cv11 | Střešní fotovoltaika, výpočty | yield per kWp, irradiation in Plzeň | PVGIS (changes only with a new PVGIS version) | 980 kWh/kWp; 1 332 kWh/m² at 45° |
| cv11 | Výroba a spotřeba se nepotkávají | sharing, virtual battery, whether net metering has appeared | ERÚ, EDC | sharing since 2024, no net metering |
| cv12 | Potenciál a omezení v ČR | installed wind power, production, share | [ČSVE](https://www.csve.cz/instalace/instalace-v-cr/); ERÚ | 378 MW, 666 GWh, 0,9 % (2025) |
| cv12 | Vývoj velikosti | largest onshore and offshore turbines | makers' data sheets; figure `vyvoj-velikosti` in `figures/cv12.py` | 4–7 MW onshore, 15 MW offshore |
| cv12 | Od myšlenky k provozu | permitting times, acceleration zones (RED III) | MŽP, MPO | – |
| cv7, cv10–12 | Temelín unit | thermal and electric output (after any uprate) | ČEZ | 3 120 MWt, 1 080 MWe |
| cv8 | Bezpečnostní dohled | atomic act, SÚJB | zákon č. 263/2016 Sb. | – |

When a number changes, also check the speaker notes of that slide and any calculation that uses it (the Temelín unit
appears in cv7, cv10, cv11 and cv12; the 980 kWh/kWp in cv11 and cv12).
