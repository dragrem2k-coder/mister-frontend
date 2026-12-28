#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 1.7: Cover und Miniaturen direkt auf der SD-Karte.

NUTZER: "Schoen waere auch wenn dann gleich am PC mit der Karte die
Miniaturen erstellt werden von den Roms die drauf sind".

Der Komplettlauf (dragend_pc_arbeit.KomplettLauf) kann das schon, nur ueber
das Netz: Er fragt einen Klienten nach fehlenden Covern, laedt sie, laesst
den Auftrag erstellen und rechnet. Hier bekommt er einen Klienten, der statt
mit dem MiSTer mit der Karte im Kartenleser arbeitet. Was der MiSTer sonst
beantwortet, beantwortet Dragend selbst in einem eigenen Prozess
(dragend_pc_mister.py).

GESCHRIEBEN WIRD NUR: neue Cover in den Cover-Ordner von Dragend und
Miniaturen in dessen Zwischenspeicher. Ein vorhandenes Cover wird nie
ersetzt, auf eine USB-Platte wird nie geschrieben.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

import dragend_kern as KERN
import dragend_pc_karte as KARTE
import dragend_pc_mister as MISTER
from dragend_pc_arbeit import KomplettLauf
from dragend_pc_karte import KartenFehler

# Nur 1080p. NUTZER: "Glaube jeder nutzt nur 1080p also volle Aufloesung, die
# anderen koennen wir uns auch sparen". Fuer die Roehre rechnet der MiSTer.
BREITE, HOEHE = 1920, 1080
FREI_LASSEN = 300 * 1024 * 1024      # so viel bleibt auf der Karte frei
PLATZ_ALLE = 50                      # so oft wird nachgesehen (Dateien)


def pfad_auf(wurzeln, pfad):
    """MiSTer-Pfad -> Pfad am PC, None wenn er nicht auf diese Laufwerke
    fuehrt oder hinaus will."""
    teile = str(pfad).split("/")
    if ".." in teile or "\\" in pfad or ":" in pfad:
        return None
    for vorn, wo in wurzeln:
        if pfad.startswith(vorn + "/"):
            return os.path.join(wo, *[t for t in pfad[len(vorn):].split("/")
                                      if t])
    return None


def zeit_setzen(pfad):
    """Eine Aenderungszeit, die beide Seiten sicher gleich lesen: volle
    Hundertstel (mehr merkt sich exFAT nicht) und nie glatt, damit
    ohne_zone() die Datei nicht mit einer alten verwechselt."""
    t = int(time.time()) * 10 ** 9 + 370000000
    os.utime(pfad, ns=(t, t))


