# -*- coding: utf-8 -*-
"""Dragend Town und der Netplay-Server (Build 424, Bot 2.0).

NUTZER: "kann man das mit einbauen in Dragend Town? Netplay-Server dort
mit erstellen? Dass es ueber unseren eigenen Server / Bot laeuft?" - und
nach der Einschaetzung: "ich werde wohl die Windows-Variante nehmen und
erstmal testen ... bitte bauen und fehlerfrei".

DER NETPLAY-SERVER BLEIBT SEIN EIGENES PROGRAMM (misternetplay,
netplay-server.exe / netplay-server-linux-*, GPL-3.0). Der Bot liest nur
mit: alle TAKT Sekunden GET /rooms?key=... (eine Zeile je Raum, durch
Tabulatoren getrennt: id, state, core, md5, host, game, join - siehe
server/relay.go, roomInfo.line()) und einmal GET /version (ohne Schluessel).
Daraus werden:

  - eine Meldung im Town-Kanal, wenn ein Raum aufgeht ("wartet") und wenn
    jemand beitritt ("spielt"),
  - ein Eintrag im Verlauf (Town-Fenster und Ticker am MiSTer: art
    "netplay", wie die Meldung "sucht Mitspieler" aus Dragend),
  - ein Abschnitt "Netplay" auf der Tafel und der Befehl /netplay.

WAS DER BOT NIE ANFASST: die Spiele des Servers (/roms, /rom) - Dragend
und Town verteilen keine Spiele. Und er schreibt nichts in den
Netplay-Server oder dessen Dateien; netplay-server.ini wird nur gelesen
(port= und key=).

WO DER SCHLUESSEL HERKOMMT: netplay-server.ini neben dem Bot (der
einfachste Weg unter Windows: Dragend-Town-Bot.exe in den Ordner "Server"
des Netplay-Pakets legen), in einem Unterordner "Server" oder
"netplay-server", oder der Pfad steht in town_bot.json ("netplay_ini").
Wer den Netplay-Server auf einem anderen Rechner hat, traegt
"netplay_adresse" und "netplay_schluessel" in town_bot.json ein. Der
Schluessel ist ein Geheimnis: er wird nie ausgegeben.
"""
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

PORT = 7845
ZEITLIMIT = 4.0
MAX_ANTWORT = 256 * 1024
MAX_RAEUME = 100
# Nach einem falschen Schluessel (403) oder einer Sperre (429) wird erst
# nach dieser Pause wieder gefragt - der Netplay-Server sperrt eine
# Adresse nach zehn falschen Schluesseln fuer zehn Minuten.
PAUSE_NACH_ABWEISUNG = 600.0
# Je Gastgeber hoechstens so viele Meldungen in 10 Minuten (wer einen Raum
# oft neu oeffnet, soll den Kanal nicht fluten).
MELDUNGEN_JE_HOST = 3
MELDUNG_FENSTER = 600.0

INI_NAME = "netplay-server.ini"
UNTERORDNER = ("", "Server", "server", "netplay-server")
# install-linux.sh des Netplay-Servers legt ihn hierhin (Linux/Pi)
LINUX_ORDNER = "/opt/netplay-server"

# core (wie der Server ihn nennt) -> Anzeigename
SYSTEME = {"NES": "NES", "SNES": "SNES", "GB2P": "Game Boy 2P",
           "GBA": "GBA", "NEOGEO": "Neo Geo", "AO486": "PC (DOS)"}

_STEUER = re.compile(r"[\x00-\x1f\x7f]")


def system_name(core):
    c = str(core or "").strip()
    return SYSTEME.get(c.upper(), c[:16] or "?")


# ----------------------------------------------------------------------
# netplay-server.ini
# ----------------------------------------------------------------------
def ini_finden(ordner, eigener_pfad=None):
    """Der Pfad zu netplay-server.ini - oder None. eigener_pfad (aus
    town_bot.json) geht vor; sonst neben dem Bot und in den ueblichen
    Unterordnern."""
    if eigener_pfad:
        p = os.path.expanduser(str(eigener_pfad))
        if os.path.isdir(p):
            p = os.path.join(p, INI_NAME)
        return p if os.path.isfile(p) else None
    orte = [os.path.join(ordner, u, INI_NAME) if u else
            os.path.join(ordner, INI_NAME) for u in UNTERORDNER]
    if os.name == "posix":
        orte.append(os.path.join(LINUX_ORDNER, INI_NAME))
    for p in orte:
        if os.path.isfile(p):
            return p
    return None


