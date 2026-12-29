#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Spielanleitungen und Heft-Tests fuer Dragend PC (Build 480).

  liste()     die Spiele eines Systems, je mit der Art ihrer Anleitung
  spiel()     Groesse der Anleitung und die Adresse bei kultboy.com
  teil()      ein Stueck der Anleitung

Welche Anleitung zu welchem Spiel gehoert, entscheidet wie am Fernseher
fe/anleitung.py. Der PC nennt nur System und Name, nie einen Weg: So kommt
nichts anderes heraus als eine Anleitung.

Von kultboy.com wird hier nichts geladen. Der PC oeffnet die Adresse im
Browser, denn Programme weist die Seite derzeit ab (Cloudflare).
"""
import os
import time

from fe import anleitung as ANL
from fe import kultboy as KB
from fe.art import vergleichsname_gemerkt

TEIL_MAX = 1024 * 1024
HAPPEN, PAUSE = 64, 0.002        # wie Bestand.LISTE_HAPPEN: Dragend zuerst


def liste(spiele, sk):
    """[[Name, Anzeige, "pdf" | "txt" | "md" | ""]], jeder Name einmal."""
    ANL.vergessen(sk)            # vielleicht liegen neue da
    idx = ANL._index(sk)
    raus, gesehen = [], set()
    for n, s in enumerate(spiele, 1):
        if not n % HAPPEN:
            time.sleep(PAUSE)
        name = s["name"]
        if name in gesehen:
            continue
        gesehen.add(name)
        pfad = idx and (idx.get(name) or idx.get(
            vergleichsname_gemerkt(name)))
        raus.append([name, s["anzeige"], os.path.splitext(
            pfad)[1].lower()[1:] if pfad else ""])
    return raus


def kultboy_adresse(sk, name):
    """Die Seite des Spiels, wenn Dragend sie schon kennt, sonst die Suche
    im passenden System."""
    nr = KB.zuordnung(sk, name)
    if nr:
        return KB.uebersicht_url(nr)
    return KB.such_url(name, (KB.systemnummern(sk) or (99,))[0])


def _pfad(sk, name):
    p = ANL.anleitung_finden(sk, name)
    if not p or not os.path.isfile(p):
        raise ValueError("keine Anleitung")
    return p


def spiel(sk, name):
    if not sk or not name:
        raise ValueError("Angaben ungueltig")
    raus = {"kultboy": kultboy_adresse(sk, name), "anleitung": None}
    try:
        p = _pfad(sk, name)
        raus["anleitung"] = {"groesse": os.path.getsize(p),
                             "art": os.path.splitext(p)[1].lower()[1:]}
    except (OSError, ValueError):
        pass
    return raus


def teil(sk, name, von):
    """Hoechstens TEIL_MAX Bytes ab von. Leer heisst: zu Ende."""
    if von < 0:
        raise ValueError("Angaben ungueltig")
    with open(_pfad(sk, name), "rb") as f:
        f.seek(von)
        return f.read(TEIL_MAX)
