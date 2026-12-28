# -*- coding: utf-8 -*-
"""Die Auswahl gleitet auf der Roehre, statt zu springen. Teil von Dragend-OSD
(Test 24), Dragends Dateien bleiben unveraendert.

  RASTER, GALERIE, KACHELWAND: der Rahmen um die Kachel. Beim Schritt wird er
  nicht gemalt, sondern ein Zehntel einer Sekunde lang ueber das fertige Bild
  gelegt (derselbe Weg wie beim Schnee) und erst am Ziel eingezeichnet.

  LISTE: der Balken. Vor und nach dem Schritt gibt es beide Zeilen je einmal
  mit und einmal ohne Balken. Jedes Zwischenbild nimmt Bildzeile fuer
  Bildzeile die passende davon, gerechnet wird nichts.

Danach steht genau das Bild da, das ohne Gleiten auch da stuende. Blendet die
Roehre gerade weich ueber (einblenden.py), gleitet die Auswahl in beiden
Bildern mit: sie bleibt scharf, nur das Cover blendet.

BLAETTERN GEHT VOR: wird schnell geblaettert oder gehalten, springt die Auswahl
wie bisher. Kommt waehrend des Gleitens etwas Neues, steht sie sofort am Ziel.
Rollt die Liste oder wechselt die Seite, gleitet auch nichts.

Abschalten: im Menue, oder die leere Datei dragend_osd/gleiten_aus anlegen.

Copyright (C) 2026 Dragrem2K. GPL-3.0-or-later.
"""
import array
import os
import struct
import time

HIER = os.path.dirname(os.path.abspath(__file__))
AUS = HIER + "/gleiten_aus"
DAUER = 0.10
TAKT = 1.0 / 60
RUHE = 0.15             # so lange muss der letzte Schritt her sein


def streifen(x, y, b, h, d):
    """Die vier Balken des Rahmens, wie in Dragends _kachel_rahmen()"""
    return ((x - d, y - d, b + 2 * d, d), (x - d, y + h, b + 2 * d, d),
            (x - d, y, d, h), (x + b, y, d, h))


def weg(teil):
    """Am Ende langsamer"""
    return 1.0 - (1.0 - teil) ** 2


class Rahmen(object):
    """Unterwegs von einer Kachel zur naechsten"""

    def __init__(self, gl, von, nach):
        self.gl, self.von, self.nach = gl, von, nach
        d = 3 * nach[5]
        a, b = von[:4], nach[:4]
        self.feld = (min(a[0], b[0]) - d, min(a[1], b[1]) - d,
                     max(a[0] + a[2], b[0] + b[2]) + d,
                     max(a[1] + a[3], b[1] + b[3]) + d)

    def bild(self, teil):
        ort = [int(round(a + (b - a) * teil))
               for a, b in zip(self.von[:4], self.nach[:4])]
        farbe = struct.unpack("<i", self.gl.z.crt.px(self.nach[4]))[0]
        raus = array.array("i")
        for r in streifen(*(ort + [3 * self.nach[5]])):
            raus.extend(r + (farbe,))
        self.gl.z.flocken = raus

    def ende(self):
        self.gl.z.flocken = None
        self.gl.malen(self.nach)


class Balken(object):
    """Unterwegs von einer Zeile zur naechsten. alt, neu: (x, y, b, h)"""

    def __init__(self, gl, vorher, alt, neu):
        self.gl, self.alt, self.neu = gl, alt, neu
        crt = gl.z.crt
        x, b = alt[0], alt[2]
        self.oben = min(alt[1], neu[1])
        self.unten = max(alt[1] + alt[3], neu[1] + neu[3])
        self.feld = (x, self.oben, x + b, self.unten)
        zl = crt.stride
        self.orte = [y * zl + x * 4 for y in range(self.oben, self.unten)]
        n = b * 4
        self.vor = [bytes(vorher[o:o + n]) for o in self.orte]
        self.nach = [bytes(crt.mm[o:o + n]) for o in self.orte]
        # zwischen den Zeilen steht kein Text: dort gilt der Rand des Balkens
        self.voll = self.nach[neu[1] + 1 - self.oben]
        self.n = n

    def bild(self, teil):
        alt, neu, mm, n = self.alt, self.neu, self.gl.z.crt.mm, self.n
        von = int(round(alt[1] + (neu[1] - alt[1]) * teil))
        for i, o in enumerate(self.orte):
            y = self.oben + i
            drin = von <= y < von + neu[3]
            if alt[1] <= y < alt[1] + alt[3]:
                q = self.vor[i] if drin else self.nach[i]
            elif neu[1] <= y < neu[1] + neu[3]:
                q = self.nach[i] if drin else self.vor[i]
            else:
                q = self.voll if drin else self.nach[i]
            mm[o:o + n] = q

    def ende(self):
        mm, n = self.gl.z.crt.mm, self.n
        for o, q in zip(self.orte, self.nach):
            mm[o:o + n] = q


