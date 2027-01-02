#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 488: Favoriten in Arcade und die Tastenlegende in den Listen.

WUNSCH EINES NUTZERS (31.12.2026): L2 und das Menue auf X setzten in Arcade
keinen Favoriten - ein Arcade-Spiel ist ein "core"-Eintrag (.mra), und beide
Wege liessen nur "game" zu. Ausserdem stand die Tastenlegende nur auf der
Hauptseite.

Geprueft wird der Zweig "favorite" aus der Hauptschleife, das X-Menue und das
echte Bild.

    PYTHONPATH=<Attrappen unter Windows> python3 tools/test_favorit_arcade_488.py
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
import fe.game_state as GS                                 # noqa: E402
import fe.settings as SE                                   # noqa: E402
import fe.translations as TR                               # noqa: E402
import fe.versionen as VERS                                # noqa: E402
import fe.verwaltung as VW                                 # noqa: E402
from fe.zwischenspeicher import vergessen                  # noqa: E402

fm = H.fm
fails = []


def check(name, ok, hinweis=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         "" if ok else "  " + str(hinweis)))
    if not ok:
        fails.append(name)


TMP = tempfile.mkdtemp(prefix="favarcade_")
ARC = os.path.join(TMP, "_Arcade").replace(os.sep, "/")
ORG = ARC + "/_Organized/Capcom"
os.makedirs(ORG)
for _p in (ARC + "/Strider.mra", ORG + "/Strider.mra",
           ARC + "/Galaga.mra", ORG + "/Nur Hier.mra"):
    open(_p, "w").close()
GS.ARCADE_ORDNER = ARC
GS.FAVORITES_FILE = os.path.join(TMP, "favorites.json")
GS.RECENT_FILE = os.path.join(TMP, "recent.json")
SE.TASTENLEGENDE_AUS_FLAG = os.path.join(TMP, "legende_aus")

AUTOMAT = ("Strider", "core", ARC + "/Strider.mra")
KOPIE = ("Strider", "core", ORG + "/Strider.mra")
KONSOLE = ("Strider", "game", ("/g/Strider.md", ".md", "Genesis", "_C/MD",
                               (1, "f", 1)))


def datei():
    try:
        with open(GS.FAVORITES_FILE) as f:
            return json.load(f)
    except OSError:
        return []


def leeren():
    with open(GS.FAVORITES_FILE, "w") as f:
        f.write("[]")


# ---------------------------------------------------------------------------
print("Test 1: speichern und laden")
# ---------------------------------------------------------------------------
check("erster Druck: Favorit", GS.favorit_umschalten(AUTOMAT) is True)
check("er kommt als Arcade-Eintrag zurueck", GS.load_favorites() == [AUTOMAT],
      GS.load_favorites())
check("die Datei traegt ihn OHNE arg - Builds vor 488 ueberspringen ihn",
      datei() == [{"label": "Strider", "mra": AUTOMAT[2]}], datei())
check("das gleichnamige Konsolenspiel ist keiner",
      not GS.is_favorite("Strider")
      and GS.kennung(KONSOLE) not in GS.favoriten_kennungen())
check("die Kopie in einem anderen Ordner gilt als dasselbe Spiel",
      GS.kennung(KOPIE) in GS.favoriten_kennungen())
GS.favorit_umschalten(KONSOLE)
check("beide stehen nebeneinander, das neueste zuerst",
      [e[1] for e in GS.load_favorites()] == ["game", "core"],
      GS.load_favorites())
check("das Konsolenspiel geht wieder, der Automat bleibt",
      GS.favorit_umschalten(KONSOLE) is False
      and GS.load_favorites() == [AUTOMAT], GS.load_favorites())
GS.favorit_umschalten(KONSOLE)
check("und umgekehrt", GS.favorit_umschalten(KOPIE) is False
      and [e[1] for e in GS.load_favorites()] == ["game"],
      GS.load_favorites())
GS.favorit_umschalten(AUTOMAT)
check("auch ein neuer Automat steht zuerst",
      [e[1] for e in GS.load_favorites()] == ["core", "game"],
      GS.load_favorites())
