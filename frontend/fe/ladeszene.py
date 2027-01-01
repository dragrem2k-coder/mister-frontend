# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Ladebildschirme im Stil des Systems (Build 472).

Die Bilder sind am PC gezeichnet (tools/ladeszenen/szenen.js) und liegen als
Farbnummern in frontend/ladeszenen/. Hier kommen nur das Cover, der Titel und
die Texte dazu. Kein Bildpunkt wird in Python gerechnet: bytes.translate(),
Scheiben und grosse Ganzzahlen machen alles in einem Zug, vergroessert wird mit
libdragend. Ohne die Bibliothek gibt es die alten Ladebilder (fe/ladebild.py).
"""
import array
import ctypes
import json
import math
import operator
import os
import re
import struct
import time
import zlib

ORDNER = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "ladeszenen")
DAUER = 1.7                 # so lang wie die Klaenge
RUNDEN_MAX = 4000
RUHE = 0.25                 # so lange zaehlt kein Knopf (das A vom Start)

BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
GRUEN = ((15, 56, 15), (48, 98, 48), (139, 172, 15), (155, 188, 15))
# Handheld mit Farbbildschirm: dieselbe Szene, der Schirm hell statt gruen
HELL = ((24, 24, 40), (88, 88, 112), (176, 176, 192), (224, 224, 232))
STREUUNG = {"c64": 60, "zx": 70, "nes": 46}

DEUTSCH = {
    "PLAYER 1": "SPIELER 1", "SCORE": "PUNKTE", "READY!": "LOS GEHT'S!",
    "GET READY!": "GLEICH LOS!", "ON": "AN", "TRACK 01": "TITEL 01",
    "READING ...": "LIEST ...", "READY": "BEREIT", "INSERT": "MÜNZE",
    "COIN": "EINWERFEN", "PRESS": "TASTE", "ANY KEY": "DRÜCKEN",
    "Loading": "Lade", "HAVE FUN": "VIEL SPASS", "TRACK ": "SPUR ",
}


# ------------------------------------------------------------- das Cover
def _wort(rgb):
    """Ein Bildpunkt im Speicher: B, G, R, 0."""
    return rgb[2] | rgb[1] << 8 | rgb[0] << 16


def _treppen(stufen, streu, faktor, plus, werte):
    """Je Stelle des 4x4-Musters eine Tabelle Helligkeit -> werte[Stufe]."""
    raus, schritt = [], 255.0 / (stufen - 1)
    for m in BAYER:
        v, teile, ab = (m / 16.0 - .47) * streu + plus, [], 0
        for n in range(stufen):
            bis = 256 if n == stufen - 1 else max(ab, min(256, int(math.ceil(
                ((n + .5) * schritt - v) / faktor))))
            teile.append(bytes((werte[n],)) * (bis - ab))
            ab = bis
        raus.append(b"".join(teile))
    return raus


def rastern(pix, w, h, art, faktor=1.0, plus=0, tabellen=None):
    """pix (B, G, R, x) -> dasselbe Mass in den Farben des Systems, mit dem
    4x4-Muster von damals. art: Zahl der Stufen je Farbe oder ein Name, dann
    gehoeren die tabellen dazu. w ist durch vier teilbar."""
    if w % 4:
        raise ValueError("Cover %d breit" % w)
    fest, w4 = isinstance(art, int), w * 4
    if fest:
        t = _treppen(art, 255.0 / (art - 1) * .9, faktor, plus,
                     [int(round(n * 255.0 / (art - 1))) for n in range(art)])
        reihen = (t, t, t)
    else:
        streu = STREUUNG.get(art, 46)
        reihen = [_treppen(6, streu, faktor, plus,
                           [n * f for n in range(6)]) for f in (1, 6, 36)]
        tabellen = [bytes(x) + bytes(256 - len(x)) for x in tabellen]
    raus = bytearray(len(pix))
    for y4 in range(min(4, h)):
        # alle Zeilen mit derselben Musterzeile hintereinander
        ein = b"".join([pix[o:o + w4] for o in range(y4 * w4, h * w4, 4 * w4)])
        aus = bytearray(len(ein))
        for x4 in range(4):
            i, summe = y4 * 4 + x4, 0
            for k in range(3):
                teil = ein[k + 4 * x4::16].translate(reihen[k][i])
                if fest:
                    aus[k + 4 * x4::16] = teil
                else:
                    summe += int.from_bytes(teil, "little")
            if not fest:
                nr = summe.to_bytes(len(ein) // 16, "little")
                for k in range(3):
                    aus[k + 4 * x4::16] = nr.translate(tabellen[k])
        for z, o in enumerate(range(y4 * w4, h * w4, 4 * w4)):
            raus[o:o + w4] = aus[z * w4:(z + 1) * w4]
    return bytes(raus)


def einpassen(bild, w, h, klein):
    """bild (b, h, Bytes) ganz sichtbar in w x h. Was frei bleibt, fuellt das
    Cover selbst, abgedunkelt. klein(pix, b, h, zb, zh) verkleinert."""
    bw, bh, pix = bild
    if abs(bw * h - bh * w) * 100 <= 14 * bh * w:
        return bytes(klein(pix, bw, bh, w, h))      # passt fast: ausfuellen
    f = min(w / bw, h / bh)
    zw, zh = max(1, int(round(bw * f))), max(1, int(round(bh * f)))
    grund = bytearray(fuellen(bild, w, h, klein).translate(
        bytes(x * 2 // 5 for x in range(256))))
    innen = bytes(klein(pix, bw, bh, zw, zh))
    x, y = (w - zw) // 2, (h - zh) // 2
    for z in range(zh):
        o = ((y + z) * w + x) * 4
        grund[o:o + zw * 4] = innen[z * zw * 4:(z + 1) * zw * 4]
    return bytes(grund)


def fuellen(bild, w, h, klein):
    """bild so gross, dass w x h voll ist; was uebersteht, faellt weg."""
    bw, bh, pix = bild
    if bw * h > bh * w:
        nb = max(1, bh * w // h)
        x = (bw - nb) // 2 * 4
        pix = b"".join([pix[o:o + nb * 4] for o in range(
            x, bh * bw * 4, bw * 4)])
        bw = nb
    elif bw * h < bh * w:
        nh = max(1, bw * h // w)
        y = (bh - nh) // 2
        pix, bh = bytes(pix[y * bw * 4:(y + nh) * bw * 4]), nh
    return bytes(klein(pix, bw, bh, w, h))


def ersatzbild(titel, farbe, schrift, w=72, h=96):
    """Kein Cover da: die Farbe des Systems und der Titel."""
    puffer = array.array("I", bytes(w * h * 4))
    for y in range(h):
        f = .95 - .6 * y / h
        puffer[y * w:(y + 1) * w] = array.array(
            "I", [_wort([int(c * f) for c in farbe])]) * w
    zeilen, k = umbrechen(titel, w - 8, h - 16)
    y = (h - len(zeilen) * 10 * k) // 2
    for z in zeilen:
        x = (w - len(z) * 8 * k) // 2
        for dx, c in ((k, 0), (0, 0xffffff)):
            for a, n in glyphen(z, x + dx, y + dx, k, w, h, schrift):
                puffer[a:a + n] = array.array("I", [c]) * n
        y += 10 * k
    return w, h, puffer.tobytes()


# -------------------------------------------------------------- Schrift
def schrift_aus(ascii8, latin):
    """Immer Dragends eigene Schrift, auch wenn eine andere eingestellt
    ist: Die Bilder sind fuer genau diese gezeichnet."""
    def schrift(z):
        c = ord(z)
        if c < 128:
            return ascii8[c * 8:c * 8 + 8]
        return latin[(c - 160) * 8:(c - 160) * 8 + 8]
    return schrift


_LAEUFE = {}


def _laeufe(z, k, schrift):
    """[(Zeile, Spalte, Laenge)] eines Zeichens in k-facher Groesse."""
    r = _LAEUFE.get((z, k))
    if r is None:
        r = []
        for zeile, bits in enumerate(schrift(z)):
            q = 0
            while bits >> q:
                n = 0
                while bits >> (q + n) & 1:
                    n += 1
                if n:
                    r += [(zeile * k + v, q * k, n * k) for v in range(k)]
                q += n or 1
        _LAEUFE[(z, k)] = r
    return r


def glyphen(s, x, y, k, w, h, schrift, je=None):
    """[(Stelle, Laenge)] aller gesetzten Punkte von s. schrift(Zeichen)
    liefert acht Bytes. je(i, x): so weit ist Zeichen i nach unten versetzt."""
    raus = []
    for i, z in enumerate(s):
        gx = x + i * 8 * k
        if gx + 8 * k <= 0 or gx >= w or z == " ":
            continue
        gy = y + (je(i, gx) if je else 0)
        if gx >= 0 and gx + 8 * k <= w and 0 <= gy <= h - 8 * k:
            o = gy * w + gx                 # ganz im Bild: der schnelle Weg
            raus += [(o + dy * w + dx, n)
                     for dy, dx, n in _laeufe(z, k, schrift)]
            continue
        for dy, dx, n in _laeufe(z, k, schrift):
            a, e = max(0, gx + dx), min(w, gx + dx + n)
            if e > a and 0 <= gy + dy < h:
                raus.append(((gy + dy) * w + a, e - a))
    return raus


def umbrechen(titel, breite, hoehe, groesste=3):
    """-> (Zeilen, Schriftgroesse): die groesste, in der alles passt."""
    for k in range(groesste, 0, -1):
        n, viele = breite // (8 * k), max(1, hoehe // (10 * k))
        zeilen = [""]
        for wort in titel.split():
            if not zeilen[-1]:
                zeilen[-1] = wort
            elif len(zeilen[-1]) + 1 + len(wort) <= n:
                zeilen[-1] += " " + wort
            else:
                zeilen.append(wort)
        if (len(zeilen) <= viele and max(map(len, zeilen)) <= n) or k == 1:
            return [z[:n] for z in zeilen[:viele]], k
    return [titel], 1


def kuerzen(s, n):
    """Hoechstens n Zeichen, wenn es geht an einer Wortgrenze."""
    if len(s) <= n:
        return s
    vorn = s[:n + 1].rfind(" ")
    return s[:vorn if vorn * 2 >= n else n].rstrip(" -:,&")


def titel_putzen(label):
    """"Sonic (Europe) [!]" -> "Sonic"; nur, was die Schrift kann."""
    s = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", str(label or "")).strip()
    s = s or str(label or "").strip()
    return " ".join("".join(
        z if 32 <= ord(z) < 127 or 0xA0 < ord(z) < 0x100 else " "
        for z in s).split())


# --------------------------------------------------------------- Szene
class Szene(object):
    """Eine Datei aus frontend/ladeszenen, Bild fuer Bild."""

    def __init__(self, pfad):
        with open(pfad, "rb") as f:
            daten = f.read()
        if daten[:4] != b"DLS1":
            raise ValueError("keine Szene: %s" % pfad)
        n, = struct.unpack_from("<I", daten, 4)
        kopf = json.loads(zlib.decompress(daten[8:8 + n]).decode("ascii"))
        self.w, self.h = kopf["w"], kopf["h"]
        self.punkte = self.w * self.h
        self.tabellen = {k: [bytes.fromhex(x) for x in v]
                         for k, v in kopf["tab"].items()}
        self.cover, self.texte = kopf["cover"], kopf["texte"]
        self.palette = [tuple(p) for p in kopf["pal"]]
        self.bilder = len(self.texte)
        self._strom, self._rest = zlib.decompressobj(), daten[8 + n:]
        self._voll = b""
        self._stand = 0             # das letzte Bild als grosse Zahl
        self._lauf, self._einzeln = (), None
        self.nr = -1
        self.vorrat = None          # alle Cover hintereinander, je Punkt 4 Byte

    def _lies(self, n):
        while len(self._voll) < n:
            stueck = self._strom.decompress(self._rest, 1 << 17)
            self._rest = self._strom.unconsumed_tail
            if not stueck:
                raise ValueError("Szene zu kurz")
            self._voll += stueck
        raus, self._voll = self._voll[:n], self._voll[n:]
        return raus

    def weiter(self):
        """Das naechste Bild lesen. -> seine Farbnummern"""
        self._stand ^= int.from_bytes(self._lies(self.punkte), "little")
        lauf, einzeln = struct.unpack("<II", self._lies(8))
        if lauf != 0xffffffff:
            self._lauf, self._einzeln = (), None
            if einzeln:
                n, = struct.unpack("<I", self._lies(4))
                stuecke = struct.unpack("<%dI" % (2 * n), self._lies(8 * n))
                self._einzeln = (stuecke, struct.unpack(
                    "<%dI" % einzeln, self._lies(4 * einzeln)))
            elif lauf:
                self._lauf = struct.unpack("<%dI" % (3 * lauf),
                                           self._lies(12 * lauf))
        self.nr += 1
        return self._stand

    def nummern(self):
        return bytearray(self._stand.to_bytes(self.punkte, "little"))

    def cover_einsetzen(self, ziel):
        """ziel: die Bildpunkte als memoryview("I")."""
        v = self.vorrat
        if self._lauf:
            i = iter(self._lauf)
            for z, q, n in zip(i, i, i):
                ziel[z:z + n] = v[q:q + n]
        elif self._einzeln:
            stuecke, woher = self._einzeln
            alle = memoryview(array.array("I", operator.itemgetter(
                *woher, 0)(v)))
            i, o = iter(stuecke), 0
            for z, n in zip(i, i):
                ziel[z:z + n] = alle[o:o + n]
                o += n


class Spieler(object):
    """Setzt Szene, Cover und Texte zusammen und bringt sie auf den Schirm."""

    def __init__(self, fb, lib, szene, titel, schrift, deutsch, farbschirm):
        self.fb, self.lib, self.sz = fb, lib, szene
        self.titel, self.schrift, self.deutsch = titel, schrift, deutsch
        self.p = max(1, min(fb.width // szene.w, fb.height // szene.h))
        self.ox = (fb.width - szene.w * self.p) // 2
        self.oy = (fb.height - szene.h * self.p) // 2
        pal = szene.palette
        if farbschirm:
            pal = [HELL[GRUEN.index(c)] if c in GRUEN else c for c in pal]
        pal = pal + [(0, 0, 0)] * (256 - len(pal))
        self.tab = [bytes(c[k] for c in pal) for k in (2, 1, 0)]
        self.klein = bytearray(szene.punkte * 4)
        self.punkte = memoryview(self.klein).cast("I")
        self.vorher = None
        self._formen = {}

    def _form(self, *a, **k):
        """glyphen(), gemerkt: die meisten Texte stehen still."""
        f = self._formen.get(a)
        if f is None:
            f = self._formen[a] = glyphen(*a, self.sz.w, self.sz.h,
                                          self.schrift, **k)
        return f

    def _schreiben(self, bild, s, x, y, k, c, sch, je=None):
        for dx, farbe in ((k, sch), (0, c)):
            if farbe < 0:
                continue
            if je is None:
                f = self._form(s, x + dx, y + dx, k)
            else:
                # der Schatten schwingt mit dem Buchstaben, nicht fuer sich
                f = glyphen(s, x + dx, y + dx, k, self.sz.w, self.sz.h,
                            self.schrift, lambda i, gx, d=dx: je(i, gx - d))
            b = [bytes((farbe,)) * n for n in range(33)]
            for a, n in f:
                bild[a:a + n] = b[n]

    def text(self, bild, t):
        s, k = t["s"], t["k"]
        if self.deutsch:
            if s in DEUTSCH:
                s = DEUTSCH[s]
            elif s.startswith("TRACK "):
                s = "SPUR " + s[6:]
            elif "HAVE FUN" in s:
                s = s.replace("HAVE FUN", DEUTSCH["HAVE FUN"])
        x, y, c, sch = t["x"], t["y"], t["c"], t["sch"]
        if "b" in t:
            zeilen, k = umbrechen(self.titel.upper(), t["b"][0], t["b"][1])
            y += (t["b"][1] - len(zeilen) * 10 * k) // 2
            for z in zeilen:
                self._schreiben(bild, z, x, y, k, c, sch)
                y += 10 * k
            return
        if "@" in s:
            name = self.titel if "Program" in s else self.titel.upper()
            if t.get("dos"):
                name = "".join(z for z in name if z.isalnum()
                               and ord(z) < 128) or "GAME"
            s = s.replace("@", kuerzen(name, t.get("n", 40)))
        voll = len(s)
        if "z" in t:
            ab = t.get("ab", 0)
            s = s[:ab + int((voll - ab) * t["z"] + .001)]
        b = len(s) * 8 * k
        x -= b // 2 if t.get("a") == "m" else b if t.get("a") == "r" else 0
        je = None
        if "w" in t:
            a, f, ph = t["w"]

            def je(_i, gx):
                return int(math.sin(gx * f + ph) * a)
        elif "h" in t:
            ab, dt, dauer, a, zeit = t["h"]
            if zeit >= ab + dt * voll + dauer:
                je = None           # alle gelandet
            else:
                def je(i, _gx):
                    u = (zeit - ab - i * dt) / dauer
                    return -int(abs(math.sin(max(0, min(1, u)) * math.pi)) * a)
        self._schreiben(bild, s, x, y, k, c, sch, je)
        if t.get("cur"):
            h, ab = (8, 0) if t["cur"] == 1 else (2, 6)
            w = self.sz.w
            for z in range(ab, ab + h):
                o = (y + z) * w + x + b
                bild[o:o + 8] = bytes((c,)) * 8

    def malen(self):
        """Das Bild, das weiter() gelesen hat, in den Puffer des Schirms.
        -> (erste, letzte + 1) geaenderte Zeile der Szene oder None"""
        sz, fb = self.sz, self.fb
        bild = sz.nummern()
        for t in sz.texte[sz.nr]:
            self.text(bild, t)
        klein = self.klein
        for k in range(3):
            klein[k::4] = bild.translate(self.tab[k])
        sz.cover_einsetzen(self.punkte)
        neu = bytes(klein)
        w4 = sz.w * 4
        a, e = 0, sz.h
        if self.vorher is not None:
            alt = self.vorher
            while a < e and neu[a * w4:(a + 1) * w4] == alt[a * w4:(a + 1) * w4]:
                a += 1
            while e > a and neu[(e - 1) * w4:e * w4] == alt[(e - 1) * w4:e * w4]:
                e -= 1
        self.vorher = neu
        if a >= e:
            return None
        p, stueck = self.p, neu[a * w4:e * w4]
        breit = w4 * p
        puffer = fb.buf
        if self.ox == 0 and fb.stride == breit:
            n = breit * p * (e - a)
            ziel = (ctypes.c_char * n).from_buffer(
                puffer, (self.oy + a * p) * fb.stride)
            if self.lib.hochskalieren(stueck, sz.w, e - a, p, ziel) != 0:
                raise RuntimeError("hochskalieren")
        else:
            n = breit * p * (e - a)
            ziel = ctypes.create_string_buffer(n)
            if self.lib.hochskalieren(stueck, sz.w, e - a, p, ziel) != 0:
                raise RuntimeError("hochskalieren")
            quelle = memoryview(ziel).cast("B")
            for z in range(p * (e - a)):
                o = (self.oy + a * p + z) * fb.stride + self.ox * 4
                puffer[o:o + breit] = quelle[z * breit:(z + 1) * breit]
        return a, e

    def zeigen(self, zeilen):
        a, e = zeilen
        if a == 0 and e == self.sz.h:
            self.fb.flip()
        else:
            self.fb.flip_rows(self.oy + a * self.p, (e - a) * self.p)


def datei(name, fb, ordner=None):
    """Der Pfad der Szene in der Form dieses Schirms, oder None."""
    form = "b" if fb.width * 10 >= fb.height * 15 else "r"
    p = os.path.join(ordner or ORDNER, "%s_%s.bin" % (name, form))
    return p if os.path.exists(p) else None


def vorbereiten(fb, lib, klein, name, bild, titel, farbe, schrift,
                deutsch=False, farbschirm=False, ordner=None):
    """-> Spieler, fertig zum Abspielen. bild: (b, h, Bytes) oder None."""
    pfad = datei(name, fb, ordner)
    if pfad is None or lib is None:
        return None
    sz = Szene(pfad)
    titel = titel_putzen(titel)
    if bild is None:
        bild = ersatzbild(titel, farbe, schrift)
    teile, gemerkt = [], {}
    for c in sz.cover:
        w, h, art = c["w"], c["h"], c["pal"]
        if art == "hand":
            art = 6 if farbschirm else "gb"
        if "dunkel" in c:
            innen = fuellen(bild, w, h, klein)
        elif (w, h) in gemerkt:
            innen = gemerkt[(w, h)]
        else:
            innen = gemerkt[(w, h)] = einpassen(bild, w, h, klein)
        teile.append(rastern(innen, w, h, art, c.get("dunkel", 1.0),
                             c.get("hell", 0), sz.tabellen.get(art)))
    sz.vorrat = memoryview(b"".join(teile)).cast("I")
    return Spieler(fb, lib, sz, titel, schrift, deutsch, farbschirm)


def abspielen(sp, abbruch=None, jetzt=None, dauer=DAUER, klang=None):
    """-> ("fertig" | "abgebrochen", gezeigte Bilder, laengstes in s).
    klang: (Sekunde, Funktion), die ihn anwirft. dauer: so lange insgesamt;
    was am Takt fehlt, geht vom stehenden Schlussbild ab.
    Kommt der Schirm nicht nach, faellt ein Bild aus; die Dauer bleibt."""
    jetzt = jetzt or time.monotonic
    sz = sp.sz
    t0, gezeigt, laengstes = jetzt(), 0, 0.0
    takt = DAUER / sz.bilder
    for _runde in range(RUNDEN_MAX):
        t = jetzt() - t0
        if t >= dauer:
            return "fertig", gezeigt, laengstes
        if klang is not None and t >= klang[0]:
            klang[1]()
            klang = None
        soll = min(sz.bilder - 1, int(t / takt + 1e-6))
        if soll > sz.nr:
            while sz.nr < soll:
                sz.weiter()
            zeilen = sp.malen()
            if zeilen:
                sp.zeigen(zeilen)
            gezeigt += 1
            laengstes = max(laengstes, jetzt() - t0 - t)
        rest = min(dauer, (sz.nr + 1) * takt if sz.nr < sz.bilder - 1
                   else dauer) - (jetzt() - t0)
        rest = max(0.0, rest)
        if abbruch is not None:
            if abbruch(rest) and jetzt() - t0 >= RUHE:
                return "abgebrochen", gezeigt, laengstes
        elif rest > 0:
            time.sleep(rest)
    return "fertig", gezeigt, laengstes         # die Uhr steht


# ---------------------------------------------------------- welches System
# Szene, Klang (fe/audio.py) und nach wie viel Sekunden er einsetzt
KLANG = {"acht": ("modul", 0.0), "sechzehn": ("modul", 0.0),
         "zeilen": ("mega", 0.2), "hand": ("gameboy", 0.0),
         "cd": ("cd", 0.0), "c64": ("c64", 0.0), "zx": ("band", 0.0),
         "amiga": ("amiga", 0.0), "arcade": ("arcade", 0.0),
         "dos": ("dos", 0.0)}
_SYSTEME = {
    "sechzehn": "SNES SMW_HACKS SNES_ALTTP_TRACKER N64 JAGUAR TGFX16"
                " VIRTUALBOY",
    "zeilen": "Genesis S32X",
    "hand": "GAMEBOY SUPERGAMEBOY GBC GBA NDS GAMEGEAR ATARILYNX WONDERSWAN"
            " WONDERSWANCOLOR GAMATE MEGADUCK POCKETCHALLENGEV2 POKEMONMINI",
    "cd": "PSX Saturn MegaCD TGFX16CD NEOGEOCD CDI 3DO",
    "c64": "C64", "zx": "AMSTRAD", "amiga": "AMIGA", "arcade": "NEOGEO",
    "dos": "AO486",
    "acht": "NES FDS SMS SG1000 ADVENTUREVISION ARCADIA ASTROCADE ATARI2600"
            " ATARI5200 ATARI7800 CASIOPV1000 CHANNELF COLECOVISION"
            " CREATIVISION INTELLIVISION ODYSSEY2 VC4000 VECTREX",
}
SYSTEM = {s: szene for szene, alle in _SYSTEME.items() for s in alle.split()}
# Handheld mit Farbbildschirm
BUNT = frozenset("GBC GBA NDS GAMEGEAR ATARILYNX WONDERSWANCOLOR".split())
# Diese Datei bringt die Ladebilder von vor Build 472 zurueck
ALT_DATEI = "/media/fat/frontend/ladebild_alt"
ZU_WENIG = 8.0              # Bilder je Sekunde, darunter ruckelt es
LANGSAM_MAX = 2             # so oft hintereinander, dann wieder die alten


def szene_fuer(syskey, pfad=None):
    """Welche Szene? None: keine. Arcade erkennt man am .mra."""
    if pfad and str(pfad).lower().endswith(".mra"):
        return "arcade"
    return SYSTEM.get(syskey)


def zu_langsam(ergebnis, gezeigt, dauer):
    """Lief die Szene ruckelig? Abgebrochene zaehlen nicht."""
    return ergebnis == "fertig" and gezeigt < ZU_WENIG * dauer
