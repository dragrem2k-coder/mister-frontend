#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der zweite Kern fuer die Namensverzeichnisse (Build 446).

Gestartet von fe/index_helfer.py. Je Zeile auf der Eingabe ein Auftrag,
je Zeile auf der Ausgabe eine Antwort, beides JSON:

    {"nr": 7, "art": "art", "ordner": "/media/.../ARCADE", "speicher": "..."}
    {"nr": 7, "status": "ok", "datei": "...", "kennung": "...", "neu": true}

    status  ok      das Verzeichnis liegt in "datei"
            klein   lohnt nicht, der Frager liest den Ordner selbst
            leer    keine Bilder darin
            fehler  der Ordner liess sich nicht lesen ("errno")

Gelesen werden nur Namen, geschrieben nur in den Speicherordner (geht das
nicht: /tmp). Kommt eine Weile nichts mehr, beendet er sich - der naechste
Auftrag startet ihn neu. Ebenso, wenn das Frontend weg ist (die Eingabe
ist dann zu Ende)."""
import json
import os
import select
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fe.namensindex as NIDX                                   # noqa: E402

RUHE_S = 30.0
AUSWEICH = "/tmp/dragend_index"


def bearbeiten(auftrag, ausweich=AUSWEICH):
    art, ordner = auftrag["art"], auftrag["ordner"]
    try:
        alle = os.listdir(ordner)
    except OSError as e:
        return {"status": "fehler", "errno": e.errno or 0}
    if len(alle) < NIDX.AB_NAMEN:
        return {"status": "klein"}
    soll = NIDX.kennung(art, ordner, alle)
    orte = [NIDX.datei_fuer(s, art, ordner)
            for s in (auftrag["speicher"], ausweich)]
    for datei in orte:
        if NIDX.gilt(datei, soll):
            return {"status": "ok", "datei": datei, "kennung": soll,
                    "neu": False}
    idx = NIDX.bauen(art, ordner, alle)
    if not idx:
        return {"status": "leer"}
    for datei in orte:
        try:
            NIDX.speichern(datei, soll, idx)
        except OSError:
            continue
        return {"status": "ok", "datei": datei, "kennung": soll, "neu": True}
    return {"status": "klein"}


def zeilen(fd, ruhe):
    """Die Zeilen der Eingabe - bis sie endet oder `ruhe` Sekunden lang
    keine kommt."""
    rest = b""
    while True:
        while b"\n" in rest:
            zeile, rest = rest.split(b"\n", 1)
            yield zeile
        if not select.select([fd], [], [], ruhe)[0]:
            return
        stueck = os.read(fd, 65536)
        if not stueck:
            return
        rest += stueck


def main():
    try:
        os.nice(10)                  # Vorarbeit: jeder andere geht vor
    except OSError:
        pass
    for zeile in zeilen(0, RUHE_S):
        nr = None
        try:
            auftrag = json.loads(zeile.decode("ascii"))
            nr = auftrag.get("nr")
            antwort = bearbeiten(auftrag)
        except Exception as e:                           # noqa: BLE001
            antwort = {"status": "klein", "grund": "%s: %s"
                       % (type(e).__name__, e)}
        antwort["nr"] = nr
        try:
            os.write(1, json.dumps(antwort).encode("ascii") + b"\n")
        except OSError:
            return


if __name__ == "__main__":
    main()
