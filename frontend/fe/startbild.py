# -*- coding: utf-8 -*-
"""Das Bootlogo, sofort (Build 450).

BEFUND aus Bench 34: das OSD ist nach 2,1 s weg, das erste eigene Bild kam
aber erst 6,9 s spaeter. Dazwischen war der Schirm schwarz, und danach lief
das Bootlogo noch einmal eine Sekunde, bevor das Menue kam.

Deshalb liegt das Logo fertig gerechnet auf der Karte (DATEI). Der
Schnellstart (dragend_frontend.py) malt es selbst in den Bildspeicher, noch
bevor frontend.py geladen ist. Der Konstruktor uebernimmt es, und das Intro
entfaellt - das Logo stand ja schon die ganze Zeit da.

Nur Standardbibliothek und kein Import aus dem Projekt: das hier laeuft in
der ersten halben Sekunde. Passt etwas nicht (Aufloesung, Logo-Wahl, Datei
kaputt), gibt es kein fruehes Bild, und der Start ist wie vorher.
"""
import json
import mmap
import os
import zlib

DATEI = "/media/fat/frontend/startbild.bin"
WAHL_DATEI = "/media/fat/frontend/boot_logo_wahl"
WAHL_AUS = "/media/fat/frontend/dragend_logo_disabled"
SYSFS = "/sys/class/graphics/fb0"
GERAET = "/dev/fb0"
KENN = b"DRGSTB1\n"
KOPF_MAX = 4096


def wahl_roh():
    """Was der Nutzer als Bootlogo gewaehlt hat, unausgewertet - aendert es
    sich, gilt das gespeicherte Bild nicht mehr."""
    try:
        with open(WAHL_DATEI) as f:
            return f.read(64).strip().lower()
    except (OSError, ValueError):
        return "aus" if os.path.exists(WAHL_AUS) else ""


def speichern(schirm, x, y, w, h, pix, fuer, pfad=None):
    """Das Logo-Rechteck (BGRA, w x h) fuer einen Schirm (W, H) ablegen."""
    pfad = pfad or DATEI
    if len(pix) < w * h * 4:
        raise ValueError("zu wenig Bildpunkte")
    kopf = json.dumps({"W": schirm[0], "H": schirm[1], "x": x, "y": y,
                       "w": w, "h": h, "fuer": fuer, "wahl": wahl_roh()})
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "wb") as f:
            f.write(KENN + kopf.encode("utf-8") + b"\n"
                    + zlib.compress(bytes(pix[:w * h * 4]), 6))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, pfad)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def entfernen(pfad=None):
    try:
        os.remove(pfad or DATEI)
        return True
    except OSError:
        return False


def _kopf(f):
    if f.read(len(KENN)) != KENN:
        return None
    k = json.loads(f.readline(KOPF_MAX).decode("utf-8"))
    for n in ("W", "H", "x", "y", "w", "h"):
        if not isinstance(k[n], int) or isinstance(k[n], bool):
            return None
    if (k["x"] < 0 or k["y"] < 0 or k["w"] < 1 or k["h"] < 1
            or k["x"] + k["w"] > k["W"] or k["y"] + k["h"] > k["H"]
            or k["W"] > 8192 or k["H"] > 8192):
        return None
    return k


def kopf_lesen(pfad=None):
    """Nur der Kopf (dict) - oder None."""
    try:
        with open(pfad or DATEI, "rb") as f:
            return _kopf(f)
    except (OSError, ValueError, KeyError, TypeError):
        return None


def laden(schirm, pfad=None):
    """(Kopf, Bildpunkte), wenn das Bild zu diesem Schirm und zur
    gewaehlten Logo-Einstellung passt - sonst None."""
    try:
        with open(pfad or DATEI, "rb") as f:
            k = _kopf(f)
            if (k is None or (k["W"], k["H"]) != tuple(schirm)
                    or k.get("wahl") != wahl_roh()):
                return None
            soll = k["w"] * k["h"] * 4
            pix = zlib.decompressobj().decompress(f.read(), soll + 1)
    except (OSError, ValueError, KeyError, TypeError, zlib.error):
        return None
    return (k, pix) if len(pix) == soll else None


def geometrie(sysfs=None):
    """(Breite, Hoehe, Zeilenlaenge) aus sysfs, nur bei 32 Bit - sonst
    None. Dieselben Dateien wie fe/framebuffer.py."""
    def lies(n):
        with open(os.path.join(sysfs or SYSFS, n)) as f:
            return f.read().strip()
    try:
        w, h = (int(x) for x in lies("virtual_size").split(",")[:2])
        if int(lies("bits_per_pixel")) != 32:
            return None
        stride = int(lies("stride"))
    except (OSError, ValueError):
        return None
    if w < 1 or h < 1 or stride < w * 4 or w > 8192 or h > 8192:
        return None
    return w, h, stride


def malen(ziel, stride, kopf, pix, schwarz=False):
    """Das Logo in einen Bildspeicher (mmap oder bytearray) kopieren."""
    if schwarz:
        ziel[:] = bytes(len(ziel))
    zeile = kopf["w"] * 4
    quelle = memoryview(pix)
    ab = kopf["y"] * stride + kopf["x"] * 4
    for r in range(kopf["h"]):
        ziel[ab:ab + zeile] = quelle[r * zeile:(r + 1) * zeile]
        ab += stride


class Maler(object):
    """Fuer den Schnellstart: einmal laden, dann malen, so oft es noetig
    ist. Jeder Fehler heisst nur: kein fruehes Bild."""

    def __init__(self, pfad=None, sysfs=None, geraet=None):
        self.pfad = pfad
        self.sysfs = sysfs
        self.geraet = geraet or os.environ.get("DRAGEND_FBDEV") or GERAET
        self.bild = None
        self.stride = 0
        self.gemalt = 0

    def __call__(self, schwarz=False):
        """True, wenn das Logo jetzt im Bildspeicher steht."""
        try:
            geo = geometrie(self.sysfs)
            if geo is None:
                return False
            w, h, stride = geo
            if self.bild is None or (self.bild[0]["W"],
                                     self.bild[0]["H"]) != (w, h):
                self.bild = laden((w, h), self.pfad)
            if self.bild is None:
                return False
            fd = os.open(self.geraet, os.O_RDWR)
            try:
                mm = mmap.mmap(fd, stride * h, mmap.MAP_SHARED,
                               mmap.PROT_READ | mmap.PROT_WRITE)
            finally:
                os.close(fd)
            try:
                malen(mm, stride, self.bild[0], self.bild[1], schwarz)
            finally:
                mm.close()
        except Exception:                                # noqa: BLE001
            return False
        self.gemalt += 1
        return True
