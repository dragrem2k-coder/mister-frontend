#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC 2.0: ROM-Patches, Karte mit Mr. Fusion vorbereiten und die zwei
Fenster dazu.

Es wird NIE ein echter Datentraeger beschrieben: Das Ziel ist hier immer eine
Datei oder nachgebaut. Ob eine echte Karte danach im MiSTer startet, kann
dieser Test nicht sagen.

    python3 tools/test_dragend_pc_20.py [--ohne-fenster] [Ordner fuer Bilder]
        [de|en]
"""
import functools
import hashlib
import http.server
import io
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
import zlib

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "pc_tools"))
import dragend_pc_fusion as F                            # noqa: E402
import dragend_pc_patch as P                             # noqa: E402

W = tempfile.mkdtemp(prefix="pc20_")
fehler = []


def check(label, cond, extra=""):
    print(("  ok   " if cond else "  FEHL ") + label
          + ("" if cond else "  -> %s" % (extra,)))
    if not cond:
        fehler.append(label)


def grund(fn, *a, **kw):
    try:
        fn(*a, **kw)
    except (P.PatchFehler, F.FusionFehler) as e:
        return e.grund
    except Exception as e:                               # noqa: BLE001
        return "%s: %s" % (type(e).__name__, e)
    return None


# ------------------------------------------ Patches bauen, wie beschrieben
def zahl(n):
    raus = bytearray()
    while True:
        x, n = n & 0x7f, n >> 7
        if not n:
            raus.append(0x80 | x)
            return bytes(raus)
        raus.append(x)
        n -= 1


def summen(roh, alt, neu):
    roh += zlib.crc32(alt).to_bytes(4, "little")
    roh += zlib.crc32(neu).to_bytes(4, "little")
    return roh + zlib.crc32(roh).to_bytes(4, "little")


def ups(alt, neu):
    n = max(len(alt), len(neu))
    a, b = alt.ljust(n, b"\0"), neu.ljust(n, b"\0")
    raus, i, letzte = b"UPS1" + zahl(len(alt)) + zahl(len(neu)), 0, 0
    while i < n:
        if a[i] == b[i]:
            i += 1
            continue
        raus += zahl(i - letzte)
        while i < n and a[i] != b[i]:
            raus += bytes([a[i] ^ b[i]])
            i += 1
        raus += b"\0"
        i += 1
        letzte = i
    return summen(raus, alt, neu)


def ips(saetze, schluss=b"EOF", kopf=b"PATCH", n=3):
    raus = kopf
    for ort, was in saetze:
        raus += ort.to_bytes(n, "big")
        raus += b"\0\0" + was[0].to_bytes(2, "big") + was[1] \
            if isinstance(was, tuple) else len(was).to_bytes(2, "big") + was
    return raus + schluss


print("Test 1: Patches")
Z = random.Random(20)
rom = Z.randbytes(4096)
check("IPS: ersetzen, wiederholen, verlaengern", P.anwenden(rom, ips(
    [(10, b"abc"), (100, (50, b"\x55")), (4100, b"ende")])) == (
        rom[:10] + b"abc" + rom[13:100] + b"\x55" * 50 + rom[150:]
        + b"\0" * 4 + b"ende", False, False))
check("IPS: abschneiden", P.anwenden(rom, ips(
    [(0, b"x")], b"EOF" + (2000).to_bytes(3, "big")))[0]
    == b"x" + rom[1:2000])
gross = bytes(0x454F46 + 8)
check("IPS: die Adresse, die wie das Ende aussieht", P.anwenden(
    gross, ips([(0x454F46, b"hier"), (3, b"z")]))[0]
    == b"\0\0\0z" + gross[4:0x454F46] + b"hier" + bytes(4))
check("IPS32", P.anwenden(rom, ips([(5, b"neu")], b"EEOF", b"IPS32", 4))[0]
      == rom[:5] + b"neu" + rom[8:])
mit = bytes(512) + rom
check("IPS mit Kopierer-Kopf: nur auf Wunsch weg", P.anwenden(
    mit, ips([(0, b"A")]), True) == (b"A" + rom[1:], False, True)
    and P.anwenden(mit, ips([(0, b"A")]))[0] == b"A" + mit[1:]
    and P.anwenden(rom, ips([(0, b"A")]), True)[2] is False)
heil = ips([(10, b"abcdef"), (30, (9, b"x"))])
check("IPS: an jeder Stelle abgeschnitten ist es beschaedigt",
      {grund(P.anwenden, rom, heil[:i]) for i in range(5, len(heil))}
      == {"patch_kaputt"})
check("IPS ohne Wirkung", grund(P.anwenden, rom, ips([(0, rom[:4])]))
      == "nichts")
check("IPS32 mit riesiger Adresse frisst keinen Speicher", grund(
    P.anwenden, rom, ips([(0xF0000000, b"x")], b"EEOF", b"IPS32", 4))
    == "patch_kaputt")

neu = bytearray(rom + b"mehr davon")
neu[7:9] = b"\x01\x02"
neu[4000] ^= 0xff
neu = bytes(neu)
u = ups(rom, neu)
check("UPS: groesser, geprueft", P.anwenden(rom, u) == (neu, True, False))
kurz = neu[:3000]
check("UPS: kleiner", P.anwenden(rom, ups(rom, kurz))
      == (kurz, True, False), grund(P.anwenden, rom, ups(rom, kurz)))
check("UPS: Kopierer-Kopf wird erkannt", P.anwenden(mit, u)
      == (neu, True, True))
check("UPS: falsches ROM, schon gepatcht, Patch beschaedigt", [
    grund(P.anwenden, rom[:-1] + b"?", u), grund(P.anwenden, neu, u),
    grund(P.anwenden, rom, u[:20] + b"?" + u[21:]),
    grund(P.anwenden, rom, u[:9])] == [
        "falsches_rom", "schon", "patch_kaputt", "patch_kaputt"])

ziel = rom[:100] + b"NEU" + rom[500:700] + rom[200:260] + b"ab" * 40 + b"a"


def tat(art, lang):
    return zahl((lang - 1) << 2 | art)


def weg(n):
    return zahl(abs(n) << 1 | (n < 0))


b = b"BPS1" + zahl(len(rom)) + zahl(len(ziel)) + zahl(4) + b"info"
b += tat(0, 100) + tat(1, 3) + b"NEU" + tat(2, 200) + weg(500)
b += tat(2, 60) + weg(-500) + tat(1, 2) + b"ab" + tat(3, 79) + weg(363)
b = summen(b, rom, ziel)
check("BPS: alle vier Arten, auch die Wiederholung", P.anwenden(rom, b)
      == (ziel, True, False), grund(P.anwenden, rom, b))
check("BPS: Kopierer-Kopf, falsches ROM, schon gepatcht", (
    P.anwenden(mit, b)[1:], grund(P.anwenden, rom[1:] + b"?", b),
    grund(P.anwenden, ziel, b))
    == ((True, True), "falsches_rom", "schon"))
wild = set()
for _ in range(3000):
    x = bytearray(b[:-12])
    for _i in range(3):
        x[Z.randrange(4, len(x))] = Z.randrange(256)
    wild.add(grund(P.anwenden, rom, summen(bytes(x), rom, ziel)))
check("BPS: Unsinn mit gueltiger Pruefsumme gibt nie einen Absturz",
      wild <= {None, "patch_kaputt", "falsches_rom"}, wild)
wild = set()
for _ in range(3000):
    x = bytearray(u[:-12])
    for _i in range(3):
        x[Z.randrange(4, len(x))] = Z.randrange(256)
    wild.add(grund(P.anwenden, rom, summen(bytes(x), rom, neu)))
check("UPS: ebenso", wild <= {None, "patch_kaputt", "falsches_rom"}, wild)
check("Fremdes erkannt", [grund(P.art, x) for x in (
    b"\xd6\xc3\xc4\0", b"PPF30", b"Hallo")]
    == ["fremd", "fremd", "kein_patch"])

check("IPS: nur abschneiden", P.anwenden(rom, ips(
    [], b"EOF" + (99).to_bytes(3, "big")))[0] == rom[:99])
x = bytearray(b[:-12])
x[x.index(b"NEU")] ^= 1
check("BPS und UPS: stimmt das Ergebnis nicht, kommt nichts heraus", {grund(
    P.anwenden, rom, summen(bytes(y), rom, ziel)) for y in (
        x, ups(rom, neu)[:-12])} == {"patch_kaputt"})
leer = summen(b"BPS1" + zahl(len(rom)) + zahl(4) + zahl(0) + tat(1, 4)
              + b"kurz", rom, b"kurz")
check("BPS: ohne Angaben im Patch", P.anwenden(rom, leer)[0] == b"kurz")

print("Test 2: Dateien und Namen")
check("Name: vorn der alte, damit Dragend das Cover findet", [
    P.name_vorschlag(*x) for x in (
        ("Zelda (Japan).sfc", "Deutsch v1.2.ips"),
        ("Zelda (Japan).sfc", "Zelda (Japan) [T-De].bps"),
        ("Zelda.sfc", "Zelda.ups"))] == [
            "Zelda (Japan) (Deutsch v1.2).sfc", "Zelda (Japan) (T-De).sfc",
            "Zelda (Patch).sfc"], P.name_vorschlag(
                "Zelda (Japan).sfc", "Zelda (Japan) [T-De].bps"))
check("Namen, die nicht gehen", not any(P.name_gut(x) for x in (
    "", "a/b.sfc", "a\\b", "a:b", " a", "a.", "x" * 220, "..\\a.sfc"))
    and P.name_gut("Zelda (De).sfc"))
o = os.path.join(W, "roms")
os.mkdir(o)
eins = P.ablegen(o, "a.sfc", b"1")
zwei = P.ablegen(o, "a.sfc", b"2")
check("Vorhandenes wird nie ersetzt", (os.path.basename(zwei), open(
    eins, "rb").read(), open(zwei, "rb").read()) == ("a 2.sfc", b"1", b"2"))
check("schlechter Name", grund(P.ablegen, o, "..\\a.sfc", b"") == "name")


def zipbau(name, *was):
    p = os.path.join(W, name)
    with zipfile.ZipFile(p, "w") as z:
        for n in was:
            z.writestr(n, n)
    return p


check("aus der ZIP: das Gemeinte", P.datei_lesen(zipbau(
    "1.zip", "x/spiel.sfc", "liesmich.txt")) == (b"x/spiel.sfc", "spiel.sfc")
    and P.datei_lesen(zipbau("2.zip", "a.ips", "spiel.sfc"), True)
    == (b"a.ips", "a.ips"))
check("aus der ZIP: unklar, leer, kaputt, weg", [
    grund(P.datei_lesen, zipbau("3.zip", "a.sfc", "b.sfc")),
    grund(P.datei_lesen, zipbau("4.zip", "a.txt")),
    grund(P.datei_lesen, __file__[:-3] + ".zip")]
    == ["zip_mehrere", "zip_leer", "lesen"])

print("Test 3: Welche Karte darf es sein?")


def lw(**kw):
    return dict({"guid": "\\\\?\\Volume{1}\\", "wege": ["E:\\"],
                 "name": "", "fs": "exFAT", "kennung": "aa", "gesamt": 9,
                 "frei": 1, "verteilt": False, "windows": False,
                 "platten": [3]}, **kw)


def pl(**kw):
    return dict({"nr": 3, "bus": F.BUS_USB, "wechsel": True, "name": "Leser",
                 "serie": "s", "sektor": 512, "groesse": 64 * 10 ** 9,
                 "laufwerke": [lw()]}, **kw)


check("Karte im USB-Leser und im eingebauten: ja", F.erlaubt(pl()) is None
      and F.erlaubt(pl(bus=F.BUS_SD)) is None
      and F.erlaubt(pl(laufwerke=[])) is None)
nein = {"SSD": (pl(bus=17), "festplatte"), "SATA": (pl(
    bus=11), "festplatte"), "SATA mit Wechselkennung": (
        pl(bus=11, wechsel=True), "festplatte"),
    "USB-Festplatte": (pl(wechsel=False), "festplatte"),
    "SD, aber fest": (pl(bus=F.BUS_SD, wechsel=False), "festplatte"),
    "leerer Leser": (pl(groesse=0), "leer"),
    "zu klein": (pl(groesse=10 ** 9), "groesse"),
    "zu gross": (pl(groesse=4 * 10 ** 12), "groesse"),
    "4K-Sektoren": (pl(sektor=4096), "sektor"),
    "Windows To Go": (pl(laufwerke=[lw(), lw(windows=True)]), "windows"),
    "Verbund": (pl(laufwerke=[lw(verteilt=True)]), "windows")}
for n, (d, g) in nein.items():
    check("nie: " + n, F.erlaubt(d) == g, F.erlaubt(d))
check("nie: gesperrter Datentraeger", F.erlaubt(pl(), {3}) == "windows")
s = F.ausweis(pl())
check("dieselbe Karte wird wiedergefunden", F.ziel_finden(
    json.loads(json.dumps(s)), (), [pl(nr=1), pl()], set())["nr"] == 3)
anders = [pl(groesse=32 * 10 ** 9), pl(serie="t"), pl(name="Anderer"),
          pl(nr=4), pl(laufwerke=[lw(kennung="bb")]), pl(laufwerke=[])]
check("eine andere Karte im selben Leser: nein", {grund(
    F.ziel_finden, s, (), [d], set()) for d in anders} == {"andere"})
check("inzwischen gesperrt: nein", grund(F.ziel_finden, s, (), [pl()], {3})
      == "andere")
if sys.platform == "win32":
    alle = F.datentraeger()
    zu = F.gesperrte()
    check("am echten PC: Windows gefunden und gesperrt", any(
        d["nr"] in zu and any(v["windows"] for v in d["laufwerke"])
        for d in alle), (zu, len(alle)))
    check("am echten PC: Windows wird nie angeboten", not any(
        v["windows"] for d in F.karten() for v in d["laufwerke"]))

print("Test 4: Schreiben")


class Datei(object):
    """Statt der Karte."""

    def __init__(self, groesse, defekt=None):
        self.b, self.zuege, self.defekt = bytearray(b"\xee" * groesse), [], \
            defekt
        self.zu_ = 0

    def schreibe(self, ort, roh):
        self.zuege.append((ort, bytes(roh[:4])))
        if self.defekt == ("schreiben", len(self.zuege)):
            raise F.FusionFehler("schreiben", "Windows 1117")
        self.b[ort:ort + len(roh)] = roh

    def lies(self, ort, n):
        r = bytes(self.b[ort:ort + n])
        if self.defekt == "vergleich" and ort >= 2 * F.HAPPEN:
            r = b"?" + r[1:]
        return r

    def leeren(self):
        pass

    def zu(self):
        self.zu_ += 1


roh = Z.randbytes(4 * F.HAPPEN + 512)
d = Datei(6 * F.HAPPEN)
melder = []
F.schreiben(d, roh, lambda *a: melder.append(a))
check("alles steht da, dahinter bleibt es", d.b[:len(roh)] == roh
      and set(d.b[len(roh):]) == {0xee})
check("der Anfang wird erst geleert und zuletzt geschrieben",
      d.zuege[0] == (0, b"\0" * 4) and d.zuege[-1] == (0, roh[:4]))
check("Fortschritt bis zum Ende", ("schreiben", len(roh)) in melder
      and melder[-1] == ("vergleichen", len(roh)))
d = Datei(6 * F.HAPPEN, ("schreiben", 3))
check("Fehler mittendrin: die Karte sieht leer aus, nicht heil", grund(
    F.schreiben, d, roh) == "schreiben" and not any(d.b[:F.HAPPEN]))
check("eine Karte, die falsch zurueckliest, faellt auf", grund(
    F.schreiben, Datei(6 * F.HAPPEN, "vergleich"), roh) == "vergleich")
if sys.platform == "win32":
    pf = os.path.join(W, "geraet.bin")
    with open(pf, "wb") as f:
        f.write(b"\xee" * (6 * F.HAPPEN))
    k = F.Karte.__new__(F.Karte)
    k.griffe, k.h = [], F._oeffnen(pf, F.LESEN_SCHREIBEN)
    F.schreiben(k, roh)
    k.zu()
    with open(pf, "rb") as f:
        x = f.read()
    check("mit den echten Windows-Aufrufen, in eine Datei",
          x == roh + b"\xee" * (6 * F.HAPPEN - len(roh)))
    # Reihenfolge beim Oeffnen, nachgebaut
    echt = F._oeffnen, F._fragen, F._K, F.time.sleep
    zuege, sperre = [], [True]

    class K(object):
        @staticmethod
        def CloseHandle(h):
            zuege.append(("zu", h))
    F._oeffnen = lambda n, r=0: zuege.append(("auf", n)) or n
    F._fragen = lambda h, w, *a: zuege.append((w, h)) or (
        b"" if sperre[0] else None)
    F._K, F.time.sleep = K, lambda s: None
    try:
        zwei = pl(laufwerke=[lw(), lw(guid="\\\\?\\Volume{2}\\")])
        F.Karte(zwei)
        namen = [n for w, n in zuege if w == "auf"]
        check("erst alle Laufwerke sperren und abmelden, dann die Karte",
              zuege.index(("auf", r"\\.\PhysicalDrive3")) == 6
              and [w for w, _n in zuege[:6]]
              == ["auf", 0x90018, 0x90020] * 2
              and namen[0] == "\\\\?\\Volume{1}", zuege)
        del zuege[:]
        F._fragen = lambda h, w, *a: zuege.append((w, h)) or (
            None if w == 0x90018 else b"")
        check("nicht zu sperren: auch nicht abgemeldet", grund(F.Karte, zwei)
              == "benutzt" and 0x90020 not in [w for w, _n in zuege])
        F._fragen = lambda h, w, *a: zuege.append((w, h)) or (
            b"" if sperre[0] else None)
        del zuege[:]
        sperre[0] = False
        g = grund(F.Karte, zwei)
        check("Laufwerk benutzt: nichts zum Schreiben geoeffnet",
              g == "benutzt" and not any("Physical" in str(n)
                                         for _w, n in zuege)
              and zuege[-1][0] == "zu", (g, zuege[-3:]))
    finally:
        F._oeffnen, F._fragen, F._K, F.time.sleep = echt

print("Test 5: der ganze Lauf")
IMG = Z.randbytes(3 * F.HAPPEN)
puffer = io.BytesIO()
with zipfile.ZipFile(puffer, "w") as z:
    z.writestr(F.IMG_NAME, IMG)
os.mkdir(os.path.join(W, "netz"))
for n, x in (("gut.zip", puffer.getvalue()),
             ("falsch.zip", puffer.getvalue()[:-1] + b"?")):
    with open(os.path.join(W, "netz", n), "wb") as f:
        f.write(x)


class Still(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(
    Still, directory=os.path.join(W, "netz")))
srv.handle_error = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
NETZ = "http://127.0.0.1:%d/" % srv.server_port
echt = {n: getattr(F, n) for n in (
    "ZIP_GROESSE", "ZIP_SUMME", "IMG_GROESSE", "IMG_SUMME")}
check("die eingetragenen Angaben", (F.IMG_GROESSE % 512, len(F.IMG_SUMME),
                                    len(F.ZIP_SUMME)) == (0, 64, 64)
      and F.URL.startswith("https://github.com/MiSTer-devel/mr-fusion/"))
F.ZIP_GROESSE = len(puffer.getvalue())
F.ZIP_SUMME = hashlib.sha256(puffer.getvalue()).hexdigest()
F.IMG_GROESSE, F.IMG_SUMME = len(IMG), hashlib.sha256(IMG).hexdigest()


def lauf(datei="gut.zip", karte=None, da=None, start=None, lebt=None):
    karte = karte or Datei(5 * F.HAPPEN)
    gesehen = {}

    def starten(arg):
        gesehen["arg"] = arg
        threading.Thread(target=F.schreiber, daemon=True, args=(
            arg[1:], lambda d_: karte, lambda s_, p_: F.ziel_finden(
                s_, p_, [da or pl()], set()))).start()
        return 1
    x = F.FusionLauf(pl(), [W], NETZ + datei, start or starten,
                     lebt or (lambda g: True))
    x.starten()
    x.warten(60)
    return x, karte, gesehen


x, k, ges = lauf()
st = x.stand()
check("geladen, geprueft, geschrieben, verglichen", st["phase"] == "fertig"
      and k.b[:len(IMG)] == IMG and k.zu_ == 1, st)
check("Kennwort vorn, Ordner danach weg", ges["arg"][0] == F.KENNWORT
      and not os.path.exists(x.ordner))
x, k, ges = lauf("falsch.zip")
check("falsche Datei: gar nicht erst nach Rechten gefragt",
      x.stand()["grund"] == "laden" and not ges and not k.zuege, x.stand())
x, k, ges = lauf("fehlt.zip")
check("nicht zu laden", x.stand()["grund"] == "laden" and not ges)
x, k, _g = lauf(da=pl(serie="neu"))
check("Karte getauscht: nichts geschrieben", x.stand()["grund"] == "andere"
      and not k.zuege, x.stand())
x, k, _g = lauf(karte=Datei(5 * F.HAPPEN, "vergleich"))
check("defekte Karte wird gemeldet und freigegeben",
      x.stand()["grund"] == "vergleich" and k.zu_ == 1)


def nein_(arg):
    raise F.FusionFehler("abgelehnt")


check("Windows-Frage verneint", lauf(start=nein_)[0].stand()["grund"]
      == "abgelehnt")
check("der andere Teil startet nicht", lauf(
    start=lambda a: 1, lebt=lambda g: False)[0].stand()["grund"] == "rechte")


def fremder(arg):
    def t():
        import socket
        for wort in ("falsch", arg[2]):
            c = socket.create_connection(("127.0.0.1", int(arg[1])))
            c.sendall(json.dumps({"wort": wort}).encode() + b"\n")
            if wort == "falsch":
                c.sendall(b'{"fertig": true}\n')
            c.close()
    threading.Thread(target=t, daemon=True).start()
    return 1


x = lauf(start=fremder)[0]
check("ohne das Wort hoert niemand zu, Abriss ist kein Erfolg",
      x.stand()["phase"] == "fehler"
      and x.stand()["grund"] == "abgebrochen", x.stand())
halb = os.path.join(W, "halb.img")
with open(halb, "wb") as f:
    f.write(IMG[:-1] + b"?")
check("der Schreiber nimmt nur genau dieses Image", grund(
    F.image_pruefen, IMG[:-1] + b"?") == "image"
    and grund(F.image_pruefen, IMG + b"x") == "image")
x = F.FusionLauf(pl(), [], NETZ + "gut.zip", nein_)
x._stopp.set()
x.ordner = tempfile.mkdtemp(dir=W)
check("Anhalten beim Laden: es geht nicht weiter", x._laden() is None)
x._stopp.clear()
pr, F.image_pruefen = F.image_pruefen, lambda r: x._stopp.set() or r
check("Anhalten beim Pruefen: ebenso", x._laden() is None)
F.image_pruefen = pr
for n, v in echt.items():
    setattr(F, n, v)

print("Test 6: Einbau")
import dragend_pc_fenster as FE                          # noqa: E402
de, en = FE.TEXTE["de"], FE.TEXTE["en"]
check("beide Sprachen vollstaendig, gleich viele Luecken", set(de) == set(en)
      and all(de[n].count("%s") == en[n].count("%s") for n in de),
      set(de) ^ set(en))


def quelle(*p):
    with open(os.path.join(REPO, *p), encoding="utf-8") as f:
        return f.read()


import re                                                # noqa: E402
gr = set(re.findall(r'PatchFehler\("(\w+)"', quelle(
    "pc_tools", "dragend_pc_patch.py"))) | {"zip_mehrere", "zip_leer"}
check("jeder Grund hat einen Satz (Patch)", all(
    "pa_f_" + g in de for g in gr), gr)
gr = set(re.findall(r'FusionFehler\("(\w+)"', quelle(
    "pc_tools", "dragend_pc_fusion.py"))) | {"abgelehnt", "rechte"}
check("jeder Grund hat einen Satz (Mr. Fusion)", all(
    "mf_f_" + g in de for g in gr), gr)
for q in (quelle("pc_tools", "bauen_pc.bat"), quelle(
        ".github", "workflows", "dragend_pc.yml")):
    check("in der EXE dabei", all("--hidden-import dragend_pc_" + n in q
                                  for n in ("patch", "fusion", "fenster",
                                            "dateien")))

if "--ohne-fenster" not in sys.argv:
    print("Test 7: die Fenster")
    py = os.environ.get("DRAGEND_PY_TK") or sys.executable
    bilder = [a for a in sys.argv[1:] if os.path.isdir(a)]
    for sprache in [a for a in sys.argv[1:] if a in ("de", "en")] or ["de"]:
        kw = os.path.join(W, "karte_" + sprache)
        for n, inhalt in (("MiSTer", b"x"), ("menu.rbf", b"x"),
                          ("linux/linux.img", b"x"),
                          ("saves/SNES/Zelda.sav", b"zelda")):
            p = os.path.join(kw, n)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(inhalt)
        wo = os.path.join(W, "f_" + sprache)
        os.makedirs(wo)
        for n, inhalt in (("Spiel (Japan).sfc", rom), ("de.ups", u),
                          ("alt.ips", ips([(0, b"A")])),
                          ("Kopf.sfc", mit)):
            with open(os.path.join(wo, n), "wb") as f:
                f.write(inhalt)
        an = os.path.join(W, "an.json")
        with open(an, "w", encoding="utf-8") as f:
            json.dump({"karte": kw, "ordner": wo, "sprache": sprache,
                       "sicherung": os.path.join(W, "sich_" + sprache),
                       "bilder": bilder[0] if bilder else ""}, f)
        r = subprocess.run([py, os.path.join(
            HIER, "_dragend_pc_20_probe.py"), an], capture_output=True,
            text=True, encoding="utf-8", timeout=240)
        try:
            e = json.loads(r.stdout.strip().splitlines()[-1])
        except (IndexError, ValueError):
            e = {}
            check("Oberflaeche laeuft", False, r.stdout[-300:]
                  + r.stderr[-1500:])
        for n, wert in e.items():
            check("%s: %s" % (sprache, n), wert is True, wert)
        check("%s: alle Schritte gelaufen" % sprache, len(e) >= 20, len(e))

srv.shutdown()
shutil.rmtree(W, ignore_errors=True)
print("\n%s" % ("ALLES GRUEN" if not fehler else "FEHLER: %d" % len(fehler)))
sys.exit(bool(fehler))
