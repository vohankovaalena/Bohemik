# bohemik.cz – nový web (draft)

Statický web pro GitHub Pages. Publikuje se složka `docs/`.

## Struktura

Web je statický, ale stránky se **needitují přímo v `docs/`**. Skládá je skript `scripts/build.py`, takže hlavička, patička, SEO a údaje firmy existují jen na jednom místě.

- `src/` – obsah ručně psaných stránek bez hlavičky a patičky: `index.html` (hlavní stránka), `kariera.html`, `kontakt.html`, `ochrana-osobnich-udaju.html`. Na začátku může být `<style>` jen pro danou stránku, na konci `<script>`. Údaje firmy se píšou jako `{{telefon}}`, `{{email}}`, `{{adresa}}`… (seznam ve funkci `hodnoty()` v `build.py`).
- `scripts/data.py` – **jediný zdroj** údajů firmy (adresa, telefon, e-maily, IČ, datovka, zápis), sociálních sítí, menu, volných pozic a verze `?v=` pro CSS a JS.
- `scripts/layout.py` – společná kostra stránky: `<head>`, hlavička s menu, průvod postaviček, patička.
- `scripts/reference.py` – data referencí a obsah stránky Reference a detailů.
- `scripts/seo.py` – SEO blok v `<head>`, strukturovaná data, `sitemap.xml`, `robots.txt`, `llms.txt`.
- `scripts/build.py` – vše spojí a zapíše do `docs/`.
- `docs/` – hotový web, který publikuje GitHub Pages (vygenerované HTML + `assets/`: písmo Clash Display, fotky, loga, ilustrace, `base.css`, `site.css`, `site.js`).
- `docs/templates/` – všechny návrhy designu (přehled + varianty 1–8). Na webu na ně nic neodkazuje a mají `noindex`.
- `stary-web.md` – obsah původního webu bohemik.cz (zdroj obsahu tam, kde podklady od Bohemiku nic neuvádějí)

Podklady od klienta (`documentsFromBohemik/`) jsou v `.gitignore` a do repozitáře se nenahrávají.

### Úpravy

Po každé změně v `src/` nebo `scripts/` spustit:

```
python3 scripts/build.py
```

- Změna telefonu, adresy, e-mailu, sociálních sítí nebo menu: jen `scripts/data.py`.
- Nová nebo zrušená pozice: `POZICE` v `scripts/data.py` (karta v Kariéře, seznam na hlavní stránce, data pro Google i `llms.txt` se upraví samy). Ručně jen věta na kartě „Volné pozice“ v `src/kontakt.html`.
- Změna `assets/site.css` nebo `site.js`: zvýšit `VERZE` v `scripts/data.py`, ať prohlížeče nenačtou starou verzi.

## Lokální náhled

```
python3 -m http.server 8123 --directory docs
```

a otevřít http://localhost:8123

## Úprava referencí

Data všech staveb (název, investor, období, popis, zakázky, fotky) jsou v `scripts/reference.py`, pořadí v `PORADI`. Po úpravě dat spustit `python3 scripts/build.py`.

Fotky patří do `docs/assets/img/ref/` a zapisují se do pole `fotky` dané stavby. První fotka je náhled, při dvou a více fotkách se na detailu zobrazí galerie. Stavba bez fotky má zástupný obrázek s postavičkami.

## SEO a GEO

- `scripts/seo.py` generuje do `<head>` každé stránky canonical, Open Graph (obrázek `assets/img/og.jpg`), favicon, geo značky a strukturovaná data schema.org (firma jako `GeneralContractor`, volné pozice jako `JobPosting`, drobečková navigace). Dále `docs/sitemap.xml` a `docs/robots.txt`. Adresa webu je `SITE` v `scripts/data.py`.
- `docs/llms.txt` je stručný popis firmy, referencí a pozic pro AI vyhledávače (ChatGPT, Perplexity, Claude…).
- Titulky a popisy ručně psaných stránek jsou v `STRANKY` v `scripts/build.py`, u referencí ve `scripts/reference.py`.

## Nasazení na GitHub Pages

Repozitář: https://github.com/vohankovaalena/Bohemik

Web se nasazuje automaticky při každém pushi do `main` workflowem `.github/workflows/pages.yml`, který publikuje složku `docs/`. V nastavení repozitáře musí být **Settings → Pages → Source: GitHub Actions**.

- Web: https://vohankovaalena.github.io/Bohemik/
- Návrhy: https://vohankovaalena.github.io/Bohemik/templates/

## Před spuštěním na bohemik.cz

- Spuštěno 9. 12. 2026 na hlavní adrese `www.bohemik.cz` (bohemik.cz přesměruje na www; Wix dřív přesměrovával stejným směrem, opačný směr by u návštěvníků s uloženým přesměrováním vytvořil smyčku). DNS ve Wixu (A na GitHub Pages, `www` CNAME na `vohankovaalena.github.io`), pošta Microsoft 365 zůstala beze změny. `noindex` je zrušený (má ho jen stránka 404). Zbývá: Google Search Console a Bing Webmaster Tools, odeslat `https://www.bohemik.cz/sitemap.xml`; profil firmy v Google a na Mapy.com sjednotit s webem. DNS i pošta závisí na Wix účtu, ten nerušit.
- Web3Forms: klíč je doplněný, poptávky se odesílají přes `fetch` bez opuštění stránky. Po nasazení poslat testovací poptávku a ověřit, že dorazí.
- Ochrana osobních údajů (`docs/ochrana-osobnich-udaju/`): nechat klienta potvrdit doby uchování (poptávky 3 roky, životopisy 6 měsíců, se souhlasem 2 roky), seznam zpracovatelů (e-mail, účetní) a zda je Pražská 636 i sídlo firmy. Ideálně nechat zkontrolovat právníkem.
- Fotky referencí: Fotka Kolektorů Praha má jen 275 × 183 px (na detailu je rozmazaná), potřeba větší. Neznámý autor: Trubín (vypadá jako fotobanka, ověřit licenci), ZŠ Ležáků Hlinsko, ZŠ Komenského Slaný, Kolektory Praha. Fotky ČNB, Homolka a Planetárium jsou podle starého webu z Wikimedia Commons, ale konkrétní soubor a autora se nepodařilo dohledat. Zdroje fotek se zapisují do `FOTO` v `scripts/reference.py` a zobrazují se malým písmem dole na detailu zakázky.
- Na homepage doplnit další 3 reference (pošle klient).
- Ověřit popisek fotky v hero („Naše zázemí na Dobříši“) a aktuálnost pozic a kontaktů na stránkách Kariéra a Kontakt.
- Logo a ilustrace jako SVG, fotky v plném rozlišení.
