#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 490: die Handy-Seite (fe/handy.py, handy.html, fe/qr.py).

  1. Die Liste: alle Systeme samt Arcade, Hybrid und gezippten ROMs, ohne
     Ausgeblendetes, ohne gemerkte Filter, jede .mra einmal
  2. Suchen: mehrere Worte, Akzente, eigene Namen, Reihenfolge, Seiten, Tempo
  3. Die Wege: Kennungen statt Pfade, Favoriten, Zuletzt, Zufall, Schutz
  4. Starten in Dragend: Core, Disc, Stelle, laufendes Spiel, Verfall
  5. Beenden vom Handy aus (wait_game_exit)
  6. Der QR-Code, mit einem eigenen Leser zurueckgelesen
  7. Die Seite selbst und der Bildschirm im Menue

    PYTHONPATH=<Attrappen unter Windows> python3 tools/test_handy_490.py
"""
import json
import os
import re
import shutil
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path[:0] = [HIER, os.path.join(WURZEL, "frontend")]
ECHTE_UHR = time.perf_counter

import _harness as H                                       # noqa: E402
import fe.game_state as GS                                 # noqa: E402
import fe.handy as HY                                      # noqa: E402
import fe.input as I                                       # noqa: E402
import fe.menue_ordnung as MO                              # noqa: E402
import fe.naming as NA                                     # noqa: E402
import fe.qr as QR                                         # noqa: E402
import fe.translations as TR                               # noqa: E402
import fe.versteckt as VS                                  # noqa: E402
import fe.verwaltung as VW                                 # noqa: E402

fm = H.fm
fails = []


def check(name, ok, hinweis=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         "" if ok else "  " + str(hinweis)))
    if not ok:
        fails.append(name)


def wirft(was, art=ValueError):
    try:
        was()
    except art as e:
        return e
    return None


TMP = tempfile.mkdtemp(prefix="handy_")
GS.FAVORITES_FILE = os.path.join(TMP, "favorites.json")
GS.RECENT_FILE = os.path.join(TMP, "recently_played.json")
NA.EIGENE_NAMEN_FILE = os.path.join(TMP, "eigene_namen.json")
VERSTECKT, EIGENE = {}, {}
VS.laden = lambda pfad=None: VERSTECKT
HY.eigene_namen = lambda: EIGENE


def spiel(name, sk="SNES", end=".sfc", ordner="/media/usb0/games/SNES"):
    return (name, "game", ("%s/%s%s" % (ordner, name, end), end, sk,
                           "_Console/SNES", (2, "f", 0)))


def mra(name, ordner="/media/fat/_Arcade"):
    return (name, "core", "%s/%s.mra" % (ordner, name))


def knoten(items=(), **ordner):
    return {"items": list(items), "folders": ordner}


KATS = [
    ("Favoriten", knoten([spiel("Nur Favorit")]), None),
    ("SNES (5)", knoten(
        [spiel("Legend of Zelda, The - A Link to the Past (USA)"),
         spiel("Super Mario World (USA)"),
         spiel("Super Mario World (Europe)")],
        Hacks=knoten([spiel("Pokémon Fantasie"), spiel("Geheim")])), "SNES"),
    ("Mein Filter", knoten([spiel("Super Mario World (USA)")]), "SNES"),
    ("NES (1)", knoten([("Zelda II", "game", (
        "/media/usb0/games/NES/Alles.zip/Zelda II.nes", ".nes", "NES",
        "_Console/NES", (2, "f", 1)))]), "NES"),
    ("Arcade (2)", knoten(
        [mra("Street Fighter II"), mra("Strider")],
        _Genre=knoten([mra("Strider", "/media/fat/_Arcade/_Genre")]),
        Kern=knoten([("Menue", "core", "/media/fat/menu.rbf")])), "ARCADE"),
    ("Hybrid & Ports", knoten([("Doom", "core",
                                "/media/fat/_Other/Doom_20260101.rbf")]),
     None),
    ("System", knoten([("Neustart", "reboot", None)]), None),
]


def handy(kats=KATS, **mehr):
    a = dict(start_fn=lambda *x: GESTARTET.append(x),
             stand_fn=lambda: {"laeuft": None, "offen": False},
             gemerkte_fn=lambda: {"Mein Filter"})
    a.update(mehr)
    return HY.Handy(lambda: kats, **a)


GESTARTET = []
h = handy()

# ---------------------------------------------------------------------------
print("Test 1: die Liste")
# ---------------------------------------------------------------------------
s = {x["key"]: x for x in h.systeme()}
check("SNES, NES, Arcade und Hybrid, sonst nichts",
      list(s) == ["SNES", "NES", "ARCADE", "HYBRID"], list(s))
check("Unterordner zaehlen mit", s["SNES"]["anzahl"] == 5, s)
check("eine .mra in zwei Ordnern steht einmal da, Cores ohne .mra nicht",
      s["ARCADE"]["anzahl"] == 2, s)
VERSTECKT.update({"SNES": {"Geheim"}, "NES": {""}})
s = {x["key"]: x["anzahl"] for x in h.systeme()}
check("Ausgeblendetes fehlt, auch ein ganzes System",
      s == {"SNES": 4, "ARCADE": 2, "HYBRID": 1}, s)
VERSTECKT.clear()
VERSTECKT["SNES"] = {"Hacks"}
check("und ein ausgeblendeter Ordner",
      {x["key"]: x["anzahl"] for x in h.systeme()}["SNES"] == 3)
VERSTECKT.clear()
teile = h.teile()
check("zweimal dieselbe Liste: nichts neu gebaut", h.teile() is teile)
neue = list(KATS)
g = handy(kats=neue)
a = g.teile()
neue[3] = ("NES (2)", knoten([spiel("Neu", "NES", ".nes")]), "NES")
check("eine neue Liste des Frontends kommt an",
      g.teile() is not a and g.suchen("neu")["gesamt"] == 1)
neue[3] = ("NES (2)", knoten([spiel("Anders", "NES", ".nes")]), "NES")
check("auch bei gleichem Namen und gleicher Zahl",
      g.suchen("anders")["gesamt"] == 1 and not g.suchen("neu")["gesamt"])

# ---------------------------------------------------------------------------
print("Test 2: suchen")
# ---------------------------------------------------------------------------


def namen(*a, **k):
    return [x["name"] for x in h.suchen(*a, **k)["treffer"]]


check("Zelda in zwei Systemen", namen("zelda") == [
    "Zelda II", "Legend of Zelda, The - A Link to the Past"], namen("zelda"))
check("alle Worte, Reihenfolge egal, auch ganz anders geschrieben",
      namen("PAST zelda") == ["Legend of Zelda, The - A Link to the Past"])
check("ein Wort fehlt: kein Treffer", namen("zelda mario") == [])
check("Akzente", namen("pokemon") == ["Pokémon Fantasie"])
check("nur ein System", namen("zelda", "NES") == ["Zelda II"])
check("der Anfang des Namens gewinnt", namen("str") == [
    "Street Fighter II", "Strider"] and namen("s")[:1] == [
    "Street Fighter II"], namen("s"))
check("Arcade und Hybrid", namen("strider") == ["Strider"]
      and namen("doom") == ["Doom"])
check("ohne Text und System: nichts", h.suchen("")["gesamt"] == 0
      and h.suchen("   ")["treffer"] == [])
check("ohne Text mit System: alles, sortiert", namen("", "SNES") == [
    "Geheim", "Legend of Zelda, The - A Link to the Past",
    "Pokémon Fantasie", "Super Mario World", "Super Mario World"],
    namen("", "SNES"))
x = h.suchen("mario")["treffer"]
check("zwei Fassungen sind zu unterscheiden",
      sorted(y["zusatz"] for y in x) == ["(Europe)", "(USA)"], x)
check("der Name des Systems steht dabei", x[0]["system"] == "SNES",
      x[0])
check("Sonderzeichen stoeren nicht", namen("the - a") != []
      and namen("(usa)") != [] and namen("%") == [] and namen("\n") == [])
EIGENE["Strider"] = "Ninjaspiel"
check("eigene Namen werden gefunden, der alte auch",
      h.suchen("ninja")["gesamt"] == 1 and h.suchen("strider")["gesamt"] == 1)
EIGENE.clear()

viele = [("SNES", knoten([spiel("Spiel Nummer %05d (USA)" % i)
                          for i in range(20000)]), "SNES")]
gross = handy(kats=viele)
HY.Handy.PAUSE, pause = 0, HY.Handy.PAUSE
t0 = ECHTE_UHR()
gross.teile()
bau = ECHTE_UHR() - t0
HY.Handy.PAUSE = pause
erg = gross.suchen("nummer 0000")
check("Seiten: 40, der Rest auf Nachfrage", erg["gesamt"] == 11
      and len(gross.suchen("nummer")["treffer"]) == 40
      and gross.suchen("nummer", von=40)["treffer"][0]["name"]
      == "Spiel Nummer 00040", erg["gesamt"])
t0 = ECHTE_UHR()
for _ in range(20):
    gross.suchen("nummer 19999")
einmal = (ECHTE_UHR() - t0) / 20
check("20000 Spiele: vorbereitet in %.2f s, gesucht in %.1f ms"
      % (bau, einmal * 1000), einmal < 0.1)
t0 = ECHTE_UHR()
for _ in range(5):
    gross.suchen("19999")
selten = (ECHTE_UHR() - t0) / 5
check("seltenes Wort: %.1f ms" % (selten * 1000), selten < 0.05)
n = gross.suchen("spiel")
check("bei zu vielen Treffern ist Schluss, und die Seite sagt es",
      n["gesamt"] == HY.Handy.TREFFER_MAX and n["mehr"]
      and not gross.suchen("19999")["mehr"], n["gesamt"])
vorn = handy(kats=[("SNES", knoten(
    [spiel("Aa Zorro %04d" % i) for i in range(900)] + [spiel("Zorro")]),
    "SNES")])
check("der beste Treffer faellt dabei nie weg",
      vorn.suchen("zorro")["treffer"][0]["name"] == "Zorro")
check("auch mitten im Namen ist irgendwann Schluss",
      vorn.suchen("zorro")["gesamt"] == HY.Handy.TREFFER_MAX
      and vorn.suchen("zorro")["mehr"])

# ---------------------------------------------------------------------------
print("Test 3: die Wege")
# ---------------------------------------------------------------------------


def weg(pfad, daten=None, hy=None, **q):
    r = (hy or h).api("GET" if daten is None else "POST",
                      "/api/handy/" + pfad,
                      {k: [str(v)] for k, v in q.items()}, daten)
    return r


st, erg = weg("suche", q="zelda ii")
z2 = erg["treffer"][0]
text = json.dumps([weg("suche", q="s")[1], weg("systeme")[1]])
check("ein Treffer nennt keinen Pfad", st == 200 and "/media" not in text
      and re.match("^[0-9a-f]{16}$", z2["id"]), z2)
GESTARTET[:] = []
check("starten: genau dieser Eintrag, samt allem aus der Liste",
      weg("start", {"id": z2["id"]}) == (200, {"ok": True})
      and GESTARTET == [("NES", KATS[3][1]["items"][0], {
          "kern": None, "disc": None, "weiter": False}, False)], GESTARTET)
GESTARTET[:] = []
for schlecht in (None, "", "0" * 16, "/media/usb0/games/NES/x.nes", 7, []):
    if not wirft(lambda: weg("start", {"id": schlecht})):
        check("Kennung %r wird abgelehnt" % (schlecht,), False)
check("unbekannte Kennungen und Pfade starten nichts", not GESTARTET)
check("Unsinn bei Core und Disc auch nicht", all(wirft(
    lambda k=k: weg("start", dict(k, id=z2["id"]))) for k in (
        {"kern": "netplay"}, {"disc": -1}, {"disc": "1"}, {"disc": True},
        {"disc": 100}, {"kern": 1})) and not GESTARTET)
weg("start", {"id": z2["id"], "kern": "ra", "disc": 1, "weiter": True,
              "beenden": True})
weg("start", {"id": z2["id"], "weiter": "ja", "beenden": 1})
check("die Wahl kommt an, nur ein echtes Ja zaehlt",
      [g[2:] for g in GESTARTET] == [
          ({"kern": "ra", "disc": 1, "weiter": True}, True),
          ({"kern": None, "disc": None, "weiter": False}, False)], GESTARTET)


def belegt(*_):
    raise HY.Besetzt("Strider")


b = handy(start_fn=belegt)
i = weg("suche", hy=b, q="doom")[1]["treffer"][0]["id"]
check("es laeuft schon etwas: 409 mit Namen",
      weg("start", {"id": i}, b) == (409, {"fehler": "laeuft",
                                           "name": "Strider"}))
strider = weg("suche", q="strider")[1]["treffer"][0]
doom = weg("suche", q="doom")[1]["treffer"][0]
check("ein Hybrid kann kein Favorit sein, Spiel und Arcade schon",
      strider["fav_geht"] and z2["fav_geht"] and not doom["fav_geht"]
      and wirft(lambda: weg("favorit", {"id": doom["id"]})))
merk = []
h.geaendert_fn = merk.append
check("Favorit an", weg("favorit", {"id": strider["id"]})[1]
      == {"favorit": True} and merk == ["favoriten"]
      and weg("favorit", {"id": z2["id"]})[1] == {"favorit": True})
erg = weg("liste", art="favoriten")[1]
check("steht in den Favoriten, mit System", [
    (x["name"], x["sys"], x["favorit"]) for x in erg["treffer"]] == [
    ("Zelda II", "NES", True), ("Strider", "ARCADE", True)], erg)
check("und in der Suche", weg("suche", q="strider")[1]["treffer"][0][
    "favorit"] and weg("spiel", id=strider["id"])[1]["favorit"])
check("Favorit aus", weg("favorit", {"id": strider["id"]})[1]
      == {"favorit": False}
      and weg("liste", art="favoriten")[1]["gesamt"] == 1)
with open(GS.RECENT_FILE, "w") as f:
    json.dump([{"label": "Super Mario World (USA)",
                "arg": KATS[1][1]["items"][1][2]},
               {"label": "krumm", "arg": None}], f)
erg = weg("liste", art="zuletzt")[1]
check("Zuletzt gespielt, ein kaputter Eintrag stoert nicht",
      [x["name"] for x in erg["treffer"]] == ["Super Mario World"], erg)
GESTARTET[:] = []
weg("start", {"id": erg["treffer"][0]["id"]})
check("auch daraus laesst sich starten",
      GESTARTET and GESTARTET[0][1][2][0].endswith("World (USA).sfc"))
check("andere Listen gibt es nicht", wirft(lambda: weg("liste", art="x")))
z = {weg("zufall", sys="ARCADE")[1]["name"] for _ in range(60)}
check("Zufall, auch aus einem System", z == {"Strider", "Street Fighter II"}
      and weg("zufall")[0] == 200
      and wirft(lambda: weg("zufall", sys="GIBTSNICHT")), z)
h.cover_fn = lambda sk, n: ("image/png", b"PNG" + sk.encode()) \
    if n == "Strider" else None
check("Cover", weg("cover", id=strider["id"]) == (
    200, "image/png", b"PNGARCADE") and weg("cover", id=z2["id"])[0] == 404)
h.info_fn = lambda sk, e: {"kern": "ra", "discs": ["Disc 1"]}
check("die Fragen vor dem Start, bei Arcade keine",
      weg("spiel", id=z2["id"])[1] == {
          "kern": "ra", "discs": ["Disc 1"], "stelle": None, "favorit": True}
      and weg("spiel", id=strider["id"])[1]["kern"] is None)
check("alles andere: 404", weg("nichts")[0] == 404
      and weg("nichts", {})[0] == 404 and weg("start")[0] == 404)
check("Unsinn als Bereich", wirft(lambda: weg("suche", q="a", von="x")))
h.MERKEN = 3
for n in range(6):
    h._merken("SNES", spiel("Nr %d" % n))
check("die Merkliste waechst nicht endlos", len(h._kennungen) == 3)
del h.MERKEN

# durch die echte Tuer: Heimnetz, Kopf, PIN
v = VW.Verwaltung(VW.Bestand([], lambda: []), log=lambda *_: None,
                  sprache_fn=lambda: "de")
v.handy = h
PIN = [""]
v.pin_fn = lambda: PIN[0]
HK = {"Host": "192.168.0.10:8090", "X-Dragend": "1"}


def tuer(methode, pfad, kopf=HK, adresse="192.168.0.20", koerper=None):
    return v.anfrage(methode, pfad, kopf, adresse, koerper)


r = tuer("GET", "/handy")
check("die Seite kommt", r[0] == 200 and b"<!doctype html>" in r[2]
      and r[1].startswith("text/html") and tuer("GET", "/handy/")[0] == 200)
check("nur im Heimnetz, nur mit richtigem Host",
      tuer("GET", "/handy", adresse="8.8.8.8")[0] == 403
      and tuer("GET", "/handy", dict(HK, Host="boese.example"))[0] == 403)
i = json.loads(tuer("GET", "/api/handy/suche?q=zelda%20ii")[2])["treffer"][0]
GESTARTET[:] = []
check("starten braucht den Kopf X-Dragend", tuer(
    "POST", "/api/handy/start", {"Host": HK["Host"]},
    koerper={"id": i["id"]})[0] == 403 and not GESTARTET)
PIN[0] = "4711"
check("mit PIN ist ohne PIN alles zu",
      tuer("GET", "/api/handy/systeme")[0] == 401
      and tuer("POST", "/api/handy/start", koerper={"id": i["id"]})[0] == 401
      and tuer("GET", "/api/handy/cover?id=" + i["id"])[0] == 401
      and not GESTARTET)
check("mit der richtigen geht es", tuer(
    "POST", "/api/handy/start", dict(HK, **{"X-Dragend-PIN": "4711"}),
    koerper={"id": i["id"]})[0] == 200 and len(GESTARTET) == 1)
PIN[0] = ""
check("unbekannt: 400 mit Grund", tuer(
    "POST", "/api/handy/start", koerper={"id": "x"})[:1] == (400,)
    and b"unbekannt" in tuer("POST", "/api/handy/start",
                             koerper={"id": "x"})[2])
v.handy = None
check("ohne die Anbindung: 404", tuer("GET", "/handy")[0] == 404
      and tuer("GET", "/api/handy/stand")[0] == 404)

# ---------------------------------------------------------------------------
print("Test 4: starten in Dragend")
# ---------------------------------------------------------------------------
fe = H.make_frontend(page=0)
KERN = {"core": "MENU"}
gelaufen, gemerkt, mgls = [], [], []
echt = {n: getattr(fm, n) for n in (
    "current_core", "find_ra_core", "load_last_core_choice", "write_mgl",
    "record_recent", "record_core_choice", "disc_geschwister", "launch_core")}
fm.current_core = lambda: KERN["core"]
fm.find_ra_core = lambda sk: ("_RA_Cores/Cores/SNES", "RA_SNES") \
    if sk == "SNES" else None
LETZTE = {}
fm.load_last_core_choice = lambda label: LETZTE.get(label)
fm.write_mgl = lambda rbf, rom, dl, ft, ix, setname=None: mgls.append(
    (rbf, rom, dl, ft, ix, setname)) or "/tmp/x.mgl"
fm.record_recent = lambda label, arg: gemerkt.append(("recent", label))
fm.record_core_choice = lambda label, w: gemerkt.append(("core", label, w))
fm.disc_geschwister = lambda rom: [("Disc 1", "/d/A (Disc 1).chd"),
                                   ("Disc 2", "/d/A (Disc 2).chd")] \
    if "Disc" in rom else []
fe.run_core = lambda pfad, **k: gelaufen.append((pfad, k))
fe._computer_hinweis = lambda *a: True
SPIEL = spiel("Super Mario World (USA)")
OHNE = {"kern": None, "disc": None, "weiter": False}


def los(e, sk="SNES", beenden=False, **wahl):
    del gelaufen[:], mgls[:], gemerkt[:]
    fe._handy_start(sk, e, dict(OHNE, **wahl), beenden)
    return fe._fern_starten()


check("normaler Core", los(SPIEL) and mgls[0][5] is None
      and gelaufen[0][1] == {"label": SPIEL[0], "syskey": "SNES",
                             "ra": False}
      and ("recent", SPIEL[0]) in gemerkt, (mgls, gelaufen))
check("der RA-Core, samt Gedaechtnis", los(SPIEL, kern="ra")
      and mgls[0][0] == "_RA_Cores/Cores/SNES" and mgls[0][5] == "RA_SNES"
      and gelaufen[0][1]["ra"] is True
      and ("core", SPIEL[0], ("_RA_Cores/Cores/SNES", "RA_SNES")) in gemerkt,
      (mgls, gemerkt))
LETZTE[SPIEL[0]] = ["_RA_Cores/Cores/SNES", "RA_SNES"]
check("ohne Angabe wie beim letzten Mal", los(SPIEL)
      and mgls[0][5] == "RA_SNES" and fe._handy_kern("SNES", SPIEL[0]) == "ra")
check("ausdruecklich normal gewinnt", los(SPIEL, kern="normal")
      and mgls[0][5] is None and ("core", SPIEL[0], None) in gemerkt)
fe._ra_core_choice = {"SNES": None}
check("die Wahl dieser Sitzung gilt zuerst",
      fe._handy_kern("SNES", SPIEL[0]) == "normal"
      and fe._handy_kern("NES", "x") is None)
fe._ra_core_choice = {}
LETZTE.clear()
DISC = spiel("A (Disc 1)", end=".chd", ordner="/d")
check("die gewaehlte Disc", los(DISC, disc=1)
      and mgls[0][1] == "/d/A (Disc 2).chd"
      and fe._handy_info("SNES", DISC)["discs"] == ["Disc 1", "Disc 2"])
check("eine Disc, die es nicht gibt: die aus der Liste", los(DISC, disc=9)
      and mgls[0][1] == "/d/A (Disc 1).chd")
MRA = os.path.join(TMP, "Strider.mra")
check("Arcade: fehlt die Datei, startet nichts",
      not los(("Strider", "core", MRA), "ARCADE") and not gelaufen)
open(MRA, "w").close()
check("sonst wie am Fernseher", los(("Strider", "core", MRA), "ARCADE")
      and gelaufen == [(MRA, {"label": "Strider"})] and not mgls)
STELLE = {"zeit": 1800000000, "setname": "RA_SNES", "rbf": "r",
          "rom": SPIEL[2][0]}
fe._stelle_von = lambda e: STELLE if e[0] == SPIEL[0] else None
HART = {}
fm.RASET.schalter_lesen, alt_raset = (
    lambda n, v=None: HART.get(n, v)), fm.RASET.schalter_lesen
weiter = []
fe._stelle_starten = lambda *a: weiter.append(a)
check("Weiterspielen", los(SPIEL, weiter=True) and not gelaufen
      and weiter == [(SPIEL[0], SPIEL[2], STELLE, False)], weiter)
check("das Fenster am Handy weiss davon", fe._handy_info("SNES", SPIEL)[
    "stelle"] == {"zeit": 1800000000, "ohne_erfolge": False})
HART["hardcore"] = True
check("Hardcore: nur ohne Erfolge, wie am Fernseher",
      los(SPIEL, weiter=True) and weiter[-1][3] is True
      and fe._handy_info("SNES", SPIEL)["stelle"]["ohne_erfolge"] is True)
STELLE["setname"] = ""
check("mit dem normalen Core stoert Hardcore nicht",
      fe._stelle_gesperrt(STELLE) is False)
check("ohne gemerkte Stelle beginnt es von vorn",
      los(DISC, weiter=True) and len(gelaufen) == 1)
fm.RASET.schalter_lesen = alt_raset

fe._laeuft_gerade = ("Strider", False)
e = wirft(lambda: los(SPIEL), HY.Besetzt)
check("laeuft ein Spiel, wird gefragt", e is not None
      and e.args[0] == "Strider" and fe._fern_auftrag is None
      and not fe.inp.fern_ende)
fe._handy_start("SNES", SPIEL, dict(OHNE), True)
check("mit Ja: das Spiel wird beendet, der Auftrag wartet",
      fe.inp.fern_ende == H.NOW[0] and fe._fern_auftrag[1] is SPIEL
      and fe._handy_stand() == {"laeuft": "Strider", "offen": True})
fe._laeuft_gerade, fe.inp.fern_ende = ("Demo", True), 0.0
fe._fern_auftrag = None
fe._handy_start("SNES", SPIEL, dict(OHNE), False)
check("eine Vorfuehrung macht ohne Frage Platz",
      fe.inp.fern_ende and fe._handy_stand()["laeuft"] is None)
fe._laeuft_gerade, fe._fern_auftrag = None, None
KERN["core"] = "Minimig"
check("auch ein Spiel aus MiSTers Menue zaehlt",
      fe._handy_stand()["laeuft"] == "?" and wirft(
          lambda: los(SPIEL), HY.Besetzt) and fe._handy_ende() is True)
KERN["core"], fe.inp.fern_ende = "MENU", 0.0
check("im Menue gibt es nichts zu beenden", fe._handy_ende() is False
      and not fe.inp.fern_ende)
fe._handy_start("SNES", SPIEL, dict(OHNE), False)
H.NOW[0] += fe.HANDY_HOECHSTENS_SEK + 1
del gelaufen[:]
check("ein alter Auftrag verfaellt", fe._handy_stand()["offen"] is False
      and not fe._fern_starten() and not gelaufen
      and fe._fern_auftrag is None)
ROM = os.path.join(TMP, "Alt (USA).sfc")
open(ROM, "w").close()
fe._fern_auftrag_setzen("SNES", ROM)
check("der Fernstart der Verwaltung geht weiter wie bisher",
      fe._fern_starten() and gelaufen[0][1]["label"] == "Alt (USA)")

# run_core() selbst
del fe.run_core
zug = []


def launch(p):
    KERN["core"] = "MENU" if p == fm.MENU_RBF else "SNES"


def warten(bis=None, jede_taste=False):
    zug.append((fe._laeuft_gerade, fe.inp.fern_ende))
    return "combo"


fm.launch_core = launch
fe.inp.inject = lambda *a, **k: None
fe._rueckkehr_wache_starten = lambda: None
fe._speicher_fuer_spiel = lambda: 0
fe.inp.wait_game_exit = warten
danach = []
for n in ("_rueckkehr_merken", "_wertung_nach_spiel",
          "_notify_new_achievements", "_town_spielt", "_stelle_erklaeren",
          "ladebild_zeigen"):
    setattr(fe, n, (lambda n: lambda *a, **k: danach.append(n))(n))
for n in ("record_playtime", "record_yearly_playtime", "record_diary_entry",
          "check_hidden_session_achievements"):
    setattr(fm, n, lambda *a, **k: None)
fe.inp.fern_ende = 5.0
fe.run_core("/tmp/a.mgl", label="Alpha", syskey="SNES")
check("waehrend des Spiels steht der Name bereit, danach nicht mehr",
      zug == [(("Alpha", False), 0.0)] and fe._laeuft_gerade is None, zug)
check("danach wie immer", "_wertung_nach_spiel" in danach, danach)
del danach[:], zug[:]
fe._fern_auftrag = ("SNES", SPIEL, H.NOW[0], dict(OHNE))
fe.run_core("/tmp/a.mgl", label="Alpha", syskey="SNES")
check("wartet am Handy das naechste, fragt niemand nach dem letzten",
      "_wertung_nach_spiel" not in danach and "_rueckkehr_merken" in danach,
      danach)
fe._fern_auftrag = None
fm.launch_core = lambda p: None
fm.time.sleep, schlaf = (lambda d=0: H.NOW.__setitem__(
    0, H.NOW[0] + max(d, 0.1))), fm.time.sleep
fe.run_core("/tmp/a.mgl", label="Alpha", syskey="SNES")
fm.time.sleep = schlaf
check("nicht gestartet: es laeuft auch nichts", fe._laeuft_gerade is None)
for n, w in echt.items():
    setattr(fm, n, w)

# ---------------------------------------------------------------------------
print("Test 5: beenden vom Handy aus")
# ---------------------------------------------------------------------------
inp = H.make_frontend(page=0).inp
merk5 = (I.current_core, I._find_keyboard_hidraws, I.glob.glob, I.LOG)
I._find_keyboard_hidraws = lambda: []
I.glob.glob = lambda m: [] if "hidraw" in m else merk5[2](m)
I.LOG = lambda text: None
inp.rescan = lambda: None
inp._rescan_takt = lambda: 1e9
inp.last_scan = H.NOW[0]
inp.devices = {}
kern = []
I.current_core = lambda: kern.pop(0) if kern else "MENU"


def bis_ende(seit):
    kern[:] = ["SNES"] * 3
    inp.fern_ende = 0.0 if seit is None else H.NOW[0] - seit
    schlaf = I.time.sleep

    def schlafen(d=0):
        H.NOW[0] += 1.0
    I.time.sleep = schlafen
    try:
        return inp.wait_game_exit()
    finally:
        I.time.sleep = schlaf


r = bis_ende(2)
check("eine frische Bitte beendet wie Start+Select", r == "combo"
      and not inp.fern_ende, r)
r = bis_ende(200)
check("eine alte nicht", r == "menu" and not inp.fern_ende, r)
check("ohne Bitte laeuft das Spiel weiter", bis_ende(None) == "menu")
I.current_core, I._find_keyboard_hidraws, I.glob.glob, I.LOG = merk5

# ---------------------------------------------------------------------------
print("Test 6: der QR-Code")
# ---------------------------------------------------------------------------
# Fehlerstufe L, Masken 0 bis 7, wie sie in der Norm stehen
NORM = ("111011111000100", "111001011110011", "111110110101010",
        "111100010011101", "110011000101111", "110001100011000",
        "110110001000001", "110100101110110")


def lesen(m):
    """Ein Leser, der nichts von fe/qr.py benutzt."""
    n, ver = len(m), (len(m) - 17) // 4
    eins = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
            (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
    zwei = [(n - 1 - i, 8) for i in range(7)] + [
        (8, n - 8 + i) for i in range(8)]
    f1 = "".join("01"[m[z][s]] for z, s in eins)
    f2 = "".join("01"[m[z][s]] for z, s in zwei)
    assert f1 == f2 and f1 in NORM, (f1, f2)
    nr = NORM.index(f1)
    regel = ("(z+s)%2", "z%2", "s%3", "(z+s)%3", "(z//2+s//3)%2",
             "z*s%2+z*s%3", "(z*s%2+z*s%3)%2", "((z+s)%2+z*s%3)%2")[nr]
    regel = compile(regel, "maske", "eval")
    mitte = n - 7

    def fest(z, s):
        return (z < 9 and (s < 9 or s >= n - 8) or z >= n - 8 and s < 9
                or z == 6 or s == 6
                or ver > 1 and abs(z - mitte) < 3 and abs(s - mitte) < 3)
    bits, hoch, s = [], True, n - 1
    while s > 0:
        s -= s == 6
        for z in (reversed(range(n)) if hoch else range(n)):
            for sp in (s, s - 1):
                if not fest(z, sp):
                    um = eval(regel, {"z": z, "s": sp}) == 0
                    bits.append(m[z][sp] != um)
        s, hoch = s - 2, not hoch
    w = [sum(b << 7 - i for i, b in enumerate(bits[k:k + 8]))
         for k in range(0, len(bits) - 7, 8)]
    daten, ecc = {1: (19, 7), 2: (34, 10), 3: (55, 15), 4: (80, 20),
                  5: (108, 26)}[ver]
    w = w[:daten + ecc]

    def mal(a, b):
        r = 0
        while b:
            r ^= a if b & 1 else 0
            a, b = a << 1 ^ (0x11D if a & 0x80 else 0), b >> 1
        return r
    wurzel = 1
    for _ in range(ecc):                   # alle Pruefsummen sind null
        summe = 0
        for x in w:
            summe = mal(summe, wurzel) ^ x
        assert summe == 0, "Pruefbytes"
        wurzel = mal(wurzel, 2)
    alle = "".join(format(x, "08b") for x in w[:daten])
    assert alle[:4] == "0100"
    laenge = int(alle[4:12], 2)
    return bytes(int(alle[12 + 8 * i:20 + 8 * i], 2)
                 for i in range(laenge)).decode("utf-8")


for t in ("http://192.168.178.120:8090/handy", "A", "x" * 17, "x" * 18,
          "http://10.0.0.1:8090/handy", "y" * 53, "ä" * 40, "z" * 106):
    try:
        ok = lesen(QR.matrix(t)) == t
    except AssertionError as e:
        ok = e
    check("zurueckgelesen: %s (%d Zeichen)" % (t[:34], len(t)), ok is True, ok)
check("die Formatbits der Norm", [format(QR.formatbits(i), "015b")
                                  for i in range(8)] == list(NORM))
check("zu lang: eine klare Absage", wirft(lambda: QR.matrix("x" * 107)))

# ---------------------------------------------------------------------------
print("Test 7: Seite und Bildschirm")
# ---------------------------------------------------------------------------
with open(HY.HTML, encoding="utf-8") as f:
    html = f.read()
block = {s: set(re.findall(r'(?:^|[{,\n ])(\w+):"', html[html.index(
    "\n%s:{" % s):html.index('"}', html.index("\n%s:{" % s))]))
    for s in ("de", "en")}
check("beide Sprachen haben dieselben Texte", block["de"] == block["en"]
      and len(block["de"]) > 30, block["de"] ^ block["en"])
benutzt = set(re.findall(r"\bL\.(\w+)", html)) | set(re.findall(
    r'satz\("(\w+)"', html)) | {"favoriten", "zuletzt", "zufall",
                                "gesperrt", "unbekannt"}
check("jeder benutzte Text ist da", benutzt <= block["de"],
      benutzt - block["de"])
ids = set(re.findall(r'id="([\w-]+)"', html))
fehlt = {i for i in re.findall(r'\$\("([\w-]+)"\)', html)} - ids - {"k-"}
check("jedes angesprochene Feld gibt es", not fehlt, fehlt)
check("nichts aus dem Netz, nichts als HTML eingesetzt",
      not re.search(r'(src|href)="?https?:', html)
      and "innerHTML" not in html and "http://" not in html)
weg_js = set(re.findall(r'api\("(\w+)', html)) | {"liste", "suche"}
quelle = open(HY.__file__, encoding="utf-8").read()
check("jeder gerufene Weg ist im Server da",
      all('weg == "%s"' % w in quelle for w in weg_js), weg_js)
netz = next(g for g in MO.GRUPPEN if g[0] == "sys_group_net") \
    if hasattr(MO, "GRUPPEN") else None
check("der Punkt steht unter Netzwerk & Stream",
      netz is None or "handy" in netz[1], netz)

ADRESSE = "http://192.168.178.120:8090/handy"
for b, hh in ((1920, 1080), (1280, 720), (320, 240)):
    for sprache in ("de", "en"):
        H.set_screen(b, hh)
        f = H.make_frontend(page=0)
        TR.CURRENT_LANG = sprache
        f._handy_zeichnen(ADRESSE, None)
        fb = f.fb
        rand = b"\xff\xff\xff" * 80      # so breit ist kein Buchstabe
        for y0 in range(hh):
            z = fb.buf[y0 * fb.stride:y0 * fb.stride + b * 4]
            z = b"".join(bytes(z[i:i + 3]) for i in range(0, b * 4, 4))
            x0 = z.find(rand)
            if x0 >= 0:
                break
        x0, x1 = x0 // 3, x0 // 3
        while z[x1 * 3:x1 * 3 + 3] == b"\xff\xff\xff":
            x1 += 1
        if os.environ.get("HANDY_BILD"):
            from PIL import Image
            Image.frombytes("RGBA", (b, hh), bytes(fb.buf), "raw", "BGRA"
                            ).convert("RGB").save(os.path.join(
                                os.environ["HANDY_BILD"],
                                "handy_%d_%s.png" % (b, sprache)))
        n = len(QR.matrix(ADRESSE))
        p = (x1 - x0) // (n + 8)
        m = [[fb.buf[(y0 + (z + 4) * p + p // 2) * fb.stride
                     + (x0 + (sp + 4) * p + p // 2) * 4] < 128
              for sp in range(n)] for z in range(n)]
        try:
            ok = lesen(m) == ADRESSE
        except AssertionError as e:
            ok = e
        check("%dx%d %s: der Code auf dem Schirm ist lesbar (%d Punkte)"
              % (b, hh, sprache, p), ok is True and p >= 3
              and y0 + (n + 8) * p <= hh, (ok, p))
H.set_screen(1920, 1080)
TR.CURRENT_LANG = "de"

f = H.make_frontend(page=0)
merk7 = (VW.an, VW.umschalten, VW.pin)
an, gerufen = [False], []
VW.an = lambda *a: an[0]
VW.umschalten = lambda *a: an.__setitem__(0, not an[0]) or an[0]
VW.pin = lambda *a: ""
f.verwaltung = None
f._wizard_choice = lambda *a, **k: 1
f._handy_zeichnen = lambda *a: gerufen.append(a)
f._wizard_info = lambda titel, z, **k: gerufen.append(z)
f.inp.read_action = lambda *a, **k: "ok"
f.handy_bildschirm()
check("ausgeschaltet und Nein: bleibt aus", an == [False] and not gerufen)
f._wizard_choice = lambda *a, **k: 0
f._verwaltung_starten = lambda: False
f.handy_bildschirm()
check("Port belegt: es bleibt aus und sagt es", an == [False]
      and len(gerufen) == 1, gerufen)


def starten():
    f.verwaltung = object()
    return True


f._verwaltung_starten = starten
f.verwaltung_adresse = lambda: "http://192.168.178.120:8090"
del gerufen[:]
f.handy_bildschirm()
check("Ja: eingeschaltet, der Code erscheint", an == [True]
      and gerufen == [(ADRESSE, "")], gerufen)
del gerufen[:]
f.verwaltung_adresse = lambda: None
f.handy_bildschirm()
check("ohne Netz: ein Satz statt eines Codes", len(gerufen) == 1
      and isinstance(gerufen[0], list), gerufen)
VW.an, VW.umschalten, VW.pin = merk7

shutil.rmtree(TMP, ignore_errors=True)
print()
print("FEHLER: %s" % fails if fails else "Alles in Ordnung.")
sys.exit(1 if fails else 0)
