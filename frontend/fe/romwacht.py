#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der ROM-Waechter (Build 258).

NUTZERWUNSCH: "wenn ich im laufenden Betrieb mit WinSCP oder MiSTer
Companion ROMs entferne oder neue hinzufuege, erkennt das Frontend
diese nicht, ohne die Spieleliste neu einzulesen. Kann man das on the
fly machen?"

DIE HALBE ARBEIT WAR SCHON DA, und darum ist dieses Modul so klein:

  * _games_signature() in fe/scan.py bildet seit jeher einen
    Fingerabdruck je System - je ROM-Ordner ein os.path.getmtime(),
    mehr nicht.
  * scan_games() liest seit Build 248 NUR die Systeme neu ein, deren
    Fingerabdruck sich geaendert hat.
  * Build 251 hat daraus den Menuepunkt "nur das Geaenderte nachlesen"
    gemacht, ausgeloest vom Speicher-Waechter.

Es fehlte also weder das Erkennen noch das Nachlesen - es fehlte, dass
im LAUFENDEN Betrieb jemand nachfragt. Genau das tut dieser Waechter,
und er benutzt dafuer dieselbe Mechanik: er setzt denselben Grund, den
auch der Speicher-Waechter setzt, und der vorhandene Menuepunkt
erledigt den Rest.

DREI ENTSCHEIDUNGEN, DIE DEN UNTERSCHIED MACHEN

1. ER LIEST NICHT VON SELBST NACH. Das dauert bei einer grossen
   Sammlung Sekunden bis Minuten, und mitten im Scrollen waere es ein
   sichtbarer Haenger. Es ist ausserdem eine Entscheidung des Nutzers
   und keine des Programms - dieselbe Linie wie beim Speicher-Waechter
   seit Build 213.

2. ER LAEUFT NUR IM RUHEMOMENT. Ein Fingerabdruck ist ein Dutzend
   Dateisystemzugriffe; die haben im Zeichenweg nichts verloren.
   Eigene Uhr (ROMWACHT_TAKT), damit auch der Ruhemoment nicht
   staendig auf die Karte greift.

3. ER SIEHT NUR DIE OBERSTE EBENE - UND DEN GEOEFFNETEN ORDNER.
   Das ist die wichtigste Einschraenkung, und sie ist keine
   Nachlaessigkeit: ein rekursiver Fingerabdruck wurde in v1.32 schon
   einmal gebaut und WIEDER ENTFERNT, weil bei einer grossen Sammlung
   ueber USB jeder Start minutenlang dauerte, bevor ueberhaupt ein
   Bild kam (die Begruendung steht woertlich im Docstring von
   _games_signature()). Ein ROM, das direkt in games/SNES/ landet,
   wird also erkannt; eines in games/SNES/Hacks/ nicht.
   Ausnahme seit Build 487: ZELDA_MSU und SMW_HACKS, siehe tief_lesen()
   in fe/scan.py.

   Der Ausgleich kostet genau einen zusaetzlichen Zugriff: der Ordner,
   den der Nutzer GERADE ANSIEHT, wird mitgeprueft. Dort ist die
   Erwartung "das muesste jetzt auftauchen" am groessten, und es ist
   ein einziger getmtime() mehr.

