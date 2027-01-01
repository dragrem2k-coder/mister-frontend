#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 496: die mit F10 gewaehlte Ansicht der Hauptseite bleibt.

Ein Nutzer: "if I select F10 Dashboard view, I then exit Dragend and come
back ... the view revert to default". In der Spieleliste gilt F10 weiter
nur fuer die offene Kategorie.

Ausfuehren:
    python3 tools/test_ansicht_merken_496.py
"""
import os
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.settings as S                                  # noqa: E402
import fe.menu as M                                      # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, extra=""):
    print(("  OK   " if ok else "  FEHL ") + was
          + ("" if ok else "  %s" % (extra,)))
    if not ok:
        fehler.append(was)


TMP = tempfile.mkdtemp(prefix="merk_")
S.ANSICHT_FILE = os.path.join(TMP, "ansicht")
S.ANSICHT_HAUPT_FILE = os.path.join(TMP, "ansicht_haupt")


def datei(pfad=None):
    try:
        with open(pfad or S.ANSICHT_HAUPT_FILE) as f:
            return f.read().strip()
    except OSError:
        return None


def start(b=1920, h=1080, page=0):
    """Dragend neu gestartet: neues Frontend, nichts mehr im Speicher."""
    H.set_screen(b, h)
    f = H.make_frontend(page=page)
    f.__dict__.pop("_ansicht_haupt", None)
    return f


print("Test 1: F10 auf der Hauptseite")
f = start()
check("vorher die Liste, keine Datei",
      f.aktuelle_ansicht_haupt() == "liste" and datei() is None)
for _ in range(20):
    if f.ansicht_umschalten() == "dashboard":
        break
check("Dashboard ist da und gespeichert",
      f.aktuelle_ansicht_haupt() == "dashboard" and datei() == "dashboard",
      (f.aktuelle_ansicht_haupt(), datei()))
check("der Merker der Sitzung steht auch, fuer das Bild auf der Roehre",
      f._ansicht_haupt == "dashboard", f._ansicht_haupt)
f = start()
check("nach dem Neustart wieder Dashboard",
      f.aktuelle_ansicht_haupt() == "dashboard", f.aktuelle_ansicht_haupt())
gesehen = [f.ansicht_umschalten() for _ in range(6)]
check("einmal herum, jede Ansicht kommt einmal dran",
      sorted(gesehen) == sorted(S.ANSICHTEN_HAUPT)
      and gesehen[-1] == datei() == "dashboard", gesehen)

print("Test 2: das Systemmenue nennt danach die neue Ansicht")
f = start()
gebaut = []


def knoten(*_a, **_k):
    gebaut.append(1)
    return {"folders": {}, "items": [
        (fm.t("sys_ansicht_haupt",
              fm.t("ansicht_" + S.ansicht_haupt_lesen())),
         "ansicht_haupt", None)]}


f._system_knoten = knoten
f.cats = [("SNES", {"folders": {}, "items": [
    ("Spiel", "game", ("/f/s.sfc", ".sfc", None, None, None))]}, None),
    ("System", knoten(), None)]
f.cat_i = 0
gebaut[:] = []
neu = f.ansicht_umschalten()
f.ansicht_umschalten()
neu = f.ansicht_umschalten()
check("beim Druecken selbst wird nichts neu gebaut", not gebaut, gebaut)
alt = f.cats
f._enter_category()
check("und beim Oeffnen eines Systems auch nicht",
      not gebaut and f.cats is alt and f.page == 1)
f.page, f.cat_i = 0, 1
f._enter_category()
check("erst im Systemmenue, dann mit dem neuen Namen",
      len(gebaut) == 1 and f.cats[1][1]["items"][0][0]
      == fm.t("sys_ansicht_haupt", fm.t("ansicht_" + neu)),
      (gebaut, f.cats[1][1]["items"], neu))
check("mit neuer Liste, daran merkt es die Roehre",
      f.cats is not alt and f.page == 1)
f.page, f.cat_i = 0, 1
f._enter_category()
check("beim naechsten Mal nicht noch einmal", len(gebaut) == 1, gebaut)

print("Test 3: in der Spieleliste bleibt alles wie bisher")
f = start(page=1)
vorher = datei()
check("F10 wechselt die Ansicht", f.ansicht_umschalten() == "raster")
check("gespeichert wird nichts", datei(S.ANSICHT_FILE) is None
      and datei() == vorher, (datei(S.ANSICHT_FILE), datei()))
check("das Systemmenue bleibt", not f._system_alt)

print("Test 4: Roehre und andere Wege")
os.remove(S.ANSICHT_HAUPT_FILE)
H._zwischenspeicher_leeren()
f = start(320, 240)
gesehen = [f.ansicht_umschalten() for _ in range(3)]
check("auf der Roehre nur die drei Ansichten, die es dort gibt",
      gesehen == ["raster", "galerie", "liste"] and datei() == "liste",
      (gesehen, datei()))
f.ansicht_haupt_setzen("galerie")
check("Messung, Vorfuehrung und Anprobieren schreiben nichts",
      datei() == "liste", datei())

shutil.rmtree(TMP, ignore_errors=True)
print()
if fehler:
    print("FEHLGESCHLAGEN: %d" % len(fehler))
    sys.exit(1)
print("Alle Tests bestanden.")
