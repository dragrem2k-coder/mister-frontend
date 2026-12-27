#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Eigene Tasten und Einstellungen fuer ein einzelnes Spiel (Build 469).

Nutzerwunsch: "Eigene Tasten und Einstellungen je Spiel."

  1. Der Schluessel: Karte und USB sind dasselbe, Discs ein Spiel.
  2. Der Name: passt in MiSTers 31 Zeichen, eindeutig, ohne Sonderzeichen,
     mit "RA_" fuer den RA-Core.
  3. Wo es geht und wo nicht.
  4. Uebernehmen: alle Einstellungen, nichts ueberschrieben, keine Tasten.
  5. Der Setname - und ohne Eintrag bleibt alles, wie es war.
  6. Die Startdatei, die wirklich geschrieben wird.
  7. Die Liste: kaputte Datei, umziehen, ausschalten.
  8. Im Hauptprogramm: Kontextmenue, Dialog, Uebersicht, Steckbrief.

Ausfuehren:
    python3 tools/test_eigen_469.py
"""
import io
import json
import os
import re
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.eigen as E                                     # noqa: E402
import fe.launch as L                                    # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.system_texte as ST                             # noqa: E402
import fe.translations as TR                             # noqa: E402

fm = H.fm
fails = []


def check(name, ok, extra=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         "" if ok else "  %s" % (extra,)))
    if not ok:
        fails.append(name)


ORT = tempfile.mkdtemp(prefix="eigen469_")
CFG = os.path.join(ORT, "config")
LISTE = os.path.join(ORT, "eigen.json")
E.DATEI, E.CONFIG = LISTE, CFG
L.MGL_TMP = os.path.join(ORT, "start.mgl")


def config(**dateien):
    """config/ frisch anlegen: Name -> Inhalt ("__" steht fuer ".")."""
    shutil.rmtree(CFG, ignore_errors=True)
    os.makedirs(os.path.join(CFG, "inputs"))
    for n, inhalt in dateien.items():
        with open(os.path.join(CFG, n.replace("__", ".")), "wb") as f:
            f.write(inhalt.encode())


def lies(n):
    with open(os.path.join(CFG, n), "rb") as f:
        return f.read().decode()


def leer():
    if os.path.exists(LISTE):
        os.remove(LISTE)


SMW = "/media/fat/games/SNES/Super Mario World (USA).sfc"
SNES = "_Console/SNES"

# ---------------------------------------------------------------------
print("Test 1: der Schluessel")
# ---------------------------------------------------------------------
check("Karte und USB sind dasselbe Spiel",
      E.schluessel(SMW) == E.schluessel(SMW.replace("fat", "usb0"))
      == "snes/super mario world (usa).sfc", E.schluessel(SMW))
check("ein anderer Ordner ist ein anderes Spiel",
      E.schluessel(SMW) != E.schluessel(
          "/media/fat/games/SNES/Hacks/Super Mario World (USA).sfc"))
D1 = "/media/usb0/games/PSX/FF7/Final Fantasy VII (Disc 1).chd"
check("Discs eines Spiels gehoeren zusammen",
      E.schluessel(D1) == E.schluessel(D1.replace("Disc 1", "Disc 2")))
check("zwei Regionen nicht",
      E.schluessel(SMW) != E.schluessel(SMW.replace("USA", "Europe")))
check("ein Pfad ohne games/ geht auch",
      E.schluessel("/mnt/x/A.nes") == "/mnt/x/a.nes")

# ---------------------------------------------------------------------
print()
print("Test 2: der Name")
# ---------------------------------------------------------------------
n = E.name_fuer(SMW, "SNES")
check("lesbar, mit dem Core davor", re.match(
    r"^SNES_SuperMarioWorldUSA_[0-9a-f]{4}$", n), n)
check("der RA-Name beginnt mit RA_ (sonst startet das RA-Programm nicht)",
      E.name_fuer(SMW, "RA_SNES").startswith("RA_SNES_"))
LANG = "/media/fat/games/TGFX16/" + "Sehr langer Titel " * 9 + ".pce"
schief = []
for basis in ("NES", "RA_TurboGrafx16", "RA_PSX_ALSA",
              "SNES_unstable_mit_langem_Namen"):
    for rom in (SMW, LANG, "/media/fat/games/NES/100% (%s).nes",
                "/media/fat/games/NES/日本.nes"):
        x = E.name_fuer(rom, basis)
        if len(x) > 31 or not re.match(
                r"^[A-Za-z0-9_-]+_[A-Za-z0-9]+_[0-9a-f]{4}$", x) \
                or "日" in rom and not x[:-5].endswith("_x"):
            schief.append(x)
check("hoechstens 31 Zeichen, kein %, nichts Fremdes", not schief, schief)
check("gleicher Titel, anderes Spiel: anderer Name",
      E.name_fuer(SMW, "SNES") != E.name_fuer(
          SMW.replace("SNES/", "SNES/Hacks/"), "SNES"))
check("lange Titel mit gleichem Anfang auch",
      E.name_fuer(LANG, "SNES") != E.name_fuer(
          LANG.replace(".pce", "2.pce"), "SNES"))
check("Disc 2 nimmt den Namen von Disc 1",
      E.name_fuer(D1, "PSX") == E.name_fuer(
          D1.replace("Disc 1", "Disc 2"), "PSX"))

# ---------------------------------------------------------------------
print()
print("Test 3: wo es geht")
# ---------------------------------------------------------------------
for rom, rbf, ft, soll, was in (
        (SMW, SNES, "f", True, "SNES"),
        (D1, "_Console/PSX_20260101", "s", True, "PSX mit Datum"),
        ("/g/a.prg", "_Computer/C64", "f", True, "C64-Programm"),
        ("/g/a.T64", "_Computer/C64", "f", False, "C64-Band"),
        ("/g/a.adf", "_Computer/Minimig", "s", False, "Amiga"),
        ("/g/a.vhd", "_Computer/ao486_20260101", "s", False, "ao486"),
        ("/g/a", "_Computer/Minimig", "ags", False, "AmigaVision"),
        ("/g/a.mgl", "_Computer/ao486", "mgl", False, "fertige MGL"),
        ("/g/a.mgl", SNES, "mgl", False, "fertige MGL, anderer Core"),
        (SMW, "_Netplay/SNES_Netplay_20261201", "f", False, "Netplay"),
        ("", SNES, "f", False, "kein ROM"), (SMW, "", "f", False,
                                             "kein Core")):
    check("%s: %s" % (was, "ja" if soll else "nein"),
          E.moeglich(rom, rbf, ft) is soll)

# ---------------------------------------------------------------------
print()
print("Test 4: die Einstellungen uebernehmen")
# ---------------------------------------------------------------------
VOLL = dict(SNES__CFG="a", SNES_v2__CFG="b", SNES_scaler__cfg="c",
            SNES_gamma__cfg="d", SNES_shmask__cfg="e", SNES_afilter__cfg="f",
            SNES_volume__cfg="g", SNES__f1="h", SNES__s0="i",
            SNES_recent_1__cfg="nicht", RA_SNES__CFG="ra",
            RA_SNES_gamma__cfg="rag", SNES_Andere_1a2b__CFG="fremd",
            RA_PSX_ALSA__CFG="alsa", MiSTer__CFG="nein")
config(**VOLL)
with open(os.path.join(CFG, "inputs", "SNES_input_1_2_v3.map"), "w") as f:
    f.write("x")
vorher = {f: lies(f) for f in os.listdir(CFG) if f != "inputs"}
zahl = E.uebernehmen("SNES", "SNES_Neu_0001")
neue = sorted(f for f in os.listdir(CFG)
              if f != "inputs" and f not in vorher)
check("alle neun, mit gleichem Inhalt", zahl == 9 and neue == sorted(
    "SNES_Neu_0001" + x for x in (
        ".CFG", "_v2.CFG", "_scaler.cfg", "_gamma.cfg", "_shmask.cfg",
        "_afilter.cfg", "_volume.cfg", ".f1", ".s0"))
    and lies("SNES_Neu_0001_v2.CFG") == "b"
    and lies("SNES_Neu_0001.CFG") == "a", (zahl, neue))
check("am Bestand ist nichts geaendert",
      all(lies(f) == x for f, x in vorher.items()))
check("die Tasten sind nicht angefasst (inputs/ gehoert MiSTer)",
      os.listdir(os.path.join(CFG, "inputs")) == ["SNES_input_1_2_v3.map"])
with open(os.path.join(CFG, "SNES_Neu_0001.CFG"), "w") as f:
    f.write("im Spiel geaendert")
check("ein zweites Mal aendert nichts",
      E.uebernehmen("SNES", "SNES_Neu_0001") == 0
      and lies("SNES_Neu_0001.CFG") == "im Spiel geaendert")
os.remove(os.path.join(CFG, "SNES_Neu_0001_gamma.cfg"))
check("auch nicht, wenn eine Datei fehlt",
      E.uebernehmen("SNES", "SNES_Neu_0001") == 0
      and not os.path.exists(os.path.join(CFG, "SNES_Neu_0001_gamma.cfg")))
check("RA_SNES bekommt die eigenen des RA-Cores",
      E.uebernehmen("RA_SNES", "RA_SNES_Neu_0001") == 2
      and lies("RA_SNES_Neu_0001.CFG") == "ra")
check("RA_PSX nimmt nicht die von RA_PSX_ALSA",
      E.uebernehmen("RA_PSX", "RA_PSX_Neu_0001") == 0)
check("kein config-Ordner: kein Fehler",
      E.uebernehmen("SNES", "X", os.path.join(ORT, "fehlt")) == 0)

# ---------------------------------------------------------------------
print()
print("Test 5: der Setname")
# ---------------------------------------------------------------------
config(**VOLL)
leer()
SICHER = sorted(os.listdir(CFG))
check("nichts eingestellt: unveraendert, mit und ohne RA",
      E.setname_fuer(SMW, SNES, "f") is None
      and E.setname_fuer(SMW, SNES, "f", "RA_SNES") == "RA_SNES"
      and sorted(os.listdir(CFG)) == SICHER)
E.setzen(SMW, True, "Super Mario World", "SNES")
check("Vorfuehrung vor dem ersten Start: wie jedes andere, nichts angelegt",
      E.setname_fuer(SMW, SNES, "f", None, False) is None
      and E.setname_fuer(SMW, SNES, "f", "RA_SNES", False) == "RA_SNES"
      and sorted(os.listdir(CFG)) == SICHER)
a = E.setname_fuer(SMW, "_Console/SNES_20260823", "f")
check("eingeschaltet: eigener Name, Einstellungen da",
      a == E.name_fuer(SMW, "SNES") and lies(a + ".CFG") == "a", a)
check("danach nimmt ihn auch die Vorfuehrung",
      E.setname_fuer(SMW, SNES, "f", None, False) == a)
b = E.setname_fuer(SMW, "_RA_Cores/Cores/SNES", "f", "RA_SNES")
check("mit RA-Core: eigener RA-Name mit dessen Einstellungen",
      b == E.name_fuer(SMW, "RA_SNES") and lies(b + ".CFG") == "ra", b)
check("ein anderes Spiel desselben Systems: unveraendert",
      E.setname_fuer(SMW.replace("World", "Kart"), SNES, "f") is None)
check("Netplay: unveraendert", E.setname_fuer(
    SMW, "_Netplay/SNES_Netplay", "f") is None)
PCE = "/media/usb0/games/TGFX16/R-Type.pce"
config(TGFX16__CFG="pce")
E.setzen(PCE, True)
c = E.setname_fuer(PCE, "_Console/TurboGrafx16", "f")
check("TurboGrafx16 heisst bei sich selbst TGFX16",
      lies(c + ".CFG") == "pce", c)
NEO = "/media/usb0/games/NEOGEO/mslug.neo"
config(NEOGEO__CFG="neo")
E.setzen(NEO, True)
c = E.setname_fuer(NEO, "_Console/NeoGeo", "f")
check("Gross und Klein ist egal (NeoGeo/NEOGEO)", lies(c + ".CFG") == "neo")
config(SAMCOUPE__CFG="sam")
SAM = "/media/usb0/games/SAMCOUPE/a.dsk"
E.setzen(SAM, True)
check("Sonderzeichen auch (SAM-Coupe/SAMCOUPE)", lies(E.setname_fuer(
    SAM, "_Computer/SAM-Coupe", "s") + ".CFG") == "sam")
config()
check("Core ohne gespeicherte Einstellungen: eigener Name, auch in der "
      "Vorfuehrung", E.setname_fuer(NEO, "_Console/NeoGeo", "f")
      == E.setname_fuer(NEO, "_Console/NeoGeo", "f", None, False) == c)

# ---------------------------------------------------------------------
print()
print("Test 6: die Startdatei")
# ---------------------------------------------------------------------
config(**VOLL)
leer()


def mgl(*a_, **k):
    return io.open(L.write_mgl(*a_, **k), encoding="utf-8").read()


ohne = mgl(SNES, SMW, 2, "f", 1)
ohne_ra = mgl("_RA_Cores/Cores/SNES", SMW, 2, "f", 1, setname="RA_SNES")
check("ausgeschaltet wie bisher", "setname" not in ohne
      and '<setname same_dir="1">RA_SNES</setname>' in ohne_ra)
E.setzen(SMW, True)
mit = mgl(SNES, SMW, 2, "f", 1)
check("eingeschaltet: nur eine Zeile mehr",
      mit.replace('\t<setname same_dir="1">%s</setname>\n'
                  % E.name_fuer(SMW, "SNES"), "") == ohne and mit != ohne,
      mit)
mit_ra = mgl("_RA_Cores/Cores/SNES", SMW, 2, "f", 1, setname="RA_SNES")
check("beim RA-Core nur ein anderer Name", mit_ra == ohne_ra.replace(
    ">RA_SNES<", ">%s<" % E.name_fuer(SMW, "RA_SNES")), mit_ra)
config(**VOLL)
check("merken=False schreibt nichts",
      mgl(SNES, SMW, 2, "f", 1, merken=False) == ohne
      and sorted(os.listdir(CFG)) == SICHER)
_alt = E.setname_fuer


def _kaputt(*_a, **_k):
    raise OSError("Karte voll")


E.setname_fuer = _kaputt
check("geht etwas schief, startet das Spiel trotzdem",
      mgl(SNES, SMW, 2, "f", 1) == ohne)
E.setname_fuer = _alt

# ---------------------------------------------------------------------
print()
print("Test 7: die Liste")
# ---------------------------------------------------------------------
leer()
check("keine Datei: leer", E.laden() == {} and E.liste() == []
      and not E.an(SMW) and not E.an(None))
for kaputt in ("{kaputt", "[1,2]", '{"a": 5}'):
    with open(LISTE, "w") as f:
        f.write(kaputt)
    check("kaputte Datei %s: leer" % kaputt, E.laden() == {})
E.setzen(SMW, True, "Super Mario World", "SNES")
E.setzen(D1, True, "Final Fantasy VII", "PlayStation")
E.setzen(NEO, True)
check("sortiert nach System, ohne Titel der Dateiname",
      [e[1:] for e in E.liste()] == [
          ("", "mslug.neo"), ("PlayStation", "Final Fantasy VII"),
          ("SNES", "Super Mario World")], E.liste())
check("von der Karte auf USB: bleibt an",
      E.an(SMW.replace("/fat/", "/usb1/")))
E.setzen(D1.replace("Disc 1", "Disc 2"), False)
E.beenden(E.schluessel(NEO))
E.beenden("gibt es nicht")
check("ausschalten, auch ueber Disc 2 und die Uebersicht",
      [e[2] for e in E.liste()] == ["Super Mario World"])
config(**VOLL)
a = E.setname_fuer(SMW, SNES, "f")
E.setzen(SMW, False)
check("ausschalten loescht keine Einstellungen",
      lies(a + ".CFG") == "a" and E.setname_fuer(SMW, SNES, "f") is None)
import fe.sicherung as SI                                # noqa: E402
check("die Liste kommt in die Sicherung", "eigene_einstellungen.json"
      not in SI.DRAUSSEN and ".json" in SI.ENDUNGEN)

# ---------------------------------------------------------------------
print()
print("Test 8: im Hauptprogramm")
# ---------------------------------------------------------------------
SPIEL = ("Super Mario World", "game", (SMW, ".sfc", "SNES", SNES,
                                       (2, "f", 1)))
ORDNER = ("Hacks/", "folder", "Hacks")
AMIGA = ("Turrican", "game", ("/g/t.adf", ".adf", "AMIGA",
                              "_Computer/Minimig", (1, "s", 0)))


class Kopf(fm.Frontend):
    """Nur, was Kontextmenue, Dialog und Uebersicht brauchen."""
    def __init__(self, eintraege, antworten=()):
        self.page, self.cat_i, self.item_i = 1, 0, 0
        self.cats = [("SNES", {"items": [], "folders": {}}, "SNES")]
        self.nav_path = []
        self.e, self.antworten, self.gefragt = eintraege, list(antworten), []
        self.info, self.frisch = [], 0

    def _display_items(self):
        return self.e

    def _wizard_choice(self, titel, optionen, **kw):
        self.gefragt.append((titel, list(optionen), kw))
        return self.antworten.pop(0) if self.antworten else None

    def _wizard_info(self, titel, zeilen, **kw):
        self.info.append((titel, zeilen))

    def _refresh_system_category(self):
        self.frisch += 1

    def _town_bot(self):
        return False

    def _town_an(self, _schalter):
        return False


for lang in ("de", "en"):
    TR.CURRENT_LANG = lang
    leer()
    k = Kopf([SPIEL])
    k.kontextmenue()
    da = k.gefragt[0][1]
    check("%s: Zeile im Kontextmenue" % lang, TR.t("ctx_eigen_aus") in da
          and TR.t("ctx_eigen_an") not in da, da)
    E.setzen(SMW, True)
    k = Kopf([SPIEL])
    k.kontextmenue()
    check("%s: eingeschaltet steht es dran" % lang,
          TR.t("ctx_eigen_an") in k.gefragt[0][1])
    for falsch in (ORDNER, AMIGA, ("Kaputt", "game", None)):
        k = Kopf([falsch])
        k.kontextmenue()
        check("%s: nicht bei %s" % (lang, falsch[0]), not any(
            z in k.gefragt[0][1] for z in (TR.t("ctx_eigen_an"),
                                           TR.t("ctx_eigen_aus"))))
TR.CURRENT_LANG = "de"
leer()
k = Kopf([SPIEL], [1, None, 0])
check("Zurueck und B aendern nichts", k.eigen_dialog() is None
      and k.eigen_dialog() is None and not E.an(SMW))
check("Einschalten: danach steht da, wie es weitergeht",
      k.eigen_dialog() is None
      and k.info[0][1] == [TR.t("eigen_so_1"), TR.t("eigen_so_2")]
      and E.an(SMW) and E.liste()[0][2] == "Super Mario World"
      and E.liste()[0][1], E.liste())
check("und das Systemmenue zaehlt neu, aber nur dann", k.frisch == 1)
check("der Cursor steht beim Einschalten auf Einschalten, sonst auf Zurueck",
      k.gefragt[0][2].get("initial") == 0
      and k.gefragt[0][1][0] == TR.t("eigen_einschalten"))
k = Kopf([SPIEL], [0])
check("Ausschalten", k.eigen_dialog() == TR.t("eigen_ist_aus")
      and not E.an(SMW) and k.gefragt[0][2].get("initial") == 1
      and k.gefragt[0][1][0] == TR.t("eigen_ausschalten"))
check("auf einem Ordner passiert nichts",
      Kopf([ORDNER], [0]).eigen_dialog() is None and not E.liste())
k = Kopf([])
k.eigen_uebersicht()
check("leere Uebersicht erklaert, wie es geht",
      k.info == [(TR.t("eigen_liste_titel"), [TR.t("eigen_liste_leer")])])
E.setzen(SMW, True, "Super Mario World", "SNES")
E.setzen(D1, True, "Final Fantasy VII", "PlayStation")
k = Kopf([], [0, 1, None])
k.eigen_uebersicht()
check("Uebersicht: Zurueck schaltet nichts aus", len(E.liste()) == 2)
k = Kopf([], [0, 1, 0, 0, 1])
k.eigen_uebersicht()
check("Uebersicht: erst Zurueck, dann ausschalten",
      [e[2] for e in E.liste()] == ["Super Mario World"]
      and k.gefragt[0][1][0] == "PlayStation - Final Fantasy VII",
      (E.liste(), k.gefragt))
b = MENU.system_items(music_enabled=True, music_source="mp3")
u = b["folders"][TR.t("sys_group_games")]["folders"]
zeile = [i for v in u.values() for i in v["items"] if i[1] == "eigen_liste"]
check("im Systemmenue unter Spiele & Cores -> Erweitert, mit Zahl",
      zeile and zeile[0][0] == TR.t("sys_eigen_liste", 1), zeile)
check("mit Erklaerung", bool(ST.erklaerung_zu("eigen_liste")))

quelle = io.open(os.path.join(os.path.dirname(_HIER), "frontend",
                              "frontend.py"), encoding="utf-8").read()
for wo in ('LOG("Vorfuehrung: starte', "# Das Spiel, das gleich laeuft"):
    i = quelle.index(wo)
    check("ohne Schreiben: %s" % wo[:24],
          "merken=False" in quelle[i - 200:i])
check("sonst nirgends", len(re.findall(
    r"write_mgl\([^)]*merken=False", quelle)) == 2)
check("angebunden: Kontextmenue, Systemmenue, Steckbrief",
      'if gewaehlt == "eigen":' in quelle
      and 'elif kind == "eigen_liste":' in quelle
      and '(t("info_optionen"), t("info_eigen"))' in quelle)
ohne_text = [x for x in set(re.findall(
    r't\(\s*"((?:ctx_|info_|sys_)?eigen_?\w*)"', quelle)) | {
        "ctx_eigen_an", "ctx_eigen_aus", "eigen_text_an", "eigen_text_aus"}
    if set(TR.TRANSLATIONS.get(x, {})) != {"de", "en"}]
check("alle Texte deutsch und englisch", not ohne_text, ohne_text)

shutil.rmtree(ORT, ignore_errors=True)
print()
if fails:
    print("%d FEHLER: %s" % (len(fails), ", ".join(fails)))
    sys.exit(1)
print("ALLES GRUEN")
