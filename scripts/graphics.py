"""Gezeichnete Grafiken: Haus mit PV-Anlage, Einsatzgebiet, Tagesverlauf, Lastspitzen."""
import json
import math
from pathlib import Path

GEO = json.loads((Path(__file__).parent / "region.json").read_text())


def house(step=4, label="Haus mit Solarmodulen, Wechselrichter und Stromspeicher"):
    """Schrägansicht eines Hauses. data-step 1 bis 4 blendet die Bauabschnitte ein.

    Jeder Bauabschnitt ist ein eigenes SVG übereinander. So ändert sich beim Scrollen nur
    die Deckkraft fertiger Ebenen und der Browser muss nichts neu zeichnen.
    """
    roof = '<g transform="matrix(1 0 -.487 1 185 140)">'

    def layer(cls, content):
        return f'<svg class="{cls}" viewBox="30 84 890 452" aria-hidden="true">{content}</svg>'

    def modules(cols):
        return "".join(
            f'<rect x="{14 + c * 59}" y="{12 + r * 58}" width="56" height="54"/>'
            f'<path d="M{42 + c * 59} {12 + r * 58}v54M{14 + c * 59} {39 + r * 58}h56"/>'
            for r in range(3) for c in cols)

    rail_y = [y for r in range(3) for y in (24 + r * 58, 54 + r * 58)]
    rails = "".join(f"M6 {y}h488" for y in rail_y)
    hooks = "".join(f"M{x} {y - 5}v10" for y in rail_y for x in range(30, 490, 73))
    tiles = "".join(f"M0 {y}h500" for y in range(15, 195, 15))
    poles = "".join(f"M{x} 322V512" for x in (74, 196, 318, 440, 562))
    cable = "M592 333V352L632 370V398M668 400H686M734 392L752 388V462L800 478H920"
    base = layer("base", f'''<path d="M30 500H570L920 435V536H30Z" fill="#dfe4e2"/>
<path d="M570 502V335L672 150L762 300V466Z" fill="#cfd6db"/>
<path d="M108 333H572V502H108Z" fill="#f3f0ea"/>
<g fill="#24405e" stroke="#fff" stroke-width="7"><path d="M146 378h74v62h-74zM408 378h84v62h-84z"/><path d="M183 378v62M450 378v62" stroke-width="4"/></g>
<path d="M288 390h58v112h-58z" fill="#0b1c30"/><circle cx="337" cy="450" r="4" fill="#ff8a00"/>
<path d="M682 138L776 300" stroke="#7d3b28" stroke-width="13"/>
{roof}<path d="M0 0h500v195H0z" fill="#b25a3f"/><path d="{tiles}" stroke="#97472f" stroke-width="2"/></g>
<path d="M88 337H592" stroke="#6d3322" stroke-width="8"/>''')
    measure = layer("s1", '''<path d="M185 118H685M185 108v20M685 108v20M70 335L165 140M61 331l18 9M156 136l18 9" stroke="#0b1c30" stroke-width="3" fill="none"/>
<text x="435" y="106" text-anchor="middle">Dachfläche</text><text x="30" y="206">Neigung</text>''')
    rail = layer("s2", f'{roof}<path d="{rails}" stroke="#e9eef2" stroke-width="5"/><path d="{hooks}" stroke="#5d6b78" stroke-width="4"/></g>')
    mods = "".join(layer(f"s3 m{n}", f"{roof}{modules(range(n * 2, n * 2 + 2))}</g>") for n in range(4))
    scaffold = layer("scaf", f'''<g stroke="#7f8d9b" stroke-width="5" fill="none"><path d="{poles}M66 340H570"/><path d="M66 388H570M66 452H570" stroke="#d99a4e" stroke-width="9"/><path d="M74 512L196 388M318 512L196 388M318 512L440 388M562 512L440 388" stroke-width="3"/></g>''')
    power = layer("s4", f'''<path d="M150 382h29v54h-29zM187 382h29v54h-29zM412 382h36v54h-36zM453 382h35v54h-35z" fill="#ffc46b"/>
<path class="cable" d="{cable}"/>
<g transform="matrix(1 -.184 0 1 570 335)"><rect x="42" y="72" width="54" height="58" rx="4" fill="#fff"/><path d="M52 84h34v14H52z" fill="#0b1c30"/><circle cx="58" cy="114" r="4" fill="#ff8a00"/><rect x="114" y="66" width="52" height="92" rx="5" fill="#0b1c30"/><path d="M126 80h28M126 92h28M126 104h28" stroke="#ff8a00" stroke-width="6"/></g>
<path class="flow" d="{cable}"/>
<path d="M636 398L690 250H770M726 372L778 330H790" stroke="#0b1c30" stroke-width="2" fill="none"/><text x="778" y="256">Wechsel-</text><text x="778" y="278">richter</text><text x="796" y="336">Speicher</text><text x="806" y="512">Netz</text>''')
    return f'<div class="house" data-step="{step}" role="img" aria-label="{label}">{base}{measure}{rail}{mods}{scaffold}{power}</div>'


