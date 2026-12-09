"""Společná kostra všech stránek: <head>, hlavička s menu, průvod postaviček, patička.

Každá stránka webu (ručně psané ze src/ i generované reference) prochází funkcí stranka(),
takže hlavička a patička existují jen tady.
"""
from html import escape

import seo
from data import FIRMA, MENU, PRUVOD, SOCIALNI, VERZE

IG_IKONA = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" '
            'width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" '
            'fill="currentColor"/></svg>')
MENU_IKONA = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">'
              '<path d="M3 7h18M3 12h18M3 17h18"/></svg>')


def e(s):
    return escape(s, quote=True)


def koren(cesta):
    """Relativní cesta ke kořeni webu ze stránky na adrese cesta ("", "kontakt/", "reference/cnb/")."""
    return "../" * cesta.count("/")


def logo(r):
    return f'<a class="logo" href="{r or "./"}">bohemik<span class="logo__dot">.</span></a>'


def hlavicka(r, aktivni=None):
    aktualni = ' aria-current="page"'
    polozky = "\n".join(
        f'    <a href="{r}{adresa}"{aktualni if klic and klic == aktivni else ""}>{text}</a>'
        for text, adresa, klic in MENU)
    instagram = dict(SOCIALNI)["Instagram"]
    return f"""<header class="header"><div class="wrap">
  {logo(r)}
  <button class="nav-toggle" aria-expanded="false" aria-label="Menu">{MENU_IKONA}</button>
  <nav class="nav" data-nav>
{polozky}
    <a class="ig" href="{instagram}" aria-label="Instagram">{IG_IKONA}</a>
    <a class="btn btn--dark" href="{r}kontakt/#poptavka">Poptat zakázku</a>
  </nav>
</div></header>"""


def paticka(r, tmava=False):
    pruvod = "".join(f'<img class="ilu-hop" src="{r}assets/img/ilu/{i}.png" alt="">' for i in PRUVOD)
    web = "<br>".join(f'<a href="{r}{adresa}">{text}</a>' for text, adresa, _ in MENU)
    site = "<br>".join(f'<a href="{url}">{nazev} ↗</a>' for nazev, url in SOCIALNI)
    f = FIRMA
    return f"""<div class="parade{" parade--dark" if tmava else ""}" aria-hidden="true">
  {pruvod}
</div>
<footer class="footer"><div class="wrap">
  <div class="footer__grid">
    <div>{logo(r)}<p>{f["popis"]}</p></div>
    <div><h4>Kancelář</h4>{f["ulice"]}<br>{f["psc"]} {f["mesto"]}<br><a href="{f["tel"]}">{f["telefon"]}</a><br><a href="mailto:{f["email"]}">{f["email"]}</a></div>
    <div><h4>Web</h4>{web}</div>
    <div><h4>Sledujte nás</h4>{site}</div>
  </div>
  <div class="footer__legal"><span>{f["nazev"]} · IČ {f["ico"]} · DIČ {f["dic"]}</span><a href="{r}ochrana-osobnich-udaju/">Ochrana osobních údajů</a></div>
</div></footer>"""


def stranka(cesta, titulek, popis, obsah, *, styl="", skript="", aktivni=None, tmava_paticka=False,
            obrazek=None, typ="website", data=(), poznamka="", r=None, index=True):
    """Celé HTML stránky. cesta je adresa od kořene webu ("" = hlavní stránka, "kontakt/", ...).
    r: cesta ke kořeni webu, výchozí je relativní ("../"). Stránka 404 dostane "/", protože ji GitHub
    zobrazí na libovolné adrese. index=False: stránka se nemá dostat do vyhledávačů."""
    r = koren(cesta) if r is None else r
    styl = f"\n<style>{styl}</style>" if styl else ""
    poznamka = f"\n<!-- {poznamka} -->" if poznamka else ""
    return f"""<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{seo.head(cesta, titulek, popis, r, obrazek, typ, data, index)}
<link rel="stylesheet" href="{r}assets/base.css?v={VERZE}">
<link rel="stylesheet" href="{r}assets/site.css?v={VERZE}">{styl}
</head>
<body>{poznamka}

{hlavicka(r, aktivni)}

{obsah.strip()}

{paticka(r, tmava_paticka)}

<script src="{r}assets/site.js?v={VERZE}"></script>
{skript.strip() + chr(10) if skript.strip() else ""}</body>
</html>
"""
