#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Attract-Modus: Systeme waehlen (Build 421).

NUTZERWUNSCH: "Schoen waere noch, wenn man sich beim neuen Attract-Modus
die Kategorien aussuchen kann, die angezeigt werden sollen - wenn ich zum
Beispiel nur SNES und NES sehen will" - "an- und ausschaltbar machen fuer
jede Kategorie zur Auswahl".

GEPRUEFT WIRD:
  1. fe/zufallsauswahl.SystemAuswahl: Vorgabe alle, speichern ueber .tmp,
     kaputte Datei = alle, eine eigene Datei (der Zufalls-Zock bleibt
     unberuehrt).
  2. Cover: nur gewaehlte Systeme (auch Links/Rechts), gemerkt, solange
     Pool und Auswahl gleich sind.
  3. Gameplay: der Spielpool nur mit gewaehlten Systemen, Arcade inklusive.
  4. Nur Arcade gewaehlt (kein Cover): mit Gameplay startet der Attract-
     Modus gleich mit einem Spiel, nur mit Cover gar nicht.
  5. Der Bildschirm: jedes System an/aus (Arcade mit seinen .mra
     gezaehlt), "Alle an"/"Alle aus", B speichert in die Attract-Datei;
     der Zufalls-Zock-Bildschirm schreibt weiter seine eigene.
  6. Menue, Handler, Erklaerung, Vorfuehrung.

Ausfuehren:
    python3 tools/test_attract_systeme.py
