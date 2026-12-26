#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Speicherplatz-Uebersicht und "Was macht das?" (Build 369).

GEPRUEFT WIRD:
  1. Laufwerke: Karte zuerst, dann USB, dann Netz; "fast voll" unter
     10 Prozent; Mengen lesbar (1,4 GB).
  2. ort_fuer(): der laengste Einhaengepunkt - ein NAS unter
     /media/fat/cifs ist NICHT die Karte.
  3. Der Zaehler: je System ueber alle Wurzeln, saves/savestates dazu,
     groesstes zuerst, haelt an, meldet "fertig" auch nach einem Fehler.
  4. Der Bildschirm: zeigt Laufwerke und Systeme, B geht zurueck und
     haelt das Zaehlen an.
  5. Die Erklaerung im Systemmenue: zu einer Aktion der Text aus der
     System-PDF (mit Vorgabe), zu einer Gruppe deren Einleitung, ausser-
     halb des Systemmenues nichts; erklaerung_zeigen() zeigt sie; die
     Hauptschleife hat ihren Zweig. Jede Aktion des Systemmenues hat
     eine Erklaerung (sonst fehlte der Punkt still).

Ausfuehren:
    python3 tools/test_speicherplatz.py
"""
import os
import shutil
import sys
import tempfile
import threading

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

import fe.speicherplatz as SP                            # noqa: E402
import fe.system_texte as ST                             # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.translations as TR                             # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def schreib(p, n):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(b"x" * n)


GB = 1024 ** 3
TMP = tempfile.mkdtemp(prefix="dragend_platz_")
ALT_WERTE = (SP.MISTER, SP.spiele_wurzeln, SP.laufwerke)

try:
    # ------------------------------------------------------------------
    print("Test 1: Laufwerke und Mengen")
    platz = {"/media/fat": (64 * GB, 3 * GB), "/media/usb0": (1000 * GB,
                                                            400 * GB),
             "/media/fat/cifs": (4000 * GB, 2000 * GB)}
    m = [("/media/fat", "exfat"), ("/media/fat/cifs", "cifs"),
         ("/media/usb0", "exfat"), ("/media/usb1", "vfat")]
    lw = SP.laufwerke(m, statvfs=platz.get)
    check("Karte, USB, Netz - ein Laufwerk ohne Angabe faellt weg",
          [(n, a) for n, _p, a, _g, _f in lw]
          == [("SD", "sd"), ("usb0", "usb"), ("cifs", "netz")], lw)
    check("fast voll: 3 von 64 GB ja, 400 von 1000 nein",
          SP.knapp(64 * GB, 3 * GB) and not SP.knapp(1000 * GB, 400 * GB)
          and not SP.knapp(0, 0))
    for b, s in ((0, "0 B"), (512, "512 B"), (2048, "2,0 KB"),
                 (int(1.4 * GB), "1,4 GB"), (830 * 1024 ** 2, "830 MB"),
                 (150 * GB, "150 GB"), (2 * 1024 ** 4, "2,0 TB"),
                 (None, "0 B")):
        check("menge(%s) = %s" % (b, s), SP.menge(b) == s, SP.menge(b))
    check("_statvfs auf einen fehlenden Pfad: None",
          SP._statvfs(os.path.join(TMP, "gibtsnicht")) is None)
    g = SP._statvfs(TMP)
    check("_statvfs auf /tmp: gesamt und frei", g and g[0] >= g[1] >= 0, g)

    # ------------------------------------------------------------------
    print()
    print("Test 2: auf welchem Laufwerk?")
    for pfad, ort in (("/media/fat/games/SNES", "SD"),
                      ("/media/fat/cifs/games/SNES", "cifs"),
                      ("/media/fat/cifsx/games", "SD"),
                      ("/media/usb0/games", "usb0"),
                      ("/media/fat", "SD"), ("/media/usb0", "usb0")):
        check("%s -> %s" % (pfad, ort), SP.ort_fuer(pfad, m) == ort,
              SP.ort_fuer(pfad, m))
    check("ohne Einhaengepunkte: Karte", SP.ort_fuer("/x/y", []) == "SD")
    karte = os.path.join(TMP, "games")
    usb = os.path.join(TMP, "usb0", "games")
    os.makedirs(karte)
    os.makedirs(usb)
    w = SP.spiele_wurzeln([karte, usb, os.path.join(TMP, "fehlt")],
                          [(os.path.join(TMP, "usb0"), "vfat")])
    check("spiele_wurzeln: nur vorhandene, mit Ort",
          w == [("SD", karte), ("usb0", usb)], w)

    # ------------------------------------------------------------------
    print()
    print("Test 3: der Zaehler")
    schreib(os.path.join(karte, "SNES", "a.sfc"), 1000)
    schreib(os.path.join(karte, "SNES", "Hacks", "b.sfc"), 500)
    schreib(os.path.join(usb, "SNES", "c.sfc"), 2000)
    schreib(os.path.join(karte, "NES", "d.nes"), 100)
    schreib(os.path.join(karte, ".versteckt", "e"), 99999)
    schreib(os.path.join(karte, "lose.txt"), 7)
    saves = os.path.join(TMP, "saves")
    schreib(os.path.join(saves, "SNES", "a.srm"), 8)
    z = SP.Zaehler(wurzeln=[("SD", karte), ("usb0", usb)],
                   extra=[("SD", saves, "(saves)"),
                          ("SD", os.path.join(TMP, "fehlt"), "(x)")])
    z.lauf()
    s = z.sortiert()
    check("je System ueber Karte und USB, groesstes zuerst",
          s == [("SNES", 3500, 3, ["SD", "usb0"]), ("NES", 100, 1, ["SD"]),
                ("(saves)", 8, 1, ["SD"])], s)
    check("fertig gemeldet, Stand 4 von 4",
          z.fertig.is_set() and z.stand == (4, 4), z.stand)
    z2 = SP.Zaehler(wurzeln=[("SD", karte)], extra=[])
    z2.anhalten()
    z2.lauf()
    check("angehalten: nichts gezaehlt, aber fertig",
          z2.sortiert() == [] and z2.fertig.is_set())
    z3 = SP.Zaehler(wurzeln=[("SD", karte)], extra=[])
    z3._ordner_groesse = lambda p: 1 / 0
    try:
        z3.lauf()
    except ZeroDivisionError:
        pass
    check("ein Fehler im Faden: trotzdem 'fertig' (sonst wartet der "
          "Bildschirm ewig)", z3.fertig.is_set())
    z4 = SP.Zaehler(wurzeln=[("SD", karte)], extra=[]).starten()
    check("starten(): ein eigener Faden, der fertig wird",
          z4.fertig.wait(10) and z4.sortiert()[0][0] == "SNES")
    SP.MISTER = TMP
    z5 = SP.Zaehler(wurzeln=[])
    check("Vorgabe fuer extra: saves/ und savestates/ der Karte",
          [p for _o, p, _n in z5.extra]
          == [os.path.join(TMP, "saves"), os.path.join(TMP, "savestates")])

    # ------------------------------------------------------------------
    print()
    print("Test 4: der Bildschirm")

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
    SP.spiele_wurzeln = lambda basen=None, mounts=None: [("SD", karte)]
    SP.laufwerke = lambda mounts=None, statvfs=None: [
        ("SD", "/media/fat", "sd", 64 * GB, 3 * GB),
        ("usb0", "/media/usb0", "usb", 1000 * GB, 400 * GB)]
    texte = []
    _text = fe.fb.text

    def text(x, y, s, *a, **k):
        texte.append(s)
        return _text(x, y, s, *a, **k)
    fe.fb.text = text
    fe.inp = Skript(echt, ["down", "down", "up"])
    try:
        fe.speicherplatz_bildschirm()
        _ok = True
    except Exception as ex:                              # noqa: BLE001
        _ok = ex
    fe.inp = echt
    check("laeuft durch und geht mit B zurueck", _ok is True, _ok)
    check("die Laufwerke stehen da, die Karte als 'fast voll'",
          any(t.startswith(TR.t("sp_laufwerk", "SD", "3,0 GB", "64,0 GB"))
              and TR.t("sp_knapp").strip() in t for t in texte)
          and any(t.startswith(TR.t("sp_laufwerk", "usb0", "400 GB",
                                    "1000 GB")) for t in texte), texte[:6])
    check("das Zaehlen wurde angehalten",
          fe._sp_zaehler.stopp.is_set())
    fe.fb.text = _text

    # ------------------------------------------------------------------
    print()
    print("Test 5: 'Was macht das?'")
    sys_i = [i for i, c in enumerate(fe.cats) if c[0] == "System"]
    check("das Systemmenue ist da", bool(sys_i))
    fe.page = 1
    fe.cat_i = sys_i[0]
    fe.nav_path = []
    # Seit Build 462 folgen die Texte der Sprache; Englisch prueft
    # test_erklaerung_englisch_462.py
    TR.CURRENT_LANG = "de"
    e = fe._erklaerung_zum_eintrag(("Speicherplatz", "speicherplatz", None))
    check("zu einer Aktion: Titel und Text aus der System-PDF",
          e and e[0] == "Speicherplatz" and e[1][0]
          == ST.erklaerung_zu("speicherplatz")[1]["text"], e)
    e = fe._erklaerung_zum_eintrag(("Spielstände", "spielstaende", None))
    check("mit Vorgabe", e and TR.t("erkl_vorgabe", "automatisch AUS")
          in e[1], e)
    g = fe._erklaerung_zum_eintrag(
        (TR.t("sys_group_maintenance") + "/", "folder",
         TR.t("sys_group_maintenance")))
    check("zu einer Gruppe: deren Einleitung",
          g and g[1] == [ST.gruppe_zu("sys_group_maintenance")[1]], g)
    check("eine unbekannte Aktion: nichts",
          fe._erklaerung_zum_eintrag(("x", "gibtsnicht", None)) is None)
    check("nichts markiert: nichts",
          fe._erklaerung_zum_eintrag(None) is None)
    fe.nav_path = [TR.t("sys_group_maintenance")]
    check("ein Ordner tiefer: keine Gruppen-Erklaerung",
          fe._erklaerung_zum_eintrag(
              (TR.t("sys_group_maintenance") + "/", "folder",
               TR.t("sys_group_maintenance"))) is None)
    fe.nav_path = []
    fe.cat_i = 0 if sys_i[0] != 0 else 1
    check("ausserhalb des Systemmenues: nichts (auch nicht fuer eine "
          "gleichnamige Art)",
          fe._erklaerung_zum_eintrag(("x", "speicherplatz", None)) is None)
    fe.cat_i = sys_i[0]
    gezeigt = []
    fe._textseite = lambda titel, zeilen, hint=None: gezeigt.append(
        (titel, [z for z, _f in zeilen]))
    fe._display_items = lambda: [("Speicherplatz", "speicherplatz", None)]
    fe.item_i = 0
    fe.inp = Skript(echt, ["ok"])
    ok = fe.erklaerung_zeigen()
    fe.inp = echt
    check("erklaerung_zeigen(): eine Seite mit Titel und Text",
          ok is True and gezeigt and gezeigt[0][0] == "Speicherplatz",
          gezeigt)
    fe._display_items = lambda: [("x", "gibtsnicht", None)]
    check("... und ohne Erklaerung: nichts gezeigt",
          fe.erklaerung_zeigen() is False and len(gezeigt) == 1)
    check("Texte in beiden Sprachen (der Hinweis 'nur auf Deutsch' nur "
          "auf Englisch)",
          all(TR.TRANSLATIONS[k].get("de") and TR.TRANSLATIONS[k].get("en")
              for k in ("ctx_erklaerung", "erkl_vorgabe", "erkl_bedingt"))
          and TR.TRANSLATIONS["erkl_nur_de"]["de"] == ""
          and TR.TRANSLATIONS["erkl_nur_de"]["en"])
    q = open(fm.__file__, encoding="utf-8").read()
    i = q.index('if gewaehlt == "erklaerung":')
    check("die Hauptschleife hat den Zweig, abgesichert",
          "self.erklaerung_zeigen()" in q[i:i + 300]
          and "except Exception" in q[i:i + 300])
    ohne = []
    for gname, gr in MENU.system_items()["folders"].items():
        for _l, kk, _a in gr["items"]:
            if not ST.erklaerung_zu(kk):
                ohne.append(kk)
    check("jede Aktion des Systemmenues hat eine Erklaerung",
          ohne == [], ohne)
    check("tools/system_erklaert.py liest dieselben Texte",
          __import__("system_erklaert").GRUPPEN is ST.GRUPPEN)
finally:
    (SP.MISTER, SP.spiele_wurzeln, SP.laufwerke) = ALT_WERTE
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
