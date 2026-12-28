#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Miniaturen als JPEG uebers Netz (Build 476, Dragend PC 1.8).

NUTZER: "ja, auch uebers Netz als JPEG in Build 476". Auf die SD-Karte
schreibt Dragend PC 1.8 grosse Miniaturen als JPG1, wie der MiSTer selbst.
Uebers Netz nahm die Verwaltung bis Build 475 nur ART1 an.

GEPRUEFT WIRD:
  1. stand() sagt, ob das Geraet JPEG lesen kann.
  2. ablegen(): richtiges JPG1 angenommen und vom Frontend gelesen, alles
     Falsche abgelehnt, ART1 und die Marke gehen weiter.
  3. Der echte Server mit dem echten Klienten und Lauf von Dragend PC:
     gegen 476 JPEG, gegen eine Fassung ohne die Angabe ART1.
  4. Ohne JPEG-Bibliothek: nicht angeboten, nicht angenommen.

Fehlt auf dem Rechner libturbojpeg (am PC), liest Pillow an ihrer Stelle.

Ausfuehren:
    python3 tools/test_miniaturen_jpeg_476.py
"""
import io
import json
import os
import shutil
import struct
import sys
import tempfile
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_WURZEL = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
sys.path.insert(0, os.path.join(_WURZEL, "pc_tools"))

import _harness as H                                     # noqa: E402
import dragend_kern as KERN                              # noqa: E402
import dragend_pc_arbeit as ARB                          # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.bildlib as BL                                  # noqa: E402
import fe.systems as SY                                  # noqa: E402
import fe.verwaltung as VW                               # noqa: E402
ART = sys.modules["fe.art"]
from PIL import Image, ImageChops                        # noqa: E402

fails = []
GERUFEN = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra and not cond else ""))
    if not cond:
        fails.append(label)


def pillow_lesen(data, ziel_b=0, ziel_h=0):
    """Wie bildlib.decode_jpeg(): None bei jedem Fehler."""
    try:
        with Image.open(io.BytesIO(data)) as b:
            if b.format != "JPEG":
                return None
            r, g, bl = b.convert("RGB").split()
            voll = Image.new("L", b.size, 255)
            return b.size + (Image.merge("RGBA", (bl, g, r, voll)).tobytes(),)
    except Exception:                                    # noqa: BLE001
        return None


def foto(b, h):
    v = Image.linear_gradient("L")
    return Image.merge("RGB", [ImageChops.add(
        x.resize((b, h)), Image.effect_noise((b, h), 2), 1, -128)
        for x in (v, v.rotate(90), Image.radial_gradient("L"))])


def nah(a, b):
    """Farben gleich bis auf den JPEG-Verlust (viertes Byte: Fuellung)."""
    if len(a) != len(b):
        return False
    d = [abs(x - y) for i in range(3) for x, y in zip(a[i::4], b[i::4])]
    return max(d) <= 20 and sum(d) / len(d) < 2


ECHT = BL.verfuegbar()
if not ECHT:
    BL.verfuegbar = lambda: True
    BL.decode_jpeg = pillow_lesen
print("JPEG liest: %s" % ("libturbojpeg" if ECHT else "Pillow"))

TMP = tempfile.mkdtemp(prefix="mini_jpeg_")
_alt = ART.THUMB_CACHE_BASE
try:
    ART.THUMB_CACHE_BASE = os.path.join(TMP, "thumb_cache")
    ART.thumb_cache_modus_setzen(False)
    ART.thumb_cache_modus_setzen(True)
    fm.THUMB_CACHE_BASE = ART.THUMB_CACHE_BASE
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=1)
    fe.AUFTRAG_DATEI = os.path.join(TMP, "miniatur_auftrag.json")
    KAESTEN = [(360, 420), (137, 183), (600, 700)]
    P = [os.path.join(TMP, "Grüße %d (Europe).png" % i) for i in range(4)]
    for p in P:
        foto(600, 700).save(p)
    fe._prewarm_auftrag_schreiben([(p, KAESTEN) for p in P], [])
    with open(fe.AUFTRAG_DATEI, encoding="utf-8") as f:
        AUF = json.load(f)
    M = VW.MiniaturAuftrag(fe.AUFTRAG_DATEI)

    print("Test 1: die Angabe im Stand")
    check("stand() nennt jpeg", M.stand().get("jpeg") is True, M.stand())
    check("ohne Auftrag wie bisher", VW.MiniaturAuftrag(
        os.path.join(TMP, "x.json")).stand() == {"da": False})

    print("\nTest 2: ablegen()")

    def rechnen(c, jpeg):
        with open(P[c], "rb") as d:
            return dict(KERN.eintrag_rechnen(
                (d.read(), AUF["cover"][c]["k"], AUF["scharf"], jpeg)))

    K = [k["k"] for k in AUF["cover"][0]["k"]]
    jpg, art = rechnen(0, True), rechnen(0, False)
    gut = jpg[K[0]]
    check("Vorbedingung: JPG1, JPG1 und Marke", [
        jpg[k][:4] for k in K] == [b"JPG1", b"JPG1", b"ARTO"],
        [jpg[k][:4] for k in K])
    B, HO = struct.unpack("<HH", gut[4:8])

    def als_jpg(b, h, kopf=None, **kw):
        a = io.BytesIO()
        foto(b, h).save(a, "JPEG", quality=97, subsampling=0, **kw)
        return b"JPG1" + struct.pack("<HH", *(kopf or (b, h))) + a.getvalue()

    def abgelehnt(daten, k=K[0], c=0):
        try:
            M.ablegen(c, k, daten)
        except ValueError as e:
            return str(e)
        return None

    _lesen = BL.decode_jpeg

    def mitschreiben(data, *a):
        GERUFEN.append(len(data))
        return _lesen(data, *a)

    BL.decode_jpeg = mitschreiben
    mist = bytearray(gut)
    mist[8 + 2:8 + 400] = bytes(398)
    a = io.BytesIO()
    foto(B, HO).save(a, "PNG")
    for name, daten in (
            ("anderer Kopf", als_jpg(B - 1, HO)),
            ("Kopf richtig, JPEG kleiner", als_jpg(B - 1, HO, (B, HO))),
            ("Kopf richtig, JPEG riesig", als_jpg(3000, 2000, (B, HO))),
            ("abgeschnitten", gut[:len(gut) // 2]),
            ("Ende fehlt", gut[:-2]),
            ("nur der Kopf", gut[:8]),
            ("ein PNG", gut[:8] + a.getvalue()),
            ("ein PNG mit JPEG-Ende", gut[:8] + a.getvalue() + b"\xff\xd9"),
            ("Text", gut[:8] + b"Hallo" * 20)):
        GERUFEN[:] = []
        grund = abgelehnt(daten)
        check("abgelehnt, ohne auszupacken: " + name,
              grund is not None and not GERUFEN, (grund, GERUFEN))
    check("abgelehnt: Tabellen zerstoert", abgelehnt(bytes(mist)))
    i = gut.index(b"\xff\xda")
    ohne = gut[:i + 14] + b"\xff\xd9"
    BL.decode_jpeg = lambda *_: None
    check("abgelehnt: Die Bibliothek kann es nicht auspacken",
          abgelehnt(gut) == "JPEG kaputt")
    BL.decode_jpeg = lambda *_: (B, HO - 1, b"")
    check("abgelehnt: Die Bibliothek sieht andere Masse", abgelehnt(gut))
    BL.decode_jpeg = _lesen
    if ECHT:
        check("abgelehnt: ohne Bilddaten", abgelehnt(ohne))
    check("abgelehnt: JPEG, wo die Marke hingehoert",
          abgelehnt(gut, K[2]) is not None)
    check("abgelehnt: Schluessel eines anderen Covers",
          abgelehnt(gut, K[0], 1) is not None)
    check("nichts davon liegt da", not any(
        f_.endswith(".art") for _w, _d, fs in os.walk(ART.THUMB_CACHE_BASE)
        for f_ in fs))
    check("richtig: 'neu', dann 'da'", M.ablegen(0, K[0], gut) == "neu"
          and M.ablegen(0, K[0], gut) == "da")
    check("ART1 und Marke wie bisher",
          M.ablegen(0, K[1], art[K[1]]) == "neu"
          and M.ablegen(0, K[2], art[K[2]]) == "neu")
    ziel = os.path.join(ART.THUMB_CACHE_DIR, K[0][:2], K[0] + ".art")
    with open(ziel, "rb") as f:
        check("Byte fuer Byte abgelegt", f.read() == gut)
    erg = ART._thumb_cache_get(P[0], *KAESTEN[0])
    check("das Frontend liest es: Masse und Farben",
          isinstance(erg, tuple) and erg[:2] == (B, HO)
          and nah(bytes(erg[2]), zlib.decompress(art[K[0]][8:])))

    print("\nTest 3: Dragend PC gegen den echten Server")

    def lauf(c, mit=True):
        """Nur Cover c offen; mit=False: ein Build vor 476."""
        auf = dict(AUF, cover=[AUF["cover"][c]])
        d = os.path.join(TMP, "auftrag_%d.json" % c)
        with open(d, "w", encoding="utf-8") as f_:
            json.dump(auf, f_)
        v = VW.Verwaltung(
            VW.Bestand(list(SY.GAME_SYSTEMS), lambda: [TMP]), port=0,
            host="127.0.0.1", pin_fn=lambda: None, auftrag_datei=d)
        v.start()
        try:
            k = NETZ.Klient("127.0.0.1", v.port)
            if not mit:
                echt = k.miniaturen
                k.miniaturen = lambda: {
                    a_: b_ for a_, b_ in echt().items() if a_ != "jpeg"}
            m = ARB.MiniaturLauf(k, prozesse=0, faeden=2)
            m._lauf()
            st = m.stand()
        finally:
            v.stop()
        raus = []
        for x in AUF["cover"][c]["k"]:
            p_ = os.path.join(ART.THUMB_CACHE_DIR, x["k"][:2],
                              x["k"] + ".art")
            with open(p_, "rb") as f_:
                raus.append(f_.read())
        return st, raus

    st, da = lauf(1)
    check("gegen 476: alles da, ohne Fehler", st["neu"] == 3
          and st["fehler"] == 0, st)
    check("grosse als JPG1", [x[:4] for x in da] == [
        b"JPG1", b"JPG1", b"ARTO"], [x[:4] for x in da])
    check("und das Frontend liest sie", all(isinstance(
        ART._thumb_cache_get(P[1], *k), tuple) for k in KAESTEN[:2]))
    gross = sum(map(len, da))
    st, da = lauf(2, mit=False)
    check("gegen einen aelteren Build: ART1, ohne Fehler",
          [x[:4] for x in da] == [b"ART1", b"ART1", b"ARTO"]
          and st["neu"] == 3 and st["fehler"] == 0, st)
    check("JPEG spart mehr als die Haelfte", gross * 2 < sum(map(len, da)),
          (gross, sum(map(len, da))))

    print("\nTest 4: ohne JPEG-Bibliothek")
    BL.verfuegbar = lambda: False
    check("stand() sagt nein", M.stand()["jpeg"] is False)
    check("JPG1 abgelehnt", abgelehnt(
        rechnen(3, True)[AUF["cover"][3]["k"][0]["k"]],
        AUF["cover"][3]["k"][0]["k"], 3) is not None)
    st, da = lauf(3)
    check("Dragend PC schickt ART1", [x[:4] for x in da] == [
        b"ART1", b"ART1", b"ARTO"] and st["fehler"] == 0, st)
finally:
    ART.THUMB_CACHE_BASE = _alt
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
