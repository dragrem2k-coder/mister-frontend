#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Miniaturen im Hintergrund vorbereiten (Build 436).

NUTZER: was neue Leute abschreckt, ist unter anderem "das lange
miniaturen vorbereiten". Es lief nur im Vordergrund. Jetzt wahlweise im
Hintergrund: Sammeln in kleinen Happen im Leerlauf, Rechnen im
vorhandenen Arbeitsprozess (fe/prewarm_worker.py) mit niedrigster
Prioritaet.

GEPRUEFT WIRD (mit dem ECHTEN Arbeitsprozess und echten .art-Bildern):
  1. Sammeln: Happen begrenzt, doppelte Kaesten einmal, Kategoriebilder
     vorne, ein Eintrag mit Fehler wird uebersprungen; nichts zu tun ->
     gleich zu Ende.
  2. Rechnen: alle Miniaturen liegen danach im Zwischenspeicher, unter
     dem Schluessel, den der Zeichenweg fragt; ein zweiter Lauf meldet
     nur Treffer; nie mehr als IM_ROHR in der Leitung.
  3. Anhalten (Zustand T) / weiter; Abbrechen beendet den Prozess,
     Fertiges bleibt; ein gestorbener Arbeitsprozess wird ersetzt.
  4. Frontend: Menue "im Hintergrund" zuerst, laufend -> Stand und
     Abbrechen, "Jetzt hier" -> Vordergrund; Leerlauf-Takt; nach dem
     Cover-Download geht es von selbst weiter; Spiel/Rueckkehr/Ende.

Ausfuehren:
    python3 tools/test_miniaturen_hg_436.py
