"""SEO a GEO: blok v <head>, strukturovaná data schema.org, sitemap.xml, robots.txt a llms.txt.

Údaje o firmě bere ze scripts/data.py. Volá se z scripts/build.py.
"""
import json
from html import escape

from data import DOCS, FIRMA, GEO, KARIERA, POZICE, POZICE_OD, SITE, SOCIALNI

FIRMA_ID = SITE + "#firma"
LOGO = SITE + "assets/img/logo.png"
OG = SITE + "assets/img/og.jpg"

ADRESA = {
    "@type": "PostalAddress",
    "streetAddress": FIRMA["ulice"],
    "addressLocality": FIRMA["mesto"],
    "postalCode": FIRMA["psc"],
    "addressRegion": FIRMA["kraj"],
    "addressCountry": "CZ",
}

SLUZBY = ["generální dodávky staveb", "veřejné zakázky", "novostavby", "rekonstrukce", "přestavby",
          "technická zařízení budov (TZB)", "vzduchotechnika (VZT)", "klimatizace a chlazení",
          "měření a regulace (MaR)", "zdravotně technické instalace (ZTI)", "elektroinstalace",
          "servis vzduchotechniky", "rodinné a bytové domy"]

ORGANIZACE = {
    "@type": "GeneralContractor",
    "@id": FIRMA_ID,
    "name": FIRMA["nazev"],
    "alternateName": ["bohemik.", "Bohemik"],
    "url": SITE,
    "logo": LOGO,
    "image": OG,
    "description": "Česká stavební firma z Dobříše s vlastní divizí TZB. Generální dodávky veřejných zakázek: "
                   "novostavby, rekonstrukce a přestavby nemocnic, škol, sportovišť a kulturních institucí. "
                   "Vzduchotechnika, chlazení, MaR a ZTI, servis a údržba na vlastních zakázkách.",
    "address": ADRESA,
    "geo": {"@type": "GeoCoordinates", "latitude": GEO[0], "longitude": GEO[1]},
    "hasMap": FIRMA["mapa"],
    "telephone": FIRMA["telefon"],
    "email": FIRMA["email"],
    "vatID": FIRMA["dic"],
    "identifier": {"@type": "PropertyValue", "propertyID": "IČO", "value": FIRMA["ico"]},
    "areaServed": [{"@type": "Country", "name": "Česká republika"},
                   {"@type": "AdministrativeArea", "name": "Praha"},
                   {"@type": "AdministrativeArea", "name": FIRMA["kraj"]}],
    "knowsAbout": SLUZBY,
    "contactPoint": [{"@type": "ContactPoint", "contactType": "customer service", "telephone": FIRMA["telefon"],
                      "email": FIRMA["email"], "areaServed": "CZ", "availableLanguage": "cs"},
                     {"@type": "ContactPoint", "contactType": "billing support", "email": FIRMA["fakturace"],
                      "areaServed": "CZ", "availableLanguage": "cs"}],
    "sameAs": [url for _, url in SOCIALNI],
}

WEB = {"@type": "WebSite", "@id": SITE + "#web", "url": SITE, "name": "bohemik.", "inLanguage": "cs",
       "publisher": {"@id": FIRMA_ID}}


def kontaktni_stranka():
    return {"@type": "ContactPage", "url": SITE + "kontakt/", "about": ORGANIZACE}


def pozice():
    """Volné pozice pro Google pro práci (JobPosting)."""
    return [{
        "@type": "JobPosting",
        "@id": f"{SITE}kariera/#{p['slug']}",
        "url": f"{SITE}kariera/#{p['slug']}",
        "title": p["nazev"],
        "description": f"<p>{p['popis']}</p><p>Životopis posílejte na {KARIERA['email']}.</p>",
        "datePosted": POZICE_OD,
        "hiringOrganization": {"@type": "Organization", "name": FIRMA["nazev"], "sameAs": SITE, "logo": LOGO},
        "jobLocation": {"@type": "Place", "address": ADRESA},
        "directApply": False,
    } for p in POZICE]


def drobky(*polozky):
    """Drobečková navigace: polozky = (název, adresa od kořene webu)."""
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(polozky)]}


def e(s):
    return escape(s, quote=True)


