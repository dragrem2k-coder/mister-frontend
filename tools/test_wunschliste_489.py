#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 489: der Rest der Wunschliste eines Nutzers (31.12.2026).

  1. Auf einer neuen Karte stehen Arcade und Sammlungen vor den Konsolen.
     Wer Dragend schon benutzt, behaelt seine Reihenfolge.
  2. Der Zufalls-Zock heisst auf Englisch "Random Pick".
  3. Y am Pad macht in den Listen wahlweise den Favoriten, L2 dafuer den
     naechsten Titel.

    PYTHONPATH=<Attrappen unter Windows> python3 tools/test_wunschliste_489.py
"""
import json
import os
import shutil
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path[:0] = [HIER, os.path.join(WURZEL, "frontend")]

import _harness as H                                       # noqa: E402
import fe.art as ART                                       # noqa: E402
import fe.hauptseite as HS                                 # noqa: E402
import fe.input as I                                       # noqa: E402
import fe.menu as MENU                                     # noqa: E402
import fe.settings as SE                                   # noqa: E402
import fe.system_texte as ST                               # noqa: E402
import fe.system_texte_en as STE                           # noqa: E402
import fe.translations as TR                               # noqa: E402
import fe.weihnachten as WN                                # noqa: E402
from fe.zwischenspeicher import vergessen                  # noqa: E402

fm = H.fm
fails = []


def check(name, ok, hinweis=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         "" if ok else "  " + str(hinweis)))
    if not ok:
        fails.append(name)


def lies(*teile):
    with open(os.path.join(WURZEL, *teile), encoding="utf-8") as f:
        return f.read()


TMP = tempfile.mkdtemp(prefix="wunsch_")
SE.Y_FAVORIT_FLAG = os.path.join(TMP, "y_favorit")
SE.TASTENLEGENDE_AUS_FLAG = os.path.join(TMP, "legende_aus")
QUELLE = lies("frontend", "frontend.py")

# ---------------------------------------------------------------------------
print("Test 1: die Reihenfolge auf einer neuen Karte")
# ---------------------------------------------------------------------------
DATEI = os.path.join(TMP, "hauptseite.json")
SPUR = os.path.join(TMP, "recently_played.json")


def namen(cats):
    return [c[0] for c in HS.anwenden(cats, pfad=DATEI)]


def kats(*vorn):
    return [(n, {}, None) for n in vorn] + [
        ("NES", {}, "NES"), ("SNES", {}, "SNES"), ("Arcade", {}, "ARCADE"),
        ("Computer", {}, None), ("%s (37)" % fm.t("collections_cat"), {}, None),
        ("%s (5)" % fm.t("ra_hunter_cat"), {}, None),
        (fm.t("zm_cat"), {}, None), (fm.t("zufallszock_title"), {}, None),
        ("System", {}, None)]


alt = [c[0] for c in kats(fm.t("favorites_cat"))]
open(SPUR, "w").close()
check("Dragend war schon in Gebrauch: nichts wird geschrieben",
      HS.neu_einrichten((SPUR,), DATEI) is False
      and not os.path.exists(DATEI))
check("  und die Reihenfolge bleibt", namen(kats(fm.t("favorites_cat"))) == alt)
os.remove(SPUR)
check("neue Karte: die Reihenfolge wird hingelegt",
      HS.neu_einrichten((SPUR,), DATEI) is True)
SAMMLUNG = "%s (37)" % fm.t("collections_cat")
neu = namen(kats())
check("Arcade und Sammlungen stehen vorn", neu[:2] == ["Arcade", SAMMLUNG], neu)
check("die Konsolen folgen in ihrer Ordnung", neu[2:5] == ["NES", "SNES",
                                                           "Computer"], neu)
check("Zufalls-Zock steht vor System ganz hinten",
      neu[-2:] == [fm.t("zufallszock_title"), "System"], neu)
neu = namen(kats(fm.t("continue_cat"), fm.t("recent_cat"),
                 fm.t("town_cat"), fm.t("favorites_cat")))
check("Weiterspielen, Zuletzt, Town und Favoriten bleiben davor",
      neu[:6] == [fm.t("continue_cat"), fm.t("recent_cat"),
                  fm.t("town_cat"), fm.t("favorites_cat"), "Arcade",
                  SAMMLUNG], neu)
HS.speichern({"sys:NES"}, ["sys:SNES"], DATEI)
vorher = open(DATEI).read()
check("eine eigene Einstellung wird nie ueberschrieben",
      HS.neu_einrichten((), DATEI) is False and open(DATEI).read() == vorher)
check("nicht beschreibbar: kein Absturz",
      HS.neu_einrichten((), os.path.join(SPUR + "x", "\0", "h")) is False)

_i = QUELLE.index("HS.neu_einrichten(")
_b = QUELLE.index("            self.build_categories()\n", _i)
check("gerufen wird es vor dem ersten Aufbau", _b - _i < 600, _b - _i)
for spur in ("SETUP_WIZARD_DONE_FILE", "RECENT_FILE", "FAVORITES_FILE",
             "PLAYTIME_FILE"):
    check("  %s zaehlt als Spur" % spur, spur in QUELLE[_i:_i + 160]
          and getattr(fm, spur).startswith("/media/fat/frontend/"))

# Der Editor: eine Kategorie, die es noch nicht gibt, hat trotzdem ihren Namen
HS.DATEI = DATEI
os.remove(DATEI)
HS.neu_einrichten((), DATEI)
H.set_screen(1920, 1080)
fe = H.make_frontend(page=0)
fe.cats = kats()
gezeigt = []
echt = fe.fb.text
fe.fb.text = lambda x, y, z, *a, **k: (gezeigt.append(z),
                                       echt(x, y, z, *a, **k))[1]
fe.inp.read_action = lambda timeout=None: "back"
fe.hauptseite_bildschirm()
del fe.fb.text
check("der Editor zeigt Namen statt Kuerzel",
      any(fm.t("favorites_cat") in z for z in gezeigt)
      and not any("_cat" in z for z in gezeigt), gezeigt)

# ---------------------------------------------------------------------------
print("\nTest 2: Random Pick")
# ---------------------------------------------------------------------------
sprache = TR.CURRENT_LANG
TR.CURRENT_LANG = "en"
check("so heisst die Kategorie", fm.t("zufallszock_title") == "Random Pick")
WN.umleitung_setzen(True)
check("in der Weihnachtszeit Santa's Pick",
      fm.t("zufallszock_title") == "Santa's Pick")
WN.umleitung_setzen(False)
TR.CURRENT_LANG = "de"
check("auf Deutsch bleibt alles", fm.t("zufallszock_title") == "ZUFALLS-ZOCK")
TR.CURRENT_LANG = sprache
check("nirgends im Englischen steht noch der deutsche Name",
      not [k for k, v in TR.TRANSLATIONS.items()
           if any(w in str(v.get("en")).lower()
                  for w in ("zufalls", "wichtel"))]
      and "zufalls-zock" not in lies("frontend", "fe",
                                     "system_texte_en.py").lower()
      and "wichtel" not in lies("frontend", "fe",
                                "system_texte_en.py").lower())
for name in ("Random Pick", "Santa's Pick", "ZUFALLS-ZOCK", "WICHTEL-ZOCK"):
    check("%s: dasselbe Kuerzel, dasselbe Abzeichen" % name,
          HS.schluessel(name) == "zufallszock_title"
          and ART._category_art_key(name, None) == "ZUFALLSZOCK")

# ---------------------------------------------------------------------------
print("\nTest 3: Y als Favorit")
# ---------------------------------------------------------------------------


class Geraet:
    path, is_kbd, axis, axis_state, name = "/x", False, {}, {}, "Pad"


inp = I.InputManager.__new__(I.InputManager)
inp.held = None
inp._last_repeat_act = None
inp._select_down = {}
inp._select_used = set()


def druck(code):
    r = inp._translate(Geraet(), I.EV_KEY, code, 1)
    inp._translate(Geraet(), I.EV_KEY, code, 0)
    return r


fe = H.make_frontend(page=1)
fe.inp = inp


def tausch(code, seite=1):
    fe.page = seite
    return fe._y_tausch(druck(code))


def stellen(an):
    if SE.y_favorit() != an:
        SE.toggle_y_favorit()


check("ab Werk aus", SE.y_favorit() is False)
check("aus: Y Musik, L2 Favorit", tausch(I.BTN_Y) == "music_next"
      and tausch(I.BTN_TL2) == "favorite")
stellen(True)
check("an: Y Favorit, L2 Musik", tausch(I.BTN_Y) == "favorite"
      and tausch(I.BTN_TL2) == "music_next")
check("auf der Hauptseite bleibt Y Musik",
      tausch(I.BTN_Y, 0) == "music_next" and tausch(I.BTN_TL2, 0) == "favorite")
check("die Tastatur bleibt", tausch(I.KEY_F5) == "music_next"
      and tausch(I.KEY_F8) == "favorite")
r = inp._translate(Geraet(), I.EV_KEY, I.BTN_Y, 1)
check("entschieden wird beim Druecken, nicht erst beim Loslassen",
      fe._y_tausch(r) == "favorite")
inp._translate(Geraet(), I.EV_KEY, I.BTN_Y, 0)
check("alle anderen Tasten bleiben", tausch(I.BTN_A) == "ok"
      and fe._y_tausch(None) is None)
fe.page = 1
druck(I.BTN_A)
fe._vorgemerkte_aktion = "favorite"
fe._schnee_weg = lambda: None
check("der Favorit aus dem Menue auf X wird nicht getauscht",
      fe.next_action() == "favorite")

# L2 als Analogtrigger
Geraet.axis = {I.ABS_Z: (0, 255)}
Geraet.is_kbd = False
inp.taste_am_pad = False
pad = Geraet()
pad.axis_state = {}
r = [inp._translate(pad, I.EV_ABS, I.ABS_Z, w) for w in (0, 255)]
check("auch L2 als Analogtrigger", "favorite" in r
      and fe._y_tausch("favorite") == "music_next", r)
Geraet.axis = {}

# Select + Y bleibt die Ansicht
inp._translate(Geraet(), I.EV_KEY, I.BTN_SELECT, 1)
r = fe._y_tausch(druck(I.BTN_Y))
inp._translate(Geraet(), I.EV_KEY, I.BTN_SELECT, 0)
check("Select + Y wechselt weiter die Ansicht", r == "ansicht", r)
check("die Hauptschleife fragt ueber den Tausch",
      "self._y_tausch(self.inp.read_action(timeout=timeout))" in QUELLE)

# Die Legende
SPIEL = ("Spiel", "game", ("/f/1.sfc", ".sfc", "SNES", None, None))


def legende():
    fe = H.make_frontend(page=1)
    fe.cats[0] = ("SNES", {"items": [SPIEL] * 3, "folders": {}}, "SNES")
    fe._track_mq_name = ""
    fe.draw()
    return fe._listenlegende(1800, 2, 3)[0]


fm.Frontend._sync_track_marquee = lambda self, *a, **k: None
check("die Legende sagt es", legende().startswith("Y:Favorit")
      and legende().endswith("L2:Musik"), legende())
stellen(False)
check("und wechselt sofort zurueck", legende().startswith("L2:Favorit")
      and legende().endswith("Y:Musik"), legende())


# Die Hilfe
def hilfe():
    fe = H.make_frontend(page=0)
    z = []
    echt = fe.fb.text
    fe.fb.text = lambda x, y, s, *a, **k: (z.append(s),
                                           echt(x, y, s, *a, **k))[1]
    tasten = iter(["down"] * 120 + ["back"] * 3)
    fe.inp.read_action = lambda timeout=None: next(tasten)
    fe.draw_help_screen()
    return z


check("Hilfe ab Werk: L2", "F8 / L2" in hilfe())
stellen(True)
h = hilfe()
check("Hilfe mit Schalter: Y", "F8 / Y" in h and "F8 / L2" not in h
      and fm.t("help_general_music_key_y") in h)


def punkt(knoten, kind):
    for it in knoten.get("items", []):
        if it[1] == kind:
            return it[0]
    for n, sub in knoten.get("folders", {}).items():
        r = None if sub.get("suche") else punkt(sub, kind)
        if r:
            return r


check("der Menuepunkt nennt den Stand",
      punkt(MENU.system_items(), "y_favorit") == fm.t("sys_y_favorit_an"))
stellen(False)
check("  auch aus",
      punkt(MENU.system_items(), "y_favorit") == fm.t("sys_y_favorit_aus"))
check("und er schaltet", 'elif kind == "y_favorit":\n' in QUELLE
      and "toggle_y_favorit()" in QUELLE)
check("erklaert in beiden Sprachen", "y_favorit" in str(ST.GRUPPEN
      if hasattr(ST, "GRUPPEN") else vars(ST)) and "y_favorit" in str(vars(STE)))
vergessen()

shutil.rmtree(TMP, ignore_errors=True)
print("\n%s" % ("ALLES OK" if not fails else "FEHLER: %d" % len(fails)))
sys.exit(1 if fails else 0)
