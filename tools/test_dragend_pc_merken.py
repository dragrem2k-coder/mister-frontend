#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.3: gemerkte Listen und der Knopf "Neu einlesen".

    python3 tools/test_dragend_pc_merken.py [Ordner fuer Bilder] [de|en]
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "pc_tools"))
import dragend_pc_merken as D                            # noqa: E402

W = os.path.realpath(tempfile.mkdtemp(prefix="pcme_"))
fehler = []


def check(label, cond, extra=""):
    print(("  ok   " if cond else "  FEHL ") + label
          + ("" if cond else "  -> %s" % (extra,)))
    if not cond:
        fehler.append(label)


def quelle(*p):
    with open(os.path.join(REPO, *p), encoding="utf-8") as f:
        return f.read()


print("Test 1: Texte und Bau")
de, en = D.TEXTE["de"], D.TEXTE["en"]
check("beide Sprachen vollstaendig, gleiche Luecken", set(de) == set(en)
      and all(de[n].count("%s") == en[n].count("%s") for n in de))
for n in (("pc_tools", "bauen_pc.bat"),
          (".github", "workflows", "dragend_pc.yml")):
    check("steckt in der EXE: " + n[-1],
          "--hidden-import dragend_pc_merken" in quelle(*n))


def zeit(*a):
    return time.mktime(a + (0, 0, 0, -1))


jetzt = zeit(2027, 1, 1, 0, 5)
check("heute, gestern, frueher", [D.wann(z, t, jetzt) for t in (de, en)
                                  for z in (zeit(2027, 1, 1, 0, 1),
                                            zeit(2026, 12, 31, 23, 59),
                                            zeit(2026, 12, 30, 23, 59))] == [
    "heute 00:01", "gestern 23:59", "30.12. 23:59",
    "today 00:01", "yesterday 23:59", "2026-12-30 23:59"])
check("Zeitumstellung: gestern bleibt gestern", all(
    D.wann(zeit(*g), de, zeit(*h)).startswith("gestern") for g, h in (
        ((2026, 10, 24, 12, 0), (2026, 10, 25, 23, 30)),
        ((2026, 3, 28, 23, 50), (2026, 3, 29, 23, 30)))))

print("Test 2: die Dateien am PC")
O = os.path.join(W, "listen")
FRAGE = ("MiSTer", "spiele", "SNES", 480, ["/b", "/a"])


def neu():
    return D.Merker(O)


m = neu()
check("noch nichts da", m.holen(*FRAGE) is None)
e = m.setzen(*FRAGE, [{"name": "Ä ☃"}], m.marke("MiSTer", "spiele", "SNES"))
check("gemerkt, auch fuer das naechste Mal", m.holen(*FRAGE) is e
      and neu().holen(*FRAGE) == e)
check("Ordner in anderer Reihenfolge ist egal", neu().holen(
    *FRAGE[:4], ["/a", "/b"]) == e)
check("anderer Build, andere Ordner, anderer MiSTer: gilt nicht", not any((
    neu().holen(*FRAGE[:3], 481, FRAGE[4]),
    neu().holen(*FRAGE[:4], ["/a"]),
    neu().holen("anderer", *FRAGE[1:]),
    neu().holen("MiSTer", "lesen", *FRAGE[2:]),
    neu().holen("MiSTer", "spiele", "NES", *FRAGE[3:]))))
check("Namen, die Windows annimmt, und jeder fuer sich", len({
    m._datei((h, "spiele", s)).lower() for h in ("a:1", "a_1", "..", "a/b")
    for s in ("X:Y", "X_Y", "X/Y")}) == 12 and all(
        not set(':*?"<>|/\\') & set(os.path.relpath(
            m._datei((h, "spiele", "X:Y")), O).replace(os.sep, ""))
        for h in ("a:1", "a/b")))
check("nichts ausserhalb des Ordners", all(
    os.path.abspath(m._datei((h, "spiele", "..")))
    .startswith(os.path.abspath(O) + os.sep) for h in ("..", "../..", "/")))
