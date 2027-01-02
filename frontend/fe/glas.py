#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Durchsichtige Flaechen und Schrift auf dem eigenen Hintergrundbild
(Build 499).

NUTZER: "waere es moeglich das dort wo ueberall die schrift von denn kategorien
zu sehen ist der schwarze hintergrund weg kommt? vom background verdeckt das
doch einiges".

Ohne Hintergrundbild aendert sich nichts, kein einziger Bildpunkt. Mit einem
gilt an den untersten Zeichenfunktionen:

  FLAECHEN in der Kartenfarbe (C_PANEL) zeigen das Bild abgedunkelt statt
  einer Farbe. Das ist so billig wie vorher: Die dunkle Fassung des ganzen
  Bildes entsteht einmal, danach werden Rechtecke daraus kopiert.

  SCHRIFT auf C_BG oder C_PANEL bekommt keinen Kasten mehr. Unter ihr wird
  zuerst das Bild wiederhergestellt, dann kommen die Buchstaben als
  Rechtecke. Sie deckt damit genau dieselbe Flaeche zu wie vorher, wer sie
  an derselben Stelle neu schreibt, hinterlaesst also keine Reste. Auf dem
  Bild selbst hat sie einen dunklen Rand, sonst waere sie auf hellen Stellen
  nicht zu lesen.

