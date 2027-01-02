#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.9: was unter Linux anders ist als unter Windows.

NUTZER: "Kann man vom PC-Programm auch eine Linux-Version erstellen? Die
Frage kam von einem Nutzer." - "Linux-Version vom PC-Programm machen wir."

  mausrad   Tk 8.6 meldet das Rad unter X11 als Maustaste 4 und 5
  umgebung  fremde Programme (Browser, PDF-Anzeige) duerfen nicht die
            mitgepackten Bibliotheken bekommen

Ohne Linux geht es nicht: "Neue Karte vorbereiten" mit Mr. Fusion
(dragend_pc_fusion.py kennt nur die Datentraeger von Windows), der
Fortschritt in der Taskleiste. Unter Windows tut dieses Modul nichts.
"""
import os
import re
import sys
import threading
import webbrowser

AN = sys.platform.startswith("linux")
PFADE = ("LD_LIBRARY_PATH", "LD_LIBRARY_PATH_ORIG")
SPERRE = threading.Lock()
# Diese Elemente rollen unter X11 von selbst
SELBST = ("Listbox", "Text", "Treeview", "Scrollbar", "TScrollbar",
          "TCombobox", "Spinbox", "TSpinbox")


def mausrad(root, an=None):
    """Aus Taste 4 und 5 das machen, worauf dieses Programm und
    CustomTkinter hoeren: <MouseWheel>, eine Zeile je Schritt.

    Nicht ueber event_generate(): Tk 8.6 schickt <MouseWheel> an das Feld
    mit dem Cursor, nicht an das unter der Maus. Deshalb ruft _rad() die
    Empfaenger selbst auf, in der Reihenfolge von Tk."""
    if an is None:                   # ab Tk 8.7 kommt <MouseWheel> selbst
        an = AN and str(root.tk.call("info", "patchlevel")).startswith("8.6")
    if an:
        root.bind_all("<Button-4>", lambda e: _rad(root, e, 1), "+")
        root.bind_all("<Button-5>", lambda e: _rad(root, e, -1), "+")
    return bool(an)


def _rad(root, e, delta):
    w = e.widget
    if isinstance(w, str) or w.winfo_class() in SELBST \
            or w.bind("<Button-4>"):
        return
    werte = {"%#": e.serial, "%s": e.state, "%x": e.x, "%y": e.y,
             "%W": str(w), "%T": 38, "%X": e.x_root, "%Y": e.y_root,
             "%D": delta, "%t": e.time}
    for marke in w.bindtags():
        # so schreibt tkinter sie: if {"[name %# %b ...]" == "break"} break
        for name, felder in re.findall(r'\[(\S+) ([^\]]*)\]', str(
                root.tk.call("bind", marke, "<MouseWheel>"))):
            if root.tk.call(name, *[werte.get(f, "??") for f in
                                    felder.split()]) == "break":
                return


def umgebung(env=None, an=None):
    """Die Umgebung fuer ein fremdes Programm.

    PyInstaller zeigt dem Programm seine eigenen Bibliotheken ueber
    LD_LIBRARY_PATH. Der Browser und die PDF-Anzeige starten damit nicht.
    Die eigene Umgebung bleibt, wie sie ist: Die Prozesse, die Miniaturen
    rechnen, brauchen sie."""
    env = dict(os.environ if env is None else env)
    if AN and getattr(sys, "frozen", False) if an is None else an:
        vorher = env.pop("LD_LIBRARY_PATH_ORIG", None)
        env.pop("LD_LIBRARY_PATH", None)
        if vorher:
            env["LD_LIBRARY_PATH"] = vorher
    return env


def browser(modul=webbrowser, an=None):
    """webbrowser.open() nimmt keine Umgebung an. Fuer den Augenblick des
    Starts steht deshalb die fremde da."""
    if not (AN and getattr(sys, "frozen", False) if an is None else an):
        return
    oeffnen = modul.open

    def sauber(*a, **kw):
        with SPERRE:
            vorher = {k: os.environ.get(k) for k in PFADE}
            fremd = umgebung(an=True)
            try:
                _setzen({k: fremd.get(k) for k in PFADE})
                return oeffnen(*a, **kw)
            finally:
                _setzen(vorher)
    modul.open = sauber


def _setzen(werte):
    for k, w in werte.items():
        if w is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = w
