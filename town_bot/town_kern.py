#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend Town Bot - der Kern (Build 400). Nur Standardbibliothek.

NUTZER: "Also Stufe 2 auch mit bot das will ich ausprobieren!" -
gewaehlt: Live-Tafel in Discord, Bestenlisten & Befehle, Tafel auch am
Fernseher; zum Testen als .exe auf dem Windows-PC, spaeter in der Cloud.

WARUM EIN BOT UND NICHT NUR DER WEBHOOK (Stufe 1, fe/town.py): ein
Webhook kann nur schreiben. Wer gerade online ist, die Bestenliste und
die Tafel am Fernseher brauchen jemanden, der sich merkt und
zurueckgibt. Das ist dieser Bot: ein kleines Programm, das
  - von Dragend Meldungen annimmt (HTTP, Port 8091, siehe Api),
  - sie in SQLite festhaelt (Daten),
  - in Discord schreibt, die Tafel aktualisiert und Befehle beantwortet
    (dragend_town_bot.py - der einzige Teil, der discord.py braucht).

WER DARF? Jeder Mitspieler holt sich in Discord mit /anmelden einen
persoenlichen Schluessel. Gespeichert wird nur sein SHA-256 - wer die
Datenbank sieht, kennt keinen Schluessel. Ohne gueltigen Schluessel
gibt es nichts (401), nach zu vielen Fehlversuchen einer Adresse eine
Minute lang gar nichts (429). Jede Anfrage ist klein (MAX_KOERPER),
jeder Text gekuerzt und entschaerft - "@everyone" pingt niemanden.