class KartenKlient(object):
    """Beantwortet dem Komplettlauf, was sonst der MiSTer beantwortet."""

    def __init__(self, karte, code, ablage, usb=None, cover=True,
                 python=None, melden=None):
        self.karte, self.code, self.ablage = karte, code, ablage
        self.usb, self.cover = usb, cover
        self.wurzeln = [(MISTER.FAT, karte)] + (
            [(MISTER.USB, usb)] if usb else [])
        self.python = python
        self.melden = melden or (lambda was: None)
        self.stopp = threading.Event()
        self.notaus = lambda: None          # haelt den ganzen Lauf an
        self.grund = None
        self.fehlend, self.auftrag, self.basen = {}, None, None
        self._n = 0
        self._sperre = threading.Lock()

    # ---- Dragend rechnen lassen
    def dragend(self, was):
        ergebnis = os.path.join(self.ablage, "ergebnis_%s.json" % was[0])
        angaben = os.path.join(self.ablage, "angaben.json")
        for p in (ergebnis, ergebnis + ".stand"):
            if os.path.exists(p):
                os.remove(p)
        welt = os.path.join(self.ablage, "welt")
        os.makedirs(welt, exist_ok=True)
        with open(angaben, "w", encoding="utf-8") as f:
            json.dump({
                "karte": self.karte, "usb": self.usb, "code": self.code,
                "ablage": welt, "breite": BREITE, "hoehe": HOEHE,
                "versatz": MISTER.versatz_jetzt(), "was": was,
                "art": KARTE.dateisystem(self.karte),
                "usb_art": KARTE.dateisystem(self.usb) if self.usb else "",
                "ergebnis": ergebnis}, f)
        if getattr(sys, "frozen", False):
            befehl = [sys.executable, MISTER.KENNWORT, angaben]
        else:
            befehl = [self.python or sys.executable, MISTER.__file__,
                      angaben]
        p = subprocess.Popen(
            befehl, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        letzter = None
        while p.poll() is None:
            if self.stopp.wait(0.1):
                p.kill()
                p.wait()
                return None
            try:
                with open(ergebnis + ".stand", encoding="utf-8") as f:
                    s = json.load(f)["was"]
                if s != letzter:
                    letzter = s
                    self.melden(s)
            except (OSError, ValueError, KeyError):
                pass
        try:
            with open(ergebnis, encoding="utf-8") as f:
                erg = json.load(f)
        except (OSError, ValueError):
            erg = {"fehler": "Prozess endete mit %s" % p.returncode}
        if "fehler" in erg:
            raise KartenFehler("dragend", erg["fehler"].strip()
                               .splitlines()[-1][:300])
        return erg

    def vorbereiten(self):
        """Vor dem Lauf: fehlende Cover oder gleich der Auftrag."""
        erg = self.dragend(["fehlend"] if self.cover else ["auftrag"])
        if erg is None:
            return
        if self.cover:
            self.fehlend, self.basen = erg["fehlend"], erg["basen"]
        else:
            self._auftrag_nehmen(erg["auftrag"])

    def _auftrag_nehmen(self, a):
        if a.get("algo") != KERN.THUMB_ALGO_VERSION:
            raise KartenFehler("andere_fassung", "%s/%s" % (
                a.get("algo"), KERN.THUMB_ALGO_VERSION))
        self.auftrag = a

    # ---- was der Komplettlauf fragt
    def info(self):
        return {"profil": "hd"}

    def systeme(self):
        return [{"key": k} for k in self.fehlend]

    def cover_fehlend(self, sk, von, anzahl):
        f = self.fehlend[sk]["fehlend"]
        bis = min(len(f), von + anzahl)
        return {"boxart": True, "spiele": len(f), "von": von, "bis": bis,
                "fehlend": f[von:bis]}

    def auftrag_anfordern(self):
        if self.auftrag is None:
            erg = self.dragend(["auftrag"])
            if erg is not None:
                self._auftrag_nehmen(erg["auftrag"])

    def miniaturen(self):
        a = self.auftrag
        if a is None:
            return {"da": False}
        return {"da": True, "passt": True, "cover": len(a["cover"]),
                "hd": a["hd"], "scharf": a["scharf"], "algo": a["algo"],
                "jpeg": True}   # Dragend liest JPG1 seit Build 201

    def teil(self, von, anzahl, pfade=False):
        raus = []
        for i in range(von, min(len(self.auftrag["cover"]), von + anzahl)):
            e = self.auftrag["cover"][i]
            if e["k"]:
                raus.append({"i": i, "name": e["p"].rsplit("/", 1)[-1],
                             "k": e["k"], "p": e["p"]})
        return raus

    def quelle(self, i):
        p = pfad_auf(self.wurzeln, self.auftrag["cover"][i]["p"])
        if p is None:
            raise KartenFehler("schreiben", self.auftrag["cover"][i]["p"])
        with open(p, "rb") as f:
            return f.read()

    def _abbrechen(self, grund, zusatz=""):
        with self._sperre:
            if self.grund is None:
                self.grund = KartenFehler(grund, zusatz)
        self.notaus()
        raise self.grund

    def _platz(self):
        """Ab und zu nachsehen - auf einer vollen Karte kann der MiSTer
        keine Spielstaende mehr sichern."""
        with self._sperre:
            self._n += 1
            if self._n % PLATZ_ALLE != 1:
                return
        try:
            frei = shutil.disk_usage(self.karte).free
        except OSError:
            self._abbrechen("keine_karte")
        if frei < FREI_LASSEN:
            self._abbrechen("platz", "%d MB" % (FREI_LASSEN // 1048576))

    def _schreiben(self, ziel, daten):
        self._platz()
        tmp = "%s.tmp_pc%d" % (ziel, threading.get_ident())
        try:
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            with open(tmp, "wb") as f:
                f.write(daten)
            os.replace(tmp, ziel)
        except OSError:
            # Karte gezogen? Dann nicht noch tausend Fehler sammeln
            if not KARTE.ist_mister(self.karte):
                self._abbrechen("keine_karte")
            raise
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)

    def miniatur_ablegen(self, i, schluessel, daten):
        if not re.fullmatch(r"[0-9a-f]{24}", schluessel):
            raise KartenFehler("schreiben", schluessel)
        ziel = pfad_auf(self.wurzeln[:1], KERN.cache_pfad(
            self.auftrag["cache"], self.auftrag["hd"], schluessel))
        if os.path.exists(ziel):
            return "da"
        self._schreiben(ziel, daten)
        return "neu"

    def miniaturen_ende(self, neu):
        """Dragend raeumt den Zwischenspeicher ab einer Grenze auf. Wie
        viele Miniaturen die Sammlung braucht, steht in bedarf.txt - ohne
        sie wuerde es bei grossen Sammlungen wieder loeschen, was hier
        gerechnet wurde. Nur erhoehen, nie senken."""
        o = pfad_auf(self.wurzeln[:1], "%s/%s/bedarf.txt" % (
            self.auftrag["cache"], "hd" if self.auftrag["hd"] else "sd"))
        try:
            with open(o, encoding="ascii") as f:
                alt = int(f.read().strip() or 0)
        except (OSError, ValueError):
            alt = 0
        if self.auftrag["bedarf"] > alt and os.path.isdir(
                os.path.dirname(o)):
            self._schreiben(o, b"%d\n" % self.auftrag["bedarf"])

    def cover_hochladen(self, sk, pfad, daten, nur=None):
        basis = self.basen[0]           # art_hd
        stamm = pfad.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        # bei Arcade zaehlt der Name, unter dem Dragend sucht
        for e in self.fehlend[sk]["fehlend"]:
            if e["pfad"] == pfad:
                stamm = e["name"]
                break
        endung = ".png" if daten[:4] == b"\x89PNG" else ".jpg"
        ms = "%s/%s/%s%s" % (basis, sk, stamm, endung)
        ziel = pfad_auf(self.wurzeln[:1], ms)
        if ziel is None:
            raise KartenFehler("schreiben", ms)
        if not os.path.exists(ziel):
            self._schreiben(ziel, daten)
            zeit_setzen(ziel)
        return {"pfade": [ms]}


class KartenMini(KomplettLauf):
    """Paket holen, Dragend die Karte ansehen lassen, dann der bekannte
    Komplettlauf."""

    SUCH_PAUSE = 0

    def __init__(self, karte, cover=True, usb=None, paket=None,
                 url=KARTE.PAKET_URL, python=None, prozesse=None,
                 holen=None):
        KomplettLauf.__init__(self, None, prozesse=prozesse, holen=holen)
        self.karte, self.mit_cover = karte, cover
        self.usb, self.paket, self.url = usb, paket, url
        self.python = python
        self._setzen(abschnitt="laden_paket", grund="", zusatz="", build=0,
                     spiele=0, mit_cover=0, bytes_fertig=0, bytes_gesamt=0)

    def anhalten(self):
        KomplettLauf.anhalten(self)
        if self.klient is not None:
            self.klient.stopp.set()

    def _lauf(self):
        tmp = tempfile.mkdtemp(prefix="dragend_pc_mini_")
        try:
            code = self._code(tmp)
            if self._stopp.is_set():
                return
            self.klient = KartenKlient(
                self.karte, code, tmp, self.usb, self.mit_cover,
                self.python, lambda was: self._setzen(
                    abschnitt="dragend_" + was))
            self.klient.notaus = self.anhalten
            if self._stopp.is_set():        # Anhalten kam eben dazwischen
                return
            self.klient.vorbereiten()
            if self._stopp.is_set():
                return
            KomplettLauf._lauf(self)
            if self.klient.grund is not None:
                raise self.klient.grund
        except KartenFehler as e:
            self._setzen(grund=e.grund, zusatz=e.zusatz)
            raise
        except zipfile.BadZipFile:
            self._setzen(grund="kaputt")
            raise
        finally:
            a = self.klient.auftrag if self.klient else None
            if a:
                self._setzen(spiele=a["spiele"], mit_cover=a["mit_cover"])
            shutil.rmtree(tmp, ignore_errors=True)

    def _code(self, tmp):
        """Dragends Programmcode aus dem Paket auspacken. Er muss zur Karte
        passen: Eine andere Fassung kann andere Kaesten rechnen."""
        if not KARTE.ist_mister(self.karte):
            raise KartenFehler("keine_karte")
        da, build = KARTE.stand(self.karte)
        if da != "da":
            raise KartenFehler("kein_dragend")
        zip_pfad = self.paket or KARTE.paket_laden(self, self.url)
        self._setzen(abschnitt="dragend_laden", build=build)
        if self._stopp.is_set():
            return None
        ziel = os.path.join(tmp, "code")
        with zipfile.ZipFile(zip_pfad) as z:
            namen = z.namelist()
            neu = KARTE.build_lesen(z.read(KARTE.paket_wurzel(namen)
                                           + "frontend/LATEST_BUILD.json"))
            if neu != build:
                raise KartenFehler("andere_fassung", "%s/%s" % (
                    build or "?", neu or "?"))
            for quelle, rel, _b in KARTE.paket_plan(namen):
                if rel.startswith("frontend/") and rel.endswith(
                        (".py", ".json")):
                    p = os.path.join(ziel, *rel.split("/"))
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    with open(p, "wb") as f:
                        f.write(z.read(quelle))
        return ziel
