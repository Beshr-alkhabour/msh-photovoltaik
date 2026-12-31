"""Erzeugt alle Seiten (Startseite, Leistungen, Städte), styles.css, sitemap.xml und robots.txt.

Aufruf im Repo-Root:  python scripts/build_pages.py
Texte der Unterseiten: scripts/content.py, Grafiken: scripts/graphics.py, Styles: scripts/styles.css
Die erzeugten Dateien in site/ werden mit committet, Vercel braucht keinen Build-Schritt.
"""
import hashlib
import json
from html import escape
from pathlib import Path

import graphics
from content import PAGES

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site"
DOMAIN = "https://msh-photovoltaik.vercel.app"
PHONE, PHONE_HREF = "0421 987 654 32", "tel:+4942198765432"  # Platzhalter aus dem Entwurf, von MSH bestätigen lassen
MAIL = "beratung@msh-photovoltaik.de"  # Platzhalter, siehe oben
LEGAL = []  # z. B. [("/impressum", "Impressum"), ("/datenschutz", "Datenschutz")], sobald die Seiten existieren

ARROW = '<svg class="arrow" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h16M13 5l7 7-7 7"/></svg>'
CARET = '<svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M2 4l4 4 4-4"/></svg>'
LOGO = '<span>MSH</span><i aria-hidden="true"></i>Photovoltaik'

SERVICES = [
    ("/leistungen/photovoltaik-wohngebaeude", "Wohngebäude", "wohn", "Dachanlagen auf Ein- und Zweifamilienhäusern, meist in 2 bis 3 Werktagen montiert.", "Einfamilienhaus mit Photovoltaikanlage auf dem Dach"),
    ("/leistungen/photovoltaik-gewerbe", "Gewerbe & Industrie", "gewerbe", "Anlagen auf Hallen und Flachdächern, abgestimmt auf Ihren laufenden Betrieb.", "Gewerbehalle mit PV-Anlage auf dem Flachdach"),
    ("/leistungen/stromspeicher", "Stromspeicher", "speicher", "Mit der neuen Anlage eingebaut oder in Ihre bestehende nachgerüstet.", "Stromspeicher und Wallbox an einer Garagenwand"),
    ("/leistungen/wartung-service", "Wartung & Service", "wartung", "Inbetriebnahme, Fehlersuche und Erweiterungen wie eine Wallbox.", "Techniker prüft einen Wechselrichter mit einem Tablet"),
]
CITIES = [("/pv-montage-bremen", "Bremen und Umland"), ("/pv-montage-hannover", "Hannover und Region")]
REFS = {
    "bremen-nord": ("ref2", "84,5", "Gewerbehalle in Bremen-Nord", "Dachanlage mit Speicher, der Lastspitzen im Betrieb abfängt.", "Gewerbehalle in Bremen-Nord mit PV-Anlage aus der Luft"),
    "weyhe": ("ref3", "15,0", "Zweifamilienhaus in Weyhe", "Wallbox in die bestehende Dachanlage eingebunden.", "Zweifamilienhaus in Weyhe mit Wallbox in der Einfahrt"),
    "lilienthal": ("ref1", "12,4", "Einfamilienhaus in Lilienthal", "Dachanlage zusammen mit einem Stromspeicher mit 10 kWh.", "Einfamilienhaus in Lilienthal in der Abenddämmerung"),
}
STEPS = [
    ("Wir sehen uns Ihr Dach an", "Vor Ort prüfen wir Fläche, Neigung und Eindeckung, dazu den Zählerschrank und den Platz für Wechselrichter und Speicher."),
    ("Gerüst und Schienen", "Das Gerüst sichert die Arbeit am Dach. Unsere Monteure setzen Dachhaken unter die Ziegel und schrauben darauf die Schienen, die später alles tragen."),
    ("Die Module kommen aufs Dach", "Modul für Modul wird auf die Schienen geklemmt und verkabelt. Auf einem Einfamilienhaus dauert die Montage in der Regel 2 bis 3 Werktage."),
    ("Anschluss und Übergabe", "Wechselrichter und Speicher werden angeschlossen, die Anlage wird geprüft und eingeschaltet. Zum Schluss zeigen wir Ihnen, wo Sie Ihren Ertrag ablesen."),
]
HOME_FAQ = [
    ("Lohnt sich eine Photovoltaikanlage im bewölkten Bremen?", "Module liefern auch bei bedecktem Himmel Strom, nur weniger als in der Sonne. Ob sich die Anlage rechnet, hängt vor allem von Ihrem Dach ab und davon, wie viel Strom Sie selbst verbrauchen. Die genaue Wirtschaftlichkeitsberechnung macht ein Fachplaner oder Energieberater."),
    ("Wie lange dauert die Montage?", "Auf einem Einfamilienhaus in der Regel 2 bis 3 Werktage. Bei größeren Dächern, mit Speicher oder Wallbox kann es länger dauern."),
    ("Wer plant die Anlage und meldet sie an?", "Planung, Wirtschaftlichkeitsberechnung und die Anmeldung beim Netzbetreiber übernimmt ein Fachplaner, mit dem wir zusammenarbeiten. Wir montieren die Anlage und nehmen sie in Betrieb."),
    ("Mit wem spreche ich bei MSH?", "Mit Monteuren und Fachkräften, die Anlagen selbst bauen. Beratung und Verkauf laufen über unsere Partner."),
    ("Montieren Sie auch außerhalb von Bremen?", "Ja, im Bremer Umland und in der Region Hannover. Nennen Sie uns in der Anfrage Ihre Postleitzahl, dann sagen wir Ihnen, ob wir zu Ihnen kommen."),
]
PROVIDER = {"@type": "Organization", "name": "MSH Photovoltaik", "url": DOMAIN + "/"}
AREA = [{"@type": "City", "name": "Bremen"}, {"@type": "AdministrativeArea", "name": "Region Hannover"}]


