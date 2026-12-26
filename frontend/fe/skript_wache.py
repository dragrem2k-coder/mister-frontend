#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Laeuft gerade ein Skript, das MiSTer gestartet hat? - Build 398.

NUTZER (Cirdan, mit Foto): "Ich hab ausserhalb vom Frontend das Update
All gestartet... waehrenddessen klingt es sich ein und startet die
Ordner Suche etc. ... jetzt haengt man da fest, im Hintergrund laeuft
Update all und die Dialoge im Fokus vom Frontend sind ausserhalb des
Fokus und nicht wegklickbar. Mittlerweile sieht man auch nicht mehr ob
Update All was macht."

WAS PASSIERT: Update All laeuft aus MiSTers OSD (Scripts) und schreibt
in denselben Bildspeicher, in den Dragend zeichnet. Dragend wartet
waehrenddessen in open_osd() auf eine Rueckkehr-Taste - und die Tasten,
mit denen man Update All bedient (B, Esc ...), sind genau solche. Oder
das Zeitlimit dort laeuft ab. Dann holt Dragend sich Bild und Eingabe
zurueck, der ROM-Waechter sieht die vielen neuen Dateien von Update
All und liest neu ein - mitten ueber der Update-All-Ausgabe, und die
Tasten gehen nicht mehr an das Skript.

WIE MiSTer SKRIPTE STARTET (Main_MiSTer, menu.cpp, MENU_SCRIPTS):
popen(<Pfad des Skripts>) - das Skript ist also ein Kindprozess des
MiSTer-Hauptprogramms ("/bin/sh -c /media/fat/Scripts/update_all.sh").

DIE REGEL: ein Skript laeuft, wenn es einen Prozess gibt,
  - in dessen Aufruf ein Pfad unter ".../Scripts/" steht,
  - der vom MiSTer-Hauptprogramm abstammt (so startet das OSD Skripte -
    ein Dienst wie zaparoo.sh, der sich vom Start an abkoppelt, haengt
    an init und zaehlt nicht; sonst hielte Dragend fuer immer still),
  - und der weder Dragend selbst noch ein Vorfahr oder ein Kind von
    Dragend ist (Dragend kann selbst aus Scripts gestartet sein, und
    was Dragend selbst startet, zeigt Dragend selbst an).

Nur gelesen: /proc/<pid>/stat und /proc/<pid>/cmdline.

