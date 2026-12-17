#!/usr/bin/env python3
"""Old and new figures side by side -> _output/figures/porovnani.pdf, for approval.

The old picture is read from git (REF), so it may already be gone from the deck.
    python3 figures/compare.py
"""
import base64
import html
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
REF = "3ad37cc"         # last commit with the original pictures

# id, deck, slide, title, old, new, what changed
APPROVED = [    # already in the decks for good; move entries here after approval
    ("A3", 2, 9, "Izoterma, izobara, izochora", "s09.png", "izokrivky.svg",
     "1 mol plynu, všechny děje procházejí stavem 300 K, 100 kPa, 24,9 l. Přibyly teploty a šipky směru."),
    ("A4", 2, 11, "Odvození stavové rovnice", "s11-2.png", "stavova-rovnice.svg",
     "Z obrázku zůstal jen diagram. Text a vzorce jsou teď normální text vedle něj na snímku."),
    ("A5", 2, 16, "Adiabata × izoterma", "s16-2.png", "adiabata.svg",
     "Obě křivky začínají ve stejném bodě 1 (dřív se křížily uprostřed). Vzduch, κ = 1,4, z 10 na 30 l."),
    ("A10", 3, 11, "Teplo jako plocha v T-s", "ts-teplo.png", "ts-teplo.svg",
     "Konkrétní děj: ohřev 1 kg helia při stálém tlaku z 300 na 1200 K. Křivka proto stoupá, dřív obecně klesala. Malá písmena s, q = na 1 kg."),
    ("A7", 3, 3, "Dvě cesty ze stavu 1 do stavu 2", "cesty.png", "cesty.svg",
     "Cesty se jmenují a, b; indexy 1, 2 patří jen stavům. Práce = plocha pod křivkou: b světle zelená, a obě zelené. Chybí vnitřní smyčka p(V) kruhového děje."),
    ("A9", 3, 5, "Carnotův cyklus, p-V", "carnot-pv.png", "carnot-pv.svg",
     "1 mol helia, 450 K / 300 K. Teplo značí barvy (červená přívod, modrá odvod), šipky Q₁ a Q₂ chybí."),
    ("A11", 3, 12, "Carnotův cyklus, T-s", "carnot-ts.png", "carnot-ts.svg",
     "Stejný cyklus jako A9, s vypočteným teplem a prací. Osa S nezačíná v nule."),
    ("A12", 3, 13, "Příklad 1", "priklad1.png", "priklad1.svg",
     "Jen zadané hodnoty ve °C jako v zadání; převod na kelviny zůstává na studentech. Plochy sahají k absolutní nule (−273 °C). Přibyly šipky směru."),
    ("A14", 4, 19, "Voda: pVT plocha a p-T diagram", "s19.png", "voda-pvt.svg",
     "Plocha je původní obrázek, nový je p-T diagram vpravo. Vypadla plocha ideálního plynu a p-V diagram (je na dalším snímku)."),
    ("A17", 6, 6, "R-C cyklus bez přehřátí a s přehřátím", "rc-ts.png", "rc-ts.svg",
     "Body 1 a 2 jsou teď oddělené. Děj 1–2 není v měřítku, ve skutečnosti je to jen asi 0,1 °C. Diagramy jsou 1:1 na celý snímek, text nad nimi je v poznámkách."),
    ("A18a", 6, 8, "Podkritický cyklus", "deleni.png", "rc-podkriticky.svg",
     "Vlastní snímek a vlastní obrázek. Všechny tři mají stejné osy."),
    ("A18b", 6, 9, "Nadkritický cyklus", "deleni.png", "rc-nadkriticky.svg",
     "Vlastní snímek a vlastní obrázek. Všechny tři mají stejné osy."),
    ("A18c", 6, 10, "Ultra-nadkritický cyklus", "deleni.png", "rc-ultranadkriticky.svg",
     "Vlastní snímek a vlastní obrázek. Všechny tři mají stejné osy."),
    ("A19", 6, 20, "Příklad 2: léto a zima", "ts-prehrati.jpg", "rc-leto-zima.svg",
     "Bez výřezu. Mezní křivka má skutečný tvar, zvětšený je jen rozdíl mezi 15 a 25 °C a děje v čerpadle. Zima má vlastní body 1', 2', 4'."),
    ("B12", 6, 4, "Schéma R-C cyklu", "rc-schema.png", "rc-schema-hodnoty.svg",
     "Body 1–4 a hodnoty odpovídají T-s diagramu na snímku 6. Na snímcích 12 a 18 je stejné schéma bez hodnot. Přibyl generátor. Voda v cyklu je tmavě modrá, chladicí voda světle modrá."),
    ("B15", 7, 4, "Tři okruhy jaderné elektrárny", "pwr-okruhy.png", "tri-okruhy.svg",
     "Česky, barvy a body 1–4 jako v B12, primární okruh oranžový. Ležatý parogenerátor jako u VVER, přibyla chladicí věž. Vypadly město a stožár. Stejný obrázek je i v cv7 na snímcích 8 a 16 a v cv8."),
    ("B14a", 7, 3, "Opakování: schéma R-C cyklu", "opakovani.png", "rc-schema.svg",
     "Stejné schéma jako B12. Dřív byly schéma a T-s nad sebou v jednom obrázku."),
    ("B14b", 7, 3, "Opakování: T-s diagram", "opakovani.png", "rc-ts-syta.svg",
     "Levá polovina schváleného A17, beze změny."),
    ("A21a", 8, 8, "Strom poruch", "stromy.png", "strom-poruch.svg",
     "Vlastní snímek, stejný obsah. „A“ je modře: jen tam musí nastat obě příčiny najednou."),
    ("A26", 9, 47, "Cyklus PDCA", "s40-1.png", "pdca.svg",
     "Stejných šest kroků. Přibyla písmena P, D, C, A, aby obrázek seděl k textu na snímku."),
    ("A24", 9, 11, "Výkon větru a fotovoltaiky", "s07.png", "vitr-fv.svg",
     "Nová data: celá ČR, 3.–5. 4. 2026, v MW. Zdroj je v obrázku. Původní data byla z jedné farmy a jedné elektrárny bez uvedení zdroje."),
    ("A25", 9, 13, "Přebytek v poledne", "s09-1.png", "prebytek.svg",
     "Skutečný den místo schématu: Německo 1. 5. 2026. Přibyla cena elektřiny. Zdroj je v obrázku."),
    ("A27", 10, 6, "Výroba vodních elektráren", "vyvoj.png", "vyroba.svg",
     "Data Eurostatu do roku 2025 (dřív do 2018). Grafy instalovaného výkonu vypadly, skoro se nemění; hodnoty jsou v poznámkách."),
    ("A28", 11, 8, "Potřeba tepla a solární zisk", "sezonni-bilance.png", "sezonni-bilance.svg",
     "Nový výpočet pro Plzeň s daty PVGIS. Nově je vidět letní přebytek, o kterém mluví snímek."),
    ("A29", 12, 4, "Beaufortova stupnice", "beaufort.png", "beaufort.svg",
     "Celý snímek, rychlosti jako graf s rozsahem větrné elektrárny. Meze i názvy stupňů podle dnešní stupnice. Vypadla výška vln, text vedle je v poznámkách."),
    ("A31", 12, 11, "Obtékání profilu a tlaky", "obtekani-tlaky.png", "obtekani-tlaky.svg",
     "Vypočtené proudění místo náčrtu."),
    ("A32", 12, 12, "Vztlak a odpor", "sily-na-profil.png", "sily-na-profil.svg",
     "Vítr zleva jako na předchozím snímku. Vypadl úhel α₀."),
    ("A33", 12, 13, "Řez listem", "list-rez.png", "list-rez.svg",
     "Stejné díly, lepidlo oranžově. Každá polovina má svou barvu."),
    ("A34", 12, 26, "Životní cyklus", "zivotni-cyklus.jpg", "zivotni-cyklus.svg",
     "Zkrácený text. Opraveno: sklolaminát se recykluje obtížně (dřív byl mezi dobře recyklovanými). Vypadlo tvrzení, že likvidace je výnosná."),
    ("A35", 12, 27, "Stupnice hluku", "hluk.png", "hluk.svg",
     "Stejné příklady, hodnoty odečtené ze starého obrázku a zaokrouhlené na 5 dB. Přibyl denní limit 50 dB z textu snímku."),
    ("B26", 9, 23, "Teplovodní soustava", "s16-1.png", "teplovodni-soustava.svg",
     "Slova místo zkratek s legendou, teploty 70/50 °C ze snímku. Vypadl pojistný a odvzdušňovací ventil, vypouštěcí kohout a těleso v přízemí."),
    ("B30", 9, 34, "Chladicí okruh", "s27-1.png", "chladici-okruh.svg",
     "Názvy místo písmen s legendou, výkony z příkladu na snímku. Vypadl zásobník chladiva a ventilátory."),
    ("B35", 11, 7, "Ohřev vody", "ohrev-tuv.jpg", "ohrev-tuv.svg",
     "Vypadla regulace (je na B38) a směšovací ventil."),
    ("B36", 11, 7, "Ohřev vody a vytápění", "ohrev-tuv-vytapeni.jpg", "ohrev-tuv-vytapeni.svg",
     "Užitková voda má v zásobníku vlastní spirálu jako dřív. Vypadly ventily, regulace a expanzní nádoba."),
    ("B37", 11, 11, "Samotížný oběh", "samotizny.png", "samotizny.svg",
     "Přibylo vysvětlení, proč kapalina proudí. Vypadla fotografie a drobné armatury."),
    ("B38", 11, 11, "Nucený oběh", "nuceny.png", "nuceny.svg",
     "Důraz na regulaci: čerpadlo běží, jen když je kolektor teplejší než zásobník. Vypadl druhý zdroj tepla."),
    ("B39", 11, 12, "Ohřev bazénu", "bazen.jpg", "bazen.svg",
     "Stejný obsah, bez loga firmy."),
    ("B40", 11, 12, "Teplá voda a přitápění", "tuv-pritapeni.jpg", "tuv-pritapeni.svg",
     "Jedno schéma místo dvou, varianta s kotlem je v poznámkách. Bez loga firmy."),
    ("B41", 11, 15, "Solární zásobník", "zasobnik.png", "zasobnik.svg",
     "Podrobný řez podle skutečného výrobku (Regulus R2DC 250): výšky přípojek, průměry a plochy výměníků souhlasí s návodem."),
    ("B42", 11, 23, "Stavba článku", "stavba-clanku.png", "stavba-clanku.svg",
     "Stejný pohled, barevně odlišené vrstvy, vyznačený PN přechod."),
    ("B43", 11, 30, "Žlabová elektrárna", "zlab-schema.png", "zlab-schema.svg",
     "Česky, každý okruh má svou barvu. Hodnoty z elektrárny Andasol 1."),
    ("B44", 11, 31, "Věžová elektrárna", "vez-schema.png", "vez-schema.svg",
     "Stejné značky jako B43. Hodnoty z elektrárny Gemasolar."),
    ("B4", 4, 7, "Archimédův zákon", "s07-2.png", "archimedes.svg",
     "Tři tělesa stejného objemu, obě síly z těžiště, délka šipek odpovídá silám. Dřevo je ponořené přesně z 60 %. Vypadly šipky tlaku kolem tělesa."),
    ("B5", 4, 8, "Pascalův zákon", "s08-2.png", "pascal.svg",
     "Česky, se skutečnými hodnotami: S₂ = 10·S₁, tedy F₂ = 10·F₁. Průměry pístů v poměru √10."),
    ("B6", 4, 10, "Tlak v nádrži", "s10-2.png", "tlak-nadrz.svg",
     "Napjatá hladina s příkladem a graf tlaku v závislosti na hloubce: složky pᵥ a ρ·g·h. Vypadl přívod s ventilem."),
    ("B7", 4, 14, "Proudnice, proudová trubice", "s14-2.png", "proudnice.svg",
     "Proudnice v zužujícím se proudu, proudová trubice s průřezy S₁, S₂, rychlosti tečně k proudnicím."),
    ("B8", 4, 15, "Rovnice kontinuity", "s15-2.png", "vana.svg",
     "Stejná bilance vany s hodnotami 50, 30 a 20 kg, kreslená v řezu."),
    ("B9", 4, 23, "Příklad 1: hydraulický lis", "s23-2.png", "zvedak.svg",
     "Jako v originálu: písty v jedné výšce, obě síly F = p·S. Hodnoty ze zadání, průměry v měřítku. Vypadla fotografie zvedáku."),
    ("B10", 4, 25, "Příklad 3: nádoba s manometrem", "s25-2.png", "manometr.svg",
     "Zapojení jako v originálu: srovnávací trubice, u srovnávací hladiny trubice, v ní roztok h₀ a nad ním rtuť h₂. Hodnoty ze zadání, výšky v měřítku."),
    ("B1", 1, 12, "Torricelliho pokus", "torricelli.jpg", "torricelli.svg",
     "Tři kroky jako v originálu, bez rukou. Sloupec je skutečných 760 mm (101 325 Pa, rtuť 13 595 kg/m³), u nakloněné trubice zůstává svislá výška stejná. Výšky v měřítku."),
    ("B2", 1, 17, "Práce plynu", "prace-plynu.png", "prace-plynu.svg",
     "Překreslená ruční skica: tlak zevnitř, atmosféra zvenku, F, F₀, dl, dV = S·dl, dQ."),
    ("B3", 4, 6, "Skupenství a vazby", "s06-2.png", "skupenstvi.svg",
     "Česky, stejné uspořádání: předmět, částice, tekutina / netekutina."),
    ("B11", 4, 26, "Příště: elektrárna a T-s", "s26.png", "rc-schema.svg",
     "Dva už schválené obrázky ze 6. cvičení (schéma a T-s pro sytou páru) ve dvou sloupcích místo starého obrázku."),
    ("B23", 9, 4, "Průmyslové revoluce", "s02-1.png", "prumyslove-revoluce.svg",
     "Originál (Christoph Roser, CC BY-SA 4.0) z Commons ve verzi bez textu, 1332 px místo 794 px; český text vektorově, uveden autor."),
    ("B29", 9, 32, "Přímý a nepřímý plynový ohřev", "s25.png", "primy-neprimy-ohrev.svg",
     "Podle originálu: proudění kolem materiálu, hořák, ventilátor spalin; u nepřímého spaliny uvnitř výměníku, teplo přes stěnu do vzduchu."),
    ("B31", 10, 9, "Průtočná (derivační) VE", "prutocna.jpg", "prutocna.svg",
     "Skutečná fotka zůstává vlevo; schéma ve vektoru, česky, se všemi prvky originálu a příkladem výkonu P = ρgQHη."),
    ("B33", 10, 16, "Vltavská kaskáda – nový snímek s profilem", "kaskada.png", "kaskada-profil.svg",
     "Mapa zůstává; nový snímek: podélný profil Vltavy se skutečnými hladinami, hloubkami, délkami vzdutí a výkony 9 elektráren."),
    ("B45", 12, 6, "Větrná elektrárna s rozměry", "elektrarna-schema.png", "elektrarna-schema.svg",
     "Technický výkres ve dvou pohledech (zepředu a z boku) v měřítku: rotor 90 m, osa 100 m; údaje z originálu, česky."),
    ("B46", 12, 14, "Rotor – převodovka – generátor", "prevod.png", "prevod.svg",
     "Kinematické schéma: hřídel s ložisky, dva stupně ozubených kol po 1 : 10, kotoučová brzda s třmenem, spojka, generátor; momenty M = P/ω pro 2 MW."),
    ("B47", 12, 17, "Vyvedení výkonu", "vyvedeni-vykonu.png", "vyvedeni-vykonu.svg",
     "Všechna vedení propojena: generátor – trafo – zemní kabel – rozvodna – 22 kV – transformovna – 400 kV; proudy I = P/(√3 U) 1 673 / 52 / 2,9 A."),
    ("B49", 12, 19, "Výška a turbulence", "vyska-turbulence.png", "vyska-turbulence.svg",
     "Výšky v měřítku, skutečný profil v = v₀(h/h₀)ⁿ pro n = 0,20: 4,0 → 5,4 → 6,3 m/s; stromy (smrky, listnáč) a dům."),
    ("B48", 12, 18, "Vývoj velikosti větrných elektráren", "vyvoj-velikosti.jpg", "vyvoj-velikosti.svg",
     "Všechny stroje v jednom měřítku, údaje ověřené u výrobců: E-126 má špičku 198 m (dřív 173 m), V66 1,65 MW (dřív 1,5). Přibyly V90 z Krásné u Aše a V236 15 MW (280 m). Místo Sochy svobody a Kolína Žižkovský vysílač a věž Temelína."),
]