leeren()
GS.favorit_umschalten(KOPIE)
check("gemerkt wird der Ort direkt in _Arcade, wenn es ihn dort gibt",
      datei()[0]["mra"].replace(os.sep, "/") == AUTOMAT[2], datei())
leeren()
GS.favorit_umschalten(("Nur Hier", "core", ORG + "/Nur Hier.mra"))
check("sonst der echte Ort", datei()[0]["mra"] == ORG + "/Nur Hier.mra")
with open(GS.FAVORITES_FILE, "w") as f:
    json.dump([{"label": "Galaga", "mra": ARC + "/_Alt/Galaga.mra"},
               {"label": "Weg", "mra": ARC + "/_Alt/Weg.mra"}], f)
check("ist der gemerkte Ordner weg, gilt die Datei in _Arcade",
      [e[2].replace(os.sep, "/") for e in GS.load_favorites()]
      == [ARC + "/Galaga.mra", ARC + "/_Alt/Weg.mra"], GS.load_favorites())

leeren()
GS.favorit_umschalten(AUTOMAT)
GS.favorit_umschalten(KONSOLE)
weg = GS.spiele_vergessen([AUTOMAT[2]])
check("geloescht: der Favorit geht mit, der andere bleibt",
      [e[1] for e in GS.load_favorites()] == ["game"] and len(weg) == 1,
      weg)
GS.favoriten_zurueck(weg)
GS.favoriten_zurueck(weg)
check("zurueckgeholt: wieder da, und nur einmal",
      sorted(e[1] for e in GS.load_favorites()) == ["core", "game"],
      GS.load_favorites())
check("die Web-Verwaltung vererbt den Stern nicht",
      VW._favoriten() == {"Strider"})
GS.favorit_umschalten(KONSOLE)
check("  auch wenn nur der Automat Favorit ist", VW._favoriten() == set(),
      VW._favoriten())

# ---------------------------------------------------------------------------
print("\nTest 2: L2, das X-Menue und die Listen")
# ---------------------------------------------------------------------------


def bauen(items, syskey, w=1920, h=1080, ansicht=None):
    H.set_screen(w, h)
    fe = H.make_frontend(page=1)
    _n, node, _s = fe.cats[0]
    node["items"] = list(items)
    node.pop("_display_items_cache", None)
    fe.cats[0] = ("Arcade" if syskey == "ARCADE" else "Liste", node, syskey)
    fe._favorites_set = GS.favoriten_kennungen()
    fe._check_achievement_popup = lambda *a, **k: None
    return fe


leeren()
ARCADE = [("Galaga", "core", ARC + "/Galaga.mra"), AUTOMAT]
fe = bauen(ARCADE, "ARCADE")
_src = open(os.path.join(WURZEL, "frontend", "frontend.py"),
            encoding="utf-8").read()
_zweig = _src.split('elif act == "favorite":')[1].split("elif act ==")[0]


def l2(fe):
    """Der Zweig "favorite" der Hauptschleife, wie er dort steht."""
    import textwrap
    zeilen = _zweig.split("\n", 1)[1]
    code = textwrap.dedent(zeilen).replace("continue", "pass")
    raum = dict(vars(fm))
    raum.update(self=fe, items=fe._display_items())
    exec(compile(code, "favorite", "exec"), raum)


fe.item_i = 1
l2(fe)
check("L2 auf einem Arcade-Spiel merkt es", GS.load_favorites() == [AUTOMAT],
      GS.load_favorites())
check("die Kategorie Favoriten ist sofort da",
      any(c[0] == fm.t("favorites_cat") and c[1]["items"] == [AUTOMAT]
          for c in fe.cats), [c[0] for c in fe.cats])
check("der Stern steht vor dem Namen",
      fe._zeilen_praefix("Strider", "core", "ARCADE", AUTOMAT[2]) == "* ",
      repr(fe._zeilen_praefix("Strider", "core", "ARCADE", AUTOMAT[2])))
