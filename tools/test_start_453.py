#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 453: der Start nach einem Update, und die Logos beim Einschalten.

BEFUND (Bench 36 von Build 452): "Module geladen" 7,5 statt 1,1 s - der
erste Start nach dem Update, vermutlich weil er alle Module in fe/ neu
uebersetzt. Und 1,9 s fuer die Frage, ob die Miniaturen ALLER Ansichten der
Hauptseite auf der Karte liegen.

  1  der Aufbau fragt nur nach der sichtbaren Ansicht
  2  der Nachzug schuetzt alle und schreibt die Startliste
  3  fehlende Logos vergibt die erste Bedienpause
  4  frontend_boot.sh liest Startliste und kleine Dateien voraus
  5  Installer und Update uebersetzen auch fe/
  6  die Startliste gehoert nicht in die Sicherung
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.art as ART                                            # noqa: E402
import fe.sicherung as SICH                                     # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


class Arbeiter(object):
    """Statt PREWARMER: schreibt nur mit."""

    def __init__(self):
        self.spur = []

    def start(self):
        self.spur.append("start")

    def uebergeben(self, liste):
        self.spur.append(list(liste))

    def __getattr__(self, name):
        return lambda *a, **k: None


TMP = tempfile.mkdtemp()
try:
    H.set_screen(1920, 1080)
    fm.SYSART_BASE = os.path.join(REPO, "frontend", "sysart")
    fm.SYSART_FOTO_BASE = os.path.join(REPO, "frontend", "sysart_foto")
    fm.PREWARMER = Arbeiter()
    kats = [(n, {"folders": {}, "items": [("A", "game", (
        "/x/A.sfc", ".sfc", n, "_Console/" + n, (2, "f", 1)))]}, n)
        for n in ("SNES", "NES", "Genesis")]
    _scan, _has = fm.scan_games, fm.thumb_cache_has
    fm.scan_games = lambda **k: list(kats)

    print("Test 1: der Aufbau")
    gefragt = []
    fm.thumb_cache_has = lambda *a: gefragt.append(a) or _has(*a)
    fe = H.make_frontend(page=0)
    fm.scan_games = _scan
    pfad = lambda a: ART._thumb_cache_path(ART._thumb_cache_key(*a))  # noqa: E731,E501
    jetzt = fe.kategorie_logo_alle()
    check("Ausgangslage: es gibt Logos", len(jetzt) >= 3, jetzt)
    check("keine Frage nach fertigen Miniaturen aller Ansichten",
          gefragt == [], len(gefragt))
    check("der zweite Kern hat noch keinen Auftrag",
          fm.PREWARMER.spur == [], fm.PREWARMER.spur)
    check("die sichtbaren Logos sind schon geschuetzt",
          {pfad(a) for a in jetzt} <= ART._geschuetzte_cache_dateien)

    print("Test 2: der Nachzug")
    check("er steht darin", "Kategorie-Logos" in
          [n for n, _f in fe._nachzug])
    fe.STARTLISTE = os.path.join(TMP, "startliste.txt")
    da = set(jetzt[:2])
    fm.thumb_cache_has = lambda *a: a in da
    ART._geschuetzte_cache_dateien = set()
    tun = dict(fe._nachzug)["Kategorie-Logos"]
    tun()
    alle = fe._logo_vorrat()["alle"]
    ART._geschuetzte_cache_dateien = set()
    tun()
    check("danach sind die Logos ALLER Ansichten geschuetzt",
          len(alle) > len(jetzt) and {pfad(a) for a in alle}
          == ART._geschuetzte_cache_dateien,
          (len(alle), len(jetzt), len(ART._geschuetzte_cache_dateien)))

    def liste():
        with open(fe.STARTLISTE, encoding="utf-8") as f:
            return f.read()
    check("die Startliste: was die erste Seite braucht und da ist",
          liste() == "".join(pfad(a) + "\n" for a in jetzt[:2]), liste())
    os.utime(fe.STARTLISTE, (1000, 1000))
    tun()
    check("unveraendert: nicht neu geschrieben",
          os.stat(fe.STARTLISTE).st_mtime == 1000)
    da.add(jetzt[2])
    tun()
    check("ein Logo mehr: neu geschrieben", liste().count("\n") == 3)
    with open(fe.STARTLISTE, "wb") as f:
        f.write(b"\xff\xfe kaputt")
    tun()
    check("kaputte Liste: ersetzt", liste().count("\n") == 3)
    # der Ordner darueber ist eine Datei: da laesst sich nichts anlegen
    fe.STARTLISTE = os.path.join(TMP, "startliste.txt", "nicht.txt")
    try:
        tun()
        gut = True
    except Exception as e:                               # noqa: BLE001
        gut = e
    check("nicht schreibbar: kein Absturz", gut is True, gut)
    check("und kein Auftrag aus dem Nebenfaden",
          fm.PREWARMER.spur == [], fm.PREWARMER.spur)

    print("Test 3: die erste Bedienpause")
    fe._leerlauf_zwischendurch = lambda *a, **k: None
    fe.logo_vorrat_vergessen()
    fe._prewarm_hauptseite()
    check("sie gibt die fehlenden an den zweiten Kern",
          fm.PREWARMER.spur == ["start", [a for a in alle if a not in da]],
          str(fm.PREWARMER.spur)[:200])
    fm.thumb_cache_has = _has

    print("Test 4: frontend_boot.sh")
    with open(os.path.join(REPO, "frontend", "frontend_boot.sh"),
              encoding="utf-8") as f:
        boot = f.read()
    o = os.path.join(TMP, "boot")
    for d in ("fe/__pycache__", "sysart", "sysart_foto", "thumb cache",
              "bin"):
        os.makedirs(os.path.join(o, d))
    for n, menge in (("klein.json", 10), ("gross.bin", 400 * 1024),
                     ("thumb cache/a b.art", 5), ("thumb cache/c.art", 5),
                     ("arcade_tree_cache.pkl", 300 * 1024)):
        with open(os.path.join(o, n), "w") as f:
            f.write("x" * menge)
    with open(os.path.join(o, "CORENAME"), "w") as f:
        f.write("MENU")
    # ein cat und ein ls, die mitschreiben, wonach sie gefragt werden
    for n in ("cat", "ls"):
        with open(os.path.join(o, "bin", n), "w") as f:
            f.write('#!/bin/bash\nfor a in "$@"; do echo "%s:$a" >> '
                    '"%s/spur"; done\nexec /bin/%s "$@"\n' % (n, o, n))
        os.chmod(os.path.join(o, "bin", n), 0o755)
    skript = (boot.replace("/tmp/", o + "/")
              .replace("/media/fat/frontend", o)
              .replace("/dev/tty1", "/dev/null").replace("sleep 0.5", ":")
              .replace(") > /dev/null 2>&1 &",
                       "echo ENDE:. >> %s/spur\n) > /dev/null 2>&1 &" % o)
              .replace("exec /usr/bin/python3 ", "echo START "))
    with open(os.path.join(o, "b.sh"), "w") as f:
        f.write(skript)

    def bootlauf():
        if os.path.exists(os.path.join(o, "spur")):
            os.remove(os.path.join(o, "spur"))
        r = subprocess.run(["bash", os.path.join(o, "b.sh")], timeout=60,
                           capture_output=True, env=dict(
                               os.environ, PATH=os.path.join(o, "bin") + ":"
                               + os.environ["PATH"]))
        z = []
        for _ in range(100):
            try:
                with open(os.path.join(o, "spur")) as f:
                    z = f.read().splitlines()
            except OSError:
                pass
            if "ENDE:." in z:
                break
            time.sleep(0.05)
        return r, z
    r, spur = bootlauf()
    check("ohne Startliste: es laeuft trotzdem durch", r.returncode == 0
          and "ENDE:." in spur and not r.stderr, (r, spur))
    check("die kleinen Dateien, keine grossen", "cat:./klein.json" in spur
          and not any("gross.bin" in z for z in spur), spur)
    check("der Arcade-Baum auch", "cat:arcade_tree_cache.pkl" in spur, spur)
    check("und die Ordner der Logos", "ls:sysart" in spur
          and "ls:sysart_foto" in spur, spur)
    with open(os.path.join(o, "startliste.txt"), "w") as f:
        f.write("%s/thumb cache/a b.art\n%s/weg.art\n%s/thumb cache/c.art\n"
                % (o, o, o))
    r, spur = bootlauf()
    check("mit Startliste: jede Datei, auch mit Leerzeichen, auch nach "
          "einer fehlenden", "cat:%s/thumb cache/a b.art" % o in spur
          and "cat:%s/thumb cache/c.art" % o in spur, spur)
    check("  ohne eine Meldung", r.returncode == 0 and not r.stderr
          and not r.stdout, r)

    print("Test 5: Installer und Update")

    def frisch(ordner):
        """Welche Module haben einen gueltigen Zwischenspeicher?"""
        code = ("import importlib.util as u,os,sys\n"
                "for n in sorted(os.listdir('fe')):\n"
                "    if n.endswith('.py'):\n"
                "        q=os.path.join('fe',n); c=u.cache_from_source(q)\n"
                "        st=os.stat(q)\n"
                "        if os.path.isfile(c):\n"
                "            b=open(c,'rb').read(16)\n"
                "            if int.from_bytes(b[8:12],'little')=="
                "int(st.st_mtime): print(n)\n")
        return subprocess.run([sys.executable, "-c", code], cwd=ordner,
                              capture_output=True, text=True
                              ).stdout.split()
    for name in ("Frontend_Install.sh", "Frontend_Install_Remote.sh",
                 "Frontend_Install_Offline.sh", "Frontend_Update.sh"):
        with open(os.path.join(REPO, "Scripts", name),
                  encoding="utf-8") as f:
            q = f.read()
        treffer = re.findall(r"^ *\S+ -m compileall [^\n]*$", q, re.M)
        ziel = os.path.join(TMP, name)
        os.makedirs(os.path.join(ziel, "fe"))
        for n, t in (("a.py", "A = 1\n"), ("kaputt.py", "def (\n"),
                     ("z.py", "Z = 1\n")):
            with open(os.path.join(ziel, "fe", n), "w") as f:
                f.write(t)
            alt = os.path.join(ziel, "fe", n)
            os.utime(alt, (1700000000, 1700000000))
        subprocess.run([sys.executable, "-m", "compileall", "-q",
                        os.path.join(ziel, "fe")], capture_output=True)
        for n in ("a.py", "z.py"):           # das Kopieren
            os.utime(os.path.join(ziel, "fe", n), (1700009000, 1700009000))
        r = subprocess.run(
            ["bash", "-c", "set -e\n%s\necho WEITER" % "\n".join(treffer)],
            env=dict(os.environ, FRONTEND_DIR=ziel, PYBIN="python3"),
            capture_output=True, text=True)
        check("%s: alles in fe/, ein Fehler haelt nicht auf" % name,
              len(treffer) == 1 and r.stdout == "WEITER\n" and not r.stderr
              and frisch(ziel) == ["a.py", "z.py"],
              (treffer, r, frisch(ziel)))
        if "Install" in name:
            check("  und nach dem Kopieren",
                  0 < q.rfind("frontend/fe/", 0, q.find("-m compileall"))
                  and "frontend/fe/" not in q[q.find("-m compileall"):])
        else:
            check("  und vor dem Neustart", 0 < q.find("-m compileall")
                  < q.rfind("\nreboot"))

    print("Test 6: die Sicherung")
    check("ohne die Startliste", "startliste.txt" in SICH.DRAUSSEN)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), "; ".join(fehler)))
    sys.exit(1)
print("Alles in Ordnung.")
