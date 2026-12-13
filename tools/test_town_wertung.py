#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gemeinsame Wertungen ueber Dragend Town (Build 411).

NUTZER: "wenn andere meine bewerteten Spiele sehen koennen und diese mit
ihren Wertungen vergleichen koennten! Quasi daraus dann eine gemeinsame
Bewertung entsteht!" - "Wir machen alles! Bitte fehlerfrei!"

GEPRUEFT WIRD:
  1. Dasselbe Spiel: Region, Klammern, roemische Zahlen, "The", "&" -
     und Hacks bleiben eigene Spiele.
  2. Die eigenen Wertungen fuer den Bot (neuere gewinnt, nur gueltige),
     Pakete unter der Groessengrenze, der Abgleich (nie alles loeschen,
     wenn lokal nichts da ist).
  3. Der Bot: teilen an/aus (aus loescht), nur wer teilt, darf senden und
     sehen; Pruefung jeder Wertung; Meldung im Kanal und im Town-Fenster
     (nur neu oder anderer Spielspass, gebremst); Spiel der Woche auf der
     Tafel; /town-hits; /wertung; /abmelden loescht die Wertungen.
  4. Rechnen: Town-Wertung erst ab 2, Stempel erst ab 3, Vergleich
     (Geschmack in Prozent, Streit, Empfehlungen nur aus der eigenen
     Sammlung), die vier Testarchiv-Ordner.
  5. Dragend gegen einen echten Bot im selben Prozess: Einschalten
     laedt alle Wertungen hoch, Aendern und Loeschen kommen an, die Kopie
     auf der Karte, Ausschalten loescht beim Bot und auf der Karte, ein
     alter Bot (404) wird nicht jede Minute gefragt.
