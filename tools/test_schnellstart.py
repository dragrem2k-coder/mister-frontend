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
            .replace("/tmp/frontend.log", os.path.join(o5, "log"))
            .replace("/dev/tty1", "/dev/null")
            .replace("sleep 1\n", "sleep 0\n")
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
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