FIGURES = [
]
WIDE = {"B48", "B47", "B31", "B33", "B23", "B29", "B43", "A3", "A14", "A17", "A21a", "A24", "A27", "A28", "A29", "A31", "A34"}


def uri(data, name):
    mime = {"svg": "image/svg+xml", "png": "image/png", "jpg": "image/jpeg"}[name.rsplit(".", 1)[1]]
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


CSS = """@page{size:338mm 190mm;margin:0} body{margin:0;font:15pt 'Liberation Sans',Arial;color:#222}
section{width:338mm;height:190mm;box-sizing:border-box;padding:9mm 12mm;page-break-after:always;display:flex;flex-direction:column}
h1{font-size:23pt;margin:0 0 5mm} h1 b{color:#008ECF} h1 small{font-weight:400;color:#777;font-size:15pt}
.r{flex:1;display:flex;gap:8mm;min-height:0}.r>div{flex:1;border:1px solid #ccc;padding:3mm;display:flex;flex-direction:column;min-width:0;min-height:0}
.w{flex-direction:column;gap:3mm}.w>div{flex-direction:row}.w h2{width:22mm}
h2{font-size:14pt;margin:0 0 2mm;color:#777}.n h2{color:#008ECF} img{flex:1;min-height:0;min-width:0;object-fit:contain} p{margin:4mm 0 0}"""

