#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend Town - Dragend schreibt in einen Discord-Kanal (Build 399).

NUTZER: "Wäre es möglich eine Art Dragend town zu machen? ... alle sieht
die Dragend nutzen, mit Nickname, ... Ra achviements vergleichen, oder
man darüber sich zum netplay core nutzen verabreden kann?" - dann: "Einen
Dragend discord Server gibt es" und "Ja fangen wir mal an".

STUFE 1, OHNE EIGENEN SERVER: ein Webhook - eine Adresse, die der
Server-Admin in einem Discord-Kanal anlegt. Wer sie kennt, kann in
diesen einen Kanal schreiben, sonst nichts (nicht lesen, keine anderen
Kanaele). Dragend schreibt, jeweils nur, wenn es eingeschaltet ist:

  spielt   "Dragrem spielt Super Mario World (SNES)" beim Spielstart
  erfolge  "Dragrem: Top of the Flagpole (+10) - Super Mario World"
  netplay  "Dragrem sucht Mitspieler: Street Fighter II (Arcade)" -
           aus dem Kontextmenue eines Spiels

DIE ADRESSE IST EIN GEHEIMNIS. Sie steht nur in
/media/fat/frontend/town.json, nie im Repo, nie im Protokoll (dort nur
gekuerzt, siehe maskiert()), nicht in Sicherungen (fe/sicherung.py,
DRAUSSEN) und geschwaerzt im Fehlerbericht (fe/fehlerbericht.py). Die
Verwaltung im Browser zeigt sie nur gekuerzt. Missbraucht sie jemand,
loescht der Admin den Webhook in Discord und legt einen neuen an.

KEINE ERWAEHNUNGEN: jede Nachricht geht mit allowed_mentions = keine
hinaus, und "@" in Namen wird entschaerft - ein Spielname wie
"@everyone" kann niemanden anpingen.

SENDEN BLOCKIERT NIE: ein eigener Faden mit Warteschlange. Der
Spielstart wartet nicht auf Discord; geht etwas schief, steht es im
Protokoll - ohne die Adresse.

