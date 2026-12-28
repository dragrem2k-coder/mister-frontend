#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueft, dass der Rechenkern des PC-Werkzeugs bitgenau dasselbe
liefert wie fe/art.py (Build 145).

WARUM DIESER TEST DER WICHTIGSTE DES PAKETS IST

pc_tools/dragend_kern.py enthaelt Kopien von zielmass(),
_verkleinern_flaechenmittel() und _hochskalieren(). Kopien laufen
auseinander - das ist keine Frage des Ob, sondern des Wann. Und hier
faellt es nicht auf: der PC legt Miniaturen ab, die anders aussehen als
die des MiSTer, aber beide fuer sich sehen richtig aus. Man haette
zweierlei Bilder im selben Zwischenspeicher, und niemand haette einen
Anhaltspunkt.

Deshalb wird hier mit Zufallsgroessen und Zufallsbildern gegen das
Original verglichen - Byte fuer Byte, nicht "sieht aehnlich aus".

Geprueft wird ausserdem das Dateiformat: Kennung, Masse, gepackter
Inhalt, und die Acht-Byte-Marke fuer "das Original passt schon".

Ausfuehren:
    python3 tools/test_pc_kern.py
"""
import os
import sys
import random
import struct
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_WURZEL = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_WURZEL, "frontend"))
sys.path.insert(0, os.path.join(_WURZEL, "pc_tools"))

import fe.art as ART                                        # noqa: E402
import dragend_kern as KERN                                 # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(label)


# ---------------------------------------------------------------------------
print("Test 1: die Verfahrensnummer stimmt ueberein")
# ---------------------------------------------------------------------------
check("THUMB_ALGO_VERSION identisch",
      KERN.THUMB_ALGO_VERSION == ART.THUMB_ALGO_VERSION,
      "PC %r / Frontend %r" % (KERN.THUMB_ALGO_VERSION,
                               ART.THUMB_ALGO_VERSION))

# ---------------------------------------------------------------------------
print("Test 2: zielmass() - 200 Zufallsfaelle")
# ---------------------------------------------------------------------------
random.seed(20260918)
abw = []
for _ in range(200):
    nw = random.randint(1, 2000)
    nh = random.randint(1, 2000)
    mw = random.randint(1, 900)
    mh = random.randint(1, 900)
    if ART.zielmass(nw, nh, mw, mh) != KERN.zielmass(nw, nh, mw, mh):
        abw.append((nw, nh, mw, mh))
check("alle 200 Faelle gleich", not abw, str(abw[:3]))

# ---------------------------------------------------------------------------
print("Test 3: Verkleinern - 40 Zufallsbilder, Byte fuer Byte")
# ---------------------------------------------------------------------------
abw = []
for nr in range(40):
    w = random.randint(8, 240)
    h = random.randint(8, 240)
    # Beide Wege abdecken: schwache Verkleinerung (der schnelle Weg mit
    # hoechstens zwei Quellspalten) und starke (der allgemeine Weg).
    if nr % 2:
        tw = max(1, int(w / random.uniform(1.1, 2.9)))
        th = max(1, int(h / random.uniform(1.1, 2.9)))
    else:
        tw = max(1, int(w / random.uniform(3.1, 9.0)))
        th = max(1, int(h / random.uniform(3.1, 9.0)))
    pix = bytes(random.getrandbits(8) for _ in range(w * h * 4))
    a = ART._verkleinern_flaechenmittel(pix, w, h, tw, th)
    b = KERN.verkleinern_flaechenmittel(pix, w, h, tw, th)
    if a != b:
        unterschiede = sum(1 for x, y in zip(a or b"", b or b"") if x != y)
        abw.append("%dx%d->%dx%d (%d Bytes)"
                   % (w, h, tw, th, unterschiede))
check("alle 40 Bilder bitgenau gleich", not abw, "; ".join(abw[:3]))

# ---------------------------------------------------------------------------
print("Test 3b: scharf verkleinern (Build 390) - 30 Zufallsbilder")
# ---------------------------------------------------------------------------
abw = []
for nr in range(30):
    w = random.randint(3, 240)
    h = random.randint(3, 240)
    tw = random.randint(1, w)
    th = random.randint(1, h)
    pix = bytes(random.getrandbits(8) for _ in range(w * h * 4))
    a = ART._verkleinern_nearest_py(pix, w, h, tw, th)
    a2 = ART._verkleinern_nearest(pix, w, h, tw, th)
    b = KERN.verkleinern_nearest(pix, w, h, tw, th)
    if not (a == b == bytes(a2)):
        abw.append("%dx%d->%dx%d" % (w, h, tw, th))
check("alle 30 Bilder bitgenau gleich (auch gegen die C-Fassung)", not abw,
      "; ".join(abw[:3]))
pix = bytes(random.getrandbits(8) for _ in range(90 * 120 * 4))
roh = KERN.miniatur_bauen(90, 120, pix, 40, 40, scharf=True)
tw, th = ART.zielmass(90, 120, 40, 40)
check("miniatur_bauen(scharf=True) nimmt das scharfe Verfahren",
      zlib.decompress(roh[8:]) == ART._verkleinern_nearest_py(
          pix, 90, 120, tw, th)
      and zlib.decompress(KERN.miniatur_bauen(90, 120, pix, 40, 40)[8:])
      == ART._verkleinern_flaechenmittel(pix, 90, 120, tw, th))

import dragend_miniaturen as PROG                          # noqa: E402
import io as _io                                            # noqa: E402
from PIL import Image as _Image, ImageChops as _Chops         # noqa: E402
_b = _io.BytesIO()
_Image.frombytes("RGB", (90, 120), bytes(random.getrandbits(8)
                                         for _ in range(90 * 120 * 3))
                 ).save(_b, "PNG")
_w, _h, _pix = KERN.bild_lesen(_b.getvalue())
_k = [{"k": "a" * 24, "b": 40, "h": 40}]
_tw, _th = ART.zielmass(90, 120, 40, 40)
check("Programm: rechnen() nimmt 'scharf' aus dem Auftrag",
      zlib.decompress(PROG.rechnen((_b.getvalue(), _k, True))[0][1][8:])
      == ART._verkleinern_nearest_py(_pix, 90, 120, _tw, _th)
      and zlib.decompress(PROG.rechnen((_b.getvalue(), _k))[0][1][8:])
      == ART._verkleinern_flaechenmittel(_pix, 90, 120, _tw, _th))
_q = open(PROG.__file__, encoding="utf-8").read()
check("Programm: liest 'scharf' aus dem Auftrag und gibt es weiter",
      'self.scharf = bool(daten.get("scharf"))' in _q
      and _q.count("self.scharf)") == 2)

# ---------------------------------------------------------------------------
print("Test 3c: PNG mit beschaedigtem Beiwerk (Dragend PC 1.8)")
# ---------------------------------------------------------------------------
# NUTZER: zwei von 900 Covern zaehlten als Fehler. Das Farbprofil hatte eine
# falsche Pruefsumme, das Bild war heil, und Pillow lehnte die Datei ab.


def _stueck(art, inhalt, heil=True):
    crc = zlib.crc32(art + inhalt) ^ (0 if heil else 1)
    return struct.pack(">I", len(inhalt)) + art + inhalt + struct.pack(
        ">I", crc)


def _oeffnet(daten):
    try:
        return KERN.bild_lesen(daten)
    except Exception:                                    # noqa: BLE001
        return None


def _pillow(daten):
    try:
        _Image.open(_io.BytesIO(daten)).load()
        return True
    except Exception:                                    # noqa: BLE001
        return False


_heil = _b.getvalue()
_nach_ihdr = 8 + 25                         # Kennung und IHDR
_profil = b"icc\0\0" + zlib.compress(b"x" * 300)
_kaputt = (_heil[:_nach_ihdr] + _stueck(b"iCCP", _profil, False)
           + _heil[_nach_ihdr:])
check("Vorbedingung: Pillow lehnt das beschaedigte Farbprofil ab",
      _pillow(_heil) and not _pillow(_kaputt))
check("Farbprofil beschaedigt: dieselben Bildpunkte wie ohne",
      _oeffnet(_kaputt) == (_w, _h, _pix))
_text = (_heil[:_nach_ihdr]
         + _stueck(b"zTXt", b"t\0\0" + zlib.compress(b"y" * (3 << 20)))
         + _heil[_nach_ihdr:])
check("riesiger Textblock: dieselben Bildpunkte",
      not _pillow(_text) and _oeffnet(_text) == (_w, _h, _pix))
_pal = _Image.new("P", (20, 10), 1)
_pal.putpalette([9, 8, 7, 200, 100, 50] + [0] * 762)
_pb = _io.BytesIO()
_pal.save(_pb, "PNG", transparency=1)
_pb = _pb.getvalue()
_pal_kaputt = (_pb[:_nach_ihdr] + _stueck(b"iCCP", _profil, False)
               + _pb[_nach_ihdr:])
check("Farbtabelle und Durchsichtigkeit bleiben erhalten",
      _oeffnet(_pal_kaputt) == _oeffnet(_pb)
      and _oeffnet(_pb)[2][:4] == bytes((50, 100, 200, 0)))
_i = _kaputt.index(b"IDAT") + 40
_idat = _kaputt[:_i] + bytes((_kaputt[_i] ^ 255,)) + _kaputt[_i + 1:]
check("Bilddaten beschaedigt: bleibt ein Fehler", _oeffnet(_idat) is None)
check("mitten im Bild abgebrochen: bleibt ein Fehler",
      _oeffnet(_kaputt[:len(_kaputt) // 2]) is None
      and KERN.png_ohne_beiwerk(_kaputt[:len(_kaputt) // 2]) is None)
check("kein Bild: bleibt ein Fehler, auch leer",
      _oeffnet(b"kein Bild") is None and _oeffnet(b"") is None
      and KERN.png_ohne_beiwerk(b"\xff\xd8\xff" + _heil[3:]) is None)
check("Programm: alle Kaesten eines solchen Covers werden gerechnet",
      KERN.eintrag_rechnen((_kaputt, _k, False))
      == KERN.eintrag_rechnen((_heil, _k, False)))
_auf = []
_echt = KERN.png_ohne_beiwerk
KERN.png_ohne_beiwerk = lambda d: _auf.append(1) or _echt(d)
_oeffnet(_heil)
check("heile Bilder gehen den Weg wie bisher", not _auf)
KERN.png_ohne_beiwerk = _echt

# ---------------------------------------------------------------------------
print("Test 4: Vergroessern - 20 Zufallsbilder, Byte fuer Byte")
# ---------------------------------------------------------------------------
abw = []
for _ in range(20):
    w = random.randint(4, 60)
    h = random.randint(4, 60)
    scale = random.randint(2, 6)
    pix = bytes(random.getrandbits(8) for _ in range(w * h * 4))
    aw, ah, a = ART._hochskalieren(pix, w, h, scale)
    bw_, bh_, b = KERN.hochskalieren(pix, w, h, scale)
    if (aw, ah) != (bw_, bh_) or bytes(a) != bytes(b):
        abw.append("%dx%d x%d" % (w, h, scale))
check("alle 20 Bilder bitgenau gleich", not abw, "; ".join(abw[:3]))

# ---------------------------------------------------------------------------
print("Test 5: Dateiformat")
# ---------------------------------------------------------------------------
pix = bytes(random.getrandbits(8) for _ in range(6 * 5 * 4))
roh = KERN.art_bytes(6, 5, pix)
check("Kennung ART1", roh[:4] == b"ART1", repr(roh[:4]))
tw, th = struct.unpack("<HH", roh[4:8])
check("Masse im Kopf", (tw, th) == (6, 5), "%dx%d" % (tw, th))
check("Inhalt entpackt sich zurueck", zlib.decompress(roh[8:]) == pix)

marke = KERN.MARKE_ORIGINAL_PASST
check("Marke ist acht Byte lang", len(marke) == 8, str(len(marke)))
check("Marke traegt die Kennung ARTO", marke[:4] == ART._MARKE,
      repr(marke[:4]))
check("Marke hat Masse 0x0", struct.unpack("<HH", marke[4:]) == (0, 0))

# ---------------------------------------------------------------------------
print("Test 6: Ablageort im Zwischenspeicher")
# ---------------------------------------------------------------------------
schluessel = ART._thumb_cache_key("/media/fat/frontend/art_hd/SNES/x.png",
                                  360, 420)
ART.thumb_cache_modus_setzen(True)
# Build 392: der Pfad gilt AUF DEM MISTER (Linux, "/"). fe/art.py baut ihn
# mit os.path.join - laeuft diese Pruefung unter Windows (GitHub baut dort
# Dragend PC), kaemen "\" heraus. Verglichen wird deshalb in "/"-Form;
# unter Linux aendert das nichts.
erwartet = ART._thumb_cache_path(schluessel).replace(os.sep, "/")
bekommen = KERN.cache_pfad(ART.THUMB_CACHE_BASE, True, schluessel)
check("HD-Pfad identisch", erwartet == bekommen,
      "" if erwartet == bekommen else "%s gegen %s" % (erwartet, bekommen))
ART.thumb_cache_modus_setzen(False)
erwartet = ART._thumb_cache_path(schluessel).replace(os.sep, "/")
bekommen = KERN.cache_pfad(ART.THUMB_CACHE_BASE, False, schluessel)
check("SD-Pfad identisch", erwartet == bekommen,
      "" if erwartet == bekommen else "%s gegen %s" % (erwartet, bekommen))
ART.thumb_cache_modus_setzen(True)

# ---------------------------------------------------------------------------
print("Test 6b: grosse Miniaturen als JPEG, wie der MiSTer (1.8)")
# ---------------------------------------------------------------------------
check("Schwelle und Guete wie in fe/art.py",
      (KERN.JPEG_AB_BYTES, KERN.JPEG_GUETE)
      == (ART.THUMB_JPEG_AB_BYTES, ART.THUMB_JPEG_GUETE)
      and ART.THUMB_PACKSTUFE == 1)
_rnd = random.Random(18)
# ein "Foto": weiche Verlaeufe mit etwas Korn, blau und rot verschieden
_F = (300, 400)
_foto = bytearray()
for _y in range(_F[1]):
    for _x in range(_F[0]):
        _foto += bytes((40 + _x // 3 + _rnd.randrange(6),
                        60 + _y // 4 + _rnd.randrange(6),
                        200 - _x // 4 + _rnd.randrange(6), 255))
_foto = bytes(_foto)
_alt = KERN.miniatur_packen(_F[0], _F[1], _foto)
_neu = KERN.miniatur_packen(_F[0], _F[1], _foto, True)
check("ohne jpeg=True bleibt alles wie bisher",
      _alt == KERN.art_bytes(_F[0], _F[1], _foto))
check("Foto: JPG1 mit denselben Massen, hoechstens halb so gross",
      _neu[:8] == b"JPG1" + struct.pack("<HH", *_F)
      and len(_neu) * 2 <= len(zlib.compress(_foto, 1)),
      "%d gegen %d KB" % (len(_neu) // 1024, len(_alt) // 1024))
_im = _Image.open(_io.BytesIO(_neu[8:]))
_zur = _im.convert("RGB").tobytes("raw", "BGR")
_soll = bytes(b for i, b in enumerate(_foto) if i % 4 != 3)
_fehler = [abs(a - b) for a, b in zip(_zur, _soll)]
check("Farben und Reihenfolge stimmen (Blau zuerst), kaum Verlust",
      _im.size == _F and max(_fehler) <= 14
      and sum(_fehler) / len(_fehler) < 1.5,
      "groesster %d, Schnitt %.2f" % (max(_fehler),
                                      sum(_fehler) / len(_fehler)))
check("Farbe nicht verkleinert gespeichert (4:4:4), kein Progressiv",
      [x[1:3] for x in _im.layer] == [(1, 1)] * 3
      and not _im.info.get("progressive"))
_leer = bytearray(_foto)
_leer[3::4] = bytes(len(_foto) // 4)
check("viertes Byte 0 wie nach jedem Verkleinern: trotzdem JPEG",
      KERN.miniatur_packen(_F[0], _F[1], _leer, True)[8:] == _neu[8:])
_klein = _foto[:300 * 40 * 4]
check("kleine Miniatur: bleibt verlustfrei",
      len(zlib.compress(_klein, 1)) < KERN.JPEG_AB_BYTES
      and KERN.miniatur_packen(300, 40, _klein, True)[:4] == b"ART1")
_rausch = bytes(255 if i % 4 == 3 else _rnd.getrandbits(8)
                for i in range(200 * 200 * 4))
check("Rauschen, JPEG spart nichts: bleibt verlustfrei",
      KERN.miniatur_packen(200, 200, _rausch, True)[:4] == b"ART1")
_p2 = _io.BytesIO()
# weiche Verlaeufe mit feinem Korn, wie ein Foto
_v = _Image.linear_gradient("L")
_Image.merge("RGB", [_Chops.add(x.resize(_F), _Image.effect_noise(_F, 2),
                                1, -128)
                     for x in (_v, _v.rotate(90),
                               _Image.radial_gradient("L"))]).save(
    _p2, "PNG")
_k2 = [{"k": "a", "b": 280, "h": 380}, {"k": "b", "b": 700, "h": 900},
       {"k": "c", "b": 300, "h": 400}]
check("eintrag_rechnen: verkleinert und vergroessert als JPEG, Marke bleibt",
      [i[:4] for _, i in KERN.eintrag_rechnen(
          (_p2.getvalue(), _k2, False, True))] == [b"JPG1", b"JPG1", b"ARTO"]
      and [i[:4] for _, i in KERN.eintrag_rechnen(
          (_p2.getvalue(), _k2, False))] == [b"ART1", b"ART1", b"ARTO"])

# Der MiSTer sagt erst ab Build 476, dass er JPEG annimmt
import dragend_pc_arbeit as _ARB                            # noqa: E402


class _Stelle(object):
    def __init__(self, jpeg=None):
        self.ab = []
        self.st = {"da": True, "passt": True, "cover": 1, "scharf": False}
        if jpeg is not None:
            self.st["jpeg"] = jpeg

    def miniaturen(self):
        return self.st

    def teil(self, von, anzahl, pfade=False):
        return [{"i": 0, "name": "x", "k": _k2[:1]}]

    def quelle(self, i):
        return _p2.getvalue()

    def miniatur_ablegen(self, i, k, daten):
        self.ab.append(bytes(daten[:4]))
        return "neu"

    def miniaturen_ende(self, neu):
        pass


def _laufen(stelle):
    lauf = _ARB.MiniaturLauf(stelle, prozesse=0, faeden=1)
    lauf._lauf()
    return stelle.ab


check("JPEG nur, wenn die Gegenstelle es annimmt",
      _laufen(_Stelle(True)) == [b"JPG1"]
      and _laufen(_Stelle(False)) == [b"ART1"]
      and _laufen(_Stelle()) == [b"ART1"])

# ---------------------------------------------------------------------------
print("Test 7: miniatur_bauen() trifft dieselben Entscheidungen")
# ---------------------------------------------------------------------------
# a) Original passt exakt -> Marke
w, h = 100, 120
pix = bytes(random.getrandbits(8) for _ in range(w * h * 4))
check("passendes Original ergibt die Marke",
      KERN.miniatur_bauen(w, h, pix, 150, 150) == KERN.MARKE_ORIGINAL_PASST)

# b) Original klein genug fuer ganzzahliges Vergroessern
erg = KERN.miniatur_bauen(w, h, pix, 300, 300)
sw, sh = struct.unpack("<HH", erg[4:8])
scale = max(1, min(300 // w, 300 // h, 10))
check("Vergroessern nimmt denselben Faktor",
      (sw, sh) == (w * scale, h * scale),
      "%dx%d bei Faktor %d" % (sw, sh, scale))

# c) Original zu gross -> Verkleinern auf zielmass()
erg = KERN.miniatur_bauen(w, h, pix, 40, 40)
sw, sh = struct.unpack("<HH", erg[4:8])
check("Verkleinern trifft zielmass()",
      (sw, sh) == ART.zielmass(w, h, 40, 40),
      "%dx%d gegen %s" % (sw, sh, ART.zielmass(w, h, 40, 40)))
check("Inhalt entspricht der Flaechenmittelung",
      zlib.decompress(erg[8:])
      == ART._verkleinern_flaechenmittel(pix, w, h, sw, sh))

# ---------------------------------------------------------------------------
print("Test 8: Packstufen sind untereinander vertraeglich (Build 154)")
# ---------------------------------------------------------------------------
# Das Frontend schreibt seit Build 154 mit Stufe 1, das PC-Werkzeug
# weiterhin mit 6. Beide Dateien muessen von beiden Seiten lesbar sein -
# sonst waere der Zwischenspeicher zwischen MiSTer und PC gespalten.
pix = bytes(random.getrandbits(8) for _ in range(20 * 15 * 4))
vom_pc = KERN.art_bytes(20, 15, pix)
vom_mister = b"ART1" + struct.pack("<HH", 20, 15) + zlib.compress(pix, 1)
check("PC-Datei entpackt sich zu denselben Bildpunkten",
      zlib.decompress(vom_pc[8:]) == pix)
check("MiSTer-Datei entpackt sich zu denselben Bildpunkten",
      zlib.decompress(vom_mister[8:]) == pix)
check("Kopf ist in beiden gleich", vom_pc[:8] == vom_mister[:8])
check("nur die Packung unterscheidet sich", vom_pc[8:] != vom_mister[8:])

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
