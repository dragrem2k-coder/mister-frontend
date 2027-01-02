#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC - die Arbeit, ohne Oberflaeche (Build 391).

Vier Laeufe, jeder in eigenen Faeden, jeder mit einem Stand, den die
Oberflaeche abfragt (stand() liefert eine Kopie), und jeder anhaltbar:

  MiniaturLauf  - den Miniaturen-Auftrag des Frontends rechnen: Cover
                  holen, in Rechenprozessen verkleinern (dragend_kern,
                  bitgenau wie der MiSTer), hochladen. Der MiSTer prueft
                  jede Miniatur, bevor er sie ablegt.
  CoverLauf     - Bilder einem System zuordnen (ueber den Dateinamen, wie
                  die Webseite) und die gewaehlten als Cover hochladen.
  RomLauf       - Dateien/Ordner (mit Unterordnern) in ein System laden.
  CoverHolen    - (2.9) fehlende Cover fuer ein System oder fuer alle am
                  PC holen und nur zu diesen die Miniaturen rechnen
  KomplettLauf  - (Build 416) fehlende Cover am PC holen, hochladen, den
                  Auftrag am MiSTer anstossen und gleich die Miniaturen
                  rechnen - ein Durchgang, der MiSTer rechnet nichts.

Ohne tkinter - laeuft so auch auf der Kommandozeile und in den Tests.
"""
import json
import os
import queue
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))

import dragend_kern as KERN                              # noqa: E402
import dragend_pc_cover as COVER                         # noqa: E402
from dragend_pc_netz import Fehler, PinNoetig, Veraltet  # noqa: E402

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

    def __init__(self, klient, prozesse=None, faeden=None, lokal=None):
        _Lauf.__init__(self)
        kerne = os.cpu_count() or 2
        self.klient = klient
        # Build 416: {Pfad auf dem MiSTer: Bytes} - was der Komplettlauf
        # eben selbst hochgeladen hat, muss nicht noch einmal geholt
        # werden (der Auftrag nennt den Pfad seit Build 416 mit)
        self.lokal = lokal if lokal is not None else {}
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

        # 1.8: grosse Miniaturen gleich als JPEG, wenn die Gegenstelle das
        # annimmt (die Karte immer, der MiSTer uebers Netz ab Build 476)
        jpeg = bool(st.get("jpeg"))

        def rechnen(daten, kaesten):
            args = (daten, kaesten, scharf, jpeg)
            if pool is None:
                return KERN.eintrag_rechnen(args)
            return pool.submit(KERN.eintrag_rechnen, args).result()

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
                t = k.teil(von, TEIL, pfade=True) if self.lokal \
                    else k.teil(von, TEIL)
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
        daten = self.lokal.get(e.get("p")) if e.get("p") else None
        if daten is None:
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


class _NeuKlient(object):
    """Der MiSTer, wie ihn MiniaturLauf braucht, aber mit dem kleinen
    Auftrag nur fuer ein paar Spiele (fe/mini_neu.py, ab Build 499)."""

    def __init__(self, klient):
        self.k = klient

    def miniaturen(self):
        return self.k.json("GET", "/api/miniaturen?neu=1")

    def teil(self, von, anzahl, pfade=False):
        return self.k.json("POST", "/api/miniaturen_teil", {
            "von": von, "anzahl": anzahl, "auftrag": "neu"})

    def quelle(self, i):
        return self.k.anfrage("GET", "/api/miniatur_quelle?neu=1&i=%d"
                              % i)[1]

    def miniatur_ablegen(self, i, k, daten):
        r = self.k.anfrage("POST", "/api/miniatur?neu=1&i=%d&k=%s" % (i, k),
                           bytes(daten))[1]
        return json.loads(r.decode("utf-8"))["ergebnis"]

    def miniaturen_ende(self, neu):
        return self.k.json("POST", "/api/miniaturen_ende", {
            "neu": int(neu), "auftrag": "neu"})


def name_von(pfad):
    """Wie Dragend das Spiel zu dieser Datei nennt."""
    return os.path.splitext(str(pfad).replace("\\", "/").rsplit(
        "/", 1)[-1])[0]


class NeuMiniLauf(_Lauf):
    """2.8: die Miniaturen zu Covern, die eben neu oder anders sind.

    NUTZER: "wenn ich was nachlade oder aendere, sollten gleich die
    Miniaturen mit erstellt werden."

    was: [(System, [Namen])]. Ohne AB_BUILD am MiSTer, oder wenn dort gerade
    gespielt wird, bleibt es beim Alten: Der MiSTer rechnet sie beim Ansehen
    selbst ("spaeter" im Stand)."""

    AB_BUILD = 499
    WARTEN = 25.0                    # Sekunden ohne jede Regung
    HAPPEN = 500
    WENIG = 6                        # bis dahin lohnt kein zweiter Prozess

    def __init__(self, klient, build, was, prozesse=None, stopp=None,
                 schlaf=time.sleep, uhr=time.monotonic):
        _Lauf.__init__(self)
        self.klient, self.build, self.was = klient, build, list(was)
        self.prozesse, self.schlaf, self.uhr = prozesse, schlaf, uhr
        if stopp is not None:
            self._stopp = stopp
        self.mini = None
        self._setzen(cover=0, cover_gesamt=0, neu=0, fehler=0, spaeter=False,
                     sk="")

    def stand(self):
        d = _Lauf.stand(self)
        if self.mini is not None:
            m = self.mini.stand()
            for n in ("neu", "fehler", "cover"):
                d[n] += m[n]
            d["cover_gesamt"] = m["cover_gesamt"]
            d["meldungen"] = (d["meldungen"] + m["meldungen"])[
                :MELDUNGEN_MAX]
        return d

    def _lauf(self):
        if self.build < self.AB_BUILD:
            self._setzen(spaeter=True)
            return
        for sk, namen in self.was:
            namen = list(dict.fromkeys(namen))
            for i in range(0, len(namen), self.HAPPEN):
                if self._stopp.is_set():
                    return
                self._setzen(sk=sk)
                if not self._ein(sk, namen[i:i + self.HAPPEN]):
                    self._setzen(spaeter=True)
                    return

    def _ein(self, sk, namen):
        """-> False: Der MiSTer kommt gerade nicht dazu."""
        k = _NeuKlient(self.klient)
        nr = self.klient.mini_neu(sk, namen)
        ende = self.uhr() + self.WARTEN
        while True:
            st = k.miniaturen()
            if st.get("nr") != nr:
                return False         # ein anderer PC war schneller
            if not st.get("angefordert"):
                break
            if self._stopp.is_set():
                return True
            if self.uhr() > ende:
                return False
            self.schlaf(0.25)
        if not st.get("cover"):
            return True              # alles schon da, oder kein Cover
        m = MiniaturLauf(k, prozesse=0 if st["cover"] <= self.WENIG
                         else self.prozesse)
        m._stopp = self._stopp
        self.mini = m
        try:
            m._lauf()
        finally:
            s, self.mini = m.stand(), None
            for n in ("neu", "fehler"):
                self._plus(n, s[n])
            for x in s["meldungen"]:
                self._melden(x)
        return True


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

    def __init__(self, klient, sk, liste, build=0):
        _Lauf.__init__(self)
        self.klient, self.sk, self.liste = klient, sk, list(liste)
        self.build, self.mini = build, None
        self._setzen(gesamt=len(self.liste), fertig=0, neu=0, fehler=0)

    def stand(self):
        d, m = _Lauf.stand(self), self.mini
        if m is not None:
            d["mini"] = m.stand()
        return d

    def _lauf(self):
        da = []
        try:
            self._hoch(da)
        finally:
            if da:                   # 2.8: gleich die Miniaturen dazu
                self.mini = NeuMiniLauf(self.klient, self.build,
                                        [(self.sk, da)], stopp=self._stopp)
                self.mini._lauf()

    def _hoch(self, da):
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
                da.append(name_von(rom))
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


# ------------------------------------------------------ Komplettlauf
class KomplettLauf(_Lauf):
    """Build 416 - fehlende Cover am PC holen und gleich die Miniaturen.

    NUTZER: "das mit dem Covern find ich immer noch etwas langsam" - "Punkt
    2 machen, aber wer das nicht nutzt, dann soll es auch weiterhin am
    MiSTer selbst gehen".

    Vier Abschnitte (Stand "abschnitt"):
      suchen      je System die Spiele ohne Cover (cover_stand) - nur die,
                  fuer die auch der MiSTer laden wuerde (COVER.auswahl)
      laden       Coverliste je libretro-Datenbank, zuordnen wie
                  mister_boxart.py, laden, als JPEG hochladen - nur in den
                  Cover-Ordner der Betriebsart (art_hd bzw. art)
      auftrag     den Miniaturen-Auftrag am MiSTer anstossen und warten,
                  bis das Frontend ihn zusammengestellt hat
      miniaturen  der MiniaturLauf - mit den eben geladenen Bildern aus
                  dem Speicher statt sie noch einmal zu holen

    Braucht Dragend ab Build 417 auf dem MiSTer (/api/info "profil",
    /api/cover_fehlend).

    Build 417: gesucht wird in kurzen Teilen (SUCH_TEIL Spiele je Anfrage,
    dazwischen SUCH_PAUSE) - vorher fragte Build 416 je System alles auf
    einmal, und bei einem grossen System lief das in die Zeitgrenze, waehrend
    das Frontend am Fernseher fast stand."""

    SUCH_TEIL = 400
    SUCH_PAUSE = 0.15

    AUFTRAG_WARTEN = 900.0            # Sekunden
    LOKAL_MAX = 400 * 1024 * 1024     # so viel Bildspeicher am PC

    def __init__(self, klient, prozesse=None, faeden=8, holen=None,
                 schlaf=time.sleep, uhr=time.time):
        _Lauf.__init__(self)
        self.klient = klient
        self.prozesse = prozesse
        self.faeden = max(1, int(faeden))
        self.holen = holen or COVER.http_get
        self.schlaf, self.uhr = schlaf, uhr
        self.mini = None
        self.lokal = {}
        self._lokal_bytes = 0
        self.da = {}                 # System -> [Name], eben geladen
        self._setzen(abschnitt="suchen", sys_gesamt=0, sys_fertig=0,
                     geprueft=0,
                     gesamt=0, fertig=0, geladen=0, nicht_gefunden=0,
                     fehler=0, gespart=0, ohne_db=0)

    def stand(self):
        d = _Lauf.stand(self)
        if self.mini is not None:
            d["mini"] = self.mini.stand()
            d["meldungen"] = (d["meldungen"] + d["mini"]["meldungen"])[
                :MELDUNGEN_MAX]
        return d

    def _cover_laden(self, systeme=None):
        """Suchen und laden, fuer alle Systeme oder nur diese. -> False:
        angehalten."""
        k = self.klient
        profil = (k.info() or {}).get("profil")
        if profil not in ("hd", "sd"):
            raise Fehler(self.ZU_ALT)
        # ---- suchen
        if systeme is None:
            systeme = [s["key"] for s in k.systeme() if isinstance(s, dict)
                       and isinstance(s.get("key"), str)]
        self._setzen(sys_gesamt=len(systeme))
        arbeit = []                     # (sk, eintrag)
        for sk in systeme:
            if self._stopp.is_set():
                return False
            fehlend = self._fehlend(sk)
            if fehlend is None:
                return False                            # angehalten
            self._plus("ohne_db", sum(1 for e in fehlend if not e.get("db")))
            arbeit += [(sk, e) for e in COVER.auswahl(fehlend)]
            self._plus("sys_fertig")
        self._setzen(gesamt=len(arbeit), abschnitt="laden")
        # ---- laden
        if arbeit:
            self._laden(arbeit, profil)
        return not self._stopp.is_set()

    def _lauf(self):
        k = self.klient
        if not self._cover_laden():
            return
        # ---- auftrag
        self._setzen(abschnitt="auftrag")
        k.auftrag_anfordern()
        ende = self.uhr() + self.AUFTRAG_WARTEN
        while True:
            if self._stopp.is_set():
                return
            st = k.miniaturen()
            if not st.get("angefordert"):
                break
            if self.uhr() > ende:
                raise Fehler("Das Frontend hat den Miniaturen-Auftrag nicht "
                             "erstellt - laeuft am MiSTer gerade ein Spiel?")
            self.schlaf(2.0)
        # ---- miniaturen
        self._setzen(abschnitt="miniaturen")
        self.mini = MiniaturLauf(k, prozesse=self.prozesse,
                                 lokal=self.lokal)
        self.mini._stopp = self._stopp
        self.mini._setzen(phase="laeuft", t0=time.time())
        self.mini._lauf()
        self.mini._setzen(phase="angehalten" if self._stopp.is_set()
                          else "fertig")

    ZU_ALT = ("Dragend auf dem MiSTer ist zu alt fuer den Komplettlauf - "
              "bitte zuerst aktualisieren (ab Build 417).")

    def _fehlend(self, sk):
        """Alle Spiele ohne Cover eines Systems - in Teilen. None, wenn
        angehalten wurde."""
        von, raus = 0, []
        while True:
            if self._stopp.is_set():
                return None
            try:
                t = self.klient.cover_fehlend(sk, von, self.SUCH_TEIL)
            except Veraltet:
                raise Fehler(self.ZU_ALT)
            if not t.get("boxart"):
                return []
            raus += t.get("fehlend") or []
            bis = t.get("bis", von)
            self._plus("geprueft", max(0, bis - von))
            if bis <= von or bis >= t.get("spiele", 0):
                return raus
            von = bis
            self.schlaf(self.SUCH_PAUSE)

    def _laden(self, arbeit, profil):
        from concurrent.futures import ThreadPoolExecutor
        je_db = {}
        quellen = self.quellen = COVER.CoverQuellen(self.holen)
        for sk, e in arbeit:
            je_db.setdefault(e["db"], []).append((sk, e))
        for db in sorted(je_db):
            if self._stopp.is_set():
                return
            teil = je_db[db]
            namen, _quelle = COVER.list_covers(db, self.holen, quellen)
            if not namen:
                self._plus("nicht_gefunden", len(teil))
                self._plus("fertig", len(teil))
                self._melden("%s: Coverliste nicht abrufbar" % db)
                continue
            idx_exact, idx_strip = COVER.build_index(namen)
            tri = COVER.build_trigram_index(idx_strip)

            def eins(paar, db=db, idx_exact=idx_exact, idx_strip=idx_strip,
                     tri=tri):
                if self._stopp.is_set():
                    return
                sk, e = paar
                try:
                    self._ein_cover(sk, e, db, idx_exact, idx_strip, tri,
                                    profil)
                except PinNoetig:
                    self._setzen(fehlertext="PIN")
                    self._stopp.set()
                except Exception as x:                   # noqa: BLE001
                    self._plus("fehler")
                    self._melden("%s: %s" % (e.get("name"), x))
                self._plus("fertig")
            with ThreadPoolExecutor(max_workers=self.faeden) as pool:
                list(pool.map(eins, teil))
        if self.stand().get("fehlertext") == "PIN":
            raise PinNoetig("PIN noetig", 401)

    def _ein_cover(self, sk, e, db, idx_exact, idx_strip, tri, profil):
        cover, _wie = COVER.match_rom(e["name"], idx_exact, idx_strip, tri)
        if not cover:
            cover = self.quellen.host_name(db, e["name"])
        if not cover:
            self._plus("nicht_gefunden")
            return
        roh = self.quellen.cover(db, cover)
        if not roh:
            self._plus("nicht_gefunden")
            return
        daten, _art = COVER.als_jpeg(roh)
        if len(daten) > COVER.COVER_MAX:
            raise Fehler("Cover groesser als 10 MB")
        erg = self.klient.cover_hochladen(sk, e["pfad"], daten, nur=profil)
        self._plus("geladen")
        self._plus("gespart", max(0, len(roh) - len(daten)))
        with self._sperre:
            self.da.setdefault(sk, []).append(e["name"])
            if self._lokal_bytes + len(daten) <= self.LOKAL_MAX:
                for p in (erg or {}).get("pfade") or []:
                    self.lokal[p] = daten
                self._lokal_bytes += len(daten)


class CoverHolen(KomplettLauf):
    """2.9: fehlende Cover am PC holen und gleich die Miniaturen dazu.

    NUTZER: "Covers nachladen sollte auch schon am PC-Programm gehen, damit
    dort auch gleich die Miniaturen mit vorbereitet werden."

    Anders als der KomplettLauf fuer ein einzelnes System, und gerechnet
    wird nur zu den Covern, die eben dazukamen (NeuMiniLauf). Kommt der
    MiSTer dazu gerade nicht, rechnet er sie beim Ansehen selbst."""

    def __init__(self, klient, build, sk=None, **kw):
        KomplettLauf.__init__(self, klient, **kw)
        self.build, self.sk = build, sk
        self._setzen(spaeter=False)

    def _lauf(self):
        try:
            self._cover_laden(None if self.sk is None else [self.sk])
        finally:
            if self.da and not self._stopp.is_set():
                self._minis()

    def _minis(self):
        self._setzen(abschnitt="miniaturen")
        m = self.mini = NeuMiniLauf(self.klient, self.build,
                                    sorted(self.da.items()), self.prozesse,
                                    self._stopp, schlaf=self.schlaf)
        try:
            m._lauf()
        except PinNoetig:
            raise
        except Fehler:
            m._setzen(spaeter=True)
        m._setzen(phase="fertig")
        self._setzen(spaeter=m.stand()["spaeter"])
