#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cover im Hintergrund laden (Build 435).

NUTZER: was neue Leute abschreckt, ist unter anderem "das lange ...
boxarts herunterladen". Der Download lief nur im Vordergrund; jetzt
laeuft mister_boxart.py auf Wunsch als eigener Prozess mit niedrigster
Prioritaet, das Frontend bleibt bedienbar.

GEPRUEFT WIRD (mit einem echten Prozess, der wie mister_boxart.py
schreibt):
  1. Start, Fortschritt (System, [n/m], "Fertig: ..."), fertige Systeme,
     Ende mit Ergebnis; Kommandozeile mit nice/ionice und -u; kein
     zweiter Start; Fehler beim Start ohne Ausnahme.
  2. Anhalten (Prozess steht: Zustand T) und Weiter; Abbrechen ueber
     SIGINT - das Programm schreibt zu Ende und meldet sich ab.
  3. Frontend: der Leerlauf-Takt vergisst den Index fertiger Systeme und
     meldet das Ende; der Menuepunkt bietet "im Hintergrund" zuerst,
     zeigt einen laufenden Download und bricht ihn auf Wunsch ab; die
     Einrichtung startet ihn im Hintergrund; Spiel = Pause, Rueckkehr =
     weiter, Beenden = sauber abbrechen.
  4. cover_ordner_neu(): Index dieses Systems weg, andere bleiben.

Ausfuehren:
    python3 tools/test_cover_laden_435.py
