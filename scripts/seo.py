#!/usr/bin/env python3
"""SEO a GEO webu bohemik.cz.

Generuje:
- blok v <head> každé stránky (title, description, canonical, Open Graph, favicon, geo značky,
  strukturovaná data JSON-LD). U ručně psaných stránek se přepisuje část mezi značkami
  <!-- SEO --> a <!-- /SEO -->, stránky referencí si blok berou přes funkci head() ve scripts/reference.py.
- docs/sitemap.xml a docs/robots.txt.

Spouští se samo na konci scripts/reference.py, ale jde i samostatně:  python3 scripts/seo.py
Popis firmy pro AI vyhledávače (GEO) v docs/llms.txt generuje funkce llms() ve scripts/reference.py.
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "docs"
SITE = "https://bohemik.cz/"          # ostrá adresa; canonical a sitemap míří sem, i když web zatím běží na GitHub Pages
VERZE = "2026-12-07-2"                # ?v= u stylů a skriptů

FIRMA_ID = SITE + "#firma"
GEO = (49.79115, 14.18673)            # Pražská 636, Dobříš (OpenStreetMap)
SOCIALNI = ["https://www.instagram.com/bohemik.cz/", "https://www.facebook.com/Bohemikcz",
            "https://www.linkedin.com/company/bohemik"]

ADRESA = {
    "@type": "PostalAddress",
    "streetAddress": "Pražská 636",
    "addressLocality": "Dobříš",
    "postalCode": "263 01",
    "addressRegion": "Středočeský kraj",
    "addressCountry": "CZ",
}

FIRMA = {
    "@type": "GeneralContractor",
    "@id": FIRMA_ID,
    "name": "Bohemik s.r.o.",
    "alternateName": ["bohemik.", "Bohemik"],
    "url": SITE,
    "logo": SITE + "assets/img/logo.png",
    "image": SITE + "assets/img/og.jpg",
    "description": "Česká stavební firma z Dobříše s vlastní divizí TZB. Generální dodávky veřejných zakázek: "
                   "novostavby, rekonstrukce a přestavby nemocnic, škol, sportovišť a kulturních institucí. "
                   "Vzduchotechnika, chlazení, MaR a ZTI, servis a údržba na vlastních zakázkách.",
    "address": ADRESA,
    "geo": {"@type": "GeoCoordinates", "latitude": GEO[0], "longitude": GEO[1]},
    "hasMap": "https://mapy.com/fnc/v1/search?query=Pra%C5%BEsk%C3%A1%20636%2C%20Dob%C5%99%C3%AD%C5%A1",
    "telephone": "+420 326 722 707",
    "email": "info@bohemik.cz",
    "vatID": "CZ24265021",
    "identifier": {"@type": "PropertyValue", "propertyID": "IČO", "value": "24265021"},
    "areaServed": [{"@type": "Country", "name": "Česká republika"},
                   {"@type": "AdministrativeArea", "name": "Praha"},
                   {"@type": "AdministrativeArea", "name": "Středočeský kraj"}],
    "knowsAbout": ["generální dodávky staveb", "veřejné zakázky", "novostavby", "rekonstrukce", "přestavby",
                   "technická zařízení budov (TZB)", "vzduchotechnika (VZT)", "klimatizace a chlazení",
                   "měření a regulace (MaR)", "zdravotně technické instalace (ZTI)", "elektroinstalace",
                   "servis vzduchotechniky", "rodinné a bytové domy"],
    "contactPoint": [{"@type": "ContactPoint", "contactType": "customer service", "telephone": "+420 326 722 707",
                      "email": "info@bohemik.cz", "areaServed": "CZ", "availableLanguage": "cs"},
                     {"@type": "ContactPoint", "contactType": "billing support", "email": "fakturace@bohemik.cz",
                      "areaServed": "CZ", "availableLanguage": "cs"}],
    "sameAs": SOCIALNI,
}

WEB = {"@type": "WebSite", "@id": SITE + "#web", "url": SITE, "name": "bohemik.", "inLanguage": "cs",
       "publisher": {"@id": FIRMA_ID}}

# Volné pozice (strukturovaná data pro Google pro práci). Text drží v souladu s docs/kariera/index.html.
POZICE = [
    ("elektrikar", "Elektrikář / šéfmontér elektro",
     "Do našeho týmu hledáme kolegu na pozici šéfmontér elektro, který bude součástí realizace elektroinstalací "
     "na našich projektech. Hledáme zkušeného člověka, který bude mít pod sebou tým. Požadujeme vyučení v oboru "
     "a odbornou způsobilost dle platné legislativy pro práci na elektrických zařízeních."),
    ("pripravarka", "Přípravářka staveb / rozpočtářka",
     "Hledáme kolegyni, která bude důležitou součástí přípravy stavebních a technologických zakázek. Očekáváme SŠ "
     "nebo VŠ vzdělání stavebního směru, znalost stavební dokumentace a orientaci ve výkresech."),
    ("stavbyvedouci", "Stavbyvedoucí",
     "Hledáme zkušeného stavbyvedoucího, který převezme odpovědnost za realizaci stavebních zakázek od převzetí "
     "staveniště až po úspěšné předání investorovi. Očekáváme SŠ/VŠ vzdělání stavebního směru a praxi na pozici "
     "stavbyvedoucího u pozemních staveb."),
]
POZICE_OD = "2026-12-07"


def pozice():
    return [{
        "@type": "JobPosting",
        "@id": f"{SITE}kariera/#{slug}",
        "url": f"{SITE}kariera/#{slug}",
        "title": nazev,
        "description": f"<p>{popis}</p><p>Životopis posílejte na tereza.tousova@bohemik.cz.</p>",
        "datePosted": POZICE_OD,
        "hiringOrganization": {"@type": "Organization", "name": "Bohemik s.r.o.", "sameAs": SITE,
                               "logo": SITE + "assets/img/logo.png"},
        "jobLocation": {"@type": "Place", "address": ADRESA},
        "directApply": False,
    } for slug, nazev, popis in POZICE]


def drobky(*polozky):
    """Drobečková navigace: polozky = (název, cesta)."""
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(polozky)]}


# Ručně psané stránky: cesta -> titulek, popis, strukturovaná data
STRANKY = {
    "": ("bohemik. | stavební firma z Dobříše, generální dodávky a TZB",
         "Bohemik s.r.o. je česká stavební firma z Dobříše s vlastní divizí TZB. Generální dodávky veřejných zakázek, "
         "novostavby a rekonstrukce nemocnic, škol a sportovišť, VZT, chlazení a servis.",
         lambda: [FIRMA, WEB]),
    "kariera/": ("Kariéra: volná místa ve stavebnictví na Dobříši | bohemik.",
                 "Volná pracovní místa v Bohemiku: elektrikář / šéfmontér elektro, přípravářka staveb / rozpočtářka, "
                 "stavbyvedoucí. Středočeský kraj, zázemí na Dobříši.",
                 lambda: pozice() + [drobky(("bohemik.", ""), ("Kariéra", "kariera/"))]),
    "kontakt/": ("Kontakt | Bohemik s.r.o., Pražská 636, Dobříš",
                 "Bohemik s.r.o., Pražská 636, 263 01 Dobříš. Tel. +420 326 722 707, info@bohemik.cz. "
                 "Poptávka stavby, veřejné zakázky nebo zakázky TZB.",
                 lambda: [{"@type": "ContactPage", "url": SITE + "kontakt/", "about": FIRMA},
                          drobky(("bohemik.", ""), ("Kontakt", "kontakt/"))]),
    "ochrana-osobnich-udaju/": ("Ochrana osobních údajů | bohemik.",
                                "Jak Bohemik s.r.o. zpracovává osobní údaje z poptávek, e-mailů a životopisů "
                                "a jaká máte práva.",
                                lambda: [drobky(("bohemik.", ""), ("Ochrana osobních údajů", "ochrana-osobnich-udaju/"))]),
}


def e(s):
    return escape(s, quote=True)


def head(cesta, titulek, popis, r, obrazek=None, typ="website", data=()):
    """HTML do <head>. cesta je relativní adresa stránky (např. "kontakt/"), r cesta ke kořeni webu ("../")."""
    url = SITE + cesta
    obrazek = obrazek or SITE + "assets/img/og.jpg"
    rozmery = '\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">' \
        if obrazek.endswith("/og.jpg") else ""
    jsonld = ""
    if data:
        graf = {"@context": "https://schema.org", "@graph": list(data)}
        jsonld = '\n<script type="application/ld+json">\n' + \
            json.dumps(graf, ensure_ascii=False, indent=1).replace("</", "<\\/") + "\n</script>"
    return f"""<!-- SEO: generuje scripts/seo.py, ručně neupravovat -->
