#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Kontextmenue (Build 256).

X am Pad, F1 auf der Tastatur: eine Liste mit dem, was an dieser
Stelle gerade geht. Das Frontend kann all das laengst - nur verteilt
ueber F6, F7, F8, F10, F11, Tab und vier Select-Kombinationen. Wer ein
Pad in der Hand hat und keine Anleitung gelesen hat, findet davon fast
nichts.

WORAN ES SCHEITERN KANN, und darum haengt dieser Test an genau diesen
Punkten:

  1. EINE BESTEHENDE TASTE WIRD UMGEWIDMET. X ist "back_fe" - die
     Aktion, mit der man WAEHREND eines Cores ins Frontend
     zurueckkommt. Wer sie fuer das Menue umbenennt, nimmt dem Nutzer
     den Rueckweg aus dem Spiel. Deshalb bleibt die Aktion, was sie
     ist, und wird nur DORT behandelt, wo sie bisher ins Leere lief.
  2. F1 BRICHT DEN AUSSTIEG AUS DEM SPIEL. F1 steigt im Spiel sofort
     aus - aber ueber rohe HID-Auswertung, nicht ueber die KEYMAP.
     Wer das verwechselt, baut einen Fehler, den man erst im Spiel
     merkt.
  3. DAS MENUE MACHT DIE ARBEIT SELBST. Dann gaebe es zwei Wege zum
     selben Ziel (Favorit setzen, Ansicht wechseln, suchen), und
     einer davon wuerde eines Tages nicht mitgepflegt. Es liefert
     stattdessen den NAMEN einer vorhandenen Aktion zurueck.
  4. ES ZEIGT EINTRAEGE, DIE NICHT PASSEN. "Als Favorit merken" bei
     einem Ordner ist eine Enttaeuschung pro Zeile.
  5. AUSBLENDEN LEGT EINE ZWEITE WAHRHEIT AN. Fuer Kategorien gibt es
     seit Build 250 die Hauptseite - eine zweite Datei fuer dieselbe
     Frage laeuft frueher oder spaeter auseinander.

Ausfuehren:
    python3 tools/test_kontextmenue.py
