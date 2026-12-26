#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend haelt still, solange ein MiSTer-Skript laeuft (Build 398).

NUTZER (Cirdan): Update All aus MiSTers OSD gestartet - Dragend "klingt
sich ein und startet die Ordner Suche", die Dialoge sind "nicht
wegklickbar", und Update All "sieht man nicht mehr".

GEPRUEFT WIRD (mit einem nachgebauten /proc):
  1. laufende_skripte(): ein Skript, das MiSTer gestartet hat (sh -c
     /media/fat/Scripts/update_all.sh, Kind des MiSTer-Prozesses), samt
     Enkel (python); NICHT: ein Dienst aus Scripts, der an init haengt
     (zaparoo), was Dragend selbst startet, Dragend selbst, wenn es aus
     Scripts gestartet wurde (Vorfahr); ohne MiSTer-Prozess nichts.
     Auch MiSTer_RA als Hauptprogramm.
  2. SkriptWache: hoechstens einmal je Takt, "sofort" schaut sofort.
  3. Hauptschleife: waehrend des Skripts kein Bild, Tasten frei, Musik
     aus; danach back_to_frontend() und Musik wieder an.
  4. open_osd(): die Tasten des Skripts (B, Esc) holen Dragend NICHT
     zurueck, das Zeitlimit ruht; nach dem Skript wieder wie bisher.
  5. RA: die vorgeschlagenen Schalter (Erfolgs-Popup, Startbox)
     erscheinen nur, wenn ein RA-Programm sie kennt; Vorgabe AN.

Ausfuehren:
    python3 tools/test_skript_wache.py