check("aber nicht vor dem Konsolenspiel",
      fe._zeilen_praefix("Strider", "game", "Genesis", KONSOLE[2]) == "")
check("und ein Ordner bekommt nie einen",
      fe._zeilen_praefix("Strider.mra", "folder", None, "Strider.mra") == "")
l2(fe)
check("noch einmal L2 nimmt ihn zurueck", GS.load_favorites() == []
      and not fe._favorites_set, (GS.load_favorites(), fe._favorites_set))

fe = bauen([("NES", "core", "/media/fat/_Console/NES_1.rbf")], None)
l2(fe)
check("ein reiner Core wird weiter kein Favorit", datei() == [], datei())

# Das Menue auf X
leeren()
fe = bauen(ARCADE, "ARCADE")
fe.item_i = 1
gezeigt = []
fe._wizard_choice = lambda titel, wahl, **k: gezeigt.append(list(wahl))
fe.kontextmenue()
check("das X-Menue bietet den Favoriten an",
      gezeigt and fm.t("ctx_fav_an") in gezeigt[-1], gezeigt)
fe._favorites_set.add("Strider.mra")
fe.kontextmenue()
check("und danach das Entfernen", fm.t("ctx_fav_aus") in gezeigt[-1]
      and fm.t("ctx_fav_an") not in gezeigt[-1], gezeigt[-1])
check("nur ein Eintrag dafuer", gezeigt[-1].count(fm.t("ctx_fav_aus")) == 1)

# Favoriten zuerst
SE_alt = fm.favoriten_zuerst
fm.favoriten_zuerst = lambda: True
fe._anzeige_geaendert()
raus = fe._liste_anpassen(list(ARCADE), None)
fm.favoriten_zuerst = SE_alt
check("Favoriten zuerst gilt auch in Arcade",
      [r[0] for r in raus] == ["Strider", "Galaga"], raus)

# Zaehlung
knoten = {"items": [AUTOMAT, KONSOLE], "folders": {}}
fe.cats[0] = ("X", knoten, "ARCADE")
fe._favorites_set = {"Strider.mra"}
fe._kat_zahlen_cache = None
check("gezaehlt wird nur das wirklich markierte",
      fe._kat_favoriten(0) == 1, fe._kat_favoriten(0))

# Fassungen buendeln
JP = ("Commando (Japan)", "core", ARC + "/Commando (Japan).mra")
WE = ("Commando (World)", "core", ARC + "/Commando (World).mra")
check("aus mehreren Fassungen steht die markierte in der Liste",
      VERS.vertreter([WE, JP], None, {"Commando (Japan).mra"}) == JP
      and VERS.vertreter([WE, JP], None, {"Commando (Japan)"}) == WE)

# Gemischte Liste: die Coverspalte und das Overlay
fe = bauen([AUTOMAT, KONSOLE], None)
check("Favoriten mit Arcade oben haben eine Coverspalte",
      fe.hat_artspalte([AUTOMAT, KONSOLE], None))
check("ein reiner Core bekommt keine",
      not fe.hat_artspalte([("NES", "core", "/x/NES.rbf")], None))
check("MiSTers Favorit gleichen Namens wird nicht verschluckt",
      fe._favoriten_vereinen([AUTOMAT], [KONSOLE]) == [AUTOMAT, KONSOLE])
fe.draw()
check("und die Liste laesst sich zeichnen", True)

# Zufaelliger Favorit
_z = _src.split('getattr(self, "_zufall_nur_favoriten", False)')[1][:2600]
check("der zufaellige Favorit kennt Arcade und startet es direkt",
      "WT.ist_automat(k, a)" in _z
      and "self.run_core(rand_arg, label=name)" in _z)

# ---------------------------------------------------------------------------
print("\nTest 3: die Legende in den Listen")
# ---------------------------------------------------------------------------
SPIELE = [("Spiel %04d" % i, "game", ("/f/%d.sfc" % i, ".sfc", "SNES", None,
                                      None)) for i in range(1200)]
