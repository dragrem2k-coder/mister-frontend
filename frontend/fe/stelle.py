# -*- coding: utf-8 -*-
"""Sofort weiterspielen (Build 470): die Stelle merken, an der man aufhoert.

NUTZERWUNSCH: "Sofort weiterspielen mit Screenshot interessiert mich sehr".
Wer ein Spiel ueber Dragend verlaesst (Pad-Kombination, Esc), soll beim
naechsten Mal genau dort weitermachen, auch wenn der MiSTer aus war - mit
dem letzten Bild des Spiels daneben.

WIE ES GEHT, am Geraet gemessen (27.12.2026, claude/MESSUNG_WEITERSPIELEN.md):
MiSTer-Cores mit Savestates speichern auf Alt+F4 in Platz 4 und laden ihn
mit F4. MiSTer schreibt ihn nach savestates/<Core>/<Spiel>_4.ss und liest
ihn beim Start des Spiels wieder ein. Dragend drueckt die Tasten ueber
seine virtuelle Tastatur.

PLATZ 4 VON 4, UND NUR, WENN ER FREI IST. Liegt dort ein Savestate, den
Dragend nicht selbst angelegt hat, bleibt er unangetastet und es wird
nichts gemerkt. Erkannt wird das am Inhalt (abdruck()) und nicht an der
Uhrzeit: Die Uhr des MiSTer springt nach dem Start.

DAS BILD kommt aus dem Speicher des Scalers (0x20000000), nicht ueber den
Screenshot-Befehl: 5 ms, keine Einblendung im Spiel. Ein grober Fingerabdruck
davon (signatur()) sagt nach dem Laden, ob es geklappt hat. Zu frueh
gedrueckt verpufft die Taste naemlich ohne jede Meldung.

WAS NICHT GEHT: N64 (im Core abgeschaltet), Virtual Boy (Bild bleibt nach
dem Laden schwarz), Mega Drive, PC Engine, Arcade und alle anderen Cores
ohne Savestates. Im Hardcore-Modus von RetroAchievements sperrt der RA-Core
das Laden; der Standard-Core nimmt dieselbe Stelle, nur ohne Erfolge.
"""
import hashlib
import json
import mmap
import os
import re
import struct
import threading
import time
import zlib

from fe import atomar as ATOMAR
from fe.eigen import _core, _norm, schluessel

ORDNER = "/media/fat/frontend/stellen"
DATEI = ORDNER + "/stellen.json"
AUS = "/media/fat/frontend/stelle_aus"
SAVESTATES = "/media/fat/savestates"
SAVES = "/media/fat/saves"

PLATZ = 4
KEY_ALT, KEY_F4 = 56, 62

# Core -> (Ordner in savestates/ und saves/, fruehestens laden nach s).
# Gemessen: NES 0,8 s, PSX 3 s, SNES 4 s (2,5 s war zu frueh); die uebrigen
# bei 5 bis 6 s geprueft. Trifft es nicht, wird nachgefasst (Lader).
KERNE = {
    "nes": ("NES", 1.2),
    "snes": ("SNES", 4.0),
    "psx": ("PSX", 4.0),
    "psxalsa": ("PSX", 4.0),   # der RA-Core mit Ton ueber ALSA
    "gba": ("GBA", 3.0),
    "gameboy": ("GAMEBOY", 2.0),
    "sms": ("SMS", 2.0),
    "nds": ("NDS", 3.0),
}

# Nintendo DS (Build 497). Vier Plaetze hat erst der offizielle Core; die
# Vorgaenger (NDS4MiSTer, zuletzt NDS_20261228.rbf) kennen nur einen auf F1.
AB_FASSUNG = {"nds": 20270101}
# Seine Savestates sind bis zu 6 MB gross, geschrieben von den CPUs des DS.
# Gemessen am 02.01.2027 mit 3 MB: 3,1 s, das Laden danach rund 1 s
FRISTEN = {"nds": 8.0}
# Das ROM kommt ganz in den Speicher: so viele MB je Sekunde, mindestens.
# Bis dahin nimmt der Core keine Taste an. Gemessen mit 32 MB: nach 2,0 und
# 3,4 s zu frueh, nach 4,7 bis 6,0 s angenommen.
LADEN_MB = {"nds": 14.0}

