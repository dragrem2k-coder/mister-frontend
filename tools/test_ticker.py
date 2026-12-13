#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der Town-Ticker unten auf der Hauptseite (Build 413).

NUTZER (Town-Ideen mit Beispielbildern): "4 und 5 machen wir" - Nummer 4
war der Live-Ticker: unten auf der Hauptseite laeuft durch, was in der
Town passiert, eine Meldung nach der anderen.

GEPRUEFT WIRD:
  1. fe/town.py, ticker_auswahl(): neueste zuerst, ohne die eigenen (auch
     anders geschrieben), nur die letzten TICKER_STUNDEN, nur bekannte
     Arten, hoechstens TICKER_MAX, gesaeubert.
  2. Town.ticker_holen(): ohne Schalter oder ohne Bot kein Netz und eine
     leere Liste; mit beidem die Auswahl; Netz weg -> die alte bleibt;
     ticker_stand zaehlt nur echte Aenderungen.
  3. Zeichnen: auf 640x480, 1280x720 und 1920x1080 in allen sechs
     Ansichten der Hauptseite steht der Ticker NUR im Band des unteren
     Rands - und dort stand vorher nichts; auf der Roehre gar nicht; nicht
     in der Spieleliste; jede Art (auch unbekannte Felder) ohne Absturz.
  4. Der Takt: naechste Meldung erst nach TICKER_SEK, nur im Leerlauf, nur
     auf der Hauptseite; eine neue Liste faengt vorne an; ein Teil-
     Neuaufbau zeigt dieselbe Meldung (der Index haengt nicht an der Uhr).
  5. Schalter: Systemmenue (nur mit Bot), Verwaltung (Haekchen, gespeichert),
     Vorgabe AUS; die Hauptschleife ruft den Takt.
