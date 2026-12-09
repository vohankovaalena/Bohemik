"""Jediný zdroj údajů o firmě, která se na webu opakují.

Adresa, telefon, e-maily, IČ, sociální sítě, menu a volné pozice se píšou jen sem. Hlavička, patička,
stránky ze src/, SEO i llms.txt si je berou odsud. Po změně spusťte  python3 scripts/build.py
"""
from pathlib import Path
from urllib.parse import quote

KOREN = Path(__file__).resolve().parent.parent
DOCS = KOREN / "docs"       # výstup, publikuje se na GitHub Pages
SRC = KOREN / "src"         # obsah ručně psaných stránek

SITE = "https://www.bohemik.cz/"   # hlavní adresa (s www, stejně jako dřív na Wixu); canonical a sitemap míří sem
VERZE = "2026-12-09-1"         # ?v= u CSS a JS; po změně stylů nebo skriptů zvýšit, ať prohlížeče nenačtou starou verzi

FIRMA = {
    "nazev": "Bohemik s.r.o.",
    "ico": "24265021",
    "dic": "CZ24265021",
    "datovka": "cj8jye8",
    "soud": "Městský soud v Praze",
    "spis": "oddíl C, vložka 198858",
    "ulice": "Pražská 636",
    "psc": "263 01",
    "mesto": "Dobříš",
    "kraj": "Středočeský kraj",
    "telefon": "+420 326 722 707",
    "email": "info@bohemik.cz",
    "fakturace": "fakturace@bohemik.cz",
    "popis": "Česká stavební firma z Dobříše. Generální dodávky veřejných zakázek a TZB.",
}
FIRMA["zapis"] = f"{FIRMA['soud']}, {FIRMA['spis']}"
FIRMA["adresa"] = f"{FIRMA['ulice']}, {FIRMA['psc']} {FIRMA['mesto']}"
FIRMA["tel"] = "tel:" + FIRMA["telefon"].replace(" ", "")
FIRMA["mapa"] = "https://mapy.com/fnc/v1/search?query=" + quote(f"{FIRMA['ulice']}, {FIRMA['mesto']}")
GEO = (49.79115, 14.18673)     # Pražská 636, Dobříš (OpenStreetMap)

SOCIALNI = [
    ("Instagram", "https://www.instagram.com/bohemik.cz/"),
    ("Facebook", "https://www.facebook.com/Bohemikcz"),
    ("LinkedIn", "https://www.linkedin.com/company/bohemik"),
]

# Položky menu: (text, adresa od kořene webu, klíč stránky pro zvýraznění aktuální položky)
MENU = [
    ("o nás", "#o-nas", None),
    ("reference", "reference/", "reference"),
    ("kariéra", "kariera/", "kariera"),
    ("kontakt", "kontakt/", "kontakt"),
]

# Postavičky v pruhu nad patičkou
PRUVOD = ["sanony", "kalkulacka", "helma", "cihly", "trubky", "kabel", "naradi", "vzt", "boss"]

# Volné pozice: karta v Kariéře, seznam na hlavní stránce, JobPosting pro Google a llms.txt
KARIERA = {"jmeno": "Tereza Toušová", "email": "tereza.tousova@bohemik.cz", "lokalita": "Středočeský kraj"}
POZICE_OD = "2026-12-07"       # datum zveřejnění pozic (strukturovaná data)
POZICE = [
    {"slug": "elektrikar", "nazev": "Elektrikář / šéfmontér elektro", "ilu": "kabel",
     "popis": "Do našeho týmu hledáme kolegu na pozici šéfmontér elektro, který bude součástí realizace "
              "elektroinstalací na našich projektech. Hledáme zkušeného člověka, který bude mít pod sebou tým. "
              "Požadujeme vyučení v oboru a odbornou způsobilost dle platné legislativy pro práci na elektrických "
              "zařízeních."},
    {"slug": "pripravarka", "nazev": "Přípravářka staveb / rozpočtářka", "ilu": "kalkulacka",
     "popis": "Hledáme kolegyni, která bude důležitou součástí přípravy stavebních a technologických zakázek. "
              "Očekáváme SŠ nebo VŠ vzdělání stavebního směru, znalost stavební dokumentace a orientaci ve výkresech."},
    {"slug": "stavbyvedouci", "nazev": "Stavbyvedoucí", "ilu": "helma",
     "popis": "Hledáme zkušeného stavbyvedoucího, který převezme odpovědnost za realizaci stavebních zakázek od "
              "převzetí staveniště až po úspěšné předání investorovi. Očekáváme SŠ/VŠ vzdělání stavebního směru "
              "a praxi na pozici stavbyvedoucího u pozemních staveb."},
]