<title>{e(titulek)}</title>
<meta name="description" content="{e(popis)}">
<!-- Draft: dokud web neběží na bohemik.cz, nechceme ho ve vyhledávačích. Při spuštění smazat (v scripts/seo.py). -->
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{url}">
<link rel="icon" href="{r}assets/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
<meta name="theme-color" content="#da291c">
<meta property="og:type" content="{typ}">
<meta property="og:site_name" content="bohemik.">
<meta property="og:locale" content="cs_CZ">
<meta property="og:title" content="{e(titulek)}">
<meta property="og:description" content="{e(popis)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{e(obrazek)}">{rozmery}
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="CZ-20">
<meta name="geo.placename" content="Dobříš">
<meta name="geo.position" content="{GEO[0]};{GEO[1]}">
<meta name="ICBM" content="{GEO[0]}, {GEO[1]}">{jsonld}
<!-- /SEO -->"""


def rucni_stranky():
    znacky = re.compile(r"<!-- SEO:.*?<!-- /SEO -->", re.S)
    for cesta, (titulek, popis, data) in STRANKY.items():
        soubor = ROOT / cesta / "index.html"
        html = soubor.read_text(encoding="utf-8")
        r = "../" * cesta.count("/")
        blok = head(cesta, titulek, popis, r, data=data())
        if not znacky.search(html):
            raise SystemExit(f"{soubor}: chybí značky <!-- SEO: --> a <!-- /SEO -->")
        soubor.write_text(znacky.sub(lambda _: blok, html, count=1), encoding="utf-8")


def sitemap():
    stranky = sorted(p.parent.relative_to(ROOT).as_posix() for p in ROOT.glob("**/index.html")
                     if "templates" not in p.parts)
    radky = []
    for s in stranky:
        cesta = "" if s == "." else s + "/"
        priorita = "1.0" if not cesta else "0.8" if cesta.count("/") == 1 else "0.6"
        radky.append(f"  <url><loc>{SITE}{cesta}</loc><priority>{priorita}</priority></url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(radky) + "\n</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "# Vyhledávače i AI asistenti (GPTBot, ClaudeBot, PerplexityBot…) smějí procházet celý web.\n"
        "User-agent: *\nAllow: /\nDisallow: /templates/\n\n"
        f"Sitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    return len(radky)


def main():
    rucni_stranky()
    n = sitemap()
    print(f"SEO: {len(STRANKY)} ručních stránek, sitemap s {n} adresami, robots.txt")


if __name__ == "__main__":
    main()