DIESE DATEI BRAUCHT KEIN discord.py: so ist alles, was Daten und
Rechte betrifft, ohne Discord pruefbar (tools/test_town_bot.py).
"""
import hashlib
import json
import queue
import re
import secrets
import sqlite3
import threading
import time
from collections import deque

VERSION = "1.6"
ONLINE_SEK = 180               # so lange gilt man nach einem Lebenszeichen
MAX_KOERPER = 8192
MAX_TEXT = 120
NAME_MAX = 32
ANFRAGEN_JE_MINUTE = 60        # je Schluessel
FEHLVERSUCHE_JE_MINUTE = 10    # je Adresse
WOCHE = 7 * 86400
# Build 405: Town-Fenster, Kanal-Nachrichten, Freundesnachrichten
TEXT_LAENGE = 200              # eine Nachricht
VERLAUF_MAX = 300              # so viele Eintraege merkt sich der Verlauf
VERLAUF_ABRUF = 50             # so viele bekommt Dragend auf einmal
NACHRICHT_ABSTAND = 3.0        # Sekunden zwischen zwei Kanal-Nachrichten
NACHRICHTEN_JE_MINUTE = 10     # Kanal-Nachrichten je Spieler
POST_JE_MINUTE = 10            # Freundesnachrichten je Spieler
POST_GELESEN_TAGE = 14         # gelesene Post wird danach geloescht
POST_TAGE = 30                 # ungelesene auch
HALLO_PAUSE = 120.0            # Testnachricht je Spieler hoechstens so oft
ABGEWIESEN_PAUSE = 60.0        # "falscher Schluessel" je Adresse im Fenster
ARTEN = ("spielt", "erfolg", "netplay", "gespielt")
ZUSTAENDE = ("menue", "spielt", "weg")
AUSGANG_MAX = 100
SEKUNDEN_MAX = 24 * 3600
PUNKTE_MAX = 1000
KOPF = "x-town-schluessel"


# ------------------------------------------------------------------ Texte
def saeubern(text, laenge=MAX_TEXT):
    """Druckbar, Leerraum zu einem Leerzeichen, gekuerzt."""
    if not isinstance(text, str):
        return ""
    text = "".join(" " if c.isspace() else c for c in text
                   if c.isspace() or c.isprintable())
    return " ".join(text.split())[:laenge]


_MD = re.compile(r"([\\*_~`|>#\[\]()])")


def entschaerfen(text):
    """Fuer Discord: keine Formatierung, keine Erwaehnungen."""
    return _MD.sub(r"\\\1", str(text or "")).replace("@", "@​")


def dauer(sekunden, sprache="de"):
    m = int(sekunden or 0) // 60
    h, m = divmod(m, 60)
    std = "Std" if sprache == "de" else "h"
    if h:
        return "%d %s %d Min" % (h, std, m) if sprache == "de" \
            else "%dh %dm" % (h, m)
    return ("%d Min" % m) if sprache == "de" else ("%dm" % m)


TEXTE = {
    "de": {
        "spielt": "🎮 **%s** spielt %s (%s)",
        "erfolg": "🏆 **%s**: %s (+%d) – %s",
        "netplay": "🤝 **%s** sucht Mitspieler fürs Netplay: %s (%s)",
        "hallo": "👋 **%s** ist mit der Dragend Town verbunden.",
        "nachricht": "💬 **%s**: %s",
        "dm": "✉️ **%s** schreibt dir (Dragend Town): %s\n"
              "_Antworten am MiSTer: System → Dragend Town → Post._",
        "tafel_titel": "📺 **Dragend Town – wer ist am MiSTer?**",
        "tafel_leer": "_Gerade niemand._",
        "tafel_spielt": "🎮 **%s** – %s (%s), seit %s",
        "tafel_menue": "🟢 **%s** – im Menü",
        "tafel_da": "🟢 **%s** – am MiSTer",
        "tafel_woche": "**Spielzeit diese Woche**",
        "tafel_erfolge": "**RA-Erfolge diese Woche**",
        "tafel_stand": "_Stand: <t:%d:R>_",
        "zeile_zeit": "%d. %s – %s",
        "zeile_erfolge": "%d. %s – %d Punkte (%d Erfolge)",
        "nichts": "_Noch nichts._",
        "liste_spielzeit": "⏱️ **Bestenliste Spielzeit – %s**",
        "liste_erfolge": "🏆 **Bestenliste RA-Erfolge – %s**",
        "woche": "diese Woche",
        "gesamt": "gesamt",
        "spiel_titel": "🔎 **Wer hat „%s“ gespielt?**",
        "spiel_zeile": "%d. %s – %s (%s)",
    },
    "en": {
        "spielt": "🎮 **%s** is playing %s (%s)",
        "erfolg": "🏆 **%s**: %s (+%d) – %s",
        "netplay": "🤝 **%s** is looking for a netplay partner: %s (%s)",
        "hallo": "👋 **%s** is connected to Dragend Town.",
        "nachricht": "💬 **%s**: %s",
        "dm": "✉️ **%s** writes to you (Dragend Town): %s\n"
              "_Reply on the MiSTer: System → Dragend Town → Post._",
        "tafel_titel": "📺 **Dragend Town – who is on the MiSTer?**",
        "tafel_leer": "_Nobody right now._",
        "tafel_spielt": "🎮 **%s** – %s (%s), for %s",
        "tafel_menue": "🟢 **%s** – in the menu",
        "tafel_da": "🟢 **%s** – on the MiSTer",
        "tafel_woche": "**Play time this week**",
        "tafel_erfolge": "**RA achievements this week**",
        "tafel_stand": "_Updated: <t:%d:R>_",
        "zeile_zeit": "%d. %s – %s",
        "zeile_erfolge": "%d. %s – %d points (%d achievements)",
        "nichts": "_Nothing yet._",
        "liste_spielzeit": "⏱️ **Leaderboard play time – %s**",
        "liste_erfolge": "🏆 **Leaderboard RA achievements – %s**",
        "woche": "this week",
        "gesamt": "all time",
        "spiel_titel": "🔎 **Who played \"%s\"?**",
        "spiel_zeile": "%d. %s – %s (%s)",
    },
}


def t(sprache, schluessel, *werte):
    text = TEXTE.get(sprache, TEXTE["de"]).get(schluessel) \
        or TEXTE["de"][schluessel]
    return text % werte if werte else text


# ---------------------------------------------------------- Schluessel
# Build 407 (Bot 1.6): die Adresse, die /anmelden verschickt - dieselbe
# Regel wie in Dragend (fe/town.py, server_saeubern()): http oder https,
# Rechnername oder IP, hoechstens ein Port, kein Pfad. Sonst merkt man
# einen Tippfehler erst, wenn ein Mitspieler sie eintraegt.
_ADRESSE = re.compile(
    r"^(https?)://([A-Za-z0-9.\-]{1,253}|\[[0-9A-Fa-f:.]{2,45}\])"
    r"(?::(\d{1,5}))?/?$")


def adresse_saeubern(text):
    """"https://pc.tailnet.ts.net/" -> "https://pc.tailnet.ts.net";
    ungueltig -> "". Ohne "://" gilt http, wie in Dragend."""
    text = (text or "").strip() if isinstance(text, str) else ""
    if text and "://" not in text:
        text = "http://" + text
    m = _ADRESSE.match(text)
    if not m or (m.group(3) and not 0 < int(m.group(3)) < 65536):
        return ""
    return text.rstrip("/")


def neuer_schluessel():
    return secrets.token_urlsafe(24)          # 32 Zeichen


def schluessel_hash(schluessel):
    return hashlib.sha256(schluessel.encode("utf-8")).hexdigest()


_SCHLUESSEL = re.compile(r"^[A-Za-z0-9_\-]{20,80}$")


def schluessel_form(schluessel):
    return isinstance(schluessel, str) and bool(_SCHLUESSEL.match(schluessel))


# ---------------------------------------------------------------- Daten
class Daten(object):
    """Die Datenbank. Ein Schloss fuer alles: der HTTP-Server laeuft in
    Faeden, Discord in seiner eigenen Schleife."""

    def __init__(self, pfad):
        self.db = sqlite3.connect(pfad, check_same_thread=False)
        self.sperre = threading.Lock()
        with self.sperre:
            self.db.executescript("""
                CREATE TABLE IF NOT EXISTS spieler(
                    id INTEGER PRIMARY KEY, discord_id TEXT UNIQUE,
                    name TEXT, schluessel_hash TEXT UNIQUE, angelegt REAL);
                CREATE TABLE IF NOT EXISTS status(
                    spieler_id INTEGER PRIMARY KEY, zuletzt REAL,
                    zustand TEXT, spiel TEXT, system TEXT, seit REAL,
                    tafel INTEGER);
                CREATE TABLE IF NOT EXISTS ereignisse(
                    id INTEGER PRIMARY KEY, spieler_id INTEGER, art TEXT,
                    zeit REAL, spiel TEXT, system TEXT, titel TEXT,
                    punkte INTEGER, sekunden INTEGER);
                CREATE INDEX IF NOT EXISTS ereignisse_zeit
                    ON ereignisse(art, zeit);
                CREATE TABLE IF NOT EXISTS einstellungen(
                    schluessel TEXT PRIMARY KEY, wert TEXT);
                CREATE TABLE IF NOT EXISTS verlauf(
                    id INTEGER PRIMARY KEY, zeit REAL, art TEXT,
                    spieler_id INTEGER, name TEXT, text TEXT);
                CREATE TABLE IF NOT EXISTS post(
                    id INTEGER PRIMARY KEY, von INTEGER, an INTEGER,
                    zeit REAL, text TEXT, gelesen REAL);
                CREATE INDEX IF NOT EXISTS post_an ON post(an);
                CREATE TABLE IF NOT EXISTS block(
                    wer INTEGER, wen INTEGER, PRIMARY KEY(wer, wen));
            """)
            # Build 405: zwei Schalter je Spieler - eine town.db von Bot
            # 1.0 bis 1.4 bekommt die Spalten dazu (Vorgabe AUS).
            spalten = {z[1] for z in
                       self.db.execute("PRAGMA table_info(spieler)")}
            for neu in ("post", "dm"):
                if neu not in spalten:
                    self.db.execute("ALTER TABLE spieler ADD COLUMN %s "
                                    "INTEGER DEFAULT 0" % neu)
            self.db.commit()

    def _eins(self, sql, werte=()):
        with self.sperre:
            return self.db.execute(sql, werte).fetchone()

    def _alle(self, sql, werte=()):
        with self.sperre:
            return self.db.execute(sql, werte).fetchall()

    def _schreiben(self, *befehle):
        with self.sperre:
            for sql, werte in befehle:
                self.db.execute(sql, werte)
            self.db.commit()

    # Spieler
    def anmelden(self, discord_id, name, jetzt):
        """Neuer Schluessel (ein alter gilt danach nicht mehr). Die
        Statistik bleibt. -> der Schluessel im Klartext - nur dieses
        eine Mal, gespeichert wird nur sein Hash."""
        s = neuer_schluessel()
        name = saeubern(name, NAME_MAX) or "Spieler"
        if self._eins("SELECT id FROM spieler WHERE discord_id=?",
                      (str(discord_id),)):
            self._schreiben(("UPDATE spieler SET schluessel_hash=?, name=? "
                             "WHERE discord_id=?",
                             (schluessel_hash(s), name, str(discord_id))))
        else:
            self._schreiben(("INSERT INTO spieler(discord_id, name, "
                             "schluessel_hash, angelegt) VALUES(?,?,?,?)",
                             (str(discord_id), name, schluessel_hash(s),
                              jetzt)))
        return s

    def abmelden(self, discord_id):
        """Spieler mit allen Daten weg. True, wenn es ihn gab."""
        z = self._eins("SELECT id FROM spieler WHERE discord_id=?",
                       (str(discord_id),))
        if not z:
            return False
        self._schreiben(("DELETE FROM ereignisse WHERE spieler_id=?", z),
                        ("DELETE FROM status WHERE spieler_id=?", z),
                        ("DELETE FROM verlauf WHERE spieler_id=?", z),
                        ("DELETE FROM post WHERE von=? OR an=?", z + z),
                        ("DELETE FROM block WHERE wer=? OR wen=?", z + z),
                        ("DELETE FROM spieler WHERE id=?", z))
        return True

    def spieler(self, schluessel):
        """(id, name) zum Schluessel - oder None."""
        if not schluessel_form(schluessel):
            return None
        z = self._eins("SELECT id, name FROM spieler WHERE "
                       "schluessel_hash=?", (schluessel_hash(schluessel),))
        return (z[0], z[1]) if z else None

    def anzahl_spieler(self):
        return self._eins("SELECT COUNT(*) FROM spieler")[0]

    # Status
    def status(self, sid, zustand, spiel, system, tafel, jetzt):
        alt = self._eins("SELECT zustand, spiel, seit FROM status WHERE "
                         "spieler_id=?", (sid,))
        seit = alt[2] if alt and alt[0] == zustand and alt[1] == spiel \
            else jetzt
        self._schreiben(("INSERT OR REPLACE INTO status VALUES(?,?,?,?,?,?,?)",
                         (sid, jetzt, zustand, spiel, system, seit,
                          1 if tafel else 0)))

    def online(self, jetzt, ohne=None):
        """Wer auf der Tafel steht: Tafel AN, nicht abgemeldet, ein
        Lebenszeichen in den letzten ONLINE_SEK Sekunden. Wer spielt,
        zuerst. ohne: diesen Spieler nicht mitzaehlen (Build 403)."""
        zeilen = self._alle(
            "SELECT p.name, s.zustand, s.spiel, s.system, s.seit "
            "FROM status s JOIN spieler p ON p.id = s.spieler_id "
            "WHERE s.tafel=1 AND s.zustand!='weg' AND s.zuletzt>=? "
            "AND s.spieler_id!=?",
            (jetzt - ONLINE_SEK, -1 if ohne is None else ohne))
        raus = [{"name": n, "zustand": z, "spiel": sp or "",
                 "system": sy or "", "seit": se}
                for n, z, sp, sy, se in zeilen]
        raus.sort(key=lambda e: (e["zustand"] != "spielt", e["name"].lower()))
        return raus

    # Ereignisse
    def ereignis(self, sid, art, jetzt, spiel="", system="", titel="",
                 punkte=0, sekunden=0):
        self._schreiben(("INSERT INTO ereignisse(spieler_id, art, zeit, "
                         "spiel, system, titel, punkte, sekunden) "
                         "VALUES(?,?,?,?,?,?,?,?)",
                         (sid, art, jetzt, spiel, system, titel, punkte,
                          sekunden)))

    def bestenliste(self, art, ab=0.0, n=10):
        """[(name, wert, anzahl)] - art "spielzeit" (Sekunden) oder
        "erfolge" (Punkte)."""
        if art == "spielzeit":
            sql = ("SELECT p.name, SUM(e.sekunden), COUNT(*) FROM ereignisse e "
                   "JOIN spieler p ON p.id=e.spieler_id WHERE e.art='gespielt' "
                   "AND e.zeit>=? GROUP BY e.spieler_id ORDER BY 2 DESC, 1 "
                   "LIMIT ?")
        elif art == "erfolge":
            sql = ("SELECT p.name, SUM(e.punkte), COUNT(*) FROM ereignisse e "
                   "JOIN spieler p ON p.id=e.spieler_id WHERE e.art='erfolg' "
                   "AND e.zeit>=? GROUP BY e.spieler_id ORDER BY 2 DESC, 1 "
                   "LIMIT ?")
        else:
            return []
        return [(a, int(b or 0), int(c)) for a, b, c
                in self._alle(sql, (ab, n))]

    def spiel_suche(self, text, n=10):
        """Wer hat ein Spiel gespielt (Teil des Namens, gross/klein egal)?
        [(name, sekunden, spiel)]"""
        text = saeubern(text)
        if not text:
            return []
        muster = "%" + text.replace("\\", "\\\\").replace("%", "\\%") \
            .replace("_", "\\_") + "%"
        zeilen = self._alle(
            "SELECT p.name, SUM(e.sekunden), e.spiel FROM ereignisse e "
            "JOIN spieler p ON p.id=e.spieler_id WHERE e.art='gespielt' "
            "AND e.spiel LIKE ? ESCAPE '\\' GROUP BY e.spieler_id, e.spiel "
            "ORDER BY 2 DESC, 1 LIMIT ?", (muster, n))
        return [(a, int(b or 0), c) for a, b, c in zeilen]

    # ------------------------------------------------ Build 405: Verlauf
    def verlauf_dazu(self, art, name, text, jetzt, sid=None):
        """Ein Eintrag fuers Town-Fenster; es bleiben VERLAUF_MAX."""
        self._schreiben(
            ("INSERT INTO verlauf(zeit, art, spieler_id, name, text) "
             "VALUES(?,?,?,?,?)", (jetzt, art, sid,
                                   saeubern(name, NAME_MAX),
                                   saeubern(text, TEXT_LAENGE + 60))),
            ("DELETE FROM verlauf WHERE id <= (SELECT MAX(id) FROM verlauf)"
             " - ?", (VERLAUF_MAX,)))

    def verlauf(self, n=VERLAUF_ABRUF):
        """Die neuesten n Eintraege, aelteste zuerst."""
        zeilen = self._alle("SELECT id, zeit, art, name, text FROM verlauf "
                            "ORDER BY id DESC LIMIT ?", (n,))
        return [{"id": i, "zeit": z, "art": a, "name": nm, "text": tx}
                for i, z, a, nm, tx in reversed(zeilen)]

    # --------------------------------------------- Build 405: Freunde
    def schalter(self, sid):
        """(post, dm) eines Spielers."""
        z = self._eins("SELECT post, dm FROM spieler WHERE id=?", (sid,))
        return (bool(z[0]), bool(z[1])) if z else (False, False)

    def schalter_setzen(self, sid, post, dm):
        self._schreiben(("UPDATE spieler SET post=?, dm=? WHERE id=?",
                         (1 if post else 0, 1 if (dm and post) else 0, sid)))

    def discord_id(self, sid):
        z = self._eins("SELECT discord_id FROM spieler WHERE id=?", (sid,))
        return z[0] if z else None

    def name_von(self, sid):
        z = self._eins("SELECT name FROM spieler WHERE id=?", (sid,))
        return z[0] if z else None

    def blockiert(self, wer, wen):
        """Hat wer den Spieler wen blockiert?"""
        return self._eins("SELECT 1 FROM block WHERE wer=? AND wen=?",
                          (wer, wen)) is not None

    def blockieren(self, wer, wen, an):
        if an:
            self._schreiben(("INSERT OR IGNORE INTO block VALUES(?,?)",
                             (wer, wen)),
                            # was der Blockierte schon geschickt hat, weg
                            ("DELETE FROM post WHERE von=? AND an=?",
                             (wen, wer)))
        else:
            self._schreiben(("DELETE FROM block WHERE wer=? AND wen=?",
                             (wer, wen)))

    def freunde(self, sid, jetzt):
        """Wem man schreiben kann (Freundesnachrichten AN, nicht man
        selbst) - und wen man blockiert hat, damit man ihn wieder
        freigeben kann."""
        online = {e["name"] for e in self.online(jetzt)}
        zeilen = self._alle(
            "SELECT p.id, p.name, p.post, "
            "EXISTS(SELECT 1 FROM block b WHERE b.wer=? AND b.wen=p.id) "
            "FROM spieler p WHERE p.id!=? ORDER BY lower(p.name), p.id",
            (sid, sid))
        return [{"id": i, "name": n, "online": n in online,
                 "blockiert": bool(b)}
                for i, n, post, b in zeilen if post or b]

    def post_aufraeumen(self, jetzt):
        self._schreiben(("DELETE FROM post WHERE (gelesen IS NOT NULL AND "
                         "gelesen < ?) OR zeit < ?",
                         (jetzt - POST_GELESEN_TAGE * 86400,
                          jetzt - POST_TAGE * 86400)))

    def post_dazu(self, von, an, text, jetzt):
        self._schreiben(("INSERT INTO post(von, an, zeit, text) "
                         "VALUES(?,?,?,?)", (von, an, jetzt, text)))

    def post_eingang(self, sid, n=50):
        zeilen = self._alle(
            "SELECT m.id, m.von, p.name, m.zeit, m.text, m.gelesen "
            "FROM post m JOIN spieler p ON p.id=m.von WHERE m.an=? "
            "ORDER BY m.id DESC LIMIT ?", (sid, n))
        return [{"id": i, "von_id": v, "von": nm, "zeit": z, "text": tx,
                 "gelesen": g is not None}
                for i, v, nm, z, tx, g in zeilen]

    def post_neu(self, sid):
        return self._eins("SELECT COUNT(*) FROM post WHERE an=? AND "
                          "gelesen IS NULL", (sid,))[0]

    def post_gelesen(self, sid, jetzt):
        self._schreiben(("UPDATE post SET gelesen=? WHERE an=? AND "
                         "gelesen IS NULL", (jetzt, sid)))

    def post_loeschen(self, sid, mid=None):
        """Nur aus dem EIGENEN Eingang. mid None: alles."""
        if mid is None:
            self._schreiben(("DELETE FROM post WHERE an=?", (sid,)))
        else:
            self._schreiben(("DELETE FROM post WHERE an=? AND id=?",
                             (sid, mid)))

    # Einstellungen (Kanal, Tafel-Nachricht)
    def einstellung(self, k, standard=None):
        z = self._eins("SELECT wert FROM einstellungen WHERE schluessel=?",
                       (k,))
        return z[0] if z else standard

    def einstellung_setzen(self, k, v):
        self._schreiben(("INSERT OR REPLACE INTO einstellungen VALUES(?,?)",
                         (k, str(v))))


# ------------------------------------------------------- Ratenbremse
class Ratenbremse(object):
    def __init__(self, hoechstens, fenster=60.0):
        self.hoechstens = hoechstens
        self.fenster = fenster
        self._z = {}
        self._sperre = threading.Lock()

    def zaehlen(self, wer, jetzt):
        """Zaehlt einen Versuch; False, wenn es zu viele waren."""
        with self._sperre:
            d = self._z.setdefault(wer, deque())
            while d and d[0] <= jetzt - self.fenster:
                d.popleft()
            if len(d) >= self.hoechstens:
                return False
            d.append(jetzt)
            if len(self._z) > 5000:          # nicht endlos wachsen
                for k in [k for k, v in self._z.items() if not v][:1000]:
                    del self._z[k]
            return True

    def gesperrt(self, wer, jetzt):
        with self._sperre:
            d = self._z.get(wer)
            return bool(d) and len([x for x in d
                                    if x > jetzt - self.fenster]) \
                >= self.hoechstens


# ------------------------------------------------------------ Tafel-Text
def tafel_text(daten, jetzt, sprache="de"):
    """Die Nachricht, die der Bot angepinnt haelt (hoechstens 2000
    Zeichen)."""
    z = [t(sprache, "tafel_titel"), ""]
    online = daten.online(jetzt)
    if not online:
        z.append(t(sprache, "tafel_leer"))
    for e in online[:20]:
        if e["zustand"] == "spielt" and e["spiel"]:
            z.append(t(sprache, "tafel_spielt", entschaerfen(e["name"]),
                       entschaerfen(e["spiel"]), entschaerfen(e["system"]),
                       dauer(jetzt - e["seit"], sprache)))
        else:
            # "spielt" ohne Spiel: der Spieler zeigt nicht, WAS er spielt
            z.append(t(sprache, "tafel_da" if e["zustand"] == "spielt"
                       else "tafel_menue", entschaerfen(e["name"])))
    for art, kopf in (("spielzeit", "tafel_woche"),
                      ("erfolge", "tafel_erfolge")):
        z += ["", t(sprache, kopf)]
        z += liste_zeilen(daten.bestenliste(art, jetzt - WOCHE, 5), art,
                          sprache)
    z += ["", t(sprache, "tafel_stand", int(jetzt))]
    return "\n".join(z)[:2000]


def liste_zeilen(liste, art, sprache="de"):
    if not liste:
        return [t(sprache, "nichts")]
    if art == "spielzeit":
        return [t(sprache, "zeile_zeit", i + 1, entschaerfen(n),
                  dauer(w, sprache)) for i, (n, w, _a) in enumerate(liste)]
    return [t(sprache, "zeile_erfolge", i + 1, entschaerfen(n), w, a)
            for i, (n, w, a) in enumerate(liste)]


def bestenliste_text(daten, art, zeitraum, jetzt, sprache="de"):
    ab = jetzt - WOCHE if zeitraum == "woche" else 0.0
    kopf = t(sprache, "liste_spielzeit" if art == "spielzeit"
             else "liste_erfolge", t(sprache, zeitraum if zeitraum in
                                     ("woche", "gesamt") else "gesamt"))
    return "\n".join([kopf] + liste_zeilen(daten.bestenliste(art, ab), art,
                                           sprache))[:2000]


def spiel_text(daten, suche, sprache="de"):
    treffer = daten.spiel_suche(suche)
    z = [t(sprache, "spiel_titel", entschaerfen(saeubern(suche)))]
    if not treffer:
        z.append(t(sprache, "nichts"))
    for i, (n, s, sp) in enumerate(treffer):
        z.append(t(sprache, "spiel_zeile", i + 1, entschaerfen(n),
                   dauer(s, sprache), entschaerfen(sp)))
    return "\n".join(z)[:2000]


# ------------------------------------------------------------------ Api
class Api(object):
    """Was Dragend schicken und holen darf. anfrage() bekommt die
    Kopfzeilen mit kleinen Namen und den Koerper als Bytes und liefert
    (Status, dict). Discord-Meldungen landen in self.ausgang (Text),
    der Discord-Teil schickt sie ab."""

    def __init__(self, daten, sprache="de", uhr=time.time, ausgang=None,
                 protokoll=None):
        self.daten = daten
        self.sprache = sprache
        self.uhr = uhr
        self.ausgang = ausgang or queue.Queue(maxsize=AUSGANG_MAX)
        self.je_schluessel = Ratenbremse(ANFRAGEN_JE_MINUTE)
        self.fehlversuche = Ratenbremse(FEHLVERSUCHE_JE_MINUTE)
        # Build 404: Zeilen fuers Bot-Fenster. NUTZER: "neuer bot macht
        # nichts ich kann keine testnachricht schicken ... im discord
        # kommt nichts an" - das Fenster zeigte nicht, ob Dragend ueberhaupt
        # ankommt. Jetzt steht dort jede Verbindung und jede Abweisung
        # (je Adresse hoechstens einmal je Minute).
        self.protokoll = protokoll or (lambda text: None)
        self._hallo_zuletzt = {}
        self._abgewiesen_zuletzt = {}
        # Build 405: Bremsen fuer das, was Menschen schreiben
        self._nachricht_abstand = Ratenbremse(1, NACHRICHT_ABSTAND)
        self._nachricht_minute = Ratenbremse(NACHRICHTEN_JE_MINUTE)
        self._post_minute = Ratenbremse(POST_JE_MINUTE)

    def anfrage(self, methode, pfad, kopf, koerper, ip):
        jetzt = self.uhr()
        pfad = (pfad or "").split("?", 1)[0]
        wege = {("GET", "/api/tafel"): self._tafel,
                ("POST", "/api/hallo"): self._hallo,
                ("POST", "/api/status"): self._status,
                ("POST", "/api/ereignis"): self._ereignis,
                # Build 405: Town-Fenster und Freundesnachrichten
                ("GET", "/api/verlauf"): self._verlauf,
                ("POST", "/api/nachricht"): self._nachricht,
                ("POST", "/api/einstellung"): self._einstellung,
                ("GET", "/api/spieler"): self._spieler,
                ("GET", "/api/post"): self._post,
                ("POST", "/api/post_senden"): self._post_senden,
                ("POST", "/api/post_gelesen"): self._post_gelesen,
                ("POST", "/api/post_loeschen"): self._post_loeschen,
                ("POST", "/api/blockieren"): self._blockieren}
        weg = wege.get((methode, pfad))
        if weg is None:
            return 404, {"fehler": "unbekannt"}
        if self.fehlversuche.gesperrt(ip, jetzt):
            return 429, {"fehler": "zu viele Fehlversuche"}
        sp = self.daten.spieler(kopf.get(KOPF, ""))
        if sp is None:
            self.fehlversuche.zaehlen(ip, jetzt)
            alt = self._abgewiesen_zuletzt.get(ip)
            if alt is None or jetzt - alt >= ABGEWIESEN_PAUSE:
                self._abgewiesen_zuletzt[ip] = jetzt
                self.protokoll("Abgewiesen: Schluessel ungueltig (von %s) - "
                               "in Discord /anmelden, neuen Schluessel "
                               "eintragen." % ip)
            return 401, {"fehler": "Schluessel ungueltig"}
        if not self.je_schluessel.zaehlen(sp[0], jetzt):
            return 429, {"fehler": "zu viele Anfragen"}
        daten = {}
        if methode == "POST":
            if len(koerper or b"") > MAX_KOERPER:
                return 413, {"fehler": "zu gross"}
            try:
                daten = json.loads((koerper or b"{}").decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                return 400, {"fehler": "kein JSON"}
            if not isinstance(daten, dict):
                return 400, {"fehler": "kein Objekt"}
        try:
            if weg == self._hallo:
                return weg(sp, daten, jetzt, ip)
            return weg(sp, daten, jetzt)
        except ValueError as e:
            return 400, {"fehler": str(e)}

    def _hallo(self, sp, _d, jetzt, ip="?"):
        """Die Testnachricht aus Dragend: Antwort mit dem Namen UND
        (Build 404) eine Zeile im Town-Kanal - sonst sah man in Discord
        nichts und hielt den Test fuer gescheitert. Je Spieler hoechstens
        alle HALLO_PAUSE Sekunden."""
        self.protokoll("Verbunden: %s (von %s)" % (sp[1], ip))
        alt = self._hallo_zuletzt.get(sp[0])
        if alt is None or jetzt - alt >= HALLO_PAUSE:
            self._hallo_zuletzt[sp[0]] = jetzt
            try:
                self.ausgang.put_nowait(t(self.sprache, "hallo",
                                          entschaerfen(sp[1])))
            except queue.Full:
                pass
        return 200, {"ok": True, "name": sp[1], "version": VERSION}

    def _status(self, sp, d, jetzt):
        zustand = d.get("zustand")
        if zustand not in ZUSTAENDE:
            raise ValueError("zustand")
        spiel = saeubern(d.get("spiel")) if zustand == "spielt" else ""
        system = saeubern(d.get("system")) if zustand == "spielt" else ""
        self.daten.status(sp[0], zustand, spiel, system,
                          d.get("tafel") is True, jetzt)
        return 200, {"ok": True}

    def _ereignis(self, sp, d, jetzt):
        art = d.get("art")
        if art not in ARTEN:
            raise ValueError("art")
        spiel, system = saeubern(d.get("spiel")), saeubern(d.get("system"))
        if not spiel:
            raise ValueError("spiel")
        name = entschaerfen(sp[1])
        if art == "gespielt":
            sek = d.get("sekunden")
            if not isinstance(sek, int) or isinstance(sek, bool) \
                    or not 0 < sek <= SEKUNDEN_MAX:
                raise ValueError("sekunden")
            self.daten.ereignis(sp[0], art, jetzt, spiel, system,
                                sekunden=sek)
            return 200, {"ok": True}
        if art == "erfolg":
            titel = saeubern(d.get("titel"))
            punkte = d.get("punkte", 0)
            if not titel or not isinstance(punkte, int) \
                    or isinstance(punkte, bool) \
                    or not 0 <= punkte <= PUNKTE_MAX:
                raise ValueError("erfolg")
            self.daten.ereignis(sp[0], art, jetzt, spiel, system, titel,
                                punkte=punkte)
            text = t(self.sprache, "erfolg", name, entschaerfen(titel),
                     punkte, entschaerfen(spiel))
            # Build 405: auch ins Town-Fenster (ohne Discord-Formatierung)
            self.daten.verlauf_dazu("erfolg", sp[1], "%s (+%d) - %s"
                                    % (titel, punkte, spiel), jetzt, sp[0])
        else:
            self.daten.ereignis(sp[0], art, jetzt, spiel, system)
            text = t(self.sprache, art, name, entschaerfen(spiel),
                     entschaerfen(system or "?"))
            self.daten.verlauf_dazu(art, sp[1], "%s (%s)"
                                    % (spiel, system or "?"), jetzt, sp[0])
        try:
            self.ausgang.put_nowait(text)
        except queue.Full:
            pass                      # lieber eine Meldung weniger
        return 200, {"ok": True}

    def _tafel(self, sp, _d, jetzt):
        return 200, {
            # Build 403: wie viele ANDERE gerade da sind - fuer "2 online"
            # auf der Hauptseite von Dragend (man selbst zaehlt nicht)
            "andere": len(self.daten.online(jetzt, ohne=sp[0])),
            # Build 405: ungelesene Freundesnachrichten ("Post: 1")
            "post_neu": self.daten.post_neu(sp[0]),
            "online": [{"name": e["name"], "zustand": e["zustand"],
                        "spiel": e["spiel"], "system": e["system"],
                        "sekunden": int(jetzt - e["seit"])}
                       for e in self.daten.online(jetzt)[:30]],
            "woche": [{"name": n, "sekunden": w} for n, w, _a in
                      self.daten.bestenliste("spielzeit", jetzt - WOCHE, 5)],
            "erfolge": [{"name": n, "punkte": w, "anzahl": a} for n, w, a in
                        self.daten.bestenliste("erfolge", jetzt - WOCHE, 5)],
        }

    # ---------------------------------------- Build 405: Town-Fenster
    def _verlauf(self, _sp, _d, _jetzt):
        return 200, {"eintraege": self.daten.verlauf()}

    def _text(self, d):
        text = saeubern(d.get("text"), TEXT_LAENGE)
        if not text:
            raise ValueError("text")
        return text

    def _nachricht(self, sp, d, jetzt):
        """Eine Nachricht in den Town-Kanal (und ins Town-Fenster)."""
        text = self._text(d)
        if not self._nachricht_abstand.zaehlen(sp[0], jetzt) \
                or not self._nachricht_minute.zaehlen(sp[0], jetzt):
            return 429, {"fehler": "zu schnell"}
        self.daten.verlauf_dazu("nachricht", sp[1], text, jetzt, sp[0])
        try:
            self.ausgang.put_nowait(t(self.sprache, "nachricht",
                                      entschaerfen(sp[1]),
                                      entschaerfen(text)))
        except queue.Full:
            pass
        self.protokoll("Nachricht von %s" % sp[1])
        return 200, {"ok": True}

    def discord_nachricht(self, name, text, jetzt=None):
        """Was jemand direkt in Discord in den Town-Kanal schreibt - fuer
        das Town-Fenster am MiSTer (vom Discord-Teil aufgerufen)."""
        text = saeubern(text, TEXT_LAENGE)
        if text:
            self.daten.verlauf_dazu("discord", name, text,
                                    self.uhr() if jetzt is None else jetzt)

    # ------------------------------------ Build 405: Freundesnachrichten
    def _einstellung(self, sp, d, _jetzt):
        post = d.get("post") is True
        dm = d.get("dm") is True
        self.daten.schalter_setzen(sp[0], post, dm)
        return 200, {"ok": True, "post": post, "dm": dm and post}

    def _spieler(self, sp, _d, jetzt):
        return 200, {"spieler": self.daten.freunde(sp[0], jetzt),
                     "post": self.daten.schalter(sp[0])[0]}

    def _post(self, sp, _d, jetzt):
        self.daten.post_aufraeumen(jetzt)
        return 200, {"nachrichten": self.daten.post_eingang(sp[0]),
                     "neu": self.daten.post_neu(sp[0])}

    @staticmethod
    def _ziel(d, schluessel):
        ziel = d.get(schluessel)
        if not isinstance(ziel, int) or isinstance(ziel, bool):
            raise ValueError(schluessel)
        return ziel

    def _post_senden(self, sp, d, jetzt):
        """Eine Freundesnachricht. Beide muessen Freundesnachrichten AN
        haben. Hat der Empfaenger den Absender blockiert, sieht der
        Absender trotzdem "ok" - er soll nicht erfahren, dass er
        blockiert ist (und es nicht mit neuen Namen versuchen)."""
        an = self._ziel(d, "an")
        text = self._text(d)
        if not self.daten.schalter(sp[0])[0]:
            return 403, {"fehler": "Freundesnachrichten sind aus"}
        if an == sp[0] or not self.daten.schalter(an)[0]:
            return 404, {"fehler": "unbekannt"}
        if not self._post_minute.zaehlen(sp[0], jetzt):
            return 429, {"fehler": "zu schnell"}
        if self.daten.blockiert(an, sp[0]):
            return 200, {"ok": True}
        self.daten.post_aufraeumen(jetzt)
        self.daten.post_dazu(sp[0], an, text, jetzt)
        if self.daten.schalter(an)[1]:
            did = self.daten.discord_id(an)
            if did:
                try:
                    self.ausgang.put_nowait(("dm", did, t(
                        self.sprache, "dm", entschaerfen(sp[1]),
                        entschaerfen(text))))
                except queue.Full:
                    pass
        return 200, {"ok": True}

    def _post_gelesen(self, sp, _d, jetzt):
        self.daten.post_gelesen(sp[0], jetzt)
        return 200, {"ok": True}

    def _post_loeschen(self, sp, d, _jetzt):
        if d.get("alle") is True:
            self.daten.post_loeschen(sp[0])
        else:
            self.daten.post_loeschen(sp[0], self._ziel(d, "id"))
        return 200, {"ok": True}

    def _blockieren(self, sp, d, _jetzt):
        wen = self._ziel(d, "id")
        if wen == sp[0] or self.daten.name_von(wen) is None:
            return 404, {"fehler": "unbekannt"}
        self.daten.blockieren(sp[0], wen, d.get("blockiert") is not False)
        return 200, {"ok": True}
