#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Schnellstart und der Startweg (Build 362).

DER WUNSCH: beim Einschalten nicht erst MiSTers OSD, sondern gleich das
Frontend. Ganz ohne OSD geht es nicht (MiSTer zeigt es, bevor Linux
unser Startskript erreicht), aber die Sekunden danach lassen sich
kuerzen - die meisten davon hat Python gebraucht, um die 1,6 MB von
frontend.py bei jedem Start neu zu uebersetzen.

GEPRUEFT WIRD, ausgefuehrt und nicht gelesen:
  1. Der Schnellstart fuehrt frontend.py als __main__ aus: argv[0],
     Argumente, Rueckgabewert, pickle, Befehlszeile mit "frontend.py"
     (die Sperre gegen eine zweite Instanz erkennt ihn).
  2. Beim ersten Start entsteht der Zwischenspeicher, beim zweiten
     passt er (und wird benutzt); nach einer Aenderung am Quelltext
     wird neu uebersetzt.
  3. Ein kaputter Zwischenspeicher haelt den Start nicht auf.
  4. Das echte frontend.py: gleiche Ausgabe wie direkt gestartet.
  5. frontend_boot.sh: haelt den Menue-Moment fest und startet ueber
     den Schnellstart - und ohne ihn wie bisher direkt.
  6. Die Installer uebersetzen vorab, ohne je abzubrechen.
  7. fe/startweg.py: Rechnung, "vom Einschalten", nur dann gespeichert,
     Log- und Bench-Zeilen.
  8. Das Frontend haelt den Startweg fest (nach dem ersten Bild), und
     der Bench zeigt ihn in Abschnitt A.

Ausfuehren:
    python3 tools/test_schnellstart.py
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

_REPO = os.path.dirname(_HIER)
_FE = os.path.join(_REPO, "frontend")
STARTER = os.path.join(_FE, "dragend_frontend.py")

import fe.startweg as SW                                 # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="schnellstart_")


def lauf(ordner, *args):
    p = subprocess.run([sys.executable, os.path.join(ordner,
                                                     "dragend_frontend.py")]
                       + list(args), capture_output=True, text=True,
                       timeout=120)
    return p.returncode, p.stdout, p.stderr


ATTRAPPE = r'''
import os, sys, pickle, json
class K(object):
    pass
info = getattr(sys, "_dragend_schnellstart", None)
cmd = open("/proc/self/cmdline", "rb").read()
sys.path.insert(0, %(fe)r)
import fe.single_instance as SI
print(json.dumps({
    "name": __name__,
    "argv": sys.argv,
    "datei": __file__,
    "pickle": len(pickle.dumps(K())) > 0,
    "main_ist_ich": sys.modules["__main__"].__dict__ is globals(),
    "info_python": (info or {}).get("python"),
    "passte": (info or {}).get("passte"),
    "cmd_frontend": b"frontend.py" in cmd,
    "sperre_erkennt": SI._pid_alive(os.getpid()),
    "fassung": %(fassung)r,
}))
sys.exit(int(os.environ.get("RC", "0")))
'''


def attrappe(ordner, fassung="A"):
    with open(os.path.join(ordner, "frontend.py"), "w") as f:
        f.write(ATTRAPPE % {"fe": _FE, "fassung": fassung})


