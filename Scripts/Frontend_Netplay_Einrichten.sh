#!/bin/bash
# ============================================================
# Netplay (misternetplay v0.8) in einem Rutsch einrichten - Build 425.
# Spielt die Netplay-Dateien auf die Karte (jede gegen ihre Pruefsumme
# geprueft), traegt Adresse, Schluessel und Namen in netplay.ini ein und
# schaltet auf Wunsch Netplay ein (netplay_on, Neustart).
# Braucht eine Tastatur am MiSTer. Startbar aus dem OSD (Scripts) oder in
# Dragend unter System -> Scripts.
# ============================================================
PY=/media/fat/frontend/mister_netplay_einrichten.py
if [ ! -f "$PY" ]; then
    echo "Dragend fehlt oder ist zu alt (Build 425 noetig): $PY"
    exit 1
fi
exec /usr/bin/python3 "$PY"
