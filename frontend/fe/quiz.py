#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Retro-Quiz des Tages (Build 413).

NUTZER (zu den Town-Ideen mit Beispielbildern): "4 und 5 machen wir" -
Nummer 5 war das Retro-Quiz: jeden Tag zehn Fragen aus den Daten der
EIGENEN Spiele, die Punkte gehen in eine Tagesliste der Town.

WOHER DIE FRAGEN KOMMEN. Aus denselben Spieledaten wie Filter und
"Aehnliche Spiele": Entwickler, Jahr, Gattung. Vier Arten:

    entwickler  Welches Studio hat <Spiel> (<System>, <Jahr>) entwickelt?
    jahr        In welchem Jahr erschien <Spiel> (<System>)?
    gattung     Was fuer ein Spiel ist <Spiel> (<System>)?
    spiel       Welches Spiel erschien <Jahr> von <Entwickler>?

Die falschen Antworten kommen aus derselben Sammlung (andere Entwickler,
andere Gattungen, andere Spiele) - und duerfen nie zufaellig auch
richtig sein: bei "spiel" faellt jedes Spiel desselben Entwicklers aus
demselben Jahr als falsche Antwort weg.

JEDEN TAG NEU, FUER DEN TAG GLEICH. Der Zufall wird mit dem Datum
gestartet: wer am selben Tag noch einmal spielt, bekommt dieselben
Fragen. Deshalb zaehlt fuer die Town nur der ERSTE Versuch des Tages
(gemerkt in QUIZ_DATEI, der Bot nimmt ohnehin nur das erste Ergebnis).

PUNKTE: richtig 100, dazu bis 50 fuer Tempo (0 s: 50, ab 10 s: 0).

Reine Rechnerei plus die kleine Merkdatei - kein Zeichnen.
"""
import json
import os
import random

from fe.town_wertung import titel_norm

FRAGEN = 10
PUNKTE = 100
BONUS_MAX = 50
BONUS_SEK = 10.0
PUNKTE_MAX = FRAGEN * (PUNKTE + BONUS_MAX)
STICHPROBE = 600              # so viele Spiele werden angesehen
ARTEN = ("entwickler", "jahr", "gattung", "spiel")
JAHR_MIN, JAHR_MAX = 1970, 2030
QUIZ_DATEI = "/media/fat/frontend/quiz.json"


def punkte(richtig, sekunden):
    """Punkte fuer eine Antwort."""
    if not richtig:
        return 0
    try:
        sek = max(0.0, float(sekunden))
    except (TypeError, ValueError):
        sek = BONUS_SEK
    bonus = BONUS_MAX - int(sek * BONUS_MAX / BONUS_SEK)
    return PUNKTE + max(0, min(BONUS_MAX, bonus))


def zufall(datum):
    """Derselbe Zufall fuer denselben Tag."""
    return random.Random("dragend-quiz|%s" % datum)


def _verschieden(werte, ohne, n, rng):
    """n verschiedene Werte aus werte, die nicht (ohne Gross/klein) ohne
    sind - oder None."""
    gesehen = {str(ohne).lower()}
    kand = []
    for w in werte:
        lw = str(w).lower()
        if lw not in gesehen:
            gesehen.add(lw)
            kand.append(w)
    if len(kand) < n:
        return None
    return rng.sample(kand, n)


def _frage(art, sp, pools, spiele, rng):
    """Eine Frage zu einem Spiel - oder None, wenn es nicht geht."""
    if art == "entwickler" and sp["entw"] and sp["jahr"]:
        falsch = _verschieden(pools["entw"], sp["entw"], 3, rng)
        richtig = sp["entw"]
    elif art == "jahr" and sp["jahr"]:
        um = [sp["jahr"] + d for d in (-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5,
                                       6)
              if JAHR_MIN <= sp["jahr"] + d <= JAHR_MAX]
        falsch = _verschieden([str(j) for j in um], str(sp["jahr"]), 3, rng)
        richtig = str(sp["jahr"])
    elif art == "gattung" and sp["gattung"]:
        falsch = _verschieden(pools["gattung"], sp["gattung"], 3, rng)
        richtig = sp["gattung"]
    elif art == "spiel" and sp["entw"] and sp["jahr"]:
        eigen = titel_norm(sp["titel"])
        andere = [x["titel"] for x in spiele
                  if titel_norm(x["titel"]) != eigen
                  and not (x["entw"].lower() == sp["entw"].lower()
                           and x["jahr"] == sp["jahr"])]
        # verschiedene Titel - auch zwei Fassungen eines Spiels nur einmal
        einmal, titel = set(), []
        for x in andere:
            n = titel_norm(x)
            if n not in einmal:
                einmal.add(n)
                titel.append(x)
        falsch = _verschieden(titel, sp["titel"], 3, rng)
        richtig = sp["titel"]
    else:
        return None
    if not falsch:
        return None
    antworten = falsch + [richtig]
    rng.shuffle(antworten)
    return {"art": art, "titel": sp["titel"], "system": sp["system"],
            "jahr": sp["jahr"], "entw": sp["entw"],
            "antworten": antworten, "richtig": antworten.index(richtig)}


def fragen_bauen(spiele, rng, n=FRAGEN):
    """spiele: [{"titel", "system", "jahr" (int/0), "entw", "gattung"}] -
    schon in einer festen Reihenfolge. -> bis zu n Fragen, jedes Spiel
    hoechstens einmal, die Arten abwechselnd."""
    spiele = [s for s in spiele if s.get("titel")]
    pools = {"entw": sorted({s["entw"] for s in spiele if s["entw"]},
                            key=str.lower),
             "gattung": sorted({s["gattung"] for s in spiele
                                if s["gattung"]}, key=str.lower)}
    reihe = list(spiele)
    rng.shuffle(reihe)
    arten = list(ARTEN)
    rng.shuffle(arten)
    fragen, benutzt = [], set()
    for sp in reihe:
        if len(fragen) >= n:
            break
        norm = titel_norm(sp["titel"])
        if norm in benutzt:
            continue
        for k in range(len(arten)):
            art = arten[(len(fragen) + k) % len(arten)]
            f = _frage(art, sp, pools, spiele, rng)
            if f is not None:
                fragen.append(f)
                benutzt.add(norm)
                break
    return fragen


# ---------------------------------------------------------- Merkdatei
def stand_lesen(pfad=None):
    """{"datum", "punkte", "richtig", "gesendet"} - oder {}."""
    try:
        with open(pfad or QUIZ_DATEI, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


def stand_schreiben(daten, pfad=None):
    pfad = pfad or QUIZ_DATEI
    tmp = pfad + ".tmp"
    try:
        ordner = os.path.dirname(pfad)
        if ordner:
            os.makedirs(ordner, exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(daten, f)
        os.replace(tmp, pfad)
        return True
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def heute_gespielt(datum, pfad=None):
    """Wurde heute schon gespielt (dann zaehlt ein neuer Versuch nicht)?"""
    return stand_lesen(pfad).get("datum") == datum
