#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Gleich grosse Kacheln und freigestellte Geraetefotos fuer die Hauptseite
(Build 499).

NUTZER: "ausserdem muessen wir unbedingt mal die kacheln alle gleich gross
machen gleiche hintergrund farbe ect.", dazu sein Vorschlag "oder wir nehmen
rechtecke".

sysart/eckig/ ist ein eigener Ordner: Die Installer lassen in sysart/ liegen,
was schon da ist, neue Bilder unter altem Namen kaemen auf vorhandenen Karten
also nie an. Einen neuen Unterordner darin bringt auch der alte Installer mit,
der beim Update auf diesen Build noch laeuft. Erzeugt wird er am PC mit
PC-Tools/sysart_quadrat.py. Fehlt er, sieht die Hauptseite aus wie frueher.

  groessen.json   wie gross jedes Abzeichen in jedem frueheren Build war. Hat
                  eines in sysart/ eine andere Groesse, hat es jemand selbst
                  hineingelegt, und seins wird weiter gezeigt.
  umrisse.bin     wo in den Geraetefotos das Geraet ist.

Abschalten (runde Abzeichen wie vor Build 499): leere Datei
/media/fat/frontend/abzeichen_rund.
"""
import array
import json
import os
import struct
import zlib

BASIS = "/media/fat/frontend/sysart/eckig"
AUS = "/media/fat/frontend/abzeichen_rund"
BEIGE = (224, 200, 150)
RAND = (150, 124, 80)
WERT = 72               # ein Zeichenauftrag: neun Zahlen zu acht Byte

_umrisse = {}
_teile = {}
_lage = {}


def namen(sysart):
    """Fuer welche Kategorien gibt es eine Kachel, die gezeigt werden darf?"""
    if os.path.exists(AUS):
        return frozenset()
    try:
        da = {n[:-4] for n in os.listdir(BASIS) if n.endswith(".art")}
        with open(os.path.join(BASIS, "groessen.json"), encoding="utf-8") as f:
            unsere = json.load(f)
    except (OSError, ValueError):
        return frozenset()
    for name in list(da):
        try:
            g = os.path.getsize(os.path.join(sysart, name + ".art"))
        except OSError:
            continue
        if g not in unsere.get(name, ()):
            da.discard(name)
    return frozenset(da)


def _umriss(name):
    """(Dateigroesse, Breite, Hoehe, Laeufe als Bytes) eines Fotos."""
    ort = os.path.join(BASIS, "umrisse.bin")
    if ort not in _umrisse:
        alle = _umrisse[ort] = {}
        try:
            with open(ort, "rb") as f:
                d = zlib.decompress(f.read())
            i = 0
            while i < len(d):
                n = d[i]
                wer = d[i + 1:i + 1 + n].decode()
                groesse, b, h, lang = struct.unpack_from("<IHHI", d, i + 1 + n)
                i += 13 + n
                alle[wer] = groesse, b, h, d[i:i + lang]
                i += lang
        except (OSError, ValueError, struct.error, zlib.error, IndexError):
            alle.clear()
    return _umrisse[ort].get(name)


def foto_teile(pfad, b, h):
    """Die Rechtecke (x, y, b, h), aus denen das Geraet in einem auf b x h
    verkleinerten Foto besteht. None: unbekannt, also das ganze Bild."""
    key = pfad, b, h
    if key in _teile:
        return _teile[key]
    raus = None
    u = _umriss(os.path.basename(pfad)[:-4])
    try:
        if u and os.path.getsize(pfad) == u[0]:
            raus = _skaliert(u, b, h)
    except OSError:
        pass
    _platz()
    _teile[key] = raus
    return raus


def _platz():
    if len(_teile) > 600:
        _teile.clear()
        _lage.clear()


def _skaliert(u, b, h):
    _g, ub, uh, d = u
    zeilen, i = [], 0
    for _ in range(uh):
        n = d[i]
        zeilen.append(struct.unpack_from("<%dH" % (2 * n), d, i + 1))
        i += 1 + 4 * n
    # Gleiche Zeilen untereinander werden ein Rechteck
    raus, vorher, seit = [], None, 0
    for y in range(h + 1):
        z = zeilen[y * uh // h] if y < h else None
        if z == vorher and y < h:
            continue
        for k in range(0, len(vorher or ()), 2):
            x0 = -(-vorher[k] * b // ub)
            x1 = vorher[k + 1] * b // ub
            if x1 > x0:
                raus.append((x0, seit, x1 - x0, y - seit))
        vorher, seit = z, y
    return tuple(raus)


def runde_teile(fb, b, h, rand, radius):
    """Ein Rechteck mit runden Ecken, rand Punkte schmaler als b x h."""
    key = "rund", b, h, rand, radius
    raus = _teile.get(key)
    if raus is None:
        ein = fb._rounded_indents(radius) if radius > 0 else ()
        innen = b - 2 * rand
        raus = [(rand, rand + radius, innen, h - 2 * (rand + radius))]
        for j, e in enumerate(ein[:radius]):
            raus.append((rand + e, rand + j, innen - 2 * e, 1))
            raus.append((rand + e, h - rand - 1 - j, innen - 2 * e, 1))
        _platz()
        raus = _teile[key] = tuple(raus)
    return raus


def malen(fb, x, y, b, h, pix, teile):
    """Nur diese Teile eines Bildes zeichnen. False: nicht gemalt."""
    if (x < 0 or y < 0 or x + b > fb.width or y + h > fb.height
            or len(pix) < b * h * 4):
        return False
    if not teile:
        return True
    adr = (fb.adresse_von(pix) if fb.auftrag_ausfuehrer is not None
           and fb.zeilen_kopierer is not None else None)
    if adr is None:
        von, ziel = memoryview(pix), memoryview(fb.buf)
        for tx, ty, tb, th in teile:
            a, o, n = (ty * b + tx) * 4, (y + ty) * fb.stride + (x + tx) * 4, \
                tb * 4
            for _ in range(th):
                ziel[o:o + n] = von[a:a + n]
                a += b * 4
                o += fb.stride
        return True
    # Die Teile selbst als Schluessel waeren teuer (hunderte Zahlen je
    # Nachschlagen), sie liegen aber alle in _teile und bleiben dort
    ort = x, y, b, adr, len(pix), id(teile)
    werte = _lage.get(ort)
    if werte is not None:
        fb._auftrag(werte[0], pix)
        return True
    key = "zahl", b, len(pix), id(teile)
    fertig = _teile.get(key)
    if fertig is None:
        zahlen, muster = array.array("q"), array.array("q")
        for tx, ty, tb, th in teile:
            ab = (ty * b + tx) * 4
            zahlen.extend((2, tx, ty, tb * 4, th, ab, b * 4, len(pix) - ab, 0))
            muster.extend((1, 0, 0, 0, 0, 0, 0, 0, 0))
        fertig = _teile[key] = (int.from_bytes(zahlen.tobytes(), "little"),
                                int.from_bytes(muster.tobytes(), "little"),
                                len(zahlen) * 8, teile)
    # Alle Auftraege auf einmal verschieben, siehe fe/glas.py
    zahl = fertig[0] + (x << 64 | y << 128 | adr << 320) * fertig[1]
    werte = array.array("q")
    werte.frombytes(zahl.to_bytes(fertig[2], "little"))
    if len(_lage) > 250:
        _lage.clear()
    _lage[ort] = werte, teile        # haelt teile fest, sonst gilt id() nicht
    fb._auftrag(werte, pix)
    return True


def kachel(fb, x, y, b, h, bild, s, wachs=0):
    """Eine beige Kachel, darauf das Abzeichen (b, h, Pixel) oder nichts.
    wachs: so viel groesser ringsum, fuer die markierte."""
    t = max(1, s - 1)
    r = max(2, b // 14)
    gx, gy, gb, gh = x - wachs, y - wachs, b + 2 * wachs, h + 2 * wachs
    fb.rect_rounded(gx, gy, gb, gh, RAND, r)
    passt = bild and not wachs and bild[:2] == (b, h)
    if not passt:
        fb.rect_rounded(gx + t, gy + t, gb - 2 * t, gh - 2 * t, BEIGE, r - t)
        if bild:
            ab, ah, pix = bild
            bx, by = x + (b - ab) // 2, y + (h - ah) // 2
            rand = max(0, t - wachs)
            malen(fb, bx, by, ab, ah, pix, runde_teile(
                fb, ab, ah, rand, 0 if wachs else max(1, r - t)))
        return
    malen(fb, x, y, b, h, bild[2], runde_teile(fb, b, h, t, max(1, r - t)))
