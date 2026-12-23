#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ein Seitenaufbau hoert mit dem Laden auf, sobald eine Taste wartet -
und die Vorarbeit haelt an, solange gezeichnet wird (Build 432).

MESSUNG BEIM NUTZER (Ruckel-Protokoll mit Build 431, 1080p):

  13:05:52  PERF draw_page_cats: 971 ms     (Wechsel ins Raster)
  13:05:55  PERF draw_page_cats: 1911 ms    (Nachzeichnen im Leerlauf)
  13:05:56  EINGABE-STAU: right lag 3433 ms ungelesen beim Kernel
  RUCKEL: ... Dragend 1050 ms: vorarbeit 730, Haupt 270 ...
            Haupt bei: decode_jpeg < _jpeg_auspacken < _thumb_cache_get

GEPRUEFT WIRD:
  1. ART.abbruch_setzen(frage): ohne wartende Taste wird geladen wie
     bisher; sagt frage ja, liefert get_scaled() None fuer alles, was
     nicht im Speicher liegt, vermerkt _deferred_something und fragt
     danach nicht noch einmal. Ein Speichertreffer fragt gar nicht.
  2. Frontend: draw_page_cats/draw_page_items setzen die Frage nur fuer
     die Dauer des Aufbaus (auch verschachtelt), _haupt_zeichnet zaehlt
     mit, danach ist beides zurueck.
  3. Ein echter Aufbau (Spieleliste) mit wartender Taste laedt kein
     Cover von der Karte; danach ohne Taste schon.
  4. _vorarbeit_innehalten() wartet, solange gezeichnet wird.

Ausfuehren:
    python3 tools/test_abbruch_432.py