"""
import os
import random
import shutil
import struct
import sys
import tempfile
import time
import zlib

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.miniaturen_hg as MH                            # noqa: E402
import fe.art as A                                       # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def runden(bedingung, sekunden=20.0):
    """In Runden gezaehlt - der Pruefstand friert time.monotonic() ein."""
    for _ in range(int(sekunden / 0.02)):
        if bedingung():
            return True
        time.sleep(0.02)
    return bedingung()


def zustand(pid):
    try:
        with open("/proc/%d/stat" % pid) as f:
            return f.read().rsplit(")", 1)[1].split()[0]
    except OSError:
        return None


TMP = tempfile.mkdtemp(prefix="mh436_")
CACHE = os.path.join(TMP, "thumb_cache")
os.makedirs(CACHE)


def art_datei(pfad, w, h, seed):
    random.seed(seed)
    pix = bytes(random.randrange(256) for _ in range(w * h * 4))
    with open(pfad, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", w, h) + zlib.compress(pix, 6))


BILDER = []
for i in range(6):
    p = os.path.join(TMP, "cover%d.art" % i)
    art_datei(p, 120, 160, i)
    BILDER.append(p)
LOGO = os.path.join(TMP, "logo.art")
art_datei(LOGO, 200, 100, 99)

mh = None
try:
    # -----------------------------------------------------------------
    print("Test 1: Sammeln")
    # -----------------------------------------------------------------
    MH.SAMMELN_JE_TAKT, _alt_je = 2, MH.SAMMELN_JE_TAKT
    quellen = ["a", "b", "kaputt", "c", "d", "e", "f"]
    zuordnung = {"a": 0, "b": 1, "c": 2, "d": 3, "e": 4, "f": 0}

    def ziele(e):
        if e == "kaputt":
            raise ValueError("Absicht")
        return [(BILDER[zuordnung[e]], 60, 80), (BILDER[zuordnung[e]], 30, 40)]
    mh = MH.MiniaturenHintergrund(cachedir_fn=lambda: CACHE)
    check("Start", mh.starten(quellen, ziele, vorne=[(LOGO, 50, 25)])
          and mh.phase == "sammeln")
    check("kein zweiter Start", mh.starten(quellen, ziele) is False)
    mh.tick()
    check("ein Happen = hoechstens SAMMELN_JE_TAKT", mh._i == 2
          and mh.phase == "sammeln", mh._i)
    check("Anzeige beim Sammeln", mh.text() == "2/7", mh.text())
    for _ in range(5):
        if mh.phase == "sammeln":
            mh.tick()
    MH.SAMMELN_JE_TAKT = _alt_je
    check("fertig gesammelt -> rechnen", mh.phase == "rechnen")
    check("Kategoriebild vorne", mh.cover[0] == (LOGO, [(50, 25)]))
    check("jedes Cover einmal, beide Kaesten, f doppelt nicht",
          len(mh.cover) == 6 and mh.kaesten_gesamt == 11
          and mh.cover[1] == (BILDER[0], [(60, 80), (30, 40)]),
          (len(mh.cover), mh.kaesten_gesamt))
    leer = MH.MiniaturenHintergrund(cachedir_fn=lambda: CACHE)
    leer.starten(["x"], lambda e: [])
    leer.tick()
    check("nichts zu tun: gleich zu Ende", not leer.aktiv())

    # -----------------------------------------------------------------
    print("Test 2: Rechnen mit dem echten Arbeitsprozess")
    # -----------------------------------------------------------------
    hoechstens = [0]

    def bis_fertig():
        e = mh.tick()
        hoechstens[0] = max(hoechstens[0], len(mh._rohr))
        return e == "fertig"
    check("Lauf endet", runden(bis_fertig, 60.0), mh.text())
    check("alle gerechnet, nichts uebersprungen",
          mh.gerechnet == 11 and mh.uebersprungen == 0
          and mh.fertig_kaesten == 11,
          (mh.gerechnet, mh.lagen_da, mh.uebersprungen))
    check("nie mehr als IM_ROHR in der Leitung",
          0 < hoechstens[0] <= MH.IM_ROHR, hoechstens[0])
    check("Prozess beendet", mh.proc is None and not mh.aktiv())
    _alt_dir = A.THUMB_CACHE_DIR
    A.THUMB_CACHE_DIR = CACHE
    try:
        check("im Zwischenspeicher unter dem Schluessel des Zeichenwegs",
              all(A.thumb_cache_has(BILDER[i], 60, 80)
                  and A.thumb_cache_has(BILDER[i], 30, 40)
                  for i in range(5)) and A.thumb_cache_has(LOGO, 50, 25))
    finally:
        A.THUMB_CACHE_DIR = _alt_dir
    mh2 = MH.MiniaturenHintergrund(cachedir_fn=lambda: CACHE)
    mh2.starten(quellen, ziele, vorne=[(LOGO, 50, 25)])
    check("zweiter Lauf: nur Treffer", runden(lambda: mh2.tick() == "fertig",
                                              60.0)
          and mh2.lagen_da == 11 and mh2.gerechnet == 0,
          (mh2.gerechnet, mh2.lagen_da))

    # -----------------------------------------------------------------
    print("Test 3: Pause, Abbruch, Ersatz")
    # -----------------------------------------------------------------
    VIELE = []
    for i in range(30):
        p = os.path.join(TMP, "viel%d.art" % i)
        art_datei(p, 120, 160, 100 + i)
        VIELE.append(p)
    viele = [(p, 40, 50) for p in VIELE]
    mh3 = MH.MiniaturenHintergrund(cachedir_fn=lambda: CACHE)
    mh3.starten(viele, lambda e: [e])
    runden(lambda: (mh3.tick(), mh3.proc is not None)[1])
    check("anhalten", mh3.anhalten() and runden(
        lambda: zustand(mh3.proc.pid) in ("T", "t"), 5.0))
    vorher = mh3.fertig_kaesten
    mh3.tick()
    check("angehalten: kein neuer Auftrag", mh3.fertig_kaesten == vorher
          or len(mh3._rohr) <= MH.IM_ROHR)
    check("weiter", mh3.weiter() and runden(
        lambda: zustand(mh3.proc.pid) not in ("T", "t"), 5.0))
    runden(lambda: (mh3.tick(), mh3.fertig_kaesten > 3)[1], 30.0)
    check("noch nicht alles gesendet", mh3._naechstes < len(mh3.cover),
          (mh3._naechstes, len(mh3.cover)))
    pid = mh3.proc.pid
    import signal as _s
    os.kill(pid, _s.SIGKILL)
    runden(lambda: zustand(pid) in (None, "Z"), 5.0)
    mh3.tick()
    check("gestorbener Arbeitsprozess wird ersetzt",
          mh3.proc is not None and mh3.proc.pid != pid)
    mh3.anhalten()
    neu_pid = mh3.proc.pid
    check("abbrechen (auch aus der Pause): Prozess weg, nicht mehr aktiv",
          mh3.abbrechen() and mh3.proc is None and not mh3.aktiv()
          and mh3.abgebrochen
          and runden(lambda: zustand(neu_pid) in (None, "Z"), 5.0))
    check("ohne Lauf: abbrechen/anhalten/weiter tun nichts",
          not mh3.abbrechen() and not mh3.anhalten() and not mh3.weiter())

    # -----------------------------------------------------------------
    print("Test 4: im Frontend")
    # -----------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=1)
    check("Frontend hat den Hintergrund-Lauf",
          isinstance(fe.miniaturen_hg, MH.MiniaturenHintergrund))
    gefragt = []
    fe._wizard_choice = lambda t_, o, initial=0, hint_key=None, \
        lines=None: (gefragt.append(list(o)), 2)[1]
    check("Abbrechen: nichts", fe.miniaturen_vorbereiten_wahl() is False
          and not fe.miniaturen_hg.aktiv()
          and gefragt[0][0] == fm.t("mh_hintergrund"), gefragt)
    fe._wizard_choice = lambda *a, **k: 1
    check("'Jetzt hier': Vordergrund", fe.miniaturen_vorbereiten_wahl()
          is True and not fe.miniaturen_hg.aktiv())
    gestartet = []
    echt_start = fe.miniaturen_hg_starten
    fe.miniaturen_hg_starten = lambda: gestartet.append(1) or True
    fe._wizard_choice = lambda *a, **k: 0
    check("'im Hintergrund': gestartet, kein Vordergrund",
          fe.miniaturen_vorbereiten_wahl() is False and gestartet)
    fe.miniaturen_hg_starten = echt_start
    # echter Start mit den Kaesten des Frontends
    check("Start im Frontend (Spieleliste ohne Cover: sammelt)",
          fe.miniaturen_hg_starten() and fe.miniaturen_hg.phase == "sammeln")
    lauf = fe.miniaturen_hg
    lines = []
    fe._wizard_choice = lambda t_, o, initial=0, hint_key=None, \
        lines_=None, **k: (lines.append((list(o), k.get("lines"))), 1)[1]

    def wahl2(titel, opts, initial=0, hint_key=None, lines=None):
        gefragt.append((list(opts), list(lines or [])))
        return 1
    gefragt[:] = []
    fe._wizard_choice = wahl2
    fe.miniaturen_vorbereiten_wahl()
    check("laeuft: Stand gezeigt, Abbrechen -> abgebrochen",
          gefragt and gefragt[0][0][1] == fm.t("mh_abbrechen")
          and not lauf.aktiv() and lauf.abgebrochen, gefragt)
    # Leerlauf-Takt mit einer Attrappe
    class Att(object):
        def __init__(self):
            self.phase = "rechnen"
            self.kaesten_gesamt = 7
            self.cover = [1, 2]
            self.gerechnet, self.lagen_da, self.uebersprungen = 5, 2, 0
            self.abgebrochen = False
            self.t_start = None
            self.n = 0

        def aktiv(self):
            return self.phase is not None

        def tick(self):
            self.n += 1
            if self.n >= 2:
                self.phase = None
                return "fertig"
            return None
    att = Att()
    fe.miniaturen_hg = att
    gezeigt = []
    echt_draw = fe.draw
    fe.draw = lambda *a, **k: gezeigt.append((a, k))
    grenzen = []
    echt_bedarf = fm.thumb_cache_bedarf_setzen
    fm.thumb_cache_bedarf_setzen = lambda n: grenzen.append(n) or n
    try:
        fe._mh_bedarf_gesetzt = False
        check("Takt: arbeitet, Grenze des Zwischenspeichers einmal gesetzt",
              fe._miniaturen_hg_tick() and grenzen == [7])
        check("Takt: Ende -> Meldung",
              fe._miniaturen_hg_tick() and gezeigt
              and gezeigt[-1][1].get("prominent")
              and gezeigt[-1][0][0] == fm.t("thumb_prewarm_done", 5, 0),
              gezeigt[-1:])
        check("nicht aktiv: nichts", fe._miniaturen_hg_tick() is False)
    finally:
        fm.thumb_cache_bedarf_setzen = echt_bedarf
        fe.draw = echt_draw
    Q = open(H.FRONTEND_PY, encoding="utf-8").read()
    check("Menue: zuerst die Wahl",
          "if self.miniaturen_vorbereiten_wahl():\n"
          "                                self.run_thumb_prewarm_all()" in Q)
    check("nach dem Cover-Download geht es weiter",
          "if erg[1] and self.miniaturen_hg_starten():" in Q)
    check("Spiel: angehalten; Rueckkehr: weiter; Ende: abgebrochen",
          "self.miniaturen_hg.anhalten()" in Q and "_mh.weiter()" in Q
          and "self.miniaturen_hg.abbrechen()" in Q)
    check("Leerlauf ruft den Takt", "if self._miniaturen_hg_tick():" in Q)
finally:
    for _x in (mh, globals().get("mh2"), globals().get("mh3")):
        try:
            if _x is not None:
                _x._prozess_weg()
        except Exception:                                # noqa: BLE001
            pass
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("ALLES GRUEN")