SPEICHERN_FRIST = 3.5          # gemessen hoechstens 1,7 s
NEU_SCHUTZ = 60.0              # so lange ueberschreibt ein Neustart nichts
VERSUCHE = 4                   # F4, solange das Bild nicht stimmt
TAKT, BLICKE = 0.12, 18        # danach so oft das Bild vergleichen: 2,2 s
BLIND_MEHR = 2.0               # ohne Bildvergleich nur einmal, dafuer spaeter
AUFGEBEN_NACH = 2              # Fehlschlaege, dann nicht mehr versuchen
HOECHSTENS = 12                # Spiele in "Weiterspielen"

SX, SY, SN = 16, 12, 2         # Raster der Signatur
GLEICH = 14.0                  # mittlerer Abstand (0-255): dasselbe Bild
LEER = 3.0                     # Spannweite: einfarbiges Bild


def _log(text):
    try:
        from fe.log import LOG
        LOG(text)
    except Exception:                                    # noqa: BLE001
        pass


def an():
    return not os.path.exists(AUS)


def umschalten():
    """Liefert den neuen Stand. Gemerkte Stellen bleiben liegen."""
    if an():
        with open(AUS, "w") as fh:
            fh.write("1")
    else:
        os.remove(AUS)
    return an()


# --- was geht ----------------------------------------------------------

def kern(rbf):
    """(Ordner, Wartezeit) fuer einen Core - oder None. Der Name muss
    ganz stimmen: "GAMEBOY_netplay" und "GBA2P" sind andere Cores. Zu alte
    Fassungen (AB_FASSUNG) zaehlen nicht, eine ohne Datum im Namen schon."""
    name = _norm(_core(rbf))
    if name in AB_FASSUNG:
        datum = re.search(r"_(\d{8})(?:\.rbf)?$", str(rbf), re.I)
        if datum and int(datum.group(1)) < AB_FASSUNG[name]:
            return None
    return KERNE.get(name)


def frist(rbf):
    """So lange darf der Core zum Speichern brauchen."""
    return FRISTEN.get(_norm(_core(rbf)), SPEICHERN_FRIST)


def fruehestens(rbf, rom):
    """So lange nach dem Start wartet das erste F4."""
    mb_s = LADEN_MB.get(_norm(_core(rbf)))
    mehr = 0.0
    if mb_s:
        try:
            mehr = os.path.getsize(rom) / (mb_s * 1048576)
        except OSError:
            pass
    return kern(rbf)[1] + mehr


def moeglich(rom, rbf, ftype="f"):
    return bool(rom) and ftype in ("f", "s") and kern(rbf) is not None


def _stamm(rom):
    return os.path.splitext(os.path.basename(str(rom).replace("\\", "/")))[0]


def platz_datei(rom, rbf, platz=PLATZ):
    k = kern(rbf)
    return os.path.join(SAVESTATES, k[0], "%s_%d.ss" % (_stamm(rom), platz))


def _ohne_datum(rbf):
    """"_Console/SNES_20260823" -> "_Console/SNES": Nach einem Update
    heisst die Datei anders, write_mgl() nimmt dann die neueste."""
    ordner = os.path.dirname(str(rbf))
    return (ordner + "/" if ordner else "") + _core(rbf)


def kennung(rom):
    return hashlib.md5(schluessel(rom).encode("utf-8")).hexdigest()[:12]


# --- die Liste ---------------------------------------------------------

_merk = {"stand": None, "daten": {}, "zuletzt": 0.0}
_sperre = threading.RLock()


def _stand(pfad):
    try:
        st = os.stat(pfad)
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return None