def head(cesta, titulek, popis, r, obrazek=None, typ="website", data=(), index=True):
    """HTML do <head>. cesta je adresa stránky od kořene webu, r cesta ke kořeni ("../").
    index=False: stránka nemá být ve vyhledávačích (např. 404), dostane noindex a nemá canonical."""
    url = SITE + cesta
    indexace = f'<link rel="canonical" href="{url}">' if index else '<meta name="robots" content="noindex">'
    obrazek = obrazek or OG
    rozmery = '\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">' \
        if obrazek == OG else ""
    jsonld = ""
    if data:
        graf = {"@context": "https://schema.org", "@graph": list(data)}
        jsonld = '\n<script type="application/ld+json">\n' + \
            json.dumps(graf, ensure_ascii=False, indent=1).replace("</", "<\\/") + "\n</script>"
    return f"""<title>{e(titulek)}</title>
<meta name="description" content="{e(popis)}">
{indexace}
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
<meta name="geo.placename" content="{FIRMA['mesto']}">
<meta name="geo.position" content="{GEO[0]};{GEO[1]}">
<meta name="ICBM" content="{GEO[0]}, {GEO[1]}">{jsonld}"""


def sitemap(cesty):
    """docs/sitemap.xml ze seznamu adres stránek a docs/robots.txt."""
    radky = []
    for cesta in sorted(cesty):
        priorita = "1.0" if not cesta else "0.8" if cesta.count("/") == 1 else "0.6"
        radky.append(f"  <url><loc>{SITE}{cesta}</loc><priority>{priorita}</priority></url>")
    (DOCS / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(radky) + "\n</urlset>\n", encoding="utf-8")
    (DOCS / "robots.txt").write_text(
        "# Vyhledávače i AI asistenti (GPTBot, ClaudeBot, PerplexityBot…) smějí procházet celý web.\n"
        "User-agent: *\nAllow: /\nDisallow: /templates/\n\n"
        f"Sitemap: {SITE}sitemap.xml\n", encoding="utf-8")


def llms(reference):
    """docs/llms.txt: stručný popis firmy pro AI vyhledávače a asistenty (GEO)."""
    S, f = SITE, FIRMA
    refs = "\n".join(f"- [{x['nazev']}]({S}reference/{x['slug']}/): {x['perex']} Investor {x['investor']}, {x['obdobi']}."
                     for x in reference)
    prace = "\n".join(f"- [{p['nazev']}]({S}kariera/#{p['slug']}): {p['popis']}" for p in POZICE)
    text = f"""# {f['nazev']}

> Česká stavební firma z Dobříše ({f['kraj']}) s vlastní divizí TZB. Jako generální dodavatel realizuje veřejné
> zakázky: novostavby, rekonstrukce a přestavby nemocnic, škol, sportovišť a kulturních institucí. Dodává a montuje
> vzduchotechniku, chlazení, MaR a ZTI a zajišťuje servis a údržbu na zakázkách, které sama realizovala.
> Staví také rodinné a bytové domy pro soukromé investory.

## Základní údaje

- Název: {f['nazev']} (značka „bohemik.“)
- IČ {f['ico']}, DIČ {f['dic']}, zápis: {f['zapis']}
- Kancelář: {f['adresa']}
- Telefon: {f['telefon']}, e-mail: {f['email']}, fakturace: {f['fakturace']}
- Působnost: Praha, {f['kraj']} a celá Česká republika
- Web: {S}

## Co děláme

- Veřejné zakázky: generální dodávky staveb, rekonstrukcí a přestaveb
- Zakázky TZB: vzduchotechnika (VZT), klimatizace a chlazení, měření a regulace (MaR), zdravotně technické instalace (ZTI)
- Servis a údržba vzduchotechniky na námi realizovaných zakázkách
- Soukromá výstavba: rodinné a bytové domy

## Reference

{refs}

## Volné pozice

{prace}

Životopisy: {KARIERA['email']}

## Stránky

- [Hlavní stránka]({S})
- [Reference]({S}reference/)
- [Kariéra]({S}kariera/)
- [Kontakt a poptávkový formulář]({S}kontakt/)
- [Ochrana osobních údajů]({S}ochrana-osobnich-udaju/)
"""
    (DOCS / "llms.txt").write_text(text, encoding="utf-8")
