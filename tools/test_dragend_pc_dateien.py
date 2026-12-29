#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.0: Dateien auf dem MiSTer und update_all, die Seite am PC.
Die Gegenstelle prueft tools/test_dateien_478.py.

    python3 tools/test_dragend_pc_dateien.py [Ordner fuer Bilder] [de|en]
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "pc_tools"))
import dragend_pc_dateien as D                           # noqa: E402

W = tempfile.mkdtemp(prefix="pcda_")
fehler = []


def check(label, cond, extra=""):
    print(("  ok   " if cond else "  FEHL ") + label
          + ("" if cond else "  -> %s" % (extra,)))
    if not cond:
        fehler.append(label)


def quelle(*p):
    with open(os.path.join(REPO, *p), encoding="utf-8") as f:
        return f.read()


print("Test 1: Regeln und Texte")
de, en = D.TEXTE["de"], D.TEXTE["en"]
check("beide Sprachen vollstaendig, gleich viele Luecken", set(de) == set(en)
      and all(de[n].count("%s") == en[n].count("%s") for n in de),
      set(de) ^ set(en))
q = quelle("frontend", "fe", "pc_dateien.py")
gr = set(re.findall(r'ValueError\("([^"%]+)"\)', q)) - {
    "Bereich ungueltig", "Angaben ungueltig", "nicht erlaubt"}
check("jeder Grund des MiSTer hat einen Satz", all("da_f_" + g in de
                                                   for g in gr),
      [g for g in gr if "da_f_" + g not in de])
check("Namen fuer Windows, nie ein Weg hinaus", [D.pc_name(n) for n in (
    "a:b?.sfc", "..", "..\\x", "a. ", "Zelda (De).sfc")]
    == ["a_b_.sfc", "_", ".._x", "a", "Zelda (De).sfc"])
os.makedirs(os.path.join(W, "x", "tief", "leer"))
for n in ("eins.txt", "x/zwei.txt", "x/tief/drei.txt"):
    with open(os.path.join(W, *n.split("/")), "w") as f:
        f.write(n)
da, ordner = D.sammeln([os.path.join(W, "eins.txt"), os.path.join(W, "x")],
                       "games")
check("Ordner vor ihrem Inhalt, jede Datei an ihren Platz",
      [x[1:] for x in da] == [("games", "eins.txt"), ("games/x", "zwei.txt"),
                              ("games/x/tief", "drei.txt")]
      and ordner == [("games", "x"), ("games/x", "tief"),
                     ("games/x/tief", "leer")], (da, ordner))
check("nach ganz oben auf der USB-Platte", D.sammeln(
    [os.path.join(W, "x")], "")[1][:2] == [("", "x"), ("x", "tief")])
fu = quelle("frontend", "fe", "fern_update.py")
seite = quelle("pc_tools", "dragend_pc_dateien.py")
check("dieselben Tasten auf beiden Seiten", all(
    '"%s"' % n in fu and '"%s")' % n in seite for n in (
        "hoch", "runter", "links", "rechts", "enter", "esc")))

print("Test 2: die Fenster")
py = os.environ.get("DRAGEND_PY_TK") or sys.executable
bilder = [a for a in sys.argv[1:] if os.path.isdir(a)]
for sprache in [a for a in sys.argv[1:] if a in ("de", "en")] or ["de"]:
    m = os.path.join(W, "m_" + sprache)
    for n, x in (("fat/games/Zelda.sfc", b"z" * 250000),
                 ("fat/games/Mario.sfc", b"m"),
                 ("fat/games/Sammlung/a/1.bin", b"1"),
                 ("fat/games/Sammlung/geheim.cfg", b"g"),
                 ("fat/games/Sammlung/x1.bin", b"1"),
                 ("fat/games/Sammlung/x2.bin", b"2"),
                 ("fat/games/Sammlung/x3.bin", b"3"),
                 ("fat/games/NES/x.nes", b"n"),
                 ("fat/games/SNES/x.sfc", b"n"), ("fat/geheim/x", b"g"),
                 ("fat/MiSTer.ini", b"i"), ("fat/retro_geheim.cfg", b"g"),
                 ("usb0/games/PSX/a.cue", b"c")):
        p = os.path.join(m, *n.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(x)
    pc = os.path.join(W, "pc_" + sprache)
    os.mkdir(pc)
    an = os.path.join(W, "an.json")
    with open(an, "w", encoding="utf-8") as f:
        json.dump({"mister": m, "pc": pc, "sprache": sprache,
                   "bilder": bilder[0] if bilder else ""}, f)
    r = subprocess.run([py, os.path.join(HIER,
                                         "_dragend_pc_dateien_probe.py"),
                        an], capture_output=True, text=True,
                       encoding="utf-8", timeout=240)
    try:
        e = json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        e = {}
        check("Oberflaeche laeuft", False, str(r.returncode) + r.stdout[-300:]
              + r.stderr[-1500:])
    for n, wert in e.items():
        check("%s: %s" % (sprache, n), wert is True, wert)
    check("%s: alle Schritte gelaufen, ohne Meldung im Hintergrund"
          % sprache, len(e) >= 30 and "Traceback" not in r.stderr,
          (len(e), r.stderr[-1200:]))

shutil.rmtree(W, ignore_errors=True)
print("\n%s" % ("ALLES GRUEN" if not fehler else "FEHLER: %d" % len(fehler)))
sys.exit(bool(fehler))
