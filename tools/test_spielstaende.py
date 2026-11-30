#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Spielstaende sichern (Build 369, fe/spielstaende.py).

Gesichert wird, was unersetzlich ist - deshalb geprueft vor allem, dass
dabei NICHTS verloren geht: weder auf dem Ziel noch auf der Karte.

GEPRUEFT WIRD, alles in leeren Ordnern unter /tmp:
  1. Die Ziele: USB und NAS aus /proc/mounts, die Karte nie, USB zuerst.
  2. Einstellungen: Vorgaben, kaputte Datei, atomar; faellig() nur mit
     Schalter, Ziel und eingestecktem Ziel, erst nach einer Woche.
  3. Sichern: nur Geaendertes, im Spiegel wird nie geloescht, ersetzte
     Fassungen landen in alt/, zu wenig Platz kopiert nichts, Abbruch
     zwischen zwei Dateien, keine zwei Laeufe zugleich, alt/ behaelt
     die letzten ALT_BEHALTEN, keine .tmp-Reste.
  4. Zurueckspielen: Stand der Karte vorher nach alt/, ungueltige Pfade
     werden abgewiesen, vergleich() kennt fehlt/gleich/aelter/neuer.
  5. Der Bildschirm: Ziel waehlen und sichern in einem Zug, Automatik
     schalten, einzeln zurueckspielen - "Nein" steht zuerst, eine
     NEUERE Karte braucht zwei Mal "Ja".
  6. Die Automatik im Ruhemoment: eigene Uhr, Ruhe, Faden, Meldung.
  7. Menue, Texte in beiden Sprachen, Abbruch vor dem Spielstart.

Ausfuehren:
    python3 tools/test_spielstaende.py
