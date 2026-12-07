#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ton und Hardcore in den RA-Einstellungen - nur, wenn das RA-Programm
sie kennt (Build 397).

NUTZER: "das oben erwähnte sollten wir auch mit rein nehmen" - der
Erfolgs-Ton (sound_file) und Hardcore (hardcore) aus Sutes RA-Fassung
(MiSTer-RA-Popups v1.17.0-r1). Sein eigenes MiSTer_RA ist aelter: dort
zeigte ein "grep" nur popup_position und die show_*-Schalter.

GEPRUEFT WIRD:
  1. hauptprogramme(): /media/fat/MiSTer, jedes "main=" aus der
     MiSTer.ini, MiSTer_RA - nur, was es gibt.
  2. kennt(): findet den Schluessel als Zeichenkette mit Ende
     ("hardcore\\0"), ein aelteres Programm ohne ihn -> nein; einmal je
     Datei gelesen.
  3. Ton: eingebaut -> aus -> eigene Toene -> eingebaut (auch
     rueckwaerts); nur die eine Zeile, Passwort und alles andere Byte
     fuer Byte gleich; die Datei wird nie angelegt.
  4. Hardcore: Schalter mit Vorgabe AUS, Schreibweise bleibt.
  5. Menue: ohne die Schluessel genau wie bisher (13 Zeilen), mit ihnen
     die Gruppe "Ton & Modus" mit zwei Zeilen; Bedienung schreibt; auf
     CRT und HDMI gezeichnet.

Ausfuehren:
    python3 tools/test_ra_ton_hardcore.py
