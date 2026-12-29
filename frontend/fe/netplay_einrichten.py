# -*- coding: utf-8 -*-
"""Netplay auf dem MiSTer einrichten - in einem Rutsch (Build 425).

NUTZER: "eine Anleitung fuer die Benutzer vom Dragend ... so dass auch Laien
das hinbekommen! Koennen wir ein Script mit reinnehmen, so dass man
eventuell nur das Script starten muss und die Netplay-Sachen installieren
sich dann darueber, wenn jemand es einfach haben will?"

GESTARTET WIRD ES UEBER Scripts -> Frontend_Netplay_Einrichten (im
MiSTer-Menue oder in Dragend unter System -> Scripts). Es braucht eine
Tastatur am MiSTer: gefragt werden die Adresse des Netplay-Servers, der
Schluessel und der eigene Name.

WAS ES TUT - genau das, was README.txt von misternetplay v0.8 von Hand
verlangt:
  1. Den Inhalt des Ordners "SD card" aus mister-netplay-v0.8.zip auf die
     Karte - aus einer ZIP, die schon auf der Karte liegt, oder geladen von
     den GitHub-Releases des Projekts. JEDE Datei wird vor dem Schreiben
     gegen die hier fest hinterlegte Groesse und SHA-256 geprueft (DATEIEN);
     passt eine nicht, wird nichts geschrieben. Nur diese Dateien, nie
     etwas anderes aus der ZIP. Geschrieben wird ganz oder gar nicht
     (fe/atomar).
  2. In /media/fat/netplay.ini die Zeilen server=, key= und name= - alles
     andere bleibt Byte fuer Byte. Fehlt die Datei, ist netplay.ini.example
     aus dem Paket die Vorlage (wie netplay_on.sh es auch macht).
  3. Auf Wunsch Scripts -> netplay_on (das Original von misternetplay:
     schaltet auf das Netplay-Hauptprogramm um und startet neu).

WAS ES NIE TUT: den Schluessel ausgeben oder ins Protokoll schreiben; die
Spiele des Servers laden; MiSTer, MiSTer.ini oder andere Cores anfassen.
Die Server-Adresse steht nicht im Programm - sie kommt vom Betreiber des
Servers (seine Anleitung).
"""
import hashlib
import io
import os
import re
import shutil
import sys
import zipfile

import fe.atomar as ATOMAR

VERSION = "v0.8"
ZIP_NAME = "mister-netplay-v0.8.zip"
URL = ("https://github.com/vivitheblackmage/misternetplay/releases/download/"
       "v0.8/" + ZIP_NAME)
WURZEL = "/media/fat"
PORT = 7845
INI = "netplay.ini"
BEISPIEL = "netplay.ini.example"
NETPLAY_ON = "Scripts/netplay_on.sh"
NAME_MAX = 12            # misternetplay: hoechstens 12 Zeichen in der Liste
SCHLUESSEL_MAX = 128
RESERVE = 8 * 1024 * 1024
SPRACHDATEI = "/media/fat/frontend/language"

