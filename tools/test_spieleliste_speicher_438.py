"""Die Spieleliste im Speicher (Build 438).

GEMESSEN AUF DEM GERAET: fuenf Sekunden nachdem das Menue stand, kam
die Spieleliste ein zweites Mal aus der Cache-Datei ("START davon
scan_games() 770 ms"). Ausgeloest hat es ein gewoehnlicher Neuaufbau
der Kategorien - die RetroAchievements-Daten aus dem Hintergrund.

Seit Build 438 merkt sich scan_games() das zuletzt gelieferte Ergebnis
zusammen mit dem Fingerabdruck und dem Stand der Cache-Datei. Geprueft
wird hier, dass dieser Weg GENAU DAS liefert, was die Datei geliefert
haette, und in jedem anderen Fall den normalen Weg geht:

  1. Zweiter Aufruf ohne Aenderung: weder Platte noch Cache-Datei.
  2. Frische Knoten je Aufruf - ohne die "_"-Merker des Frontends,
     und eine Aenderung am gelieferten Baum erreicht den naechsten nicht.
  3. Fingerabdruck anders -> normaler Weg.
  4. force / erzwingen -> normaler Weg, das Ergebnis ersetzt den Speicher.
  5. Cache-Datei geloescht oder ersetzt -> normaler Weg.
  6. Ergebnis, das die Datei nicht geliefert haette (USB nicht sicher
     bereit, Schreiben fehlgeschlagen) -> wird nicht gemerkt.
  7. Ein laufender Vorlauf geht vor.
  8. Am Frontend: der Neuaufbau nennt seinen Anlass.

Ausfuehren:
    python3 tools/test_spieleliste_speicher_438.py
"""
import os
import shutil
import sys
import tempfile
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _harness as H                                        # noqa: E402

import fe.scan as S                                         # noqa: E402

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(label)


def _baum(praefix, n):
    return {"folders": {"Unter": {"folders": {"Tief": {
                "folders": {}, "items": [("%s tief" % praefix, "game",
                                          ("/x/%s/t.rom" % praefix,))]}},
                "items": [("%s unter" % praefix, "game",
                           ("/x/%s/u.rom" % praefix,))]}},
            "items": [("%s %03d" % (praefix, i), "game",
                       ("/x/%s/%03d.rom" % (praefix, i),))
                      for i in range(n)]}


class Pruefstand(object):
    """Cache-Datei in einen eigenen Ordner, Fingerabdruck und Platte
    als Attrappen mit Zaehlern. /media/fat wird nicht angefasst."""

    def __enter__(self):
        self.d = tempfile.mkdtemp(prefix="spl438_")
        self.alt = dict((n, getattr(S, n)) for n in (
            "GAMES_CACHE", "GAMES_CACHE_OLD_JSON", "_games_signature",
            "_scan_games_disk", "_wait_for_usb_stable", "_cache_kopf_lesen",
            "_cache_schreiben", "LOG", "ordner_merken"))
        S.GAMES_CACHE = os.path.join(self.d, "games_cache.pkl")
        S.GAMES_CACHE_OLD_JSON = os.path.join(self.d, "games_cache.json")
        self.sig = [("__v", 1), ("fat:NES", 1), ("fat:SNES", 1)]
        self.per = {"NES": "n1", "SNES": "s1"}
        self.platte = 0
        self.kopf = 0
        self.usb_ok = True
        self.log = []
        self.schreiben_kaputt = False
        self.inhalt = {"NES": 30, "SNES": 20}
        _kopf = self.alt["_cache_kopf_lesen"]
        _schreiben = self.alt["_cache_schreiben"]

        def sig():
            return list(self.sig), dict(self.per)

        def platte(progress_cb=None, only_syskeys=None):
            self.platte += 1
            return [("Sys %s" % sk, _baum(sk, self.inhalt[sk]), sk)
                    for sk in sorted(self.inhalt)
                    if only_syskeys is None or sk in only_syskeys]

        def kopf():
            self.kopf += 1
            return _kopf()

        def schreiben(*a, **k):
            if self.schreiben_kaputt:
                raise OSError("Platte voll (Attrappe)")
            return _schreiben(*a, **k)

        S._games_signature = sig
        S._scan_games_disk = platte
        S._wait_for_usb_stable = lambda *a, **k: self.usb_ok
        S._cache_kopf_lesen = kopf
        S._cache_schreiben = schreiben
        S.LOG = lambda m: self.log.append(m)
        S.ordner_merken = lambda s: None
        S.spieleliste_vergessen()
        S._VORLADEN["faden"] = None
        return self

    def zaehler(self):
        return (self.platte, self.kopf)

    def __exit__(self, *a):
        for n, v in self.alt.items():
            setattr(S, n, v)
        S.spieleliste_vergessen()
        shutil.rmtree(self.d, ignore_errors=True)
        return False


def _alle_knoten(cats):
    raus = []
    for _d, node, _sk in cats:
        offen = [node]
        while offen:
            n = offen.pop()
            raus.append(n)
            offen.extend(n.get("folders", {}).values())
    return raus