MISCH = [("Hacks/", "folder", "Hacks")] + SPIELE
LANG = "Chris Huelsbeck - The Great Giana Sisters, Title Theme (Remix)"
fm.Frontend._sync_track_marquee = lambda self, *a, **k: None


def legende(items, i, syskey="SNES", lied="", frei=None, w=1920, h=1080):
    fe = bauen(items, syskey, w, h)
    fe._track_mq_name = lied
    fe.item_i = i
    fe.draw()
    texte = []
    echt = fe.fb.text

    def text(x, y, txt, scale=1, *a, **k):
        texte.append((x, y, txt, scale))
        return echt(x, y, txt, scale, *a, **k)

    fe.fb.text = text
    fe._fusszeile_zeichnen(w * fm.OVERSCAN_X // 100, h - 90,
                           fm._skala(w, h))
    del fe.fb.text
    return fe, texte


def nur(texte):
    return next((x for x in texte if "B:" in x[2]), (0, 0, "", 0))


_fe, tx = legende(SPIELE, 0)
check("Spiel: Favorit und Starten",
      nur(tx)[2] == "L2:Favorit  A:Starten  B:Zurück  X:Menü  Y:Musik", tx)
spiel_x = nur(tx)[0] + len(nur(tx)[2]) * 8 * nur(tx)[3]
_fe, tx = legende(MISCH, 0)
check("Ordner: Oeffnen, kein Favorit",
      nur(tx)[2] == "A:Öffnen  B:Zurück  X:Menü  Y:Musik", tx)
check("B, X und Y bleiben dabei an ihrem Platz",
      nur(tx)[0] + len(nur(tx)[2]) * 8 * nur(tx)[3] == spiel_x)
_fe, tx = legende([AUTOMAT], 0, "ARCADE")
check("Arcade: wie bei einem Spiel", nur(tx)[2].startswith("L2:Favorit  A:St"))
_fe, tx = legende([("NES", "core", "/x/NES.rbf")], 0, None)
check("Core: Starten, aber kein Favorit", nur(tx)[2].startswith("A:Starten"))
_fe, tx = legende([("Sprache", "lang", None)], 0, None)
check("Einstellung: Waehlen", nur(tx)[2].startswith("A:Wählen"), tx)

for lied in ("", "Kurz", LANG):
    for w, h in ((1920, 1080), (1280, 720), (960, 540), (640, 480),
                 (1080, 1920)):
        _fe, tx = legende(MISCH, 1, lied=lied, w=w, h=h)
        s = fm._skala(w, h)
        kaesten = sorted((x, x + len(z) * 8 * sc) for x, _y, z, sc in tx)
        frei = all(a[1] <= b[0] for a, b in zip(kaesten, kaesten[1:]))
        titel = next((z for _x, _y, z, _s in tx if "B:" not in z
                      and "/" not in z), "")
        check("%dx%d, Lied %-4s: nichts ueberlappt, Titel lesbar"
              % (w, h, lied[:4]), frei and kaesten
              and kaesten[-1][1] <= w - w * fm.OVERSCAN_X // 100
              and (not nur(tx)[2] or len(titel) >= min(len(lied), 16)), tx)
_fe, tx = legende(MISCH, 1, lied=LANG)
check("seit Build 497 bleibt mit Musik alles stehen, der Titel gibt nach",
      nur(tx)[2] == "L2:Favorit  A:Starten  B:Zurück  X:Menü  Y:Musik", tx)
_fe, tx = legende(MISCH, 0, lied=LANG)
check("  beim Ordner daneben genauso",
      nur(tx)[2] == "A:Öffnen  B:Zurück  X:Menü  Y:Musik", tx)
_fe, tx = legende(SPIELE, 0, w=320, h=240)
check("auf der Roehre gibt es sie nicht", not nur(tx)[2], tx)
_fe, tx = legende(SPIELE[:5], 0, w=320, h=240)
check("  auch nicht bei einer kurzen Liste, wo sie passen wuerde",
      not nur(tx)[2], tx)
