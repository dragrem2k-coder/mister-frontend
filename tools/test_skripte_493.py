#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 493: der aufgeraeumte Ordner Scripts (fe/skripte.py).

  1. Was wandert, was bleibt, fremde Dateien.
  2. finden() und der Schalter skripte_alle.
  3. Update, Aufraeumen, Rueckfall: kein Skript geht verloren.
  4. Die Aufrufe in Dragend, Deinstallation, Texte.
  5. "Karte pruefen" in Dragend PC haelt das Weggeraeumte nicht fuer fehlend.
  6. Die Kurzanleitung hat zwei Seiten.
"""
import glob
import os
import re
import shutil
import sys
import tempfile
import zipfile

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
import _harness as H                                      # noqa: E402,F401
import fe.menue_ordnung as O                              # noqa: E402
import fe.rueckfall as RF                                 # noqa: E402
import fe.skripte as SK                                   # noqa: E402
import fe.translations as TR                              # noqa: E402

fehler = []


def check(name, ok, mehr=""):
    print("  %s %s%s" % ("OK   " if ok else "FEHL ", name,
                         "" if ok else "  -> %r" % (mehr,)))
    if not ok:
        fehler.append(name)


T = tempfile.mkdtemp(prefix="skripte493_")
SCR, ORD = os.path.join(T, "Scripts"), os.path.join(T, "frontend")
ABL, FLAG = os.path.join(ORD, "skripte"), os.path.join(ORD, "skripte_alle")
PAKET = sorted(os.path.basename(p)
               for p in glob.glob(os.path.join(_REPO, "Scripts", "*.sh")))
BLEIBT = ["Frontend_Install.sh", "Frontend_Netplay_Einrichten.sh",
          "Frontend_OSD_Beta.sh", "Frontend_Rueckfall.sh",
          "Frontend_Start.sh", "Frontend_Uninstall.sh", "MiSTer_RA.sh"]


def da(ordner):
    return sorted(os.listdir(ordner)) if os.path.isdir(ordner) else []


def lesen(p):
    with open(p, "rb") as f:
        return f.read()


def schreiben(p, daten):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(daten)


def installer():
    """Was jeder Installer tut: alle Skripte des Pakets hinkopieren"""
    os.makedirs(SCR, exist_ok=True)
    for n in PAKET:
        shutil.copy(os.path.join(_REPO, "Scripts", n), os.path.join(SCR, n))


def auf():
    return SK.aufraeumen(SCR, ABL, FLAG)


print("Test 1: was wandert und was bleibt")
check("ohne den Ordner Scripts passiert nichts", auf() == 0 and not da(ABL))
installer()
check("im Paket liegt jedes der acht", set(SK.WEG) <= set(PAKET),
      set(SK.WEG) - set(PAKET))
FREMD = {"update_all.sh": b"#!/bin/bash\nfremd\n",
         "wifi.sh": b"#!/bin/bash\n", "zaparoo.sh": b"\x7fELF\r\n\x00"}
for n, d in FREMD.items():
    schreiben(os.path.join(SCR, n), d)
zeit = os.stat(os.path.join(SCR, "Frontend_Update.sh")).st_mtime
check("acht wandern", auf() == 8)
check("sichtbar bleiben sieben und alles Fremde",
      da(SCR) == sorted(BLEIBT + list(FREMD)), da(SCR))
check("die acht liegen in frontend/skripte", da(ABL) == sorted(SK.WEG), da(ABL))
check("Inhalt und Zeit sind gleich", all(
    lesen(os.path.join(ABL, n)) == lesen(os.path.join(_REPO, "Scripts", n))
    for n in SK.WEG)
    and os.stat(os.path.join(ABL, "Frontend_Update.sh")).st_mtime == zeit)
check("Fremdes ist unveraendert", all(
    lesen(os.path.join(SCR, n)) == d for n, d in FREMD.items()))
check("beim naechsten Start ist nichts zu tun", auf() == 0)
schreiben(os.path.join(SCR, "Frontend_FB_Probe.sh"), b"#!/bin/bash\necho meins\n")
schreiben(os.path.join(SCR, "update_frontend.sh"), b"\x7fELF fremd Frontend_Update.sh")
check("eine fremde Datei mit unserem Namen bleibt liegen", auf() == 0
      and "Frontend_FB_Probe.sh" in da(SCR) and "update_frontend.sh" in da(SCR))
os.remove(os.path.join(SCR, "Frontend_FB_Probe.sh"))
os.remove(os.path.join(SCR, "update_frontend.sh"))
schreiben(os.path.join(SCR, "Frontend_Update.sh"),
          b"#!/bin/bash\n# neu /tmp/frontend.lock\n")
check("nach einem Update gilt die neue Fassung", auf() == 1
      and b"# neu" in lesen(os.path.join(ABL, "Frontend_Update.sh")))

print("Test 2: finden() und der Schalter")
P = os.path.join(SCR, "Frontend_Boxart_Download.sh")
check("weggeraeumt: der neue Ort",
      SK.finden(P, ABL) == os.path.join(ABL, "Frontend_Boxart_Download.sh"))
schreiben(P, b"#!/bin/bash\n")
check("liegt es in Scripts, gilt das", SK.finden(P, ABL) == P)
os.remove(P)
X = os.path.join(SCR, "gibtsnicht.sh")
check("fremde Namen bleiben, wie sie sind", SK.finden(X, ABL) == X)
open(FLAG, "w").close()
schreiben(os.path.join(SCR, "Frontend_Update.sh"), b"#!/bin/bash\n# neuer\n")
check("mit skripte_alle kommt alles zurueck", auf() == 7
      and set(PAKET) <= set(da(SCR)), da(SCR))
check("das Neuere in Scripts wird nicht ueberschrieben",
      lesen(os.path.join(SCR, "Frontend_Update.sh")).endswith(b"# neuer\n"))
check("und bleibt dort", auf() == 0)
os.remove(FLAG)
installer()
auf()

print("Test 3: Update und Rueckfall")
schreiben(os.path.join(ORD, "frontend.py"), b"# 493\n")
schreiben(os.path.join(ORD, "LATEST_BUILD.json"), b'{"build_id": "2026-11-28-493"}')
ZIEL = os.path.join(ORD, "rueckfall")
for namen in (PAKET, None):
    arcs = [a for a, _p in RF.programmdateien(ORD, SCR, namen)
            if a.startswith("Scripts/")]
    soll = set("Scripts/" + n for n in PAKET)
    if namen is None:       # dann nur Frontend_*.sh und was weggeraeumt ist
        soll.discard("Scripts/MiSTer_RA.sh")
    check("die Sicherung nimmt die weggeraeumten mit (%s)"
          % ("Installer" if namen else "von Hand"),
          set(arcs) == soll and len(arcs) == len(set(arcs)),
          soll ^ set(arcs))
D = os.path.join(SCR, "Frontend_Update.sh")
schreiben(D, b"#!/bin/bash\n# beide\n")
check("liegt eins an beiden Orten, zaehlt nur das aus Scripts",
      [p for a, p in RF.programmdateien(ORD, SCR, PAKET)
       if a == "Scripts/Frontend_Update.sh"] == [D])
os.remove(D)
pfad, _g = RF.sichern(ORD, SCR, ZIEL, PAKET)
shutil.rmtree(ABL)
for n in BLEIBT:
    os.remove(os.path.join(SCR, n))
RF.zurueckholen(pfad, ORD, SCR, ZIEL)
check("nach dem Rueckfall liegt wieder alles in Scripts - so findet es "
      "auch eine aeltere Fassung", set(PAKET) <= set(da(SCR)), da(SCR))
check("und Dragend raeumt danach wieder auf", auf() == 8)
check("Fremdes war nie dabei", all(
    lesen(os.path.join(SCR, n)) == d for n, d in FREMD.items()))

print("Test 4: Dragend selbst, Deinstallation, Texte")
q = open(os.path.join(_REPO, "frontend", "frontend.py"), encoding="utf-8").read()
m = re.search(r"    def run_script\(self.*?\n    def ", q, re.S).group(0)
check("run_script() sucht an beiden Orten, bevor es startet",
      0 < m.find("SKRIPT_ORT.finden(path)") < m.find("wrapped = ["))
check("aufgeraeumt wird vor dem ersten Einlesen",
      0 < q.find("SKRIPT_ORT.aufraeumen()") < q.find("self._im_start = False"))
namen = re.findall(r"^import fe\.\w+ as (\w+)", q, re.M)
check("kein Modul in frontend.py ueberdeckt ein anderes",
      len(namen) == len(set(namen)),
      [n for n in set(namen) if namen.count(n) > 1])
gerufen = set(re.findall(r"Frontend_[A-Za-z_]+\.sh", "\n".join(
    z for z in q.splitlines() if "SCRIPTS_DIR" in z or '"Frontend_' in z)))
check("jedes gerufene Skript gibt es", gerufen <= set(PAKET), gerufen)
check("keine Hilfe nennt ein weggeraeumtes Skript im Ordner Scripts",
      not [n for n in SK.WEG if "/media/fat/Scripts/" + n in q])
texte = open(os.path.join(_REPO, "frontend", "fe", "translations.py"),
             encoding="utf-8").read()
check("auch kein Text", not [n for n in SK.WEG
                             if n[:-3] in texte
                             or n[:-3].replace("_", " ") in texte])
un = open(os.path.join(_REPO, "Scripts", "Frontend_Uninstall.sh"),
          encoding="utf-8").read()
check("die Deinstallation nimmt frontend/skripte mit",
      'rm -rf "$FRONTEND_DIR/skripte"' in un)
for n in ("Frontend_Install.sh", "Frontend_Install_Remote.sh",
          "Frontend_Install_Offline.sh"):
    s = open(os.path.join(_REPO, "Scripts", n), encoding="utf-8").read()
    i = s.find("Scripts/", s.find("_ziel=") - 200)
    check("%s kopiert weiter alle" % n, 0 < i and "/Scripts" in s)
for einfach in (False, True):
    O.wege_anpassen(einfach)
    for lang in ("de", "en"):
        t1 = TR.TRANSLATIONS["wizard_wertungen_2"][lang]
        t2 = TR.TRANSLATIONS["zufallszock_pool_keine_spiele"][lang]
        aus = TR.TRANSLATIONS["sys_einf_aus"][lang]
        g = TR.TRANSLATIONS["sys_einf_games" if einfach
                            else "sys_group_games"][lang]
        check("Wege der Einrichtung, %s, %s" % (
            "einfach" if einfach else "voll", lang),
            (aus in t1) == einfach and "System > " + g in t2, (t1, t2))
O.wege_anpassen(False)

print("Test 5: Karte pruefen in Dragend PC")
sys.path.insert(0, os.path.join(_REPO, "pc_tools"))
import dragend_pc_pruefen as PR                           # noqa: E402
ZIP = os.path.join(T, "p.zip")
with zipfile.ZipFile(ZIP, "w") as z:
    for n in PAKET:
        z.write(os.path.join(_REPO, "Scripts", n), "main/Scripts/" + n)
    for n in PR.KARTE.PFLICHT:
        if not n.startswith("Scripts/"):
            z.write(os.path.join(_REPO, *n.split("/")), "main/" + n)
            ziel = os.path.join(T, *n.split("/"))
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            shutil.copy(os.path.join(_REPO, *n.split("/")), ziel)
with zipfile.ZipFile(ZIP) as z:
    check("aufgeraeumt: nichts fehlt", PR.dateien_vergleichen(T, z) == ([], []),
          PR.dateien_vergleichen(T, z))
    os.remove(os.path.join(ABL, "update_frontend.sh"))
    check("der alte Platzhalter darf fehlen",
          PR.dateien_vergleichen(T, z) == ([], []))
    os.remove(os.path.join(ABL, "Frontend_Boxart_Download.sh"))
    schreiben(os.path.join(ABL, "Frontend_Update.sh"), b"#!/bin/bash\nkaputt\n")
    check("wirklich Fehlendes und Kaputtes meldet es weiter",
          PR.dateien_vergleichen(T, z) == (
              ["Scripts/Frontend_Boxart_Download.sh"],
              ["Scripts/Frontend_Update.sh"]), PR.dateien_vergleichen(T, z))

print("Test 6: die Kurzanleitung")
for n in ("Dragend_Kurzanleitung", "Dragend_Quick_Guide_EN"):
    d = lesen(os.path.join(_REPO, "docs", n + ".pdf"))
    check("%s hat genau zwei Seiten" % n,
          len(re.findall(rb"/Type\s*/Page\b", d)) == 2)

shutil.rmtree(T, ignore_errors=True)
print("ALLES OK" if not fehler else "%d FEHLER" % len(fehler))
sys.exit(1 if fehler else 0)
