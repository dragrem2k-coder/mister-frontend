#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tafel und Town-Fenster als Bild (Build 409).

NUTZER: "die tafel vom dragend town am mister sieht noch etwas
langweilig aus ... genauso town fenster" - aus fuenf Entwuerfen gewaehlt:
"dann nehmen wir a bei der tafel auch a ... fehlerfrei".

Geprueft wird:
  1. Tafel ab 640 Breite (640x480, 1280x720, 1920x1080): Kopfband,
     "Jetzt am MiSTer" mit Name, Spiel, System und Minuten, Spielzeit mit
     Pegel, RA-Erfolge (1 Erfolg / n Erfolge / ohne Anzahl), Stempel
     "Wochensieger"; viele Spieler: "+n weitere"; leere Listen: Hinweise
     statt Stempel; Unsinn vom Bot: kein Absturz.
  2. Kein Text ragt ueber den Bildschirmrand - bei keiner Aufloesung.
  3. Auf der Roehre (320x240) bleibt die Textseite; scheitert das
     Zeichnen, ebenfalls.
  4. Town-Fenster: Ereignisse mit Symbol und Systemfarbe, Nachrichten als
     Blasen (die eigenen rechts), Tagestrenner, langer Text umbrochen,
     zu lange Ereignisse mit "~", unbekannte Arten weggelassen.
  5. Blaettern: in Bloecken, ganz zurueck zeigt den ersten Eintrag.
  6. Seitenleiste: wer online ist (aus dem Herzschlag), Post; ohne
     bekannte Liste nichts Falsches; beim Oeffnen einmal frisch geholt.
  7. Die Tastenlogik des Fensters (hoch/runter/zurueck) mit der neuen
     Ansicht; scheitert das Zeichnen, die alte Textseite.
  8. fe/town.py: online_saeubern() und online_holen() merken die Liste.

Ausfuehren:
    python3 tools/test_town_bild.py