def _form(cats):
    """Inhalt ohne Merker - zum Vergleichen."""
    def k(n):
        return {"items": list(n.get("items", [])),
                "folders": dict((a, k(b)) for a, b
                                in n.get("folders", {}).items())}
    return [(d, k(n), sk) for d, n, sk in cats]


# ---------------------------------------------------------------------------
print("Test 1: der zweite Aufruf liest weder Platte noch Datei")
# ---------------------------------------------------------------------------
with Pruefstand() as P:
    erst = S.scan_games()
    check("der erste Aufruf liest die Platte", P.platte == 1, str(P.zaehler()))
    check("und schreibt die Cache-Datei", os.path.exists(S.GAMES_CACHE))
    stand = P.zaehler()
    zweit = S.scan_games()
    check("der zweite liest NICHTS", P.zaehler() == stand,
          "%s -> %s" % (stand, P.zaehler()))
    check("und sagt es im Protokoll",
          any("aus dem Speicher" in m for m in P.log))
    check("derselbe Inhalt", _form(zweit) == _form(erst))
    # Gegenprobe: genau das haette die Datei geliefert.
    _s, _p, h = S._cache_kopf_lesen()
    check("genau das, was die Datei liefert",
          _form(zweit) == _form(S._cache_systeme_lesen(h)))
    check("eine Liste wie bisher", isinstance(zweit, list))

# ---------------------------------------------------------------------------
print()
print("Test 2: frische Knoten je Aufruf")
# ---------------------------------------------------------------------------
with Pruefstand() as P:
    a = S.scan_games()
    # So wie das Frontend: Merker an die Knoten, Liste umbauen.
    for n in _alle_knoten(a):
        n["_display_items_cache"] = ["alt"]
        n["_ordner_zahlen_cache"] = {"x": 1}
    a.insert(0, ("Weiterspielen", {"folders": {}, "items": []}, None))
    a[1][1]["items"].append(("Fremd", "game", ("/x",)))
    a[1][1]["folders"]["Neu"] = {"folders": {}, "items": []}
    b = S.scan_games()
    check("die umgebaute Liste erreicht den naechsten Aufruf nicht",
          len(b) == 2 and b[0][2] == "NES", str([e[2] for e in b]))
    check("kein einziger Knoten mit Merker",
          not [n for n in _alle_knoten(b)
               if any(str(k).startswith("_") for k in n)])
    check("keine fremden Eintraege",
          ("Fremd", "game", ("/x",)) not in b[0][1]["items"]
          and "Neu" not in b[0][1]["folders"])
    ka, kb = _alle_knoten(a), _alle_knoten(b)
    check("kein Knoten-Objekt geteilt",
          not (set(map(id, ka)) & set(map(id, kb))))
    check("keine Liste geteilt",
          not (set(id(n["items"]) for n in ka)
               & set(id(n["items"]) for n in kb)))
    check("die Tiefe bleibt",
          b[0][1]["folders"]["Unter"]["folders"]["Tief"]["items"]
          == [("NES tief", "game", ("/x/NES/t.rom",))])
    c = S.scan_games()
    check("und ein dritter Aufruf ist wieder frisch",
          not (set(map(id, _alle_knoten(c))) & set(map(id, kb))))
    # Und haengt doch einmal jemand etwas an die GEMERKTEN Knoten:
    # zurueck kommt es trotzdem nicht.
    for n in _alle_knoten(S._SPEICHER["cats"]):
        n["_display_items_cache"] = ["alt"]
    d = S.scan_games()
    check("Merker an den gemerkten Knoten kommen nicht mit",
          not [n for n in _alle_knoten(d)
               if any(str(k).startswith("_") for k in n)])

# ---------------------------------------------------------------------------
print()
print("Test 3: Fingerabdruck anders -> normaler Weg")
# ---------------------------------------------------------------------------
with Pruefstand() as P:
    S.scan_games()
    P.sig = P.sig + [("usb0:NES", 7)]
    P.per = {"NES": "n2", "SNES": "s1"}
    P.inhalt["NES"] = 31
    stand = P.zaehler()
    neu = S.scan_games()
    check("liest wieder (inkrementell)", P.platte == stand[0] + 1,
          "%s -> %s" % (stand, P.zaehler()))
    check("mit dem neuen Spiel", len(neu[0][1]["items"]) == 31,
          str(len(neu[0][1]["items"])))
    stand = P.zaehler()
    S.scan_games()
    check("danach wieder aus dem Speicher", P.zaehler() == stand)

