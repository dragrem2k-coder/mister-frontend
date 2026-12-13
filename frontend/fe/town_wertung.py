#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gemeinsame Wertungen ueber Dragend Town (Build 411).

NUTZER: "Weisst du was noch richtig geil waere, wenn andere meine
bewerteten Spiele sehen koennen und diese mit ihren Wertungen
vergleichen koennten! Quasi daraus dann eine gemeinsame Bewertung
entsteht!" - und zu den Vorschlaegen: "Wir machen alles!"

WAS HIER STEHT: nur Regeln und Rechnen, ohne Netz und ohne Bildschirm -
dasselbe Spiel bei zwei Spielern erkennen, die Town-Wertung, der
Vergleich zweier Spieler, die Ordner fuer das Testarchiv. Geholt und
geschickt wird in fe/town.py, gezeichnet in frontend.py.

DASSELBE SPIEL. Die Dateinamen zweier Sammlungen sehen selten gleich aus:
"Turrican II (Europe)" hier, "Turrican 2 [!]" dort. Erkannt wird ein
Spiel deshalb an System und bereinigtem Titel: klein, ohne Klammern
(Region, Version, Dump-Kennung), "&" wie "and", fuehrendes "The" weg,
roemische Zahlen II bis IX als Ziffern (nicht I, V und X - "Mega Man X"
ist nicht Teil 10). Hacks, Uebersetzungen und Randomizer bleiben
eigene Spiele ("|hack"): sie mit dem Original zu mischen, waere falsch.
Der Schluessel kommt deshalb aus dem DATEINAMEN (dem Label der Liste) -
der Anzeigename hat die Klammern samt Hack-Kennung schon abgeschnitten.

