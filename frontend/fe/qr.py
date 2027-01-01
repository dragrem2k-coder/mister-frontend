#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ein QR-Code fuer kurze Texte (Build 490), nur Standardbibliothek.

Gebraucht wird er fuer die Adresse der Handy-Seite. Deshalb nur das
Noetigste der Norm (ISO/IEC 18004): Bytes, Fehlerstufe L, Groessen 1 bis 5
(bis 106 Zeichen) - dort gibt es genau einen Datenblock.

    matrix("http://192.168.178.20:8090/handy") -> Zeilen aus True (dunkel)
"""
# Groesse -> (Datenbytes, Pruefbytes) bei Stufe L
GROESSEN = {1: (19, 7), 2: (34, 10), 3: (55, 15), 4: (80, 20), 5: (108, 26)}

_EXP, _LOG = [0] * 512, [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i], _LOG[_x] = _x, _i
    _x = (_x << 1) ^ (0x11D if _x & 0x80 else 0)
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _mal(a, b):
    return _EXP[_LOG[a] + _LOG[b]] if a and b else 0


def pruefbytes(daten, n):
    """Reed-Solomon ueber GF(256)."""
    gen = [1]
    for i in range(n):
        neu = gen + [0]
        for j, g in enumerate(gen):
            neu[j + 1] ^= _mal(g, _EXP[i])
        gen = neu
    rest = list(daten) + [0] * n
    for i in range(len(daten)):
        f = rest[i]
        if f:
            for j, g in enumerate(gen):
                rest[i + j] ^= _mal(g, f)
    return rest[len(daten):]


def _woerter(roh, version):
    platz, n = GROESSEN[version]
    bits = "0100" + format(len(roh), "08b") + "".join(
        format(b, "08b") for b in roh)
    bits += "0" * min(4, platz * 8 - len(bits))
    bits += "0" * (-len(bits) % 8)
    daten = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    fuell = (0xEC, 0x11)
    start = len(daten)
    while len(daten) < platz:
        daten.append(fuell[(len(daten) - start) % 2])
    return daten + pruefbytes(daten, n)


MASKEN = (
    lambda z, s: (z + s) % 2 == 0,
    lambda z, s: z % 2 == 0,
    lambda z, s: s % 3 == 0,
    lambda z, s: (z + s) % 3 == 0,
    lambda z, s: (z // 2 + s // 3) % 2 == 0,
    lambda z, s: z * s % 2 + z * s % 3 == 0,
    lambda z, s: (z * s % 2 + z * s % 3) % 2 == 0,
    lambda z, s: ((z + s) % 2 + z * s % 3) % 2 == 0)


def formatbits(maske):
    """Die 15 Bits aus Fehlerstufe L (01) und Maske, als Zahl."""
    wert = (0b01 << 3 | maske) << 10
    rest = wert
    for i in range(4, -1, -1):
        if rest >> (i + 10) & 1:
            rest ^= 0b10100110111 << i
    return (wert | rest) ^ 0b101010000010010


def _geruest(version):
    """(Feld, belegt): Suchmuster, Takt, Ausrichtung; Formatplaetze frei
    gehalten."""
    n = 17 + 4 * version
    feld = [[False] * n for _ in range(n)]
    belegt = [[False] * n for _ in range(n)]

    def setzen(z, s, an):
        if 0 <= z < n and 0 <= s < n:
            feld[z][s], belegt[z][s] = an, True

    for oz, os_ in ((0, 0), (0, n - 7), (n - 7, 0)):
        for z in range(-1, 8):
            for s in range(-1, 8):
                ring = max(abs(z - 3), abs(s - 3))
                setzen(oz + z, os_ + s, ring in (0, 1, 3))
    for i in range(8, n - 8):
        setzen(6, i, i % 2 == 0)
        setzen(i, 6, i % 2 == 0)
    if version > 1:
        m = n - 7
        for z in range(-2, 3):
            for s in range(-2, 3):
                setzen(m + z, m + s, max(abs(z), abs(s)) != 1)
    for i in range(9):
        for z, s in ((8, i), (i, 8)):
            if not belegt[z][s]:
                setzen(z, s, False)
    for i in range(8):
        setzen(8, n - 1 - i, False)
        setzen(n - 1 - i, 8, False)
    setzen(n - 8, 8, True)
    return feld, belegt


def _format_setzen(feld, maske):
    n, f = len(feld), formatbits(maske)
    bit = [bool(f >> i & 1) for i in range(15)]       # bit[0] ist das letzte
    for i in range(6):
        feld[i][8] = bit[i]
        feld[8][i] = bit[14 - i]
    feld[7][8], feld[8][8], feld[8][7] = bit[6], bit[7], bit[8]
    for i in range(8):
        feld[8][n - 1 - i] = bit[i]
    for i in range(7):
        feld[n - 1 - i][8] = bit[14 - i]


def _strafe(feld):
    """Wie unruhig ist das Bild? Die vier Regeln der Norm."""
    n, punkte = len(feld), 0
    spalten = [list(x) for x in zip(*feld)]
    muster = ([True, False, True, True, True, False, True] + [False] * 4,
              [False] * 4 + [True, False, True, True, True, False, True])
    for linien in (feld, spalten):
        for z in linien:
            lauf = 1
            for i in range(1, n + 1):
                if i < n and z[i] == z[i - 1]:
                    lauf += 1
                    continue
                if lauf >= 5:
                    punkte += lauf - 2
                lauf = 1
            for i in range(n - 10):
                if z[i:i + 11] in muster:
                    punkte += 40
    for z in range(n - 1):
        for s in range(n - 1):
            if feld[z][s] == feld[z][s + 1] == feld[z + 1][s] \
                    == feld[z + 1][s + 1]:
                punkte += 3
    dunkel = sum(map(sum, feld)) * 100 // (n * n)
    return punkte + abs(dunkel - 50) // 5 * 10


def matrix(text):
    """Die Zeilen des Codes, True ist dunkel. ValueError, wenn der Text zu
    lang ist. Der weisse Rand (4 Felder) ist nicht dabei."""
    roh = text.encode("utf-8")
    for version in sorted(GROESSEN):
        if len(roh) + 2 <= GROESSEN[version][0]:
            break
    else:
        raise ValueError("zu lang fuer einen QR-Code")
    bits = "".join(format(w, "08b") for w in _woerter(roh, version))
    geruest, belegt = _geruest(version)
    n = len(geruest)
    weg = []                              # die Plaetze der Daten, der Reihe nach
    spalte, hoch = n - 1, True
    while spalte > 0:
        if spalte == 6:                   # dort laeuft der Takt
            spalte -= 1
        for z in (range(n - 1, -1, -1) if hoch else range(n)):
            for s in (spalte, spalte - 1):
                if not belegt[z][s]:
                    weg.append((z, s))
        spalte -= 2
        hoch = not hoch
    beste = None
    for nr, maske in enumerate(MASKEN):
        feld = [list(z) for z in geruest]
        for i, (z, s) in enumerate(weg):
            an = i < len(bits) and bits[i] == "1"
            feld[z][s] = an != maske(z, s)
        _format_setzen(feld, nr)
        wert = _strafe(feld)
        if beste is None or wert < beste[0]:
            beste = (wert, feld)
    return beste[1]
