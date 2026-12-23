#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 446: die Namensverzeichnisse entstehen auf dem zweiten Kern.

NUTZER: "dann mit punkt 4 weiter" - die Vorarbeit nach dem Start in einen
eigenen Prozess, und "schnee auch?".

  1  mit Helfer, aus dem Gemerkten und ohne Helfer: dasselbe Verzeichnis,
     Eintrag fuer Eintrag in derselben Reihenfolge
  2  jede Aenderung im Ordner wird bemerkt, auch bei gleicher Uhrzeit
  3  kaputte, halbe und fremde Dateien: neu gebaut, weggeraeumt
  4  der Helfer: Start, Ruhe, Tod, Spiel, Ende, fehlende Datei, Haenger
  5  Zeichenweg: wartet nie auf den Helfer
  6  Bench und Einbindung in frontend.py
  7  Bildwaechter: viele Rechtecke in einem Gang = jedes einzeln
"""
import os
import pickle
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import time

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.art as A                                              # noqa: E402
import fe.index_helfer as IH                                    # noqa: E402
import fe.index_worker as IW                                    # noqa: E402
import fe.namensindex as N                                      # noqa: E402

fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


def _zu_lange():
    print("FEHLER: der Test haengt")
    sys.stdout.flush()
    os._exit(1)


_frist = threading.Timer(90, _zu_lange)
_frist.daemon = True
_frist.start()

TMP = tempfile.mkdtemp(prefix="idx446_")
SPEICHER = os.path.join(TMP, "speicher")
WURZEL = os.path.join(TMP, "art")
DOCS = os.path.join(TMP, "docs")
r = random.Random(446)
WORTE = ["Super", "Mario", "Kart", "Zelda", "The", "Pokémon", "Ω", "II",
         "R-Type", "007", "1942", "(USA)", "(U)", "[!]", "(Europe) (Rev 1)",
         "{x}", "(offen", "Street", "Fighter", "ドラ", "&", "A'b"]


def namen_wuerfeln(n, endungen):
    aus = set()
    while len(aus) < n:
        kern = " ".join(r.choice(WORTE) for _ in range(r.randint(1, 4)))
        if r.random() < 0.3:
            kern = "%03d %s" % (r.randrange(999), kern)
        aus.add(kern + r.choice(endungen))
    return sorted(aus, key=lambda _x: r.random())


def fuellen(ordner, n, endungen=(".art", ".jpg", ".png", ".jpeg", ".JPG",
                                 ".txt", ".PNG", "")):
    os.makedirs(ordner, exist_ok=True)
    for fn in namen_wuerfeln(n, endungen):
        open(os.path.join(ordner, fn), "wb").close()


for sk, n in (("GROSS", 1500), ("MITTEL", 64), ("KLEIN", 63), ("LEER", 0)):
    fuellen(os.path.join(WURZEL, sk), n)
fuellen(os.path.join(WURZEL, "NURTEXT"), 120, (".txt",))
for paket in ("a", "b"):
    for unter, n in (("Named_Boxarts", 400), ("Covers", 90), ("covers2", 5)):
        fuellen(os.path.join(DOCS, paket, "GROSS", unter), n)
fuellen(os.path.join(DOCS, "a", "NURTEXT", "Covers"), 120, (".txt",))
SYSTEME = ("GROSS", "MITTEL", "KLEIN", "LEER", "NURTEXT", "GIBTSNICHT")

A._docs_ordner_alle = lambda sk: [
    p for p in (os.path.join(DOCS, x, sk) for x in ("a", "b"))
    if os.path.isdir(p)]
A._leer_bekannt = lambda ordner, zeugen: False
VERMERKT = []
A._leer_vermerken = lambda ordner, zeuge, zeugen: VERMERKT.append(ordner)
A._leer_vergessen = lambda ordner: None
A._leer_speichern = lambda *a, **k: None


def alle(zw):
    """Alle Verzeichnisse frisch - als Listen, damit die Reihenfolge
    mitzaehlt."""
    A._art_index_cache.clear()
    A._docs_index_cache.clear()
    del VERMERKT[:]
    aus = [list(A._art_index(WURZEL, sk, zw).items()) for sk in SYSTEME]
    aus += [list(A._docs_index(sk, "boxart", zw).items()) for sk in SYSTEME]
    return aus, list(VERMERKT)


def zw():
    pass


print("Test 1: dasselbe Verzeichnis auf jedem Weg")
A.INDEX_HELFER[0] = None
ohne = alle(zw)
check("die Vorlage ist nicht leer",
      len(ohne[0][0]) > 1500 and len(ohne[0][6]) > 400)
check("Ordner ohne Bilder und fehlende werden vermerkt",
      os.path.join(DOCS, "a", "NURTEXT", "Covers") in ohne[1]
      and os.path.join(DOCS, "a", "GROSS", "Artwork") in ohne[1])
helfer = A.INDEX_HELFER[0] = IH.IndexHelfer(speicher=SPEICHER)
check("neu gebaut auf dem zweiten Kern", alle(zw) == ohne)
gebaut = helfer.gebaut
check("er hat gebaut, und zwar jeden grossen Ordner einmal",
      gebaut == 6 and helfer.gemerkt == 0, (gebaut, helfer.gemerkt))
check("aus dem Gemerkten", alle(zw) == ohne)
check("beim zweiten Mal baut er nichts",
      helfer.gebaut == gebaut and helfer.gemerkt == gebaut,
      (helfer.gebaut, helfer.gemerkt))
check("Zeichenweg (ohne zwischendurch)", alle(None) == ohne)
check("je Ordner eine Datei, keine .tmp",
      len(os.listdir(SPEICHER)) == gebaut
      and all(f.endswith(".idx") for f in os.listdir(SPEICHER)))
# gegen die Fassung mit EINEM gemeinsamen Verzeichnis (bis Build 445)
gemeinsam = {}
for basis in A._docs_ordner_alle("GROSS"):
    for u in A.DOCS_UNTERORDNER:
        o = os.path.join(basis, u) if u else basis
        try:
            bilder = [f for f in os.listdir(o) if
                      f.rsplit(".", 1)[-1].lower() in ("jpg", "jpeg", "png")]
        except OSError:
            continue
        for f in bilder:
            gemeinsam.setdefault(f.rsplit(".", 1)[0], os.path.join(o, f))
        N._index_ergaenzen(gemeinsam, bilder,
                           lambda f, o=o: os.path.join(o, f))
check("mehrere Pakete: wie bis Build 445 in ein Verzeichnis gebaut",
      list(gemeinsam.items()) == ohne[0][6])

print("Test 2: Aenderungen im Ordner")
gross = os.path.join(WURZEL, "GROSS")
zeit = os.stat(gross)


def veraendert(was, tat):
    tat()
    os.utime(gross, ns=(zeit.st_atime_ns, zeit.st_mtime_ns))
    A.INDEX_HELFER[0] = None
    soll = alle(zw)
    A.INDEX_HELFER[0] = helfer
    vorher = helfer.gebaut
    # erst der Zeichenweg: der sieht das Alte und muss es verwerfen
    check(was + ": Zeichenweg", alle(None) == soll)
    check(was + ": zweiter Kern", alle(zw) == soll)
    check(was + ": nur dieser Ordner neu", helfer.gebaut == vorher + 1,
          helfer.gebaut - vorher)


neu = os.path.join(gross, "Ganz Neu (USA).art")
veraendert("eine Datei mehr", lambda: open(neu, "wb").close())
veraendert("umbenannt", lambda: os.rename(
    neu, os.path.join(gross, "Ganz Alt (USA).art")))
veraendert("eine Datei weniger", lambda: os.remove(
    os.path.join(gross, "Ganz Alt (USA).art")))
check("die Kennung haengt auch am Ordner und an der Art",
      len({N.kennung(a, o, ["x"]) for a in (N.ART, N.DOCS)
           for o in ("/a", "/b")}) == 4)
check("und an der Fassung dieses Moduls",
      N.FASSUNG == __import__("zlib").crc32(open(N.__file__, "rb").read()))

print("Test 3: kaputte Dateien")
A.INDEX_HELFER[0] = None
soll = alle(zw)
A.INDEX_HELFER[0] = helfer
alle(zw)
datei = N.datei_fuer(SPEICHER, N.ART, gross)
kenn = N.kennung(N.ART, gross, os.listdir(gross))
gut = open(datei, "rb").read()
check("die gute Datei laesst sich laden",
      list(N.laden(datei, kenn).items()) == soll[0][0])
teile = []
with open(datei, "rb") as f:
    while True:
        try:
            teile.append(pickle.load(f))
        except EOFError:
            break
check("in kleinen Stuecken abgelegt",
      all(len(t) <= N.LADE_HAPPEN for t in teile[1:-1]) and len(teile) > 4)
rufe = [0]


def zaehlen():
    rufe[0] += 1


N.laden(datei, kenn, zaehlen)
check("zwischen zwei Stuecken wird innegehalten", rufe[0] == len(teile) - 2)
for was, inhalt in (("halb", gut[:len(gut) // 2]), ("leer", b""),
                    ("Muell", b"\x80\x04" + bytes(500)),
                    ("ohne Schlussstein", gut[:-10]),
                    ("ein Stueck fehlt",
                     b"".join(pickle.dumps(t, 4) for t in
                              teile[:2] + teile[3:]))):
    with open(datei, "wb") as f:
        f.write(inhalt)
    check(was + ": der Zeichenweg baut selbst", alle(None) == soll)
    if was in ("halb", "ohne Schlussstein", "ein Stueck fehlt"):
        check(was + ": die Datei ist weg", not os.path.exists(datei))
    alle(zw)
    check(was + ": danach wieder richtig", alle(zw) == soll
          and open(datei, "rb").read() == gut)
check("falsche Kennung: None, Datei bleibt",
      N.laden(datei, "x") is None and os.path.exists(datei))


def unterbrechen():
    raise N.IndexUnterbrochen()


try:
    N.laden(datei, kenn, unterbrechen)
    durch = False
except N.IndexUnterbrochen:
    durch = True
check("eine Unterbrechung geht durch und loescht nichts",
      durch and os.path.exists(datei))
sperre = os.path.join(TMP, "keinordner")
open(sperre, "wb").close()
antwort = IW.bearbeiten({"art": N.ART, "ordner": gross,
                         "speicher": sperre}, ausweich=TMP + "/ausweich")
check("Karte nicht beschreibbar: Ausweichordner",
      antwort["status"] == "ok" and antwort["datei"].startswith(
          TMP + "/ausweich"))
antwort = IW.bearbeiten({"art": N.ART, "ordner": gross,
                         "speicher": sperre}, ausweich=sperre)
check("auch der nicht: das Frontend baut selbst",
      antwort["status"] == "klein")

print("Test 4: der Helfer")
p1 = helfer._proc
check("er laeuft als eigener Prozess",
      p1 is not None and p1.poll() is None and p1.pid != os.getpid())
check("mit Rueckstellung (nice)", os.getpriority(os.PRIO_PROCESS, p1.pid)
      >= min(19, os.getpriority(os.PRIO_PROCESS, 0) + 10))
p1.kill()
p1.wait()
antwort = helfer.fragen(N.ART, gross)
check("gestorben: schon DIESE Frage bekommt eine Antwort",
      antwort is not None and antwort["status"] == "ok", antwort)
check("gestorben: die naechste Frage startet ihn neu", alle(zw) == soll
      and helfer._proc is not p1 and helfer._fehler == 0)
# Ein Spiel: waehrend es laeuft, darf nichts von uns auf dem zweiten Kern
# sitzen - auch nicht, weil ein Faden der Vorarbeit gerade fragt.
gestartet = []
_popen = helfer._popen
helfer._popen = lambda *a, **k: (gestartet.append(1), _popen(*a, **k))[1]
pp = helfer._proc
t0 = time.perf_counter()
helfer.anhalten()
dauer = time.perf_counter() - t0
pp.wait(timeout=5)
antw = []
f_ = threading.Thread(target=lambda: antw.append(helfer.fragen(N.ART, gross)),
                      daemon=True)
f_.start()
time.sleep(0.5)
check("im Spiel: er ist weg, und keine Frage startet ihn",
      dauer < 0.1 and not gestartet and not antw and f_.is_alive(),
      (dauer, gestartet, antw))
check("der Zeichenweg kommt im Spiel ohne ihn aus", alle(None) == soll
      and not gestartet)
helfer.weiter()
f_.join(10)
check("nach dem Spiel bekommt der Wartende seine Antwort",
      len(antw) == 1 and antw[0]["status"] == "ok" and gestartet == [1],
      (antw, gestartet))
helfer._popen = _popen
check("und es geht weiter", alle(zw) == soll)
p2 = helfer._proc
p2.stdin.close()
check("Eingabe zu: er geht von selbst", p2.wait(timeout=5) == 0)
check("und die Frage danach klappt", alle(zw) == soll)
aus = subprocess.run(
    [sys.executable, "-c",
     "import sys; sys.path.insert(0, %r)\n"
     "import fe.index_worker as W, os, time\n"
     "a, b = os.pipe(); t = time.time()\n"
     "print(list(W.zeilen(a, 0.3)), time.time() - t < 3)"
     % os.path.join(REPO, "frontend")],
    stdout=subprocess.PIPE, timeout=20).stdout
check("keine Arbeit mehr: er beendet sich nach der Ruhezeit",
      aus.strip() == b"[] True", aus)
a_, b_ = os.pipe()
os.write(b_, b"eins\nzw")
os.write(b_, b"ei\ndrei\n")
os.close(b_)
check("Zeilen in beliebigen Stuecken",
      list(IW.zeilen(a_, 1)) == [b"eins", b"zwei", b"drei"])
os.close(a_)
check("kein Startweg ueber fork: close_fds=False",
      "close_fds=False" in open(IH.__file__, encoding="utf-8").read())

fehlt = IH.IndexHelfer(speicher=SPEICHER, worker=TMP + "/gibtsnicht.py")
A.INDEX_HELFER[0] = fehlt
check("Arbeitsdatei fehlt: das Frontend baut selbst", alle(zw) == soll
      and fehlt._proc is None)


def kein_start(*_a, **_k):
    raise OSError("nein")


stur = A.INDEX_HELFER[0] = IH.IndexHelfer(speicher=SPEICHER, popen=kein_start)
check("nicht startbar: das Frontend baut selbst", alle(zw) == soll)
check("und nach drei Versuchen ist Schluss", stur._fehler == 3, stur._fehler)

stumm = os.path.join(TMP, "stumm.py")
with open(stumm, "w") as f:
    f.write("import time\ntime.sleep(60)\n")
haengt = IH.IndexHelfer(speicher=SPEICHER, worker=stumm)
haengt.FRIST_S = 0.2
t0 = time.perf_counter()
check("er antwortet nicht: None nach der Frist",
      haengt.fragen(N.ART, gross) is None
      and time.perf_counter() - t0 < 10 and haengt._proc is None)
wer = IH.IndexHelfer(speicher=SPEICHER, worker=stumm)
antw = []
f_ = threading.Thread(target=lambda: antw.append(wer.fragen(N.ART, gross)))
f_.start()
while wer._proc is None:
    time.sleep(0.01)
time.sleep(0.2)
t0 = time.perf_counter()
wer.beenden()
dauer = time.perf_counter() - t0
f_.join(10)
check("beenden() wartet nicht, und der Wartende kommt frei",
      dauer < 0.1 and antw == [None] and not f_.is_alive(), (dauer, antw))
wer = IH.IndexHelfer(speicher=SPEICHER, worker=stumm)
wer.anhalten()
antw = []
f_ = threading.Thread(target=lambda: antw.append(wer.fragen(N.ART, gross)),
                      daemon=True)
f_.start()
time.sleep(0.1)
wer.beenden()
f_.join(5)
check("auch wer ein Spiel abwartet, kommt beim Ende frei",
      antw == [None] and wer._proc is None, antw)
wer = IH.IndexHelfer(speicher=SPEICHER, worker=stumm)
f_ = threading.Thread(target=lambda: wer.fragen(N.ART, gross), daemon=True)
f_.start()
while wer._proc is None:
    time.sleep(0.01)
pp = wer._proc
wer._toeten = lambda: None          # Spielstart genau beim Starten
wer.anhalten()
time.sleep(1.5)
check("Spielstart mitten in der Frage: er raeumt sich selbst ab",
      pp.poll() is not None and wer._proc is None)
del wer._toeten
wer.beenden()
f_.join(5)
check("danach startet nichts mehr", wer.fragen(N.ART, gross) is None
      and wer._proc is None)
A.INDEX_HELFER[0] = helfer
try:
    A._ordner_index(N.DOCS, TMP + "/nix", zw, True)
    art_ = None
except OSError as e:
    art_ = type(e)
check("fehlender Ordner: FileNotFoundError", art_ is FileNotFoundError, art_)

print("Test 5: der Zeichenweg fragt den Helfer nie")


class Verboten(object):
    speicher = SPEICHER

    def fragen(self, *_a):
        raise AssertionError("gefragt")


A.INDEX_HELFER[0] = Verboten()
try:
    ok = alle(None) == soll
except AssertionError:
    ok = False
check("ohne zwischendurch wird nicht gewartet", ok)
A.INDEX_HELFER[0] = helfer

print("Test 6: Einbindung")
q = open(os.path.join(REPO, "frontend", "frontend.py"),
         encoding="utf-8").read()
check("frontend.py setzt den Helfer", "INDEX_HELFER[0] = IndexHelfer()" in q)
i = q.index("INDEX_HELFER[0].anhalten()")
check("vor dem Spiel: anhalten()", "launch_core(path)" in q[i:i + 400])
i = q.index("INDEX_HELFER[0].weiter()")
check("nach dem Spiel: weiter()", "self._hg_spiel = False" in q[i - 200:i])
check("beim Ende: beenden()", "INDEX_HELFER[0].beenden()" in q)
import fe.sicherung as SI                                       # noqa: E402
check("die Sicherung laesst sie draussen",
      not SI.gehoert_hinein(os.path.basename(N.SPEICHER)))
import fe.bench as B                                            # noqa: E402
zeilen = []
A.INDEX_WARM_WURZELN = (WURZEL,)
B._abschnitt_p_zweiter_kern(zeilen.append, A, SYSTEME)
text = "\n".join(zeilen)
check("Bench P Teil 4 laeuft", "neu gebaut" in text and "gemerkt (2" in text
      and "Ordner gebaut 6, gemerkt 6" in text, text)
gesehen = []
_selbst = B._abschnitt_p_selbst
A.INDEX_HELFER[0] = helfer
B._abschnitt_p_selbst = lambda *a: gesehen.append(A.INDEX_HELFER[0])
B._abschnitt_p(zeilen.append, None, None, A, None)
B._abschnitt_p_selbst = _selbst
check("Teile 1 bis 3 ohne Helfer, danach ist er wieder da",
      gesehen == [None] and A.INDEX_HELFER[0] is helfer)
helfer.beenden()

print("Test 7: Bildwaechter")
os.environ["DRAGEND_BILDWAECHTER"] = "8"
fe = H.make_frontend(page=0, titles=["a", "b"])
fb = fe.fb
fb._waechter_einrichten()
check("er laeuft", fb._waechter_an and len(fb._waechter_offsets) > 8)
abw = 0
for runde in range(300):
    fb._waechter_soll[:] = bytes(len(fb._waechter_soll))
    fb._waechter_gueltig[:] = [False] * len(fb._waechter_gueltig)
    for off in fb._waechter_offsets:
        fb.buf[off:off + 64] = bytes(r.getrandbits(8) for _ in range(64))
    st = []
    for _ in range(r.choice((0, 1, 3, 110))):
        y = r.randrange(fb.height)
        st.append((0, y, 9, r.choice((1, 2, 9, 200))))
    st = [(x, y, w, min(h, fb.height - y)) for x, y, w, h in st]
    fb._waechter_merken_viele(st)
    eins = bytes(fb._waechter_soll), list(fb._waechter_gueltig)
    fb._waechter_soll[:] = bytes(len(fb._waechter_soll))
    fb._waechter_gueltig[:] = [False] * len(fb._waechter_gueltig)
    for (_x, y, _w, h) in st:
        fb._waechter_merken(y, y + h)
    abw += eins != (bytes(fb._waechter_soll), list(fb._waechter_gueltig))
check("viele Rechtecke in einem Gang wie jedes einzeln", abw == 0, abw)
puf = fb.buf
fb.mm[:] = puf
fb._waechter_merken()
repariert = fb._waechter_repariert
for z in range(9):
    o = z * fb.stride + 20
    puf[o:o + 36] = bytes([200 - z]) * 36
fb.flip_rechtecke([(5, 0, 9, 9), (50, 40, 9, 9)], skip_vsync=True)
check("nach dem Flip gibt es keinen Fehlalarm",
      not any(fb._waechter_pruefen() for _ in range(20)))
check("und das Neue steht auf dem Schirm, ohne Vollbild-Kopie",
      fb.mm[20:24] == bytes([200]) * 4
      and fb._waechter_repariert == repariert)
fb.mm[0:fb.stride] = bytes([77]) * fb.stride
for _ in range(20):
    if fb._waechter_pruefen():
        gefunden = True
        break
else:
    gefunden = False
check("Fremdes auf dem Schirm findet er weiter", gefunden)

shutil.rmtree(TMP, ignore_errors=True)
print()
if fehler:
    print("ROT: %d" % len(fehler))
    for x in fehler:
        print("  -", x)
    sys.exit(1)
print("ALLES GRUEN")
