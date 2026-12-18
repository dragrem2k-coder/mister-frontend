#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Durchsicht Build 423: ganz oder gar nicht schreiben, Faeden geben die
GIL ab, Spielstaende auch auf USB.

NUTZER: "Das ganze Frontend nochmal nach Fehlern oder Verbesserungen
abgehen."

GEPRUEFT WIRD:
  1. fe/atomar.py: ohne Fehler steht der neue Inhalt da; scheitert das
     Schreiben (volle Karte) oder das Ersetzen, bleibt die alte Datei
     Byte fuer Byte und keine .tmp liegt herum; der Fehler geht weiter.
  2. Alle Einstellungs- und Nutzerdaten-Dateien gehen darueber (Spielzeit,
     Tagebuch, Favoriten, Zuletzt gespielt, Erfolge, Geheimnisse,
     Lautstaerke, Sprache, Zeitzone, Ansichten, Schrift, Hintergrund,
     Maske, Ziehung Spannung, Attract-Verzoegerung, Theme, Tastenbelegung
     ...); kein schlichtes open(..., "w") mehr darauf. Funktional: eine
     volle Karte beim Speichern der Spielzeit, der Favoriten und der
     Ziehung Spannung laesst die alten Werte stehen.
  3. Die Sicherung von MiSTer.ini: scheitert sie, liegt keine leere
     Sicherung da (die galt sonst fuer immer als vorhanden); MiSTer.ini
     selbst bleibt unberuehrt.
  4. Cover von mister_boxart: kein halbes Cover, keine .tmp.
  5. titel_zaehlen() ruft alle 256 Eintraege die Atempause; der Faden im
     Frontend gibt sie mit.
  6. Verwaltung: die Spielelisten (spiele, Arcade) geben alle 64 Spiele
     die GIL ab.
  7. Attract-Modus: Spielstaende auf der Karte UND auf USB geschuetzt.

Ausfuehren:
    python3 tools/test_robust_423.py
