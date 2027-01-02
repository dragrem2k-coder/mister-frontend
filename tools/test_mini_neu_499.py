#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 499: Miniaturen nur fuer ein paar Spiele, gleich nach dem Cover.

NUTZER: "wenn ich was nachlade oder aendere, sollten gleich die Miniaturen
mit erstellt werden."

  1  wuenschen() nimmt nur brauchbare Angaben
  2  der Auftrag: genau diese Spiele, alle Groessen, nichts doppelt
  3  in kurzen Schritten, Tasten gehen vor, der grosse Auftrag bleibt
  4  echter Server, echter Klient, echter Lauf von Dragend PC: Dragend
     findet die Miniaturen danach selbst
  5  neues Cover hochladen: die Miniaturen kommen gleich mit
  6  aelteres Dragend, oder der MiSTer hat keine Zeit: kein Fehler
  7  was schon da ist, kommt nicht noch einmal, ein getauschtes schon
"""
import io
import json
import os
import shutil
import sys
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(os.path.dirname(HIER), "pc_tools"))
import _harness as H                                        # noqa: E402
import dragend_pc_arbeit as ARB                             # noqa: E402
import dragend_pc_netz as NETZ                              # noqa: E402
fm = H.fm
import fe.art as A                                          # noqa: E402
import fe.mini_neu as MN                                    # noqa: E402
import fe.verwaltung as VW                                  # noqa: E402
from PIL import Image                                       # noqa: E402

fails = []
TMP = tempfile.mkdtemp(prefix="b499_")


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:400]) if not cond else ""))
    if not cond:
        fails.append(label)


def png(farbe):
    r = io.BytesIO()
    Image.new("RGB", (300, 400), farbe).save(r, "PNG")
    return r.getvalue()


HD, SD = os.path.join(TMP, "art_hd"), os.path.join(TMP, "art")
ROMS = os.path.join(TMP, "games", "SNES")
for o in (os.path.join(HD, "SNES"), SD, ROMS):
    os.makedirs(o)
for i in range(5):
    with open(os.path.join(HD, "SNES", "Da %d.png" % i), "wb") as f:
        f.write(png((40 * i, 90, 200)))
for n in ["Da %d" % i for i in range(5)] + ["Ohne 0", "Ohne 1"]:
    open(os.path.join(ROMS, n + ".sfc"), "wb").close()
fm.ART_HD = A.ART_HD = HD
fm.ART_BASE = A.ART_BASE = SD
A._art_index_cache.clear()
A.THUMB_CACHE_BASE = fm.THUMB_CACHE_BASE = os.path.join(TMP, "thumb_cache")
A.thumb_cache_modus_setzen(False)
A.thumb_cache_modus_setzen(True)
H.set_screen(1920, 1080)


def spiel(name):
    return (name, "game", (ROMS, name + ".sfc", "SNES", None, (1, "f", 0)))


class Spaet(dict):
    """Das Systemmenue baut sich erst beim Zugriff, das dauert am MiSTer."""
    def __getitem__(self, _k):
        raise AssertionError("das Systemmenue wurde angefasst")
    get = __getitem__


fe = H.make_frontend(page=0)
fe.cats = [
    ("SNES", {"items": [spiel("Da %d" % i) for i in range(5)]
              + [spiel("Ohne 0"), spiel("Ohne 1")], "folders": {}}, "SNES"),
    # dasselbe Spiel noch einmal, etwa unter "Zuletzt gespielt"
    ("SNES", {"items": [spiel("Da 1")], "folders": {}}, "SNES"),
    ("NES", {"items": [spiel("Da 2")], "folders": {}}, "NES"),
    ("System", Spaet(da=1), "SYSTEM")]
kaesten = len(fe.vorbereitungs_kaesten(fe._vorbereitung_geo()))
M = MN.NeueMiniaturen()
M._jpeg = None


def bis_fertig(m, hoechstens=500):
    n = 0
    while m.faellig() and n < hoechstens:
        m.schritt(fe)
        n += 1
    return n


print("Test 1: die Angaben")
for sk, namen in ((None, ["a"]), ("", ["a"]), ("SNES", []), ("SNES", "abc"),
                  ("SNES", [1]), ("SNES", [""]), ("SNES", ["x"] * 2001)):
    try:
        M.wuenschen(sk, namen)
        ok = False
    except ValueError:
        ok = True
    check("abgelehnt: %r %r" % (sk, str(namen)[:12]), ok)
check("danach steht nichts an", not M.faellig() and M.stand() == {
    "da": False, "angefordert": False, "nr": 0}, M.stand())

print("Test 2: der Auftrag")
nr = M.wuenschen("SNES", ["Da 1", "Da 3", "Ohne 0", "Gibt es nicht"])
check("angefordert", M.faellig() and M.stand()["angefordert"]
      and M.stand()["nr"] == nr == 1)
bis_fertig(M)
d = M.laden()
check("genau die zwei mit Cover", sorted(os.path.basename(
    e["p"]) for e in d["cover"]) == ["Da 1.png", "Da 3.png"], d["cover"])
check("jedes in allen Groessen, keine doppelt", kaesten >= 3 and all(
    len({k["k"] for k in e["k"]}) == len(e["k"]) == kaesten
    for e in d["cover"]), d["cover"])
check("der Stand fuer Dragend PC", M.stand()["cover"] == 2 and M.stand()[
    "passt"] and M.stand()["hd"] and not M.stand()["angefordert"], M.stand())
M.wuenschen("NES", ["Da 2"])
bis_fertig(M)
check("das System zaehlt, nicht nur der Name", M.laden()["cover"] == [],
      M.laden())
M.wuenschen("SNES", ["Ohne 1"])
bis_fertig(M)
check("ohne Cover: leerer Auftrag, kein Haengen", M.laden()["cover"] == []
      and not M.faellig())

print("Test 3: kurze Schritte")
M.wuenschen("SNES", ["Da 0", "Da 1", "Da 2", "Da 3", "Da 4"])
uhr = [0.0]


def ticken():
    uhr[0] += 0.02
    return uhr[0]


n = 0
while M.faellig() and n < 100:
    M.schritt(fe, ticken)
    n += 1
check("geht zwischendurch zurueck", 3 <= n < 100 and len(
    M.laden()["cover"]) == 5, n)
M.wuenschen("SNES", ["Da 0", "Da 1"])
M.schritt(fe, ticken)
M.wuenschen("SNES", ["Da 4"])
bis_fertig(M)
check("ein neuer Wunsch loest den alten ab", [os.path.basename(
    e["p"]) for e in M.laden()["cover"]] == ["Da 4.png"])
M.wuenschen("SNES", ["Da 0"])
echt = M._zusammenstellen


def dazwischen(*a):
    for x in echt(*a):
        if x is not None:            # fertig, da kommt der naechste
            M._zusammenstellen = echt
            M.wuenschen("SNES", ["Da 2"])
        yield x


M._zusammenstellen = dazwischen
while M._zusammenstellen is not echt:
    M.schritt(fe)
check("ein Wunsch im letzten Moment geht nicht verloren", M.faellig()
      and M.laden() is None)
bis_fertig(M)
check("und kommt dran", [os.path.basename(e["p"]) for e in M.laden()[
    "cover"]] == ["Da 2.png"])


class Steuerung(object):
    held = "down"


class Halter(object):
    mini_neu = M


M.wuenschen("SNES", ["Da 4"])
alt = fe.inp
fe.inp, fe.verwaltung = Steuerung(), Halter()
check("solange eine Taste gehalten wird, wartet es",
      not fe._mini_neu_faellig())
Steuerung.held = None
check("danach ist es dran", fe._mini_neu_faellig())
echt = fe.cover_ziele
fe.cover_ziele = lambda *_a: 1 / 0
for _ in range(20):
    fe._mini_neu_schritt()
check("geht etwas schief, haengt nichts", not M.faellig()
      and M.laden() is None)
fe.cover_ziele = echt
fe.inp = alt

print("Test 4: Dragend PC dazu")
GEAENDERT = []
SYS = [("Super Nintendo", "SNES", ("SNES",), "SNES", {".sfc": (1, 2, 3)})]
GROSS = os.path.join(TMP, "gross.json")
with open(GROSS, "w") as f:
    f.write("{}")
v = VW.Verwaltung(VW.Bestand(SYS, lambda: [os.path.join(TMP, "games")],
                             art_basen=(HD, SD)), port=0, host="127.0.0.1",
                  pin_fn=lambda: None, geaendert_fn=GEAENDERT.append,
                  auftrag_datei=GROSS)
if os.sep != "/":                    # der Vergleich dort kennt nur "/"
    v.bestand._im_system = lambda sk, p: sk == "SNES" and p.endswith(".sfc")
v.start()
k = NETZ.Klient("127.0.0.1", v._httpd.server_address[1])
try:
    k.mini_neu("SNES", ["Da 0"])
    ok = False
except NETZ.Fehler:
    ok = True
check("noch nicht bereit: sagt nein, statt zu haengen", ok)
v.mini_neu = M
fe.verwaltung = v
aus = threading.Event()
RUHIG = [False]


def hauptschleife():
    while not aus.is_set():
        if not RUHIG[0] and fe._mini_neu_faellig():
            fe._mini_neu_schritt()
        time.sleep(0.002)


threading.Thread(target=hauptschleife, daemon=True).start()


def lauf(was, build=499, warten=None):
    x = ARB.NeuMiniLauf(k, build, was, prozesse=0,
                        uhr=time.perf_counter)
    if warten is not None:
        x.WARTEN = warten
    x.starten()
    x.warten(40)
    return x.stand()


def liegt(name):
    """Wie viele Miniaturen Dragend fuer dieses Spiel findet."""
    A.quelldaten_vergessen()
    geos = fe.vorbereitungs_kaesten(fe._vorbereitung_geo())
    return sum(os.path.exists(A._thumb_cache_path(A._thumb_cache_key(p, b, h)))
               for p, b, h in fe.cover_ziele(spiel(name), "SNES", geos, True))


s = lauf([("SNES", ["Da 0", "Da 1", "Ohne 0"])])
check("alle gerechnet", s["phase"] == "fertig" and s["neu"] == 2 * kaesten
      and not s["fehler"] and not s["spaeter"], s)
check("Dragend findet sie", liegt("Da 0") == liegt("Da 1") == kaesten
      and liegt("Da 2") == 0, (liegt("Da 0"), liegt("Da 1"), liegt("Da 2")))
check("und weiss, dass es neue gibt", GEAENDERT == ["miniaturen"], GEAENDERT)
check("danach ist der Auftrag weg", k.json("GET", "/api/miniaturen?neu=1")[
    "da"] is False)
with open(GROSS) as f:
    check("der grosse Auftrag ist unberuehrt", f.read() == "{}")
s = lauf([("SNES", ["Da 0", "Da 1"])])
check("noch einmal: nichts zu tun", s["neu"] == 0 and s["phase"] == "fertig"
      and not s["spaeter"], s)
ARB.NeuMiniLauf.HAPPEN, alt = 2, ARB.NeuMiniLauf.HAPPEN
s = lauf([("SNES", ["Da %d" % i for i in range(5)])])
ARB.NeuMiniLauf.HAPPEN = alt
check("in mehreren Paeckchen", s["neu"] == 3 * kaesten and all(
    liegt("Da %d" % i) == kaesten for i in range(5)), s)
try:
    k.mini_neu("../x", ["Da 0"])
    ok = False
except NETZ.Fehler as e:
    ok = e.status == 400
check("fremdes System: nein", ok)

print("Test 5: Cover hochladen")
neu = os.path.join(TMP, "neu.png")
with open(neu, "wb") as f:
    f.write(png((250, 20, 20)))
liste = k.cover_stand("SNES")["fehlend"]
rom = [x for x in liste if x["name"] == "Ohne 0"][0]
x = ARB.CoverLauf(k, "SNES", [(neu, rom["pfad"])], 499)
x.starten()
A._art_index_cache.clear()
fm.docs_caches_leeren()
x.warten(40)
s = x.stand()
check("das Cover und seine Miniaturen", s["neu"] == 1 and s["mini"][
    "neu"] == kaesten and liegt("Ohne 0") == kaesten, (s, rom))
check("der Name kommt wie am MiSTer", ARB.name_von(
    "/media/usb0/games/SNES/A.B (Europe).sfc") == "A.B (Europe)"
    and ARB.name_von("C:\\x\\Spiel.zip") == "Spiel")

print("Test 5b: fehlende Cover am PC holen (Dragend PC 2.9)")
import fe.systems as SY                                     # noqa: E402
_alt = SY.download_systeme
SY.download_systeme = lambda: {"SNES": ((), {
    ".sfc": "Nintendo - Super Nintendo Entertainment System"})}
for n in ("Holen 0", "Holen 1", "Gibt es nicht"):
    open(os.path.join(ROMS, n + ".sfc"), "wb").close()
v.bestand.boxart_moeglich = lambda sk: sk == "SNES"
v.profil_fn = lambda: "hd"
NETZ_LOG = []


def netz(url, timeout=0):
    NETZ_LOG.append(url)
    if url.startswith(ARB.COVER.LIBRETRO_BASE) and url.endswith("/"):
        return b'<a href="Holen 0.png"><a href="Holen 1.png">' \
            b'<a href="Ohne 1.png">'
    if url.startswith(ARB.COVER.COVER_HOST):
        if url.endswith("/"):
            return b'<a href="Holen 0.png">'
        return png((9, 200, 9))
    if url.startswith(ARB.COVER.LIBRETRO_BASE) and ".png" in url \
            and "Ohne" not in url:
        return png((200, 200, 9))
    raise OSError("404")


def holen(**kw):
    x = ARB.CoverHolen(k, 499, prozesse=0, holen=netz, **kw)
    x.starten()
    x.warten(60)
    return x


fe.cats[0][1]["items"] += [spiel("Holen 0"), spiel("Holen 1")]
A._art_index_cache.clear()
fm.docs_caches_leeren()
_gea = v.bestand.cover_setzen


def setzen_und_merken(*a, **kw):
    r = _gea(*a, **kw)
    fm.docs_caches_leeren()          # macht sonst die Hauptschleife
    return r


v.bestand.cover_setzen = setzen_und_merken
x = holen(sk="SNES")
s = x.stand()
check("geladen, nicht gefunden, kein Fehler", s["phase"] == "fertig" and (
    s["geladen"], s["nicht_gefunden"], s["fehler"]) == (2, 2, 0), s)
check("die Miniaturen sind gleich dabei", s["mini"]["neu"] == 2 * kaesten
      and liegt("Holen 0") == liegt("Holen 1") == kaesten
      and not s["spaeter"], s)
check("erst der Webhost, was er nicht hat von Libretro",
      not any("Holen%200" in u and u.startswith(ARB.COVER.LIBRETRO_BASE)
              for u in NETZ_LOG) and any(
          "Holen%201" in u and u.startswith(ARB.COVER.LIBRETRO_BASE)
          for u in NETZ_LOG), NETZ_LOG)
with open(GROSS) as f:
    check("kein grosser Auftrag", f.read() == "{}")
s = holen(sk="SNES").stand()
check("noch einmal: nichts zu laden", s["geladen"] == 0
      and s["gesamt"] == 2 and not x.stand().get("fehlertext"), s)
s = holen().stand()
check("alle Systeme", s["sys_gesamt"] == 1 and s["phase"] == "fertig", s)
SY.download_systeme = _alt
nur = []
for sk in ("SNES", None):
    x = ARB.CoverHolen(k, 499, sk)
    x._cover_laden = nur.append
    x._lauf()
check("ein System oder alle", nur == [["SNES"], None], nur)
v.bestand.cover_setzen = _gea

print("Test 6: wenn es nicht geht")
s = lauf([("SNES", ["Da 0"])], build=498)
check("aelteres Dragend: still", s["spaeter"] and s["phase"] == "fertig", s)
RUHIG[0] = True
s = lauf([("SNES", ["Da 0"])], warten=0.6)
check("der MiSTer spielt gerade: gibt auf, ohne Fehler", s["spaeter"]
      and s["phase"] == "fertig", s)


class Anderer(object):
    """Ein zweiter PC hat gleich danach etwas anderes gewuenscht."""
    def mini_neu(self, *_a):
        return 5

    def json(self, *_a):
        return {"nr": 6, "angefordert": False, "da": True, "cover": 1}


x = ARB.NeuMiniLauf(Anderer(), 499, [("SNES", ["Da 0"])], prozesse=0)
x.starten()
x.warten(10)
check("ein anderer PC war schneller: dessen Auftrag bleibt seiner",
      x.stand()["spaeter"] and not x.stand()["fehler"], x.stand())

print("Test 7: was schon da ist, und ein getauschtes Cover")
M.vergessen()
M.wuenschen("SNES", ["Da 0", "Da 1"])
bis_fertig(M)
check("schon gerechnet: steht nicht im Auftrag", M.laden()["cover"] == [],
      M.laden())
bild = os.path.join(HD, "SNES", "Da 1.png")
A._quelldaten(bild)                  # Dragend hat es eben noch gezeigt
with open(bild, "wb") as f:
    f.write(png((1, 2, 3)) + b"anders")
os.utime(bild, (1700000000, 1700000000))
M.wuenschen("SNES", ["Da 0", "Da 1"])
bis_fertig(M)
check("getauscht: alle Groessen neu", [(os.path.basename(e["p"]), len(
    e["k"])) for e in M.laden()["cover"]] == [("Da 1.png", kaesten)],
      M.laden())
RUHIG[0] = False
aus.set()
v.stop()
shutil.rmtree(TMP, ignore_errors=True)
print("\n" + ("ALLES GRUEN" if not fails else "FEHLER: %d" % len(fails)))
sys.exit(bool(fails))