WAS ER NICHT KANN: Karte raus, am PC bearbeiten, wieder rein. Dann
laeuft das Frontend nicht. Und inotify waere die vollstaendige
Loesung, braucht aber eine Ueberwachung JE ORDNER - bei 30.000 Ordnern
also 30.000 Stueck, gegen ein Standardlimit, das auf kleinen Systemen
oft bei 8192 liegt. Das waere zu messen, bevor man es verspricht.
"""
import ctypes
import ctypes.util
import errno
import os
import struct
import threading
import time

from fe.log import LOG

# Wie oft hoechstens nachgesehen wird.
#
# BUILD 361 (Nutzerwunsch: "koennen wir den ROM-Waechter flotter
# bekommen, so dass hinzukopierte ROMs direkt mit angezeigt werden?"):
# 4 statt 20 Sekunden. Ein Blick ist ein getmtime() je Systemordner -
# auf der Karte ein paar Millisekunden, und er laeuft nur, wenn niemand
# eine Taste drueckt. Seit diesem Build ist der Blick ohnehin nur noch
# der Ersatz: wo Linux Aenderungen selbst meldet (inotify, siehe
# Melder unten), kommt die Meldung sofort. Gebraucht wird der Blick
# fuer Netzlaufwerke - was am PC auf das NAS kopiert wird, meldet Linux
# nicht.
ROMWACHT_TAKT = 4.0

# Obergrenze fuer die zusaetzlich beobachteten Ordner (der geoeffnete
# und seine Kette nach oben). Ohne sie waere eine tief verschachtelte
# Navigation ein wachsender Posten bei jedem Blick.
MAX_EXTRA = 8


def _mtime(pfad):
    try:
        return int(os.path.getmtime(pfad))
    except OSError:
        return None


class RomWaechter(object):
    """Merkt sich den Fingerabdruck beim Einlesen und meldet
    Aenderungen.

    Eine kleine Klasse und keine Modulvariablen - aus demselben Grund
    wie beim SpeicherWaechter: so kann der Test mehrere unabhaengig
    voneinander laufen lassen, und im Programm gibt es genau einen.

    `signatur_fn` wird hereingereicht statt hier importiert. Das ist
    kein Selbstzweck: der Test kann damit zaehlen, wie oft wirklich
    nachgesehen wird, ohne das halbe Frontend zu starten."""

    def __init__(self, signatur_fn=None):
        self._signatur_fn = signatur_fn
        self.stand = None            # {syskey: fingerabdruck}
        self.extra = {}              # {pfad: mtime}
        self.naechster_blick = 0.0
        self.gemeldet = None
        self.blicke = 0              # nur fuer Test und Diagnose
        # Build 361: wann zuletzt nachgesehen wurde, wann sich dabei
        # zuletzt etwas BEWEGT hat (auch nach der ersten Meldung - so
        # sieht das Frontend, ob noch kopiert wird), und welche Systeme
        # betroffen sind (fuer das gezielte Nachlesen).
        self.letzter_blick = None
        self.letzte_bewegung = None
        self.geaendert_sk = set()
        self._zuletzt = None
        self._zuletzt_extra = {}
        self.wurzeln_fn = None       # -> [(Ordner, Systemkey)]
        # Build 373: der Blick im eigenen Faden (pruefen_im_faden()).
        self._faden = None
        self._ergebnis = None        # (Generation, Startzeit, Messung)
        self._gen = 0
        self._sperre = threading.Lock()

    # -- Signatur ---------------------------------------------------
    def _signatur(self):
        if self._signatur_fn is not None:
            return self._signatur_fn()
        from fe.scan import _games_signature
        return _games_signature()[1]

    def merken(self, extra_pfade=(), stand=None):
        """Den jetzigen Stand als "so war es beim Einlesen"
        festhalten. Nach jedem Einlesen der Spieleliste zu rufen -
        sonst meldet der Waechter die gerade eingelesene Aenderung
        gleich noch einmal."""
        try:
            # Build 452: beim Start hat das Einlesen ihn gerade gebildet -
            # dann nicht noch einmal jeden Ordner auf USB fragen.
            self.stand = self._signatur() if stand is None else stand
        except Exception:                                # noqa: BLE001
            self.stand = None
        self.extra = {p: _mtime(p) for p in self._begrenzt(extra_pfade)}
        self.gemeldet = None
        self.geaendert_sk = set()
        self.letzte_bewegung = None
        self._zuletzt = self.stand
        self._zuletzt_extra = dict(self.extra)
        # Build 373: was ein Faden noch VOR diesem Stand gemessen hat,
        # gilt nicht mehr.
        with self._sperre:
            self._gen += 1
            self._ergebnis = None

    @staticmethod
    def _begrenzt(pfade):
        raus = []
        for p in pfade or ():
            if p and p not in raus:
                raus.append(p)
            if len(raus) >= MAX_EXTRA:
                break
        return raus

    # -- Pruefen ----------------------------------------------------
    def pruefen(self, extra_pfade=(), jetzt=None):
        """Hat sich etwas geaendert? Liefert eine kurze Beschreibung
        ("SNES") oder None.

        Meldet jede Aenderung nur EINMAL - sonst stuende die Meldung
        bei jedem Durchgang durch den Ruhemoment wieder da. Erst ein
        erneutes merken() (also ein Nachlesen) macht den Weg frei.

        BUILD 361: nebenher wird mitgeschrieben, wann sich zuletzt
        etwas BEWEGT hat (letzte_bewegung - auch nach der ersten
        Meldung, solange noch kopiert wird) und welche Systeme betroffen
        sind (geaendert_sk). Das Frontend liest erst nach, wenn sich
        einen ganzen Blick lang nichts mehr bewegt hat."""
        if jetzt is None:
            jetzt = time.monotonic()
        if jetzt < self.naechster_blick:
            return None
        self.naechster_blick = jetzt + ROMWACHT_TAKT
        if self.stand is None:
            return None
        self.blicke += 1
        self.letzter_blick = jetzt
        return self.auswerten(self.messen(extra_pfade), jetzt)

    # -- Build 373: messen und auswerten getrennt ----------------------
    #
    # NUTZER: "warum stockt der Schnee alle 5 Sekunden kurz?" - und die
    # Gegenprobe ("ja, ist der ROM-Waechter"). Der Blick fragt alle
    # ROMWACHT_TAKT Sekunden jeden Systemordner auf Karte, USB und NAS
    # nach seiner Zeit; ueber USB oder das Netz sind das Zehntel- bis
    # halbe Sekunden, in denen der Hauptlauf nichts anderes tut. Das
    # MESSEN (nur Dateisystem, kein Zustand) laeuft deshalb in einem
    # eigenen Faden - Python gibt die Rechenzeit frei, solange es auf
    # das Dateisystem wartet. Das AUSWERTEN (der ganze Zustand) bleibt
    # im Hauptlauf; dort kommt nur noch das fertige Ergebnis an.
    def messen(self, extra_pfade=()):
        """(Pfade, {Pfad: mtime}, Signatur oder die Ausnahme) - liest nur,
        aendert nichts; darf in einem Faden laufen."""
        pfade = self._begrenzt(extra_pfade)
        mtimes = {p: _mtime(p) for p in pfade}
        try:
            sig = self._signatur()
        except Exception as e:                           # noqa: BLE001
            sig = e
        return pfade, mtimes, sig

    def pruefen_im_faden(self, extra_pfade=(), jetzt=None):
        """Wie pruefen(), aber das Messen laeuft im Faden (Build 373).

        Liefert die Meldung eines FERTIGEN Blicks (oder None). Ist ein
        Blick faellig und keiner unterwegs, wird einer gestartet - sein
        Ergebnis kommt beim naechsten Aufruf an. Zaehlt als Zeitpunkt
        des Blicks der Moment, in dem er gestartet wurde."""
        if jetzt is None:
            jetzt = time.monotonic()
        with self._sperre:
            fertig = self._ergebnis
            self._ergebnis = None
            gen = self._gen
        if fertig is not None:
            f_gen, f_start, f_messung = fertig
            if f_gen == gen and self.stand is not None:
                self.blicke += 1
                self.letzter_blick = f_start
                return self.auswerten(f_messung, f_start)
            return None
        if self._faden is not None and self._faden.is_alive():
            return None
        if jetzt < self.naechster_blick:
            return None
        self.naechster_blick = jetzt + ROMWACHT_TAKT
        if self.stand is None:
            return None
        pfade = list(extra_pfade or ())
        start = jetzt

        def _lauf():
            m = self.messen(pfade)
            with self._sperre:
                if gen == self._gen:
                    self._ergebnis = (gen, start, m)
        self._faden = threading.Thread(target=_lauf, name="romwacht",
                                       daemon=True)
        self._faden.start()
        return None

    def auswerten(self, messung, jetzt):
        """Eine Messung gegen den gemerkten Stand halten (Hauptlauf).
        Zaehlt keinen Blick - das tun pruefen() und pruefen_im_faden()."""
        # 1. Der geoeffnete Ordner. Zuerst, weil es der billigste Teil
        #    ist und der haeufigste Fall: der Nutzer sieht hin.
        pfade, mtimes, neu_sig = messung
        meldung = None
        for p in pfade:
            jetzt_m = mtimes.get(p)
            if (p in self._zuletzt_extra
                    and self._zuletzt_extra[p] != jetzt_m):
                self.letzte_bewegung = jetzt
            self._zuletzt_extra[p] = jetzt_m
            vorher = self.extra.get(p, "__neu__")
            if vorher == "__neu__":
                # Erst jetzt im Blick - merken, aber nicht melden. Ein
                # Ordnerwechsel ist keine Aenderung am Dateisystem.
                self.extra[p] = jetzt_m
                continue
            if jetzt_m != vorher:
                self.extra[p] = jetzt_m
                self.letzte_bewegung = jetzt
                sk = self._system_zu(p)
                if sk:
                    self.geaendert_sk.add(sk)
                name = os.path.basename(p.rstrip("/")) or p
                if meldung is None and self.gemeldet != ("ordner", name):
                    self.gemeldet = ("ordner", name)
                    LOG("ROM-Waechter: Ordner %r hat sich geaendert"
                        % name)
                    meldung = name

        # 2. Die Systeme - auch nach einer Ordnermeldung, damit die
        #    Bewegung vollstaendig mitgeschrieben wird.
        if isinstance(neu_sig, Exception):
            return meldung
        neu = neu_sig
        if neu and self._zuletzt is not None and neu != self._zuletzt:
            self.letzte_bewegung = jetzt
        if neu:
            self._zuletzt = neu
        if meldung is not None:
            return meldung
        if not neu or neu == self.stand:
            return None
        geaendert = sorted(
            sk for sk in set(neu) | set(self.stand)
            if neu.get(sk) != self.stand.get(sk))
        if not geaendert:
            return None
        self.geaendert_sk.update(geaendert)
        marke = ("system", tuple(geaendert))
        if self.gemeldet == marke:
            return None
        self.gemeldet = marke
        # DER STAND WIRD HIER NICHT UEBERNOMMEN. Sonst waere die
        # Meldung nach dem ersten Mal weg, und wer sie verpasst hat,
        # saesse wieder vor einer Liste, die nicht stimmt - genau das
        # Problem, das Build 251 beim Speicher-Waechter behoben hat.
        # Uebernommen wird er erst beim naechsten merken(), also nach
        # dem Nachlesen.
        text = ", ".join(geaendert[:3])
        if len(geaendert) > 3:
            text += " +%d" % (len(geaendert) - 3)
        LOG("ROM-Waechter: geaendert: %s" % text)
        return text

    def _system_zu(self, pfad):
        """Systemkey eines Ordners - ueber wurzeln_fn (Build 361)."""
        if self.wurzeln_fn is None:
            return None
        try:
            from fe.scan import system_zu_pfad
            return system_zu_pfad(pfad, self.wurzeln_fn())
        except Exception:                                # noqa: BLE001
            return None


# ---------------------------------------------------------------------------
# BUILD 361: LINUX MELDET SELBST (inotify)
#
# Statt alle paar Sekunden nachzusehen, sagt der Kernel Bescheid, sobald
# in einem beobachteten Ordner eine Datei dazukommt, fertig geschrieben,
# umbenannt oder geloescht wird. Im Leerlauf kostet das nichts: abgeholt
# wird mit einem nicht blockierenden read() im Ruhemoment des Hauptlaufs,
# ohne eigenen Faden.
#
# BEOBACHTET WIRD, WAS DER BLICK AUCH SIEHT: die Systemordner auf jeder
# Spiele-Wurzel, alle Unterordner von ZELDA_MSU und SMW_HACKS (Build 487),
# dazu jeder Ordner, den der Nutzer oeffnet, und jeder, der neu entsteht (bis
# MAX_ORDNER_DAZU). Rekursiv ueber die ganze Sammlung waere eine
# Beobachtung je Ordner - bei 30.000 Ordnern gegen ein Limit, das auf
# kleinen Systemen bei 8192 liegt (/proc/sys/fs/inotify/
# max_user_watches). Mehr als ein Viertel davon nimmt der Melder nie.
#
# WAS LINUX NICHT MELDET: was auf einem Netzlaufwerk von einem ANDEREN
# Rechner aus geaendert wird. Dafuer bleibt der Blick (ROMWACHT_TAKT).
#
# WANN "FERTIG KOPIERT": eine Datei, die angelegt, aber noch nicht
# geschlossen wurde, wird gerade geschrieben. Solange es so eine gibt
# (und sie juenger als OFFEN_HOECHSTENS ist), wartet das Frontend mit
# dem Nachlesen. WinSCP schreibt in "<name>.filepart" und benennt am
# Ende um - Zwischendateien zaehlen nicht, die Umbenennung schon.
# ---------------------------------------------------------------------------
IN_CLOSE_WRITE = 0x00000008
IN_MOVED_FROM = 0x00000040
IN_MOVED_TO = 0x00000080
IN_CREATE = 0x00000100
IN_DELETE = 0x00000200
IN_DELETE_SELF = 0x00000400
IN_MOVE_SELF = 0x00000800
IN_Q_OVERFLOW = 0x00004000
IN_IGNORED = 0x00008000
IN_ISDIR = 0x40000000
IN_NONBLOCK = 0o4000
IN_CLOEXEC = 0o2000000

MASKE = (IN_CLOSE_WRITE | IN_MOVED_FROM | IN_MOVED_TO | IN_CREATE
         | IN_DELETE | IN_DELETE_SELF | IN_MOVE_SELF)

MAX_ORDNER_DAZU = 256
NEUE_ORDNER = 64              # Build 487: je neuem Ordner hoechstens so viele
OFFEN_HOECHSTENS = 120.0
ZWISCHENDATEI = (".filepart", ".part", ".tmp", ".crdownload", "~")
_KOPF = struct.Struct("iIII")


def _limit_lesen(pfad="/proc/sys/fs/inotify/max_user_watches"):
    try:
        with open(pfad) as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return 8192


class Melder(object):
    """Ein inotify-Deskriptor fuer die beobachteten Ordner.

    `libc` wird hereingereicht (Test), sonst per ctypes geladen. Gibt es
    inotify nicht, ist `aktiv` False und alles hier tut nichts - der
    Blick in RomWaechter.pruefen() arbeitet dann allein."""

    def __init__(self, libc=None, limit=None):
        self.fd = None
        self.aktiv = False
        self._wd = {}                # wd -> Ordner
        self._ordner = {}            # Ordner -> wd
        self.offen = {}              # Pfad -> Zeitpunkt (angelegt, offen)
        self.ueberlauf = False
        self.letztes_ereignis = None
        self.ereignisse = 0          # nur fuer Test und Diagnose
        self._dazu = []
        try:
            self._libc = libc or ctypes.CDLL(
                ctypes.util.find_library("c") or "libc.so.6",
                use_errno=True)
            self._libc.inotify_init1.argtypes = [ctypes.c_int]
            self._libc.inotify_add_watch.argtypes = [
                ctypes.c_int, ctypes.c_char_p, ctypes.c_uint32]
            self._libc.inotify_rm_watch.argtypes = [ctypes.c_int,
                                                    ctypes.c_int]
        except (OSError, AttributeError):
            self._libc = None
        lim = limit if limit is not None else _limit_lesen()
        self._grenze = max(16, lim // 4)

    def starten(self, ordner):
        """Die Systemordner beobachten. Ruft man es erneut (nach einem
        Nachlesen), kommen neue Ordner dazu; alte bleiben."""
        if self._libc is None:
            return False
        if self.fd is None:
            fd = self._libc.inotify_init1(IN_NONBLOCK | IN_CLOEXEC)
            if fd < 0:
                LOG("ROM-Waechter: inotify nicht verfuegbar (errno %d) - "
                    "es bleibt beim Nachsehen alle %.0f s"
                    % (ctypes.get_errno(), ROMWACHT_TAKT))
                self._libc = None
                return False
            self.fd = fd
            self.aktiv = True
        for o in ordner:
            self.fest_beobachten(o)
        return True

    def fest_beobachten(self, ordner):
        """Dauerhaft beobachten - faellt nicht heraus, wenn viele Ordner
        geoeffnet werden (Build 487)."""
        if ordner in self._dazu:
            self._dazu.remove(ordner)
        return self._beobachten(ordner)

    def _beobachten(self, ordner):
        if self.fd is None or not ordner:
            return False
        if ordner in self._ordner:
            return True
        if len(self._ordner) >= self._grenze:
            return False
        wd = self._libc.inotify_add_watch(
            self.fd, os.fsencode(ordner), MASKE)
        if wd < 0:
            return False
        # Umbenannt: dieselbe Beobachtung, der alte Name gilt nicht mehr
        alt = self._wd.get(wd)
        if alt is not None:
            self._ordner.pop(alt, None)
            if alt in self._dazu:
                self._dazu.remove(alt)
        self._wd[wd] = ordner
        self._ordner[ordner] = wd
        return True

    def ordner_dazu(self, ordner):
        """Einen geoeffneten Ordner zusaetzlich beobachten. Die aeltesten
        so dazugenommenen fallen heraus, wenn es mehr als
        MAX_ORDNER_DAZU werden."""
        if not self.aktiv or not ordner or ordner in self._ordner:
            return
        if self._beobachten(ordner):
            self._dazu.append(ordner)
            while len(self._dazu) > MAX_ORDNER_DAZU:
                alt = self._dazu.pop(0)
                wd = self._ordner.pop(alt, None)
                if wd is not None:
                    self._wd.pop(wd, None)
                    self._libc.inotify_rm_watch(self.fd, wd)

    def _neuer_ordner(self, ordner, rest=None):
        """Build 487: Ein Ordner ist gerade entstanden. Kopierprogramme
        legen erst den leeren Ordner an und fuellen ihn danach - ohne eigene
        Beobachtung saehe hier niemand, was hineinkommt. Was schon drin ist,
        bevor die Beobachtung steht, wird mitgenommen (`rest` begrenzt es,
        falls jemand einen riesigen Baum hineinschiebt)."""
        if rest is None:
            rest = [NEUE_ORDNER]
            # Der Ordner darueber bekommt gerade Zuwachs, er soll bleiben
            oben = os.path.dirname(ordner)
            if oben in self._dazu:
                self._dazu.remove(oben)
                self._dazu.append(oben)
        if rest[0] <= 0:
            return
        rest[0] -= 1
        # Gab es hier schon einen Ordner dieses Namens, gehoert die alte
        # Beobachtung nicht zu diesem
        wd = self._ordner.pop(ordner, None)
        fest = wd is not None and ordner not in self._dazu
        if wd is not None:
            self._wd.pop(wd, None)
            self._libc.inotify_rm_watch(self.fd, wd)
            if not fest:
                self._dazu.remove(ordner)
        if fest:
            self._beobachten(ordner)
        else:
            self.ordner_dazu(ordner)
        try:
            with os.scandir(ordner) as es:
                unter = [e.path for e in es
                         if e.is_dir(follow_symlinks=False)
                         and not e.name.startswith(".")]
        except OSError:
            return
        for u in unter:
            self._neuer_ordner(u, rest)

    @property
    def anzahl(self):
        return len(self._ordner)

    def abholen(self, jetzt=None):
        """Was seit dem letzten Mal passiert ist: die Menge der Ordner,
        in denen sich etwas geaendert hat. Blockiert nie."""
        if not self.aktiv or self.fd is None:
            return set()
        if jetzt is None:
            jetzt = time.monotonic()
        geaendert = set()
        while True:
            try:
                daten = os.read(self.fd, 65536)
            except BlockingIOError:
                break
            except OSError as e:
                if e.errno in (errno.EAGAIN, errno.EINTR):
                    break
                LOG("ROM-Waechter: inotify lesen: %s" % e)
                break
            if not daten:
                break
            self._zerlegen(daten, jetzt, geaendert)
        if geaendert:
            self.letztes_ereignis = jetzt
        return geaendert

    def _zerlegen(self, daten, jetzt, geaendert):
        pos = 0
        while pos + _KOPF.size <= len(daten):
            wd, maske, _cookie, laenge = _KOPF.unpack_from(daten, pos)
            pos += _KOPF.size
            name = daten[pos:pos + laenge].split(b"\0", 1)[0]
            pos += laenge
            name = os.fsdecode(name) if name else ""
            self.ereignisse += 1
            if maske & IN_Q_OVERFLOW:
                # Zu viel auf einmal - der Kernel hat Meldungen
                # verworfen. Dann gilt jeder beobachtete Ordner als
                # geaendert.
                self.ueberlauf = True
                geaendert.update(self._ordner)
                continue
            ordner = self._wd.get(wd)
            if maske & IN_IGNORED:
                if ordner is not None:
                    self._wd.pop(wd, None)
                    self._ordner.pop(ordner, None)
                continue
            if ordner is None:
                continue
            if maske & (IN_DELETE_SELF | IN_MOVE_SELF):
                geaendert.add(ordner)
                continue
            if not name or name.startswith("."):
                continue
            if name.lower().endswith(ZWISCHENDATEI):
                continue
            pfad = os.path.join(ordner, name)
            if maske & IN_ISDIR and maske & (IN_CREATE | IN_MOVED_TO):
                self._neuer_ordner(pfad)
            if maske & IN_CREATE and not maske & IN_ISDIR:
                self.offen[pfad] = jetzt
            if maske & (IN_CLOSE_WRITE | IN_MOVED_TO | IN_DELETE
                        | IN_MOVED_FROM):
                self.offen.pop(pfad, None)
            geaendert.add(ordner)

    def schreibt_noch(self, jetzt=None):
        """Wird gerade noch etwas geschrieben (angelegt, nicht
        geschlossen, und juenger als OFFEN_HOECHSTENS)?"""
        if not self.offen:
            return False
        if jetzt is None:
            jetzt = time.monotonic()
        for p in list(self.offen):
            if jetzt - self.offen[p] > OFFEN_HOECHSTENS:
                del self.offen[p]
        return bool(self.offen)

    def beenden(self):
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
        self.fd = None
        self.aktiv = False
        self._wd = {}
        self._ordner = {}
        self.offen = {}