"""
import builtins
import json
import os
import re
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402

fm = H.fm
import fe.atomar as ATOMAR                               # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="robust423_")


class VolleKarte(object):
    """Ersatz fuer open() in fe/atomar: schreibt die Haelfte und meldet
    dann 'Kein Platz' - wie eine volle SD-Karte."""

    def __init__(self, nur=None):
        self.nur = nur
        self.echt = builtins.open

    def __call__(self, pfad, modus="r", *a, **k):
        f = self.echt(pfad, modus, *a, **k)
        if "w" not in modus or (self.nur and self.nur not in pfad):
            return f
        echt_write = f.write

        def write(daten):
            echt_write(daten[:max(1, len(daten) // 2)])
            raise OSError(28, "No space left on device")
        f.write = write
        return f


def volle_karte(nur=None):
    ATOMAR.open = VolleKarte(nur)


def karte_frei():
    try:
        del ATOMAR.open
    except AttributeError:
        pass


def tmp_reste(ordner):
    return [f for f in os.listdir(ordner) if ".tmp" in f]


# ---------------------------------------------------------------------
print("Test 1: fe/atomar.py")
# ---------------------------------------------------------------------
p = os.path.join(TMP, "a", "wert")
ATOMAR.text(p, "alt")
check("schreibt (und legt den Ordner an)", open(p).read() == "alt")
volle_karte()
try:
    ATOMAR.text(p, "neu" * 1000)
    fehler = None
except OSError as e:
    fehler = e
finally:
    karte_frei()
check("volle Karte: alte Datei bleibt, keine .tmp, Fehler geht weiter",
      open(p).read() == "alt" and tmp_reste(os.path.dirname(p)) == []
      and fehler is not None and fehler.errno == 28)
try:
    with ATOMAR.datei(p) as f:
        f.write("halb")
        raise ValueError("im Block")
except ValueError:
    pass
check("Fehler im Block: alt bleibt, keine .tmp",
      open(p).read() == "alt" and tmp_reste(os.path.dirname(p)) == [])
_rep = ATOMAR.os.replace
ATOMAR.os.replace = lambda a, b: (_ for _ in ()).throw(OSError(5, "EIO"))
try:
    ATOMAR.text(p, "neu")
except OSError:
    pass
finally:
    ATOMAR.os.replace = _rep
check("Ersetzen scheitert: alt bleibt, keine .tmp",
      open(p).read() == "alt" and tmp_reste(os.path.dirname(p)) == [])
with ATOMAR.datei(p, "wb") as f:
    f.write(b"\x00\x01")
check("binaer", open(p, "rb").read() == b"\x00\x01")
try:
    ATOMAR.datei(p, "r")
    lesen_abgelehnt = False
except ValueError:
    lesen_abgelehnt = True
check("nur zum Schreiben", lesen_abgelehnt)

# ---------------------------------------------------------------------
print()
print("Test 2: Einstellungen und Nutzerdaten")
# ---------------------------------------------------------------------
FE = os.path.join(os.path.dirname(H.FRONTEND_PY), "fe")
DATEN = {
    "settings.py": ["ATTRACT_DELAY_FILE", "OVERSCAN_FILE",
                    "ZIEHUNG_SPANNUNG_FILE", "GALERIE_STIL_FILE",
                    "HAUPT_STIL_FILE", "ANSICHT_FILE", "ANSICHT_HAUPT_FILE",
                    "SCHRIFT_FILE", "HINTERGRUND_FILE",
                    "HINTERGRUND_DIM_FILE", "MASKE_FILE",
                    "SCROLL_TEMPO_FILE", "WEIHNACHTEN_FILE"],
    "achievements.py": ["HIDDEN_UNLOCKED_FILE", "ACHIEVEMENTS_SEEN_FILE",
                        "SECRETS_FILE"],
    "audio.py": ["VOLUME_FILE", "MUSIC_ENABLED_FILE", "MUSIC_SOURCE_FILE"],
    "game_state.py": ["COMPLETED_FILE", "RECENT_FILE", "FAVORITES_FILE",
                      "LAST_CORE_CHOICE_FILE"],
    "masken.py": ["MODUS_FILE"],
    "playtime.py": ["PLAYTIME_FILE", "FIRST_PLAYED_FILE",
                    "PLAYTIME_YEARLY_FILE", "DIARY_FILE"],
    "retroachievements.py": ["RA_ACHIEVEMENTS_CACHE_FILE"],
    "scan.py": ["NETWORK_WAIT_FILE", "ARCADE_TREE_CACHE"],
    "timekeeping.py": ["TIMEZONE_OFFSET_FILE"],
    "translations.py": ["LANGUAGE_FILE"],
    "update_check.py": ["UPDATE_CHECK_STATE_FILE"],
    "wertungen.py": ["FRAGEN_AB_FILE"],
}
offen = []
for datei, namen in DATEN.items():
    q = open(os.path.join(FE, datei), encoding="utf-8").read()
    for n in namen:
        if re.search(r"open\(%s, *\"wb?\"" % n, q) or \
                not re.search(r"ATOMAR\.datei\(%s\b" % n, q):
            offen.append("%s:%s" % (datei, n))
    for fn in ("_save_json_dict",):
        if fn in q and not re.search(r"ATOMAR\.datei\(path\)", q):
            offen.append("%s:%s" % (datei, fn))
qf = open(H.FRONTEND_PY, encoding="utf-8").read()
for n in ("THEME_FILE", "KEYMAP_CUSTOM_FILE"):
    if re.search(r"open\(%s, *\"w\"" % n, qf):
        offen.append("frontend.py:" + n)
check("alle Daten- und Einstellungsdateien ganz oder gar nicht",
      offen == [], offen)

import fe.playtime as PT                                 # noqa: E402
import fe.game_state as GS                               # noqa: E402
import fe.settings as SE                                 # noqa: E402
_merk = (PT.PLAYTIME_FILE, GS.FAVORITES_FILE, SE.ZIEHUNG_SPANNUNG_FILE)
PT.PLAYTIME_FILE = os.path.join(TMP, "playtime.json")
GS.FAVORITES_FILE = os.path.join(TMP, "favorites.json")
SE.ZIEHUNG_SPANNUNG_FILE = os.path.join(TMP, "ziehung_spannung")
try:
    PT.record_playtime("Alpha", 3600, syskey="SNES")
    alt_pt = open(PT.PLAYTIME_FILE, "rb").read()
    GS.toggle_favorite("Alpha", ("/g/a.sfc", ".sfc", "SNES", None,
                                 (0, 0, 0)))
    alt_fav = open(GS.FAVORITES_FILE, "rb").read()
    SE.save_ziehung_spannung(3000)
    alt_zs = open(SE.ZIEHUNG_SPANNUNG_FILE, "rb").read()
    volle_karte()
    try:
        PT.record_playtime("Beta", 1200, syskey="SNES")
        GS.toggle_favorite("Beta", ("/g/b.sfc", ".sfc", "SNES", None,
                                    (0, 0, 0)))
        SE.save_ziehung_spannung(5000)
    finally:
        karte_frei()
    check("volle Karte: Spielzeit, Favoriten, Ziehung bleiben wie vorher",
          open(PT.PLAYTIME_FILE, "rb").read() == alt_pt
          and open(GS.FAVORITES_FILE, "rb").read() == alt_fav
          and open(SE.ZIEHUNG_SPANNUNG_FILE, "rb").read() == alt_zs
          and json.loads(alt_pt.decode())
          and tmp_reste(TMP) == [])
    check("... und die Ziehung liest weiter 3 s (nicht die Vorgabe)",
          SE.load_ziehung_spannung() == 3000, SE.load_ziehung_spannung())
finally:
    PT.PLAYTIME_FILE, GS.FAVORITES_FILE, SE.ZIEHUNG_SPANNUNG_FILE = _merk

# ---------------------------------------------------------------------
print()
print("Test 3: die Sicherung von MiSTer.ini")
# ---------------------------------------------------------------------
_ini = SE.MISTER_INI
SE.MISTER_INI = os.path.join(TMP, "MiSTer.ini")
open(SE.MISTER_INI, "w", encoding="latin-1").write("[MiSTer]\nvideo=1\n")
try:
    volle_karte(nur="dragend_backup")
    try:
        SE._mister_ini_schreiben("[MiSTer]\nvideo=2\n")
    except OSError:
        pass
    finally:
        karte_frei()
    check("Sicherung scheitert: keine leere Sicherung bleibt liegen",
          not os.path.exists(SE.MISTER_INI + ".dragend_backup")
          and tmp_reste(TMP) == [])
    SE._mister_ini_schreiben("[MiSTer]\nvideo=3\n")
    check("beim naechsten Mal: Sicherung des Originals, dann geschrieben",
          open(SE.MISTER_INI + ".dragend_backup", encoding="latin-1").read()
          in ("[MiSTer]\nvideo=1\n", "[MiSTer]\nvideo=2\n")
          and "video=3" in open(SE.MISTER_INI, encoding="latin-1").read())
finally:
    SE.MISTER_INI = _ini

# ---------------------------------------------------------------------
print()
print("Test 4: Cover von mister_boxart")
# ---------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import mister_boxart as MB                               # noqa: E402
ordner = os.path.join(TMP, "cover")
os.makedirs(os.path.join(ordner, "Spiel.jpg"))   # ein Ordner im Weg
jpg = b"\xff\xd8\xff\xe0" + b"x" * 100
try:
    MB.original_ablegen(ordner, "Spiel", jpg)
    ging = True
except OSError:
    ging = False
check("Ablegen scheitert: Fehler, keine .tmp",
      not ging and tmp_reste(ordner) == [], os.listdir(ordner))
os.rmdir(os.path.join(ordner, "Spiel.jpg"))
pfad = MB.original_ablegen(ordner, "Spiel", jpg)
check("sonst: das Cover steht da", pfad and open(pfad, "rb").read() == jpg
      and tmp_reste(ordner) == [])

# ---------------------------------------------------------------------
print()
print("Test 5: Titel zaehlen mit Atempause")
# ---------------------------------------------------------------------
import fe.versionen as VE                                # noqa: E402
baum = {"items": [("Spiel %d (USA)" % i, "game",
                   ("/g/s%d.sfc" % i, ".sfc", "SNES", None, (0, 0, 0)))
                  for i in range(1000)], "folders": {}}
luft = []
n = VE.titel_zaehlen(baum, luft=lambda: luft.append(1))
check("alle 256 Eintraege eine Pause, gleiches Ergebnis",
      len(luft) == 1000 // 256 and n == VE.titel_zaehlen(baum),
      (len(luft), n))
check("der Faden im Frontend gibt sie mit",
      "titel_zaehlen(\n                              node, "
      "luft=self._town_index_luft)" in qf)

# ---------------------------------------------------------------------
print()
print("Test 6: Spielelisten der Verwaltung")
# ---------------------------------------------------------------------
import fe.verwaltung as VW                               # noqa: E402
qv = open(VW.__file__, encoding="utf-8").read()
check("spiele() und _arcade_spiele() geben alle 64 Spiele ab",
      VW.Bestand.LISTE_HAPPEN == 64 and VW.Bestand.LISTE_PAUSE <= 0.002
      and qv.count("time.sleep(self.LISTE_PAUSE)") == 2)

# ---------------------------------------------------------------------
print()
print("Test 7: Spielstaende auf Karte und USB")
# ---------------------------------------------------------------------
import fe.attract_spiel as AS                            # noqa: E402
karte = os.path.join(TMP, "fat", "saves")
usb = os.path.join(TMP, "usb0", "saves")
for w in (karte, usb):
    os.makedirs(os.path.join(w, "SNES"))
open(os.path.join(usb, "SNES", "Mario.sav"), "wb").write(b"MEIN")
_s = AS.SAVES
AS.SAVES = karte
try:
    check("Wurzeln: Karte und USB",
          AS.saves_wurzeln(os.path.join(TMP, "usb*", "saves"))
          == [karte, usb])
finally:
    AS.SAVES = _s
schutz = AS.SpielstaendeSchuetzen(wurzeln=[karte, usb])
schutz.vorher({"mario"})
open(os.path.join(usb, "SNES", "Mario.sav"), "wb").write(b"UEBER")
open(os.path.join(usb, "SNES", "Neu.sav"), "wb").write(b"x")
open(os.path.join(karte, "SNES", "Neu.sav"), "wb").write(b"x")
erg = schutz.nachher()
check("USB: zurueckgeschrieben und Neues entfernt, Karte auch",
      open(os.path.join(usb, "SNES", "Mario.sav"), "rb").read() == b"MEIN"
      and not os.path.exists(os.path.join(usb, "SNES", "Neu.sav"))
      and not os.path.exists(os.path.join(karte, "SNES", "Neu.sav"))
      and os.path.join(usb, "SNES", "Mario.sav") in erg["zurueck"], erg)
check("das Frontend nimmt beide",
      "ATTRACT_SPIEL.SpielstaendeSchuetzen(log=LOG)" in qf
      and "ATTRACT_SPIEL.SpielstandSchutz(log=LOG)" not in qf)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