datei = m._datei(("MiSTer", "spiele", "SNES"))
for was in ("", "{", "[]", "null", '{"format": 1}',
            '{"format": 1, "zeit": "x", "daten": []}',
            '{"format": 1, "zeit": 1, "daten": {}, "build": 480, '
            '"ordner": ["/a", "/b"]}',
            '{"format": 99, "zeit": 1, "daten": [], "build": 480, '
            '"ordner": ["/a", "/b"]}'):
    with open(datei, "w") as f:
        f.write(was)
    check("beschaedigt %r: wie nicht da" % was[:22],
          neu().holen(*FRAGE) is None)

m = neu()
marke = m.marke("MiSTer", "spiele", "SNES")
m.vergessen("MiSTer", None, "SNES")
check("waehrend des Lesens vergessen: nicht angenommen",
      m.setzen(*FRAGE, [], marke) is None and neu().holen(*FRAGE) is None)


def fuellen():
    m = neu()
    for h in ("eins", "zwei"):
        for a in D.ARTEN:
            for s in ("NES", "SNES"):
                m.setzen(h, a, s, 1, [], {} if a in D.MIT_ANGABEN else [],
                         m.marke(h, a, s))
    return m


def rest(m):
    return sum(m.holen(h, a, s, 1, []) is not None for h in ("eins", "zwei")
               for a in D.ARTEN for s in ("NES", "SNES"))


# Cover und Anleitungen stehen auch in "docs" (2.8), das geht mit
for frage, bleibt in ((("eins", None, "SNES"), 12), (("eins", "cover"), 12),
                      (("eins",), 8), ((None, "cover"), 8), ((), 0),
                      (("eins", "lesen", "NES"), 14),
                      (("eins", "cover", None, False), 14),
                      (("eins", "spiele"), 14)):
    m = fuellen()
    m.vergessen(*frage)
    check("vergessen %s" % (frage,), rest(m) == rest(neu()) == bleibt,
          (rest(m), rest(neu())))
    # auch das, was nur als Datei da ist
    fuellen()
    m = neu()
    m.vergessen(*frage)
    check("  auch ungelesene Dateien", rest(m) == bleibt, rest(m))

m = neu()
with open(os.path.join(W, "zu"), "w") as f:
    f.write("x")
m.ordner = os.path.join(W, "zu")             # kein Ordner, sondern Datei
check("nicht schreibbar: gemerkt bis zum Ende", m.setzen(
    "h", "spiele", "X", 1, [], [], m.marke("h", "spiele", "X")) is m.holen(
        "h", "spiele", "X", 1, []))
m.vergessen()

print("Test 3: nachtragen")


def liste():
    m = neu()
    sp = [{"name": n, "pfad": p} for n, p in (
        ("A", "/1/A"), ("B", "/1/B"), ("B", "/2/B"), ("C", "/1/C"))]
    for a, d in (("spiele", sp), ("lesen", [["A"], ["B"], ["C"]]),
                 ("cover", {"spiele": 4, "mit": 1, "fehlend": [
                     dict(x) for x in sp[:3]]})):
        m.setzen("h", a, "S", 1, [], d, m.marke("h", a, "S"))
    return neu()


def lies(a):
    return neu().holen("h", a, "S", 1, [])["daten"]


m = liste()
m.spiel_weg("h", "S", "/1/B", "B")
check("eine von zwei gleichnamigen", len(lies("spiele")) == 3
      and [x[0] for x in lies("lesen")] == ["A", "B", "C"]
      and (lies("cover")["spiele"], lies("cover")["mit"],
           len(lies("cover")["fehlend"])) == (3, 1, 2), lies("cover"))
m.spiel_weg("h", "S", "/2/B", "B")
check("dann die andere", [x[0] for x in lies("lesen")] == ["A", "C"])
m.spiel_weg("h", "S", "/1/C", "C")
check("eines mit Cover", (lies("cover")["spiele"], lies("cover")["mit"],
                          len(lies("cover")["fehlend"])) == (1, 0, 1))
m = liste()
m.cover_da("h", "S", "B")
check("ein Cover gilt fuer beide", lies("cover")["mit"] == 3
      and [x["name"] for x in lies("cover")["fehlend"]] == ["A"])
