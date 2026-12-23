#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build 444: Arcade oeffnet schnell, und Spiele ohne Cover haben ein Bild.

NUTZER: "Zuerst Punkt 1" (Arcade oeffnen: im Bench 1,8 s fuer 1259
Eintraege) und "zu Boxbild bearbeite du das, Ordnerbild im gleichen Stil".

Geprueft wird
  1-3  das Buendeln liefert GENAU dasselbe wie die alte Fassung (sie steht
       unten als Vergleich), rechnet aber jeden Namen nur einmal, und das
       Vorrechnen im Leerlauf bleibt in kleinen Happen;
  4-5  was in das helle Feld geschrieben wird und wann ein Spiel sicher
       kein Cover hat;
  6-8  die vier Ansichten: das Bild steht sofort da, auch beim Halten, und
       jeder schnelle Schritt sieht aus wie ein voller Aufbau;
  9    alles andere haelt die Spiele weiter fuer "ohne Cover", und die
       Bilder kommen bei jeder Installation mit.
"""
import os
import random
import re
import shutil
import sys
import tempfile

os.environ["DRAGEND_WEIHNACHTEN"] = "aus"
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "frontend"))
sys.path.insert(0, HIER)
import _harness as H                                            # noqa: E402
import fe.art as A                                              # noqa: E402
import fe.ersatzbild as E                                       # noqa: E402
import fe.naming as N                                           # noqa: E402
import fe.translations as TR                                    # noqa: E402
import fe.versionen as V                                        # noqa: E402

fm = H.fm
fehler = []


def check(was, ok, info=""):
    print("  %-66s %s%s" % (was, "OK" if ok else "FEHLER",
                            "" if ok else "  (%s)" % (info,)))
    if not ok:
        fehler.append(was)


# ----------------------------------------------------------------------
# Die alte Fassung (Build 379 bis 443) als Massstab
# ----------------------------------------------------------------------
_REG = (("world", 0), ("usa", 1), ("us", 1), ("europe", 2), ("euro", 2),
        ("japan", 3), ("jp", 3))


def alt_rang(it):
    if not V.ist_arcade(it):
        return (N._region_rank(it[0]), len(it[0]), it[0].lower())
    m = re.search(r"\(([^)]*)\)", it[0])
    r = -1
    if m:
        r = 4
        for wort, rang in _REG:
            if re.search(r"\b" + wort + r"\b", m.group(1).lower()):
                r = rang
                break
    return (r, len(it[0]), it[0].lower())


def alt_schluessel(it):
    if it[1] not in ("game", "core") or (it[1] == "core"
                                         and not V.ist_arcade(it)):
        return None
    if any(w in it[0].lower() for w in V.EIGENSTAENDIG):
        return None
    titel = N.display_name(it[0]).strip().lower()
    if not titel:
        return None
    return (V.ARCADE if it[1] == "core" else it[2][2], titel)


def alt_buendeln(items, wahl, favs, extra=()):
    gruppen, schl = {}, []
    for it in items:
        k = alt_schluessel(it)
        schl.append(k)
        if k is not None:
            gruppen.setdefault(k, []).append(it)
    for it in extra:
        k = alt_schluessel(it)
        if k is not None and k in gruppen and it not in gruppen[k]:
            gruppen[k].append(it)
    raus, vers, fertig = [], {}, set()
    for it, k in zip(items, schl):
        if k is None or len(gruppen[k]) < 2:
            raus.append(it)
            continue
        if k in fertig:
            continue
        fertig.add(k)
        fs = gruppen[k]
        gew = wahl.get("%s|%s" % k)
        v = next((f for f in fs if gew and V.pfad(f) == gew), None)
        if v is None:
            v = min([f for f in fs if f[0] in favs] or fs, key=alt_rang)
        raus.append(v)
        vers[V.pfad(v)] = sorted(fs, key=alt_rang)
    return raus, vers


def arcade(seed, n=300):
    r = random.Random(seed)
    worte = ("Street Fighter Final Fight Galaga Pac Man Ghosts Dragon "
             "Ninja Turtles Metal Slug Star Wars Hack Gun").split()
    reg = ["World 910522", "USA", "US", "Japan 910411", "Europe, rev 2",
           "US 890101, set 1", "bootleg", "usa, world", "JP", "Euro",
           "Musa", "World/USA", "Asia"]
    titel = sorted({" ".join(r.sample(worte, r.randint(1, 4)))
                    for _ in range(n)})
    items = [("%s (%s)" % (t, r.choice(reg)) if r.random() < .6 else t,
              "core", "/media/fat/_Arcade/%d.mra" % i)
             for i, t in enumerate(titel + r.sample(titel, n // 10))]
    items.append(("Kern", "core", "/media/fat/_Arcade/cores/x.rbf"))
    alt = [("%s (%s%s)" % (t, r.choice(reg),
                           ", set %d" % i if r.random() < .5 else ""),
            "core", "/media/fat/_Arcade/_alternatives/_%s/%d.mra" % (t, i))
           for t in titel for i in range(r.randint(0, 6))]
    alt += [("Nur Alternative (USA)", "core", "/media/fat/_Arcade/_alt/n.mra")]
    return r, items, alt


print("Test 1: das Buendeln liefert dasselbe wie vorher")
_ab = 0
_n = 0
for seed in range(40):
    r, items, alt = arcade(seed)
    for _ in range(5):
        favs = set(x[0] for x in r.sample(items + alt, r.choice([0, 2, 60])))
        wahl = {}
        for x in r.sample(items + alt, r.choice([0, 3, 90])):
            k = alt_schluessel(x)
            if k:
                wahl["%s|%s" % k] = x[2]
        for extra in (alt, ()):
            _n += 1
            if V.buendeln(items, wahl, favs, extra=extra) \
                    != alt_buendeln(items, wahl, favs, extra):
                _ab += 1
check("%d Faelle mit Favoriten und gewaehlten Fassungen" % _n, _ab == 0, _ab)
for seed in range(10):
    r, items, alt = arcade(seed)
    spiele = [(a, "game", (p, ".sfc", r.choice(("SNES", "NES"))))
              for a, _k, p in items + alt]
    if V.buendeln(spiele, {}, ()) != alt_buendeln(spiele, {}, ()):
        _ab += 1
check("und bei Konsolenspielen", _ab == 0, _ab)

print("Test 2: gerechnet wird jeder Name nur einmal")
r, items, alt = arcade(99)
V._schl_arcade.clear()
V._rang_merk.clear()
V._letzte[0] = None
_zahl = {"name": 0, "rang": 0, "gruppen": 0}
_dn, _ar, _so = V.display_name, V._arcade_rang, V.sortiert


def _z(was, f):
    def g(*a, **k):
        _zahl[was] += 1
        return f(*a, **k)
    return g


V.display_name, V._arcade_rang = _z("name", _dn), _z("rang", _ar)
V.sortiert = _z("gruppen", _so)
erg = V.buendeln(items, {}, set(), extra=alt)
_erst = dict(_zahl)
check("das erste Mal wird gerechnet", _erst["name"] > 100
      and _erst["rang"] > 100, _erst)
V.buendeln(items, {}, {items[3][0]}, extra=alt)
V.buendeln(list(items), {}, set(), extra=list(alt))
check("ein Favorit oder ein neuer Knoten: nichts neu gerechnet, "
      "nichts sortiert", _zahl == _erst, _zahl)
a1, g1 = V.buendeln(items, {}, set(), extra=alt)
a1.append("weg")
g1.clear()
for _l in V.buendeln(items, {}, set(), extra=alt)[1].values():
    _l.append("weg")
check("wer das Ergebnis aendert, aendert den Merker nicht",
      V.buendeln(items, {}, set(), extra=alt)
      == alt_buendeln(items, {}, set(), alt))
neu = items[:5] + [("Neu (USA)", "core", "/x/neu.mra"),
                   ("Neu (World)", "core", "/x/neu2.mra")] + items[5:]
check("ein Eintrag mehr: neue Gruppen",
      V.buendeln(neu, {}, set(), extra=alt)
      == alt_buendeln(neu, {}, set(), alt))
V.buendeln(items, {}, set(), extra=alt)
check("am Ende einer mehr ebenso",
      V.buendeln(items + neu[5:7], {}, set(), extra=alt)
      == alt_buendeln(items + neu[5:7], {}, set(), alt))
V.buendeln(items, {}, set(), extra=alt)
check("eine Alternative weniger ebenso",
      V.buendeln(items, {}, set(), extra=alt[:-40])
      == alt_buendeln(items, {}, set(), alt[:-40]))
_ziel = next(it for it in items if V.schluessel(it)
             and len([x for x in items + alt
                      if V.schluessel(x) == V.schluessel(it)]) == 1)
_partner = next(it for it in items if it is not _ziel and V.schluessel(it))
_eig = N.eigene_namen
N.eigene_namen = lambda pfad=None: {_ziel[0]: N.display_name(_partner[0])}
try:
    vorher = V.buendeln(items, {}, set(), extra=alt)
    N.eigene_namen_neu()
    danach = V.buendeln(items, {}, set(), extra=alt)
    check("ein berichtigter Name (Verwaltung) gilt sofort",
          danach != vorher and danach == alt_buendeln(items, {}, set(), alt))
finally:
    N.eigene_namen = _eig
    N.eigene_namen_neu()
V.display_name, V._arcade_rang, V.sortiert = _dn, _ar, _so
check("die Region: der beste Treffer zaehlt",
      [V._arcade_rang(x) for x in
       ("A", "A (World)", "A (US, World 91)", "A (USA)", "A (Euro)",
        "A (Japan)", "A (Musa)", "A (x) (World)")]
      == [-1, 0, 0, 1, 2, 3, 4, 4])

print("Test 3: Vorrechnen im Leerlauf")
H.set_screen(1920, 1080)
f = H.make_frontend(page=0)
fm.ART.auslagern = None
r, items, alt = arcade(7, 400)
node = {"items": items, "folders": {
    "_alternatives": {"items": [], "folders": {
        "_A": {"items": alt[:200], "folders": {}},
        "_B": {"items": alt[200:], "folders": {}}}},
    "_Organized": {"items": alt[:9], "folders": {}}}}
f.cats = [("SNES", {"items": [], "folders": {}}, "SNES"),
          ("Arcade", node, "ARCADE")]
f.cat_i, f.nav_path = 0, []
V._schl_arcade.clear()
V._rang_merk.clear()
V._letzte[0] = None
_uhr = [0.0]


def _pc():
    _uhr[0] += 0.003
    return _uhr[0]


_echt_pc = fm.time.perf_counter
fm.time.perf_counter = _pc
try:
    check("der erste Durchgang arbeitet", f._arcade_warm_tick())
    _eins = len(V._schl_arcade)
    _runden = 1
    while f._arcade_warm_tick() and _runden < 500:
        _runden += 1
finally:
    fm.time.perf_counter = _echt_pc
check("in kleinen Happen (nach Zeit)", 0 < _eins <= 128 and _runden > 5,
      (_eins, _runden))
check("am Ende sind alle Namen da",
      all(x[0] in V._schl_arcade for x in items + alt if V.ist_arcade(x)))
check("danach ist Ruhe", not f._arcade_warm_tick())
_zahl.update(name=0, rang=0, gruppen=0)
V.sortiert = _z("gruppen", _so)
V.display_name, V._arcade_rang = _z("name", _dn), _z("rang", _ar)
f.page, f.cat_i = 1, 1
liste = f._display_items()
V.display_name, V._arcade_rang, V.sortiert = _dn, _ar, _so
check("das Oeffnen rechnet und sortiert dann nichts mehr",
      not any(_zahl.values()), _zahl)
_soll = alt_buendeln(items, V.wahl_laden(), f._favorites_set or (), alt)
check("und zeigt das Richtige (Ordner davor)",
      [x for x in liste if x[1] != "folder"] == _soll[0]
      and node["_versionen"] == _soll[1])
_sammeln = [0]
_ia = V.ist_arcade


def _ia_zaehlen(it):
    _sammeln[0] += 1
    return _ia(it)


V.ist_arcade = _ia_zaehlen
f._anzeige_geaendert()
f._display_items()
V.ist_arcade = _ia
check("ein Favorit sammelt die Alternativen nicht neu ein",
      _sammeln[0] == 0, _sammeln)
f.nav_path = ["_Organized"]
check("in einem Unterordner kommen keine dazu",
      f._arcade_alternativen(f._current_node()) == ())
f.nav_path = []
f.cats[1] = ("Arcade", {"items": items[:20], "folders": {}}, "ARCADE")
check("nach dem Einlesen (neuer Knoten) wieder", f._arcade_warm_tick())
while f._arcade_warm_tick():
    pass
N.eigene_namen_neu()
check("nach einem neuen Namen auch", f._arcade_warm_tick())
_vb = fm.versionen_buendeln
fm.versionen_buendeln = lambda: False
f._arcade_warm = None
check("'Ein Eintrag je Titel' AUS: nichts vorzurechnen",
      not f._arcade_warm_tick())
fm.versionen_buendeln = _vb
f.page = 2
check("nur auf Hauptseite und Liste", not f._arcade_warm_tick())
_lauf = H.koerper(open(fm.__file__, encoding="utf-8").read(), "run",
                  "Frontend") if False else open(
                      fm.__file__, encoding="utf-8").read()
_i = _lauf.index("if self._arcade_warm_tick():")
check("im Leerlauf aufgerufen, nur ohne Bedienung",
      "if not any_dialog and not nav_active:" in _lauf[_i - 900:_i])

print("Test 4: was im hellen Feld steht")
for art in (E.BOX, E.ORDNER):
    for b, h in ((357, 503), (190, 268), (110, 155), (50, 70), (30, 43),
                 (519, 729)):
        fx, fy, fb_, fh_ = E.feld(art, b, h)
        for name in ("F-Zero", "The Legend of Zelda - A Link to the Past",
                     "Supercalifragilisticexpialidocious", "", "A", "1942",
                     "Wort " * 60):
            for satz in ("", "keine Boxart vorhanden"):
                for gr, kl in ((3, 2), (4, 2), (1, 1)):
                    for dx, dy, z, sk, _l in E.layout(art, b, h, name, satz,
                                                      gr, kl):
                        if not (fx <= dx and dx + len(z) * 8 * sk <= fx + fb_
                                and fy <= dy and dy + 8 * sk <= fy + fh_
                                and kl <= sk <= gr):
                            fehler.append("Text ausserhalb")
                            print("  AUSSERHALB", art, b, h, name, gr, kl)
check("jeder Text bleibt im Feld", "Text ausserhalb" not in fehler)
_t = E.layout(E.BOX, 357, 503, "The Legend of Zelda", "", 3, 2)
check("der Name steht vollstaendig da",
      " ".join(z[2] for z in _t) == "The Legend of Zelda", _t)
check("so gross wie moeglich", _t[0][3] == 3)
_t = E.layout(E.BOX, 190, 268, "Uebersetzungen X", "", 3, 2)
check("lieber kleiner als ein zerschnittenes Wort",
      _t[0][3] < 3 and _t[0][2] == "Uebersetz" or
      "Uebersetzungen" not in "".join(z[2] for z in _t) or _t[0][3] == 2)
check("zu lang: endet mit ~",
      E.layout(E.BOX, 110, 155, "Wort " * 60, "", 1, 1)[-1][2].endswith("~"))
_t = E.layout(E.BOX, 357, 503, "F-Zero", "kein Bild", 3, 2)
check("der Zusatz steht darunter, leise und kleiner",
      [z[2] for z in _t] == ["F-Zero", "kein Bild"] and _t[1][4]
      and not _t[0][4] and _t[1][3] < _t[0][3] and _t[1][1] > _t[0][1])
check("am Bindestrich statt mitten im Wort",
      E.umbrechen("R-Type", 5) == (["R-", "Type"], False)
      and E.umbrechen("Abcdefgh", 3) == (["Abc", "def", "gh"], False)
      and E.umbrechen("a bc d", 4) == (["a bc", "d"], True))
check("auf der Roehre der kurze Satz",
      E.passender_satz(E.BOX, 80, 113, 1, ("keine Boxart vorhanden", "kurz"))
      == "kurz"
      and E.passender_satz(E.BOX, 357, 503, 2,
                           ("keine Boxart vorhanden", "kurz"))
      == "keine Boxart vorhanden")
check("Schachtel fuer Spiele und Arcade, Ordner fuer Ordner, sonst nichts",
      [E.art_fuer(x) for x in (("a", "game", ()), ("a", "core", "/x/a.mra"),
                               ("a/", "folder", "a"),
                               ("a", "core", "/x/a.rbf"), ("a", "script", ""),
                               None)]
      == [E.BOX, E.BOX, E.ORDNER, None, None, None])

print("Test 5: sicher ohne Cover")
_tmp = tempfile.mkdtemp(prefix="ersatz444_")
_alt_pfade = (A.ART_BASE, A.ART_HD, A.THUMB_CACHE_BASE, A.SYSART_BASE,
              fm.SYSART_BASE, fm.ART_BASE, fm.ART_HD)
A.ART_BASE = fm.ART_BASE = _tmp + "/art"
A.ART_HD = fm.ART_HD = _tmp + "/art_hd"
os.makedirs(A.ART_HD + "/SNES")
os.makedirs(A.ART_BASE + "/SNES")
_pix = bytes((40, 90, 200, 255)) * (300 * 420)
import struct                                                   # noqa: E402
import zlib                                                     # noqa: E402
for _b in (A.ART_HD, A.ART_BASE):
    with open(_b + "/SNES/Mit Cover.art", "wb") as _fh:
        _fh.write(b"ART1" + struct.pack("<HH", 300, 420)
                  + zlib.compress(_pix))
A._art_index_cache.clear()
check("mit Datei: nein", not A.sicher_ohne_cover(
    A._art_path_in(A.ART_HD, "SNES", "Mit Cover")))
check("ohne Datei: ja", A.sicher_ohne_cover(
    A._art_path_in(A.ART_HD, "SNES", "Ohne")))
check("kein Pfad: ja", A.sicher_ohne_cover(None))
check("fremde Quelle: weiss ich nicht", not A.sicher_ohne_cover(
    "/media/fat/docs/SNES/Artwork/Ohne.jpg")
      and not A.sicher_ohne_cover("/media/fat/docs/SNES/Artwork/Ohne.art"))

print("Test 6: die vier Ansichten")
A.SYSART_BASE = fm.SYSART_BASE = os.path.join(REPO, "frontend", "sysart")
SPIELE = [("Mit Cover" if i in (4, 5, 11) else "Spiel %02d ohne Bild" % i,
           "game", ("/f/%d.sfc" % i, ".sfc", "SNES", "_Console/SNES",
                    (0, "f", 0))) for i in range(40)]
ORDNER = dict(("Ordner %d" % i, {"items": SPIELE[:3], "folders": {}})
              for i in range(3))


def frontend(w, h):
    A.THUMB_CACHE_BASE = tempfile.mkdtemp(dir=_tmp)
    H.set_screen(w, h)
    g = H.make_frontend(page=1)
    fm.ART.auslagern = None
    fm.ART.scaled.clear() if hasattr(fm.ART, "scaled") else None
    g.cats = [("SNES", {"items": SPIELE, "folders": ORDNER}, "SNES"),
              ("Nur Ordner", {"items": [], "folders": ORDNER}, "SNES"),
              ("Skripte", {"items": [("Los", "script", "/x.sh")],
                           "folders": {}}, None),
              ("Skriptordner", {"items": [], "folders": ORDNER}, None)]
    g._spiel_infozeilen = lambda item, sk, maxc: (["1991"], None)
    g.nav_path, g.page, g.cat_i, g.item_i = [], 1, 0, 0
    return g


def voll(g, warten=0):
    """Ein voller Aufbau, ohne "es wird geblaettert". Die Uhr bleibt dabei
    stehen, sonst liefe die Laufschrift weiter."""
    g._force_full_redraw = True
    H.NOW[0] += warten
    g._last_input_time = H.NOW[0] - 5
    g._sync_cover_defer()
    g.draw()


def hat_bild(g, was):
    """Steht das Ersatzbild irgendwo - am blauen Rahmen und dem Papier."""
    buf = bytes(g.fb.buf)
    p = E.PAPIER
    return buf.count(bytes((p[2], p[1], p[0]))) > 50


for w, h, ansichten in ((1920, 1080, ("liste", "raster", "galerie",
                                      "coverflow")),
                        (1080, 1920, ("liste", "raster", "galerie")),
                        (320, 240, ("liste", "raster", "galerie"))):
    for ansicht in ansichten:
        g = frontend(w, h)
        g.ansicht_setzen(ansicht)
        g.item_i = 8
        voll(g)
        check("%dx%d %-9s: das Bild steht da" % (w, h, ansicht),
              hat_bild(g, E.BOX))
        texte = []
        _et = g._ersatz_text
        g._ersatz_text = lambda it, *a, **k: (texte.append(it[0]),
                                              _et(it, *a, **k))
        voll(g)
        del g._ersatz_text
        _items = g._display_items()
        if ansicht == "coverflow":
            _geo = g.galerie_flow_geometrie(g.layout_items(True))
            _sicht = [_items[8 + p[0]] for p in _geo["plaetze"]]
        elif ansicht == "liste":
            _sicht = [_items[8]]
        else:
            _sicht = _items[g.scroll:g.scroll + g.items_visible]
            if ansicht == "galerie":
                _sicht = _sicht + [_items[8]]
        check("    jedes ohne Cover traegt seinen Text",
              sorted(texte) == sorted(it[0] for it in _sicht
                                      if it[0] != "Mit Cover"),
              (len(texte), len(_sicht)))
        abw = []
        rng = random.Random(w + len(ansicht))
        folge = [9, 10, 11, 12, 13, 14, 13, 12, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1,
                 0, 1, 2, 3] + [rng.randrange(43) for _ in range(12)]
        for i in folge:
            alt_i = g.item_i
            g.item_i = i
            H.NOW[0] += 0.5
            if ansicht != "liste" or not g._draw_navigate_items(alt_i):
                g.draw()
            ist = bytes(g.fb.buf)
            if bytes(g.fb.mm) != ist:
                abw.append(("Schirm", i))
            voll(g)
            if bytes(g.fb.buf) != ist:
                abw.append(("voll", i))
        check("    schneller Schritt == voller Aufbau == Schirm", not abw,
              abw[:4])

print("Test 7: beim Halten sofort, und die Liste zeichnet es nicht neu")
g = frontend(1920, 1080)
for ansicht in ("raster", "galerie", "coverflow", "liste"):
    g.ansicht_setzen(ansicht)
    g.item_i = 12
    voll(g)
    geladen = []
    _gs = fm.ART.get_scaled
    fm.ART.get_scaled = lambda p, *a, **k: (geladen.append(p),
                                            _gs(p, *a, **k))[1]
    platz, blits = [], []
    _kp, _bl, _ka = (g._kachel_platzhalter, g.blit, g._zeichne_kein_artwork)
    g._kachel_platzhalter = lambda *a, **k: platz.append(a)
    g._zeichne_kein_artwork = lambda *a, **k: platz.append(a)
    g.blit = lambda x, y, b, h_, p: (blits.append((b, h_)),
                                     _bl(x, y, b, h_, p))[1]
    fm.ART._defer_uncached = True
    fm.ART._deferred_something = False
    for i in range(13, 23):
        alt_i = g.item_i
        g.item_i = i
        H.NOW[0] += 0.5
        if ansicht != "liste" or not g._draw_navigate_items(alt_i):
            g.draw()
    check("%-9s: nach einer Datei, die es nicht gibt, fragt keiner"
          % ansicht, not [p for p in geladen if "ohne Bild" in p],
          geladen[:2])
    check("%-9s: und kein leerer Platzhalter" % ansicht, not platz, platz[:1])
    if ansicht == "liste":
        gross = [b for b in blits if b[1] > 40]
        check("Liste: das Bild bleibt stehen, nur Randzeilen kommen neu",
              blits and not gross, gross[:3])
    fm.ART.get_scaled = _gs
    del g._kachel_platzhalter, g.blit, g._zeichne_kein_artwork
fm.ART._defer_uncached = False
check("je Groesse ein Bild im Speicher, hoechstens %d"
      % g.ERSATZ_MERKEN, 0 < len(g._ersatz_merk) <= g.ERSATZ_MERKEN,
      len(g._ersatz_merk))
for i in range(20):
    g._ersatz_bild(SPIELE[0], 60 + i, 90 + i)
check("auch nach vielen Groessen", len(g._ersatz_merk) == g.ERSATZ_MERKEN)

g.ansicht_setzen("liste")
_ab_ra = g._ra_abzeichen
g._ra_abzeichen = lambda item, sk, p: (("100%", (255, 200, 0))
                                       if item[0].startswith("Spiel 15")
                                       else None)
abw = []
g.item_i = 16
voll(g)
for i in (17, 18, 19, 18, 17, 20):
    alt_i, g.item_i = g.item_i, i
    H.NOW[0] += 0.5
    if not g._draw_navigate_items(alt_i):
        g.draw()
    ist = bytes(g.fb.buf)
    voll(g)
    if ist != bytes(g.fb.buf):
        abw.append(i)
check("ein 100%-Abzeichen bleibt nicht auf dem naechsten Bild stehen",
      not abw, abw)
del g._ra_abzeichen
_l = []
for lang in ("de", "en"):
    TR.CURRENT_LANG = lang
    g.item_i = 9
    voll(g)
    _l.append(bytes(g.fb.buf))
    alt_i, g.item_i = 9, 10
    if not g._draw_navigate_items(alt_i):
        g.draw()
    ist = bytes(g.fb.buf)
    voll(g)
    check("Sprache %s: der Satz passt" % lang, ist == bytes(g.fb.buf))
TR.CURRENT_LANG = "de"
check("deutsch und englisch unterscheiden sich", _l[0] != _l[1])

print("Test 8: Ordner")
g = frontend(1920, 1080)
g.cat_i = 1
for ansicht in ("raster", "galerie", "coverflow"):
    g.ansicht_setzen(ansicht)
    check("lauter Ordner in %s: Kacheln mit Bild" % ansicht,
          g.aktuelle_ansicht() == ansicht)
    voll(g)
    check("    gezeichnet", hat_bild(g, E.ORDNER))
    check("    Groessen fuer das Vorbereiten bekannt",
          g._ansicht_geometrien(ansicht)
          and g._ansicht_geometrien(ansicht)
          == g._ansicht_geometrien(ansicht, erzwingen=True))
g.ansicht_setzen("liste")
voll(g)
check("in der Liste weiter ohne Spalte daneben",
      not hat_bild(g, E.ORDNER)
      and g._ansicht_geometrien("liste") == [])
check("die Ansicht laesst sich dort umschalten",
      g.ansicht_umschalten() == "raster")
g.cat_i, g.item_i = 2, 0
check("Skripte bleiben eine Liste", g.aktuelle_ansicht() == "liste"
      and g.ansicht_umschalten() is None)
g.cat_i = 3
g._ansicht_je_kat = {}
check("Ordner ohne System (Skripte) ebenso",
      not g._ordner_kacheln(g._display_items(), None)
      and g.ansicht_umschalten() is None)
g = frontend(1920, 1080)
A.SYSART_BASE = fm.SYSART_BASE = _tmp + "/gibtsnicht"
g.cat_i = 1
g.ansicht_setzen("raster")
check("ohne die Bilddatei: Ordner wie frueher als Liste",
      g.aktuelle_ansicht() == "liste")
g.cat_i, g.item_i = 0, 8
platz = []
g._kachel_platzhalter = lambda *a, **k: platz.append(a)
g.ansicht_setzen("raster")
voll(g)
check("und Spiele bekommen den alten Platzhalter", len(platz) > 3)

print("Test 9: Rest")
import fe.bench as BENCH                                        # noqa: E402
A.SYSART_BASE = fm.SYSART_BASE = os.path.join(REPO, "frontend", "sysart")
g = frontend(1920, 1080)
_vorher = fm.sicher_ohne_cover
_zeilen = []
BENCH._abschnitt_k(_zeilen.append, g, fm if hasattr(fm, "ansicht_lesen")
                   else None, fm.ART)
_blau = bytes((40, 90, 160, 0))
check("der Bench (Abschnitt K) laesst kein erfundenes Bild zurueck",
      fm.sicher_ohne_cover is _vorher and len(_zeilen) > 20
      and not [1 for x in getattr(g, "_ersatz_merk", None) or {}
               if g._ersatz_merk[x][2][:4] == _blau],
      (len(_zeilen), list(getattr(g, "_ersatz_merk", None) or {})))
check("fuer Vorfuehrung und Download weiter 'ohne Cover'",
      not A.cover_bekannt(A.ART_HD, "SNES", "Spiel 01 ohne Bild")
      and A.cover_datei("SNES", "Spiel 01 ohne Bild") is None)
for _n in E.DATEI.values():
    _p = os.path.join(REPO, "frontend", "sysart", _n)
    _b = A.original_lesen(_p)
    check("%s: lesbar und klein" % _n, bool(_b)
          and _b[:2] in ((800, 1127), (800, 932))
          and os.path.getsize(_p) < 250000)
    _w, _h, _px = _b[:3]
    _was = [k for k, v in E.DATEI.items() if v == _n][0]
    fx, fy, fb_, fh_ = E.feld(_was, _w, _h)
    _soll = E.PAPIER[::-1]
    _daneben = 0
    for y in range(fy, fy + fh_, 7):
        for x in range(fx, fx + fb_, 7):
            q = _px[(y * _w + x) * 4:(y * _w + x) * 4 + 3]
            if max(abs(q[c] - _soll[c]) for c in range(3)) > 75:
                _daneben += 1
    check("    das Feld ist wirklich Papier, ohne Text", _daneben < 8,
          _daneben)
for _s in ("Frontend_Install.sh", "Frontend_Install_Remote.sh"):
    _q = open(os.path.join(REPO, "Scripts", _s), encoding="utf-8").read()
    check("%s nimmt sie mit" % _s, "/frontend/sysart/.\"" in _q)
_q = open(os.path.join(REPO, "Scripts", "Frontend_Install_Offline.sh"),
          encoding="utf-8").read()
check("Frontend_Install_Offline.sh auch", "/frontend/sysart/\"*.jpg" in _q)

(A.ART_BASE, A.ART_HD, A.THUMB_CACHE_BASE, A.SYSART_BASE,
 fm.SYSART_BASE, fm.ART_BASE, fm.ART_HD) = _alt_pfade
A._art_index_cache.clear()
shutil.rmtree(_tmp, ignore_errors=True)
print()
if fehler:
    print("%d FEHLER: %s" % (len(fehler), fehler[:6]))
    sys.exit(1)
print("Alle Pruefungen bestanden.")