"""
import os
import shutil
import sys
import tempfile
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.cover_laden as CL                              # noqa: E402
import fe.art as A                                       # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="cl435_")

# Ein Programm, das schreibt wie mister_boxart.py. Ueber eine Datei
# gesteuert: solange "warten" existiert, wartet es vor dem Ende.
ATTRAPPE = os.path.join(TMP, "boxart_attrappe.py")
with open(ATTRAPPE, "w") as f:
    f.write('''import os, sys, time
warten = os.path.join(os.path.dirname(os.path.abspath(__file__)), "warten")
try:
    print("Profil: %s -> /x" % sys.argv[1])
    print("== NES: 10 Eintraege, 4 schon da (davon 0 von update_all), 6 ohne Cover")
    print("  Fallback (NES): 6 ROMs ueber thumbnails.libretro.com ...")
    for i in range(1, 7):
        print("    [%3d/%3d] Spiel %d" % (i, 6, i))
    print("== SNES: 5 Eintraege, 2 schon da (davon 0 von update_all), 3 ohne Cover")
    print("    [  1/  3] Super Spiel")
    sys.stdout.flush()
    while os.path.exists(warten):
        time.sleep(0.02)
    print("    [  3/  3] Letztes")
    print("")
    print("Fertig: 15 ROMs, 9 neu, 6 vorhanden (davon 0 von update_all), 0 ohne Cover")
    print("Gesamtzeit: 0.1 Minuten")
except KeyboardInterrupt:
    print("Abgebrochen - beim naechsten Start geht es dort weiter.")
''')


def zustand(pid):
    try:
        with open("/proc/%d/stat" % pid) as f:
            return f.read().rsplit(")", 1)[1].split()[0]
    except OSError:
        return None


def warten_bis(bedingung, sekunden=5.0):
    """In Runden gezaehlt, NICHT ueber time.monotonic(): der Pruefstand
    friert diese Uhr ein (tools/_harness.py)."""
    for _ in range(int(sekunden / 0.02)):
        if bedingung():
            return True
        time.sleep(0.02)
    return bedingung()


WARTEN = os.path.join(TMP, "warten")
LOG = os.path.join(TMP, "laden.log")

try:
    # -----------------------------------------------------------------
    print("Test 1: Start, Fortschritt, Ende")
    # -----------------------------------------------------------------
    open(WARTEN, "w").close()
    cl = CL.CoverLaden(programm=ATTRAPPE, log_datei=LOG)
    befehl = cl.befehl("hd")
    check("Kommandozeile: -u, Programm, Profil",
          befehl[-3:] == ["-u", ATTRAPPE, "hd"], befehl)
    if shutil.which("nice"):
        check("mit nice 19", "nice" in befehl and "19" in befehl, befehl)
    try:
        cl.starten("xx")
        check("falsches Profil wird abgelehnt", False)
    except ValueError:
        check("falsches Profil wird abgelehnt", True)
    check("Start", cl.starten("hd") and cl.laeuft())
    check("kein zweiter Start", cl.starten("hd") is False)
    warten_bis(lambda: (cl.pruefen(), cl.schritt == (1, 3))[1])
    check("System und Schritt gelesen", cl.system == "SNES"
          and cl.schritt == (1, 3), (cl.system, cl.schritt))
    check("NES als fertig gemeldet", cl.systeme_fertig == ["NES"],
          cl.systeme_fertig)
    check("Menuetext", cl.text() == "SNES 1/3", cl.text())
    fertig, beendet = cl.pruefen()
    check("kein zweites Mal gemeldet", fertig == [] and not beendet)
    os.remove(WARTEN)
    alle = []
    ende = [False]

    def _fertig():
        f, b = cl.pruefen()
        alle.extend(f)
        ende[0] = ende[0] or b
        return ende[0]
    warten_bis(_fertig)
    check("Ende erkannt, SNES zuletzt fertig", ende[0] and alle == ["SNES"],
          alle)
    check("Ergebnis gelesen", cl.ergebnis == (15, 9, 6, 0), cl.ergebnis)
    check("Code 0, nicht abgebrochen", cl.rc == 0 and not cl.abgebrochen)
    check("Menuetext leer, wenn er nicht laeuft", cl.text() == "")

    # -----------------------------------------------------------------
    print("Test 2: Pause und Abbruch")
    # -----------------------------------------------------------------
    open(WARTEN, "w").close()
    cl2 = CL.CoverLaden(programm=ATTRAPPE, log_datei=LOG)
    cl2.starten("sd")
    warten_bis(lambda: (cl2.pruefen(), cl2.system == "SNES")[1])
    check("anhalten", cl2.anhalten() and warten_bis(
        lambda: zustand(cl2.proc.pid) in ("T", "t")),
        zustand(cl2.proc.pid))
    check("zweimal anhalten: nichts", cl2.anhalten() is False)
    check("weiter", cl2.weiter() and warten_bis(
        lambda: zustand(cl2.proc.pid) not in ("T", "t")),
        zustand(cl2.proc.pid))
    cl2.anhalten()
    check("abbrechen (auch aus der Pause)", cl2.abbrechen()
          and not cl2.angehalten)
    ende2 = [False]
    warten_bis(lambda: (ende2.__setitem__(0, ende2[0] or cl2.pruefen()[1]),
                        ende2[0])[1])
    with open(LOG) as f:
        inhalt = f.read()
    check("Programm hat sich sauber abgemeldet",
          ende2[0] and "Abgebrochen" in inhalt and cl2.abgebrochen, inhalt[-80:])
    os.remove(WARTEN)
    # Ein Download aus einer frueheren Sitzung laeuft noch
    open(WARTEN, "w").close()
    alt_cl = CL.CoverLaden(programm=ATTRAPPE, log_datei=LOG)
    alt_cl.starten("hd")
    neu_cl = CL.CoverLaden(programm=ATTRAPPE, log_datei=LOG)
    check("frueherer Download laeuft: kein zweiter",
          neu_cl.fremd_laeuft() and neu_cl.starten("hd") is False)
    check("der eigene zaehlt nicht als fremd", not alt_cl.fremd_laeuft())
    alt_cl.abbrechen()
    warten_bis(lambda: alt_cl.pruefen()[1] or not alt_cl.laeuft())
    alt_cl.proc.wait(5)
    check("danach wieder startbar", not neu_cl.fremd_laeuft())
    os.remove(WARTEN)

    def kaputt(*a, **k):
        raise OSError("kein Programm")
    cl3 = CL.CoverLaden(programm=ATTRAPPE, log_datei=LOG, popen=kaputt)
    check("Start scheitert: False, keine Ausnahme",
          cl3.starten("hd") is False and not cl3.laeuft())
    cl4 = CL.CoverLaden(programm=ATTRAPPE,
                        log_datei=os.path.join(TMP, "gibts", "nicht.log"))
    check("Log nicht schreibbar: False", cl4.starten("hd") is False)
    check("ohne Prozess: anhalten/weiter/abbrechen tun nichts",
          not cl4.anhalten() and not cl4.weiter() and not cl4.abbrechen())

    # -----------------------------------------------------------------
    print("Test 3: im Frontend")
    # -----------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=0)
    check("Frontend hat einen CoverLaden",
          isinstance(fe.cover_laden, CL.CoverLaden))

    class Attrappe(object):
        def __init__(self):
            self.proc = object()
            self.laeuft_wert = True
            self.antworten = [(["NES"], False), (["SNES"], True)]
            self.ergebnis = (15, 9, 6, 2)
            self.rc = 0
            self.abgebrochen = False
            self.aufrufe = []

        def pruefen(self):
            self.aufrufe.append("pruefen")
            return self.antworten.pop(0) if self.antworten else ([], False)

        def laeuft(self):
            return self.laeuft_wert

        def text(self):
            return "SNES 1/3"

        def starten(self, profil):
            self.aufrufe.append(("starten", profil))
            return True

        def abbrechen(self):
            self.aufrufe.append("abbrechen")
            return True

    att = Attrappe()
    fe.cover_laden = att
    vergessen = []
    echt_neu = fm.cover_ordner_neu
    fm.cover_ordner_neu = vergessen.append
    gezeigt = []
    echt_draw = fe.draw
    fe.draw = lambda *a, **k: gezeigt.append((a, k))
    try:
        fe._cover_laden_zuletzt = 0.0
        check("Takt 1: NES fertig -> Index vergessen",
              fe._cover_laden_tick(jetzt=100.0) and vergessen == ["NES"])
        check("Takt zu frueh: nichts",
              fe._cover_laden_tick(jetzt=100.5) is False
              and att.aufrufe.count("pruefen") == 1)
        check("Takt 2: SNES fertig, Ende -> Meldung",
              fe._cover_laden_tick(jetzt=101.2)
              and vergessen == ["NES", "SNES"]
              and gezeigt and gezeigt[-1][1].get("prominent")
              and gezeigt[-1][0][0] == fm.t("cl_fertig_mh", 9, 2),
              gezeigt[-1:])
        check("Build 436: danach laufen die Miniaturen im Hintergrund",
              fe.miniaturen_hg.aktiv())
        fe.miniaturen_hg.abbrechen()
        check("danach kein Prozess mehr", att.proc is None
              and fe._cover_laden_tick(jetzt=200.0) is False)
        # Menuepunkt: laeuft -> Stand, Abbrechen
        att2 = Attrappe()
        fe.cover_laden = att2
        gefragt = []

        def wahl(titel, opts, initial=0, hint_key=None, lines=None):
            gefragt.append((list(opts), list(lines or [])))
            return 1
        fe._wizard_choice = wahl
        fe.boxart_nachladen()
        check("laeuft: Stand gezeigt, Abbrechen gewaehlt -> abgebrochen",
              gefragt and fm.t("cl_laeuft", "SNES 1/3") in gefragt[0][1]
              and "abbrechen" in att2.aufrufe, gefragt)
        # laeuft nicht: "im Hintergrund" steht zuerst
        att2.laeuft_wert = False
        gefragt[:] = []
        fe._wizard_choice = lambda t_, o, initial=0, hint_key=None, \
            lines=None: (gefragt.append(list(o)), 0)[1]
        r = fe.boxart_nachladen()
        check("Hintergrund zuerst, gestartet mit HD-Profil, kein Neuscan",
              gefragt and gefragt[0][0] == fm.t("cl_hintergrund")
              and ("starten", "hd") in att2.aufrufe and r is False,
              (gefragt, att2.aufrufe))
    finally:
        fm.cover_ordner_neu = echt_neu
        fe.draw = echt_draw

    Q = open(H.FRONTEND_PY, encoding="utf-8").read()
    rc = Q[Q.index("    def run_core("):]
    rc = rc[:rc.index("\n    def ", 10)]
    check("Spiel: Download angehalten, vor dem Abraeumen und dem Start",
          "self.cover_laden.anhalten()" in rc
          and rc.index("self.cover_laden.anhalten()")
          < rc.index("PREWARMER.beenden()") < rc.index("launch_core(path)"))
    bf = Q[Q.index("    def back_to_frontend("):]
    bf = bf[:bf.index("\n    def ", 10)]
    check("Rueckkehr: weiter", "_cl.weiter()" in bf)
    check("Beenden: sauber abbrechen",
          "self.logo_lader.beenden()\n        # Build 435" in Q
          and "self.cover_laden.abbrechen()\n" in Q)
    wz = Q[Q.index("    def run_setup_wizard("):Q.index("    def _active_vt(")]
    check("Einrichtung: Hintergrund zuerst, startet den CoverLaden",
          '[t("cl_hintergrund"), t("wizard_download_now"),' in wz
          and "self.cover_laden.starten(profile)" in wz)
    check("Leerlauf ruft den Takt", "if self._cover_laden_tick():" in Q)

    # -----------------------------------------------------------------
    print("Test 4: cover_ordner_neu()")
    # -----------------------------------------------------------------
    A._art_index_cache[(A.ART_HD, "SNES")] = {"x": "x.png"}
    A._art_index_cache[(A.ART_BASE, "SNES")] = {"x": "x.png"}
    A._art_index_cache[(A.ART_HD, "NES")] = {"y": "y.png"}
    A._thumb_fehlt.add("/irgendwo")
    A.cover_ordner_neu("SNES")
    check("SNES-Index weg (beide Profile), NES bleibt",
          (A.ART_HD, "SNES") not in A._art_index_cache
          and (A.ART_BASE, "SNES") not in A._art_index_cache
          and (A.ART_HD, "NES") in A._art_index_cache)
    check("gemerktes Nein vergessen", "/irgendwo" not in A._thumb_fehlt)
    A._art_index_cache.pop((A.ART_HD, "NES"), None)
finally:
    # Kein Prozess bleibt zurueck - auch wenn ein Test oben scheiterte
    # (angehalten oder wartend).
    import signal as _sig
    for _n in ("cl", "cl2", "alt_cl", "neu_cl"):
        _c = globals().get(_n)
        _p = getattr(_c, "proc", None)
        if _p is not None and _p.poll() is None:
            try:
                os.kill(_p.pid, _sig.SIGKILL)
                _p.wait(2)
            except Exception:                            # noqa: BLE001
                pass
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("ALLES GRUEN")
