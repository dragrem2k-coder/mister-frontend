#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Weniger Arbeit je Tastendruck, ruhigerer Hintergrund (Build 441).

  1. Der Tastenton startet aplay ohne fork(): voller Pfad und
     close_fds=False, damit subprocess posix_spawn() nimmt. Die Frage
     "gibt es eine mp3?" geht nicht mehr bei jedem Druck auf die Karte.
  2. Der Einstellungs-Zwischenspeicher fragt nach Ablauf den ORDNER, nicht
     jede Datei - und merkt trotzdem jede Aenderung.
  3. Cover-Download, Miniaturen und JPG-Umstellung stehen, solange
     geblaettert wird, und laufen danach weiter - nie in ein Spiel hinein.
  4. JPG-Umstellung: Reste abgebrochener Laeufe weg, Pausen auch beim
     Ueberspringen.
  5. Der Cover-Download laesst sich abbrechen, auch wenn das Frontend beim
     Einschalten mit "&" gestartet wurde (SIGINT ignoriert geerbt).
  6. Lange Meldungen auf der Roehre.

Ausfuehren:
    python3 tools/test_tempo_441.py
"""
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
import _harness as H                                        # noqa: E402

fm = H.fm
import fe.audio as AU                                       # noqa: E402
import fe.miniaturen_jpg as J                               # noqa: E402
import fe.zwischenspeicher as ZS                            # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" else ""))
    if not cond:
        fails.append(label)


D = tempfile.mkdtemp(prefix="tempo441_")
_schlaf = time.sleep
try:
    # -----------------------------------------------------------------------
    print("Test 1: der Tastenton")
    # -----------------------------------------------------------------------
    gestartet = []

    class _Proc(object):
        def poll(self):
            return 0

    class _SP(object):
        DEVNULL = subprocess.DEVNULL

        @staticmethod
        def Popen(cmd, **kw):
            gestartet.append((cmd, kw))
            return _Proc()

    _alt = (AU.subprocess, AU.SFX_DIR, AU._sfx_enabled_cached,
            dict(AU._PROGRAMM), AU.MPG123_BIN, os.path.exists)
    AU.subprocess = _SP
    AU.SFX_DIR = os.path.join(D, "sfx")
    os.makedirs(AU.SFX_DIR)
    AU._sfx_enabled_cached = lambda: True
    AU._PROGRAMM["aplay"] = "/usr/bin/aplay"
    AU.MPG123_BIN = os.path.join(D, "mpg123")
    open(AU.MPG123_BIN, "w").close()
    fragen = []

    def exists(p):
        fragen.append(p)
        return _alt[5](p)
    try:
        AU._sfx_mp3.clear()
        os.path.exists = exists
        for _ in range(10):
            H.NOW[0] += 0.2
            AU._last_sfx_time = 0.0
            AU.play_sfx("move")
        os.path.exists = _alt[5]
        check("zehn Druecke, zehn Toene", len(gestartet) == 10,
              len(gestartet))
        check("mit vollem Pfad und close_fds=False (posix_spawn)",
              all(c[0] == "/usr/bin/aplay" and k.get("close_fds") is False
                  for c, k in gestartet), gestartet[0])
        check("nach der mp3 wird nicht jedes Mal gefragt", len(fragen) <= 2,
              len(fragen))
        open(os.path.join(AU.SFX_DIR, "move.mp3"), "w").close()
        H.NOW[0] += 6.0
        AU._last_sfx_time = 0.0
        AU.play_sfx("move")
        check("eine neue mp3 wird nach 5 s bemerkt",
              gestartet[-1][0][0] == AU.MPG123_BIN
              and gestartet[-1][1].get("close_fds") is False, gestartet[-1])
        del gestartet[:]
        H.NOW[0] += 1.0
        AU.play_sfx("move", music_playing=True)
        check("bei laufender Musik kein Ton (wie bisher)", not gestartet)
    finally:
        os.path.exists = _alt[5]
        (AU.subprocess, AU.SFX_DIR, AU._sfx_enabled_cached) = _alt[:3]
        AU._PROGRAMM.clear()
        AU._PROGRAMM.update(_alt[3])
        AU.MPG123_BIN = _alt[4]
        AU._sfx_mp3.clear()
    check("_programm() findet den vollen Pfad, sonst den Namen",
          os.path.isabs(AU._programm("sh"))
          and AU._programm("gibtsnicht_441") == "gibtsnicht_441")
    AU._PROGRAMM.pop("gibtsnicht_441", None)
    with open(os.path.join(_REPO, "frontend", "fe", "audio.py"),
              encoding="utf-8") as f:
        kern = H.nur_code(f.read())
    check("jeder Start in fe/audio.py ohne fork (Musik auch)",
          kern.count("subprocess.Popen(") == 4
          and kern.count("close_fds=False") == 4,
          (kern.count("subprocess.Popen("), kern.count("close_fds=False")))
    # Und nimmt subprocess damit wirklich posix_spawn()?
    aus = subprocess.run([sys.executable, "-c", """