# ---------------------------------------------------------------------------
print()
print("Test 4: force und erzwingen gehen den normalen Weg")
# ---------------------------------------------------------------------------
with Pruefstand() as P:
    S.scan_games()
    P.inhalt["SNES"] = 22
    stand = P.zaehler()
    neu = S.scan_games(force=True)
    check("force liest die Platte", P.platte == stand[0] + 1)
    check("und liefert das Neue", len(neu[1][1]["items"]) == 22)
    stand = P.zaehler()
    nochmal = S.scan_games()
    check("der Speicher hat danach das Neue", P.zaehler() == stand
          and len(nochmal[1][1]["items"]) == 22)
    P.inhalt["NES"] = 33
    stand = P.zaehler()
    neu = S.scan_games(erzwingen={"NES"})
    check("erzwingen liest die Platte", P.platte == stand[0] + 1)
    check("und liefert das Neue", len(neu[0][1]["items"]) == 33)
    stand = P.zaehler()
    nochmal = S.scan_games()
    check("der Speicher hat danach das Neue",
          P.zaehler() == stand and len(nochmal[0][1]["items"]) == 33)

# ---------------------------------------------------------------------------
print()
print("Test 5: Cache-Datei geloescht oder ersetzt")
# ---------------------------------------------------------------------------
with Pruefstand() as P:
    S.scan_games()
    os.remove(S.GAMES_CACHE)
    stand = P.zaehler()
    S.scan_games()
    check("geloescht: liest die Platte", P.platte == stand[0] + 1,
          "%s -> %s" % (stand, P.zaehler()))
    # Ein anderes Programm schreibt eine Datei mit demselben
    # Fingerabdruck, aber anderem Inhalt.
    anders = [("Sys NES", _baum("NES", 5), "NES"),
              ("Sys SNES", _baum("SNES", 5), "SNES")]
    S._cache_schreiben(P.sig, P.per, anders)
    stand = P.zaehler()
    erg = S.scan_games()
    check("ersetzt: liest die Datei", P.kopf == stand[1] + 1,
          "%s -> %s" % (stand, P.zaehler()))
    check("und liefert, was darin steht", len(erg[0][1]["items"]) == 5)

# ---------------------------------------------------------------------------
print()
print("Test 6: was die Datei nicht geliefert haette, wird nicht gemerkt")
# ---------------------------------------------------------------------------
with Pruefstand() as P:
    P.usb_ok = False
    S.scan_games(force=True)
    check("USB nicht sicher bereit: nichts gemerkt",
          S._SPEICHER["cats"] is None)
with Pruefstand() as P:
    # Dasselbe mit einer Cache-Datei und einem Speicher von vorher:
    # beides muss danach ungueltig sein.
    S.scan_games()
    P.usb_ok = False
    P.inhalt["NES"] = 12
    S.scan_games(force=True)
    check("mit altem Speicher: der Speicher ist geleert",
          S._SPEICHER["cats"] is None)
    P.usb_ok = True
    stand = P.zaehler()
    S.scan_games()
    check("der naechste Aufruf geht den normalen Weg",
          P.zaehler() != stand, "%s -> %s" % (stand, P.zaehler()))
with Pruefstand() as P:
    S.scan_games()
    P.schreiben_kaputt = True
    P.inhalt["NES"] = 12
    S.scan_games(force=True)
    check("Schreiben fehlgeschlagen: nichts gemerkt",
          S._SPEICHER["cats"] is None)
    stand = P.zaehler()
    S.scan_games()
    check("der naechste Aufruf liest wieder", P.zaehler() != stand,
          "%s -> %s" % (stand, P.zaehler()))

# ---------------------------------------------------------------------------
print()
print("Test 7: ein Vorlauf geht vor")
# ---------------------------------------------------------------------------
with Pruefstand() as P:
    S.scan_games()
    f = threading.Thread(target=lambda: None)
    f.start()
    f.join()
    S._VORLADEN["faden"] = f
    S._VORLADEN["ergebnis"] = None
    stand = P.zaehler()
    S.scan_games()
    check("mit Vorlauf: die Datei wird gelesen", P.kopf == stand[1] + 1,
          "%s -> %s" % (stand, P.zaehler()))
    check("und der Vorlauf ist abgeholt", S._VORLADEN["faden"] is None)

# ---------------------------------------------------------------------------
print()
print("Test 8: am Frontend nennt der Neuaufbau seinen Anlass")
# ---------------------------------------------------------------------------
H.set_screen(1920, 1080)
fe = H.make_frontend(page=0)
_log = []
_alt_log = H.fm.LOG
H.fm.LOG = lambda m: _log.append(m)
try:
    def _maybe_rebuild_ra_categories_attrappe(f):
        f._rebuild_categories_preserving_selection()
    _maybe_rebuild_ra_categories_attrappe(fe)
finally:
    H.fm.LOG = _alt_log
_z = [m for m in _log if m.startswith("Kategorien neu aufgebaut")]
check("eine Zeile mit Anlass", len(_z) == 1, repr(_z))
check("der Anlass ist der Aufrufer",
      _z and "(Anlass: _maybe_rebuild_ra_categories_attrappe," in _z[0],
      repr(_z))
check("die Echte ruft genau diesen Weg",
      "self._rebuild_categories_preserving_selection()" in H.nur_code(
          H.koerper(open(os.path.join(_REPO, "frontend", "frontend.py"),
                         encoding="utf-8").read(),
                    "_maybe_rebuild_ra_categories")))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
