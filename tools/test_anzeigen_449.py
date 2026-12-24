#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 449: Version und Build, Hinweis auf Post, Zahl der Netplay-Raeume.

NUTZER: "eine Versions Nummer Anzeige mit aktuellen build waere noch nett.
Dann private Nachrichten ueber town sollten einen kleinen Hinweis sehen auf
der Hauptseite, wenn man eine bekommt. Netplay hat obwohl ein Raum offen war
0 angezeigt."

  1  Version und Build: lesen, fehlende und kaputte Datei, Anzeige
  2  Post: wann gemeldet wird, von wem, Abstand der Abfragen
  3  der Hinweis: gross, einmal, nicht mitten im Blaettern; der Umschlag
  4  die Fusszeile laesst keine Reste stehen
  5  Netplay: Ordner und Town zusammen, nichts doppelt
  6  die Zahl im Menue bleibt aktuell
  7  der Raum-Bildschirm zeigt auch Raeume ohne Startdatei
  8  Bot 2.2: die Raeume auf der Tafel, ohne Kennung
"""
import json
import os
import shutil
import sys
import tempfile

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(REPO, "town_bot"))
import _harness as H                                            # noqa: E402
import fe.art as ART                                            # noqa: E402
import fe.netplay_raeume as NP                                  # noqa: E402
import fe.town as TW                                            # noqa: E402
import fe.update_check as UC                                    # noqa: E402
import town_kern as K                                           # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


def texte(fe):
    """Alles, was ab jetzt geschrieben wird: [(x, y, text)]."""
    raus = []
    echt = fe.fb.text

    def text(x, y, s, *a, **k):
        raus.append((x, y, s))
        return echt(x, y, s, *a, **k)
    fe.fb.text = text
    return raus


class Town(object):
    online_andere = None
    online_stand = 0
    post_neu = None
    post_meldung = None
    netplay_liste = None
    ticker = None
    ticker_stand = 0


print("Test 1: Version und Build")
echt = json.load(open(os.path.join(REPO, "frontend", "LATEST_BUILD.json"),
                      encoding="utf-8"))
nr = echt["build_id"].rsplit("-", 1)[-1]
UC._LOKAL[0] = None
check("Build aus LATEST_BUILD.json", UC.build_nummer() == nr,
      UC.build_nummer())
check("Text", UC.version_text() == "v%s - Build %s"
      % (UC.FRONTEND_VERSION, nr), UC.version_text())
for was, wert in (("ohne Datei", {}), ("ohne Nummer", {"build_id": "abc"}),
                  ("leere Kennung", {"build_id": None})):
    UC._LOKAL[0] = wert
    check("%s: nur die Version" % was,
          UC.version_text() == "v" + UC.FRONTEND_VERSION, UC.version_text())
_file = UC.__file__
tmp = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(tmp, "fe"))
    UC.__file__ = os.path.join(tmp, "fe", "x.py")
    for inhalt in (None, "{kaputt", "[1]"):
        if inhalt is not None:
            with open(os.path.join(tmp, "LATEST_BUILD.json"), "w") as f:
                f.write(inhalt)
        UC._LOKAL[0] = None
        check("Datei %r: kein Absturz" % (inhalt,), UC.lokaler_build() == {})
finally:
    UC.__file__ = _file
    UC._LOKAL[0] = None
    shutil.rmtree(tmp)
for breite, hoehe, da in ((1920, 1080, True), (320, 240, False)):
    H.set_screen(breite, hoehe)
    for ansicht in ("liste", "raster"):
        fe = H.make_frontend(page=0)
        w = texte(fe)
        fe._force_full_redraw = True
        if ansicht == "liste":
            fe.draw()
        else:
            fe._draw_cats_raster(None, False)
        treffer = [e for e in w if e[2] == UC.version_text()]
        check("%dx%d %s: Version %s" % (breite, hoehe, ansicht,
                                        "steht da" if da else "faellt weg"),
              bool(treffer) == da, treffer)
        if treffer:
            kat = [e for e in w if e[2] == fm.t("categories", len(fe.cats))][0]
            check("  rechts neben der Zahl der Kategorien",
                  treffer[0][0] >= kat[0] + len(kat[2]) * 8)
H.set_screen(1920, 1080)
fe = H.make_frontend(page=0)
seite = []
fe._textseite = lambda ti, z, hint=None: seite.append((ti, z))
fe._ne_warten = lambda: "back"
fe.version_bildschirm()
alles = " ".join(z[0] for z in seite[0][1])
check("Seite: Version, was neu ist, Kennung", UC.version_text() in alles
      and echt["summary"] in alles and echt["build_id"] in alles, alles[:90])
_lib = ART._LIB
ART._LIB = None
seite.clear()
fe.version_bildschirm()
check("  auch ohne C-Modul", fm.t("stand_ohne_c")
      in " ".join(z[0] for z in seite[0][1]))
ART._LIB = _lib

print("Test 2: Post - wann und von wem")
tw = TW.Town.__new__(TW.Town)
tw.online_andere = tw.post_neu = tw.post_meldung = tw.netplay_liste = None
tw.online_liste = None
tw.online_stand = tw._post_zuvor = 0
tafel = {"post_neu": 0}
eingang = []
fragen = []
tw.tafel = lambda **k: (True, dict(tafel)) if tafel is not None else (False, 0)
tw.post = lambda **k: (fragen.append(1), (True, list(eingang)))[1]


def post(n, *leute):
    tafel["post_neu"] = n
    eingang[:] = [{"id": 9, "von": v, "gelesen": False} for v in leute]
    tw.online_holen()


post(0)
check("keine Post: keine Meldung, keine zweite Frage",
      tw.post_meldung is None and not fragen)
post(1, "Sute")
check("eine: Absender", tw.post_meldung == (1, ["Sute"]), tw.post_meldung)
tw.post_meldung = None
post(1, "Sute")
check("dieselbe wird nicht noch einmal gemeldet", tw.post_meldung is None)
post(3, "Anna", "Anna", "Sute")
check("zwei neue von einer Person: nur sie, einmal",
      tw.post_meldung == (2, ["Anna"]), tw.post_meldung)
eingang[:] = []
tw._post_api = None
tw._bot_jetzt = lambda *a, **k: (True, 200, {})
tw.post_meldung = (1, ["X"])
check("gelesen: die Meldung ist hinfaellig", tw.post_gelesen()
      and tw.post_meldung is None and tw.post_neu == 0)
post(1, "Sute")
check("danach meldet die naechste wieder", tw.post_meldung == (1, ["Sute"]))
tw.post = lambda **k: (False, 500)
post(2)
check("Absender nicht zu holen: trotzdem melden",
      tw.post_meldung == (1, []), tw.post_meldung)


def _knall(**k):
    raise OSError("weg")


tw.post = _knall
post(3)
check("  auch wenn die Frage kracht", tw.post_meldung == (1, []))
tw.post_meldung = None
tw.tafel = lambda **k: (False, 0)
tw.online_holen()
tw.tafel = lambda **k: (True, dict(tafel))
tw.online_holen()
check("Bot kurz weg: danach keine alte Post als neu",
      tw.post_meldung is None and tw.post_neu == 3, tw.post_meldung)
schlaf, holen = [], []
_s = TW._SCHLAF
TW._SCHLAF = schlaf.append
tw.online_holen = lambda **k: holen.append(1)
try:
    for an, soll in ((True, 2), (False, 0)):
        schlaf.clear(), holen.clear()
        tw.einstellungen = lambda a=an: {"post": a}
        tw._warten_mit_post()
        check("Post %s: %d Mal dazwischen gefragt, Takt bleibt %d s"
              % ("an" if an else "aus", soll, TW.HERZSCHLAG),
              len(holen) == soll and abs(sum(schlaf) - TW.HERZSCHLAG) < 1e-6,
              (holen, schlaf))
finally:
    TW._SCHLAF = _s

print("Test 3: der Hinweis")
fe = H.make_frontend(page=0)
fe.town = Town()
gezeigt = []
fe_draw = fe.draw
fe.draw = lambda message=None, **k: gezeigt.append((message, k))
fe.town.post_meldung = (1, ["Sute"])
fe._last_input_time = H.NOW[0]
check("mitten im Blaettern: noch nicht", not fe._town_post_melden()
      and fe.town.post_meldung)
H.NOW[0] += 5
for was, attr, wert in (("Liste offen", "page", 1),
                        ("Vorfuehrmodus", "attract_mode", True),
                        ("Suche", "_search_mode", True),
                        ("Beenden-Frage", "confirm_quit", True),
                        ("Update-Frage", "confirm_update", True),
                        ("andere Meldung steht", "_prominent_message_until",
                         H.NOW[0] + 9)):
    vorher = getattr(fe, attr)
    setattr(fe, attr, wert)
    check("%s: aufgehoben, nicht verloren" % was,
          not fe._town_post_melden() and fe.town.post_meldung
          and not gezeigt)
    setattr(fe, attr, vorher)
check("Ruhe auf der Hauptseite: gross, mit Absender",
      fe._town_post_melden() and len(gezeigt) == 1
      and "Sute" in gezeigt[0][0] and gezeigt[0][1].get("prominent"), gezeigt)
check("nur einmal", fe.town.post_meldung is None)
fe.town.post_meldung = (2, [])
fe._town_post_melden()
check("ohne Namen: die Anzahl", gezeigt[-1][0].startswith("2 "), gezeigt[-1])
fe.town.post_meldung = (5, ["A", "B", "C", "D"])
fe._town_post_melden()
check("viele: drei Namen und ...", "A, B, C ..." in gezeigt[-1][0]
      and "D" not in gezeigt[-1][0].split(" - ")[0], gezeigt[-1])

print("Test 4: die Fusszeile")


def bild(fe):
    return bytes(fe.fb.buf)


for b, h in ((1920, 1080), (1280, 720), (640, 480)):
    H.set_screen(b, h)
    fe = H.make_frontend(page=0)
    fe.town = Town()
    fe._prominent_message = None
    fe.draw()
    leer = bild(fe)
    for post_n, on in ((1, None), (None, 2), (7, 3), (120, 12)):
        fe.town.post_neu, fe.town.online_andere = post_n, on
        fe.draw()
        voll = bild(fe)
        check("%dx%d Post %s, online %s: zu sehen" % (b, h, post_n, on),
              voll != leer)
        fe.town.post_neu = fe.town.online_andere = None
        fe.draw()
        check("  schneller Aufbau war dran", fe._pgc_fast_taken)
        check("  danach keine Reste", bild(fe) == leer,
              sum(1 for x, y in zip(bild(fe), leer) if x != y))
H.set_screen(320, 240)
fe = H.make_frontend(page=0)
fe.town = Town()
fe.town.post_neu, fe.town.online_andere = 1, 2
w = texte(fe)
fe.draw()
check("Roehre: der Umschlag passt", any(e[2] == "1" for e in w))

print("Test 5: Netplay - beide Quellen")
nur = [{"host": "Sute", "spiel": "Metal Slug (Set 1)", "system": "Neo Geo"}]
ordner = [{"host": "Dragrem", "spiel": "Super Mario Kart", "system": "SNES",
           "pfad": "x"}]
check("derselbe Raum zaehlt einmal (Endung, Zeichen)", NP.nur_town(
    ordner, [{"host": "Dragrem", "spiel": "Super Mario Kart.sfc",
              "system": "Super Nintendo"}]) == [])
check("anderer Gastgeber: ein eigener Raum", len(NP.nur_town(
    ordner, [{"host": "Sute", "spiel": "Super Mario Kart.sfc",
              "system": "SNES"}])) == 1)
check("anderes System kommt dazu", NP.nur_town(ordner, nur) == nur)
check("keine Town", NP.nur_town(ordner, None) == [])
_z, _r = NP.zustand, NP.raeume
t = fm.t
try:
    for zust, da, town, soll in (
            (NP.BEREIT, ordner, None, 1), (NP.BEREIT, ordner, nur, 2),
            (NP.BEREIT, [], [], 0), (NP.BEREIT, [], nur, 1),
            ("aus", [], nur, 1), ("aus", [], [], 0), ("aus", [], None, None)):
        NP.zustand = lambda *a, z=zust: (z, "/x" if z == NP.BEREIT else None)
        NP.raeume = lambda *a, d=da: list(d)
        erw = t("sys_netplay_raeume_aus") if soll is None \
            else t("sys_netplay_raeume", soll)
        check("%s, Ordner %d, Town %s -> %s"
              % (zust, len(da), None if town is None else len(town), soll),
              NP.menue_text(t, town) == erw, NP.menue_text(t, town))
    check("Bot-Liste wird gesaeubert", TW.netplay_saeubern(
        [{"host": "A" * 90, "spiel": "S\x07piel", "system": 5}, {}, 3, None])
        and len(TW.netplay_saeubern([{"spiel": "x"}] * 50)) == 20
        and len(TW.netplay_saeubern([{"host": "A" * 90, "spiel": "s"}])[0]
                ["host"]) == 32)
    check("aelterer Bot: None", TW.netplay_saeubern(None) is None)

    print("Test 6: die Zahl im Menue")
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=1)
    fe.town = Town()
    fe.confirm_quit = fe.confirm_update = fe._search_mode = False
    NP.zustand = lambda *a: (NP.BEREIT, "/x")
    da = []
    NP.raeume = lambda *a: list(da)
    knoten = {"folders": {}, "items": [("Post", "town_post", None),
                                       (NP.menue_text(t), "netplay_raeume",
                                        None)]}
    fe.cats = [("System", {"folders": {"T": knoten}, "items": []}, None)]
    fe.cat_i = 0
    fe.nav_path = ["T"]
    # die Anzeige-Einstellung "Ordner nach hinten" schaltet den Merker ein,
    # der seine Liste an id() erkennt
    _oz = fm.ordner_zuerst
    fm.ordner_zuerst = lambda: False
    try:
        for n in range(1, 40):
            da[:] = ordner * (n % 3)
            fe._netplay_zahl_auffrischen()
            namen = [e[0] for e in fe._display_items()]
            if t("sys_netplay_raeume", n % 3) not in namen:
                break
        check("die Liste zeigt immer die neue Zahl (40 Wechsel)", n == 39,
              (n, namen))
    finally:
        fm.ordner_zuerst = _oz
    fe._anzeige_cache = fe._filter_cache = ((1,), [])
    da[:] = ordner * 2
    check("die Merker (id der alten Liste) sind mit weg",
          fe._netplay_zahl_auffrischen() and fe._anzeige_cache is None
          and fe._filter_cache is None)
    malen = []
    fe.draw = lambda *a, **k: malen.append(1)
    da[:] = []
    fe._netplay_zahl_auffrischen()
    fe._np_zahl_naechste = 0
    fe._netplay_zahl_takt()
    check("nichts geaendert: nichts gezeichnet", not malen)
    da[:] = ordner
    fe._netplay_zahl_takt()
    check("innerhalb von 2 s: keine zweite Suche", not malen)
    H.NOW[0] += 3
    fe._netplay_zahl_takt()
    check("dann die neue Zahl", malen and knoten["items"][1][0]
          == t("sys_netplay_raeume", 1))
    check("die anderen Punkte bleiben", knoten["items"][0]
          == ("Post", "town_post", None)
          and knoten["items"][1][1:] == ("netplay_raeume", None))
    fragen2 = []
    NP.zustand = lambda *a: (fragen2.append(1), (NP.BEREIT, "/x"))[1]
    H.NOW[0] += 3
    fe.nav_path = []
    fe._netplay_zahl_takt()
    fe.nav_path = ["T"]
    fe.cats = [("SNES", {"folders": {"T": knoten}, "items": []}, "snes")]
    H.NOW[0] += 3
    fe._netplay_zahl_takt()
    check("woanders: keine Karte gefragt", not fragen2)

    print("Test 7: der Raum-Bildschirm")

    class Zurueck(object):
        def read_action(self, timeout=None):
            return "back"

    for zust, da, soll, nicht in (
            (NP.BEREIT, [], ("Metal Slug", t("np_nur_town")),
             t("np_leer")[:20]),
            ("aus", [], ("Metal Slug", t("np_zustand_aus")[:12]), "\0"),
            (NP.BEREIT, ordner, ("Super Mario Kart", "Metal Slug"),
             t("np_nur_town"))):
        fe = H.make_frontend(page=0)
        fe.town = Town()
        fe.town.netplay_liste = nur
        fe.inp = Zurueck()
        NP.zustand = lambda *a, z=zust: (z, "/x" if z == NP.BEREIT else None)
        NP.raeume = lambda *a, d=da: list(d)
        w = texte(fe)
        fe.draw = lambda *a, **k: None
        fe.netplay_raeume_bildschirm()
        alles = " ".join(e[2] for e in w)
        check("%s mit %d im Ordner" % (zust, len(da)),
              all(x in alles for x in soll) and nicht not in alles,
              alles[:120])
finally:
    NP.zustand, NP.raeume = _z, _r

print("Test 8: Bot 2.2")
daten = K.Daten(":memory:")
api = K.Api(daten, "de")
check("Version", K.VERSION == "2.2")
check("ohne Netplay: None", api._netplay_offen() is None)
api.netplay_raeume = lambda: None
check("Server nicht erreichbar: None", api._netplay_offen() is None)


def _aus():
    raise RuntimeError("x")


api.netplay_raeume = _aus
check("Fehler: None", api._netplay_offen() is None)
api.netplay_raeume = lambda: [
    {"id": "abcd", "zustand": "waiting", "host": "Sute", "spiel": "Kart.sfc",
     "system": "SNES", "core": "SNES", "mit": ""},
    {"id": "ef01", "zustand": "playing", "host": "B", "spiel": "Y",
     "system": "NES", "core": "NES", "mit": "C"}]
check("nur wartende, ohne Kennung", api._netplay_offen()
      == [{"host": "Sute", "spiel": "Kart.sfc", "system": "SNES"}],
      api._netplay_offen())
check("steht auf der Tafel", api._tafel((1, "Ich"), {}, 0.0)[1]["netplay"]
      == api._netplay_offen())
bot = open(os.path.join(REPO, "town_bot", "dragend_town_bot.py"),
           encoding="utf-8").read()
check("der Bot haengt seine Liste ein",
      "api.netplay_raeume = lambda: netplay.liste" in bot)

print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), "; ".join(fehler)))
    sys.exit(1)
print("Alles in Ordnung.")
