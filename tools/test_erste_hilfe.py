#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Erste Hilfe und der Hinweis auf Update All im Frontend (Build 377).

NUTZER: "wie sieht es aus mit einer Installationshilfe fuer wirklich
unbegabte Menschen, die das nutzen wollen und eventuell ihre ROMs
woanders liegen haben oder auf Probleme stossen? Sollten wir irgendwie
im Frontend selber darauf hinweisen, dass die Boxarts, Screenshots und
Anleitungen am besten ueber update_all zu beziehen sind?"

GEPRUEFT WIRD (mit einem nachgebauten /media in einem Temp-Ordner):
  1. Die Laufwerke: fat zuerst, dann USB, dann die NAS-Freigaben.
  2. Spiele dort, wo MiSTer sucht: games/<System> auf Karte und USB,
     <System> direkt auf dem USB-Stick; Endungen aus fe/systems.py,
     fremde Dateien zaehlen nicht; Deckel beim Zaehlen.
  3. Spiele am falschen Ort ("roms", "Spiele", "Games" auf einem
     Laufwerk mit Gross/Klein) - mit Systemnamen und Anzahl, und dem
     Weg, wie man es behebt. Ein leerer "roms"-Ordner meldet nichts.
  4. Falsch benannte Systemordner ("Super Nintendo" -> SNES); richtig
     benannte melden nichts.
  5. Arcade ohne ROM-Ordner.
  6. Keine Cover / wenige Cover / Cover da: Update All wird genannt.
  7. Fast volle Laufwerke, kein Netz.
  8. Die Reihenfolge: Probleme zuerst, dann Hinweise, dann OK. Gar
     keine Spiele: das steht ganz oben.
  9. ES WIRD NICHTS GEAENDERT: der Baum ist danach bytegleich.
 10. Alle Texte in beiden Sprachen, Platzhalter passen.
 11. Der Bildschirm (320x240, 1920x1080): Liste, Details mit A, B zurueck;
     Menuepunkt in Wartung, Erklaerung.
 13. Das Pad im Xbox-Modus (nachgebautes /sys/class/input): erkannt nur,
     wenn ein Pad (js) an keinem HID-Geraet haengt; der Hinweis kommt je
     Pad einmal, steht als Befund in der Ersten Hilfe, und der Spielstart
     prueft vor dem Warten, gezeigt wird nur nach Rueckkehr ueber das
     OSD.
 12. Update All im Frontend: "Boxarts nachladen" und Schritt 4 des
     Einrichtungsassistenten nennen es, und "Miniaturen pruefen" tut es,
     wenn eine Kategorie keine Cover hat.

Ausfuehren:
    python3 tools/test_erste_hilfe.py
