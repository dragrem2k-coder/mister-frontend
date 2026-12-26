#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pruefstand fuer das Raster der Spieleliste (Build 464): 47 Spiele mit
echten Covern, der Sammler aus Build 445 und der Vergleich mit einem vollen
Aufbau. Gebraucht von test_rasterseite_464.py und test_rastervorbau_464.py.
"""
import ctypes
import os
import shutil
import struct
import sys
import tempfile
import time
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.art as A                                       # noqa: E402
import fe.settings as S                                  # noqa: E402
import fe.skript_wache as SKW                            # noqa: E402
import fe.translations as TR                             # noqa: E402

FB = fm.Framebuffer
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="rasterseite_").replace("\\", "/")
BASIS = os.path.join(TMP, "art")
os.makedirs(os.path.join(BASIS, "SNES"))
TITEL = ["Spiel %03d" % i for i in range(47)]


def cover(pfad, w, h, nr):
    zeile = b"".join(bytes(((nr * 37 + x) % 256, (nr * 91) % 256,
                            (nr * 53 + 2 * x) % 256, 255)) for x in range(w))
    with open(pfad, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", w, h) + zlib.compress(
            zeile * h, 1))


# Hochkant, quer und quadratisch gemischt, jedes sechste ohne Cover: dann
# bleibt am neuen Cover vorbei etwas frei, wo vorher ein anderes stand.
for _i, _t in enumerate(TITEL):
    if _i % 6 != 4:
        cover(os.path.join(BASIS, "SNES", _t + ".art"),
              *((300, 400), (400, 220), (320, 320))[_i % 3], nr=_i)

fm.ART_BASE = A.ART_BASE = fm.ART_HD = A.ART_HD = BASIS
A._art_index_cache.clear()
A.THUMB_CACHE_BASE = os.path.join(TMP, "thumbs")
A.THUMB_CACHE_DIR = os.path.join(A.THUMB_CACHE_BASE, "hd")
os.makedirs(A.THUMB_CACHE_DIR)
SYSART = os.path.join(_REPO, "frontend", "sysart")
fm.SYSART_BASE = A.SYSART_BASE = SYSART
A.ART.LIMIT = A.ART.ORIGINAL_MIN = A.ART.SCALED_MIN = 100000
A.ART.ORIGINAL_BUDGET = A.ART.SCALED_BUDGET = 8 << 30
S.PULSE_EFFECT_DISABLED_FLAG = os.path.join(TMP, "kein_puls")
open(S.PULSE_EFFECT_DISABLED_FLAG, "w").close()
S.RECHTECK_FLIP_AUS_FLAG = os.path.join(TMP, "rechteck_flip_aus")
GROSS = [False]
S.raster_gross = lambda: GROSS[0]


# ---------------------------------------------------------------------------
# Der Sammler aus Build 445. Wo libdragend nicht laedt (Windows), malt ihn
# diese Attrappe der Reihe nach - gerade die Reihenfolge ist hier die Frage.
# ---------------------------------------------------------------------------
def _malen(buf, stride, hoehe, breite, a, mm=None, flips=()):
    ziel = (ctypes.c_char * len(buf)).from_buffer(buf)
    z0 = ctypes.addressof(ziel)
    for i in range(0, len(a), 9):
        art, x, y, b, h, p, q, r, g = a[i:i + 9]
        if art == 1:
            for yy in range(max(0, y), min(hoehe, y + h)):
                o = yy * stride + x * 4
                ctypes.memmove(z0 + o, p + o, b * 4)
        elif art == 2:
            for k in range(h):
                if 0 <= y + k < hoehe:
                    ctypes.memmove(z0 + (y + k) * stride + x * 4,
                                   p + k * q, b)
        elif art == 3:
            x0, x1 = max(0, x), min(breite, x + b)
            if x1 > x0:
                z = (p & 0xffffffff).to_bytes(4, "little") * (x1 - x0)
                for yy in range(max(0, y), min(hoehe, y + h)):
                    ctypes.memmove(z0 + yy * stride + x0 * 4, z, len(z))
        elif art == 4:
            if x < 0 or y < 0 or y + 8 * h > hoehe:
                continue
            n = min(b, (breite - x) // (8 * h))
            bits = ctypes.string_at(p, b * 8)
            vorn = (r & 0xffffffff).to_bytes(4, "little")
            grund = (g & 0xffffffff).to_bytes(4, "little")
            for gy in range(8):
                z = b"".join((vorn if bits[c * 8 + gy] >> k & 1 else grund) * h
                             for c in range(n) for k in range(8))
                for k in range(h):
                    ctypes.memmove(z0 + (y + gy * h + k) * stride + x * 4,
                                   z, len(z))
        else:
            return False
    del ziel
    if mm is not None:
        _kopieren(buf, mm, stride, hoehe, len(buf), flips)
    return True


def _kopieren(quelle, ziel, stride, hoehe, grenze, rechtecke):
    q, z = memoryview(quelle), memoryview(ziel)
    for (x, y, w, h) in rechtecke:
        for yy in range(y, y + h):
            o = yy * stride + x * 4
            z[o:o + w * 4] = q[o:o + w * 4]
    return True


def _adresse(p):
    if isinstance(p, bytes):
        return ctypes.cast(ctypes.c_char_p(p), ctypes.c_void_p).value
    if isinstance(p, bytearray):
        return ctypes.addressof((ctypes.c_char * len(p)).from_buffer(p))
    return None


_ECHT = {n: FB.__dict__.get(n) for n in (
    "auftrag_ausfuehrer", "adresse_von", "rechteck_kopierer",
    "zeilen_kopierer")}


def sammler(an):
    for n, v in _ECHT.items():
        setattr(FB, n, v)
    if not an:
        FB.auftrag_ausfuehrer = None
    elif FB.auftrag_ausfuehrer is None:
        FB.auftrag_ausfuehrer = staticmethod(_malen)
        FB.adresse_von = staticmethod(_adresse)
        FB.rechteck_kopierer = staticmethod(_kopieren)
        FB.zeilen_kopierer = staticmethod(lambda *a: False)


def liste():
    return [(n, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None, None))
            for i, n in enumerate(TITEL)]


def frontend(breite=1920, hoehe=1080, gross=False):
    GROSS[0] = gross
    H._zwischenspeicher_leeren()
    H.set_screen(breite, hoehe)
    f = H.make_frontend(page=1)
    A.ART.auslagern = None
    A.ART.abbruch_setzen(None)
    f.lader.beenden()
    n_, node, _k = f.cats[f.cat_i]
    f.cats[f.cat_i] = (n_, node, "SNES")
    node["items"] = liste()
    node.pop("_display_items_cache", None)
    f.ansicht_setzen("raster")
    f.item_i = 0
    f._force_full_redraw = True
    f.draw()
    return f


def speicher_leeren():
    A.ART.scaled.clear()
    del A.ART.scaled_order[:]
    A.ART.scaled_bytes = 0
    A.ART.nativ.clear()


def masse(f):
    """Das Layout, mit dem gerade gezeichnet wird."""
    raus, echt = [], f._draw_items_raster
    f._draw_items_raster = lambda i, k, L, m, fl: raus.append(L) or echt(
        i, k, L, m, fl)
    try:
        f.draw()
    finally:
        del f._draw_items_raster
    return raus[0]


def voll(f):
    """(Puffer, Schirm) eines vollen Aufbaus an dieser Stelle."""
    f._force_full_redraw = True
    f.draw()
    return bytes(f.fb.buf), bytes(f.fb.mm)


def schritt(f, i):
    """Dorthin gehen. True, wenn dabei ein Vollbild lief."""
    gen = f.fb.full_redraw_gen
    alt, f.item_i = f.item_i, i
    if not f._draw_navigate_items(alt):
        f.draw()
    return f.fb.full_redraw_gen != gen


def gang(f, ziele):
    abw, seiten, vollbilder = [], 0, 0
    for i in ziele:
        vorher = f.scroll
        vollbilder += schritt(f, i)
        seiten += f.scroll != vorher
        ist = bytes(f.fb.buf), bytes(f.fb.mm)
        if voll(f) != ist:
            abw.append(i)
    return abw, seiten, vollbilder


def wege(f):
    """Runter, hoch und quer durch die Seiten, mit der letzten."""
    pro, n = f.items_visible, len(TITEL)
    kanten = [k for s in range(0, n, pro) for k in (s, min(s + pro, n) - 1)]
    return ([0] + kanten + kanten[::-1]
            + [n - 1, 0, min(pro + 1, n - 1), 2, n - 1])


def aufraeumen():
    for _n, _v in _ECHT.items():
        setattr(FB, _n, _v)
    H._zwischenspeicher_leeren()
    shutil.rmtree(TMP, ignore_errors=True)


def ende():
    print()
    if fails:
        print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
        for f_ in fails:
            print("   - " + f_)
        sys.exit(1)
    print("ALLES GRUEN")