# Der Inhalt von "SD card" aus mister-netplay-v0.8.zip: Pfad -> (Bytes,
# SHA-256). Nur diese Dateien werden geschrieben, und nur, wenn sie genau so
# sind.
DATEIEN = {
    'MiSTer_online': (2207112,
        "6dc1c257c70fd774d6114192f235772ad925a7775b9f46a5d74108d27638d1b8"),
    'README-netplay.txt': (10170,
        "de9e0ad55b1ca2a5fb09df0d8ab0b7baae1151379281729f50cd2228700e4c1e"),
    'downloader_misternetplay.ini': (207,
        "86302b1dc384e6e345057daa029a01ea4a75a163421ad31e4dec322d19a14331"),
    'md5sums.txt': (1322,
        "2437c9fb8b7bcec2ee1fcf423d5467724ba97f65f5d1ed573890a212c4529a57"),
    'netplay.ini.example': (1076,
        "0b3b08de1e53d81c0dc9740107bcbc44284925863d14a523e44066a42b594fbe"),
    'Scripts/ao486_netplay_install.sh': (13697,
        "dfea5060e51e9d5e2f5ce1b423bf6ac276e0c7c062cb3f165599ee357d5e04b2"),
    'Scripts/ao486_netplay_uninstall.sh': (362,
        "b20719a7807f73c5a73c09c34cdce0c83caf8973ffd02907986b2352ecbda087"),
    'Scripts/netplay_off.sh': (1033,
        "4de3f23c065939e282cc702cd015eca4184a541f54e2a065b6a4cd2ae4026b06"),
    'Scripts/netplay_on.sh': (3915,
        "fb635c14514c8f9ce1fbe87563ffa302db870c16f4a138de2e93fe1ea8289bbf"),
    'Scripts/.config/netplay/normal_main.py': (4234,
        "e36d45b35a09fb433b98f2ed8edeffe7d6fe9a1b7c2cf9fe326767db71375910"),
    '_Arcade/Bubble Bobble (US, Ver 5.1) [netplay].mra': (4884,
        "5a93c65bf08c4bd88b22d13ac7c4d2d744feba7b0ee17d99b72c78605d26e5ce"),
    '_Arcade/cores/jtbubl-netplay_20261109.rbf': (3770232,
        "cda3e47c87665c2bb0664ebccceb3145f05d05fb65e68193df34b79538793a04"),
    '_Netplay/_Cores/GAMEBOY2P_netplay_20261108.rbf': (4075800,
        "bf2e19d232b48ac92ccc2b7fed4bd2adda0bd7dbbb48a054d65129f27063c10b"),
    '_Netplay/_Cores/GBA_netplay_20261112.rbf': (4269772,
        "1d3e8cc1b49a765b5aa3b6ec290e791e97236d6f4b09a067e7a4be44f6d80903"),
    '_Netplay/_Cores/NES_netplay_20261121.rbf': (3357668,
        "2928dbcb1a9d7c1e07f4c282ee0113c9a91b76bb792a2be1d57796f796892fec"),
    '_Netplay/_Cores/NeoGeo_netplay_20261115.rbf': (3739616,
        "da51c36c4aa1426b2cddd44b672ee33ef298bc754c597194e3eb9fbc5d50435e"),
    '_Netplay/_Cores/SNES_netplay_20261122.rbf': (4475244,
        "6d2887344d051a74483aae8cc4936b0f03a39f2eb98da8d26c1753412c6dcddd"),
    '_Netplay/_Cores/ao486_netplay_20261117.rbf': (4338736,
        "2e2b4bb8aa467df2ad71e7ccb48b1532f3d749130b27f35b5a59a9a558a55b86"),
    'games/AO486/NETPLAY.IMG': (1474560,
        "b71d57fac383e74850b06f971febdd602479185e668d2be569698806bca36cfb"),
    'games/NES/NetPong/NetPong.nes': (24592,
        "07e8962d277dd1f9bbc7d87959c5e69bfb318b7c5dd03a76b9510d935120311f"),
}

AUSFUEHRBAR = ("MiSTer_online",)


class PaketFehler(Exception):
    """Das Paket fehlt oder passt nicht - Text fuer den Nutzer."""


