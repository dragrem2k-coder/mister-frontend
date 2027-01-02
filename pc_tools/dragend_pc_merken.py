#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.3: die Listen vom MiSTer am PC merken.

NUTZER: "wenn das PC-Programm laeuft, liest er immer wieder komplett aus,
was auf dem MiSTer ist, Anleitungen, ROMs - kann sich das Programm das nicht
merken und dann eher einen Button einbauen, der aktualisiert?"

  Merker    die Listen selbst: im Speicher und als Datei je MiSTer, Art und
            System, neben den Einstellungen im Ordner "listen"
  Merken    Teil von App: laden, zeigen, der Knopf "Neu einlesen"

Eine gemerkte Liste gilt nur fuer denselben Build des MiSTer und dieselben
Ordner des Systems. Fehlte beim Einlesen eine Platte, zaehlt sie also nicht
mehr, sobald die Platte wieder da ist.

Was dieses Programm selbst aendert, traegt es nach (weg(), cover_da()) oder
vergisst die Liste (vergessen()), dann wird sie beim naechsten Ansehen neu
gelesen.
"""
import json
import os
import re
import threading
import time

import dragend_pc_netz as NETZ

FORMAT = 1
ALT_NAMEN = 130                      # Sekunden, siehe GEFRAGT in ..._netz
NACHFRAGEN = 40


def _lesen(k, sk):
    """k.lesen(), aber nie mit alten Namen: Wurde eben erst gefragt, kommen
    die Spiele dazu aus der frisch gelesenen Liste."""
    vor = NETZ.GEFRAGT.get((k.host, k.port, sk))
    eben = vor is not None and time.monotonic() - vor < ALT_NAMEN
    alt = k.lesen(sk)
    if not eben:
        return alt
    da, raus, neu = {x[0]: x for x in alt}, {}, 0
    for s in k.spiele(sk):
        n = s["name"]
        if n in raus:
            continue
        raus[n] = da.get(n)
        if raus[n] is None:
            neu, art = neu + 1, ""
            if neu <= NACHFRAGEN:
                art = (k.spiel_lesen(sk, n).get("anleitung") or {}).get(
                    "art", "")
            raus[n] = [n, s["anzeige"], art]
    return list(raus.values())


# Art -> Frage an den MiSTer
ARTEN = {"spiele": lambda k, sk: k.spiele(sk),
         "cover": lambda k, sk: k.cover_stand(sk),
         "lesen": _lesen,
         # 2.8: was es an Bildern und Anleitungen gibt (dragend_pc_laden)
         "docs": lambda k, sk: k.docs_stand(sk)}
MIT_ANGABEN = ("cover", "docs")      # diese Listen sind ein dict

TEXTE = {
    "de": {
        "me_neu": "Neu einlesen", "me_liest": "Lese vom MiSTer …",
        "me_stand": "Stand: %s", "me_heute": "heute %s",
        "me_gestern": "gestern %s", "me_datum": "%d.%m. %H:%M",
        "me_weg": "Das ging nicht. Vielleicht gibt es die Datei auf dem "
        "MiSTer nicht mehr. Die Liste wird neu gelesen."},
    "en": {
        "me_neu": "Read again", "me_liest": "Reading from the MiSTer …",
        "me_stand": "As of %s", "me_heute": "today %s",
        "me_gestern": "yesterday %s", "me_datum": "%Y-%m-%d %H:%M",
        "me_weg": "That did not work. The file may no longer be on the "
        "MiSTer. The list is being read again."}}


def wann(zeit, t, jetzt=None):
    """"heute 13:40", "gestern 13:40" oder "28.12. 13:40"."""
    z = time.localtime(zeit)
    uhr = time.strftime("%H:%M", z)
    tag = time.localtime(jetzt or time.time())
    mittag = time.mktime(tag[:3] + (12, 0, 0, 0, 0, -1))
    if z[:3] == tag[:3]:
        return t["me_heute"] % uhr
    if z[:3] == time.localtime(mittag - 86400)[:3]:
        return t["me_gestern"] % uhr
    return time.strftime(t["me_datum"], z)


def betroffen(systeme, pfad):
    """Was eine Aenderung an pfad (vom Laufwerk aus) an den Listen aendert:
    [(Art oder None, System oder None)]. None heisst: alle."""
    p = [x for x in str(pfad).lower().split("/") if x]
    if not p:
        return [(None, None)]
    if p[0] == "docs":
        return [("lesen", None), ("cover", None)]
    if p[0] == "frontend":
        return [("cover", None)]
    raus = []
    for s in systeme:
        for o in s.get("ordner") or ():
            o = [x for x in o.lower().split("/") if x]
            # /media/usb0/games/SNES: das Laufwerk vorne ist unbekannt tief
            if any(o[i:][:len(p)] == p[:len(o) - i]
                   for i in range(len(o))):
                raus.append((None, s["key"]))
                break
    if not raus and p[0] == "games":
        # ein Ordner, den es beim Verbinden noch nicht gab
        raus.append((None, None))
    return raus


class Merker(object):
    def __init__(self, ordner):
        self.ordner = ordner
        self.d = {}                  # (host, art, sk) -> Eintrag
        self.nr = {}                 # (host, art, sk) -> wie oft vergessen
        self.sperre = threading.RLock()

    # ------------------------------------------------------- Dateien
    @staticmethod
    def _sauber(s):
        return re.sub(r"[^A-Za-z0-9.-]|^\.|\.$",
                      lambda m: "_%x_" % ord(m.group()), str(s))

    def _mister(self, host):
        return os.path.join(self.ordner, self._sauber(host.lower()))

    def _datei(self, key):
        return os.path.join(self._mister(key[0]), "%s_%s.json" % (
            key[1], self._sauber(key[2])))

    # ------------------------------------------------------- Fragen
    def marke(self, host, art, sk):
        """Vor dem Lesen holen: Wird die Liste waehrenddessen vergessen,
        nimmt setzen() das Gelesene nicht mehr an."""
        with self.sperre:
            return self.nr.setdefault((host, art, sk), 0)

    def holen(self, host, art, sk, build, ordner):
        """Der gueltige Eintrag {"zeit", "daten", ...} oder None."""
        with self.sperre:
            e = self._lesen((host, art, sk))
            if e is None or e.get("build") != build \
                    or e.get("ordner") != sorted(ordner or ()):
                return None
            return e

    def _lesen(self, key):
        """Aus dem Speicher, sonst aus der Datei. Eine beschaedigte oder
        fremde Datei zaehlt wie keine."""
        e = self.d.get(key)
        if e is None:
            try:
                with open(self._datei(key), encoding="utf-8") as f:
                    e = json.load(f)
                if e["format"] != FORMAT or not isinstance(
                        e["daten"], dict if key[1] in MIT_ANGABEN else list):
                    return None
                e["zeit"] = float(e["zeit"])
            except (OSError, ValueError, KeyError, TypeError):
                return None
            self.d[key] = e
        return e

    # ------------------------------------------------------- Aendern
    def setzen(self, host, art, sk, build, ordner, daten, marke):
        """-> Eintrag, oder None: inzwischen vergessen, neu fragen."""
        key = (host, art, sk)
        with self.sperre:
            if self.nr.get(key, 0) != marke:
                return None
            e = self.d[key] = {
                "format": FORMAT, "zeit": time.time(), "build": build,
                "ordner": sorted(ordner or ()), "daten": daten}
            self._schreiben(key)
            return e

    def _schreiben(self, key):
        ziel = self._datei(key)
        try:
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            with open(ziel + ".tmp", "w", encoding="utf-8") as f:
                f.write(json.dumps(self.d[key], ensure_ascii=False))
            os.replace(ziel + ".tmp", ziel)
        except OSError:
            pass                     # dann eben nur im Speicher

    def vergessen(self, host=None, art=None, sk=None, docs=True):
        """Alles, was passt - None heisst: jeder MiSTer, jede Art, jedes
        System. Cover und Anleitungen stehen auch in der Liste "docs", die
        geht mit, ausser mit docs=False."""
        if docs and art in ("cover", "lesen"):
            self.vergessen(host, "docs", sk)
        with self.sperre:
            for key in set(self.d) | set(self.nr):
                if host in (None, key[0]) and art in (None, key[1]) \
                        and sk in (None, key[2]):
                    self.d.pop(key, None)
                    self.nr[key] = self.nr.get(key, 0) + 1
            if host is not None:
                orte = [self._mister(host)]
            else:
                try:
                    orte = [os.path.join(self.ordner, n)
                            for n in os.listdir(self.ordner)]
                except OSError:
                    orte = []
            for o in orte:
                for a in ARTEN if art is None else (art,):
                    self._weg(o, a, sk)

    def _weg(self, ort, art, sk):
        try:
            namen = os.listdir(ort)
        except OSError:
            return
        for n in namen:
            if n == "%s_%s.json" % (art, self._sauber(sk)) if sk is not None \
                    else n.startswith(art + "_") and n.endswith(".json"):
                try:
                    os.remove(os.path.join(ort, n))
                except OSError:
                    pass

    def _aendern(self, host, art, sk, fn):
        key = (host, art, sk)
        with self.sperre:
            # was gerade unterwegs ist, kennt die Aenderung vielleicht nicht
            self.nr[key] = self.nr.get(key, 0) + 1
            e = self._lesen(key)
            if e is not None:
                fn(e["daten"])
                self._schreiben(key)

    def spiel_weg(self, host, sk, pfad, name):
        """Eine geloeschte ROM aus allen drei Listen nehmen."""
        noch = [False]

        def spiele(d):
            d[:] = [x for x in d if x["pfad"] != pfad]
            noch[0] = any(x["name"] == name for x in d)

        def cover(d):
            fehlte = [x for x in d["fehlend"] if x["pfad"] == pfad]
            d["fehlend"] = [x for x in d["fehlend"] if x["pfad"] != pfad]
            d["spiele"] = max(0, d["spiele"] - 1)
            if not fehlte:
                d["mit"] = max(0, d["mit"] - 1)

        def lesen(d):
            if not noch[0]:
                d[:] = [x for x in d if x[0] != name]

        def docs(d):
            if not noch[0]:
                d["spiele"] = [x for x in d["spiele"] if x[0] != name]
        self._aendern(host, "spiele", sk, spiele)
        self._aendern(host, "cover", sk, cover)
        self._aendern(host, "lesen", sk, lesen)
        self._aendern(host, "docs", sk, docs)

    def cover_da(self, host, sk, name):
        """name hat jetzt ein Cover. Es gilt fuer alle Spiele, die so
        heissen, egal in welchem Unterordner."""
        def cover(d):
            alt = len(d["fehlend"])
            d["fehlend"] = [x for x in d["fehlend"] if x["name"] != name]
            d["mit"] += alt - len(d["fehlend"])
        self._aendern(host, "cover", sk, cover)

        def docs(d):
            for x in d["spiele"]:
                if x[0] == name and "c" not in x[2]:
                    x[2] += "c"
        self._aendern(host, "docs", sk, docs)

    def docs_da(self, host, sk, fn):
        """Geladene Bilder und Anleitungen: fn traegt sie in die Spiele
        ein."""
        self._aendern(host, "docs", sk, lambda d: fn(d["spiele"]))


# --------------------------------------------------------- Oberflaeche
class Merken(object):
    """Teil von App - self ist die Oberflaeche aus dragend_pc.py.

    Eine "seite" ist, wer eine Liste zeigt: rom, cover, alle (alle Spiele
    auf der Cover-Seite) oder lesen. rom und alle zeigen dieselbe Liste."""

    F = {}
    ME_ART = {"rom": "spiele", "alle": "spiele", "cover": "cover",
              "lesen": "lesen"}

    def merken_anfang(self):
        self.merker = Merker(os.path.join(os.path.dirname(
            self.einst_pfad or self.einst_pfad_vorgabe()), "listen"))
        # (host, art, sk, Build) -> {seite: wer wartet}
        self.me_offen = {}
        self.me_zeile = {}           # seite -> (Text, Knopf)
        self.me_gezeigt = {}         # seite -> Eintrag

    def me_leiste(self, eltern, seite, befehl):
        """"Stand: heute 13:40" und der Knopf "Neu einlesen"."""
        z = self.ctk.CTkFrame(eltern, fg_color="transparent")
        k = self.ctk.CTkButton(
            z, text="↻ " + self.t["me_neu"], command=befehl, height=26,
            width=112, corner_radius=8, fg_color=self.F["feld"],
            hover_color=self.F["feld2"], text_color=self.F["text"],
            font=self._schrift(12), state="disabled")
        k.pack(side="right")
        s = self._label(z, "", 11, farbe=self.F["leise"])
        s.pack(side="right", padx=8)
        self.me_zeile[seite] = (s, k)
        return z

    def me_host(self, klient=None):
        k = klient or self.klient
        return k.host if k.port == NETZ.PORT else "%s:%d" % (k.host, k.port)

    def me_liest(self, seite, menue):
        """Wird die Liste dieser Seite gerade gelesen?"""
        s = self._sys(menue)
        return s is not None and self.klient is not None and seite in \
            self.me_offen.get((self.me_host(), self.ME_ART[seite],
                               s["key"], self.mister_build), ())

    def _me_stand(self, seite, zeit=None, liest=False):
        if seite in self.me_zeile:
            text, knopf = self.me_zeile[seite]
            text.configure(text=self.t["me_liest"] if liest else
                           self.t["me_stand"] % wann(zeit, self.t)
                           if zeit else "")
            knopf.configure(state="disabled" if liest else "normal")

    def me_laden(self, seite, menue, zeigen, neu=False, fehler=None,
                 nur_neues=False):
        """Die Liste fuer das System in menue: gemerkt, sonst vom MiSTer.
        neu: auf jeden Fall lesen, und auch die anderen Seiten lesen dieses
        System beim naechsten Mal neu. nur_neues: nichts tun, wenn sie schon
        so dasteht. -> True: war gemerkt und ist gezeigt."""
        s, k = self._sys(menue), self.klient
        if s is None or k is None:
            self.me_gezeigt.pop(seite, None)
            if seite in self.me_zeile:
                self.me_zeile[seite][0].configure(text="")
                self.me_zeile[seite][1].configure(state="disabled")
            return False
        art, sk, ordner = self.ME_ART[seite], s["key"], s.get("ordner")
        host, build = self.me_host(), self.mister_build
        if neu:
            self.merker.vergessen(host, sk=sk)
        e = self.merker.holen(host, art, sk, build, ordner)
        if e is not None:
            if nur_neues and self.me_gezeigt.get(seite) is e:
                return True
            self._me_zeigen(seite, zeigen, e)
            return True
        self._me_stand(seite, liest=True)
        self.me_gezeigt.pop(seite, None)
        key = (host, art, sk)
        schon = key + (build,) in self.me_offen
        self.me_offen.setdefault(key + (build,), {})[seite] = (
            menue, zeigen, fehler)
        if schon:
            return False             # ist schon unterwegs
        marke = self.merker.marke(*key)

        def arbeit():
            return self.merker.setzen(host, art, sk, build, ordner,
                                      ARTEN[art](k, sk), marke)

        def wer():
            """Die Seiten, die noch dieses System zeigen."""
            alle = self.me_offen.pop(key + (build,), {})
            if self.klient is None or self.me_host() != host \
                    or self.mister_build != build:
                return []
            return [(n, x) for n, x in alle.items()
                    if (self._sys(x[0]) or {}).get("key") == sk]

        def fertig(e):
            for n, (m, z, f) in wer():
                if e is None:        # hat sich waehrenddessen geaendert
                    self.me_laden(n, m, z, False, f)
                else:
                    self._me_zeigen(n, z, e)

        def schief(x):
            gemeldet = False
            for n, (_m, _z, f) in wer():
                self._me_stand(n)
                if f is not None:
                    f(x)
                elif not gemeldet:
                    gemeldet = True
                    self._fehler_zeigen(x)
        self.hintergrund(arbeit, fertig, schief)
        return False

    def _me_zeigen(self, seite, zeigen, e):
        self.me_gezeigt[seite] = e
        self._me_stand(seite, e["zeit"])
        zeigen(e["daten"])

    def me_vergessen(self, art=None, sk=None, klient=None, docs=True):
        if klient is not None or self.klient is not None:
            self.merker.vergessen(self.me_host(klient), art, sk, docs)

    def me_datei(self, klient, pfade):
        """Im Fenster "Dateien" hat sich an pfade etwas geaendert."""
        weg = set()
        for p in pfade:
            weg.update(betroffen(self.systeme, p))
        for art, sk in weg:
            self.me_vergessen(art, sk, klient)

    def me_fehler(self, e, neu_laden):
        """Etwas aus einer gemerkten Liste ging nicht. Lehnt der MiSTer den
        Weg ab, gibt es die Datei wohl nicht mehr: neu lesen."""
        if str(e) in ("nicht erlaubt", "nicht da") and getattr(
                e, "status", 400) == 400:
            self._meldung("showinfo", self.t["me_weg"])
            neu_laden()
        else:
            self._fehler_zeigen(e)