"""
import io
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_REPO, "frontend"))

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(label)


_FE = io.open(os.path.join(_REPO, "frontend", "frontend.py"),
              encoding="utf-8").read()
_IN = io.open(os.path.join(_REPO, "frontend", "fe", "input.py"),
              encoding="utf-8").read()

# ---------------------------------------------------------------------------
print("Test 1: die Taste - und was sie NICHT kaputtmacht")
# ---------------------------------------------------------------------------
import fe.input as INP                                     # noqa: E402

check("X bleibt 'back_fe'", INP.KEYMAP.get(INP.BTN_X) == "back_fe",
      "das ist der Rueckweg aus einem laufenden Core - wer ihn fuer "
      "das Menue umwidmet, nimmt ihn dem Nutzer weg")
check("F1 loest dieselbe Aktion aus",
      INP.KEYMAP.get(INP.KEY_F1) == "back_fe",
      "eine Regel fuer Pad und Tastatur: im Spiel zurueck ins "
      "Frontend, im Frontend das Menue")
check("und F1 hat den richtigen Code", INP.KEY_F1 == 59, str(INP.KEY_F1))

# DER AUSSTIEG AUS DEM SPIEL laeuft NICHT ueber die KEYMAP. Das ist
# der Grund, warum ein Eintrag dort gefahrlos ist - und genau das
# muss wahr bleiben.
_wge = _IN.split("def wait_game_exit")[1]
check("der Ausstieg per F1 im Spiel liest rohe HID-Berichte",
      "_hid_report_has_f1_key" in _wge,
      "nicht die KEYMAP - sonst haette der neue Eintrag ihn veraendert")
check("und fragt die KEYMAP dort nicht",
      "KEYMAP" not in _wge.split("_hid_report_has_f1_key")[0][-3000:],
      "sonst waere der Eintrag oben gefaehrlich")

# ---------------------------------------------------------------------------
print()
print("Test 2: die Hauptschleife behandelt die Aktion")
# ---------------------------------------------------------------------------
check("'back_fe' wird in der Hauptschleife behandelt",
      'elif act == "back_fe":' in _FE,
      "bisher kam die Aktion an und niemand tat etwas damit")
_zweig = _FE.split('elif act == "back_fe":')[1].split("elif act ==")[0]
check("und ruft das Kontextmenue", "self.kontextmenue()" in _zweig)
check("Abbruch zeichnet neu statt stehenzubleiben",
      "if gewaehlt is None:" in _zweig and "self.draw()" in _zweig)
check("eine Auswahl wird VORGEMERKT statt selbst ausgefuehrt",
      "_vorgemerkte_aktion" in _zweig,
      "sonst gaebe es zwei Wege zum selben Ziel")
check("next_action() bedient die Vormerkung vor der Tastatur",
      "_vorgemerkte_aktion"
      in _FE.split("def next_action(self):")[1].split("while True:")[0],
      "sonst kaeme sie nie an")

# ---------------------------------------------------------------------------
print()
print("Test 3: der Inhalt richtet sich nach dem, was markiert ist")
# ---------------------------------------------------------------------------
import fe.translations as TR                               # noqa: E402

_quelle = _FE[_FE.index("    def kontextmenue(self):"):]
_quelle = _quelle[:_quelle.index("\n    def ", 10)]
_quelle = "\n".join(z[4:] if z.startswith("    ") else z
                    for z in _quelle.split("\n"))
# Build 346: der Punkt "Bewerten..." haengt am Hauptschalter der
# Wertungen - hier als Attrappe, die Vorgabe ist AUS.
_WT_AN = [False]


class _WT(object):
    an = staticmethod(lambda: _WT_AN[0])
    bewertbar = staticmethod(
        lambda kind, arg: kind == "game" or (
            kind == "core" and str(arg).lower().endswith(".mra")))
    # Build 359: dieselbe Regel wie fe/wertungen.ist_automat().
    ist_automat = staticmethod(
        lambda kind, arg: kind == "core" and isinstance(arg, str)
        and arg.lower().endswith(".mra"))


_KB_AN = [False]


class _KB(object):
    an = staticmethod(lambda: _KB_AN[0])


_um = {"t": TR.t, "WT": _WT, "KB": _KB}
exec(compile(_quelle, "<kontextmenue>", "exec"), _um)


class Attrappe(object):
    kontextmenue = _um["kontextmenue"]

    def __init__(self, page, items, fav=(), done=(), anleitung=None,
                 fassungen=()):
        # Build 263: der Anleitungs-Punkt haengt daran, ob es fuer
        # diesen Eintrag WIRKLICH eine Datei gibt (und einen
        # Betrachter dafuer) - hier als fertige Antwort hereingereicht.
        self.anleitung = anleitung
        # Build 310: die Core-Wahl je Spiel haengt genauso daran, ob
        # es WIRKLICH etwas zu waehlen gibt - liegt nur eine Fassung
        # auf der Karte, soll der Punkt gar nicht erscheinen. Auch
        # hier als fertige Antwort hereingereicht.
        self.fassungen = list(fassungen)
        self.page = page
        self._items = list(items)
        self.item_i = 0
        self._favorites_set = set(fav)
        self._completed_set = set(done)
        self.gezeigt = None
        self._force_full_redraw = False

    def _display_items(self):
        return self._items

    def _ist_favorit(self, item):
        # Build 488: die Regel selbst prueft test_favorit_arcade_488.py
        return item[0] in self._favorites_set

    def _anleitung_zum_eintrag(self, _item):
        return self.anleitung

    def _core_fassungen_zum_eintrag(self, _item):
        return self.fassungen

    def _versionen_zum_eintrag(self, _item):
        # Build 360: Fassungen eines Titels - hier als fertige Antwort.
        return getattr(self, "versionen", None)

    def _rom_loeschbar(self, _item):
        # Build 451: nur mit eingeschaltetem Schalter - fertige Antwort.
        return getattr(self, "loeschbar", False)

    def _erklaerung_zum_eintrag(self, _item):
        # Build 369: die Erklaerung im Systemmenue - fertige Antwort.
        return getattr(self, "erklaerung", None)

    def _eigen_moeglich(self, _eintrag):
        # Build 469: eigene Einstellungen - siehe test_eigen_469.py
        return False

    def _erfolge_moeglich(self, _eintrag):
        # Build 494: RA-Erfolge - die Regel prueft test_erfolge_494.py
        return getattr(self, "erfolge", False)

    def _stelle_von(self, _eintrag):
        # Build 470: gemerkte Stelle - siehe test_stelle_470.py
        return None

    def _town_bot(self):
        # Build 405: Town-Fenster nur mit Town-Bot (fertige Antwort)
        return getattr(self, "town_bot", False)

    def _aehnlich_moeglich(self, eintrag):
        # Build 412: aehnliche Spiele - fertige Antwort (Vorgabe: nein)
        return bool(getattr(self, "aehnlich", False)) and bool(eintrag) \
            and eintrag[1] == "game"

    def _town_spiel_von(self, _eintrag):
        # Build 411: Town-Meinungen - fertige Antwort (Vorgabe: keine)
        return getattr(self, "town_spiel", None)

    def _town_an(self, schalter):
        # Build 399: Dragend Town - fertige Antwort (Vorgabe: aus).
        return getattr(self, "town", False) and schalter == "netplay"

    def _wizard_choice(self, titel, optionen, **kw):
        self.gezeigt = list(optionen)
        return None          # Abbruch - uns interessiert nur die Liste


SPIEL = ("Super Mario World", "game", None)
ORDNER = ("Hacks/", "folder", "Hacks")
VIER = ["_Computer/NeXT_20260914_moves_fc",
        "_Computer/NeXT_20260912_recording_adc_fix",
        "_Computer/NeXT_20260911_scsi_dma_csr_fix",
        "_Computer/NeXT_20260908"]

a = Attrappe(1, [SPIEL])
a.kontextmenue()
check("bei einem Spiel steht 'Als Favorit merken' drin",
      TR.t("ctx_fav_an") in a.gezeigt, str(a.gezeigt))
check("Wertungen AUS (Vorgabe): kein 'Bewerten...'",
      TR.t("ctx_bewerten") not in a.gezeigt, str(a.gezeigt))
_WT_AN[0] = True
a_e = Attrappe(1, [SPIEL], anleitung="x.pdf")
a_e.erfolge = True
a_e.kontextmenue()
check("Build 494: 'Erfolge' nur, wenn RA das Spiel kennt, nach der Anleitung",
      TR.t("ctx_erfolge") not in a.gezeigt
      and a_e.gezeigt.index(TR.t("ctx_erfolge")) == 2, str(a_e.gezeigt[:4]))
a_w = Attrappe(1, [SPIEL])
a_w.kontextmenue()
a_o = Attrappe(1, [ORDNER])
a_o.kontextmenue()
a_m = Attrappe(1, [("Pac-Man", "core", "/media/fat/_Arcade/Pac-Man.mra")])
a_m.kontextmenue()
check("Wertungen AN: 'Bewerten...' bei Spiel und Arcade, nicht beim Ordner",
      TR.t("ctx_bewerten") in a_w.gezeigt
      and TR.t("ctx_bewerten") in a_m.gezeigt
      and TR.t("ctx_bewerten") not in a_o.gezeigt)
# Build 412: "Aehnliche Spiele" nur bei einem Spiel mit Spieledaten
a_ae = Attrappe(1, [SPIEL])
a_ae.aehnlich = True
a_ae.kontextmenue()
a_aeo = Attrappe(1, [ORDNER])
a_aeo.aehnlich = True
a_aeo.kontextmenue()
check("Aehnliche Spiele nur bei Spiel mit Daten",
      TR.t("ctx_aehnlich") in a_ae.gezeigt
      and TR.t("ctx_aehnlich") not in a_aeo.gezeigt
      and TR.t("ctx_aehnlich") not in a.gezeigt, str(a_ae.gezeigt))
# Build 411: "Town-Meinungen" nur, wenn andere das Spiel bewertet haben
a_tm = Attrappe(1, [SPIEL])
a_tm.town_spiel = {"titel": "x", "system": "y", "w": []}
a_tm.kontextmenue()
check("Town-Meinungen nur mit fremden Wertungen, direkt nach 'Bewerten'",
      TR.t("ctx_town_meinungen") in a_tm.gezeigt
      and a_tm.gezeigt.index(TR.t("ctx_town_meinungen"))
      == a_tm.gezeigt.index(TR.t("ctx_bewerten")) + 1
      and TR.t("ctx_town_meinungen") not in a_w.gezeigt, str(a_tm.gezeigt))
_WT_AN[0] = False
# Build 399: "Mitspieler suchen (Discord)" nur bei einem Spiel und nur,
# wenn Dragend Town eingerichtet und die Netplay-Suche an ist.
a_t = Attrappe(1, [SPIEL])
a_t.town = True
a_t.kontextmenue()
a_to = Attrappe(1, [ORDNER])
a_to.town = True
a_to.kontextmenue()
check("Town: 'Mitspieler suchen' nur bei Spiel und Netplay-Suche AN",
      TR.t("ctx_town_netplay") in a_t.gezeigt
      and TR.t("ctx_town_netplay") not in a.gezeigt
      and TR.t("ctx_town_netplay") not in a_to.gezeigt)
# Build 405: "Dragend Town" nur mit Town-Bot - dann auf beiden Seiten
a_tb = Attrappe(1, [SPIEL])
a_tb.town_bot = True
a_tb.kontextmenue()
a_tb0 = Attrappe(0, [])
a_tb0.town_bot = True
a_tb0.kontextmenue()
check("Town-Fenster: nur mit Bot, auf Liste und Hauptseite",
      TR.t("ctx_town_fenster") in a_tb.gezeigt
      and TR.t("ctx_town_fenster") in a_tb0.gezeigt
      and TR.t("ctx_town_fenster") not in a.gezeigt)
# Build 359: die Arcade-Pruefung - unabhaengig von Wertungen und Kultboy,
# nur bei einem .mra-Eintrag.
a_m2 = Attrappe(1, [("Pac-Man", "core", "/media/fat/_Arcade/Pac-Man.mra")])
a_m2.kontextmenue()
check("'Arcade-Spiel pruefen' nur beim Arcade-Spiel, auch bei Wertungen AUS",
      TR.t("ctx_arcade_pruefen") in a_m2.gezeigt
      and TR.t("ctx_arcade_pruefen") not in a.gezeigt
      and TR.t("ctx_arcade_pruefen") not in a_o.gezeigt)
# Build 360: "Version waehlen" nur, wenn es mehrere Fassungen gibt -
# mit ihrer Zahl.
a_v = Attrappe(1, [SPIEL])
a_v.versionen = [SPIEL, SPIEL, SPIEL]
a_v.kontextmenue()
_vers = TR.t("ctx_version", 3)
check("'Version waehlen (3)' nur bei mehreren Fassungen",
      _vers in a_v.gezeigt
      and not any(x.startswith(_vers[:8]) for x in a.gezeigt),
      str((a_v.gezeigt, a.gezeigt)))
check("Kultboy AUS (Vorgabe): kein 'Heft-Tests'",
      TR.t("ctx_kultboy") not in a_w.gezeigt)
_KB_AN[0] = _WT_AN[0] = True
a_k = Attrappe(1, [SPIEL])
a_k.kontextmenue()
a_ko = Attrappe(1, [ORDNER])
a_ko.kontextmenue()
check("Kultboy AN: 'Heft-Tests' bei einem Spiel, nicht beim Ordner",
      TR.t("ctx_kultboy") in a_k.gezeigt
      and TR.t("ctx_kultboy") not in a_ko.gezeigt)
_KB_AN[0] = _WT_AN[0] = False
# BUILD 369: "Was macht das?" - nur, wenn es zum markierten Punkt eine
# Erklaerung gibt, und dann ganz oben.
a_e = Attrappe(1, [("Speicherplatz", "speicherplatz", None)])
a_e.erklaerung = ("Speicherplatz", ["..."])
a_e.kontextmenue()
check("mit Erklaerung: 'Was macht das?' steht ganz oben",
      a_e.gezeigt and a_e.gezeigt[0] == TR.t("ctx_erklaerung"),
      str(a_e.gezeigt))
check("ohne Erklaerung (ein Spiel): kein 'Was macht das?'",
      TR.t("ctx_erklaerung") not in a.gezeigt)
# BUILD 310: die Core-Wahl je Spiel, und sie folgt derselben Regel wie
# die Anleitung darueber - ein Punkt, der einen leeren Bildschirm
# oeffnet, ist einer zu viel.
check("ohne mehrere Fassungen steht die Core-Wahl NICHT drin",
      TR.t("ctx_core_spiel") not in a.gezeigt, str(a.gezeigt))
a_core = Attrappe(1, [SPIEL], fassungen=VIER)
a_core.kontextmenue()
check("mit vier Fassungen steht sie drin",
      TR.t("ctx_core_spiel") in a_core.gezeigt, str(a_core.gezeigt))
check("und zwar VOR dem Favoriten",
      (TR.t("ctx_core_spiel") in a_core.gezeigt
       and TR.t("ctx_fav_an") in a_core.gezeigt
       and a_core.gezeigt.index(TR.t("ctx_core_spiel"))
       < a_core.gezeigt.index(TR.t("ctx_fav_an"))),
      "die seltene, bewusste Entscheidung gehoert nach oben, nicht "
      "unter die taeglichen Schalter")
o_core = Attrappe(1, [ORDNER], fassungen=VIER)
o_core.kontextmenue()
check("bei einem Ordner steht sie nicht drin",
      TR.t("ctx_core_spiel") not in o_core.gezeigt,
      str(o_core.gezeigt))
check("und 'Als durchgespielt merken'",
      TR.t("ctx_done_an") in a.gezeigt)

check("ohne Anleitung steht KEIN Anleitungs-Punkt drin",
      TR.t("ctx_anleitung") not in a.gezeigt,
      "ein Punkt, der bei neun von zehn Spielen nichts tut, ist "
      "schlimmer als keiner")

a_anl = Attrappe(1, [SPIEL], anleitung="/media/fat/docs/SNES/x.pdf")
a_anl.kontextmenue()
check("gibt es eine, steht sie drin",
      TR.t("ctx_anleitung") in a_anl.gezeigt, str(a_anl.gezeigt))
# BUILD 311: GANZ OBEN STEHT JETZT DER STECKBRIEF, und die Anleitung
# direkt darunter. Die Zusage dieser Zeile war nie "die Anleitung ist
# die erste Zeile", sondern "sie steht VOR den taeglichen Schaltern" -
# ein Punkt, der bei neun von zehn Spielen fehlt, soll oben auffallen,
# wenn es ihn gibt. Geprueft wird deshalb die Reihenfolge und nicht
# der Platz eins.
check("sie steht direkt unter dem Steckbrief",
      a_anl.gezeigt.index(TR.t("ctx_anleitung"))
      == a_anl.gezeigt.index(TR.t("ctx_spiel_info")) + 1,
      str(a_anl.gezeigt[:3]))
check("und vor dem Favoriten",
      a_anl.gezeigt.index(TR.t("ctx_anleitung"))
      < a_anl.gezeigt.index(TR.t("ctx_fav_an")),
      str(a_anl.gezeigt[:4]))
check("der Steckbrief ist der erste Punkt",
      a_anl.gezeigt[0] == TR.t("ctx_spiel_info"),
      str(a_anl.gezeigt[:2]))
o_anl = Attrappe(1, [ORDNER], anleitung="/media/fat/docs/SNES/x.pdf")
o_anl.kontextmenue()
check("bei einem ORDNER gibt es sie nie",
      TR.t("ctx_anleitung") not in o_anl.gezeigt,
      "der Punkt haengt am kind == 'game', nicht nur an der Datei - "
      "%s" % o_anl.gezeigt)

b = Attrappe(1, [SPIEL], fav={"Super Mario World"},
             done={"Super Mario World"})
b.kontextmenue()
check("ist es schon Favorit, steht dort 'entfernen'",
      TR.t("ctx_fav_aus") in b.gezeigt, str(b.gezeigt))
check("dasselbe bei durchgespielt",
      TR.t("ctx_done_aus") in b.gezeigt)

c = Attrappe(1, [ORDNER])
c.kontextmenue()
check("bei einem ORDNER steht kein Favoriten-Eintrag",
      TR.t("ctx_fav_an") not in c.gezeigt
      and TR.t("ctx_fav_aus") not in c.gezeigt,
      "ein Ordner kann kein Favorit sein - die Zeile waere eine "
      "Enttaeuschung")
check("und kein 'durchgespielt'",
      TR.t("ctx_done_an") not in c.gezeigt)
check("ausblenden geht trotzdem", TR.t("ctx_verstecken") in c.gezeigt)

d = Attrappe(0, [])
d.kontextmenue()
check("auf der Hauptseite steht 'Kategorie ausblenden'",
      TR.t("ctx_hauptseite") in d.gezeigt, str(d.gezeigt))
check("und dort KEIN Filter und keine Suche",
      TR.t("ctx_filter") not in d.gezeigt
      and TR.t("ctx_suche") not in d.gezeigt,
      "beides gibt es auf der Hauptseite nicht")

e = Attrappe(1, [SPIEL])
e.kontextmenue()
check("ohne Favoriten fehlt 'Zufaelliger Favorit'",
      TR.t("ctx_zufall_fav") not in e.gezeigt, str(e.gezeigt))
check("mit Favoriten ist er da", TR.t("ctx_zufall_fav") in b.gezeigt)

check("nach dem Menue wird ein voller Neuaufbau angefordert",
      a._force_full_redraw is True,
      "das Menue zeichnet sein eigenes Bild - ohne das bleiben Reste "
      "stehen")

# ---------------------------------------------------------------------------
print()
print("Test 4: die Auswahl sind NAMEN vorhandener Aktionen")
# ---------------------------------------------------------------------------
# Jeder zurueckgegebene Name muss entweder in der Hauptschleife
# behandelt werden oder einer der drei Sonderfaelle sein, die das
# Menue selbst erledigt.
import re                                                  # noqa: E402

namen = set(re.findall(r'"([a-z_]+)"\)\)\n', ""))   # Platzhalter
namen = set(re.findall(r'eintraege\.append\(\s*\([^,]+,\s*"([a-z_]+)"\)',
                       _quelle))
namen |= set(re.findall(r'"([a-z_]+)"\)\)', _quelle))
namen = {n for n in namen if not n.startswith("ctx_")}
EIGENE = {"rom_loeschen", "verstecken", "buchstabe", "zufall_fav", "anleitung",
          "core_spiel", "spiel_info", "bewerten", "kultboy",
          "arcade_pruefen", "version_waehlen", "erklaerung",
          "town_netplay", "town_fenster", "town_meinungen", "aehnlich",
          "eigen", "stelle_weg"}
# "stelle_weg" (Build 470): die gemerkte Stelle loeschen, nur hier.
# "eigen" (Build 469): eigene Tasten und Einstellungen, nur hier.
# "aehnlich" (Build 412): aehnliche Spiele, nur hier.
# "town_meinungen" (Build 411): der Meinungskasten der Town, nur hier.
# "town_fenster" (Build 405): das Town-Fenster, nur hier.
# "rom_loeschen" (Build 451): Spiel loeschen, nur hier.
# "town_netplay" (Build 399): "Mitspieler suchen (Discord)", nur hier.
# "erklaerung" (Build 369): "Was macht das?" im Systemmenue, nur hier.
# "version_waehlen" (Build 360): die Fassungen eines Titels, nur hier.
# "arcade_pruefen" (Build 359): die Arcade-Pruefung eines Spiels, nur hier.
# "kultboy" (Build 350): die Heft-Tests, ebenfalls nur hier.
# "bewerten" (Build 346): der Wertungskasten, ebenfalls nur hier.
# "core_spiel" (Build 310) und "spiel_info" (Build 311) stehen aus
# demselben Grund hier wie "anleitung": es gibt keine freie Taste
# mehr, beide leben ausschliesslich im Kontextmenue und haben dort
# ihren eigenen Zweig.
# "anleitung" (Build 263) steht hier und nicht oben, weil es KEINE
# Tastenaktion ist: es gibt keine freie F-Taste mehr, der Punkt
# lebt ausschliesslich im Kontextmenue und hat dort seinen
# eigenen Zweig.
# BEIDE FORMEN ZAEHLEN. Der erste Entwurf suchte nur nach
# 'act == "..."' und war bei "search" rot - das wird ueber
# 'act in ("search", "search_pad")' behandelt. Eine Pruefung, die an
# EINER Schreibweise haengt, prueft die Schreibweise und nicht die
# Zusage; derselbe Fehler wie schon dreimal in dieser Reihe.
behandelt = set(re.findall(r'act == "([a-z_]+)"', _FE))
behandelt |= set(re.findall(r'act in \(([^)]*)\)', _FE)
               and re.findall(r'"([a-z_]+)"',
                              " ".join(re.findall(r'act in \(([^)]*)\)',
                                                  _FE))) or [])
for n in sorted(namen - EIGENE):
    check("'%s' wird in der Hauptschleife behandelt" % n,
          n in behandelt, "sonst passiert beim Auswaehlen nichts")
# Der Zweig reicht bis zur naechsten Aktion der Hauptschleife - nicht
# eine feste Zeichenzahl (die reichte bis Build 359, mit jedem neuen
# Punkt rutschte der letzte aus dem Fenster).
_zweig = _FE.split('elif act == "back_fe":')[1]
_zweig = _zweig[:_zweig.index('\n                elif act == "')]
for n in sorted(EIGENE):
    check("'%s' hat einen eigenen Zweig" % n, ('"%s"' % n) in _zweig)

# ---------------------------------------------------------------------------
print()
print("Test 5: ausblenden legt KEINE zweite Wahrheit an")
# ---------------------------------------------------------------------------
_v = _FE[_FE.index("    def _kontext_verstecken(self):"):]
_v = _v[:_v.index("\n    def ", 10)]
check("auf der Hauptseite schreibt es in fe/hauptseite.py",
      "HS.speichern(" in _v and "HS.laden()" in _v,
      "dort gibt es die Sichtbarkeit seit Build 250 - eine zweite "
      "Datei fuer dieselbe Frage laeuft auseinander")
check("und benutzt deren Kuerzel statt eigener",
      "HS.schluessel(" in _v)
check("'System' bleibt auch hier",
      "HS.SYSTEM" in _v,
      "fe/hauptseite.py wirft es beim Speichern ohnehin heraus - eine "
      "Meldung ist ehrlicher als stilles Nichtstun")
check("in der Liste schreibt es in fe/versteckt.py",
      "VERSTECKT.umschalten(" in _v)
check("fuer Ordner zaehlt der Ordnername, nicht die Beschriftung",
      'arg if kind == "folder" else label' in _v,
      "sonst haette derselbe Ordner zwei Kennungen")
check("der Index wird hinterher begrenzt",
      "self.item_i = min(" in _v,
      "die Liste ist nach dem Ausblenden kuerzer - ohne das steht der "
      "Cursor hinter ihrem Ende")

# ---------------------------------------------------------------------------
print()
print("Test 6: der Zufallsfavorit benutzt denselben Startweg")
# ---------------------------------------------------------------------------
# GEPRUEFT WIRD DER ZWEIG, NICHT DIE GESAMTZAHL. Der erste
# Entwurf verlangte, dass write_mgl() genau einmal vorkommt - das
# ist falsch, es gibt den Zufallsstart UND den normalen Spielstart.
# Richtig ist: im Kontextmenue-Zweig selbst wird nichts gestartet.
_kz = _FE.split('elif act == "back_fe":')[1].split("elif act ==")[0]
# OHNE DIE KOMMENTARE. Im Zweig steht ein Kommentar, der erklaert,
# warum dort NICHT gestartet wird - und in dem kommt 'write_mgl()'
# vor. Der erste Entwurf stolperte genau darueber und meldete einen
# Fehler, der keiner war. Derselbe Fall wie in test_zaparoo.py, wo
# die Pruefung am eigenen Docstring haengenblieb: eine Pruefung muss
# am CODE haengen, nicht am Text daneben.
_kz = "\n".join(z for z in _kz.split("\n")
                if not z.strip().startswith("#"))
check("der Kontextmenue-Zweig startet selbst kein Spiel",
      "write_mgl(" not in _kz and "run_core(" not in _kz,
      "der Start haengt an der RA-Core-Frage, CORES.aufloesen(), "
      "record_recent() und write_mgl() - das ein zweites Mal "
      "hinzuschreiben hiesse, es ein zweites Mal pflegen zu muessen")
_rnd = _FE.split('elif act == "random":')[1][:3000]
check("die Auswahl wird gefiltert", "_favorites_set" in _rnd)
check("und eine leere Auswahl startet NICHTS",
      "ctx_zufall_fav_leer" in _rnd,
      "sonst startet 'zufaelliger Favorit' heimlich irgendein Spiel")
check("die Markierung wird gleich wieder zurueckgesetzt",
      "self._zufall_nur_favoriten = False" in _rnd,
      "sonst gilt sie auch beim naechsten F11")

# ---------------------------------------------------------------------------
print()
print("Test 7: der Buchstabensprung zeigt nur, was vorkommt")
# ---------------------------------------------------------------------------
_b = _FE[_FE.index("    def buchstaben_springen(self):"):]
_b = _b[:_b.index("\n    def ", 10)]
check("die Buchstaben kommen aus den echten Namen",
      "for n in namen:" in _b,
      "ein volles A-Z zwingt zum Vorbeifahren an leeren Zeilen")
check("alles Nicht-Buchstabe wird zu '#' zusammengefasst",
      '"#"' in _b and "isalpha()" in _b)
check("und '#' wird getrennt behandelt",
      'ziel == "#"' in _b,
      "jump_to_letter() kennt kein '#'")

# Alle neuen Texte gibt es in beiden Sprachen.
for sch in sorted(set(re.findall(r't\("(ctx_[a-z_]+)"', _FE))):
    eintrag = TR.TRANSLATIONS.get(sch)
    check("Text '%s' gibt es in beiden Sprachen" % sch,
          bool(eintrag and eintrag.get("de") and eintrag.get("en")),
          str(eintrag))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  -", x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