"""
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.skript_wache as SKW                            # noqa: E402
import fe.ra_settings as R                               # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="skw_")


def proc_bauen(name, prozesse):
    """prozesse: {pid: (comm, ppid, [argv])}"""
    wurzel = os.path.join(TMP, name)
    os.makedirs(wurzel)
    for pid, (comm, ppid, argv) in prozesse.items():
        d = os.path.join(wurzel, str(pid))
        os.makedirs(d)
        with open(os.path.join(d, "stat"), "w") as f:
            f.write("%d (%s) S %d 1 1 0 -1\n" % (pid, comm, ppid))
        with open(os.path.join(d, "cmdline"), "wb") as f:
            f.write(b"".join(a.encode() + b"\x00" for a in argv))
    os.makedirs(os.path.join(wurzel, "self"))          # kein Prozess
    return wurzel


try:
    # -----------------------------------------------------------------
    print("Test 1: welche Skripte laufen")
    # -----------------------------------------------------------------
    GRUND = {
        1: ("init", 0, ["/sbin/init"]),
        100: ("MiSTer", 1, ["/media/fat/MiSTer"]),
        300: ("zaparoo.sh", 1, ["/bin/bash", "/media/fat/Scripts/zaparoo.sh",
                               "-service"]),
        400: ("python3", 1, ["python3", "/media/fat/frontend/frontend.py"]),
        401: ("sh", 400, ["/bin/sh", "-c",
                          "/media/fat/Scripts/update_all.sh --boxart"]),
    }
    p0 = proc_bauen("ruhig", GRUND)
    check("nichts aus dem OSD: leer (zaparoo-Dienst an init, Dragends "
          "eigenes Kind zaehlen nicht)",
          SKW.laufende_skripte(p0, eigene=400) == [])
    mit = dict(GRUND)
    mit[200] = ("sh", 100, ["/bin/sh", "-c",
                            "/media/fat/Scripts/update_all.sh"])
    mit[201] = ("python3", 200, ["python3", "/tmp/update_all.pyz"])
    p1 = proc_bauen("update_all", mit)
    check("Update All aus dem OSD: erkannt",
          SKW.laufende_skripte(p1, eigene=400) == ["update_all.sh"],
          SKW.laufende_skripte(p1, eigene=400))
    nur_enkel = dict(mit)
    nur_enkel[200] = ("bash", 100, ["bash"])
    nur_enkel[201] = ("python3", 200, ["python3",
                                       "/media/fat/Scripts/.config/x.py"])
    check("auch ein Enkel mit Scripts-Pfad",
          SKW.laufende_skripte(proc_bauen("enkel", nur_enkel), eigene=400)
          == ["x.py"])
    selbst = dict(GRUND)
    selbst[500] = ("sh", 100, ["/bin/sh", "-c",
                               "/media/fat/Scripts/dragend.sh"])
    selbst[400] = ("python3", 500, ["python3", "frontend.py"])
    check("Dragend selbst aus Scripts gestartet: zaehlt nicht (Vorfahr)",
          SKW.laufende_skripte(proc_bauen("selbst", selbst), eigene=400)
          == [])
    ohne = dict(mit)
    del ohne[100]
    check("ohne MiSTer-Prozess: nichts",
          SKW.laufende_skripte(proc_bauen("ohne", ohne), eigene=400) == [])
    ra = dict(mit)
    ra[100] = ("MiSTer_RA", 1, ["/media/fat/MiSTer_RA"])
    check("MiSTer_RA als Hauptprogramm: ebenso",
          SKW.laufende_skripte(proc_bauen("ra", ra), eigene=400)
          == ["update_all.sh"])
    check("/proc nicht lesbar: nichts, kein Fehler",
          SKW.laufende_skripte(os.path.join(TMP, "gibtsnicht")) == [])

    # -----------------------------------------------------------------
    print()
    print("Test 2: die Wache schaut sparsam")
    # -----------------------------------------------------------------
    uhr = [0.0]
    w = SKW.SkriptWache(p0, takt=1.0, uhr=lambda: uhr[0])
    blicke = []
    _ab = SKW.aus_baum          # Build 464: die Wache merkt sich Prozesse
    SKW.aus_baum = lambda proc, _e, baum: blicke.append(proc) or _ab(
        proc, 400, baum)
    try:
        check("erster Blick: nichts", w.pruefen() is False)
        w.proc = p1
        uhr[0] = 0.5
        check("vor Ablauf des Takts: gemerkt, kein Blick",
              w.pruefen() is False and len(blicke) == 1)
        uhr[0] = 1.0
        check("nach dem Takt: Update All", w.pruefen() is True
              and w.laufend == ["update_all.sh"] and len(blicke) == 2)
        w.proc = p0
        check("'sofort': schaut sofort", w.pruefen(sofort=True) is False
              and len(blicke) == 3)
    finally:
        SKW.aus_baum = _ab

    # -----------------------------------------------------------------
    print()
    print("Test 3: die Hauptschleife haelt still")
    # -----------------------------------------------------------------
    class Wache(object):
        def __init__(self, folge):
            self.folge = list(folge)
            self.laufend = []

        def pruefen(self, sofort=False):
            an = self.folge.pop(0) if len(self.folge) > 1 else self.folge[0]
            self.laufend = ["update_all.sh"] if an else []
            return an

    fe = H.make_frontend(page=0)
    fe.SKRIPT_PAUSE_TAKT = 0
    log = []
    _log = fm.LOG
    fm.LOG = lambda text: log.append(text)
    ablauf = []
    fe._skriptwache = Wache([True, True, True, False])
    tasten = [None, "down"]
    fe.inp.read_action = lambda timeout=None, **k: tasten.pop(0) \
        if tasten else "down"
    fe.inp.grab = lambda on, ausser=None: ablauf.append(("grab", on))
    fe.inp.flush = lambda: ablauf.append("flush")
    fe.music.pause_for_core = lambda: ablauf.append("musik_aus")
    fe.music.resume_after_core = lambda: ablauf.append("musik_an")
    fe.back_to_frontend = lambda *a, **k: ablauf.append("zurueck")
    _draw = fe.draw
    fe.draw = lambda *a, **k: ablauf.append("draw")
    try:
        act = fe.next_action()
    finally:
        fe.draw = _draw
    vor_zurueck = ablauf[:ablauf.index("zurueck")] if "zurueck" in ablauf \
        else ablauf
    check("waehrend des Skripts: Musik aus, Tasten frei, kein Bild",
          vor_zurueck[:2] == ["musik_aus", ("grab", False)]
          and "draw" not in vor_zurueck and vor_zurueck.count("flush") >= 2,
          ablauf)
    check("danach: Musik an, back_to_frontend, dann geht es weiter",
          "musik_an" in ablauf and ablauf.count("zurueck") == 1
          and act == "down", (act, ablauf))
    check("ins Log: Beginn mit Name, Ende",
          any("MiSTer-Skript laeuft (update_all.sh)" in z for z in log)
          and any("MiSTer-Skript beendet" in z for z in log), log[-3:])

    # -----------------------------------------------------------------
    print()
    print("Test 4: open_osd - die Tasten des Skripts holen nicht zurueck")
    # -----------------------------------------------------------------
    fe2 = H.make_frontend(page=0)
    ablauf = []
    fe2._anzeige_messen = lambda: 100.0
    fe2.inp.inject = lambda *a, **k: None
    fe2.inp.flush = lambda: ablauf.append("flush")
    fe2.inp.grab = lambda on, ausser=None: None
    fe2.music.pause_for_core = lambda: None
    fe2.music.resume_after_core = lambda: None
    fe2.back_to_frontend = lambda *a, **k: ablauf.append("zurueck")
    fe2.draw = lambda *a, **k: None
    fe2._rueckkehr_wache_stoppen = lambda: None
    fe2.OSD_WARTEN_MAX = 2.0
    _sleep = fm.time.sleep
    fm.time.sleep = lambda d: None
    # Skript laeuft 4 Runden, darin B, Esc und Zeit ueber das Limit;
    # danach B = Rueckkehr wie bisher
    laeuft = [False, True, True, True, True, False, False, False]
    fe2._skriptwache = Wache(laeuft)
    folge = [None, "back", "exit", None, None, None, "back"]

    def lesen(timeout=None, **k):
        H.NOW[0] += 1.0
        ablauf.append(("taste", folge[0] if folge else None))
        return folge.pop(0) if folge else "back"
    fe2.inp.read_action = lesen
    try:
        fe2.open_osd()
    finally:
        fm.time.sleep = _sleep
    tasten_vor = [x for x in ablauf[:ablauf.index("zurueck")]
                  if isinstance(x, tuple)]
    check("B und Esc waehrend des Skripts: kein Zurueck, kein Zeitlimit "
          "(4 s > 2 s)", ablauf.count("zurueck") == 1
          and len(tasten_vor) == 7
          and not any("hole das Frontend selbst zurueck" in z
                      for z in log[-12:]), (ablauf, log[-6:]))
    check("ins Log: Skript erkannt, Skript beendet",
          any("open_osd: MiSTer-Skript laeuft" in z for z in log)
          and any("open_osd: MiSTer-Skript beendet" in z for z in log))
    fe3 = H.make_frontend(page=0)
    ablauf = []
    for k in ("_anzeige_messen",):
        setattr(fe3, k, lambda: 100.0)
    fe3.inp.inject = lambda *a, **k: None
    fe3.inp.flush = lambda: None
    fe3.inp.grab = lambda on, ausser=None: None
    fe3.music.pause_for_core = lambda: None
    fe3.music.resume_after_core = lambda: None
    fe3.back_to_frontend = lambda *a, **k: ablauf.append("zurueck")
    fe3.draw = lambda *a, **k: None
    fe3._rueckkehr_wache_stoppen = lambda: None
    fe3._skriptwache = Wache([False])
    folge3 = [None, "back"]
    fe3.inp.read_action = lambda timeout=None, **k: folge3.pop(0) \
        if folge3 else "back"
    fm.time.sleep = lambda d: None
    try:
        fe3.open_osd()
    finally:
        fm.time.sleep = _sleep
    check("ohne Skript wie bisher: B holt zurueck",
          ablauf == ["zurueck"] and folge3 == [])
    fm.LOG = _log

    # -----------------------------------------------------------------
    print()
    print("Test 5: RA - Erfolgs-Popup und Startbox (vorgeschlagen)")
    # -----------------------------------------------------------------
    FAT = os.path.join(TMP, "fat")
    os.makedirs(FAT)
    _alt = (R.RA_SETTINGS_FILE, R.FAT, R.MISTER_INI)
    R.RA_SETTINGS_FILE = os.path.join(FAT, "retroachievements.cfg")
    R.FAT, R.MISTER_INI = FAT, os.path.join(FAT, "MiSTer.ini")
    try:
        with open(R.RA_SETTINGS_FILE, "w") as f:
            f.write("username=x\npassword=geheim\n")
        with open(os.path.join(FAT, "MiSTer_RA"), "wb") as f:
            f.write(b"\x00popup_position\x00hardcore\x00")
        R._kennt_cache.clear()
        f4 = H.make_frontend(page=0)
        keys = [z[2] for z in f4._ra_settings_zeilen(None) if z[0] == "wert"]
        check("RA-Programm ohne die Schluessel (heute ueberall): keine Zeile",
              "show_unlock_popup" not in keys
              and "show_game_info" not in keys)
        with open(os.path.join(FAT, "MiSTer_RA"), "wb") as f:
            f.write(b"\x00show_unlock_popup\x00show_game_info\x00")
        R._kennt_cache.clear()
        zeilen = [z for z in f4._ra_settings_zeilen(None) if z[0] == "wert"]
        neu = [(z[2], z[4]) for z in zeilen
               if z[2] in ("show_unlock_popup", "show_game_info")]
        check("kennt es sie: beide Zeilen bei den Popups, Vorgabe AN",
              neu == [("show_unlock_popup", "AN"), ("show_game_info", "AN")],
              neu)
        check("umschalten schreibt nur die eine Zeile",
              R.schalter_umschalten("show_game_info",
                                    R.standard_fuer("show_game_info")) is False
              and open(R.RA_SETTINGS_FILE).read()
              == "username=x\npassword=geheim\nshow_game_info=0\n")
    finally:
        R.RA_SETTINGS_FILE, R.FAT, R.MISTER_INI = _alt
        R._kennt_cache.clear()
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
