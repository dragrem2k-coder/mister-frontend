#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC - die Arbeit, ohne Oberflaeche (Build 391).

Drei Laeufe, jeder in eigenen Faeden, jeder mit einem Stand, den die
Oberflaeche abfragt (stand() liefert eine Kopie), und jeder anhaltbar:

  MiniaturLauf  - den Miniaturen-Auftrag des Frontends rechnen: Cover
                  holen, in Rechenprozessen verkleinern (dragend_kern,
                  bitgenau wie der MiSTer), hochladen. Der MiSTer prueft
                  jede Miniatur, bevor er sie ablegt.
  CoverLauf     - Bilder einem System zuordnen (ueber den Dateinamen, wie
                  die Webseite) und die gewaehlten als Cover hochladen.
  RomLauf       - Dateien/Ordner (mit Unterordnern) in ein System laden.

Ohne tkinter - laeuft so auch auf der Kommandozeile und in den Tests.
"""
import os
import queue
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))

import dragend_kern as KERN                              # noqa: E402
from dragend_pc_netz import Fehler, PinNoetig            # noqa: E402

TEIL = 200                   # so viele Cover je Abfrage beim MiSTer
COVER_MAX = 10 * 1024 * 1024
ZUORDNEN_JE_ANFRAGE = 2000
BILD_ENDUNGEN = (".png", ".jpg", ".jpeg")
MELDUNGEN_MAX = 8


class _Lauf(object):
    """Gemeinsames: Faden, Anhalten, Stand mit Sperre."""

    def __init__(self):
        self._stopp = threading.Event()
        self._sperre = threading.Lock()
        self._faden = None
        self._s = {"phase": "bereit", "meldungen": [], "t0": None,
                   "fehlertext": ""}

    def stand(self):
        with self._sperre:
            d = dict(self._s)
            d["meldungen"] = list(self._s["meldungen"])
        return d

    def _setzen(self, **kw):
        with self._sperre:
            self._s.update(kw)

    def _plus(self, feld, n=1):
        with self._sperre:
            self._s[feld] = self._s.get(feld, 0) + n

    def _melden(self, text):
        with self._sperre:
            if len(self._s["meldungen"]) < MELDUNGEN_MAX:
                self._s["meldungen"].append(text)

    def laeuft(self):
        return self._faden is not None and self._faden.is_alive()

    def anhalten(self):
        self._stopp.set()

    def starten(self):
        if self.laeuft():
            raise RuntimeError("laeuft schon")
        self._stopp.clear()
        self._setzen(phase="laeuft", t0=time.time())
        self._faden = threading.Thread(target=self._huelle, daemon=True)
        self._faden.start()

    def warten(self, timeout=None):
        if self._faden is not None:
            self._faden.join(timeout)

    def _huelle(self):
        try:
            self._lauf()
            self._setzen(phase="angehalten" if self._stopp.is_set()
                         else "fertig")
        except PinNoetig:
            self._setzen(phase="pin", fehlertext="PIN")
        except Exception as e:                           # noqa: BLE001
            self._setzen(phase="fehler", fehlertext=str(e))

    def _lauf(self):
        raise NotImplementedError


# ----------------------------------------------------------- Miniaturen
def _pool_bauen(prozesse):
    if prozesse <= 0:
        return None
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    # "spawn" ueberall: so laeuft es unter Windows ohnehin, und unter
    # Linux waere "fork" aus einem Programm mit Faeden (Oberflaeche,
    # Netz) ein Risiko - ein Kind kann mit einer fremden, gesperrten
    # Sperre anfangen und haengt dann fuer immer.
    return ProcessPoolExecutor(max_workers=prozesse,
                               mp_context=multiprocessing.get_context(
                                   "spawn"))


class MiniaturLauf(_Lauf):
    """Den Miniaturen-Auftrag rechnen. prozesse=0 rechnet im eigenen
    Prozess (fuer Tests/Rechner ohne mehrere Kerne)."""

    def __init__(self, klient, prozesse=None, faeden=None):
        _Lauf.__init__(self)
        kerne = os.cpu_count() or 2
        self.klient = klient
        self.prozesse = max(1, min(8, kerne)) if prozesse is None \
            else prozesse
        # einer mehr als Prozesse: waehrend die einen rechnen, haengt
        # immer einer am Netz
        self.faeden = faeden or max(2, min(9, self.prozesse + 1))
        self._setzen(cover_gesamt=0, cover=0, weg=0, neu=0, da=0,
                     fehler=0, mini=0, scharf=False, hd=True)

    def _lauf(self):
        k = self.klient
        st = k.miniaturen()
        if not st.get("da"):
            raise Fehler("kein Auftrag")
        if not st.get("passt"):
            raise Fehler("Auftrag einer anderen Fassung (Verfahren %s)"
                         % st.get("algo"))
        gesamt = st["cover"]
        scharf = bool(st.get("scharf"))
        self._setzen(cover_gesamt=gesamt, scharf=scharf, hd=st.get("hd"))
        schlange = queue.Queue(maxsize=64)
        ENDE = object()
        pool = _pool_bauen(self.prozesse)

        def rechnen(daten, kaesten):
            if pool is None:
                return KERN.eintrag_rechnen((daten, kaesten, scharf))
            return pool.submit(KERN.eintrag_rechnen,
                               (daten, kaesten, scharf)).result()

        def arbeiter():
            while True:
                e = schlange.get()
                if e is ENDE:
                    schlange.put(ENDE)
                    return
                if self._stopp.is_set():
                    continue
                try:
                    self._eintrag(e, rechnen)
                except PinNoetig:
                    self._setzen(fehlertext="PIN")
                    self._stopp.set()
                except Exception as x:                   # noqa: BLE001
                    self._plus("fehler", len(e["k"]))
                    self._melden("%s: %s" % (e.get("name"), x))
                self._plus("cover")

        faeden = [threading.Thread(target=arbeiter, daemon=True)
                  for _ in range(self.faeden)]
        for f in faeden:
            f.start()
        try:
            von = 0
            while von < gesamt and not self._stopp.is_set():
                t = k.teil(von, TEIL)
                bis = min(gesamt, von + TEIL)
                self._plus("weg", (bis - von) - len(t))
                von = bis
                for e in t:
                    while not self._stopp.is_set():
                        try:
                            schlange.put(e, timeout=0.2)
                            break
                        except queue.Full:
                            pass
        finally:
            schlange.put(ENDE)
            for f in faeden:
                f.join()
            if pool is not None:
                pool.shutdown(cancel_futures=True)
            try:
                k.miniaturen_ende(self.stand()["neu"])
            except Fehler:
                pass
        if self.stand().get("fehlertext") == "PIN":
            raise PinNoetig("PIN noetig", 401)

    def _eintrag(self, e, rechnen):
        k = self.klient
        daten = k.quelle(e["i"])
        for schluessel, inhalt in rechnen(daten, e["k"]):
            if self._stopp.is_set():
                return
            if inhalt is None:
                self._plus("fehler")
                self._melden("%s: Zielgroesse nicht berechenbar"
                             % e.get("name"))
                continue
            try:
                erg = k.miniatur_ablegen(e["i"], schluessel, inhalt)
            except PinNoetig:
                raise
            except Fehler as x:
                self._plus("fehler")
                self._melden("%s: %s" % (e.get("name"), x))
                continue
            self._plus("neu" if erg == "neu" else "da")
            self._plus("mini")


# ---------------------------------------------------------------- Cover
def dateien_sammeln(pfade, endungen=None):
    """[(datei, unterordner)] aus Dateien und Ordnern (Ordner rekursiv).
    unterordner: der Weg INNERHALB des gezogenen Ordners ("" fuer
    Dateien direkt darin und fuer einzelne Dateien), mit "/". Versteckte
    Dateien/Ordner (".") bleiben draussen. endungen: nur diese (klein,
    mit Punkt); None = alle. Rueckgabe: (passend, uebrige Anzahl)."""
    raus, uebrig, gesehen = [], 0, set()

    def nehmen(datei, unter):
        nonlocal uebrig
        if os.path.basename(datei).startswith("."):
            return
        echt = os.path.abspath(datei)
        if echt in gesehen:
            return
        gesehen.add(echt)
        if endungen is not None and \
                os.path.splitext(datei)[1].lower() not in endungen:
            uebrig += 1
            return
        raus.append((echt, unter))
    for p in pfade:
        if os.path.isdir(p):
            for wurzel, ordner, dateien in os.walk(p):
                ordner[:] = sorted(o for o in ordner if not o.startswith("."))
                rel = os.path.relpath(wurzel, p)
                rel = "" if rel == "." else rel.replace(os.sep, "/")
                for d in sorted(dateien):
                    nehmen(os.path.join(wurzel, d), rel)
        elif os.path.isfile(p):
            nehmen(p, "")
    return raus, uebrig


def cover_vorschlag(klient, sk, bilder):
    """Bilder (volle Pfade) den Spielen des Systems zuordnen - ueber den
    Dateinamen, genau wie die Webseite (/api/cover_zuordnen). Gleiche
    Dateinamen aus verschiedenen Ordnern: der erste zaehlt, die anderen
    sind "doppelt". Rueckgabe [{datei, name, pfad, spiel, art}]."""
    erste, raus = {}, []
    for b in bilder:
        n = os.path.basename(b)
        if n in erste:
            raus.append({"datei": b, "name": n, "pfad": None, "spiel": None,
                         "art": "doppelt"})
        else:
            erste[n] = b
    namen = list(erste)
    treffer = {}
    for i in range(0, len(namen), ZUORDNEN_JE_ANFRAGE):
        for z in klient.cover_zuordnen(sk, namen[i:i + ZUORDNEN_JE_ANFRAGE]):
            treffer[z["datei"]] = z
    vorne = []
    for n in namen:
        z = treffer.get(n) or {}
        vorne.append({"datei": erste[n], "name": n, "pfad": z.get("pfad"),
                      "spiel": z.get("name"), "art": z.get("art")})
    return vorne + raus


def ist_bild(daten):
    return daten[:3] == b"\xff\xd8\xff" or daten[:8] == b"\x89PNG\r\n\x1a\n"


class CoverLauf(_Lauf):
    """[(datei, rom_pfad)] als Cover hochladen."""

    def __init__(self, klient, sk, liste):
        _Lauf.__init__(self)
        self.klient, self.sk, self.liste = klient, sk, list(liste)
        self._setzen(gesamt=len(self.liste), fertig=0, neu=0, fehler=0)

    def _lauf(self):
        for datei, rom in self.liste:
            if self._stopp.is_set():
                return
            try:
                if os.path.getsize(datei) > COVER_MAX:
                    raise Fehler("groesser als 10 MB")
                with open(datei, "rb") as f:
                    daten = f.read()
                if not ist_bild(daten):
                    raise Fehler("kein JPG/PNG")
                self.klient.cover_hochladen(self.sk, rom, daten)
                self._plus("neu")
            except PinNoetig:
                raise
            except (Fehler, OSError) as x:
                self._plus("fehler")
                self._melden("%s: %s" % (os.path.basename(datei), x))
            self._plus("fertig")


# ----------------------------------------------------------------- ROMs
def ordner_verbinden(*teile):
    return "/".join(t.strip("/") for t in teile if t and t.strip("/"))


NAME_MAX = 200


def sauberer_name(name):
    """Wie Bestand.sauberer_name() im Frontend - damit hier derselbe
    Zielpfad herauskommt, unter dem der MiSTer ablegt."""
    name = os.path.basename(str(name or "").replace("\\", "/"))
    name = "".join(c for c in name if c >= " " and c not in '<>:"|?*')
    name = name.strip().lstrip(".")
    if len(name) > NAME_MAX:
        stamm, end = os.path.splitext(name)
        name = stamm[:NAME_MAX - len(end)] + end
    return name


def zielpfad(ziel, ordner, name):
    teile = [sauberer_name(p) for p in str(ordner or "").replace(
        "\\", "/").split("/") if p and p not in (".", "..")]
    return "/".join([ziel.rstrip("/")] + teile + [sauberer_name(name)])


class RomLauf(_Lauf):
    """[(datei, unterordner)] in ein System laden: ziel = einer der
    Systemordner (/api/systeme "ziele"), basis = Unterordner davor."""

    VORHANDEN = "Datei gibt es schon"

    def __init__(self, klient, sk, ziel, basis, liste, ersetzen=False):
        _Lauf.__init__(self)
        self.klient, self.sk, self.ziel = klient, sk, ziel
        self.basis, self.liste, self.ersetzen = basis, list(liste), ersetzen
        groesse = 0
        for d, _u in self.liste:
            try:
                groesse += os.path.getsize(d)
            except OSError:
                pass
        self._setzen(gesamt=len(self.liste), fertig=0, neu=0, vorhanden=0,
                     fehler=0, bytes_gesamt=groesse, bytes_fertig=0,
                     aktuell="")

    def _lauf(self):
        erledigt = 0
        # Was schon da ist, gar nicht erst senden: der MiSTer lehnt es
        # zwar ab - aber vor dem Lesen, und eine grosse Datei liefe dann
        # ins Leere (die Verbindung wird geschlossen, die Antwort ginge
        # unter).
        vorhanden = set() if self.ersetzen else {
            x["pfad"] for x in self.klient.spiele(self.sk)}
        for datei, unter in self.liste:
            if self._stopp.is_set():
                return
            name = os.path.basename(datei)
            self._setzen(aktuell=name)
            if zielpfad(self.ziel, ordner_verbinden(self.basis, unter),
                        name) in vorhanden:
                self._plus("vorhanden")
                try:
                    erledigt += os.path.getsize(datei)
                except OSError:
                    pass
                self._setzen(bytes_fertig=erledigt)
                self._plus("fertig")
                continue
            try:
                groesse = os.path.getsize(datei)
            except OSError as x:
                self._plus("fehler")
                self._melden("%s: %s" % (name, x))
                self._plus("fertig")
                continue

            def gesendet(n, basis_=erledigt):
                self._setzen(bytes_fertig=basis_ + n)
            try:
                self.klient.hochladen(self.sk, self.ziel,
                                      ordner_verbinden(self.basis, unter),
                                      name, datei, ersetzen=self.ersetzen,
                                      fortschritt=gesendet)
                self._plus("neu")
            except PinNoetig:
                raise
            except Fehler as x:
                if str(x) == self.VORHANDEN:
                    self._plus("vorhanden")
                else:
                    self._plus("fehler")
                    self._melden("%s: %s" % (name, x))
            erledigt += groesse
            self._setzen(bytes_fertig=erledigt)
            self._plus("fertig")