"""
import os
import random
import shutil
import struct
import sys
import tempfile
import threading
import time
import zlib

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import _harness as H                                  # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.art as A                                    # noqa: E402

# Build 444: die Cover hier sind erfunden, es gibt keine Dateien - sonst
# fragte der Zeichenpfad gar nicht erst danach.
H.fm.sicher_ohne_cover = lambda pfad: False
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="abbruch432_")
A.THUMB_CACHE_DIR = os.path.join(TMP, "thumb_cache")


def art_datei(pfad, w, h, seed=0):
    random.seed(seed)
    pix = bytes(random.randrange(256) for _ in range(w * h * 4))
    with open(pfad, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", w, h) + zlib.compress(pix, 6))


def ram_leer():
    A.ART.cache.clear()
    A.ART.order = []
    A.ART.scaled = {}
    A.ART.scaled_order = []
    A.ART.scaled_bytes = 0


try:
    # -----------------------------------------------------------------
    print("Test 1: ART.abbruch_setzen")
    # -----------------------------------------------------------------
    bilder = []
    for i in range(3):
        p = os.path.join(TMP, "b%d.art" % i)
        art_datei(p, 40, 30, seed=i)
        bilder.append(p)
    A.ART._defer_uncached = False
    ram_leer()

    gefragt = []

    def nein():
        gefragt.append("nein")
        return False

    A.ART.abbruch_setzen(nein)
    r = A.ART.get_scaled(bilder[0], 80, 60)
    check("ohne wartende Taste: geladen", r is not None)
    check("dabei einmal gefragt", gefragt == ["nein"], gefragt)
    gefragt[:] = []
    r2 = A.ART.get_scaled(bilder[0], 80, 60)
    check("Speichertreffer: keine Frage", r2 is not None and not gefragt,
          gefragt)

    def ja():
        gefragt.append("ja")
        return True

    gefragt[:] = []
    A.ART.abbruch_setzen(ja)
    A.ART._deferred_something = False
    vorher = A.ART._defer_count
    a1 = A.ART.get_scaled(bilder[1], 80, 60)
    a2 = A.ART.get_scaled(bilder[2], 80, 60)
    check("Taste wartet: nichts von der Karte", a1 is None and a2 is None)
    check("nur einmal gefragt", gefragt == ["ja"], gefragt)
    check("als aufgeschoben vermerkt (Nachzeichnen holt es)",
          A.ART._deferred_something and A.ART._defer_count == vorher + 2)
    check("Abbrueche gezaehlt", A.ART.abbrueche >= 1)
    check("Speichertreffer trotzdem da",
          A.ART.get_scaled(bilder[0], 80, 60) is not None)

    def kaputt():
        raise OSError("Geraet weg")

    A.ART.abbruch_setzen(kaputt)
    check("Frage wirft: es wird geladen wie bisher",
          A.ART.get_scaled(bilder[1], 80, 60) is not None)
    A.ART.abbruch_setzen(None)
    check("ohne Frage: geladen", A.ART.get_scaled(bilder[2], 80, 60)
          is not None)
    check("abbruch_setzen setzt den Abbruch zurueck",
          A.ART._abgebrochen is False)

    # -----------------------------------------------------------------
    print("Test 2: das Frontend setzt die Frage nur waehrend des Aufbaus")
    # -----------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=1)
    gesehen = []
    echt_impl = fe._draw_page_items_impl

    def mitschnitt(*a, **kw):
        gesehen.append((A.ART.abbruch_frage is not None,
                        getattr(fe, "_haupt_zeichnet", 0)))
        # verschachtelt: ein Aufbau ruft den anderen
        if len(gesehen) == 1:
            fe.draw_page_cats()
        return echt_impl(*a, **kw)

    fe._draw_page_items_impl = mitschnitt
    echt_cats = fe._draw_page_cats_impl

    def cats_mit(*a, **kw):
        gesehen.append((A.ART.abbruch_frage is not None,
                        getattr(fe, "_haupt_zeichnet", 0)))
        return echt_cats(*a, **kw)

    fe._draw_page_cats_impl = cats_mit
    # BUILD 440: ein Aufbau, den eine Taste ausloest, bricht NICHT mehr
    # ab - nur das Nachzeichnen im Leerlauf (_im_nachzeichnen).
    fe.draw_page_items()
    check("normaler Aufbau: KEINE Frage (Build 440), Tiefe 1 und 2",
          gesehen[:2] == [(False, 1), (False, 2)], gesehen)
    gesehen[:] = []
    fe._im_nachzeichnen = True
    try:
        fe.draw_page_items()
    finally:
        fe._im_nachzeichnen = False
    check("beim Nachzeichnen gesetzt, Tiefe 1",
          gesehen and gesehen[0] == (True, 1), gesehen)
    check("verschachtelt: Tiefe 2, Frage weiter gesetzt",
          len(gesehen) > 1 and gesehen[1] == (True, 2), gesehen)
    check("danach: keine Frage, Tiefe 0",
          A.ART.abbruch_frage is None and fe._haupt_zeichnet == 0)

    def wirft(*a, **kw):
        raise RuntimeError("Absicht")

    fe._draw_page_items_impl = wirft
    try:
        fe.draw_page_items()
    except RuntimeError:
        pass
    check("auch nach einer Ausnahme zurueckgesetzt",
          A.ART.abbruch_frage is None and fe._haupt_zeichnet == 0)
    fe._draw_page_cats_impl = wirft
    try:
        fe.draw_page_cats()
    except RuntimeError:
        pass
    check("Hauptseite allein: nach einer Ausnahme zurueckgesetzt",
          A.ART.abbruch_frage is None and fe._haupt_zeichnet == 0)
    fe._draw_page_items_impl = echt_impl
    fe._draw_page_cats_impl = echt_cats
    fe.page = 0
    fe.draw_page_cats()
    check("Hauptseite allein: danach keine Frage, Tiefe 0",
          A.ART.abbruch_frage is None and fe._haupt_zeichnet == 0)
    fe.page = 1

    # Die Frage selbst: eingabe_anstehend, nur auf dem Hauptfaden
    class Inp(object):
        def __init__(self, wert):
            self.wert = wert
            self.n = 0

        def eingabe_anstehend(self):
            self.n += 1
            return self.wert

    echtes_inp = fe.inp
    fe.inp = Inp(True)
    check("_eingabe_wartet fragt die Eingabe", fe._eingabe_wartet() is True
          and fe.inp.n == 1)
    ergebnis = []
    th = threading.Thread(target=lambda: ergebnis.append(
        fe._eingabe_wartet()))
    th.start()
    th.join()
    check("_eingabe_wartet auf einem Faden: nein, ohne zu fragen",
          ergebnis == [False] and fe.inp.n == 1, ergebnis)

    # -----------------------------------------------------------------
    print("Test 3: echter Aufbau mit und ohne wartende Taste")
    # -----------------------------------------------------------------
    geladen = []
    echt_get = A._thumb_cache_get

    def get_mit(*a, **kw):
        # Build 441: nur der Hauptfaden zaehlt. Der Nachlade-Faden liest
        # seither auch ohne "Cover sofort" voraus - das haelt niemanden auf.
        if threading.current_thread() is threading.main_thread():
            geladen.append(a[0])
        return echt_get(*a, **kw)

    A._thumb_cache_get = get_mit
    echt_original = A.ArtCache.get

    def original_mit(self, pfad, *a, **kw):
        if threading.current_thread() is threading.main_thread():
            geladen.append(pfad)
        return echt_original(self, pfad, *a, **kw)

    A.ArtCache.get = original_mit
    try:
        ram_leer()
        fe.inp = Inp(True)
        geladen[:] = []
        A.ART.abbruch_setzen(None)
        fe.draw_page_items()
        check("Taste wartet, normaler Aufbau: es wird geladen (Build 440)",
              len(geladen) >= 1 and fe.inp.n == 0, (len(geladen), fe.inp.n))
        ram_leer()
        geladen[:] = []
        A.ART.abbruch_setzen(None)
        fe._im_nachzeichnen = True
        try:
            fe.draw_page_items()
        finally:
            fe._im_nachzeichnen = False
        check("Taste wartet beim Nachzeichnen: nichts geladen", not geladen,
              geladen[:3])
        check("Frage gestellt", fe.inp.n >= 1, fe.inp.n)
        fe.inp = Inp(False)
        ram_leer()
        geladen[:] = []
        fe.draw_page_items()
        check("keine Taste: es wird geladen wie bisher (Karte gefragt)",
              len(geladen) >= 1, len(geladen))
    finally:
        A._thumb_cache_get = echt_get
        A.ArtCache.get = echt_original
        fe.inp = echtes_inp

    # -----------------------------------------------------------------
    print("Test 4: die Vorarbeit wartet, solange gezeichnet wird")
    # -----------------------------------------------------------------
    fe._last_input_time = fm.time.monotonic() - 100.0
    fe.inp = Inp(False)
    fe.inp.held = None
    schlaf = []
    echt_sleep = fm.time.sleep

    def zaehl_schlaf(d):
        schlaf.append(d)
        if len(schlaf) >= 3:
            fe._haupt_zeichnet = 0
    fm.time.sleep = zaehl_schlaf
    try:
        fe._haupt_zeichnet = 1
        fe._vorarbeit_innehalten()
        check("waehrend des Zeichnens gewartet, danach weiter",
              len(schlaf) == 3, schlaf)
        schlaf[:] = []
        fe._haupt_zeichnet = 0
        fe._vorarbeit_innehalten()
        check("ohne Zeichnen: kein Warten", schlaf == [], schlaf)
    finally:
        fm.time.sleep = echt_sleep
        fe.inp = echtes_inp
        fe._haupt_zeichnet = 0
finally:
    A.ART.abbruch_setzen(None)
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("ALLES GRUEN")