"""
import os
import re
import shutil
import sys
import tempfile
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

import fe.spielstaende as SPST                           # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.translations as TR                             # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def schreib(p, daten, mtime=None):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(daten)
    if mtime is not None:
        os.utime(p, (mtime, mtime))


def lies(p):
    with open(p, "rb") as f:
        return f.read()


def tmp_reste(wurzel):
    return [os.path.join(o, d) for o, _u, ds in os.walk(wurzel)
            for d in ds if d.endswith(".tmp")]


TMP = tempfile.mkdtemp(prefix="dragend_spst_")
KARTE = os.path.join(TMP, "fat")
USB = os.path.join(TMP, "usb0")
ALT_WERTE = (SPST.MISTER, SPST.EINSTELLUNGEN, SPST.ziele, SPST._frei)
T0 = 1_750_000_000.0


def frisch():
    shutil.rmtree(KARTE, ignore_errors=True)
    shutil.rmtree(USB, ignore_errors=True)
    os.makedirs(os.path.join(KARTE, "frontend"))
    os.makedirs(USB)
    schreib(os.path.join(KARTE, "saves", "SNES", "smw.srm"), b"A" * 100,
            T0)
    schreib(os.path.join(KARTE, "savestates", "SNES", "smw.ss1"),
            b"S" * 300, T0)
    schreib(os.path.join(KARTE, "saves", "SNES", "halb.srm.tmp"), b"x")


SPIEGEL = lambda *t: os.path.join(USB, SPST.ORDNER, SPST.AKTUELL, *t)

try:
    SPST.MISTER = KARTE
    SPST.EINSTELLUNGEN = os.path.join(KARTE, "frontend", "spielstaende.json")

    # ------------------------------------------------------------------
    print("Test 1: die Ziele")
    m = [("/", "ext4"), ("/media/fat", "exfat"),
         ("/media/fat/cifs", "cifs"), ("/media/usb0", "vfat"),
         ("/media/usb1", "tmpfs"), ("/media/usb2", "exfat"),
         ("/media/usb0", "vfat"), ("/mnt/nas", "nfs"),
         ("/media/rdisk", "ext4")]
    z = SPST.ziele(m)
    check("USB zuerst, dann das NAS - Karte, tmpfs, Doppelte und Fremde "
          "nicht", z == [("/media/usb0", "usb"), ("/media/usb2", "usb"),
                         ("/media/fat/cifs", "netz")], z)
    mp = os.path.join(TMP, "mounts")
    schreib(mp, b"/dev/sda1 /media/usb0 vfat rw 0 0\n"
                b"//nas/x /media/fat/mein\\040nas cifs rw 0 0\nkaputt\n")
    check("/proc/mounts gelesen, Leerzeichen als \\040",
          SPST._mounts(mp) == [("/media/usb0", "vfat"),
                               ("/media/fat/mein nas", "cifs")],
          SPST._mounts(mp))
    check("ohne mounts-Datei: leer, keine Ausnahme",
          SPST._mounts(os.path.join(TMP, "gibtsnicht")) == [])

    # ------------------------------------------------------------------
    print()
    print("Test 2: Einstellungen und Faelligkeit")
    frisch()
    d = SPST.einstellungen_laden()
    check("Vorgaben: kein Ziel, Automatik AUS, nie gesichert",
          d == {"ziel": None, "auto": False, "zuletzt": 0}, d)
    schreib(SPST.EINSTELLUNGEN, b"{kaputt")
    check("kaputte Datei: Vorgaben", SPST.einstellungen_laden()["auto"]
          is False)
    schreib(SPST.EINSTELLUNGEN, b"[1, 2]")
    check("falscher Typ: Vorgaben", SPST.einstellungen_laden()["ziel"]
          is None)
    SPST.einstellungen_speichern({"ziel": USB, "auto": True,
                                  "zuletzt": 5})
    check("gespeichert und wieder gelesen",
          SPST.einstellungen_laden() == {"ziel": USB, "auto": True,
                                         "zuletzt": 5})
    check("atomar: kein .tmp", tmp_reste(os.path.join(KARTE, "frontend"))
          == [])
    v = [(USB, "usb")]
    W = SPST.WOCHE
    check("faellig: AN, Ziel da, nie gesichert",
          SPST.faellig({"auto": True, "ziel": USB, "zuletzt": 0}, v, T0))
    check("nicht faellig mit Schalter AUS",
          not SPST.faellig({"auto": False, "ziel": USB, "zuletzt": 0}, v,
                           T0))
    check("nicht faellig ohne Ziel",
          not SPST.faellig({"auto": True, "ziel": None}, v, T0))
    check("nicht faellig, wenn das Ziel nicht eingesteckt ist",
          not SPST.faellig({"auto": True, "ziel": USB, "zuletzt": 0}, [],
                           T0))
    check("nach 6 Tagen nicht, nach 7 schon",
          not SPST.faellig({"auto": True, "ziel": USB,
                            "zuletzt": T0 - W + 3600}, v, T0)
          and SPST.faellig({"auto": True, "ziel": USB,
                            "zuletzt": T0 - W}, v, T0))

    # ------------------------------------------------------------------
    print()
    print("Test 3: sichern")
    frisch()
    schritte = []
    e = SPST.sichern(USB, fortschritt=lambda i, n: schritte.append((i, n)),
                     jetzt=T0)
    check("beim ersten Mal: beide neu, 400 Bytes",
          e == {"neu": 2, "geaendert": 0, "gleich": 0, "bytes": 400,
                "abgebrochen": False}, e)
    check("Spiegel: saves und savestates, Inhalt gleich",
          lies(SPIEGEL("saves", "SNES", "smw.srm")) == b"A" * 100
          and lies(SPIEGEL("savestates", "SNES", "smw.ss1")) == b"S" * 300)
    check("die Zeit der Karte wird mitgenommen",
          abs(os.stat(SPIEGEL("saves", "SNES", "smw.srm")).st_mtime - T0)
          < 1)
    check("halbe Dateien (.tmp) werden nicht gesichert",
          not os.path.exists(SPIEGEL("saves", "SNES", "halb.srm.tmp")))
    check("Fortschritt je Datei", schritte == [(0, 2), (1, 2)], schritte)
    e = SPST.sichern(USB, jetzt=T0 + 10)
    check("beim zweiten Mal: nichts kopiert",
          e["gleich"] == 2 and e["neu"] == 0 and e["geaendert"] == 0
          and e["bytes"] == 0, e)
    check("... und kein alt/ angelegt",
          not os.path.exists(os.path.join(USB, SPST.ORDNER, SPST.ALT)))
    schreib(os.path.join(KARTE, "saves", "SNES", "smw.srm"), b"B" * 100,
            T0 + 3600)
    e = SPST.sichern(USB, jetzt=T0 + 3600)
    alt = os.path.join(USB, SPST.ORDNER, SPST.ALT, SPST._stempel(T0 + 3600),
                       "saves", "SNES", "smw.srm")
    check("gleiche Groesse, neue Zeit: als geaendert erkannt",
          e["geaendert"] == 1 and e["gleich"] == 1, e)
    check("die vorige Fassung liegt in alt/<Zeitpunkt>/",
          os.path.isfile(alt) and lies(alt) == b"A" * 100)
    check("der Spiegel hat die neue",
          lies(SPIEGEL("saves", "SNES", "smw.srm")) == b"B" * 100)
    _a, _b = os.path.join(TMP, "fat_a"), os.path.join(TMP, "fat_b")
    schreib(_a, b"x" * 10, T0)
    schreib(_b, b"y" * 10, T0 + 2)
    _zwei = SPST._gleich(_a, _b)
    schreib(_b, b"y" * 10, T0 + 3)
    _drei = SPST._gleich(_a, _b)
    schreib(_b, b"y" * 11, T0)
    check("FAT-Raster: 2 s Unterschied gilt als gleich, 3 s nicht, andere "
          "Groesse nie", _zwei and not _drei and not SPST._gleich(_a, _b)
          and not SPST._gleich(_a, os.path.join(TMP, "fehlt")))
    os.remove(os.path.join(KARTE, "savestates", "SNES", "smw.ss1"))
    SPST.sichern(USB, jetzt=T0 + 7200)
    check("auf der Karte geloescht: im Spiegel bleibt er",
          os.path.isfile(SPIEGEL("savestates", "SNES", "smw.ss1")))
    check("keine .tmp-Reste auf dem Ziel", tmp_reste(USB) == [])

    frisch()
    SPST._frei = lambda p: 10 * 1024 * 1024
    try:
        SPST.sichern(USB)
        _f = None
    except SPST.SpielstandFehler as ex:
        _f = str(ex)
    SPST._frei = ALT_WERTE[3]
    check("zu wenig Platz: Fehler mit Text, nichts kopiert",
          _f and "Platz" in _f
          and not os.path.exists(os.path.join(USB, SPST.ORDNER)), _f)
    check("... und die Sperre ist wieder frei",
          SPST._laeuft.acquire(False) and (SPST._laeuft.release() or True))

    e = SPST.sichern(USB, fortschritt=lambda i, n: SPST.abbrechen())
    check("Abbruch zwischen zwei Dateien: eine kopiert, Rest nicht",
          e["abgebrochen"] and e["neu"] == 1, e)
    e = SPST.sichern(USB)
    check("der naechste Lauf beginnt frisch und holt den Rest",
          not e["abgebrochen"] and e["neu"] == 1 and e["gleich"] == 1, e)

    SPST._laeuft.acquire()
    try:
        SPST.sichern(USB)
        _f = None
    except SPST.SpielstandFehler as ex:
        _f = str(ex)
    finally:
        SPST._laeuft.release()
    check("keine zwei Laeufe zugleich", bool(_f), _f)
    for ziel in (None, os.path.join(TMP, "gibtsnicht")):
        try:
            SPST.sichern(ziel)
            _f = None
        except SPST.SpielstandFehler as ex:
            _f = str(ex)
        check("Ziel nicht da (%s): Fehler statt Ordner anlegen" % ziel,
              bool(_f) and not (ziel and os.path.exists(ziel)))

    basis = os.path.join(USB, SPST.ORDNER)
    for i in range(SPST.ALT_BEHALTEN + 3):
        os.makedirs(os.path.join(basis, SPST.ALT, "2026-01-%02d_000000" % (
            i + 1)))
    SPST._alt_aufraeumen(basis)
    rest = sorted(os.listdir(os.path.join(basis, SPST.ALT)))
    check("alt/ behaelt die letzten %d" % SPST.ALT_BEHALTEN,
          len(rest) == SPST.ALT_BEHALTEN
          and rest[0] == "2026-01-04_000000"
          and rest[-1] == "2026-01-13_000000", rest)
    check("der Spiegel bleibt dabei unberuehrt",
          os.path.isfile(SPIEGEL("saves", "SNES", "smw.srm")))

    # ------------------------------------------------------------------
    print()
    print("Test 4: zurueckspielen")
    frisch()
    SPST.sichern(USB, jetzt=T0)
    g = SPST.gesichert(USB)
    check("gesichert(): je System, mit Quelle, Groesse und Zeit",
          sorted(g) == ["SNES"] and
          [(q, r, n) for q, r, n, _m in g["SNES"]]
          == [("saves", os.path.join("SNES", "smw.srm"), 100),
              ("savestates", os.path.join("SNES", "smw.ss1"), 300)],
          g)
    check("gesichert() ohne Sicherung: leer",
          SPST.gesichert(os.path.join(TMP, "leer")) == {})
    rel = os.path.join("SNES", "smw.srm")
    lokal = os.path.join(KARTE, "saves", rel)
    check("vergleich: gleich", SPST.vergleich(USB, "saves", rel) == "gleich")
    schreib(lokal, b"neu!" * 30, T0 + 600)
    check("vergleich: Karte neuer",
          SPST.vergleich(USB, "saves", rel) == "neuer")
    schreib(lokal, b"alt", T0 - 600)
    check("vergleich: Karte aelter",
          SPST.vergleich(USB, "saves", rel) == "aelter")
    vorher = SPST.zurueckspielen(USB, "saves", rel, jetzt=T0 + 50)
    check("zurueckgespielt: die Karte hat die Sicherung",
          lies(lokal) == b"A" * 100)
    check("... und der Stand der Karte liegt vorher auf dem Ziel",
          vorher and lies(vorher) == b"alt"
          and "_vor_zurueckspielen" in vorher
          and vorher.startswith(os.path.join(USB, SPST.ORDNER, SPST.ALT)),
          vorher)
    os.remove(lokal)
    check("vergleich: fehlt", SPST.vergleich(USB, "saves", rel) == "fehlt")
    check("fehlt auf der Karte: zurueckgespielt, nichts vorher",
          SPST.zurueckspielen(USB, "saves", rel) is None
          and lies(lokal) == b"A" * 100)
    for q, r in (("saves", os.path.join("..", "..", "x")),
                 ("saves", "/etc/passwd"), ("games", rel),
                 ("saves", os.path.join("SNES", "gibtsnicht.srm"))):
        try:
            SPST.zurueckspielen(USB, q, r)
            _f = None
        except SPST.SpielstandFehler as ex:
            _f = str(ex)
        check("abgewiesen: %s/%s" % (q, r), bool(_f), _f)
    check("keine .tmp-Reste auf der Karte (ausser der halben aus dem "
          "Test)", [p for p in tmp_reste(KARTE)
                    if not p.endswith("halb.srm.tmp")] == [])

    # ------------------------------------------------------------------
    print()
    print("Test 5: der Bildschirm")

    class Skript(object):
        def __init__(self, echt, tasten):
            self.echt = echt
            self.tasten = list(tasten)
            self.leer = 0

        def __getattr__(self, n):
            return getattr(self.echt, n)

        def read_action(self, timeout=None):
            if self.tasten:
                return self.tasten.pop(0)
            self.leer += 1
            if self.leer > 50:
                raise RuntimeError("klemmt")
            return "back"

    fe = H.make_frontend(page=0)
    echt = fe.inp
    seiten = []
    _ts = fe._textseite

    def _textseite(titel, zeilen, hint=None):
        seiten.append((titel, [z for z, _f in zeilen]))
        return _ts(titel, zeilen, hint)
    fe._textseite = _textseite

    def bild(tasten, methode="spielstaende_bildschirm", *a):
        fe.inp = Skript(echt, tasten)
        del seiten[:]
        try:
            erg = getattr(fe, methode)(*a)
            return erg, list(fe.inp.tasten)
        finally:
            fe.inp = echt

    frisch()
    SPST.ziele = lambda mounts=None, usb_wurzel="/media": []
    bild(["ok", "ok"])
    check("ohne USB/NAS: der Hinweis, nichts gesichert",
          any(TR.t("spst_kein_ziel") in z for _t, z in seiten)
          and not os.path.exists(os.path.join(USB, SPST.ORDNER)),
          seiten)
    SPST.ziele = lambda mounts=None, usb_wurzel="/media": [(USB, "usb")]
    _erg, rest = bild(["ok", "ok", "ok", "back"])
    d = SPST.einstellungen_laden()
    check("'Jetzt sichern' ohne Ziel: erst waehlen, dann gesichert",
          d["ziel"] == USB and d["zuletzt"] > 0
          and os.path.isfile(SPIEGEL("saves", "SNES", "smw.srm"))
          and rest == [], (d, rest))
    check("... mit Ergebnisseite (2 neu)",
          any(TR.t("spst_fertig", 2, 0, 0, "400 B") in z
              for _t, z in seiten), seiten[-1:])
    bild(["down", "down", "ok", "back"])
    check("Zeile 2 schaltet die Automatik an",
          SPST.einstellungen_laden()["auto"] is True)
    bild(["down", "down", "ok", "back"])
    check("... und wieder aus",
          SPST.einstellungen_laden()["auto"] is False)
    check("die Einstellungen bleiben dabei (Ziel, zuletzt)",
          SPST.einstellungen_laden()["ziel"] == USB)

    # Zurueckspielen: Zeile 3, System 0, Datei 0 (saves/SNES/smw.srm)
    ZURUECK = ["down", "down", "down", "ok", "ok", "ok"]
    schreib(lokal, b"neuer Stand", time.time() + 600)
    bild(ZURUECK + ["ok"])
    check("'Nein' steht zuerst: ein A ersetzt nichts",
          lies(lokal) == b"neuer Stand")
    bild(ZURUECK + ["down", "ok", "ok"])
    check("Karte NEUER: nach einem 'Ja' noch nicht (zweite Rueckfrage)",
          lies(lokal) == b"neuer Stand")
    bild(ZURUECK + ["down", "ok", "down", "ok", "ok"])
    check("... erst nach dem zweiten 'Ja'", lies(lokal) == b"A" * 100)
    _alt = [os.path.join(o, x) for o, _u, xs in os.walk(
        os.path.join(USB, SPST.ORDNER, SPST.ALT)) for x in xs]
    check("der neuere Stand der Karte liegt auf dem Ziel unter alt/",
          any(lies(p) == b"neuer Stand" for p in _alt), _alt)
    schreib(lokal, b"aelter", T0 - 600)
    bild(ZURUECK + ["ok"])
    check("Karte aelter: auch hier ersetzt ein A auf 'Nein' nichts",
          lies(lokal) == b"aelter")
    bild(ZURUECK + ["down", "ok", "ok"])
    check("Karte aelter: ein 'Ja' genuegt", lies(lokal) == b"A" * 100)
    os.utime(lokal, (T0, T0))
    bild(ZURUECK + ["ok"])
    check("gleicher Stand: nur ein Hinweis",
          any(TR.t("spst_schon_gleich") in z for _t, z in seiten))
    shutil.rmtree(os.path.join(USB, SPST.ORDNER))
    bild(["down", "down", "down", "ok", "ok"])
    check("nichts gesichert: der Hinweis statt einer leeren Liste",
          any(TR.t("spst_leer") in z for _t, z in seiten))
    SPST.einstellungen_speichern({"ziel": "/media/usb9", "auto": False,
                                  "zuletzt": 0})
    bild(["back"])
    _erg, rest = bild(["ok", "ok", "ok", "back"])
    check("gespeichertes Ziel nicht eingesteckt: neu waehlen statt Fehler",
          SPST.einstellungen_laden()["ziel"] == USB
          and os.path.isfile(SPIEGEL("saves", "SNES", "smw.srm")))
    check("die Ziel-Zeile sagt, wenn es fehlt",
          "usb9" in fe._spst_ziel_text({"ziel": "/media/usb9"}, [])
          and fe._spst_ziel_text({"ziel": None}, [])
          == TR.t("spst_ziel_keins"))
    _wieder = SPST.sichern
    SPST.sichern = lambda *a, **k: (_ for _ in ()).throw(
        SPST.SpielstandFehler("Zu wenig Platz"))
    try:
        bild(["ok", "ok", "back"])
        _ok = True
    except Exception as ex:                              # noqa: BLE001
        _ok = ex
    finally:
        SPST.sichern = _wieder
    check("ein Fehler beim Sichern: Meldung, kein Absturz",
          _ok is True and any("Zu wenig Platz" in " ".join(z)
                              for _t, z in seiten), _ok)

    # ------------------------------------------------------------------
    print()
    print("Test 6: die Automatik im Ruhemoment")
    frisch()
    SPST.einstellungen_speichern({"ziel": USB, "auto": True, "zuletzt": 0})
    fe._spst_naechste = 0.0
    fe._last_input_time = 1000.0
    check("eben noch bedient: wartet",
          fe._spst_auto_pruefen(1000.0 + 5) is None
          and not os.path.exists(os.path.join(USB, SPST.ORDNER)))
    check("... und schaut nach der Ruhezeit wieder",
          abs(fe._spst_naechste - (1005.0 + fe.SPST_AUTO_RUHE)) < 0.01,
          fe._spst_naechste)
    fe._popup_message = None
    faden = fe._spst_auto_pruefen(1000.0 + fe.SPST_AUTO_RUHE + 10)
    check("in Ruhe und faellig: ein Faden", faden is not None)
    if faden:
        faden.join(20)
    check("... der gesichert hat und es sich merkt",
          os.path.isfile(SPIEGEL("saves", "SNES", "smw.srm"))
          and SPST.einstellungen_laden()["zuletzt"] > 0)
    check("... und es kurz meldet",
          fe._popup_message == TR.t("spst_auto_gemacht", 2, 0),
          fe._popup_message)
    jetzt = 1000.0 + fe.SPST_AUTO_RUHE + 10
    check("die eigene Uhr: nicht gleich wieder",
          fe._spst_auto_pruefen(jetzt + 1) is None
          and abs(fe._spst_naechste - (jetzt + fe.SPST_AUTO_TAKT)) < 0.01)
    check("nach dem Takt: nicht faellig (eben gesichert)",
          fe._spst_auto_pruefen(jetzt + fe.SPST_AUTO_TAKT + 1) is None)
    SPST.einstellungen_speichern({"ziel": USB, "auto": False, "zuletzt": 0})
    fe._spst_naechste = 0.0
    check("Automatik AUS: nie",
          fe._spst_auto_pruefen(jetzt + 99999) is None)
    q = open(fm.__file__, encoding="utf-8").read()
    i = q.index("self._spst_auto_pruefen()")
    check("die Hauptschleife fragt im Ruhemoment, abgesichert",
          "if not nav_active:" in q[i - 200:i]
          and "except Exception" in q[i:i + 200])
    i = q.index("    def run_core(")
    check("vor dem Spielstart wird eine laufende Sicherung abgebrochen",
          "SPST.abbrechen()" in q[i:q.index("\n    def ", i + 10)])
    j = q.index("    def vorfuehrung_spiel_starten")
    check("die Vorfuehrung startet ueber run_core (bricht also auch ab)",
          "self.run_core(" in q[j:q.index("\n    def ", j + 10)])

    # ------------------------------------------------------------------
    print()
    print("Test 7: Menue und Texte")
    arten = []
    for g in MENU.system_items()["folders"].values():
        arten += [kk for _l, kk, _a in g["items"]]
    check("im Menue direkt nach 'Sicherung & Umzug': Spielstaende, "
          "Speicherplatz",
          "spielstaende" in arten
          and arten.index("spielstaende") == arten.index("sicherung") + 1
          and arten.index("speicherplatz") == arten.index("sicherung") + 2)
    for kind, methode in (("spielstaende", "self.spielstaende_bildschirm()"),
                          ("speicherplatz",
                           "self.speicherplatz_bildschirm()")):
        i = q.index('elif kind == "%s":' % kind)
        check("die Menueaktion '%s' ruft den Bildschirm, abgesichert"
              % kind, methode in q[i:i + 600]
              and "except Exception" in q[i:i + 600])
    schl = [k for k in TR.TRANSLATIONS
            if k.startswith(("spst_", "sp_")) or k in (
                "sys_spielstaende", "sys_speicherplatz")]
    check("mindestens 40 Texte", len(schl) >= 40, len(schl))
    for k in sorted(schl):
        e = TR.TRANSLATIONS[k]
        pl = [re.findall(r"%[sd]", e.get(x) or "") for x in ("de", "en")]
        check("Text %s: beide Sprachen, gleiche Platzhalter" % k,
              bool(e.get("de")) and bool(e.get("en")) and pl[0] == pl[1],
              pl)
    import fe.sicherung as SI
    check("die Sicherung & Umzug nimmt die Einstellung mit",
          SI.gehoert_hinein("spielstaende.json"))
finally:
    (SPST.MISTER, SPST.EINSTELLUNGEN, SPST.ziele, SPST._frei) = ALT_WERTE
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
