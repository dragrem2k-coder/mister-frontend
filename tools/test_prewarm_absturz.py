#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueft, dass "Miniaturen vorbereiten" das Frontend nicht mehr
umbringen kann (Build 82).

AUSLOESER (Nutzer-Rueckmeldung):

    "wenn er mit Miniaturen erstellen fertig ist, springt das Frontend
     ins OSD. Wenn ich dann das Frontend_Start.sh Script starte, geht er
     wieder ins Frontend rein, alles gut."

Das Frontend ist dort nicht ins OSD "gesprungen" - es ist ABGESTUERZT.
Der Aufraeum-Block in run() leert bei JEDEM Ende den Bildschirm und
injiziert F12, damit MiSTer sauber sein eigenes Menue zeigt. Von aussen
ist ein Absturz dadurch von einem gewollten Beenden nicht zu
unterscheiden - deshalb sah es nach einem Bedienfehler aus statt nach
einem Fehler.

DIE URSACHE, nachgestellt: ein Eintrag ohne Systemkey (Sonderkategorien
wie System oder Zufalls-Zock haben bewusst syskey=None) fuehrte in
fe/art.py zu

    os.path.join(ART_BASE, None)   ->   TypeError

Ein TypeError ist KEIN OSError - keiner der bestehenden except-Zweige
hat ihn gefangen, er flog bis aus run() heraus.

Ausfuehren:
    python3 tools/test_prewarm_absturz.py
