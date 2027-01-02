#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Gleich grosse Kacheln fuer die Hauptseite (Build 499, laeuft am PC).

Die Abzeichen in frontend/sysart/ sind mal ein Kreis, mal ein Oval, und ihr
Beige ist nicht dasselbe. Dieses Skript setzt jedes auf eine quadratische
Flaeche im immer gleichen Ton. Den runden Rand der Kachel und die Umrandung
malt Dragend selbst, das Bild darunter darf deshalb bis in die Ecken gehen.

Dazu entsteht umrisse.bin: wo in den Geraetefotos (sysart_foto/) wirklich das
Geraet ist. Damit steht es auf durchsichtigem Grund ohne Kasten. Die Datei
haelt je Foto die Zeilen 0 bis hoehe-1 mit ihren Laeufen fest.

Aufruf:  python PC-Tools/sysart_quadrat.py [--uebersicht bild.png]

Die Originale bleiben, wie sie sind. In groessen.json steht, wie gross sie
waren: Hat jemand am MiSTer ein eigenes Abzeichen liegen, hat das eine andere
Groesse, und Dragend nimmt weiter seins.
"""
import json
import multiprocessing
import os
import struct
import subprocess
import sys
import zlib

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HIER = os.path.dirname(os.path.abspath(__file__))
FE = os.path.join(os.path.dirname(HIER), "frontend")
ZIEL = os.path.join(FE, "sysart", "eckig")
GRUND = (28, 32, 44)
BEIGE = (224, 200, 150)
KANTE = 320
FLICKEN = {"GBC": (190, 214, 276, 247)}
OVAL = {"ARCADE", "COLLECTIONS", "COMPUTER", "CONTINUE", "NEOGEO", "RA_HUNTER",
        "RECENT", "SMW_HACKS", "SNES_ALTTP_TRACKER", "SYSTEM", "TGFX16",
        "ZUFALLSZOCK"}
SCHWELLE = 24
FOTO_SCHWELLE = 16


def art(pfad):
    d = open(pfad, "rb").read()
    b, h = struct.unpack("<HH", d[4:8])
    bl, g, r, _ = Image.frombytes("RGBA", (b, h),
                                  zlib.decompress(d[8:])).split()
    return Image.merge("RGB", (r, g, bl))


def schreiben(pfad, im):
    r, g, b = im.convert("RGB").split()
    roh = Image.merge("RGBA", (b, g, r, Image.new("L", im.size))).tobytes()
    with open(pfad, "wb") as f:
        f.write(b"ART1" + struct.pack("<HH", *im.size)
                + zlib.compress(roh, 9))


def motiv(im, schwelle):
    """Maske: weiss, wo nicht der Grund ist, der am Bildrand beginnt."""
    b, h = im.size
    k = Image.new("RGB", (b + 4, h + 4), GRUND)
    k.paste(im, (2, 2))
    ImageDraw.floodfill(k, (0, 0), (255, 0, 255), thresh=schwelle)
    r, g, bl = k.split()
    weg = ImageChops.multiply(
        ImageChops.multiply(r.point(lambda v: 255 * (v == 255)),
                            g.point(lambda v: 255 * (v == 0))),
        bl.point(lambda v: 255 * (v == 255)))
    return ImageChops.invert(weg).crop((2, 2, b + 2, h + 2))


def heller_grund(im):
    """Der haeufigste Beigeton des Abzeichens."""
    klein = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    roh, zahl = klein.tobytes(), {}
    for p in zip(roh[::3], roh[1::3], roh[2::3]):
        if p[0] > 150 and p[0] > p[2] + 30 and p[0] - p[1] < 60 \
                and p[1] > p[2]:
            q = tuple(v // 8 * 8 + 4 for v in p)
            zahl[q] = zahl.get(q, 0) + 1
    return max(zahl, key=zahl.get)


def abstand(im, ton):
    """Wie weit jeder Punkt von einem Ton weg ist (groesster Kanal)."""
    a, b, c = ImageChops.difference(
        im, Image.new("RGB", im.size, ton)).split()
    return ImageChops.lighter(ImageChops.lighter(a, b), c)


def zwischen(maske):
    """Je Zeile alles vom ersten bis zum letzten hellen Punkt."""
    b, h = maske.size
    roh, raus = maske.tobytes(), bytearray(b * h)
    for y in range(h):
        z = roh[y * b:(y + 1) * b]
        a, e = z.find(b"\xff"), z.rfind(b"\xff")
        if a >= 0:
            raus[y * b + a:y * b + e + 1] = b"\xff" * (e + 1 - a)
    return Image.frombytes("L", (b, h), bytes(raus))


def breite(maske, ab):
    """Nur Stuecke, die in ihrer Zeile mindestens so breit sind."""
    b, h = maske.size
    roh, raus = maske.tobytes(), bytearray(b * h)
    for y in range(h):
        z = roh[y * b:(y + 1) * b] + b"\x00"
        x = z.find(b"\xff")
        while x >= 0:
            e = z.find(b"\x00", x)
            if e - x >= ab:
                raus[y * b + x:y * b + e] = b"\xff" * (e - x)
            x = z.find(b"\xff", e)
    return Image.frombytes("L", (b, h), bytes(raus))


def huelle(maske):
    """Die konvexe Huelle."""
    b, h = maske.size
    roh, links, rechts = maske.tobytes(), [], []
    for y in range(h):
        z = roh[y * b:(y + 1) * b]
        a, e = z.find(b"\xff"), z.rfind(b"\xff")
        if a < 0:
            continue
        for kette, x, vz in ((links, a, 1), (rechts, e, -1)):
            while len(kette) > 1 and vz * (
                    (kette[-1][0] - kette[-2][0]) * (y - kette[-2][1])
                    - (x - kette[-2][0]) * (kette[-1][1] - kette[-2][1])) >= 0:
                kette.pop()
            kette.append((x, y))
    raus = Image.new("L", maske.size)
    ImageDraw.Draw(raus).polygon(links + rechts[::-1], fill=255)
    return raus


def quadrat(im, name):
    hell = heller_grund(im)
    teil = None
    if name in FLICKEN:
        # Buchstaben, die neben dem Schild auf dem Grund stehen: erst weg,
        # am Ende etwas dunkler wieder drauf
        flick = FLICKEN[name]
        teil = im.crop(flick)
        im.paste(hell, flick)
    weit = abstand(im, hell)
    # Die Flaeche reicht so weit wie ihr Beige, was darin liegt, gehoert dazu
    beige = weit.point(lambda v: 255 * (v < 34)).filter(
        ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    zeilen = zwischen(beige)
    # In den Ovalen ohne Schild laeuft die Schrift bis an den Rand
    m = huelle(zeilen) if name in OVAL else zeilen
    # Was darueber hinausragt (ein Geraet, eine Sprechblase), gehoert auch
    # dazu, die duennen dunklen Raender mancher Kreise nicht
    alles = motiv(im, SCHWELLE)
    mehr = ImageChops.darker(alles, ImageChops.invert(m)).filter(
        ImageFilter.MinFilter(11)).filter(ImageFilter.MaxFilter(17))
    m = ImageChops.lighter(m, ImageChops.darker(mehr, alles))
    # Zeilen, in denen ein dunkles Geraet das Beige ganz verdeckt. Schmale
    # Stuecke sind die Kerbe zwischen Kreis und Schild, die bleibt draussen
    zu = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
    m = ImageChops.lighter(m, breite(ImageChops.subtract(zu, m), 16))
    im = Image.composite(
        Image.merge("RGB", [k.point(lambda v, d=z - h: max(0, min(255, v + d)))
                            for k, h, z in zip(im.split(), hell, BEIGE)]),
        im, weit.point(lambda v: max(0, min(255, (70 - v) * 6))))
    im.paste(BEIGE, (0, 0) + im.size, weit.point(lambda v: 255 * (v < 30)))
    if teil is not None:
        im.paste(teil.point(lambda v: v * 3 // 4), flick,
                 ImageChops.darker(abstand(teil, GRUND), abstand(
                     teil, hell)).point(
                         lambda v: min(255, max(0, v - 36) * 6)))
    kasten = m.getbbox()
    im, m = im.crop(kasten), m.crop(kasten)
    luft = 12
    gr = Image.new("L", (im.width + 2 * luft, im.height + 2 * luft))
    gr.paste(m, (luft, luft))
    gr = gr.filter(ImageFilter.MinFilter(5)).filter(
        ImageFilter.GaussianBlur(1))
    m = gr.crop((luft, luft, luft + im.width, luft + im.height))
    s = Image.new("RGB", (KANTE, KANTE), BEIGE)
    hoch = im.height > im.width * 1.1
    f = KANTE * .94 / im.height if hoch else KANTE * .86 / max(im.size)
    b, h = int(im.width * f), int(im.height * f)
    s.paste(im.resize((b, h), Image.LANCZOS),
            ((KANTE - b) // 2, (KANTE - h) // 2),
            m.resize((b, h), Image.LANCZOS))
    # Flaches Beige bleibt flach, das haelt die Dateien klein
    return s.quantize(96, method=Image.MEDIANCUT,
                      dither=Image.NONE).convert("RGB")


def laeufe(im):
    """Je Zeile die Stuecke (von, bis), in denen das Geraet ist."""
    m = motiv(im, FOTO_SCHWELLE).filter(ImageFilter.MinFilter(3))
    b, h = m.size
    roh, raus = m.tobytes(), []
    for y in range(h):
        zeile, x, z = roh[y * b:(y + 1) * b], 0, []
        while x < b:
            a = zeile.find(b"\xff", x)
            if a < 0:
                break
            e = zeile.find(b"\x00", a)
            e = b if e < 0 else e
            # winzige Luecken und Kruemel sieht niemand
            if z and a - z[-1][1] < 3:
                z[-1][1] = e
            elif e - a > 1:
                z.append([a, e])
            x = e
        raus.append(z)
    return b, h, raus


def frueher(datei):
    """Wie gross dieses Abzeichen in jedem frueheren Build war. Die Installer
    lassen vorhandene liegen, auf vielen Karten ist also noch ein altes."""
    wo = "frontend/sysart/" + datei
    repo = os.path.dirname(HIER)

    def git(*was):
        return subprocess.run(("git", "-C", repo) + was, text=True,
                              capture_output=True).stdout.split()
    return {int(g) for c in git("log", "--format=%H", "--", wo)
            for g in git("cat-file", "-s", "%s:%s" % (c, wo))}


def eins(name):
    return name, quadrat(art(os.path.join(FE, "sysart", name + ".art")), name)


def main():
    os.makedirs(ZIEL, exist_ok=True)
    groessen, bilder = {}, []
    for n in sorted(os.listdir(os.path.join(FE, "sysart"))):
        pfad = os.path.join(FE, "sysart", n)
        if not n.endswith(".art"):
            continue
        name = n[:-4]
        groessen[name] = sorted(frueher(n) | {os.path.getsize(pfad)})
    with multiprocessing.Pool(3) as p:
        for name, q in p.imap(eins, sorted(groessen)):
            schreiben(os.path.join(ZIEL, name + ".art"), q)
            bilder.append((name, q))
    teile = []
    for n in sorted(os.listdir(os.path.join(FE, "sysart_foto"))):
        if n.endswith(".art"):
            pfad = os.path.join(FE, "sysart_foto", n)
            b, h, z = laeufe(art(pfad))
            name = n[:-4].encode()
            daten = bytearray()
            for zeile in z:
                daten.append(len(zeile))
                for a, e in zeile:
                    daten += struct.pack("<HH", a, e)
            teile.append(struct.pack("<B", len(name)) + name + struct.pack(
                "<IHHI", os.path.getsize(pfad), b, h, len(daten)) + daten)
    with open(os.path.join(ZIEL, "umrisse.bin"), "wb") as f:
        f.write(zlib.compress(b"".join(teile), 9))
    # In groessen.json steht, was wir je ausgeliefert haben. Alles andere in
    # sysart/ hat jemand selbst dorthin gelegt
    with open(os.path.join(ZIEL, "groessen.json"), "w",
              encoding="utf-8", newline="\n") as f:
        json.dump(groessen, f, sort_keys=True)
        f.write("\n")
    print("%d Kacheln, %d Umrisse" % (len(bilder), len(teile)))
    if "--uebersicht" in sys.argv:
        blatt = Image.new("RGB", (12 * 168, -(-len(bilder) // 12) * 168),
                          (60, 40, 90))
        for i, (_n, q) in enumerate(bilder):
            blatt.paste(q.resize((160, 160), Image.LANCZOS),
                        (i % 12 * 168 + 4, i // 12 * 168 + 4))
        blatt.save(sys.argv[sys.argv.index("--uebersicht") + 1])


if __name__ == "__main__":
    main()