def region(focus=""):
    """Einsatzgebiet auf amtlichen Kreisgrenzen (BKG)."""
    box = {"bremen": "62 92 262 189", "hannover": "255 372 400 288"}.get(focus, "30 70 640 600")
    pts = [("Bremen-Nord", "Nord", "start", 9, -9), ("Lilienthal", "Lilienthal", "start", 12, -2), ("Weyhe", "Weyhe", "start", 12, 14)]
    dots = ""
    if focus != "hannover":
        for name, key, anchor, dx, dy in pts:
            x, y = GEO["pt"][key]
            dots += f'<circle cx="{x}" cy="{y}" r="5"/><text x="{x + dx}" y="{y + dy}" text-anchor="{anchor}">{name}</text>'
    b, h = GEO["pt"]["Bremen"], GEO["pt"]["Hannover"]
    return f'''<figure class="map"><svg class="region{" region--near" if focus else ""}" viewBox="{box}"{" preserveAspectRatio=" + chr(34) + "xMidYMid slice" + chr(34) if focus else ""} role="img" aria-label="Karte: Bremen und Region Hannover als Einsatzgebiet">
<path class="land" d="{GEO["bg"]}"/><path class="area" d="{GEO["hot"]["bremen"]}"/><path class="area" d="{GEO["hot"]["hannover"]}"/>
<g class="pt">{dots}</g><g class="city"><text x="{b[0] - 8}" y="{b[1] + 34}" text-anchor="end">Bremen</text><text x="{h[0]}" y="{h[1] + 8}" text-anchor="middle">Hannover</text></g></svg>
<figcaption>Kartengrundlage: © BKG (2026) <a href="https://www.govdata.de/dl-de/by-2-0">dl-de/by-2-0</a></figcaption></figure>'''


def _area(top, bottom):
    pts = list(top) + list(reversed(bottom))
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def _bell(h, m, w):
    return math.exp(-((h - m) / w) ** 2)


def _x(h):
    return 40 + h * 30


def _y(v):
    return 328 - v * 52


TOGGLE = '<div class="seg" role="group" aria-label="Ansicht"><button type="button" data-v="off" aria-pressed="false">Ohne Speicher</button><button type="button" data-v="on" aria-pressed="true">Mit Speicher</button></div>'
AXIS = '<path d="M40 328H760" stroke="#0b1c30" stroke-width="2"/>' + "".join(
    f'<text x="{_x(h)}" y="354" text-anchor="middle">{h} Uhr</text>' for h in (0, 6, 12, 18, 24))


def day():
    """Tagesverlauf im Haushalt, mit und ohne Speicher."""
    hours = [i / 4 for i in range(97)]
    sun = {h: 5.2 * math.sin(math.pi * (h - 6) / 14) ** 1.4 if 6 < h < 20 else 0 for h in hours}
    use = {h: .55 + 1.1 * _bell(h, 7.3, 1.1) + .5 * _bell(h, 12.5, 1.3) + 2.3 * _bell(h, 19.8, 2) for h in hours}

    def band(top, bottom, a=0, b=24):
        hs = [h for h in hours if a <= h <= b]
        return _area([(_x(h), _y(top(h))) for h in hs], [(_x(h), _y(bottom(h))) for h in hs])

    low, high = (lambda h: min(sun[h], use[h])), (lambda h: max(sun[h], use[h]))
    line = "M" + "L".join(f"{_x(h):.1f} {_y(use[h]):.1f}" for h in hours)
    return f'''<figure class="graph" data-on="on">{TOGGLE}
<svg viewBox="0 0 800 366" role="img" aria-label="Tagesverlauf: Solarstrom vom Mittag wird mit einem Speicher am Abend genutzt"><path d="{band(high, lambda h: use[h])}" fill="#ffd596"/><path d="{band(lambda h: use[h], low)}" fill="#c4ccd4"/><path d="{band(low, lambda h: 0)}" fill="#ff8a00"/><g class="with"><path d="{band(high, lambda h: use[h], 8, 13)}" fill="#0b1c30"/><path d="{band(lambda h: use[h], low, 16)}" fill="#0b1c30"/></g><path d="{line}" fill="none" stroke="#0b1c30" stroke-width="3"/>{AXIS}</svg>
<ul class="keys"><li><i style="background:#ff8a00"></i>direkt genutzt</li><li><i style="background:#ffd596"></i>ins Netz eingespeist</li><li><i style="background:#c4ccd4"></i>aus dem Netz</li><li class="with"><i style="background:#0b1c30"></i>über den Speicher</li></ul>
<figcaption>Schematischer Sommertag in einem Haushalt. Die Linie zeigt den Verbrauch.</figcaption></figure>'''


def peak():
    """Lastgang im Betrieb, Speicher deckt die Spitzen über der Grenze."""
    hours = [i / 8 for i in range(193)]
    cap = 3.3
    load = {h: .8 + 1.9 / (1 + math.exp(-(h - 6.5) * 3)) / (1 + math.exp((h - 17.5) * 2))
            + 2.3 * _bell(h, 8.5, .45) + 1.9 * _bell(h, 11.3, .35) + 2.6 * _bell(h, 14.6, .5) for h in hours}
    low = _area([(_x(h), _y(min(cap, load[h]))) for h in hours], [(_x(h), _y(0)) for h in hours])
    top = _area([(_x(h), _y(max(cap, load[h]))) for h in hours], [(_x(h), _y(cap)) for h in hours])
    return f'''<figure class="graph" data-on="on">{TOGGLE}
<svg viewBox="0 0 800 366" role="img" aria-label="Lastgang eines Betriebs: Der Speicher deckt die Spitzen über einer festen Grenze"><path d="{low}" fill="#c4ccd4"/><path d="{top}" fill="#c4ccd4"/><g class="with"><path d="{top}" fill="#ff8a00"/><path d="M40 {_y(cap):.0f}H760" stroke="#0b1c30" stroke-width="3" stroke-dasharray="9 7"/></g>{AXIS}</svg>
<ul class="keys"><li><i style="background:#c4ccd4"></i>aus dem Netz</li><li class="with"><i style="background:#ff8a00"></i>aus dem Speicher</li></ul>
<figcaption>Schematischer Arbeitstag in einem Betrieb. Über der gestrichelten Grenze springt der Speicher ein.</figcaption></figure>'''