BUILD 464: SkriptWache liest nur noch, was seit dem vorigen Blick neu ist.
"""
import os
import time

SKRIPT_MARKE = "/Scripts/"
MISTER_NAMEN = ("MiSTer",)          # comm beginnt so: MiSTer, MiSTer_RA ...
TAKT = 1.0                          # Sekunden zwischen zwei Blicken
ALLES_NEU = 30                      # jeder wievielte Blick alles neu liest


def _stat(proc, pid):
    """(comm, ppid) eines Prozesses - oder None."""
    try:
        with open(os.path.join(proc, pid, "stat"), "rb") as f:
            roh = f.read().decode("utf-8", "replace")
    except OSError:
        return None
    # "1234 (name mit ) drin) S 1 ..." - der Name steht zwischen der
    # ersten "(" und der LETZTEN ")"
    a, b = roh.find("("), roh.rfind(")")
    if a < 0 or b < a:
        return None
    rest = roh[b + 1:].split()
    try:
        return roh[a + 1:b], int(rest[1])
    except (IndexError, ValueError):
        return None


def _aufruf(proc, pid):
    try:
        with open(os.path.join(proc, pid, "cmdline"), "rb") as f:
            teile = f.read().split(b"\x00")
    except OSError:
        return []
    return [t.decode("utf-8", "replace") for t in teile if t]


def laufende_skripte(proc="/proc", eigene=None):
    """Die Namen der Skripte, die MiSTer gerade laufen laesst (z. B.
    ["update_all.sh"]) - leer, wenn keins."""
    eigene = os.getpid() if eigene is None else eigene
    try:
        pids = [p for p in os.listdir(proc) if p.isdigit()]
    except OSError:
        return []
    baum = {}
    for p in pids:
        s = _stat(proc, p)
        if s is not None:
            baum[int(p)] = s
    return aus_baum(proc, eigene, baum)


def aus_baum(proc, eigene, baum):
    """Dasselbe aus schon gelesenen Prozessen: {Nummer: (Name, Vater)}."""
    mister = {pid for pid, (comm, _pp) in baum.items()
              if comm.startswith(MISTER_NAMEN)}
    if not mister:
        return []
    vorfahren = set()
    p = eigene
    while p in baum and p not in vorfahren and p > 1:
        vorfahren.add(p)
        p = baum[p][1]

    def herkunft(pid):
        """"eigen", "mister" oder None - wem der Prozess entstammt."""
        gesehen = set()
        p = baum.get(pid, (None, 0))[1]
        while p > 1 and p not in gesehen:
            if p == eigene:
                return "eigen"
            if p in mister:
                return "mister"
            gesehen.add(p)
            if p not in baum:
                return None
            p = baum[p][1]
        return None

    namen = []
    for pid in sorted(baum):
        if pid in vorfahren or pid in mister:
            continue
        if herkunft(pid) != "mister":
            continue
        for teil in _aufruf(proc, str(pid)):
            if SKRIPT_MARKE in teil:
                name = os.path.basename(teil.split()[0]) if teil.split() \
                    else teil
                if name and name not in namen:
                    namen.append(name)
                break
    return namen


class SkriptWache(object):
    """Schaut hoechstens alle TAKT Sekunden nach (laufende_skripte())."""

    def __init__(self, proc="/proc", takt=TAKT, uhr=time.monotonic):
        self.proc = proc
        self.takt = takt
        self.uhr = uhr
        self.laufend = []
        self._zuletzt = None
        self._baum = {}             # was beim vorigen Blick lief
        self._jung = ()             # davon beim vorigen Blick neu
        self._blicke = 0

    def pruefen(self, sofort=False):
        """True, wenn gerade ein MiSTer-Skript laeuft."""
        jetzt = self.uhr()
        if sofort or self._zuletzt is None \
                or jetzt - self._zuletzt >= self.takt:
            self._zuletzt = jetzt
            try:
                self.laufend = self._blick()
            except Exception:                            # noqa: BLE001
                self.laufend, self._baum = [], {}
        return bool(self.laufend)

    def _blick(self):
        """BUILD 464: NUR DIE NEUEN PROZESSE ANSEHEN. Alle zu lesen kostete
        am Geraet 44 ms am Stueck, je Sekunde einmal, im Hauptfaden: im
        Leerlauf mehr als ein Drittel von Dragends Rechenzeit, beim
        Blaettern ein Ruckler. Ein Skript bringt immer eine neue Nummer
        mit, und die Nummern allein zu holen kostet 1,2 ms.

        Die Neuen vom vorigen Blick werden noch einmal gelesen: zwischen
        fork() und exec() traegt ein Prozess noch den Namen seines Vaters.
        Nummern werden wiederverwendet, deshalb liest jeder ALLES_NEU-te
        Blick alles neu. Laeuft ein Skript, wird jedes Mal voll gelesen."""
        self._blicke += 1
        jetzt = {int(p) for p in os.listdir(self.proc) if p.isdigit()}
        alt = self._baum
        neu = jetzt.difference(alt)
        voll = bool(self.laufend) or self._blicke % ALLES_NEU == 0
        if voll:
            alt = {}
        elif not neu and not self._jung:
            for p in [p for p in alt if p not in jetzt]:
                del alt[p]
            return []
        baum = {p: s for p, s in alt.items() if p in jetzt}
        for p in jetzt if voll else neu.union(
                p for p in self._jung if p in jetzt):
            s = _stat(self.proc, str(p))
            if s is not None:
                baum[p] = s
        self._baum, self._jung = baum, neu
        return aus_baum(self.proc, os.getpid(), baum)
