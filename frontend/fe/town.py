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

STUFE 2 (Build 400): DER TOWN-BOT. Nutzer: "Also Stufe 2 auch mit bot
das will ich ausprobieren!" - Live-Tafel, Bestenlisten, Tafel am
Fernseher. Der Bot (town_bot/ im Repo, als Dragend-Town-Bot.exe) nimmt
Meldungen per HTTP an und schreibt selbst in Discord. Dragend braucht
dafuer zwei Dinge aus /anmelden im Discord: die Adresse des Bots
("server") und einen persoenlichen Schluessel ("schluessel" - ebenso
geheim wie der Webhook: gekuerzt angezeigt, nicht in Sicherungen,
geschwaerzt im Fehlerbericht). Ist beides da, geht ALLES ueber den Bot
(modus() == "bot") und der Webhook ruht - sonst kaeme jede Meldung
doppelt. Dazu kommt:

  tafel    alle 60 s ein Lebenszeichen ("im Menue" / "spielt X"), damit
           man auf der Tafel steht - nur, wenn eingeschaltet; das Spiel
           nur, wenn auch "spielt" an ist
  gespielt nach dem Spiel die Spielzeit (fuer die Bestenliste) - mit
           dem Schalter "spielt"

Nur Standardbibliothek (Python 3.9 auf dem MiSTer).
"""
import json
import os
import queue
import re
import threading
import time
# Build 408: erst beim ersten Gebrauch geladen (fe/faul.py).
from fe.faul import Modul as _Modul
urllib = _Modul("urllib")

from fe.log import LOG
from fe import town_wertung as TW

DATEI = "/media/fat/frontend/town.json"
SCHALTER = ("spielt", "erfolge", "netplay", "tafel",
            # Build 405: Freundesnachrichten empfangen / auch als Discord-DM
            "post", "dm",
            # Build 411: die eigenen Wertungen mit der Town teilen
            "wertungen",
            # Build 413: der Town-Ticker unten auf der Hauptseite
            "ticker")
TEXT_LAENGE = 200               # eine Nachricht (wie beim Bot)
NAME_MAX = 32
TEXT_MAX = 1900                 # Discord erlaubt 2000 Zeichen
ABSTAND = 2.0                   # Sekunden zwischen zwei Nachrichten
WARTESCHLANGE_MAX = 20
SPIELT_PAUSE = 15 * 60          # dasselbe Spiel nicht oefter melden
USER_AGENT = ("DragendFrontend/1.0 "
              "(+https://github.com/dragrem2k-coder/mister-frontend)")
ABSENDER = "Dragend Town"
BOT_KOPF = "X-Town-Schluessel"
HERZSCHLAG = 60.0               # Sekunden zwischen zwei Lebenszeichen
POST_TAKTE = 3                  # so oft darin nach Post sehen (Build 449)
START_RUHE_RUNDEN = 1           # Build 414: so viele Runden ohne Schweres
GESPIELT_AB = 60                # kuerzere Runden zaehlen nicht
SEKUNDEN_MAX = 24 * 3600
# Build 411: der Herzschlag-Faden schlaeft mit dem echten sleep - ein
# Test, der time.sleep kurz ersetzt (tools/_harness.make_frontend), liess
# ihn sonst im Kreis laufen und den Bot mit Anfragen fluten (429).
_SCHLAF = time.sleep
# Build 411: gemeinsame Wertungen
WERTUNGEN_TAKT = 300.0          # so oft holt Dragend die Wertungen
WERTUNGEN_BYTES = 4 * 1024 * 1024
WERTUNGEN_PAKETE = 15           # hoechstens so viele Anfragen je Abgleich
# Build 413: der Ticker - was in den letzten TICKER_STUNDEN passiert ist,
# hoechstens TICKER_MAX Meldungen, ohne die eigenen
TICKER_STUNDEN = 12
TICKER_MAX = 10
TICKER_ARTEN = ("spielt", "erfolg", "netplay", "wertung", "quiz",
                "nachricht", "discord")

_WEBHOOK = re.compile(
    r"^https://(?:(?:ptb|canary)\.)?discord(?:app)?\.com/api/webhooks/"
    r"(\d{5,25})/([A-Za-z0-9_\-]{20,100})$")
_SERVER = re.compile(
    r"^(https?)://([A-Za-z0-9.\-]{1,253}|\[[0-9A-Fa-f:.]{2,45}\])"
    r"(?::(\d{1,5}))?/?$")
_SCHLUESSEL = re.compile(r"^[A-Za-z0-9_\-]{20,80}$")


# --------------------------------------------------------- Einstellungen
def vorgaben():
    return {"webhook": "", "name": "", "spielt": False, "erfolge": False,
            "netplay": False, "server": "", "schluessel": "", "tafel": False,
            "post": False, "dm": False, "wertungen": False,
            "ticker": False}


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
    if isinstance(roh.get("server"), str):
        d["server"] = server_saeubern(roh["server"])
    if schluessel_gueltig(roh.get("schluessel")):
        d["schluessel"] = roh["schluessel"]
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


def server_saeubern(text):
    """Die Adresse des Town-Bots: "192.168.178.30:8091" wird
    "http://192.168.178.30:8091"; nur Rechner und Port, kein Pfad.
    Ungueltig: ""."""
    text = (text or "").strip() if isinstance(text, str) else ""
    if text and "://" not in text:
        text = "http://" + text
    m = _SERVER.match(text)
    if not m or (m.group(3) and not 0 < int(m.group(3)) < 65536):
        return ""
    return text.rstrip("/")


def schluessel_gueltig(schluessel):
    return isinstance(schluessel, str) and bool(_SCHLUESSEL.match(schluessel))


def schluessel_maskiert(schluessel):
    return (schluessel[:4] + "…") if schluessel_gueltig(schluessel) else ""


def modus(d=None):
    """"bot" (Adresse und Schluessel), "webhook" oder None."""
    d = laden() if d is None else d
    if d.get("server") and schluessel_gueltig(d.get("schluessel")):
        return "bot"
    if d.get("webhook"):
        return "webhook"
    return None


def name_saeubern(name):
    """Leerraum (auch Tab, Zeilenwechsel) wird ein Leerzeichen, andere
    Steuerzeichen fallen weg; hoechstens NAME_MAX Zeichen."""
    name = "".join(" " if c.isspace() else c for c in str(name or "")
                   if c.isspace() or c.isprintable())
    return " ".join(name.split())[:NAME_MAX]


def eingerichtet(d=None):
    return modus(d) is not None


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


def online_saeubern(liste):
    """Build 409: die "online"-Liste vom Bot fuer die Anzeige - nur
    Eintraege mit Namen, nur Text, gekuerzt, hoechstens 30. Kein Liste:
    None."""
    if not isinstance(liste, list):
        return None
    raus = []
    for e in liste[:30]:
        if not isinstance(e, dict) or not e.get("name"):
            continue
        raus.append({"name": text_saeubern(str(e.get("name")))[:32],
                     "zustand": "spielt" if e.get("zustand") == "spielt"
                     else "menue",
                     "spiel": text_saeubern(str(e.get("spiel") or ""))[:60],
                     "system": text_saeubern(str(e.get("system") or ""))[:24]})
    return raus


def netplay_saeubern(liste):
    """Build 449: die offenen Netplay-Raeume vom Bot (ab 2.2) - nur Text,
    gekuerzt, hoechstens 20. Keine Liste (aelterer Bot, kein Netplay):
    None."""
    if not isinstance(liste, list):
        return None
    raus = []
    for e in liste[:20]:
        if isinstance(e, dict) and e.get("spiel"):
            raus.append({k: text_saeubern(str(e.get(k) or ""))[:n]
                         for k, n in (("host", 32), ("spiel", 80),
                                      ("system", 24))})
    return raus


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


def bot_anfrage(server, schluessel, pfad, daten=None, timeout=6.0,
                oeffnen=None, max_bytes=65536):
    """Eine Anfrage an den Town-Bot: GET (daten None) oder POST (JSON).
    -> (ok, status, antwort als dict oder None). Der Schluessel steht nur
    in der Kopfzeile, nie im Protokoll."""
    server = server_saeubern(server)
    if not server or not schluessel_gueltig(schluessel):
        return False, 0, None
    kopf = {BOT_KOPF: schluessel, "User-Agent": USER_AGENT}
    roh = None
    if daten is not None:
        roh = json.dumps(daten).encode("utf-8")
        kopf["Content-Type"] = "application/json"
    req = urllib.request.Request(server + pfad, data=roh, headers=kopf,
                                 method="GET" if daten is None else "POST")
    try:
        with (oeffnen or urllib.request.urlopen)(req, timeout=timeout) as r:
            antwort = json.loads(r.read(max_bytes).decode("utf-8") or "{}")
            return True, getattr(r, "status", 200), \
                antwort if isinstance(antwort, dict) else {}
    except urllib.error.HTTPError as e:
        LOG("Town-Bot: %s%s -> %s" % (server, pfad, e.code))
        return False, e.code, None
    except (urllib.error.URLError, OSError, ValueError) as e:
        LOG("Town-Bot: %s nicht erreichbar: %s" % (server, type(e).__name__))
        return False, 0, None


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
        return self._einreihen(("webhook", url, text))

    def bot(self, server, schluessel, pfad, daten):
        """Eine Meldung an den Town-Bot einreihen."""
        if not server_saeubern(server) or not schluessel_gueltig(schluessel):
            return False
        return self._einreihen(("bot", server, schluessel, pfad, daten))

    def _einreihen(self, auftrag):
        try:
            self._q.put_nowait(auftrag)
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
                auftrag = self._q.get(timeout=30)
            except queue.Empty:
                return
            try:
                if auftrag[0] == "bot":
                    ok = bot_anfrage(*auftrag[1:], oeffnen=self._oeffnen)[0]
                else:
                    # Abstand nur zwischen Discord-Nachrichten
                    if self._zuletzt is not None:
                        rest = ABSTAND - (self._uhr() - self._zuletzt)
                        if rest > 0:
                            self._schlaf(rest)
                    ok = senden_jetzt(auftrag[1], auftrag[2],
                                      oeffnen=self._oeffnen,
                                      schlaf=self._schlaf)[0]
                    self._zuletzt = self._uhr()
            except Exception as e:                       # noqa: BLE001
                LOG("Town: Fehler beim Senden: %s" % type(e).__name__)
                ok = False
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


def _zahl(x):
    return isinstance(x, int) and not isinstance(x, bool)


def text_saeubern(text):
    """Eine Nachricht: druckbar, Leerraum zu einem Leerzeichen, hoechstens
    TEXT_LAENGE Zeichen (der Bot prueft dasselbe noch einmal)."""
    text = "".join(" " if c.isspace() else c for c in str(text or "")
                   if c.isspace() or c.isprintable())
    return " ".join(text.split())[:TEXT_LAENGE]


class Town(object):
    """Was das Frontend benutzt: liest die Einstellungen frisch (die
    Verwaltung im Browser kann sie jederzeit aendern) und meldet - ueber
    den Bot, wenn einer eingerichtet ist, sonst ueber den Webhook."""

    def __init__(self, pfad=None, sender=None, uhr=time.monotonic):
        self.pfad = pfad
        self.sender = sender or Sender()
        self.uhr = uhr
        self._spielt_zuletzt = {}
        self.jetzt = ("menue", "", "")       # zustand, spiel, system
        self._auf_tafel = False
        self._faden = None
        # Build 403: wie viele ANDERE gerade online sind (fuer "2 online"
        # auf der Hauptseite) - None, wenn unbekannt oder kein Bot.
        # Geschrieben nur vom Herzschlag-Faden; das Frontend liest nur
        # diese Zahl (keine Datei, kein Netz beim Zeichnen). online_stand
        # zaehlt jede Aenderung, damit das Frontend weiss, ob es neu
        # zeichnen muss.
        self.online_andere = None
        # Build 409: wer gerade da ist (fuer die Seitenleiste des
        # Town-Fensters) - aus derselben Anfrage wie "2 online", also ohne
        # eigene. None = nicht bekannt.
        self.online_liste = None
        self.online_stand = 0
        # Build 405: ungelesene Freundesnachrichten (None = unbekannt) und
        # was der Bot zuletzt von unseren Schaltern post/dm erfahren hat
        self.post_neu = None
        # Build 449: (Anzahl, [Absender]) der gerade dazugekommenen
        # Freundesnachrichten - das Frontend zeigt sie einmal gross und
        # setzt es wieder auf None. _post_zuvor: der Stand davor.
        self.post_meldung = None
        self._post_zuvor = 0
        # Build 449: die offenen Netplay-Raeume laut Bot (ab Bot 2.2)
        self.netplay_liste = None
        self._abgeglichen = None
        # Build 411: gemeinsame Wertungen (fe/town_wertung.py). wertungen:
        # was der Bot zuletzt geschickt hat (gesaeubert) oder None;
        # geschrieben nur von wertungen_takt(), das Frontend liest nur.
        # wertungen_lokal setzt das Frontend: () -> die eigenen Wertungen
        # fuer den Bot (TW.lokal) oder None, wenn sie aus sind.
        self.wertungen = None
        self.wertungen_stand = 0
        self.wertungen_lokal = None
        self._wertungen_naechste = 0.0
        self._teilen_bot = None
        self._teilen_naechste = 0.0
        # ein Bot vor 1.7 kennt keine Wertungen (404) - dann nicht jede
        # Minute fragen, und das Systemmenue kann es sagen
        self.bot_zu_alt = False
        self._wertungen_hash = None
        self._wertungen_sperre = threading.Lock()
        # Build 413: der Ticker - geschrieben nur vom Herzschlag-Faden;
        # das Frontend liest nur diese Liste (keine Datei beim Zeichnen).
        self.ticker = []
        self.ticker_stand = 0

    def einstellungen(self):
        return laden(self.pfad)

    def _bot(self, d, pfad, daten):
        return self.sender.bot(d["server"], d["schluessel"], pfad, daten)

    def spielt(self, text_fn, spiel, system):
        """text_fn(name, spiel, system) -> Text (nur fuer den Webhook).
        Dasselbe Spiel innerhalb von SPIELT_PAUSE nur einmal (wer
        mehrmals neu startet, schreibt nicht den Kanal voll)."""
        d = self.einstellungen()
        if not an("spielt", d):
            return False
        jetzt = self.uhr()
        schl = (spiel, system)
        alt = self._spielt_zuletzt.get(schl)
        if alt is not None and jetzt - alt < SPIELT_PAUSE:
            return False
        self._spielt_zuletzt[schl] = jetzt
        if modus(d) == "bot":
            return self._bot(d, "/api/ereignis", {
                "art": "spielt", "spiel": spiel, "system": system})
        return self.sender.senden(d["webhook"], text_fn(
            entschaerfen(anzeigename(d)), entschaerfen(spiel),
            entschaerfen(system)))

    def erfolg(self, text_fn, titel, punkte, spiel):
        d = self.einstellungen()
        if not an("erfolge", d):
            return False
        if modus(d) == "bot":
            return self._bot(d, "/api/ereignis", {
                "art": "erfolg", "spiel": spiel or "?", "titel": titel,
                "punkte": max(0, min(1000, int(punkte or 0)))})
        return self.sender.senden(d["webhook"], text_fn(
            entschaerfen(anzeigename(d)), entschaerfen(titel),
            int(punkte or 0), entschaerfen(spiel)))

    def netplay(self, text_fn, spiel, system):
        d = self.einstellungen()
        if not an("netplay", d):
            return False
        if modus(d) == "bot":
            return self._bot(d, "/api/ereignis", {
                "art": "netplay", "spiel": spiel, "system": system})
        return self.sender.senden(d["webhook"], text_fn(
            entschaerfen(anzeigename(d)), entschaerfen(spiel),
            entschaerfen(system)))

    # ------------------------------------------------- nur mit dem Bot
    def gespielt(self, spiel, system, sekunden):
        """Die Spielzeit einer Runde (Bestenliste). Mit "spielt"."""
        d = self.einstellungen()
        if modus(d) != "bot" or not an("spielt", d) \
                or not sekunden or sekunden < GESPIELT_AB:
            return False
        return self._bot(d, "/api/ereignis", {
            "art": "gespielt", "spiel": spiel, "system": system,
            "sekunden": int(min(sekunden, SEKUNDEN_MAX))})

    def zustand(self, zustand, spiel="", system=""):
        """"menue" oder "spielt" - und gleich ein Lebenszeichen."""
        self.jetzt = (zustand, spiel or "", system or "")
        return self.herzschlag_einmal()

    def herzschlag_einmal(self):
        """Ein Lebenszeichen, wenn Bot und "tafel" an sind. Ist "tafel"
        gerade AUS geworden: einmal "weg", damit man gleich von der
        Tafel verschwindet."""
        d = self.einstellungen()
        if modus(d) != "bot":
            return False
        if not an("tafel", d):
            if not self._auf_tafel:
                return False
            self._auf_tafel = False
            return self._bot(d, "/api/status", {"zustand": "weg",
                                                "tafel": False})
        zustand, spiel, system = self.jetzt
        daten = {"zustand": zustand, "tafel": True}
        if zustand == "spielt" and an("spielt", d):
            daten.update(spiel=spiel, system=system)
        self._auf_tafel = True
        return self._bot(d, "/api/status", daten)

    def _warten_mit_post(self):
        """Bis zum naechsten Lebenszeichen warten. Mit eingeschalteten
        Freundesnachrichten dazwischen zweimal nachsehen (Build 449): eine
        Nachricht kam bisher bis zu einer Minute spaeter an."""
        for k in range(POST_TAKTE):
            _SCHLAF(HERZSCHLAG / POST_TAKTE)
            if k < POST_TAKTE - 1 and self.einstellungen().get("post"):
                try:
                    self.online_holen()
                except Exception as e:                   # noqa: BLE001
                    LOG("Town: Post: %s" % type(e).__name__)

    def herzschlag_starten(self):
        """Ein Faden, der alle HERZSCHLAG Sekunden herzschlag_einmal()
        ruft. Einmal je Town."""
        if self._faden is not None:
            return False

        def lauf():
            runde = 0
            while True:
                runde += 1
                try:
                    self.herzschlag_einmal()
                except Exception as e:                   # noqa: BLE001
                    LOG("Town: Herzschlag: %s" % type(e).__name__)
                try:
                    self.abgleichen()
                    self.online_holen()
                except Exception as e:                   # noqa: BLE001
                    LOG("Town: online: %s" % type(e).__name__)
                # Build 414: das Schwere (Wertungen holen und abgleichen,
                # Ticker) erst ab der zweiten Runde - eine Minute nach dem
                # Start, nicht mitten in den ersten Aufbau und die
                # Vorarbeit hinein (Nutzer: "es ruckelt nach Kaltstart").
                # Bis dahin gilt die Kopie vom letzten Mal.
                if runde > START_RUHE_RUNDEN:
                    try:
                        self.wertungen_takt()
                    except Exception as e:               # noqa: BLE001
                        LOG("Town: Wertungen: %s" % type(e).__name__)
                    try:
                        self.ticker_holen()
                    except Exception as e:               # noqa: BLE001
                        LOG("Town: Ticker: %s" % type(e).__name__)
                self._warten_mit_post()
        self._faden = threading.Thread(target=lauf, daemon=True)
        self._faden.start()
        return True

    def online_holen(self, timeout=5.0, oeffnen=None):
        """Build 403: wie viele andere gerade auf der Tafel stehen - vom
        Bot ("andere", ab Bot 1.3). Ohne Bot, bei einem Fehler oder bei
        einem aelteren Bot: None (dann zeigt Dragend nichts an)."""
        neu = post = None
        # tafel() fragt ohne Bot gar nicht erst (False, 0)
        ok, tafel = self.tafel(timeout=timeout, oeffnen=oeffnen)
        zahl = tafel.get("andere") if ok and isinstance(tafel, dict) \
            else None
        if _zahl(zahl):
            neu = max(0, min(999, zahl))
        # Build 405: "Post: 1" - mit derselben Anfrage, kein zweiter Weg
        zahl = tafel.get("post_neu") if ok and isinstance(tafel, dict) \
            else None
        if _zahl(zahl):
            post = max(0, min(999, zahl))
        # Build 409: die Liste selbst - nur Text, gekuerzt, hoechstens 30
        self.online_liste = online_saeubern(tafel.get("online")) \
            if ok and isinstance(tafel, dict) else None
        netplay = netplay_saeubern(tafel.get("netplay")) \
            if ok and isinstance(tafel, dict) else None
        self.netplay_liste = netplay
        if post is not None:
            if post > self._post_zuvor:
                self.post_meldung = (post - self._post_zuvor,
                                     self._post_absender(
                                         post - self._post_zuvor,
                                         timeout=timeout, oeffnen=oeffnen))
            self._post_zuvor = post
        if neu != self.online_andere or post != self.post_neu:
            self.online_andere = neu
            self.post_neu = post
            self.online_stand += 1
        return neu

    def _post_absender(self, n, **kw):
        """Von wem die n neuesten ungelesenen Nachrichten sind - jeder Name
        einmal, der neueste zuerst. [] wenn der Bot nicht antwortet."""
        try:
            ok, liste = self.post(**kw)
        except Exception:                                # noqa: BLE001
            return []
        raus = []
        for e in ([e for e in liste if not e.get("gelesen")][:n]
                  if ok else ()):
            name = text_saeubern(str(e.get("von") or ""))[:32]
            if name and name not in raus:
                raus.append(name)
        return raus

    def abschied(self, timeout=2.0, oeffnen=None):
        """Beim Beenden: sofort "weg" (nicht ueber die Warteschlange -
        der Faden lebt gleich nicht mehr)."""
        d = self.einstellungen()
        if modus(d) != "bot" or not self._auf_tafel:
            return False
        self._auf_tafel = False
        return bot_anfrage(d["server"], d["schluessel"], "/api/status",
                           {"zustand": "weg", "tafel": False},
                           timeout=timeout, oeffnen=oeffnen)[0]

    def tafel(self, timeout=5.0, oeffnen=None):
        """Die Tafel vom Bot: (True, dict) oder (False, Status)."""
        d = self.einstellungen()
        if modus(d) != "bot":
            return False, 0
        ok, status, antwort = bot_anfrage(d["server"], d["schluessel"],
                                          "/api/tafel", timeout=timeout,
                                          oeffnen=oeffnen)
        return (True, antwort) if ok else (False, status)

    def hallo(self, timeout=6.0, oeffnen=None):
        """Testnachricht an den Bot: (ok, status, name)."""
        d = self.einstellungen()
        ok, status, antwort = bot_anfrage(d["server"], d["schluessel"],
                                          "/api/hallo", {}, timeout=timeout,
                                          oeffnen=oeffnen)
        return ok, status, (antwort or {}).get("name", "")

    # ------------------------------ Build 405: Town-Fenster und Post
    def _bot_jetzt(self, pfad, daten=None, timeout=6.0, oeffnen=None):
        d = self.einstellungen()
        if modus(d) != "bot":
            return False, 0, None
        return bot_anfrage(d["server"], d["schluessel"], pfad, daten,
                           timeout=timeout, oeffnen=oeffnen)

    def verlauf(self, **kw):
        """Das Town-Fenster: (True, [Eintraege]) oder (False, Status)."""
        ok, status, a = self._bot_jetzt("/api/verlauf", **kw)
        if not ok:
            return False, status
        return True, [e for e in (a or {}).get("eintraege") or []
                      if isinstance(e, dict)]

    def nachricht(self, text, **kw):
        """In den Town-Kanal schreiben: (ok, Status)."""
        text = text_saeubern(text)
        if not text:
            return False, 400
        ok, status, _a = self._bot_jetzt("/api/nachricht", {"text": text},
                                         **kw)
        return ok, status

    def freunde(self, **kw):
        """Wem man schreiben kann: (True, [{"id","name","online",
        "blockiert"}]) oder (False, Status)."""
        ok, status, a = self._bot_jetzt("/api/spieler", **kw)
        if not ok:
            return False, status
        return True, [e for e in (a or {}).get("spieler") or []
                      if isinstance(e, dict) and _zahl(e.get("id"))]

    def post(self, **kw):
        """Der Eingang: (True, [Nachrichten]) oder (False, Status)."""
        ok, status, a = self._bot_jetzt("/api/post", **kw)
        if not ok:
            return False, status
        return True, [e for e in (a or {}).get("nachrichten") or []
                      if isinstance(e, dict) and _zahl(e.get("id"))]

    def post_senden(self, an, text, **kw):
        text = text_saeubern(text)
        if not text or not _zahl(an):
            return False, 400
        ok, status, _a = self._bot_jetzt("/api/post_senden",
                                         {"an": an, "text": text}, **kw)
        return ok, status

    def post_gelesen(self, **kw):
        ok, _st, _a = self._bot_jetzt("/api/post_gelesen", {}, **kw)
        if ok:
            self.post_meldung = None
            self._post_zuvor = 0
        if ok and self.post_neu:
            self.post_neu = 0
            self.online_stand += 1
        return ok

    def post_loeschen(self, mid=None, **kw):
        daten = {"alle": True} if mid is None else {"id": mid}
        return self._bot_jetzt("/api/post_loeschen", daten, **kw)[0]

    def blockieren(self, sid, blockiert=True, **kw):
        return self._bot_jetzt("/api/blockieren",
                               {"id": sid, "blockiert": bool(blockiert)},
                               **kw)[0]

    def abgleichen(self, oeffnen=None):
        """Dem Bot sagen, ob man Freundesnachrichten empfaengt und ob sie
        auch als Discord-Direktnachricht kommen - nur, wenn sich etwas
        geaendert hat (im Herzschlag einmal je Minute; im Systemmenue
        sofort). True, wenn der Bot auf dem Stand ist."""
        d = self.einstellungen()
        if modus(d) != "bot":
            self._abgeglichen = None
            return False
        wunsch = (d.get("post") is True, d.get("dm") is True)
        if wunsch == self._abgeglichen:
            return True
        ok = bot_anfrage(d["server"], d["schluessel"], "/api/einstellung",
                         {"post": wunsch[0], "dm": wunsch[1]},
                         oeffnen=oeffnen)[0]
        if ok:
            self._abgeglichen = wunsch
        return ok

    # ------------------------------ Build 411: gemeinsame Wertungen
    def wertungen_an(self, d=None):
        """Teilen eingeschaltet - und ein Bot da (ohne ihn geht es nicht)."""
        d = self.einstellungen() if d is None else d
        return modus(d) == "bot" and d.get("wertungen") is True

    def wertung_melden(self, w):
        """Eine gerade gespeicherte Wertung - sofort (ueber die
        Warteschlange) und mit Meldung im Kanal. Geht das schief, holt
        der naechste Abgleich es nach (ohne Meldung)."""
        d = self.einstellungen()
        if not self.wertungen_an(d) or not isinstance(w, dict):
            return False
        return self._bot(d, "/api/wertung", {"liste": [w], "melden": True})

    def wertung_weg(self, k):
        d = self.einstellungen()
        if not self.wertungen_an(d) or not k:
            return False
        return self._bot(d, "/api/wertung", {"loeschen": [k]})

    def bald_holen(self, sekunden=10.0):
        """Nach einer eigenen Aenderung: beim naechsten Herzschlag holen
        statt erst nach WERTUNGEN_TAKT."""
        self._wertungen_naechste = min(self._wertungen_naechste,
                                       self.uhr() + sekunden)

    def _lokal(self):
        fn = self.wertungen_lokal
        if fn is None:
            return None
        try:
            return fn()
        except Exception as e:                           # noqa: BLE001
            LOG("Town: eigene Wertungen: %s" % type(e).__name__)
            return None

    def _wertungen_holen(self, d, oeffnen=None):
        ok, _st, antwort = bot_anfrage(d["server"], d["schluessel"],
                                       "/api/wertungen", timeout=10.0,
                                       oeffnen=oeffnen,
                                       max_bytes=WERTUNGEN_BYTES)
        daten = TW.saeubern(antwort) if ok else None
        if daten is None:
            return None
        h = hash(json.dumps(antwort, sort_keys=True))
        if h != self._wertungen_hash:
            self._wertungen_hash = h
            TW.datei_schreiben(antwort)
        return daten

    def _abgleich_senden(self, d, senden, weg, oeffnen=None):
        """Was dem Bot fehlt, in Paketen. -> True, wenn etwas ankam."""
        auftraege = [{"liste": p} for p in TW.pakete(senden)]
        for i in range(0, len(weg), 50):
            auftraege.append({"loeschen": weg[i:i + 50]})
        etwas = False
        for daten in auftraege[:WERTUNGEN_PAKETE]:
            ok = bot_anfrage(d["server"], d["schluessel"], "/api/wertung",
                             daten, oeffnen=oeffnen)[0]
            etwas = etwas or ok
            if not ok:
                break
        return etwas

    def _wertungen_setzen(self, daten):
        if daten != self.wertungen:
            self.wertungen = daten
            self.wertungen_stand += 1

    def wertungen_takt(self, oeffnen=None, sofort=False):
        """Im Herzschlag-Faden (und gleich nach dem Einschalten): dem Bot
        sagen, ob man teilt; alle WERTUNGEN_TAKT Sekunden die Wertungen
        holen und die eigenen abgleichen. AUS: die Kopie auf der Karte
        weg, nichts mehr anzeigen. -> True, wenn die Wertungen aktuell
        sind."""
        if not self._wertungen_sperre.acquire(False):
            return False                 # laeuft schon (Faden + Schalter)
        try:
            return self._wertungen_takt(oeffnen, sofort)
        finally:
            self._wertungen_sperre.release()

    def _wertungen_takt(self, oeffnen, sofort):
        d = self.einstellungen()
        wunsch = self.wertungen_an(d)
        if modus(d) != "bot":
            self._teilen_bot = None
        elif wunsch != self._teilen_bot and (
                sofort or self.uhr() >= self._teilen_naechste):
            ok, status, _a = bot_anfrage(d["server"], d["schluessel"],
                                         "/api/wertungen_teilen",
                                         {"an": wunsch}, oeffnen=oeffnen)
            if ok:
                self._teilen_bot = wunsch
                self._wertungen_naechste = 0.0
                self.bot_zu_alt = False
            elif status == 404:
                # Bot vor 1.7: er hat keine Wertungen - AUS ist damit
                # erledigt, AN erst wieder in WERTUNGEN_TAKT versuchen
                self.bot_zu_alt = True
                if not wunsch:
                    self._teilen_bot = False
                self._teilen_naechste = self.uhr() + WERTUNGEN_TAKT
        if not wunsch:
            if self.wertungen is not None or os.path.exists(TW.DATEI):
                TW.datei_weg()
                self._wertungen_hash = None
                self._wertungen_setzen(None)
            return False
        if self.wertungen is None:
            # die Kopie vom letzten Mal, bis der Bot antwortet
            alt = TW.datei_lesen()
            if alt is not None:
                self._wertungen_setzen(alt)
        if self._teilen_bot is not True:
            return False
        jetzt = self.uhr()
        if not sofort and jetzt < self._wertungen_naechste:
            return True
        self._wertungen_naechste = jetzt + WERTUNGEN_TAKT
        daten = self._wertungen_holen(d, oeffnen)
        if daten is None:
            return False
        lokal = self._lokal()
        if lokal is not None:
            senden, weg = TW.unterschied(lokal, daten)
            if (senden or weg) and self._abgleich_senden(d, senden, weg,
                                                         oeffnen):
                neu = self._wertungen_holen(d, oeffnen)
                if neu is not None:
                    daten = neu
        self._wertungen_setzen(daten)
        return True

    # ---------------------------------------- Build 413: der Ticker
    def ticker_holen(self, jetzt=None, oeffnen=None):
        """Im Herzschlag: die juengsten Ereignisse fuer den Ticker - nur
        mit Bot und Schalter "ticker". -> die Liste (neueste zuerst)."""
        d = self.einstellungen()
        neu = []
        if modus(d) == "bot" and d.get("ticker") is True:
            ok, eintraege = self.verlauf(oeffnen=oeffnen) \
                if oeffnen is not None else self.verlauf()
            if not ok:
                return self.ticker            # Netz weg: alte behalten
            neu = ticker_auswahl(eintraege, anzeigename(d, ""),
                                 time.time() if jetzt is None else jetzt)
        if neu != self.ticker:
            self.ticker = neu
            self.ticker_stand += 1
        return self.ticker

    # ------------------------------------ Build 413: Retro-Quiz
    def quiz_melden(self, punkte, richtig, text_fn=None):
        """Das Ergebnis des Quiz an die Town: an den Bot (er nimmt nur das
        erste des Tages) oder - ohne Bot - als Nachricht ueber den Webhook
        (text_fn(name, punkte, richtig) -> Text). Ueber die
        Warteschlange, nie blockierend."""
        d = self.einstellungen()
        if modus(d) == "bot":
            return self._bot(d, "/api/quiz", {"punkte": int(punkte),
                                              "richtig": int(richtig)})
        if modus(d) == "webhook" and text_fn is not None:
            return self.sender.senden(d["webhook"], text_fn(
                entschaerfen(anzeigename(d)), int(punkte), int(richtig)))
        return False

    def quiz_liste(self, **kw):
        """Die Tagesliste vom Bot: (True, [{"name", "punkte", "richtig"}])
        oder (False, Status)."""
        ok, status, a = self._bot_jetzt("/api/quiz", **kw)
        if not ok:
            return False, status
        raus = []
        for e in (a or {}).get("liste") or []:
            if isinstance(e, dict) and _zahl(e.get("punkte")) \
                    and _zahl(e.get("richtig")):
                raus.append({"name": name_saeubern(e.get("name")) or "?",
                             "punkte": max(0, e["punkte"]),
                             "richtig": max(0, e["richtig"])})
        return True, raus[:20]


def ticker_auswahl(eintraege, eigen, jetzt):
    """Build 413: aus dem Verlauf die Meldungen fuer den Ticker - die der
    letzten TICKER_STUNDEN, ohne die eigenen, neueste zuerst, hoechstens
    TICKER_MAX. Jede: {"art", "name", "text"} (gesaeubert)."""
    eigen = (eigen or "").strip().lower()
    raus = []
    for e in reversed(list(eintraege or [])):
        if not isinstance(e, dict) or e.get("art") not in TICKER_ARTEN:
            continue
        try:
            zeit = float(e.get("zeit"))
        except (TypeError, ValueError):
            continue
        if jetzt - zeit > TICKER_STUNDEN * 3600:
            continue
        name = name_saeubern(e.get("name"))
        if not name or name.strip().lower() == eigen:
            continue
        raus.append({"art": e["art"], "name": name,
                     "text": text_saeubern(e.get("text"))})
        if len(raus) >= TICKER_MAX:
            break
    return raus
