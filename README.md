# Mielenosoitukset.fi Wrapped

Vuosikoostevideo (1080×1920, 30 fps) tehtynä [Remotionilla](https://www.remotion.dev/).
Ilme tulee graafisesta ohjeesta: sininen `#0033A0`, oranssi `#FF6600` vain korostuksiin,
Montserrat ja Roboto, tasaus vasemmalle.

## Käyttö

```bash
npm install
```

```bash
python3 scripts/analytics.py 2026 --details details.json
```

```bash
npm run render
```

- `data/stats.json`: videon luvut (ei versionhallinnassa). `npm install` kopioi pohjaksi
  `data/stats.example.json`:n, jonka luvut ovat keksittyjä. Skripti kirjoittaa myös
  `julkaisuteksti.txt`:n samoista luvuista. Ilman `--details`-tiedostoa se toimii pelkän
  julkisen rajapinnan varassa: katselukerrat ovat nollia eikä järjestäjiä listata.
- `--details`: katselukerrat ja järjestäjäorganisaatioiden nimet tapahtumittain. Niitä ei ole
  julkisessa rajapinnassa. Älä koskaan lisää tiedostoon yksityishenkilöiden nimiä äläkä vie sitä versionhallintaan.
- `data/settings.json`: pienkeräyksen tiedot. Aseta `show: false`, kun keräys ei ole käynnissä.

Äänenä on oma rumpuraita, jonka `scripts/sound.py` syntetisoi alusta asti (ei näytteitä eikä
muiden musiikkia). Rummut osuvat kohtausten vaihtoihin; jos muutat kestoja, päivitä `SECTIONS`.
Lisää muuta musiikkia vain, jos sen käyttöön on oikeus.

## Lisenssi

Koodi: Apache License 2.0, katso `LICENSE`. Kuva `public/crowd.png` (rajaus palvelun
kampanjabannerista) ja nimi Mielenosoitukset.fi ovat tunnusaineistoa, eivätkä ne kuulu
lisenssin piiriin. Remotionilla on oma
[lisenssinsä](https://www.remotion.dev/license).