# ----------------------------------------------------------------------
# Texte
# ----------------------------------------------------------------------
TEXTE = {
    "de": {
        "titel": "NETPLAY EINRICHTEN (misternetplay %s)",
        "erklaerung": "Du brauchst die Adresse, den Schluessel und deinen "
                      "Namen - die Adresse und den Schluessel bekommst du "
                      "von dem, der den Netplay-Server betreibt. Leere "
                      "Eingabe = abbrechen.",
        "keine_karte": "%s fehlt - laeuft das auf einem MiSTer?",
        "schon_da": "Netplay ist schon auf der Karte.",
        "wahl": "1 = nur Adresse/Schluessel/Name aendern, 2 = Netplay neu "
                "aufspielen [1]: ",
        "adresse": "Adresse des Netplay-Servers (z. B. name.myfritz.net:7845): ",
        "adresse_falsch": "  Das ist keine Adresse - nur Buchstaben, Ziffern, "
                          "Punkte und Bindestriche, dahinter :Port.",
        "frage_server": "  Frage den Server ...",
        "server_ok": "  Server antwortet: %s",
        "server_still": "  Der Server antwortet nicht (aus, falsche Adresse "
                        "oder kein Internet).",
        "trotzdem": "  Trotzdem weiter? (j/N): ",
        "schluessel": "Schluessel (key) - Gross-/Kleinschreibung beachten: ",
        "schluessel_falsch": "  Der Schluessel darf keine Leerzeichen und "
                             "kein ; # = enthalten (hoechstens %d Zeichen).",
        "name": "Dein Name in der Raumliste (hoechstens %d Zeichen)%s: ",
        "name_vorschlag": " [%s]",
        "name_falsch": "  Hoechstens %d Zeichen, nur einfache Buchstaben und "
                       "Ziffern (keine Umlaute, kein ; # =).",
        "abbruch": "Abgebrochen - nichts geaendert.",
        "lokal": "Nehme %s von der Karte ...",
        "lade": "Lade misternetplay %s von GitHub (gut 30 MB) ...",
        "lade_fehler": "Laden ging nicht: %s",
        "lade_hilfe": "Ohne Internet: %s von github.com/vivitheblackmage/"
                      "misternetplay (Releases) nach %s kopieren und dieses "
                      "Script noch einmal starten.",
        "paket_fehlt": "In der ZIP fehlt %s - ist es wirklich %s?",
        "paket_falsch": "%s passt nicht zu misternetplay %s (Pruefsumme) - "
                        "nichts geschrieben.",
        "paket_kaputt": "Die ZIP ist kaputt: %s",
        "platz": "Zu wenig Platz auf der Karte: %d MB frei, %d MB noetig.",
        "kopiere": "Schreibe %d Dateien auf die Karte ...",
        "kopiert": "  %d neu, %d waren schon aktuell.",
        "ini": "Trage Adresse, Schluessel und Name in %s ein ...",
        "schreibfehler": "Schreiben ging nicht: %s",
        "fertig": "FERTIG. Adresse, Schluessel und Name stehen in netplay.ini.",
        "jetzt_an": "Jetzt Netplay einschalten (netplay_on, der MiSTer startet "
                    "neu)? (J/n): ",
        "spaeter": "Spaeter einschalten: Scripts -> netplay_on.",
        "netplay_on": "Starte netplay_on ...",
        "town_frage": "Adresse und Schluessel von der Town holen? (J/n): ",
        "town_holt": "  Frage den Town-Bot ...",
        "town_ok": "  Von der Town: Server %s (der Schluessel kommt mit).",
        "town_nicht": "  Von der Town geht es gerade nicht: %s",
        "town_von_hand": "  Dann von Hand:",
        "grund_kein_bot": "Town ist nicht mit dem Town-Bot eingerichtet.",
        "grund_nicht_erreichbar": "der Town-Bot ist nicht erreichbar.",
        "grund_bot_zu_alt": "der Town-Bot ist zu alt (ab 2.1).",
        "grund_schluessel": "der Town-Schluessel gilt nicht mehr (Discord: /anmelden).",
        "grund_gesperrt": "zu viele Anfragen - in ein paar Minuten noch einmal.",
        "grund_nicht_erlaubt": "der Betreiber der Town muss dich erst fuer Netplay freigeben - schreib ihm kurz.",
        "grund_ausgesperrt": "der Betreiber der Town hat diesen Zugang gesperrt.",
        "grund_kein_netplay": "beim Town-Bot ist kein Netplay-Server eingerichtet.",
        "grund_unsicher": "die Verbindung zur Town ist nicht verschluesselt - der Betreiber muss Tailscale Funnel (https) nutzen.",
        "grund_keine_adresse": "der Betreiber hat noch keine Netplay-Adresse hinterlegt (Discord: /netplay-adresse).",
        "grund_keine_ini": "der Town-Bot findet netplay-server.ini nicht.",
        "grund_ini_gesperrt": "der Town-Bot kann netplay-server.ini nicht lesen.",
        "grund_kein_schluessel": "in netplay-server.ini steht kein key=.",
        "grund_adresse_ungueltig": "die Netplay-Adresse beim Town-Bot ist ungueltig.",
        "grund_antwort_ungueltig": "die Antwort des Town-Bots ist unbrauchbar.",
        "netplay_on_fehlt": "netplay_on.sh fehlt - erst Netplay aufspielen "
                            "(Auswahl 2).",
    },
    "en": {
        "titel": "SET UP NETPLAY (misternetplay %s)",
        "erklaerung": "You need the address, the key and your name - the "
                      "address and the key come from whoever runs the "
                      "netplay server. Empty input = cancel.",
        "keine_karte": "%s is missing - is this a MiSTer?",
        "schon_da": "Netplay is on the card already.",
        "wahl": "1 = only change address/key/name, 2 = install netplay "
                "again [1]: ",
        "adresse": "Netplay server address (e.g. name.myfritz.net:7845): ",
        "adresse_falsch": "  That is not an address - only letters, digits, "
                          "dots and dashes, then :port.",
        "frage_server": "  Asking the server ...",
        "server_ok": "  Server answers: %s",
        "server_still": "  The server does not answer (off, wrong address or "
                        "no internet).",
        "trotzdem": "  Go on anyway? (y/N): ",
        "schluessel": "Key - mind upper and lower case: ",
        "schluessel_falsch": "  The key must not have spaces or ; # = (at "
                             "most %d characters).",
        "name": "Your name in the room list (at most %d characters)%s: ",
        "name_vorschlag": " [%s]",
        "name_falsch": "  At most %d characters, plain letters and digits "
                       "only (no ; # =).",
        "abbruch": "Cancelled - nothing changed.",
        "lokal": "Using %s from the card ...",
        "lade": "Downloading misternetplay %s from GitHub (about 30 MB) ...",
        "lade_fehler": "Download failed: %s",
        "lade_hilfe": "Without internet: copy %s from github.com/"
                      "vivitheblackmage/misternetplay (Releases) to %s and "
                      "start this script again.",
        "paket_fehlt": "%s is missing in the zip - is it really %s?",
        "paket_falsch": "%s does not match misternetplay %s (checksum) - "
                        "nothing written.",
        "paket_kaputt": "The zip is broken: %s",
        "platz": "Not enough space on the card: %d MB free, %d MB needed.",
        "kopiere": "Writing %d files to the card ...",
        "kopiert": "  %d new, %d were up to date.",
        "ini": "Putting address, key and name into %s ...",
        "schreibfehler": "Writing failed: %s",
        "fertig": "DONE. Address, key and name are in netplay.ini.",
        "jetzt_an": "Turn netplay on now (netplay_on, the MiSTer restarts)? "
                    "(Y/n): ",
        "spaeter": "To turn it on later: Scripts -> netplay_on.",
        "netplay_on": "Starting netplay_on ...",
        "town_frage": "Get address and key from the town? (Y/n): ",
        "town_holt": "  Asking the Town bot ...",
        "town_ok": "  From the town: server %s (the key comes with it).",
        "town_nicht": "  From the town it does not work right now: %s",
        "town_von_hand": "  Then by hand:",
        "grund_kein_bot": "the town is not set up with the Town bot.",
        "grund_nicht_erreichbar": "the Town bot cannot be reached.",
        "grund_bot_zu_alt": "the Town bot is too old (2.1 or newer).",
        "grund_schluessel": "the town key is no longer valid (Discord: /anmelden).",
        "grund_gesperrt": "too many requests - try again in a few minutes.",
        "grund_nicht_erlaubt": "the owner of the town has to clear you for netplay first - drop them a line.",
        "grund_ausgesperrt": "the owner of the town has blocked this access.",
        "grund_kein_netplay": "the Town bot has no netplay server set up.",
        "grund_unsicher": "the connection to the town is not encrypted - the owner has to use Tailscale Funnel (https).",
        "grund_keine_adresse": "the owner has not set a netplay address yet (Discord: /netplay-adresse).",
        "grund_keine_ini": "the Town bot cannot find netplay-server.ini.",
        "grund_ini_gesperrt": "the Town bot cannot read netplay-server.ini.",
        "grund_kein_schluessel": "netplay-server.ini has no key=.",
        "grund_adresse_ungueltig": "the netplay address at the Town bot is invalid.",
        "grund_antwort_ungueltig": "the Town bot's answer is unusable.",
        "netplay_on_fehlt": "netplay_on.sh is missing - install netplay "
                            "first (choice 2).",
    },
}
_sprache = ["de"]


