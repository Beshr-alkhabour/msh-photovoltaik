# MSH Photovoltaik – Website

Onepager für MSH Photovoltaik, PV-Montagepartner aus Bremen.
Statisches HTML/CSS/JS, keine Build-Tools nötig.

## Lokal starten

```bash
python -m http.server 5510 --directory site
```

Dann http://localhost:5510 öffnen.

## Struktur

Alles in `site/` außer `script.js` und `assets/` wird **erzeugt**. Nach Änderungen: `python scripts/build_pages.py`

- `scripts/build_pages.py` – Vorlage, Startseite, Kontaktdaten (`PHONE`, `MAIL`), Rechtliches (`LEGAL`)
- `scripts/content.py` – Texte der Leistungs- und Städteseiten
- `scripts/graphics.py` – gezeichnetes Haus, Karte, Diagramme
- `scripts/styles.css` – Styles
- `scripts/region.json` – Kreisgrenzen, © BKG (2026) dl-de/by-2-0
- `site/script.js` – Menü, Ablauf-Animation, Formular

## Offen

- Telefonnummer, E-Mail, Kennzahlen und Referenzen von MSH bestätigen lassen
- Impressum und Datenschutz anlegen und in `LEGAL` eintragen
- Formular öffnet nur eine fertige E-Mail, ein Dienst zum direkten Versand fehlt
- Echte Fotos statt der Bilder aus dem Entwurf

Webdesign by [Luminary Studio](https://www.luminary-studio.at/)