def laden(frisch=True):
    """{Schluessel: Eintrag}. frisch=False fragt die Karte hoechstens
    einmal je Sekunde - fuer die Zeichenwege."""
    with _sperre:
        jetzt = time.monotonic()
        if not frisch and jetzt - _merk["zuletzt"] < 1.0:
            return _merk["daten"]
        _merk["zuletzt"] = jetzt
        st = _stand(DATEI)
        if st is not None and st == _merk["stand"]:
            return _merk["daten"]
        daten = {}
        if st is not None:
            try:
                with open(DATEI, "r", encoding="utf-8") as fh:
                    roh = json.load(fh)
                if isinstance(roh, dict):
                    daten = {str(k): v for k, v in roh.items()
                             if isinstance(v, dict)}
            except (OSError, ValueError):
                daten = {}
        _merk["stand"], _merk["daten"] = st, daten
        return daten


def _schreiben(daten):
    with _sperre:
        with ATOMAR.datei(DATEI, encoding="utf-8") as fh:
            json.dump(daten, fh, ensure_ascii=False)
        _merk["stand"], _merk["daten"] = _stand(DATEI), daten


def _gilt(e):
    """Liegt die Stelle noch so da, wie Dragend sie gemerkt hat?"""
    return bool(e) and e.get("zeit") is not None and bool(e.get("datei")) \
        and heil(e["datei"]) and abdruck(e["datei"]) == e.get("abdruck")


def eintrag(rom):
    """Der Eintrag eines Spiels, wenn seine Stelle wirklich da ist."""
    if not rom:
        return None
    e = laden().get(schluessel(rom))
    return e if _gilt(e) else None


def liste():
    """[(Schluessel, Eintrag)], die neueste Stelle zuerst."""
    return sorted(((k, e) for k, e in laden(False).items()
                   if e.get("zeit") is not None and e.get("arg")),
                  key=lambda x: -int(x[1].get("nr") or 0))


def _als_arg(a):
    """JSON kennt keine Tupel, die Spieleliste schon."""
    return tuple(tuple(x) if isinstance(x, list) else x for x in a)


def spiele():
    """Die Spiele mit gemerkter Stelle als Listeneintraege."""
    return [(e.get("titel") or "?", "game", _als_arg(e["arg"]))
            for _k, e in liste()
            if os.path.exists(str(e.get("datei")))][:HOECHSTENS]


_nach_titel = [None, {}]        # die Daten, daraus {Titel: [Eintrag]}


def _bildpfad(e):
    b = e.get("bild") if e else None
    return os.path.join(ORDNER, os.path.basename(b)) if b else None


def bild(syskey, titel):
    """Der Pfad des letzten Bildes eines Spiels - oder None.

    Jeder Zeichenweg fragt hier nach. Sortiert wird deshalb nur, wenn sich
    die gemerkten Stellen geaendert haben (Build 472, vorher je Cover)."""
    daten = laden(False)
    if _nach_titel[0] is not daten:
        neu = {}
        for _k, e in liste():
            if isinstance(e.get("titel"), str):
                neu.setdefault(e["titel"], []).append(e)
        _nach_titel[:] = daten, neu
    for e in _nach_titel[1].get(titel, ()):
        if not syskey or e["arg"][2] == syskey:
            return _bildpfad(e)
    return None


def _austragen(daten, schl):
    """Einen Eintrag samt Bild entfernen; der Savestate bleibt."""
    e = daten.pop(schl, None)
    if e and _bildpfad(e):
        _weg(_bildpfad(e))
    return e


def vergessen(rom):
    """Die Stelle eines Spiels loeschen: Eintrag, Bild und der Savestate -
    der aber nur, wenn er noch der von Dragend ist."""
    schl = schluessel(rom)
    daten = dict(laden())
    if schl not in daten:
        return False
    unser = _gilt(daten[schl])
    e = _austragen(daten, schl)
    _schreiben(daten)
    if unser:
        _weg(e["datei"])
        _weg(e["datei"] + ".ra")
    return True


# --- Dateien -----------------------------------------------------------

def _weg(pfad):
    try:
        os.remove(pfad)
    except OSError:
        pass


def heil(pfad):
    """Ist das ein vollstaendiger Savestate? Im Kopf steht seine Laenge
    in Worten (ohne die zwei Kopfworte)."""
    try:
        with open(pfad, "rb") as fh:
            kopf = fh.read(8)
        if len(kopf) < 8:
            return False
        worte = struct.unpack("<II", kopf)[1]
        return worte > 0 and (worte + 2) * 4 == os.path.getsize(pfad)
    except OSError:
        return False


