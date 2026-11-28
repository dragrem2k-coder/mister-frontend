#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sicherung & Umzug und Fehler melden (Build 356).

NUTZERWUNSCH: "Sicherung und Umzug, Fehler melden".

GEPRUEFT WIRD:
  1. Die Regel: was hineingehoert und was nie (Zugangsdaten,
     cover_basis.txt, Zustand dieser Karte, Zwischenspeicher,
     Unterordner, Verweise, zu grosse Dateien, fremde Namen).
  2. Sichern: ZIP mit Verzeichnis, ueber .tmp, eindeutige Namen.
  3. Die Liste: neueste zuerst, kaputte und fremde fehlen, eine
     Sicherung aus einer neueren Fassung wird nicht angeboten.
  4. Zurueckspielen: danach ist es wie damals (auch Schalter, die
     inzwischen dazukamen, sind wieder weg), Zugangsdaten und
     cover_basis.txt bleiben unberuehrt, der vorige Stand ist selbst
     gesichert, fremde Namen in der ZIP werden nie geschrieben, eine
     kaputte Datei aendert gar nichts, von den Vorher-Sicherungen
     bleiben fuenf.
  5. Fehlerbericht: geschwaerzt (RA-Name und -Schluessel, OBS-Passwort,
     passwort=..., ?y=...), alles drin, was es gibt, das Ende langer
     Protokolle, Steckbrief mit Namen statt Inhalten, fuenf bleiben.
  6. Frontend: Menue (Wartung, vor dem Neustart), Vorfuehrung, der
     Bildschirm mit Rueckfrage (seit Build 357 steht in Zeile 1 der
     Schalter fuer die automatische Sicherung, die Sicherungen ab
     Zeile 2), Neustart nur nach dem Zurueckspielen,
     die Seite zum Fehlerbericht - bei 1280x720 und 320x240.
  7. Nie: MiSTers /media/fat/retroachievements.cfg, /media/fat/docs,
     /media/fat/zaparoo.

Ausfuehren:
    python3 tools/test_sicherung.py