def sprache_laden(pfad=SPRACHDATEI):
    try:
        with open(pfad, encoding="utf-8") as f:
            s = f.read().strip().lower()
    except OSError:
        s = "de"
    _sprache[0] = s if s in TEXTE else "de"
    return _sprache[0]


def t(schluessel, *werte):
    text = TEXTE[_sprache[0]].get(schluessel) or TEXTE["de"][schluessel]
    return text % werte if werte else text


# ----------------------------------------------------------------------
# Eingaben pruefen
# ----------------------------------------------------------------------
_HOST = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
                   r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*$")
_ZEICHEN = re.compile(r"^[\x21-\x7e]+$")


def adresse_pruefen(text):
    """'host[:port]' (auch mit http:// oder / am Ende) -> 'host:port' oder
    None."""
    a = str(text or "").strip()
    a = re.sub(r"^[a-zA-Z]+://", "", a).rstrip("/")
    if not a or len(a) > 253 + 6:
        return None
    host, _, port = a.rpartition(":") if ":" in a else (a, "", "")
    if not host:
        return None
    if port:
        if not port.isdigit() or not 0 < int(port) < 65536:
            return None
        port = int(port)
    else:
        port = PORT
    if not _HOST.match(host):
        return None
    return "%s:%d" % (host.lower(), port)