_fe._popup_message, _fe._popup_message_until = None, 0
open(SE.TASTENLEGENDE_AUS_FLAG, "w").close()
vergessen()
_fe, tx = legende(SPIELE, 0)
check("der Schalter gilt auch hier", not nur(tx)[2], tx)
os.remove(SE.TASTENLEGENDE_AUS_FLAG)
vergessen()

# Der Text wird gemerkt - er muss trotzdem mit allem mitgehen
fe = bauen(MISCH, "SNES")
lagen = []
for lied, sprache, i in (("", "de", 1), ("", "de", 0), (LANG, "de", 1),
                         ("", "en", 1), ("", "de", 1)):
    TR.CURRENT_LANG = sprache
    fe._track_mq_name = lied
    fe.item_i = i
    fe.view = {"items": MISCH}
    lagen.append(fe._listenlegende(1300, 2, 3)[0])
check("gemerkt, aber nie veraltet", lagen == [
    "L2:Favorit  A:Starten  B:Zurück  X:Menü  Y:Musik",
    "A:Öffnen  B:Zurück  X:Menü  Y:Musik",
    "L2:Favorit  A:Starten  B:Zurück  X:Menü",
    "L2:Favorite  A:Start  B:Back  X:Menu  Y:Music",
    "L2:Favorit  A:Starten  B:Zurück  X:Menü  Y:Musik"], lagen)

ALLES = [("Hacks/", "folder", "Hacks"), SPIELE[0], AUTOMAT,
         ("NES", "core", "/x/NES.rbf"), ("Sprache", "lang", None)]
fe._track_mq_name = ""
fe.view = {"items": ALLES}
lagen = []
for fe.item_i in (0, 1, 2, 3, 4, 3, 0):
    lagen.append(fe._listenlegende(1300, 2, 3)[0].split("  B:")[0])
check("und je Art der richtige Text", lagen == [
    "A:Öffnen", "L2:Favorit  A:Starten", "L2:Favorit  A:Starten",
    "A:Starten", "A:Wählen", "A:Starten", "A:Öffnen"], lagen)

# Eine Meldung verdraengt sie, und im Puffer bleibt kein Rest
fe = bauen(MISCH, "SNES")
fe._track_mq_name = ""
fe.item_i = 1
fe.draw()
texte = []
echt = fe.fb.text
fe.fb.text = lambda x, y, z, *a, **k: (texte.append(z), echt(x, y, z, *a, **k))
fe._fusszeile_zeichnen(134, 981, 3, "Zu Favoriten hinzugefügt")
check("eine Meldung verdraengt die Legende",
      texte == ["Zu Favoriten hinzugefügt"], texte)
del fe.fb.text

# Der leichte Weg beim Blaettern muss dieselbe Zeile ergeben wie der volle
# Aufbau - die Legende wechselt ja mit dem Eintrag.
for ansicht in ("liste", "raster", "galerie"):
    for lied in ("", LANG):
        fe = bauen(MISCH, "SNES")
        fe._track_mq_name = lied
        fe.ansicht_setzen(ansicht)
        fe.item_i = 0
        fe.draw()
        schlecht, leicht = [], 0
        y = 1080 - 1080 * fm.OVERSCAN_Y // 100 - 13 * 3
        for ziel in (1, 2, 1, 0, 1, 2, 3):
            alt, fe.item_i = fe.item_i, ziel
            if fe._draw_navigate_items(alt):
                leicht += 1
            else:
                fe.draw()
            zeile = fe.fb.stride if hasattr(fe.fb, "stride") else 1920 * 4
            band = bytes(fe.fb.buf[zeile * y:zeile * (y + 24)])
            fe._force_full_redraw = True
            fe.draw()
            if band != bytes(fe.fb.buf[zeile * y:zeile * (y + 24)]):
                schlecht.append(ziel)
        check("%s, Lied %-4s: nach jedem Schritt dieselbe Zeile wie beim "
              "vollen Aufbau" % (ansicht, lied[:4]), not schlecht, schlecht)
        if ansicht == "liste":
            check("  und der leichte Weg war dabei", leicht >= 4, leicht)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  -", x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