Abschalten: leere Datei /media/fat/frontend/glas_aus.
"""
import array
import os

AUS = "/media/fat/frontend/glas_aus"
ANTEIL = 0.48           # so viel bleibt vom Bild auf einer Karte zu sehen
ANTEIL_HELL = 0.30      # helle Farbschemata: dunkle Schrift braucht mehr
MERKEN = 600
STREIFEN_MAX = 8 << 20  # so viele Bytes fertiger Schrift bleiben liegen

_laeufe = {}


def erlaubt():
    return not os.path.exists(AUS)


def dunkel(fb):
    """Das ganze Hintergrundbild, wie es durch eine Karte zu sehen ist."""
    panel = fb.glas_panel
    merk = fb.__dict__.get("_glas_dunkel")
    if merk is not None and merk[0] is fb.hintergrund and merk[1] == panel:
        bild = merk[2]
    else:
        mitte = sum(panel) // 3
        teil = ANTEIL_HELL if mitte > 128 else ANTEIL
        # Die Kartenfarbe selbst waere zu hell: das Glas soll eher Schatten
        # sein als Nebel
        dazu = mitte * (1 - teil) if mitte > 128 else mitte * 0.3
        tab = bytes(min(255, int(v * teil + dazu)) for v in range(256))
        bild = bytes(fb.hintergrund).translate(tab)
        fb._glas_dunkel = fb.hintergrund, panel, bild
    return bild


def flaechen(fb, vorlage, teile, sicher=False):
    """Rechtecke aus einer Vorlage in den Puffer, am Rand beschnitten.
    sicher: Der Aufrufer hat schon beschnitten."""
    if sicher:
        gut = teile
    else:
        gut = []
        for x, y, w, h in teile:
            x0, y0 = max(0, x), max(0, y)
            x1, y1 = min(fb.width, x + w), min(fb.height, y + h)
            if x1 > x0 and y1 > y0:
                gut.append((x0, y0, x1 - x0, y1 - y0))
    if not gut or fb.sammle_kopie(vorlage, gut):
        return
    von, ziel, zeile = memoryview(vorlage), memoryview(fb.buf), fb.stride
    for x, y, w, h in gut:
        a, n = y * zeile + x * 4, w * 4
        for _ in range(h):
            ziel[a:a + n] = von[a:a + n]
            a += zeile


def karte(fb, teile, sicher=False):
    flaechen(fb, dunkel(fb), teile, sicher)


def _glyphe(bits):
    """Ein Zeichen (acht Bytes) als wenige Rechtecke (x, y, w, h): gleiche
    Laeufe untereinander werden zu einem."""
    fertig = _laeufe.get(bits)
    if fertig is None:
        offen, raus = {}, []
        for y in range(9):
            b = bits[y] if y < 8 else 0
            jetzt, x = set(), 0
            while x < 8:
                if b >> x & 1:
                    a = x
                    while x < 8 and b >> x & 1:
                        x += 1
                    jetzt.add((a, x - a))
                else:
                    x += 1
            for lauf in list(offen):
                if lauf not in jetzt:
                    y0 = offen.pop(lauf)
                    raus.append((lauf[0], y0, lauf[1], y - y0))
            for lauf in jetzt:
                offen.setdefault(lauf, y)
        fertig = _laeufe[bits] = tuple(raus)
    return fertig


def _rechtecke(bits, k, rand):
    """(Rand, Schrift) einer Zeile: Rechtecke in Bildpunkten, auf die Flaeche
    der Zeile beschnitten."""
    breit, hoch = len(bits) // 8 * 8 * k, 8 * k
    dunkel_, hell = [], []
    for i in range(len(bits) // 8):
        for x, y, w, h in _glyphe(bits[i * 8:i * 8 + 8]):
            x, y, w, h = (i * 8 + x) * k, y * k, w * k, h * k
            hell.append((x, y, w, h))
            if rand:
                x0, y0 = max(0, x - rand), max(0, y - rand)
                dunkel_.append((x0, y0, min(breit, x + w + rand) - x0,
                                min(hoch, y + h + rand) - y0))
    return dunkel_, hell


def _lesbar(fb, farbe):
    """(Schriftfarbe, Farbe des Randes). Das gedaempfte Grau von C_DIM ist
    fuer einen einfarbigen Grund gemacht, auf einem Bild geht es unter."""
    if sum(fb.glas_panel) > 384:
        return farbe, ((236, 238, 242) if sum(farbe) < 560 else (8, 10, 18))
    m = max(1, max(farbe))
    if m < 196:
        farbe = tuple(c * 196 // m for c in farbe)
    return farbe, (8, 10, 18)


def _vorbereiten(fb, s, k, farbe, auf_karte, glyphen):
    """Alles, was an einer Zeile nur vom Text und der Farbe abhaengt."""
    bits = glyphen(s)
    rand = 0 if auf_karte else max(1, min(4, k - 1))
    d, hell = _rechtecke(bits, k, rand)
    farbe, kontrast = _lesbar(fb, farbe)
    f, r = fb._farbwert(fb.px(farbe)), fb._farbwert(fb.px(kontrast))
    alle = [q + (r,) for q in d] + [q + (f,) for q in hell]
    zahlen = array.array("q", (0,) * 9)      # Platz fuer das Bild darunter
    for a, b, w, h, c in alle:
        zahlen.extend((3, a, b, w, h, c, 0, 0, 0))
    return zahlen, alle, len(bits) // 8 * 8 * k, 8 * k


def schrift(fb, x, y, s, k, farbe, auf_karte, glyphen):
    """Eine Zeile Text ohne Kasten.

    Jede Zeile entsteht einmal fuer sich in einem kleinen Streifen - das
    Bild darunter, dann Buchstabe fuer Buchstabe - und wird als fertiges
    Bild gemerkt. Steht dort beim naechsten Mal derselbe Text, kostet sie
    nur noch eine Kopie. Am MiSTer gemessen war das Zeichnen der
    Hauptseite als Liste ohne dieses Merken doppelt so teuer wie vorher."""
    merk = fb.__dict__.get("_glas_schrift")
    if merk is None or merk.passt != (id(fb.hintergrund), fb.glas_panel,
                                      fb.size, fb.stride):
        merk = fb._glas_schrift = _Merk(fb)
    ort = (x, y, s, k, farbe, auf_karte)
    bild = merk.streifen.get(ort)
    if bild is not None and fb.auftrag_ausfuehrer is not None:
        fb._auftrag(bild[0], bild[1])
        return
    key = ort[2:]
    fertig = merk.fertige.get(key)
    if fertig is None:
        if len(merk.fertige) > MERKEN:
            merk.fertige.clear()
        fertig = merk.fertige[key] = _vorbereiten(fb, s, k, farbe, auf_karte,
                                                  glyphen)
    zahlen, alle, breit, hoch = fertig
    vorlage, adr = merk.karte if auf_karte else merk.frei
    if (adr is not None and fb.auftrag_ausfuehrer is not None
            and x >= 0 and y >= 0
            and x + breit <= fb.width and y + hoch <= fb.height):
        ab, lang = y * fb.stride + x * 4, breit * 4
        zahlen[0:9] = array.array("q", (
            2, 0, 0, lang, hoch, adr + ab, fb.stride, fb.size - ab, 0))
        neu = bytearray(lang * hoch)
        # breit + 1 passt nicht in den Streifen: C plant dann nicht erst, was
        # wo oben liegt, sondern zeichnet der Reihe nach. Bei so vielen
        # kleinen Stuecken ist das Planen teurer als das Malen (am MiSTer
        # 1,1 gegen 0,33 ms je Zeile)
        if fb.auftrag_ausfuehrer(neu, lang, hoch, breit + 1, zahlen, None,
                                 ()):
            merk.belegt += len(neu)
            if merk.belegt > STREIFEN_MAX:
                merk.streifen.clear()
                merk.belegt = len(neu)
            bild = ((2, x, y, lang, hoch, fb.adresse_von(neu), lang,
                     len(neu), 0), neu)
            merk.streifen[ort] = bild
            fb._auftrag(*bild)
            return
    flaechen(fb, vorlage, ((x, y, breit, hoch),))
    _einzeln(fb, x, y, alle)


class _Merk(object):
    """Was an Schrift schon fertig ist, fuer genau dieses Hintergrundbild."""

    def __init__(self, fb):
        self.passt = (id(fb.hintergrund), fb.glas_panel, fb.size, fb.stride)
        self.fertige, self.streifen, self.belegt = {}, {}, 0
        frei, karte = fb.hintergrund, dunkel(fb)
        adr = fb.adresse_von or (lambda _v: None)
        gut = len(frei) == fb.size and len(karte) == fb.size
        self.frei = frei, adr(frei) if gut else None
        self.karte = karte, adr(karte) if gut else None


def _einzeln(fb, x, y, alle):
    """Ohne den Sammler: Rechteck fuer Rechteck, am Rand beschnitten."""
    fb.auftraege_raus()
    puffer, zeile = memoryview(fb.buf), fb.stride
    for a, b, w, h, c in alle:
        x0, y0 = max(0, x + a), max(0, y + b)
        x1, y1 = min(fb.width, x + a + w), min(fb.height, y + b + h)
        if x1 <= x0 or y1 <= y0:
            continue
        roh = c.to_bytes(4, "little", signed=c < 0) * (x1 - x0)
        ort = y0 * zeile + x0 * 4
        for _ in range(y1 - y0):
            puffer[ort:ort + len(roh)] = roh
            ort += zeile