def ini_lesen(pfad):
    """(port, schluessel) aus netplay-server.ini. Ab dem ersten ';' oder '#'
    ist der Rest der Zeile Kommentar - genau wie der Netplay-Server selbst
    liest (server/main.go: strings.IndexAny(line, ";#"); Build 425). Fehlt etwas: Port 7845, Schluessel "". None, wenn die
    Datei nicht lesbar ist (unter Linux gehoert sie dem Dienst "netplay"
    und ist nur fuer ihn lesbar)."""
    port, schluessel = PORT, ""
    try:
        # utf-8-sig: der Windows-Editor schreibt gern ein BOM davor
        with open(pfad, encoding="utf-8-sig", errors="replace") as f:
            zeilen = f.read().splitlines()
    except OSError:
        return None
    for z in zeilen:
        z = re.split(r"[;#]", z, 1)[0].strip()
        if not z or z[0] == "[" or "=" not in z:
            continue
        name, wert = z.split("=", 1)
        wert = wert.strip()
        name = name.strip().lower()
        if name == "port":
            try:
                p = int(wert)
                if 0 < p < 65536:
                    port = p
            except ValueError:
                pass
        elif name == "key":
            schluessel = wert
    return port, schluessel


def adresse_saeubern(adresse):
    """http://host:port ohne Pfad - oder "" wenn ungueltig."""
    a = str(adresse or "").strip().rstrip("/")
    if not a:
        return ""
    if "://" not in a:
        a = "http://" + a
    try:
        u = urllib.parse.urlsplit(a)
    except ValueError:
        return ""
    if u.scheme not in ("http", "https") or not u.hostname \
            or u.path not in ("", "/") or u.query or u.fragment:
        return ""
    try:
        port = u.port
    except ValueError:
        return ""
    host = u.hostname
    if ":" in host:
        host = "[%s]" % host
    return "%s://%s:%d" % (u.scheme, host, port or PORT)


def einstellungen(cfg, ordner):
    """(adresse, schluessel, quelle) aus town_bot.json und
    netplay-server.ini - oder (None, None, Grund), wenn nichts da ist.
    quelle ist fuer die Ausgabe gedacht und enthaelt nie den Schluessel."""
    cfg = cfg if isinstance(cfg, dict) else {}
    if cfg.get("netplay_melden") is False:
        return None, None, "aus"
    adresse = adresse_saeubern(cfg.get("netplay_adresse"))
    schluessel = str(cfg.get("netplay_schluessel") or "").strip()
    if cfg.get("netplay_adresse") and not adresse:
        return None, None, "adresse_ungueltig"
    if adresse and schluessel:
        return adresse, schluessel, "town_bot.json"
    ini = ini_finden(ordner, cfg.get("netplay_ini"))
    if ini is None:
        return None, None, "keine_ini"
    gelesen = ini_lesen(ini)
    if gelesen is None:
        if schluessel:
            return adresse or "http://127.0.0.1:%d" % PORT, schluessel, \
                "town_bot.json"
        return None, None, "ini_gesperrt"
    port, ini_schl = gelesen
    schluessel = schluessel or ini_schl
    if not schluessel:
        return None, None, "kein_schluessel"
    return adresse or "http://127.0.0.1:%d" % port, schluessel, ini


# ----------------------------------------------------------------------
# Abfragen
# ----------------------------------------------------------------------
class Abweisung(Exception):
    """Der Netplay-Server lehnt ab (403 falscher Schluessel, 429 Sperre)."""

    def __init__(self, status):
        Exception.__init__(self, status)
        self.status = status


def _holen(url, zeitlimit, oeffnen):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Dragend-Town-Bot"})
    try:
        with oeffnen(req, timeout=zeitlimit) as r:
            return r.read(MAX_ANTWORT + 1)[:MAX_ANTWORT]
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            raise Abweisung(e.code)
        raise


