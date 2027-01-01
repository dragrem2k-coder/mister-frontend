#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ladebildschirme je System (Build 383).

NUTZER: Idee "Ladebildschirm je System" - beim Start eines C64-Spiels
flackern die Datasetten-Streifen, beim Amiga klackert das Laufwerk, bei
Arcade "INSERT COIN". Nach zwei Vorschauen: "ok machen".

WAS ES TUT: zwischen "A gedrueckt" und dem Start des Cores laeuft gut
anderthalb Sekunden eine kleine Animation mit Klang. Jeder Knopf bricht
ab und startet sofort. Alles ist selbst gezeichnet und selbst erzeugt -
keine Grafik, kein Logo, kein Klang einer echten Konsole. Modul und CD
tragen deshalb nur den Systemnamen und die Systemfarbe aus Dragend,
nicht das Aussehen des Geraets; der Game-Boy-Klang ist ein eigener.

WARUM DAVOR UND NICHT WAEHREND DES LADENS: sobald der Core laedt,
schaltet MiSTer das Bild des Frontends ab - die Animation muss also fertig
sein, bevor launch_core() geht. Der Start wird dadurch um die Dauer
spaeter (mit "AUS" gar nicht, mit einem Knopf sofort weiter).

ZEICHNEN: auf einer gedachten 320x240-Flaeche, ganzzahlig vergroessert
und mittig (1920x1080: vierfach, 1280x960). Gezeichnet wird nur mit
Flaechen und Text des Framebuffers - beides geht nach C -, nie Punkt
fuer Punkt in Python. Die Streifen von C64 und Kassette reichen ueber
den ganzen Schirm, wie der Rahmen am echten Fernseher.