"""
import json
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.zufallsauswahl as ZA                           # noqa: E402
import fe.attract_spiel as A                             # noqa: E402
import fe.menu as MENU                                   # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


class Skript(object):
    def __init__(self, echt, tasten):
        self.echt = echt
        self.tasten = list(tasten)

    def __getattr__(self, n):
        return getattr(self.echt, n)

    def read_action(self, timeout=None):
        if self.tasten:
            return self.tasten.pop(0)
        return None


TMP = tempfile.mkdtemp(prefix="attract_sys_")
A.ART_DATEI = os.path.join(TMP, "attract_art")
A.ZEIT_DATEI = os.path.join(TMP, "attract_spielzeit")
AUS = A.AUSWAHL


def spiel(name, sk):
    return (name, sk, ("/g/%s" % name, ".x", sk, "core.rbf", (1, 0, 0)))


POOL = ([spiel("Mario %d" % i, "SNES") for i in range(4)]
        + [spiel("Sonic %d" % i, "Genesis") for i in range(3)]
        + [spiel("Zelda %d" % i, "NES") for i in range(2)])
ARCADE = {"items": [("SF2", "core", "/a/SF2.mra"),
                    ("Pacman", "core", "/a/Pacman.mra"),
                    ("cps1", "core", "/a/cores/cps1.rbf")], "folders": {}}

# ---------------------------------------------------------------------
print("Test 1: die Auswahl")
# ---------------------------------------------------------------------
check("eigene Datei, nicht die des Zufalls-Zocks",
      AUS.datei != ZA.DATEI and AUS.datei.endswith("attract_systeme.json")
      and A.AUSWAHL_DATEI == "/media/fat/frontend/attract_systeme.json")
AUS.vergessen()
check("Vorgabe: alle", AUS.laden() is None)
check("speichern ueber .tmp", AUS.speichern({"SNES", "NES"})
      and json.load(open(AUS.datei)) == {"nur": ["NES", "SNES"]}
      and not os.path.exists(AUS.datei + ".tmp"))
AUS.vergessen()
check("wieder gelesen", AUS.laden() == {"SNES", "NES"})
check("der Zufalls-Zock bleibt bei allen", ZA.laden() is None
      and not os.path.exists(ZA.DATEI))
check("filtern", [p[1] for p in AUS.filtern(POOL)].count("Genesis") == 0
      and len(AUS.filtern(POOL)) == 6)
for inhalt in ("", "{kaputt", '{"nur": []}', '[1, 2]', '{"nur": [3]}'):
    open(AUS.datei, "w").write(inhalt)
    AUS.vergessen()
    if AUS.laden() is not None:
        check("kaputte Datei %r: alle" % inhalt, False)
check("kaputte Dateien: alle", AUS.laden() is None)
check("alle: Datei weg", AUS.speichern(None)
      and not os.path.exists(AUS.datei))

# ---------------------------------------------------------------------
print()
print("Test 2: Cover nur aus gewaehlten Systemen")
# ---------------------------------------------------------------------


def frontend():
    f = H.make_frontend(page=0)
    f.cats = [("SNES", {"folders": {}, "items": []}, "SNES"),
              ("Mega Drive", {"folders": {}, "items": []}, "Genesis"),
              ("NES", {"folders": {}, "items": []}, "NES"),
              ("Arcade", ARCADE, "ARCADE")] + list(f.cats)
    f._attract_pool = list(POOL)
    f._attract_cover_cache = {}
    f._hat_cover = lambda sk, name: True
    return f


f = frontend()
AUS.speichern({"SNES", "NES"})
p1 = f._attract_cover_pool()
check("nur SNES und NES", {g[1] for g in p1} == {"SNES", "NES"})
check("gemerkt (derselbe Pool, dieselbe Auswahl)",
      f._attract_cover_pool() is p1)
gezogen = {f._attract_waehlen()[1] for _ in range(40)}
check("gezogen wird nur daraus", gezogen == {"SNES", "NES"}, gezogen)
check("Links/Rechts nur durch gewaehlte Systeme",
      f._attract_systeme() == ["SNES", "NES"], f._attract_systeme())
AUS.speichern({"Genesis"})
check("neue Auswahl: neue Liste", {g[1] for g in f._attract_cover_pool()}
      == {"Genesis"})
AUS.speichern(None)
check("alle: der ganze Pool", f._attract_cover_pool() is f._attract_pool)

# ---------------------------------------------------------------------
print()
print("Test 3: Gameplay nur aus gewaehlten Systemen")
# ---------------------------------------------------------------------
f = frontend()
AUS.speichern({"SNES", "ARCADE"})
sp = f._attract_spielpool()
check("SNES und Arcade (.mra), nichts sonst",
      sorted({g[1] for g in sp}) == ["ARCADE", "SNES"]
      and {g[0] for g in sp if g[1] == "ARCADE"} == {"SF2", "Pacman"}, sp)
AUS.speichern({"NES"})
check("Auswahl gewechselt: sofort beachtet",
      {g[1] for g in f._attract_spielpool()} == {"NES"})

# ---------------------------------------------------------------------
print()
print("Test 4: nur Arcade (kein Cover)")
# ---------------------------------------------------------------------
AUS.speichern({"ARCADE"})
open(A.ART_DATEI, "w").write("gameplay")
f = frontend()
f.attract_mode = False
f._enter_attract_mode()
check("Gameplay eingestellt: der Attract-Modus beginnt gleich mit Spiel",
      f.attract_mode and f._attract_game is None
      and abs(f._attract_spiel_next - (H.NOW[0] + 2.0)) < 0.01)
open(A.ART_DATEI, "w").write("cover")
f = frontend()
f.attract_mode = False
f._last_input_time = H.NOW[0] - 500
f._enter_attract_mode()
check("nur Cover eingestellt: kein Attract-Modus (nichts zu zeigen)",
      not f.attract_mode and f._last_input_time == H.NOW[0])
AUS.speichern(None)

# ---------------------------------------------------------------------
print()
print("Test 5: der Bildschirm")
# ---------------------------------------------------------------------
f = frontend()
echt = f.inp
gezeichnet = []
_text = f.fb.text
f.fb.text = lambda x, y, txt, *a, **k: (gezeichnet.append(str(txt)),
                                        _text(x, y, txt, *a, **k))


def bildschirm(tasten, zz=False):
    f.inp = Skript(echt, tasten)
    try:
        if zz:
            f.zufall_systeme_bildschirm()
        else:
            f.attract_systeme_bildschirm()
    finally:
        f.inp = echt
    AUS.vergessen()
    return AUS.laden()


# Zeilen: 0 Alle an, 1 Alle aus, 2 Arcade, 3 Mega Drive, 4 NES, 5 SNES
erg = bildschirm(["down", "down", "down", "left", "back"])
check("Mega Drive aus, B speichert: Arcade, NES und SNES",
      erg == {"ARCADE", "NES", "SNES"}, erg)
check("Arcade steht mit seinen zwei .mra in der Liste",
      "Arcade (2)" in gezeichnet, [g for g in gezeichnet if "(" in g][:6])
check("Titel des Attract-Modus", fm.t("as_titel") in gezeichnet)
erg = bildschirm(["down", "ok", "down", "down", "down", "ok", "down", "ok",
                  "back"])
check("Alle aus, dann NES und SNES an: nur NES und SNES",
      erg == {"NES", "SNES"}, erg)
check("Alle an: wieder alle (Datei weg)",
      bildschirm(["ok", "back"]) is None and not os.path.exists(AUS.datei))
check("Alle aus und so gespeichert: wieder alle",
      bildschirm(["down", "ok", "back"]) is None)
check("der Zufalls-Zock blieb unberuehrt", ZA.laden() is None
      and not os.path.exists(ZA.DATEI))
ZA.vergessen()
bildschirm(["down", "down", "left", "back"], zz=True)
ZA.vergessen()
check("der Zufalls-Zock-Bildschirm schreibt weiter seine eigene Datei",
      ZA.laden() == {"NES", "SNES"} and AUS.laden() is None, ZA.laden())
ZA.speichern(None)

# ---------------------------------------------------------------------
print()
print("Test 6: Menue, Handler, Texte")
# ---------------------------------------------------------------------


def optionen_items():
    sysm = MENU.system_items(False, "local", "")
    for _n, node in sysm["folders"].items():
        if node.get("suche"):            # Build 468: alles noch einmal
            continue
        kinds = [k for _l, k, _a in node["items"]]
        if "attract_delay" in kinds:
            return node["items"]
    return []


for art in ("cover", "wechsel"):
    open(A.ART_DATEI, "w").write(art)
    kinds = [k for _l, k, _a in optionen_items()]
    davor = "attract_spielzeit" if art != "cover" else "attract_art"
    check("Menue (%s): direkt nach %s" % (art, davor),
          "attract_systeme" in kinds and kinds.index("attract_systeme")
          == kinds.index(davor) + 1, kinds)
label = [l for l, k, _a in optionen_items() if k == "attract_systeme"]
check("Beschriftung: alle", label == [fm.t("sys_attract_systeme",
                                           fm.t("zz_alle_kurz"))], label)
AUS.speichern({"SNES", "NES"})
label = [l for l, k, _a in optionen_items() if k == "attract_systeme"]
check("Beschriftung: die Zahl", label == [fm.t("sys_attract_systeme", 2)],
      label)
AUS.speichern(None)
fq = open(H.FRONTEND_PY, encoding="utf-8").read()
check("verdrahtet", 'elif kind == "attract_systeme":' in fq
      and "self.attract_systeme_bildschirm()" in fq)
import fe.vorfuehrung as VF                              # noqa: E402
import fe.system_texte as ST                             # noqa: E402
check("Vorfuehrung und Erklaerung kennen den Punkt",
      any("attract_systeme" in g[3] for g in VF.GRUPPEN)
      and any("attract_systeme" in e["kinds"] for g in ST.GRUPPEN
              for e in g[3]))
import fe.translations as TR                             # noqa: E402
q = open(TR.__file__, encoding="utf-8").read()
check("Texte de/en", all('"%s":' % k in q for k in (
    "sys_attract_systeme", "as_titel", "as_gespeichert", "as_keins_alle")))

shutil.rmtree(TMP, ignore_errors=True)
print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