"""
import os
import sys
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import _harness as H                                  # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.art as A                                    # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(label)


# Alle Eintragsformen, die im Frontend tatsaechlich vorkommen - samt der
# schraegen. Genau diese Mischung steht in den Sonderkategorien.
EINTRAEGE = [
    ("Zufalls-Zock - Spiel ziehen", "zufallszock_draw", None),
    ("Reboot", "reboot", None),
    ("Ein Script", "script", "/media/fat/Scripts/x.sh"),
    ("Ein Core", "core", "/media/fat/_Console/NES.rbf"),
    ("Unterordner/", "folder", "Unterordner"),
    ("Spiel", "game", ("/f/a.sfc", ".sfc", "SNES", None, (1, "f", 0))),
    ("Kaputt kurz", "game", ("/f/b.sfc",)),
    ("Kaputt None", "game", None),
    ("Kaputt Text", "game", "keintupel"),
    ("Ohne Arg", "menu"),
    ("Arcade-Spiel", "game", ("/f/c.mra", ".mra", "ARCADE", None, (1, "f", 0))),
    ("Leerer Name", "game", ("", ".sfc", "SNES", None, (1, "f", 0))),
]


def frontend_mit_eintraegen(w=320, h=240, eintraege=None):
    H.set_screen(w, h)
    f = H.make_frontend(page=0)
    items = list(eintraege if eintraege is not None else EINTRAEGE)
    node = {"items": items, "folders": {"sub": {"items": items,
                                                "folders": {}}}}
    # Eine Kategorie MIT und eine OHNE Systemkey - die ohne ist der Fall,
    # der abgestuerzt ist.
    f.cats = [("Mit Systemkey", node, "SNES"),
              ("Ohne Systemkey", node, None)]
    f.page = 0
    f.cat_i = 0
    f.inp.read_action = lambda timeout=None: None      # nie abbrechen
    f.inp.flush = lambda: None
    return f


print("Test 1: der eigentliche Absturz - Eintrag ohne Systemkey")
# Direkt an der Stelle, an der es geknallt hat. Der Test prueft die
# Zusage "liefert None", nicht bloss "stuerzt nicht ab" - eine Funktion,
# die stattdessen einen unbrauchbaren Pfad zurueckgibt, waere genauso
# falsch, nur leiser.
for beschreibung, syskey, name in (
        ("ohne Systemkey", None, "Irgendein Spiel"),
        ("ohne Namen", "SNES", None),
        ("beides fehlt", None, None)):
    try:
        pfad = A.art_path(syskey, name)
        ok, fehler = pfad is None, "lieferte %r" % (pfad,)
    except Exception as e:                             # noqa: BLE001
        ok, fehler = False, "%s: %s" % (type(e).__name__, e)
    check("art_path %s liefert None" % beschreibung, ok, fehler)

print()
print("Test 2: ein Bild ohne Pfad wird ruhig abgelehnt")
# Die andere Haelfte: die acht Aufrufstellen geben den Rueckgabewert
# ungeprueft an ART weiter.
check("ART.get(None) liefert None", A.ART.get(None) is None)
check("ART.get_scaled(None, ...) liefert None",
      A.ART.get_scaled(None, 100, 100) is None)

print()
print("Test 3: der komplette Durchlauf ueberlebt jede Eintragsform")
for w, h, name in ((320, 240, "CRT"), (1920, 1080, "HDMI")):
    f = frontend_mit_eintraegen(w, h)
    try:
        f.run_thumb_prewarm_all()
        ok, fehler = True, ""
    except BaseException:                              # noqa: BLE001
        ok = False
        fehler = traceback.format_exc().strip().splitlines()[-1]
    check("%s: laeuft durch, ohne das Frontend mitzunehmen" % name,
          ok, fehler)

print()
print("Test 4: auch ein unerwarteter Fehler beendet nur den Vorgang")
# Das Sicherheitsnetz selbst. "Miniaturen vorbereiten" ist eine reine
# Bequemlichkeitsfunktion - was darin schiefgeht, darf hoechstens diesen
# einen Vorgang kosten, niemals die laufende Sitzung.
f = frontend_mit_eintraegen()
echt = f.cover_pfad_und_kasten


def kaputt(item, cat_syskey, geo):
    if item[0] == "Spiel":
        raise RuntimeError("absichtlicher Testfehler")
    return echt(item, cat_syskey, geo)


f.cover_pfad_und_kasten = kaputt
try:
    f.run_thumb_prewarm_all()
    ok, fehler = True, ""
except BaseException:                                  # noqa: BLE001
    ok = False
    fehler = traceback.format_exc().strip().splitlines()[-1]
check("ein Fehler mitten im Durchlauf entkommt nicht", ok, fehler)

print()
print("Test 5: doppelte Eintraege werden nur EINMAL gerechnet")
# Nutzer-Rueckmeldung: "wenn ich Miniaturen starte, steht da dann 178
# von 52000, wobei die meisten ROMs kein Artwork besitzen". 52000 war
# die Zahl ALLER Eintraege aller Kategorien - dasselbe Spiel zaehlt dort
# unter Favoriten, Zuletzt gespielt und in jeder Sammlung erneut mit,
# dazu alle Nicht-Spiele.
spiel = ("Spiel", "game", ("/f/a.sfc", ".sfc", "SNES", None, (1, "f", 0)))
f = frontend_mit_eintraegen(eintraege=[spiel] * 25)
gesehen = []
# GEAENDERT (Build 128): der Beobachtungspunkt ist ein anderer.
#
# Bis Build 127 fragte die Schleife je ZIEL einmal thumb_cache_has() -
# hier mitzuschreiben reichte also. Seit Build 128 wird nach COVER
# gruppiert und je Cover einmal prewarm_thumb_mehrfach() mit allen
# seinen Kastengroessen gerufen (ein Lesen, ein Dekodieren statt drei).
# Der alte Haken sah davon nichts mehr und meldete null Spiele - der
# Test war rot, obwohl die Sache in Ordnung war.
#
# Mitgeschrieben wird jetzt an beiden Stellen: die Kategorie-Logos
# laufen weiterhin einzeln ueber thumb_cache_has(), die Spiele ueber
# die Mehrfach-Fassung. Das ist sogar der ehrlichere Punkt - er misst,
# wie oft wirklich GERECHNET wird, nicht wie oft nachgesehen wird.
# UND DER ZWEITE KERN MUSS HIER AUS BLEIBEN.
#
# Das hat dieser Test beim Umbau selbst gefunden: mit laufendem
# Doppelkern ging JEDES ZWEITE Cover an den Arbeitsprozess - und der
# hat seinen eigenen Adressraum, sieht den Haken unten also nicht. Von
# sechs erwarteten Zielen kamen drei an, die Ordnerzeile fehlte
# vollstaendig, und es sah nach einem Fehler im Vorbereiten aus, wo in
# Wirklichkeit nur der Beobachter die Haelfte nicht sehen konnte.
#
# Festgehalten, weil es fuer jeden kuenftigen Test an dieser Stelle
# gilt: was ueber den zweiten Kern laeuft, ist mit einer Attrappe im
# eigenen Prozess nicht zu messen. Hier geht es um die Zusammenfassung
# doppelter Eintraege, nicht um Parallelitaet - also wird der zweite
# Kern abgeschaltet und alles laeuft durch den Haken.
_echt_doppel = fm.Doppelkern


class _KeinZweiterKern(object):
    def start(self):
        return False

    def frei(self):
        return False

    def senden(self, pfad, kaesten):
        return False

    def abholen(self):
        return None

    def beenden(self):
        pass


fm.Doppelkern = _KeinZweiterKern
_echt_has = fm.thumb_cache_has
_echt_mehr = fm.prewarm_thumb_mehrfach


def _haken_mehrfach(pfad, kaesten):
    for _bw, _bh in kaesten:
        gesehen.append((pfad, _bw, _bh))
    return ["treffer"] * len(kaesten)


fm.thumb_cache_has = lambda p, bw, bh: (gesehen.append((p, bw, bh))
                                        or True)
fm.prewarm_thumb_mehrfach = _haken_mehrfach
# Build 483: gerechnet wird nur, wofuer es ein Cover gibt. Die Namen hier
# sind erfunden, also gelten sie als vorhanden.
f.cover_da = lambda pfad: True
try:
    f.run_thumb_prewarm_all()
finally:
    fm.thumb_cache_has = _echt_has
    fm.prewarm_thumb_mehrfach = _echt_mehr
    fm.Doppelkern = _echt_doppel
# Die Kategorie-Logos laufen ueber denselben Aufruf (siehe
# kategorie_logo_auftraege()) - die gehoeren hier nicht dazu.
spiele = [g for g in gesehen if fm.SYSART_BASE not in g[0]]
# 25 Eintraege x 2 Ordner x 2 Kategorien = 100 Vorkommen desselben
# Spiels, die zu EINEM Ziel zusammenfallen. Dazu kommt seit Build 87
# genau ein weiteres Ziel: die ORDNERZEILE "sub/" selbst. Die stand
# vorher in keiner Vorbereitung - _alle_spiel_eintraege() stieg in
# jeden Unterordner ab, nahm aber nur dessen Inhalt mit. Der Ordner
# kommt in beiden Kategorien vor, hat aber nur in der MIT Systemkey
# einen Bildpfad, faellt also ebenfalls auf ein Ziel zusammen.
ordner = [g for g in spiele if "sub" in g[0]]
# GEAENDERT (Build 123): "ein Ziel" heisst jetzt "ein Ziel JE ANSICHT".
#
# Der Schluessel des Zwischenspeichers enthaelt die Kastengroesse, und
# Liste, Raster und Galerie rechnen mit verschiedenen Kaesten - eine
# Miniatur fuer die eine ist fuer die andere nicht da. Seit Build 123
# bereitet der Menuepunkt deshalb alle drei vor (der Nutzer schaltet
# mit F9 um, ohne dass etwas gespeichert wird - wer nur die
# eingestellte Ansicht vorbereitet, laesst ihn genau dort auflaufen).
#
# Worauf es diesem Test ankommt, bleibt unveraendert: aus 100
# Vorkommen desselben Spiels werden nicht 100 Berechnungen, sondern so
# viele, wie es verschiedene KAESTEN gibt. Deshalb wird hier gegen die
# Zahl der Ansichten geprueft und nicht gegen eine feste Zahl - und
# zusaetzlich, dass es wirklich verschiedene Kaesten sind.
# GEAENDERT (Build 125): "je Ansicht eine" stimmt nicht mehr - die
# Galerie fragt ZWEI Groessen an (grosses Cover und die Miniaturen der
# Nachbarleiste, siehe _ansicht_geometrien() in frontend.py). Statt
# einer festen Zahl wird die Erwartung deshalb aus derselben Funktion
# abgeleitet, die auch der Vorbereitungslauf benutzt.
#
# Worauf es diesem Test ankommt, bleibt unveraendert: aus 100
# Vorkommen desselben Spiels werden nicht 100 Berechnungen, sondern so
# viele, wie es verschiedene KAESTEN gibt.
# GEAENDERT (Build 319): die Erwartung kommt jetzt WIRKLICH aus
# derselben Funktion. Bis hierher stand an dieser Stelle eine
# Abschrift der Schleife aus _thumb_prewarm_durchlauf() ("for _a in
# fm.ANSICHTEN ...") - der Absatz darueber hat "aus derselben Funktion
# abgeleitet" versprochen und eine Ebene zu tief angesetzt. Als der
# Coverflow seine drei Groessen bekam, erwartete die Abschrift sieben
# Kaesten, waehrend der Menuepunkt (zu Recht) bei vier blieb.
_erwartet = set()
for _g in f.vorbereitungs_kaesten():
    _erwartet.add((_g[1], _g[2]) if _g[0] == "fest" else None)
_erwartet.discard(None)          # die Liste rechnet je Eintrag, s.u.
_anzahl = len(_erwartet) + 1     # + die Listenansicht
_spiel_ziele = [g for g in spiele if g not in ordner]
check("100 gleiche Eintraege ergeben %d Cover-Pruefungen (je Kasten eine)"
      % _anzahl,
      len(_spiel_ziele) == _anzahl,
      "%d Spiel-Pruefungen (%d Ordner, %d Kategorie-Logos)"
      % (len(_spiel_ziele), len(ordner), len(gesehen) - len(spiele)))
check("und es sind wirklich lauter VERSCHIEDENE Kastengroessen",
      len({(g[1], g[2]) for g in _spiel_ziele}) == _anzahl,
      repr(sorted({(g[1], g[2]) for g in _spiel_ziele})))
check("es ist derselbe Pfad, nur in mehreren Groessen",
      len({g[0] for g in _spiel_ziele}) == 1,
      repr(sorted({g[0] for g in _spiel_ziele})))
check("die Ordnerzeile selbst ist jetzt dabei (Build 87)",
      len(ordner) == _anzahl, "%d Ordner-Pruefungen: %s"
      % (len(ordner), sorted({o[0] for o in ordner})))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  -", f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