pages = []
for fid, deck, slide, title, old, new, note in FIGURES:
    img = f"decks/{deck:02d}/img/"
    o = subprocess.run(["git", "show", f"{REF}:{img}{old}"], cwd=ROOT, stdout=subprocess.PIPE, check=True).stdout
    n = (ROOT / img / new).read_bytes()
    wide = " w" if fid in WIDE else ""
    pages.append(f'<section><h1><b>{fid}</b> {html.escape(title)} <small>cv{deck}, snímek {slide}</small></h1>'
                 f'<div class="r{wide}"><div><h2>Původní</h2><img src="{uri(o, old)}"></div>'
                 f'<div class="n"><h2>Nový</h2><img src="{uri(n, new)}"></div></div><p>{html.escape(note)}</p></section>')

out = ROOT / "_output" / "figures"
out.mkdir(parents=True, exist_ok=True)
page = out / "porovnani.html"
page.write_text(f'<!doctype html><meta charset="utf-8"><title>Porovnání obrázků</title><style>{CSS}</style>' + "".join(pages))
browser = next(filter(None, map(shutil.which, ("chromium", "google-chrome-stable", "brave"))))
subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={out / 'porovnani.pdf'}", page.as_uri()], check=True, stderr=subprocess.DEVNULL)
page.unlink()
print(out / "porovnani.pdf")