def schluessel_pruefen(text):
    """Der Schluessel - wie misternetplay ihn liest: ab ; oder # ist der Rest
    ein Kommentar, also duerfen sie (und =, Leerzeichen) nicht darin sein."""
    k = str(text or "").strip()
    if not k or len(k) > SCHLUESSEL_MAX or not _ZEICHEN.match(k) \
            or any(c in k for c in ";#="):
        return None
    return k


def name_pruefen(text):
    n = str(text or "").strip()
    if not n or len(n) > NAME_MAX or any(c in n for c in ";#=") \
            or not re.match(r"^[\x20-\x7e]+$", n):
        return None
    return n


def server_antwortet(adresse, zeitlimit=6.0, oeffnen=None):
    """'netplay-server v0.8 release' - oder None. /version braucht keinen
    Schluessel (der geht nicht uebers Netz)."""
    import urllib.error      # erst hier: Dragend startet ohne (faul laden)
    import urllib.request
    oeffnen = oeffnen or urllib.request.urlopen
    try:
        with oeffnen("http://%s/version" % adresse, timeout=zeitlimit) as r:
            text = r.read(200).decode("utf-8", "replace")
    except (urllib.error.URLError, OSError, ValueError):
        return None
    text = re.sub(r"[\x00-\x1f\x7f]", " ", text).strip()
    return text[:80] if text.startswith("netplay-server") else None


# ----------------------------------------------------------------------
# Das Paket
# ----------------------------------------------------------------------
def paket_lesen(daten):
    """Die Bytes einer mister-netplay-v0.8.zip -> {Pfad: Bytes} fuer genau
    die Dateien in DATEIEN, jede geprueft. Sonst PaketFehler."""
    try:
        z = zipfile.ZipFile(io.BytesIO(daten))
    except (zipfile.BadZipFile, ValueError) as e:
        raise PaketFehler(t("paket_kaputt", e))
    gefunden = {}
    for info in z.infolist():
        name = info.filename.replace("\\", "/")
        if "SD card/" not in name or name.endswith("/"):
            continue
        rel = name.split("SD card/", 1)[1]
        if rel in DATEIEN and rel not in gefunden:
            gefunden[rel] = info
    raus = {}
    for rel, (groesse, sha) in sorted(DATEIEN.items()):
        info = gefunden.get(rel)
        if info is None:
            raise PaketFehler(t("paket_fehlt", rel, ZIP_NAME))
        if info.file_size != groesse:          # vor dem Auspacken
            raise PaketFehler(t("paket_falsch", rel, VERSION))
        try:
            inhalt = z.read(info)
        except (zipfile.BadZipFile, OSError, RuntimeError) as e:
            raise PaketFehler(t("paket_kaputt", e))
        if len(inhalt) != groesse \
                or hashlib.sha256(inhalt).hexdigest() != sha:
            raise PaketFehler(t("paket_falsch", rel, VERSION))
        raus[rel] = inhalt
    return raus


def zip_orte(wurzel):
    return [os.path.join(wurzel, ZIP_NAME),
            os.path.join(wurzel, "Scripts", ZIP_NAME)]


def paket_holen(wurzel, holen=None, sagen=print):
    """Erst eine ZIP auf der Karte, sonst laden. -> {Pfad: Bytes}"""
    for p in zip_orte(wurzel):
        if os.path.isfile(p):
            sagen(t("lokal", p))
            with open(p, "rb") as f:
                return paket_lesen(f.read())
    if holen is None:
        import fe.netzabruf as NETZ
        holen = NETZ.holen
    sagen(t("lade", VERSION))
    try:
        daten = holen(URL, timeout=600, sagen=sagen)
    except Exception as e:                               # noqa: BLE001
        sagen(t("lade_fehler", e))
        raise PaketFehler(t("lade_hilfe", ZIP_NAME, wurzel))
    return paket_lesen(daten)