"""
import json
import os
import shutil
import sys
import tempfile
import zipfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.sicherung as SI                                # noqa: E402
import fe.fehlerbericht as FB                            # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.vorfuehrung as VF                              # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def lesen(pfad):
    with open(pfad, "rb") as f:
        return f.read()


def schreiben(pfad, daten):
    with open(pfad, "wb") as f:
        f.write(daten if isinstance(daten, bytes) else daten.encode("utf-8"))


def stand(ordner):
    """{name: bytes} aller Dateien direkt im Ordner."""
    raus = {}
    for n in os.listdir(ordner):
        p = os.path.join(ordner, n)
        if os.path.isfile(p) and not os.path.islink(p):
            raus[n] = lesen(p)
    return raus


T = tempfile.mkdtemp(prefix="test_sicherung_")
ORD = os.path.join(T, "frontend")
ZIEL = os.path.join(ORD, "sicherung")
os.makedirs(ORD)


def anlegen():
    shutil.rmtree(ORD)
    os.makedirs(ORD)
    for n, d in (("favorites.json", '["SNES/Mario.sfc"]'),
                 ("bewertungen.json", '{"x": {"spass": 91}}'),
                 ("playtime.json", '{"Mario": 3600}'),
                 ("language", "de"),
                 ("zeitmaschine_aus", ""),
                 ("haupt_stil.txt", "foto"),
                 ("retroachievements.cfg", "Dragrem\nGEHEIMERSCHLUESSEL42\n"),
                 ("stream_config.json", '{"obs_password": "obsgeheim9"}'),
                 ("cover_basis.txt", "/media/usb0/covers"),
                 ("crt_menu_by_frontend", ""),
                 ("setup_wizard_done", ""),
                 ("games_cache.json", "{}"),
                 ("zufallszock_catalog_cache.json", "{}"),
                 ("frontend.py", "print(1)"),
                 ("arcade_tree_cache.pkl", "x"),
                 ("bewertungen.csv", "a;b")):
        schreiben(os.path.join(ORD, n), d)
    os.makedirs(os.path.join(ORD, "art_hd", "SNES"))
    schreiben(os.path.join(ORD, "art_hd", "SNES", "Mario.png"), "png")
    schreiben(os.path.join(ORD, "riesig.json"), b"x" * (SI.MAX_DATEI + 1))
    try:
        os.symlink("/etc/hostname", os.path.join(ORD, "verweis.json"))
    except OSError:
        pass


# ---------------------------------------------------------------------------
print("Test 1: die Regel")
# ---------------------------------------------------------------------------
for n, soll in (("favorites.json", True), ("bewertungen.json", True),
                ("language", True), ("music_enabled", True),
                ("haupt_stil.txt", True), ("kultboy_zuordnung.json", True),
                ("retroachievements.cfg", False),
                ("stream_config.json", False), ("cover_basis.txt", False),
                ("crt_menu_by_frontend", False),
                ("crt_menu_pending_confirm", False),
                ("setup_wizard_done", False), ("core_neu.json", False),
                ("games_cache.json", False), ("art_leer.json", False),
                ("zeitmaschine_jahre.json", False),
                ("zufallszock_catalog_cache.json", False),
                ("frontend.py", False), ("frontend_boot.sh", False),
                ("libdragend.so", False), ("games_cache.pkl", False),
                ("bewertungen.csv", False), ("x.json.tmp", False),
                ("../favorites.json", False), ("sub/x.json", False),
                (".versteckt", False), ("LATEST_BUILD.json", False),
                ("", False), (None, False)):
    check("%-32s %s" % (repr(n), "hinein" if soll else "draussen"),
          SI.gehoert_hinein(n) is soll)
anlegen()
namen = [n for n, _g in SI.dateien(ORD)]
check("dateien(): genau die Nutzerdaten, sortiert",
      namen == ["bewertungen.json", "favorites.json", "haupt_stil.txt",
                "language", "playtime.json", "zeitmaschine_aus"], namen)

# ---------------------------------------------------------------------------
print()
print("Test 2: sichern")
# ---------------------------------------------------------------------------
pfad, n = SI.sichern(ORD, ZIEL, jetzt=1764000000)
check("sechs Dateien gesichert", n == 6, n)
check("Name mit Datum, im Ordner sicherung",
      os.path.dirname(pfad) == ZIEL
      and os.path.basename(pfad).startswith("Dragend_Sicherung_")
      and pfad.endswith(".zip"), pfad)
check("keine .tmp liegen geblieben",
      not [x for x in os.listdir(ZIEL) if x.endswith(".tmp")])
with zipfile.ZipFile(pfad) as z:
    inhalt = sorted(z.namelist())
    m = json.loads(z.read(SI.MANIFEST).decode("utf-8"))
    alle = b"".join(z.read(x) for x in z.namelist())
check("in der ZIP: die sechs und das Verzeichnis",
      inhalt == sorted(namen + [SI.MANIFEST]), inhalt)
check("Verzeichnis: Art, Fassung, Build, Datum, Groessen",
      m["art"] == SI.ART and m["fassung"] == SI.FASSUNG and m["build"]
      and m["erstellt"] and m["dateien"]["language"] == 2, m)
check("kein Schluessel, kein Passwort in der Sicherung",
      b"GEHEIMERSCHLUESSEL42" not in alle and b"obsgeheim9" not in alle
      and b"Dragrem" not in alle)
pfad2, _n = SI.sichern(ORD, ZIEL, jetzt=1764000000)
check("zweimal in derselben Minute: zweiter Name",
      pfad2 != pfad and pfad2.endswith("_2.zip"), pfad2)
os.remove(pfad2)

# ---------------------------------------------------------------------------
print()
print("Test 3: die Liste")
# ---------------------------------------------------------------------------
neu, _n = SI.sichern(ORD, ZIEL, jetzt=1764100000)
schreiben(os.path.join(ZIEL, "kaputt.zip"), "das ist keine zip")
with zipfile.ZipFile(os.path.join(ZIEL, "fremd.zip"), "w") as z:
    z.writestr("favorites.json", "[]")
with zipfile.ZipFile(os.path.join(ZIEL, "zukunft.zip"), "w") as z:
    z.writestr(SI.MANIFEST, json.dumps({"art": SI.ART, "fassung": 99,
                                        "dateien": {}}))
schreiben(os.path.join(ZIEL, "notiz.txt"), "x")
li = SI.liste(ZIEL)
check("zwei Sicherungen, die neuere zuerst",
      [e["pfad"] for e in li] == [neu, pfad], [e["datei"] for e in li])
check("je Eintrag Datum, Anzahl, Build, kein Vorher",
      li[0]["anzahl"] == 6 and li[0]["erstellt"] and li[0]["build"]
      and li[0]["vorher"] is False)
for name, grund in (("kaputt.zip", "nicht lesbar"),
                    ("fremd.zip", "keine Dragend-Sicherung"),
                    ("zukunft.zip", "neueren")):
    try:
        SI.pruefen(os.path.join(ZIEL, name))
        _g = None
    except SI.SicherungsFehler as e:
        _g = str(e)
    check("%-12s wird abgelehnt: %s" % (name, grund),
          _g is not None and grund in _g, _g)
for x in ("kaputt.zip", "fremd.zip", "zukunft.zip", "notiz.txt"):
    os.remove(os.path.join(ZIEL, x))
os.remove(neu)
check("kein Ordner: leere Liste", SI.liste(os.path.join(T, "fehlt")) == [])

# ---------------------------------------------------------------------------
print()
print("Test 4: zurueckspielen")
# ---------------------------------------------------------------------------
damals = stand(ORD)
schreiben(os.path.join(ORD, "favorites.json"), '["ganz/anders.sfc"]')
schreiben(os.path.join(ORD, "music_enabled"), "")          # neu dazu
os.remove(os.path.join(ORD, "zeitmaschine_aus"))           # weg
schreiben(os.path.join(ORD, "retroachievements.cfg"), "Neu\nNEUERSCHLUESSEL\n")
schreiben(os.path.join(ORD, "cover_basis.txt"), "/media/usb1/neu")
schreiben(os.path.join(ORD, "setup_wizard_done"), "neu")
zwischen = stand(ORD)
erg = SI.zurueckspielen(pfad, ORD, ZIEL, jetzt=1764200000)
jetzt_ = stand(ORD)
check("Ergebnis: 6 geschrieben, 1 entfernt",
      erg["geschrieben"] == 6 and erg["entfernt"] == 1, erg)
for n in ("favorites.json", "zeitmaschine_aus", "language",
          "bewertungen.json", "playtime.json", "haupt_stil.txt"):
    check("%-20s wie damals" % n, jetzt_.get(n) == damals[n])
check("music_enabled (kam spaeter dazu) ist wieder weg",
      "music_enabled" not in jetzt_)
for n in ("retroachievements.cfg", "cover_basis.txt", "setup_wizard_done",
          "games_cache.json", "frontend.py", "crt_menu_by_frontend"):
    check("%-22s unberuehrt" % n, jetzt_.get(n) == zwischen[n])
check("Unterordner unberuehrt",
      os.path.exists(os.path.join(ORD, "art_hd", "SNES", "Mario.png")))
check("keine .tmp im Ordner",
      not [x for x in os.listdir(ORD) if x.endswith(".tmp")])
check("der vorige Stand liegt als Vorher-Sicherung bereit",
      os.path.basename(erg["vorher"]).startswith(SI.PRAEFIX_VORHER)
      and [e["vorher"] for e in SI.liste(ZIEL)].count(True) == 1)
with zipfile.ZipFile(erg["vorher"]) as z:
    vorher_fav = z.read("favorites.json")
    vorher_namen = set(z.namelist())
check("und darin der Stand von eben (mit music_enabled)",
      vorher_fav == b'["ganz/anders.sfc"]' and "music_enabled" in vorher_namen)
erg2 = SI.zurueckspielen(erg["vorher"], ORD, ZIEL, jetzt=1764300000)
check("der Irrtum laesst sich zurueckholen",
      lesen(os.path.join(ORD, "favorites.json")) == b'["ganz/anders.sfc"]'
      and os.path.exists(os.path.join(ORD, "music_enabled"))
      and not os.path.exists(os.path.join(ORD, "zeitmaschine_aus")), erg2)

# Eine boese ZIP: fremde Namen werden nie geschrieben
boese = os.path.join(ZIEL, "boese.zip")
with zipfile.ZipFile(boese, "w") as z:
    z.writestr(SI.MANIFEST, json.dumps({"art": SI.ART, "fassung": 1,
                                        "dateien": {}}))
    z.writestr("favorites.json", "[]")
    z.writestr("retroachievements.cfg", "Boese\nBOESERSCHLUESSEL\n")
    z.writestr("../ausbruch.json", "{}")
    z.writestr("art_hd/SNES/Mario.png", "ueberschrieben")
    z.writestr("frontend.py", "import os")
ra_vorher = lesen(os.path.join(ORD, "retroachievements.cfg"))
erg3 = SI.zurueckspielen(boese, ORD, ZIEL, jetzt=1764400000)
check("boese ZIP: nur favorites.json geschrieben, 4 uebergangen",
      erg3["geschrieben"] == 1 and erg3["uebergangen"] == 4, erg3)
check("kein Ausbruch aus dem Ordner",
      not os.path.exists(os.path.join(T, "ausbruch.json")))
check("Zugangsdaten, Programm und Bilder nicht ueberschrieben",
      lesen(os.path.join(ORD, "retroachievements.cfg")) == ra_vorher
      and lesen(os.path.join(ORD, "frontend.py")) == b"print(1)"
      and lesen(os.path.join(ORD, "art_hd", "SNES", "Mario.png")) == b"png")
os.remove(boese)

# Kaputt: nichts aendert sich, keine Vorher-Sicherung
vorher_stand = stand(ORD)
vorher_liste = len(SI.liste(ZIEL))
kaputt = os.path.join(ZIEL, "Dragend_Sicherung_kaputt.zip")
schreiben(kaputt, b"PK\x03\x04 abgeschnitten")
try:
    SI.zurueckspielen(kaputt, ORD, ZIEL)
    _f = None
except SI.SicherungsFehler as e:
    _f = str(e)
check("kaputte Datei: Fehler mit Grund", _f is not None, _f)
check("... und gar nichts geaendert, keine Vorher-Sicherung",
      stand(ORD) == vorher_stand and len(SI.liste(ZIEL)) == vorher_liste)
os.remove(kaputt)

for i in range(7):
    SI.zurueckspielen(pfad, ORD, ZIEL, jetzt=1765000000 + i * 3600)
check("von den Vorher-Sicherungen bleiben %d" % SI.VORHER_BEHALTEN,
      [e["vorher"] for e in SI.liste(ZIEL)].count(True)
      == SI.VORHER_BEHALTEN)
check("die eigene Sicherung bleibt dabei liegen", os.path.exists(pfad))

# ---------------------------------------------------------------------------
print()
print("Test 5: Fehlerbericht")
# ---------------------------------------------------------------------------
FB_ORD = os.path.join(T, "fb")
os.makedirs(FB_ORD)
_alt = dict((k, getattr(FB, k)) for k in ("ORDNER", "ZIEL", "LOG", "CRASHLOG",
                                          "BENCH", "RA_CFG", "STREAM_CFG"))
FB.ORDNER = FB_ORD
FB.ZIEL = os.path.join(FB_ORD, "fehlerbericht")
FB.LOG = os.path.join(FB_ORD, "frontend.log")
FB.CRASHLOG = os.path.join(FB_ORD, "frontend_crash.log")
FB.BENCH = os.path.join(FB_ORD, "dragend_bench.txt")
FB.RA_CFG = os.path.join(FB_ORD, "retroachievements.cfg")
FB.STREAM_CFG = os.path.join(FB_ORD, "stream_config.json")
schreiben(FB.RA_CFG, "Dragrem\nGEHEIMERSCHLUESSEL42\n")
schreiben(FB.STREAM_CFG, json.dumps({"obs_password": "obsgeheim9"}))
schreiben(os.path.join(FB_ORD, "favorites.json"), '["Mario"]')
schreiben(os.path.join(FB_ORD, "language"), "de")
schreiben(FB.LOG, "12:00:01  START x\n12:00:02  RA: Abruf fuer Dragrem "
          "https://retroachievements.org/API/x.php?z=Dragrem&y="
          "GEHEIMERSCHLUESSEL42&g=1\n12:00:03  OBS password=obsgeheim9 "
          "token: abc123def\n12:00:04  SNES 3670 Spiele, Taste up\n"
          "12:00:05  OBS antwortet: Anmeldung mit obsgeheim9 ok\n")
schreiben(FB.CRASHLOG, "Traceback\n  apikey = 'GEHEIMERSCHLUESSEL42'\n"
          + "x" * (FB.MAX_TEIL + 500) + "\nENDE DES ABSTURZES\n")
schreiben(FB.BENCH, "Dragend Bench 28\nStart 2149 ms\n")
fbpfad, teile = FB.erstellen({"Aufloesung": "1920x1080", "Spiele": 41354},
                             jetzt=1764000000)
check("vier Teile", teile == ["info.txt", "frontend.log",
                              "frontend_crash.log", "dragend_bench.txt"],
      teile)
with zipfile.ZipFile(fbpfad) as z:
    texte = dict((n, z.read(n).decode("utf-8")) for n in z.namelist())
alles = "".join(texte.values())
for geheim in ("GEHEIMERSCHLUESSEL42", "obsgeheim9", "Dragrem", "abc123def"):
    check("geschwaerzt: %s" % geheim, geheim not in alles)
check("Ersatz ist lesbar",
      "<RA-Name>" in texte["frontend.log"]
      and "Anmeldung mit <OBS-Passwort> ok" in texte["frontend.log"]
      and "password=***" in texte["frontend.log"]
      and "token: ***" in texte["frontend.log"]
      and "y=***" in texte["frontend.log"])
check("Gewoehnliches bleibt stehen",
      "SNES 3670 Spiele, Taste up" in texte["frontend.log"]
      and "Start 2149 ms" in texte["dragend_bench.txt"])
check("langes Absturzprotokoll: das Ende, gekuerzt",
      texte["frontend_crash.log"].startswith("--- gekuerzt")
      and texte["frontend_crash.log"].rstrip().endswith("ENDE DES ABSTURZES")
      and len(texte["frontend_crash.log"]) <= FB.MAX_TEIL + 100)
info = texte["info.txt"]
check("Steckbrief: Build, Python, Aufloesung, Bestand, Laufwerke",
      "Build" in info and "Python" in info and "1920x1080" in info
      and "41354" in info and "Laufwerke" in info, info[:300])
check("Steckbrief: Einstellungen nur mit Namen",
      "favorites.json" in info and "language" in info
      and '["Mario"]' not in info
      and "retroachievements.cfg" not in info)
os.remove(FB.BENCH)
os.remove(FB.CRASHLOG)
_p, teile2 = FB.erstellen(jetzt=1764000001)
check("ohne Bench und Absturz: nur, was es gibt",
      teile2 == ["info.txt", "frontend.log"], teile2)
for i in range(7):
    FB.erstellen(jetzt=1764000100 + i)
check("es bleiben %d Berichte" % FB.BEHALTEN,
      len(os.listdir(FB.ZIEL)) == FB.BEHALTEN, os.listdir(FB.ZIEL))
check("ohne RA-Datei: kein Fehler",
      FB.schwaerzen("x", []) == "x")
for k, v in _alt.items():
    setattr(FB, k, v)

# ---------------------------------------------------------------------------
print()
print("Test 6: im Frontend")
# ---------------------------------------------------------------------------
wartung = MENU.system_items()["folders"][fm.t("sys_group_maintenance")]
kinds = [k for _l, k, _a in wartung["items"]]
check("Wartung: Sicherung und Fehler melden, vor dem Neustart",
      "sicherung" in kinds and "fehlerbericht" in kinds
      and kinds.index("sicherung") < kinds.index("fehlerbericht")
      < kinds.index("reboot"), kinds)
check("in der Vorfuehrung einer Gruppe zugeordnet",
      VF.gruppe_von("sicherung") and VF.gruppe_von("fehlerbericht"))
fq = open(fm.__file__, encoding="utf-8").read()
_i = fq.index('elif kind == "sicherung":')
_ast = fq[_i:fq.index('elif kind == "fehlerbericht":', _i)]
check("verdrahtet, Neustart NUR nach dem Zurueckspielen",
      'if _sich == "neustart":' in _ast and 'os.system("sync; reboot")' in _ast
      and 'elif kind == "fehlerbericht":' in fq)


class Skript(object):
    def __init__(self, echt, tasten):
        self.echt = echt
        self.tasten = list(tasten)

    def __getattr__(self, n):
        return getattr(self.echt, n)

    def read_action(self, timeout=None):
        if self.tasten:
            return self.tasten.pop(0)
        return None


shutil.rmtree(SI.ORDNER, ignore_errors=True)
os.makedirs(SI.ORDNER)
schreiben(os.path.join(SI.ORDNER, "favorites.json"), '["eins"]')
schreiben(os.path.join(SI.ORDNER, "retroachievements.cfg"), "N\nKEY12345\n")
fe = H.make_frontend(page=0)
echt = fe.inp


def bildschirm(tasten):
    fe.inp = Skript(echt, tasten)
    try:
        return fe.sicherung_bildschirm(), list(fe.inp.tasten)
    finally:
        fe.inp = echt


erg, rest = bildschirm(["ok", "back"])
check("A auf 'Jetzt sichern' legt eine Sicherung an",
      erg is None and len(SI.liste()) == 1, SI.liste())
schreiben(os.path.join(SI.ORDNER, "favorites.json"), '["zwei"]')
erg, rest = bildschirm(["down", "down", "ok", "back", "back"])
check("A, dann B: Rueckfrage abgebrochen, nichts zurueckgespielt",
      erg is None and lesen(os.path.join(SI.ORDNER, "favorites.json"))
      == b'["zwei"]' and rest == [])
erg, rest = bildschirm(["down", "down", "ok", "up", "down", "ok",
                        "back"])
check("Zeile gewechselt: die Rueckfrage gilt nicht mehr",
      erg is None and lesen(os.path.join(SI.ORDNER, "favorites.json"))
      == b'["zwei"]')
erg, rest = bildschirm(["down", "down", "ok", "ok"])
check("zweimal A: zurueckgespielt, Rueckgabe 'neustart'",
      erg == "neustart"
      and lesen(os.path.join(SI.ORDNER, "favorites.json")) == b'["eins"]')
check("... Zugangsdaten unberuehrt",
      lesen(os.path.join(SI.ORDNER, "retroachievements.cfg"))
      == b"N\nKEY12345\n")
fe.inp = Skript(echt, [])
try:
    _r = fe.sicherung_bildschirm()
    _ok = _r is None
except Exception as e_:                                  # noqa: BLE001
    _ok = e_
fe.inp = echt
check("klemmende Eingabe: der Bildschirm gibt auf", _ok is True, _ok)
schreiben(FB.LOG, "12:00 Test KEY12345\n")
schreiben(FB.RA_CFG, "N\nKEY12345\n")
_p = fe.fehlerbericht_erstellen()
with zipfile.ZipFile(_p) as z:
    _t = "".join(z.read(n).decode("utf-8") for n in z.namelist())
check("Fehlerbericht aus dem Frontend: liegt im (umgeleiteten) Ordner, "
      "geschwaerzt", _p and _p.startswith(FB.ZIEL)
      and "KEY12345" not in _t and "Kategorien" in _t)
for b_, h_ in ((1280, 720), (320, 240)):
    H.set_screen(b_, h_)
    f2 = H.make_frontend(page=0)
    f2.inp = Skript(f2.inp, ["down", "down", "back"])
    try:
        f2.sicherung_bildschirm()
        f2.fehlerbericht_erstellen()
        _ok = True
    except Exception as e_:                              # noqa: BLE001
        _ok = e_
    check("gezeichnet bei %dx%d" % (b_, h_), _ok is True, _ok)
H.set_screen(1280, 720)

# ---------------------------------------------------------------------------
print()
print("Test 7: nie angefasst")
# ---------------------------------------------------------------------------
for mod in (SI, FB):
    q = open(mod.__file__, encoding="utf-8").read()
    code = "\n".join(z for z in q.splitlines()
                     if not z.strip().startswith("#"))
    doc_ende = code.index('"""', code.index('"""') + 3) + 3
    code = code[doc_ende:]
    for verboten in ('"/media/fat/retroachievements.cfg"', "/media/fat/docs",
                     "/media/fat/zaparoo", "MiSTer.ini"):
        check("%-14s nennt %s nicht" % (os.path.basename(mod.__file__),
                                        verboten), verboten not in code)
check("die Sicherung liegt im Frontend-Ordner",
      SI.ZIEL.endswith("sicherung") and os.path.dirname(SI.ZIEL) == SI.ORDNER)

shutil.rmtree(T, ignore_errors=True)
print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f in fails:
        print("   - " + f)
    sys.exit(1)
print("ALLES GRUEN")