def img(name, alt, w, h, lazy=True):
    load = 'loading="lazy"' if lazy else 'fetchpriority="high"'
    return f'<img src="/assets/img/{name}.webp" alt="{escape(alt)}" width="{w}" height="{h}" {load} decoding="async">'


def links(items, here=""):
    return "".join(f'<a href="{x[0]}"{" aria-current=page" if x[0] == here else ""}>{escape(x[1])}</a>' for x in items)


def acts():
    return f'<div class="acts"><a class="btn" href="#anfrage">Montage anfragen</a><a class="tel" href="{PHONE_HREF}">{PHONE}</a></div>'


def header(here):
    def drop(i, label, items):
        on = " on" if here in [x[0] for x in items] else ""
        return f'<div class="drop{on}"><button type="button" aria-expanded="false" aria-controls="d{i}">{label}{CARET}</button><div class="sub" id="d{i}">{links(items, here)}</div></div>'
    return f'''<a class="skip" href="#inhalt">Zum Inhalt</a>
<header class="top"><div class="wrap">
<a class="logo" href="/">{LOGO}</a>
<nav id="nav" aria-label="Hauptnavigation">{drop(1, "Leistungen", SERVICES)}{drop(2, "Einsatzgebiet", CITIES)}<a href="/#ablauf">Ablauf</a><a href="/#referenzen">Referenzen</a><a href="/#fragen">Fragen</a></nav>
<a class="btn" href="#anfrage">Anfragen</a>
<button class="burger" id="burger" type="button" aria-label="Menü" aria-expanded="false" aria-controls="nav"><i></i><i></i></button>
</div></header>'''


