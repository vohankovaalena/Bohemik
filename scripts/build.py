#!/usr/bin/env python3
"""Sestaví celý web do docs/.  Spuštění:  python3 scripts/build.py

- Ručně psané stránky: obsah je v src/<jméno>.html, sem se doplní hlavička, patička a SEO.
  Fragment může začínat blokem <style> (styly jen pro tu stránku) a končit bloky <script>.
  Údaje firmy se do fragmentu píšou jako {{telefon}}, {{email}}… (seznam je ve funkci hodnoty()).
- Reference: data a obsah ve scripts/reference.py.
- Nakonec sitemap.xml, robots.txt a llms.txt (scripts/seo.py).
"""
import re
from urllib.parse import quote

import reference
import seo
from data import DOCS, FIRMA, KARIERA, POZICE, SRC
from layout import e, stranka

# Ručně psané stránky: zdroj v src/, adresa, titulek, popis, další nastavení
STRANKY = [
    dict(zdroj="index", cesta="",
         titulek="bohemik. | stavební firma z Dobříše, generální dodávky a TZB",
         popis="Bohemik s.r.o. je česká stavební firma z Dobříše s vlastní divizí TZB. Generální dodávky veřejných "
               "zakázek, novostavby a rekonstrukce nemocnic, škol a sportovišť, VZT, chlazení a servis.",
         data=lambda: [seo.ORGANIZACE, seo.WEB]),
    dict(zdroj="kariera", cesta="kariera/", aktivni="kariera",
         titulek="Kariéra: volná místa ve stavebnictví na Dobříši | bohemik.",
         popis="Volná pracovní místa v Bohemiku: " + ", ".join(p["nazev"].lower() for p in POZICE)
               + f". {KARIERA['lokalita']}, zázemí na Dobříši.",
         data=lambda: seo.pozice() + [seo.drobky(("bohemik.", ""), ("Kariéra", "kariera/"))]),
    dict(zdroj="kontakt", cesta="kontakt/", aktivni="kontakt", tmava_paticka=True,
         titulek=f"Kontakt | {FIRMA['nazev']}, {FIRMA['ulice']}, {FIRMA['mesto']}",
         popis=f"{FIRMA['nazev']}, {FIRMA['adresa']}. Tel. {FIRMA['telefon']}, {FIRMA['email']}. "
               "Poptávka stavby, veřejné zakázky nebo zakázky TZB.",
         data=lambda: [seo.kontaktni_stranka(), seo.drobky(("bohemik.", ""), ("Kontakt", "kontakt/"))]),
    # Chybová stránka: GitHub Pages ji ukáže na každé neexistující adrese, proto má odkazy od kořene ("/")
    dict(zdroj="404", cesta="404.html", r="/", index=False,
         titulek="Stránka nenalezena | bohemik.",
         popis="Tahle stránka na webu Bohemik neexistuje.",
         data=lambda: []),
    dict(zdroj="ochrana-osobnich-udaju", cesta="ochrana-osobnich-udaju/",
         titulek="Ochrana osobních údajů | bohemik.",
         popis="Jak Bohemik s.r.o. zpracovává osobní údaje z poptávek, e-mailů a životopisů a jaká máte práva.",
         data=lambda: [seo.drobky(("bohemik.", ""), ("Ochrana osobních údajů", "ochrana-osobnich-udaju/"))]),
]


def pozice_karty():
    """Karty volných pozic na stránce Kariéra."""
    karty = []
    for p in POZICE:
        predmet = quote(f"Zájem o pozici {p['nazev']}")
        karty.append(f"""
    <article class="job" id="{p['slug']}">
      <div class="job__ilu" aria-hidden="true"><img class="ilu-hop" src="../assets/img/ilu/{p['ilu']}.png" alt=""></div>
      <div>
        <div class="job__meta"><span>Nabídka práce</span><span>{KARIERA['lokalita']}</span></div>
        <h3>{e(p['nazev'])}</h3>
        <p>{e(p['popis'])}</p>
        <div class="job__btns"><a class="btn btn--dark" href="mailto:{KARIERA['email']}?subject={predmet}">Poslat životopis →</a><a class="btn btn--line" href="mailto:{KARIERA['email']}">{KARIERA['email']}</a></div>
      </div>
    </article>
""")
    return "".join(karty)


def pozice_seznam():
    """Seznam volných pozic na hlavní stránce."""
    return "\n".join(f'        <li><a href="kariera/#{p["slug"]}">{e(p["nazev"])} <span>{KARIERA["lokalita"]} →</span></a></li>'
                     for p in POZICE)


def hodnoty():
    """Co jde do fragmentů ze src/ vložit jako {{klíč}}."""
    return {**FIRMA, "kariera_jmeno": KARIERA["jmeno"], "kariera_email": KARIERA["email"],
            "pozice_karty": pozice_karty(), "pozice_seznam": pozice_seznam()}


def vypln(text, zdroj):
    h = hodnoty()

    def nahrad(m):
        if m.group(1) not in h:
            raise SystemExit(f"src/{zdroj}.html: neznámá hodnota {{{{{m.group(1)}}}}}")
        return h[m.group(1)]
    return re.sub(r"\{\{(\w+)\}\}", nahrad, text)


def rozloz(text):
    """Fragment ze src/ rozdělí na styly na začátku, obsah a skripty na konci."""
    styl = ""
    m = re.match(r"\s*<style>(.*?)</style>", text, re.S)
    if m:
        styl, text = m.group(1), text[m.end():]
    skript = ""
    m = re.search(r"(?:\s*<script>.*?</script>)+\s*$", text, re.S)
    if m:
        skript, text = m.group(0), text[:m.start()]
    return styl, text, skript


def rucni(s):
    styl, obsah, skript = rozloz(vypln((SRC / f"{s['zdroj']}.html").read_text(encoding="utf-8"), s["zdroj"]))
    nastaveni = {k: v for k, v in s.items() if k in ("aktivni", "tmava_paticka", "r", "index")}
    return s["cesta"], stranka(s["cesta"], s["titulek"], s["popis"], obsah, styl=styl, skript=skript,
                               data=s["data"](), poznamka=f"Vygenerováno skriptem scripts/build.py ze src/{s['zdroj']}.html, "
                                                                "neupravujte ručně.", **nastaveni)


def main():
    vystup = [rucni(s) for s in STRANKY] + list(reference.stranky())
    for cesta, html in vystup:
        soubor = DOCS / cesta if cesta.endswith(".html") else DOCS / cesta / "index.html"
        soubor.parent.mkdir(parents=True, exist_ok=True)
        soubor.write_text(html, encoding="utf-8")
    seo.sitemap(cesta for cesta, _ in vystup if not cesta.endswith(".html"))
    seo.llms(reference.REFERENCE)
    print(f"Hotovo: {len(vystup)} stránek, sitemap.xml, robots.txt a llms.txt v {DOCS}")


if __name__ == "__main__":
    main()
