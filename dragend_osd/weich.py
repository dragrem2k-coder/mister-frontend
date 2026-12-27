# -*- coding: utf-8 -*-
"""Das grosse Cover auf HDMI blendet weich ein, statt aufzuspringen.
Teil des Testprojekts, Dragends Dateien bleiben unveraendert.

  Blaettert man mit einzelnen Druecken, geht das alte Cover in rund einer
  Sechstelsekunde in das neue ueber. Kommt es erst nach dem Anhalten von der
  Karte, erscheint es aus dem Grau der Tafel.

  BLAETTERN GEHT VOR. Bei gehaltener Taste wird nicht geblendet. Gemischt wird
  nur, waehrend Dragend ohnehin auf eine Taste wartet; kommt eine, steht das
  Cover sofort fertig da. Dragend misst also weiter dieselben Zeiten.

  Im Zeichenspeicher steht vor und nach jedem Zwischenbild das fertige Bild.
  Alles, was Dragend dazwischen malt, trifft deshalb auf das, was es erwartet.

Abschalten: im Menue, oder die leere Datei dragend_osd/weich_aus anlegen.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import ctypes
import os
import sys
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
AUS = "/media/fat/dragend_osd/weich_aus"
LIB = os.environ.get("DRAGEND_ZWEI_LIB") or HIER + "/libzwei.so"
DAUER = 0.17
BILDTAKT = 1.0 / 60
KLEINSTES = 180 * 160       # Punkte: Kacheln und Leisten blenden nicht
ANSICHTEN = {0: ("liste", "galerie", "dashboard"), 1: ("liste", "galerie")}


class Weich(object):
    def __init__(self, klasse_fb, klasse_ein, protokoll=lambda t: None,
                 uhr=time.monotonic):
        self.sag, self.uhr = protokoll, uhr
        self.pid, self.faden = os.getpid(), threading.get_ident()
        self.an = not os.path.exists(AUS)
        self.gemalt = []            # grosse Bilder seit der letzten Ausgabe
        self.steht = None           # (x, y, b, h, Punkte), zuletzt gezeigt
        self.lauf = None
        self.puffer = None
        self.innen = False
        self.fe = None
        self.zahl = self.bilder = 0
        self.letztes = 0.0
        lib = ctypes.CDLL(LIB)
        i, p = ctypes.c_int, ctypes.c_void_p
        lib.zwei_kopieren.argtypes = [p, i, p, i, i, i]
        lib.zwei_mischen.argtypes = [p, i, p, ctypes.c_uint32, p, i, i, i]
        lib.zwei_kopieren.restype = lib.zwei_mischen.restype = None
        self.lib = lib
        self.raus = klasse_fb.flip_rechtecke
        for name in ("flip", "flip_rows", "flip_rechtecke"):
            self._ausgabe(klasse_fb, name)
        self._eingabe(klasse_ein)
        self._klasse_abwarten(klasse_ein)

    # -- Haken -------------------------------------------------------------
    def hier(self):
        return os.getpid() == self.pid \
            and threading.get_ident() == self.faden

    def _klasse_abwarten(self, klasse_ein):
        """Dragends Hauptklasse gibt es erst, wenn die Eingabe gebaut wird."""
        w, echt = self, klasse_ein.__init__

        def __init__(inp, *a, **k):
            try:
                w.anpassen()
            except Exception as e:                       # noqa: BLE001
                w.sag("Weich geht nicht: %r" % e)
            return echt(inp, *a, **k)
        klasse_ein.__init__ = __init__

    def anpassen(self):
        klasse = getattr(sys.modules.get("__main__"), "Frontend", None)
        if klasse is None or "_dosd_blit" in vars(klasse):
            return
        w, echt = self, klasse.blit

        def blit(fe, x, y, b, h, pix):
            echt(fe, x, y, b, h, pix)
            if w.an and b * h >= KLEINSTES and w.hier():
                w.fe = fe
                w.gemalt.append((x, y, b, h, pix))
        blit.__doc__ = echt.__doc__
        klasse._dosd_blit, klasse.blit = echt, blit
        self.welt = echt.__globals__

    def _ausgabe(self, klasse, name):
        w, echt = self, getattr(klasse, name)

        def neu(fb, *a, **k):
            if w.innen or not (w.gemalt or w.steht) or not w.hier() \
                    or w.fe is None or fb is not w.fe.fb:
                return echt(fb, *a, **k)
            start = False
            try:
                start = w.vor_ausgabe(fb, name, a)
            except Exception as e:                       # noqa: BLE001
                w.aufgeben(e)
            try:
                return echt(fb, *a, **k)
            finally:
                if start:
                    w.zurueck(fb)
        neu.__name__, neu.__doc__ = name, echt.__doc__
        setattr(klasse, name, neu)

    def _eingabe(self, klasse):
        w, echt = self, klasse.read_action

        def read_action(inp, timeout=None):
            if w.lauf is None or timeout == 0 or not w.hier():
                return echt(inp, timeout=timeout)
            t0 = w.uhr()
            while w.lauf is not None:
                a = echt(inp, timeout=0)
                if a is not None:
                    w.schritt(fertig=True)
                    return a
                w.schritt()
                rest = BILDTAKT - (w.uhr() - w.letztes)
                if w.lauf is not None and rest > 0:
                    a = echt(inp, timeout=rest)
                    if a is not None:
                        w.schritt(fertig=True)
                        return a
                w.letztes = w.uhr()
            if timeout is not None:
                timeout = max(0.0, timeout - (w.uhr() - t0))
            return echt(inp, timeout=timeout)
        klasse.read_action = read_action

    # -- Entscheiden -----------------------------------------------------------
    def vor_ausgabe(self, fb, name, a):
        """Gleich geht etwas auf den Schirm. True: das neue Cover ist dafuer
        im Zeichenspeicher durch das erste Zwischenbild ersetzt."""
        gemalt, self.gemalt = self.gemalt, []
        if not gemalt:
            # Etwas anderes liegt ueber dem Cover, oder es ist weg
            if self.trifft(name, a, self.steht):
                self.lauf = self.steht = None
            return False
        self.lauf = None
        steht, self.steht = self.steht, None
        # Das grosse Bild der Seite: deutlich groesser als alle daneben
        gemalt.sort(key=lambda g: g[2] * g[3])
        x, y, b, h, pix = neu = gemalt[-1]
        if len(gemalt) > 1 and gemalt[-2][2] * gemalt[-2][3] * 5 > b * h * 3 \
                and gemalt[-2][4] is not pix:
            return False
        if not isinstance(pix, bytes) or len(pix) != b * h * 4 or x < 0 \
                or y < 0 or x + b > fb.width or y + h > fb.height:
            return False
        if not self.trifft(name, a, neu):
            return False                # das Cover kommt erst spaeter dran
        self.steht = neu
        if steht is not None and steht[4] is pix and steht[:2] == neu[:2]:
            return False
        if not self.darf(fb):
            return False
        alt = steht[4] if steht is not None and steht[:4] == neu[:4] else None
        if fb._auftraege is not None:
            fb.auftraege_raus()
        n = b * h * 4
        if self.puffer is None or len(self.puffer) < n:
            self.puffer = bytearray(n)
            self.p_ort = ctypes.addressof(
                ctypes.c_char.from_buffer(self.puffer))
        self.lauf = [neu, alt, self.uhr(), fb]
        self.zahl += 1
        ziel, s = self.ziel(fb, x, y)
        self.lib.zwei_kopieren(self.p_ort, b, ziel, s, b, h)
        self.mischen(ziel, s, 40)
        return True

    @staticmethod
    def trifft(name, a, wo):
        if wo is None:
            return False
        x, y, b, h = wo[:4]
        if name == "flip":
            return True
        if name == "flip_rows":
            return not a or len(a) < 2 or (a[0] < y + h and a[1] > y)
        return any(r[0] < x + b and r[0] + r[2] > x and r[1] < y + h
                   and r[1] + r[3] > y for r in (a[0] if a else ()))

    def darf(self, fb):
        fe = self.fe
        if fb.height < 720 or fb.height > fb.width or fb.maske is not None \
                or getattr(fb, "haeppchen", 1) > 1 \
                or fe.attract_mode or fe.confirm_quit or fe.confirm_update \
                or fe._overlay_active():
            return False
        if fe.page not in ANSICHTEN:
            return False
        # Liegen gerade Schneeflocken im Bild, merkt sich jede, was unter ihr
        # war. Dazwischen wird nicht gemischt. Nach einem Tastendruck sind sie
        # eine Sekunde lang weg, meist stoert das also nicht.
        if fb.vor_flip is not None or getattr(
                getattr(fe, "_schnee", None), "gezeichnet", None):
            return False
        ansicht = fe.aktuelle_ansicht_haupt() if fe.page == 0 \
            else fe.aktuelle_ansicht()
        if ansicht not in ANSICHTEN[fe.page]:
            return False
        # Wird gerade gehalten? Dann nicht.
        inp = getattr(fe, "inp", None)
        return time.monotonic() - getattr(
            inp, "_last_repeat_time", 0.0) > 0.25

    # -- Mischen -----------------------------------------------------------------
    @staticmethod
    def ziel(fb, x, y):
        halten = ctypes.c_char.from_buffer(fb.buf)
        ort = ctypes.addressof(halten) + y * fb.stride + x * 4
        del halten
        return ort, fb.stride // 4

    def mischen(self, ziel, s, k):
        (x, y, b, h, _pix), alt = self.lauf[:2]
        self.lib.zwei_mischen(
            ziel, s, id(alt) + bytes.__basicsize__ - 1 if alt else None,
            self.farbe(), self.p_ort, b, h, k)

    def farbe(self):
        r, g, b = self.welt.get("C_PANEL", (28, 32, 44))[:3]
        return r << 16 | g << 8 | b

    def zurueck(self, fb):
        """Das fertige Cover wieder in den Zeichenspeicher"""
        if self.lauf is None:
            return
        x, y, b, h = self.lauf[0][:4]
        ziel, s = self.ziel(fb, x, y)
        self.lib.zwei_kopieren(ziel, s, self.p_ort, b, b, h)

    def schritt(self, fertig=False):
        """Ein Zwischenbild auf den Schirm - oder das letzte."""
        lauf = self.lauf
        neu, _alt, seit, fb = lauf
        x, y, b, h = neu[:4]
        k = int(256 * (self.uhr() - seit) / DAUER)
        self.innen = True
        try:
            if fertig or k >= 250:
                self.lauf = None
                self.raus(fb, [(x, y, b, h)], skip_vsync=True)
                return
            # am Anfang und am Ende langsamer
            k = max(40, k * k * (768 - 2 * k) >> 16)
            ziel, s = self.ziel(fb, x, y)
            self.mischen(ziel, s, k)
            try:
                self.raus(fb, [(x, y, b, h)], skip_vsync=True)
            finally:
                self.zurueck(fb)
            self.bilder += 1
            if self.zahl == 20 and self.bilder:
                self.sag("Weiche Cover: %.1f Zwischenbilder je Wechsel"
                         % (self.bilder / 20.0))
                self.zahl = 21
        except Exception as e:                           # noqa: BLE001
            self.aufgeben(e)
        finally:
            self.innen = False

    def aufgeben(self, e):
        self.sag("Weiche Cover aus: %r" % e)
        self.an, self.lauf, self.steht, self.gemalt = False, None, None, []

    def schalten(self, an):
        self.an = an
        self.lauf = self.steht = None
        self.gemalt = []


EINER = None


def start(klasse_fb, klasse_ein, protokoll=lambda t: None):
    global EINER
    EINER = Weich(klasse_fb, klasse_ein, protokoll)
    return EINER
