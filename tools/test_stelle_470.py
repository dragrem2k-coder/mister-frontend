#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sofort weiterspielen (Build 470, fe/stelle.py).

Nutzerwunsch: "Sofort weiterspielen mit Screenshot interessiert mich sehr".

Ein nachgebauter MiSTer (Kiste) liest beim Start des Spiels Platz 4 ein,
schreibt ihn auf Alt+F4 und laedt ihn auf F4 - so, wie es am Geraet
gemessen ist: zu fruehes F4 verpufft, das Schreiben dauert.

  1. Wo es geht: genau die sechs geprueften Cores.
  2. Merken: Savestate, Bild, Eintrag.
  3. Platz 4 gehoert dem Spieler.
  4. Weiterspielen: druecken, nachsehen, nachfassen.
  5. Wann NICHT gemerkt wird.
  6. Core, der nicht mitmacht; Savestate, der spaet kommt.
  7. Mehrere Discs, gleichnamige Spiele.
  8. Ist der normale Spielstand neuer?
  9. Bildspeicher und Bild.
 10. Die Startdatei meldet das Spiel.
 11. Im Hauptprogramm.

Ausfuehren:
    python3 tools/test_stelle_470.py
"""
import io
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.launch as L                                    # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.stelle as S                                    # noqa: E402
import fe.system_texte as ST                             # noqa: E402
import fe.translations as TR                             # noqa: E402
import fe.virtuelle_tastatur as VT                       # noqa: E402

fm = H.fm
time.monotonic = time.perf_counter   # _harness haelt die Uhr an
fails = []


def check(name, ok, extra=""):
    print("  %s %s%s" % ("OK  " if ok else "FEHL", name,
                         "" if ok else "  %s" % (extra,)))
    if not ok:
        fails.append(name)


ORT = tempfile.mkdtemp(prefix="stelle470_").replace("\\", "/")
S.ORDNER, S.DATEI = ORT + "/stellen", ORT + "/stellen/stellen.json"
S.AUS = ORT + "/stelle_aus"
S.SAVESTATES, S.SAVES = ORT + "/savestates", ORT + "/saves"
L.MGL_TMP = ORT + "/start.mgl"
S.KERNE = {k: (o, 0.05) for k, (o, _w) in S.KERNE.items()}
S.SPEICHERN_FRIST, S.BLIND_MEHR = 0.4, 0.05
S.TAKT, S.BLICKE = 0.01, 5


def frisch():
    for d in ("stellen", "savestates", "saves"):
        shutil.rmtree(ORT + "/" + d, ignore_errors=True)
    if os.path.exists(S.AUS):
        os.remove(S.AUS)
    S._merk.update(stand=None, daten={}, zuletzt=-9.0)


def liste():
    S._merk["zuletzt"] = -9.0
    return S.liste()


def bildpuffer(muster, b=256, h=224, kopf=256, zeile=768, ab=(1410, 1080)):
    """Wie der Scaler das Bild ablegt (scaler.cpp)."""
    p = bytearray(kopf + zeile * h)
    p[0], p[1] = 1, 1
    struct.pack_into(">7H", p, 2, kopf, 0, b, h, zeile, ab[0], ab[1])
    for y in range(h):
        z = kopf + y * zeile
        p[z:z + b * 3] = bytes(muster(x, y) for x in range(b)
                               for _c in range(3)) if callable(muster) \
            else bytes([muster]) * (b * 3)
    return p


def szene(n):
    return lambda x, y: (x * 7 * n // 9 + y * n + n * 53) % 251


SZENEN = {n: bildpuffer(szene(n), b=64, h=48, zeile=192) for n in range(1, 8)}
SZENEN[0] = bildpuffer(0, b=64, h=48, zeile=192)


class Kiste(object):
    """Der MiSTer mit laufendem Core: eine Szene (Zahl) ist der Zustand."""

    def __init__(self, rom, rbf="_Console/NES", szene=1, taub=0, dauer=2,
                 stumm=False, ra=False):
        self.pfad = S.platz_datei(rom, rbf)
        self.szene, self.taub, self.dauer = szene, taub, dauer
        self.stumm, self.ra = stumm, ra
        self.tasten, self.offen = [], None
        self.platz4 = None
        if S.heil(self.pfad):                   # beim Start eingelesen
            with open(self.pfad, "rb") as f:
                self.platz4 = struct.unpack("<3I", f.read(12))[2]

    def druecken(self, codes):
        self.tasten.append(tuple(codes))
        if tuple(codes) == (56, 62) and not self.stumm:
            self.offen = [self.dauer, self.szene]
        elif tuple(codes) == (62,):
            if self.taub:
                self.taub -= 1
            elif self.platz4 is not None:
                self.szene = self.platz4
        return True

    def schirm(self):
        return S.Schirm(_Sicht(self))

    def schlaf(self, _s):
        """Eine Runde: MiSTer schreibt - erst halb, dann ganz."""
        time.sleep(0.002)
        if self.offen is None:
            return
        self.offen[0] -= 1
        voll = struct.pack("<3I", 1, 2998, self.offen[1]) + os.urandom(11988)
        os.makedirs(os.path.dirname(self.pfad), exist_ok=True)
        with open(self.pfad, "wb") as f:
            f.write(voll if self.offen[0] <= 0 else voll[:5000])
        if self.offen[0] <= 0:
            self.offen = None
            if self.ra:
                with open(self.pfad + ".ra", "w") as f:
                    f.write("ra")


class _Sicht(object):
    """Der Bildspeicher der Kiste - immer das, was sie gerade zeigt."""
    def __init__(self, kiste):
        self.k = kiste

    def __getitem__(self, i):
        return SZENEN[self.k.szene][i]

    def __len__(self):
        return len(SZENEN[self.k.szene])


ZELDA = "/media/fat/games/NES/Zelda (USA).nes"
ARG = [ZELDA, ".nes", "NES", "_Console/NES", [2, "f", 1]]


def sitzung(k, rom=ZELDA, rbf="_Console/NES", titel="Zelda", arg=None,
            weiter=False, setname="", **kw):
    s = S.Sitzung({"rom": rom, "rbf": rbf, "setname": setname}, titel,
                  arg or [rom] + ARG[1:], k.druecken, weiter=weiter,
                  schirm_holen=k.schirm, schlaf=k.schlaf, **kw)
    s.gestartet()
    return s


def spielen(szene_ende, weg="hid_combo", warten=True, lange=True,
            weiter=False, **kw):
    """Einmal starten, spielen, verlassen. Liefert (Kiste, Sitzung, ok)."""
    kk = {n: kw.pop(n) for n in ("taub", "dauer", "stumm", "ra")
          if n in kw}
    k = Kiste(kw.get("rom", ZELDA), kw.get("rbf", "_Console/NES"), **kk)
    s = sitzung(k, weiter=weiter, **kw)
    if s.faden and warten:
        s.faden.join(9)
    if lange:
        s.t0 -= 100
    if szene_ende is not None:
        k.szene = szene_ende
    ok = s.merken(weg)
    return k, s, s.im_menue(ok)


# ---------------------------------------------------------------------
print("Test 1: wo es geht")
# ---------------------------------------------------------------------
ja = ["_Console/NES", "_Console/NES_20260823", "_Console/SNES_20260823",
      "_Console/PSX", "_Console/GBA_20260101", "_Console/Gameboy_20260101",
      "_Console/SMS", "_RA_Cores/Cores/NES_20261201", "_RA_Cores/Cores/PSX",
      "_RA_Cores/Cores/PSX_ALSA"]
nein = ["_Console/N64", "_Console/VirtualBoy", "_Console/MegaDrive",
        "_Console/SGB", "_Console/GBA2P", "_Console/Gameboy2P",
        "_Console/SNES_netplay", "_Console/TurboGrafx16", "_Arcade/cores/DK",
        "", None]
check("die sechs geprueften Cores, auch von RetroAchievements",
      all(S.kern(r) for r in ja), [r for r in ja if not S.kern(r)])
check("sonst keiner", not any(S.kern(r) for r in nein),
      [r for r in nein if S.kern(r)])
check("nur echte Spiele", S.moeglich(ZELDA, ja[0])
      and not S.moeglich("", ja[0]) and not S.moeglich(ZELDA, ja[0], "mgl"))
check("Dateiname wie MiSTer: Core-Ordner, Name ohne Endung, _4.ss",
      S.platz_datei("/media/usb0/games/SNES/a/Super X (J) (v1.1).sfc", ja[2])
      == os.path.join(S.SAVESTATES, "SNES", "Super X (J) (v1.1)_4.ss"))

# ---------------------------------------------------------------------
print()
print("Test 2: merken")
# ---------------------------------------------------------------------
frisch()
k, s, ok = spielen(3)
e = S.eintrag(ZELDA)
check("Alt+F4, sonst nichts", ok and k.tasten == [(56, 62)], k.tasten)
check("der Savestate liegt auf Platz 4", S.heil(k.pfad))
check("gemerkt: Spiel, Core, Startangaben", e and e["titel"] == "Zelda"
      and e["rom"] == ZELDA and e["rbf"] == "_Console/NES"
      and e["arg"] == ARG, e)
check("mit Bild und Bildeindruck", e and os.path.getsize(
    os.path.join(S.ORDNER, e["bild"])) > 100 and len(e["sig"]) == 192)
check("als Listeneintrag wieder startbar", S.spiele() == [
    ("Zelda", "game", (ZELDA, ".nes", "NES", "_Console/NES", (2, "f", 1)))],
    S.spiele())
alt_bild = e["bild"]
time.sleep(0.01)
spielen(4)
e = S.eintrag(ZELDA)
check("naechstes Mal: neues Bild unter neuem Namen, das alte ist weg",
      e["bild"] != alt_bild and sorted(os.listdir(S.ORDNER))
      == sorted([e["bild"], "stellen.json"]), os.listdir(S.ORDNER))
check("die Fassung im Namen des Cores zaehlt nicht mit",
      S._ohne_datum("_Console/NES_20260823") == "_Console/NES")
S._merk["stand"] = None
check("steht in der Datei, nicht nur im Speicher", S.eintrag(ZELDA))
with open(S.DATEI, "w") as f:
    f.write("{kaputt")
check("kaputte Datei: keine Stelle, kein Absturz",
      S.eintrag(ZELDA) is None and liste() == [])

# ---------------------------------------------------------------------
print()
print("Test 3: Platz 4 gehoert dem Spieler")
# ---------------------------------------------------------------------
frisch()
k = Kiste(ZELDA, szene=6)
k.druecken((56, 62))
while k.offen:
    k.schlaf(0)
with open(k.pfad, "rb") as f:
    seins = f.read()
stand = os.stat(k.pfad).st_mtime_ns
k, s, ok = spielen(3)
check("eigener Savestate dort: nichts gedrueckt, nichts gemerkt",
      not ok and s.grund == "platz" and k.tasten == [] and not liste())
with open(k.pfad, "rb") as f:
    check("und er liegt unberuehrt da", f.read() == seins
          and os.stat(k.pfad).st_mtime_ns == stand)
frisch()
spielen(3)
k = Kiste(ZELDA)
s = sitzung(k)
s.t0 -= 100
k.szene = 5
k.druecken((56, 62))            # der Spieler speichert selbst auf Platz 4
while k.offen:
    k.schlaf(0)
with open(k.pfad, "rb") as f:
    seins = f.read()
ok = s.im_menue(s.merken())
with open(k.pfad, "rb") as f:
    check("im Spiel selbst dorthin gespeichert: gehoert ab da ihm",
          not ok and f.read() == seins and S.eintrag(ZELDA) is None
          and not liste() and os.listdir(S.ORDNER) == ["stellen.json"],
          (ok, s.grund, liste(), os.listdir(S.ORDNER)))
frisch()
spielen(3)
e = S.eintrag(ZELDA)
check("loeschen: Savestate, Bild, Eintrag", S.vergessen(ZELDA)
      and not os.path.exists(e["datei"]) and not liste()
      and os.listdir(S.ORDNER) == ["stellen.json"]
      and not S.vergessen(ZELDA))
spielen(3, setname="RA_NES", ra=True)
e = S.eintrag(ZELDA)
check("mit dem Erfolgsstand des RA-Cores daneben",
      os.path.exists(e["datei"] + ".ra") and S.vergessen(ZELDA)
      and not os.path.exists(e["datei"] + ".ra"))
spielen(3)
e = S.eintrag(ZELDA)
with open(e["datei"], "r+b") as f:
    f.seek(8000)
    f.write(b"seins")
check("ein fremder Savestate wird nie geladen und nie geloescht",
      S.eintrag(ZELDA) is None and S.vergessen(ZELDA)
      and os.path.exists(e["datei"]))

# ---------------------------------------------------------------------
print()
print("Test 4: weiterspielen")
# ---------------------------------------------------------------------
frisch()
spielen(3)
k, s, ok = spielen(None, weiter=True)
check("ein Druck, das Bild stimmt", s.geladen is True
      and k.tasten[0] == (62,) and k.tasten.count((62,)) == 1, k.tasten)
check("und beim Verlassen wieder gemerkt", ok and S.eintrag(ZELDA))
k, s, ok = spielen(None, weiter=True, taub=2)
check("zu frueh gedrueckt: nachfassen, bis das Bild stimmt",
      s.geladen is True and k.tasten.count((62,)) == 3, k.tasten)
k, s, ok = spielen(5, weiter=True, lange=False)
check("weitergespielt und bald wieder weg: die neue Stelle zaehlt", ok
      and s.geladen is True and Kiste(ZELDA).platz4 == 5)
frisch()
spielen(3)
k = Kiste(ZELDA, taub=1)
s = S.Sitzung({"rom": ZELDA, "rbf": "_Console/NES"}, "Zelda", ARG,
              k.druecken, weiter=True, schirm_holen=k.schirm,
              schlaf=k.schlaf)


class Spaet(object):
    """Das erste F4 wirkt erst nach der ganzen Wartezeit."""
    runde = 0

    def wait(self, _sek):
        return False

    def is_set(self):
        self.runde += 1
        if self.runde == 2:
            k.szene = 3
        return False


s.ende = Spaet()
check("laedt es laenger als erwartet: kein zweiter Druck",
      s._laden() is True and k.tasten == [(62,)], k.tasten)
k, s, ok = spielen(None, weiter=True, taub=99, lange=False)
check("hoechstens vier Mal", s.geladen is False
      and k.tasten == [(62,)] * 4, k.tasten)
check("nicht geladen und gleich wieder weg: die Stelle bleibt",
      s.grund == "kurz" and S.eintrag(ZELDA) and k.platz4 == 3)
k, s, ok = spielen(5, weiter=True, taub=99)
check("nicht geladen, aber lange gespielt: neue Stelle", ok
      and Kiste(ZELDA).platz4 == 5)
k = Kiste(ZELDA, szene=5)
s = sitzung(k, weiter=True)
s.faden.join(9)
check("sieht es schon vorher so aus: gedrueckt, aber nur einmal",
      s.geladen is None and k.tasten == [(62,)], (s.geladen, k.tasten))
s.beenden()
S.KERNE["nes"] = ("NES", 5.0)
t0 = time.monotonic()
k, s, ok = spielen(None, weiter=True, warten=False, lange=False)
check("raus, bevor geladen ist: kein Warten, die Stelle bleibt",
      time.monotonic() - t0 < 1 and s.grund == "kurz" and k.tasten == [])
S.KERNE["nes"] = ("NES", 0.05)
frisch()
k, s, ok = spielen(0)
check("schwarzes Bild (kein Neustart per Pad): wird gemerkt", ok)
k, s, ok = spielen(None, weiter=True)
check("dann blind: genau ein Druck", s.geladen is None
      and k.tasten.count((62,)) == 1, k.tasten)
frisch()
spielen(3)
for fehlt in (1, 2):
    k = Kiste(ZELDA, taub=1)
    noch = [None] * (fehlt - 1)
    # beim Start noch kein Bild (PSX) - danach schon
    k.schirm = lambda: noch.pop() if noch else S.Schirm(_Sicht(k))
    s = sitzung(k, weiter=True)
    s.faden.join(9)
    check("Bild erst nach dem Start da (%d): trotzdem verglichen" % fehlt,
          s.geladen is True and k.tasten == [(62,)] * 2,
          (s.geladen, k.tasten))
t0 = time.monotonic()
k = Kiste(ZELDA)
k.schirm = lambda: S.Schirm(_Sicht(k)) \
    if time.monotonic() - t0 > 0.04 else None
s = S.Sitzung({"rom": ZELDA, "rbf": "_Console/NES"}, "Zelda", ARG,
              k.druecken, weiter=True, schirm_holen=k.schirm,
              schlaf=k.schlaf)
t0 = time.monotonic()
check("nach dem Bild wird erst nach der Wartezeit gesehen",
      s._laden() is True)


class Uhr(Spaet):
    def __init__(self):
        self.liste = []

    def wait(self, sek):
        self.liste.append((sek, len(k.tasten)))
        return False


gewartet = []
for bild_ in (3, 0):
    frisch()
    spielen(bild_)
    k = Kiste(ZELDA)
    s = S.Sitzung({"rom": ZELDA, "rbf": "_Console/NES"}, "Zelda", ARG,
                  k.druecken, weiter=True, schirm_holen=k.schirm,
                  schlaf=k.schlaf)
    s.ende = Uhr()
    s._laden()
    gewartet.append(s.ende.liste[0])
check("vor dem ersten F4 die Wartezeit des Cores, blind laenger",
      gewartet == [(0.05, 0), (0.05 + S.BLIND_MEHR, 0)], gewartet)
frisch()
k = Kiste(ZELDA)
k.schirm = lambda: None
s = sitzung(k)
check("ohne Bildspeicher: gemerkt, nur ohne Bild", s.im_menue(s.merken())
      and S.eintrag(ZELDA)["bild"] is None and S.bild("NES", "Zelda") is None)
# Build 472: jeder Zeichenweg fragt nach einem Bild, sortiert wird nur einmal
echt_liste, geholt = S.liste, []
S.liste = lambda: geholt.append(1) or echt_liste()
S._nach_titel[:] = [None, {}]
alt_daten = S._merk["daten"]


def gemerkt(daten):
    S._merk["daten"], S._merk["zuletzt"] = daten, S.time.monotonic() + 9


def stelle_mit(nr, sys_, bild_):
    return {"nr": nr, "zeit": 1, "titel": "Tetris", "bild": bild_,
            "arg": ["c", "p", sys_]}


gemerkt({"a": stelle_mit(1, "NES", "alt.art"),
         "b": stelle_mit(3, "GAMEBOY", "gb.art"),
         "c": stelle_mit(2, "NES", "neu.art"),
         "d": dict(stelle_mit(9, "NES", "x.art"), titel=["kaputt"])})
wer = [S.bild(s_, "Tetris") for s_ in ("NES", "GAMEBOY", None, "SNES")]
check("bild(): die neueste Stelle des Systems, sortiert nur einmal",
      [w and os.path.basename(w) for w in wer]
      == ["neu.art", "gb.art", "gb.art", None]
      and S.bild("NES", "Zelda") is None and len(geholt) == 1, (wer, geholt))
gemerkt({"a": stelle_mit(1, "NES", "alt.art")})
check("... und wieder, sobald sich etwas aendert",
      os.path.basename(S.bild("NES", "Tetris")) == "alt.art"
      and len(geholt) == 2)
S.liste = echt_liste
S._merk["daten"], S._merk["zuletzt"], S._merk["stand"] = alt_daten, 0.0, None
S._nach_titel[:] = [None, {}]
k = Kiste(ZELDA)
k.schirm = lambda: None
s = sitzung(k, weiter=True)
s.faden.join(9)
check("und auch das laedt", s.geladen is None and k.tasten == [(62,)])

# ---------------------------------------------------------------------
print()
print("Test 5: wann nicht gemerkt wird")
# ---------------------------------------------------------------------
frisch()
k, s, ok = spielen(3, lange=False)
check("erster Start: auch nach kurzer Zeit", ok)
k, s, ok = spielen(4, lange=False)
check("neu gestartet und gleich wieder weg: die alte Stelle bleibt",
      not ok and s.grund == "kurz" and Kiste(ZELDA).platz4 == 3
      and k.tasten == [])
k, s, ok = spielen(4)
check("neu gestartet und gespielt: die neue zaehlt", ok
      and Kiste(ZELDA).platz4 == 4)
for weg in ("pad_combo", "combo"):
    k, s, ok = spielen(0, weg=weg)
    check("%s und schwarzer Schirm: das Spiel hat sich neu gestartet" % weg,
          not ok and s.grund == "neustart" and Kiste(ZELDA).platz4 == 4
          and k.tasten == [])
k, s, ok = spielen(5, weg="pad_combo")
check("Pad-Kombination sonst ganz normal", ok)
k, s, ok = spielen(6, weg="f1")
check("F1 ohne Savestate auf Platz 1: ganz normal", ok)
with open(S.platz_datei(ZELDA, "_Console/NES", 1), "wb") as f:
    f.write(b"x")
k, s, ok = spielen(7, weg="f1")
check("F1 mit Savestate auf Platz 1: der Core hat ihn eben geladen",
      not ok and s.grund == "f1" and k.tasten == [])

# ---------------------------------------------------------------------
print()
print("Test 6: Core macht nicht mit")
# ---------------------------------------------------------------------
frisch()
for n in (1, 2):
    k, s, ok = spielen(3, stumm=True)
    check("Versuch %d scheitert ohne Reste" % n, not ok
          and s.grund == "geht_nicht" and k.tasten == [(56, 62)]
          and os.listdir(S.ORDNER) == ["stellen.json"] and not liste())
k, s, ok = spielen(3, stumm=True)
check("danach kostet das Verlassen nichts mehr", k.tasten == []
      and s.grund == "geht_nicht")
k, s, ok = spielen(3, rbf="_Console/NES_20270101")
check("ein neuer Core bekommt wieder eine Chance", ok)
ANDERES = ZELDA.replace("Zelda", "Contra")
frisch()
for n in (1, 2):
    spielen(3, stumm=True)
k, s, ok = spielen(3, stumm=True, rom=ANDERES)
check("konnte der Core es noch nie: auch beim naechsten Spiel nicht",
      k.tasten == [] and s.grund == "geht_nicht")
k, s, ok = spielen(3, rom=ANDERES, rbf="_Console/SNES")
check("ein anderer Core schon", ok)
frisch()
spielen(3, rom=ANDERES)
for n in (1, 2):
    spielen(3, stumm=True)
k, s, ok = spielen(3, stumm=True)
check("mag nur dieses Spiel nicht: nur hier nicht mehr", k.tasten == [])
k, s, ok = spielen(4, rom=ANDERES)
check("die anderen weiter", ok)
frisch()
spielen(3)
k, s, ok = spielen(4, stumm=True)
check("einmal gescheitert: die alte Stelle gilt weiter", not ok
      and S.eintrag(ZELDA) and Kiste(ZELDA).platz4 == 3)
frisch()
k = Kiste(ZELDA, szene=3, dauer=9999)
s = sitzung(k)
ok = s.merken()
k.offen[0] = 1                  # MiSTer schreibt ihn noch zu Ende
k.schlaf(0)
check("kommt der Savestate zu spaet, zaehlt er trotzdem", not ok
      and s.im_menue(ok) and S.eintrag(ZELDA)
      and not S.eintrag(ZELDA).get("fehler"))
frisch()
k = Kiste(ZELDA)
k.druecken = lambda _c: False
s = sitzung(k)
check("ohne Tastatur: kein Warten", s.merken() is False
      and s.grund == "taste" and s.im_menue(False) is False)

# ---------------------------------------------------------------------
print()
print("Test 7: Discs und gleiche Namen")
# ---------------------------------------------------------------------
frisch()
D1 = "/media/usb0/games/PSX/FF7 (Disc 1).chd"
D2 = D1.replace("Disc 1", "Disc 2")
PSX = "_Console/PSX"
beide = dict(rbf=PSX, titel="FF7", geschwister=lambda _r: [("1", D1),
                                                            ("2", D2)])
k = Kiste(D2, PSX, szene=4)     # im Spiel auf Disc 2 gewechselt
s = sitzung(k, rom=D1, **beide)
ok = s.im_menue(s.merken())
check("gemerkt wird die Disc, die drinliegt", ok
      and S.eintrag(D1)["rom"] == D2 and S.eintrag(D2)["rom"] == D2)
frisch()
os.makedirs(S.SAVESTATES + "/PSX")
with open(S.platz_datei(D2, PSX), "wb") as f:
    f.write(b"seins")
k = Kiste(D1, PSX, szene=4)
s = sitzung(k, rom=D1, **beide)
check("liegt bei einer Disc ein eigener Savestate: nichts tun",
      not s.merken() and s.grund == "platz" and k.tasten == [])
frisch()
HACK = ZELDA.replace("NES/", "NES/Hacks/")
spielen(3)
spielen(4, rom=HACK, titel="Zelda Hack")
check("zwei gleichnamige Dateien teilen sich den Platz: die neue gilt",
      [e["titel"] for _k, e in liste()] == ["Zelda Hack"]
      and S.eintrag(ZELDA) is None and len(os.listdir(S.ORDNER)) == 2)
frisch()
for i in range(14):
    spielen(3, rom="/media/fat/games/NES/Spiel %02d.nes" % i,
            titel="Spiel %02d" % i)
spielen(3, rom="/media/fat/games/NES/Spiel 05.nes", titel="Spiel 05")
liste()
check("die neueste zuerst, hoechstens zwoelf",
      [x[0] for x in S.spiele()[:3]] == ["Spiel 05", "Spiel 13", "Spiel 12"]
      and len(S.spiele()) == 12, [x[0] for x in S.spiele()])
os.remove(S.platz_datei("/x/Spiel 13.nes", "_Console/NES"))
check("ohne Savestate nicht mehr in der Liste",
      "Spiel 13" not in [x[0] for x in S.spiele()])

# ---------------------------------------------------------------------
print()
print("Test 8: ist der normale Spielstand neuer?")
# ---------------------------------------------------------------------
frisch()
os.makedirs(S.SAVES + "/NES")
SAV = S.SAVES + "/NES/Zelda (USA).sav"


def sichern(was, datei=SAV):
    with open(datei, "wb") as f:
        f.write(was)


sichern(b"alt")
k = Kiste(ZELDA)
s = sitzung(k)
ok = s.merken()
sichern(b"beim Verlassen geschrieben")
s.im_menue(ok)
check("was MiSTer beim Verlassen schreibt, zaehlt noch dazu",
      not S.veraltet(S.eintrag(ZELDA)))
os.utime(SAV, (1, 1))
check("eine andere Uhrzeit allein macht nichts",
      not S.veraltet(S.eintrag(ZELDA)))
sichern(b"nebenbei", S.SAVES + "/NES/Zelda 2 (USA).sav")
check("ein anderes Spiel auch nicht", not S.veraltet(S.eintrag(ZELDA)))
sichern(b"spaeter weitergespielt")
check("ein anderer Inhalt schon", S.veraltet(S.eintrag(ZELDA)))
frisch()
spielen(3)
check("Spiel ohne Spielstand: nie veraltet", not S.veraltet(S.eintrag(ZELDA)))
os.makedirs(S.SAVES + "/NES")
sichern(b"neu")
check("bis es einen gibt", S.veraltet(S.eintrag(ZELDA)))
check("nie festgehalten (Strom weg): keine falsche Warnung",
      not S.veraltet(dict(S.eintrag(ZELDA), stand=None)))

# ---------------------------------------------------------------------
print()
print("Test 9: das Bild")
# ---------------------------------------------------------------------
p = bildpuffer(lambda x, y: 200 if x < 128 else 20)
c = S.Schirm(p)
check("Kopf gelesen", c.kopf()[:4] == (256, 256, 224, 768)
      and abs(c.kopf()[4] - 1410 / 1080.0) < 0.01)
g = c.signatur()
check("Signatur: links hell, rechts dunkel, 16 x 12", len(g) == 192
      and g[:8] == [200] * 8 and g[8:16] == [20] * 8, g[:16])
b, h, pix = c.bild()
check("doppelte Hoehe im Seitenverhaeltnis des Fernsehers",
      (b, h) == (585, 448) and len(pix) == b * h * 4, (b, h))
p[256:259] = bytes((10, 120, 250))
check("BGRA, deckend", S.Schirm(p).bild()[2][:4]
      == bytes((250, 120, 10, 255)))
check("Hires (512 breit) bekommt dieselbe Signatur", S.abstand(
    S.Schirm(bildpuffer(lambda x, y: 200 if x < 256 else 20, b=512,
                        zeile=1536)).signatur(), g) < 1)
fremd = bytearray(p)
fremd[0] = 7
for name, kaputt in (("kein Bild", b"\0" * 9000),
                     ("etwas anderes im Speicher", bytes(fremd)),
                     ("abgeschnitten", bytes(p[:5000])),
                     ("leer", b"")):
    check("%s: None statt Fehler" % name, S.Schirm(kaputt).kopf() is None
          and S.Schirm(kaputt).signatur() is None
          and S.Schirm(kaputt).bild() is None)
check("leer: einfarbig ja, Bild nein, nichts auch ja", S.leer([40] * 192)
      and not S.leer(g) and S.leer(None) and S.leer([]))
check("Abstand: gleich 0, verschieden gross, kaputt unendlich",
      S.abstand(g, g) == 0 and S.abstand(
          S.Schirm(SZENEN[1]).signatur(),
          S.Schirm(SZENEN[3]).signatur()) > S.GLEICH
      and S.abstand(g, None) == S.abstand(g, g[:5]) == 255)
check("auf dem PC gibt es keinen Bildspeicher, und das ist kein Fehler",
      S.schirm() is None or os.path.exists("/dev/mem"))

# ---------------------------------------------------------------------
print()
print("Test 10: die Startdatei meldet das Spiel")
# ---------------------------------------------------------------------
SMW = "/media/fat/games/SNES/Super Mario World (USA).sfc"
m = L.write_mgl("_RA_Cores/Cores/SNES", SMW, 2, "f", 0, setname="RA_SNES")
check("Spiel, Core, Name - genau einmal", L.start_holen(m) == {
    "rom": SMW, "rbf": "_RA_Cores/Cores/SNES", "setname": "RA_SNES"}
    and L.start_holen(m) is None)
L.write_mgl("_Console/SNES", SMW, 2, "f", 0)
check("startet danach etwas anderes, zaehlt es nicht",
      L.start_holen("/media/fat/_Arcade/x.mra") is None
      and L.start_holen(L.MGL_TMP) is None)
L.write_mgl("_Console/SNES", SMW, 2, "f", 0)
m = L.write_mgl("_Console/SNES", SMW, 2, "f", 0, merken=False)
check("nicht in der Vorfuehrung", L.start_holen(m) is None)
L.write_mgl("_Console/SNES", SMW, 2, "f", 0)
L.write_mgl("x", "/media/fat/a.mgl", 2, "mgl", 0)
check("nicht bei einer fertigen MGL", L.start_holen(L.MGL_TMP) is None)

geschrieben = []
echt, VT._fd = VT._fd, 99
os_write, os.write = os.write, lambda fd, d: geschrieben.append(d) or len(d)
try:
    VT.akkord((56, 62), schlaf=lambda _s: None)
finally:
    os.write, VT._fd = os_write, echt
folge = [struct.unpack(VT.EVENT_FMT, d[:struct.calcsize(VT.EVENT_FMT)])[3:]
         for d in geschrieben]
check("Alt+F4: Alt zuerst gedrueckt und zuletzt losgelassen",
      folge == [(56, 1), (62, 1), (62, 0), (56, 0)], folge)

# ---------------------------------------------------------------------
print()
print("Test 11: im Hauptprogramm")
# ---------------------------------------------------------------------
SPIEL = ("Zelda", "game", (ZELDA, ".nes", "NES", "_Console/NES",
                           (2, "f", 1)))
CONTRA = ("Contra", "game", (ZELDA.replace("Zelda", "Contra"), ".nes", "NES",
                             "_Console/NES", (2, "f", 1)))


class Kopf(fm.Frontend):
    """Nur, was Kontextmenue, Dialog und Start brauchen."""
    def __init__(self, eintraege, antworten=()):
        self.page, self.cat_i, self.item_i = 1, 0, 0
        self.cats = [(TR.t("continue_cat"), {"items": [], "folders": {}},
                      None)]
        self.nav_path = []
        self.e, self.antworten, self.gefragt = eintraege, list(antworten), []
        self.gestartet, self.frisch = [], 0

    def _display_items(self):
        return self.e

    def _wizard_choice(self, titel, optionen, **kw):
        self.gefragt.append((titel, list(optionen), kw))
        return self.antworten.pop(0) if self.antworten else None

    def _sync_recent_category(self):
        self.frisch += 1

    def _town_bot(self):
        return False

    def _town_an(self, _schalter):
        return False

    def run_core(self, path, **kw):
        self.gestartet.append((L.start_holen(path), kw))


hart = {"hardcore": False, "force_hardcore": False}
fm.RASET.schalter_lesen = lambda k, d=False: hart.get(k, d)
fm.record_recent = lambda *a: None
ra_da = [("_RA_Cores/Cores/NES", "RA_NES")]
fm.find_ra_core = lambda _s: ra_da[0]
fm.CORES.aufloesen_spiel = lambda rom, sk, rbf: rbf

frisch()
k = Kopf([SPIEL])
check("ohne Stelle: keine Frage, alles wie bisher",
      k._stelle_fragen("Zelda", SPIEL[2]) == "neu" and not k.gefragt)
k.kontextmenue()
check("ohne Stelle: kein Punkt im Kontextmenue",
      TR.t("ctx_stelle_weg") not in k.gefragt[0][1]
      and k._stelle_text(SPIEL) is None)
spielen(3)
for lang in ("de", "en"):
    TR.CURRENT_LANG = lang
    k = Kopf([SPIEL], [None, 1, 0])
    a = [k._stelle_fragen("Zelda", SPIEL[2]) for _i in range(3)]
    tit, opt, kw = k.gefragt[0]
    check("%s: Zurueck, neu, weiter" % lang, a[0] is None and a[1] == "neu"
          and a[2][0]["titel"] == "Zelda" and a[2][1] is False, a)
    check("%s: Vorauswahl Weiterspielen, mit Datum" % lang,
          opt == [TR.t("stelle_weiter"), TR.t("stelle_neu")]
          and kw["initial"] == 0
          and re.search(r"20\d\d", kw["lines"][0])
          and "%" not in kw["lines"][0], (opt, kw))
TR.CURRENT_LANG = "de"
echt, k._stelle_von = k._stelle_von, lambda i: dict(S.eintrag(ZELDA),
                                                    zeit=90000)
k.gefragt, k.antworten = [], [0]
k._stelle_fragen("Zelda", SPIEL[2])
check("gemerkt, bevor die Uhr stimmte: kein falsches Datum",
      k.gefragt[0][2]["lines"] == [], k.gefragt)
k._stelle_von = echt
k._stelle_starten("Zelda", SPIEL[2], *a[2])
check("gestartet mit gemerktem Core und weiter=True",
      k.gestartet[0][0] == {"rom": ZELDA, "rbf": "_Console/NES",
                            "setname": ""}
      and k.gestartet[0][1] == dict(label="Zelda", syskey="NES", ra=False,
                                    weiter=True), k.gestartet)
frisch()
spielen(3, rbf="_RA_Cores/Cores/NES_20261201", setname="RA_NES")
k = Kopf([SPIEL], [0])
k._stelle_starten("Zelda", SPIEL[2], *k._stelle_fragen("Zelda", SPIEL[2]))
check("RetroAchievements ohne Hardcore: wieder mit dem RA-Core",
      k.gefragt[0][1][0] == TR.t("stelle_weiter")
      and k.gestartet[0][0]["rbf"] == "_RA_Cores/Cores/NES"
      and k.gestartet[0][0]["setname"] == "RA_NES"
      and k.gestartet[0][1]["ra"] is True, k.gestartet)
for schalter in ("hardcore", "force_hardcore"):
    hart[schalter] = True
    k = Kopf([SPIEL], [0])
    a = k._stelle_fragen("Zelda", SPIEL[2])
    k._stelle_starten("Zelda", SPIEL[2], *a)
    check("%s: steht dran, Vorauswahl Neu starten" % schalter,
          k.gefragt[0][1][0] == TR.t("stelle_ohne_ra")
          and k.gefragt[0][2]["initial"] == 1
          and TR.t("stelle_hardcore") in k.gefragt[0][2]["lines"])
    check("%s: dann mit dem Standard-Core, ohne RA" % schalter,
          k.gestartet[0][0]["rbf"] == "_Console/NES"
          and k.gestartet[0][0]["setname"] == ""
          and k.gestartet[0][1]["ra"] is False, k.gestartet)
    hart[schalter] = False
frisch()
spielen(3)
for wahl, text in ((None, "stelle_weiter"),
                   (("_Console/NES_netplay", None), "stelle_weiter"),
                   (("_RA_Cores/Cores/NES", "RA_NES"), "stelle_ohne_ra")):
    fm.load_last_core_choice = lambda _l: wahl
    k = Kopf([SPIEL], [0])
    a = k._stelle_fragen("Zelda", SPIEL[2])
    check("Stelle vom Standard-Core, zuletzt %s: %s" % (wahl, text),
          k.gefragt[0][1][0] == TR.t(text) and a[1] is False
          and k.gefragt[0][2]["initial"] == 0, k.gefragt)
frisch()
spielen(3, rbf="_RA_Cores/Cores/NES_20261201", setname="RA_NES")
k = Kopf([SPIEL], [0])
k._stelle_fragen("Zelda", SPIEL[2])
check("Stelle vom RA-Core, ohne Hardcore: mit Erfolgen",
      k.gefragt[0][1][0] == TR.t("stelle_weiter"))
fm.load_last_core_choice = lambda _l: None
ra_da[0] = None
k = Kopf([SPIEL], [0])
k._stelle_starten("Zelda", SPIEL[2], *k._stelle_fragen("Zelda", SPIEL[2]))
check("RA-Core inzwischen geloescht: Standard-Core",
      k.gestartet[0][0]["rbf"] == "_Console/NES")
os.makedirs(S.SAVES + "/NES")
sichern(b"neuer")
k = Kopf([SPIEL])
k._stelle_fragen("Zelda", SPIEL[2])
check("neuerer Spielstand: Warnung, Vorauswahl Neu starten",
      TR.t("stelle_veraltet") in k.gefragt[0][2]["lines"]
      and k.gefragt[0][2]["initial"] == 1
      and len(k.gefragt[0][2]["lines"]) <= 2)

k = Kopf([SPIEL])
check("Steckbrief: gemerkt", k._stelle_text(SPIEL)
      == TR.t("info_stelle_da"))
k.kontextmenue()
check("Kontextmenue: loeschen", TR.t("ctx_stelle_weg") in k.gefragt[0][1])
k = Kopf([SPIEL], [1, None, 0])
check("Loeschen erst nach Rueckfrage, Vorauswahl Zurueck",
      k.stelle_weg_dialog() is None and k.stelle_weg_dialog() is None
      and k.gefragt[0][2]["initial"] == 1 and S.eintrag(ZELDA)
      and k.stelle_weg_dialog() == TR.t("stelle_ist_weg")
      and not S.eintrag(ZELDA) and k.frisch == 1)
os.makedirs(S.SAVESTATES + "/NES", exist_ok=True)
with open(S.platz_datei(ZELDA, "_Console/NES"), "wb") as f:
    f.write(b"seins")
check("Steckbrief: Platz 4 ist belegt", k._stelle_text(SPIEL)
      == TR.t("info_stelle_belegt"))
check("Ordner und Kaputtes: nichts", not any(
    k._stelle_text(x) or k._stelle_von(x) for x in (
        ("Hacks/", "folder", "Hacks"), ("Kaputt", "game", None), None)))

frisch()
W = fm.Frontend._weiterspielen_liste
check("ohne Stellen: genau wie bisher", W(SPIEL) == [SPIEL] and W(None) == [])
spielen(3)
spielen(3, rom=CONTRA[2][0], titel="Contra")
liste()
check("Weiterspielen: Vorschlag, dann die Stellen, nichts doppelt",
      [x[0] for x in W(SPIEL)] == ["Zelda", "Contra"]
      and [x[0] for x in W(None)] == ["Contra", "Zelda"], W(SPIEL))
check("abgeschaltet: weg, aber nicht geloescht", S.umschalten() is False
      and W(SPIEL) == [SPIEL] and k._stelle_von(SPIEL) is None
      and S.umschalten() is True and k._stelle_von(SPIEL))
k = Kopf([SPIEL])
k.fb = type("F", (), {"height": 1080})()
jpg = k.cover_quelle("NES", "Zelda")
check("unter Weiterspielen das letzte Bild als Cover",
      jpg == os.path.join(S.ORDNER, S.eintrag(ZELDA)["bild"]), jpg)
art = fm.ART.get_scaled(jpg, 200, 200)
check("und es laesst sich zeichnen", art and art[0] and len(art[2])
      == art[0] * art[1] * 4, art and art[:2])
k._bildart_je_spiel = {("NES", "Zelda"): "boxart"}
check("mit R2 umgeschaltet: wieder das Cover",
      k.cover_quelle("NES", "Zelda") != jpg)
k._bildart_je_spiel = {}
k.cats = [("NES", None, "NES")]
check("in der normalen Liste das Cover", k.cover_quelle("NES", "Zelda") != jpg)

fm.start_holen = L.start_holen
fm.load_recent = lambda: [SPIEL]
VT_holen, VT.holen = VT.holen, lambda *a, **kw: 5
L.write_mgl("_Console/NES", ZELDA, 2, "f", 1)
s = k._stelle_beginnen(L.MGL_TMP, "Zelda", True)
check("Sitzung aus dem Start", s and s.rom == ZELDA and s.weiter
      and s.arg == SPIEL[2] and s.druecken is VT.akkord)
for was, vorher in (("abgeschaltet", S.umschalten), ("Core ohne Savestates",
                                                     None)):
    if vorher:
        vorher()
    L.write_mgl("_Console/NES" if vorher else "_Console/N64", ZELDA, 2, "f",
                1)
    check("%s: keine Sitzung" % was,
          k._stelle_beginnen(L.MGL_TMP, "Zelda", False) is None)
    if vorher:
        vorher()
VT.holen = lambda *a, **kw: None
L.write_mgl("_Console/NES", ZELDA, 2, "f", 1)
check("ohne virtuelle Tastatur: keine Sitzung",
      k._stelle_beginnen(L.MGL_TMP, "Zelda", False) is None)
VT.holen = VT_holen


class Probe(object):
    grund = "platz"

    def merken(self, weg):
        self.weg = weg
        if weg == "knall":
            raise ValueError(weg)
        return True


k.inp = type("I", (), {"ausstieg_f1": False})()
pr = Probe()
check("ein Fehler beim Merken haelt den Ausstieg nicht auf",
      k._stelle_merken(pr, "knall") is False
      and k._stelle_merken(None, "x") is False
      and k._stelle_merken(pr, "pad_combo") is True
      and pr.weg == "pad_combo")
k.inp.ausstieg_f1 = True
k._stelle_merken(pr, "hid_combo")
check("F1 wird als F1 gemeldet", pr.weg == "f1")

gezeigt = []
k._wizard_info = lambda *a, **kw: gezeigt.append((a, kw))
k.draw = lambda *a, **kw: None
geraet = type("G", (), {"ausstieg_art": "schultern"})()
k.inp.devices = {1: geraet}
for grund in ("", "kurz", "geht_nicht", "f1", "taste", "neustart"):
    pr.grund = grund
    k._stelle_erklaeren(pr)
k._stelle_erklaeren(None)
check("kein Hinweis, wo er nicht hilft (Pad schon auf L+R+L2+R2)",
      not gezeigt, gezeigt)
geraet.ausstieg_art = "lrss"
for grund in ("neustart", "platz", "neustart", "platz"):
    pr.grund = grund
    k._stelle_erklaeren(pr)
check("Neustart und belegter Platz 4: je einmal erklaert",
      len(gezeigt) == 2 and "L+R+L2+R2" in gezeigt[0][0][1][1]
      and "Platz 4" in gezeigt[1][0][1][0], gezeigt)
check("der genannte Menueweg stimmt", all(
    TR.TRANSLATIONS[x][la] in TR.TRANSLATIONS["stelle_nicht_neustart_2"][la]
    for x in ("sys_group_input", "sys_pad_ausstieg_schultern")
    for la in ("de", "en")))
k._wizard_info = lambda *a, **kw: 1 / 0
k._stelle_gesagt = set()
check("ein Fehler dabei haelt nichts auf", k._stelle_erklaeren(pr) is None)

b = MENU.system_items(music_enabled=True, music_source="mp3")
u = b["folders"][TR.t("sys_group_games")]["folders"]
zeile = [i for v in u.values() for i in v["items"] if i[1] == "stelle_an"]
check("im Systemmenue unter Spiele & Cores -> Erweitert",
      zeile and zeile[0][0] == TR.t("sys_stelle_an"), zeile)
check("mit Erklaerung", bool(ST.erklaerung_zu("stelle_an")))

quelle = io.open(os.path.join(os.path.dirname(_HIER), "frontend",
                              "frontend.py"), encoding="utf-8").read()
lauf = quelle[quelle.index("    def run_core("):]
lauf = lauf[:lauf.index("\n    def run_script(")]
folge = [lauf.index(x) for x in (
    "self._stelle_beginnen(path, label, weiter)", "        launch_core(path)",
    "_sitzung.gestartet()", "self._stelle_merken(_sitzung, res)",
    "_sitzung.im_menue(_gemerkt)", "self._sync_recent_category()",
    "self._stelle_erklaeren(_sitzung)")]
check("run_core: vorbereiten, starten, merken, Menue, Liste",
      folge == sorted(folge), folge)
i = lauf.index("self._stelle_merken(_sitzung, res)")
check("gemerkt wird vor dem Wechsel ins Menue",
      0 < lauf.index("launch_core(MENU_RBF)", i) - i < 200)
i = quelle.index("_st = self._stelle_fragen(label, arg)")
check("gefragt wird vor Disc und Core",
      0 < quelle.index("_discs = disc_geschwister(rom)", i) - i < 2500)
texte = [x for x in TR.TRANSLATIONS if "stelle" in x]
ohne_text = [x for x in texte
             if set(TR.TRANSLATIONS[x]) != {"de", "en"}]
check("alle Texte deutsch und englisch", len(texte) >= 19 and not ohne_text
      and not [x for x in re.findall(r'\bt\(\s*"(\w*stelle\w*)"', quelle)
               if x not in TR.TRANSLATIONS], ohne_text)

shutil.rmtree(ORT, ignore_errors=True)
print()
if fails:
    print("%d FEHLER: %s" % (len(fails), ", ".join(fails)))
    sys.exit(1)
print("ALLES GRUEN")
