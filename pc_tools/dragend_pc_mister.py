#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 1.7: Dragend selbst am PC den Miniaturen-Auftrag fuer eine
SD-Karte rechnen lassen.

WARUM SO UND NICHT NACHGEBAUT. Unter welchem Namen eine Miniatur liegen
muss, haengt an der Spieleliste, an der Cover-Suche, an den Kastengroessen
des Layouts und an Pfad, Groesse und Aenderungszeit des Covers. Eine zweite
Fassung davon wuerde irgendwann abweichen, und der PC legte Miniaturen ab,
die nie jemand findet. Deshalb laeuft hier Dragends eigener Code, in einem
eigenen Prozess, der ihm einen MiSTer vorspielt:

  /media/fat    ist die Karte, /media/usb0 auf Wunsch die USB-Platte
  Schreiben     geht nie auf die Karte, sondern in einen Ordner am PC
  Bildschirm    ist ein Speicherbereich in der gewuenschten Groesse
  Zeiten        sieht er so, wie der MiSTer sie sieht (Welt._richten)

Der Code kommt aus dem Paket von GitHub, NICHT von der Karte: Was auf einer
fremden Karte liegt, fuehrt dieses Programm nicht aus. Deshalb sieht Dragend
hier auch seine gemerkten Listen auf der Karte nicht (verdeckt()): Es sind
Pickle-Dateien, und eine praeparierte wuerde beim Lesen Code ausfuehren.
Nebenbei liest es so die Karte frisch ein, statt einer alten Liste zu glauben.

Aufruf (als eigener Prozess):
  dragend_pc_mister.py <angaben.json>
