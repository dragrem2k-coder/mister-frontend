#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sysart_geraet.py - ein neues Geraet aus EINEM freigestellten Bild (Build 496)
=============================================================================
Laeuft auf dem PC, NICHT auf dem MiSTer. Benoetigt Pillow.

Die Vorlage ist ein PNG mit durchsichtigem Hintergrund. Daraus entstehen
beide Kategoriebilder:

  frontend/sysart_foto/<NAME>.art   das Foto, 420x320, fuer Kachelwand,
                                    Dashboard und Karussell
  frontend/sysart/<NAME>.art        das runde Abzeichen, 320x420, fuer die
                                    uebrigen Ansichten: beiger Kreis, das
                                    Geraet in Pixeln mit dunkler Kontur,
                                    darunter der Name auf einem Schild

Aufruf:
    python3 PC-Tools/sysart_geraet.py ds.png NDS "NINTENDO DS" \\
        --ziel frontend --vorschau /tmp/nds.png
"""
import argparse
import os
import random
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
except ImportError:
    sys.exit("Pillow fehlt:  pip install Pillow")

import sysart_foto_convert as F                          # noqa: E402
import sysart_eigene_abzeichen as E                      # noqa: E402
import sysart_karten as K                                # noqa: E402

GRUND, KONTUR = (222, 196, 142), (16, 12, 10)
TREPPE = 3              # Stufen von Kreis und Schild
PUNKT = 2               # so gross wird ein Bildpunkt des Geraets
KREIS = (43, 14, 234)   # links, oben, Durchmesser
# Die Buchstaben, die dem Schild von "Hybrid & Ports" noch fehlen
SCHRIFT = dict(E.SCHRIFT_5x8)
SCHRIFT.update({
    "N": "110011 111011 111011 111111 110111 110111 110011 110011",
    "E": "11111 11000 11000 11110 11110 11000 11000 11111",
})


def freigestellt(pfad):
    """Die Vorlage ohne Rand. Die aeusserste Punktreihe faellt weg: Dort
    steht oft noch ein Rest des frueheren Hintergrunds."""
    bild = Image.open(pfad).convert("RGBA")
    if bild.getchannel("A").getextrema()[0] > 0:
        sys.exit("Die Vorlage hat keinen durchsichtigen Hintergrund. Dafuer "
                 "gibt es sysart_foto_convert.py.")
    a = bild.getchannel("A").filter(ImageFilter.MinFilter(3))
    a = a.filter(ImageFilter.MedianFilter(5)).filter(
        ImageFilter.GaussianBlur(0.7))
    bild.putalpha(a)
    return F.zuschneiden(bild)


def foto(bild):
    return F.einpassen(bild).convert("RGB")


def _stufen(groesse, malen):
    """Eine Maske mit Treppenkante: klein gezeichnet, hart vergroessert."""
    klein = Image.new("L", (groesse[0] // TREPPE, groesse[1] // TREPPE), 0)
    malen(ImageDraw.Draw(klein), klein.size)
    return klein.resize(groesse, Image.NEAREST)


def _papier(groesse):
    """Der beige Grund mit etwas Korn, bei jedem Lauf derselbe."""
    zufall = random.Random(496)
    klein = Image.new("RGB", (groesse[0] // 6 + 1, groesse[1] // 6 + 1))
    klein.putdata([tuple(c + d for c in GRUND) for d in
                   (zufall.randint(-5, 5)
                    for _ in range(klein.width * klein.height))])
    return klein.resize(groesse, Image.BICUBIC)


def pixel(bild, breite, hoehe):
    """Das Geraet in groben Punkten, mit wenigen Farben und Kontur."""
    f = min(breite / float(bild.width), hoehe / float(bild.height)) / PUNKT
    b, h = int(bild.width * f), int(bild.height * f)
    klein = bild.resize((b, h), Image.LANCZOS)
    rgb = ImageEnhance.Contrast(klein.convert("RGB")).enhance(1.25)
    rgb = rgb.filter(ImageFilter.UnsharpMask(1, 120, 0))
    rgb = rgb.quantize(28, dither=Image.Dither.NONE).convert("RGB")
    innen = Image.new("L", (b + 4, h + 4), 0)
    innen.paste(klein.getchannel("A").point(lambda v: 255 if v > 127 else 0),
                (2, 2))
    aussen = innen.filter(ImageFilter.MaxFilter(3))
    # zweite Reihe nur in den vier Richtungen, sonst werden die Ecken eckig
    dick = aussen.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        schub = Image.new("L", aussen.size, 0)
        schub.paste(aussen, (dx, dy))
        dick.paste(255, (0, 0), schub)
    raus = Image.new("RGBA", innen.size, (0, 0, 0, 0))
    raus.paste(KONTUR + (255,), (0, 0), dick)
    farbe = Image.new("RGB", innen.size)
    farbe.paste(rgb, (2, 2))
    raus.paste(farbe, (0, 0), innen)
    return raus.resize((raus.width * PUNKT, raus.height * PUNKT),
                       Image.NEAREST)


def _breite(text, punkt):
    return punkt * (sum(3 if z == " " else len(SCHRIFT[z].split()[0]) + 1
                        for z in text) - 1)


def abzeichen(bild, text):
    kachel = Image.new("RGB", (K.KACHEL_B, K.KACHEL_H), K.C_PANEL)
    links, oben, d = KREIS
    kachel.paste(_papier((d, d)), (links, oben), _stufen(
        (d, d), lambda z, g: z.ellipse((0, 0, g[0] - 1, g[1] - 1), fill=255)))
    punkt = 3
    # Das Schild, darunter, mit Luft links und rechts
    sb = (_breite(text, punkt) + 30) // TREPPE * TREPPE
    sh, sy = 39, oben + d - 12
    kachel.paste(_papier((sb, sh)), ((K.KACHEL_B - sb) // 2, sy), _stufen(
        (sb, sh), lambda z, g: z.rounded_rectangle(
            (0, 0, g[0] - 1, g[1] - 1), 2, fill=255)))
    g = pixel(bild, 186, 176)
    kachel.paste(g, ((K.KACHEL_B - g.width) // 2,
                     oben + (d - 12 - g.height) // 2 + 6), g)
    z = ImageDraw.Draw(kachel)
    x, y = (K.KACHEL_B - _breite(text, punkt)) // 2, sy + (sh - 8 * punkt) // 2
    for zeichen in text:
        if zeichen == " ":
            x += 3 * punkt
            continue
        muster = SCHRIFT[zeichen].split()
        for j, zeile in enumerate(muster):
            for i, an in enumerate(zeile):
                if an == "1":
                    z.rectangle((x + i * punkt, y + j * punkt,
                                 x + (i + 1) * punkt - 1,
                                 y + (j + 1) * punkt - 1), fill=KONTUR)
        x += (len(muster[0]) + 1) * punkt
    return kachel


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Foto und Abzeichen fuer ein neues Geraet")
    p.add_argument("bild")
    p.add_argument("name", help="Systemschluessel, z. B. NDS")
    p.add_argument("text", help="Aufschrift in Grossbuchstaben")
    p.add_argument("--ziel", default="frontend")
    p.add_argument("--vorschau", default=None)
    a = p.parse_args(argv)
    vorlage = freigestellt(a.bild)
    beide = (("sysart_foto", foto(vorlage)),
             ("sysart", abzeichen(vorlage, a.text)))
    for ordner, kachel in beide:
        pfad = os.path.join(a.ziel, ordner, a.name + ".art")
        print("%s  %dx%d  %.1f KB" % (pfad, kachel.width, kachel.height,
                                      K.schreiben(kachel, pfad) / 1024.0))
    if a.vorschau:
        bogen = Image.new("RGB", (F.KACHEL_B + K.KACHEL_B, K.KACHEL_H),
                          K.C_PANEL)
        bogen.paste(beide[0][1], (0, 0))
        bogen.paste(beide[1][1], (F.KACHEL_B, 0))
        bogen.save(a.vorschau)


if __name__ == "__main__":
    main()
