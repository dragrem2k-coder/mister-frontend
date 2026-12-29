#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.0: eine leere SD-Karte zur MiSTer-Karte machen.

Schreibt "Mr. Fusion" darauf, das Installations-Image des MiSTer-Projekts
(github.com/MiSTer-devel/mr-fusion). Es wird beim offiziellen Release
geladen und liegt Dragend nicht bei. Beim ersten Start im MiSTer richtet es
die Karte ein.

DABEI GEHT DIE GANZE KARTE VERLOREN. Deshalb:
  * Angeboten wird nur, was erlaubt() durchlaesst: ein Wechselmedium an USB
    oder in einem SD-Leser. Nie eine Festplatte, auch keine externe, und nie
    ein Laufwerk, auf dem Windows, dieses Programm oder der Ordner fuer die
    Sicherungen liegt.
  * Geschrieben wird in einem eigenen Prozess mit Administratorrechten
    (Windows verlangt sie). Er glaubt nichts, sondern prueft alles selbst:
    die Regel oben, ob es noch dieselbe Karte ist, und die Pruefsumme des
    Images. Etwas anderes als dieses Image kann er nicht schreiben.
  * Danach wird alles zurueckgelesen und verglichen.
"""
import atexit
import base64
import hashlib
import http.client
import json
import os
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile

from dragend_pc_arbeit import _Lauf

FASSUNG = "2.10"
URL = ("https://github.com/MiSTer-devel/mr-fusion/releases/download/v%s/"
       "mr-fusion-v%s.img.zip" % (FASSUNG, FASSUNG))
ZIP_GROESSE = 105940094
ZIP_SUMME = ("0c18c67b84b506f8a5414052eadfdf3b"
             "38c0d87631234f4be8af56d576a927f8")
IMG_NAME = "mr-fusion.img"
IMG_GROESSE = 125829120
IMG_SUMME = ("1ca45cbb210725c313d911d24ee66c8a"
             "f31e90e3a576ba1c4fea69bbcaa397c4")
UA = {"User-Agent": "Dragend-PC/1.0"}
KENNWORT = "--mrfusion-schreiben"    # so startet sich das Programm selbst
HAPPEN = 1024 * 1024
BUS_USB, BUS_SD, BUS_MMC = 7, 12, 13
KLEINSTE = 1800 * 1000 * 1000        # Mr. Fusion will 2 GB
GROESSTE = 2200 * 1000 * 1000 * 1000


class FusionFehler(Exception):
    def __init__(self, grund, zusatz=""):
        Exception.__init__(self, "%s %s" % (grund, zusatz))
        self.grund, self.zusatz = grund, zusatz


# ------------------------------------------------------------ die Regel
def erlaubt(d, gesperrt=()):
    """None = darf beschrieben werden, sonst der Grund dagegen.
    d: ein Eintrag aus datentraeger(). gesperrt: Nummern, die nie duerfen."""
    if d["nr"] in gesperrt:
        return "windows"
    if d["bus"] not in (BUS_USB, BUS_SD, BUS_MMC) or not d["wechsel"]:
        return "festplatte"
    if not d["groesse"]:
        return "leer"
    if d["sektor"] != 512:
        return "sektor"
    if not KLEINSTE <= d["groesse"] <= GROESSTE:
        return "groesse"
    if any(v["windows"] or v["verteilt"] for v in d["laufwerke"]):
        return "windows"
    return None


def ausweis(d):
    """Woran die Karte wiederzuerkennen ist. Die Nummern der Laufwerke
    gehoeren dazu: Sie verraten eine andere Karte im selben Leser."""
    return [d["nr"], d["bus"], d["name"], d["serie"], d["groesse"],
            sorted(v["kennung"] for v in d["laufwerke"])]


# ------------------------------------------------- Windows: nachsehen
if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes as W
    _K = ctypes.WinDLL("kernel32", use_last_error=True)
    _K.CreateFileW.restype = W.HANDLE
    _K.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, W.LPVOID,
                               W.DWORD, W.DWORD, W.HANDLE]
    _K.DeviceIoControl.argtypes = [W.HANDLE, W.DWORD, W.LPVOID, W.DWORD,
                                   W.LPVOID, W.DWORD, W.LPDWORD, W.LPVOID]
    _K.CloseHandle.argtypes = [W.HANDLE]
    _K.FindFirstVolumeW.restype = W.HANDLE
    _K.FindNextVolumeW.argtypes = [W.HANDLE, W.LPWSTR, W.DWORD]
    _K.FindVolumeClose.argtypes = [W.HANDLE]
    _K.SetFilePointerEx.argtypes = [W.HANDLE, ctypes.c_longlong, W.LPVOID,
                                    W.DWORD]
    for _f in (_K.ReadFile, _K.WriteFile):
        _f.argtypes = [W.HANDLE, W.LPVOID, W.DWORD, W.LPDWORD, W.LPVOID]
    _K.FlushFileBuffers.argtypes = [W.HANDLE]
    _K.GetExitCodeProcess.argtypes = [W.HANDLE, W.LPDWORD]
UNGUELTIG = (None, 0, -1, 0xffffffff, 0xffffffffffffffff)
LESEN_SCHREIBEN = 0xC0000000


def _oeffnen(name, rechte=0):
    """Mit rechte=0 geht das ohne Administrator: nur Angaben abfragen."""
    h = _K.CreateFileW(name, rechte, 3, None, 3, 0, None)
    return None if h in UNGUELTIG else h


def _fragen(h, was, hinein=b"", platz=4096):
    aus, n = ctypes.create_string_buffer(platz), W.DWORD()
    if not _K.DeviceIoControl(h, was, hinein, len(hinein), aus, platz,
                              ctypes.byref(n), None):
        return None
    return aus.raw[:n.value]


def _platten_von(h):
    """Auf welchen Datentraegern liegt dieses Laufwerk?"""
    r = _fragen(h, 0x560000)                 # VOLUME_DISK_EXTENTS
    if not r or len(r) < 32:
        return []
    return [struct.unpack_from("<I", r, 8 + 24 * i)[0]
            for i in range(struct.unpack_from("<I", r)[0])
            if len(r) >= 32 + 24 * i]


def _laufwerk(guid):
    """guid: "\\\\?\\Volume{...}\\" """
    h = _oeffnen(guid.rstrip("\\"))
    if h is None:
        return None
    try:
        platten = _platten_von(h)
    finally:
        _K.CloseHandle(h)
    if not platten:
        return None
    pfade, n = ctypes.create_unicode_buffer(1024), W.DWORD()
    wege = []
    if _K.GetVolumePathNamesForVolumeNameW(W.LPCWSTR(guid), pfade, 1024,
                                           ctypes.byref(n)):
        wege = [x for x in pfade[:n.value].split("\0") if x]
    name, nummer = ctypes.create_unicode_buffer(261), W.DWORD()
    fs = ctypes.create_unicode_buffer(261)
    da = _K.GetVolumeInformationW(W.LPCWSTR(guid), name, 261,
                                  ctypes.byref(nummer), None, None, fs, 261)
    d = {"guid": guid, "platten": platten, "wege": wege,
         "name": name.value if da else "", "fs": fs.value if da else "",
         "kennung": "%08x" % nummer.value if da else guid,
         "gesamt": 0, "frei": 0, "verteilt": len(set(platten)) > 1,
         "windows": os.path.isdir(guid + "Windows\\System32")}
    try:
        p = shutil.disk_usage(guid)
        d["gesamt"], d["frei"] = p.total, p.free
    except OSError:
        pass
    return d


def _laufwerke():
    puffer = ctypes.create_unicode_buffer(261)
    alt = _K.SetErrorMode(1)      # leerer Kartenleser: kein Fenster
    raus = []
    try:
        h = _K.FindFirstVolumeW(puffer, 261)
        if h in UNGUELTIG:
            return []
        while True:
            v = _laufwerk(puffer.value)
            if v:
                raus.append(v)
            if not _K.FindNextVolumeW(h, puffer, 261):
                break
        _K.FindVolumeClose(h)
    finally:
        _K.SetErrorMode(alt)
    return raus


def _platte(nr):
    h = _oeffnen(r"\\.\PhysicalDrive%d" % nr)
    if h is None:
        return None
    try:
        r = _fragen(h, 0x2D1400, struct.pack("<III", 0, 0, 0))
        g = _fragen(h, 0x700A0)              # DISK_GEOMETRY_EX
    finally:
        _K.CloseHandle(h)
    if not r or len(r) < 32:
        return None

    def text(stelle):
        o = struct.unpack_from("<I", r, stelle)[0]
        return r[o:].split(b"\0")[0].decode("latin-1").strip() \
            if 0 < o < len(r) else ""
    return {"nr": nr, "wechsel": bool(r[10]),
            "bus": struct.unpack_from("<I", r, 28)[0],
            "name": " ".join(x for x in (text(12), text(16)) if x),
            "serie": text(24),
            "sektor": struct.unpack_from("<I", g, 20)[0] if g else 0,
            "groesse": struct.unpack_from("<q", g, 24)[0]
            if g and len(g) >= 32 else 0}


def datentraeger():
    """Alle Datentraeger mit ihren Laufwerken. Liest nur."""
    if sys.platform != "win32":
        return []
    lw, raus = _laufwerke(), []
    for nr in range(64):
        d = _platte(nr)
        if d:
            d["laufwerke"] = [v for v in lw if nr in v["platten"]]
            raus.append(d)
    return raus


def gesperrte(pfade=()):
    """Die Nummern der Datentraeger, die nie beschrieben werden duerfen:
    Windows, dieses Programm, das Benutzerverzeichnis und pfade."""
    if sys.platform != "win32":
        return set()
    raus = set()
    for p in [(os.environ.get("SystemDrive") or "C:") + "\\",
              os.environ.get("SystemRoot") or "", sys.executable,
              os.path.expanduser("~"), tempfile.gettempdir()] + list(pfade):
        if not p:
            continue
        # Der Ordner muss noch nicht da sein, sein Laufwerk schon
        wurzel = ctypes.create_unicode_buffer(1024)
        guid = ctypes.create_unicode_buffer(64)
        if not _K.GetVolumePathNameW(W.LPCWSTR(os.path.abspath(p)), wurzel,
                                     1024) \
                or not _K.GetVolumeNameForVolumeMountPointW(
                    W.LPCWSTR(wurzel.value), guid, 64):
            continue
        h = _oeffnen(guid.value.rstrip("\\"))
        if h is not None:
            raus |= set(_platten_von(h))
            _K.CloseHandle(h)
    return raus


def karten(pfade=(), alle=None, zu=None):
    """Was als Ziel in Frage kommt."""
    alle = datentraeger() if alle is None else alle
    zu = gesperrte(pfade) if zu is None else zu
    return [d for d in alle if erlaubt(d, zu) is None]


# ------------------------------------------------------------ Schreiben
def schreiben(ziel, roh, melden=lambda was, n: None):
    """ziel: schreibe(ort, bytes), lies(ort, laenge), leeren().

    Der Anfang mit der Einteilung der Karte kommt zuletzt. Bricht es vorher
    ab, sieht die Karte leer aus und nicht wie eine heile."""
    teile = range(0, len(roh), HAPPEN)
    ziel.schreibe(0, bytes(HAPPEN))
    for o in teile[1:]:
        ziel.schreibe(o, roh[o:o + HAPPEN])
        melden("schreiben", o)
    ziel.schreibe(0, roh[:HAPPEN])
    ziel.leeren()
    melden("schreiben", len(roh))
    for o in teile:
        stueck = roh[o:o + HAPPEN]
        if ziel.lies(o, len(stueck)) != stueck:
            raise FusionFehler("vergleich", str(o))
        melden("vergleichen", o + len(stueck))


class Karte(object):
    """Der Datentraeger selbst. Alle Laufwerke darauf sind solange
    gesperrt und abgemeldet; geht das nicht, wird nichts geschrieben."""

    def __init__(self, d):
        self.h, self.griffe = None, []
        try:
            for v in d["laufwerke"]:
                self._sperren(v["guid"].rstrip("\\"))
            self.h = _oeffnen(r"\\.\PhysicalDrive%d" % d["nr"],
                              LESEN_SCHREIBEN)
            if self.h is None:
                raise FusionFehler("oeffnen", self._fehler())
        except BaseException:
            self.zu()
            raise

    @staticmethod
    def _fehler():
        return "Windows %d" % ctypes.get_last_error()

    def _sperren(self, name):
        h = _oeffnen(name, LESEN_SCHREIBEN)
        if h is None:
            raise FusionFehler("benutzt", self._fehler())
        self.griffe.append(h)
        for _ in range(12):
            if _fragen(h, 0x90018) is not None:        # LOCK_VOLUME
                break
            time.sleep(0.4)
        else:
            raise FusionFehler("benutzt", self._fehler())
        if _fragen(h, 0x90020) is None:                # DISMOUNT_VOLUME
            raise FusionFehler("benutzt", self._fehler())

    def _hin(self, ort):
        if not _K.SetFilePointerEx(self.h, ort, None, 0):
            raise FusionFehler("schreiben", self._fehler())

    def schreibe(self, ort, roh):
        self._hin(ort)
        n = W.DWORD()
        if not _K.WriteFile(self.h, roh, len(roh), ctypes.byref(n), None) \
                or n.value != len(roh):
            raise FusionFehler("schreiben", self._fehler())

    def lies(self, ort, laenge):
        self._hin(ort)
        aus, n = ctypes.create_string_buffer(laenge), W.DWORD()
        if not _K.ReadFile(self.h, aus, laenge, ctypes.byref(n), None):
            raise FusionFehler("vergleich", self._fehler())
        return aus.raw[:n.value]

    def leeren(self):
        if not _K.FlushFileBuffers(self.h):
            raise FusionFehler("schreiben", self._fehler())

    def zu(self):
        if self.h is not None:
            _fragen(self.h, 0x70140)                   # neu einlesen
            _K.CloseHandle(self.h)
            self.h = None
        for h in self.griffe:
            _K.CloseHandle(h)
        self.griffe = []


# --------------------------------- der Prozess mit Administratorrechten
def image_pruefen(roh):
    if len(roh) != IMG_GROESSE \
            or hashlib.sha256(roh).hexdigest() != IMG_SUMME:
        raise FusionFehler("image")
    return roh


def ziel_finden(soll, pfade=(), alle=None, zu=None):
    """Noch einmal nachsehen: Ist es dieselbe Karte, und darf man?"""
    for d in karten(pfade, alle, zu):
        if ausweis(d) == soll:
            return d
    raise FusionFehler("andere")


def schreiber(argumente, karte=Karte, finden=ziel_finden):
    """Laeuft mit Rechten. Meldet ueber einen Anschluss auf diesem Rechner,
    nicht ueber eine Datei: So kann ihm niemand unterschieben, wohin er mit
    seinen Rechten schreibt."""
    port, wort, auftrag = argumente[:3]
    d = json.loads(base64.urlsafe_b64decode(auftrag).decode("utf-8"))
    s = socket.create_connection(("127.0.0.1", int(port)), 10)

    def sende(**kw):
        try:
            s.sendall(json.dumps(kw).encode("ascii") + b"\n")
        except OSError:
            pass                # das Fenster ist zu: trotzdem fertig machen
    sende(wort=wort)
    try:
        with open(d["image"], "rb") as f:
            roh = image_pruefen(f.read(IMG_GROESSE + 1))
        k = karte(finden(d["ausweis"], d["pfade"]))
        letzte = [0.0]

        def melden(was, n):
            if time.monotonic() - letzte[0] > 0.2 or n == len(roh):
                letzte[0] = time.monotonic()
                sende(abschnitt=was, bytes=n)
        try:
            sende(abschnitt="schreiben", bytes=0)
            schreiben(k, roh, melden)
        finally:
            k.zu()
        sende(fertig=True)
    except FusionFehler as e:
        sende(fehler=e.grund, zusatz=e.zusatz)
    except Exception as e:                               # noqa: BLE001
        sende(fehler="unerwartet", zusatz="%s: %s" % (type(e).__name__, e))
    s.close()


def _mit_rechten(argumente):
    """Dieses Programm noch einmal, mit der Frage von Windows. -> Griff des
    Prozesses."""
    class Info(ctypes.Structure):
        _fields_ = [("cbSize", W.DWORD), ("fMask", W.ULONG),
                    ("hwnd", W.HWND), ("lpVerb", W.LPCWSTR),
                    ("lpFile", W.LPCWSTR), ("lpParameters", W.LPCWSTR),
                    ("lpDirectory", W.LPCWSTR), ("nShow", ctypes.c_int),
                    ("hInstApp", W.HINSTANCE), ("lpIDList", W.LPVOID),
                    ("lpClass", W.LPCWSTR), ("hkeyClass", W.HKEY),
                    ("dwHotKey", W.DWORD), ("hIcon", W.HANDLE),
                    ("hProcess", W.HANDLE)]
    if not getattr(sys, "frozen", False):
        argumente = [os.path.join(os.path.dirname(os.path.abspath(
            __file__)), "dragend_pc.py")] + argumente
    i = Info(cbSize=ctypes.sizeof(Info), fMask=0x40, lpVerb="runas",
             lpFile=sys.executable, nShow=0,
             lpParameters=subprocess.list2cmdline(argumente))
    # sonst benutzt die EXE den ausgepackten Ordner dieser hier mit
    os.environ["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    try:
        shell = ctypes.WinDLL("shell32", use_last_error=True)
        if not shell.ShellExecuteExW(ctypes.byref(i)):
            raise FusionFehler("abgelehnt" if ctypes.get_last_error() == 1223
                               else "rechte")
    finally:
        os.environ.pop("PYINSTALLER_RESET_ENVIRONMENT", None)
    return i.hProcess


def _lebt(griff):
    c = W.DWORD()
    return bool(_K.GetExitCodeProcess(griff, ctypes.byref(c))
                and c.value == 259)


# ------------------------------------------------- der Lauf im Programm
class FusionLauf(_Lauf):
    """Laden, pruefen, schreiben lassen. Anhalten geht, bis Windows um
    Erlaubnis gefragt hat."""

    def __init__(self, d, pfade=(), url=URL, starten=None, lebt=None):
        _Lauf.__init__(self)
        self.soll, self.pfade, self.url = ausweis(d), list(pfade), url
        self.start = starten or _mit_rechten
        self.lebt = lebt or _lebt
        self._setzen(abschnitt="laden", bytes_fertig=0,
                     bytes_gesamt=ZIP_GROESSE, grund="", zusatz="")

    def _huelle(self):
        try:
            _Lauf._huelle(self)
        finally:
            shutil.rmtree(getattr(self, "ordner", ""), ignore_errors=True)

    def _lauf(self):
        try:
            self.ordner = tempfile.mkdtemp(prefix="dragend_pc_fusion_")
            atexit.register(shutil.rmtree, self.ordner, ignore_errors=True)
            image = self._laden()
            if image:
                self._schreiben_lassen(image)
        except FusionFehler as e:
            self._setzen(grund=e.grund, zusatz=e.zusatz)
            raise
        except zipfile.BadZipFile:
            self._setzen(grund="laden")
            raise

    def _laden(self):
        zp = os.path.join(self.ordner, "mr-fusion.zip")
        h, n = hashlib.sha256(), 0
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    self.url, headers=UA), timeout=30) as r, \
                    open(zp, "wb") as f:
                while not self._stopp.is_set():
                    b = r.read(256 * 1024)
                    if not b:
                        break
                    n += len(b)
                    if n > ZIP_GROESSE:
                        break
                    f.write(b)
                    h.update(b)
                    self._setzen(bytes_fertig=n)
        except (OSError, http.client.HTTPException) as e:
            raise FusionFehler("laden", str(e))
        if self._stopp.is_set():
            return None
        if h.hexdigest() != ZIP_SUMME:
            raise FusionFehler("laden", "SHA-256")
        self._setzen(abschnitt="entpacken")
        with zipfile.ZipFile(zp) as z:
            roh = image_pruefen(z.read(IMG_NAME))
        image = os.path.join(self.ordner, IMG_NAME)
        with open(image, "wb") as f:
            f.write(roh)
        return None if self._stopp.is_set() else image

    def _schreiben_lassen(self, image):
        self._setzen(abschnitt="erlaubnis", bytes_fertig=0,
                     bytes_gesamt=2 * IMG_GROESSE)
        wort = secrets.token_hex(16)
        auftrag = base64.urlsafe_b64encode(json.dumps(
            {"image": image, "ausweis": self.soll, "pfade": self.pfade}
        ).encode("utf-8")).decode("ascii")
        with socket.socket() as horch:
            horch.bind(("127.0.0.1", 0))
            horch.listen(2)
            horch.settimeout(0.5)
            griff = self.start([KENNWORT, str(horch.getsockname()[1]), wort,
                                auftrag])
            s = self._annehmen(horch, griff, wort)
        # ab hier zaehlt "Anhalten" nicht mehr: halb waere die Karte hin
        with s, s.makefile("rb") as f:
            for zeile in f:
                d = json.loads(zeile.decode("utf-8"))
                if d.get("fehler"):
                    raise FusionFehler(d["fehler"], d.get("zusatz") or "")
                if d.get("fertig"):
                    self._stopp.clear()
                    return
                self._setzen(abschnitt=d["abschnitt"], bytes_fertig=d[
                    "bytes"] + (IMG_GROESSE if d["abschnitt"]
                                == "vergleichen" else 0))
        raise FusionFehler("abgebrochen")

    def _annehmen(self, horch, griff, wort):
        ende = time.monotonic() + 90
        while time.monotonic() < ende:
            try:
                s, _a = horch.accept()
            except socket.timeout:
                if not self.lebt(griff):
                    break
                continue
            s.settimeout(120)
            # genau eine Zeile, noch nichts von dem danach
            zeile = b""
            while not zeile.endswith(b"\n") and len(zeile) < 200:
                b = s.recv(1)
                if not b:
                    break
                zeile += b
            try:
                if secrets.compare_digest(
                        json.loads(zeile.decode("utf-8"))["wort"], wort):
                    return s
            except (ValueError, KeyError, TypeError):
                pass
            s.close()
        raise FusionFehler("rechte")