def footer(here):
    return f'''<footer class="foot"><div class="wrap">
<div class="foot__main"><div><a class="logo" href="/">{LOGO}</a><p>Montage von PV-Anlagen und Stromspeichern.<br>Familienbetrieb aus Bremen.</p></div>
<div><h2>Leistungen</h2>{links(SERVICES, here)}</div><div><h2>Einsatzgebiet</h2>{links(CITIES, here)}</div>
<div><h2>Kontakt</h2><a href="{PHONE_HREF}">{PHONE}</a><a href="mailto:{MAIL}">{MAIL}</a></div></div>
<div class="foot__end"><p>© 2026 MSH Photovoltaik</p>{links(LEGAL)}<p>Webdesign by <a href="https://www.luminary-studio.at/" target="_blank" rel="noopener">Luminary Studio</a></p></div>
</div></footer>'''


def contact(choice="Wohnhaus"):
    opts = "".join(f'<label><input type="radio" name="vorhaben" value="{o}"{" checked" if o == choice else ""}><span>{o}</span></label>'
                   for o in ("Wohnhaus", "Gewerbe", "Speicher", "Service"))
    return f'''<section class="ask" id="anfrage"><div class="wrap">
<div class="ask__text"><h2>Erzählen Sie uns von Ihrem Dach</h2><p>Wir melden uns und vereinbaren einen Termin vor Ort.</p>
<a class="big" href="{PHONE_HREF}">{PHONE}</a><a href="mailto:{MAIL}">{MAIL}</a></div>
<form id="form" data-mail="{MAIL}" novalidate>
<fieldset><legend>Worum geht es?</legend><div class="pick">{opts}</div></fieldset>
<div class="two"><label>Name<input id="f-name" name="name" autocomplete="name" required></label><label>PLZ oder Ort<input id="f-ort" name="ort" autocomplete="postal-code" required></label></div>
<label>Telefonnummer<input id="f-tel" name="tel" type="tel" autocomplete="tel" required></label>
<label>Was sollten wir wissen? <small>freiwillig</small><textarea id="f-text" name="text" rows="3"></textarea></label>
<button class="btn" type="submit" disabled>Anfrage als E-Mail öffnen</button>
<p class="msg" id="msg" role="status"></p></form>
</div></section>'''


