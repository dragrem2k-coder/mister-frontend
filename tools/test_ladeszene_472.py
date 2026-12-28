#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Ladebildschirme im Stil des Systems, mit dem Cover (Build 472).

GEPRUEFT WIRD:
  1. Die Zuordnung: jedes System ausser Game & Watch hat eine Szene, jede
     Szene zwei Dateien (16:9 und 4:3), einen Klang und steht im Einbau.
  2. Die Farben: das Cover hat danach nur Farben des Systems; ein Punkt
     fuer Punkt gerechnetes Bild ist dasselbe.
  3. Einpassen: das ganze Cover ist zu sehen, der Rest abgedunkelt.
  4. Alle Szenen laufen auf 1920x1080, 1280x720, 320x240 durch, bewegen
     sich, zeigen das Cover, und geaenderte Zeilen sind richtig gemeldet.
  5. Der Ablauf: Dauer, Knopf, Ruhezeit, stehende Uhr, langsamer Schirm.
  6. In Dragend: Klang, NUR BILD, AUS, Schalterdatei, ohne Bibliothek und
     bei Fehlern die alten, zweimal zu langsam ebenso.
  7. Alle Installer bringen die Dateien mit.

Ausfuehren:
    python3 tools/test_ladeszene_472.py
"""
import ctypes
import hashlib
import os
import random
import shutil
import struct
import sys
import tempfile
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.art as FA                                      # noqa: E402
import fe.audio as AU                                    # noqa: E402
import fe.framebuffer as FBM                             # noqa: E402
import fe.ladebild as LB                                 # noqa: E402
import fe.ladeszene as LS                                # noqa: E402
import ladeszenen_bauen as BAU                           # noqa: E402

WURZEL = os.path.dirname(_HIER)
SZENEN = sorted(LS.KLANG)
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra and not cond else ""))
    if not cond:
        fails.append(label)


class Lib(object):
    """hochskalieren() wie in C, fuer Rechner ohne die Bibliothek."""

    def hochskalieren(self, quelle, w, h, p, ziel):
        raus = []
        for y in range(h):
            z = memoryview(quelle)[y * w * 4:(y + 1) * w * 4].cast("I")
            breit = bytearray(w * p * 4)
            v = memoryview(breit).cast("I")
            for i in range(p):
                v[i::p] = z
            raus.append(bytes(breit) * p)
        alles = b"".join(raus)
        ctypes.memmove(ziel, alles, len(alles))
        return 0


class Fb(object):
    def __init__(self, w, h, luft=0):
        self.width, self.height, self.stride = w, h, w * 4 + luft
        self.buf = bytearray(self.stride * h)
        self.schirm = bytearray(self.stride * h)
        self.flips = 0

    def flip(self, *_a, **_k):
        self.schirm[:] = self.buf
        self.flips += 1

    def flip_rows(self, y, h, *_a, **_k):
        a, e = y * self.stride, (y + h) * self.stride
        self.schirm[a:e] = self.buf[a:e]
        self.flips += 1


def klein(pix, w, h, tw, th):
    raus = bytearray(tw * th * 4)
    for y in range(th):
        for x in range(tw):
            q = ((y * h // th) * w + x * w // tw) * 4
            raus[(y * tw + x) * 4:(y * tw + x) * 4 + 4] = pix[q:q + 4]
    return bytes(raus)


def zufallsbild(w, h, saat=1):
    r = random.Random(saat)
    return w, h, b"".join(bytes((r.randrange(256), r.randrange(256),
                                 r.randrange(256), 0)) for _ in range(w * h))


def punkte(pix):
    return [tuple(pix[i:i + 3][::-1]) for i in range(0, len(pix), 4)]


def bauen(fb, name, bild, **k):
    return LS.vorbereiten(fb, Lib(), klein, name, bild,
                          k.pop("titel", "Testspiel (Europe)"), (90, 140, 220),
                          FBM._glyphbytes, **k)


TMP = tempfile.mkdtemp(prefix="szene_")
try:
    print("Test 1: die Zuordnung")
    alle = [e[1] for e in list(fm.GAME_SYSTEMS)
            + list(fm.OPTIONAL_GAME_SYSTEMS)]
    ohne = [k for k in alle if LS.szene_fuer(k) is None]
    check("nur Game & Watch hat keine Szene", ohne == ["GAMENWATCH"], ohne)
    check("keine Zuordnung fuer ein System, das es nicht gibt",
          set(LS.SYSTEM) <= set(alle), set(LS.SYSTEM) - set(alle))
    check("Arcade am .mra, sonst nichts",
          LS.szene_fuer(None, "/x/A.MRA") == "arcade"
          and LS.szene_fuer(None, "/media/fat/menu.rbf") is None)
    soll = {"NES": "acht", "SNES": "sechzehn", "Genesis": "zeilen",
            "GAMEBOY": "hand", "GBA": "hand", "PSX": "cd", "C64": "c64",
            "AMSTRAD": "zx", "AMIGA": "amiga", "NEOGEO": "arcade",
            "AO486": "dos"}
    check("die bekannten Systeme", {k: LS.szene_fuer(k) for k in soll} == soll)
    check("jede Szene hat einen Klang, den es gibt", all(
        LS.KLANG[n][0] in AU.LADE_KLAENGE for n in SZENEN)
        and set(LS.SYSTEM.values()) == set(SZENEN))
    da = sorted(os.listdir(LS.ORDNER))
    check("je Szene zwei Dateien, sonst keine", da == sorted(
        "%s_%s.bin" % (n, f) for n in SZENEN for f in "br"), da)
    check("zusammen unter 1 MB", sum(os.path.getsize(os.path.join(
        LS.ORDNER, f)) for f in da) < 1 << 20)

    print("\nTest 2: die Farben")
    w, h, pix = zufallsbild(64, 48)
    for art in ("c64", "zx", "nes", "zxsw", "gb"):
        tab = BAU.farbtabellen(art)
        erg = punkte(LS.rastern(pix, w, h, art, tabellen=tab))
        erlaubt = (set(tuple(bytes.fromhex(x)) for x in BAU.FARBEN[art].split())
                   if art in BAU.FARBEN else set(LS.GRUEN) if art == "gb"
                   else {(0, 0, 0), (215, 215, 215)})
        check("%s: nur Farben des Systems, und mehr als eine" % art,
              set(erg) <= erlaubt and len(set(erg)) > 1, set(erg) - erlaubt)
    for st, faktor, plus in ((8, 1.0, 0), (12, 1.0, 46), (6, .4, 0)):
        schritt = 255.0 / (st - 1)
        erg, falsch = LS.rastern(pix, w, h, st, faktor, plus), 0
        for y in range(h):
            for x in range(w):
                v = (LS.BAYER[(y & 3) * 4 + (x & 3)] / 16.0 - .47) \
                    * schritt * .9 + plus
                for k in range(3):
                    i = (y * w + x) * 4 + k
                    n = max(0, min(st - 1, int(
                        (pix[i] * faktor + v) / schritt + .5)))
                    falsch += erg[i] != int(round(n * schritt))
        check("%d Stufen, Faktor %s, plus %d: Punkt fuer Punkt gleich"
              % (st, faktor, plus), falsch <= 8, falsch)
    try:
        LS.rastern(pix[:62 * 48 * 4], 62, 48, 8)
        check("ungerade Breite wird abgelehnt", False)
    except ValueError:
        check("ungerade Breite wird abgelehnt", True)

    print("\nTest 3: einpassen")
    rot = (100, 200, bytes((0, 0, 250, 0)) * 20000)
    e = punkte(LS.einpassen(rot, 80, 80, klein))
    check("hoch in quadratisch: Mitte voll, Rand abgedunkelt",
          e[40 * 80 + 40] == (250, 0, 0) and e[40 * 80 + 2] == (100, 0, 0)
          and sum(p == (250, 0, 0) for p in e) == 40 * 80)
    e = punkte(LS.einpassen(rot, 40, 88, klein))
    check("passt fast: ausgefuellt", set(e) == {(250, 0, 0)})

    blau, rot_ = bytes((250, 0, 0, 0)), bytes((0, 0, 250, 0))
    quer = (80, 40, (blau * 20 + rot_ * 40 + blau * 20) * 40)
    hoch = (40, 80, blau * 800 + rot_ * 1600 + blau * 800)
    check("fuellen: aus der Mitte, nicht gestaucht", all(
        set(punkte(LS.fuellen(b, 20, 20, klein))) == {(250, 0, 0)}
        for b in (quer, hoch)))

    print("\nTest 4: alle Szenen")
    # ein auffaelliges Cover: jede Zeile hell, damit es in jeder Farbwelt
    # anders aussieht als ein schwarzes
    hell = (90, 120, bytes((200, 230, 250, 0)) * 10800)
    dunkel = (90, 120, bytes(43200))
    fehler, bewegt, gleich = [], {}, []
    for fw, fh, luft in ((1920, 1080, 0), (1280, 720, 64), (320, 240, 0)):
        for name in SZENEN:
            fb = Fb(fw, fh, luft)
            sp = bauen(fb, name, hell, deutsch=fw == 1280,
                       farbschirm=fw == 320)
            sehen = set()
            for i in range(sp.sz.bilder if fw == 320 else 6):
                for _ in range(1 if fw == 320 else 5):
                    sp.sz.weiter()
                z = sp.malen()
                if z:
                    sp.zeigen(z)
                if fb.schirm != fb.buf:
                    fehler.append((fw, name, i))
                    break
                sehen.add(hashlib.md5(bytes(fb.buf)).hexdigest())
            bewegt[(fw, name)] = len(sehen)
            if fw == 320:
                fb2 = Fb(fw, fh)
                sp2 = bauen(fb2, name, dunkel, farbschirm=True)
                for i in range(sp2.sz.bilder):
                    sp2.sz.weiter()
                sp2.malen()
                anders = sum(a != b for a, b in zip(
                    memoryview(fb.buf).cast("I"), memoryview(fb2.buf).cast("I")))
                if anders < 2000:
                    gleich.append((name, anders))
    check("geaenderte Zeilen: der Schirm ist immer gleich dem Puffer",
          not fehler, fehler)
    check("jede Szene bewegt sich", min(bewegt.values()) >= 3
          and all(v >= 12 for (f, _n), v in bewegt.items() if f == 320),
          bewegt)
    check("am Ende steht in jeder Szene das Cover", not gleich, gleich)
    fb = Fb(320, 240)
    a = bauen(fb, "arcade", None, titel="Größenwahn: Ä sehr langer Titel")
    for _ in range(a.sz.bilder):
        a.sz.weiter()
    a.malen()
    check("ohne Cover: der Titel in der Farbe des Systems",
          bytes(fb.buf).count(bytes((255, 255, 255, 0))) > 300)
    check("Titel ohne Zusaetze, gekuerzt am Wort",
          LS.titel_putzen("Sonic (Europe) [!]") == "Sonic"
          and LS.titel_putzen("(Demo)") == "(Demo)"
          and LS.kuerzen("SUPER MARIO WORLD", 12) == "SUPER MARIO"
          and LS.kuerzen("DONAUDAMPFSCHIFF", 8) == "DONAUDAM")
    teil, texte = [], set()
    for n in SZENEN:
        for t in [x for b in LS.Szene(LS.datei(n, fb)).texte for x in b]:
            texte.add(t["s"])
    check("jede Uebersetzung wird gebraucht", all(
        k in texte or any(k in x for x in texte) for k in LS.DEUTSCH))

    check("... und nur, was die Schrift kann",
          LS.titel_putzen("Poke\u3042mon \u00c4\u2019s") == "Poke mon \u00c4 s")
    falsch = []
    for n in SZENEN:
        sz, bilder_ = LS.Szene(LS.datei(n, fb)), []
        for _ in range(4):
            sz.weiter()
            bilder_.append(bytes(sz.nummern()))
        # dasselbe von Hand: jedes Bild ist der Unterschied zum vorigen
        with open(LS.datei(n, fb), "rb") as f:
            d = f.read()
        k = 8 + struct.unpack_from("<I", d, 4)[0]
        roh, o, bild_ = zlib.decompress(d[k:]), 0, bytes(320 * 240)
        for i in range(4):
            bild_ = bytes(a ^ b for a, b in zip(bild_, roh[o:o + 76800]))
            o += 76800
            falsch += [(n, i)] * (bild_ != bilder_[i])
            lauf_, einzeln = struct.unpack_from("<II", roh, o)
            o += 8
            if lauf_ != 0xffffffff:
                if einzeln:
                    o += 4 + 8 * struct.unpack_from("<I", roh, o)[0] \
                        + 4 * einzeln
                else:
                    o += 12 * lauf_
    check("die Bilder bauen aufeinander auf", not falsch, falsch)
    schmal, voll = Fb(1360, 768), Fb(1280, 720)
    for f in (schmal, voll):
        sp = bauen(f, "acht", hell)
        for _ in range(9):
            sp.sz.weiter()
        sp.malen()
    check("krummes Mass: mittig, der Rand bleibt schwarz", all(
        schmal.buf[(y + 24) * 5440:(y + 25) * 5440]
        == bytes(160) + voll.buf[y * 5120:(y + 1) * 5120] + bytes(160)
        for y in range(720)) and not any(schmal.buf[:24 * 5440]))
    falsch = []
    for n in SZENEN:
        sp = bauen(schmal, n, hell)
        for i in range(12):
            sp.sz.weiter()
            z = sp.malen()
            if z:
                sp.zeigen(z)
        frisch_ = Fb(1360, 768)
        sp = bauen(frisch_, n, hell)
        for i in range(12):
            sp.sz.weiter()
        sp.malen()
        if frisch_.buf != schmal.buf or schmal.schirm != schmal.buf:
            falsch.append(n)
    check("nur Geaendertes gemalt gibt dasselbe wie ganz neu", not falsch,
          falsch)
    paar = []
    for bunt in (False, True):
        f = Fb(320, 240)
        sp = bauen(f, "hand", dunkel, farbschirm=bunt)
        for _ in range(3):
            sp.sz.weiter()
        sp.malen()
        paar.append(bytes(f.buf))
    gruen = [set(punkte(x)) & set(LS.GRUEN) for x in paar]
    check("Handheld mit Farbe: nicht das gruene Display",
          len(gruen[0]) >= 2 and not gruen[1], gruen)
    check("4:3 bekommt die eigene Form", LS.datei("cd", fb).endswith("cd_r.bin")
          and LS.datei("cd", Fb(640, 480)).endswith("cd_r.bin")
          and LS.datei("cd", schmal).endswith("cd_b.bin"))

    print("\nTest 5: der Ablauf")
    uhr = [0.0]

    def warten(schritt, ab=None):
        def _w(rest):
            uhr[0] += max(rest, schritt)
            return ab is not None and uhr[0] >= ab
        return _w

    def lauf(name="hand", **k):
        uhr[0] = 0.0
        f = Fb(320, 240)
        return f, LS.abspielen(bauen(f, name, hell), jetzt=lambda: uhr[0], **k)
    ton = []
    f, r = lauf(abbruch=warten(0.0), klang=(.2, lambda: ton.append(uhr[0])))
    check("ohne Knopf: fertig nach der Dauer, alle Bilder",
          r[0] == "fertig" and r[1] == 34 and LS.DAUER <= uhr[0] < 1.8,
          (r, uhr))
    check("der Klang genau einmal, zur rechten Zeit",
          len(ton) == 1 and .2 <= ton[0] < .3, ton)
    f, r = lauf(abbruch=warten(0.0), dauer=1.5)
    check("kuerzer: der Takt bleibt", r[0] == "fertig" and r[1] in (30, 31)
          and 1.5 <= uhr[0] < 1.6, (r, uhr))
    f, r = lauf(abbruch=warten(0.0, ab=0.0))
    check("Knopf in der Ruhezeit zaehlt erst danach",
          r[0] == "abgebrochen" and LS.RUHE <= uhr[0] < LS.RUHE + .1, uhr)
    f, r = lauf(abbruch=warten(0.13))
    check("langsamer Schirm: Bilder fallen aus, die Dauer bleibt",
          r[0] == "fertig" and 8 < r[1] < 20 and uhr[0] < 1.9, (r, uhr))
    check("zu langsam erkannt", LS.zu_langsam("fertig", 9, 1.7)
          and not LS.zu_langsam("fertig", 17, 1.7)
          and not LS.zu_langsam("abgebrochen", 1, 1.7))
    f = Fb(320, 240)
    runden = [0]

    def steht(_r):
        runden[0] += 1
        if runden[0] > LS.RUNDEN_MAX:
            raise RuntimeError("keine Notbremse")
    r = LS.abspielen(bauen(f, "hand", hell), steht, jetzt=lambda: 5.0)
    check("stehende Uhr: die Notbremse greift", r[0] == "fertig")

    print("\nTest 6: in Dragend")
    H.set_screen(640, 480)
    fe = H.make_frontend(page=0)
    ton = []
    fe._play_ducked_sfx = lambda name, griff=None: ton.append((name, griff))

    def knopf(timeout=None):
        H.NOW[0] += max(timeout or 0.0, 0.01)
        return None
    fe.inp.read_action = knopf
    alt = []
    _alt_zeigen, _lib = LB.zeigen, FA._LIB
    LB.zeigen = lambda fb, art, *a, **k: (alt.append(art), ("fertig", 1))[1]
    LB.MODUS_DATEI = os.path.join(TMP, "modus")
    LS.ALT_DATEI = os.path.join(TMP, "alt")
    FA._LIB = Lib()
    try:
        r = fe.ladebild_zeigen("/x.mgl", "AO486", "Doom")
        check("DOS bekommt eine Szene mit eigenem Klang", r == "fertig"
              and [t[0] for t in ton] == ["lade_dos"] and not alt, (r, ton))
        check("der Klang ist danach gestoppt", ton and ton[0][1].abgebrochen())
        check("danach wird die Seite neu gezeichnet", fe._force_full_redraw)
        _vor = LS.vorbereiten

        def traege(*a, **k):
            H.NOW[0] += 0.15
            return _vor(*a, **k)
        LS.vorbereiten = traege
        ab = H.NOW[0]
        fe.ladebild_zeigen("/x.mgl", "AO486", "Doom")
        LS.vorbereiten = _vor
        check("die Vorbereitung verlaengert den Start nicht",
              LS.DAUER - .02 <= H.NOW[0] - ab < LS.DAUER + .08,
              H.NOW[0] - ab)
        del ton[:]
        fe.ladebild_zeigen("/x/Galaga.mra", None, "Galaga")
        check("Arcade", [t[0] for t in ton] == ["lade_arcade"] and not alt)
        del ton[:]
        r = fe.ladebild_zeigen("/x.mgl", "SNES")
        check("ohne Titel (alter Aufruf) geht es auch", r == "fertig"
              and not alt)
        del ton[:]
        open(LB.MODUS_DATEI, "w").write("bild")
        r = fe.ladebild_zeigen("/x.mgl", "PSX", "Spiel")
        check("NUR BILD: kein Klang", r == "fertig" and not ton)
        open(LB.MODUS_DATEI, "w").write("aus")
        check("AUS: nichts", fe.ladebild_zeigen("/x.mgl", "PSX", "S") is None
              and not alt)
        open(LB.MODUS_DATEI, "w").write("bild")
        open(LS.ALT_DATEI, "w").close()
        fe.ladebild_zeigen("/x.mgl", "PSX", "S")
        check("Schalterdatei: das alte Ladebild", alt == ["cd"], alt)
        os.remove(LS.ALT_DATEI)
        del alt[:]
        FA._LIB = None
        fe.ladebild_zeigen("/x.mgl", "C64", "S")
        check("ohne die Bibliothek: das alte", alt == ["c64"], alt)
        FA._LIB = Lib()
        del alt[:]
        _v = LS.vorbereiten

        def kaputt(*_a, **_k):
            raise RuntimeError("Testfehler")
        LS.vorbereiten = kaputt
        r = fe.ladebild_zeigen("/x.mgl", "C64", "S")
        LS.vorbereiten = _v
        check("Fehler beim Vorbereiten: das alte", r == "fertig"
              and alt == ["c64"], (r, alt))
        del alt[:]
        _a = LS.abspielen
        LS.abspielen = lambda *a, **k: ("fertig", 5, .4)
        folge = []
        for _ in range(3):
            fe.ladebild_zeigen("/x.mgl", "C64", "S")
            folge.append(len(alt))
        LS.abspielen = _a
        check("zweimal zu langsam: ab dann das alte", folge == [0, 0, 1],
              folge)
        fe._szene_langsam = 1
        fe.ladebild_zeigen("/x.mgl", "C64", "S")
        check("lief sie dazwischen fluessig, zaehlt es neu",
              fe._szene_langsam == 0)
    finally:
        LB.zeigen, FA._LIB = _alt_zeigen, _lib

    print("\nTest 7: die Installer")
    for n in ("", "_Remote", "_Offline"):
        q = open(os.path.join(WURZEL, "Scripts", "Frontend_Install%s.sh" % n),
                 encoding="utf-8").read()
        z = [x for x in q.split("\n") if "ladeszenen/*.bin" in x]
        check("Frontend_Install%s.sh ueberschreibt sie" % n,
              len(z) == 1 and z[0].strip().startswith("cp -f "), z)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
