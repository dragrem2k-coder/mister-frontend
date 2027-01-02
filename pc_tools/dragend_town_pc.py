#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend-Town am PC - ein kleines Fenster: wer ist gerade online und
was macht er?

NUTZER: "kannst du mir zu dragend town ein kleines pc tool erstellen das
ich am pc sehe wer gerade online ist und was macht ?"

Das Programm fragt den Town-Bot, was er dem MiSTer auch sagt:
  GET /api/tafel     wer da ist, welches Spiel, wie lange, offene Raeume
  GET /api/verlauf   was zuletzt passiert ist
Am Bot aendert sich dafuer nichts. Es meldet niemanden an und macht einen
selbst nicht "online". Von allein schreibt es nichts. Seit 1.1 geht unten
eine Nachricht in die Town, aber nur, wenn man "Senden" drueckt:
  POST /api/nachricht
/api/hallo ruft es nie auf (das schreibt in Discord).

Adresse und Schluessel sind dieselben wie in Dragend. Ein neues
/anmelden waere falsch: Damit gilt der Schluessel am MiSTer nicht mehr.
Beides laesst sich auch aus der town.json des MiSTer uebernehmen.

DER SCHLUESSEL IST EIN GEHEIMNIS. Er steht nur in der eigenen
Einstellungsdatei, wird nie angezeigt und geht nur an die eingetragene
Adresse: Umleitungen folgt das Programm nicht.

LEHNT DER BOT DEN SCHLUESSEL AB, fragt das Programm nicht weiter. Nach
zehn Fehlversuchen sperrt der Bot die Adresse, und das waere zu Hause
auch die des MiSTer.

