#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Update mit Rueckfall und automatische Sicherung (Build 357).

NUTZERWUNSCH (Vorschlaege nach Build 356): "Punkt 2 machen wir, Punkt 3
auch" - 2: einmal je Woche und vor jedem Update laeuft "Sicherung &
Umzug" von selbst; 3: laeuft ein neuer Build nicht, kommt mit einem
Menuepunkt der vorige zurueck.

GEPRUEFT WIRD:
  1. Die Regel fuer Programmdateien (gueltige Namen).
  2. Was gesichert wird: genau die Programmdateien, nichts vom Nutzer.
  3. Sichern: einmal je Build, ohne .tmp, "nichts installiert".
  4. Liste, "die vorige", nur drei bleiben.
  5. Zurueckholen: Inhalt wie damals, Daten unberuehrt, __pycache__ weg,
     Skripte ausfuehrbar, die zurueckgeholte wird beim Aufraeumen
     geschont; fremde/kaputte Dateien aendern nichts.
  6. Der Aufruf von aussen (python3 fe/rueckfall.py ...), ohne Paket fe.
  7. Der Notweg Scripts/Frontend_Rueckfall.sh (bash, ohne Neustart).
  8. Die Installer sichern vor dem Kopieren, mit dem neuen Paket, und
     brechen dabei nie ab. Die Deinstallation kennt das neue Skript.
  9. Die automatische Sicherung: jede Woche (nicht bei falscher Uhr,
     nicht doppelt), vor Updates, Schalter, Grenzen, von Hand
     Gesichertes bleibt.
 10. Im Frontend: Menue, Vorfuehrung, beide Bildschirme, die Arbeit im
     Hintergrund nur in Ruhe und nicht beim Bench.
 11. Nie angefasst: MiSTers retroachievements.cfg, docs, zaparoo,
     MiSTer.ini.

Ausfuehren:
    python3 tools/test_rueckfall.py