class Gleiten(object):
    """Nur im Zwilling. z: braucht crt, flocken"""

    def __init__(self, z, fe, uhr=time.monotonic, an=None):
        self.z, self.fe, self.uhr = z, fe, uhr
        self.an = not os.path.exists(AUS) if an is None else an
        self.steht = None           # (Rahmen, Bildnummer): zuletzt gemalt
        self.fangen = False
        self.neu = None             # im laufenden Schritt nicht gemalt
        self.ort_vor = None
        self.vorher = None          # (Bild, Platz) vor dem Schritt: Liste
        self.lauf = None            # Rahmen oder Balken
        self.seit = 0.0
        self.schritt_seit = -1e9
        self.naechstes = 0.0
        self.zahl = 0
        self.echt = getattr(fe, "_kachel_rahmen", None)
        if self.echt is None:
            self.an = False
        else:
            fe._kachel_rahmen = self.rahmen

    def rahmen(self, x, y, w, h, farbe, s):
        """Statt Dragends _kachel_rahmen()"""
        was = x, y, w, h, farbe, s
        if self.fangen:
            if self.neu is not None:
                self.echt(*self.neu)
            self.neu = was
            return
        self.echt(*was)
        self.steht = was, self.z.crt.full_redraw_gen

    def ort(self):
        """Nur auf derselben Seite derselben Liste wird geglitten."""
        fe = self.fe
        return (fe.page, fe.cat_i if fe.page else None,
                tuple(getattr(fe, "nav_path", ()) or ()),
                getattr(fe, "scroll", 0) if fe.page else None,
                getattr(fe, "cat_scroll", 0), self.z.crt.full_redraw_gen)

    def platz(self):
        return self.fe.item_i if self.fe.page else self.fe.cat_i

    def liste(self):
        """Zeigt die Seite Zeilen statt Kacheln?"""
        fe = self.fe
        if fe.page == 1:
            v = getattr(fe, "view", None) or {}
            return bool(v.get("items")) and v.get("ansicht", "liste") == "liste"
        return fe.page == 0 and fe.aktuelle_ansicht_haupt() == "liste"

    def zeile(self, i):
        """(x, y, b, h) der Zeile i, wie in Dragends leichtem Weg"""
        fe = self.fe
        if fe.page == 1:
            v = fe.view
            s, y = v["s"], fe._zeilen_platz(i)[0]
            if y is None:
                return None
            x, b = v["list_x"] - 4 * s, v["list_right"] - v["list_x"] + 8 * s
            h = max(v["rowh"] - 2 * s, 11 * s)
        else:
            L = fe.layout_cats()
            s = L["s"]
            x, b = L["ox"] - 4 * s, L["list_right"] - L["ox"] + 8 * s
            y = L["y0"] + (i - fe.cat_scroll) * L["rowh"] - 4 * s
            h = max(L["rowh"] - 4 * s, 12 * s)
        crt = self.z.crt
        if x < 0:
            x, b = 0, b + x
        b = min(b, crt.width - x)
        return (x, y, b, h) if b > 0 and y >= 0 and y + h <= crt.height \
            else None

    def raus(self):
        if getattr(self.z.crt, "_auftraege", None) is not None:
            self.z.crt.auftraege_raus()

    # -- Um einen Schritt herum ------------------------------------------------
    def vor(self):
        self.fertig()
        t = self.uhr()
        ruhig = not 0 <= t - self.schritt_seit < RUHE
        self.schritt_seit = t
        self.neu, self.vorher, self.fangen = None, None, False
        if not (self.an and ruhig):
            return
        self.ort_vor = self.ort()
        if self.liste():
            self.raus()
            self.vorher = bytes(self.z.crt.mm), self.platz()
        else:
            self.fangen = self.steht is not None \
                and self.steht[1] == self.z.crt.full_redraw_gen

    def nach(self):
        """-> True: die Auswahl ist unterwegs"""
        fangen, self.fangen = self.fangen, False
        neu, self.neu = self.neu, None
        vorher, self.vorher = self.vorher, None
        if neu is not None:
            von = self.steht[0]
            self.steht = neu, self.z.crt.full_redraw_gen
            if von[:4] == neu[:4] or self.ort() != self.ort_vor:
                self.malen(neu)
                return False
            self.lauf = Rahmen(self, von, neu)
        elif fangen or vorher is None or self.ort() != self.ort_vor \
                or abs(self.platz() - vorher[1]) != 1 or not self.liste():
            return False
        else:
            alt, neu = self.zeile(vorher[1]), self.zeile(self.platz())
            if alt is None or neu is None or alt[3] != neu[3] \
                    or abs(alt[1] - neu[1]) < alt[3]:
                return False
            self.raus()
            self.lauf = Balken(self, vorher[0], alt, neu)
        self.zahl += 1
        # Schon das erste Bild zeigt eine Bewegung
        self.naechstes = self.uhr() + TAKT
        self.seit = self.naechstes - 2 * TAKT
        self.lauf.bild(weg(TAKT / DAUER))
        return True

    def malen(self, was):
        """Den Rahmen wirklich einzeichnen, mitten im Bild"""
        self.echt(*was)
        crt = self.z.crt
        if hasattr(crt, "flip_rechtecke"):
            crt.flip_rechtecke(list(streifen(*(was[:4] + (3 * was[5],)))),
                               skip_vsync=True)
        else:
            crt.flip()

    # -- Aus der Schleife --------------------------------------------------------
    def rest(self):
        """Sekunden bis zum naechsten Bild. None: nichts unterwegs."""
        if self.lauf is None:
            return None
        return min(max(0.0, self.naechstes - self.uhr()), TAKT)

    def weiter(self):
        """-> das Feld (x0, y0, x1, y1), in dem sich etwas bewegt hat"""
        t = self.uhr()
        if self.lauf is None or 0 < self.naechstes - t <= TAKT:
            return None
        feld, teil = self.lauf.feld, (t - self.seit) / DAUER
        if 0 <= teil < 1:
            self.lauf.bild(weg(teil))
            self.naechstes = max(self.naechstes + TAKT, t)
        else:
            self.fertig()
        return feld

    def fertig(self):
        """Sofort ans Ziel, danach steht alles wie ohne Gleiten"""
        lauf, self.lauf = self.lauf, None
        if lauf is not None:
            lauf.ende()
