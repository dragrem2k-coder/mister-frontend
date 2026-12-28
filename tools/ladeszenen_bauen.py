#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Baut frontend/ladeszenen/*.bin aus tools/ladeszenen/szenen.js (Build 472).

Braucht Chrome (oder Chromium, Edge) am PC, sonst nichts:
    python3 tools/ladeszenen_bauen.py [Szene ...]

Aufbau einer Datei (alles little endian), gelesen von fe/ladeszene.py:
    b"DLS1", Laenge des Kopfes, Kopf als JSON (Masse, Palette, Cover, Texte)
    danach EIN zlib-Strom, je Bild:
      Breite*Hoehe Bytes  Farbnummern, XOR mit dem Bild davor
      <II                 Zahl der Laeufe, Zahl der einzeln geholten Punkte;
                          0xffffffff als erste Zahl: das Cover wie im Bild davor
      Laeufe              je <III: Ziel, Quelle, Laenge (Punkte)
      wenn einzeln:       <I Zahl der Zeilenstuecke, je <II Ziel, Laenge,
                          dann je Punkt <I Quelle
"""
import array
import base64
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HIER), "frontend", "fe"))
import ladeszene as SZENE                                # noqa: E402
ZIEL = os.path.join(os.path.dirname(HIER), "frontend", "ladeszenen")
SZENEN = ("acht", "sechzehn", "zeilen", "hand", "cd", "c64", "zx", "amiga",
          "arcade", "dos")
BILDER = 34
FARBEN = {
    "c64": "000000 ffffff 883932 67b6bd 8b3f96 55a049 40318d bfce72 8b5429"
           " 574200 b86962 505050 787878 94e089 7869c4 9f9f9f",
    "zx": "000000 0000d7 d70000 d700d7 00d700 00d7d7 d7d700 d7d7d7 0000ff"
          " ff0000 ff00ff 00ff00 00ffff ffff00 ffffff",
    "nes": "000000 fcfcfc bcbcbc 7c7c7c a81000 f83800 e45c10 fca044 f8b800"
           " fce0a8 881400 44009c 6844fc 000058 0058f8 3cbcfc 005800 00a844"
           " 58d854 940084 d800cc f878f8 a80020 f85898",
}


def chrome():
    for p in (os.environ.get("CHROME"), shutil.which("google-chrome"),
              shutil.which("chromium"),
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if p and os.path.exists(p):
            return p
    sys.exit("kein Chrome gefunden")


def zeichnen(name, rand):
    with open(os.path.join(HIER, "ladeszenen", "szenen.js"),
              encoding="utf-8") as f:
        js = f.read()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        seite = os.path.join(d, "s.html")
        with open(seite, "w", encoding="utf-8") as f:
            f.write("<!DOCTYPE html><meta charset=utf-8><body><script>" + js
                    + "\ndocument.body.textContent='<<<'+ausgeben(%s,%d,%d)"
                    "+'>>>';</script>" % (json.dumps(name), rand, BILDER))
        aus = subprocess.run(
            [chrome(), "--headless=new", "--disable-gpu", "--no-first-run",
             "--user-data-dir=" + os.path.join(d, "p"), "--dump-dom",
             "file:///" + seite.replace("\\", "/")],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=100).stdout.decode("utf-8")
    a, b = aus.rfind("&lt;&lt;&lt;"), aus.rfind("&gt;&gt;&gt;")
    if a < 0 or b < 0:
        sys.exit("%s: nichts gezeichnet" % name)
    text = aus[a + 12:b]
    for x, y in (("&lt;", "<"), ("&gt;", ">"), ("&amp;", "&")):
        text = text.replace(x, y)
    return json.loads(text)


def farbtabellen(name):
    """Wuerfel aus 6x6x6 Farben -> die naechste Farbe des Systems, als drei
    Tabellen (B, G, R) zu 216 Byte. Am Geraet stehen sie im
    Kopf der Szene."""
    raus = [bytearray(216), bytearray(216), bytearray(216)]
    palette = [tuple(bytes.fromhex(x)) for x in FARBEN.get(name, "").split()]
    for i in range(216):
        r, g, b = i // 36, i // 6 % 6, i % 6
        hell = (.3 * r + .59 * g + .11 * b) / 5
        if name == "gb":
            p = SZENE.GRUEN[max(0, min(3, int(round((hell - .1) * 4.2))))]
        elif name == "zxsw":
            p = (215, 215, 215) if hell >= .48 else (0, 0, 0)
        else:
            p = min(palette, key=lambda q: (q[0] - r * 51) ** 2 * .3
                    + (q[1] - g * 51) ** 2 * .59 + (q[2] - b * 51) ** 2 * .2)
        for k in range(3):
            raus[k][i] = p[2 - k]
    return [bytes(x) for x in raus]


def laeufe(ort, von, breite):
    """Zusammenhaengende Stuecke: Ziel und Quelle laufen beide mit."""
    raus = []
    for o, v in zip(ort, von):
        if raus and raus[-1][0] + raus[-1][2] == o \
                and raus[-1][1] + raus[-1][2] == v and o % breite:
            raus[-1][2] += 1
        else:
            raus.append([o, v, 1])
    return raus


def packen(d):
    n = d["w"] * d["h"]
    vorher, roh, texte, letztes = 0, [], [], None
    for b in d["bilder"]:
        idx = base64.b64decode(b["i"])
        assert len(idx) == n
        z = int.from_bytes(idx, "little")
        roh.append((z ^ vorher).to_bytes(n, "little"))
        vorher = z
        ort = array.array("I", base64.b64decode(b["ort"]))
        von = array.array("I", base64.b64decode(b["von"]))
        texte.append(b["t"])
        if ort and (ort, von) == letztes:
            roh.append(struct.pack("<II", 0xffffffff, 0))
            continue
        letztes = (ort, von)
        lauf = laeufe(ort, von, d["w"])
        if lauf and len(ort) / len(lauf) < 6:
            stuecke = laeufe(ort, range(len(ort)), d["w"])
            roh.append(struct.pack("<II", 0, len(ort)))
            roh.append(struct.pack("<I", len(stuecke)))
            for o, _v, k in stuecke:
                roh.append(struct.pack("<II", o, k))
            roh.append(von.tobytes())
        else:
            roh.append(struct.pack("<II", len(lauf), 0))
            for x in lauf:
                roh.append(struct.pack("<III", *x))
    namen = {"gb" if c["pal"] == "hand" else c["pal"] for c in d["cover"]
             if isinstance(c["pal"], str)}
    kopf = json.dumps({k: d[k] for k in ("w", "h", "pal", "cover")}
                      | {"texte": texte, "tab": {
                          n: [t.hex() for t in farbtabellen(n)]
                          for n in sorted(namen)}}, separators=(",", ":"),
                      ensure_ascii=True).encode("ascii")
    kopf = zlib.compress(kopf, 9)
    return b"DLS1" + struct.pack("<I", len(kopf)) + kopf \
        + zlib.compress(b"".join(roh), 9)


def main(namen):
    os.makedirs(ZIEL, exist_ok=True)
    gesamt = 0
    for name in namen or SZENEN:
        for kurz, rand in (("b", 0), ("r", 30)):
            d = zeichnen(name, rand)
            daten = packen(d)
            p = os.path.join(ZIEL, "%s_%s.bin" % (name, kurz))
            with open(p, "wb") as f:
                f.write(daten)
            gesamt += len(daten)
            print("%-9s %s  %3d Farben  %d Cover  %6.1f KB" % (
                name, kurz, d["farben"], len(d["cover"]), len(daten) / 1024))
    print("zusammen %.0f KB" % (gesamt / 1024))


if __name__ == "__main__":
    main(sys.argv[1:])