def faq(items):
    rows = "".join(f'<details name="faq"{" open" if i == 0 else ""}><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for i, (q, a) in enumerate(items))
    return f'<section class="faq" id="fragen"><div class="wrap"><h2>Häufige Fragen</h2><div>{rows}</div></div></section>'


def refs(keys, title):
    rows = ""
    for k in keys:
        pic, kwp, name, text, alt = REFS[k]
        rows += f'<li>{img(pic, alt, 400, 253)}<p class="kwp">{kwp}<small>kWp</small></p><div><h3>{name}</h3><p>{text}</p></div></li>'
    return f'<section class="refs" id="referenzen"><div class="wrap"><h2>{title}</h2><ul>{rows}</ul></div></section>'


def shell(path, title, desc, body, og, schema, extra=""):
    ld = "".join(f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>\n' for d in schema)
    return f'''<!DOCTYPE html>
<!-- Erzeugt von scripts/build_pages.py. Änderungen bitte dort. -->
<html lang="de"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{DOMAIN}{path}">
<meta property="og:type" content="website"><meta property="og:locale" content="de_DE">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{DOMAIN}{path}"><meta property="og:image" content="{DOMAIN}/assets/img/{og}.webp">
<meta name="theme-color" content="#0b1c30">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/outfit-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/manrope-latin.woff2" as="font" type="font/woff2" crossorigin>
{extra}<link rel="stylesheet" href="/styles.css?v={VERSION}">
{ld}</head><body>
{header(path)}
<main id="inhalt">
{body}
</main>
{footer(path)}
<script src="/script.js?v={VERSION}" defer></script>
</body></html>
'''


def home():
    tiles = "".join(f'<li><a href="{h}">{img(i, alt, 622, 254)}<div><h3>{escape(l)}</h3><p>{t}</p>{ARROW}</div></a></li>' for h, l, i, t, alt in SERVICES)
    steps = "".join(f'<li data-s="{i}"{" class=on" if i == 1 else ""}><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(STEPS, 1))
    body = f'''<section class="hero"><div class="wrap"><div class="hero__text">
<h1>Photovoltaik-Montage <em>aus Bremen</em></h1>
<p>Wir montieren PV-Anlagen und Stromspeicher auf Wohnhäusern und Gewerbedächern in Bremen, im Umland und in der Region Hannover.</p>
{acts()}</div></div>
<div class="hero__pic"><video id="heroVideo" autoplay muted loop playsinline preload="auto" poster="/assets/img/hero-poster.webp" aria-label="Auf einem Hallendach entstehen nach und nach Reihen von Solarmodulen"><source src="/assets/video/hero-mobile.mp4" type="video/mp4" media="(max-width: 768px)"><source src="/assets/video/hero.mp4" type="video/mp4"></video></div>
</section>
<section class="array" id="leistungen"><div class="wrap"><h2>Was wir montieren</h2><ul>{tiles}</ul></div></section>
<section class="build" id="ablauf"><div class="wrap"><h2>So entsteht Ihre Anlage</h2>
<div class="build__grid"><div class="build__pic">{graphics.house(1, "Ein Haus, auf dem Schritt für Schritt eine PV-Anlage montiert wird")}</div><ol>{steps}</ol></div></div></section>
{refs(["bremen-nord", "weyhe", "lilienthal"], "Schon auf dem Dach")}
<section class="where" id="einsatzgebiet"><div class="wrap"><div><h2>Zu Hause in Bremen, im Einsatz bis Hannover</h2>
<p>Unser Betrieb sitzt in Bremen. Von hier fahren wir ins Umland und in die Region Hannover. Was bei Ihnen gilt, von der Solarpflicht bis zum Netzbetreiber, steht auf der Seite für Ihre Region.</p>
<div class="go"><a href="/pv-montage-bremen">Bremen und Umland {ARROW}</a><a href="/pv-montage-hannover">Hannover und Region {ARROW}</a></div></div>{graphics.region()}</div></section>
<section class="firm" id="ueber-uns"><div class="wrap"><div><h2>Ein Familienbetrieb mit eigenen Monteuren</h2>
<p>Bei MSH sprechen Sie mit Leuten, die selbst auf dem Dach stehen. Unsere Monteure bauen Ihre Anlage von der Unterkonstruktion bis zum Anschluss und zeigen Ihnen am Ende, wie sie läuft.</p>
<p>Planung, Verkauf und die Anmeldung beim Netzbetreiber liegen bei unseren Partnern. Unsere Arbeit ist die Montage.</p></div>
<dl><div><dt>Jahre Erfahrung</dt><dd>3+</dd></div><div><dt>Abgeschlossene Projekte</dt><dd>30</dd></div><div><dt>Kundenzufriedenheit</dt><dd>98 %</dd></div></dl></div></section>
{faq(HOME_FAQ)}
{contact()}'''
    org = {"@context": "https://schema.org", **PROVIDER, "areaServed": AREA, "description": "Montage von Photovoltaikanlagen und Stromspeichern in Bremen, im Umland und in der Region Hannover."}
    return shell("/", "Photovoltaik-Montage aus Bremen | MSH Photovoltaik",
                 "MSH Photovoltaik montiert PV-Anlagen und Stromspeicher auf Wohnhäusern und Gewerbedächern in Bremen, im Umland und in der Region Hannover.",
                 body, "hero-poster", [org], '<link rel="preload" href="/assets/img/hero-poster.webp" as="image" fetchpriority="high">\n')


GRAPHIC = {
    "/leistungen/photovoltaik-wohngebaeude": lambda: f'<figure class="graph">{graphics.house()}<figcaption>Vom Dach fließt der Strom zum Wechselrichter, von dort in den Speicher, ins Haus und ins Netz.</figcaption></figure>',
    "/leistungen/photovoltaik-gewerbe": graphics.peak,
    "/leistungen/stromspeicher": graphics.day,
}
CHOICE = {"/leistungen/photovoltaik-gewerbe": "Gewerbe", "/leistungen/stromspeicher": "Speicher", "/leistungen/wartung-service": "Service"}


def sub(p):
    path, city = p["path"], p["path"].startswith("/pv-")
    name, w, h, alt = p["img"]
    pic = graphics.region("bremen" if "bremen" in path else "hannover") if city else img(name[:-5], alt, w, h, lazy=False)
    crumbs = [("/", "Startseite")] + ([] if city else [("/#leistungen", "Leistungen")])
    crumb = "".join(f'<a href="{a}">{b}</a><i aria-hidden="true">/</i>' for a, b in crumbs)
    facts = "".join(f"<div><dt>{escape(a)}</dt><dd>{escape(b)}</dd></div>" for a, b in p["facts"])
    inc = "".join(f"<li><h3>{escape(a)}</h3><p>{escape(b)}</p></li>" for a, b in p["included"])
    text = "".join(f"<p>{x}</p>" for x in p["body"])  # enthält geprüfte Links
    graph = GRAPHIC.get(path)
    if graph:
        prose = f'<section class="prose prose--g"><div class="wrap"><div><h2>{escape(p["body_title"])}</h2>{text}</div>{graph()}</div></section>'
    else:
        prose = f'<section class="prose"><div class="wrap"><h2>{escape(p["body_title"])}</h2><div>{text}</div></div></section>'
    towns = "".join(f'<a href="{a}">PV-Montage in {b.split()[0]}</a>' for a, b in CITIES if a != path)
    title = p.get("refs_title") or ("Schon auf dem Dach" if len(p["refs"]) > 1 else "Ein Beispiel aus der Region")
    body = f'''<section class="intro{" intro--map" if city else ""}"><div class="wrap"><div><nav class="crumbs" aria-label="Brotkrumen">{crumb}<span aria-current="page">{escape(p["crumb"])}</span></nav>
<h1>{escape(p["h1"])}</h1><p>{escape(p["lead"])}</p>{acts()}</div></div>
<div class="intro__pic">{pic}</div></section>
<section class="facts" aria-label="Auf einen Blick"><div class="wrap"><dl>{facts}</dl></div></section>
<section class="inc"><div class="wrap"><h2>{escape(p["included_title"])}</h2><ul>{inc}</ul></div></section>
{prose}
{refs(p["refs"], title)}
{faq(p["faq"])}
<nav class="more" aria-label="Weitere Seiten"><div class="wrap"><h2>Weiterlesen</h2><div>{links([x for x in SERVICES if x[0] != path])}{towns}</div></div></nav>
{contact(CHOICE.get(path, "Wohnhaus"))}'''
    trail = crumbs + [(path, p["crumb"])]
    schema = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": b, "item": DOMAIN + a} for i, (a, b) in enumerate(trail, 1)]},
        {"@context": "https://schema.org", "@type": "Service", "name": p["h1"], "serviceType": p["service_type"], "description": p["desc"],
         "url": DOMAIN + path, "provider": PROVIDER, "areaServed": p.get("area_override", AREA)},
    ]
    return shell(path, p["title"], p["desc"], body, "hero-poster" if city else name[:-5], schema)


CSS = (HERE / "fonts.css").read_text(encoding="utf-8") + (HERE / "styles.css").read_text(encoding="utf-8")
# Cache-Busting: ändert sich automatisch mit dem Inhalt von CSS und JS
VERSION = hashlib.sha1((CSS + (SITE / "script.js").read_text(encoding="utf-8")).encode()).hexdigest()[:8]


def write(rel, text):
    out = SITE / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    print("site/" + rel, len(text) // 1024, "KB")


if __name__ == "__main__":
    write("styles.css", CSS)
    write("index.html", home())
    for page in PAGES:
        write(page["path"].lstrip("/") + "/index.html", sub(page))
    urls = "\n".join(f"  <url><loc>{DOMAIN}{u}</loc></url>" for u in ["/"] + [p["path"] for p in PAGES] + [x[0] for x in LEGAL])
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
