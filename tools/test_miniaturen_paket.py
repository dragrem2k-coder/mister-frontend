#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Miniaturen in Paketen hochladen (Build 413).

NUTZER: "4 und 5 machen wir plus die Cover Punkte 1 und 2" - 1: viele
Miniaturen in einer Anfrage, 2: Verbindung offen halten (die gab es fuer
die Einzel-Miniatur schon seit Build 390 - geprueft wird, dass sie auch
fuer das Paket offen bleibt).

GEPRUEFT WIRD:
  1. paket_zerlegen(): richtiges Paket; falsche Kennung, Anzahl 0 oder
     zu gross, zu kurz, Rest am Ende, Laenge unter 8, Schluessel nicht
     ASCII - alles ValueError.
  2. ablegen_paket(): jede Miniatur wie mit ablegen() geprueft; eine
     falsche verwirft nur sich; die Bildmasse des Originals wird je Cover
     EINMAL gelesen (nicht je Miniatur); ohne Auftrag: alle Fehler.
  3. Der echte Server: POST /api/miniaturen_paket schreibt die Dateien,
     antwortet je Miniatur; ein kaputtes Paket: 400. Die Verbindung
     bleibt nach einem guten Paket offen (zwei Pakete ueber dieselbe
     Verbindung), nach einem Fehler wird sie geschlossen. PIN und
     X-Dragend gelten wie ueberall.
  (Die Seite selbst - Pakete statt Einzel-Anfragen - prueft
   tools/test_miniaturen_browser.py.)