"""
import hashlib
import os
import re
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.problemloeser as PL                            # noqa: E402
import fe.systems as SY                                  # noqa: E402
import fe.translations as TR                             # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


SYS = list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS)
T = TR.t
TMP = tempfile.mkdtemp(prefix="erste_hilfe_")
MEDIA = os.path.join(TMP, "media")


def datei(*teile):
    p = os.path.join(MEDIA, *teile)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(b"x")


def baum_hash():
    h = hashlib.sha1()
    for wurzel, dirs, files in sorted(os.walk(MEDIA)):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(wurzel, f)
            h.update(p.encode() + open(p, "rb").read())
        h.update(wurzel.encode())
    return h.hexdigest()


def befunde(**kw):
    return PL.befunde(SYS, T, wurzel_liste=PL.wurzeln(MEDIA),
                      fat=os.path.join(MEDIA, "fat"), **kw)


try:
    os.makedirs(os.path.join(MEDIA, "fat"))
    # -----------------------------------------------------------------
    print("Test 1: die Laufwerke")
    # -----------------------------------------------------------------
    os.makedirs(os.path.join(MEDIA, "usb0"))
    os.makedirs(os.path.join(MEDIA, "fat", "cifs", "nas"))
    w = PL.wurzeln(MEDIA)
    check("fat, usb0, cifs, cifs/nas", [os.path.relpath(x, MEDIA) for x in w]
          == ["fat", "usb0", "fat/cifs", "fat/cifs/nas"], w)

    # -----------------------------------------------------------------
    print()
    print("Test 2/8: gar keine Spiele")
    # -----------------------------------------------------------------
    b = befunde()
    check("ohne Spiele: das Problem steht ganz oben",
          b and b[0][0] == PL.PROBLEM and b[0][1] == T("pl_keine_spiele_t"),
          b[:1])
    check("... und erklaert games/SNES", "games/SNES" in b[0][2], b[0][2])
    datei("fat", "games", "SNES", "Mario.sfc")
    datei("fat", "games", "SNES", "Liesmich.txt")
    datei("usb0", "NES", "Zelda.nes")
    datei("usb0", "games", "GBA", "Unter", "Ordner", "Metroid.gba")
    orte = PL.spiele_orte(PL.wurzeln(MEDIA), PL._endungen(SYS))
    check("SNES auf der Karte (nur die .sfc), NES direkt auf USB, GBA "
          "zwei Ebenen tief",
          [(o, [(os.path.relpath(p, MEDIA), n) for p, n, _w in v])
           for o, v in sorted(orte.items())]
          == [("GBA", [("usb0/games/GBA", 1)]),
              ("NES", [("usb0/NES", 1)]),
              ("SNES", [("fat/games/SNES", 1)])], orte)
    tief = os.path.join(MEDIA, "tief")
    os.makedirs(os.path.join(tief, "a", "b", "c"))
    open(os.path.join(tief, "a", "b", "c", "x.sfc"), "w").close()
    check("tiefer als zwei Ebenen wird nicht gesucht",
          PL._zaehlen(tief, {".sfc"}) == 0)
    viel = os.path.join(TMP, "viel")
    os.makedirs(viel)
    for i in range(PL.ZAEHL_DECKEL + 50):
        open(os.path.join(viel, "%d.nes" % i), "w").close()
    check("gezaehlt wird mit Deckel",
          PL._zaehlen(viel, {".nes"}) == PL.ZAEHL_DECKEL)
    b = befunde()
    ok = [x for x in b if x[1] == T("pl_spiele_t")]
    check("Spiele gefunden: drei Systeme, mit den Laufwerken",
          ok and ok[0][0] == PL.OK and "3" in ok[0][2]
          and os.path.join(MEDIA, "usb0") in ok[0][2], ok)

    # -----------------------------------------------------------------
    print()
    print("Test 3: Spiele am falschen Ort")
    # -----------------------------------------------------------------
    vorher = len(befunde())
    os.makedirs(os.path.join(MEDIA, "usb0", "roms", "leer"))
    check("ein leerer roms-Ordner meldet nichts", len(befunde()) == vorher)
    datei("usb0", "roms", "snes", "a.sfc")
    datei("usb0", "roms", "snes", "b.smc")
    datei("usb0", "roms", "Mega Drive", "c.md")
    datei("fat", "Spiele", "PlayStation", "Spiel", "d.chd")
    datei("fat", "Spiele", "PlayStation", "Spiel", "d.txt")
    f = PL.fremde_orte(PL.wurzeln(MEDIA), PL._endungen(SYS))
    check("roms auf USB: SNES 2, MegaDrive 1; Spiele auf der Karte: PSX 1",
          sorted((os.path.relpath(p, MEDIA), sorted(fu)) for p, _w, fu in f)
          == [("fat/Spiele", [("PSX", 1)]),
              ("usb0/roms", [("MegaDrive", 1), ("SNES", 2)])], f)
    b = befunde()
    roms = [x for x in b if x[1] == T("pl_fremd_t",
                                      os.path.join(MEDIA, "usb0", "roms"))]
    check("der Befund sagt wohin und wie",
          roms and roms[0][0] == PL.PROBLEM
          and os.path.join(MEDIA, "usb0", "games") in roms[0][2]
          and "„roms“" in roms[0][2] or "\"roms\"" in roms[0][2],
          roms)
    # "Games" auf einem Laufwerk mit Gross/Klein
    gross = os.path.join(MEDIA, "usb1", "Games", "SNES")
    os.makedirs(gross)
    open(os.path.join(gross, "e.sfc"), "w").close()
    unterscheidet = not os.path.isdir(os.path.join(MEDIA, "usb1", "games"))
    f = PL.fremde_orte([os.path.join(MEDIA, "usb1")], PL._endungen(SYS))
    if unterscheidet:
        check("'Games' statt 'games' wird gemeldet",
              [os.path.basename(p) for p, _w, _f in f] == ["Games"], f)
    check("'games' klein ist nie fremd",
          not PL.fremde_orte([os.path.join(MEDIA, "fat")],
                             PL._endungen(SYS))
          or all(os.path.basename(p) != "games" for p, _w, _f in
                 PL.fremde_orte([os.path.join(MEDIA, "fat")],
                                PL._endungen(SYS))))

    # -----------------------------------------------------------------
    print()
    print("Test 4: falsch benannte Systemordner")
    # -----------------------------------------------------------------
    datei("fat", "games", "Super Nintendo", "f.sfc")
    datei("fat", "games", "gameboy advance", "g.gba")
    datei("fat", "games", "Unbekannt", "h.sfc")
    datei("fat", "games", "MegaDrive", "i.md")
    fn = PL.falsche_namen(PL.wurzeln(MEDIA), PL._endungen(SYS))
    check("Super Nintendo -> SNES, gameboy advance -> GBA; MegaDrive "
          "und Unbekanntes nicht",
          sorted((os.path.basename(p), z, n) for p, z, n in fn)
          == [("Super Nintendo", "SNES", 1), ("gameboy advance", "GBA", 1)],
          fn)
    check("der Befund nennt den richtigen Namen",
          any(x[1] == T("pl_name_t", "Super Nintendo") and "„SNES“"
              in x[2] for x in befunde()))

    # -----------------------------------------------------------------
    print()
    print("Test 5: Arcade")
    # -----------------------------------------------------------------
    fat = os.path.join(MEDIA, "fat")
    check("ohne _Arcade: nichts", PL.arcade_ohne_roms(fat)[0] == 0)
    datei("fat", "_Arcade", "Pac-Man.mra")
    datei("fat", "_Arcade", "Galaga.mra")
    check("zwei MRA, kein games/mame",
          PL.arcade_ohne_roms(fat, PL.wurzeln(MEDIA)) == (2, False))
    check("... als Problem mit Update All",
          any(x[1] == T("pl_arcade_t") and "Update All" in x[2]
              for x in befunde()))
    os.makedirs(os.path.join(MEDIA, "usb0", "games", "mame"))
    check("games/mame auf USB reicht",
          PL.arcade_ohne_roms(fat, PL.wurzeln(MEDIA)) == (2, True)
          and not any(x[1] == T("pl_arcade_t") for x in befunde()))

    # -----------------------------------------------------------------
    print()
    print("Test 6/7: Cover, Platz, Netz")
    # -----------------------------------------------------------------
    b = befunde(cover=[("SNES", 0, 20), ("NES", 15, 20)])
    c = [x for x in b if x[1] == T("pl_cover_t")]
    check("keine Cover fuer SNES: Hinweis mit Update All",
          c and c[0][0] == PL.HINWEIS and "SNES" in c[0][2]
          and "NES," not in c[0][2] and "Update All" in c[0][2], c)
    b = befunde(cover=[("SNES", 5, 20)])
    check("wenige Cover: eigener Hinweis",
          any(x[1] == T("pl_cover_wenig_t") and "Update All" in x[2]
              for x in b))
    b = befunde(cover=[("SNES", 18, 20)])
    check("genug Cover: OK", any(x[1] == T("pl_cover_ok_t")
                                 and x[0] == PL.OK for x in b))
    b = befunde(cover=[])
    check("ohne Kategorien: kein Cover-Befund",
          not any("cover" in x[1].lower() for x in b))
    b = befunde(laufwerke=[("SD-Karte", "/media/fat", "sd", 100 * 2 ** 30,
                            2 * 2 ** 30),
                           ("USB 1", "/media/usb0", "usb", 100 * 2 ** 30,
                            50 * 2 ** 30)], netz=False)
    check("fast voll (2 %): nur die Karte",
          [x[1] for x in b if x[0] == PL.HINWEIS and "%" not in x[1]]
          .count(T("pl_platz_t", "SD-Karte")) == 1
          and T("pl_platz_t", "USB 1") not in [x[1] for x in b])
    check("kein Netz: Hinweis", any(x[1] == T("pl_netz_t") for x in b))
    check("Netz da: OK", any(x[1] == T("pl_netz_ok_t") and x[0] == PL.OK
                             for x in befunde(netz=True)))
    b = befunde(cover=[("SNES", 0, 20)], netz=True)
    stufen = [x[0] for x in b]
    check("Reihenfolge: Probleme, Hinweise, OK",
          stufen == sorted(stufen, reverse=True) and stufen[0] == PL.PROBLEM
          and stufen[-1] == PL.OK, stufen)

    # -----------------------------------------------------------------
    print()
    print("Test 9: es wird nichts geaendert")
    # -----------------------------------------------------------------
    h1 = baum_hash()
    befunde(cover=[("SNES", 0, 20)], netz=False, laufwerke=[])
    check("der Baum ist danach bytegleich", baum_hash() == h1)
    q = open(PL.__file__, encoding="utf-8").read()
    # Geschrieben wird nur der Merker des Pad-Hinweises - alles davor
    # (die Befunde) liest nur.
    q = q.split("def pad_hinweis_merken")[0] + q.split(
        "def befunde(")[1]
    code = "\n".join(z for z in q.split("\n")
                     if not z.strip().startswith("#"))
    check("im Modul steht kein Schreiben, Umbenennen oder Loeschen",
          not re.search(r"open\([^)]*['\"][wa]|os\.(rename|replace|remove|"
                        r"unlink|makedirs|mkdir|rmdir)|shutil\.", code))

    # -----------------------------------------------------------------
    print()
    print("Test 10: die Texte")
    # -----------------------------------------------------------------
    schluessel = sorted(k for k in TR.TRANSLATIONS if k.startswith("pl_"))
    check("es gibt die pl_-Texte", len(schluessel) >= 20, len(schluessel))
    for k in schluessel:
        e = TR.TRANSLATIONS[k]
        ok_ = (e.get("de") and e.get("en")
               and re.findall(r"%[ds]", e["de"]) == re.findall(r"%[ds]",
                                                                 e["en"]))
        if not ok_:
            check("%s: de und en, gleiche Platzhalter" % k, False, e)
    check("alle pl_-Texte: de und en mit gleichen Platzhaltern", True)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

# ---------------------------------------------------------------------
print()
print("Test 11: der Bildschirm")
# ---------------------------------------------------------------------


class Skript(object):
    def __init__(self, echt, tasten):
        self.echt = echt
        self.tasten = list(tasten)

    def __getattr__(self, n):
        return getattr(self.echt, n)

    def read_action(self, timeout=None):
        if timeout == 0:
            return None
        return self.tasten.pop(0) if self.tasten else "back"


for b_, h_ in ((320, 240), (1920, 1080)):
    H.set_screen(b_, h_)
    fe = H.make_frontend(page=0)
    fe._erste_hilfe_befunde = lambda: [
        (PL.PROBLEM, "Spiele am falschen Ort: /media/usb0/roms",
         "In /media/usb0/roms liegen Spiele " + "x " * 200),
        (PL.HINWEIS, "Keine Cover", "Update All"),
        (PL.OK, "Spiele gefunden", "3 Systeme")]
    gezeigt = []
    fe._textseite = lambda titel, zeilen, hint=None: gezeigt.append(titel)
    fe.inp = Skript(fe.inp, ["down", "up", "ok", "ok", "down", "ok", "ok",
                             "back"])
    try:
        fe.erste_hilfe_bildschirm()
        ok_ = True
    except Exception as e_:                              # noqa: BLE001
        import traceback
        traceback.print_exc()
        ok_ = e_
    check("%dx%d: erst 'wird geprueft', dann die Liste, A zeigt Details, "
          "B zurueck" % (b_, h_),
          ok_ is True and gezeigt == [
              fm.t("eh_titel"),
              "Spiele am falschen Ort: /media/usb0/roms", "Keine Cover"],
          (ok_, gezeigt))
import fe.menu as M
import fe.system_texte as ST
mq = open(M.__file__, encoding="utf-8").read()
wart = mq.split('t("sys_group_maintenance"): folder(')[1]
check("Menuepunkt ganz oben in Wartung",
      wart.index('"erste_hilfe"') < wart.index('"romwacht"'))
e = ST.erklaerung_zu("erste_hilfe")
check("Erklaerung 40-420 Zeichen", e and 40 <= len(e[1]["text"]) <= 420)
q = open(H.FRONTEND_PY, encoding="utf-8").read()
check("im Frontend angebunden", 'kind == "erste_hilfe"' in q)

# ---------------------------------------------------------------------
print()
print("Test 12: Update All im Frontend")
# ---------------------------------------------------------------------
for sp in ("de", "en"):
    check("ua_tipp (%s) nennt Update All und Extra Content" % sp,
          "Update All" in TR.TRANSLATIONS["ua_tipp"][sp]
          and "Extra Content" in TR.TRANSLATIONS["ua_tipp"][sp])
H.set_screen(1920, 1080)
fe = H.make_frontend(page=0)
gefragt = []


def _wahl(titel, opts, initial=0, hint_key=None, lines=None):
    gefragt.append((titel, list(opts), list(lines or [])))
    return 2          # "Abbrechen" (Build 435: 0 = Hintergrund, 1 = jetzt)


fe._wizard_choice = _wahl
skripte = []
fe.run_script = lambda *a, **k: skripte.append(a)
_im_hg = []
fe.cover_laden.starten = lambda profil: _im_hg.append(profil) or True
fe.boxart_nachladen()
check("Boxarts nachladen: erst der Tipp, Abbrechen startet nichts",
      gefragt and T("ua_tipp") in gefragt[0][2] and not skripte
      and not _im_hg, gefragt)
gefragt[:] = []
fe._wizard_choice = lambda *a, **k: (gefragt.append(k.get("lines")), 1)[1]
fe.boxart_nachladen()
check("... 'Jetzt laden' startet das Skript", len(skripte) == 1
      and "Frontend_Boxart_Download.sh" in skripte[0][0] and not _im_hg,
      skripte)
wz = q.split("def run_setup_wizard")[1].split("\n    def ")[0]
check("Einrichtung Schritt 4 zeigt den Tipp",
      'lines=[t("ua_tipp")]' in wz.split("wizard_step_boxart")[1][:400])
# Miniaturen pruefen: Kategorie ohne Cover -> Tipp unten
import fe.art as A
A.THUMB_CACHE_BASE = tempfile.mkdtemp()
A.THUMB_CACHE_DIR = os.path.join(A.THUMB_CACHE_BASE, "hd")
texte = []
_txt = fe.fb.text


def _mit(x, y, s, *a, **k):
    texte.append(s)
    return _txt(x, y, s, *a, **k)


fe.fb.text = _mit
fe.miniaturen_bilanz = lambda fortschritt=None: [("SNES", 10, 0, 0, 0)]
fe.inp = Skript(fe.inp, ["back"])
fe.miniaturen_pruefen_bildschirm()
check("Miniaturen pruefen: Kategorie ohne Cover -> Update-All-Tipp",
      any("Update All" in x for x in texte))
del texte[:]
fe.miniaturen_bilanz = lambda fortschritt=None: [("SNES", 10, 10, 40, 0)]
fe.inp = Skript(fe.inp, ["back"])
fe.miniaturen_pruefen_bildschirm()
check("... alle mit Cover: kein Tipp",
      not any("Update All" in x for x in texte))
shutil.rmtree(A.THUMB_CACHE_BASE, ignore_errors=True)

# ---------------------------------------------------------------------
print()
print("Test 13: das Pad im Xbox-Modus")
# ---------------------------------------------------------------------
SYS = tempfile.mkdtemp(prefix="sysinput_")
try:
    def eingabe(nr, name, js, hid):
        geraet = os.path.join(SYS, "devices", "d%d" % nr)
        os.makedirs(geraet)
        if hid:
            os.makedirs(os.path.join(geraet, "hidraw", "hidraw%d" % nr))
        basis = os.path.join(SYS, "class", "input%d" % nr)
        os.makedirs(basis)
        open(os.path.join(basis, "name"), "w").write(name + "\n")
        os.makedirs(os.path.join(basis, "event%d" % nr))
        if js:
            os.makedirs(os.path.join(basis, "js%d" % nr))
        os.symlink(geraet, os.path.join(basis, "device"))
    eingabe(0, "MiSTer virtual input", False, False)
    eingabe(1, "Logitech Wireless Keyboard PID:4023", False, True)
    eingabe(3, "8BitDo Ultimate Wireless / Pro 2 Wired Controller", True,
            False)
    eingabe(6, "8BitDo SN30 Pro", True, True)
    pads = PL.pads_ohne_zugang(os.path.join(SYS, "class"))
    check("nur das Pad ohne hidraw (Xbox-Modus); Tastatur, MiSTer-Geraet "
          "und das Pad mit hidraw nicht",
          pads == ["8BitDo Ultimate Wireless / Pro 2 Wired Controller"],
          pads)
    check("ohne /sys/class/input: leer, kein Fehler",
          PL.pads_ohne_zugang(os.path.join(SYS, "gibtsnicht")) == [])
    merk = os.path.join(SYS, "pad_hinweis.json")
    check("der Hinweis ist offen", PL.pad_hinweis_offen(pads, merk) == pads)
    PL.pad_hinweis_merken(pads, merk)
    check("... nach dem Merken nicht mehr",
          PL.pad_hinweis_offen(pads, merk) == [])
    check("ein anderes Pad ist weiter offen",
          PL.pad_hinweis_offen(pads + ["Anderes"], merk) == ["Anderes"])
    b = PL.befunde(SY.GAME_SYSTEMS, T, wurzel_liste=[], fat=SYS, pads=pads)
    check("als Befund in der Ersten Hilfe, mit dem Namen und dem Weg",
          any(x[1] == T("pl_pad_t") and "8BitDo Ultimate" in x[2]
              and "Switch" in x[2] and "D-Input" not in x[2]
          and "D-input" not in x[2] for x in b))
    # Im Frontend: einmal zeigen, dann gemerkt
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=0)
    PL_FILE = PL.PAD_HINWEIS_FILE
    PL.PAD_HINWEIS_FILE = os.path.join(SYS, "fe_merk.json")
    gesehen = []
    fe._textseite = lambda titel, zeilen, hint=None: gesehen.append(
        (titel, zeilen))
    fe.inp = Skript(fe.inp, ["ok"])
    try:
        erst = fe._pad_hinweis_zeigen(pads)
        zweit = fe._pad_hinweis_zeigen(pads)
    finally:
        PL.PAD_HINWEIS_FILE = PL_FILE
    check("nach dem Spiel: einmal gezeigt, beim zweiten Mal nicht",
          erst is True and zweit is False and len(gesehen) == 1
          and gesehen[0][0] == T("pad_hinweis_titel"), gesehen)
    rc = q.split("def run_core")[1].split("\n    def ")[0]
    check("der Spielstart protokolliert solche Pads VOR der Warteschleife",
          rc.index("_pads_ohne_zugang_melden()")
          < rc.index("while current_core() != \"MENU\""))
    # Build 380: die Kombination geht ueber den Tastenzustand auch mit
    # diesen Pads - der Hinweis nach dem Spiel kommt deshalb nicht mehr,
    # und die Erste Hilfe nennt sie nicht mehr als Tipp.
    check("seit Build 380 kein Hinweis mehr nach dem Spiel",
          "self._pad_hinweis_zeigen(" not in rc)
    check("... und kein Pad-Befund in der Ersten Hilfe",
          "pads=PL.pads_ohne_zugang()" not in q)
finally:
    shutil.rmtree(SYS, ignore_errors=True)

# ---------------------------------------------------------------------
print()
print("Test 14: deutsche Anfuehrungen, Striche, Pfeile auf dem Schirm")
# ---------------------------------------------------------------------
import fe.framebuffer as FBM
for typo, ascii_ in (("\u201e", '"'), ("\u201c", '"'), ("\u2013", "-"),
                     ("\u2192", ">"), ("\u2019", "'")):
    check("%r zeichnet wie %r (C-Weg)" % (typo, ascii_),
          FBM._glyphbytes(typo) == FBM._glyphbytes(ascii_))
H.set_screen(320, 240)
fe = H.make_frontend(page=0)
fb = fe.fb
fb.clear((0, 0, 0))
fb.text(0, 0, "\u201eA\u201c \u2013 B \u2192 C", 1, (255, 255, 255),
        (0, 0, 0))
a = bytes(fb.buf[:fb.stride * 8])
fb.clear((0, 0, 0))
fb.text(0, 0, '"A" - B > C', 1, (255, 255, 255), (0, 0, 0))
b = bytes(fb.buf[:fb.stride * 8])
check("eine ganze Zeile: dasselbe Bild wie mit ASCII (Python-Weg)", a == b)
check("das Fragezeichen bleibt fuer Unbekanntes",
      FBM._glyphbytes("\u4e2d") == FBM._glyphbytes("?"))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