Nur Standardbibliothek (Python 3.9 auf dem MiSTer).
"""
import json
import os
import queue
import re
import threading
import time
import urllib.error
import urllib.request

from fe.log import LOG

DATEI = "/media/fat/frontend/town.json"
SCHALTER = ("spielt", "erfolge", "netplay")
NAME_MAX = 32
TEXT_MAX = 1900                 # Discord erlaubt 2000 Zeichen
ABSTAND = 2.0                   # Sekunden zwischen zwei Nachrichten
WARTESCHLANGE_MAX = 20
SPIELT_PAUSE = 15 * 60          # dasselbe Spiel nicht oefter melden
USER_AGENT = ("DragendFrontend/1.0 "
              "(+https://github.com/dragrem2k-coder/mister-frontend)")
ABSENDER = "Dragend Town"

_WEBHOOK = re.compile(
    r"^https://(?:(?:ptb|canary)\.)?discord(?:app)?\.com/api/webhooks/"
    r"(\d{5,25})/([A-Za-z0-9_\-]{20,100})$")


# --------------------------------------------------------- Einstellungen
def vorgaben():
    return {"webhook": "", "name": "", "spielt": False, "erfolge": False,
            "netplay": False}


def laden(pfad=None):
    """Die Einstellungen - fehlt die Datei oder ist sie kaputt: die
    Vorgaben (alles aus, nicht eingerichtet)."""
    d = vorgaben()
    try:
        with open(pfad or DATEI, encoding="utf-8") as f:
            roh = json.load(f)
    except (OSError, ValueError):
        return d
    if not isinstance(roh, dict):
        return d
    if isinstance(roh.get("webhook"), str) and webhook_gueltig(roh["webhook"]):
        d["webhook"] = roh["webhook"].strip()
    if isinstance(roh.get("name"), str):
        d["name"] = name_saeubern(roh["name"])
    for k in SCHALTER:
        d[k] = roh.get(k) is True
    return d


def speichern(d, pfad=None):
    """Schreiben ueber .tmp und os.replace(). True bei Erfolg."""
    pfad = pfad or DATEI
    sauber = vorgaben()
    sauber.update({k: d[k] for k in sauber if k in d})
    tmp = pfad + ".tmp"
    try:
        ordner = os.path.dirname(pfad)
        if ordner:
            os.makedirs(ordner, exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(sauber, f, ensure_ascii=False, indent=1)
        os.replace(tmp, pfad)
        return True
    except OSError as e:
        LOG("Town: nicht gespeichert: %s" % e)
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def webhook_gueltig(url):
    return isinstance(url, str) and bool(_WEBHOOK.match(url.strip()))


def maskiert(url):
    """".../webhooks/1234…/****" - zum Anzeigen und fuers Protokoll."""
    m = _WEBHOOK.match((url or "").strip())
    if not m:
        return ""
    return "discord.com/api/webhooks/%s…/****" % m.group(1)[:4]


def name_saeubern(name):
    """Leerraum (auch Tab, Zeilenwechsel) wird ein Leerzeichen, andere
    Steuerzeichen fallen weg; hoechstens NAME_MAX Zeichen."""
    name = "".join(" " if c.isspace() else c for c in str(name or "")
                   if c.isspace() or c.isprintable())
    return " ".join(name.split())[:NAME_MAX]


def eingerichtet(d=None):
    d = laden() if d is None else d
    return bool(d.get("webhook"))


def an(schalter, d=None):
    """Ist Town eingerichtet UND dieser Schalter an?"""
    d = laden() if d is None else d
    return eingerichtet(d) and d.get(schalter) is True


def umschalten(schalter, pfad=None):
    """Einen Schalter umlegen; liefert den neuen Stand (oder den alten,
    wenn das Speichern scheiterte)."""
    d = laden(pfad)
    alt = d.get(schalter) is True
    d[schalter] = not alt
    return (not alt) if speichern(d, pfad) else alt


def anzeigename(d=None, ersatz="Dragend-Spieler"):
    d = laden() if d is None else d
    return d.get("name") or ersatz


# ------------------------------------------------------------- Nachrichten
_MD = re.compile(r"([\\*_~`|>#\[\]()])")


def entschaerfen(text):
    """Text fuer Discord: keine Formatierung, keine Erwaehnungen."""
    text = _MD.sub(r"\\\1", str(text or ""))
    return text.replace("@", "@​")


def nutzlast(text):
    """Das JSON fuer den Webhook (bytes)."""
    return json.dumps({
        "content": text[:TEXT_MAX],
        "username": ABSENDER,
        "allowed_mentions": {"parse": []},
    }).encode("utf-8")


def _post(url, text, timeout=8.0, oeffnen=None):
    """Einmal senden. (ok, status, warten) - warten > 0 bei 429."""
    if not webhook_gueltig(url):
        return False, 0, 0.0
    req = urllib.request.Request(
        url + "?wait=false", data=nutzlast(text), method="POST",
        headers={"Content-Type": "application/json",
                 "User-Agent": USER_AGENT})
    try:
        with (oeffnen or urllib.request.urlopen)(req, timeout=timeout) as r:
            return True, getattr(r, "status", 204), 0.0
    except urllib.error.HTTPError as e:
        warten = 0.0
        if e.code == 429:
            try:
                warten = float(json.loads(e.read().decode("utf-8"))
                               .get("retry_after", 1.0))
            except (ValueError, AttributeError, OSError):
                warten = 1.0
        return False, e.code, warten
    except (urllib.error.URLError, OSError, ValueError) as e:
        LOG("Town: nicht erreichbar: %s" % type(e).__name__)
        return False, 0, 0.0


def senden_jetzt(url, text, oeffnen=None, schlaf=time.sleep):
    """Sofort senden (fuer die Testnachricht). Bei 429 einmal warten.
    (ok, status)."""
    ok, status, warten = _post(url, text, oeffnen=oeffnen)
    if not ok and status == 429 and 0 < warten <= 10:
        schlaf(warten)
        ok, status, warten = _post(url, text, oeffnen=oeffnen)
    LOG("Town: %s -> %s" % (maskiert(url), "ok" if ok else status))
    return ok, status


class Sender(object):
    """Ein Faden, der die Nachrichten nacheinander schickt - mit Abstand
    (ABSTAND) und hoechstens WARTESCHLANGE_MAX offenen."""

    def __init__(self, oeffnen=None, schlaf=time.sleep, uhr=time.monotonic):
        self._q = queue.Queue(maxsize=WARTESCHLANGE_MAX)
        self._oeffnen = oeffnen
        self._schlaf = schlaf
        self._uhr = uhr
        self._faden = None
        self._zuletzt = None
        self._sperre = threading.Lock()
        self._offen = 0
        self.gesendet = 0
        self.fehler = 0

    def senden(self, url, text):
        """In die Warteschlange; False, wenn sie voll ist."""
        if not webhook_gueltig(url) or not text:
            return False
        try:
            self._q.put_nowait((url, text))
        except queue.Full:
            LOG("Town: Warteschlange voll - Nachricht verworfen")
            return False
        with self._sperre:
            self._offen += 1
            if self._faden is None or not self._faden.is_alive():
                self._faden = threading.Thread(target=self._lauf,
                                               daemon=True)
                self._faden.start()
        return True

    def _lauf(self):
        while True:
            try:
                url, text = self._q.get(timeout=30)
            except queue.Empty:
                return
            if self._zuletzt is not None:
                rest = ABSTAND - (self._uhr() - self._zuletzt)
                if rest > 0:
                    self._schlaf(rest)
            try:
                ok, _status = senden_jetzt(url, text, oeffnen=self._oeffnen,
                                           schlaf=self._schlaf)
            except Exception as e:                       # noqa: BLE001
                LOG("Town: Fehler beim Senden: %s" % type(e).__name__)
                ok = False
            self._zuletzt = self._uhr()
            with self._sperre:
                if ok:
                    self.gesendet += 1
                else:
                    self.fehler += 1
                self._offen -= 1

    def warten(self, sekunden=5.0):
        """Bis alles Eingereihte verschickt (oder gescheitert) ist."""
        ende = time.monotonic() + sekunden
        while time.monotonic() < ende:
            with self._sperre:
                if self._offen <= 0:
                    return True
            time.sleep(0.01)
        return False


class Town(object):
    """Was das Frontend benutzt: liest die Einstellungen frisch (die
    Verwaltung im Browser kann sie jederzeit aendern) und schickt die
    drei Arten von Nachrichten."""

    def __init__(self, pfad=None, sender=None, uhr=time.monotonic):
        self.pfad = pfad
        self.sender = sender or Sender()
        self.uhr = uhr
        self._spielt_zuletzt = {}

    def einstellungen(self):
        return laden(self.pfad)

    def _schicken(self, schalter, text):
        d = self.einstellungen()
        if not an(schalter, d):
            return False
        return self.sender.senden(d["webhook"], text)

    def spielt(self, text_fn, spiel, system):
        """text_fn(name, spiel, system) -> Text. Dasselbe Spiel innerhalb
        von SPIELT_PAUSE nur einmal (wer mehrmals neu startet, schreibt
        nicht den Kanal voll)."""
        d = self.einstellungen()
        if not an("spielt", d):
            return False
        jetzt = self.uhr()
        schl = (spiel, system)
        alt = self._spielt_zuletzt.get(schl)
        if alt is not None and jetzt - alt < SPIELT_PAUSE:
            return False
        self._spielt_zuletzt[schl] = jetzt
        return self.sender.senden(d["webhook"], text_fn(
            entschaerfen(anzeigename(d)), entschaerfen(spiel),
            entschaerfen(system)))

    def erfolg(self, text_fn, titel, punkte, spiel):
        d = self.einstellungen()
        if not an("erfolge", d):
            return False
        return self.sender.senden(d["webhook"], text_fn(
            entschaerfen(anzeigename(d)), entschaerfen(titel),
            int(punkte or 0), entschaerfen(spiel)))

    def netplay(self, text_fn, spiel, system):
        d = self.einstellungen()
        if not an("netplay", d):
            return False
        return self.sender.senden(d["webhook"], text_fn(
            entschaerfen(anzeigename(d)), entschaerfen(spiel),
            entschaerfen(system)))
