#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regionen und Versionen unter einem Titel (Build 360).

NUTZERWUNSCH, mit Foto der PSX-Liste ("Soul Blade" zweimal, "Soviet
Strike" zweimal): "wenn ich doppelte ROMs habe, bitte nur eine
anzeigen, und falls es moeglich sein sollte, zwischen den
ROM-Versionen waehlen".

GEPRUEFT WIRD:
  1. Was zusammengehoert: gleicher Anzeigename im selben System; nicht
     ueber Systeme hinweg, nicht Hacks und Randomizer, nicht Disc 1
     mit Disc 2, keine Ordner.
  2. Welche Fassung vorn steht: die gewaehlte, sonst ein Favorit,
     sonst nach Region, dann der kuerzere Name; die Liste behaelt ihre
     Reihenfolge, der Titel steht an der Stelle der ersten Fassung.
  3. Die gemerkte Wahl: ueber eine Zwischendatei, kaputte Datei =
     nichts gemerkt, Obergrenze, Ordner ohne Schreibrecht.
  4. Im Frontend: ein Eintrag je Titel, Schalter AUS zeigt alles, die
     Liste bleibt dasselbe Objekt, solange sich nichts aendert.
  5. Version waehlen: gemerkt, dieselbe Zeile, gestartet ueber "ok";
     Abbruch aendert nichts; ein Favorit steht vorn.
  6. Position hinter dem Listenende: kein Absturz.
  7. Menue, Texte, Steckbrief, Sicherung.

Ausfuehren:
    python3 tools/test_versionen.py
"""
import json
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.menu as MENU                                   # noqa: E402
import fe.settings as S                                  # noqa: E402
import fe.sicherung as SICH                              # noqa: E402
import fe.translations as TR                             # noqa: E402
import fe.versionen as V                                 # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="versionen_")
V.WAHL_FILE = os.path.join(TMP, "versionen.json")
S.VERSIONEN_AUS_FLAG = os.path.join(TMP, "versionen_aus")


def spiel(label, sk="PSX", ordner="/media/fat/games/PSX"):
    return (label, "game", (ordner + "/" + label + ".chd", ".chd", sk,
                            None, None))


LISTE = sorted([
    spiel("Silent Hill (USA)"),
    spiel("Soul Blade (Europe)"),
    spiel("Soul Blade (USA)"),
    spiel("Soviet Strike (Europe) (En,Fr,De)"),
    spiel("Soviet Strike (USA)"),
    spiel("Spyro (Europe) (Rev 1)"),
    spiel("Spyro (Europe)"),
    spiel("Squaresoft on PlayStation 1998 (USA)"),
    spiel("Squaresoft on PlayStation 1998 (Japan)"),
    spiel("Zelda (USA)", sk="SNES", ordner="/media/fat/games/SNES"),
    spiel("Zelda (Hack) (Parallel Worlds)", sk="SNES",
          ordner="/media/fat/games/SNES"),
    spiel("Zelda Randomizer (USA)", sk="SNES",
          ordner="/media/fat/games/SNES"),
    spiel("Final Fantasy VII (USA) (Disc 1)"),
    spiel("Final Fantasy VII (USA) (Disc 2)"),
], key=lambda t: t[0].lower())

try:
    # -------------------------------------------------------------------
    print("Test 1: was zusammengehoert")
    # -------------------------------------------------------------------
    k = V.schluessel
    check("Soul Blade USA/Europe: derselbe Schluessel",
          k(spiel("Soul Blade (USA)")) == k(spiel("Soul Blade (Europe)"))
          == ("PSX", "soul blade"))
    check("derselbe Name in einem anderen System: nicht",
          k(spiel("Tetris (USA)", sk="NES"))
          != k(spiel("Tetris (USA)", sk="GB")))
    check("Hacks und Randomizer bleiben eigene Eintraege",
          k(spiel("Zelda (Hack) (Parallel Worlds)")) is None
          and k(spiel("Zelda Randomizer (USA)")) is None)
    check("Disc 1 und Disc 2 sind verschieden",
          k(spiel("Final Fantasy VII (USA) (Disc 1)"))
          != k(spiel("Final Fantasy VII (USA) (Disc 2)")))
    # Build 379: Arcade-Spiele (.mra) werden seitdem ebenfalls
    # gebuendelt - geprueft in tools/test_arcade_versionen.py. Ein
    # Core-Eintrag ohne .mra (.rbf) bleibt draussen.
    check("Ordner, Cores ohne .mra, kaputte Eintraege: nicht",
          k(("Hacks/", "folder", "Hacks")) is None
          and k(("Galaga", "core", "/x/galaga.rbf")) is None
          and k(("X", "game", None)) is None and k(()) is None)
    check("Arcade (.mra) seit Build 379: ja",
          k(("Pac-Man", "core", "/x/Pac-Man.mra")) == ("ARCADE", "pac-man"))

    # -------------------------------------------------------------------
    print()
    print("Test 2: buendeln und der Vertreter")
    # -------------------------------------------------------------------
    raus, gruppen = V.buendeln(LISTE)
    namen = [x[0] for x in raus]
    check("ein Eintrag je Titel, Hack/Randomizer/Discs bleiben",
          namen == ["Final Fantasy VII (USA) (Disc 1)",
                    "Final Fantasy VII (USA) (Disc 2)",
                    "Silent Hill (USA)", "Soul Blade (USA)",
                    "Soviet Strike (USA)", "Spyro (Europe)",
                    "Squaresoft on PlayStation 1998 (USA)",
                    "Zelda (Hack) (Parallel Worlds)", "Zelda (USA)",
                    "Zelda Randomizer (USA)"], namen)
    check("vier Gruppen, je mit allen Fassungen in Auswahlreihenfolge",
          len(gruppen) == 4
          and [x[0] for x in gruppen[spiel("Soul Blade (USA)")[2][0]]]
          == ["Soul Blade (USA)", "Soul Blade (Europe)"]
          and [x[0] for x in gruppen[spiel("Spyro (Europe)")[2][0]]]
          == ["Spyro (Europe)", "Spyro (Europe) (Rev 1)"])
    check("ohne Doppelte: dieselbe Liste, keine Gruppen",
          V.buendeln(raus[:3]) == (raus[:3], {})
          and V.buendeln(raus[:3])[0] is not None)
    _l = [spiel("A (USA)")]
    check("... und zwar dasselbe Objekt", V.buendeln(_l)[0] is _l)
    eu = spiel("Soul Blade (Europe)")
    v_g = V.vertreter([spiel("Soul Blade (USA)"), eu], gewaehlt=eu[2][0])
    v_f = V.vertreter([spiel("Soul Blade (USA)"), eu],
                      favoriten={"Soul Blade (Europe)"})
    check("die gewaehlte Fassung gewinnt, sonst ein Favorit",
          v_g is eu and v_f is eu)
    jp, eu2 = spiel("Game (Japan)"), spiel("Game (Europe)")
    check("sonst die Region - auch gegen den kuerzeren Namen",
          V.vertreter([jp, eu2]) is eu2)
    raus2, _g2 = V.buendeln(LISTE, wahl={
        V.wahl_schluessel(("PSX", "soul blade")): eu[2][0]})
    check("der Vertreter steht an der Stelle der ersten Fassung",
          [x[0] for x in raus2].index("Soul Blade (Europe)")
          == namen.index("Soul Blade (USA)"))

    # -------------------------------------------------------------------
    print()
    print("Test 3: die gemerkte Wahl")
    # -------------------------------------------------------------------
    st0 = V.stand()
    ok = V.wahl_speichern(("PSX", "soul blade"), eu[2][0])
    check("gespeichert, ganz, ohne Zwischendatei, Stand steigt",
          ok and V.wahl_laden() == {"PSX|soul blade": eu[2][0]}
          and not os.path.exists(V.WAHL_FILE + ".tmp") and V.stand() > st0)
    with open(V.WAHL_FILE, "w") as f:
        f.write("{kaputt")
    check("kaputte Datei: nichts gemerkt, kein Absturz",
          V.wahl_laden() == {})
    with open(V.WAHL_FILE, "w") as f:
        json.dump({"a|b": 3, "c|d": "/x"}, f)
    check("nur Texte als Pfade", V.wahl_laden() == {"c|d": "/x"})
    _max = V.WAHL_MAX
    V.WAHL_MAX = 3
    try:
        for i in range(5):
            V.wahl_speichern(("PSX", "t%d" % i), "/p%d" % i)
        d = V.wahl_laden()
        check("hoechstens WAHL_MAX, die aeltesten gehen",
              len(d) == 3 and "PSX|t4" in d and "PSX|t0" not in d, d)
    finally:
        V.WAHL_MAX = _max
    check("Ordner gibt es nicht: False, kein Absturz",
          V.wahl_speichern(("PSX", "x"), "/x",
                           pfad=os.path.join(TMP, "nix", "v.json")) is False)
    os.remove(V.WAHL_FILE)
    zwei = [spiel("A (USA)"), spiel("A (USA)", ordner="/media/usb0/games/PSX")]
    b = [V.beschriftung(x, zwei) for x in zwei]
    check("gleiche Namen: der Ort steht dahinter",
          b[0] != b[1] and "usb0" in b[1] and "fat" in b[0], b)
    check("sonst nur der Name",
          V.beschriftung(spiel("A (USA)"), [spiel("A (USA)"),
                                            spiel("A (Europe)")])
          == "A (USA)")

    # -------------------------------------------------------------------
    print()
    print("Test 4: im Frontend")
    # -------------------------------------------------------------------
    H._zwischenspeicher_leeren()
    f = H.make_frontend(page=1)
    _n, node, _k = f.cats[f.cat_i]
    f.cats[f.cat_i] = (_n, node, "PSX")
    node["items"] = list(LISTE)
    node.pop("_display_items_cache", None)
    f._favorites_set = set()
    items = f._display_items()
    check("ein Eintrag je Titel", [x[0] for x in items] == namen,
          [x[0] for x in items])
    check("die Liste bleibt dasselbe Objekt", f._display_items() is items)
    sb = namen.index("Soul Blade (USA)")
    check("Fassungen zum Eintrag: zwei bei Soul Blade, keine bei Silent "
          "Hill",
          len(f._versionen_zum_eintrag(items[sb])) == 2
          and f._versionen_zum_eintrag(items[2]) is None)
    open(S.VERSIONEN_AUS_FLAG, "w").close()
    H._zwischenspeicher_leeren()
    alle = f._display_items()
    check("Schalter AUS: jede Fassung einzeln, sofort",
          len(alle) == len(LISTE)
          and f._versionen_zum_eintrag(alle[0]) is None)
    os.remove(S.VERSIONEN_AUS_FLAG)
    H._zwischenspeicher_leeren()
    check("wieder AN: gebuendelt",
          [x[0] for x in f._display_items()] == namen)

    # -------------------------------------------------------------------
    print()
    print("Test 5: Version waehlen")
    # -------------------------------------------------------------------
    f.item_i = sb
    f.draw()
    gezeigt = []
    _wahl = f._wizard_choice

    def waehle(index):
        def w(titel, opts, initial=0, **k):
            gezeigt.append((titel, list(opts), initial))
            return index
        return w
    f._vorgemerkte_aktion = None
    f._wizard_choice = waehle(None)
    try:
        r = f.version_waehlen()
    finally:
        f._wizard_choice = _wahl
    check("Abbruch: nichts gemerkt, nichts vorgemerkt",
          r is None and not os.path.exists(V.WAHL_FILE)
          and f._vorgemerkte_aktion is None)
    check("die Auswahl: Titel, beide Fassungen, die jetzige mit * und "
          "vorgewaehlt",
          gezeigt[0][0] == TR.t("version_titel")
          and gezeigt[0][1] == ["* Soul Blade (USA)", "Soul Blade (Europe)"]
          and gezeigt[0][2] == 0, gezeigt)
    f._wizard_choice = waehle(1)
    try:
        r = f.version_waehlen()
    finally:
        f._wizard_choice = _wahl
    items = f._display_items()
    check("gewaehlt: gemerkt, dieselbe Zeile, gestartet ueber 'ok'",
          r is not None and r[0] == "Soul Blade (Europe)"
          and V.wahl_laden() == {"PSX|soul blade": r[2][0]}
          and f.item_i == sb and items[sb][0] == "Soul Blade (Europe)"
          and f._vorgemerkte_aktion == "ok")
    f._vorgemerkte_aktion = None
    check("die vorgemerkte Aktion kommt in der Hauptschleife an",
          "self._vorgemerkte_aktion" in open(fm.__file__,
                                             encoding="utf-8").read())
    os.remove(V.WAHL_FILE)
    f._favorites_set = {"Squaresoft on PlayStation 1998 (Japan)"}
    f._anzeige_geaendert()
    items = f._display_items()
    sq = namen.index("Squaresoft on PlayStation 1998 (USA)")
    check("ein Favorit steht vorn, an derselben Stelle",
          items[sq][0] == "Squaresoft on PlayStation 1998 (Japan)")
    f._favorites_set = set()
    f._anzeige_geaendert()

    # -------------------------------------------------------------------
    print()
    print("Test 6: Position hinter dem Listenende")
    # -------------------------------------------------------------------
    f.item_i = len(LISTE) + 5
    try:
        f._force_full_redraw = True
        f.draw()
        ok = True
    except Exception as e:                               # noqa: BLE001
        ok = repr(e)
    check("kein Absturz, auf den letzten Eintrag",
          ok is True and f.item_i == len(f._display_items()) - 1, ok)

    # -------------------------------------------------------------------
    print()
    print("Test 7: Menue, Texte, Steckbrief, Sicherung")
    # -------------------------------------------------------------------
    gruppen_m = MENU.system_items()["folders"]
    arten = [kk for g in gruppen_m.values()
             if not g.get("suche") for _l, kk, _a in g["items"]]
    check("Schalter direkt vor den mehrteiligen Spielen",
          "versionen" in arten
          and arten.index("versionen") == arten.index("multidisc") - 1)
    for key in ("sys_versionen_an", "sys_versionen_aus",
                "versionen_hinweis_an", "versionen_hinweis_aus",
                "ctx_version", "version_titel", "info_versionen",
                "info_versionen_wert"):
        e = TR.TRANSLATIONS.get(key) or {}
        check("Text %s in beiden Sprachen" % key,
              bool(e.get("de")) and bool(e.get("en"))
              and e["de"].count("%") == e["en"].count("%"))
    f.item_i = sb
    gemalt = []
    _ra = f.inp.read_action
    _text = f.fb.text
    f.inp.read_action = lambda timeout=None: "back"

    def text(x, y, txt, *a, **k):
        gemalt.append(str(txt))
        return _text(x, y, txt, *a, **k)
    f.fb.text = text
    try:
        f.spiel_info_bildschirm()
        ok = True
    except Exception as e:                               # noqa: BLE001
        ok = repr(e)
    finally:
        f.inp.read_action = _ra
        del f.fb.text
    check("der Steckbrief nennt die Versionen",
          ok is True and TR.t("info_versionen_wert", 2) in gemalt
          and TR.t("info_versionen") in " ".join(gemalt), ok)
    check("die Sicherung nimmt die Wahl mit, den Arcade-Bericht nicht",
          "versionen.json" not in SICH.DRAUSSEN
          and "versionen_aus" not in SICH.DRAUSSEN
          and "arcade_pruefung.txt" in SICH.DRAUSSEN)
    check("Ablage im Frontend-Ordner",
          fm.VERSIONEN.WAHL_FILE == V.WAHL_FILE
          and "/media/fat/frontend/versionen.json" in open(
              V.__file__, encoding="utf-8").read())
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