def version(adresse, zeitlimit=ZEITLIMIT, oeffnen=None):
    """'netplay-server v0.8 release' - oder None."""
    oeffnen = oeffnen or urllib.request.urlopen
    try:
        roh = _holen(adresse + "/version", zeitlimit, oeffnen)
    except (Abweisung, urllib.error.URLError, OSError, ValueError):
        return None
    text = _STEUER.sub(" ", roh.decode("utf-8", "replace")).strip()
    return text[:80] or None


def zeilen_lesen(text):
    """Die Antwort von /rooms -> [dict(id, zustand, core, system, host,
    spiel, mit)]. Unbrauchbare Zeilen fallen weg."""
    raus = []
    for z in str(text or "").splitlines():
        f = z.split("\t")
        if len(f) < 7:
            continue
        rid, zustand, core, _md5, host, spiel, mit = (x.strip()
                                                      for x in f[:7])
        if not re.fullmatch(r"[0-9A-Fa-f]{4,64}", rid) \
                or zustand not in ("waiting", "playing"):
            continue
        raus.append({
            "id": rid.lower(), "zustand": zustand,
            "core": _STEUER.sub("", core)[:16],
            "system": system_name(core),
            "host": _STEUER.sub("", host)[:32] or "?",
            "spiel": _STEUER.sub("", spiel)[:80] or "?",
            "mit": _STEUER.sub("", mit)[:120]})
        if len(raus) >= MAX_RAEUME:
            break
    return raus


def raeume(adresse, schluessel, zeitlimit=ZEITLIMIT, oeffnen=None):
    """Die offenen Raeume. Wirft Abweisung bei 403/429, OSError/URLError
    bei Netzfehlern."""
    oeffnen = oeffnen or urllib.request.urlopen
    url = "%s/rooms?%s" % (adresse, urllib.parse.urlencode(
        {"key": schluessel}))
    roh = _holen(url, zeitlimit, oeffnen)
    return zeilen_lesen(roh.decode("utf-8", "replace"))


def spiel_ohne_endung(spiel):
    """'Super Mario Bros.nes' -> 'Super Mario Bros' (wie im MiSTer-Menue);
    Game Boy behaelt seine Endung nicht - fuer Menschen reicht der Name."""
    s = str(spiel or "")
    stamm, endung = os.path.splitext(s)
    if endung and 1 < len(endung) <= 5 and stamm:
        return stamm
    return s


# ----------------------------------------------------------------------
# Was sich geaendert hat
# ----------------------------------------------------------------------
class Beobachter(object):
    """Vergleicht die Raumliste mit der vorigen. Die erste Liste nach dem
    Start meldet nichts (die Raeume waren schon da). Liefert Ereignisse
    ("wartet"|"spielt", raum)."""

    def __init__(self, uhr=time.time):
        self.uhr = uhr
        self.vorher = None
        self._meldungen = {}

    def _darf(self, host):
        jetzt = self.uhr()
        liste = [z for z in self._meldungen.get(host, ())
                 if z > jetzt - MELDUNG_FENSTER]
        if len(liste) >= MELDUNGEN_JE_HOST:
            self._meldungen[host] = liste
            return False
        liste.append(jetzt)
        self._meldungen[host] = liste
        if len(self._meldungen) > 500:
            for k in list(self._meldungen)[:250]:
                del self._meldungen[k]
        return True

    def ereignisse(self, liste):
        jetzt = {r["id"]: r for r in liste}
        if self.vorher is None:
            self.vorher = jetzt
            return []
        raus = []
        for rid, r in jetzt.items():
            alt = self.vorher.get(rid)
            if alt is None and r["zustand"] == "waiting":
                art = "wartet"
            elif r["zustand"] == "playing" and (
                    alt is None or alt["zustand"] != "playing"):
                art = "spielt"
            else:
                continue
            if self._darf(r["host"]):
                raus.append((art, r))
        self.vorher = jetzt
        return raus


