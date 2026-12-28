#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prueft fb_size in der MiSTer.ini und den Weg zurueck auf volle Aufloesung.

Bis Build 473 schaltete "Menue-Aufloesung" zwischen voll, halb und viertel.
Seit Build 474 gibt es nur noch voll. Steht ein kleinerer Wert in der Datei,
zeigt das Menue einen Punkt, der ihn herausnimmt - sonst nichts.

Der Punkt schreibt in die MiSTer.ini - also in die zentrale
Konfigurationsdatei des MiSTers, die NICHT dem Frontend gehoert. Ein
Fehler dort trifft nicht nur das Frontend, sondern das ganze Geraet.
Deshalb prueft dieser Test besonders gruendlich, dass ausser der einen
Zeile NICHTS an der Datei veraendert wird - insbesondere nicht der
[Menu]-Block, den der CRT-Schalter verwaltet.

Es wird auf einer Kopie in einem temporaeren Ordner gearbeitet, nie auf
einer echten MiSTer.ini.

Ausfuehren:
    python3 tools/test_fb_size.py
"""
import os
import sys
import tempfile
import shutil

_HERE = os.path.dirname(os.path.abspath(__file__))
_FRONTEND_DIR = os.path.dirname(
    os.environ.get("FRONTEND_PY",
                   os.path.join(os.path.dirname(_HERE), "frontend",
                                "frontend.py")))
sys.path.insert(0, _FRONTEND_DIR)

import fe.settings as S          # noqa: E402
import fe.menu as M              # noqa: E402

# fe.menu hat crt_menu_active direkt importiert - damit beide auf
# dieselbe (umgebogene) MISTER_INI schauen, hier neu binden.
M.crt_menu_active = S.crt_menu_active

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="fbsize_test_")
S.MISTER_INI = os.path.join(TMP, "MiSTer.ini")

ORIG = """; MiSTer Konfiguration - Beispiel
[MiSTer]
video_mode=8
vga_scaler=0
bootcore=lastcore

