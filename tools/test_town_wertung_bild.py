#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gemeinsame Wertungen am Fernseher (Build 411).

Geprueft wird (mit dem echten Frontend und erfundenen Town-Daten):
  1. AUS (eigene Wertungen aus, oder Teilen aus): nichts davon zu sehen -
     kein Steckbrief-Eintrag, kein Kontextmenue-Punkt, kein Town-Ordner.
  2. Steckbrief: Town-Wertung ab 2 Wertungen, die anderen mit Prozent,
     "+n" bei mehr als drei; nur die eigene Wertung: nichts.
  3. Die eigene Wertung kommt von der Karte (der Bot erfaehrt sie erst
     mit dem Abgleich) - auch eine, die der Bot noch gar nicht kennt.
  4. Meinungskasten ab 640 Breite: Titel, System, Town-Wertung gross,
     Stempel TOWN HIT, jeder Tester mit Prozent und Kurzfazit; nichts
     ueber den Rand; viele Tester: "+n weitere". Auf der Roehre und wenn
     das Zeichnen scheitert: die Textseite.
  5. Vergleich: Mitspieler waehlen, Geschmack in Prozent, Streit,
     Empfehlungen nur aus der eigenen Sammlung.
  6. Testarchiv: der Ordner "Dragend Town" mit den vier Unterordnern,
     startbare Eintraege der eigenen Sammlung; Sammlungs-Index gemerkt.
  7. Speichern und Loeschen im Kasten melden es der Town (bzw. nicht,
     wenn Teilen aus ist).
  8. Tafel: Spiel der Woche (Bild und Textseite), Town-Fenster: die
     neue Art "wertung" mit Stern-Symbol.
  9. Neue Daten vom Bot frischen das Testarchiv im Leerlauf auf.

Ausfuehren:
    python3 tools/test_town_wertung_bild.py
