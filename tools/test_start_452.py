#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 452: beim Einschalten zuerst das Menue, dann der Rest.

BEFUND (Bench 36): 10,5 s bis bedienbar, davon 5,4 s in "Rest des Aufbaus"
und "Intro und erstes Menuebild" - waehrend nebenbei der RA-Abruf, die Town,
die Verwaltung, der Stream-Server und das Vorwaermen starteten.

  1  vor dem ersten Menuebild startet nichts davon
  2  der Nachzug: Reihenfolge, Bedienpause, Fehler, nur einmal
  3  Verwaltung und Stream kommen wirklich hoch
  4  der ROM-Waechter nimmt beim Start den Fingerabdruck des Einlesens
  5  die Speicherbereinigung ist aus und danach wieder an
  6  die Teile des Starts im Bench
"""
import gc
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.romwacht as RW                                        # noqa: E402
import fe.scan as SCAN                                          # noqa: E402

fm = H.fm
fehler = []
ECHT_SCHLAF = time.sleep


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


def bis(frage, sekunden=8.0):
    ende = time.perf_counter() + sekunden
    while not frage() and time.perf_counter() < ende:
        ECHT_SCHLAF(0.01)
    return bool(frage())


def freier_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


TMP = tempfile.mkdtemp()
try:
    print("Test 1: vor dem ersten Menuebild")
    spur = []
    _ra = fm.ra_enabled, fm.fetch_ra_progress_bounded, fm._art_index
    fm.ra_enabled = lambda: True
    fm.get_ntp_sync_ok = lambda: True
    fm.fetch_ra_progress_bounded = lambda **k: spur.append("ra")
    fm._art_index = lambda basis, sk, *a, **k: spur.append("cover")
    fm.VW.an = lambda *a: True
    fm.STREAM_ENABLED_FILE = os.path.join(TMP, "stream_an")
    open(fm.STREAM_ENABLED_FILE, "w").close()
    _herz = fm.TOWN.Town.herzschlag_starten
    fm.TOWN.Town.herzschlag_starten = lambda self: spur.append("town")

    class Server(object):
        gut = True

        def __init__(self, *a, **k):
            pass

        def start(self):
            spur.append("stream")
            return self.gut

        def publish(self, st):
            pass
    _ss = fm.StreamServer
    fm.StreamServer = Server
    _scan = fm.scan_games
    fm.scan_games = lambda **k: [("SNES", {"folders": {}, "items": [
        ("A", "game", ("/x/A.sfc", ".sfc", "SNES", "_Console/SNES",
                       (2, "f", 1)))]}, "SNES")]
    fe = H.make_frontend(page=0)
    fm.scan_games = _scan
    fe._verwaltung_starten_innen = lambda: spur.append("verwaltung")
    ECHT_SCHLAF(0.3)
    check("nichts davon laeuft schon im Aufbau", spur == [], spur)
    check("Verwaltung und Stream gibt es noch nicht",
          fe.stream is None and fe.verwaltung is None)
    check("kein RA-Neuversuch, solange der Abruf aussteht",
          fe._ra_retry_next > H.NOW[0] + 1000)

    # run() bis zum ersten Bild
    folge = []

    class Schluss(Exception):
        pass
    fe.play_boot_animation = lambda: folge.append("logo")
    fe._show_max_level_boot_effect = lambda: None
    fe.draw = lambda *a, **k: folge.append("bild %d" % len(spur))
    _wiz = fm.setup_wizard_done
    fm.setup_wizard_done = lambda: (_ for _ in ()).throw(Schluss())
    gc.disable()
    fe._last_input_time = H.NOW[0] - 5
    try:
        fe.run()
    except Schluss:
        pass
    fm.setup_wizard_done = _wiz
    check("run(): Logo, Menuebild, und bis dahin nichts nebenbei",
          folge == ["logo", "bild 0"], folge)
    check("danach die Speicherbereinigung wieder an", gc.isenabled())
    kats = sum(1 for c in fe.cats if c[2])
    bis(lambda: len(spur) >= 4 + 2 * kats)
    check("  die Cover-Ordner auch", kats and spur.count("cover") == 2 * kats,
          (kats, spur))
    check("danach alles, der Reihe nach: RA, Town, Cover, Stream, "
          "Verwaltung", [s for i, s in enumerate(spur)
                         if s != "cover" and s not in spur[:i]]
          == ["ra", "town", "stream", "verwaltung"]
          and spur.count("ra") == 1, spur)
    check("RA: ab jetzt gelten wieder 4 Sekunden bis zum Neuversuch",
          abs(fe._ra_retry_next - H.NOW[0] - 4.0) < 0.01)
    check("der Stream-Server ist da", isinstance(fe.stream, Server))
    n = len(spur)
    check("ein zweites Mal: nein", not fe._nachzug_starten())
    ECHT_SCHLAF(0.5)
    check("  und nichts doppelt", len(spur) == n)

    print("Test 2: der Nachzug")
    Server.gut = False
    fe = H.make_frontend(page=0)
    fe._stream_beim_start()
    check("Stream-Port belegt: kein Stream, kein Absturz",
          fe.stream is None)
    spur.clear()
    fe._nachzug = [("kaputt", lambda: 1 / 0),
                   ("danach", lambda: spur.append("danach"))]
    fe._last_input_time = H.NOW[0] - 5
    fe._nachzug_starten()
    check("ein Schritt kracht: die anderen kommen trotzdem",
          bis(lambda: "danach" in spur) and "town" in spur, spur)
    fe = H.make_frontend(page=0)
    spur.clear()
    fe._nachzug = []
    fe._last_input_time = H.NOW[0]
    fe._nachzug_starten()
    ECHT_SCHLAF(0.9)
    check("wird gerade bedient: es wartet", spur == [], spur)
    fe._last_input_time = H.NOW[0] - 5
    check("  und laeuft in der Pause", bis(lambda: spur == ["town"]), spur)
    fe = H.make_frontend(page=0)
    spur.clear()
    fe._nachzug = []
    fe.NACHZUG_VORTRITT = 5
    fe._last_input_time = H.NOW[0]
    fe._nachzug_starten()
    check("Taste dauernd gehalten: irgendwann trotzdem",
          bis(lambda: spur == ["town"]), spur)

    print("Test 3: die Verwaltung")
    fm.StreamServer = _ss
    os.remove(fm.STREAM_ENABLED_FILE)
    fm.VW.PORT = freier_port()
    fe = H.make_frontend(page=0)
    check("steht im Nachzug", [n for n, _f in fe._nachzug]
          == ["RA-Abruf", "Kategorie-Logos", "Cover-Ordner vorwaermen",
              "Fremde Programme", "Verwaltung"],
          [n for n, _f in fe._nachzug])
    erg = []
    faeden = [threading.Thread(target=lambda: erg.append(
        fe._verwaltung_starten())) for _ in range(4)]
    for f in faeden:
        f.start()
    for f in faeden:
        f.join(20)
    check("viermal zugleich gestartet: eine laeuft", erg == [True] * 4
          and fe.verwaltung is not None and fe.verwaltung.laeuft(), erg)
    try:
        s = socket.create_connection(("127.0.0.1", fm.VW.PORT), 3)
        s.close()
        da = True
    except OSError:
        da = False
    check("  und antwortet", da)
    fe._verwaltung_stoppen()
    check("  und laesst sich beenden", fe.verwaltung is None)
    fm.VW.an = lambda *a: False
    fe = H.make_frontend(page=0)
    check("ausgeschaltet: steht nicht im Nachzug",
          "Verwaltung" not in [n for n, _f in fe._nachzug]
          and "Stream-Server" not in [n for n, _f in fe._nachzug])
    fm.ra_enabled = lambda: False
    fe = H.make_frontend(page=0)
    check("ohne RetroAchievements: kein Abruf",
          [n for n, _f in fe._nachzug] == ["Kategorie-Logos",
                                          "Cover-Ordner vorwaermen",
                                          "Fremde Programme"])
    fm.ra_enabled, fm.fetch_ra_progress_bounded, fm._art_index = _ra
    fm.TOWN.Town.herzschlag_starten = _herz

    print("Test 4: der ROM-Waechter")
    gefragt = []
    _sig = RW.RomWaechter._signatur

    def sig(self):
        gefragt.append(1)
        return _sig(self)
    RW.RomWaechter._signatur = sig
    fe = H.make_frontend(page=0)
    check("beim Start kein zweiter Blick auf alle Ordner", gefragt == [],
          gefragt)
    check("  er kennt trotzdem den Stand", fe._romwacht.stand is not None
          and fe._romwacht.stand == SCAN._games_signature()[1]
          and fe._romwacht.pruefen(()) is None)
    gefragt.clear()
    fe.build_categories()
    check("jeder spaetere Aufbau fragt selbst", len(gefragt) == 1, gefragt)
    fe._im_start = True
    fe.build_categories(force_rescan=True)
    fe._im_start = False
    check("und das erzwungene Einlesen auch", len(gefragt) == 2, gefragt)
    RW.RomWaechter._signatur = _sig
    w = RW.RomWaechter(signatur_fn=lambda: {"SNES": [("usb:SNES", 2)]})
    w.merken((), {"SNES": [("usb:SNES", 1)]})
    check("eine Aenderung nach dem Einlesen faellt auf",
          w.stand == {"SNES": [("usb:SNES", 1)]})

    print("Test 5: der Schnellstart")
    o = os.path.join(TMP, "s")
    os.makedirs(o)
    shutil.copy(os.path.join(REPO, "frontend", "dragend_frontend.py"), o)
    with open(os.path.join(o, "frontend.py"), "w") as f:
        f.write("import gc, sys\nprint(gc.isenabled(), len(sys.argv))\n")
    for arg, soll in (([], "False 1"), (["--bench"], "True 2")):
        r = subprocess.run([sys.executable, os.path.join(
            o, "dragend_frontend.py")] + arg, capture_output=True, text=True,
            timeout=60)
        check("Aufruf %s: Speicherbereinigung %s" % (
            arg or "ohne Optionen", soll.split()[0]),
            r.stdout.strip() == soll, (r.stdout, r.stderr[-200:]))
    q = open(H.FRONTEND_PY, encoding="utf-8").read()
    i = q.index('if "--show" in sys.argv or "--demo" in sys.argv:')
    check("--show und --demo bekommen den Nachzug auch",
          "_fe._nachzug_starten()" in q[i:i + 120])

    print("Test 6: messen")
    fe = H.make_frontend(page=0)
    fe._startmarke_lauf(None)
    H.NOW[0] += 0.5
    fe._startmarke_lauf("Bootlogo")
    H.NOW[0] += 0.25
    fe._startmarke_lauf("erstes Menuebild")
    check("die Teile von run()", [(n, round(d, 3)) for n, d in
                                  fe._startposten_lauf]
          == [("Bootlogo", 0.5), ("erstes Menuebild", 0.25)],
          fe._startposten_lauf)
    namen = [n for n, _d in fe._startposten_fertig]
    check("und die des Aufbaus", "Logo-Miniaturen beauftragt" in namen
          and "Logos zum Laden vorgemerkt" in namen, namen)
    geholt = []
    fm.STARTWEG.ergaenzen = lambda posten, j: geholt.append(posten) or True
    sys._dragend_schnellstart = {"python": 1.0}
    fe._startweg_neu = True
    alt = fm._T_MODUL_BOOT, fm._T_MODULE_DA
    fm._T_MODUL_BOOT, fm._T_MODULE_DA = 10.0, 11.0
    fe._start_boot["Konstruktor"] = 11.5
    fe._startposten_fertig = [("Aufbau", 2.0)]
    _j = fm.STARTWEG.jetzt
    fm.STARTWEG.jetzt = lambda: 15.0
    fe._startweg_ergaenzen()
    fm.STARTWEG.jetzt = _j
    fm._T_MODUL_BOOT, fm._T_MODULE_DA = alt
    del sys._dragend_schnellstart
    check("alles zusammen, ohne Luecke", geholt and [n for n, _d in geholt[0]]
          == ["Module geladen", "bis zum Konstruktor", "Aufbau", "Bootlogo",
              "erstes Menuebild", "dazwischen"]
          and abs(sum(d for _n, d in geholt[0]) - 5.0) < 1e-6, geholt)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), "; ".join(fehler)))
    sys.exit(1)
print("Alles in Ordnung.")