[Menu]
vga_scaler=1
fb_terminal=1
video_mode=320,8,32,24,240,4,3,16,6048
"""


def write_ini(text):
    with open(S.MISTER_INI, "w") as f:
        f.write(text)


def read_ini():
    with open(S.MISTER_INI) as f:
        return f.read()


def menu_entries():
    """Alle (Beschriftung, Art)-Paare des System-Menues."""
    out = []

    def walk(node):
        for item in node.get("items", []):
            out.append((item[0], item[1]))
        for sub in node.get("folders", {}).values():
            if sub.get("suche"):         # Build 468: alles noch einmal
                continue
            walk(sub)

    walk(M.system_items())
    return out


print("Test 1: Lesen und Schreiben des Werts")
write_ini(ORIG)
check("ohne Eintrag ist der Wert 0 (MiSTer-Standard)", S.fb_size_value() == 0)
check("auf halbe Groesse stellen", S.set_fb_size(2) == 2 and S.fb_size_value() == 2)
check("Zeile steht INNERHALB der [MiSTer]-Sektion",
      read_ini().index("[MiSTer]") < read_ini().index("fb_size=2")
      < read_ini().index("[Menu]"), read_ini().replace("\n", " | "))
check("auf ein Viertel stellen", S.set_fb_size(4) == 4 and S.fb_size_value() == 4)
check("und zurueck auf voll", S.set_fb_size(0) == 0 and S.fb_size_value() == 0)
check("durchschalten gibt es nicht mehr (Build 474)",
      not hasattr(S, "cycle_fb_size") and not hasattr(S, "fb_size_label_key"))
write_ini(ORIG.replace("video_mode=8", "video_mode=8\nfb_size=1"))
check("fb_size=1 heisst voll und zaehlt nicht als kleiner",
      S.fb_size_value() == 0)

print()
print("Test 2: die uebrige MiSTer.ini bleibt unangetastet")
write_ini(ORIG)
S.set_fb_size(2)
now = read_ini()
check("[Menu]-Block unveraendert",
      "video_mode=320,8,32,24,240,4,3,16,6048" in now
      and "fb_terminal=1" in now)
check("[MiSTer]-Block unveraendert",
      "video_mode=8" in now and "vga_scaler=0" in now
      and "bootcore=lastcore" in now)
check("Kommentarzeile am Dateianfang erhalten",
      now.startswith("; MiSTer Konfiguration - Beispiel"))
S.set_fb_size(0)
check("nach dem Zurueckstellen ist die Datei WORTGLEICH wie vorher",
      read_ini() == ORIG, "" if read_ini() == ORIG else repr(read_ini()))

print()
print("Test 3: Randfaelle")
write_ini("[MiSTer]\nfb_size=2\nfb_size=4\nx=1\n")
S.set_fb_size(2)
check("mehrfach vorhandener Schluessel wird zu genau einem",
      read_ini().count("fb_size=") == 1, read_ini().replace("\n", " | "))

# BUGFIX-ABSICHERUNG (Nutzer-Rueckmeldung "ich merke keinen Unterschied"):
# der MiSTer-ini-Parser wertet NUR Zeilen INNERHALB einer Sektion aus.
# Ein Schluessel vor der ersten Sektionszeile wird stillschweigend
# verworfen - genau das war der Fehler der ersten Fassung.
write_ini("fb_size=2\n[MiSTer]\nx=1\n")
check("Schluessel VOR der ersten Sektion zaehlt nicht (MiSTer ignoriert ihn)",
      S.fb_size_value() == 0)
S.set_fb_size(4)
_pos_sec = read_ini().index("[MiSTer]")
_pos_key = read_ini().rindex("fb_size=4")
check("Schreiben legt den Wert in die [MiSTer]-Sektion", _pos_key > _pos_sec,
      read_ini().replace("\n", " | "))

write_ini("[Menu]\nvga_scaler=1\n")
check("ohne [MiSTer]-Sektion ist der Wert 0", S.fb_size_value() == 0)
S.set_fb_size(2)
check("fehlende [MiSTer]-Sektion wird angelegt",
      "[MiSTer]" in read_ini() and S.fb_size_value() == 2,
      read_ini().replace("\n", " | "))
check("der vorhandene [Menu]-Block bleibt dabei erhalten",
      "vga_scaler=1" in read_ini())

write_ini("[Menu]\nvga_scaler=1\n")
check("ohne Sektion und mit Wert 0 wird NICHTS angelegt",
      S.set_fb_size(0) == 0 and "[MiSTer]" not in read_ini())

write_ini("[MiSTer]\nfb_size=9\n")
check("unbekannter Wert wird als 0 gemeldet statt zu stoeren",
      S.fb_size_value() == 0)

_saved = S.MISTER_INI
S.MISTER_INI = os.path.join(TMP, "gibt_es_nicht.ini")
check("fehlende Datei: Lesen liefert 0", S.fb_size_value() == 0)
check("fehlende Datei: Schreiben liefert None statt einer Ausnahme",
      S.set_fb_size(2) is None)
check("fehlende Datei: es wird auch keine angelegt",
      not os.path.exists(S.MISTER_INI))
S.MISTER_INI = _saved

print()
print("Test 4: Menuezeile")
HDMI = ORIG.replace("\n[Menu]\nvga_scaler=1\nfb_terminal=1\n"
                    "video_mode=320,8,32,24,240,4,3,16,6048\n", "")


def zeilen():
    return [l for l, k in menu_entries() if k == "fb_size"]


write_ini(HDMI)
check("bei voller Aufloesung ist der Punkt nicht da", zeilen() == [])
write_ini(HDMI.replace("video_mode=8", "video_mode=8\nfb_size=1"))
check("bei fb_size=1 (ebenfalls voll) auch nicht", zeilen() == [])
for val in (2, 4):
    write_ini(HDMI)
    S.set_fb_size(val)
    check("bei fb_size=%d steht genau ein Punkt im Menue" % val,
          len(zeilen()) == 1, repr(zeilen()))
    _vorher = read_ini()
    menu_entries()
    check("das Menue allein aendert die Datei nicht (%d)" % val,
          read_ini() == _vorher)

# Die Aktion selbst: der echte Zweig aus frontend.py, herausgeschnitten.
import textwrap                              # noqa: E402
with open(os.path.join(_FRONTEND_DIR, "frontend.py"), encoding="utf-8") as f:
    _quelle = f.read()
_a = _quelle.index('elif kind == "fb_size":\n') + len('elif kind == "fb_size":\n')
_zweig = textwrap.dedent(_quelle[_a:_quelle.index("elif kind ==", _a)]
                         .rstrip()) + "\n"


class _Schirm:
    def __init__(self):
        self.neu, self.text = 0, []

    def _refresh_system_category(self):
        self.neu += 1

    def draw(self, text, prominent=False):
        self.text.append(text)


def druecken():
    schirm = _Schirm()
    exec("for _ in (0,):\n" + textwrap.indent(_zweig, "    "),
         {"self": schirm, "t": lambda k: k, "set_fb_size": S.set_fb_size})
    return schirm


for val in (2, 4):
    write_ini(HDMI)
    S.set_fb_size(val)
    schirm = druecken()
    check("Druecken stellt %d auf voll, die Datei ist wieder wortgleich" % val,
          read_ini() == HDMI, repr(read_ini()))
    check("der Punkt verschwindet, das Menue wird neu gebaut (%d)" % val,
          zeilen() == [] and schirm.neu == 1)
    check("gemeldet wird der Erfolg (%d)" % val,
          schirm.text == ["sys_fb_size_changed"], repr(schirm.text))
_saved = S.MISTER_INI
S.MISTER_INI = os.path.join(TMP, "gibt_es_nicht.ini")
check("nicht schreibbar: es wird der Fehler gemeldet, kein Erfolg",
      druecken().text == ["sys_fb_size_failed"])
S.MISTER_INI = _saved
import fe.translations as TR              # noqa: E402
check("die Meldung nach dem Umschalten nennt den Neustart (Build 468: "
      "nicht mehr die Zeile)",
      "Neustart" in TR.TRANSLATIONS["sys_fb_size_changed"]["de"]
      and "restart" in TR.TRANSLATIONS["sys_fb_size_changed"]["en"])

write_ini(ORIG)          # enthaelt [Menu] -> CRT-Modus aktiv
S.set_fb_size(2)
check("CRT-Modus erkannt", S.crt_menu_active())
check("CRT-Modus: der Punkt ist AUSGEBLENDET",
      not any(k == "fb_size" for _l, k in menu_entries()))

print()
print("Test 5: Uebersetzungen vollstaendig")
from fe.translations import TRANSLATIONS      # noqa: E402
for key in ("sys_fb_size_zurueck", "sys_fb_size_changed",
            "sys_fb_size_failed"):
    entry = TRANSLATIONS.get(key)
    check("%s hat deutsch und englisch" % key,
          bool(entry) and bool(entry.get("de")) and bool(entry.get("en")))
for key in ("sys_fb_size_full", "sys_fb_size_half", "sys_fb_size_quarter"):
    check("%s ist weg" % key, key not in TRANSLATIONS)

shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("   ", f)
    sys.exit(1)
print("Alle Tests bestanden.")