import subprocess, os
n = []
e = os.posix_spawn
def z(*a, **k):
    n.append(1)
    return e(*a, **k)
os.posix_spawn = z
D = subprocess.DEVNULL
subprocess.Popen(['/bin/true'], stdout=D, stderr=D, close_fds=False).wait()
a = len(n)
subprocess.Popen(['true'], stdout=D, stderr=D, close_fds=False).wait()
print(a, len(n) - a)
"""], stdout=subprocess.PIPE).stdout.decode().split()
    check("subprocess: posix_spawn mit vollem Pfad, ohne ihn nicht",
          aus == ["1", "0"], aus)

    # -----------------------------------------------------------------------
    print()
    print("Test 2: der Einstellungs-Zwischenspeicher")
    # -----------------------------------------------------------------------
    O = os.path.join(D, "frontend")
    os.makedirs(O)
    dateien = [os.path.join(O, "schalter%d" % i) for i in range(12)]
    gelesen = []

    def frage(p):
        def lesen():
            gelesen.append(p)
            return os.path.exists(p)
        return ZS.hole((os.path.basename(p), p), lesen)

    def alle():
        del gelesen[:]
        return [frage(p) for p in dateien]
    ZS.vergessen()
    os.utime(O, ns=(10 ** 18, 10 ** 18))
    check("erstes Mal: jede Datei gelesen", alle() == [False] * 12
          and len(gelesen) == 12)
    H.NOW[0] += 0.1
    alle()
    check("innerhalb der halben Sekunde: nichts", not gelesen)
    stats = []
    _es = os.stat

    def stat(p, *a, **k):
        stats.append(p)
        return _es(p, *a, **k)
    H.NOW[0] += 0.6
    os.stat = stat
    try:
        alle()
    finally:
        os.stat = _es
    check("danach: EIN stat auf den Ordner statt zwoelf Dateien",
          not gelesen and stats == [O], (len(gelesen), len(stats)))
    open(dateien[3], "w").close()
    H.NOW[0] += 0.6
    check("Datei angelegt: beim naechsten Ablauf gesehen",
          alle()[3] is True, len(gelesen))
    os.remove(dateien[3])
    H.NOW[0] += 0.6
    check("Datei geloescht: ebenso", alle()[3] is False)
    with open(dateien[5], "w") as f:
        f.write("eins")

    def lies():
        with open(dateien[5]) as f_:
            return f_.read()

    def inhalt():
        return ZS.hole(("inhalt", dateien[5]), lies)
    H.NOW[0] += 0.6
    check("Inhalt gelesen", inhalt() == "eins")
    with open(dateien[5], "w") as f:          # an Ort und Stelle
        f.write("zwei")
    runden = 0
    while inhalt() != "zwei" and runden < 40:
        runden += 1
        H.NOW[0] += 0.25
    check("an Ort und Stelle ueberschrieben: spaetestens nach %g s"
          % ZS.SPAETESTENS, 0 < runden * 0.25 <= ZS.SPAETESTENS + 0.5,
          runden * 0.25)
    with open(dateien[5], "w") as f:
        f.write("drei")
    ZS.vergessen()
    check("vergessen(): sofort", inhalt() == "drei")
    ZS.vergessen()
    del gelesen[:]
    for _ in range(2):
        ZS.hole(("ohne pfad",), lambda: gelesen.append(1))
        ZS.hole("nur text", lambda: gelesen.append(1))
        ZS.hole(("zwei", dateien[0], "/tmp/x"), lambda: gelesen.append(1))
        H.NOW[0] += 0.6
    check("ohne eindeutigen Ordner: wie bisher neu gelesen",
          len(gelesen) == 6, len(gelesen))
    ZS.vergessen()

    # -----------------------------------------------------------------------
    print()
    print("Test 3: Hintergrund steht beim Blaettern")
    # -----------------------------------------------------------------------
    H.set_screen(640, 480)
    fe = H.make_frontend(page=0)

    class _HG(object):
        """Ein Prozess im Hintergrund, wie CoverLaden und die anderen."""
        proc = None

        def __init__(self, laeuft=True):
            self.da, self.steht, self.log = laeuft, False, []

        def anhalten(self):
            if self.da and not self.steht:
                self.steht = True
                self.log.append("halt")
                return True
            return False

        def weiter(self):
            if self.steht:
                self.steht = False
                self.log.append("weiter")
                return True
            return False

        def aktiv(self):
            return False

        def laeuft(self):
            return False

    def warten(bedingung):
        for _ in range(200):
            if bedingung():
                return True
            _schlaf(0.02)
        return False

    def faeden():
        return sum(th.name == "hintergrund-ruhe"
                   for th in threading.enumerate())
    a, b, c = _HG(), _HG(False), _HG()
    fe.cover_laden, fe.miniaturen_hg, fe.jpg_umstellung = a, b, c
    fe._last_input_time = H.NOW[0]
    check("Eingabe: die laufenden stehen",
          fe._hintergrund_halten() and a.steht and c.steht and not b.steht)
    vorher = faeden()
    fe._hintergrund_halten()
    check("weitere Eingaben: kein zweiter Faden",
          vorher == 1 and faeden() == 1, (vorher, faeden()))
    _schlaf(0.5)
    check("solange geblaettert wird, stehen sie", a.steht and c.steht)
    H.NOW[0] += fe.HINTERGRUND_RUHE + 0.1
    check("nach der Ruhe laufen sie weiter",
          warten(lambda: not a.steht and not c.steht)
          and a.log == ["halt", "weiter"], a.log)
    warten(lambda: faeden() == 0)
    fe._last_input_time = H.NOW[0]
    fe._hintergrund_halten()
    with fe._hg_sperre:                       # wie run_core()
        fe._hg_spiel = True
        a.anhalten()
    H.NOW[0] += fe.HINTERGRUND_RUHE + 0.1
    check("im Spiel geweckt wird niemand",
          warten(lambda: not fe._hg_gehalten) and a.steht and c.steht)
    warten(lambda: faeden() == 0)
    fe._hg_spiel = False
    for p in (a, c):
        p.weiter()
    keiner = _HG(False)
    fe.cover_laden = fe.miniaturen_hg = fe.jpg_umstellung = keiner
    check("laeuft nichts, geschieht nichts", not fe._hintergrund_halten()
          and not fe._hg_gehalten)
    with open(H.FRONTEND_PY, encoding="utf-8") as f:
        quelle = f.read()
    rc = H.nur_code(H.koerper(quelle, "run_core"))
    check("run_core haelt unter der Sperre an, mit Vermerk",
          0 <= rc.find("with self._hg_sperre:")
          < rc.find("self._hg_spiel = True")
          < rc.find("self.cover_laden.anhalten()"))
    bf = H.nur_code(H.koerper(quelle, "back_to_frontend"))
    check("back_to_frontend nimmt den Vermerk weg, bevor es weitergeht",
          0 <= bf.find("self._hg_spiel = False") < bf.find("_cl.weiter()"))
    lauf = H.nur_code(H.koerper(quelle, "run"))
    check("die Hauptschleife haelt bei jeder Eingabe an",
          "self._hintergrund_halten()" in lauf)

    # -----------------------------------------------------------------------
    print()
    print("Test 4: JPG-Umstellung - Reste und Pausen")
    # -----------------------------------------------------------------------
    W = os.path.join(D, "cache")
    U = os.path.join(W, "hd", "aa")
    os.makedirs(U)
    tot = subprocess.Popen(["/bin/true"])
    tot.wait()
    leiche = os.path.join(U, "x.art.tmpjpg%d" % tot.pid)
    lebt = os.path.join(U, "y.art.tmpjpg%d" % os.getpid())
    andere = os.path.join(U, "z.art.tmp12_34")
    for p in (leiche, lebt, andere):
        open(p, "w").close()
    for i in range(60):
        with open(os.path.join(U, "f%02d.art" % i), "wb") as f:
            f.write(J.KOPF_JPG + b"\0" * 20)
    pausen = []
    zahl = J.lauf(W, 1024, 97, packen=lambda *a_: None, pause=0.01,
                  schlafen=pausen.append)
    check("der Rest eines beendeten Laufs ist weg", not os.path.exists(leiche))
    check("die Datei eines lebenden Prozesses und fremde .tmp bleiben",
          os.path.exists(lebt) and os.path.exists(andere))
    check("60 schon umgestellte: zwei Pausen statt keiner",
          zahl["s"] == 60 and len(pausen) == 2, (zahl["s"], len(pausen)))

    # -----------------------------------------------------------------------
    print()
    print("Test 5: der Cover-Download hoert auf SIGINT")
    # -----------------------------------------------------------------------
    prog = os.path.join(_REPO, "frontend", "mister_boxart.py")
    with open(prog, encoding="utf-8") as f:
        text = f.read()
    start = text[text.index('if __name__ == "__main__":'):]
    klein = os.path.join(D, "klein.py")
    with open(klein, "w") as f:
        f.write("import sys, time\ndef main():\n    print('bereit', "
                "flush=True)\n    time.sleep(30)\n" + start)
    # wie "frontend_boot.sh &": SIGINT ignoriert, und das Kind erbt es
    p = subprocess.Popen([sys.executable, "-u", klein],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         start_new_session=True,
                         preexec_fn=lambda: signal.signal(signal.SIGINT,
                                                          signal.SIG_IGN))
    p.stdout.readline()
    p.send_signal(signal.SIGINT)
    try:
        rest, _ = p.communicate(timeout=10)
        rechtzeitig = True
    except subprocess.TimeoutExpired:
        p.kill()
        rest, _ = p.communicate()
        rechtzeitig = False
    check("trotz geerbtem 'ignorieren' bricht er sauber ab",
          rechtzeitig and b"Abgebrochen" in rest, rest[-80:])

    # -----------------------------------------------------------------------
    print()
    print("Test 6: Meldungen auf der Roehre")
    # -----------------------------------------------------------------------
    from fe.translations import TRANSLATIONS as TT
    H.set_screen(320, 240)
    fr = H.make_frontend(page=0)
    platz = (320 - 2 * (320 * fm.OVERSCAN_X // 100)) // 8
    check("die kurze Fassung des Select-Hinweises passt in beiden Sprachen",
          all(len(TT["select_hint_kurz"][l_]) <= platz
              for l_ in ("de", "en")), platz)
    lang = "Eine wirklich sehr lange Meldung, die nie im Leben passt"
    kurz = fr._meldung_passend(lang)
    check("zu lang: am Ende gekuerzt", len(kurz) <= platz
          and kurz.endswith("~") and lang.startswith(kurz[:-1]), kurz)
    check("passend: unveraendert", fr._meldung_passend("kurz") == "kurz")
    fr.draw(lang)
    check("draw() kuerzt sie wirklich", fr._popup_message == kurz,
          fr._popup_message)
    H.set_screen(1920, 1080)
    fg = H.make_frontend(page=0)
    check("HDMI: unveraendert", fg._meldung_passend(lang) == lang)
    check("Filterdialog: der Text passt auf die Roehre, englisch auch",
          all(len(TT["filter_merken_name"][l_]) <= platz
              for l_ in ("de", "en")), TT["filter_merken_name"]["en"])
finally:
    shutil.rmtree(D, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
