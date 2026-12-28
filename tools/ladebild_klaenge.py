#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Klaenge der Ladebildschirme erzeugen (Build 383).

Das ist die QUELLE der Dateien frontend/sfx_source/lade_*.wav - alles
selbst berechnet, keine Aufnahme, kein Originalklang einer Konsole oder
eines Spiels. Wer einen Klang aendern will, aendert ihn hier und laesst
das Werkzeug neu laufen; die WAVs gehoeren mit ins Repo, denn auf dem
MiSTer gibt es kein numpy.

Am MiSTer schreibt fe/audio.py daraus beim Start (und nach jeder
Lautstaerke-Aenderung) die abspielbereiten Dateien nach
/media/fat/frontend/sfx/ - mit der eingestellten Lautstaerke, denn aplay
hat keinen Lautstaerke-Schalter.

Die Klaenge:
  c64      Ladermusik im SID-Stil: Arpeggio im 50-Hz-Takt, Bass,
           Schlagzeug aus Rauschen, leises Bandrauschen (eigene Folge
           Am-F-C-G)
  amiga    Diskettenlaufwerk: Einschieben, Klack, Motor, schnelles
           Suchen ("Brrrt"), dann Spur fuer Spur
  band     Kassette: Vorton, dann Datenkreischen (Amstrad CPC)
  modul    Modul rein, zwei Klacks, Einschalt-Plopp
  cd       CD dreht hoch, der Laser sucht
  gameboy  eigener Pling: schmaler Puls, Quinte aufwaerts
  arcade   Muenze: Aufschlag, springt nach, rollt durch den Pruefer,
           Zaehlwerk, kurze Credit-Fanfare
  dos      Tasten, Festplatte, Akkord einer FM-Karte (Build 472)
  mega     FM-Fanfare: Pauke, Blechschlag, Auftakt, Schlussakkord

Ausfuehren (am PC, mit numpy):
    python3 tools/ladebild_klaenge.py