"""
import os
import sys
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.town as TOWN                                   # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


JETZT = time.time()
TAFEL = {
    "andere": 2, "post_neu": 1,
    "online": [
        {"name": "Sute", "zustand": "spielt", "spiel": "Super Mario World",
         "system": "SNES", "sekunden": 24 * 60 + 5},
        {"name": "Cirdan", "zustand": "spielt", "spiel": "",
         "system": "", "sekunden": 30},
        {"name": "Mira", "zustand": "spielt", "spiel": "Sonic the Hedgehog",
         "system": "Mega Drive", "sekunden": 6 * 60},
        {"name": "Dragrem", "zustand": "menue", "spiel": "", "system": "",
         "sekunden": 0}],
    "woche": [{"name": "Dragrem", "sekunden": 24000},
              {"name": "Sute", "sekunden": 11100},
              {"name": "Cirdan", "sekunden": 6300}],
    "erfolge": [{"name": "Cirdan", "punkte": 85, "anzahl": 9},
                {"name": "Sute", "punkte": 10, "anzahl": 1},
                {"name": "Alt", "punkte": 5}],
}


class TownAttrappe(object):
    def __init__(self, tafel=None, verlauf=None, online=None, post=None,
                 name="Dragrem"):
        self._tafel = tafel
        self._verlauf = verlauf
        self.online_liste = online
        self.post_neu = post
        self.name = name
        self.online_geholt = 0

    def einstellungen(self):
        return {"name": self.name, "server": "https://x.ts.net",
                "schluessel": "k" * 32}

    def tafel(self, **kw):
        return (True, self._tafel) if self._tafel is not None else (False, 0)

    def verlauf(self, **kw):
        return (True, self._verlauf) if self._verlauf is not None \
            else (False, 0)

    def online_holen(self, **kw):
        self.online_geholt += 1
        self.online_liste = [{"name": "Frisch", "zustand": "menue",
                              "spiel": "", "system": ""}]
        return 0


def frontend(w, h, town):
    H.set_screen(w, h)
    f = H.make_frontend(page=0)
    f.town = town
    f._town_bot = lambda: True
    texte = []
    echt = f.fb.text

    def aufzeichnen(x, y, s, scale=2, fg=None, bg=None, *a, **k):
        texte.append((x, y, s, scale, fg))
        return echt(x, y, s, scale, fg, bg, *a, **k)
    f.fb.text = aufzeichnen
    return f, texte


def im_bild(f, texte):
    raus = []
    for x, y, s, scale, _fg in texte:
        if x < 0 or y < 0 or x + len(s) * 8 * scale > f.fb.width \
                or y + 8 * scale > f.fb.height:
            raus.append((x, y, s, scale))
    return raus


def nur(texte):
    return [z[2] for z in texte]


print("Test 1 und 2: die Tafel ab 640 Breite")
for w, h in ((640, 480), (1280, 720), (1920, 1080)):
    f, texte = frontend(w, h, TownAttrappe(tafel=TAFEL))
    seiten = []
    f._textseite = lambda titel, zeilen, hint=None: seiten.append(
        [z[0] for z in zeilen])
    f.inp.read_action = lambda timeout=None: "back"
    f.town_tafel_bildschirm()
    alles = nur(texte)
    lab = "%dx%d" % (w, h)
    check(lab + ": als Bild gezeichnet (nach 'holt' keine Textseite)",
          len(seiten) == 1 and seiten[0] == [fm.t("town_tafel_holt")],
          seiten)
    check(lab + ": Kopfband, Jetzt am MiSTer, Wochenliste, Erfolge",
          "DRAGEND TOWN" in alles
          and fm.t("town_tafel_jetzt").upper() in alles
          and fm.t("town_tafel_woche").upper() in alles
          and fm.t("town_tafel_erfolge").upper() in alles
          and any(fm.t("town_tafel_kopf", 0, 4).split("*")[1].strip()
                  in z for z in alles), alles[:6])
    check(lab + ": Spieler mit Spiel, System, Minuten; Menue; am MiSTer",
          "SUTE" in alles and any(z.startswith("Super Mario World")
                                  for z in alles)
          and any("SNES" in z and fm.t("town_tafel_min", 24) in z
                  for z in alles)
          and fm.t("town_tafel_im_menue") in alles
          and fm.t("town_tafel_am_mister") in alles)
    check(lab + ": langer Systemname: System und Minuten trotzdem da",
          any("Mega Drive" in z and fm.t("town_tafel_min", 6) in z
              for z in alles), [z for z in alles if "Mega" in z])
    check(lab + ": Spielzeit als h:mm, Erfolge 1/n/ohne Anzahl",
          "6:40 h" in alles and "3:05 h" in alles
          and fm.t("town_tafel_pkt", 85, 9) in alles
          and fm.t("town_tafel_pkt_1", 10) in alles
          and fm.t("town_tafel_pkt_0", 5) in alles)
    check(lab + ": Stempel Wochensieger", fm.t("town_tafel_koenig").upper()
          in alles and "DRAGREM" in alles)
    check(lab + ": kein Text ueber den Rand", not im_bild(f, texte),
          im_bild(f, texte)[:3])

# viele Spieler
viele = dict(TAFEL, online=[{"name": "Spieler %02d" % i, "zustand": "spielt",
                             "spiel": "Ein sehr langer Spielname " * 4,
                             "system": "Mega Drive", "sekunden": 600}
                            for i in range(25)])
for w, h in ((640, 480), (1920, 1080)):
    f, texte = frontend(w, h, TownAttrappe(tafel=viele))
    f.inp.read_action = lambda timeout=None: "back"
    f.town_tafel_bildschirm()
    alles = nur(texte)
    weitere = [z for z in alles if z.startswith("+")]
    gezeigt = sum(1 for z in alles if z.startswith("SPIELER"))
    check("%dx%d: 25 Spieler - so viele wie passen, dann '+n weitere'"
          % (w, h), weitere and weitere[0] == fm.t("town_tafel_weitere",
                                                   25 - gezeigt)
          and 0 < gezeigt < 25, (gezeigt, weitere))
    check("%dx%d: Namen ganz zu sehen (System/Minuten weichen nach unten)"
          % (w, h), "SPIELER 00" in alles, [z for z in alles
                                             if z.startswith("SPIEL")][:2])
    check("%dx%d: lange Spielnamen enden auf '~', nichts ragt heraus"
          % (w, h), any(z.startswith("Ein sehr") and z.endswith("~")
                        for z in alles)
          and any("Mega Drive" in z and fm.t("town_tafel_min", 10) in z
                  for z in alles)
          and not im_bild(f, texte))

# leer und Unsinn
f, texte = frontend(1280, 720, TownAttrappe(tafel={"online": [],
                                                   "woche": [],
                                                   "erfolge": []}))
f.inp.read_action = lambda timeout=None: "back"
f.town_tafel_bildschirm()
alles = nur(texte)
check("leer: Hinweise statt Listen, kein Stempel",
      fm.t("town_tafel_leer") in alles
      and fm.t("town_tafel_woche_leer") in alles
      and fm.t("town_tafel_erfolge_leer") in alles
      and fm.t("town_tafel_koenig").upper() not in alles)
unsinn = {"online": [{"name": "X", "zustand": "spielt", "spiel": "Y",
                      "system": "Z", "sekunden": "viel"}, "kaputt", 7],
          "woche": [{"name": "X", "sekunden": "abc"}, None],
          "erfolge": [{"name": "X", "punkte": [], "anzahl": "zwei"}]}
f, texte = frontend(1280, 720, TownAttrappe(tafel=unsinn))
seiten = []
f._textseite = lambda titel, zeilen, hint=None: seiten.append(1)
f.inp.read_action = lambda timeout=None: "back"
try:
    f.town_tafel_bildschirm()
    absturz = None
except Exception as e:                                   # noqa: BLE001
    absturz = e
check("Unsinn vom Bot: kein Absturz, trotzdem als Bild",
      absturz is None and len(seiten) == 1
      and fm.t("town_tafel_koenig").upper() not in nur(texte), absturz)

print()
print("Test 3: Roehre und Rueckfall")
f, texte = frontend(320, 240, TownAttrappe(tafel=TAFEL))
seiten = []
f._textseite = lambda titel, zeilen, hint=None: seiten.append(
    [z[0] for z in zeilen])
f.inp.read_action = lambda timeout=None: "back"
f.town_tafel_bildschirm()
check("320x240: die Textseite wie bisher",
      len(seiten) == 2 and any("Sute" in z for z in seiten[1]))
f, texte = frontend(1280, 720, TownAttrappe(tafel=TAFEL))
seiten = []
f._textseite = lambda titel, zeilen, hint=None: seiten.append(
    [z[0] for z in zeilen])
f.inp.read_action = lambda timeout=None: "back"


def kaputt(*a, **k):
    raise RuntimeError("Test")
f._town_tafel_zeichnen = kaputt
f.town_tafel_bildschirm()
check("Zeichnen scheitert: Textseite statt Absturz",
      len(seiten) == 2 and any("Sute" in z for z in seiten[1]))

print()
print("Test 4-6: das Town-Fenster")
heute = time.time()
gestern = heute - 26 * 3600
VERLAUF = [
    {"art": "spielt", "name": "Cirdan",
     "text": "Sonic the Hedgehog (Mega Drive)",
     "zeit": gestern},
    {"art": "erfolg", "name": "Cirdan",
     "text": "Ring-Sammler (+25) - Sonic the Hedgehog" + " und mehr" * 20,
     "zeit": gestern + 60},
    {"art": "geheim", "name": "X", "text": "darf nicht erscheinen",
     "zeit": heute - 600},
    {"art": "nachricht", "name": "Sute",
     "text": "Wer hat heute Abend Lust auf Netplay? " * 4, "zeit": heute - 500},
    {"art": "netplay", "name": "Dragrem", "text": "Street Fighter II (Arcade)",
     "zeit": heute - 400},
    {"art": "discord", "name": "Mira", "text": "Hallo aus Discord",
     "zeit": heute - 300},
    {"art": "nachricht", "name": "dragrem", "text": "Passt, bis gleich!",
     "zeit": heute - 200},
]
ONLINE = [{"name": "Sute", "zustand": "spielt", "spiel": "SMW",
           "system": "SNES"},
          {"name": "Mira", "zustand": "menue", "spiel": "", "system": ""}]
for w, h in ((640, 480), (1280, 720), (1920, 1080)):
    town = TownAttrappe(verlauf=VERLAUF, online=list(ONLINE), post=2)
    f, texte = frontend(w, h, town)
    farben = []
    _rr = f.fb.rect_rounded
    f.fb.rect_rounded = lambda x, y, ww, hh, rgb, *a, **k: (
        farben.append((x, y, ww, hh, rgb)), _rr(x, y, ww, hh, rgb, *a, **k))
    hoechstens = f._town_fenster_zeichnen(VERLAUF, 0,
                                          fm.t("town_fenster_hinweis"))
    alles = nur(texte)
    lab = "%dx%d" % (w, h)
    check(lab + ": Ereignisse: oben der Name, darunter was; Unbekanntes fehlt",
          "Cirdan" in alles
          and any(z.startswith(fm.t("town_f_spielt", "", "Sonic").strip())
                  for z in alles)
          and any(z.startswith("Ring-Sammler") for z in alles)
          and any(z.startswith(fm.t("town_f_netplay", "", "").strip()[:10])
                  for z in alles)
          and not any("darf nicht" in z for z in alles))
    check(lab + ": zu langes Ereignis endet nach zwei Zeilen auf '~'",
          any(z.endswith("~") for z in alles))
    check(lab + ": Tagestrenner gestern (Datum) und HEUTE",
          fm.t("town_fenster_heute").upper() in alles
          and time.strftime("%d.%m.", time.localtime(gestern)) in alles)
    blase_sute = [t_ for t_ in texte if t_[2].startswith("Wer hat")]
    eigen = [t_ for t_ in texte if t_[2] == "Passt, bis gleich!"]
    discord = [t_ for t_ in texte if "(Discord)" in t_[2]]
    check(lab + ": langer Text umbrochen, Blase links; eigene rechts",
          len([t_ for t_ in texte if "Netplay?" in t_[2]]) >= 2
          and blase_sute and eigen
          and eigen[0][0] > blase_sute[0][0] + w // 5
          and blase_sute[0][0] < w // 4, (eigen[:1], blase_sute[:1]))
    check(lab + ": Discord-Nachricht mit Hinweis im Kopf", bool(discord))
    sys_farbe = f.fb._darken(fm.accent_for("Genesis"), 0.24)
    check(lab + ": 'spielt' in der Systemfarbe, Erfolg gelb",
          any(c[4] == sys_farbe for c in farben)
          and any(c[4] == f.fb._darken(f.WERTUNG_FARBEN["gelb"], 0.24)
                  for c in farben))
    leiste = [t_[2] for t_ in texte if t_[1] < h // 4]
    check(lab + ": oben: wer online ist und was er spielt, Post",
          "Sute" in leiste and "Mira" in leiste and "SMW" in leiste
          and any(fm.t("town_post_neu_zeile", 2) in z for z in leiste)
          and fm.t("town_reiter_chat").upper() in alles
          and fm.t("town_reiter_geschehen").upper() in alles
          and any(fm.t("town_online", 2) in z for z in alles))
    check(lab + ": kein Text ueber den Rand", not im_bild(f, texte),
          im_bild(f, texte)[:3])
    check(lab + ": alles passt - nichts zu blaettern"
          if hoechstens == 0 else lab + ": blaetterbar", hoechstens >= 0)

# Blaettern mit vielen Eintraegen
viel = [{"art": "nachricht", "name": "N%d" % i, "text": "Nachricht %03d" % i,
         "zeit": heute - 1000 + i} for i in range(60)]
f, texte = frontend(1280, 720, TownAttrappe(verlauf=viel, online=[]))
hoch = f._town_fenster_zeichnen(viel, 0, "x")
unten_sicht = [z for z in nur(texte) if z.startswith("Nachricht ")]
texte.clear()
f._town_fenster_zeichnen(viel, 10 ** 6, "x")
oben_sicht = [z for z in nur(texte) if z.startswith("Nachricht ")]
check("60 Nachrichten: blaetterbar, unten die neueste",
      hoch > 0 and unten_sicht[-1] == "Nachricht 059"
      and "Nachricht 000" not in unten_sicht, (hoch, unten_sicht[-1:]))
check("ganz zurueck: die erste ist zu sehen (mehr geht nicht)",
      oben_sicht and oben_sicht[0] == "Nachricht 000")
texte.clear()
f._town_fenster_zeichnen(viel, hoch, "x")
check("genau hoechstens zurueck: dasselbe wie 'ganz'",
      [z for z in nur(texte) if z.startswith("Nachricht ")] == oben_sicht)
check("leere Online-Liste: Hinweis", fm.t("town_tafel_leer")[:10] in
      " ".join(nur(texte)) or any(fm.t("town_tafel_leer").startswith(z)
                                  for z in nur(texte)))
f, texte = frontend(1280, 720, TownAttrappe(verlauf=[], online=None))
f._town_fenster_zeichnen([], 0, "x")
alles = nur(texte)
check("leerer Verlauf, Online unbekannt: 'Noch nichts los', keine Zahl",
      fm.t("town_fenster_leer") in alles
      and not any("online" in z for z in alles[:3]))

print()
print("Test 7: Tasten und Rueckfall im Fenster")
town = TownAttrappe(verlauf=viel, online=None)
f, texte = frontend(1280, 720, town)
gesehen = []
_z = f._town_fenster_zeichnen


def zeichnen(e, zurueck, hint, reiter=0, rechts=""):
    gesehen.append((reiter, zurueck))
    return _z(e, zurueck, hint, reiter, rechts)
f._town_fenster_zeichnen = zeichnen
tasten = ["up", "up", "down", "left", "right", "right", "down", "right",
          "back"]
f.inp.read_action = lambda timeout=None: tasten.pop(0) if tasten else "back"
f.town_fenster_bildschirm()
check("beim Oeffnen einmal die Online-Liste geholt (war unbekannt)",
      town.online_geholt == 1)
check("hoch/runter blaettert, links/rechts wechselt im Kreis und beginnt "
      "wieder beim Neuesten", gesehen == [
          (0, 0), (0, 1), (0, 2), (0, 1), (2, 0), (0, 0), (1, 0), (1, 0),
          (2, 0)], gesehen)
town2 = TownAttrappe(verlauf=viel, online=[])
f, texte = frontend(1280, 720, town2)
f.inp.read_action = lambda timeout=None: "back"
f.town_fenster_bildschirm()
check("Liste schon bekannt: nicht noch einmal geholt",
      town2.online_geholt == 0)
f, texte = frontend(1280, 720, TownAttrappe(verlauf=viel, online=[]))
seiten = []
f._town_seite = lambda titel, zeilen, hint, zurueck=0: (
    seiten.append(len(zeilen)), 0)[1]
f._town_fenster_zeichnen = kaputt
f.inp.read_action = lambda timeout=None: "back"
f.town_fenster_bildschirm()
check("Zeichnen scheitert: die Textseite wie bisher", seiten == [60],
      seiten)
f, texte = frontend(320, 240, TownAttrappe(verlauf=viel, online=[]))
seiten = []
f._town_seite = lambda titel, zeilen, hint, zurueck=0: (
    seiten.append(len(zeilen)), 0)[1]
f._town_reiter_zeichnen = kaputt
f.inp.read_action = lambda timeout=None: "back"
f.town_fenster_bildschirm()
check("320x240, Zeichnen scheitert: die Textseite", seiten == [60], seiten)

print()
print("Test 7b: Reiter, Buendeln, Reihenfolge (Build 472)")


def ev(art, name, text, vor):
    return {"art": art, "name": name, "text": text, "zeit": MITTAG - vor}


_l = time.localtime(heute)
MITTAG = time.mktime((_l.tm_year, _l.tm_mon, _l.tm_mday, 12, 0, 0, 0, 0, -1))
_time = fm.time.time
E = [ev("erfolg", "Mira", "Alt (+1) - Wald", 9000),
     ev("erfolg", "Mira", "Eins (+5) - Wald", 3000),
     ev("spielt", "Karl", "Nacht (Mega Drive)", 2900),
     ev("erfolg", "Karl", "Flug (+5) - Nacht", 2800),
     ev("erfolg", "Mira", "Zwei (+10) - Wald", 2000),
     ev("nachricht", "Karl", "Hallo", 1900),
     ev("erfolg", "Mira", "Drei (+20) - See", 1000),
     ev("erfolg", "Mira", "Vier (+25) - Wald", 900),
     ev("erfolg", "Mira", "ohne Punkte", 800)]
f, texte = frontend(320, 240, TownAttrappe(verlauf=E, online=[]))
g = f._town_geschehen(E, ("erfolg",))
check("Erfolge: gebuendelt je Person und Spiel, das Neueste zuerst",
      [(e["name"], e["spiel"], [n for n, _p in e["titel"]]) for e in g] == [
          ("Mira", "", []), ("Mira", "Wald", ["Vier"]),
          ("Mira", "See", ["Drei"]), ("Mira", "Wald", ["Zwei", "Eins"]),
          ("Karl", "Nacht", ["Flug"]), ("Mira", "Wald", ["Alt"])],
      [(e["name"], e["spiel"], e["titel"]) for e in g])
vorher = [dict(e) for e in E]
f._town_geschehen(E, f.TOWN_GESCHEHEN)
check("der Verlauf selbst bleibt, wie er ist", E == vorher)
for w, h in ((320, 240), (640, 240)):
    sicht = []
    for r in range(3):
        f, texte = frontend(w, h, TownAttrappe(verlauf=E, online=[]))
        f._town_reiter_zeichnen(E, 0, fm.t("town_reiter_hinweis"), r,
                                "2 online")
        sicht.append(" | ".join(nur(texte)))
        check("%dx%d Reiter %d: kein Text ueber den Rand" % (w, h, r),
              not im_bild(f, texte), im_bild(f, texte)[:3])
    check("%dx%d: je Reiter nur das Seine" % (w, h),
          "Hallo" in sicht[0] and "Nacht" not in sicht[0]
          and "Nacht (Mega" in sicht[1] and "Hallo" not in sicht[1]
          and "Flug" not in sicht[1]
          and "ohne Punkte" in sicht[2] and "Hallo" not in sicht[2], sicht)
    check("%dx%d: oben rechts, wie viele online sind" % (w, h),
          all("2 online" in z for z in sicht))
f, texte = frontend(1280, 720, TownAttrappe(verlauf=E, online=None))
f._town_fenster_zeichnen(E, 0, "x", 1)
check("zwei Spalten: Erfolge als eine Zeile mit Zahl und Punkten",
      any(fm.t("town_f_erfolge", "", 2, 15, "Wald").lstrip(": ") in z
          for z in nur(texte)), nur(texte))
sechs = [ev("erfolg", "Mira", "E%d (+1) - Wald" % i, 900 - i)
         for i in range(6)]
for w, h in ((320, 240), (1280, 720)):
    f, texte = frontend(w, h, TownAttrappe(verlauf=sechs, online=[]))
    (f._town_fenster_zeichnen if w > 640 else f._town_reiter_zeichnen)(
        sechs, 0, "x", 2)
    check("%dx%d, Erfolge: fuenf mit Namen, der Rest als Zahl" % (w, h),
          [z for z in nur(texte) if z[:1] == "E" and z[1:].isdigit()]
          == ["E5", "E4", "E3", "E2", "E1"]
          and (fm.t("town_tafel_weitere", 1) in nur(texte) or h == 240),
          nur(texte))
lang = [ev("nachricht", "Karl", "Satz %02d" % i, 5000 - i) for i in range(40)]
for r in (0, 1):
    f, texte = frontend(1280, 720, TownAttrappe(verlauf=lang, online=[
        {"name": "P%02d" % i, "zustand": "menue"} for i in range(9)]))
    f._town_fenster_zeichnen(lang, 6, "x", r)
    sicht = nur(texte)
    check("zwei Spalten, Reiter %d: geblaettert wird nur die gewaehlte" % r,
          ("Satz 39" in sicht) == (r == 1), sicht[-12:])
    namen_ = [z for z in sicht if z[:1] == "P" and z[1:].isdigit()]
    check("... und oben steht, wie viele nicht mehr hinpassen",
          "+%d" % (9 - len(namen_)) in sicht and 1 < len(namen_) < 9, sicht[:9])
viele = [ev("spielt", "N%02d" % i, "S (SNES)", 6000 - i) for i in range(40)]
f, texte = frontend(320, 240, TownAttrappe(verlauf=viele, online=[]))
hoch = f._town_reiter_zeichnen(viele, 0, "x", 1)
erst = [z for z in nur(texte) if z[:1] == "N" and z[1:].isdigit()]
texte.clear()
f._town_reiter_zeichnen(viele, 10 ** 6, "x", 1)
letzt = [z for z in nur(texte) if z[:1] == "N" and z[1:].isdigit()]
check("Liste: oben das Neueste, ganz unten das Aelteste",
      hoch > 0 and erst[0] == "N39" and letzt[-1] == "N00", (erst, letzt))
for r in range(3):
    f, texte = frontend(320, 240, TownAttrappe(verlauf=[], online=[]))
    if f._town_reiter_zeichnen([], 0, "x", r) != 0 or not nur(texte):
        check("leer, Reiter %d" % r, False)
kaputt_ = [{"art": a, "name": None, "text": None, "zeit": z}
           for a in ("spielt", "erfolg", "nachricht", "quiz", "wertung")
           for z in (None, "x", 1e30)]
try:
    for r in range(3):
        f._town_reiter_zeichnen(kaputt_, 0, "x", r)
        f2, _t = frontend(1280, 720, TownAttrappe(verlauf=[], online=[]))
        f2._town_fenster_zeichnen(kaputt_, 0, "x", r)
    check("kaputte Eintraege: kein Absturz", True)
except Exception as e:                                   # noqa: BLE001
    check("kaputte Eintraege: kein Absturz", False, repr(e))
zweit = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(
    __file__))), "dragend_osd", "zweitbild.py"), encoding="utf-8").read()
check("das OSD nimmt fuer die Roehre die Reiter",
      'return "_town_reiter_zeichnen", (' in zweit)

print()
print("Test 8: fe/town.py merkt sich die Online-Liste")
roh = [{"name": "A" * 50, "zustand": "spielt", "spiel": "S\x00piel",
        "system": "SNES"}, {"zustand": "spielt"}, "x",
       {"name": "B", "zustand": "irgendwas", "spiel": None, "system": None}]
sauber = TOWN.online_saeubern(roh)
check("online_saeubern: Namen gekuerzt, Steuerzeichen weg, ohne Namen raus",
      sauber == [{"name": "A" * 32, "zustand": "spielt", "spiel": "Spiel",
                  "system": "SNES"},
                 {"name": "B", "zustand": "menue", "spiel": "",
                  "system": ""}], sauber)
check("keine Liste: None", TOWN.online_saeubern("x") is None
      and TOWN.online_saeubern(None) is None)
f, _t = frontend(1280, 720, TownAttrappe())
check("Systemfarbe: Anzeigename und Schluessel, Unbekanntes in Akzent",
      f._town_sysfarbe("Mega Drive") == fm.accent_for("Genesis")
      and f._town_sysfarbe("Genesis") == fm.accent_for("Genesis")
      and f._town_sysfarbe("Gibtsnicht") == fm.C_ACCENT
      and f._town_sysfarbe(None) == fm.C_ACCENT)
check("hoechstens 30", len(TOWN.online_saeubern(
    [{"name": "n%d" % i} for i in range(50)])) == 30)
tw = TOWN.Town(sender=TOWN.Sender())
tw.tafel = lambda **kw: (True, {"andere": 1, "post_neu": 0,
                                "online": [{"name": "Sute",
                                            "zustand": "spielt"}]})
tw.online_holen()
check("online_holen merkt sich die Liste", tw.online_liste
      == [{"name": "Sute", "zustand": "spielt", "spiel": "", "system": ""}])
tw.tafel = lambda **kw: (False, 0)
tw.online_holen()
check("Bot weg: Liste unbekannt (None), nicht veraltet", tw.online_liste
      is None)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
