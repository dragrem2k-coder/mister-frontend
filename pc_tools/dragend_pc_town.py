#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 1.9: bei der Dragend Town anmelden und das Town-Fenster.

NUTZER: "ausserdem haette ich gerne Dragend Town auf der Hauptseite ...
eventuell mit einzurichten ueber das Dragend PC Tool?" und "Dragend Town
Fenster eventuell ins PC Tool mit einbinden".

Angemeldet wird mit Dragends eigenem Modul (frontend/fe/town_anmelden.py,
Bot ab 2.4, ohne Discord). Der Zugang geht danach
  * uebers Netz an die Verwaltung des MiSTer (POST /api/town, ab Build 400)
  * oder in frontend/town.json auf einer Karte - nur, wenn sie dort fehlt
und dazu in die Einstellungen des Town-Fensters auf diesem PC.

DER SCHLUESSEL ist ein Geheimnis: Er steht in keiner Meldung und in keinem
Protokoll. Nur Standardbibliothek.
"""
import importlib.util
import os
import queue                                             # noqa: F401
import secrets                                           # noqa: F401
import subprocess
import sys
import types
import urllib.request                                    # noqa: F401

import dragend_pc_karte as KARTE
import dragend_town_pc as FENSTER

KENNWORT = "--dragend-town"          # so startet die EXE sich selbst dafuer
MISTER_AB = 400                      # ab da nimmt der MiSTer den Zugang an


def _dragends_module():
    """fe/town.py und fe/town_anmelden.py laden, ohne dass "fe" in diesem
    Programm stehen bleibt (dragend_pc_mister laedt sein eigenes)."""
    mei = getattr(sys, "_MEIPASS", None)
    ordner = os.path.join(mei, "fe_town") if mei else os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "frontend", "fe")
    namen = ("faul", "town_wertung", "town", "town_anmelden")
    alle = ["fe", "fe.log"] + ["fe." + n for n in namen]
    alt = {n: sys.modules.get(n) for n in alle}
    fe, log = types.ModuleType("fe"), types.ModuleType("fe.log")
    fe.__path__ = []
    log.LOG = lambda *a: None
    try:
        sys.modules["fe"], sys.modules["fe.log"] = fe, log
        fe.log = log
        for n in namen:
            spec = importlib.util.spec_from_file_location(
                "fe." + n, os.path.join(ordner, n + ".py"))
            m = importlib.util.module_from_spec(spec)
            sys.modules["fe." + n] = m
            spec.loader.exec_module(m)
            setattr(fe, n, m)
        return fe.town, fe.town_anmelden
    finally:
        for n, m in alt.items():
            if m is None:
                sys.modules.pop(n, None)
            else:
                sys.modules[n] = m


TOWN, AN = _dragends_module()
SICHTBAR = ("alles", "online", "nichts")


class TownFehler(Exception):
    """grund: Schluessel fuer den Text ("tn_f_<grund>")"""

    def __init__(self, grund, zusatz=""):
        Exception.__init__(self, grund)
        self.grund, self.zusatz = grund, zusatz


def _zugang(adresse, name, timeout=8.0):
    """Bei der Town anmelden. -> (Server, Name, Schluessel)"""
    name = TOWN.name_saeubern(name)
    if len(name) < AN.NAME_MIN:
        raise TownFehler("name")
    server, grund = AN.suchen(adresse, timeout=timeout)
    if not server:
        raise TownFehler(grund)
    schluessel, grund = AN.anmelden(server, name, timeout=timeout)
    if not schluessel:
        raise TownFehler(grund)
    return server, name, schluessel


def _gespeichert(server, name):
    AN._offen.pop((server, name), None)


def fenster_merken(server, schluessel, pfad=None):
    """Derselbe Zugang fuer das Town-Fenster. Lage und Haken bleiben."""
    d = FENSTER.einstellungen_lesen(pfad)
    d.update(server=server, schluessel=schluessel)
    return FENSTER.einstellungen_schreiben(d, pfad)


def anmelden_netz(klient, build, adresse, name, sichtbar="online",
                  ersetzen=False, pfad=None):
    """Erst nachsehen, ob der MiSTer da ist und noch keinen Zugang hat, dann
    anmelden, dann eintragen. Geht das Eintragen schief, gilt derselbe
    Schluessel beim naechsten Versuch wieder."""
    if build < MISTER_AB:
        raise TownFehler("alt_mister")
    st = klient.town()
    if st.get("modus") == "bot" and not ersetzen:
        raise TownFehler("schon", st.get("name") or "?")
    server, name, schluessel = _zugang(adresse, name)
    d = dict(server=server, schluessel=schluessel, name=name, post=True,
             dm=False)
    d.update(AN.SICHTBAR[sichtbar])
    klient.town_setzen(d)
    _gespeichert(server, name)
    fenster_merken(server, schluessel, pfad)
    return name


def karte_hat_town(wurzel):
    return os.path.exists(os.path.join(wurzel, "frontend", "town.json"))


def anmelden_karte(wurzel, adresse, name, sichtbar="online", pfad=None):
    """Auf eine Karte kommt town.json nur, wenn es dort keine gibt."""
    if not KARTE.ist_mister(wurzel) or KARTE.stand(wurzel)[0] != "da":
        raise TownFehler("kein_dragend")
    if karte_hat_town(wurzel):
        raise TownFehler("schon_karte")
    server, name, schluessel = _zugang(adresse, name)
    d = TOWN.vorgaben()
    d.update(server=server, schluessel=schluessel, name=name, post=True)
    d.update(AN.SICHTBAR[sichtbar])
    if not TOWN.speichern(d, os.path.join(wurzel, "frontend", "town.json")):
        raise TownFehler("speichern")
    _gespeichert(server, name)
    fenster_merken(server, schluessel, pfad)
    return name


def fenster_oeffnen(sprache="de", starten=subprocess.Popen):
    """Das Town-Fenster als eigenes Programm: Es bleibt offen, wenn Dragend
    PC geschlossen wird."""
    if getattr(sys, "frozen", False):
        befehl = [sys.executable, KENNWORT, sprache]
    else:
        befehl = [sys.executable, os.path.abspath(FENSTER.__file__), sprache]
    umgebung = dict(os.environ)
    # sonst nimmt die zweite EXE den Ordner der ersten und verliert ihn,
    # sobald die sich beendet
    umgebung["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return starten(befehl, env=umgebung, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