"""
import http.client
import json
import os
import shutil
import struct
import sys
import tempfile
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.verwaltung as VW                               # noqa: E402
import fe.systems as SY                                  # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def paket(teile, magic=VW.MINI_PAKET_MAGIC, anzahl=None):
    roh = magic + struct.pack("<H", len(teile) if anzahl is None else anzahl)
    for i, k, daten in teile:
        roh += struct.pack("<I", i) + k + struct.pack("<I", len(daten)) + daten
    return roh


def art1(b, h, farbe=(10, 20, 30)):
    pix = bytes(list(farbe) + [255]) * (b * h)
    return b"ART1" + struct.pack("<HH", b, h) + zlib.compress(pix)


TMP = tempfile.mkdtemp(prefix="mini_paket_")
try:
    print("Test 1: paket_zerlegen")
    K1, K2 = b"a" * 24, b"b" * 24
    gut = paket([(0, K1, b"12345678"), (3, K2, b"x" * 20)])
    t = VW.paket_zerlegen(gut)
    check("richtiges Paket", t == [(0, "a" * 24, b"12345678"),
                                   (3, "b" * 24, b"x" * 20)], t)
    for name, roh in (
            ("falsche Kennung", paket([(0, K1, b"12345678")], b"XXXX")),
            ("Anzahl 0", paket([], anzahl=0)),
            ("Anzahl zu gross", paket([(0, K1, b"12345678")],
                                      anzahl=VW.MINI_PAKET_ANZAHL + 1)),
            ("zu kurz", gut[:-3]),
            ("Rest am Ende", gut + b"!"),
            ("Laenge unter 8", paket([(0, K1, b"1234567")])),
            ("Schluessel nicht ASCII", paket([(0, "ä".encode() * 12,
                                               b"12345678")])),
            ("Anzahl groesser als Inhalt", paket([(0, K1, b"12345678")],
                                                 anzahl=2)),
            ("leer", b""), ("nur Kennung", b"DMP1")):
        try:
            VW.paket_zerlegen(roh)
            ok = False
        except ValueError:
            ok = True
        check("%s: ValueError" % name, ok)

    print("Test 2: ablegen_paket")
    cache = os.path.join(TMP, "cache")
    cover1 = os.path.join(TMP, "a.art")
    cover2 = os.path.join(TMP, "b.art")
    with open(cover1, "wb") as f:
        f.write(art1(400, 600))
    with open(cover2, "wb") as f:
        f.write(art1(300, 300))
    auftrag = os.path.join(TMP, "auftrag.json")
    k_a, k_b, k_c = "0" * 23 + "1", "0" * 23 + "2", "0" * 23 + "3"
    with open(auftrag, "w", encoding="utf-8") as f:
        json.dump({"algo": VW.MINI_ALGO, "hd": True, "cover": [
            {"p": cover1, "name": "A", "k": [{"b": 100, "h": 150, "k": k_a},
                                             {"b": 50, "h": 75, "k": k_b}]},
            {"p": cover2, "name": "B", "k": [{"b": 60, "h": 60, "k": k_c}]}]},
            f)
    M = VW.MiniaturAuftrag(auftrag, cache_basis=cache)
    gelesen = []
    _bm = VW.bild_masse

    def zaehlend(p):
        gelesen.append(p)
        return _bm(p)
    VW.bild_masse = zaehlend
    try:
        erg = M.ablegen_paket([
            (0, k_a, art1(*VW.miniatur_mass(400, 600, 100, 150))),
            (0, k_b, art1(*VW.miniatur_mass(400, 600, 50, 75))),
            (0, k_c, art1(10, 10)),                    # falscher Schluessel
            (1, k_c, art1(*VW.miniatur_mass(300, 300, 60, 60))),
            (7, k_a, art1(10, 10))])                    # Eintrag unbekannt
    finally:
        VW.bild_masse = _bm
    check("gute abgelegt, falsche einzeln verworfen",
          erg[0] == "neu" and erg[1] == "neu" and isinstance(erg[2],
                                                            ValueError)
          and erg[3] == "neu" and isinstance(erg[4], ValueError), erg)
    check("Bildmasse je Cover nur einmal gelesen",
          sorted(gelesen) == sorted([cover1, cover2]), gelesen)
    check("Dateien liegen da", all(os.path.exists(M._pfad({"hd": True}, k))
                                   for k in (k_a, k_b, k_c)))
    check("noch einmal: 'da'", M.ablegen_paket([
        (0, k_a, art1(*VW.miniatur_mass(400, 600, 100, 150)))]) == ["da"])
    check("falsche Masse: Fehler", isinstance(M.ablegen_paket([
        (0, "0" * 23 + "9", art1(1, 1))])[0], ValueError))
    M_leer = VW.MiniaturAuftrag(os.path.join(TMP, "fehlt.json"),
                                cache_basis=cache)
    check("ohne Auftrag: jede ein Fehler",
          all(isinstance(x, ValueError) for x in M_leer.ablegen_paket(
              [(0, k_a, art1(2, 2)), (1, k_c, art1(2, 2))])))

    print("Test 3: der echte Server")
    for k in (k_a, k_b, k_c):
        os.remove(M._pfad({"hd": True}, k))
    V = VW.Verwaltung(VW.Bestand(list(SY.GAME_SYSTEMS), lambda: [TMP]),
                      port=0, host="127.0.0.1", pin_fn=lambda: None)
    V.mini = M
    V.start()
    try:
        con = http.client.HTTPConnection("127.0.0.1", V.port, timeout=10)
        kopf = {"X-Dragend": "1", "Content-Type": "application/octet-stream"}
        roh = paket([(0, k_a.encode(), art1(*VW.miniatur_mass(
            400, 600, 100, 150))), (0, k_c.encode(), art1(3, 3))])
        con.request("POST", "/api/miniaturen_paket", roh, kopf)
        r = con.getresponse()
        j = json.loads(r.read())
        check("Paket: je Miniatur eine Antwort",
              r.status == 200 and j["ergebnisse"][0] == {"ergebnis": "neu"}
              and "fehler" in j["ergebnisse"][1] and j["neu"] == 1, j)
        check("Verbindung bleibt offen (kein 'Connection: close')",
              (r.getheader("Connection") or "").lower() != "close")
        sock = con.sock
        roh2 = paket([(1, k_c.encode(), art1(*VW.miniatur_mass(
            300, 300, 60, 60)))])
        con.request("POST", "/api/miniaturen_paket", roh2, kopf)
        r2 = con.getresponse()
        j2 = json.loads(r2.read())
        check("zweites Paket ueber DIESELBE Verbindung",
              r2.status == 200 and con.sock is sock and sock is not None
              and j2["ergebnisse"] == [{"ergebnis": "neu"}], j2)
        con.request("POST", "/api/miniaturen_paket", b"DMP1kaputt", kopf)
        r3 = con.getresponse()
        r3.read()
        check("kaputtes Paket: 400 und Verbindung zu",
              r3.status == 400
              and (r3.getheader("Connection") or "").lower() == "close")
        con.close()
        con = http.client.HTTPConnection("127.0.0.1", V.port, timeout=10)
        con.request("POST", "/api/miniaturen_paket", roh2,
                    {"Content-Type": "application/octet-stream"})
        r4 = con.getresponse()
        r4.read()
        check("ohne X-Dragend: 403", r4.status == 403)
        con.close()
    finally:
        V.stop()
    V2 = VW.Verwaltung(VW.Bestand(list(SY.GAME_SYSTEMS), lambda: [TMP]),
                       pin_fn=lambda: "1234")
    V2.mini = M
    st = V2.anfrage("POST", "/api/miniaturen_paket",
                    {"Host": "127.0.0.1", "X-Dragend": "1",
                     "Content-Length": str(len(roh2))}, "127.0.0.1", None,
                    lambda n: roh2[:n])
    check("mit PIN und ohne: 401", st[0] == 401)
    st = V2.anfrage("POST", "/api/miniaturen_paket",
                    {"Host": "127.0.0.1", "X-Dragend": "1",
                     "X-Dragend-PIN": "1234",
                     "Content-Length": str(VW.MINI_PAKET_MAX + 1)},
                    "127.0.0.1", None, lambda n: b"")
    check("zu gross angekuendigt: 400, nichts gelesen", st[0] == 400)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
