#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Das Dragend-OSD als Beta (Build 467): das Paket im Repo, die Frage im
Installer, Einrichten, Aktualisieren, Entfernen und der Hinweis auf ein neueres
Hauptprogramm.

Alles laeuft in einem Wegwerf-Ordner. Die Programme fuer den MiSTer werden
hier nicht gestartet, die Pruefung davor wird ersetzt.

Ausfuehren:
    python3 tools/test_osd_beta_467.py
"""
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, os.path.join(_REPO, "frontend"))
sys.path.insert(0, os.path.join(_REPO, "dragend_osd"))
import fe.osd_paket as P                                 # noqa: E402

PAKET = os.path.join(_REPO, "dragend_osd")
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra != "" and not cond else ""))
    if not cond:
        fails.append(label)


def lies(*teile):
    with open(os.path.join(*teile), "rb") as f:
        return f.read()


def text(*teile):
    return lies(*teile).decode("utf-8")


def schreib(pfad, daten=b""):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(daten)


@contextlib.contextmanager
def geraet(lang="de"):
    """Eine leere Karte: frontend, Scripts, linux, MiSTer, MiSTer.ini"""
    w = tempfile.mkdtemp(prefix="osd467_")
    try:
        ort = P.Ort(w)
        for d in (ort.frontend, ort.scripts, os.path.dirname(ort.startup)):
            os.makedirs(d)
        if lang:
            schreib(os.path.join(ort.frontend, "language"), lang.encode())
        schreib(ort.original, b"x$VER:261203\0y")
        schreib(ort.startup, b"#!/bin/bash\n/media/fat/frontend/"
                             b"frontend_boot.sh &\n# meins \xff\n")
        schreib(ort.ini, b"[MiSTer]\r\nvideo_mode=8\r\n; \xe4\r\n")
        yield ort
    finally:
        shutil.rmtree(w, ignore_errors=True)


def still(fn, *a, **k):
    """-> (Ergebnis, was auf dem Bildschirm stand)"""
    aus = io.StringIO()
    with contextlib.redirect_stdout(aus):
        r = fn(*a, **k)
    return r, aus.getvalue()


def druecker(*folge):
    """Eine Attrappe fuer P.Tasten. Danach kommt nichts mehr."""
    class T:
        offen = []

        def __enter__(self):
            self.rest = list(folge)
            T.offen.append(self)
            return self

        def __exit__(self, *a):
            T.offen.remove(self)

        def holen(self, sek):
            return self.rest.pop(0) if self.rest else None
    return T


class Niemand:
    def __enter__(self):
        raise OSError("kein Bildschirm")

    def __exit__(self, *a):
        pass


def ja(*a):
    return True


# ---------------------------------------------------------------------------
print("Test 1: das Paket im Repo")
# ---------------------------------------------------------------------------
liste = P.dateien(PAKET)
for n in ("MiSTer", "menu.rbf", "menu.rbf.kann", "libzwei.so", "starter",
          "wechsel.sh", "start_frontend.sh", "netplay_wache.sh", "sprache.sh",
          "ini_zeile.py", "zwei_frontend.py", "zweitbild.py", "menue_dazu.py",
          "tafel.py", "flott.py", "weich.py", "effekte.py", "vorfuehr.py",
          "einblenden.py", "schnell.py", "roehre_fein.py", "bench_beide.py",
          "miniaturen_zwei.py", "version.txt", "LIESMICH.txt", "README.txt",
          "quelltext/dragend_osd.patch", "quelltext/menu_rbf.patch",
          "quelltext/starter.c", "quelltext/zwei.c", "quelltext/LICENSE",
          "quelltext/uebersetzen.sh", "quelltext/linken.sh"):
    check("dabei: %s" % n, n in liste)
check("der Unterordner Scripts zaehlt nicht zum Ordner auf der Karte",
      not [n for n in liste if n.startswith("Scripts/")])
check("nichts Uebersetztes und keine Schalter dabei",
      not [n for n in liste if n.endswith(".pyc") or "/" not in n
           and "." not in n and n not in ("MiSTer", "starter")])
check("die sechs Skripte liegen bereit",
      sorted(os.listdir(os.path.join(PAKET, "Scripts"))) == sorted(P.SKRIPTE))
check("aber NICHT unter Scripts/ - von dort kopiert jeder Installer alles",
      not [n for n in os.listdir(os.path.join(_REPO, "Scripts"))
           if n.startswith("Dragend_OSD")])
name, basis = P.fassung(PAKET)
check("version.txt nennt die Beta", name.startswith("Beta "), name)
check("und die Fassung, die im Hauptprogramm steht",
      basis == P.version_von(os.path.join(PAKET, "MiSTer")), basis)
nr = int(name.split()[1])
fuss = b"Dragend OSD-Beta %02d" % nr
check("die Fusszeile im Hauptprogramm passt dazu",
      lies(PAKET, "MiSTer").count(fuss) == 1)
check("die im Patch auch",
      lies(PAKET, "quelltext", "dragend_osd.patch").count(fuss) == 1)
for d in ("LIESMICH.txt", "README.txt"):
    check("%s nennt sie auch" % d, name.upper() in text(PAKET, d)[:80])
attr = text(_REPO, ".gitattributes")
for z in ("*.rbf  binary", "*.so   binary", "dragend_osd/MiSTer   binary",
          "dragend_osd/starter  binary", "*.patch -text"):
    check(".gitattributes: %s" % z, "\n" + z + "\n" in attr)
check("der Patch zur menu.rbf hat noch seine Windows-Zeilenenden",
      b"\r\n" in lies(PAKET, "quelltext", "menu_rbf.patch"))
crlf = [n for n in liste + ["Scripts/" + s for s in P.SKRIPTE]
        if n.endswith((".sh", ".py")) and b"\r" in lies(PAKET, n)]
check("Skripte und Python ohne Windows-Zeilenenden", not crlf, crlf)
fremd = re.compile(rb"192\.168\.|t-online|C:\\Users|/home/[a-z]|discord\.com/"
                   rb"api/webhooks", re.I)
privat = [n for n in liste if fremd.search(lies(PAKET, n))]
check("nichts Privates darin", not privat, privat)

# ---------------------------------------------------------------------------
print()
print("Test 2: alles auch auf Englisch")
# ---------------------------------------------------------------------------
for s in P.SKRIPTE:
    q = text(PAKET, "Scripts", s)
    nackt = [z for z in q.split("\n") if re.search(r'\becho "[A-Za-z]', z)
             and "/media/fat/dragend_osd" not in z]
    check("%s: jeder Satz in beiden Sprachen" % s,
          not nackt and "sprache.sh" in q, nackt)
schalter = ("effekte_aus", "netplay_aus", "flott_aus", "weich_aus",
            "blende_aus", "crt_320", "ohne_vorladen", "ohne_pause",
            "f9_warten", "speicher_langsam", "standbild")
de, en = text(PAKET, "LIESMICH.txt"), text(PAKET, "README.txt")
check("beide Anleitungen nennen dieselben Schalter",
      all(s in de and s in en for s in schalter))
check("beide nennen den Weg zurueck",
      "NOTFALL" in de and "EMERGENCY" in en
      and all("Frontend_OSD_Beta" in x for x in (de, en)))
import menue_dazu as M                                   # noqa: E402
k_de = [e["kinds"] for e in M.ERKLAERUNG]
k_en = [e["kinds"] for e in M.ERKLAERUNG_EN]
check("jede Erklaerung im Menue gibt es auf Englisch", k_de == k_en)
check("gleiche Texte in TEXTE", set(M.TEXTE["de"]) == set(M.TEXTE["en"]))
check("und mit denselben Platzhaltern",
      all(M.TEXTE["de"][k].count("%s") == M.TEXTE["en"][k].count("%s")
          for k in M.TEXTE["de"]))

# ---------------------------------------------------------------------------
print()
print("Test 3: die Installer und die Deinstallation")
# ---------------------------------------------------------------------------
for n in ("Frontend_Install.sh", "Frontend_Install_Remote.sh",
          "Frontend_Install_Offline.sh"):
    q = text(_REPO, "Scripts", n)
    a, b = q.find('"$OSD_PAKET" frage'), q.find('"$OSD_PAKET" anwenden')
    kop = q.find("frontend/*.py")
    kop = kop if kop > 0 else q.find("4. Programmdateien kopieren")
    aus = q.find("--- Autostart") if "--- Autostart" in q \
        else q.find("# 7. Autostart")
    check("%s fragt vor dem Kopieren" % n, 0 < a < kop, (a, kop))
    check("%s richtet nach Dragends Autostart ein" % n, b > aus > a, (b, aus))
    check("%s bricht deswegen nie ab" % n,
          all("|| true" in z for z in q.split("\n") if 'python3 "$OSD_PAKET" ' in z))
    ende = q.find('rm -rf "$TMP_DIR"\n\necho')
    check("%s hat das Paket dann noch" % n, ende < 0 or b < ende)
q = text(_REPO, "Scripts", "Frontend_Install_Remote.sh")
check("der Remote-Installer kommt durch ein Rohr: Python darf es nicht lesen",
      q.count("|| true") >= 2 and len(re.findall(
          r'"\$OSD_PAKET" (?:frage|anwenden)[^\n]*< /dev/null', q)) == 2)
q = text(_REPO, "Scripts", "Frontend_Uninstall.sh")
check("die Deinstallation nimmt das OSD mit, bevor das Modul weg ist",
      0 < q.find("osd_paket.py\" entfernen") < q.find('rm -rf "$FRONTEND_DIR"'))
check("und das neue Skript", "Frontend_OSD_Beta.sh" in q)
check("und startet neu, wenn das OSD gerade lief",
      '"11" ] && OSD_LIEF=1' in q and "reboot" in q)
q = text(_REPO, "Scripts", "Frontend_OSD_Beta.sh")
check("Frontend_OSD_Beta kennt beide Antworten",
      re.search(r"\n    %d\) " % P.INSTALLIEREN, q)
      and re.search(r"\n    %d\) " % P.NEUSTART, q))

# ---------------------------------------------------------------------------
print()
print("Test 4: die Frage")
# ---------------------------------------------------------------------------
ENTER, HOCH, RUNTER, ESC = "ok", "hoch", "runter", "zurueck"
for was, folge, soll in (
        ("Enter: normal", [ENTER], "skript"),
        ("Runter und Enter: OSD", [RUNTER, ENTER], "osd"),
        ("Hoch laeuft herum", [HOCH, ENTER], "osd"),
        ("die 2: OSD", ["2"], "osd"),
        ("die 1: normal", ["1"], "skript"),
        ("die 7 gibt es nicht, danach Enter", ["7", ENTER], "skript"),
        ("unbekannte Taste zaehlt nicht", ["", "2"], "osd"),
        ("Runter, dann Esc: Vorgabe, spaeter wieder fragen",
         [RUNTER, ESC], None)):
    with geraet() as ort:
        _, aus = still(P.frage, ort, _REPO, tasten=druecker(*folge))
        check(was, P.wahl_lesen(ort) == soll, P.wahl_lesen(ort))
        check("  und angekuendigt",
              ("Dragend-OSD wird mit" if soll == "osd" else
               "Normal. Spaeter") in aus)
with geraet() as ort:
    T = druecker(ENTER)
    still(P.frage, ort, _REPO, tasten=T)
    check("die Konsole wird danach zurueckgestellt", not T.offen)
    T2 = druecker("2")
    _, aus = still(P.frage, ort, _REPO, tasten=T2)
    check("wer sich entschieden hat, wird nicht wieder gefragt",
          aus == "" and P.wahl_lesen(ort) == "skript")
with geraet() as ort:
    _, aus = still(P.frage, ort, _REPO, tasten=Niemand)
    check("ohne Bildschirm: normal, ohne Merker",
          P.wahl_lesen(ort) is None and "Keine Eingabe" in aus)
with geraet() as ort:
    _, aus = still(P.frage, ort, os.path.join(_REPO, "docs"),
                   tasten=druecker("2"))
    check("ein Paket ohne OSD fragt nicht",
          aus == "" and P.wahl_lesen(ort) is None)
for lang, drin, nicht in (("de", "Wie soll", "How should"),
                          ("en", "How should", "Wie soll")):
    with geraet(lang) as ort:
        _, aus = still(P.frage, ort, _REPO, tasten=druecker(ENTER))
        check("Sprache %s" % lang, drin in aus and nicht not in aus)
with geraet(None) as ort:
    _, aus = still(P.frage, ort, _REPO, tasten=druecker(ENTER))
    check("beim ersten Mal in beiden Sprachen",
          "Wie soll" in aus and "How should" in aus)
    check("keine Zeile breiter als 78 Zeichen",
          max(len(re.sub(r"\033\[\w+|\r", "", z))
              for z in aus.split("\n")) <= 78)

uhr = [0.0]


class Langsam:
    """Jede Nachfrage dauert so lange wie erlaubt"""
    folge = {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def holen(self, sek):
        uhr[0] += sek
        for t in sorted(self.folge):
            if uhr[0] >= t:
                return self.folge.pop(t)
        return None


with geraet() as ort:
    uhr[0] = 0.0
    r, _ = still(P.waehlen, ort, ["a", "b"], tasten=Langsam,
                 uhr=lambda: uhr[0])
    check("nach einer Minute gilt die Vorgabe",
          r == (0, False) and 59 <= uhr[0] <= 62, (r, uhr[0]))
    uhr[0] = 0.0
    Langsam.folge = {50: "runter"}
    r, _ = still(P.waehlen, ort, ["a", "b"], tasten=Langsam,
                 uhr=lambda: uhr[0])
    check("wer drueckt, hat wieder eine volle Minute, dann die Vorgabe",
          r == (0, False) and 109 <= uhr[0] <= 113, (r, uhr[0]))
for roh, soll in ((b"\r", "ok"), (b"\n", "ok"), (b"\x1b", "zurueck"),
                  (b"\x1b[A", "hoch"), (b"\x1bOB", "runter"), (b"2", "2"),
                  (b"x", ""), (b"\x1b[C", "runter"), (b"\x1b[D", "hoch"),
                  (b"", "")):
    check("Taste %r" % roh, P.deuten(roh) == soll, P.deuten(roh))

# ---------------------------------------------------------------------------
print()
print("Test 5: einrichten")
# ---------------------------------------------------------------------------
with geraet() as ort:
    r, aus = still(P.anwenden, ort, _REPO, ja)
    check("ohne Wahl passiert nichts",
          r is False and aus == "" and not os.path.exists(ort.osd))
    P.wahl_merken(ort, "skript")
    r, aus = still(P.anwenden, ort, _REPO, ja)
    check("bei der normalen Variante auch nicht",
          r is False and aus == "" and not os.path.exists(ort.osd))
    vor_start, vor_ini = lies(ort.startup), lies(ort.ini)
    P.wahl_merken(ort, "osd")
    r, aus = still(P.anwenden, ort, _REPO, ja)
    check("mit der Wahl wird es eingerichtet", r is True and ort.osd_da(), aus)
    falsch = [n for n in liste
              if not os.path.isfile(os.path.join(ort.osd, n))
              or lies(ort.osd, n) != lies(PAKET, n)]
    check("jede Datei Byte fuer Byte wie im Paket", not falsch, falsch)
    check("und die Skripte in Scripts",
          all(lies(ort.scripts, s) == lies(PAKET, "Scripts", s)
              for s in P.SKRIPTE))
    check("keine Reste", not [n for n in os.listdir(ort.osd)
                              + os.listdir(ort.scripts)
                              if n == "neu" or "__neu__" in n])
    check("der Autostart ist an",
          os.path.exists(os.path.join(ort.osd, "autostart"))
          and lies(ort.startup).count(P.MARKE + b" start") == 1)
    check("der Rest von user-startup.sh ist unveraendert",
          b"".join(z for z in lies(ort.startup).splitlines(True)
                   if P.MARKE not in z) == vor_start)
    check("Sofortstart und Roehre bleiben ab Werk aus",
          lies(ort.ini) == vor_ini
          and not os.path.exists(os.path.join(ort.osd, "crt_an")))
    check("das Original bleibt, wie es ist",
          lies(ort.original) == b"x$VER:261203\0y")
    check("der Auftrag ist erledigt", P.wahl_lesen(ort) is None)
    check("kein Hinweis bei gleicher Fassung", "HINWEIS" not in aus)

    # aktualisieren
    for n in ("crt_an", "effekte_aus", "start_braucht", "start/MiSTer",
              "bench_beide.txt", "zweitbild.pyc", "eigenes.txt"):
        schreib(os.path.join(ort.osd, n), b"alt")
    schreib(os.path.join(ort.osd, "zweitbild.py"), b"alte Fassung")
    os.remove(os.path.join(ort.osd, "autostart"))   # der Nutzer will es so
    start = lies(ort.startup)
    schreib(ort.original, b"y$VER:270115\0")
    _, aus = still(P.frage, ort, _REPO, tasten=druecker("1"))
    check("wer es hat, wird beim Update nicht gefragt",
          aus == "" and P.wahl_lesen(ort) is None)
    r, aus = still(P.anwenden, ort, _REPO, ja)
    check("ein Update kommt von selbst",
          r is True and lies(ort.osd, "zweitbild.py")
          == lies(PAKET, "zweitbild.py"), aus)
    check("Schalter, Messwerte und Eigenes bleiben",
          all(lies(ort.osd, n) == b"alt" for n in (
              "crt_an", "effekte_aus", "start_braucht", "bench_beide.txt",
              "eigenes.txt")))
    check("alte Uebersetzungen sind weg",
          not os.path.exists(os.path.join(ort.osd, "zweitbild.pyc")))
    check("der Starter des Sofortstarts wird mit erneuert",
          lies(ort.osd, "start", "MiSTer") == lies(PAKET, "starter"))
    check("der ausgeschaltete Autostart bleibt aus",
          not os.path.exists(os.path.join(ort.osd, "autostart"))
          and lies(ort.startup) == start)
    check("jetzt mit Hinweis: das Original ist neuer",
          "HINWEIS" in aus and "15.01.2027" in aus and "03.12.2026" in aus,
          aus)

    # ein Update, das schiefgeht
    schreib(os.path.join(ort.osd, "zweitbild.py"), b"alte Fassung")
    r, aus = still(P.anwenden, ort, _REPO, lambda *a: False)
    check("laeuft es hier nicht, bleibt die alte Fassung ganz",
          r is False and lies(ort.osd, "zweitbild.py") == b"alte Fassung"
          and "bisherigen Fassung" in aus
          and not os.path.exists(os.path.join(ort.osd, "neu")))
with geraet("en") as ort:
    P.wahl_merken(ort, "osd")
    r, aus = still(P.anwenden, ort, _REPO, lambda *a: False)
    check("geht das Einrichten nicht, bleibt kein halber Ordner",
          r is False and not os.path.exists(ort.osd)
          and P.wahl_lesen(ort) is None and "Dragend works as usual" in aus)
    P.wahl_merken(ort, "osd")
    echt = P.shutil.disk_usage
    P.shutil.disk_usage = lambda p: type("D", (), {"free": 3 << 20})()
    try:
        r, aus = still(P.anwenden, ort, _REPO, ja)
    finally:
        P.shutil.disk_usage = echt
    check("eine volle Karte wird erkannt", r is False
          and "not enough space" in aus and not os.path.exists(ort.osd), aus)
    P.wahl_merken(ort, "osd")
    echt = P.shutil.copyfile

    def kaputt(von, nach):
        echt(von, nach)
        if nach.endswith("menu.rbf"):
            with open(nach, "r+b") as f:
                f.write(b"!")
        return nach
    P.shutil.copyfile = kaputt
    try:
        r, aus = still(P.anwenden, ort, _REPO, ja)
    finally:
        P.shutil.copyfile = echt
    check("eine Kopie mit Fehler auch",
          r is False and "menu.rbf" in aus and not os.path.exists(ort.osd), aus)

# ---------------------------------------------------------------------------
print()
print("Test 6: zurueck zum Original")
# ---------------------------------------------------------------------------
with geraet() as ort:
    vor = {p: lies(p) for p in (ort.startup, ort.ini, ort.original)}
    schreib(os.path.join(ort.scripts, "fremd.sh"), b"meins")
    schreib(os.path.join(ort.frontend, "favorites.json"), b"{}")
    P.wahl_merken(ort, "osd")
    still(P.anwenden, ort, _REPO, ja)
    env = dict(os.environ, DOSD_INI=ort.ini)
    r = subprocess.run([sys.executable, os.path.join(ort.osd, "ini_zeile.py"),
                        "an"], env=env)
    check("Probe: der Sofortstart steht in der MiSTer.ini",
          r.returncode == 0 and b"main=dragend_osd" in lies(ort.ini))
    r, aus = still(P.verwalten, ort, tasten=druecker(ENTER))
    check("Vorgabe im Skript: nichts aendern",
          r == P.OK and ort.osd_da() and "Nichts geaendert" in aus)
    r, aus = still(P.verwalten, ort, tasten=druecker("2"))
    check("entfernen, danach Neustart", r == P.NEUSTART, (r, aus))
    check("der Ordner ist weg", not os.path.exists(ort.osd))
    check("die sechs Skripte sind weg, fremde bleiben",
          os.listdir(ort.scripts) == ["fremd.sh"], os.listdir(ort.scripts))
    for p in vor:
        check("%s ist Byte fuer Byte wie vorher" % os.path.basename(p),
              lies(p) == vor[p], lies(p))
    check("Dragends Daten bleiben",
          lies(ort.frontend, "favorites.json") == b"{}")
    check("das naechste Update bringt es nicht zurueck",
          P.wahl_lesen(ort) == "skript"
          and still(P.anwenden, ort, _REPO, ja)[0] is False)
    r, _ = still(P.verwalten, ort, tasten=druecker("2"))
    check("von dort aus wieder einrichten",
          r == P.INSTALLIEREN and P.wahl_lesen(ort) == "osd")
    P.wahl_merken(ort, "skript")
    r, _ = still(P.verwalten, ort, tasten=Niemand)
    check("ohne Bildschirm aendert das Skript nichts",
          r == P.OK and P.wahl_lesen(ort) == "skript")
    check("entfernen, wo nichts ist, schadet nicht",
          still(P.entfernen, ort)[0] == (False, False))
with geraet() as ort:
    # von Hand geloescht: beim Update wird gefragt, nicht eingerichtet
    P.wahl_merken(ort, "osd")
    still(P.anwenden, ort, _REPO, ja)
    shutil.rmtree(ort.osd)
    check("wer den Ordner von Hand loescht, bekommt ihn nicht ungefragt wieder",
          still(P.anwenden, ort, _REPO, ja)[0] is False
          and not os.path.exists(ort.osd))
if hasattr(os, "symlink") and os.name != "nt":
    with geraet() as ort:
        proc = os.path.join(ort.wurzel, "proc")
        os.makedirs(os.path.join(proc, "12"))
        os.symlink(ort.osd + "/MiSTer (deleted)", os.path.join(proc, "12", "exe"))
        check("ein laufendes OSD wird erkannt, auch nach dem Tausch",
              P.laeuft(ort, proc))
        os.remove(os.path.join(proc, "12", "exe"))
        os.symlink(ort.original, os.path.join(proc, "12", "exe"))
        check("das Original nicht", not P.laeuft(ort, proc))

# ---------------------------------------------------------------------------
print()
print("Test 7: ist das Original neuer?")
# ---------------------------------------------------------------------------
with geraet() as ort:
    shutil.copytree(PAKET, ort.osd)
    gelesen = []
    echt_v = P.version_von
    P.version_von = lambda p: gelesen.append(p) or echt_v(p)
    try:
        check("gleich alt: nein", P.original_neuer(ort) is None)
        schreib(ort.original, b"aa$VER:260901\0")
        check("aelter: nein", P.original_neuer(ort) is None)
        schreib(ort.original, b"aaa$VER:270115\0")
        check("neuer: ja", P.original_neuer(ort) == ("261203", "270115"))
        gelesen.clear()
        check("beim zweiten Mal ohne das ganze Programm zu lesen",
              P.original_neuer(ort) == ("261203", "270115") and not gelesen,
              gelesen)
        schreib(ort.original, b"ganz ohne Fassung")
        check("ohne Fassung im Programm: nein", P.original_neuer(ort) is None)
        os.remove(ort.original)
        check("ohne Original: nein", P.original_neuer(ort) is None)
    finally:
        P.version_von = echt_v
check("Datum deutsch und englisch", (P.datum("261203", "de"),
      P.datum("261203", "en")) == ("03.12.2026", "2026-12-03"))

# Dragend selbst sagt es einmal je Fassung
import fe.translations as TR                             # noqa: E402
with geraet() as ort:
    shutil.copytree(PAKET, ort.osd)
    schreib(ort.original, b"aaa$VER:270115\0")
    for s in M.ARTEN.values():
        schreib(os.path.join(ort.scripts, s))
    alt = (M.D, M.GEZEIGT, M.SKRIPTE, TR.CURRENT_LANG, sys.argv)
    M.D, M.SKRIPTE = ort.osd, ort.scripts
    M.GEZEIGT = os.path.join(ort.osd, "original_gezeigt")
    M._osd[0] = True
    sys.argv = ["zwei_frontend.py"]

    class Fe:
        page = 0
        attract_mode = confirm_quit = confirm_update = False
        fenster, bilder = [], 0

        def _overlay_active(self):
            return False

        def _wizard_choice(self, titel, wahl, **k):
            self.fenster.append((titel, wahl, k["lines"]))
            return 0

        def draw(self, *a, **k):
            self.bilder += 1

        def next_action(self, inp):
            return inp.read_action()

    class Eingabe:
        def read_action(self):
            return "down"
    try:
        M.taste_abfangen(Eingabe)

        def neu_starten():
            M._neuer[0], M._gefragt[0] = None, False
        TR.CURRENT_LANG = "de"
        fe, inp = Fe(), Eingabe()
        neu_starten()
        fe.attract_mode = True
        check("nicht im Attract-Modus",
              fe.next_action(inp) == "down" and not fe.fenster)
        fe.attract_mode = False
        check("die erste Taste zeigt das Fenster und zaehlt sonst nicht",
              fe.next_action(inp) is None and len(fe.fenster) == 1)
        check("mit beiden Daten", "15.01.2027" in fe.fenster[0][2][0]
              and "03.12.2026" in fe.fenster[0][2][0], fe.fenster)
        check("danach ist Ruhe",
              fe.next_action(inp) == "down" and len(fe.fenster) == 1)
        check("die Zeile im Menue sagt es dauerhaft",
              M.zeilen()[0][0] == "Dragend-OSD: AN (MiSTer ist neuer)",
              M.zeilen()[0][0])
        TR.CURRENT_LANG = "en"
        check("auf Englisch auch",
              M.zeilen()[0][0] == "Dragend OSD: ON (MiSTer is newer)")
        neu_starten()
        check("nach dem naechsten Einschalten nicht noch einmal",
              fe.next_action(inp) == "down" and len(fe.fenster) == 1)
        schreib(ort.original, b"aaaa$VER:270301\0")
        neu_starten()
        check("aber bei der naechsten Fassung",
              fe.next_action(inp) is None and len(fe.fenster) == 2
              and "2027-03-01" in fe.fenster[1][2][0])
        schreib(ort.original, b"aaaaa$VER:270401\0")
        neu_starten()
        sys.argv = ["zwei_frontend.py", "--demo"]
        check("nicht in Bench und Vorfuehrung",
              fe.next_action(inp) == "down" and len(fe.fenster) == 2)
        sys.argv = ["zwei_frontend.py"]
        neu_starten()
        M._osd[0] = False
        check("nicht unter dem Original",
              fe.next_action(inp) == "down" and len(fe.fenster) == 2)
        M._osd[0] = True
        schreib(ort.original, b"a$VER:261203\0")
        neu_starten()
        check("nicht bei gleicher Fassung, und die Zeile ist wie immer",
              fe.next_action(inp) == "down" and len(fe.fenster) == 2
              and M.zeilen()[0][0] == "Dragend OSD: ON")
    finally:
        M.D, M.GEZEIGT, M.SKRIPTE, TR.CURRENT_LANG, sys.argv = alt
        M._osd[0], M._neuer[0], M._gefragt[0] = None, None, False

# "Was macht das?" in beiden Sprachen
for n in ("fe.system_texte", "fe.system_texte_en"):
    sys.modules.pop(n, None)
M.start()
import fe.system_texte as SE                             # noqa: E402
SN = SE.in_sprache("en")
check("Probe: das englische Modul", SN.__name__ == "fe.system_texte_en")
check("die Erklaerung zur Zeile Dragend-OSD, deutsch",
      "Aussehen von Dragend" in SE.erklaerung_zu("dosd_osd")[1]["text"])
check("und englisch", "look of Dragend" in
      (SN.erklaerung_zu("dosd_osd") or ("", {"text": ""}))[1]["text"])
eigen = [e["kinds"][0] for _s, _n, e in SE.alle_eintraege()
         if e["kinds"] and e["kinds"][0] not in ("crtmenu",)]
check("Dragends eigene bleiben in beiden Sprachen",
      eigen and all(SE.erklaerung_zu(k) and SN.erklaerung_zu(k)
                    for k in eigen))
sys.meta_path[:] = [f for f in sys.meta_path
                    if type(f).__module__ != "menue_dazu"]

# ---------------------------------------------------------------------------
print()
print("Test 8: der Offline-Installer wirklich ausgefuehrt")
if "kurz" in sys.argv[1:]:       # fuer die Mutationen
    print("  ausgelassen")
    sys.exit(1 if fails else 0)
# ---------------------------------------------------------------------------
w = tempfile.mkdtemp(prefix="osd467_")
try:
    paket = os.path.join(w, "MiSTer_Frontend")
    shutil.copytree(PAKET, os.path.join(paket, "dragend_osd"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    for n in ("Install", "Install_Offline", "OSD_Beta", "Uninstall", "Update"):
        n = "Frontend_%s.sh" % n
        schreib(os.path.join(paket, "Scripts", n), lies(_REPO, "Scripts", n))
    # Dragend selbst nur angedeutet: es ganz zu kopieren prueft schon
    # test_installer_dateien.py
    schreib(os.path.join(paket, "frontend", "frontend.py"), b"# Dragend\n")
    for n in ("frontend_boot.sh", "LATEST_BUILD.json", "fe/osd_paket.py",
              "fe/rueckfall.py", "fe/skript_schutz.py", "fe/sicherung.py"):
        schreib(os.path.join(paket, "frontend", n),
                lies(_REPO, "frontend", n))
    fat = os.path.join(w, "fat")
    os.makedirs(os.path.join(fat, "linux"))
    # "python3" ist das Python, mit dem dieser Test laeuft
    schreib(os.path.join(w, "bin", "python3"),
            ('#!/bin/bash\nexec "%s" "$@"\n'
             % sys.executable.replace("\\", "/")).encode("utf-8"))
    os.chmod(os.path.join(w, "bin", "python3"), 0o755)

    def installer(*extra):
        return subprocess.run(
            ["bash", os.path.join(paket, "Scripts",
                                  "Frontend_Install_Offline.sh"),
             "--yes", "--no-stream"] + list(extra),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300,
            env=dict(os.environ, MISTER_ROOT=fat,
                     PATH=os.path.join(w, "bin") + os.pathsep
                     + os.environ.get("PATH", "")))
    r = installer()
    check("ohne Wahl: Dragend ist da, vom OSD nichts",
          r.returncode == 0
          and os.path.exists(os.path.join(fat, "frontend", "frontend.py"))
          and not os.path.exists(os.path.join(fat, "dragend_osd"))
          and not [n for n in os.listdir(os.path.join(fat, "Scripts"))
                   if n.startswith("Dragend_OSD")], r.stdout[-300:])
    check("nur das Skript zum Wechseln",
          os.path.exists(os.path.join(fat, "Scripts", "Frontend_OSD_Beta.sh")))
    r = installer("--osd")
    aus = r.stdout.decode("utf-8", "replace")
    check("mit --osd wird es versucht, und auf dem PC sauber abgelehnt",
          r.returncode == 0 and "Beta 1" in aus
          and not os.path.exists(os.path.join(fat, "dragend_osd")),
          aus[-600:])

    print()
    print("Test 9: die Deinstallation wirklich ausgefuehrt")
    # dasselbe Skript, nur mit anderen Pfaden; "reboot" schreibt eine Datei
    ort = P.Ort(fat.replace(os.sep, "/"))
    P.wahl_merken(ort, "osd")
    r, aus = still(P.anwenden, ort, _REPO, ja)
    check("Probe: das OSD ist da", r and ort.osd_da(), aus)
    # die Skripte finden ihre MiSTer.ini selbst: hier den Sofortstart aus
    ini = lies(ort.ini) if os.path.exists(ort.ini) else b"[MiSTer]\n"
    schreib(ort.ini, ini)
    umg = dict(os.environ, DOSD_WURZEL=ort.wurzel, DOSD_STILL="1",
               PATH=os.path.join(w, "bin") + os.pathsep
               + os.environ.get("PATH", ""))
    umg.pop("DOSD_INI", None)
    subprocess.run([sys.executable, os.path.join(ort.osd, "ini_zeile.py"),
                    "an"], env=dict(umg, DOSD_INI=ort.ini))
    an = b"main=dragend_osd" in lies(ort.ini)
    r = subprocess.run(
        ["bash", os.path.join(ort.scripts, "Dragend_OSD_Sofort.sh")],
        timeout=60, env=umg, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    check("Dragend_OSD_Sofort nimmt den Eintrag aus derselben MiSTer.ini",
          an and r.returncode == 0 and lies(ort.ini) == ini,
          (an, r.stdout[-300:], lies(ort.ini)))
    schreib(os.path.join(fat, "Scripts", "fremd.sh"), b"meins")
    q = text(_REPO, "Scripts", "Frontend_Uninstall.sh")
    q = q.replace("/media/fat", fat.replace(os.sep, "/"))
    q = q.replace("/tmp/", w.replace(os.sep, "/") + "/")
    schreib(os.path.join(w, "weg.sh"), q.encode("utf-8"))
    schreib(os.path.join(w, "bin", "reboot"), b"#!/bin/bash\nexit 0\n")
    os.chmod(os.path.join(w, "bin", "reboot"), 0o755)
    r = subprocess.run(
        ["bash", os.path.join(w, "weg.sh"), "--yes"], timeout=120,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env=dict(os.environ, PATH=os.path.join(w, "bin") + os.pathsep
                 + os.environ.get("PATH", "")))
    aus = r.stdout.decode("utf-8", "replace")
    check("laeuft durch", r.returncode == 0, aus[-400:])
    check("der Ordner und die Skripte des OSD sind weg, fremde bleiben",
          not os.path.exists(ort.osd)
          and os.path.exists(os.path.join(fat, "Scripts", "fremd.sh"))
          and not [n for n in os.listdir(os.path.join(fat, "Scripts"))
                   if "OSD" in n], os.listdir(os.path.join(fat, "Scripts")))
    check("Dragend auch", not os.path.exists(os.path.join(fat, "frontend")))
    check("in user-startup.sh steht nichts mehr von uns",
          b"dragend" not in lies(ort.startup)
          and b"frontend_boot" not in lies(ort.startup), lies(ort.startup))
finally:
    shutil.rmtree(w, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  -", x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