DIE TOWN-WERTUNG ist der Schnitt aller Wertungen (die eigene zaehlt
mit), gerundet - wie beim Bot. Erst ab TOWN_MIN Wertungen, sonst waere
eine einzelne schon "die Meinung der Town".
"""
import json
import os
import re

TOWN_MIN = 2                    # wie TOWN_MIN im Bot
HIT_AB = 85                     # wie fe/wertungen.HIT_AB
HIT_MIN = 3                     # TOWN-HIT erst ab so vielen Wertungen
GURKE_UNTER = 30
STREIT_AB = 30                  # Abstand hoechste/niedrigste Wertung
NUR_DU_AB = 80                  # "Nur du liebst es": du mindestens ...
NUR_DU_ABSTAND = 25             # ... und die anderen so viel darunter
EMPFEHLUNG_AB = 80              # "Von der Town empfohlen"
VERGLEICH_STREIT_AB = 15        # ab hier ist es ein Streit
VERGLEICH_N = 3                 # so viele Streitfaelle / Empfehlungen
ORDNER_MAX = 200                # Eintraege je Town-Ordner
FELDER = ("grafik", "sound", "musik", "effekte", "steuerung", "credit")
TITEL_MAX = 80
SYSTEM_MAX = 40
NAME_MAX = 32
DATEI = "/media/fat/frontend/town_wertungen.json"

_KLAMMER = re.compile(r"[\(\[\{][^\)\]\}]*[\)\]\}]")
_HACK = re.compile(r"^\s*(h\d*[a-z]?|hack.*|.*randomi[sz]er.*|t[+\-].*|"
                   r".*translat.*|.*uebersetz.*|.*übersetz.*)\s*$", re.I)
_ROEMISCH = {"ii": "2", "iii": "3", "iv": "4", "vi": "6", "vii": "7",
             "viii": "8", "ix": "9"}
_SYSKEY = re.compile(r"^[A-Za-z0-9_\-]{1,24}$")
_FAZIT = re.compile(r"^[a-z_]{1,20}$")


# ======================================================================
# DASSELBE SPIEL
# ======================================================================
def titel_norm(titel):
    """'Turrican II (Europe)' -> 'turrican 2'. Liefert (norm, hack)."""
    titel = str(titel or "")
    hack = any(_HACK.match(m.group(0)[1:-1])
               for m in _KLAMMER.finditer(titel))
    s = _KLAMMER.sub(" ", titel).lower().replace("&", " and ")
    s = re.sub(r"[^\w]+", " ", s).replace("_", " ")
    teile = s.split()
    if teile and teile[0] == "the" and len(teile) > 1:
        teile = teile[1:]
    if len(teile) > 1 and teile[-1] == "the":
        teile = teile[:-1]
    teile = [_ROEMISCH.get(w, w) for w in teile]
    return " ".join(teile)[:100], hack


def spiel_schluessel(syskey, titel):
    """'SNES|super mario world' - oder None, wenn nichts uebrig bleibt
    (dann wird das Spiel nicht geteilt)."""
    syskey = str(syskey or "")
    if not _SYSKEY.match(syskey):
        return None
    norm, hack = titel_norm(titel)
    norm = norm.replace("|", " ").strip()
    if not norm:
        return None
    return "%s|%s%s" % (syskey, norm, "|hack" if hack else "")


def _text(x, laenge):
    x = "".join(" " if c.isspace() else c for c in str(x or "")
                if c.isspace() or c.isprintable())
    return " ".join(x.split())[:laenge]


def _prozent(x):
    return x if isinstance(x, int) and not isinstance(x, bool) \
        and 0 <= x <= 100 else None


# ======================================================================
# DIE EIGENEN WERTUNGEN FUER DEN BOT
# ======================================================================
def lokal(eintraege, anzeigename, systemname):
    """Die eigenen Wertungen (fe/wertungen.alle().values()) als Liste fuer
    den Bot: [{"k", "titel", "system", "spass", "werte", "fazit"}].
    Zwei eigene Dateien, ein Spiel (Europe und USA): die neuere Wertung
    gilt."""
    raus = {}
    for e in eintraege:
        if not isinstance(e, dict):
            continue
        spass = _prozent(e.get("spass"))
        label = e.get("label")
        if spass is None or not label:
            continue
        # Schluessel aus dem Dateinamen (dort stehen Hack-Kennungen,
        # die der Anzeigename schon abgeschnitten hat), Titel fuer die
        # Anzeige aus dem Anzeigenamen
        titel = _text(anzeigename(label), TITEL_MAX)
        k = spiel_schluessel(e.get("syskey"), label)
        if not k or not titel:
            continue
        werte = {f: e[f] for f in FELDER if _prozent(e.get(f)) is not None}
        fazit = e.get("fazit") if isinstance(e.get("fazit"), str) \
            and _FAZIT.match(e["fazit"]) else ""
        w = {"k": k, "titel": titel,
             "system": _text(systemname(e.get("syskey")), SYSTEM_MAX) or "?",
             "spass": spass, "werte": werte, "fazit": fazit}
        datum = str(e.get("datum") or "")
        alt = raus.get(k)
        if alt is None or datum >= alt[0]:
            raus[k] = (datum, w)
    return [raus[k][1] for k in sorted(raus)]


def pakete(liste, hoechstens=25, bytes_max=7000):
    """Die Liste in Anfragen, die der Bot annimmt (WERTUNG_PAKET,
    MAX_KOERPER)."""
    paket, groesse = [], 40
    for e in liste:
        n = len(json.dumps(e).encode("utf-8")) + 2
        if paket and (len(paket) >= hoechstens or groesse + n > bytes_max):
            yield paket
            paket, groesse = [], 40
        paket.append(e)
        groesse += n
    if paket:
        yield paket


def _vergleichbar(w):
    return (w["spass"], w["titel"], w["system"],
            tuple(sorted(w["werte"].items())), w["fazit"])


def unterschied(lokal_liste, daten):
    """Was der Bot noch nicht weiss: (zu_senden, zu_loeschen). Geloescht
    wird nur, wenn es lokal ueberhaupt Wertungen gibt - eine leere oder
    unlesbare Datei soll nie alles beim Bot loeschen."""
    mein = {}
    for k, spiel in (daten or {}).get("spiele", {}).items():
        for w in spiel["w"]:
            if w["ich"]:
                mein[k] = (w["spass"], spiel["titel"], spiel["system"],
                           tuple(sorted(w["werte"].items())), w["fazit"])
    senden = [w for w in lokal_liste
              if mein.get(w["k"]) != _vergleichbar(w)]
    weg = []
    if lokal_liste:
        da = {w["k"] for w in lokal_liste}
        weg = sorted(k for k in mein if k not in da)
    return senden, weg


# ======================================================================
# WAS DER BOT SCHICKT
# ======================================================================
def saeubern(antwort):
    """Die Antwort von GET /api/wertungen - geprueft, gekuerzt. ->
    {"ich": id, "namen": {id: name}, "spiele": {k: {"titel", "system",
    "w": [{"id", "name", "ich", "spass", "fazit", "werte"}]}}} oder
    None."""
    if not isinstance(antwort, dict):
        return None
    ich = antwort.get("ich")
    if not isinstance(ich, int) or isinstance(ich, bool):
        return None
    namen = {}
    roh = antwort.get("namen")
    if isinstance(roh, dict):
        for sid, name in roh.items():
            try:
                namen[int(sid)] = _text(name, NAME_MAX) or "?"
            except (TypeError, ValueError):
                continue
    spiele = {}
    for s in antwort.get("spiele") or []:
        if not isinstance(s, dict) or not isinstance(s.get("k"), str):
            continue
        k = s["k"][:130]
        liste = []
        gesehen = set()
        for w in s.get("w") or []:
            if not isinstance(w, list) or len(w) < 2:
                continue
            sid, spass = w[0], _prozent(w[1])
            if not isinstance(sid, int) or isinstance(sid, bool) \
                    or spass is None or sid in gesehen:
                continue
            gesehen.add(sid)
            fazit = w[2] if len(w) > 2 and isinstance(w[2], str) \
                and _FAZIT.match(w[2]) else ""
            werte = {}
            if len(w) > 3 and isinstance(w[3], dict):
                werte = {f: w[3][f] for f in FELDER
                         if _prozent(w[3].get(f)) is not None}
            liste.append({"id": sid, "name": namen.get(sid, "?"),
                          "ich": sid == ich, "spass": spass,
                          "fazit": fazit, "werte": werte})
        if liste and k not in spiele:
            spiele[k] = {"titel": _text(s.get("t"), TITEL_MAX) or "?",
                         "system": _text(s.get("s"), SYSTEM_MAX) or "?",
                         "w": liste}
    return {"ich": ich, "namen": namen, "spiele": spiele}


def datei_lesen(pfad=None):
    try:
        with open(pfad or DATEI, encoding="utf-8") as f:
            return saeubern(json.load(f))
    except (OSError, ValueError):
        return None


def datei_schreiben(antwort, pfad=None):
    """Die letzte Antwort des Bots fuer den naechsten Start (ohne Netz).
    Nur Namen und Wertungen, kein Schluessel."""
    pfad = pfad or DATEI
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(antwort, f, ensure_ascii=False)
        os.replace(tmp, pfad)
        return True
    except (OSError, TypeError, ValueError):
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def datei_weg(pfad=None):
    try:
        os.remove(pfad or DATEI)
    except OSError:
        pass


# ======================================================================
# RECHNEN
# ======================================================================
def schnitt(werte):
    werte = list(werte)
    return int(float(sum(werte)) / len(werte) + 0.5) if werte else None


def town_wertung(spiel):
    """(Town-Wertung, Anzahl) - Town-Wertung None unter TOWN_MIN."""
    if not spiel:
        return None, 0
    n = len(spiel["w"])
    return (schnitt(w["spass"] for w in spiel["w"]) if n >= TOWN_MIN
            else None), n


def town_stempel(wert, anzahl):
    """'town_hit', 'town_gurke' oder None."""
    if wert is None or anzahl < HIT_MIN:
        return None
    if wert >= HIT_AB:
        return "town_hit"
    if wert < GURKE_UNTER:
        return "town_gurke"
    return None


def andere(spiel):
    """Die Wertungen der anderen, beste zuerst."""
    if not spiel:
        return []
    return sorted((w for w in spiel["w"] if not w["ich"]),
                  key=lambda w: (-w["spass"], w["name"].lower()))


def meine(spiel):
    for w in (spiel or {}).get("w", []):
        if w["ich"]:
            return w
    return None


def spieler(daten):
    """Die anderen mit Wertungen: [(id, name, anzahl)], nach Namen."""
    n = {}
    for spiel in (daten or {}).get("spiele", {}).values():
        for w in spiel["w"]:
            if not w["ich"]:
                n[w["id"]] = n.get(w["id"], 0) + 1
    namen = (daten or {}).get("namen", {})
    return sorted(((sid, namen.get(sid, "?"), z) for sid, z in n.items()),
                  key=lambda e: (e[1].lower(), e[0]))


def vergleich(daten, du, habe=None):
    """Du (die eigene Sammlung) und ein anderer Spieler (id du):
    {"gemeinsam", "gleich" (Prozent oder None), "einig", "streit":
    [(titel, system, ich, du)], "empfehlung": [(titel, system, du, k)],
    "nur_er": Anzahl}. habe(k): steht das Spiel in der eigenen Sammlung?
    (ohne habe gilt alles als vorhanden)."""
    gemeinsam, streit, empf, nur_er = [], [], [], 0
    for k, spiel in (daten or {}).get("spiele", {}).items():
        ich = meine(spiel)
        er = next((w for w in spiel["w"] if w["id"] == du and not w["ich"]),
                  None)
        if er is None:
            continue
        if ich is None:
            nur_er += 1
            if er["spass"] >= EMPFEHLUNG_AB and (habe is None or habe(k)):
                empf.append((spiel["titel"], spiel["system"], er["spass"],
                             k))
            continue
        d = ich["spass"] - er["spass"]
        gemeinsam.append(abs(d))
        if abs(d) >= VERGLEICH_STREIT_AB:
            streit.append((spiel["titel"], spiel["system"], ich["spass"],
                           er["spass"]))
    streit.sort(key=lambda e: (-abs(e[2] - e[3]), e[0].lower()))
    empf.sort(key=lambda e: (-e[2], e[0].lower()))
    gleich = None
    if gemeinsam:
        gleich = max(0, min(100, int(100 - float(sum(gemeinsam))
                                     / len(gemeinsam) + 0.5)))
    return {"gemeinsam": len(gemeinsam), "gleich": gleich,
            "einig": sum(1 for d in gemeinsam if d <= 10),
            "streit": streit[:VERGLEICH_N],
            "empfehlung": empf[:VERGLEICH_N], "nur_er": nur_er}


def ordner(daten, index):
    """Die vier Town-Ordner fuer das Testarchiv - nur Spiele, die in der
    eigenen Sammlung stehen. index: {k: (label, kind, arg)}. ->
    {"hits": [...], "streit": [...], "nur_du": [...], "empfohlen": [...]}
    mit Eintraegen (label, kind, arg), schon sortiert."""
    hits, streit, nur_du, empf = [], [], [], []
    for k, spiel in (daten or {}).get("spiele", {}).items():
        eintrag = index.get(k)
        if eintrag is None:
            continue
        name = spiel["titel"].lower()
        alle = [w["spass"] for w in spiel["w"]]
        wert, n = town_wertung(spiel)
        if wert is not None and wert >= HIT_AB:
            hits.append((-wert, -n, name, eintrag))
        if n >= 2 and max(alle) - min(alle) >= STREIT_AB:
            streit.append((-(max(alle) - min(alle)), 0, name, eintrag))
        ich = meine(spiel)
        rest = [w["spass"] for w in andere(spiel)]
        if ich is None:
            if rest and schnitt(rest) >= EMPFEHLUNG_AB:
                empf.append((-schnitt(rest), -len(rest), name, eintrag))
        elif rest and ich["spass"] >= NUR_DU_AB \
                and schnitt(rest) <= ich["spass"] - NUR_DU_ABSTAND:
            nur_du.append((-(ich["spass"] - schnitt(rest)), 0, name,
                           eintrag))
    return {n: [z[3] for z in sorted(l, key=lambda z: z[:3])][:ORDNER_MAX]
            for n, l in (("hits", hits), ("streit", streit),
                         ("nur_du", nur_du), ("empfohlen", empf))}


def knoten(daten, index, namen):
    """Der Ordner "Dragend Town" fuer das Testarchiv - oder None, wenn
    alle vier leer sind. namen: {"hits": "Town-Hits", ...}."""
    o = ordner(daten, index)
    unter = {}
    for schl in ("hits", "streit", "nur_du", "empfohlen"):
        if o[schl]:
            unter[namen[schl]] = {"folders": {}, "items": o[schl]}
    return {"folders": unter, "items": []} if unter else None