def abdruck(pfad):
    """Woran Dragend seinen eigenen Savestate wiedererkennt: die Laenge
    und 16 Stuecke daraus. Liest nie die ganze Datei (PSX: 4 MB)."""
    try:
        g = os.path.getsize(pfad)
        h = hashlib.md5(str(g).encode("ascii"))
        with open(pfad, "rb") as fh:
            for i in range(16):
                fh.seek(max(0, (g - 4096) * i // 15))
                h.update(fh.read(4096))
        return h.hexdigest()
    except OSError:
        return None


def spielstand(rom, rbf):
    """Fingerabdruck des gewoehnlichen Spielstands: aendert er sich, ohne
    dass Dragend eine neue Stelle merkt, ist er neuer als die Stelle.
    Bewusst der Inhalt und nicht die Uhrzeit: Die Uhr des MiSTer springt."""
    k = kern(rbf)
    if not k:
        return ""
    ordner, stamm = os.path.join(SAVES, k[0]), _stamm(rom)
    h = hashlib.md5()
    try:
        namen = sorted(n for n in os.listdir(ordner)
                       if n.startswith((stamm + ".", stamm + "_")))
    except OSError:
        return ""
    for n in namen:
        try:
            with open(os.path.join(ordner, n), "rb") as fh:
                h.update(n.encode("utf-8", "replace") + b"\0"
                         + fh.read(1 << 20))
        except OSError:
            pass
    return h.hexdigest() if namen else ""


# --- das Bild ----------------------------------------------------------

class Schirm(object):
    """Das Bild des laufenden Cores, wie der Scaler es liest (Aufbau wie
    scaler.cpp im MiSTer-Hauptprogramm). Nur lesen."""
    BASIS = 0x20000000
    LAENGE = 0x800000

    def __init__(self, quelle=None):
        self.mem = quelle
        if quelle is None:
            fd = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
            try:
                self.mem = mmap.mmap(fd, self.LAENGE, mmap.MAP_SHARED,
                                     mmap.PROT_READ, offset=self.BASIS)
            finally:
                os.close(fd)

    def zu(self):
        try:
            self.mem.close()
        except (AttributeError, ValueError, BufferError):
            pass

    def kopf(self):
        """(Beginn, Breite, Hoehe, Zeile, Seitenverhaeltnis) oder None."""
        k = bytes(self.mem[0:16])
        if len(k) < 16 or k[0] != 1 or k[1] != 1:
            return None
        ab, _x, b, h, zeile, ab_b, ab_h = struct.unpack(">7H", k[2:16])
        if not (32 <= b <= 1024 and 32 <= h <= 1024 and zeile >= b * 3
                and ab + h * zeile <= len(self.mem)):
            return None
        v = ab_b / float(ab_h) if ab_h else 0.0
        return ab, b, h, zeile, v if 0.4 < v < 2.6 else 4 / 3.0

    def signatur(self):
        """SX x SY Helligkeiten - genug, um ein Bild wiederzuerkennen."""
        k = self.kopf()
        if k is None:
            return None
        ab, b, h, zeile, _v = k
        m, aus = self.mem, []
        spalten = [((x * SN + i) * b // (SX * SN)) * 3
                   for x in range(SX) for i in range(SN)]
        for y in range(SY):
            summen = [0] * SX
            for j in range(SN):
                p = ab + ((y * SN + j) * h // (SY * SN)) * zeile
                z = m[p:p + b * 3]
                for n, s in enumerate(spalten):
                    summen[n // SN] += z[s] + 2 * z[s + 1] + z[s + 2]
            aus += [w // (4 * SN * SN) for w in summen]
        return aus

    def bild(self):
        """(Breite, Hoehe, BGRA) im richtigen Seitenverhaeltnis."""
        k = self.kopf()
        if k is None:
            return None
        ab, b, h, zeile, v = k
        rgb = b"".join(self.mem[ab + y * zeile:ab + y * zeile + b * 3]
                       for y in range(h))
        pix = bytearray(b"\xff") * (b * h * 4)
        pix[0::4], pix[1::4], pix[2::4] = rgb[2::3], rgb[1::3], rgb[0::3]
        # auf doppelte Hoehe, sonst werden beim Strecken auf 4:3 einzelne
        # Bildpunkte sichtbar breiter als ihre Nachbarn
        th = h * 2 if h <= 288 else h
        tw = max(32, int(round(th * v)))
        from fe.art import _verkleinern_nearest
        gross = _verkleinern_nearest(bytes(pix), b, h, tw, th)
        return (tw, th, gross) if gross else (b, h, bytes(pix))


def schirm():
    """Der Schirm - oder None, wenn es keinen gibt. Nie ein Fehler."""
    try:
        s = Schirm()
        if s.kopf() is not None:
            return s
        s.zu()
    except (OSError, ValueError) as e:
        _log("Weiterspielen: Bildspeicher nicht lesbar: %s" % e)
    return None


def abstand(a, b):
    if not a or not b or len(a) != len(b):
        return 255.0
    return sum(abs(x - y) for x, y in zip(a, b)) / float(len(a))


def leer(sig):
    """Einfarbig - meist schwarz: Blende, Neustart, Ladepause."""
    if not sig:
        return True
    m = sum(sig) / float(len(sig))
    return sum(abs(x - m) for x in sig) / len(sig) < LEER


def _bild_schreiben(rom, bild_):
    """Das Bild als JPG, sonst .art. Jedes Mal ein neuer Name, damit kein
    Zwischenspeicher das alte zeigt. Liefert den Dateinamen oder None."""
    if not bild_:
        return None
    b, h, pix = bild_
    try:
        from fe.bildlib import encode_jpeg, schreiben_verfuegbar
        daten = encode_jpeg(b, h, pix, 90) if schreiben_verfuegbar() \
            else None
    except Exception:                                    # noqa: BLE001
        daten = None
    endung = ".jpg"
    if not daten:               # ohne libjpeg das eigene Format der Cover
        daten = (b"ART1" + struct.pack("<HH", b, h) + zlib.compress(pix, 1))
        endung = ".art"
    name = "%s_%x%s" % (kennung(rom), int(time.time() * 1000) & 0xFFFFFFFF,
                        endung)
    with ATOMAR.datei(os.path.join(ORDNER, name), "wb", sync=False) as fh:
        fh.write(daten)
    return name


# --- ein laufendes Spiel -----------------------------------------------

class Sitzung(object):
    """Von einem Spielstart bis zur Rueckkehr.

    start: {"rom", "rbf", "setname"} aus write_mgl(); weiter: die gemerkte
    Stelle laden. druecken(codes) schickt Tasten gleichzeitig,
    schirm_holen() liefert den Bildspeicher oder None."""

    def __init__(self, start, titel, arg, druecken, weiter=False,
                 schirm_holen=schirm, geschwister=None, schlaf=time.sleep):
        self.rom, self.rbf = start["rom"], start["rbf"]
        self.setname = start.get("setname") or ""
        self.titel, self.arg = titel, arg
        self.druecken, self.schlaf = druecken, schlaf
        self.schirm_holen = schirm_holen
        self.geschwister = geschwister
        self.weiter = weiter
        self.geladen = False        # True: am Bild erkannt, None: gedrueckt,
        self.t0 = time.monotonic()  # aber nicht zu erkennen
        self.ende = threading.Event()
        self.faden = None
        self.grund = ""             # warum nichts gemerkt wurde
        self.spaet = None           # siehe im_menue()

    # -- Start ----------------------------------------------------------
    def gestartet(self):
        """Der Core laeuft. Geladen wird in einem Faden: der Ausstieg
        muss sofort funktionieren."""
        self.t0 = time.monotonic()
        if self.weiter:
            self.faden = threading.Thread(target=self._lauf, daemon=True)
            self.faden.start()

    def _lauf(self):
        try:
            self.geladen = self._laden()
            _log("Weiterspielen: %s - %s" % (self.titel, {
                True: "steht wieder an der Stelle",
                None: "Stelle geladen, am Bild nicht zu erkennen"}.get(
                    self.geladen, "Stelle liess sich nicht laden")))
        except Exception as e:                           # noqa: BLE001
            _log("Weiterspielen: Laden abgebrochen (%s: %s)"
                 % (type(e).__name__, e))

    def _laden(self):
        """F4 druecken und nachsehen. True: das Bild der Stelle ist da,
        None: gedrueckt, aber am Bild nicht zu erkennen, False: nein."""
        soll = (laden().get(schluessel(self.rom)) or {}).get("sig")
        if self.ende.wait(fruehestens(self.rbf, self.rom)
                          + (BLIND_MEHR if leer(soll) else 0)):
            return False
        # Erst jetzt nach dem Bild sehen: Beim Start hat der PSX-Core noch
        # keins
        s = self.schirm_holen()
        if s is None:
            if self.ende.wait(BLIND_MEHR):
                return False
            s = self.schirm_holen()
        blind = s is None or leer(soll)
        try:
            for versuch in range(VERSUCHE):
                if self.ende.is_set():
                    return False
                vor = None if blind else s.signatur()
                if versuch and abstand(vor, soll) < GLEICH:
                    return True     # das vorige F4 brauchte nur laenger
                if not self.druecken((KEY_F4,)):
                    return False
                if blind:
                    return None
                schon = abstand(vor, soll) < GLEICH
                for _i in range(BLICKE):
                    if self.ende.wait(TAKT):
                        return False
                    if abstand(s.signatur(), soll) < GLEICH:
                        return None if schon else True
            return False
        finally:
            if s is not None:
                s.zu()

    # -- Ausstieg -------------------------------------------------------
    def _plaetze(self):
        """Wohin MiSTer schreiben wird. Bei mehreren Discs weiss Dragend
        nicht, welche gerade drinliegt - dann sind es alle."""
        roms = [self.rom]
        if self.geschwister:
            roms += [p for _m, p in self.geschwister(self.rom) or []
                     if p != self.rom]
        return [(r, platz_datei(r, self.rbf)) for r in roms]

    def merken(self, weg=""):
        """Beim Verlassen, solange der Core noch laeuft. True, wenn die
        Stelle liegt. Das Spiel laeuft dabei weiter, hoechstens
        frist() lang. weg: "f1" oder "pad_combo", siehe unten."""
        self.beenden()
        schl, daten = schluessel(self.rom), dict(laden())
        alt = daten.get(schl) or {}
        gespielt = time.monotonic() - self.t0
        fassung = _ohne_datum(self.rbf) + "|" + os.path.basename(
            str(self.rbf))
        gleiche = [e for e in daten.values() if e.get("fassung") == fassung]
        if alt in gleiche and alt.get("fehler", 0) >= AUFGEBEN_NACH \
                or not any(e.get("datei") for e in gleiche) \
                and sum(e.get("fehler", 0) for e in gleiche) >= AUFGEBEN_NACH:
            # Dieses Spiel mag nicht - oder dieser Core konnte es noch nie
            # (der SMS-Core von RetroAchievements schreibt keine)
            self.grund = "geht_nicht"
            return False
        plaetze = self._plaetze()
        eigene = {e.get("datei"): e for e in daten.values() if e.get("datei")}
        for _r, p in plaetze:
            if os.path.exists(p) and not _gilt(eigene.get(p)):
                # Ein Savestate des Spielers. War es bis eben unserer, hat
                # er ihn in diesem Spiel ueberschrieben.
                if alt.get("datei") == p:
                    _austragen(daten, schl)
                    _schreiben(daten)
                self.grund = "platz"
                return False
        if self.geladen is False and gespielt < NEU_SCHUTZ and _gilt(alt):
            self.grund = "kurz"     # neu gestartet und gleich wieder weg
            return False
        if weg == "f1" and os.path.exists(
                platz_datei(self.rom, self.rbf, 1)):
            # F1 laedt im Core Platz 1: das Spiel steht schon woanders
            self.grund = "f1"
            return False
        s = self.schirm_holen()
        try:
            sig = s.signatur() if s else None
            roh = s.bild() if s else None
        finally:
            if s is not None:
                s.zu()
        if weg in ("pad_combo", "combo") and sig and leer(sig):
            # L+R+Select+Start startet viele Spiele selbst neu (Super
            # Metroid): dann ist der Schirm jetzt schwarz
            self.grund = "neustart"
            return False
        vorher = [_stand(p) for _r, p in plaetze]
        if not self.druecken((KEY_ALT, KEY_F4)):
            self.grund = "taste"
            return False
        try:
            os.makedirs(ORDNER, exist_ok=True)
            datei = _bild_schreiben(self.rom, roh)
        except Exception as e:                           # noqa: BLE001
            _log("Weiterspielen: Bild nicht geschrieben: %s" % e)
            datei = None
        neu = {"titel": self.titel, "arg": self.arg, "sig": sig,
               "rbf": _ohne_datum(self.rbf), "setname": self.setname,
               "fassung": fassung, "bild": datei, "stand": None}
        bis = time.monotonic() + frist(self.rbf)
        while True:
            fertig = self._geschrieben(plaetze, vorher)
            if fertig:
                break
            if time.monotonic() > bis:
                self.spaet = (plaetze, vorher, neu)
                self.grund = "geht_nicht"
                return False
            self.schlaf(0.05)
        if self.setname.startswith("RA_"):
            self.schlaf(0.3)        # der RA-Core schreibt noch die .ra
        self._eintragen(fertig, neu)
        return True

    @staticmethod
    def _geschrieben(plaetze, vorher):
        for (r, p), v in zip(plaetze, vorher):
            if _stand(p) != v and heil(p):
                return r, p
        return None

    def _eintragen(self, fertig, neu):
        rom, datei = fertig
        schl, daten = schluessel(self.rom), dict(laden())
        neu = dict(neu, rom=rom, datei=datei, abdruck=abdruck(datei),
                   zeit=int(time.time()),
                   nr=1 + max([int(e.get("nr") or 0)
                               for e in daten.values()] or [0]))
        # Zwei gleichnamige Dateien in verschiedenen Ordnern teilen sich
        # bei MiSTer denselben Savestate
        for k in [k for k, e in daten.items()
                  if k == schl or e.get("datei") == datei]:
            _austragen(daten, k)
        daten[schl] = neu
        _schreiben(daten)

    def beenden(self):
        """Der Lade-Faden hoert auf."""
        self.ende.set()
        if self.faden is not None:
            self.faden.join(2.0)

    def im_menue(self, gemerkt):
        """Nach der Rueckkehr. Erst jetzt hat MiSTer den gewoehnlichen
        Spielstand geschrieben - und einen Savestate, der laenger als
        frist() brauchte, vielleicht auch."""
        self.beenden()
        if self.spaet:
            plaetze, vorher, neu = self.spaet
            fertig = self._geschrieben(plaetze, vorher)
            if fertig:
                self._eintragen(fertig, neu)
                gemerkt, self.grund = True, ""
            else:
                self._fehlschlag(neu)
        if gemerkt:
            daten = dict(laden())
            schl = schluessel(self.rom)
            if schl in daten:
                daten[schl] = dict(daten[schl],
                                   stand=spielstand(self.rom, self.rbf))
                _schreiben(daten)
        return gemerkt

    def _fehlschlag(self, neu):
        """Zaehlen, damit ein Core, der nicht mitmacht, nicht bei jedem
        Verlassen SPEICHERN_FRIST kostet. Ein neuer Core zaehlt neu."""
        daten = dict(laden())
        schl = schluessel(self.rom)
        alt = daten.get(schl) or {}
        n = int(alt.get("fehler") or 0) \
            if alt.get("fassung") == neu["fassung"] else 0
        daten[schl] = dict(alt, fehler=n + 1, fassung=neu["fassung"])
        _schreiben(daten)
        if _bildpfad(neu):
            _weg(_bildpfad(neu))


def veraltet(e):
    """Hat sich der gewoehnliche Spielstand seit der Stelle geaendert?"""
    return e.get("stand") is not None \
        and e["stand"] != spielstand(e["rom"], e["rbf"])