"""
import builtins
import collections
import io
import json
import ntpath
import os
import posixpath
import shutil
import stat as _stat
import sys
import time
import types

FAT = "/media/fat"
USB = "/media/usb0"
KENNWORT = "--dragend-mister"        # so startet die EXE sich selbst dafuer


# ---------------------------------------------------------------- Zeiten
def ohne_zone(mtime, ctime):
    """Traegt der Eintrag auf der Karte KEINE Zeitzone?

    exFAT merkt sich zu jeder Zeit die Zeitzone. Das aeltere Linux des
    MiSTer hat das Feld leer gelassen. Linux liest solche Zeiten als UTC,
    Windows als Ortszeit: Beide sehen verschiedene Zeiten, und die Zeit
    steckt im Namen der Miniatur.

    Windows verraet das Feld nicht. Zu erkennen sind diese Eintraege
    trotzdem: Dasselbe aeltere Linux schrieb auch keine Bruchteile, beide
    Zeiten sind glatte gerade Sekunden. Gemessen an 88.800 Dateien der Karte
    des Nutzers: alle 42.827 ohne Zeitzone erkannt, 101 mit Zeitzone zu
    Unrecht (die rechnet dann der MiSTer)."""
    return (abs(mtime - round(mtime)) < 1e-4 and int(round(mtime)) % 2 == 0
            and abs(ctime - round(ctime)) < 1e-4
            and int(round(ctime)) % 2 == 0)


def versatz_jetzt():
    """Windows rechnet Zeiten ohne Zone mit dem Versatz von HEUTE um, auch
    im Sommer geschriebene im Winter."""
    return -(time.altzone if time.localtime().tm_isdst > 0
             else time.timezone)


# ---------------------------------------------------------------- Dateien
def verdeckt(p):
    """Gemerktes auf der Karte, das Dragend hier nicht zu sehen bekommt."""
    p = p.lower()
    return (p.endswith((".pkl", ".pickle"))
            or p.startswith(FAT + "/frontend/index_cache")
            or p in (FAT + "/frontend/games_cache.json",
                     FAT + "/frontend/art_leer.json"))


class Welt(object):
    """Haengt sich vor die Dateizugriffe dieses Prozesses. Nur Pfade, die
    mit "/" beginnen, sind gemeint - alles andere bleibt, wie es ist."""

    def __init__(self, karte, ablage, usb=None, versatz=0, art="exfat",
                 usb_art="ntfs"):
        """art: Dateisystem der Karte. "fat" (FAT32) kennt gar keine
        Zeitzone, dort gilt der Versatz fuer jede Datei; NTFS speichert UTC,
        dort gilt er nie."""
        self.wurzeln = [(FAT, karte)]
        self.arten = {FAT: art, USB: usb_art}
        if usb:
            self.wurzeln.append((USB, usb))
        self.ablage, self.versatz = ablage, versatz
        for vorn, _wo in self.wurzeln:
            os.makedirs(os.path.join(ablage, *vorn[1:].split("/")),
                        exist_ok=True)
        self.o = types.SimpleNamespace(
            open=builtins.open, **{n: getattr(os, n) for n in (
                "stat", "lstat", "listdir", "scandir", "mkdir", "rmdir",
                "remove", "unlink", "rename", "replace", "utime", "access",
                "chmod")})
        self.os_open = os.open

    @staticmethod
    def _text(p):
        try:
            p = os.fspath(p)
        except TypeError:
            return None                     # Dateinummer
        return p.decode("utf-8", "surrogateescape") \
            if isinstance(p, bytes) else p

    def karte(self, p):
        """Der Ort auf der Karte - oder None, wenn der Pfad nicht dorthin
        fuehrt."""
        if verdeckt(p):
            return None
        for vorn, wo in self.wurzeln:
            if p == vorn or p.startswith(vorn + "/"):
                return ntpath.join(wo, *[t for t in p[len(vorn):].split("/")
                                         if t]) if os.name == "nt" \
                    else wo + p[len(vorn):]
        return None

    def eigen(self, p):
        """Der Ort in der Ablage am PC, wohin Geschriebenes geht."""
        return self.ablage + os.sep_echt + os.sep_echt.join(
            t for t in p.split("/") if t)

    def lesen(self, p):
        s = self._text(p)
        if s is None or not s.startswith("/"):
            return p
        s = posixpath.normpath(s)
        e = self.eigen(s)
        try:
            self.o.stat(e)
            return e
        except OSError:
            return self.karte(s) or e

    def schreiben(self, p):
        s = self._text(p)
        if s is None or not s.startswith("/"):
            return p
        s = posixpath.normpath(s)
        e = self.eigen(s)
        # der Ordner gilt als da, wenn es ihn auf der Karte gibt
        # (nicht os.path.dirname: das ist hier schon die Fassung mit "/")
        oben, k = e[:e.rfind(os.sep_echt)], self.karte(posixpath.dirname(s))
        if k is not None and not self._da(oben) and self._da(k):
            self._ordner(oben)
        elif posixpath.dirname(s) in ("/tmp", "/dev/shm", "/var/run"):
            self._ordner(oben)
        return e

    def _da(self, p):
        try:
            return _stat.S_ISDIR(self.o.stat(p).st_mode)
        except OSError:
            return False

    def _ordner(self, p):
        teile = []
        while p and not self._da(p):
            teile.append(p)
            p = p[:p.rfind(os.sep_echt)]
        for t in reversed(teile):
            self.o.mkdir(t)

    # ---- die Ersatzfunktionen
    def open(self, p, mode="r", *a, **k):
        if any(c in mode for c in "wax+"):
            z = self.schreiben(p)
            if "a" in mode or "+" in mode:
                q = self.lesen(p)
                if q != z and "w" not in mode:
                    shutil.copyfile(q, z) if self._ist_datei(q) else None
            return self.o.open(z, mode, *a, **k)
        return self.o.open(self.lesen(p), mode, *a, **k)

    def _ist_datei(self, p):
        try:
            return _stat.S_ISREG(self.o.stat(p).st_mode)
        except OSError:
            return False

    def niedrig_open(self, p, flags, *a, **k):
        schreibt = flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT)
        return self.os_open(self.schreiben(p) if schreibt else self.lesen(p),
                            flags | getattr(os, "O_BINARY", 0), *a, **k)

    def _richten(self, p, st):
        """Die Aenderungszeit, wie der MiSTer sie sieht."""
        if not self.versatz:
            return st
        art = next((self.arten[v] for v, _w in self.wurzeln
                    if p.startswith(v + "/")), "")
        if not (art == "fat" or art == "exfat"
                and ohne_zone(st.st_mtime, st.st_ctime)):
            return st
        neu = st.st_mtime + self.versatz
        return os.stat_result(tuple(st)[:8] + (int(neu), tuple(st)[9]),
                              {"st_atime": st.st_atime, "st_mtime": neu,
                               "st_ctime": st.st_ctime,
                               "st_mtime_ns": int(neu) * 10 ** 9})

    def stat(self, p, *a, **k):
        st = self.o.stat(self.lesen(p), *a, **k)
        return self._richten(self._text(p) or "", st)

    def lstat(self, p, *a, **k):
        st = self.o.lstat(self.lesen(p), *a, **k)
        return self._richten(self._text(p) or "", st)

    def access(self, p, *a, **k):
        return self.o.access(self.lesen(p), *a, **k)

    def _beide(self, p):
        """Karte und Ablage, soweit es den Ordner dort gibt."""
        s = self._text(p)
        s = posixpath.normpath(s)
        orte = [o for o in (self.karte(s), self.eigen(s))
                if o and self._da(o)]
        if not orte:
            raise FileNotFoundError(2, "nicht da", s)
        return orte

    def listdir(self, p="."):
        if not (self._text(p) or "").startswith("/"):
            return self.o.listdir(p)
        raus = collections.OrderedDict()
        eigen = self.eigen(posixpath.normpath(self._text(p)))
        for o in self._beide(p):
            raus.update((n, 1) for n in self.o.listdir(o) if o == eigen
                        or not verdeckt(posixpath.join(self._text(p), n)))
        return list(raus)

    def scandir(self, p="."):
        if not (self._text(p) or "").startswith("/"):
            return self.o.scandir(p)
        raus = collections.OrderedDict()
        eigen = self.eigen(posixpath.normpath(self._text(p)))
        for o in self._beide(p):
            with self.o.scandir(o) as liste:
                for e in liste:
                    if o != eigen and verdeckt(
                            posixpath.join(self._text(p), e.name)):
                        continue
                    raus[e.name] = Eintrag(self, p, e)
        return Liste(raus.values())

    def mkdir(self, p, *a, **k):
        z = self.schreiben(p)
        if z is not p:
            if self._da(self.lesen(p)):
                raise FileExistsError(17, "schon da", p)
            self._ordner(z)
            return
        self.o.mkdir(z, *a, **k)

    def weg(self, p, *a, **k):
        # auf der Karte wird nie etwas geloescht
        self.o.remove(self.schreiben(p), *a, **k)

    def rmdir(self, p, *a, **k):
        self.o.rmdir(self.schreiben(p), *a, **k)

    def ersetzen(self, a, b, **k):
        q = self.lesen(a)
        z = self.schreiben(b)
        if q is not a and self.karte(self._text(a)) == q:
            shutil.copyfile(q, z)           # Quelle liegt auf der Karte
            return
        self.o.replace(q, z)

    def nichts(self, *a, **k):
        return None

    def einhaengen(self):
        os.sep_echt = os.sep
        builtins.open = io.open = self.open
        os.open = self.niedrig_open
        for n, f in (("stat", self.stat), ("lstat", self.lstat),
                     ("access", self.access), ("listdir", self.listdir),
                     ("scandir", self.scandir), ("mkdir", self.mkdir),
                     ("remove", self.weg), ("unlink", self.weg),
                     ("rmdir", self.rmdir), ("rename", self.ersetzen),
                     ("replace", self.ersetzen), ("utime", self.nichts),
                     ("chmod", self.nichts)):
            setattr(os, n, f)
        # Python fragt mit diesen Mengen, was die echten Funktionen koennen
        for menge in ("supports_fd", "supports_dir_fd",
                      "supports_follow_symlinks"):
            if hasattr(os, menge):
                setattr(os, menge, set())
        os.path = sys.modules["os.path"] = posixpath
        os.sep, os.altsep, os.pathsep = "/", None, ":"


class Liste(object):
    """Was scandir liefert: durchlaufbar und mit "with" zu benutzen."""

    def __init__(self, was):
        self._i = iter(tuple(was))

    def __iter__(self):
        return self

    def __next__(self):
        return next(self._i)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def close(self):
        self._i = iter(())


class Eintrag(object):
    __slots__ = ("_w", "_e", "name", "path")

    def __init__(self, welt, ordner, e):
        self._w, self._e, self.name = welt, e, e.name
        self.path = posixpath.join(welt._text(ordner), e.name)

    def __fspath__(self):
        return self.path

    def is_dir(self, **k):
        return self._e.is_dir(**k)

    def is_file(self, **k):
        return self._e.is_file(**k)

    def is_symlink(self):
        return False

    def stat(self, **k):
        return self._w._richten(self.path, self._e.stat(**k))


# ---------------------------------------------------- was Windows nicht hat
def linux_ersatz():
    """Leere Fassungen dessen, was Dragend von Linux benutzt. Gebraucht
    wird davon hier nichts - es muss nur da sein."""
    def modul(name, **werte):
        try:
            __import__(name)
            return
        except ImportError:
            pass
        m = types.ModuleType(name)
        m.__dict__.update(werte)
        sys.modules[name] = m

    def geht_nicht(*a, **k):
        raise OSError("gibt es am PC nicht")
    modul("fcntl", ioctl=geht_nicht, flock=lambda *a: None,
          fcntl=lambda *a: 0, lockf=lambda *a: None, LOCK_EX=2, LOCK_NB=4,
          LOCK_UN=8, LOCK_SH=1, F_GETFL=3, F_SETFL=4, F_GETFD=1, F_SETFD=2,
          FD_CLOEXEC=1)
    modul("termios", tcgetattr=geht_nicht, tcsetattr=geht_nicht,
          tcflush=geht_nicht, error=OSError, ECHO=8, ICANON=2, ISIG=1,
          TCSANOW=0, TCSADRAIN=1, TCSAFLUSH=2, TCIFLUSH=0, VMIN=6, VTIME=5)
    modul("tty", setraw=geht_nicht, setcbreak=geht_nicht)
    modul("pwd", getpwnam=geht_nicht, getpwuid=geht_nicht)
    modul("resource", getrusage=lambda *a: types.SimpleNamespace(
        ru_utime=0.0, ru_stime=0.0, ru_maxrss=0, ru_minflt=0, ru_majflt=0,
        ru_nvcsw=0, ru_nivcsw=0, ru_inblock=0, ru_oublock=0),
        RUSAGE_SELF=0, RUSAGE_CHILDREN=-1)
    import signal

    def da(m, n, v):
        if not hasattr(m, n):
            setattr(m, n, v)
    U = collections.namedtuple("U", "sysname nodename release version machine")
    for n, v in (
            ("sysconf", lambda n: {"SC_CLK_TCK": 100}.get(n, 4096)),
            ("sched_setaffinity", lambda *a: None),
            ("sched_getaffinity", lambda *a: {0, 1}),
            ("nice", lambda n: 0), ("getuid", lambda: 0),
            ("geteuid", lambda: 0), ("setpriority", lambda *a: None),
            ("getpriority", lambda *a: 0), ("PRIO_PROCESS", 0),
            ("O_NONBLOCK", 0), ("O_SYNC", 0), ("O_CLOEXEC", 0),
            ("getloadavg", lambda: (0.0, 0.0, 0.0)), ("sync", lambda: None),
            ("uname", lambda: U("Linux", "MiSTer", "6.6.0", "1", "x86_64")),
            ("mkfifo", geht_nicht), ("statvfs", geht_nicht),
            ("setsid", lambda: 0), ("killpg", lambda *a: None),
            ("getpgid", lambda *a: 0)):
        da(os, n, v)
    for n in ("SIGUSR1", "SIGUSR2", "SIGHUP", "SIGKILL", "SIGALRM",
              "SIGSTOP", "SIGCONT", "SIGCHLD"):
        da(signal, n, signal.SIGTERM)


def netz_und_programme_aus():
    """Dragend soll hier nur rechnen: keine Verbindung nach draussen, kein
    fremdes Programm, keine Bibliothek von der Karte. Auch Hilfsprozesse
    (Index-Helfer) entfallen, das macht Dragend dann selbst."""
    import ctypes
    import socket
    import subprocess

    def nein(*a, **k):
        raise OSError("am PC abgeschaltet")
    socket.socket.connect = nein
    socket.socket.bind = nein
    socket.getaddrinfo = nein
    ctypes.CDLL = nein

    class Popen(subprocess.Popen):
        def __init__(self, *a, **k):
            raise OSError("am PC abgeschaltet")
    subprocess.Popen = Popen
    os.system = lambda *a: 1
    os.kill = lambda *a: None


# ---------------------------------------------------------------- Dragend
def bildschirm(FB, breite, hoehe):
    """Der Bildspeicher ohne Bildschirm: dieselben Felder, die
    Framebuffer.__init__ anlegt, der Speicher ist ein bytearray."""
    def anlegen(self, bpp=32):
        self.width, self.height, self.bpp = breite, hoehe, bpp
        self.stride = breite * 4
        self.size = self.stride * hoehe
        self.fd = -1
        self.mm = bytearray(self.size)
        self.buf = bytearray(self.size)
        for n in ("_rowcache", "_formcache", "_rectcache", "_glyphcache",
                  "_textcache"):
            setattr(self, n, {})
        self._textcache_order = []
        self._text_einmal = set()
        self._TEXTCACHE_LIMIT = 2000
        self._vsync_supported = False
        self.full_redraw_gen = self.flip_gen = 0
        self._textcache_hits = self._textcache_misses = 0
        self._textcache_evictions = 0
    FB.__init__ = anlegen
    FB.refresh_geometry = lambda s: None
    FB.close = lambda s: None


def dragend_starten(code, breite, hoehe, melden):
    """Dragend laden und die Karte einlesen lassen."""
    ordner = code.replace("\\", "/") + "/frontend"
    sys.path.insert(0, ordner)
    os.environ["DRAGEND_INDEX_SELBST"] = "1"
    sys.argv = [FAT + "/frontend/frontend.py"]
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "frontend_mod", ordner + "/frontend.py")
    fm = importlib.util.module_from_spec(spec)
    sys.modules["frontend_mod"] = fm
    spec.loader.exec_module(fm)
    bildschirm(fm.Framebuffer, breite, hoehe)
    import fe.art as ART
    ART.thumb_cache_modus_setzen(hoehe >= 720)
    melden("einlesen")
    f = fm.Frontend()
    # das Systemmenue baut Dragend sonst erst nach dem ersten Bild
    f._system_nachziehen()
    f._draw_prewarm_progress = lambda *a, **k: None
    return fm, f


def fehlende_cover(fm):
    """{System: [Spiele ohne Cover]} - mit derselben Klasse, die auch die
    Verwaltung im Browser fragt."""
    import fe.verwaltung as VW
    b = VW.Bestand(list(fm.GAME_SYSTEMS) + list(fm.OPTIONAL_GAME_SYSTEMS),
                   fm.PL.wurzeln)
    b.COVER_PAUSE = b.LISTE_PAUSE = 0
    raus = collections.OrderedDict()
    for sk in sorted(b.systeme) + [VW.ARCADE]:
        if b.bekannt(sk) and b.boxart_moeglich(sk):
            spiele = b.spiele(sk)
            if spiele:
                raus[sk] = {"spiele": len(spiele),
                            "fehlend": b._fehlend(sk, spiele)}
    return raus, b.art_basen()


def auftrag(f, welt):
    """Den Miniaturen-Auftrag schreiben lassen und zurueckgeben."""
    import fe.art as ART
    geo = f._vorbereitung_geo()
    if geo is None:
        raise RuntimeError("keine Kastengroesse")
    geos = f.vorbereitungs_kaesten(geo)
    cover, spiele = collections.OrderedDict(), 0
    for item, sk in f._cover_eintraege():
        if item[1] == "game":
            spiele += 1
        try:
            ziele = f.cover_ziele(item, sk, geos, True)
        except Exception:                                # noqa: BLE001
            continue
        for pfad, bw, bh in ziele:
            k = cover.setdefault(pfad, [])
            if (bw, bh) not in k:
                k.append((bw, bh))
    logos = list(f.kategorie_logo_auftraege())
    treffer = eichen(welt, ART, cover)
    ART.quelldaten_vergessen()
    f._prewarm_auftrag_schreiben(list(cover.items()), logos)
    with open(f.AUFTRAG_DATEI, encoding="utf-8") as d:
        a = json.load(d)
    a["spiele"], a["mit_cover"] = spiele, len(cover)
    a["bedarf"] = sum(len(k) for k in cover.values()) + len(logos)
    a["versatz"], a["treffer"] = welt.versatz, treffer
    return a


def eichen(welt, ART, cover, proben=400):
    """Liegen auf der Karte schon Miniaturen vom MiSTer, verraten ihre
    Namen, welche Zeit er sieht: Der Versatz, mit dem die meisten passen,
    gilt. Ohne Treffer bleibt es bei der Annahme. -> Treffer je Versatz"""
    vorhanden = set()
    try:
        for u in os.scandir(ART.THUMB_CACHE_DIR):
            if u.is_dir():
                vorhanden.update(e.name[:-4] for e in os.scandir(u.path)
                                 if e.name.endswith(".art"))
    except OSError:
        pass
    angenommen, zahl = welt.versatz, {}
    welt.versatz = 0
    ohne = []
    for p in cover:
        if len(ohne) >= proben:
            break
        try:
            st = os.stat(p)
        except OSError:
            continue
        if p.startswith(FAT + "/") and (
                welt.arten[FAT] == "fat"
                or ohne_zone(st.st_mtime, st.st_ctime)):
            ohne.append(p)
    if vorhanden and ohne:
        for v in sorted({angenommen, 0, 3600, 7200}):
            welt.versatz = v
            ART.quelldaten_vergessen()
            zahl[v] = sum(ART._thumb_cache_key(p, b, h) in vorhanden
                          for p in ohne for b, h in cover[p])
    welt.versatz = angenommen
    if zahl and max(zahl.values()) > zahl.get(angenommen, 0):
        welt.versatz = max(zahl, key=lambda v: zahl[v])
    return {str(v): n for v, n in zahl.items()}


def module_vorladen():
    """Alles aus der Standardbibliothek, was Dragend irgendwo braucht:
    bevor die Pfadfunktionen getauscht sind, und damit PyInstaller es in die
    EXE nimmt (dort gibt es nur, was hier steht).
    tools/test_dragend_pc_kartenmini.py vergleicht die Liste mit Dragend."""
    import array, base64, bisect, cProfile, collections  # noqa: F401,E401
    import concurrent.futures, csv, ctypes, ctypes.util   # noqa: F401,E401
    import datetime, difflib, errno, filecmp, gc, glob    # noqa: F401,E401
    import hashlib, importlib.machinery                   # noqa: F401,E401
    import html, http.client, http.server, importlib.util # noqa: F401,E401
    import ipaddress, itertools, logging, math, mmap      # noqa: F401,E401
    import operator, pickle, platform, pstats, queue      # noqa: F401,E401
    import random, re, secrets, select, signal, socket, ssl # noqa: F401,E401
    import struct, subprocess, tempfile, threading        # noqa: F401,E401
    import traceback, unicodedata, urllib.error           # noqa: F401,E401
    import urllib.parse, urllib.request, warnings, wave   # noqa: F401,E401
    import xml.etree.ElementTree, zipfile, zlib           # noqa: F401,E401
    import encodings.idna, encodings.latin_1              # noqa: F401,E401
    import encodings.utf_16, encodings.cp1252             # noqa: F401,E401
    try:
        import PIL.Image                                  # noqa: F401
        PIL.Image.init()
    except ImportError:
        pass


def main(argv):
    with open(argv[0], encoding="utf-8") as d:
        w = json.load(d)
    aus = w["ergebnis"]
    echt_open, echt_ersetzen = builtins.open, os.replace

    def melden(was, **mehr):
        with echt_open(aus + ".stand", "w", encoding="utf-8") as d:
            json.dump(dict(mehr, was=was), d)

    def fertig(erg):
        with echt_open(aus + ".tmp", "w", encoding="utf-8") as d:
            json.dump(erg, d, ensure_ascii=False)
        echt_ersetzen(aus + ".tmp", aus)
    try:
        module_vorladen()
        linux_ersatz()
        netz_und_programme_aus()
        welt = Welt(w["karte"], w["ablage"], w.get("usb"),
                    w.get("versatz", 0), w.get("art", "exfat"),
                    w.get("usb_art", "ntfs"))
        welt.einhaengen()
        melden("laden")
        fm, f = dragend_starten(w["code"], w["breite"], w["hoehe"], melden)
        erg = {}
        if "fehlend" in w["was"]:
            melden("cover_suchen")
            erg["fehlend"], erg["basen"] = fehlende_cover(fm)
        if "auftrag" in w["was"]:
            melden("auftrag")
            erg["auftrag"] = auftrag(f, welt)
        fertig(erg)
        code = 0
    except BaseException:                                # noqa: BLE001
        import traceback
        fertig({"fehler": traceback.format_exc()})
        code = 1
    # Dragends Hintergrundfaeden sollen nichts mehr anfangen
    sys.stdout.flush() if sys.stdout else None
    os._exit(code)


if __name__ == "__main__":
    main(sys.argv[1:])