m.cover_da("h", "S", "C")
check("ein getauschtes aendert nichts", lies("cover")["mit"] == 3)
marke = m.marke("h", "cover", "S")
m.cover_da("h", "S", "A")
check("was unterwegs war, gilt danach nicht", m.setzen(
    "h", "cover", "S", 1, [], {}, marke) is None and lies("cover")["mit"]
    == 4)

print("Test 4: welche Datei welche Liste aendert")
SY = [{"key": "SNES", "ordner": ["/media/fat/games/SNES",
                                 "/media/usb0/games/SNES"]},
      {"key": "GBA", "ordner": ["/media/usb0/GBA"]},
      {"key": "_Arcade", "ordner": ["/media/fat/_Arcade"]}]
for p, soll in (("games/SNES/x.sfc", [(None, "SNES")]),
                ("games/SNES2/x.sfc", [(None, None)]),
                ("GBA/x.gba", [(None, "GBA")]),
                ("_Arcade/x.mra", [(None, "_Arcade")]),
                ("_Console/x.rbf", []), ("linux", []),
                ("games", [(None, "SNES")]), ("", [(None, None)])):
    check("%r" % p, D.betroffen(SY, p) == soll, D.betroffen(SY, p))

print("Test 4b: nie alte Namen auf der Seite Anleitungen")


class Kl(object):
    host, port = "h", 1
    n = 0
    alt = [["A", "A", "pdf"], ["Weg", "Weg", ""]]

    def lesen(self, sk):
        D.NETZ.GEFRAGT[self.host, self.port, sk] = time.monotonic()
        return self.alt

    def spiele(self, sk):
        self.n += 1
        return [{"name": x, "anzeige": x.lower()} for x in "AABC"]

    def spiel_lesen(self, sk, name):
        return {"anleitung": {"art": "txt"} if name == "B" else None}


k = Kl()
check("zum ersten Mal: nur eine Frage", D.ARTEN["lesen"](k, "S") is k.alt
      and not k.n)
check("gleich noch einmal: mit den frischen Spielen", D.ARTEN["lesen"](
    k, "S") == [["A", "A", "pdf"], ["B", "b", "txt"], ["C", "c", ""]])
D.NETZ.GEFRAGT["h", 1, "S"] -= D.ALT_NAMEN + 1
check("spaeter wieder nur eine", D.ARTEN["lesen"](k, "S") is k.alt
      and k.n == 1)
q = quelle("frontend", "fe", "verwaltung.py")
check("laenger, als der MiSTer merkt", float(q.split(
    "SPIELE_MERKEN = ")[1].split()[0]) < D.ALT_NAMEN)

print("Test 5: die drei Seiten")
PY = os.environ.get("DRAGEND_PY_TK") or sys.executable
bilder = sys.argv[1] if len(sys.argv) > 1 else ""
for s in sys.argv[2:3] or ("de", "en"):
    o = os.path.join(W, s)
    os.makedirs(o)
    an = os.path.join(o, "angaben.json")
    with open(an, "w", encoding="utf-8") as f:
        json.dump({"ordner": o, "sprache": s, "bilder": bilder}, f)
    try:
        r = subprocess.run(
            [PY, os.path.join(HIER, "_dragend_pc_merken_probe.py"), an],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=200)
        aus, err = r.stdout.decode(), r.stderr.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as x:
        aus, err = "", "zu lange " + str(x.stderr)[-1500:]
    if "No module named" in err or "no display" in err:
        print("  --   keine Oberflaeche hier - uebersprungen")
        break
    try:
        erg = json.loads(aus.strip().splitlines()[-1])
    except (ValueError, IndexError):
        erg = {}
    for n, w in erg.items():
        check("%s: %s" % (s, n), w is True, w)
    check("%s: alle Schritte gelaufen, ohne Meldung im Hintergrund" % s,
          len(erg) == 49 and "Traceback" not in err,
          "%d %s" % (len(erg), err[-1500:]))

shutil.rmtree(W, ignore_errors=True)
print("\n" + ("FEHLGESCHLAGEN: " + ", ".join(fehler) if fehler
              else "ALLES GRUEN"))
sys.exit(1 if fehler else 0)