"""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import zipfile

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
import _harness as H                                     # noqa: E402
import fe.rueckfall as RF                                # noqa: E402
import fe.sicherung as SI                                # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.vorfuehrung as VF                              # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def schreiben(pfad, daten):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(daten if isinstance(daten, bytes) else daten.encode("utf-8"))


def lesen(pfad):
    with open(pfad, "rb") as f:
        return f.read()


T = tempfile.mkdtemp(prefix="test_rueckfall_")
ORD = os.path.join(T, "frontend")
SCR = os.path.join(T, "Scripts")
ZIEL = os.path.join(ORD, "rueckfall")
NUTZER = {"favorites.json": '["Mario"]', "games_cache.json": "{}",
          "retroachievements.cfg": "N\nKEY\n", "music/lied.mp3": "mp3",
          "sysart/SNES.art": "art", "sicherung/x.zip": "zip"}


def installieren(build, ordner=ORD, scripts=SCR, extra_fe=()):
    """Eine Fassung "installieren": Programmdateien mit dem Build im
    Inhalt, Nutzerdaten bleiben."""
    schreiben(os.path.join(ordner, "frontend.py"), "# frontend %s\n" % build)
    schreiben(os.path.join(ordner, "frontend_boot.sh"), "#!/bin/sh\n# %s\n" % build)
    schreiben(os.path.join(ordner, "stream_overlay.html"), "<p>%s</p>" % build)
    schreiben(os.path.join(ordner, "rainwave.py"), "# rw %s\n" % build)
    schreiben(os.path.join(ordner, "libdragend.so"), b"ELF" + build.encode())
    schreiben(os.path.join(ordner, "libdragend_neon.so"), b"NEON" + build.encode())
    schreiben(os.path.join(ordner, "LATEST_BUILD.json"),
              json.dumps({"build_id": build}) + "\n")
    for n in ("art.py", "menu.py") + tuple(extra_fe):
        schreiben(os.path.join(ordner, "fe", n), "# fe/%s %s\n" % (n, build))
    for n in ("Frontend_Install.sh", "Frontend_Rueckfall.sh"):
        schreiben(os.path.join(scripts, n), "#!/bin/bash\n# %s %s\n" % (n, build))


def nutzer_anlegen(ordner=ORD, scripts=SCR):
    for n, d in NUTZER.items():
        schreiben(os.path.join(ordner, n), d)
    schreiben(os.path.join(ordner, "fe", "__pycache__", "art.cpython-39.pyc"), "pyc")
    schreiben(os.path.join(ordner, "__pycache__", "x.pyc"), "pyc")
    schreiben(os.path.join(scripts, "update_all.sh"), "# fremd\n")
    schreiben(os.path.join(scripts, "mein_skript.sh"), "# nutzer\n")


# ---------------------------------------------------------------------------
print("Test 1: die Regel fuer Programmdateien")
# ---------------------------------------------------------------------------
for n, soll in (("frontend/frontend.py", True), ("frontend/frontend_boot.sh", True),
                ("frontend/stream_overlay.html", True),
                ("frontend/libdragend.so", True), ("frontend/LATEST_BUILD.json", True),
                ("frontend/fe/art.py", True), ("Scripts/Frontend_Install.sh", True),
                ("frontend/favorites.json", False), ("frontend/games_cache.json", False),
                ("frontend/retroachievements.cfg", False),
                ("frontend/fe/__pycache__/art.pyc", False),
                ("frontend/fe/sub/x.py", False), ("frontend/../x.py", False),
                ("frontend/sysart/SNES.art", False), ("Scripts/x.txt", False),
                ("Scripts/../x.sh", False), ("frontend/.x.py", False),
                ("/media/fat/frontend/frontend.py", False), ("", False),
                (None, False)):
    check("%-36s %s" % (repr(n), "ja" if soll else "nein"), RF.gueltig(n) is soll)

# ---------------------------------------------------------------------------
print()
print("Test 2: was gesichert wird")
# ---------------------------------------------------------------------------
installieren("2026-11-28-356")
nutzer_anlegen()
try:
    os.symlink(os.path.join(ORD, "frontend.py"), os.path.join(ORD, "verweis.py"))
except OSError:
    pass
arcs = [a for a, _p in RF.programmdateien(ORD, SCR)]
check("genau die Programmdateien, sortiert", arcs == sorted([
    "frontend/frontend.py", "frontend/frontend_boot.sh",
    "frontend/stream_overlay.html", "frontend/rainwave.py",
    "frontend/libdragend.so", "frontend/libdragend_neon.so",
    "frontend/LATEST_BUILD.json", "frontend/fe/art.py", "frontend/fe/menu.py",
    "Scripts/Frontend_Install.sh", "Scripts/Frontend_Rueckfall.sh"]), arcs)
arcs2 = [a for a, _p in RF.programmdateien(ORD, SCR, ["Frontend_Install.sh",
                                                      "fehlt.sh"])]
check("mit Skriptnamen des Pakets: nur diese (fehlende fallen weg)",
      [a for a in arcs2 if a.startswith("Scripts/")] == ["Scripts/Frontend_Install.sh"])
check("installiert() liest LATEST_BUILD.json", RF.installiert(ORD) == "2026-11-28-356")
check("installiert() ohne Datei: ?", RF.installiert(os.path.join(T, "leer")) == "?")

# ---------------------------------------------------------------------------
print()
print("Test 3: sichern")
# ---------------------------------------------------------------------------
pfad, grund = RF.sichern(ORD, SCR, ZIEL, jetzt=1764300000)
check("gesichert, Name mit Build",
      grund == "gesichert" and os.path.basename(pfad)
      == "Dragend_Programm_2026-11-28-356.zip", (pfad, grund))
with zipfile.ZipFile(pfad) as z:
    namen = sorted(z.namelist())
    m = json.loads(z.read(RF.MANIFEST).decode("utf-8"))
check("in der ZIP: Programm und Verzeichnis, nichts vom Nutzer",
      namen == sorted(arcs + [RF.MANIFEST]), namen)
check("Verzeichnis: Art, Fassung, Build, Datum",
      m["art"] == RF.ART and m["fassung"] == 1
      and m["build"] == "2026-11-28-356" and m["erstellt"])
check("keine .tmp", not [n for n in os.listdir(ZIEL) if ".tmp" in n])
check("ein zweites Mal: schon gesichert",
      RF.sichern(ORD, SCR, ZIEL) == (None, "schon gesichert"))
check("ohne frontend.py: nichts installiert",
      RF.sichern(os.path.join(T, "leer"), SCR, os.path.join(T, "leer_rf"))
      == (None, "nichts installiert"))

# ---------------------------------------------------------------------------
print()
print("Test 4: Liste, die vorige, nur drei bleiben")
# ---------------------------------------------------------------------------
installieren("2026-11-29-357")
RF.sichern(ORD, SCR, ZIEL, jetzt=1764400000)
li = RF.liste(ZIEL)
check("zwei Fassungen, die neuere zuerst",
      [e["build"] for e in li] == ["2026-11-29-357", "2026-11-28-356"], li)
check("die vorige ist 356", (RF.kandidat(ORD, ZIEL) or {}).get("build")
      == "2026-11-28-356")
for i, b in enumerate(("2026-11-30-358", "2026-12-01-359")):
    installieren(b)
    RF.sichern(ORD, SCR, ZIEL, jetzt=1764500000 + i * 100000)
li = RF.liste(ZIEL)
check("es bleiben %d, die aelteste ist weg" % RF.BEHALTEN,
      [e["build"] for e in li] == ["2026-12-01-359", "2026-11-30-358",
                                   "2026-11-29-357"], [e["build"] for e in li])
schreiben(os.path.join(ZIEL, "Dragend_Programm_kaputt.zip"), "keine zip")
check("eine kaputte Datei fehlt in der Liste", len(RF.liste(ZIEL)) == 3)
os.remove(os.path.join(ZIEL, "Dragend_Programm_kaputt.zip"))

# ---------------------------------------------------------------------------
print()
print("Test 5: zurueckholen")
# ---------------------------------------------------------------------------
installieren("2026-12-02-360", extra_fe=("neu.py",))   # nicht gesichert
nutzer_vorher = dict((n, lesen(os.path.join(ORD, n))) for n in NUTZER)
ziel_e = [e for e in RF.liste(ZIEL) if e["build"] == "2026-11-29-357"][0]
erg = RF.zurueckholen(ziel_e["pfad"], ORD, SCR, ZIEL, jetzt=1764900000)
check("Ergebnis: Build 357, 11 Dateien",
      erg["build"] == "2026-11-29-357" and erg["geschrieben"] == 11, erg)
check("Programm wie damals",
      lesen(os.path.join(ORD, "frontend.py")) == b"# frontend 2026-11-29-357\n"
      and lesen(os.path.join(ORD, "fe", "art.py")) == b"# fe/art.py 2026-11-29-357\n"
      and lesen(os.path.join(SCR, "Frontend_Install.sh")).endswith(b"2026-11-29-357\n")
      and RF.installiert(ORD) == "2026-11-29-357")
check("Daten des Nutzers unberuehrt",
      all(lesen(os.path.join(ORD, n)) == d for n, d in nutzer_vorher.items()))
check("fremde Skripte unberuehrt",
      lesen(os.path.join(SCR, "mein_skript.sh")) == b"# nutzer\n")
check("__pycache__ weg",
      not os.path.exists(os.path.join(ORD, "__pycache__"))
      and not os.path.exists(os.path.join(ORD, "fe", "__pycache__")))
check("Skripte ausfuehrbar",
      os.stat(os.path.join(ORD, "frontend_boot.sh")).st_mode & stat.S_IXUSR)
check("keine Zwischendateien",
      not [n for r, _d, fs in os.walk(T) for n in fs if "__rueckfall__" in n])
check("die Fassung von eben (360) ist gesichert",
      erg["vorher"] and "2026-12-02-360" in erg["vorher"])
li = [e["build"] for e in RF.liste(ZIEL)]
check("aufgeraeumt, aber die zurueckgeholte geschont: 357, 360, 359",
      li == ["2026-11-29-357", "2026-12-02-360", "2026-12-01-359"], li)
check("die vorige ist jetzt die, von der man kam (360)",
      (RF.kandidat(ORD, ZIEL) or {}).get("build") == "2026-12-02-360")
check("neu hinzugekommene fe-Datei bleibt liegen (stoert die alte nicht)",
      os.path.exists(os.path.join(ORD, "fe", "neu.py")))

# fremde und kaputte Dateien aendern nichts
stand = dict((os.path.join(r, n), lesen(os.path.join(r, n)))
             for r, _d, fs in os.walk(T) for n in fs)


def boese(name, inhalt, manifest=None):
    p = os.path.join(T, name)
    with zipfile.ZipFile(p, "w") as z:
        z.writestr(RF.MANIFEST, json.dumps(manifest or {
            "art": RF.ART, "fassung": 1, "build": "x",
            "dateien": {"frontend/frontend.py": 1}}))
        for n, d in inhalt.items():
            z.writestr(n, d)
    return p


for name, inhalt, manifest, grund in (
        ("ausbruch.zip", {"frontend/frontend.py": "x", "frontend/../boese.py": "x"}, None, "fremder Inhalt"),
        ("nutzer.zip", {"frontend/frontend.py": "x", "frontend/favorites.json": "[]"}, None, "fremder Inhalt"),
        ("ohne.zip", {"frontend/fe/art.py": "x"}, None, "unvollstaendig"),
        ("zukunft.zip", {"frontend/frontend.py": "x"},
         {"art": RF.ART, "fassung": 9, "dateien": {"frontend/frontend.py": 1}}, "neueren"),
        ("fremd.zip", {"frontend/frontend.py": "x"}, {"art": "anderes", "dateien": {}}, "keine Dragend")):
    p = boese(name, inhalt, manifest)
    try:
        RF.zurueckholen(p, ORD, SCR, ZIEL)
        g = None
    except RF.RueckfallFehler as e:
        g = str(e)
    check("%-12s abgelehnt (%s)" % (name, grund), g is not None and grund in g, g)
schreiben(os.path.join(T, "kaputt.zip"), b"PK\x03\x04 abgeschnitten")
try:
    RF.zurueckholen(os.path.join(T, "kaputt.zip"), ORD, SCR, ZIEL)
    g = None
except RF.RueckfallFehler as e:
    g = str(e)
check("kaputte ZIP abgelehnt", g is not None, g)
for n in ("ausbruch.zip", "nutzer.zip", "ohne.zip", "zukunft.zip", "fremd.zip", "kaputt.zip"):
    os.remove(os.path.join(T, n))
neu_stand = dict((os.path.join(r, n), lesen(os.path.join(r, n)))
                 for r, _d, fs in os.walk(T) for n in fs)
check("... und dabei gar nichts geaendert (auch keine Sicherung)",
      neu_stand == stand)

# ---------------------------------------------------------------------------
print()
print("Test 6: der Aufruf von aussen")
# ---------------------------------------------------------------------------
Q = os.path.join(T, "paket")
shutil.copytree(os.path.join(_REPO, "frontend", "fe"), os.path.join(Q, "frontend", "fe"),
                ignore=shutil.ignore_patterns("__pycache__"))
os.makedirs(os.path.join(Q, "Scripts"))
for n in ("Frontend_Install.sh", "Frontend_Rueckfall.sh"):
    shutil.copy(os.path.join(_REPO, "Scripts", n), os.path.join(Q, "Scripts", n))
O2 = os.path.join(T, "geraet", "frontend")
S2 = os.path.join(T, "geraet", "Scripts")
installieren("2026-11-28-356", O2, S2)
schreiben(os.path.join(O2, "favorites.json"), '["Mario"]')
schreiben(os.path.join(O2, "retroachievements.cfg"), "N\nKEY\n")
rf_neu = os.path.join(Q, "frontend", "fe", "rueckfall.py")


def aufruf(*args, cwd=None):
    r = subprocess.run([sys.executable, "-I", rf_neu] + list(args),
                       capture_output=True, text=True, timeout=120, cwd=cwd or T)
    return r.returncode, r.stdout + r.stderr


rc, aus = aufruf("vor-update", "--frontend", O2, "--scripts", S2, "--quelle", Q)
check("vor-update: Rueckgabe 0", rc == 0, aus)
li2 = RF.liste(os.path.join(O2, "rueckfall"))
check("vor-update: Programm 356 gesichert, Skripte nach dem Paket",
      [e["build"] for e in li2] == ["2026-11-28-356"]
      and sorted(n for n in zipfile.ZipFile(li2[0]["pfad"]).namelist()
                 if n.startswith("Scripts/"))
      == ["Scripts/Frontend_Install.sh", "Scripts/Frontend_Rueckfall.sh"], aus)
us = SI.liste(os.path.join(O2, "sicherung"))
check("vor-update: Einstellungen gesichert (vor Update), ohne Schluessel",
      len(us) == 1 and us[0]["art"] == "update"
      and "retroachievements.cfg" not in zipfile.ZipFile(us[0]["pfad"]).namelist(), us)
rc, aus = aufruf("vor-update", "--frontend", O2, "--scripts", S2, "--quelle", Q)
check("vor-update zweimal: Programm schon gesichert, Rueckgabe 0",
      rc == 0 and "schon gesichert" in aus, aus)
open(os.path.join(O2, SI.AUTO_AUS), "w").close()
n_vorher = len(SI.liste(os.path.join(O2, "sicherung")))
rc, aus = aufruf("vor-update", "--frontend", O2, "--scripts", S2, "--quelle", Q)
check("automatische Sicherung aus: keine Einstellungen gesichert",
      rc == 0 and len(SI.liste(os.path.join(O2, "sicherung"))) == n_vorher
      and "automatische Sicherung aus" in aus, aus)
os.remove(os.path.join(O2, SI.AUTO_AUS))
rc, aus = aufruf("zeigen", "--frontend", O2, "--scripts", S2)
check("zeigen ohne fruehere Fassung: Rueckgabe 3", rc == 3, aus)
installieren("2026-11-29-357", O2, S2)
rc, aus = aufruf("zeigen", "--frontend", O2, "--scripts", S2)
check("zeigen: nennt beide Builds, Rueckgabe 0",
      rc == 0 and "2026-11-29-357" in aus and "2026-11-28-356" in aus, aus)
rc, aus = aufruf("unsinn")
check("falscher Befehl: Rueckgabe 2 mit Hilfe", rc == 2 and "Aufruf" in aus)
rc, aus = aufruf("vor-update", "--frontend", os.path.join(T, "nirgends"),
                 "--scripts", S2, "--quelle", Q)
check("vor-update ohne Installation: kein Abbruch", rc == 0, aus)

# ---------------------------------------------------------------------------
print()
print("Test 7: der Notweg Scripts/Frontend_Rueckfall.sh")
# ---------------------------------------------------------------------------
SKRIPT = os.path.join(_REPO, "Scripts", "Frontend_Rueckfall.sh")
shutil.copytree(os.path.join(Q, "frontend", "fe"), os.path.join(O2, "fe"),
                dirs_exist_ok=True)
installieren("2026-11-29-357", O2, S2)       # das Paket-fe gilt als 357


def notweg(antwort):
    env = dict(os.environ, DRAGEND_FRONTEND_DIR=O2, DRAGEND_SCRIPTS_DIR=S2,
               DRAGEND_KEIN_NEUSTART="1", DRAGEND_ANTWORT=antwort)
    r = subprocess.run(["bash", SKRIPT], capture_output=True, text=True,
                       timeout=120, env=env)
    return r.returncode, r.stdout + r.stderr


rc, aus = notweg("x")
check("andere Taste: abgebrochen, nichts geaendert",
      rc == 0 and "Abgebrochen" in aus
      and RF.installiert(O2) == "2026-11-29-357", aus)
rc, aus = notweg("j")
check("J: Build 356 ist zurueck, kein Neustart im Pruefstand",
      rc == 0 and RF.installiert(O2) == "2026-11-28-356"
      and "Pruefstand: kein Neustart" in aus
      and lesen(os.path.join(O2, "favorites.json")) == b'["Mario"]', aus)
check("die neue Fassung (357) liegt jetzt als Sicherung bereit",
      any(e["build"] == "2026-11-29-357" for e in RF.liste(os.path.join(O2, "rueckfall"))))
check("das Skript fasst keinen Neustart an, solange der Schalter gesetzt ist",
      "DRAGEND_KEIN_NEUSTART" in open(SKRIPT).read())
leer_o = os.path.join(T, "leer_geraet", "frontend")
shutil.copytree(os.path.join(Q, "frontend", "fe"), os.path.join(leer_o, "fe"))
installieren("2026-11-29-357", leer_o, os.path.join(T, "leer_geraet", "Scripts"))
env = dict(os.environ, DRAGEND_FRONTEND_DIR=leer_o,
           DRAGEND_SCRIPTS_DIR=os.path.join(T, "leer_geraet", "Scripts"),
           DRAGEND_KEIN_NEUSTART="1", DRAGEND_ANTWORT="j")
r = subprocess.run(["bash", SKRIPT], capture_output=True, text=True, timeout=60, env=env)
check("ohne fruehere Fassung: sagt es, Rueckgabe 0",
      r.returncode == 0 and "noch keine fruehere Fassung" in r.stdout, r.stdout)
env["DRAGEND_FRONTEND_DIR"] = os.path.join(T, "gar_nichts")
r = subprocess.run(["bash", SKRIPT], capture_output=True, text=True, timeout=60, env=env)
check("ohne rueckfall.py: erklaert den Weg von Hand, Rueckgabe 1",
      r.returncode == 1 and "von Hand" in r.stdout, r.stdout)
r = subprocess.run(["bash", "-n", SKRIPT], capture_output=True, text=True)
check("bash -n: keine Syntaxfehler", r.returncode == 0, r.stderr)

# ---------------------------------------------------------------------------
print()
print("Test 8: die Installer")
# ---------------------------------------------------------------------------
for name, kopier in (("Frontend_Install.sh", 'cp -f "$SRC_DIR"/frontend/*.py'),
                     ("Frontend_Install_Remote.sh", 'cp -f "$SRC_DIR"/frontend/*.py'),
                     ("Frontend_Install_Offline.sh", '"$SRC"/frontend/*.py')):
    q = open(os.path.join(_REPO, "Scripts", name), encoding="utf-8").read()
    i = q.find("fe/rueckfall.py\" vor-update")
    check("%-28s sichert vor dem Kopieren" % name,
          0 < i < q.find(kopier), (i, q.find(kopier)))
    block = q[q.index("# --- Build 357: vor dem Update sichern"):]
    block = block[:block.index("\nfi\n") + 4]
    check("%-28s mit dem neuen Paket, bricht nie ab" % name,
          '/frontend/fe/rueckfall.py" vor-update' in block
          and "|| echo" in block and "exit" not in block
          and '[ -f "$FRONTEND_DIR/frontend.py" ]' in block)
    # Den Block wirklich laufen lassen - gegen ein Geraet mit 357.
    o3 = os.path.join(T, "inst_" + name, "frontend")
    s3 = os.path.join(T, "inst_" + name, "Scripts")
    installieren("2026-11-29-357", o3, s3)
    var = "SRC" if "Offline" in name else "SRC_DIR"
    env = dict(os.environ, FRONTEND_DIR=o3, SCRIPTS_DIR=s3)
    env[var] = Q
    r = subprocess.run(["bash", "-c", block], capture_output=True, text=True,
                       timeout=120, env=env)
    check("%-28s Block laeuft: 357 gesichert" % name,
          r.returncode == 0 and [e["build"] for e in RF.liste(os.path.join(o3, "rueckfall"))]
          == ["2026-11-29-357"], r.stdout + r.stderr)
un = open(os.path.join(_REPO, "Scripts", "Frontend_Uninstall.sh"), encoding="utf-8").read()
check("die Deinstallation entfernt auch Frontend_Rueckfall.sh",
      "Frontend_Rueckfall.sh" in un)

# ---------------------------------------------------------------------------
print()
print("Test 9: die automatische Sicherung")
# ---------------------------------------------------------------------------
A = os.path.join(T, "auto", "frontend")
AZ = os.path.join(A, "sicherung")
schreiben(os.path.join(A, "favorites.json"), "[]")
schreiben(os.path.join(A, "language"), "de")
TAG = 24 * 3600
t0 = 1764300000
check("art(): hand, auto, update, vorher",
      [SI.art(n) for n in ("Dragend_Sicherung_x.zip", "Dragend_Auto_x.zip",
                           "Dragend_vor_Update_x.zip",
                           "Dragend_vor_Zurueckspielen_x.zip")]
      == ["hand", "auto", "update", "vorher"])
check("Vorgabe: an", SI.auto_an(A))
check("Uhr noch nicht gestellt (1970), noch keine Sicherung: keine",
      SI.woechentlich(A, AZ, jetzt=1000) is None and not SI.liste(AZ))
p1 = SI.woechentlich(A, AZ, jetzt=t0)
check("die erste Wochen-Sicherung", p1 and SI.art(os.path.basename(p1)) == "auto", p1)
check("einen Tag spaeter: keine", SI.woechentlich(A, AZ, jetzt=t0 + TAG) is None)
check("sechs Tage spaeter: keine", SI.woechentlich(A, AZ, jetzt=t0 + 6 * TAG) is None)
p2 = SI.woechentlich(A, AZ, jetzt=t0 + 7 * TAG)
check("sieben Tage spaeter: die naechste", p2 and p2 != p1, p2)
check("Uhr nicht gestellt (1970): keine",
      SI.woechentlich(A, AZ, jetzt=1000) is None)
check("Uhr zurueckgesprungen (vor die letzte): keine",
      SI.woechentlich(A, AZ, jetzt=t0 + 3 * TAG) is None)
hand, _n = SI.sichern(A, AZ, jetzt=t0 + 8 * TAG)
for i in range(6):
    SI.woechentlich(A, AZ, jetzt=t0 + (14 + 7 * i) * TAG)
arten = [e["art"] for e in SI.liste(AZ)]
check("von den Wochen-Sicherungen bleiben %d" % SI.AUTO_BEHALTEN,
      arten.count("auto") == SI.AUTO_BEHALTEN, arten)
check("die von Hand bleibt", os.path.exists(hand))
for i in range(5):
    SI.vor_update(A, AZ, jetzt=t0 + (60 + i) * TAG)
arten = [e["art"] for e in SI.liste(AZ)]
check("vor Update: es bleiben %d" % SI.UPDATE_BEHALTEN,
      arten.count("update") == SI.UPDATE_BEHALTEN, arten)
check("umschalten: aus", SI.auto_umschalten(A) is False
      and os.path.exists(os.path.join(A, SI.AUTO_AUS)))
n = len(SI.liste(AZ))
check("aus: keine Wochen- und keine Update-Sicherung",
      SI.woechentlich(A, AZ, jetzt=t0 + 400 * TAG) is None
      and SI.vor_update(A, AZ) is None and len(SI.liste(AZ)) == n)
check("der Schalter gehoert zu den Einstellungen (wird mitgesichert)",
      SI.gehoert_hinein(SI.AUTO_AUS))
check("umschalten: wieder an", SI.auto_umschalten(A) is True)
check("ohne Daten: keine Sicherung",
      SI.woechentlich(os.path.join(T, "auto_leer"), jetzt=t0) is None)
check("'disable' (schaltet Dragend ab) wird nie mitgesichert",
      not SI.gehoert_hinein("disable"))

# ---------------------------------------------------------------------------
print()
print("Test 10: im Frontend")
# ---------------------------------------------------------------------------
wartung = MENU.system_items()["folders"][fm.t("sys_group_maintenance")]
kinds = [k for _l, k, _a in wartung["items"]]
check("Wartung: Sicherung, Rueckfall, Fehler melden, dann Neustart",
      kinds.index("sicherung") < kinds.index("rueckfall")
      < kinds.index("fehlerbericht") < kinds.index("reboot"), kinds)
check("in der Vorfuehrung einer Gruppe zugeordnet", VF.gruppe_von("rueckfall"))
fq = open(fm.__file__, encoding="utf-8").read()
_i = fq.index('elif kind == "rueckfall":')
_ast = fq[_i:fq.index('elif kind == "fehlerbericht":', _i)]
check("verdrahtet, Neustart NUR nach dem Zurueckholen",
      'if _rf == "neustart":' in _ast and 'os.system("sync; reboot")' in _ast)
_haupt = fq[fq.index('        if "--demo" in sys.argv:'):]
check("Auto-Sicherung nur im normalen Betrieb geplant (nach --bench/--show/"
      "--demo, vor run())",
      0 < _haupt.find("_fe._auto_sicherung_planen()") < _haupt.find("_fe.run()")
      and fq.find("_fe._auto_sicherung_planen()") > fq.find('if "--bench" in sys.argv:'))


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


# Ein "Geraet" im umgeleiteten Ordner des Pruefstands
shutil.rmtree(RF.ORDNER, ignore_errors=True)
installieren("2026-11-28-356", RF.ORDNER, RF.SCRIPTS)
RF.sichern()
installieren("2026-11-29-357", RF.ORDNER, RF.SCRIPTS)
RF.sichern()
fe = H.make_frontend(page=0)
echt = fe.inp


def rf_bild(tasten):
    fe.inp = Skript(echt, tasten)
    try:
        return fe.rueckfall_bildschirm(), list(fe.inp.tasten)
    finally:
        fe.inp = echt


# Zeilen: 0 = 357 (installiert), 1 = 356
erg, rest = rf_bild(["ok", "ok", "back"])
check("zweimal A auf der installierten: nichts, nur ein Hinweis",
      erg is None and RF.installiert() == "2026-11-29-357" and rest == [])
erg, rest = rf_bild(["down", "ok", "back", "back"])
check("A, dann B: abgebrochen", erg is None and RF.installiert() == "2026-11-29-357"
      and rest == [])
erg, rest = rf_bild(["down", "ok", "up", "down", "ok", "back"])
check("Zeile gewechselt: die Rueckfrage gilt nicht mehr",
      erg is None and RF.installiert() == "2026-11-29-357")
erg, rest = rf_bild(["down", "ok", "ok"])
check("zweimal A: 356 ist zurueck, Rueckgabe 'neustart'",
      erg == "neustart" and RF.installiert() == "2026-11-28-356")
leer_ziel = RF.ZIEL
shutil.rmtree(os.path.join(RF.ORDNER, "rueckfall"), ignore_errors=True)
try:
    erg, rest = rf_bild(["down", "up", "ok", "back"])
    _ok = erg is None
except Exception as e_:                                  # noqa: BLE001
    _ok = e_
check("ohne gesicherte Fassung: keine Ausnahme", _ok is True, _ok)
fe.inp = Skript(echt, [])
try:
    _ok = fe.rueckfall_bildschirm() is None
except Exception as e_:                                  # noqa: BLE001
    _ok = e_
fe.inp = echt
check("klemmende Eingabe: der Bildschirm gibt auf", _ok is True, _ok)

# Sicherung & Umzug: Zeile 1 schaltet die Automatik
schreiben(os.path.join(SI.ORDNER, "favorites.json"), "[]")
fe.inp = Skript(echt, ["down", "ok", "back"])
fe.sicherung_bildschirm()
check("Sicherung & Umzug: Zeile 1 schaltet die Automatik aus",
      not SI.auto_an())
fe.inp = Skript(echt, ["down", "ok", "back"])
fe.sicherung_bildschirm()
fe.inp = echt
check("... und wieder an", SI.auto_an())

# Die Arbeit im Hintergrund
geplant = []
fe._auto_sicherung_planen = lambda nach=None, versuch=0: geplant.append((nach, versuch))
fe._last_input_time = time.monotonic()
check("eben gedrueckt: verschoben, neu geplant",
      fe._auto_sicherung_lauf() is None
      and geplant == [(fe.AUTO_SICHERUNG_WIEDER, 1)], geplant)
geplant[:] = []
fe._auto_sicherung_lauf(versuch=fe.AUTO_SICHERUNG_VERSUCHE)
check("nach dem letzten Versuch: aufgegeben", geplant == [])
fe._last_input_time = time.monotonic() - 60
for e in SI.liste():
    if e["art"] == "auto":
        os.remove(e["pfad"])
installieren("2026-11-30-358", RF.ORDNER, RF.SCRIPTS)
erg = fe._auto_sicherung_lauf()
check("in Ruhe: Programm 358 und die Wochen-Sicherung",
      erg and erg["programm"] and "2026-11-30-358" in erg["programm"]
      and erg["woche"] and SI.art(os.path.basename(erg["woche"])) == "auto", erg)
erg = fe._auto_sicherung_lauf()
check("gleich noch einmal: nichts doppelt",
      erg == {"programm": None, "woche": None}, erg)
_alt_core = fm.current_core
fm.current_core = lambda: "SNES"
geplant[:] = []
check("ein Spiel laeuft: verschoben",
      fe._auto_sicherung_lauf() is None and len(geplant) == 1)
fm.current_core = _alt_core
for b_, h_ in ((1280, 720), (320, 240)):
    H.set_screen(b_, h_)
    f2 = H.make_frontend(page=0)
    f2.inp = Skript(f2.inp, ["down", "down", "back"])
    try:
        f2.rueckfall_bildschirm()
        f2.inp = Skript(f2.inp.echt, ["down", "down", "back"])
        f2.sicherung_bildschirm()
        _ok = True
    except Exception as e_:                              # noqa: BLE001
        _ok = e_
    check("gezeichnet bei %dx%d" % (b_, h_), _ok is True, _ok)
H.set_screen(1280, 720)

# ---------------------------------------------------------------------------
print()
print("Test 11: nie angefasst")
# ---------------------------------------------------------------------------
for datei in (RF.__file__, SKRIPT):
    q = open(datei, encoding="utf-8").read()
    code = "\n".join(z for z in q.splitlines()
                     if not z.strip().startswith("#"))
    if datei.endswith(".py"):
        code = code[code.index('"""', code.index('"""') + 3) + 3:]
    for verboten in ('/media/fat/retroachievements.cfg', "/media/fat/docs",
                     "/media/fat/zaparoo", "MiSTer.ini"):
        check("%-22s nennt %s nicht" % (os.path.basename(datei), verboten),
              verboten not in code)
rq = open(RF.__file__, encoding="utf-8").read()
check("geloescht wird nur in rueckfall/ (aufraeumen), .tmp und __pycache__",
      rq.count("os.remove(") == 2 and rq.count("shutil.rmtree(") == 1)

shutil.rmtree(T, ignore_errors=True)
print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f in fails:
        print("   - " + f)
    sys.exit(1)
print("ALLES GRUEN")
