#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Komplettlauf sucht in kurzen Teilen (Build 417).

NUTZER (Foto von Dragend PC: "Fehler: 192.168.178.160 nicht erreichbar:
timed out"): "Wenn ich das starte kommt der Fehler und der MiSTer friert
quasi bis zu diesem Fehler ein, danach kann ich das Frontend wieder
bedienen".

URSACHE: Build 416 fragte je System cover_stand() ab - bei einem grossen
System rechnete der Server-Faden laenger als die 30 Sekunden des Programms,
und so lange hielt er die GIL fast ununterbrochen: der Hauptfaden des
Frontends kam kaum noch dran.

GEPRUEFT WIRD:
  1. cover_fehlend(): die Teile zusammen ergeben genau cover_stand(); von/
     bis stimmen; ohne Boxart-Download wird gar nicht gesucht; Unsinn
     (negativ, 0, zu gross, bool, keine Zahl, unbekanntes System) wird
     abgelehnt; die Spieleliste wird fuer die Teile gemerkt (einmal
     gelesen) und nach SPIELE_MERKEN neu.
  2. Atempausen: alle COVER_HAPPEN Spiele ein time.sleep - in
     cover_fehlend() UND cover_stand() (Browser, Cover-Seite).
  3. Der echte Server: /api/cover_fehlend, Fehler als 400.
  4. KomplettLauf: fragt in Teilen (SUCH_TEIL), mit Pause dazwischen,
     zaehlt "geprueft"; ein Frontend ohne cover_fehlend (Build 416): klare
     Meldung "ab Build 417", nichts geladen; Fortschrittstext.
"""
import os
import sys
import tempfile
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
_WURZEL = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
sys.path.insert(0, os.path.join(_WURZEL, "pc_tools"))
sys.path.insert(0, os.path.join(_WURZEL, "frontend"))

import fe.verwaltung as VW                               # noqa: E402
import fe.systems as SY                                  # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402
import dragend_pc_arbeit as ARB                          # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="cover_fehlend_")
FAT = os.path.join(TMP, "fat")
A_HD, A_SD = os.path.join(TMP, "art_hd"), os.path.join(TMP, "art_sd")


def datei(p, inhalt=b"x"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)


for i in range(95):
    n = "Spiel %03d (USA)" % i
    datei(os.path.join(FAT, "games", "SNES", n + ".sfc"))
    if i % 3 == 0:
        datei(os.path.join(A_HD, "SNES", n + ".jpg"))
datei(os.path.join(FAT, "games", "SMW_Hacks", "Hack.sfc"))
B = VW.Bestand(list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS),
               lambda: [FAT], art_basen=(A_HD, A_SD))

print("Test 1: cover_fehlend")
ganz = B.cover_stand("SNES")
teile, von, n_teile = [], 0, 0
while True:
    t = B.cover_fehlend("SNES", von, 30)
    n_teile += 1
    check("Teil %d: von/bis" % n_teile, t["von"] == von and t["bis"] ==
          min(95, von + 30) and t["spiele"] == 95 and t["boxart"])
    teile += t["fehlend"]
    von = t["bis"]
    if von >= t["spiele"]:
        break
check("die Teile zusammen = cover_stand (auch die Datenbank je Spiel)",
      teile == ganz["fehlend"] and len(teile) == 63 and n_teile == 4,
      (len(teile), len(ganz["fehlend"]), n_teile))
check("hinter dem Ende: leer", B.cover_fehlend("SNES", 500, 30)["fehlend"]
      == [] and B.cover_fehlend("SNES", 500, 30)["bis"] == 500)
gefragt = []
_da = B._cover_da
B._cover_da = lambda sk, n: (gefragt.append(n), _da(sk, n))[1]
hacks = [s["key"] for s in B.uebersicht() if not B.boxart_moeglich(s["key"])]
t = B.cover_fehlend(hacks[0], 0, 100) if hacks else None
check("ohne Boxart-Download: gar nicht gesucht", t is not None
      and t["boxart"] is False and t["fehlend"] == [] and gefragt == [],
      (hacks, t))
B._cover_da = _da
for a in ((-1, 10), (0, 0), (0, B.FEHLEND_TEIL_MAX + 1), (True, 10),
          (0, False), ("0", 10)):
    try:
        B.cover_fehlend("SNES", *a)
        check("Unsinn %r: abgelehnt" % (a,), False)
    except ValueError:
        check("Unsinn %r: abgelehnt" % (a,), True)
try:
    B.cover_fehlend("GIBTSNICHT", 0, 10)
    check("unbekanntes System: abgelehnt", False)
except ValueError:
    check("unbekanntes System: abgelehnt", True)
B2 = VW.Bestand(list(SY.GAME_SYSTEMS), lambda: [FAT], art_basen=(A_HD, A_SD))
gelesen = []
_sp = B2.spiele
B2.spiele = lambda sk: (gelesen.append(sk), _sp(sk))[1]
for v in (0, 30, 60, 90):
    B2.cover_fehlend("SNES", v, 30)
check("Spieleliste fuer die Teile einmal gelesen", gelesen == ["SNES"],
      gelesen)
uhr = [1000.0]
_mono = VW.time.monotonic
VW.time.monotonic = lambda: uhr[0]
try:
    B2._spiele_merk = {}
    B2.cover_fehlend("SNES", 0, 30)
    uhr[0] += B2.SPIELE_MERKEN + 1
    B2.cover_fehlend("SNES", 30, 30)
finally:
    VW.time.monotonic = _mono
check("nach SPIELE_MERKEN neu gelesen", gelesen == ["SNES"] * 3, gelesen)

print("Test 2: Atempausen")
pausen = []
_sleep = VW.time.sleep
VW.time.sleep = pausen.append
try:
    B.cover_fehlend("SNES", 0, 95)
    p1 = list(pausen)
    pausen[:] = []
    B.cover_stand("SNES")
    p2 = list(pausen)
finally:
    VW.time.sleep = _sleep
# Build 423: das Einlesen der Liste (spiele()) gibt zusaetzlich alle
# LISTE_HAPPEN Spiele LISTE_PAUSE ab - hier zaehlen die Cover-Pausen.
p1 = [x for x in p1 if x == B.COVER_PAUSE]
p2 = [x for x in p2 if x == B.COVER_PAUSE]
check("alle COVER_HAPPEN Spiele eine Pause (cover_fehlend)",
      p1 == [B.COVER_PAUSE] * (95 // B.COVER_HAPPEN), p1)
check("auch in cover_stand (Browser, Cover-Seite)",
      p2 == [B.COVER_PAUSE] * (95 // B.COVER_HAPPEN), p2)
check("Pause und Happen vernuenftig", 0 < B.COVER_PAUSE <= 0.01
      and 5 <= B.COVER_HAPPEN <= 100)

print("Test 3: der echte Server")
V = VW.Verwaltung(B, port=0, host="127.0.0.1", pin_fn=lambda: None,
                  profil_fn=lambda: "hd")
V.start()
K = NETZ.Klient("127.0.0.1", V.port)
try:
    r = K.cover_fehlend("SNES", 30, 30)
    check("/api/cover_fehlend", r["von"] == 30 and r["bis"] == 60
          and r["fehlend"] == ganz["fehlend"][20:40], (r["von"], r["bis"]))
    for pfad in ("/api/cover_fehlend?sys=SNES&von=x&anzahl=3",
                 "/api/cover_fehlend?sys=SNES&von=0&anzahl=0",
                 "/api/cover_fehlend?sys=XX&von=0&anzahl=3"):
        try:
            K.json("GET", pfad)
            check("%s: 400" % pfad, False)
        except NETZ.Fehler as e:
            check("%s: 400" % pfad, e.status == 400, e.status)

    print("Test 4: KomplettLauf")
    anfragen = []

    class Zaehl(NETZ.Klient):
        def cover_fehlend(self, sk, von, anzahl):
            anfragen.append((sk, von, anzahl))
            return NETZ.Klient.cover_fehlend(self, sk, von, anzahl)

        def systeme(self):
            return [s for s in NETZ.Klient.systeme(self)
                    if s["key"] in ("SNES", "SMW_HACKS", "SMW_Hacks")]
    pausen_pc = []
    L = ARB.KomplettLauf(Zaehl("127.0.0.1", V.port), prozesse=0,
                         holen=lambda *a, **k: (_ for _ in ()).throw(
                             OSError("kein Netz im Test")),
                         schlaf=pausen_pc.append)
    L.SUCH_TEIL = 40
    L.AUFTRAG_WARTEN = 0.5
    L.starten()
    L.warten(60)
    st = L.stand()
    snes = [a for a in anfragen if a[0] == "SNES"]
    check("SNES in Teilen zu SUCH_TEIL, Pause dazwischen",
          snes == [("SNES", 0, 40), ("SNES", 40, 40), ("SNES", 80, 40)]
          and pausen_pc[:2] == [ARB.KomplettLauf.SUCH_PAUSE] * 2,
          (snes, pausen_pc[:3]))
    check("'geprueft' zaehlt die Spiele", st["geprueft"] >= 95,
          st.get("geprueft"))
    check("gesucht wurde fertig (danach laden)", st["sys_fertig"]
          == st["sys_gesamt"] and st["gesamt"] > 0, st)

    class Alt(NETZ.Klient):
        def cover_fehlend(self, *a):
            raise NETZ.Veraltet("zu alt", 404)
    L2 = ARB.KomplettLauf(Alt("127.0.0.1", V.port), prozesse=0)
    L2.starten()
    L2.warten(30)
    st2 = L2.stand()
    check("Frontend ohne cover_fehlend: 'ab Build 417', nichts geladen",
          st2["phase"] == "fehler" and "ab Build 417" in st2["fehlertext"]
          and st2["geladen"] == 0, st2.get("fehlertext"))
finally:
    V.stop()

import dragend_pc as PC                                  # noqa: E402
txt, n, g = PC.fortschritt_text("komplett", {
    "abschnitt": "suchen", "sys_fertig": 3, "sys_gesamt": 9,
    "geprueft": 1234}, PC.TEXTE["de"])
check("Fortschritt: Systeme und gepruefte Spiele",
      (n, g) == (3, 9) and "1234" in txt, txt)
txt_en = PC.fortschritt_text("komplett", {"abschnitt": "suchen",
                                          "geprueft": 5}, PC.TEXTE["en"])[0]
check("englisch ebenso", "5 games checked" in txt_en, txt_en)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
os._exit(0)