"""
import os
import shutil
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import _harness as H                                  # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.ra_settings as R                            # noqa: E402
import fe.translations as T                           # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="ra_ton_")
FAT = os.path.join(TMP, "fat")
os.makedirs(FAT)
_alt = (R.RA_SETTINGS_FILE, R.FAT, R.MISTER_INI, R.SOUND_ORDNER)
R.RA_SETTINGS_FILE = os.path.join(FAT, "retroachievements.cfg")
R.FAT = FAT
R.MISTER_INI = os.path.join(FAT, "MiSTer.ini")
R.SOUND_ORDNER = os.path.join(FAT, "achievement_sounds")

ORIGINAL = ("# RA\nusername=Dragrem\npassword=g\xe9heim!\n"
            "show_progress_popups=1\nhardcore=false\n\n[SNES]\n"
            "popup_h_offset=3\n")


def frisch(text=ORIGINAL):
    with open(R.RA_SETTINGS_FILE, "w", encoding="latin-1") as f:
        f.write(text)


def inhalt():
    with open(R.RA_SETTINGS_FILE, "rb") as f:
        return f.read()


def programm(name, *schluessel):
    with open(os.path.join(FAT, name), "wb") as f:
        f.write(b"\x7fELF" + b"\x00" * 64 + b"popup_position\x00"
                + b"".join(s.encode() + b"\x00" for s in schluessel)
                + b"\x00" * 64)


try:
    # -----------------------------------------------------------------
    print("Test 1: welche Programme")
    # -----------------------------------------------------------------
    check("keins da: leer", R.hauptprogramme() == [])
    programm("MiSTer")
    programm("MiSTer_RA")
    programm("MiSTer_Sute")
    # eine Datei AUSSERHALB von /media/fat - darf nie gelesen werden
    with open(os.path.join(TMP, "boese"), "wb") as f:
        f.write(b"sound_file\x00hardcore\x00")
    with open(R.MISTER_INI, "w") as f:
        f.write("[MiSTer]\nvideo_mode=8\n[RA_*]\nmain=MiSTer_Sute ; Kommentar\n"
                "[x]\nmain=../boese\n")
    check("MiSTer, main= aus der ini, MiSTer_RA; kein Pfad aus der ini",
          [os.path.basename(p) for p in R.hauptprogramme()]
          == ["MiSTer", "MiSTer_Sute", "MiSTer_RA"],
          R.hauptprogramme())

    # -----------------------------------------------------------------
    print()
    print("Test 2: kennt das Programm den Schluessel?")
    # -----------------------------------------------------------------
    R._kennt_cache.clear()
    check("aelteres Programm (wie beim Nutzer): nein",
          not R.kennt("sound_file") and not R.kennt("hardcore"))
    programm("MiSTer_RA", "force_hardcore")
    R._kennt_cache.clear()
    # Der Linker darf "hardcore" ans Ende von "force_hardcore" legen
    # (gleiche Endung) - deshalb zaehlt nur das ENDE der Zeichenkette.
    # Beide Schluessel kommen bei Sute ohnehin zusammen vor.
    check("'hardcore' auch als Ende von 'force_hardcore' gefunden",
          R.kennt("hardcore") is True)
    programm("MiSTer_RA", "sound_fileX")
    os.utime(os.path.join(FAT, "MiSTer_RA"), (1, 1))
    R._kennt_cache.clear()
    check("'sound_fileX' zaehlt nicht", not R.kennt("sound_file"))
    programm("MiSTer_Sute", "sound_file", "hardcore")
    R._kennt_cache.clear()
    check("Sutes Fassung (ueber main= genannt): ja, beide",
          R.kennt("sound_file") and R.kennt("hardcore"))
    gelesen = []
    _open = open

    def zaehl_open(p, *a, **k):
        if str(p).startswith(FAT) and "MiSTer" in str(p) and "b" in (a[0]
                                                                   if a else ""):
            gelesen.append(p)
        return _open(p, *a, **k)
    import builtins
    builtins.open = zaehl_open
    try:
        for _ in range(5):
            R.kennt("sound_file")
    finally:
        builtins.open = _open
    check("einmal je Datei gelesen (dann gemerkt)", gelesen == [], gelesen)

    # -----------------------------------------------------------------
    print()
    print("Test 3: der Ton")
    # -----------------------------------------------------------------
    os.makedirs(R.SOUND_ORDNER)
    for n in ("zelda.wav", "Mario.WAV", "liesmich.txt", ".versteckt.wav"):
        open(os.path.join(R.SOUND_ORDNER, n), "w").close()
    check("eigene Toene: nur .wav, ohne Versteckte, sortiert",
          R.toene() == ["Mario.WAV", "zelda.wav"])
    frisch()
    vorher = inhalt()
    check("ohne Zeile: eingebaut", R.ton_lesen() == "")
    folge = [R.ton_weiter() for _ in range(4)]
    check("weiter: aus -> Mario -> zelda -> eingebaut",
          folge == ["off", "Mario.WAV", "zelda.wav", ""], folge)
    check("rueckwaerts: zelda", R.ton_weiter(-1) == "zelda.wav")
    nachher = inhalt()
    check("nur die eine Zeile dazu, Passwort (mit Umlaut) Byte fuer Byte",
          nachher.replace(b"sound_file=zelda.wav\n", b"") == vorher
          and b"password=g\xe9heim!" in nachher
          and nachher.index(b"sound_file=") < nachher.index(b"[SNES]"),
          nachher)
    R.ton_weiter()
    check("'off' gross/klein: aus", (frisch(ORIGINAL + "") or True)
          and R.roh_schreiben("sound_file", "OFF") and R.ton_lesen() == "off")
    os.remove(R.RA_SETTINGS_FILE)
    check("keine Datei: nichts angelegt",
          R.ton_weiter() == "" and not os.path.exists(R.RA_SETTINGS_FILE))

    # -----------------------------------------------------------------
    print()
    print("Test 4: Hardcore")
    # -----------------------------------------------------------------
    frisch()
    check("Vorgabe AUS, Schreibweise der Datei bleibt",
          R.standard_fuer("hardcore") is False
          and R.schalter_lesen("hardcore", False) is False
          and R.schalter_umschalten("hardcore", False) is True
          and b"hardcore=true\n" in inhalt())
    check("Vorgaben der alten Schalter unveraendert",
          R.standard_fuer("show_progress_popups") is True
          and R.standard_fuer("multiline_desc") is False
          and R.standard_fuer("gibtsnicht") is False)

    # -----------------------------------------------------------------
    print()
    print("Test 5: das Menue")
    # -----------------------------------------------------------------
    for tk in ("ra_set_group_extra", "ra_set_sound", "ra_set_sound_standard",
               "ra_set_hardcore"):
        e = T.TRANSLATIONS.get(tk)
        check("%s uebersetzt" % tk, bool(e and e.get("de") and e.get("en")))
    for w, h, name in ((320, 240, "CRT"), (1920, 1080, "HDMI")):
        frisch()
        H.set_screen(w, h)
        programm("MiSTer_Sute")
        R._kennt_cache.clear()
        f = H.make_frontend(page=0)
        werte = [z for z in f._ra_settings_zeilen(None) if z[0] == "wert"]
        check("%s: aelteres Programm - wie bisher 13 Zeilen" % name,
              len(werte) == 13 and not any(z[1] == "ton" for z in werte),
              len(werte))
        programm("MiSTer_Sute", "sound_file", "hardcore")
        R._kennt_cache.clear()
        zeilen = f._ra_settings_zeilen(None)
        werte = [z for z in zeilen if z[0] == "wert"]
        koepfe = [z[1] for z in zeilen if z[0] == "kopf"]
        check("%s: Sutes Fassung - Gruppe 'Ton & Modus', Ton + Hardcore"
              % name, len(werte) == 15 and "Ton & Modus" in koepfe
              and [z[1:3] for z in werte if z[2] in ("sound_file",
                                                    "hardcore")]
              == [("ton", "sound_file"), ("schalter", "hardcore")],
              [z[1:5] for z in werte][-4:])
        check("%s: Anzeige: eingebaut / AUS" % name,
              [z[4] for z in werte if z[2] in ("sound_file", "hardcore")]
              == ["eingebaut", "AUS"])

        # bedienen: zum Ton, OK, zu Hardcore, OK, zurueck
        ziel = [i for i, z in enumerate(werte) if z[2] == "sound_file"][0]
        aktionen = ["down"] * ziel + ["ok", "down", "ok", "back"]
        gezeichnet = []

        def lesen(timeout=None, **kw):
            gezeichnet.append(bytes(f.fb.buf))
            return aktionen.pop(0)
        f.inp.read_action = lesen
        f.draw_ra_settings_screen()
        check("%s: OK auf Ton -> aus, OK auf Hardcore -> an, gezeichnet"
              % name, R.ton_lesen() == "off"
              and R.schalter_lesen("hardcore", False) is True
              and gezeichnet and len(set(gezeichnet[-1])) > 4)
finally:
    R.RA_SETTINGS_FILE, R.FAT, R.MISTER_INI, R.SOUND_ORDNER = _alt
    R._kennt_cache.clear()
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN (%d):" % len(fails))
    for f_ in fails:
        print("  -", f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