TEXTE = {
    "de": {
        "wartet": "🕹️ **%s** hat einen Netplay-Raum geöffnet: %s (%s) – "
                  "beitreten am MiSTer: Netplay → Join",
        "spielt": "🤝 **%s** und **%s** spielen %s (%s) im Netplay",
        "titel": "🕹️ **Netplay**",
        "leer": "_Gerade kein Raum offen._",
        "zeile_wartet": "⏳ **%s** wartet – %s (%s)",
        "zeile_spielt": "🤝 **%s** mit %s – %s (%s)",
        "aus": "_Der Netplay-Server ist nicht erreichbar._",
        "nicht_da": "Kein Netplay-Server eingerichtet.",
    },
    "en": {
        "wartet": "🕹️ **%s** opened a netplay room: %s (%s) – join on the "
                  "MiSTer: Netplay → Join",
        "spielt": "🤝 **%s** and **%s** play %s (%s) in netplay",
        "titel": "🕹️ **Netplay**",
        "leer": "_No room open right now._",
        "zeile_wartet": "⏳ **%s** is waiting – %s (%s)",
        "zeile_spielt": "🤝 **%s** with %s – %s (%s)",
        "aus": "_The netplay server cannot be reached._",
        "nicht_da": "No netplay server set up.",
    },
}


def t(sprache, schluessel, *werte):
    d = TEXTE.get(sprache) or TEXTE["de"]
    text = d.get(schluessel) or TEXTE["de"][schluessel]
    return text % werte if werte else text


def meldung(art, r, sprache="de", entschaerfen=lambda x: x):
    """Der Text fuer den Town-Kanal."""
    spiel = entschaerfen(spiel_ohne_endung(r["spiel"]))
    if art == "spielt":
        return t(sprache, "spielt", entschaerfen(r["host"]),
                 entschaerfen(r["mit"] or "?"), spiel,
                 entschaerfen(r["system"]))
    return t(sprache, "wartet", entschaerfen(r["host"]), spiel,
             entschaerfen(r["system"]))


def liste_zeilen(liste, sprache="de", entschaerfen=lambda x: x, n=10):
    """Die Zeilen fuer Tafel und /netplay (ohne Titel)."""
    if liste is None:
        return [t(sprache, "aus")]
    if not liste:
        return [t(sprache, "leer")]
    z = []
    for r in liste[:n]:
        spiel = entschaerfen(spiel_ohne_endung(r["spiel"]))
        if r["zustand"] == "playing":
            z.append(t(sprache, "zeile_spielt", entschaerfen(r["host"]),
                       entschaerfen(r["mit"] or "?"), spiel,
                       entschaerfen(r["system"])))
        else:
            z.append(t(sprache, "zeile_wartet", entschaerfen(r["host"]),
                       spiel, entschaerfen(r["system"])))
    return z


class Anbindung(object):
    """Alles, was der Bot im Takt braucht: fragen, merken, melden.
    abfragen() ist blockierend (im Bot: run_in_executor)."""

    def __init__(self, adresse, schluessel, uhr=time.time, oeffnen=None,
                 protokoll=None):
        self.adresse = adresse
        self.schluessel = schluessel
        self.uhr = uhr
        self.oeffnen = oeffnen
        self.protokoll = protokoll or (lambda text: None)
        self.beobachter = Beobachter(uhr)
        self.liste = None             # None = (noch) nicht erreichbar
        self.version = None
        self._pause_bis = 0.0
        self._version_naechst = 0.0
        self._fehler_gemeldet = False

    def abfragen(self):
        """Fragt einmal; liefert die neuen Ereignisse."""
        jetzt = self.uhr()
        if jetzt < self._pause_bis:
            return []
        if self.version is None and jetzt >= self._version_naechst:
            # nur ab und zu - antwortet der Server nicht, soll nicht jede
            # Runde zweimal warten
            self._version_naechst = jetzt + PAUSE_NACH_ABWEISUNG
            self.version = version(self.adresse, oeffnen=self.oeffnen)
        try:
            liste = raeume(self.adresse, self.schluessel,
                           oeffnen=self.oeffnen)
        except Abweisung as e:
            self.liste = None
            self._pause_bis = jetzt + PAUSE_NACH_ABWEISUNG
            self.protokoll(
                "Netplay-Server lehnt ab (%d): der Schluessel in "
                "netplay-server.ini bzw. town_bot.json passt nicht - "
                "neuer Versuch in 10 Minuten." % e.status)
            return []
        except (urllib.error.URLError, OSError, ValueError) as e:
            self.liste = None
            if not self._fehler_gemeldet:
                self._fehler_gemeldet = True
                self.protokoll("Netplay-Server nicht erreichbar (%s) - "
                               "laeuft netplay-server?" % type(e).__name__)
            return []
        if self._fehler_gemeldet:
            self._fehler_gemeldet = False
            self.protokoll("Netplay-Server wieder erreichbar.")
        self.liste = liste
        return self.beobachter.ereignisse(liste)