try:
    # -------------------------------------------------------------------
    print("Test 1: frontend.py laeuft als __main__, wie direkt gestartet")
    # -------------------------------------------------------------------
    o = os.path.join(TMP, "a")
    os.makedirs(o)
    shutil.copy(STARTER, o)
    attrappe(o)
    rc, out, err = lauf(o, "--bench", "x")
    d = json.loads(out.strip().splitlines()[-1]) if rc == 0 else {}
    check("laeuft", rc == 0, err[-300:])
    check("als __main__, und sys.modules['__main__'] ist es selbst",
          d.get("name") == "__main__" and d.get("main_ist_ich"))
    check("argv[0] ist frontend.py, die Argumente sind dabei",
          d.get("argv") == [os.path.join(o, "frontend.py"), "--bench", "x"],
          d.get("argv"))
    check("__file__ ist frontend.py",
          d.get("datei") == os.path.join(o, "frontend.py"))
    check("pickle mit Klassen aus __main__ geht", d.get("pickle"))
    check("die Befehlszeile enthaelt 'frontend.py'", d.get("cmd_frontend"))
    check("und die Sperre gegen eine zweite Instanz erkennt den Prozess",
          d.get("sperre_erkennt") is True)
    check("der Startzeitpunkt (Uhr ab Einschalten) ist uebergeben",
          isinstance(d.get("info_python"), float) and d["info_python"] > 0,
          d.get("info_python"))
    os.environ["RC"] = "3"
    rc3, _o, _e = lauf(o)
    os.environ.pop("RC")
    check("der Rueckgabewert kommt durch (sys.exit(3) -> 3)", rc3 == 3, rc3)

    # -------------------------------------------------------------------
    print("Test 2: der Zwischenspeicher")
    # -------------------------------------------------------------------
    pyc = importlib.util.cache_from_source(os.path.join(o, "frontend.py"))
    check("nach dem ersten Start liegt er da", os.path.isfile(pyc), pyc)
    check("beim ersten Start passte er noch nicht", d.get("passte") is False,
          d.get("passte"))
    rc, out, _e = lauf(o)
    d2 = json.loads(out.strip().splitlines()[-1])
    check("beim zweiten passt er", d2.get("passte") is True, d2.get("passte"))
    # Benutzt wird er wirklich: den Inhalt gegen eine andere Fassung
    # tauschen, Quelltext gleich lassen - dann laeuft die getauschte.
    o2 = os.path.join(TMP, "b")
    os.makedirs(o2)
    shutil.copy(STARTER, o2)
    attrappe(o2, "B")
    lauf(o2)
    pyc_b = importlib.util.cache_from_source(os.path.join(o2, "frontend.py"))
    alt = open(pyc, "rb").read()
    neu_b = open(pyc_b, "rb").read()
    with open(pyc, "wb") as f:
        f.write(alt[:16] + neu_b[16:])
    rc, out, _e = lauf(o)
    check("geladen wird aus dem Zwischenspeicher, nicht aus dem Quelltext",
          json.loads(out.strip().splitlines()[-1]).get("fassung") == "B")
    with open(pyc, "wb") as f:
        f.write(alt)
    # Quelltext geaendert (anderer Inhalt, andere Groesse) -> neu.
    attrappe(o, "C-neu")
    rc, out, _e = lauf(o)
    d3 = json.loads(out.strip().splitlines()[-1])
    check("nach einem Update: neu uebersetzt, die neue Fassung laeuft",
          d3.get("fassung") == "C-neu" and d3.get("passte") is False, d3)

    # -------------------------------------------------------------------
    print("Test 3: ein kaputter Zwischenspeicher haelt nicht auf")
    # -------------------------------------------------------------------
    lauf(o)
    roh = open(pyc, "rb").read()
    with open(pyc, "wb") as f:
        f.write(roh[:16] + b"\xff\x00kaputt" * 50)
    rc, out, err = lauf(o)
    check("startet trotzdem", rc == 0
          and json.loads(out.strip().splitlines()[-1]).get("fassung")
          == "C-neu", err[-300:])
    check("und der Zwischenspeicher ist wieder heil",
          open(pyc, "rb").read() != roh[:16] + b"\xff\x00kaputt" * 50)
    # Gegenprobe: Python selbst haette hier abgebrochen.
    with open(pyc, "wb") as f:
        f.write(roh[:16] + b"\xff\x00kaputt" * 50)
    p = subprocess.run([sys.executable, "-c",
                        "import sys; sys.path.insert(0, %r); import frontend"
                        % o], capture_output=True, text=True)
    check("Gegenprobe: ein normaler Import bricht daran ab",
          p.returncode != 0 and "marshal" in p.stderr, p.stderr[-200:])

    # -------------------------------------------------------------------
    print("Test 4: das echte frontend.py")
    # -------------------------------------------------------------------
    o4 = os.path.join(TMP, "echt")
    shutil.copytree(_FE, o4, ignore=shutil.ignore_patterns(
        "__pycache__", "sysart*", "bg", "sfx*", "boot_logo", "c",
        "node_modules"))
    direkt = subprocess.run([sys.executable, os.path.join(o4, "frontend.py"),
                             "--help"], capture_output=True, text=True,
                            timeout=120)
    ueber = subprocess.run([sys.executable, os.path.join(o4,
                                                         "dragend_frontend.py"),
                            "--help"], capture_output=True, text=True,
                           timeout=120)
    check("--help: dieselbe Ausgabe und derselbe Rueckgabewert",
          direkt.stdout == ueber.stdout and direkt.returncode
          == ueber.returncode and "frontend.py" in ueber.stdout,
          (direkt.returncode, ueber.returncode, ueber.stderr[-300:]))
    check("und der Zwischenspeicher fuer frontend.py ist angelegt",
          os.path.isfile(importlib.util.cache_from_source(
              os.path.join(o4, "frontend.py"))))

    # -------------------------------------------------------------------
    print("Test 5: frontend_boot.sh")
    # -------------------------------------------------------------------
    boot = open(os.path.join(_FE, "frontend_boot.sh"), encoding="utf-8").read()
    o5 = os.path.join(TMP, "boot")
    os.makedirs(os.path.join(o5, "fe"))
    test = (boot.replace("/media/fat/frontend", os.path.join(o5, "fe"))
            .replace("/tmp/CORENAME", os.path.join(o5, "CORENAME"))
            .replace("/tmp/dragend_menu_bereit", os.path.join(o5, "menu"))
            .replace("/tmp/dragend_skript_start", os.path.join(o5, "skript"))
            .replace("/tmp/frontend.log", os.path.join(o5, "log"))
            .replace("/dev/tty1", "/dev/null")
            .replace("sleep 0.5\n", "sleep 0\n")
            .replace("exec /usr/bin/python3 ", "echo START= "))
    check("das Skript hat die Stellen, die hier ersetzt werden",
          test.count("echo START= ") == 1 and "sleep 0\n" in test
          and os.path.join(o5, "menu") in test)
    with open(os.path.join(o5, "boot.sh"), "w") as f:
        f.write(test)
    with open(os.path.join(o5, "CORENAME"), "w") as f:
        f.write("MENU\n")
    open(os.path.join(o5, "fe", "frontend.py"), "w").close()

    def boot_lauf():
        if os.path.exists(os.path.join(o5, "log")):
            os.remove(os.path.join(o5, "log"))
        subprocess.run(["bash", os.path.join(o5, "boot.sh")], timeout=60)
        return open(os.path.join(o5, "log")).read()
    log = boot_lauf()
    check("ohne Schnellstart: wie bisher frontend.py",
          log.strip().endswith(os.path.join(o5, "fe", "frontend.py")), log)
    open(os.path.join(o5, "fe", "dragend_frontend.py"), "w").close()
    log = boot_lauf()
    check("mit Schnellstart: dragend_frontend.py",
          log.strip().endswith(os.path.join(o5, "fe",
                                            "dragend_frontend.py")), log)
    with open("/proc/uptime") as f:
        up = float(f.read().split()[0])
    menu = SW.menu_bereit_lesen(os.path.join(o5, "menu"))
    check("der Menue-Moment steht in Sekunden seit dem Einschalten",
          menu is not None and 0 < menu <= up + 0.01, (menu, up))
    i_menu = boot.index("dragend_menu_bereit")
    i_break = boot.index("break", i_menu)
    i_if = boot.rindex('if [ "$CORE" = "MENU" ]', 0, i_menu)
    check("festgehalten wird im MENU-Zweig, vor dem Abbruch der Schleife",
          i_if < i_menu < i_break)
    start_sh = open(os.path.join(_REPO, "Scripts", "Frontend_Start.sh"),
                    encoding="utf-8").read()
    check("Frontend_Start.sh nimmt ihn auch, mit demselben Rueckfall",
          'START="$FRONTEND_DIR/dragend_frontend.py"' in start_sh
          and 'START="$FRONTEND_DIR/frontend.py"' in start_sh
          and '/usr/bin/python3 "$START"' in start_sh)

    # -------------------------------------------------------------------
    print("Test 6: die Installer uebersetzen vorab")
    # -------------------------------------------------------------------
    for name in ("Frontend_Install.sh", "Frontend_Install_Remote.sh",
                 "Frontend_Install_Offline.sh"):
        q = open(os.path.join(_REPO, "Scripts", name), encoding="utf-8").read()
        i = q.find("py_compile.compile(")
        j = q.find("frontend/fe/")
        check("%s: uebersetzt frontend.py, nach dem Kopieren, ohne Abbruch"
              % name, i > j > 0 and "|| true" in q[i:i + 200], (i, j))
    zeile = ("import py_compile,sys; "
             "py_compile.compile(sys.argv[1], doraise=True)")
    o6 = os.path.join(TMP, "inst")
    os.makedirs(o6)
    attrappe(o6)
    r = subprocess.run([sys.executable, "-c", zeile,
                        os.path.join(o6, "frontend.py")])
    check("die Zeile erzeugt den Zwischenspeicher, den der Schnellstart "
          "benutzt",
          r.returncode == 0 and os.path.isfile(
              importlib.util.cache_from_source(os.path.join(o6,
                                                            "frontend.py"))))
    shutil.copy(STARTER, o6)
    rc, out, _e = lauf(o6)
    check("... und er passt beim ersten Start",
          json.loads(out.strip().splitlines()[-1]).get("passte") is True)
    with open(os.path.join(o6, "frontend.py"), "w") as f:
        f.write("das ist kein python(\n")
    r = subprocess.run(["bash", "-c", '%s -c "%s" "%s" >/dev/null 2>&1 || true'
                        % (sys.executable, zeile,
                           os.path.join(o6, "frontend.py"))])
    check("ein Fehler bricht die Installation nicht ab", r.returncode == 0)

    # -------------------------------------------------------------------
    print("Test 7: fe/startweg.py")
    # -------------------------------------------------------------------
    w = SW.berechnen(menu=10.0, python=11.2, modul=11.4, f9=11.9,
                     bild=12.5, passte=True)
    check("die Abschnitte",
          abs(w["pause"] - 1.2) < 1e-9 and abs(w["laden"] - 0.2) < 1e-9
          and abs(w["bis_f9"] - 0.5) < 1e-9
          and abs(w["f9_bild"] - 0.6) < 1e-9
          and abs(w["osd"] - 1.9) < 1e-9 and abs(w["gesamt"] - 2.5) < 1e-9
          and w["vom_boot"], w)
    spaet = SW.berechnen(menu=10.0, python=500.0, modul=500.2, f9=500.6,
                         bild=501.0)
    check("ein Start von Hand viel spaeter: nicht vom Einschalten, ohne "
          "OSD-Zeit", not spaet["vom_boot"] and spaet["osd"] is None
          and spaet["pause"] is None and spaet["laden"] is not None)
    check("ohne Menue-Moment ebenso",
          not SW.berechnen(python=1.0, modul=2.0)["vom_boot"])
    check("ein Zeitpunkt VOR dem Menue zaehlt nicht",
          not SW.berechnen(menu=10.0, python=9.0, modul=9.5)["vom_boot"])
    ohne = SW.berechnen(menu=10.0, modul=13.0, f9=13.4, bild=14.0)
    check("direkt gestartet (ohne Schnellstart): OSD-Zeit trotzdem",
          ohne["vom_boot"] and abs(ohne["osd"] - 3.4) < 1e-9
          and ohne["laden"] is None)
    wd = os.path.join(TMP, "weg.json")
    check("gespeichert wird nur der Start beim Einschalten",
          not SW.speichern(spaet, wd) and not os.path.exists(wd)
          and SW.speichern(w, wd) and SW.laden(wd)["osd"] == w["osd"])
    # Build 363: der Bench vom Geraet hatte die Messung ueberschrieben
    # ("OSD zu sehen 40468 ms" - das war der Bench selbst, 40 s nach dem
    # Einschalten per SSH gestartet).
    w2 = SW.berechnen(menu=10.0, python=11.0, modul=11.2, f9=11.6,
                      bild=12.0)
    check("derselbe Einschaltvorgang: der erste Start gewinnt",
          not SW.speichern(w2, wd) and abs(SW.laden(wd)["osd"] - 1.9) < 1e-9)
    w3 = SW.berechnen(menu=99.0, python=100.0, modul=100.2, f9=100.5,
                      bild=101.0)
    check("ein neues Einschalten ersetzt sie",
          SW.speichern(w3, wd) and abs(SW.laden(wd)["osd"] - 1.5) < 1e-9)
    bench = SW.berechnen(menu=99.0, modul=140.0, f9=140.4, bild=141.0)
    os.remove(wd)
    check("ohne Schnellstart (Bench, direkt gestartet): nie gespeichert",
          bench["vom_boot"] and not SW.speichern(bench, wd,
                                                 schnellstart=False)
          and not os.path.exists(wd))
    with open(wd, "w") as fh:
        fh.write("{kaputt")
    check("eine kaputte Datei liefert None", SW.laden(wd) is None)
    mf = os.path.join(TMP, "menu_bereit")
    for inhalt, soll in (("123.45 678.9\n", 123.45), ("", None),
                         ("abc", None), ("-1", None)):
        with open(mf, "w") as f:
            f.write(inhalt)
        check("Menue-Datei %r -> %r" % (inhalt, soll),
              SW.menu_bereit_lesen(mf) == soll)
    check("fehlt sie: None",
          SW.menu_bereit_lesen(os.path.join(TMP, "gibtsnicht")) is None)
    z = SW.logzeile(w)
    check("die Logzeile", z.startswith("STARTWEG:") and "1.90 s" in z
          and "Zwischenspeicher: ja" in z, z)
    bz = SW.bench_zeilen(w)
    check("die Bench-Zeilen", any("OSD zu sehen" in x and "1900 ms" in x
                                  for x in bz)
          and any("aus dem Zwischenspeicher" in x for x in bz), bz)
    check("ohne Messung: ein ehrlicher Hinweis",
          any("noch keine Messung" in x for x in SW.bench_zeilen(None)))

    # -------------------------------------------------------------------
    print("Test 8: das Frontend haelt ihn fest, der Bench zeigt ihn")
    # -------------------------------------------------------------------
    fm = H.fm
    f = H.make_frontend(page=0, titles=["Alpha", "Beta"])
    alt_menu, alt_weg = SW.MENU_DATEI, SW.WEG_DATEI
    alt_modul = fm._T_MODUL_BOOT
    SW.MENU_DATEI = os.path.join(TMP, "m8")
    SW.WEG_DATEI = os.path.join(TMP, "w8.json")
    with open(SW.MENU_DATEI, "w") as fh:
        fh.write("20.0 1.0\n")
    sys._dragend_schnellstart = {"python": 21.1, "passte": True}
    fm._T_MODUL_BOOT = 21.3
    f._start_boot = {"F9 eingespeist": 21.8, "Erstes Bild gezeigt": 22.3}
    try:
        f._startweg_festhalten()
        g = SW.laden()
        check("geschrieben, mit den richtigen Abschnitten",
              g is not None and abs(g["osd"] - 1.8) < 1e-6
              and abs(g["laden"] - 0.2) < 1e-6 and g["passte"] is True, g)
        zeilen = []
        import fe.bench as B
        B._abschnitt_a(zeilen.append, f, 2, 1.5)
        check("Abschnitt A zeigt den Startweg",
              any("STARTWEG BEIM LETZTEN EINSCHALTEN" in x for x in zeilen)
              and any("OSD zu sehen" in x and "1800 ms" in x
                      for x in zeilen), zeilen[-8:])
        check("Bench-Nummer 32", B.BENCH_VERSION >= 32)
        # Ein Bench (von Hand gestartet, ohne Schnellstart) ueberschreibt
        # die Messung vom Einschalten nicht.
        del sys._dragend_schnellstart
        fm._T_MODUL_BOOT = 900.0
        f._start_boot = {"F9 eingespeist": 900.4,
                         "Erstes Bild gezeigt": 900.9}
        f._startweg_festhalten()
        check("ein spaeterer Start von Hand ueberschreibt sie nicht",
              abs(SW.laden()["osd"] - 1.8) < 1e-6)
        # Der Fall vom Geraet: der Bench, 40 s nach dem Einschalten.
        os.remove(SW.WEG_DATEI)
        fm._T_MODUL_BOOT = 60.0
        f._start_boot = {"F9 eingespeist": 60.4,
                         "Erstes Bild gezeigt": 60.9}
        _argv = list(sys.argv)
        sys.argv.append("--bench")
        sys._dragend_schnellstart = {"python": 59.8, "passte": True}
        try:
            f._startweg_festhalten()
        finally:
            sys.argv[:] = _argv
            del sys._dragend_schnellstart
        f._startweg_festhalten()
        check("der Bench (auch 40 s nach dem Einschalten) speichert nie",
              SW.laden() is None)
        f._start_boot = None
        f._startweg_festhalten()
        check("und ohne Marken: kein Absturz", True)
    finally:
        SW.MENU_DATEI, SW.WEG_DATEI = alt_menu, alt_weg
        fm._T_MODUL_BOOT = alt_modul
        if hasattr(sys, "_dragend_schnellstart"):
            del sys._dragend_schnellstart
    q = open(os.path.join(_FE, "frontend.py"), encoding="utf-8").read()
    i = q.index('self._startmarke("Erstes Bild gezeigt")')
    check("festgehalten wird direkt nach dem ersten Bild",
          q[i:i + 120].count("self._startweg_festhalten()") == 1)
    sm = H.koerper(q, "_startmarke", "Frontend")
    check("die Marken F9 und erstes Bild bekommen die Uhr ab Einschalten",
          '"F9 eingespeist", "Erstes Bild gezeigt"' in sm
          and "STARTWEG.jetzt()" in sm)
    # -------------------------------------------------------------------
    print("Test 9: das fruehe F9 (Build 364)")
    # -------------------------------------------------------------------
    sys.path.insert(0, _FE)
    import importlib
    DF = importlib.import_module("dragend_frontend")
    # Der Pruefstand friert time.monotonic() ein - der Faden des fruehen
    # F9 braucht eine laufende Uhr fuer seine Frist.
    _d = list(DF.FruehF9.__init__.__defaults__)
    _d[2] = time.perf_counter
    DF.FruehF9.__init__.__defaults__ = tuple(_d)
    GERAETE = (
        'I: Bus=0003\nN: Name="MiSTer virtual input"\n'
        'H: Handlers=sysrq kbd event0\n\n'
        'I: Bus=0003\nN: Name="8BitDo Pro 2"\nH: Handlers=kbd event3 js0\n\n'
        'I: Bus=0003\nN: Name="Logitech USB Keyboard"\n'
        'H: Handlers=sysrq kbd leds event5\n\n')
    check("die Tastatur am Namen, nicht MiSTers virtuelles Geraet",
          DF.tastatur_geraet(GERAETE) == "/dev/input/event5",
          DF.tastatur_geraet(GERAETE))
    check("ohne 'keyboard' im Namen: das erste mit kbd-Handler",
          DF.tastatur_geraet(GERAETE.split("I: Bus=0003\nN: Name=\"Logi")[0])
          == "/dev/input/event3")
    check("gar keines: None", DF.tastatur_geraet(
        'N: Name="Maus"\nH: Handlers=mouse0 event2\n') is None)
    proc = os.path.join(TMP, "proc")
    os.makedirs(os.path.join(proc, "77"))
    with open(os.path.join(proc, "77", "cmdline"), "wb") as fh:
        fh.write(b"/media/fat/MiSTer\0")
    with open(os.path.join(proc, "77", "stat"), "w") as fh:
        fh.write("77 (MiSTer) S 1 1 1 1 1 1 1 1 1 1 250 50 0 0\n")
    # Build 365: MiSTers offene Dateien - erst einmal OHNE die Tastatur.
    fd_ordner = os.path.join(proc, "77", "fd")
    os.makedirs(fd_ordner)
    os.symlink("/dev/null", os.path.join(fd_ordner, "0"))
    os.symlink("/dev/input/event3", os.path.join(fd_ordner, "7"))

    def tastatur_offen(ja):
        p_ = os.path.join(fd_ordner, "9")
        if ja and not os.path.lexists(p_):
            os.symlink("/dev/input/event5", p_)
        if not ja and os.path.lexists(p_):
            os.remove(p_)
    cn = os.path.join(TMP, "CORENAME")
    gd = os.path.join(TMP, "devices")
    with open(gd, "w") as fh:
        fh.write(GERAETE)

    def _ohne_fe():
        raise ImportError("fuer den Test: die Geraete aus der Datei")

    def frueh(env, core="MENU", **kw):
        with open(cn, "w") as fh:
            fh.write(core)
        geschrieben = []
        ff = DF.frueh_f9(umgebung=env, proc=proc, geraete=gd, corename=cn, scan=_ohne_fe,
                         schreiben=geschrieben.append, faden=False, **kw)
        return (ff.ergebnis if ff is not None else None), geschrieben
    erg, ge = frueh({})
    check("ohne Erlaubnis aus frontend_boot.sh: kein F9",
          erg is None and ge == [])
    env = {DF.FRUEH_ENV: "1"}
    erg, ge = frueh(env, core="SNES")
    check("nicht im Menue: kein F9", erg is None and ge == [])
    check("die Erlaubnis gilt nur einmal (vererbt sich nicht)",
          DF.FRUEH_ENV not in env)
    # Build 365: MiSTer hat die Tastatur noch nicht geoeffnet (beim Nutzer
    # mit Build 364: "sitzt nicht (MiSTer bei 103%)") - dann wird gewartet
    # und nach der Frist NICHT gedrueckt.
    check("MiSTer liest die Tastatur noch nicht",
          not DF.main_hat_offen("77", "/dev/input/event5", proc)
          and DF.main_hat_offen("77", "/dev/input/event3", proc))
    with open(cn, "w") as fh:
        fh.write("MENU")
    _frist = DF.FruehF9.FRIST
    DF.FruehF9.FRIST = 0.3
    ge = []
    try:
        ff = DF.frueh_f9(umgebung={DF.FRUEH_ENV: "1"}, proc=proc, geraete=gd,
                         corename=cn, scan=_ohne_fe, schreiben=ge.append, faden=False)
    finally:
        DF.FruehF9.FRIST = _frist
    check("hat MiSTer sie nach der Frist nicht offen: kein F9, mit Grund",
          ff is not None and ff.ergebnis is None and ge == []
          and "nicht geoeffnet" in ff.grund, ff and ff.grund)
    # Im Faden: erst druecken, wenn MiSTer sie oeffnet.
    gesehen = []
    ff = DF.frueh_f9(umgebung={DF.FRUEH_ENV: "1"}, proc=proc, geraete=gd,
                     corename=cn, scan=_ohne_fe, schreiben=gesehen.append)
    import time as _t
    _t.sleep(0.3)
    check("im Faden: solange sie zu ist, wird nicht gedrueckt",
          gesehen == [] and not ff.fertig.is_set())
    tastatur_offen(True)
    erg_f = ff.abwarten(3.0)
    check("... sobald MiSTer sie oeffnet, schon",
          gesehen == ["/dev/input/event5"] and erg_f is not None
          and erg_f["gewartet"] >= 0.25, (gesehen, erg_f))
    tastatur_offen(False)
    ff = DF.frueh_f9(umgebung={DF.FRUEH_ENV: "1"}, proc=proc, geraete=gd,
                     corename=cn, scan=_ohne_fe, schreiben=gesehen.append)
    gesehen[:] = []
    check("der Konstruktor bricht ab, wenn es zu lange dauert: kein F9",
          ff.abwarten(0.2) is None and ff.abbrechen.is_set()
          and gesehen == [])
    check("und der Faden endet gleich, nicht erst nach der Frist",
          ff.fertig.wait(1.0) and "abgebrochen" in ff.grund, ff.grund)
    tastatur_offen(True)
    _t.sleep(0.2)
    check("... auch nicht nachtraeglich", gesehen == [] and "abgebrochen"
          in ff.grund, ff.grund)
    env = {DF.FRUEH_ENV: "1"}
    erg, ge = frueh(env)
    check("im Menue: F9 auf die Tastatur",
          ge == ["/dev/input/event5"] and erg is not None
          and erg["pid"] == "77" and erg["geraet"] == "/dev/input/event5")
    tck = float(os.sysconf("SC_CLK_TCK") or 100)
    check("mit MiSTers CPU-Zeit zum Nachmessen",
          abs(erg["cpu"] - 300 / tck) < 1e-9 and erg["t"] > 0, erg)
    os.remove(os.path.join(proc, "77", "cmdline"))
    erg, ge = frueh({DF.FRUEH_ENV: "1"})
    check("ohne MiSTer-Prozess (keine Messung moeglich): kein F9",
          erg is None and ge == [])
    with open(os.path.join(proc, "77", "cmdline"), "wb") as fh:
        fh.write(b"/media/fat/MiSTer\0")
    # Was wirklich geschrieben wird: KEY_F9 runter und hoch, je mit SYN.
    import struct as _st
    _open, _write, _close = DF.os.open, DF.os.write, DF.os.close
    pakete = []
    DF.os.open = lambda pfad, flags: 99 if pfad == "/dev/input/event5" \
        else _open(pfad, flags)
    DF.os.write = lambda fd, b: pakete.append((fd, b)) or len(b) \
        if fd == 99 else _write(fd, b)
    DF.os.close = lambda fd: None if fd == 99 else _close(fd)
    try:
        with open(cn, "w") as fh:
            fh.write("MENU")
        DF.f9_schreiben("/dev/input/event5", schlaf=lambda _d: None)
    finally:
        DF.os.open, DF.os.write, DF.os.close = _open, _write, _close
    gr = _st.calcsize(DF.EVENT_FMT)
    ev = [[_st.unpack(DF.EVENT_FMT, b[i:i + gr])[2:] for i in range(0, len(b), gr)]
          for _fd, b in pakete]
    check("geschrieben: F9 gedrueckt + SYN, F9 losgelassen + SYN",
          ev == [[(1, 67, 1), (0, 0, 0)], [(1, 67, 0), (0, 0, 0)]], ev)
    # Build 366: dasselbe Geraet wie das Frontend (fe.input).
    liste = [("/dev/input/event1", "8BitDo Pro 2", True),
             ("/dev/input/event4", "USB Keyboard", True),
             ("/dev/input/event6", "Maus", False)]
    check("Geraet wie das Frontend: zuerst 'keyboard' im Namen",
          DF.geraet_wie_frontend(gd, lambda: liste)
          == ("/dev/input/event4", "USB Keyboard"))
    check("... sonst das erste mit kbd",
          DF.geraet_wie_frontend(gd, lambda: [liste[2], liste[0]])
          == ("/dev/input/event1", "8BitDo Pro 2"))
    check("... sonst das erste ueberhaupt (wie inject_ziel())",
          DF.geraet_wie_frontend(gd, lambda: [liste[2]])[0]
          == "/dev/input/event6")
    check("... gar keins: None", DF.geraet_wie_frontend(gd, lambda: [])
          == (None, None))
    check("ohne fe.input: aus /proc/bus/input/devices",
          DF.geraet_wie_frontend(gd, _ohne_fe)[0] == "/dev/input/event5")
    import fe.input as _FI
    _fi_scan = _FI.scan_devices
    _FI.scan_devices = lambda: [("/dev/input/event9", "Test Keyboard", True)]
    try:
        check("ohne Vorgabe wird fe.input.scan_devices() genommen",
              DF.geraet_wie_frontend(gd) == ("/dev/input/event9",
                                            "Test Keyboard"))
    finally:
        _FI.scan_devices = _fi_scan

    # Build 366: nachfassen, solange MiSTer sein OSD zeichnet.
    def szenario(last_fn, abbruch_nach=None):
        welt = {"t": 0.0, "cpu": 0.0, "f9": 0}
        tck_ = float(os.sysconf("SC_CLK_TCK") or 100)

        def stat_schreiben():
            with open(os.path.join(proc, "77", "stat"), "w") as fh:
                fh.write("77 (MiSTer) S 1 1 1 1 1 1 1 1 1 1 %d 0 0 0\n"
                         % int(welt["cpu"] * tck_))

        def schlaf(d):
            schritte = max(1, int(d / 0.01))
            for _ in range(schritte):
                welt["cpu"] += last_fn(welt) / 100.0 * (d / schritte)
                welt["t"] += d / schritte
            stat_schreiben()

        gedrueckt = []

        def druck(z):
            welt["f9"] += 1
            welt["t_f9"] = welt["t"]
            gedrueckt.append(z)
            if abbruch_nach and welt["f9"] >= abbruch_nach:
                ff_.abbrechen.set()
        stat_schreiben()
        ff_ = DF.FruehF9("77", "/dev/input/event5", proc=proc,
                         schreiben=druck, uhr=lambda: welt["t"],
                         schlaf=schlaf, name="Logitech USB Keyboard")
        ff_.lauf()
        return ff_, gedrueckt
    tastatur_offen(True)
    ff, gd_ = szenario(lambda w: 2.0)
    check("sitzt sofort: ein F9, fertig",
          len(gd_) == 1 and ff.sitzt and len(ff.lasten) == 1 and ff.lasten[0] < 25
          and ff.grund == "sitzt nach 1 F9", (ff.grund, ff.lasten))
    ff, gd_ = szenario(lambda w: 100.0 if w["f9"] < 2 else 2.0)
    check("sitzt erst beim zweiten: zwei F9, nach zwei Fenstern auf "
          "Anschlag", len(gd_) == 2 and ff.sitzt
          and ff.lasten[:2] == [100, 100] and len(ff.lasten) == 3
          and ff.lasten[2] < 25, (ff.grund, ff.lasten))
    check("... das Ergebnis gehoert zum LETZTEN Druck",
          ff.ergebnis["versuche"] == ff.versuche and len(ff.versuche) == 2
          and abs(ff.ergebnis["t"] - (ff.versuche[1] + ff.beginn)) < 0.01
          and ff.ergebnis["name"] == "Logitech USB Keyboard", ff.ergebnis)
    _fw = DF.FruehF9.FENSTER
    ff, gd_ = szenario(lambda w: 100.0 if w["f9"] < 2 else
                       (100.0 if w["t"] < w["t_f9"] + _fw * 0.95 else 2.0))
    check("eine hohe Messung allein loest kein weiteres F9 aus",
          len(gd_) == 2 and ff.lasten[2] >= 25 and ff.lasten[3] < 25
          and ff.sitzt, (len(gd_), ff.lasten))
    ff, gd_ = szenario(lambda w: 100.0)
    check("sitzt nie: hoechstens MAX_F9, dann aufgegeben",
          len(gd_) == DF.FruehF9.MAX_F9 and not ff.sitzt
          and "nicht" in ff.grund
          and len(ff.lasten) == 2 * DF.FruehF9.MAX_F9, (ff.grund, ff.lasten))
    ff, gd_ = szenario(lambda w: 100.0, abbruch_nach=1)
    check("abgebrochen (der Konstruktor holt ab): kein weiteres F9",
          len(gd_) == 1 and "abgebrochen" in ff.grund, ff.grund)
    check("... und sofort, nicht erst nach den Messungen",
          ff.lasten == [], ff.lasten)
    with open(os.path.join(proc, "77", "stat"), "w") as fh:
        fh.write("77 (MiSTer) S 1 1 1 1 1 1 1 1 1 1 250 50 0 0\n")
    tastatur_offen(False)
    boot = open(os.path.join(_FE, "frontend_boot.sh"), encoding="utf-8").read()
    check("frontend_boot.sh erlaubt es, und wartet nur ohne Schnellstart",
          "export DRAGEND_FRUEH_F9=1" in boot
          and "dragend_frontend.py ] || sleep 0.5\n" in boot
          and "\nsleep " not in boot)
    start_sh = open(os.path.join(_REPO, "Scripts", "Frontend_Start.sh"),
                    encoding="utf-8").read()
    check("Frontend_Start.sh (Skript-Menue) nicht", "DRAGEND_FRUEH_F9"
          not in start_sh)
    q = open(os.path.join(_FE, "dragend_frontend.py"), encoding="utf-8").read()
    i = q.index("def starten(")
    check("der Schnellstart startet das F9, BEVOR er frontend.py laedt",
          q.index("frueh = frueh_f9(", i) < q.index("code_holen(quelle)", i))

    # Der Konstruktor: zweites F9 nur, wenn das erste nicht sass.
    fm = H.fm
    import fe.rueckkehr_wache as RKW
    f = H.make_frontend(page=0, titles=["Alpha"])
    gerufen = []
    f.enter_console_mode = lambda nachlauf=True: gerufen.append(nachlauf)
    _alt_cpu = RKW.MisterCPU
    werte = {"cpu": 0.0}

    class FCPU(object):
        def __init__(self, *_a, **_k):
            self.pid = None

        def sekunden(self):
            return werte["cpu"]
    RKW.MisterCPU = FCPU
    try:
        for name, cpu_jetzt, soll_f9 in (
                ("MiSTer schlaeft (2 %): kein zweites F9", 3.04, False),
                ("MiSTer auf Anschlag (OSD steht noch): F9 wie bisher",
                 5.0, True),
                ("keine Messung: F9 wie bisher", None, True)):
            gerufen[:] = []
            werte["cpu"] = cpu_jetzt
            sys._dragend_schnellstart = {"frueh_f9": {
                "t": fm.time.monotonic() - 2.0, "cpu": 3.0, "pid": "77",
                "boot": 12.0}}
            f._start_f9()
            check(name, (gerufen == [False]) == soll_f9
                  and f._frueh_f9_genutzt == (not soll_f9), (gerufen,))
        # Build 365: so kommt es wirklich an - als Faden-Objekt, dessen
        # Ergebnis der Konstruktor abholt.
        class FF(object):
            grund = "gedrueckt"

            def __init__(self, erg):
                self.erg = erg
                self.gewartet_auf = None

            def abwarten(self, hoechstens):
                self.gewartet_auf = hoechstens
                return self.erg
        werte["cpu"] = 3.04
        ff_ok = FF({"t": fm.time.monotonic() - 2.0, "cpu": 3.0, "pid": "77",
                    "boot": 12.0, "geraet": "/dev/input/event5",
                    "gewartet": 1.1})
        gerufen[:] = []
        sys._dragend_schnellstart = {"frueh_f9": ff_ok}
        f._start_f9()
        check("Faden-Objekt, gedrueckt und gesessen: abgeholt, kein zweites "
              "F9", gerufen == [] and f._frueh_f9_genutzt
              and ff_ok.gewartet_auf == f.FRUEH_F9_WARTEN_MAX
              and f._frueh_f9_boot == 12.0, (gerufen, ff_ok.gewartet_auf))
        ff_nein = FF(None)
        ff_nein.grund = "MiSTer hat /dev/input/event5 in 4.0 s nicht geoeffnet"
        gerufen[:] = []
        sys._dragend_schnellstart = {"frueh_f9": ff_nein}
        f._start_f9()
        check("Faden-Objekt ohne Druck: der Konstruktor drueckt selbst",
              gerufen == [False] and not f._frueh_f9_genutzt)
        gerufen[:] = []
        sys._dragend_schnellstart = {}
        f._start_f9()
        check("ohne fruehes F9 (Skript-Menue, SSH): wie bisher",
              gerufen == [False] and not f._frueh_f9_genutzt)
    finally:
        RKW.MisterCPU = _alt_cpu
        if hasattr(sys, "_dragend_schnellstart"):
            del sys._dragend_schnellstart
    qf = open(os.path.join(_FE, "frontend.py"), encoding="utf-8").read()
    j = qf.index('self._startmarke("F9 eingespeist")')
    check("der Konstruktor ruft _start_f9() statt blind F9",
          "self._start_f9()" in qf[j - 200:j]
          and "self.enter_console_mode(nachlauf=False)" not in qf[j - 200:j])
    w = SW.berechnen(menu=10.0, python=10.9, modul=11.6, f9=13.2, bild=13.6,
                     frueh=11.0)
    check("Startweg mit fruehem F9: OSD bis zum fruehen F9",
          abs(w["osd"] - 1.0) < 1e-9 and w["frueh"]
          and abs(w["python_f9"] - 0.1) < 1e-9 and w["bis_f9"] is None
          and abs(w["f9_bild"] - 2.6) < 1e-9, w)
    check("... und so steht es im Log",
          "F9 schon vom Schnellstart" in SW.logzeile(w)
          and "OSD zu sehen ca. 1.00 s" in SW.logzeile(w), SW.logzeile(w))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