"""
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.town_wertung as TW                             # noqa: E402
import fe.wertungen as WT                                # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TITEL = ["Super Mario World (USA)", "F-Zero (Europe)",
         "Secret of Mana (Germany)", "Zelda (Randomizer)", "Tetris Attack"]
ROH = {"ich": 1, "namen": {"1": "Dragrem", "2": "Sute", "3": "Cirdan",
                           "4": "Bobo", "5": "Mira"},
       "spiele": [
           {"k": "SNES|super mario world", "t": "Super Mario World",
            "s": "SNES", "w": [[2, 96, "pflicht", {"grafik": 90}],
                               [3, 88, "", {}], [4, 84, "fans", {}],
                               [5, 80, "", {}]]},
           {"k": "SNES|f zero", "t": "F-Zero", "s": "SNES",
            "w": [[1, 30, "", {}], [2, 90, "", {}], [3, 85, "", {}]]},
           {"k": "SNES|secret of mana", "t": "Secret of Mana", "s": "SNES",
            "w": [[2, 93, "", {}]]},
           {"k": "SNES|tetris attack", "t": "Tetris Attack", "s": "SNES",
            "w": [[1, 70, "", {}]]},
           {"k": "SNES|nicht da", "t": "Nicht da", "s": "SNES",
            "w": [[2, 99, "", {}]]}]}


class TownAttrappe(object):
    def __init__(self, daten=None, an=True):
        self.wertungen = daten
        self.wertungen_stand = 1
        self._an = an
        self.gemeldet = []
        self.weg = []
        self.online_liste = None
        self.post_neu = None
        self.online_stand = 0

    def wertungen_an(self, d=None):
        return self._an

    def wertung_melden(self, w):
        self.gemeldet.append(w)
        return True

    def wertung_weg(self, k):
        self.weg.append(k)
        return True

    def bald_holen(self, sekunden=10.0):
        pass

    def einstellungen(self):
        return {"name": "Dragrem", "server": "https://x.ts.net",
                "schluessel": "k" * 32}


def frontend(w, h, town, page=1):
    H.set_screen(w, h)
    f = H.make_frontend(page=page, titles=TITEL)
    f.town = town
    texte = []
    echt = f.fb.text

    def aufzeichnen(x, y, s, scale=2, fg=None, bg=None, *a, **k):
        texte.append((x, y, s, scale, fg))
        return echt(x, y, s, scale, fg, bg, *a, **k)
    f.fb.text = aufzeichnen
    return f, texte


def im_bild(f, texte):
    return [(x, y, s, scale) for x, y, s, scale, _fg in texte
            if x < 0 or y < 0 or x + len(s) * 8 * scale > f.fb.width
            or y + 8 * scale > f.fb.height]


def tasten(f, liste):
    q = list(liste)
    f.inp.read_action = lambda timeout=None: q.pop(0) if q else "back"


def markieren(f, label):
    items = f._display_items()
    f.item_i = [i for i, e in enumerate(items) if e[0] == label][0]
    return items[f.item_i]


DATEN = TW.saeubern(ROH)

print("Test 1: AUS")
WT.an_setzen(False)
f, _t = frontend(1280, 720, TownAttrappe(DATEN))
e = markieren(f, "Super Mario World (USA)")
check("Wertungen AUS: kein Steckbrief, kein Menuepunkt, kein Ordner",
      f._town_steckbrief("SNES", e[0]) == []
      and f._town_spiel_von(e) is None and f._town_testarchiv() is None)
WT.an_setzen(True)
f, _t = frontend(1280, 720, TownAttrappe(None))
e = markieren(f, "Super Mario World (USA)")
check("Teilen AUS (keine Daten): ebenso nichts",
      f._town_steckbrief("SNES", e[0]) == []
      and f._town_spiel_von(e) is None
      and f._testarchiv_knoten() is None)

print("Test 2 und 3: Steckbrief")
f, _t = frontend(1280, 720, TownAttrappe(DATEN))
z = f._town_steckbrief("SNES", "Super Mario World (USA)")
check("Town-Wertung (ich habe nicht bewertet) und drei andere +1",
      z == [(fm.t("info_town_wertung"),
             fm.t("info_town_wertung_wert", 87, 4)),
            (fm.t("info_town_andere"), "Sute 96%, Cirdan 88%, Bobo 84% +1")],
      z)
check("nur eine fremde Wertung: keine Town-Wertung, aber der andere",
      f._town_steckbrief("SNES", "Secret of Mana (Germany)")
      == [(fm.t("info_town_andere"), "Sute 93%")])
check("nur die eigene (beim Bot): nichts",
      f._town_steckbrief("SNES", "Tetris Attack") == [])
check("Hack/Randomizer mischt sich nicht mit dem Original",
      f._town_steckbrief("SNES", "Zelda (Randomizer)") == [])
WT.speichern("SNES", "F-Zero (Europe)", {"spass": 75})
sp = f._town_spiel("SNES", "F-Zero (Europe)")
check("eigene Wertung kommt von der Karte (75 statt 30 beim Bot)",
      TW.meine(sp)["spass"] == 75 and TW.town_wertung(sp) == (83, 3))
WT.speichern("SNES", "Secret of Mana (Germany)", {"spass": 81,
                                                  "fazit": "pflicht"})
sp = f._town_spiel("SNES", "Secret of Mana (Germany)")
check("eigene Wertung, die der Bot noch nicht kennt, zaehlt mit",
      TW.town_wertung(sp) == (87, 2) and TW.meine(sp)["fazit"] == "pflicht"
      and TW.meine(sp)["name"] == "Dragrem")
fakten = []
f, texte = frontend(1280, 720, TownAttrappe(DATEN))
markieren(f, "Super Mario World (USA)")
tasten(f, ["back"])
try:
    f.spiel_info_bildschirm()
except Exception as ex:                                  # noqa: BLE001
    fakten.append(repr(ex))
t_ = [x[2] for x in texte]
check("der echte Steckbrief zeigt Town-Wertung und die anderen",
      not fakten and fm.t("info_town_wertung") in " ".join(t_)
      and any("87%" in x for x in t_) and any("Sute 96%" in x for x in t_),
      fakten or [x for x in t_ if "%" in x])

print("Test 4: Meinungskasten")
for w, h in ((640, 480), (1280, 720), (1920, 1080)):
    f, texte = frontend(w, h, TownAttrappe(DATEN))
    markieren(f, "Super Mario World (USA)")
    seiten = []
    f._textseite = lambda titel, zeilen, hint=None: seiten.append(zeilen)
    tasten(f, ["ok"])
    f.town_meinungen_bildschirm()
    t_ = [x[2] for x in texte]
    check("%dx%d: Bild statt Textseite" % (w, h), not seiten)
    check("%dx%d: Titel, System, 87%%, Stempel, Tester" % (w, h),
          "Super Mario World" in t_ and "SNES" in t_ and "87%" in t_
          and "TOWN" in t_ and "HIT" in t_ and "Sute" in t_
          and "96%" in t_ and "Mira" in t_, t_)
    check("%dx%d: Kurzfazit und Einzelwerte" % (w, h),
          any(fm.t("wertung_fazit_pflicht") in x for x in t_)
          and any("90" in x and fm.t("wertung_grafik") in x for x in t_))
    check("%dx%d: nichts ueber den Rand" % (w, h), not im_bild(f, texte),
          im_bild(f, texte)[:3])
viele = dict(ROH, namen=dict(("%d" % i, "Tester %d" % i)
                             for i in range(1, 40)))
viele["spiele"] = [{"k": "SNES|super mario world", "t": "Super Mario World",
                    "s": "SNES", "w": [[i, 50 + i, "pflicht", {}]
                                       for i in range(2, 40)]}]
f, texte = frontend(1280, 720, TownAttrappe(TW.saeubern(viele)))
markieren(f, "Super Mario World (USA)")
tasten(f, ["ok"])
f.town_meinungen_bildschirm()
t_ = [x[2] for x in texte]
check("38 Tester: '+n weitere', nichts ueber den Rand",
      any(x.startswith("+") and fm.t("tw_weitere", 1)[2:] in x for x in t_)
      and not im_bild(f, texte), [x for x in t_ if x.startswith("+")])
f, texte = frontend(320, 240, TownAttrappe(DATEN))
markieren(f, "Super Mario World (USA)")
seiten = []
f._textseite = lambda titel, zeilen, hint=None: seiten.append(zeilen)
tasten(f, ["ok"])
f.town_meinungen_bildschirm()
check("Roehre: Textseite mit Town-Wertung und jedem Tester",
      seiten and fm.t("tw_town_wertung_zeile", 87, 4) in seiten[0][2][0]
      and any(z[0].startswith("Sute: 96%") for z in seiten[0]), seiten)
f, texte = frontend(1280, 720, TownAttrappe(DATEN))
markieren(f, "Super Mario World (USA)")
seiten = []
f._textseite = lambda titel, zeilen, hint=None: seiten.append(zeilen)
f._town_meinungen_zeichnen = lambda *a, **k: 1 / 0
tasten(f, ["ok"])
f.town_meinungen_bildschirm()
check("Zeichnen scheitert: Textseite", bool(seiten))
f, texte = frontend(1280, 720, TownAttrappe(DATEN))
markieren(f, "Tetris Attack")
seiten = []
f._textseite = lambda titel, zeilen, hint=None: seiten.append(zeilen)
tasten(f, ["ok"])
f.town_meinungen_bildschirm()
check("ohne fremde Wertung: kein Kasten", not seiten
      and not [x for x in texte if x[2] == "Tetris Attack"])

print("Test 5: Vergleich")
f, texte = frontend(1280, 720, TownAttrappe(DATEN))
WT.loeschen("SNES", "Secret of Mana (Germany)")
WT.loeschen("SNES", "F-Zero (Europe)")
gewaehlt = []
wahlen = [1, None]                      # Sute ... dann zurueck
f._wizard_choice = lambda titel, opts, **k: gewaehlt.append(opts) \
    or wahlen.pop(0)
seiten = []
f._textseite = lambda titel, zeilen, hint=None: seiten.append(zeilen)
tasten(f, ["ok"])
f.town_vergleich_bildschirm()
check("Auswahl: alle anderen mit Anzahl, nach Namen",
      gewaehlt and gewaehlt[0] == [fm.t("tw_spieler_zeile", "Bobo", 1),
                                   fm.t("tw_spieler_zeile", "Cirdan", 2),
                                   fm.t("tw_spieler_zeile", "Mira", 1),
                                   fm.t("tw_spieler_zeile", "Sute", 4)],
      gewaehlt[:1])
z = [x[0] for x in seiten[0]] if seiten else []
check("Cirdan: 1 gemeinsam (F-Zero 30 gegen 85), Streit",
      fm.t("tw_du_und", "Cirdan") in z
      and fm.t("tw_gemeinsam", 1) in z and fm.t("tw_geschmack", 45) in z
      and fm.t("tw_streit_zeile", "F-Zero", "SNES", 30, "Cirdan", 85) in z,
      z)
check("Empfehlung von Cirdan: Super Mario World (in der Sammlung)",
      fm.t("tw_empfehlung_zeile", "Super Mario World", "SNES", 88) in z)
f._wizard_choice = lambda titel, opts, **k: [3, None].pop(0) \
    if not seiten[1:] else None
seiten.clear()
f.town_vergleich_bildschirm()
z = [x[0] for x in seiten[0]] if seiten else []
check("Sute: 'Nicht da' wird nicht empfohlen (nicht in der Sammlung)",
      not any("Nicht da" in x for x in z)
      and fm.t("tw_empfehlung_zeile", "Secret of Mana", "SNES", 93) in z, z)
f, texte = frontend(1280, 720, TownAttrappe(None))
seiten = []
f._textseite = lambda titel, zeilen, hint=None: seiten.append(zeilen)
tasten(f, ["ok"])
f.town_vergleich_bildschirm()
check("ohne Daten: ein Hinweis statt Absturz",
      seiten and seiten[0][0][0] == fm.t("tw_keine_daten"))

print("Test 6: Testarchiv")
f, texte = frontend(1280, 720, TownAttrappe(DATEN))
kn0 = f._testarchiv_knoten()
check("Index noch nicht da: erst ohne Town-Ordner (er wird im Hintergrund "
      "gebaut)", fm.t("tw_ordner") not in (kn0 or {}).get("folders", {}))
for _ in range(200):
    if getattr(f, "_town_index_neu", False):
        break
    time.sleep(0.01)
check("der Faden meldet: Index fertig", getattr(f, "_town_index_neu", False))
kn = f._testarchiv_knoten()
town = (kn or {}).get("folders", {}).get(fm.t("tw_ordner"))
check("Ordner 'Dragend Town' im Testarchiv", town is not None, kn)
uo = (town or {}).get("folders", {})
check("Town-Hits: Super Mario World (startbar, aus der Sammlung)",
      [e[0] for e in uo.get(fm.t("tw_ordner_hits"), {}).get("items", [])]
      == ["Super Mario World (USA)"]
      and uo[fm.t("tw_ordner_hits")]["items"][0][1] == "game")
check("Streitfaelle: F-Zero",
      [e[0] for e in uo.get(fm.t("tw_ordner_streit"), {}).get("items", [])]
      == ["F-Zero (Europe)"])
check("Von der Town empfohlen: ohne 'Nicht da' (nicht in der Sammlung)",
      [e[0] for e in uo.get(fm.t("tw_ordner_empfohlen"), {})
       .get("items", [])]
      == ["Secret of Mana (Germany)", "Super Mario World (USA)"])
idx = f._town_index()
check("Sammlungs-Index gemerkt (dasselbe Objekt beim zweiten Mal)",
      f._town_index() is idx and "SNES|zelda|hack" in idx
      and f._town_index_bereit())
f.cats = list(f.cats) + [("Neu", {"folders": {}, "items": []}, "NES")]
check("andere Kategorien: nicht mehr bereit (wird neu gebaut)",
      not f._town_index_bereit())
f._last_input_time = time.monotonic() - 5
gesynct = []
f._sync_testarchiv_category = lambda: gesynct.append(1)
for _ in range(200):
    if getattr(f, "_town_index_neu", False):
        break
    time.sleep(0.01)
f._town_wertungen_gezeigt = f.town.wertungen_stand
check("Hauptschleife: fertiger Index frischt auf, auch ohne neue Daten",
      f._town_index_neu and f._town_wertungen_neu() and gesynct
      and not f._town_index_neu)

print("Test 7: Speichern und Loeschen melden")
tw = TownAttrappe(DATEN)
f, texte = frontend(1280, 720, tw)
WT.speichern("SNES", "Tetris Attack", {"spass": 77})
f._town_wertung_senden("SNES", "Tetris Attack")
check("gespeichert: gemeldet mit Schluessel und Prozent",
      tw.gemeldet and tw.gemeldet[-1]["k"] == "SNES|tetris attack"
      and tw.gemeldet[-1]["spass"] == 77)
WT.loeschen("SNES", "Tetris Attack")
f._town_wertung_senden("SNES", "Tetris Attack")
check("geloescht: beim Bot loeschen", tw.weg == ["SNES|tetris attack"])
tw2 = TownAttrappe(DATEN, an=False)
f.town = tw2
WT.speichern("SNES", "Tetris Attack", {"spass": 60})
f._town_wertung_senden("SNES", "Tetris Attack")
check("Teilen AUS: nichts gemeldet", not tw2.gemeldet and not tw2.weg)
WT.loeschen("SNES", "Tetris Attack")
f.town = tw
WT.speichern("SNES", "Super Mario World (USA)", {"spass": 90})
WT.speichern("SNES", "Super Mario World (Europe)", {"spass": 40},
             heute="2020-01-01")
WT.loeschen("SNES", "Super Mario World (USA)")
f._town_wertung_senden("SNES", "Super Mario World (USA)")
check("zwei Dateien, ein Spiel: geloescht wird nicht, die andere gilt",
      tw.weg == ["SNES|tetris attack"]
      and tw.gemeldet[-1]["spass"] == 40)
WT.loeschen("SNES", "Super Mario World (Europe)")
quelle = open(H.FRONTEND_PY, encoding="utf-8").read()
check("Kasten und Leiste gehen durch _wertung_fertig -> Town",
      "self._town_wertung_senden(syskey, label)" in quelle[
          quelle.index("def _wertung_fertig"):
          quelle.index("def _wertung_bearbeiten")])

print("Test 8: Tafel und Town-Fenster")


class TafelTown(TownAttrappe):
    def __init__(self, tafel):
        TownAttrappe.__init__(self, DATEN)
        self._tafel = tafel

    def tafel(self, **kw):
        return True, self._tafel


TAFEL = {"online": [], "woche": [{"name": "Sute", "sekunden": 3600}],
         "erfolge": [],
         "spiel_woche": {"titel": "Super Mario World", "system": "SNES",
                         "schnitt": 87, "anzahl": 4}}
for w, h in ((640, 480), (1280, 720), (1920, 1080)):
    f, texte = frontend(w, h, TafelTown(TAFEL), page=0)
    f.inp.read_action = lambda timeout=None: "back"
    f.town_tafel_bildschirm()
    t_ = [x[2] for x in texte]
    check("%dx%d: Spiel der Woche auf der Tafel" % (w, h),
          fm.t("town_tafel_spiel_woche").upper() in t_ and "87%" in t_
          and "Super Mario World" in t_
          and fm.t("town_tafel_sdw_unter", "SNES", 4) in t_, t_[-8:])
    check("%dx%d: nichts ueber den Rand" % (w, h), not im_bild(f, texte))
for kaputt in ({"titel": "X", "schnitt": "viel", "anzahl": None},
               {"titel": "Y", "schnitt": 999, "anzahl": -3}, "Unsinn", None):
    f, texte = frontend(1280, 720, TafelTown(dict(TAFEL, spiel_woche=kaputt)),
                        page=0)
    f.inp.read_action = lambda timeout=None: "back"
    try:
        f.town_tafel_bildschirm()
        ok = True
    except Exception:                                    # noqa: BLE001
        ok = False
    check("Unsinn als Spiel der Woche (%r): kein Absturz" % (kaputt,), ok
          and "999%" not in [x[2] for x in texte])
f, texte = frontend(320, 240, TafelTown(TAFEL), page=0)
z = f._town_tafel_zeilen(TAFEL)
check("Roehre: Spiel der Woche als Zeile",
      (fm.t("town_tafel_sdw_zeile", "Super Mario World", "SNES", 87, 4),
       fm.C_TEXT) in z, z[-3:])
check("ohne Spiel der Woche: keine Zeile",
      fm.t("town_tafel_spiel_woche") not in [x[0] for x in
                                             f._town_tafel_zeilen(dict(
                                                 TAFEL, spiel_woche=None))])
f, texte = frontend(1280, 720, TownAttrappe(DATEN), page=0)
symbole = []
f._town_symbol = lambda x, y, art, farbe, px: symbole.append((art, farbe))
eintraege = [{"art": "wertung", "name": "Sute", "zeit": time.time(),
              "text": "Super Mario World (SNES): 96 %"}]
f._town_fenster_zeichnen(eintraege, 0, "hinweis")
t_ = [x[2] for x in texte]
check("Town-Fenster: Wertung mit Stern in eigener Farbe",
      ("wertung", f.TOWN_WERTUNG_FARBE) in symbole
      and any(x.startswith(fm.t("town_f_wertung_pz", "", 96,
                                "Super Mario World (SNES)")[2:20])
              for x in t_), t_)
f._town_fenster_zeichnen([dict(eintraege[0], text="kaputt ohne Zahl")], 0,
                         "hinweis")
check("Town-Fenster: Wertung ohne Zahl am Ende - wie geschrieben",
      any(fm.t("town_f_wertung", "", "kaputt ohne Zahl").strip() in x[2]
          for x in texte))
check("Textseite des Fensters kennt 'wertung'",
      f._town_verlauf_zeilen(eintraege)[0][0].endswith(
          fm.t("town_v_wertung", "", "Sute",
               "Super Mario World (SNES): 96 %").strip()))

print("Test 9: neue Daten frischen das Testarchiv auf")
tw = TownAttrappe(None)
f, texte = frontend(1280, 720, tw, page=0)
f._last_input_time = time.monotonic() - 5
aufgefrischt = []
f._sync_testarchiv_category = lambda: aufgefrischt.append(1)
tw.wertungen, tw.wertungen_stand = DATEN, 7
check("im Leerlauf: aufgefrischt und gemerkt",
      f._town_wertungen_neu() and aufgefrischt
      and f._town_wertungen_gezeigt == 7)
tw.wertungen_stand = 8
f._last_input_time = time.monotonic()
check("mitten im Bedienen: noch nicht", not f._town_wertungen_neu()
      and f._town_wertungen_gezeigt == 7)
quelle = open(H.FRONTEND_PY, encoding="utf-8").read()
check("die Hauptschleife fragt wertungen_stand",
      '"wertungen_stand", 0)' in quelle and "self._town_wertungen_neu()"
      in quelle)

WT.an_setzen(False)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
