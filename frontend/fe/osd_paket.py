# -*- coding: utf-8 -*-
"""Das Dragend-OSD (Beta) einrichten, aktualisieren und entfernen (Build 467).

Dragend gibt es in zwei Varianten:

    Skript       wie bisher: Dragend startet ueber dem Menue des MiSTer.
    Dragend-OSD  Beta: Dragend ersetzt das Menue, mit eigenem Hauptprogramm.

Im Paket liegt das OSD im Ordner dragend_osd/, NICHT unter Scripts/: Von dort
kopiert jeder Installer alles auf die Karte, auch ein aelterer, der von der
Wahl nichts weiss.

Aufgerufen von den Installern, von Scripts/Frontend_OSD_Beta.sh und von
Frontend_Uninstall.sh, immer mit dem Code des NEUEN Pakets:

    osd_paket.py frage     --quelle <Paket>   vor dem Kopieren: welche Variante?
    osd_paket.py anwenden  --quelle <Paket>   danach: einrichten/aktualisieren
    osd_paket.py verwalten                    aus dem Scripts-Menue
    osd_paket.py entfernen                    alles zuruecknehmen

/media/fat/MiSTer und /media/fat/menu.rbf fasst hier nichts an. Ein Fehler
bricht nie die Installation ab: Dragend selbst ist davon unabhaengig.

Nur Standard-Python, ohne frontend.py und ohne andere Module aus fe/.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import filecmp
import os
import re
import select
import shutil
import subprocess
import sys
import time

NAME = "dragend_osd"
SKRIPTE = tuple("Dragend_OSD_%s.sh" % n for n in (
    "Autostart", "Bench", "Roehre", "Sofort", "Test", "Vorfuehrung"))
# Rueckgabewerte fuer die Skripte
OK, INSTALLIEREN, NEUSTART = 0, 10, 11
FRAGE_SEKUNDEN = 60
MARKE = b"dragend_osd/wechsel.sh"       # die Zeile in user-startup.sh
VER = re.compile(rb"\$VER:(\d{6})")


class Fehler(Exception):
    """Mit deutschem und englischem Text"""

    def __init__(self, de, en):
        super().__init__(de)
        self.de, self.en = de, en


class Ort:
    """Alle Pfade, damit Tests und der Offline-Installer woanders arbeiten
    koennen als in /media/fat."""

    def __init__(self, wurzel="/media/fat"):
        self.wurzel = wurzel
        self.osd = os.path.join(wurzel, NAME)
        self.frontend = os.path.join(wurzel, "frontend")
        self.scripts = os.path.join(wurzel, "Scripts")
        self.original = os.path.join(wurzel, "MiSTer")
        self.startup = os.path.join(wurzel, "linux", "user-startup.sh")
        self.ini = os.path.join(wurzel, "MiSTer.ini")
        self.wahl = os.path.join(self.frontend, "osd_wahl")

    def osd_da(self):
        return all(os.path.isfile(os.path.join(self.osd, n))
                   for n in ("MiSTer", "wechsel.sh"))


# ---------------------------------------------------------------------------
# Sprache
# ---------------------------------------------------------------------------
def sprache(ort):
    """"de", "en" oder None: beim allerersten Installieren steht noch nichts
    fest, dann kommt beides."""
    try:
        with open(os.path.join(ort.frontend, "language")) as f:
            s = f.read().strip()
    except OSError:
        return None
    return s if s in ("de", "en") else "en"


def sagen(ort, de, en):
    s = sprache(ort)
    if s != "en":
        print(de)
    if s != "de":
        print(en)
    sys.stdout.flush()


# ---------------------------------------------------------------------------
# Fassungen
# ---------------------------------------------------------------------------
def version_von(pfad):
    """Das Datum im Hauptprogramm, etwa "261203", oder None"""
    try:
        with open(pfad, "rb") as f:
            m = VER.search(f.read())
    except OSError:
        return None
    return m.group(1).decode("ascii") if m else None


def fassung(ordner):
    """("Beta 2", "261203") aus version.txt, sonst ("?", None)"""
    try:
        with open(os.path.join(ordner, "version.txt"), encoding="utf-8") as f:
            z = f.read().split("\n")
        return z[0].strip() or "?", (z[1].strip() if len(z) > 1 else "") or None
    except (OSError, UnicodeDecodeError):
        return "?", None


def datum(v, lang):
    """"261203" -> "03.12.2026" oder "2026-12-03" """
    j, m, t = "20" + v[:2], v[2:4], v[4:6]
    return "%s.%s.%s" % (t, m, j) if lang == "de" else "%s-%s-%s" % (j, m, t)


def original_neuer(ort):
    """Ist das Hauptprogramm des MiSTer neuer als das, auf dem das
    Dragend-OSD aufbaut? -> (unsere, seine) oder None.

    Das Hauptprogramm ist gut 2 MB gross. Gelesen wird es deshalb nur, wenn
    es sich geaendert hat, das Ergebnis steht in original_stand."""
    unsere = fassung(ort.osd)[1] or version_von(os.path.join(ort.osd, "MiSTer"))
    try:
        st = os.stat(ort.original)
    except OSError:
        return None
    kennung = "%d %d" % (st.st_size, st.st_mtime_ns)
    merk = os.path.join(ort.osd, "original_stand")
    seine = None
    try:
        with open(merk) as f:
            z = f.read().split("\n")
        if z[0] == kennung:
            seine = z[1]
    except (OSError, IndexError, UnicodeDecodeError):
        pass
    if seine is None:
        seine = version_von(ort.original) or ""
        try:
            with open(merk, "w") as f:
                f.write(kennung + "\n" + seine)
        except OSError:
            pass
    if not unsere or not seine or seine <= unsere:
        return None
    return unsere, seine


def neuer_text(paar, lang):
    unsere, seine = (datum(v, lang) for v in paar)
    if lang == "de":
        return ("Das Hauptprogramm deines MiSTer ist neuer (%s) als das im "
                "Dragend-OSD (%s). Es läuft weiter, nur Neuerungen des MiSTer "
                "fehlen darin, bis ein neues Dragend-OSD kommt." %
                (seine, unsere))
    return ("The main program of your MiSTer is newer (%s) than the one in "
            "the Dragend OSD (%s). It keeps working, only new MiSTer features "
            "are missing until a new Dragend OSD is released." %
            (seine, unsere))


def warnen(ort):
    paar = original_neuer(ort)
    if paar:
        print()
        de = neuer_text(paar, "de").replace("ä", "ae")     # Konsole
        sagen(ort, _umbruch("HINWEIS: " + de),
              _umbruch("NOTE: " + neuer_text(paar, "en")))
    return paar


def _umbruch(text, breite=72):
    zeilen, z = [], ""
    for w in text.split():
        if z and len(z) + 1 + len(w) > breite:
            zeilen.append(z)
            z = w
        else:
            z = (z + " " + w).strip()
    return "\n".join(zeilen + [z])


# ---------------------------------------------------------------------------
# Fragen, mit Tastatur oder Pad (in Skripten uebersetzt der MiSTer das Pad in
# Pfeiltasten, Enter und Esc)
# ---------------------------------------------------------------------------
class Tasten:
    """Liest einzelne Tasten vom Bildschirm, an dem gerade jemand sitzt.
    Ohne einen solchen (OSError) wird nicht gefragt."""

    def __enter__(self):
        import termios
        import tty
        self.termios = termios
        try:
            self.fd = os.open("/dev/tty", os.O_RDWR)
            self.eigen = True
        except OSError:
            if not (sys.stdin and sys.stdin.isatty()):
                raise
            self.fd, self.eigen = sys.stdin.fileno(), False
        self.alt = termios.tcgetattr(self.fd)
        tty.setcbreak(self.fd)
        # was vorher schon getippt wurde, ist keine Antwort
        termios.tcflush(self.fd, termios.TCIFLUSH)
        return self

    def __exit__(self, *a):
        self.termios.tcsetattr(self.fd, self.termios.TCSADRAIN, self.alt)
        if self.eigen:
            os.close(self.fd)

    def _da(self, sek):
        return bool(select.select([self.fd], [], [], sek)[0])

    def holen(self, sek):
        """"hoch", "runter", "ok", "zurueck", eine Ziffer, "" oder None, wenn
        in dieser Zeit nichts kam"""
        if not self._da(sek):
            return None
        b = os.read(self.fd, 1)
        if b == b"\x1b":
            # eine Pfeiltaste sind drei Zeichen, sie kommen kurz nacheinander
            while len(b) < 3 and self._da(0.1):
                b += os.read(self.fd, 1)
        return deuten(b)


def deuten(b):
    if b in (b"\r", b"\n"):
        return "ok"
    if b in (b"\x1b", b"q", b"Q"):
        return "zurueck"
    if len(b) == 3 and b[:1] == b"\x1b":
        return {b"A": "hoch", b"D": "hoch", b"B": "runter",
                b"C": "runter"}.get(b[2:], "")
    if b.isdigit():
        return b.decode("ascii")
    return ""


def waehlen(ort, zeilen, vorgabe=0, sekunden=FRAGE_SEKUNDEN, tasten=Tasten,
            uhr=time.monotonic):
    """Eine Auswahl: Pfeile und Enter oder die Ziffer. -> (Stelle, bewusst).
    Bei Esc oder nach Ablauf der Zeit gilt die Vorgabe, bewusst ist False."""
    lang = sprache(ort)
    stelle = vorgabe
    fuss = {"de": "Hoch/Runter und Enter. In %d s gilt Nummer %d.",
            "en": "Up/down and Enter. Number %d is used in %d s."}

    def malen(rest, nochmal):
        raus = "\033[%dA" % (len(zeilen) + 1) if nochmal else ""
        for i, z in enumerate(zeilen):
            raus += "\r\033[K%s %d  %s\n" % (" >" if i == stelle else "  ",
                                             i + 1, z)
        raus += "\r\033[K" + (fuss["de"] % (rest, vorgabe + 1)
                              if lang == "de" else
                              fuss["en"] % (vorgabe + 1, rest)) + "\n"
        sys.stdout.write(raus)
        sys.stdout.flush()

    ende, bewusst, war = uhr() + sekunden, False, None
    with tasten() as t:
        while True:
            rest = max(0, int(ende - uhr() + 0.999))
            if (rest, stelle) != war:
                malen(rest, war is not None)
                war = (rest, stelle)
            if rest <= 0:
                stelle = vorgabe
                break
            taste = t.holen(min(1.0, max(0.05, ende - uhr())))
            if taste is None or taste == "":
                continue
            if taste == "ok":
                bewusst = True
                break
            if taste == "zurueck":
                stelle = vorgabe
                break
            if taste in ("hoch", "runter"):
                stelle = (stelle + (1 if taste == "runter" else -1)) \
                    % len(zeilen)
                ende = uhr() + sekunden     # da ist jemand
            elif 1 <= int(taste) <= len(zeilen):
                stelle, bewusst = int(taste) - 1, True
                break
        malen(max(0, int(ende - uhr())), True)
    return stelle, bewusst


def wahl_lesen(ort):
    try:
        with open(ort.wahl) as f:
            w = f.read().strip()
    except OSError:
        return None
    return w if w in ("osd", "skript") else None


def wahl_merken(ort, was):
    """"skript": nicht wieder fragen. "osd": ein Auftrag, der nach dem
    Einrichten erledigt ist. Wer den Ordner spaeter von Hand loescht, bekommt
    das OSD so nicht beim naechsten Update ungefragt zurueck."""
    try:
        if was is None:
            os.remove(ort.wahl)
            return
        os.makedirs(ort.frontend, exist_ok=True)
        with open(ort.wahl, "w") as f:
            f.write(was + "\n")
    except OSError:
        pass


BESCHREIBUNG = (
    "Dragend-OSD (Beta): Dragend ersetzt das Menue des MiSTer. Nach dem\n"
    "Einschalten kommt gleich Dragend, das MiSTer-Menue hat Dragends\n"
    "Aussehen, und auf Wunsch laufen HDMI und Roehre gleichzeitig.\n"
    "Das Original bleibt auf der Karte und springt ein, wenn etwas\n"
    "schiefgeht. Es ist noch neu und auf wenigen Geraeten geprueft.",
    "Dragend OSD (beta): Dragend replaces the MiSTer menu. After power-on\n"
    "you are in Dragend right away, the MiSTer menu looks like Dragend, and\n"
    "HDMI and a CRT can run at the same time if you like.\n"
    "The original stays on the card and takes over if something goes wrong.\n"
    "It is still new and tested on few devices.")


def frage(ort, quelle, tasten=Tasten):
    """Vor dem Kopieren. Gefragt wird nur, wer sich noch nicht entschieden
    hat, und nur, wenn jemand antworten kann."""
    if not os.path.isfile(os.path.join(quelle, NAME, "MiSTer")):
        return
    if ort.osd_da() or wahl_lesen(ort):
        return
    lang = sprache(ort)
    print()
    sagen(ort, "Wie soll Dragend laufen?\n\n" + BESCHREIBUNG[0] + "\n",
          "How should Dragend run?\n\n" + BESCHREIBUNG[1] + "\n")
    normal = {"de": "Normal, wie bisher (empfohlen)",
              "en": "Normal, as before (recommended)",
              None: "Normal (empfohlen / recommended)"}[lang]
    osd = {"de": "Dragend-OSD (Beta)", "en": "Dragend OSD (beta)",
           None: "Dragend-OSD (Beta)"}[lang]
    try:
        stelle, bewusst = waehlen(ort, [normal, osd], tasten=tasten)
    except Exception:                                    # noqa: BLE001
        # niemand da, der antworten kann (etwa ohne Terminal per SSH)
        sagen(ort, "Keine Eingabe moeglich, es bleibt bei der normalen "
              "Variante.", "No input possible, using the normal variant.")
        return
    if stelle == 1:
        wahl_merken(ort, "osd")
    elif bewusst:
        wahl_merken(ort, "skript")
    if stelle == 0:
        sagen(ort, "Normal. Spaeter wechseln: Scripts -> Frontend_OSD_Beta",
              "Normal. Switch later: Scripts -> Frontend_OSD_Beta")
    else:
        sagen(ort, "Das Dragend-OSD wird mit eingerichtet.",
              "The Dragend OSD will be set up as well.")


# ---------------------------------------------------------------------------
# Einrichten
# ---------------------------------------------------------------------------
def dateien(ordner):
    """Alles im Paket, ohne den Unterordner Scripts"""
    raus = []
    for wo, unter, namen in os.walk(ordner):
        rel = os.path.relpath(wo, ordner)
        unter[:] = sorted(u for u in unter if u != "__pycache__"
                          and not (rel == "." and u == "Scripts"))
        raus += [os.path.normpath(os.path.join(rel, n)).replace(os.sep, "/")
                 for n in sorted(namen) if not n.endswith(".pyc")]
    return raus


def ausfuehrbar(starter, haupt):
    """Laesst sich beides auf diesem Geraet ueberhaupt starten? Der Starter
    hat dafuer einen Probelauf. Das Hauptprogramm wird nicht gestartet: der
    Lader von Linux zaehlt nur auf, welche Bibliotheken es braucht."""
    try:
        os.chmod(starter, 0o755)
        os.chmod(haupt, 0o755)
        r = subprocess.run([starter, "--probe"], stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=20)
        if r.stdout.strip() != b"dragend-starter 1":
            return False
        r = subprocess.run(["/lib/ld-linux-armhf.so.3", "--list", haupt],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=20)
        return r.returncode == 0 and b"not found" not in r.stdout
    except (OSError, subprocess.SubprocessError):
        return False


def _weg(pfad):
    try:
        if os.path.isdir(pfad) and not os.path.islink(pfad):
            shutil.rmtree(pfad, ignore_errors=True)
        else:
            os.remove(pfad)
    except OSError:
        pass


def _daneben(von, nach):
    """Neben die alte Datei schreiben und umbenennen: Sie ist vielleicht
    gerade in Benutzung, und ein Abbruch laesst nie eine halbe zurueck."""
    neu = nach + ".__neu__"
    try:
        shutil.copyfile(von, neu)
        if not filecmp.cmp(von, neu, shallow=False):
            raise OSError("%s: Kopie stimmt nicht" % os.path.basename(nach))
        try:
            os.chmod(neu, 0o755)
        except OSError:
            pass
        os.replace(neu, nach)
    except OSError:
        _weg(neu)
        raise


def kopieren(ort, quelle, pruefen=ausfuehrbar):
    """Das Paket nach dragend_osd/. Erst ganz daneben, dann pruefen, dann
    Datei fuer Datei umbenennen. Schalter und Messwerte im Ordner bleiben."""
    q = os.path.join(quelle, NAME)
    liste = dateien(q)
    gross = sum(os.path.getsize(os.path.join(q, n)) for n in liste)
    lager = os.path.join(ort.osd, "neu")
    os.makedirs(ort.osd, exist_ok=True)
    _weg(lager)
    try:
        frei = shutil.disk_usage(ort.osd).free
    except OSError:
        frei = None         # nicht zu erfahren: dann zeigt es das Kopieren
    if frei is not None and frei < gross * 2 + (8 << 20):
        raise Fehler("Auf der SD-Karte ist zu wenig Platz.",
                     "There is not enough space on the SD card.")
    try:
        for n in liste:
            z = os.path.join(lager, n)
            os.makedirs(os.path.dirname(z), exist_ok=True)
            shutil.copyfile(os.path.join(q, n), z)
            if not filecmp.cmp(os.path.join(q, n), z, shallow=False):
                raise OSError("%s: Kopie stimmt nicht" % n)
        if not pruefen(os.path.join(lager, "starter"),
                       os.path.join(lager, "MiSTer")):
            raise Fehler("Das Hauptprogramm des Dragend-OSD laeuft auf diesem "
                         "Geraet nicht.\nBitte zuerst Update All ausfuehren.",
                         "The main program of the Dragend OSD does not run on "
                         "this device.\nPlease run Update All first.")
        # das Hauptprogramm zuletzt: osd_da() sagt erst dann ja
        for n in sorted(liste, key=lambda n: n in ("wechsel.sh", "MiSTer")):
            z = os.path.join(ort.osd, n)
            os.makedirs(os.path.dirname(z), exist_ok=True)
            os.replace(os.path.join(lager, n), z)
    finally:
        _weg(lager)
    # was Python aus den alten Fassungen uebersetzt hat
    _weg(os.path.join(ort.osd, "__pycache__"))
    for n in liste:
        if n.endswith(".py"):
            _weg(os.path.join(ort.osd, n + "c"))
    # Sofortstart: dort liegt eine Kopie des Starters
    for n in ("MiSTer", "ruht"):
        z = os.path.join(ort.osd, "start", n)
        if os.path.exists(z):
            _daneben(os.path.join(ort.osd, "starter"), z)
    os.makedirs(ort.scripts, exist_ok=True)
    for n in SKRIPTE:
        _daneben(os.path.join(q, "Scripts", n), os.path.join(ort.scripts, n))


def skript(ort, name):
    """Eines der Skripte ohne Wartezeit rufen -> hat es geklappt?"""
    try:
        r = subprocess.run(
            ["bash", os.path.join(ort.scripts, name)], timeout=60,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=dict(os.environ, DOSD_STILL="1", DOSD_WURZEL=ort.wurzel))
    except (OSError, subprocess.SubprocessError) as e:
        print("  %s" % e)
        return False
    if r.returncode:
        print("  " + r.stdout.decode("utf-8", "replace").strip())
    return r.returncode == 0


def anwenden(ort, quelle, pruefen=ausfuehrbar):
    """Nach dem Kopieren von Dragend. -> True, wenn etwas eingerichtet wurde"""
    if not os.path.isfile(os.path.join(quelle, NAME, "MiSTer")):
        return False
    schon, ordner_da = ort.osd_da(), os.path.isdir(ort.osd)
    if not schon and wahl_lesen(ort) != "osd":
        return False
    name = fassung(os.path.join(quelle, NAME))[0]
    print()
    if schon:
        sagen(ort, "Aktualisiere das Dragend-OSD (%s) ..." % name,
              "Updating the Dragend OSD (%s) ..." % name)
    else:
        sagen(ort, "Richte das Dragend-OSD ein (%s) ..." % name,
              "Setting up the Dragend OSD (%s) ..." % name)
    try:
        kopieren(ort, quelle, pruefen)
    except Fehler as e:
        sagen(ort, "Dragend-OSD: " + e.de, "Dragend OSD: " + e.en)
    except (OSError, shutil.Error) as e:
        sagen(ort, "Dragend-OSD: Kopieren ging nicht: %s" % e,
              "Dragend OSD: copying failed: %s" % e)
    else:
        wahl_merken(ort, None)
        if not schon and not os.path.exists(os.path.join(ort.osd, "autostart")):
            if not skript(ort, "Dragend_OSD_Autostart.sh"):
                sagen(ort, "Der Autostart liess sich nicht einschalten. Von "
                      "Hand: Scripts -> Dragend_OSD_Autostart",
                      "The autostart could not be switched on. By hand: "
                      "Scripts -> Dragend_OSD_Autostart")
        if schon:
            sagen(ort, "Das Dragend-OSD ist aktuell. Deine Schalter bleiben.",
                  "The Dragend OSD is up to date. Your switches are kept.")
        else:
            sagen(ort, "Das Dragend-OSD startet ab dem naechsten Einschalten.\n"
                  "Zurueck zum Original: Scripts -> Frontend_OSD_Beta",
                  "The Dragend OSD starts from the next power-on.\n"
                  "Back to the original: Scripts -> Frontend_OSD_Beta")
        warnen(ort)
        return True
    if schon:
        sagen(ort, "Es bleibt bei der bisherigen Fassung.",
              "The previous version stays in place.")
    else:
        # Kein halber Ordner, und beim naechsten Mal wird wieder gefragt
        wahl_merken(ort, None)
        if not ordner_da:
            _weg(ort.osd)
        sagen(ort, "Dragend laeuft ganz normal, ohne das Dragend-OSD.",
              "Dragend works as usual, without the Dragend OSD.")
    return False


# ---------------------------------------------------------------------------
# Zurueck
# ---------------------------------------------------------------------------
def laeuft(ort, proc="/proc"):
    """Laeuft der MiSTer gerade mit unserem Hauptprogramm?"""
    try:
        nummern = [d for d in os.listdir(proc) if d.isdigit()]
    except OSError:
        return False
    for d in nummern:
        try:
            if os.readlink("%s/%s/exe" % (proc, d)).startswith(
                    ort.osd + "/MiSTer"):
                return True
        except OSError:
            pass
    return False


def startzeile_weg(ort):
    """Unsere Zeile aus user-startup.sh, alle anderen Byte fuer Byte gleich"""
    try:
        with open(ort.startup, "rb") as f:
            alt = f.read()
    except OSError:
        return
    neu = b"".join(z for z in alt.splitlines(True) if MARKE not in z)
    if neu == alt:
        return
    tmp = ort.startup + ".__neu__"
    with open(tmp, "wb") as f:
        f.write(neu)
        f.flush()
        os.fsync(f.fileno())
    try:
        shutil.copymode(ort.startup, tmp)
    except OSError:
        pass
    os.replace(tmp, ort.startup)


def ini_weg(ort):
    """Den Block des Sofortstarts aus der MiSTer.ini -> hat es geklappt?"""
    helfer = os.path.join(ort.osd, "ini_zeile.py")
    if not os.path.isfile(helfer) or not os.path.isfile(ort.ini):
        return True
    try:
        r = subprocess.run([sys.executable or "python3", helfer, "aus"],
                           timeout=30, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           env=dict(os.environ, DOSD_INI=ort.ini))
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def entfernen(ort):
    """-> (etwas entfernt, lief es gerade)"""
    if not os.path.isdir(ort.osd) or os.path.islink(ort.osd):
        wahl_merken(ort, "skript" if os.path.isdir(ort.frontend) else None)
        return False, False
    lief = laeuft(ort)
    if not ini_weg(ort):
        # Ohne den Ordner bleibt die Zeile ohne Wirkung
        sagen(ort, "Die Zeile main=dragend_osd/start/MiSTer in der MiSTer.ini "
              "liess sich nicht entfernen. Sie stoert nicht.",
              "The line main=dragend_osd/start/MiSTer in MiSTer.ini could not "
              "be removed. It does no harm.")
    try:
        startzeile_weg(ort)
    except OSError as e:
        sagen(ort, "user-startup.sh: %s. Die Zeile stoert nicht." % e,
              "user-startup.sh: %s. The line does no harm." % e)
    for n in SKRIPTE:
        _weg(os.path.join(ort.scripts, n))
    _weg(ort.osd)
    wahl_merken(ort, "skript")
    return True, lief


# ---------------------------------------------------------------------------
# Der Schalter unter System > Start & Updates (Build 478)
#
# NUTZERWUNSCH: "können wir noch einbauen das man das dragend osd per schalter
# unter system an und aus machen kann? wer es testen will ?"
#
# Bis dahin standen Schalter nur im Menue, wenn das Dragend-OSD schon lief.
# Geschaltet wird weiter mit seinen eigenen Skripten.
# ---------------------------------------------------------------------------
# Solange eines davon laeuft, bleibt seine Ausgabe vorn (Build 486)
BLEIBT_VORN = frozenset("Frontend_%s.sh" % n for n in (
    "Install", "Install_Remote", "Update", "Rueckfall", "OSD_Beta"))


# Dragends Lebenszeichen und die Konsole des Skripts (Build 495)
#
# NUTZER: "beim updaten wenn ich im osd modus bin ... kommt der login prompt".
# Am Geraet mitgeschnitten: Der Installer loeschte als Erstes die Sperrdatei.
# In der ersten Minute sieht das Hauptprogramm jede Sekunde nach, ob Dragend
# noch da ist (dragend_lebt() in dragend_osd.patch). Ohne Sperrdatei zeigte es
# sein Menue, und skript_vorn() holte danach tty1 mit dem Login nach vorn
# statt tty3 mit dem Installer: Auch das Umschalten fragt nach Dragend.
SPERRE = "/tmp/frontend.lock"
TOR = "/tmp/dragend_osd.sock"
KONSOLE_VORN = "/sys/class/tty/tty0/active"


def lebenszeichen(pid, sperre=SPERRE):
    """Fehlt die Sperrdatei, legt sie Dragend wieder hin -> fehlte sie?"""
    if os.path.exists(sperre):
        return False
    try:
        with open(sperre + ".neu", "w") as f:
            f.write(str(pid))
        os.replace(sperre + ".neu", sperre)     # nie halb zu sehen
    except OSError:
        return False
    return True


def _stat(pid, proc="/proc"):
    """Felder aus /proc/<pid>/stat ab dem Zustand (der Name davor darf
    Leerzeichen und Klammern enthalten)"""
    with open("%s/%s/stat" % (proc, pid), "rb") as f:
        return f.read().rpartition(b")")[2].split()


def konsole_von(pid, proc="/proc"):
    """Auf welcher Konsole laeuft ein Programm? tty3 -> 3, sonst 0"""
    try:
        nr = int(_stat(pid, proc)[4])
    except (OSError, ValueError, IndexError):
        return 0
    platz = nr & 0xFF
    return platz if (nr >> 8) == 4 and platz < 64 else 0


def konsole_holen(vt, aktiv=KONSOLE_VORN, tty0="/dev/tty0"):
    """Diese Konsole nach vorn -> musste umgeschaltet werden?"""
    with open(aktiv) as f:
        if f.read().strip() == "tty%d" % vt:
            return False
    import fcntl
    fd = os.open(tty0, os.O_RDWR | getattr(os, "O_NOCTTY", 0))
    try:
        fcntl.ioctl(fd, 0x4B3A, 0)      # KDSETMODE: aus dem Grafikmodus
        fcntl.ioctl(fd, 0x5606, vt)     # laesst der Kernel nicht wechseln
    finally:
        os.close(fd)
    return True


def aufrufer_retten(proc="/proc", sperre=SPERRE, tor=TOR, holen=konsole_holen):
    """Beim Update auf diesen Build laeuft noch der alte Installer, der die
    Sperrdatei loescht. Dieses Modul kommt aber schon aus dem neuen Paket:
    Dragends Lebenszeichen zurueck und die Konsole nach vorn.
    -> was gemacht wurde"""
    if not os.path.exists(tor) or os.path.exists(sperre):
        return ""
    pid = os.getpid() if proc == "/proc" else "self"
    vt = konsole_von(pid, proc)
    if vt < 3:
        return ""                       # nicht aus Dragend gestartet
    for _ in range(6):
        pid = int(_stat(pid, proc)[1])
        if pid <= 1:
            return ""
        with open("%s/%d/cmdline" % (proc, pid), "rb") as f:
            if b"frontend.py" in f.read():
                lebenszeichen(pid, sperre)
                holen(vt)
                return "Dragend %d, Konsole %d" % (pid, vt)
    return ""


def skript_vorn(draht, vt=0):
    """Liegt das Menue des Dragend-OSD ueber einem laufenden Skript von
    Dragend, kommt das Skript wieder nach vorn. -> was gemacht wurde, sonst
    "".

    NUTZER, nach "Jetzt" im Update-Hinweis: "auf einmal war ich im unseren
    osd und nix mehr passierte". Eine Menue-Taste (F12) legt das Menue ueber
    die Konsole, und der Installer wartet dahinter auf eine Taste.

    draht: tafel.Draht, die Leitung zum Hauptprogramm. Unter dem originalen
    antwortet niemand, dann passiert nichts.
    vt (Build 495): die Konsole des Skripts. Danach steht wirklich sie vorn
    und nicht die mit dem Login."""
    stand = draht.frage("stand", 0.3)
    if stand not in ("bild", "ueber", "menue"):
        return ""           # ein anderes Skript, ein Kern, oder niemand da
    was = []
    wort = {"ueber": "zu", "menue": "bild"}.get(stand)
    if wort:
        was.append("%s -> %s" % (stand, draht.frage(wort, 0.5)
                                 or "keine Antwort"))
    if vt >= 3 and konsole_holen(vt):
        was.append("Konsole %d geholt" % vt)
    return ", ".join(was)


_laeuft = {}


def menue_stand(ort):
    """"fehlt", "an" oder "aus": laeuft es gerade? Aendern kann sich das nur
    mit einem Neustart von Dragend, deshalb einmal nachgesehen."""
    if not ort.osd_da():
        return "fehlt"
    if ort.osd not in _laeuft:
        _laeuft[ort.osd] = laeuft(ort)
    return "an" if _laeuft[ort.osd] else "aus"


def autostart(ort, an):
    """Beim Einschalten starten oder nicht -> ist es jetzt so?"""
    datei = os.path.join(ort.osd, "autostart")
    if os.path.exists(datei) != an:
        skript(ort, "Dragend_OSD_Autostart.sh")
    return os.path.exists(datei) == an


def umschalten(ort, an, dauerhaft=True):
    """-> True: Dragend startet gleich neu, unter dem anderen Menue. Sonst
    bleibt alles, wie es war."""
    datei = os.path.join(ort.osd, "autostart")
    sofort = os.path.join(ort.osd, "start", "MiSTer")
    war, war_sofort = os.path.exists(datei), os.path.exists(sofort)
    # Autostart aus nimmt den Sofortstart mit. Der Merker bringt ihn beim
    # naechsten Einschalten zurueck (am Geraet aufgefallen).
    merker = os.path.join(ort.osd, "sofort_merker")
    if dauerhaft:
        if not autostart(ort, an):
            return False
        if an and os.path.exists(merker) and not war_sofort:
            skript(ort, "Dragend_OSD_Sofort.sh")
    if (menue_stand(ort) == "an") == an or skript(ort,
                                                  "Dragend_OSD_Test.sh"):
        if dauerhaft:
            if not an and war_sofort:
                with open(merker, "w"):
                    pass
            elif an:
                _weg(merker)
        return True
    if dauerhaft:
        autostart(ort, war)
        if war_sofort and not os.path.exists(sofort):
            skript(ort, "Dragend_OSD_Sofort.sh")
    return False


def verwalten(ort, tasten=Tasten):
    """Scripts -> Frontend_OSD_Beta: einrichten oder zurueck zum Original"""
    da = ort.osd_da()
    if da:
        name = fassung(ort.osd)[0]
        sagen(ort, "Das Dragend-OSD ist eingerichtet (%s)." % name,
              "The Dragend OSD is installed (%s)." % name)
        warnen(ort)
        print()
        sagen(ort, "Entfernen nimmt alles zurueck: den Ordner dragend_osd, "
              "seine Skripte,\ndie Startzeile und den Eintrag in der "
              "MiSTer.ini. Dragend selbst, deine\nSpiele und Einstellungen "
              "bleiben. Danach startet der MiSTer neu.\n",
              "Removing it takes everything back: the folder dragend_osd, its "
              "scripts,\nthe start line and the entry in MiSTer.ini. Dragend "
              "itself, your games\nand settings stay. The MiSTer restarts "
              "afterwards.\n")
        zeilen = {"de": ["Nichts aendern", "Zurueck zum Original (entfernen)"],
                  "en": ["Change nothing", "Back to the original (remove)"]}
    else:
        sagen(ort, BESCHREIBUNG[0] + "\n\nZum Einrichten laeuft die "
              "Installation von Dragend einmal durch (Internet noetig).\n",
              BESCHREIBUNG[1] + "\n\nTo set it up, the Dragend installer runs "
              "once (internet needed).\n")
        zeilen = {"de": ["Nichts aendern", "Dragend-OSD (Beta) einrichten"],
                  "en": ["Change nothing", "Set up the Dragend OSD (beta)"]}
    try:
        stelle, _ = waehlen(ort, zeilen[sprache(ort) or "en"], tasten=tasten)
    except Exception:                                    # noqa: BLE001
        sagen(ort, "Keine Eingabe moeglich, nichts geaendert.",
              "No input possible, nothing changed.")
        return OK
    if stelle != 1:
        sagen(ort, "Nichts geaendert.", "Nothing changed.")
        return OK
    if not da:
        wahl_merken(ort, "osd")
        return INSTALLIEREN
    entfernen(ort)
    sagen(ort, "Das Dragend-OSD ist entfernt.", "The Dragend OSD is removed.")
    return NEUSTART


def main(argv):
    was = argv[0] if argv else ""
    a = {"--quelle": "", "--wurzel": "/media/fat"}
    rest = argv[1:]
    for i in range(0, len(rest) - 1, 2):
        if rest[i] in a:
            a[rest[i]] = rest[i + 1]
    ort = Ort(a["--wurzel"])
    if was in ("frage", "anwenden"):
        try:
            aufrufer_retten()
        except Exception:                                # noqa: BLE001
            pass                # nur Anzeige, das Update geht vor
    if was == "frage":
        frage(ort, a["--quelle"])
        return OK
    if was == "anwenden":
        anwenden(ort, a["--quelle"])
        return OK
    if was == "verwalten":
        return verwalten(ort)
    if was == "entfernen":
        weg, lief = entfernen(ort)
        if weg:
            sagen(ort, "Dragend-OSD entfernt.", "Dragend OSD removed.")
        return NEUSTART if lief else OK
    print("osd_paket.py frage|anwenden|verwalten|entfernen "
          "[--quelle Paket] [--wurzel /media/fat]")
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(1)
