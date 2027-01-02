#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build 484: Cover von Libretro, dann vom Webhost, dann von GitHub.

Libretro nennt Cover, die es nicht ausliefert (404). GitHub schickt fuer
einen Verweis nur dessen Namen als Text. Ohne Netz, alles nachgebaut.

  1  beide Programme haben denselben Code
  2  Reihenfolge, und nur echte Bilder zaehlen
  3  Verweise bei GitHub
  4  Webhost: Liste nur einmal, Namen, Pausen, abschaltbar
  5  Coverlisten, wenn Libretro ganz weg ist
  6  der Lauf am MiSTer und der in Dragend PC
"""
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import threading
import urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
for p in ("frontend", "pc_tools"):
    sys.path.insert(0, os.path.join(REPO, p))
import dragend_pc_arbeit as ARB                             # noqa: E402
import dragend_pc_cover as PC                               # noqa: E402
import mister_boxart as MB                                  # noqa: E402
from fe.systems import LIBRETRO_DB, LIBRETRO_DB_ENDUNG      # noqa: E402

fails = []
TMP = tempfile.mkdtemp(prefix="cq484_")
DB = "Nintendo - Super Nintendo Entertainment System"
PNG = b"\x89PNG\r\n\x1a\n"


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:400]) if not cond else ""))
    if not cond:
        fails.append(label)


class Antwort(Exception):
    def __init__(self, code):
        Exception.__init__(self, "HTTP %d" % code)
        self.code = code


class Netz(object):
    """lib/host/git: {Name: Bytes}. Was in libliste steht und in lib fehlt,
    gibt 404 wie das echte Libretro."""

    def __init__(self, libliste=(), lib=None, host=None, git=None, tot=()):
        self.libliste, self.lib = list(libliste), lib or {}
        self.host, self.git, self.tot = host or {}, git or {}, set(tot)
        self.log, self.sperre = [], threading.Lock()

    def __call__(self, url, timeout=45):
        for wo, basis in (("lib", MB.LIBRETRO_BASE), ("host", MB.COVER_HOST),
                          ("git", MB.GITHUB_RAW), ("api", MB.GITHUB_API)):
            if url.startswith(basis):
                break
        else:
            raise AssertionError("fremde Adresse " + url)
        name = urllib.parse.unquote(url.rsplit("/", 1)[1])
        with self.sperre:
            self.log.append((wo, name))
        if wo in self.tot:
            raise OSError("keine Verbindung")
        if not name:
            namen = self.libliste if wo == "lib" else self.host
            return "".join('<a href="%s">x</a>' % urllib.parse.quote(n)
                           .replace("%26", "&amp;")
                           for n in namen).encode() + b'<a href="?C=N;O=D">'
        d = {"lib": self.lib, "host": self.host, "git": self.git}.get(wo, {})
        if name not in d:
            raise Antwort(404)
        return d[name]

    def wo(self):
        return [w for w, _n in self.log]


print("Test 1: derselbe Code in beiden Programmen")
block = []
for datei in ("frontend/mister_boxart.py", "pc_tools/dragend_pc_cover.py"):
    with open(os.path.join(REPO, datei), encoding="utf-8") as f:
        s = f.read()
    block.append(s[s.index("# ---- Webhost (Anfang)"):
                   s.index("# ---- Webhost (Ende)")])
check("der Block ist wortgleich", block[0] == block[1])
check("und die Adressen darum herum auch",
      all(getattr(MB, n) == getattr(PC, n) for n in (
          "LIBRETRO_BASE", "GITHUB_RAW", "GITHUB_API")))
bekannt = set(LIBRETRO_DB.values()) | set(LIBRETRO_DB_ENDUNG.values())
check("jeder Ordner gehoert zu einer Datenbank, die Dragend kennt",
      set(MB.COVER_HOST_ORDNER) <= bekannt,
      set(MB.COVER_HOST_ORDNER) - bekannt)
check("kein Ordner doppelt", len(set(MB.COVER_HOST_ORDNER.values()))
      == len(MB.COVER_HOST_ORDNER))
check("die grossen Systeme sind dabei",
      {LIBRETRO_DB[k] for k in ("NES", "SNES", "Genesis", "N64", "PSX",
                                "GAMEBOY", "GBC", "GBA", "SMS", "Saturn")}
      <= set(MB.COVER_HOST_ORDNER))

for WO, M in (("MiSTer", MB), ("PC", PC)):
    print("Test 2 (%s): Reihenfolge" % WO)
    # Build 500 (NUTZER): erst der Webhost, dann Libretro, dann GitHub
    n = Netz(host={"A.png": PNG + b"host"}, lib={"A.png": PNG + b"lib",
                                                 "B.png": PNG + b"lib"},
             git={"B.png": PNG + b"git", "C.png": PNG + b"git"})
    q = M.CoverQuellen(n)
    check("Webhost zuerst, dann fragt niemand weiter",
          q.cover(DB, "A.png") == PNG + b"host"
          and set(n.wo()) == {"host"}, n.log)
    n.log[:] = []
    check("nicht beim Webhost: Libretro, GitHub bleibt aussen vor",
          q.cover(DB, "B.png") == PNG + b"lib"
          and n.wo() == ["lib"], n.log)
    check("nirgends sonst: GitHub", q.cover(DB, "C.png") == PNG + b"git")
    check("gar nicht da: None", q.cover(DB, "D.png") is None)
    check("gezaehlt", q.zahl == {"Libretro": 1, "Webhost": 1, "GitHub": 1},
          q.zahl)
    n = Netz(lib={"A.png": b"<html>Wartung</html>"},
             host={"A.png": b""}, git={"A.png": b"\xff\xd8\xff" + b"x"})
    check("kein Bild zaehlt nicht, ein JPEG schon",
          M.CoverQuellen(n).cover(DB, "A.png") == b"\xff\xd8\xffx", n.log)

    print("Test 3 (%s): Verweise bei GitHub" % WO)
    n = Netz(git={"A.png": b"./B (USA).png\n", "B (USA).png": b"C.png",
                  "C.png": PNG, "Kreis.png": b"Kreis.png",
                  "Boese.png": b"../../fremd/x.png", "Text.png": b"hallo",
                  "Lang.png": b"x" * 400 + b".png"})
    q = M.CoverQuellen(n)
    check("zwei Verweise hintereinander", q.cover(DB, "A.png") == PNG)
    n.log[:] = []
    check("im Kreis: nach vier Versuchen Schluss",
          q.cover(DB, "Kreis.png") is None and n.wo().count("git") == 4,
          n.log)
    n.log[:] = []
    check("ein Verweis aus dem Ordner heraus wird nicht verfolgt",
          q.cover(DB, "Boese.png") is None and n.wo().count("git") == 1,
          n.log)
    n.log[:] = []
    check("anderer Text ist kein Verweis", q.cover(DB, "Text.png") is None
          and q.cover(DB, "Lang.png") is None
          and n.wo().count("git") == 2, n.log)

    print("Test 4 (%s): der Webhost" % WO)
    n = Netz(host={"Bill _ Ted (USA).jpg": b"\xff\xd8\xffbt",
                   "Tom & Jerry (Europe).png": PNG + b"tj",
                   "Sonic (Japan).png": PNG, "Sonic (USA).png": PNG + b"u",
                   "Street Fighter Alpha (USA).png": PNG})
    q = M.CoverQuellen(n)
    check("gleicher Name in anderer Schreibweise oder Endung",
          q.cover(DB, "Bill & Ted (USA).png") == b"\xff\xd8\xffbt", n.log)
    check("Sonderzeichen in der Liste",
          q.cover(DB, "Tom _ Jerry (Europe).png") == PNG + b"tj", n.log)
    check("eine andere Fassung zaehlt hier nicht als dasselbe Cover",
          q.cover(DB, "Bill & Ted (Europe).png") is None)
    check("die Liste wird nur einmal geladen",
          n.log.count(("host", "")) == 1, n.log)
    check("Spiel, das Libretro nicht kennt: beste Region, sonst nichts",
          [q.host_name(DB, s) for s in (
              "Sonic (Germany)", "Street Fighter Alpha 2 (USA)")]
          == ["Sonic (USA).png", None],
          [q.host_name(DB, s) for s in (
              "Sonic (Germany)", "Street Fighter Alpha 2 (USA)")])
    n.log[:] = []
    check("Arcade: der Webhost wird gar nicht gefragt",
          q.host_name("MAME", "Sonic") is None
          and q.cover("MAME", "Sonic (USA).png") is None
          and "host" not in n.wo(), n.log)
    zeit = [0.0]
    n = Netz(host={"A.png": PNG}, tot=("host",))
    q = M.CoverQuellen(n, uhr=lambda: zeit[0])

    def fragen(anzahl):
        n.log[:] = []
        for _ in range(anzahl):
            q.cover(DB, "A.png")
        return n.wo().count("host")
    a = fragen(5)
    zeit[0] = 59
    b = fragen(1)
    zeit[0] = 61
    c = fragen(5)
    zeit[0] = 61 + 119
    d = fragen(1)
    check("Webhost antwortet nicht: 2 Versuche, 1 min, dann 2 min Pause",
          (a, b, c, d) == (2, 0, 2, 0), (a, b, c, d))
    n.tot.clear()
    zeit[0] = 61 + 121
    check("ist er wieder da, liefert er wieder",
          q.cover(DB, "A.png") == PNG and q.pause == q.HOST_PAUSE)
    n.log[:] = []
    n.host = {"A.png": PNG}
    for _ in range(6):
        q.cover(DB, "Fehlt.png")
        q._vom_host(M.COVER_HOST + "SNES/Fehlt.png")
    check("404 heisst nicht, dass er weg ist",
          q.cover(DB, "A.png") == PNG, n.log)
    n = Netz(host={"A.png": PNG}, git={"A.png": PNG + b"g"})
    q = M.CoverQuellen(n, host_an=False)
    check("abgeschaltet: kein einziger Abruf dort, GitHub liefert",
          q.cover(DB, "A.png") == PNG + b"g" and "host" not in n.wo()
          and q.host_name(DB, "A") is None)

print("Test 5: Coverlisten")
n = Netz(libliste=["A.png"], host={"H.png": PNG})
MB.http_get = n
MB.QUELLEN = MB.CoverQuellen(lambda u, timeout=45: MB.http_get(u, timeout))
check("Libretro hat Vorrang", MB.list_covers(DB)
      == (["A.png"], "thumbnails.libretro.com")
      and PC.list_covers(DB, n) == (["A.png"], "thumbnails.libretro.com"))
n.tot.add("lib")
check("Libretro weg: Liste vom Webhost",
      MB.list_covers(DB) == (["H.png"], "Webhost")
      and PC.list_covers(DB, n) == (["H.png"], "Webhost"),
      (MB.list_covers(DB), PC.list_covers(DB, n)))
n.tot.update(("host", "api"))
check("alles weg: leer, kein Absturz", MB.list_covers("MAME") == ([], None)
      and PC.list_covers(DB, n) == ([], None))

print("Test 6: die beiden Laeufe")
SPIELE = ["Gut (USA)", "Weg (USA)", "Verweis (USA)", "Nur Host (USA)",
          "Nirgends (USA)"]


def netz6():
    return Netz(libliste=["Gut (USA).png", "Weg (USA).png",
                          "Verweis (USA).png"],
                lib={"Gut (USA).png": PNG + b"1"},
                host={"Weg (USA).png": PNG + b"2",
                      "Nur Host (Europe).png": PNG + b"4"},
                git={"Verweis (USA).png": b"Ziel (USA).png",
                     "Ziel (USA).png": PNG + b"3"})


SOLL = {"Gut (USA)": PNG + b"1", "Weg (USA)": PNG + b"2",
        "Verweis (USA)": PNG + b"3", "Nur Host (USA)": PNG + b"4"}
MB.http_get = netz6()
MB.QUELLEN = MB.CoverQuellen(MB._quelle_holen)
MB._docs_cover = None
gesamt = {"roms": 0, "neu": 0, "vorhanden": 0, "fehlend": 0, "update_all": 0}
ausgabe = io.StringIO()
with contextlib.redirect_stdout(ausgabe):
    MB.process_system("SNES", [(s, ".sfc") for s in SPIELE], {".sfc": DB},
                      TMP, None, (300, 350), gesamt)
ausgabe = ausgabe.getvalue()
# Build 487: hinter jedem Cover steht, woher es kam
check("MiSTer: die Quelle steht hinter jedem Cover",
      dict(re.findall(r"\] (.+? \(USA\)) \((\w+)\)", ausgabe))
      == {"Gut (USA)": "Libretro", "Weg (USA)": "Webhost",
          "Verweis (USA)": "GitHub", "Nur Host (USA)": "Webhost"}
      and "Namensliste mit 3 Covern" in ausgabe, ausgabe)
ist = {}
for f_ in os.listdir(os.path.join(TMP, "SNES")):
    if f_.endswith(".png"):
        with open(os.path.join(TMP, "SNES", f_), "rb") as f:
            ist[f_[:-4]] = f.read()
check("MiSTer: vier Cover richtig abgelegt", ist == SOLL, ist)
with open(os.path.join(TMP, "fehlend_SNES.txt")) as f:
    check("eines steht als fehlend da", f.read() == "Nirgends (USA)"
          and gesamt["neu"] == 4 and gesamt["fehlend"] == 1, gesamt)
with open(os.path.join(REPO, "frontend", "mister_boxart.py"),
          encoding="utf-8") as f:
    check("am MiSTer abschaltbar mit cover_host_aus",
          re.search(r'COVER_HOST_AUS = "/media/fat/frontend/cover_host_aus"'
                    r'\n[\s\S]*\nQUELLEN = [^#]*host_an=not os\.path\.exists\('
                    r'COVER_HOST_AUS\)', f.read()) is not None)


class Klient(object):
    def __init__(self):
        self.da = {}

    def cover_hochladen(self, sk, pfad, daten, nur=None):
        self.da[pfad] = daten
        return {"pfade": [pfad]}


k = Klient()
lauf = ARB.KomplettLauf(k, holen=netz6())
lauf._laden([("SNES", {"name": s, "pfad": s, "db": DB}) for s in SPIELE],
            "hd")
st = lauf.stand()
check("PC: dieselben vier Cover", k.da == SOLL, (k.da, st["meldungen"]))
check("PC: richtig gezaehlt", (st["geladen"], st["nicht_gefunden"],
                               st["fertig"], st["fehler"]) == (4, 1, 5, 0),
      st)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