"""
import io
import os
import sys
import wave

import numpy as np

SR = 22050
DAUER = 1.7
ZIEL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(
    __file__))), "frontend", "sfx_source")


def t(sek):
    return np.arange(int(SR * sek)) / SR


def huelle(n, an=0.005, ab=0.05):
    e = np.ones(n)
    a = max(1, int(an * SR))
    b = max(1, int(ab * SR))
    e[:a] = np.linspace(0, 1, a)
    e[-b:] = np.linspace(1, 0, b)
    return e


def tiefpass(x, k=6):
    return np.convolve(x, np.ones(k) / k, mode="same")


def note(n):
    return 440.0 * 2 ** ((n - 69) / 12.0)


def puls(fr, dauer, duty=0.5, pwm=0.0):
    tt = t(dauer)
    ph = (np.cumsum(np.full(len(tt), fr)) / SR) % 1
    d = duty + pwm * np.sin(2 * np.pi * 0.9 * tt)
    return np.where(ph < d, 1.0, -1.0)


def mix(n, *teile):
    x = np.zeros(n)
    for start, s in teile:
        p = int(start * SR)
        if p >= n:
            continue
        s = s[:n - p]
        x[p:p + len(s)] += s
    return x


def klick(rnd, dauer=0.03, f0=180, laut=.8):
    tt = t(dauer)
    return laut * np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 140) + \
        laut * .5 * rnd.normal(0, 1, len(tt)) * np.exp(-tt * 400)


def tick(rnd, laut=1.0, hell=2600):
    """Ein Schritt des Lesekopfs: harter Klick mit Gehaeuseresonanz."""
    tt = t(0.035)
    rausch = rnd.normal(0, 1, len(tt))
    bp = rausch - tiefpass(rausch, 3)
    return laut * (0.6 * bp * np.exp(-tt * 600)
                   + 0.5 * np.sin(2 * np.pi * hell * tt) * np.exp(-tt * 260)
                   + 0.45 * np.sin(2 * np.pi * 900 * tt) * np.exp(-tt * 120)
                   + 0.35 * np.sin(2 * np.pi * 160 * tt) * np.exp(-tt * 70))


# ---------------------------------------------------------------------
def c64():
    rnd = np.random.default_rng(11)
    schritt = 0.1
    akk = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    n = int(SR * DAUER)
    x = np.zeros(n)
    for s in range(16):
        a = akk[s // 4]
        st = s * schritt
        for k in range(5):
            seg = puls(note(a[k % 3] + 12), 0.02, 0.5, 0.3) * 0.16
            x += mix(n, (st + k * 0.02, seg))
        b = a[0] - 24 + (12 if s % 2 else 0)
        seg = puls(note(b), schritt * 0.9, 0.25) * 0.22
        x += mix(n, (st, seg * huelle(len(seg), .002, .02)))
        tt = t(0.09)
        if s % 4 == 0:
            kick = 0.6 * np.sin(2 * np.pi * (50 + 120 * np.exp(-tt * 40))
                                * tt) * np.exp(-tt * 30)
            x += mix(n, (st, kick))
        elif s % 4 == 2:
            x += mix(n, (st, rnd.normal(0, .35, len(tt)) * np.exp(-tt * 28)))
        else:
            hh = np.diff(rnd.normal(0, .25, len(tt) + 1)) * np.exp(-tt * 90)
            x += mix(n, (st, hh))
    for k in range(5):
        x += mix(n, (1.6 + k * .02, puls(note(69 + [0, 3, 7][k % 3]),
                                          .02, .5) * .12))
    x += tiefpass(rnd.normal(0, .02, n), 4)
    return x * huelle(n, .005, .08)


def amiga():
    rnd = np.random.default_rng(12)
    n = int(SR * DAUER)
    teile = []
    rutsch = tiefpass(rnd.normal(0, .12, int(SR * .18)), 12)
    teile.append((0.0, rutsch * np.linspace(.2, 1, len(rutsch))))
    tt = t(.12)
    teile.append((0.18, 0.9 * np.sin(2 * np.pi * 140 * tt)
                  * np.exp(-tt * 45)))
    teile.append((0.18, tick(rnd, 1.0, 1800)))
    tm = t(1.4)
    motor = (0.06 * np.sin(2 * np.pi * 300 * tm)
             + 0.05 * tiefpass(rnd.normal(0, 1, len(tm)), 30))
    teile.append((0.3, motor * np.clip(tm / .15, 0, 1)))
    for k in range(14):
        teile.append((0.42 + k * 0.006, tick(rnd, .55, 2400)))
    zeit = 0.62
    for k in range(9):
        teile.append((zeit, tick(rnd, .9, 2600 + 80 * (k % 3))))
        if k % 3 == 2:
            teile.append((zeit + .035, tick(rnd, .7, 2500)))
        zeit += 0.11
    return mix(n, *teile) * huelle(n, .002, .08)


def band():
    rnd = np.random.default_rng(13)
    pilot = .3 * np.sign(np.sin(2 * np.pi * 807 * t(.6)))
    out = []
    while len(out) < SR * (DAUER - .6):
        p = int(SR / (2000 if rnd.random() < .5 else 4000))
        out += [.3] * (p // 2) + [-.3] * (p - p // 2)
    x = np.concatenate([pilot, np.array(out[:int(SR * (DAUER - .6))])])
    return tiefpass(x, 3) * huelle(len(x), .01, .08)


def modul():
    rnd = np.random.default_rng(14)
    n = int(SR * DAUER)
    x = np.zeros(n)
    r = tiefpass(rnd.normal(0, .2, int(SR * .5)), 30)
    x[:len(r)] += r * np.linspace(.2, 1, len(r))
    for p0, f0 in ((.55, 150), (.62, 110)):
        k = klick(rnd, .08, f0, 1.0)
        p = int(SR * p0)
        x[p:p + len(k)] += k
    tt = t(.5)
    plop = .6 * np.sin(2 * np.pi * (60 + 40 * np.exp(-tt * 20)) * tt) * \
        np.exp(-tt * 9)
    p = int(SR * .95)
    x[p:p + len(plop)] += plop[:n - p]
    return x * huelle(n, .01, .1)


def cd():
    rnd = np.random.default_rng(15)
    tt = t(DAUER)
    fr = 80 + 520 * (tt / DAUER) ** 1.5
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = .18 * np.sin(ph) + .06 * np.sin(2 * ph)
    x += tiefpass(rnd.normal(0, .08, len(tt)), 8) * (tt / DAUER)
    for j in range(7):
        p = int(SR * (.3 + j * .17))
        k = klick(rnd, .012, 1500, .25)
        x[p:p + len(k)] += k[:len(x) - p]
    return x * huelle(len(x), .05, .15)


def gameboy():
    n = int(SR * DAUER)
    a = puls(note(86), .07, .125) * .25
    b = puls(note(93), .9, .125) * .25 * np.exp(-t(.9) * 4.5)
    return mix(n, (.55, a * huelle(len(a), .002, .01)),
               (.62, b * huelle(len(b), .002, .05)))


def arcade():
    rnd = np.random.default_rng(17)

    def muenze(laut=1.0, grund=2350):
        tt = t(.4)
        s = sum(a * np.sin(2 * np.pi * grund * r * tt) * np.exp(-tt * d)
                for r, a, d in ((1, .5, 14), (2.32, .35, 18), (3.87, .25, 24),
                                (5.41, .18, 30), (6.95, .1, 38)))
        return laut * (s + rnd.normal(0, .5, len(tt)) * np.exp(-tt * 700))

    n = int(SR * DAUER)
    teile = [(.30, muenze(1.0)), (.42, muenze(.55, 2380)),
             (.49, muenze(.3, 2410)), (.53, muenze(.15, 2400))]
    for k in range(10):
        teile.append((.58 + k * .018, tick(rnd, .18, 3200)))
    teile.append((.78, tick(rnd, .9, 700)))
    for k, nn in enumerate((72, 76, 79, 84, 88)):
        s = puls(note(nn), .055, .5) * .2
        teile.append((.9 + k * .055, s * huelle(len(s), .002, .01)))
    teile.append((1.18, puls(note(91), .3, .5) * .2 * np.exp(-t(.3) * 6)))
    return mix(n, *teile) * huelle(n, .002, .05)


def mega():
    rnd = np.random.default_rng(18)

    def fm(fr, dauer, index=3.0, abkl=2.0, vib=0.0):
        tt = t(dauer)
        ix = index * (1 - np.exp(-tt * 60)) * np.exp(-tt * abkl * .3) + .8
        v = 1 + vib * np.sin(2 * np.pi * 5.5 * tt) * np.clip(tt / .2, 0, 1)
        ph = 2 * np.pi * np.cumsum(np.full(len(tt), fr) * v) / SR
        return np.sin(ph + ix * np.sin(ph)) * np.exp(-tt * abkl * .4)

    n = int(SR * DAUER)
    tt = t(.6)
    teile = [(0, .9 * np.sin(2 * np.pi * (45 + 60 * np.exp(-tt * 18)) * tt)
              * np.exp(-tt * 6)),
             (0, rnd.normal(0, .4, int(SR * .08)) * np.exp(-t(.08) * 40))]
    for nn in (62, 66, 69, 74):
        teile.append((0, fm(note(nn), .22, 3.5, 6) * .22))
    for k, nn in enumerate((69, 71, 73)):
        teile.append((.26 + k * .08, fm(note(nn), .09, 3, 8) * .22))
    for nn in (74, 78, 81, 86):
        teile.append((.5, fm(note(nn), 1.2, 3.2, 1.2, vib=.006) * .2))
    x = mix(n, *teile)
    for v, a in ((.09, .3), (.19, .15)):
        k = int(SR * v)
        x[k:] += a * x[:-k]
    return x * huelle(n, .002, .25)


def dos():
    """Build 472: Tasten, Festplatte, dann ein Akkord der Soundkarte. Ohne
    numpy gerechnet, mit eigenem Zufall: ueberall dasselbe Ergebnis."""
    import math
    n = int(SR * DAUER)
    x, z = [0.0] * n, [4711]

    def zufall():
        z[0] = z[0] * 16807 % 2147483647
        return z[0] / 1073741823.5 - 1.0

    def dazu(ab, dauer, f):
        a = int(ab * SR)
        for i in range(min(int(dauer * SR), n - a)):
            x[a + i] += f(i / SR)
    for k in range(9):                              # tippen
        dazu(.05 + k * .031, .02, lambda s: .5 * zufall()
             * math.exp(-s * 420) + .3 * math.sin(s * 5600)
             * math.exp(-s * 260))
    dazu(.35, .05, lambda s: .7 * zufall() * math.exp(-s * 160)
         + .5 * math.sin(s * 1500) * math.exp(-s * 90))
    zeit = .42
    while zeit < .86:                               # der Schreiblesekopf
        dazu(zeit, .012, lambda s: .32 * zufall() * math.exp(-s * 380))
        zeit += .018 + .02 * abs(zufall())
    dazu(.38, .55, lambda s: .02 * math.sin(s * 2 * math.pi * 120))
    for k, nn in enumerate((57, 64, 69, 73, 76, 81)):
        fr = 440.0 * 2 ** ((nn - 69) / 12.0) * 2 * math.pi
        dazu(.89 + k * .045, .62, lambda s, w=fr: .2 * math.sin(
            w * s + 2.2 * math.exp(-s * 5) * math.sin(2 * w * s))
            * math.exp(-s * 3.4) * min(1.0, s * 400))
    ende = int(SR * .08)
    for i in range(ende):
        x[n - 1 - i] *= i / ende
    return x


KLAENGE = {"dos": dos, "c64": c64, "amiga": amiga, "band": band, "modul": modul,
           "cd": cd, "gameboy": gameboy, "arcade": arcade, "mega": mega}


def wav_bytes(x):
    x = np.asarray(x, dtype=float)
    x = x / max(1e-9, float(np.max(np.abs(x)))) * 0.8
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).round().astype("<i2").tobytes())
    return b.getvalue()


def main(ziel=ZIEL):
    os.makedirs(ziel, exist_ok=True)
    for name, fn in KLAENGE.items():
        p = os.path.join(ziel, "lade_%s.wav" % name)
        with open(p, "wb") as f:
            f.write(wav_bytes(fn()))
        print("geschrieben: %s (%d KB)" % (p, os.path.getsize(p) // 1024))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ZIEL)