# ----------------------------------------------------------------------
# Build 426 (Bot 2.1): der Netplay-Zugang fuer angemeldete Mitspieler
# ----------------------------------------------------------------------
# NUTZER: "koennen wir das noch einfacher zum Einrichten machen? Key schon
# hinterlegt? Adresse auch?" - nicht im oeffentlichen Repo, sondern vom
# eigenen Town-Bot: Dragend holt Adresse und Schluessel mit seinem
# Town-Schluessel ab (POST /api/netplay_zugang, town_kern.Api).
#
# Die Adresse fuer DRAUSSEN kennt der Bot nicht von selbst (den Server
# fragt er ueber localhost) - sie steht in town_bot.json als
# "netplay_adresse_extern" (Discord: /netplay-adresse). Den Schluessel liest
# er bei JEDER Anfrage frisch aus netplay-server.ini: wird er dort
# geaendert, bekommen alle beim naechsten Einrichten den neuen.
_HOST = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
                   r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*$")


def adresse_extern_saeubern(text):
    """'host[:port]' (auch mit http:// oder / am Ende) -> 'host:port' wie
    in netplay.ini - oder "" wenn ungueltig."""
    a = re.sub(r"^[a-zA-Z]+://", "", str(text or "").strip()).rstrip("/")
    if not a or len(a) > 260:
        return ""
    host, _, port = a.rpartition(":") if ":" in a else (a, "", "")
    if port:
        if not port.isdigit() or not 0 < int(port) < 65536:
            return ""
        port = int(port)
    else:
        port = PORT
    if not host or not _HOST.match(host):
        return ""
    return "%s:%d" % (host.lower(), port)


class Zugang(object):
    """Was der Bot einem angemeldeten Mitspieler als Netplay-Zugang gibt.
    cfg_laden: () -> town_bot.json als dict (frisch, /netplay-adresse kann
    sie aendern). anbindung: die Anbindung des Takts - bekommt einen
    geaenderten Schluessel gleich mit."""

    def __init__(self, cfg_laden, ordner, anbindung=None):
        self.cfg_laden = cfg_laden
        self.ordner = ordner
        self.anbindung = anbindung

    def adresse_extern(self):
        try:
            cfg = self.cfg_laden() or {}
        except Exception:                                # noqa: BLE001
            cfg = {}
        return adresse_extern_saeubern(cfg.get("netplay_adresse_extern"))

    def holen(self):
        """(adresse_extern, schluessel) - oder (None, Grund): keine_adresse,
        keine_ini, ini_gesperrt, kein_schluessel, adresse_ungueltig."""
        try:
            cfg = dict(self.cfg_laden() or {})
        except Exception:                                # noqa: BLE001
            cfg = {}
        extern = adresse_extern_saeubern(cfg.get("netplay_adresse_extern"))
        if not extern:
            return None, "keine_adresse"
        # "netplay_melden": false schaltet nur die Meldungen ab, nicht das
        # Weitergeben an Mitspieler
        cfg.pop("netplay_melden", None)
        _adr, schluessel, grund = einstellungen(cfg, self.ordner)
        if not schluessel:
            return None, grund
        if self.anbindung is not None \
                and self.anbindung.schluessel != schluessel:
            self.anbindung.schluessel = schluessel
            self.anbindung._pause_bis = 0.0
        return extern, schluessel
