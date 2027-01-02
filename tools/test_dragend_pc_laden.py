#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.7: Bilder und Anleitungen aus dem Netz, mit fe/pc_docs.py
(Build 498). Ins Netz geht der Test nicht.

    python3 tools/test_dragend_pc_laden.py [Ordner fuer Bilder] [de|en]
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "pc_tools"))
sys.path.insert(1, os.path.join(REPO, "frontend"))
import dragend_pc_laden as L                             # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402
import dragend_pc_uebersicht as UE                       # noqa: E402
import fe.anleitung as ANL                               # noqa: E402
import fe.art as ART                                     # noqa: E402
import fe.namensindex as NIDX                            # noqa: E402
import fe.systems as SYSTEMS                             # noqa: E402

W = tempfile.mkdtemp(prefix="pcld_")
fehler = []


def check(label, cond, extra=""):
    print(("  ok   " if cond else "  FEHL ") + label
          + ("" if cond else "  -> %s" % (extra,)))
    if not cond:
        fehler.append(label)


def quelle(*p):
    with open(os.path.join(REPO, *p), encoding="utf-8") as f:
        return f.read()


print("Test 1: Texte, Tabelle und Namen")
de, en = L.TEXTE["de"], L.TEXTE["en"]
check("beide Sprachen vollstaendig, gleiche Luecken", set(de) == set(en)
      and all([de[n].count(x) for x in ("%s", "%d")]
              == [en[n].count(x) for x in ("%s", "%d")] for n in de),
      set(de) ^ set(en))
alle = {e[1] for e in SYSTEMS.alle_systeme()} | {"ARCADE"}
check("nur Systeme, die Dragend kennt", set(L.QUELLEN) <= alle,
      set(L.QUELLEN) - alle)
NAMEN = ["Ace of Aces (Europe) [!]", "Élan (J) (Rev 1)", "a)b(c", "", "(x)",
         "007 - The World is Not Enough (U)", "King of '98, The {x}", "3x3 Ä",
         "[Chart] E.V.O.", "((a) b) c", "ß straße", "Mega  Man X²"]
check("Vergleichsname wie in Dragend", [L.vergleichsname(n) for n in NAMEN]
      == [NIDX.vergleichsname(n) for n in NAMEN])
check("Anleitungen der CD-Systeme liegen beim Nachbarn",
      "TGFX16" in ANL.docs_namen("TGFX16CD")
      and "NEOGEO" in ANL.docs_namen("NEOGEOCD")
      and ANL.docs_namen("SNES") == ["SNES"])
check("die Bilder suchen wie bisher", ART.docs_namen("Genesis")
      == ["Genesis", "MegaDrive", "Genesis"]
      and ART.docs_namen("SMW_HACKS") == ["SMW_HACKS", "SNES"],
      ART.docs_namen("Genesis"))
for n in (("pc_tools", "bauen_pc.bat"),
          (".github", "workflows", "dragend_pc.yml")):
    check("steckt in der EXE: " + n[-1],
          "--hidden-import dragend_pc_laden" in quelle(*n))

print("Test 2: Zuordnung")


def e(stamm, art="cover", ordner="NEOGEO/Artwork"):
    return L.Eintrag(art, stamm, ".jpg", ordner, 10, "x", "u/" + stamm)


z = L.Zuordner([e(x) for x in (
    "Spiel (Japan)", "Spiel (USA)", "Spiel (Europe)", "!Spiel", "kof98",
    "Doppelt", "Doppelt Zwei")], [
        ("King of Fighters '98 (NGM-2420)", "kof98"), ("kof98h", "kof98"),
        ("Gleich", "Doppelt"), ("Gleich (USA)", "Doppelt Zwei"),
        ("Supeiru (Japan)", "Spiel (USA)")])


def f(*a):
    x = z.finden(*a)
    return x and x.stamm


check("genau geht vor", f("Spiel (Japan)") == "Spiel (Japan)")
check("sonst dieselbe Region", f("Spiel (Europe) (Rev 1)")
      == "Spiel (Europe)")
check("sonst die beste Region, nie das Beiblatt", f("Spiel") == "Spiel (USA)",
      f("Spiel"))
check("ueber die Namensliste", f("Supeiru (Japan) (Rev A)") == "Spiel (USA)"
      and f("King of Fighters '98") == "kof98")
check("der ROM-Satz geht vor", f("Spiel (USA)", "kof98h") == "kof98")
check("zweideutig: lieber keins", f("Gleich (Japan)") is None
      and f("Gleich") == "Doppelt", f("Gleich (Japan)"))
check("mit Nummer davor", f("012 Spiel (Japan)") == "Spiel (Japan)")
check("unbekannt", f("Nie gehoert") is None and f("(nur Klammern)") is None)
check("der Name auf der Karte", [L.zielname(*x) for x in (
    ("Spiel (Europe)", e("Spiel (USA)")), ("King of Fighters '98",
                                           e("kof98")),
    ("(x)", e("(y)")))] == ["Spiel (USA).jpg", "King of Fighters '98.jpg",
                            "(x).jpg"])
a, b = [(e("a"), "a.jpg"), (e("b"), "b.jpg")], [
    (e("a"), "A.jpg"), (e("a", ordner="SNES/Artwork"), "a.jpg")]
check("zwei Systeme, ein Ordner: jede Datei nur einmal",
      UE.ohne_doppelte([("X", a), ("Y", b), ("Z", a[:1])])
      == [("X", a), ("Y", b[1:])])
check("Platz auf der Karte zaehlt ganze Bloecke", L.umfang(
    [(e("a"), "a"), (e("b"), "b")], 100) == (2, 20, 200)
    and L.umfang([(e("a"), "a")]) == (1, 10, 10))

