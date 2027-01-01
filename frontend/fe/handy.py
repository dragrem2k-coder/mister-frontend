#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Handy-Seite: suchen und am Fernseher starten (Build 490).

http://<MiSTer>:8090/handy, ein Teil der Verwaltung im Browser
(fe/verwaltung.py). Von dort kommen der Schutz (nur Heimnetz, PIN, Kopf
X-Dragend) und der Server. Hier steht, was die Seite zeigt.

GESUCHT WIRD IN DER LISTE DES FRONTENDS, nicht auf der Karte. Ein Treffer
IST der Eintrag, den man auch am Fernseher markieren wuerde, samt allem,
was zum Start gehoert. Deshalb gehen auch Arcade und gezippte ROMs, was die
Spieleliste der Verwaltung nicht kann.

DER BROWSER SCHICKT NIE EINEN PFAD, nur die Kennung eines Treffers, den er
vorher von hier bekommen hat. Was nicht in der Liste steht, laesst sich so
auch nicht starten.

Alles laeuft in den Faeden des Webservers. Gestartet wird in der
Hauptschleife, hier wird nur der Auftrag uebergeben.
"""
import bisect
import os
import random
import re
import threading
import time
import zlib
from collections import OrderedDict

import fe.hybride as HYBRIDE
import fe.versteckt as VERSTECKT
from fe import game_state as GS
from fe.naming import display_name, eigene_namen
from fe.search import _normalize_for_search as norm

ARCADE = "ARCADE"
HYBRID = "HYBRID"
HTML = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "handy.html")


class Besetzt(Exception):
    """Es laeuft schon ein Spiel (args[0]: sein Name)."""


class Teil(object):
    """Ein System: seine Eintraege, sortiert, und alle Namen in EINEM Text.
    Darin sucht str.find() - auf dem Geraet rund hundertmal schneller, als
    jeden Namen einzeln anzusehen."""

    def __init__(self, key, name, eintraege):
        self.key, self.name = key, name
        eigene = eigene_namen() or {}
        paare = []
        for n, e in enumerate(eintraege, 1):
            zeile = norm(e[0]).replace("\n", " ")
            if e[0] in eigene:
                zeile = norm(eigene[e[0]]).replace("\n", " ") + " " + zeile
            paare.append((zeile, e))
            if not n % Handy.HAPPEN:
                time.sleep(Handy.PAUSE)
        paare.sort(key=lambda p: p[0])
        self.zeilen = [p[0] for p in paare]
        self.eintraege = [p[1] for p in paare]
        self.text = "\n".join(self.zeilen)
        self.anfang, n = [], 0
        for z in self.zeilen:
            self.anfang.append(n)
            n += len(z) + 1

    def suchen(self, worte, hoechstens):
        """[(Rang, Zeile, Nummer)] - alle Worte muessen vorkommen. Was mit
        dem ersten Wort anfaengt, kommt zuerst dran: Bei zu vielen Treffern
        faellt dann das Unwichtigste weg."""
        raus, vorn = [], worte[0]
        i = bisect.bisect_left(self.zeilen, vorn)
        while i < len(self.zeilen) and len(raus) < hoechstens \
                and self.zeilen[i].startswith(vorn):
            if all(w in self.zeilen[i] for w in worte):
                raus.append((0, self.zeilen[i], i))
            i += 1
        erstes = max(worte, key=len)
        stelle = self.text.find(erstes)
        while stelle >= 0 and len(raus) < hoechstens:
            i = bisect.bisect_right(self.anfang, stelle) - 1
            z = self.zeilen[i]
            if not z.startswith(vorn) and all(w in z for w in worte):
                raus.append((1 if " " + vorn in z else 2, z, i))
            stelle = self.text.find(erstes, self.anfang[i] + len(z))
        return raus


class Handy(object):
    HAPPEN = 400           # so viele Eintraege, dann kurz abgeben (GIL)
    PAUSE = 0.002
    SEITE = 40
    TREFFER_MAX = 400      # je System; mehr sieht niemand durch
    MERKEN = 4000          # Kennungen, die der Server noch kennt

    def __init__(self, kats_fn, start_fn, stand_fn, ende_fn=None,
                 gemerkte_fn=None, info_fn=None, geaendert_fn=None,
                 cover_fn=None, log=lambda *_: None):
        self.kats_fn = kats_fn
        self.start_fn = start_fn          # (sk, eintrag, wahl, beenden)
        self.stand_fn = stand_fn          # -> {"laeuft": Name oder None, ...}
        self.ende_fn = ende_fn or (lambda: False)
        self.gemerkte_fn = gemerkte_fn or (lambda: ())
        self.info_fn = info_fn or (lambda sk, eintrag: {})
        self.geaendert_fn = geaendert_fn or (lambda art: None)
        self.cover_fn = cover_fn or (lambda sk, name: None)
        self.log = log
        self._lock = threading.Lock()
        self._quelle = None
        self._teile = []
        self._kennungen = OrderedDict()

    # ------------------------------------------------------------ Liste
    def _kategorien(self):
        """Die Kategorien mit echten Spielen: [(key, name, knoten)]. Ein
        gemerkter Filter traegt das Kuerzel seines Systems und waere nur
        eine Wiederholung."""
        gemerkte = set(self.gemerkte_fn() or ())
        raus = []
        for name, knoten, sk in list(self.kats_fn() or ()):
            if not isinstance(knoten, dict):
                continue
            kurz = re.sub(r" \(\d+\)$", "", name)     # ohne die Anzahl
            if sk and kurz not in gemerkte:
                raus.append((sk, kurz, knoten))
            elif not sk and kurz == HYBRIDE.ANZEIGE:
                raus.append((HYBRID, kurz, knoten))
        return raus

    def _sammeln(self, sk, knoten, aus):
        raus, gesehen, stapel = [], set(), [knoten]
        while stapel:
            k = stapel.pop(0)
            for it in list(k.get("items") or ()):
                label, kind, arg = it[0], it[1], it[2]
                if kind == "game":
                    kennung = arg[0]
                elif kind == "core" and isinstance(arg, str) and (
                        sk == HYBRID or arg.lower().endswith(".mra")):
                    # update_all legt jede .mra in mehrere Ordner
                    kennung = arg.rsplit("/", 1)[-1]
                else:
                    continue
                if kennung in gesehen or VERSTECKT.ist_versteckt(
                        sk, label, aus):
                    continue
                gesehen.add(kennung)
                raus.append((label, kind, arg))
            for name, sub in list((k.get("folders") or {}).items()):
                if isinstance(sub, dict) and not sub.get("suche") \
                        and not VERSTECKT.ist_versteckt(sk, name, aus):
                    stapel.append(sub)
        return raus

    def teile(self):
        """Die Systeme samt Suchtext. Neu gebaut wird nur, wenn das Frontend
        eine andere Liste hat. Gemerkt werden die Knoten selbst, nicht ihre
        id(): Die vergibt Python nach dem Aufraeumen ein zweites Mal."""
        with self._lock:
            kats = self._kategorien()
            aus = VERSTECKT.laden()
            stand = (repr(sorted((k, sorted(v)) for k, v in aus.items())),
                     repr(sorted((eigene_namen() or {}).items())))
            alt = self._quelle
            if alt is not None and alt[1] == stand \
                    and len(alt[0]) == len(kats) and all(
                        a[2] is b[2] and a[:2] == b[:2]
                        for a, b in zip(alt[0], kats)):
                return self._teile
            t0 = time.monotonic()
            neu = []
            for sk, name, knoten in kats:
                if VERSTECKT.system_versteckt(sk, aus):
                    continue
                e = self._sammeln(sk, knoten, aus)
                if e:
                    neu.append(Teil(sk, name, e))
            self._teile, self._quelle = neu, (kats, stand)
            self.log("Handy-Seite: %d Spiele in %d Systemen vorbereitet "
                     "(%.1f s)" % (sum(len(x.eintraege) for x in neu),
                                   len(neu), time.monotonic() - t0))
            return neu

    # -------------------------------------------------------- Kennungen
    @staticmethod
    def _sk(eintrag):
        arg = eintrag[2]
        if eintrag[1] == "game":
            return arg[2]
        return ARCADE if arg.lower().endswith(".mra") else HYBRID

    def _merken(self, sk, eintrag):
        arg = eintrag[2]
        roh = "%s|%s|%s" % (sk, eintrag[0],
                            arg if isinstance(arg, str) else arg[0])
        roh = roh.encode("utf-8", "surrogatepass")
        kennung = "%08x%08x" % (zlib.crc32(roh), zlib.adler32(roh))
        with self._lock:
            self._kennungen[kennung] = (sk, eintrag)
            self._kennungen.move_to_end(kennung)
            while len(self._kennungen) > self.MERKEN:
                self._kennungen.popitem(last=False)
        return kennung

    def _finden(self, kennung):
        with self._lock:
            e = self._kennungen.get(str(kennung or ""))
        if e is None:
            raise ValueError("unbekannt")
        return e

    def _zeigen(self, sk, eintrag, favoriten, namen):
        label = eintrag[0]
        name = display_name(label)
        return {"id": self._merken(sk, eintrag), "name": name,
                # (USA), (Rev 1) ... - sonst sehen zwei Fassungen gleich aus
                "zusatz": label[len(name):].strip()
                if label.startswith(name) else "",
                "sys": sk, "system": namen.get(sk, sk),
                "favorit": GS.kennung(eintrag) in favoriten,
                "fav_geht": self._fav_geht(eintrag)}

    @staticmethod
    def _fav_geht(eintrag):
        return eintrag[1] == "game" or GS.ist_mra(eintrag[1], eintrag[2])

    def _namen(self):
        return dict((x.key, x.name) for x in self.teile())

    # ------------------------------------------------------------ Wege
    def systeme(self):
        return [{"key": x.key, "name": x.name, "anzahl": len(x.eintraege)}
                for x in self.teile()]

    def suchen(self, frage, sk="", von=0):
        """{"gesamt", "treffer"}: ohne Text die ganze Liste eines Systems,
        ohne beides nichts. "mehr": es gaebe noch mehr Treffer."""
        mehr = False
        teile = [x for x in self.teile() if not sk or x.key == sk]
        worte = norm(frage or "")[:80].split()
        von = max(0, int(von))
        if not worte:
            if not sk or not teile:
                return {"gesamt": 0, "treffer": []}
            x = teile[0]
            funde = [(0, "", i, x) for i in range(
                von, min(von + self.SEITE, len(x.eintraege)))]
            gesamt = len(x.eintraege)
        else:
            alle = []
            for x in teile:
                funde = x.suchen(worte, self.TREFFER_MAX)
                mehr = mehr or len(funde) >= self.TREFFER_MAX
                alle += [f + (x,) for f in funde]
            alle.sort(key=lambda f: f[:3])
            gesamt, funde = len(alle), alle[von:von + self.SEITE]
        favoriten, namen = GS.favoriten_kennungen(), self._namen()
        return {"gesamt": gesamt, "mehr": mehr,
                "treffer": [self._zeigen(x.key, x.eintraege[i], favoriten,
                                         namen) for _r, _z, i, x in funde]}

    def liste(self, art):
        roh = {"favoriten": GS.load_favorites,
               "zuletzt": GS.load_recent}.get(art)
        if roh is None:
            raise ValueError("unbekannt")
        favoriten, namen = GS.favoriten_kennungen(), self._namen()
        raus = []
        for e in roh():
            try:
                raus.append(self._zeigen(self._sk(e), e, favoriten, namen))
            except (TypeError, IndexError, AttributeError):
                continue                  # von Hand verstellter Eintrag
        return {"gesamt": len(raus), "treffer": raus}

    def zufall(self, sk=""):
        teile = [x for x in self.teile() if not sk or x.key == sk]
        n = sum(len(x.eintraege) for x in teile)
        if not n:
            raise ValueError("keine Spiele")
        i = random.randrange(n)
        for x in teile:
            if i < len(x.eintraege):
                return self._zeigen(x.key, x.eintraege[i],
                                    GS.favoriten_kennungen(), self._namen())
            i -= len(x.eintraege)

    def spiel(self, kennung):
        """Was das Fenster zu einem Spiel fragt - dasselbe wie am Fernseher.
        kern: None (keine Wahl), "normal" oder "ra" (so lief es zuletzt),
        discs: die Namen der Discs, stelle: None oder die gemerkte Stelle."""
        sk, e = self._finden(kennung)
        raus = {"kern": None, "discs": [], "stelle": None,
                "favorit": GS.kennung(e) in GS.favoriten_kennungen()}
        if e[1] == "game":
            raus.update(self.info_fn(sk, e))
        return raus

    def cover(self, kennung):
        sk, e = self._finden(kennung)
        return self.cover_fn(sk, e[0])

    def favorit(self, kennung):
        _sk, e = self._finden(kennung)
        if not self._fav_geht(e):
            raise ValueError("als Favorit nicht moeglich")
        jetzt = GS.favorit_umschalten(e)
        self.geaendert_fn("favoriten")
        return jetzt

    def start(self, kennung, k):
        sk, e = self._finden(kennung)
        kern, disc = k.get("kern"), k.get("disc")
        if kern not in (None, "normal", "ra"):
            raise ValueError("unbekannter Core")
        if disc is not None and (type(disc) is not int
                                 or not 0 <= disc < 100):
            raise ValueError("unbekannte Disc")
        self.start_fn(sk, e, {"kern": kern, "disc": disc,
                              "weiter": k.get("weiter") is True},
                      k.get("beenden") is True)

    def api(self, methode, pfad, q, k):
        """(Status, Objekt) oder (Status, Typ, Bytes) fuer /api/handy/..."""
        weg = pfad[len("/api/handy/"):]

        def eins(name):
            return (q.get(name) or [""])[0]
        try:
            if methode == "GET":
                if weg == "stand":
                    return 200, self.stand_fn()
                if weg == "systeme":
                    return 200, self.systeme()
                if weg == "suche":
                    try:
                        von = int(eins("von") or 0)
                    except ValueError:
                        raise ValueError("Bereich ungueltig")
                    return 200, self.suchen(eins("q"), eins("sys"), von)
                if weg == "liste":
                    return 200, self.liste(eins("art"))
                if weg == "zufall":
                    return 200, self.zufall(eins("sys"))
                if weg == "spiel":
                    return 200, self.spiel(eins("id"))
                if weg == "cover":
                    c = self.cover(eins("id"))
                    return (200,) + tuple(c) if c \
                        else (404, {"fehler": "kein Cover"})
            elif methode == "POST":
                k = k if isinstance(k, dict) else {}
                if weg == "start":
                    self.start(k.get("id"), k)
                    return 200, {"ok": True}
                if weg == "favorit":
                    return 200, {"favorit": self.favorit(k.get("id"))}
                if weg == "ende":
                    return 200, {"ok": bool(self.ende_fn())}
        except Besetzt as b:
            return 409, {"fehler": "laeuft", "name": b.args[0]}
        return 404, {"fehler": "unbekannt"}