"""
import io
import json
import os
import queue
import shutil
import sys
import tempfile
import urllib.error

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_REPO, "town_bot"))
sys.path.insert(0, os.path.join(_REPO, "frontend"))

import town_kern as K                                 # noqa: E402
from fe import town as TOWN                           # noqa: E402
from fe import town_wertung as TW                     # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="townwertung_")
TW.DATEI = os.path.join(TMP, "town_wertungen.json")


def wert(k, titel, system, spass, werte=None, fazit=""):
    return {"k": k, "titel": titel, "system": system, "spass": spass,
            "werte": werte or {}, "fazit": fazit}


try:
    # -----------------------------------------------------------------
    print("Test 1: dasselbe Spiel")
    # -----------------------------------------------------------------
    sk = TW.spiel_schluessel
    check("Region und Version weg, II = 2",
          sk("AMIGA", "Turrican II (Europe) [!]") == "AMIGA|turrican 2"
          and sk("AMIGA", "Turrican 2") == "AMIGA|turrican 2")
    check("The vorne und hinten, & = and",
          sk("NES", "The Legend of Zelda") == sk("NES", "Legend of Zelda, The")
          == "NES|legend of zelda"
          and sk("MegaDrive", "Sonic & Knuckles") == "MegaDrive|sonic and knuckles")
    check("I, V und X bleiben (Mega Man X ist nicht Teil 10)",
          sk("SNES", "Mega Man X") == "SNES|mega man x"
          and sk("SNES", "Final Fantasy V") == "SNES|final fantasy v")
    check("Hack und Randomizer bleiben eigene Spiele",
          sk("SNES", "Super Mario World [h1]") == "SNES|super mario world|hack"
          and sk("SNES", "Zelda (Randomizer)").endswith("|hack")
          and sk("SNES", "Super Mario World (USA)") == "SNES|super mario world")
    check("dasselbe System noetig", sk("SNES", "Sonic") != sk("MegaDrive",
                                                             "Sonic"))
    check("ohne Titel oder mit falschem System: None",
          sk("SNES", "(Europe)") is None and sk("", "Sonic") is None
          and sk("A|B", "Sonic") is None and sk(None, "x") is None)
    check("Senkrechter Strich im Titel bricht den Schluessel nicht",
          sk("PC", "A|B").count("|") == 1)
    check("Umlaute bleiben", sk("C64", "Kaiser über alles") ==
          "C64|kaiser über alles")

    # -----------------------------------------------------------------
    print("Test 2: eigene Wertungen fuer den Bot")
    # -----------------------------------------------------------------
    eintraege = [
        {"label": "Turrican II (Europe)", "syskey": "AMIGA", "spass": 91,
         "grafik": 90, "sound": 95, "fazit": "pflicht", "datum": "2026-12-01"},
        {"label": "Turrican 2 (USA)", "syskey": "AMIGA", "spass": 70,
         "datum": "2026-11-01"},
        {"label": "Kaputt", "syskey": "AMIGA", "spass": 140},
        {"label": "", "syskey": "AMIGA", "spass": 50},
        {"label": "Sonic", "syskey": "MegaDrive", "spass": 80,
         "fazit": "Unsinn!", "steuerung": True},
        "kein dict",
    ]
    lok = TW.lokal(eintraege, lambda l: l, lambda s: {"AMIGA": "Amiga"}.get(
        s, s))
    check("zwei Dateien, ein Spiel: die neuere gilt; Unsinn faellt weg",
          [w["k"] for w in lok] == ["AMIGA|turrican 2", "MegaDrive|sonic"]
          and lok[0]["spass"] == 91 and lok[0]["system"] == "Amiga", lok)
    check("Einzelwerte und Fazit nur gueltig",
          lok[0]["werte"] == {"grafik": 90, "sound": 95}
          and lok[0]["fazit"] == "pflicht" and lok[1]["fazit"] == ""
          and lok[1]["werte"] == {})
    viele = [wert("SNES|spiel %d" % i, "Spiel %d " % i + "x" * 70, "SNES",
                  50) for i in range(60)]
    pk = list(TW.pakete(viele))
    check("Pakete: alle drin, keins zu gross, hoechstens 25",
          sum(len(p) for p in pk) == 60
          and all(len(p) <= 25 for p in pk)
          and all(len(json.dumps({"liste": p}).encode()) < K.MAX_KOERPER
                  for p in pk), [len(p) for p in pk])

    # -----------------------------------------------------------------
    print("Test 3: der Bot")
    # -----------------------------------------------------------------
    d = K.Daten(os.path.join(TMP, "town.db"))
    uhr = [1000000.0]
    aus = queue.Queue(maxsize=50)
    api = K.Api(d, uhr=lambda: uhr[0], ausgang=aus)
    sch = {n: d.anmelden(i, n, uhr[0]) for i, n in
           enumerate(("Dragrem", "Sute", "Cirdan", "Bobo"), 1)}
    ids = {n: d.spieler(s)[0] for n, s in sch.items()}

    def frag(name, methode, pfad, daten=None):
        roh = json.dumps(daten).encode() if daten is not None else b""
        return api.anfrage(methode, pfad, {K.KOPF: sch[name]}, roh,
                           "10.0.0.%d" % ids[name])

    st, a = frag("Sute", "GET", "/api/wertungen")
    check("ohne Teilen: nichts sehen (403)", st == 403, st)
    st, a = frag("Sute", "POST", "/api/wertung",
                 {"liste": [wert("AMIGA|turrican 2", "Turrican 2", "Amiga",
                                 90)]})
    check("ohne Teilen: nichts senden (403)", st == 403 and
          d.wertung_anzahl(ids["Sute"]) == 0, st)
    for n in sch:
        check("%s teilt" % n, frag(n, "POST", "/api/wertungen_teilen",
                                   {"an": True})[0] == 200)
    check("teilen braucht true/false", frag("Sute", "POST",
                                            "/api/wertungen_teilen",
                                            {"an": "ja"})[0] == 400)
    schlecht = [
        {"k": "kein schluessel", "titel": "x", "system": "y", "spass": 5},
        wert("SNES|x", "", "SNES", 5), wert("SNES|x", "x", "", 5),
        wert("SNES|x", "x", "SNES", 101), wert("SNES|x", "x", "SNES", True),
        wert("SNES|x", "x", "SNES", 5, {"farbe": 5}),
        wert("SNES|x", "x", "SNES", 5, {"grafik": 200}),
        wert("SNES|x", "x", "SNES", 5, fazit="Böse!"),
        "kein dict"]
    alle_400 = all(frag("Sute", "POST", "/api/wertung",
                        {"liste": [wert("SNES|gut", "Gut", "SNES", 50), e]}
                        )[0] == 400 for e in schlecht)
    check("jede falsche Wertung: 400, und nichts halb gespeichert",
          alle_400 and d.wertung_anzahl(ids["Sute"]) == 0)
    check("zu viele in einer Anfrage: 400",
          frag("Sute", "POST", "/api/wertung",
               {"liste": [wert("SNES|s%d" % i, "S", "SNES", 5)
                          for i in range(26)]})[0] == 400)
    while not aus.empty():
        aus.get_nowait()
    st, a = frag("Dragrem", "POST", "/api/wertung",
                 {"liste": [wert("AMIGA|turrican 2", "Turrican II", "Amiga",
                                 91, {"grafik": 90}, "pflicht")],
                  "melden": True})
    m1 = aus.get_nowait() if not aus.empty() else ""
    check("erste Wertung: gespeichert und gemeldet (ohne Town-Wertung)",
          st == 200 and "Dragrem" in m1 and "91 %" in m1
          and "Town" not in m1, m1)
    for n, p in (("Sute", 90), ("Cirdan", 84), ("Bobo", 83)):
        uhr[0] += 1
        frag(n, "POST", "/api/wertung",
             {"liste": [wert("AMIGA|turrican 2", "Turrican 2", "Amiga", p)],
              "melden": True})
    letzte = ""
    while not aus.empty():
        letzte = aus.get_nowait()
    check("vierte Wertung: Town-Wertung jetzt 87 % (4)",
          "87 %" in letzte and "(4 Wertungen)" in letzte, letzte)
    check("Town-Schnitt", d.town_schnitt("AMIGA|turrican 2") == (87, 4))
    frag("Bobo", "POST", "/api/wertung",
         {"liste": [wert("AMIGA|turrican 2", "Turrican 2", "Amiga", 83)],
          "melden": True})
    check("unveraendert: keine Meldung", aus.empty())
    frag("Bobo", "POST", "/api/wertung",
         {"liste": [wert("AMIGA|turrican 2", "Turrican 2", "Amiga", 83,
                         {"grafik": 70})], "melden": True})
    check("nur Einzelwert anders: gespeichert, keine Meldung", aus.empty())
    v = d.verlauf()
    check("Town-Fenster: Eintrag 'wertung' mit Spiel und Prozent",
          v and v[-1]["art"] == "wertung"
          and v[-1]["text"] == "Turrican 2 (Amiga): 83 %", v[-1:])
    uhr[0] += 61                    # Cirdans erste Meldung ist vorbei
    for i in range(6):
        uhr[0] += 1
        frag("Cirdan", "POST", "/api/wertung",
             {"liste": [wert("SNES|spiel %d" % i, "Spiel %d" % i, "SNES",
                             50)], "melden": True})
    n_meld = aus.qsize()
    check("hoechstens %d Meldungen je Minute"
          % K.WERTUNG_MELDUNGEN_JE_MINUTE,
          n_meld == K.WERTUNG_MELDUNGEN_JE_MINUTE
          and d.wertung_anzahl(ids["Cirdan"]) == 7, n_meld)
    while not aus.empty():
        aus.get_nowait()
    frag("Sute", "POST", "/api/wertung",
         {"liste": [wert("SNES|mario", "Super Mario World", "SNES", 95)],
          "loeschen": []})
    frag("Cirdan", "POST", "/api/wertung",
         {"liste": [wert("SNES|mario", "Super Mario World", "SNES", 60)]})
    st, a = frag("Dragrem", "GET", "/api/wertungen")
    tur = next(s for s in a["spiele"] if s["k"] == "AMIGA|turrican 2")
    check("Abruf: je Spiel gebuendelt, mit Namen und eigener Kennung",
          st == 200 and a["ich"] == ids["Dragrem"]
          and len(tur["w"]) == 4 and a["namen"][str(ids["Sute"])] == "Sute"
          and [91, "pflicht", {"grafik": 90}] in [w[1:] for w in tur["w"]])
    check("Abruf: der Titel kommt aus der eigenen Wertung",
          tur["t"] == "Turrican II")
    tafel = frag("Sute", "GET", "/api/tafel")[1]
    sdw = tafel.get("spiel_woche") or {}
    check("Tafel: Spiel der Woche (bester Schnitt ab 2 Wertungen)",
          sdw.get("schnitt") == 87 and sdw.get("anzahl") == 4
          and sdw.get("titel") == "Turrican 2", sdw)
    uhr[0] += K.WOCHE + 10
    check("eine Woche spaeter ohne neue Wertung: kein Spiel der Woche",
          frag("Sute", "GET", "/api/tafel")[1].get("spiel_woche") is None)
    txt = K.tafel_text(d, uhr[0] - K.WOCHE, "de")
    check("Discord-Tafel nennt das Spiel der Woche",
          "Spiel der Woche" in txt and "87 %" in txt, txt[-120:])
    hits = K.town_hits_text(d, "de")
    check("/town-hits: Turrican vor Mario, Spiele mit 1 Wertung fehlen",
          hits.index("Turrican") < hits.index("Super Mario World")
          and "Spiel 0" not in hits, hits)
    wt = K.wertung_text(d, "turr", "de")
    check("/wertung: Town-Wertung und jeder Einzelne",
          "Town-Wertung 87 %" in wt and "Dragrem: 91 %" in wt
          and "Bobo: 83 %" in wt, wt)
    check("/wertung mit % im Suchtext findet nichts Falsches",
          "Noch nichts" in K.wertung_text(d, "%", "de"))
    check("/wertung englisch", "Town rating 87 %" in
          K.wertung_text(d, "turr", "en"))
    st, a = frag("Sute", "POST", "/api/wertung",
                 {"loeschen": ["SNES|mario"]})
    check("loeschen", st == 200 and d.town_schnitt("SNES|mario") == (60, 1))
    frag("Bobo", "POST", "/api/wertungen_teilen", {"an": False})
    check("Teilen aus: alle eigenen Wertungen weg, Schnitt ohne ihn",
          d.wertung_anzahl(ids["Bobo"]) == 0
          and d.town_schnitt("AMIGA|turrican 2") == (88, 3))
    d.abmelden(3)                            # Cirdan (discord_id 3)
    check("/abmelden loescht die Wertungen mit",
          d.wertung_anzahl(ids["Cirdan"]) == 0
          and d.town_schnitt("AMIGA|turrican 2") == (91, 2))

    # -----------------------------------------------------------------
    print("Test 4: rechnen")
    # -----------------------------------------------------------------
    roh = {"ich": 1, "namen": {"1": "Ich", "2": "Sute", "3": "Bobo",
                               "x": "kaputt"},
           "spiele": [
               {"k": "A|hit", "t": "Hit", "s": "A",
                "w": [[1, 90, "", {}], [2, 88, "pflicht", {"grafik": 80}],
                      [3, 86, "", {}]]},
               {"k": "A|streit", "t": "Streit", "s": "A",
                "w": [[1, 30, "", {}], [2, 90, "", {}]]},
               {"k": "A|liebe", "t": "Liebe", "s": "A",
                "w": [[1, 95, "", {}], [3, 60, "", {}]]},
               {"k": "A|neu", "t": "Neu", "s": "A",
                "w": [[2, 92, "", {}], [3, 84, "", {}]]},
               {"k": "A|fehlt", "t": "Fehlt", "s": "A",
                "w": [[2, 99, "", {}]]},
               {"k": "A|gurke", "t": "Gurke", "s": "A",
                "w": [[1, 10, "", {}], [2, 20, "", {}], [3, 15, "", {}]]},
               {"k": "A|kaputt", "t": "K", "s": "A",
                "w": [[2, 101, "", {}], ["x", 50], [2, 50, "Böse", {"a": 1}],
                      [2, 60]]},
               "unsinn"]}
    daten = TW.saeubern(roh)
    check("gesaeubert: Unsinn weg, doppelte Wertung eines Spielers nur "
          "einmal, kaputte Felder leer",
          set(daten["spiele"]) == {"A|hit", "A|streit", "A|liebe", "A|neu",
                                   "A|fehlt", "A|gurke", "A|kaputt"}
          and [w["spass"] for w in daten["spiele"]["A|kaputt"]["w"]] == [50]
          and daten["spiele"]["A|kaputt"]["w"][0]["fazit"] == "")
    check("kaputte Antworten: None", TW.saeubern(None) is None
          and TW.saeubern({"ich": "1"}) is None and TW.saeubern([]) is None)
    hit = daten["spiele"]["A|hit"]
    check("Town-Wertung 88 (3), TOWN-HIT",
          TW.town_wertung(hit) == (88, 3)
          and TW.town_stempel(88, 3) == "town_hit")
    check("Town-Wertung erst ab 2, Stempel erst ab 3",
          TW.town_wertung(daten["spiele"]["A|fehlt"]) == (None, 1)
          and TW.town_stempel(90, 2) is None
          and TW.town_stempel(15, 3) == "town_gurke")
    check("andere: beste zuerst, ohne mich",
          [w["name"] for w in TW.andere(hit)] == ["Sute", "Bobo"])
    check("Mitspieler mit Anzahl",
          TW.spieler(daten) == [(3, "Bobo", 4), (2, "Sute", 6)])
    habe = lambda k: k != "A|fehlt"                  # noqa: E731
    vg = TW.vergleich(daten, 2, habe)
    check("Vergleich mit Sute: 3 gemeinsam, Geschmack in Prozent",
          vg["gemeinsam"] == 3 and vg["gleich"] == 100 - int(
              (2 + 60 + 10) / 3.0 + 0.5), vg)
    check("Vergleich: groesster Streit zuerst",
          vg["streit"][0] == ("Streit", "A", 30, 90), vg["streit"])
    check("Empfehlung nur, was ich habe und nicht bewertet habe",
          [e[0] for e in vg["empfehlung"]] == ["Neu"]
          and vg["nur_er"] == 3, vg["empfehlung"])
    check("Vergleich ohne Gemeinsames: Prozent None",
          TW.vergleich({"spiele": {}}, 2)["gleich"] is None)
    index = {k: (k.split("|")[1], "game", ("/x", 1, "A"))
             for k in daten["spiele"] if k != "A|fehlt"}
    o = TW.ordner(daten, index)
    check("Town-Hits (gleicher Schnitt: mehr Wertungen zuerst)",
          [e[0] for e in o["hits"]] == ["hit", "neu"], o["hits"])
    check("Streitfaelle", [e[0] for e in o["streit"]] == ["streit", "liebe"],
          o["streit"])
    check("Nur du liebst es", [e[0] for e in o["nur_du"]] == ["liebe"])
    check("Von der Town empfohlen (nur aus der eigenen Sammlung)",
          [e[0] for e in o["empfohlen"]] == ["neu"], o["empfohlen"])
    namen = {"hits": "Town-Hits", "streit": "Streitfaelle",
             "nur_du": "Nur du", "empfohlen": "Empfohlen"}
    kn = TW.knoten(daten, index, namen)
    check("Knoten mit vier Unterordnern",
          sorted(kn["folders"]) == sorted(namen.values())
          and kn["items"] == [])
    check("leere Sammlung: kein Knoten", TW.knoten(daten, {}, namen) is None)
    lok = [wert("A|hit", "Hit", "A", 90), wert("A|neu2", "Neu2", "A", 70)]
    senden, weg = TW.unterschied(lok, daten)
    check("Abgleich: nur Neues senden, Fehlendes loeschen",
          [w["k"] for w in senden] == ["A|neu2"]
          and weg == ["A|gurke", "A|liebe", "A|streit"], (senden, weg))
    senden, weg = TW.unterschied([], daten)
    check("lokal leer: nie alles beim Bot loeschen", weg == [] and
          senden == [])

    # -----------------------------------------------------------------
    print("Test 5: Dragend gegen den Bot")
    # -----------------------------------------------------------------
    d5 = K.Daten(os.path.join(TMP, "town5.db"))
    api5 = K.Api(d5, ausgang=queue.Queue(maxsize=50))
    s_ich = d5.anmelden(1, "Dragrem", 1.0)
    s_du = d5.anmelden(2, "Sute", 1.0)
    alt_bot = [False]
    zaehler = {"teilen": 0}

    class Antwort(object):
        def __init__(self, status, roh):
            self.status, self._roh = status, roh

        def read(self, n=-1):
            return self._roh[:n] if n and n > 0 else self._roh

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def oeffnen(req, timeout=None):
        pfad = req.full_url.split("://", 1)[1].split("/", 1)[1]
        pfad = "/" + pfad
        if pfad == "/api/wertungen_teilen":
            zaehler["teilen"] += 1
        if alt_bot[0] and "wertung" in pfad:
            raise urllib.error.HTTPError(req.full_url, 404, "x", {}, None)
        kopf = {k.lower(): v for k, v in req.header_items()}
        st, daten = api5.anfrage(req.get_method(), pfad, kopf,
                                 req.data or b"", "10.0.0.1")
        if st != 200:
            raise urllib.error.HTTPError(req.full_url, st, "x", {},
                                         io.BytesIO(b"{}"))
        return Antwort(st, json.dumps(daten).encode())

    pfad5 = os.path.join(TMP, "town.json")
    TOWN.speichern(dict(TOWN.vorgaben(), server="http://bot:8091",
                        schluessel=s_ich), pfad5)
    tw = TOWN.Town(pfad=pfad5, sender=TOWN.Sender(oeffnen=oeffnen))
    meine_lok = [wert("AMIGA|turrican 2", "Turrican II", "Amiga", 91),
                 wert("SNES|mario", "Super Mario World", "SNES", 80)]
    tw.wertungen_lokal = lambda: list(meine_lok)
    check("AUS: nichts geholt, nichts gezeigt",
          tw.wertungen_takt(oeffnen=oeffnen) is False and tw.wertungen is None
          and d5.wertung_anzahl(1) == 0)
    TOWN.umschalten("wertungen", pfad5)
    stand = tw.wertungen_stand
    check("AN: teilen, alles hochladen, holen",
          tw.wertungen_takt(oeffnen=oeffnen, sofort=True) is True
          and d5.wertung_anzahl(1) == 2 and tw.wertungen is not None
          and tw.wertungen_stand > stand
          and TW.meine(tw.wertungen["spiele"]["SNES|mario"])["spass"] == 80)
    check("Kopie auf der Karte geschrieben", os.path.exists(TW.DATEI)
          and TW.datei_lesen() == tw.wertungen)
    api5.anfrage("POST", "/api/wertungen_teilen", {K.KOPF: s_du},
                 b'{"an": true}', "x")
    api5.anfrage("POST", "/api/wertung", {K.KOPF: s_du}, json.dumps(
        {"liste": [wert("SNES|mario", "Super Mario World", "SNES", 96)]}
    ).encode(), "x")
    n_teilen = zaehler["teilen"]
    check("vor dem naechsten Takt wird nicht neu geholt",
          tw.wertungen_takt(oeffnen=oeffnen) is True
          and len(tw.wertungen["spiele"]["SNES|mario"]["w"]) == 1
          and zaehler["teilen"] == n_teilen)
    meine_lok[1] = wert("SNES|mario", "Super Mario World", "SNES", 85)
    del meine_lok[0]
    tw.wertungen_takt(oeffnen=oeffnen, sofort=True)
    m = tw.wertungen["spiele"]["SNES|mario"]
    check("geaendert und geloescht kommt an, Sutes Wertung ist da",
          d5.wertung_anzahl(1) == 1 and TW.meine(m)["spass"] == 85
          and [w["spass"] for w in TW.andere(m)] == [96]
          and "AMIGA|turrican 2" not in tw.wertungen["spiele"])
    check("sofort melden geht ueber die Warteschlange",
          tw.wertung_melden(wert("NES|zelda", "Zelda", "NES", 99))
          and tw.sender.warten(5.0) and d5.wertung_anzahl(1) == 2)
    check("sofort loeschen", tw.wertung_weg("NES|zelda")
          and tw.sender.warten(5.0) and d5.wertung_anzahl(1) == 1)
    tw2 = TOWN.Town(pfad=pfad5, sender=TOWN.Sender(oeffnen=oeffnen))
    tw2._teilen_bot = None
    alt_bot[0] = True
    tw2.wertungen_takt(oeffnen=oeffnen)
    check("ohne Bot (Neustart): die Kopie von der Karte wird gezeigt",
          tw2.wertungen is not None
          and "SNES|mario" in tw2.wertungen["spiele"])
    n = zaehler["teilen"]
    tw2.wertungen_takt(oeffnen=oeffnen)
    check("alter Bot (404): nicht jede Minute fragen, Hinweis gesetzt",
          zaehler["teilen"] == n and tw2.bot_zu_alt is True)
    alt_bot[0] = False
    TOWN.umschalten("wertungen", pfad5)
    tw.wertungen_takt(oeffnen=oeffnen)
    check("AUS: beim Bot geloescht, Kopie weg, nichts mehr gezeigt",
          d5.wertung_anzahl(1) == 0 and not d5.teilt(1)
          and tw.wertungen is None and not os.path.exists(TW.DATEI))
    tw3 = TOWN.Town(pfad=pfad5, sender=TOWN.Sender(oeffnen=oeffnen))
    tw3.wertungen_lokal = lambda: None
    TOWN.umschalten("wertungen", pfad5)
    tw3.wertungen_takt(oeffnen=oeffnen, sofort=True)
    check("eigene Wertungen aus (None): holen ja, nichts senden/loeschen",
          tw3.wertungen is not None and d5.wertung_anzahl(1) == 0
          and d5.wertung_anzahl(2) == 1)
    check("melden ohne Teilen: nichts",
          TOWN.Town(pfad=os.path.join(TMP, "leer.json")).wertung_melden(
              wert("A|b", "B", "A", 1)) is False)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alle Pruefungen bestanden")