MODUS (Datei MODUS_DATEI): "an" (Vorgabe) - Bild und Klang; "bild" -
nur Bild; "aus" - kein Ladebildschirm. In der Vorfuehrung nie.
"""
import math
import os
import random
import time

MODUS_DATEI = "/media/fat/frontend/ladebild"
MODI = ("an", "bild", "aus")

VW, VH = 320, 240          # die gedachte Flaeche
FPS = 20
BILDER = 32                # so viele verschiedene Bilder (1,6 s)
DAUER = 1.7                # so lange insgesamt (= Laenge der Klaenge)
RUHE = 0.25                # in dieser Zeit zaehlt kein Knopf (das A vom Start)
RUNDEN_MAX = 2000


# ---------------------------------------------------------------- Modus
def modus(pfad=None):
    try:
        with open(pfad or MODUS_DATEI, encoding="utf-8") as f:
            m = f.read().strip().lower()
    except (OSError, UnicodeDecodeError):
        return MODI[0]
    return m if m in MODI else MODI[0]


def weiter(pfad=None):
    """Zum naechsten Modus (an -> bild -> aus -> an), ueber .tmp und
    os.replace(). Liefert den neuen Modus."""
    pfad = pfad or MODUS_DATEI
    neu = MODI[(MODI.index(modus(pfad)) + 1) % len(MODI)]
    tmp = pfad + ".tmp"
    try:
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(neu + "\n")
        os.replace(tmp, pfad)
    except OSError:
        pass
    return neu


# ------------------------------------------------------ welches System
# Systemkuerzel -> Art. Modul und CD bekommen Name und Farbe des Systems.
ART = {
    "C64": "c64",
    "AMIGA": "amiga",
    "AMSTRAD": "band",          # Kassette, wie beim Spectrum
    "GAMEBOY": "gameboy", "GBC": "gameboy", "SUPERGAMEBOY": "gameboy",
    "PSX": "cd", "Saturn": "cd", "MegaCD": "cd", "TGFX16CD": "cd",
    "NEOGEOCD": "cd", "CDI": "cd", "3DO": "cd",
    "NEOGEO": "mega",
}
MODUL = ("NES", "SNES", "SMW_HACKS", "SNES_ALTTP_TRACKER", "Genesis", "N64",
         "GBA", "NDS", "SMS", "TGFX16", "VIRTUALBOY", "ADVENTUREVISION", "ARCADIA",
         "ASTROCADE", "ATARI2600", "ATARI5200", "ATARI7800", "ATARILYNX",
         "CASIOPV1000", "CHANNELF", "COLECOVISION", "CREATIVISION", "FDS",
         "GAMEGEAR", "GAMATE", "INTELLIVISION", "JAGUAR", "MEGADUCK",
         "ODYSSEY2", "POCKETCHALLENGEV2", "POKEMONMINI", "SG1000", "S32X",
         "VC4000", "VECTREX", "WONDERSWAN", "WONDERSWANCOLOR")
# Wie breit der Schlitz ist - nur damit nicht alles gleich aussieht.
FORM = {"SNES": "breit", "SMW_HACKS": "breit", "SNES_ALTTP_TRACKER": "breit",
        "Genesis": "breit", "N64": "breit", "JAGUAR": "breit",
        "S32X": "breit", "TGFX16": "karte", "SG1000": "karte"}


def art_fuer(syskey, pfad=None):
    """Welcher Ladebildschirm? None: keiner (z. B. DOS oder ein Core ohne
    Spiel). Arcade erkennt man am .mra."""
    if pfad and str(pfad).lower().endswith(".mra"):
        return "arcade"
    if syskey in ART:
        return ART[syskey]
    if syskey in MODUL:
        return "modul"
    return None


# -------------------------------------------------------------- Flaeche
class Leinwand(object):
    """Die gedachte 320x240-Flaeche auf dem echten Schirm."""

    def __init__(self, fb):
        self.fb = fb
        self.W, self.H = fb.width, fb.height
        self.p = max(1, min(self.W // VW, self.H // VH))
        self.ox = (self.W - VW * self.p) // 2
        self.oy = (self.H - VH * self.p) // 2

    def voll(self, rgb):
        self.fb.rect(0, 0, self.W, self.H, rgb)

    def rect(self, x, y, w, h, rgb):
        p = self.p
        self.fb.rect(self.ox + int(x * p), self.oy + int(y * p),
                     max(1, int(w * p)), max(1, int(h * p)), rgb)

    def viele(self, rechtecke, rgb):
        p, ox, oy = self.p, self.ox, self.oy
        self.fb.rect_viele([(ox + int(x * p), oy + int(y * p),
                             max(1, int(w * p)), max(1, int(h * p)))
                            for x, y, w, h in rechtecke], rgb)

    def streifen(self, y_schirm, h_schirm, rgb):
        """Ein Streifen ueber die ganze Schirmbreite (in Schirmpunkten)."""
        self.fb.rect(0, y_schirm, self.W, h_schirm, rgb)

    def _skala(self, groesse, text):
        s = max(1, int(round(groesse * self.p / 8.0)))
        # passt der Text nicht in die Breite, kleiner
        while s > 1 and len(text) * 8 * s > self.W * 0.94:
            s -= 1
        return s

    def passt(self, s, groesse, breite):
        """Passt s in breite Punkte der gedachten Flaeche?"""
        return len(s) * 8 * self._skala(groesse, s) <= breite * self.p

    def text_in(self, x, y, breite, s, groesse, fg, bg):
        """s mittig in einem Feld (x .. x+breite) - nur, wenn es passt."""
        if not self.passt(s, groesse, breite):
            return
        sk = self._skala(groesse, s)
        sx = self.ox + int(x * self.p) + (int(breite * self.p)
                                          - len(s) * 8 * sk) // 2
        self.fb.text(sx, self.oy + int(y * self.p), s, sk, fg, bg)

    def text(self, x, y, s, groesse, fg, bg):
        sk = self._skala(groesse, s)
        self.fb.text(self.ox + int(x * self.p), self.oy + int(y * self.p),
                     s, sk, fg, bg)

    def mitte(self, y, s, groesse, fg, bg):
        sk = self._skala(groesse, s)
        x = max(0, (self.W - len(s) * 8 * sk) // 2)
        self.fb.text(x, self.oy + int(y * self.p), s, sk, fg, bg)
        return sk

    def ring(self, cx, cy, r_aussen, r_innen, farbe_fuer=None, farbe=None):
        """Kreisring aus waagerechten Streifen. farbe_fuer(winkel) teilt
        ihn in Stuecke (Winkel in Grad, 0 = rechts, gegen den Uhrzeiger);
        sonst eine Farbe. Je Zeile der gedachten Flaeche ein Streifen."""
        stuecke = {}
        # grosse Ringe in Doppelzeilen - halb so viel Arbeit, und bei
        # vierfacher Vergroesserung sieht man den Unterschied nicht
        st = 2 if r_aussen > 40 else 1
        for dy in range(-r_aussen, r_aussen + 1, st):
            ya = dy + st / 2.0
            xa = math.sqrt(max(0.0, r_aussen * r_aussen - ya * ya))
            if xa <= 0:
                continue
            xi = math.sqrt(r_innen * r_innen - ya * ya) \
                if abs(ya) < r_innen else 0.0
            teile = [(-xa, -xi), (xi, xa)] if xi > 0 else [(-xa, xa)]
            for x0, x1 in teile:
                if farbe_fuer is None:
                    stuecke.setdefault(farbe, []).append(
                        (cx + x0, cy + dy, x1 - x0, st))
                    continue
                # an den Grenzen der Winkelstuecke teilen
                schnitte = [x0, x1]
                for g in farbe_fuer.grenzen:
                    s = math.sin(math.radians(g))
                    if abs(s) < 1e-6 or (s > 0) != (-ya > 0):
                        continue
                    xg = -ya * math.cos(math.radians(g)) / s
                    if x0 < xg < x1:
                        schnitte.append(xg)
                schnitte.sort()
                for a, b in zip(schnitte, schnitte[1:]):
                    if b - a < 0.05:
                        continue
                    m = (a + b) / 2.0
                    w = math.degrees(math.atan2(-ya, m)) % 360
                    stuecke.setdefault(farbe_fuer(w), []).append(
                        (cx + a, cy + dy, b - a, st))
        for rgb, liste in stuecke.items():
            self.viele(liste, rgb)


# ------------------------------------------------------------- Bilder
SCHWARZ = (0, 0, 0)
C64_PAL = [(0, 0, 0), (255, 255, 255), (136, 57, 50), (103, 182, 189),
           (139, 63, 150), (85, 160, 73), (64, 49, 141), (191, 206, 114),
           (139, 84, 41), (87, 66, 0), (184, 105, 98), (80, 80, 80),
           (120, 120, 120), (148, 224, 137), (120, 105, 196),
           (159, 159, 159)]


def _streifen_voll(L, i, wahl, hoehen):
    """Streifen ueber den ganzen Schirm; Hoehe in Punkten der gedachten
    Flaeche (also mal p), zufaellig, aber je Bild immer gleich."""
    rnd = random.Random(i * 7919 + 1)
    y = 0
    while y < L.H:
        h = rnd.choice(hoehen) * L.p
        L.streifen(y, h, wahl(rnd, y))
        y += h


def bild_c64(L, i, name, farbe):
    _streifen_voll(L, i, lambda r, y: r.choice(C64_PAL), (2, 3, 4, 6))
    blau, hell = (64, 49, 141), (120, 105, 196)
    L.rect(32, 28, 256, 184, blau)
    zeilen = ["PRESS PLAY ON TAPE", "OK", "", "SEARCHING", "FOUND DRAGEND",
              "LOADING"]
    n = min(len(zeilen), 2 + i // 5)
    for k, z in enumerate(zeilen[:n]):
        if z:
            L.text(40, 36 + k * 12, z, 8, hell, blau)
    if (i // 4) % 2:
        L.rect(40, 36 + n * 12, 8, 9, hell)


def bild_amiga(L, i, name, farbe):
    bg = (22, 34, 68)
    L.voll(bg)
    t = min(1.0, i / 15.0)
    y = int(-70 + t * 225)
    x0 = 120
    if y < 160:
        unten = min(y + 80, 150)
        L.rect(x0, y, 80, max(1, unten - y), (40, 40, 46))
        if unten - y > 26:
            L.rect(x0 + 18, y, 44, 26, (170, 170, 178))
            L.rect(x0 + 44, y + 4, 10, 18, (40, 40, 46))
        if unten - y > 78:
            L.rect(x0 + 12, y + 40, 56, 38, (235, 235, 225))
            L.text_in(x0 + 12, y + 52, 56, "DRAGEND", 6, (30, 30, 30),
                      (235, 235, 225))
    L.rect(70, 150, 180, 22, (190, 186, 170))
    L.rect(90, 158, 140, 5, (20, 20, 20))
    an = i > 15 and (i // 2) % 2
    L.rect(236, 158, 6, 4, (30, 220, 60) if an else (40, 70, 40))
    if i <= 15:
        L.mitte(196, "Insert disk", 10, (200, 210, 240), bg)
    else:
        spur = min(79, int((i - 15) * 79 / (BILDER - 17)))
        L.mitte(194, "Track %02d" % spur, 12, (255, 255, 255), bg)


def bild_band(L, i, name, farbe):
    if i < 12:
        def wahl(r, y):
            return (215, 0, 0) if ((y // (10 * L.p)) + i) % 2 else \
                (0, 215, 215)
        _streifen_voll(L, i, wahl, (10,))
    else:
        _streifen_voll(L, i, lambda r, y: (0, 0, 215) if r.random() < .5
                       else (215, 215, 0), (1, 2, 3))
    papier = (215, 215, 215)
    L.rect(32, 24, 256, 192, papier)
    L.text(40, 32, "Program: DRAGEND", 8, SCHWARZ, papier)
    if i >= 12:
        n = int((i - 12) / float(BILDER - 12) * 160)
        blau = [(40 + (k % 40) * 6, 60 + (k // 40) * 6, 5, 5)
                for k in range(n) if (k * 13) % 5]
        rot = [(40 + (k % 40) * 6, 60 + (k // 40) * 6, 5, 5)
               for k in range(n) if not (k * 13) % 5]
        if blau:
            L.viele(blau, (0, 0, 215))
        if rot:
            L.viele(rot, (215, 0, 0))


def _dunkel(rgb, f=.35):
    return tuple(int(c * f) for c in rgb)


def bild_modul(L, i, name, farbe, form="schmal"):
    bg = (16, 15, 22)
    L.voll(bg)
    L.rect(36, 148, 248, 80, (58, 58, 66))
    L.rect(36, 206, 248, 6, farbe)
    breite = {"breit": 150, "schmal": 110, "karte": 80}[form]
    sx = (VW - breite) // 2
    L.rect(sx, 148, breite, 8, (14, 14, 18))
    L.rect(52, 180, 10, 10, (255, 40, 40) if i >= 17 else (70, 20, 20))
    L.text(52, 214, name.upper()[:28], 8, (230, 230, 236), (58, 58, 66))
    hoch = {"breit": 70, "schmal": 100, "karte": 60}[form]
    mb = breite - 14
    mx = (VW - mb) // 2
    y = int(-hoch - 10 + min(1.0, i / 13.0) * (156 - 18 + 10))
    unten = min(y + hoch, 152)
    if unten > y:
        L.rect(mx, y, mb, unten - y, _dunkel(farbe))
        ey = y + 8
        if unten - ey > 20:
            L.rect(mx + 8, ey, mb - 16, min(unten - 4, ey + hoch - 30) - ey,
                   farbe)
            if unten - ey > 34:
                L.text_in(mx + 8, ey + 8, mb - 16, "DRAGEND",
                          6 if form == "karte" else 9, (20, 20, 26), farbe)
    if 17 <= i <= 19:
        d = max(1, L.p)
        L.fb.rect_viele([(0, 0, L.W, 3 * d), (0, L.H - 3 * d, L.W, 3 * d),
                         (0, 0, 3 * d, L.H), (L.W - 3 * d, 0, 3 * d, L.H)],
                        farbe)
    if i >= 17:
        L.mitte(6, name, 20, farbe, bg)


def _regenbogen(k, n=12):
    h = k / float(n)
    return tuple(int(150 + 100 * math.sin(2 * math.pi * (h + o)))
                 for o in (0.0, 0.33, 0.66))


_RB = [_regenbogen(k) for k in range(12)]


def bild_cd(L, i, name, farbe):
    bg = (4, 4, 10)
    L.voll(bg)
    dreh = (0.02 * i * i * 180 / math.pi) % 360     # wird schneller

    def farbe_fuer(w):
        return _RB[int(((w - dreh) % 360) // 30) % 12]
    farbe_fuer.grenzen = [(dreh + 30 * k) % 360 for k in range(12)]
    L.ring(160, 112, 78, 18, farbe_fuer)
    L.ring(160, 112, 22, 18, farbe=(200, 200, 210))
    L.mitte(12, name, 16, farbe, bg)
    L.mitte(205, "READING" + "." * (1 + (i // 4) % 3) + "  "[
        :2 - (i // 4) % 3], 12, (230, 230, 240), bg)


def bild_gameboy(L, i, name, farbe):
    pal = [(15, 56, 15), (48, 98, 48), (139, 172, 15), (155, 188, 15)]
    L.voll(pal[1])
    L.rect(6, 6, VW - 12, VH - 12, pal[3])
    y = int(-30 + min(1.0, i / 18.0) * 125)
    if y > 6:
        L.mitte(y, "DRAGEND", 28, pal[0], pal[3])
    if i >= 22:
        L.viele([(int(VW / 2 + 85 * math.cos(i * .6 + k * 1.57)) - 2,
                  int(110 + 25 * math.sin(i * .6 + k * 1.57)) - 2, 4, 4)
                 for k in range(4)], pal[1])


def bild_arcade(L, i, name, farbe):
    L.voll(SCHWARZ)
    if i < 14:
        if (i // 3) % 2 == 0:
            L.mitte(60, "INSERT COIN", 20, (255, 220, 40), SCHWARZ)
    else:
        L.mitte(60, "CREDIT 1", 20, (255, 255, 255), SCHWARZ)
        if (i // 3) % 2 == 0:
            L.mitte(100, "PRESS START", 14, (255, 80, 80), SCHWARZ)
    L.rect(140, 150, 40, 65, (60, 60, 70))
    L.rect(157, 160, 6, 40, (10, 10, 10))
    if 6 <= i < 14:
        y = 110 + (i - 6) * 7
        L.ring(160, y + 10, 10, 0, farbe=(210, 190, 90))


def bild_mega(L, i, name, farbe):
    L.voll(SCHWARZ)
    gold, schatten = (255, 205, 60), (110, 60, 0)
    L.mitte(30, "DRAGEND", 18, (220, 40, 40), SCHWARZ)
    gr = max(8, int(64 * min(1.0, i / 12.0)))
    sk = L._skala(gr, "1000")
    x = (L.W - 4 * 8 * sk) // 2
    y = L.oy + int((110 - gr / 2.0) * L.p)
    L.fb.text(x + sk, y + sk, "1000", sk, schatten, SCHWARZ)
    L.fb.text(x, y, "1000", sk, gold if (i < 12 or i % 6) else
              (255, 255, 230), SCHWARZ)
    if i >= 12:
        L.mitte(165, "MEGA", 28, gold, SCHWARZ)


ZEICHNER = {"c64": bild_c64, "amiga": bild_amiga, "band": bild_band,
            "modul": bild_modul, "cd": bild_cd, "gameboy": bild_gameboy,
            "arcade": bild_arcade, "mega": bild_mega}


def zeichnen(L, art, i, name, farbe, form="schmal"):
    """Bild i (0 .. BILDER-1) zeichnen, ohne Flip."""
    i = max(0, min(BILDER - 1, int(i)))
    if art == "modul":
        bild_modul(L, i, name, farbe, form)
    else:
        ZEICHNER[art](L, i, name, farbe)


# ------------------------------------------------------------- Ablauf
def zeigen(fb, art, name, farbe, form="schmal", abbruch=None,
           jetzt=None):
    """Die Animation abspielen. abbruch(timeout) wartet hoechstens
    timeout Sekunden auf einen Knopf und liefert True, wenn einer kam.
    Ergebnis: ("fertig" | "abgebrochen", gezeichnete Bilder)."""
    jetzt = jetzt or time.monotonic
    L = Leinwand(fb)
    t0 = jetzt()
    gezeichnet = 0
    letztes = -1
    # Notbremse: kommt read_action() ohne zu warten zurueck und steht
    # die Uhr (Pruefstand), liefe die Schleife sonst ewig. Am Geraet
    # sind es gut 34 Runden.
    for _runde in range(RUNDEN_MAX):
        vergangen = jetzt() - t0
        if vergangen >= DAUER:
            return "fertig", gezeichnet
        i = min(BILDER - 1, int(vergangen * FPS))
        if i != letztes:
            zeichnen(L, art, i, name, farbe, form)
            fb.flip()
            gezeichnet += 1
            letztes = i
        naechstes = (i + 1) / float(FPS) if i < BILDER - 1 else DAUER
        rest = max(0.0, min(naechstes, DAUER) - (jetzt() - t0))
        if abbruch is not None:
            if abbruch(rest) and jetzt() - t0 >= RUHE:
                return "abgebrochen", gezeichnet
        elif rest > 0:
            time.sleep(rest)
    return "fertig", gezeichnet
