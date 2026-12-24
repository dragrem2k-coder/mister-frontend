#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 456: fremde Programme in Scripts/ bleiben unberuehrt.

GEMELDET (GitHub, Issue 2): "The installers remove all CR bytes from every
.sh file in Scripts/. On MiSTer, some .sh files are not shell scripts but
compiled ELF programs." - gamesmenu.sh, remote.sh, zaparoo.sh starteten
nach jedem Update nicht mehr ("Bus error").

  1  der Offline-Installer, wirklich ausgefuehrt
  2  das Update MIT DEM ALTEN Installer: er zerstoert ein letztes Mal nichts
  3  die Schleife aller drei Installer
  4  Sperren: nur fremde, nur leere Ordner, restlos wieder weg
  5  beschaedigte Programme finden
  6  Meldung im Frontend und Erste Hilfe
"""
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.problemloeser as PL                                   # noqa: E402
import fe.skript_schutz as S                                    # noqa: E402

fm = H.fm
fehler = []
INSTALLER = ("Frontend_Install.sh", "Frontend_Install_Remote.sh",
             "Frontend_Install_Offline.sh")
# So stand es bis Build 455 in allen dreien.
ALTE_SCHLEIFE = '''for s in "$FRONTEND_DIR"/*.sh "$SCRIPTS_DIR"/*.sh; do
    [ -f "$s" ] || continue
    tr -d '\\r' < "$s" > "$s.__nl__" 2>/dev/null && mv "$s.__nl__" "$s" \
2>/dev/null || true
done
'''


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (str(info)[-700:],)))
    if not ok:
        fehler.append(was)


def lies(p, art="rb"):
    with open(p, art) as f:
        return f.read()


def schreib(p, b):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(b)
    return p


_z = random.Random(456)
PROGRAMM = b"\x7fELF" + bytes(_z.randrange(256) for _ in range(200000))
FREMD = {"gamesmenu.sh": PROGRAMM, "zaparoo.sh": PROGRAMM[:90000],
         "klein.sh": b"\x7fELF\r\r\n", "mein skript.sh":
         b"#!/bin/bash\r\necho hallo\r\n", "leer.sh": b""}


def block(text):
    """Die Schleife gegen CRLF aus einem Installer."""
    i = text.index("for _q in ")
    return text[i:text.index("\ndone\n", i) + 6]


TMP = tempfile.mkdtemp()
try:
    def mister(name, alt):
        """Paket und Karte bauen, Offline-Installer laufen lassen."""
        o = os.path.join(TMP, name)
        paket, fat = os.path.join(o, "MiSTer_Frontend"), os.path.join(o,
                                                                     "fat")
        shutil.copytree(os.path.join(REPO, "frontend"),
                        os.path.join(paket, "frontend"),
                        ignore=shutil.ignore_patterns("__pycache__", "c"))
        shutil.copytree(os.path.join(REPO, "Scripts"),
                        os.path.join(paket, "Scripts"))
        for d in ("linux", "frontend"):
            os.makedirs(os.path.join(fat, d))
        # eine vorhandene Installation - sonst ruft er vor-update nicht
        schreib(os.path.join(fat, "frontend", "frontend.py"), b"alt = 1\n")
        for n, b in FREMD.items():
            schreib(os.path.join(fat, "Scripts", n), b)
        # ein eigenes Skript kommt mit Windows-Zeilenenden an
        p = os.path.join(paket, "Scripts", "Frontend_Start.sh")
        schreib(p, lies(p).replace(b"\n", b"\r\n"))
        inst = os.path.join(paket, "Scripts", "Frontend_Install_Offline.sh")
        if alt:
            q = lies(inst).decode()
            q = q.replace(block(q), ALTE_SCHLEIFE).replace(
                " --nur-eigene", "")
            schreib(inst, q.encode())
        r = subprocess.run(
            ["bash", inst, "--yes", "--no-autostart", "--no-stream"],
            capture_output=True, text=True, timeout=300,
            env=dict(os.environ, MISTER_ROOT=fat))
        return fat, r

    def heil(fat):
        return [n for n, b in FREMD.items()
                if lies(os.path.join(fat, "Scripts", n)) != b]

    print("Test 1: der Offline-Installer")
    fat, r = mister("neu", False)
    sc = os.path.join(fat, "Scripts")
    check("er laeuft durch", r.returncode == 0, r.stdout + r.stderr)
    check("kein fremdes Programm und Skript veraendert", heil(fat) == [],
          heil(fat))
    check("unsere eigenen: Windows-Zeilenenden weg",
          b"\r" not in lies(os.path.join(sc, "Frontend_Start.sh"))
          and lies(os.path.join(sc, "Frontend_Start.sh"))
          == lies(os.path.join(REPO, "Scripts", "Frontend_Start.sh")))
    check("  ausfuehrbar", os.access(os.path.join(sc, "Frontend_Start.sh"),
                                    os.X_OK))
    check("nichts bleibt liegen, keine Meldung darueber",
          not [n for n in os.listdir(sc) if "__" in n]
          and "Is a directory" not in r.stdout + r.stderr, os.listdir(sc))

    print("Test 2: das Update mit dem alten Installer")
    fat, r = mister("alt", True)
    sc = os.path.join(fat, "Scripts")
    aus = r.stdout + r.stderr
    check("er laeuft durch", r.returncode == 0, aus)
    check("kein fremdes Programm zerstoert", heil(fat) == [], heil(fat))
    check("  und er sagt vorher, was die Zeilen bedeuten",
          "werden geschuetzt" in aus and (
              "Is a directory" not in aus or aus.index("werden geschuetzt")
              < aus.index("Is a directory")), aus)
    check("unsere eigenen sind trotzdem bereinigt",
          b"\r" not in lies(os.path.join(sc, "Frontend_Start.sh")))
    upd = lies(os.path.join(REPO, "Scripts", "Frontend_Update.sh"), "r")
    zeile = next(z for z in upd.splitlines() if z.startswith("rmdir "))
    os.makedirs(os.path.join(sc, "voll.sh.__nl__", "x"))
    r = subprocess.run(["bash", "-c", zeile],
                       env=dict(os.environ, SCRIPTS_DIR=sc),
                       capture_output=True, text=True)
    check("Frontend_Update.sh raeumt die Sperren weg",
          [n for n in os.listdir(sc) if "__" in n] == ["voll.sh.__nl__"]
          and r.returncode == 0 and heil(fat) == [], os.listdir(sc))
    # Gegenprobe: ohne Schutz haette derselbe Lauf sie zerstoert
    o = os.path.join(TMP, "gegen")
    schreib(os.path.join(o, "Scripts", "gamesmenu.sh"), PROGRAMM)
    subprocess.run(["bash", "-c", ALTE_SCHLEIFE], env=dict(
        os.environ, SCRIPTS_DIR=os.path.join(o, "Scripts"),
        FRONTEND_DIR=o))
    kaputt = lies(os.path.join(o, "Scripts", "gamesmenu.sh"))
    check("(Gegenprobe: ohne Schutz waere es zerstoert)",
          kaputt == PROGRAMM.replace(b"\r", b"") != PROGRAMM)

    print("Test 3: alle drei Installer")
    for name in INSTALLER:
        q = lies(os.path.join(REPO, "Scripts", name)).decode()
        # wie bei jemandem, der das Paket nach Scripts/ gelegt hat
        o = os.path.join(TMP, "schleife", name)
        sc = os.path.join(o, "Scripts")
        src = os.path.join(sc, "MiSTer_Frontend")
        for n, b in FREMD.items():
            schreib(os.path.join(sc, n), b)
        for teil, n in (("frontend", "boot.sh"), ("Scripts", "Eigen.sh")):
            schreib(os.path.join(src, teil, n), b"#!/bin/bash\r\n")
            schreib(os.path.join(o, teil, n), b"#!/bin/bash\r\n")
        # dem Namen nach unseres, aber ein Programm
        schreib(os.path.join(src, "Scripts", "Trick.sh"), b"#!/bin/sh\n")
        schreib(os.path.join(sc, "Trick.sh"), PROGRAMM)
        r = subprocess.run(["bash", "-c", "set -eu\n" + block(q)],
                           env=dict(os.environ, SCRIPTS_DIR=sc, SRC=src,
                                    SRC_DIR=src,
                                    FRONTEND_DIR=os.path.join(
                                        o, "frontend")),
                           capture_output=True, text=True)
        check("%s: nur die eigenen" % name, r.returncode == 0
              and all(lies(os.path.join(sc, n)) == b
                      for n, b in FREMD.items())
              and lies(os.path.join(sc, "Eigen.sh")) == b"#!/bin/bash\n"
              and lies(os.path.join(o, "frontend", "boot.sh"))
              == b"#!/bin/bash\n"
              and lies(os.path.join(sc, "Trick.sh")) == PROGRAMM, r)
        check("  nirgends mehr alle Skripte auf einmal",
              '"$SCRIPTS_DIR"/*.sh' not in q and "--nur-eigene" in q)

    print("Test 4: die Sperren")
    o = os.path.join(TMP, "sperre")
    for n in ("a.sh", "b.sh", "Frontend_Install.sh", "c.txt"):
        schreib(os.path.join(o, n), b"#!")
    check("nur fremde .sh", S.schuetzen(o, {"Frontend_Install.sh"})
          == ["a.sh", "b.sh"] and sorted(os.listdir(o)) == [
              "Frontend_Install.sh", "a.sh", "a.sh.__nl__", "b.sh",
              "b.sh.__nl__", "c.txt"], os.listdir(o))
    check("ein zweites Mal stoert nicht",
          S.schuetzen(o, {"Frontend_Install.sh"}) == ["a.sh", "b.sh"])
    schreib(os.path.join(o, "b.sh.__nl__", "Datei"), b"x")
    schreib(os.path.join(o, "d.sh.__nl__"), b"Datei, kein Ordner")
    check("aufheben: nur leere Ordner", S.aufheben(o) == 1
          and os.path.exists(os.path.join(o, "b.sh.__nl__", "Datei"))
          and os.path.exists(os.path.join(o, "d.sh.__nl__")))
    check("kein Ordner Scripts: kein Fehler",
          S.schuetzen(o + "x", set()) == [] and S.aufheben(o + "x") == 0
          and S.beschaedigte(o + "x") == [])

    print("Test 5: beschaedigte finden")
    fat = os.path.join(TMP, "erste", "fat")
    o = os.path.join(fat, "Scripts")
    schreib(os.path.join(o, "heil.sh"), PROGRAMM)
    schreib(os.path.join(o, "kaputt.sh"), kaputt)
    schreib(os.path.join(o, "winzig.sh"), b"\x7fELF" + b"a" * 5000)
    schreib(os.path.join(o, "text.sh"), b"#!/bin/bash\n" + b"#\n" * 90000)
    schreib(os.path.join(o, "spaet.sh"), b"\x7fELF" + b"a" * 150000
            + b"\r" + b"a" * 9)
    check("nur das zerstoerte", S.beschaedigte(o) == ["kaputt.sh"],
          S.beschaedigte(o))

    print("Test 6: im Frontend")

    def hilfe():
        return [b for b in PL.befunde([], fm.t, wurzel_liste=[], fat=fat,
                                      tracker=False)
                if b[1] == fm.t("pl_skripte_t")]
    b = hilfe()
    check("Erste Hilfe nennt es als Problem", len(b) == 1
          and b[0][0] == PL.PROBLEM and "kaputt.sh" in b[0][2]
          and "heil.sh" not in b[0][2], b)
    S.beschaedigte.__defaults__ = (o,)
    S.aufheben.__defaults__ = (o,)
    os.mkdir(os.path.join(o, "rest.sh.__nl__"))
    fe = H.make_frontend(page=0)
    fe.SKRIPTE_GEMELDET = os.path.join(TMP, "gemeldet.json")
    bilder = []
    fe.draw = lambda message=None, **k: bilder.append(message)
    tun = dict(fe._nachzug)["Fremde Programme"]
    tun()
    check("nach dem Start: liegen gebliebene Sperren weg",
          not os.path.exists(os.path.join(o, "rest.sh.__nl__")))
    fe._last_input_time = H.NOW[0]
    check("wird gerade bedient: noch keine Meldung",
          not fe._skripte_tick() and not bilder)
    fe._last_input_time = H.NOW[0] - 600
    check("in Ruhe: einmal", fe._skripte_tick()
          and bilder == [fm.t("skripte_kaputt", 1)]
          and not fe._skripte_tick() and len(bilder) == 1, bilder)
    tun()
    check("  beim naechsten Start nicht noch einmal",
          not fe._skripte_tick() and len(bilder) == 1)
    schreib(os.path.join(o, "noch eins.sh"), kaputt)
    tun()
    check("  ein weiteres schon", fe._skripte_tick() and len(bilder) == 2)
    for n in ("kaputt.sh", "noch eins.sh"):
        schreib(os.path.join(o, n), PROGRAMM)
    tun()
    check("ersetzt: keine Meldung, Erste Hilfe zufrieden",
          not fe._skripte_tick() and hilfe() == [])
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), "; ".join(fehler)))
    sys.exit(1)
print("Alles in Ordnung.")