print("Test 3: nur diese Adressen, und warten statt draengeln")
try:
    L.holen("https://example.org/x", 10)
    check("fremde Adresse abgelehnt", False)
except NETZ.Fehler as x:
    check("fremde Adresse abgelehnt", str(x) == "fremde Adresse")
folge, gewartet = [], []
echt = L.urllib.request.urlopen, L.time.sleep


class Antwort(object):
    def __init__(self, daten):
        self.daten = [daten]

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def read(self, _n):
        return self.daten.pop() if self.daten else b""


def urlopen(req, timeout=0):
    x = folge.pop(0)
    if isinstance(x, bytes):
        return Antwort(x)
    raise urllib.error.HTTPError(req.full_url, x, "", {"Retry-After": "7"},
                                 None)


L.urllib.request.urlopen, L.time.sleep = urlopen, gewartet.append
U = L.PDF_URL + "x"
folge[:] = [503, 429, b"da"]
check("ueberlastet: wartet so lange wie verlangt", L.holen(U, 10) == b"da"
      and gewartet == [7.0, 7.0], gewartet)


def grund(hoechstens=10):
    try:
        return L.holen(U, hoechstens)
    except NETZ.Fehler as x:
        return x.status or str(x)


folge[:] = [404, b"nie"]
check("gibt es nicht: nicht noch einmal", grund() == 404 and len(folge) == 1)
folge[:] = [503, 503, 503, b"nie"]
check("dreimal ist genug", grund() == 503 and len(folge) == 1)
folge[:] = [b"x" * 11]
check("zu gross bricht ab", grund() == "zu gross")
L.urllib.request.urlopen, L.time.sleep = echt

print("Test 4: der Lauf gibt auf, wenn es keinen Sinn mehr hat")


class K(object):
    def __init__(self, fehler=None):
        self.f, self.hoch, self.ende = fehler, [], 0

    def docs_hoch(self, _sk, _art, _ordner, name, _daten):
        if self.f:
            raise self.f
        self.hoch.append(name)
        return True

    def docs_ende(self, _sk):
        self.ende += 1


def lauf(k, lader, n=40, art="anleitung"):
    import hashlib
    p = [(L.Eintrag(art, "s%d" % i, ".pdf", "SNES/Manuals", 2,
                    hashlib.md5(b"ab").hexdigest(), "u%d" % i), "s%d.pdf" % i)
         for i in range(n)]
    x = L.LadeLauf(k, [("SNES", p)], lader)
    x.starten()
    x.warten(20)
    return x.stand()


geholt = []


def gut(u, _n, _s):
    geholt.append(u)
    return b"ab"


k = K()
s = lauf(k, gut)
check("alles da, am Ende eine Meldung", s["neu"] == 40 and k.ende == 1
      and s["phase"] == "fertig" and s["bytes_fertig"] == 80, s)


def schlecht(u, _n, _s):
    geholt.append(u)
    raise NETZ.Fehler("HTTP 503", 503)


del geholt[:]
s = lauf(K(), schlecht)
check("fuenf Fehler am Stueck: Schluss", s["phase"] == "fehler"
      and len(geholt) <= 7 and s["neu"] == 0, (s, len(geholt)))
for x in (NETZ.Fehler("kein Platz", 400), NETZ.Fehler("weg")):
    del geholt[:]
    s = lauf(K(x), gut)
    check("MiSTer sagt „%s“: Schluss" % x, s["phase"] == "fehler"
          and s["fehlertext"] == str(x) and len(geholt) <= 3, s)
s = lauf(K(NETZ.PinNoetig("PIN noetig", 401)), gut)
check("PIN noetig: fragt danach", s["phase"] == "pin", s)
s = lauf(K(), lambda u, _n, _s: b"xy" if u == "u3" else b"ab")
check("falsche Pruefsumme: nur diese fehlt", s["neu"] == 39
      and s["fehler"] == 1 and s["phase"] == "fertig", s)

print("Test 5: das Fenster")
py = os.environ.get("DRAGEND_PY_TK") or sys.executable
bilder = [a for a in sys.argv[1:] if os.path.isdir(a)]
umgebung = dict(os.environ)
if os.environ.get("DRAGEND_WINSTUB"):
    umgebung["PYTHONPATH"] = os.environ["DRAGEND_WINSTUB"]
for sprache in [a for a in sys.argv[1:] if a in ("de", "en")] or ["de"]:
    o = os.path.join(W, sprache)
    os.mkdir(o)
    an = os.path.join(o, "an.json")
    with open(an, "w", encoding="utf-8") as g:
        json.dump({"ordner": o, "sprache": sprache,
                   "bilder": bilder[0] if bilder else ""}, g)
    r = subprocess.run([py, os.path.join(
        HIER, "_dragend_pc_laden_probe.py"), an], capture_output=True,
        text=True, encoding="utf-8", timeout=100, env=umgebung)
    try:
        erg = json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        erg = {}
        check("Oberflaeche laeuft", False, str(r.returncode) + r.stdout[-300:]
              + r.stderr[-1500:])
    for n, wert in erg.items():
        check("%s: %s" % (sprache, n), wert is True, wert)
    check("%s: alle Schritte gelaufen, ohne Meldung im Hintergrund"
          % sprache, len(erg) >= 70 and "Traceback" not in r.stderr,
          (len(erg), r.stderr[-1200:]))
shutil.rmtree(W, ignore_errors=True)
print("\n" + ("ALLES GRUEN" if not fehler else "FEHLER: %d" % len(fehler)))
sys.exit(bool(fehler))