def ist_installiert(wurzel):
    """Liegen alle Dateien des Pakets in der richtigen Groesse da?"""
    for rel, (groesse, _sha) in DATEIEN.items():
        try:
            if os.path.getsize(os.path.join(wurzel, rel)) != groesse:
                return False
        except OSError:
            return False
    return True


def _gleich(pfad, sha, groesse):
    try:
        if os.path.getsize(pfad) != groesse:
            return False
        h = hashlib.sha256()
        with open(pfad, "rb") as f:
            for stueck in iter(lambda: f.read(1 << 20), b""):
                h.update(stueck)
        return h.hexdigest() == sha
    except OSError:
        return False


def installieren(wurzel, dateien, sagen=print):
    """Schreibt die geprueften Dateien (ganz oder gar nicht je Datei).
    -> (neu, gleich). Wirft OSError, wenn der Platz nicht reicht."""
    noetig = 0
    offen = []
    for rel in sorted(dateien):
        groesse, sha = DATEIEN[rel]
        ziel = os.path.join(wurzel, rel)
        if _gleich(ziel, sha, groesse):
            continue
        offen.append(rel)
        noetig += groesse
    if offen:
        frei = shutil.disk_usage(wurzel).free
        if frei < noetig + RESERVE:
            raise OSError(t("platz", frei // 1048576,
                            (noetig + RESERVE) // 1048576 + 1))
        sagen(t("kopiere", len(offen)))
    for rel in offen:
        assert ".." not in rel.split("/") and not rel.startswith("/")
        ziel = os.path.join(wurzel, rel)
        os.makedirs(os.path.dirname(ziel) or wurzel, exist_ok=True)
        with ATOMAR.datei(ziel, "wb") as f:
            f.write(dateien[rel])
        if rel.endswith(".sh") or rel in AUSFUEHRBAR:
            try:
                os.chmod(ziel, 0o755)
            except OSError:
                pass
    return len(offen), len(dateien) - len(offen)


# ----------------------------------------------------------------------
# netplay.ini
# ----------------------------------------------------------------------
def _zeile_von(zeile, schluessel):
    s = zeile.strip()
    return s[:len(schluessel) + 1].lower() == schluessel + "=" \
        or re.match(r"^%s\s+=" % re.escape(schluessel), s.lower()) is not None


def ini_wert(pfad, schluessel):
    """Ein Wert aus netplay.ini (ohne Kommentar) - fuer den Namen als
    Vorschlag. Nie fuer key=."""
    assert schluessel != "key"
    try:
        with open(pfad, encoding="latin-1") as f:
            for z in f:
                if _zeile_von(z, schluessel):
                    w = z.split("=", 1)[1]
                    return re.split(r"[;#]", w, 1)[0].strip()
    except OSError:
        pass
    return ""


def ini_text_setzen(text, werte):
    """In text (netplay.ini) die Zeilen fuer werte (dict) ersetzen oder in
    [netplay] ergaenzen; alles andere bleibt, wie es ist."""
    nl = "\r\n" if "\r\n" in text else "\n"
    zeilen = text.splitlines(True)
    # der Abschnitt [netplay]: von seiner Kopfzeile bis zur naechsten
    start, ende = None, len(zeilen)
    for i, z in enumerate(zeilen):
        s = z.strip().lower()
        if s.startswith("[") and s.endswith("]"):
            if start is None and s == "[netplay]":
                start = i
            elif start is not None:
                ende = i
                break
    bereich = range(start + 1, ende) if start is not None \
        else range(len(zeilen))
    fehlen = []
    for schl in ("server", "key", "name"):
        if schl not in werte:
            continue
        neu = "%s=%s" % (schl, werte[schl])
        for i in bereich:
            if _zeile_von(zeilen[i], schl):
                ende_z = zeilen[i][len(zeilen[i].rstrip("\r\n")):] or nl
                zeilen[i] = neu + ende_z
                break
        else:
            fehlen.append(neu + nl)
    if fehlen:
        if start is None and not any(z.strip() for z in zeilen):
            zeilen = ["[netplay]" + nl]
            start, ende = 0, 1
        einfuegen = ende if start is not None else len(zeilen)
        if einfuegen > 0 and not zeilen[einfuegen - 1].endswith("\n"):
            zeilen[einfuegen - 1] += nl
        zeilen[einfuegen:einfuegen] = fehlen
    return "".join(zeilen)


def ini_setzen(wurzel, werte, beispiel=None):
    """netplay.ini anlegen (aus netplay.ini.example) oder aendern - nur
    server=, key=, name=. Latin-1: jedes Byte bleibt, wie es war."""
    pfad = os.path.join(wurzel, INI)
    try:
        with open(pfad, "rb") as f:
            alt = f.read().decode("latin-1")
    except FileNotFoundError:
        alt = None
    if alt is None:
        if beispiel is None:
            try:
                with open(os.path.join(wurzel, BEISPIEL), "rb") as f:
                    beispiel = f.read()
            except OSError:
                beispiel = b"[netplay]\n"
        alt = beispiel.decode("latin-1")
    neu = ini_text_setzen(alt, werte)
    with ATOMAR.datei(pfad, "wb") as f:
        f.write(neu.encode("latin-1"))
    return pfad


# ----------------------------------------------------------------------
# Build 426: Adresse und Schluessel vom eigenen Town-Bot
# ----------------------------------------------------------------------
# NUTZER: "koennen wir das noch einfacher zum Einrichten machen? Key schon
# hinterlegt? Adresse auch?" - nicht im oeffentlichen Repo: Dragend holt
# beides mit seinem Town-Schluessel beim Town-Bot (ab 2.1). Der gibt es nur
# angemeldeten Mitspielern und nur ueber einen verschluesselten Weg.
GRUENDE = ("kein_bot", "nicht_erreichbar", "bot_zu_alt", "schluessel",
           "gesperrt", "kein_netplay", "unsicher", "keine_adresse",
           "keine_ini", "ini_gesperrt", "kein_schluessel",
           "adresse_ungueltig", "antwort_ungueltig",
           # Build 477, Bot 2.4: ohne Discord erst nach Freigabe
           "nicht_erlaubt", "ausgesperrt")


def grund_text(grund):
    g = grund if grund in GRUENDE else "antwort_ungueltig"
    return t("grund_" + g)


def town_da(laden=None):
    """Ist Town mit dem Bot eingerichtet?"""
    try:
        import fe.town as TOWN
        d = (laden or TOWN.laden)()
        return TOWN.modus(d) == "bot"
    except Exception:                                    # noqa: BLE001
        return False


def town_zugang(laden=None, anfrage=None, timeout=8.0):
    """-> ({"server": "host:port", "key": ...}, None) oder (None, Grund).
    Der Schluessel wird nicht ausgegeben (fe.town.bot_anfrage schreibt nur
    den Status ins Protokoll)."""
    try:
        import fe.town as TOWN
    except Exception:                                    # noqa: BLE001
        return None, "kein_bot"
    try:
        d = (laden or TOWN.laden)()
    except Exception:                                    # noqa: BLE001
        return None, "kein_bot"
    if TOWN.modus(d) != "bot":
        return None, "kein_bot"
    ok, status, antwort = (anfrage or TOWN.bot_anfrage)(
        d["server"], d["schluessel"], "/api/netplay_zugang", {},
        timeout=timeout)
    if not ok:
        return None, {404: "bot_zu_alt", 401: "schluessel",
                      403: "ausgesperrt",
                      429: "gesperrt"}.get(status, "nicht_erreichbar")
    antwort = antwort if isinstance(antwort, dict) else {}
    if not antwort.get("ok"):
        g = str(antwort.get("grund") or "")
        return None, g if g in GRUENDE else "antwort_ungueltig"
    server = adresse_pruefen(antwort.get("server"))
    schluessel = schluessel_pruefen(antwort.get("key"))
    if not server or not schluessel:
        return None, "antwort_ungueltig"
    return {"server": server, "key": schluessel}, None


_UMLAUTE = {"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe",
            "Ü": "Ue", "ß": "ss"}


def name_vorschlag(text):
    """Ein Name fuer netplay.ini aus dem Town-Namen: Umlaute umschreiben,
    nur einfache Zeichen, hoechstens 12 - oder ""."""
    s = "".join(_UMLAUTE.get(c, c) for c in str(text or ""))
    s = re.sub(r"[^A-Za-z0-9 ._-]", "", s).strip()[:NAME_MAX].strip()
    return name_pruefen(s) or ""


def town_name(laden=None):
    try:
        import fe.town as TOWN
        d = (laden or TOWN.laden)()
        return name_vorschlag(d.get("name") or "")
    except Exception:                                    # noqa: BLE001
        return ""


# ----------------------------------------------------------------------
# Ablauf
# ----------------------------------------------------------------------
def main(eingabe=input, sagen=print, wurzel=WURZEL, holen=None,
         netplay_on=None, server_frage=server_antwortet, town=None):
    """town (Build 426, fuer Pruefungen): () -> (zugang, grund) wie
    town_zugang, oder None = Town fragen, wenn sie mit Bot eingerichtet ist."""
    sprache_laden()
    sagen("")
    sagen(t("titel", VERSION))
    sagen(t("erklaerung"))
    sagen("")
    if not os.path.isdir(wurzel):
        sagen(t("keine_karte", wurzel))
        return 1
    aufspielen = True
    if ist_installiert(wurzel):
        sagen(t("schon_da"))
        try:
            wahl = str(eingabe(t("wahl"))).strip()
        except EOFError:
            wahl = ""
        aufspielen = wahl == "2"

    def fragen(frage, pruefen, falsch, vorgabe=""):
        while True:
            try:
                roh = eingabe(frage)
            except EOFError:
                return None
            if not str(roh).strip():
                return vorgabe or None
            w = pruefen(roh)
            if w is not None:
                return w
            sagen(falsch)

    # Build 426: erst die Town fragen (wenn sie mit Bot eingerichtet ist)
    zugang = None
    if town is not None or town_da():
        try:
            frage = str(eingabe(t("town_frage"))).strip().lower()
        except EOFError:
            frage = "n"
        if frage[:1] != "n":
            sagen(t("town_holt"))
            zugang, grund = (town or town_zugang)()
            if zugang:
                sagen(t("town_ok", zugang["server"]))
            else:
                sagen(t("town_nicht", grund_text(grund)))
                sagen(t("town_von_hand"))
    if zugang:
        adresse = zugang["server"]
    else:
        adresse = fragen(t("adresse"), adresse_pruefen, t("adresse_falsch"))
    if adresse is None:
        sagen(t("abbruch"))
        return 1
    sagen(t("frage_server"))
    version = server_frage(adresse)
    if version:
        sagen(t("server_ok", version))
    else:
        sagen(t("server_still"))
        try:
            weiter = str(eingabe(t("trotzdem"))).strip().lower()
        except EOFError:
            weiter = ""
        if weiter[:1] not in ("j", "y"):
            sagen(t("abbruch"))
            return 1
    schluessel = zugang["key"] if zugang else fragen(
        t("schluessel"), schluessel_pruefen,
        t("schluessel_falsch", SCHLUESSEL_MAX))
    if schluessel is None:
        sagen(t("abbruch"))
        return 1
    vorschlag = name_pruefen(ini_wert(os.path.join(wurzel, INI), "name")) \
        or (town_name() if zugang else "")
    name = fragen(t("name", NAME_MAX, t("name_vorschlag", vorschlag)
                    if vorschlag else ""),
                  name_pruefen, t("name_falsch", NAME_MAX), vorschlag)
    if name is None:
        sagen(t("abbruch"))
        return 1

    beispiel = None
    if aufspielen:
        try:
            dateien = paket_holen(wurzel, holen, sagen)
            neu, gleich = installieren(wurzel, dateien, sagen)
        except PaketFehler as e:
            sagen(str(e))
            sagen(t("abbruch"))
            return 1
        except OSError as e:
            sagen(t("schreibfehler", e))
            return 1
        sagen(t("kopiert", neu, gleich))
        beispiel = dateien.get(BEISPIEL)
    sagen(t("ini", INI))
    try:
        ini_setzen(wurzel, {"server": adresse, "key": schluessel,
                            "name": name}, beispiel)
    except OSError as e:
        sagen(t("schreibfehler", e))
        return 1
    sagen("")
    sagen(t("fertig"))
    skript = os.path.join(wurzel, NETPLAY_ON)
    if not os.path.isfile(skript):
        sagen(t("netplay_on_fehlt"))
        return 1
    try:
        jetzt = str(eingabe(t("jetzt_an"))).strip().lower()
    except EOFError:
        jetzt = "n"
    if jetzt[:1] in ("n",):
        sagen(t("spaeter"))
        return 0
    sagen(t("netplay_on"))
    if netplay_on is None:
        sys.stdout.flush()
        os.execv("/bin/bash", ["/bin/bash", skript])
    return netplay_on(skript)