Nur Standardbibliothek (Python 3.8+ mit tkinter).
Starten:  python dragend_town_pc.py   oder starten_town.bat
EXE:      bauen_town.bat
"""
import json
import locale
import os
import queue
import re
import sys
import threading
import time
import urllib.error
import urllib.request

HIER = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
VERSION = "1.1"
# unter Linux gibt es "Segoe UI" nicht
SCHRIFT = "Segoe UI" if sys.platform == "win32" else "DejaVu Sans"
SCHRIFT_ZEICHEN = "Segoe UI Symbol" if sys.platform == "win32" else SCHRIFT
TITEL = "Dragend-Town"
KENNUNG = ("DragendTownPC/%s "
           "(+https://github.com/dragrem2k-coder/mister-frontend)" % VERSION)
KOPF = "X-Town-Schluessel"

TAKT = 15.0                    # Sekunden zwischen zwei Abfragen
TAKT_FEHLER = 30.0             # nach einem Fehler
TAKT_BREMSE = 60.0             # der Bot sagt "zu viele Anfragen"
VERALTET = 180.0               # so lange gilt ein alter Stand noch (wie Bot)
WIEDER_DA = 600.0              # erst nach so langer Pause wieder melden
ANTWORT_MAX = 512 * 1024
ONLINE_MAX = 30
VERLAUF_ZEILEN = 20
TEXT_MAX = 200                 # eine Nachricht (wie beim Bot)

# Farben wie in Dragend PC
F = {"bg": "#0e0b1c", "karte": "#17132e", "rand": "#2a2350",
     "feld": "#1d1838", "text": "#e9e6f7", "leise": "#9a93c2",
     "akzent": "#7c4dff", "akzent_hell": "#9b74ff", "tuerkis": "#22d3ee",
     "rot": "#ff7a8f", "gruen": "#3ee08f", "gelb": "#f2d14b"}

TEXTE = {
    "de": {
        "da": "Gerade da", "raeume": "Netplay: Raum offen",
        "zuletzt": "Zuletzt passiert",
        "niemand": "Gerade ist niemand online.",
        "nichts": "Noch nichts passiert.",
        "menue": "stöbert im Menü",
        "spielt_still": "spielt gerade (zeigt nicht, was)",
        "online": "%d online", "stand": "Stand %s",
        "verbinde": "verbinde …",
        "gerade": "gerade eben", "minuten": "seit %d Min.",
        "stunden": "seit %d Std. %d Min.",
        "e_spielt": "spielt %s", "e_erfolg": "Erfolg: %s",
        "e_netplay": "sucht Mitspieler: %s", "e_wertung": "bewertet %s",
        "e_quiz": "Quiz: %s",
        "f_netz": "Der Town-Bot antwortet nicht. Ich versuche es weiter.",
        "f_schluessel": "Der Town-Bot kennt den Schlüssel nicht. Bitte in "
                        "den Einstellungen prüfen.",
        "f_bremse": "Der Town-Bot bremst gerade. Nächster Versuch in einer "
                    "Minute.",
        "f_antwort": "Unter dieser Adresse antwortet kein Town-Bot.",
        "ein_titel": "Einstellungen", "ein_adresse": "Adresse des Town-Bots",
        "ein_schluessel": "Dein Town-Schlüssel",
        "ein_hinweis": "Beides ist dasselbe wie in Dragend. Bitte nicht neu "
                       "/anmelden: Dann gilt der Schlüssel am MiSTer nicht "
                       "mehr.",
        "ein_datei": "Aus town.json übernehmen …",
        "ein_datei_hinweis": "Sie liegt am MiSTer unter "
                             "/media/fat/frontend/town.json",
        "ein_vorn": "Fenster immer im Vordergrund",
        "ein_melden": "Bescheid sagen, wenn jemand kommt",
        "ein_gemerkt": "(gespeichert – leer lassen, um ihn zu behalten)",
        "speichern": "Speichern", "abbrechen": "Abbrechen",
        "x_adresse": "Die Adresse stimmt nicht. Beispiel: "
                     "192.168.178.30:8091",
        "x_schluessel": "Der Schlüssel stimmt nicht. Er hat mindestens 20 "
                        "Zeichen ohne Leerzeichen.",
        "x_datei": "In dieser Datei stehen keine Adresse und kein Schlüssel.",
        "x_schreiben": "Die Einstellungen ließen sich nicht speichern.",
        "kommt": "%s ist da",
        "senden": "Senden", "s_geht": "wird gesendet …",
        "s_ok": "Gesendet.", "s_bremse": "Einen Moment bitte, dann geht die "
                                         "nächste Nachricht.",
        "s_gesperrt": "Der Betreiber hat dich gesperrt.",
        "s_fehler": "Die Nachricht ging nicht raus. Bitte noch einmal.",
    },
    "en": {
        "da": "Here right now", "raeume": "Netplay: open room",
        "zuletzt": "Latest news",
        "niemand": "Nobody is online right now.",
        "nichts": "Nothing has happened yet.",
        "menue": "browsing the menu",
        "spielt_still": "is playing (not showing what)",
        "online": "%d online", "stand": "as of %s",
        "verbinde": "connecting …",
        "gerade": "just now", "minuten": "for %d min",
        "stunden": "for %d h %d min",
        "e_spielt": "is playing %s", "e_erfolg": "achievement: %s",
        "e_netplay": "looking for players: %s", "e_wertung": "rated %s",
        "e_quiz": "quiz: %s",
        "f_netz": "The Town bot is not answering. I will keep trying.",
        "f_schluessel": "The Town bot does not know this key. Please check "
                        "the settings.",
        "f_bremse": "The Town bot is slowing us down. Next try in a minute.",
        "f_antwort": "There is no Town bot at this address.",
        "ein_titel": "Settings", "ein_adresse": "Address of the Town bot",
        "ein_schluessel": "Your Town key",
        "ein_hinweis": "Both are the same as in Dragend. Please do not use "
                       "/anmelden again: the key on the MiSTer would stop "
                       "working.",
        "ein_datei": "Take from town.json …",
        "ein_datei_hinweis": "On the MiSTer it is "
                             "/media/fat/frontend/town.json",
        "ein_vorn": "Always keep the window on top",
        "ein_melden": "Tell me when somebody arrives",
        "ein_gemerkt": "(saved – leave empty to keep it)",
        "speichern": "Save", "abbrechen": "Cancel",
        "x_adresse": "The address is not right. Example: "
                     "192.168.178.30:8091",
        "x_schluessel": "The key is not right. It has at least 20 characters "
                        "and no spaces.",
        "x_datei": "This file contains no address and no key.",
        "x_schreiben": "The settings could not be saved.",
        "kommt": "%s is here",
        "senden": "Send", "s_geht": "sending …", "s_ok": "Sent.",
        "s_bremse": "One moment please, then you can send the next message.",
        "s_gesperrt": "The operator has blocked you.",
        "s_fehler": "The message was not sent. Please try again.",
    },
}


def sprache_vorgabe():
    try:
        loc = (locale.getlocale()[0] or os.environ.get("LANG") or "")
    except ValueError:
        loc = ""
    return "de" if loc.lower().startswith(("de", "german")) else "en"


# ------------------------------------------------------- Einstellungen
# Die Namen "server" und "schluessel" sind die aus Dragends town.json:
# So geht deren Kopie direkt als Einstellungsdatei.
_SERVER = re.compile(
    r"^(https?)://([A-Za-z0-9.\-]{1,253}|\[[0-9A-Fa-f:.]{2,45}\])"
    r"(?::(\d{1,5}))?/?$")
_SCHLUESSEL = re.compile(r"^[A-Za-z0-9_\-]{20,80}$")
_LAGE = re.compile(r"^(\d{2,5})x(\d{2,5})([+-]-?\d{1,5})([+-]-?\d{1,5})$")


def server_saeubern(text):
    """Wie fe/town.py: "192.168.178.30:8091" wird "http://...". Nur
    Rechner und Port. Ungueltig: ""."""
    text = text.strip() if isinstance(text, str) else ""
    if text and "://" not in text:
        text = "http://" + text
    m = _SERVER.match(text)
    if not m or (m.group(3) and not 0 < int(m.group(3)) < 65536):
        return ""
    return text.rstrip("/")


def schluessel_gueltig(schluessel):
    return isinstance(schluessel, str) and bool(_SCHLUESSEL.match(schluessel))


def einstellungen_pfad():
    if sys.platform == "win32":
        basis = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(basis, "Dragend-Town", "town.json")
    basis = os.environ.get("XDG_CONFIG_HOME") or os.path.join(
        os.path.expanduser("~"), ".config")
    return os.path.join(basis, "dragend-town", "town.json")


def einstellungen_lesen(pfad=None):
    """Immer alle Felder; was nicht stimmt, hat den Vorgabewert."""
    raus = {"server": "", "schluessel": "", "vorn": False, "melden": False,
            "lage": ""}
    try:
        with open(pfad or einstellungen_pfad(), encoding="utf-8-sig") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return raus
    if not isinstance(d, dict):
        return raus
    raus["server"] = server_saeubern(d.get("server"))
    if schluessel_gueltig(d.get("schluessel")):
        raus["schluessel"] = d["schluessel"]
    raus["vorn"] = d.get("vorn") is True
    raus["melden"] = d.get("melden") is True
    if isinstance(d.get("lage"), str) and _LAGE.match(d["lage"]):
        raus["lage"] = d["lage"]
    return raus


def einstellungen_schreiben(d, pfad=None):
    """True bei Erfolg. Geschrieben werden nur die eigenen Felder: Aus
    einer kopierten town.json verschwindet so alles andere."""
    pfad = pfad or einstellungen_pfad()
    sauber = {k: d.get(k) for k in ("server", "schluessel", "vorn",
                                    "melden", "lage")}
    try:
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        tmp = pfad + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(sauber, f, ensure_ascii=False, indent=1)
        os.replace(tmp, pfad)
        return True
    except OSError:
        return False


def fertig(d):
    return bool(d.get("server")) and schluessel_gueltig(d.get("schluessel"))


# ------------------------------------------------------------ Verbindung
class Fehler(Exception):
    """art: "netz", "schluessel", "bremse" oder "antwort"."""

    def __init__(self, art):
        Exception.__init__(self, art)
        self.art = art


class _KeineUmleitung(urllib.request.HTTPRedirectHandler):
    """Sonst ginge der Schluessel an eine fremde Adresse mit."""

    def redirect_request(self, *a, **kw):
        return None


def senden(server, schluessel, text, timeout=8.0):
    """Eine Nachricht in die Town. -> "ok", "bremse", "gesperrt",
    "schluessel" oder "fehler"."""
    anfrage = urllib.request.Request(
        server + "/api/nachricht", method="POST",
        data=json.dumps({"text": text[:TEXT_MAX]}).encode("utf-8"),
        headers={KOPF: schluessel, "User-Agent": KENNUNG,
                 "Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(_KeineUmleitung).open(
                anfrage, timeout=timeout) as r:
            r.read(ANTWORT_MAX)
            return "ok"
    except urllib.error.HTTPError as e:
        e.close()
        return {401: "schluessel", 403: "gesperrt", 429: "bremse"}.get(
            e.code, "fehler")
    except Exception:                                    # noqa: BLE001
        return "fehler"


def holen(server, schluessel, pfad, timeout=8.0):
    """Eine Antwort des Bots als dict - oder Fehler."""
    anfrage = urllib.request.Request(
        server + pfad, headers={KOPF: schluessel, "User-Agent": KENNUNG,
                                "Accept": "application/json"})
    try:
        with urllib.request.build_opener(_KeineUmleitung).open(
                anfrage, timeout=timeout) as r:
            roh = r.read(ANTWORT_MAX + 1)
    except urllib.error.HTTPError as e:
        e.close()
        raise Fehler("schluessel" if e.code == 401 else
                     "bremse" if e.code == 429 else
                     "netz" if e.code >= 500 else "antwort")
    except Exception:                                    # noqa: BLE001
        raise Fehler("netz")
    try:
        if len(roh) > ANTWORT_MAX:
            raise ValueError
        d = json.loads(roh.decode("utf-8"))
        if not isinstance(d, dict):
            raise ValueError
    except (ValueError, RecursionError):
        raise Fehler("antwort")
    return d


def _text(x, n):
    x = x if isinstance(x, str) else ""
    x = "".join(" " if c.isspace() else c for c in x
                if c.isspace() or c.isprintable())
    return " ".join(x.split())[:n]


def _zahl(x, bis=10 ** 10):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) \
        and 0 <= x <= bis else 0


def _liste(d, feld):
    """Die dicts einer Liste - oder None, wenn dort keine Liste ist."""
    x = d.get(feld)
    return [e for e in x if isinstance(e, dict)] \
        if isinstance(x, list) else None


def stand_bauen(tafel, verlauf):
    """Aus den beiden Antworten das, was das Fenster zeigt - gesaeubert
    und gekuerzt. Keine Liste "online": Das ist kein Town-Bot."""
    online = _liste(tafel, "online")
    if online is None:
        raise Fehler("antwort")
    return {
        "online": [{"name": _text(e.get("name"), 32),
                    "spielt": e.get("zustand") == "spielt",
                    "spiel": _text(e.get("spiel"), 120),
                    "system": _text(e.get("system"), 40),
                    "sekunden": int(_zahl(e.get("sekunden")))}
                   for e in online if _text(e.get("name"), 32)][:ONLINE_MAX],
        "raeume": [{"host": _text(e.get("host"), 32),
                    "spiel": _text(e.get("spiel"), 120),
                    "system": _text(e.get("system"), 40)}
                   for e in _liste(tafel, "netplay") or ()
                   if _text(e.get("spiel"), 120)],
        "verlauf": [{"zeit": _zahl(e.get("zeit")),
                     "art": _text(e.get("art"), 20),
                     "name": _text(e.get("name"), 32),
                     "text": _text(e.get("text"), 260)}
                    for e in reversed(_liste(verlauf, "eintraege") or ())
                    if _text(e.get("name"), 32)][:VERLAUF_ZEILEN]}


def abfragen(server, schluessel):
    return stand_bauen(holen(server, schluessel, "/api/tafel"),
                       holen(server, schluessel, "/api/verlauf"))


class Abfrager(object):
    """Fragt in einem eigenen Faden, das Fenster wartet nie. Ergebnisse
    liegen in .raus als ("stand", dict) oder ("fehler", art) - dazu die
    Nummer der Verbindung, damit eine Antwort der alten Adresse nach
    einem Wechsel nicht mehr gilt."""

    def __init__(self, hol=abfragen):
        self.hol = hol
        self.raus = queue.Queue()
        self.nummer = 0
        self._ziel = None
        self._wach = threading.Condition()
        threading.Thread(target=self._lauf, daemon=True).start()

    def verbinden(self, server, schluessel):
        """Sofort fragen, dann im Takt. Liefert die neue Nummer."""
        with self._wach:
            self.nummer += 1
            self._ziel = (server, schluessel)
            self._wach.notify()
            return self.nummer

    def _lauf(self):
        while True:
            with self._wach:
                while self._ziel is None:
                    self._wach.wait()
                nummer, ziel = self.nummer, self._ziel
            try:
                self.raus.put((nummer, "stand", self.hol(*ziel)))
                pause = TAKT
            except Fehler as e:
                self.raus.put((nummer, "fehler", e.art))
                pause = {"schluessel": None, "bremse": TAKT_BREMSE}.get(
                    e.art, TAKT_FEHLER)
            except Exception:                            # noqa: BLE001
                self.raus.put((nummer, "fehler", "antwort"))
                pause = TAKT_FEHLER
            with self._wach:
                if self.nummer != nummer:
                    continue
                if pause is None:         # Schluessel abgelehnt: Schluss
                    self._ziel = None
                else:
                    self._wach.wait_for(lambda: self.nummer != nummer, pause)


# ---------------------------------------------------------------- Texte
def seit(sekunden, tx):
    m = int(sekunden // 60)
    if m < 1:
        return tx["gerade"]
    return tx["minuten"] % m if m < 60 else tx["stunden"] % divmod(m, 60)


def was(e, tx):
    if not e["spielt"]:
        return tx["menue"]
    if not e["spiel"]:
        return tx["spielt_still"]
    return "%s · %s" % (e["spiel"], e["system"]) if e["system"] \
        else e["spiel"]


def uhrzeit(zeit, jetzt=None):
    """"14:32", an einem anderen Tag "26.12. 14:32"."""
    try:
        z = time.localtime(zeit)
        heute = time.localtime(time.time() if jetzt is None else jetzt)
        return time.strftime("%H:%M" if z[:3] == heute[:3]
                             else "%d.%m. %H:%M", z)
    except (OverflowError, OSError, ValueError):
        return ""


def ereignis_text(e, tx):
    vorlage = tx.get("e_" + e["art"])
    return vorlage % e["text"] if vorlage else e["text"]


class Ankunft(object):
    """Wer ist neu dazugekommen? Der erste Stand meldet niemanden, und wer
    nur kurz weg war, wird nicht noch einmal gemeldet."""

    def __init__(self):
        self.gesehen = None

    def neu(self, namen, jetzt):
        erster = self.gesehen is None
        gesehen = self.gesehen or {}
        raus = [] if erster else [
            n for n in namen
            if n not in gesehen or jetzt - gesehen[n] > WIEDER_DA]
        gesehen.update((n, jetzt) for n in namen)
        self.gesehen = gesehen
        return raus


# --------------------------------------------------------------- Fenster
def schirm_grenzen(root):
    """(links, oben, rechts, unten) ueber alle Bildschirme."""
    if sys.platform == "win32":
        try:
            import ctypes
            g = ctypes.windll.user32.GetSystemMetrics
            x, y, b, h = g(76), g(77), g(78), g(79)
            if b and h:
                return x, y, x + b, y + h
        except Exception:                                # noqa: BLE001
            pass
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()


def lage_pruefen(lage, grenzen):
    """Die gemerkte Lage - "" wenn sie nicht mehr auf den Schirm passt
    (zweiter Bildschirm weg)."""
    m = _LAGE.match(lage or "")
    if not m:
        return ""
    b, h = int(m.group(1)), int(m.group(2))
    try:
        x, y = (int(t[1:]) if t[0] == "+" else int(t) for t in m.group(3, 4))
    except ValueError:
        return ""
    links, oben, rechts, unten = grenzen
    if b < 200 or h < 200 or x + b < links + 80 or x > rechts - 80 \
            or y < oben - 10 or y > unten - 60:
        return ""
    return lage


class App(object):
    def __init__(self, root, sprache=None, pfad=None, abfrager=None,
                 sender=senden):
        import tkinter as tk
        self.tk = tk
        self.root = root
        self.tx = TEXTE[sprache or sprache_vorgabe()]
        self.pfad = pfad
        self.d = einstellungen_lesen(pfad)
        self.abfrager = abfrager or Abfrager()
        self.sender, self.gesendet = sender, queue.Queue()
        self.sendet = False
        self.nummer = 0
        self.stand = None
        self.stand_um = 0.0            # monotonic des letzten Standes
        self.stand_uhr = ""
        self.fehler = None
        self.ankunft = Ankunft()
        self.gezeigt = None
        self.einst = None              # der Rahmen der Einstellungen
        self.zettel = None             # der kleine Hinweis am Rand
        self.umbruch = []              # Texte, die sich der Breite anpassen
        self.massstab = max(1.0, root.winfo_fpixels("1i") / 96.0)

        root.title(TITEL)
        root.configure(bg=F["bg"])
        root.minsize(self.px(300), self.px(530))
        root.geometry(lage_pruefen(self.d["lage"], schirm_grenzen(root))
                      or "%dx%d" % (self.px(400), self.px(600)))
        root.attributes("-topmost", self.d["vorn"])
        self.bild = self.bild_klein = None
        try:
            self.bild = tk.PhotoImage(
                master=root, file=os.path.join(HIER, "dragend.png"))
            self.bild_klein = self.bild.subsample(
                max(1, int(self.bild.width() / self.px(40))))
            root.iconphoto(True, self.bild)
            if sys.platform == "win32":
                root.iconbitmap(os.path.join(HIER, "dragend.ico"))
        except tk.TclError:
            pass
        self._kopf()
        self._schreibzeile()
        self._liste()
        root.protocol("WM_DELETE_WINDOW", self.ende)
        if fertig(self.d):
            einstellungen_schreiben(self.d, self.pfad)
            self.verbinden()
        else:
            self.einstellungen()
        self.zeigen()
        self.uhr = root.after(200, self.takt)

    def px(self, n):
        return int(round(n * self.massstab))

    def _knopf(self, wo, text, tat, haupt=False, **kw):
        return self.tk.Button(
            wo, text=text, command=tat, relief="flat", bd=0, cursor="hand2",
            bg=F["akzent"] if haupt else F["feld"],
            fg="#ffffff" if haupt else F["text"],
            activebackground=F["akzent_hell"], activeforeground="#ffffff",
            font=(SCHRIFT, 10, "bold" if haupt else "normal"),
            padx=self.px(12), pady=self.px(5), **kw)

    def _schild(self, wo, text, farbe="text", groesse=10, fett=False, **kw):
        kw.setdefault("bg", wo["bg"])
        return self.tk.Label(
            wo, text=text, fg=F[farbe], anchor="w", justify="left",
            font=(SCHRIFT, groesse, "bold" if fett else "normal"), **kw)

    def _kopf(self):
        tk, p = self.tk, self.px
        k = tk.Frame(self.root, bg=F["bg"])
        k.pack(fill="x", padx=p(14), pady=(p(12), p(6)))
        if self.bild_klein:
            tk.Label(k, image=self.bild_klein, bg=F["bg"]).pack(side="left")
        self.zahnrad = self._knopf(k, "⚙", self.einstellungen)
        self.zahnrad.configure(font=(SCHRIFT_ZEICHEN, 13), padx=p(8),
                               pady=0)
        self.zahnrad.pack(side="right")
        m = tk.Frame(k, bg=F["bg"])
        m.pack(side="left", padx=p(10))
        self._schild(m, TITEL, groesse=15, fett=True).pack(anchor="w")
        self.lage = self._schild(m, "", "leise", 9)
        self.lage.pack(anchor="w")

    # --------------------------------------------- Schreiben (seit 1.1)
    def _schreibzeile(self):
        tk, p = self.tk, self.px
        self.unten = tk.Frame(self.root, bg=F["bg"])
        self.unten.pack(side="bottom", fill="x", padx=p(14), pady=p(10))
        self.s_info = self._schild(self.unten, "", "leise", 9)
        self.s_info.pack(side="bottom", anchor="w")
        self.s_knopf = self._knopf(self.unten, self.tx["senden"],
                                   self.schicken, True)
        self.s_knopf.pack(side="right", padx=(p(8), 0))
        self.s_text = tk.StringVar(self.root)
        self.s_text.trace_add("write", lambda *_a: self._kuerzen())
        self.s_feld = tk.Entry(
            self.unten, textvariable=self.s_text, relief="flat", bd=0,
            bg=F["feld"], fg=F["text"], insertbackground=F["text"],
            font=(SCHRIFT, 11))
        self.s_feld.pack(side="left", fill="x", expand=True, ipady=p(6))
        self.s_feld.bind("<Return>", lambda _e: self.schicken())

    def _kuerzen(self):
        if len(self.s_text.get()) > TEXT_MAX:
            self.s_text.set(self.s_text.get()[:TEXT_MAX])

    def schicken(self):
        text = " ".join(self.s_text.get().split())
        if not text or self.sendet or not fertig(self.d):
            return
        self.sendet = True
        self.s_knopf.configure(state="disabled")
        self.s_info.configure(text=self.tx["s_geht"], fg=F["leise"])
        ziel = self.d["server"], self.d["schluessel"]
        threading.Thread(target=lambda: self.gesendet.put(
            self.sender(ziel[0], ziel[1], text)), daemon=True).start()

    def _geschickt(self, erg):
        self.sendet = False
        self.s_knopf.configure(state="normal")
        self.s_info.configure(
            text=self.tx["f_schluessel" if erg == "schluessel"
                         else "s_" + erg],
            fg=F["gruen" if erg == "ok" else "rot"])
        if erg == "ok":
            self.s_text.set("")
            self.nummer = self.abfrager.verbinden(self.d["server"],
                                                  self.d["schluessel"])

    def _liste(self):
        tk = self.tk
        self.rahmen = tk.Frame(self.root, bg=F["bg"])
        self.rahmen.pack(fill="both", expand=True)
        self.flaeche = tk.Canvas(self.rahmen, bg=F["bg"], bd=0,
                                 highlightthickness=0)
        # Die Leiste von Windows waere weiss. Ist alles zu sehen, ist sie
        # unsichtbar.
        from tkinter import ttk
        stil = ttk.Style(self.root)
        stil.theme_use("clam")
        stil.layout("Town.Vertical.TScrollbar", [
            ("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
                ("Vertical.Scrollbar.thumb", {"expand": "1",
                                              "sticky": "nswe"})]})])
        stil.configure("Town.Vertical.TScrollbar", troughcolor=F["bg"],
                       background=F["rand"], bordercolor=F["bg"],
                       lightcolor=F["rand"], darkcolor=F["rand"],
                       gripcount=0, width=self.px(8), arrowsize=self.px(8))
        stil.map("Town.Vertical.TScrollbar",
                 **{k: [("disabled", F["bg"]), ("active", F["akzent"])]
                    for k in ("background", "lightcolor", "darkcolor")})
        self.leiste = ttk.Scrollbar(self.rahmen, orient="vertical",
                                    style="Town.Vertical.TScrollbar",
                                    command=self.flaeche.yview)
        self.leiste.pack(side="right", fill="y")
        self.flaeche.pack(side="left", fill="both", expand=True)
        self.flaeche.configure(yscrollcommand=self.leiste.set)
        self.innen = tk.Frame(self.flaeche, bg=F["bg"])
        nr = self.flaeche.create_window(0, 0, window=self.innen, anchor="nw")
        self.innen.bind("<Configure>", lambda _e: self.flaeche.configure(
            scrollregion=self.flaeche.bbox("all")))

        def breite(e):
            self.flaeche.itemconfigure(nr, width=e.width)
            self._umbrechen(e.width)
        self.flaeche.bind("<Configure>", breite)
        self.root.bind_all("<MouseWheel>", self._rad)

    def _rad(self, e):
        # Passt alles hinein, bleibt der Inhalt stehen.
        if self.innen.winfo_height() > self.flaeche.winfo_height():
            self.flaeche.yview_scroll(-1 if e.delta > 0 else 1, "units")

    def _umbrechen(self, breite):
        for w, rand in self.umbruch:
            w.configure(wraplength=max(self.px(80), breite - self.px(rand)))

    # ------------------------------------------------------------ Takt
    def verbinden(self):
        self.stand = self.fehler = None
        self.ankunft = Ankunft()
        self.nummer = self.abfrager.verbinden(self.d["server"],
                                              self.d["schluessel"])

    def takt(self):
        while True:
            try:
                nummer, art, wert = self.abfrager.raus.get_nowait()
            except queue.Empty:
                break
            if nummer == self.nummer:
                self.annehmen(art, wert)
        if self.sendet and not self.gesendet.empty():
            self._geschickt(self.gesendet.get())
        self.zeigen()
        self.uhr = self.root.after(500, self.takt)

    def annehmen(self, art, wert):
        if art == "fehler":
            self.fehler = wert
            return
        self.fehler, self.stand = None, wert
        self.stand_um, self.stand_uhr = time.monotonic(), uhrzeit(time.time())
        neu = self.ankunft.neu([e["name"] for e in wert["online"]],
                               self.stand_um)
        if neu and self.d["melden"]:
            self.melden([e for e in wert["online"] if e["name"] in neu])

    # ---------------------------------------------------------- Zeichnen
    def zeigen(self):
        """Neu gezeichnet wird nur, wenn sich etwas geaendert hat."""
        alter = time.monotonic() - self.stand_um if self.stand else 0.0
        if self.stand and self.fehler and (alter > VERALTET
                                           or self.fehler == "schluessel"):
            self.stand = None          # wer weiss, wer jetzt noch da ist
        bild = self._bild(alter)
        if bild == self.gezeigt:
            return
        self.gezeigt = bild
        self._malen(*bild)

    def _bild(self, alter):
        tx, s = self.tx, self.stand
        if self.fehler:
            status, farbe = tx["f_" + self.fehler], "rot"
            if s:
                status += " (%s)" % (tx["stand"] % self.stand_uhr)
        elif s:
            status = "● " + tx["online"] % len(s["online"])
            farbe = "gruen" if s["online"] else "leise"
        else:
            status, farbe = (tx["verbinde"] if fertig(self.d) else ""), \
                "leise"
        if not s:
            return status, farbe, None, (), ()
        return (status, farbe,
                tuple((e["name"], was(e, tx), seit(e["sekunden"] + alter, tx),
                       e["spielt"]) for e in s["online"]),
                tuple((r["host"], was(dict(r, spielt=True), tx))
                      for r in s["raeume"]),
                tuple((uhrzeit(e["zeit"]), e["name"], ereignis_text(e, tx),
                       e["art"]) for e in s["verlauf"]))

    def _malen(self, status, farbe, online, raeume, verlauf):
        tx, p, tk = self.tx, self.px, self.tk
        self.root.title("(%d) %s" % (len(online), TITEL) if online else TITEL)
        self.lage.configure(text=status, fg=F[farbe])
        oben = self.flaeche.yview()[0]
        for w in self.innen.winfo_children():
            w.destroy()
        self.umbruch = [(self.lage, 130)]
        if online is not None:
            self._ueber(tx["da"])
            if not online:
                self._schild(self.innen, tx["niemand"], "leise").pack(
                    anchor="w", padx=p(16), pady=p(4))
            for name, tut, dauer, spielt in online:
                self._karte(name, tut, dauer, "gruen" if spielt else "akzent")
            if raeume:
                self._ueber(tx["raeume"])
                for host, spiel in raeume:
                    self._karte(host or "?", spiel, "", "gelb")
            self._ueber(tx["zuletzt"])
            if not verlauf:
                self._schild(self.innen, tx["nichts"], "leise").pack(
                    anchor="w", padx=p(16), pady=p(4))
            for zeit, name, text, art in verlauf:
                z = tk.Frame(self.innen, bg=F["bg"])
                z.pack(fill="x", padx=p(16), pady=p(2))
                self._schild(z, "%s   %s" % (zeit, name),
                             "gelb" if art == "erfolg" else "tuerkis", 9).pack(
                                 anchor="w")
                w = self._schild(z, text, "leise", 9)
                w.pack(anchor="w")
                self.umbruch.append((w, 40))
            tk.Frame(self.innen, bg=F["bg"], height=p(10)).pack()
        self._umbrechen(self.flaeche.winfo_width())
        self.innen.update_idletasks()
        self.flaeche.configure(scrollregion=self.flaeche.bbox("all"))
        self.flaeche.yview_moveto(oben)

    def _ueber(self, text):
        self._schild(self.innen, text.upper(), "leise", 8, True).pack(
            anchor="w", padx=self.px(16), pady=(self.px(12), self.px(4)))

    def _karte(self, name, tut, dauer, farbe):
        tk, p = self.tk, self.px
        k = tk.Frame(self.innen, bg=F["karte"])
        k.pack(fill="x", padx=p(14), pady=p(3))
        tk.Frame(k, bg=F[farbe], width=p(4)).pack(side="left", fill="y")
        m = tk.Frame(k, bg=F["karte"])
        m.pack(side="left", fill="both", expand=True, padx=p(10), pady=p(7))
        z = tk.Frame(m, bg=F["karte"])
        z.pack(fill="x")
        # Die Dauer zuerst: Ein langer Name nimmt ihr sonst den Platz.
        self._schild(z, dauer, "leise", 9).pack(side="right")
        self._schild(z, name, groesse=11, fett=True).pack(side="left")
        w = self._schild(m, tut, "leise" if farbe == "akzent" else "text")
        w.pack(anchor="w")
        self.umbruch.append((w, 60))

    # ----------------------------------------------------- Einstellungen
    def einstellungen(self):
        if self.einst:
            return self._einst_zu()
        tk, p, tx = self.tk, self.px, self.tx
        self.rahmen.pack_forget()
        self.unten.pack_forget()
        e = self.einst = tk.Frame(self.root, bg=F["bg"])
        e.pack(fill="both", expand=True, padx=p(16), pady=p(6))
        # Zuerst die Knoepfe unten: Sie bleiben auch im kleinsten Fenster
        # zu sehen.
        z = tk.Frame(e, bg=F["bg"])
        z.pack(side="bottom", fill="x", pady=p(8))
        self._knopf(z, tx["speichern"], self.speichern, True).pack(
            side="left")
        if fertig(self.d):
            self._knopf(z, tx["abbrechen"], self._einst_zu).pack(
                side="left", padx=p(8))
        self.ein_fehler = self._schild(e, "", "rot", 9)
        self.ein_fehler.pack(side="bottom", anchor="w")
        self._schild(e, tx["ein_titel"], groesse=12, fett=True).pack(
            anchor="w", pady=(0, p(6)))

        def feld(name, wert, **kw):
            self._schild(e, name, "leise", 9).pack(anchor="w",
                                                   pady=(p(6), p(2)))
            f = tk.Entry(e, bg=F["feld"], fg=F["text"], relief="flat",
                         insertbackground=F["text"], font=(SCHRIFT, 10),
                         highlightthickness=p(3),
                         highlightbackground=F["feld"],
                         highlightcolor=F["rand"],
                         **kw)
            f.insert(0, wert)
            f.pack(fill="x", ipady=p(2))
            return f
        self.f_server = feld(tx["ein_adresse"], self.d["server"])
        self.f_schluessel = feld(tx["ein_schluessel"], "", show="•")
        lang = [self.ein_fehler]
        if self.d["schluessel"]:
            lang.append(self._schild(e, tx["ein_gemerkt"], "leise", 8))
        lang.append(self._schild(e, tx["ein_hinweis"], "leise", 9))
        for w in lang:
            w.pack(anchor="w", pady=(p(4), 0))
        self._knopf(e, tx["ein_datei"], self.aus_datei).pack(
            anchor="w", pady=(p(10), p(2)))
        lang.append(self._schild(e, tx["ein_datei_hinweis"], "leise", 8))
        lang[-1].pack(anchor="w")
        self.v_vorn = tk.BooleanVar(self.root, self.d["vorn"])
        self.v_melden = tk.BooleanVar(self.root, self.d["melden"])
        for text, var in ((tx["ein_vorn"], self.v_vorn),
                          (tx["ein_melden"], self.v_melden)):
            tk.Checkbutton(
                e, text=text, variable=var, bg=F["bg"], fg=F["text"],
                activebackground=F["bg"], activeforeground=F["text"],
                selectcolor=F["feld"], font=(SCHRIFT, 10), bd=0,
                highlightthickness=0, anchor="w").pack(
                    fill="x", pady=(p(8), 0))
        e.bind("<Configure>", lambda ev: [w.configure(wraplength=ev.width)
                                          for w in lang])
        self.f_server.bind("<Return>", lambda _e: self.speichern())
        self.f_schluessel.bind("<Return>", lambda _e: self.speichern())
        self.f_server.focus_set()

    def aus_datei(self):
        from tkinter import filedialog
        pfad = filedialog.askopenfilename(
            parent=self.root, title=self.tx["ein_datei"],
            filetypes=[("town.json", "*.json")])
        if pfad:
            self.datei_uebernehmen(pfad)

    def datei_uebernehmen(self, pfad):
        neu = einstellungen_lesen(pfad)
        if not fertig(neu):
            self.ein_fehler.configure(text=self.tx["x_datei"])
            return False
        for feld, wert in ((self.f_server, neu["server"]),
                           (self.f_schluessel, neu["schluessel"])):
            feld.delete(0, "end")
            feld.insert(0, wert)
        return self.speichern()

    def speichern(self):
        server = server_saeubern(self.f_server.get())
        schluessel = self.f_schluessel.get().strip() or self.d["schluessel"]
        fehler = None if server else "x_adresse"
        if not fehler and not schluessel_gueltig(schluessel):
            fehler = "x_schluessel"
        neu = dict(self.d, server=server, schluessel=schluessel,
                   vorn=self.v_vorn.get(), melden=self.v_melden.get())
        if not fehler and not einstellungen_schreiben(neu, self.pfad):
            fehler = "x_schreiben"
        if fehler:
            self.ein_fehler.configure(text=self.tx[fehler])
            return False
        anders = self.fehler or any(neu[k] != self.d[k]
                                    for k in ("server", "schluessel"))
        self.d = neu
        self.root.attributes("-topmost", neu["vorn"])
        if anders or not self.nummer:
            self.verbinden()
        self._einst_zu()
        return True

    def _einst_zu(self):
        if not fertig(self.d):
            return
        self.einst.destroy()
        self.einst = None
        self.unten.pack(side="bottom", fill="x", padx=self.px(14),
                        pady=self.px(10))
        self.rahmen.pack(fill="both", expand=True)
        self.zeigen()

    # ----------------------------------------------------------- Hinweis
    def melden(self, leute):
        """Ein kleiner Zettel unten rechts, sechs Sekunden lang. Er nimmt
        dem Programm davor nicht die Tasten weg."""
        tk, p = self.tk, self.px
        self._zettel_weg()
        z = self.zettel = tk.Toplevel(self.root, bg=F["akzent"])
        z.withdraw()
        z.overrideredirect(True)
        z.attributes("-topmost", True)
        m = tk.Frame(z, bg=F["karte"], padx=p(14), pady=p(10))
        m.pack(padx=p(2), pady=p(2))
        for e in leute[:3]:
            self._schild(m, self.tx["kommt"] % e["name"], groesse=11,
                         fett=True).pack(anchor="w")
            self._schild(m, was(e, self.tx), "leise", 9,
                         wraplength=p(280)).pack(anchor="w")
        z.update_idletasks()
        z.geometry("+%d+%d" % (
            z.winfo_screenwidth() - z.winfo_reqwidth() - p(20),
            z.winfo_screenheight() - z.winfo_reqheight() - p(70)))
        z.deiconify()
        for w in (z, m) + tuple(m.winfo_children()):
            w.bind("<Button-1>", lambda _e: self._zettel_weg())
        z.after(6000, lambda: self.zettel is z and self._zettel_weg())

    def _zettel_weg(self):
        if self.zettel:
            self.zettel.destroy()
            self.zettel = None

    def ende(self):
        self.root.after_cancel(self.uhr)
        if self.root.state() == "normal":
            self.d["lage"] = self.root.geometry()
        # Ohne Zugang nichts anlegen; sonst nur die Lage nachtragen.
        if fertig(self.d):
            einstellungen_schreiben(self.d, self.pfad)
        self.root.destroy()


def windows_vorbereiten():
    """Eigenes Symbol in der Taskleiste, scharfe Schrift bei vergroesserter
    Anzeige."""
    if sys.platform != "win32":
        return
    import ctypes
    for tat in (lambda: ctypes.windll.shell32.
                SetCurrentProcessExplicitAppUserModelID("Dragend.TownPC"),
                lambda: ctypes.windll.shcore.SetProcessDpiAwareness(1)):
        try:
            tat()
        except Exception:                                # noqa: BLE001
            pass


def main(argv=()):
    import tkinter as tk
    windows_vorbereiten()
    root = tk.Tk()
    if sys.platform.startswith("linux"):
        import dragend_pc_linux
        dragend_pc_linux.mausrad(root)
    # Dragend PC (1.9) gibt seine Sprache mit
    App(root, argv[0] if argv and argv[0] in TEXTE else None)
    root.mainloop()


if __name__ == "__main__":
    main(sys.argv[1:])
