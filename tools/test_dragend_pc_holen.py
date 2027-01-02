#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.9: "Fehlende laden" auf der Seite "Cover".

NUTZER: "Covers nachladen sollte auch schon am PC-Programm gehen, damit dort
auch gleich die Miniaturen mit vorbereitet werden."

Die echte Oberflaeche, der MiSTer und der Lauf sind nachgestellt. Den Lauf
selbst prueft test_mini_neu_499.py (Test 5b) gegen Dragends Verwaltung.
Braucht customtkinter (DRAGEND_PY_TK) und einen Bildschirm."""
import os
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
try:
    import customtkinter                                 # noqa: F401
except ImportError:
    _py = os.environ.get("DRAGEND_PY_TK")
    if not _py:
        print("customtkinter fehlt - nicht geprueft.")
        sys.exit(0)
    sys.exit(subprocess.call([_py, os.path.abspath(__file__)]))
sys.path.insert(0, os.path.join(os.path.dirname(HIER), "pc_tools"))
import dragend_pc as PC                                  # noqa: E402
import dragend_pc_arbeit as ARB                          # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + ("" if cond else "  " + str(extra)[:300]))
    if not cond:
        fails.append(label)


FEHLT = {"SNES": ["A", "B", "C"], "NES": ["X"]}


class Klient(object):
    host, port, pin = "MiSTer", 8090, ""
    gefragt = []

    def systeme(self):
        return [{"key": k, "name": k, "ordner": ["x"], "ziele": [],
                 "endungen": []} for k in FEHLT]

    def cover_stand(self, sk):
        self.gefragt.append(sk)
        return {"key": sk, "spiele": 5, "mit": 5 - len(FEHLT[sk]),
                "boxart": sk != "ARCADE", "fehlend": [
                    {"name": n, "anzeige": n, "pfad": n, "ordner": "",
                     "db": "x"} for n in FEHLT[sk]]}

    def miniaturen(self):
        return {"da": False}


class Lauf(ARB._Lauf):
    """Steht fuer CoverHolen: wartet, bis der Test ihn weiterlaesst."""
    alle = []

    def __init__(self, klient, build, sk=None):
        ARB._Lauf.__init__(self)
        self.klient, self.build, self.sk = klient, build, sk
        self.weiter, self.ende = False, {}
        self._setzen(abschnitt="suchen", sys_gesamt=1, sys_fertig=0,
                     geprueft=0, gesamt=0, fertig=0, geladen=0,
                     nicht_gefunden=0, fehler=0, spaeter=False)
        Lauf.alle.append(self)

    def _lauf(self):
        while not self.weiter and not self._stopp.is_set():
            time.sleep(0.01)
        self._setzen(**self.ende)


W = tempfile.mkdtemp()
ARB.CoverHolen = Lauf
root, dnd = PC.fenster_bauen()
app = PC.App(root, {"sprache": "de"}, os.path.join(W, "e.json"), dnd)
app.still = True


def warten(bed, sek=8.0):
    ende = time.time() + sek
    while time.time() < ende:
        root.update()
        if bed():
            return True
        time.sleep(0.01)
    return False


t = app.t
app.klient, app.mister_build = Klient(), 500
app.systeme = app.klient.systeme()
app._systeme_fuellen()
app.zeige("cover")
app.cv_sys.set("SNES")
app.cv_system_neu()
check("der Stand ist da", warten(
    lambda: app.cv_stand.cget("text") == "2/5/3"), app.cv_stand.cget("text"))


def zustand(k):
    return str(k.cget("state"))


check("beide Knoepfe frei", zustand(app.cv_k_holen) == "normal"
      and zustand(app.cv_k_alle) == "normal")
app.cv_k_holen.invoke()
x = Lauf.alle[-1]
check("ein Lauf fuer dieses System", x.sk == "SNES" and x.build == 500)
check("waehrenddessen gesperrt, Anhalten frei", all(zustand(k) == "disabled"
      for k in (app.cv_k_holen, app.cv_k_alle, app.mi_k_komplett))
      and zustand(app.cv_k_stopp) == "normal")
app.cv_holen()
check("kein zweiter Lauf daneben", len(Lauf.alle) == 1
      and app.letzte_meldung == t["laeuft_schon"])
x._setzen(abschnitt="laden", gesamt=3, fertig=1, geladen=1)
soll = t["ko_laden"] % (1, 3, 1, 0, 0)
check("der Balken steht auf dieser Seite", warten(
    lambda: app.cv_text.cget("text") == soll), app.cv_text.cget("text"))
x._setzen(abschnitt="miniaturen")
x.stand = lambda: dict(ARB._Lauf.stand(x), mini={
    "cover": 1, "cover_gesamt": 2, "neu": 14})
check("dann die Miniaturen", warten(
    lambda: app.cv_text.cget("text") == t["mn_lauf"] % (1, 2)),
    app.cv_text.cget("text"))
FEHLT["SNES"] = ["C"]
vorher = len(Klient.gefragt)
x.ende, x.weiter = {"geladen": 2, "nicht_gefunden": 1, "fertig": 3}, True
check("am Ende steht, was kam", warten(lambda: app.lauf is None)
      and app.letzte_meldung == t["ch_fertig"] % (2, 1) + "\n"
      + t["mn_fertig"] % 14, app.letzte_meldung)
check("die Liste wird neu gelesen", warten(
    lambda: app.cv_stand.cget("text") == "4/5/1")
    and Klient.gefragt[vorher:] == ["SNES"], Klient.gefragt)
check("die Knoepfe sind wieder frei", warten(
    lambda: zustand(app.cv_k_holen) == "normal"
    and zustand(app.cv_k_alle) == "normal"))

app.cv_k_alle.invoke()
x = Lauf.alle[-1]
check("alle Systeme", len(Lauf.alle) == 2 and x.sk is None)
app.anhalten()
check("angehalten", warten(lambda: app.lauf is None)
      and app.letzte_meldung == t["ch_angehalten"] % 0, app.letzte_meldung)
for st, soll in (
        ({"gesamt": 0}, t["ch_nichts"]),
        ({"gesamt": 4, "geladen": 3, "nicht_gefunden": 1, "spaeter": True},
         t["ch_fertig"] % (3, 1) + "\n" + t["ch_spaeter"])):
    check("Text: " + soll[:30], app._ch_text(st) == soll, app._ch_text(st))
for sprache in ("de", "en"):
    check("Texte " + sprache, all(PC.TEXTE[sprache].get(k) for k in (
        "ch_start", "ch_alle", "ch_fertig", "ch_nichts", "ch_angehalten",
        "ch_spaeter")))

print("Kleinstes Fenster")
root.geometry("960x680")
warten(lambda: False, 0.5)
unten = root.winfo_rooty() + root.winfo_height()
rechts = root.winfo_rootx() + root.winfo_width()
for n in ("cv_k_holen", "cv_k_alle", "cv_k_boxart", "cv_k_hoch",
          "cv_k_stopp", "cv_balken", "cv_text"):
    w = getattr(app, n)
    check(n + " ganz zu sehen", w.winfo_ismapped()
          and w.winfo_height() >= min(w.winfo_reqheight(), 24) - 1
          and w.winfo_width() >= w.winfo_reqwidth() * 0.85
          and w.winfo_rooty() + w.winfo_height() <= unten
          and w.winfo_rootx() + w.winfo_width() <= rechts,
          (w.winfo_height(), w.winfo_reqheight(), w.winfo_width(),
           w.winfo_reqwidth(), w.winfo_rooty() + w.winfo_height(), unten))
print("FEHLER: %s" % fails if fails else "Alles in Ordnung.")
sys.stdout.flush()
os._exit(1 if fails else 0)