"""
import json
import os
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.town as TOWN                                   # noqa: E402
import fe.settings as S                                  # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="ticker_")
JETZT = 1_800_000_000.0


def ev(art, name, text, vor_min):
    return {"id": 1, "zeit": JETZT - vor_min * 60, "art": art,
            "name": name, "text": text}


print("Test 1: ticker_auswahl()")
eintraege = [  # wie vom Bot: aelteste zuerst
    ev("spielt", "Alt", "Zelda (SNES)", 13 * 60),
    ev("tag", "Bot", "x", 30),
    ev("spielt", "Dragrem", "Mario (SNES)", 20),
    ev("erfolg", "Anna", "Erster Stern (+5) - Mario", 15),
    ev("wertung", "Ben", "F-Zero (SNES): 88 %", 10),
    ev("quiz", "Cleo", "1230 (8/10)", 5),
    ev("nachricht", "dragrem", "hallo", 3),
    ev("discord", "Dora", "Hi\nzusammen", 1),
]
aus = TOWN.ticker_auswahl(eintraege, "Dragrem", JETZT)
check("neueste zuerst, ohne eigene (auch klein), ohne alte und fremde Arten",
      [e["name"] for e in aus] == ["Dora", "Cleo", "Ben", "Anna"],
      [e["name"] for e in aus])
check("Felder art/name/text, Text gesaeubert (kein Zeilenumbruch)",
      set(aus[0]) == {"art", "name", "text"} and "\n" not in aus[0]["text"],
      aus[0])
viele = [ev("spielt", "S%d" % i, "Spiel %d (NES)" % i, 60 - i)
         for i in range(30)]
aus = TOWN.ticker_auswahl(viele, "", JETZT)
check("hoechstens TICKER_MAX, die neuesten",
      len(aus) == TOWN.TICKER_MAX and aus[0]["name"] == "S29")
check("Unsinn uebergangen", TOWN.ticker_auswahl(
    [None, 5, {"art": "spielt"}, {"art": "spielt", "zeit": "x",
                                  "name": "A"},
     {"art": "spielt", "zeit": JETZT, "name": ""}], "", JETZT) == [])
check("leer/None", TOWN.ticker_auswahl(None, None, JETZT) == [])

print("Test 2: Town.ticker_holen()")
PFAD = os.path.join(TMP, "town.json")


def einstellen(**k):
    d = TOWN.vorgaben()
    d.update(k)
    TOWN.speichern(d, PFAD)


tw = TOWN.Town(pfad=PFAD)
gefragt = []


def verlauf_ok(**kw):
    gefragt.append(1)
    return True, eintraege


tw.verlauf = verlauf_ok
einstellen(webhook="", server="http://127.0.0.1:8091",
           schluessel="A" * 30, name="Dragrem", ticker=False)
check("Schalter aus: kein Netz, leere Liste, kein neuer Stand",
      tw.ticker_holen(jetzt=JETZT) == [] and not gefragt
      and tw.ticker_stand == 0)
einstellen(server="", schluessel="", ticker=True,
           # zusammengesetzt: test_town.py sucht im Repo nach echten
           # Webhook-Adressen
           webhook="https://discord.com/api/" + "webhooks/" + "1" * 18
           + "/" + "b" * 60)
check("ohne Bot (nur Webhook): kein Netz", tw.ticker_holen(jetzt=JETZT) == []
      and not gefragt)
einstellen(server="http://127.0.0.1:8091", schluessel="A" * 30,
           name="Dragrem", ticker=True)
liste = tw.ticker_holen(jetzt=JETZT)
check("an und Bot: die Auswahl, Stand +1",
      [e["name"] for e in liste] == ["Dora", "Cleo", "Ben", "Anna"]
      and tw.ticker_stand == 1 and tw.ticker is liste)
tw.ticker_holen(jetzt=JETZT)
check("dieselbe Liste: Stand bleibt", tw.ticker_stand == 1)
tw.verlauf = lambda **kw: (False, 0)
check("Netz weg: alte Liste bleibt", tw.ticker_holen(jetzt=JETZT) == liste
      and tw.ticker_stand == 1)
einstellen(server="http://127.0.0.1:8091", schluessel="A" * 30,
           name="Dragrem", ticker=False)
check("ausgeschaltet: Liste leer, Stand +1",
      tw.ticker_holen(jetzt=JETZT) == [] and tw.ticker_stand == 2)
check("Vorgabe AUS, steht in SCHALTER",
      TOWN.vorgaben()["ticker"] is False and "ticker" in TOWN.SCHALTER)

print("Test 3: Zeichnen")
S.ANSICHT_HAUPT_FILE = os.path.join(TMP, "ansicht_haupt.txt")
S.PULSE_EFFECT_DISABLED_FLAG = os.path.join(TMP, "kein_puls")
open(S.PULSE_EFFECT_DISABLED_FLAG, "w").close()
EINTRAG = [{"art": "quiz", "name": "Cleo", "text": "1230 (8/10)"},
           {"art": "wertung", "name": "Ben", "text": "F-Zero (SNES): 88 %"}]


def seite(w, h, ansicht):
    S.ansicht_haupt_schreiben(ansicht)
    H._zwischenspeicher_leeren()
    H.set_screen(w, h)
    f = H.make_frontend(page=0)
    f._ansicht_haupt = None
    f._last_input_time = 0
    f.town.ticker = []
    return f


def bild(f):
    f._force_full_redraw = True
    f.draw()
    return bytes(f.fb.buf)


def zeilen_diff(a, b, stride):
    raus = set()
    for y in range(len(a) // stride):
        if a[y * stride:(y + 1) * stride] != b[y * stride:(y + 1) * stride]:
            raus.add(y)
    return raus


for (w, h) in ((640, 480), (1280, 720), (1920, 1080)):
    for ansicht in S.ANSICHTEN_HAUPT:
        if ansicht in S.ANSICHTEN_HAUPT_NUR_HD and w < 1280:
            continue
        f = seite(w, h, ansicht)
        ohne = bild(f)
        L = f.layout_cats()
        band = f._town_ticker_band(L)
        if band is None:
            check("%dx%d %s: Band passt" % (w, h, ansicht), False)
            continue
        x0, y0, bw, ls = band
        stride = f.fb.stride
        # stand in diesen Zeilen schon etwas? Vergleich mit dem leeren
        # Hintergrund
        leer = None
        f.fb.clear(fm.C_BG)
        leer = bytes(f.fb.buf)
        frei = all(ohne[y * stride:(y + 1) * stride]
                   == leer[y * stride:(y + 1) * stride]
                   for y in range(y0, y0 + 8 * ls))
        f.town.ticker = EINTRAG
        f._ticker_i = 0
        mit = bild(f)
        diff = zeilen_diff(ohne, mit, stride)
        innen = diff and min(diff) >= y0 and max(diff) < y0 + 8 * ls
        # und waagerecht im Rand
        spalten = set()
        for y in diff:
            z0, z1 = ohne[y * stride:(y + 1) * stride], \
                mit[y * stride:(y + 1) * stride]
            for x in range(0, w):
                if z0[x * 4:x * 4 + 3] != z1[x * 4:x * 4 + 3]:
                    spalten.add(x)
        waag = spalten and min(spalten) >= x0 and max(spalten) < x0 + bw
        check("%dx%d %s: nur im Band (y %d..%d), dort stand nichts"
              % (w, h, ansicht, y0, y0 + 8 * ls),
              bool(innen) and bool(waag) and frei,
              (sorted(diff)[:2], sorted(diff)[-1:], frei,
               min(spalten) if spalten else None,
               max(spalten) if spalten else None))
        check("%dx%d %s: unter der Statuszeile, im Bild"
              % (w, h, ansicht), y0 >= h - L["oy"] and y0 + 8 * ls <= h)

f = seite(320, 240, "liste")
ohne = bild(f)
f.town.ticker = EINTRAG
check("Roehre (320x240): kein Ticker", bild(f) == ohne
      and f._town_ticker_band(f.layout_cats()) is None)
H.set_screen(1280, 720)
f = H.make_frontend(page=1)
f.town.ticker = []
f._force_full_redraw = True
f.draw()
ohne = bytes(f.fb.buf)
f.town.ticker = EINTRAG
f._force_full_redraw = True
f.draw()
check("Spieleliste: kein Ticker", bytes(f.fb.buf) == ohne)

f = seite(1280, 720, "liste")
ok = True
for art in ("spielt", "erfolg", "netplay", "wertung", "quiz", "nachricht",
            "discord", "unbekannt"):
    for text in ("Zelda (SNES)", "x", "", None, "F-Zero (SNES): 88 %",
                 "99 (3/10)", "A" * 400):
        f.town.ticker = [{"art": art, "name": "N" * 40, "text": text}]
        try:
            bild(f)
        except Exception as e:                           # noqa: BLE001
            ok = False
            print("     ", art, repr(text), e)
check("jede Art und jeder Text: kein Absturz", ok)
zeile, _farbe = f._town_ereignis("quiz", "Cleo", "1230 (8/10)")
check("Quiz-Zeile in eigener Sprache",
      zeile == fm.t("town_f_quiz", "Cleo",
                    fm.t("town_quiz_text", 1230, 8, 10)), zeile)
check("Wertung: Prozent nach vorn",
      f._town_ereignis("wertung", "Ben", "F-Zero (SNES): 88 %")[0]
      == fm.t("town_f_wertung_pz", "Ben", 88, "F-Zero (SNES)"))
check("Quiz-Text: Unsinn bleibt, wie er ist",
      f._town_quiz_text("abc") == "abc" and f._town_quiz_text(None) == "")

print("Test 4: der Takt")
f = seite(1280, 720, "liste")
gezeichnet = []
_echt_draw = f.draw
f.draw = lambda *a, **k: (gezeichnet.append(1), _echt_draw(*a, **k))
f.town.ticker = list(EINTRAG)
f.town.ticker_stand = 1
H.NOW[0] += 100
f._last_input_time = H.NOW[0] - 5
check("neue Liste: gezeichnet, vorne angefangen",
      f._town_ticker_takt() and f._ticker_i == 0 and len(gezeichnet) == 1)
check("gleich danach: nichts", not f._town_ticker_takt()
      and len(gezeichnet) == 1)
H.NOW[0] += f.TICKER_SEK
check("nach TICKER_SEK: die naechste", f._town_ticker_takt()
      and f._ticker_i == 1 and len(gezeichnet) == 2)
erste = f._town_ticker_eintrag()
H.NOW[0] += f.TICKER_SEK
f._last_input_time = H.NOW[0] - 0.2
check("eben eine Taste gedrueckt: wartet", not f._town_ticker_takt()
      and f._ticker_i == 1)
H.NOW[0] += 2
check("dann ja (und reihum wieder die erste)", f._town_ticker_takt()
      and f._town_ticker_eintrag() == EINTRAG[0] and erste == EINTRAG[1])
f.page = 1
H.NOW[0] += f.TICKER_SEK
n = len(gezeichnet)
check("Spieleliste: nichts", not f._town_ticker_takt()
      and len(gezeichnet) == n)
f.town.ticker_stand = 2
f._ticker_i = 1
check("neue Liste unterwegs: gemerkt, beginnt vorn", not f._town_ticker_takt()
      and f._ticker_gezeigt == 2 and f._ticker_i == 0)
f.page = 0
f.town.ticker = [EINTRAG[0]]
f.town.ticker_stand = 3
H.NOW[0] += 100
check("eine einzige Meldung: einmal zeichnen, dann Ruhe",
      f._town_ticker_takt() and not f._town_ticker_takt()
      and (H.NOW.__setitem__(0, H.NOW[0] + 100) or True)
      and not f._town_ticker_takt())
f.town.ticker = []
f.town.ticker_stand = 4
check("Liste leer (ausgeschaltet): einmal neu zeichnen",
      f._town_ticker_takt() and not f._town_ticker_takt())
quelle = open(H.FRONTEND_PY, encoding="utf-8").read()
check("die Hauptschleife ruft den Takt",
      "self._town_ticker_takt()" in H.nur_code(
          H.koerper(quelle, "next_action", "Frontend")))
check("Index haengt nicht an der Uhr (Teil-Neuaufbau zeigt dasselbe)",
      "monotonic" not in H.nur_code(H.koerper(
          quelle, "_town_ticker_zeichnen", "Frontend"))
      and "monotonic" not in H.nur_code(H.koerper(
          quelle, "_town_ticker_eintrag", "Frontend")))

print("Test 5: Schalter")
import fe.menu as MENU                                   # noqa: E402
_laden = TOWN.laden
try:
    TOWN.laden = lambda pfad=None: dict(TOWN.vorgaben(), server="http://x:1",
                                        schluessel="A" * 30)
    texte = json.dumps(MENU.system_items(), default=str)
    mit_bot = "town_ticker_an" in texte and "town_quiz" in texte
    TOWN.laden = lambda pfad=None: dict(TOWN.vorgaben())
    texte = json.dumps(MENU.system_items(), default=str)
    ohne_bot = "town_ticker_an" not in texte and "town_quiz" in texte
finally:
    TOWN.laden = _laden
check("Systemmenue: Ticker nur mit Bot, Quiz immer", mit_bot and ohne_bot)
html = open(os.path.join(os.path.dirname(H.FRONTEND_PY), "verwaltung.html"),
            encoding="utf-8").read()
check("Verwaltung: Haekchen, gezeigt und gespeichert, Texte de/en",
      'id="town-ticker"' in html and '$("town-ticker").checked = !!j.ticker'
      in html and 'ticker:$("town-ticker").checked' in html
      and html.count("town_ticker:") == 2)
quelle_h = H.nur_code(H.koerper(quelle, "_town_ticker_band", "Frontend"))
check("Band nur ab 640 Punkten", "W < 640" in quelle_h)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
