#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MiSTers Hintergrundbild in Dragend-Optik (Build 362).

Geschrieben wird in MiSTers Ordner, nicht in unseren - deshalb vor
allem: ein Bild des Nutzers wird nie angefasst.

GEPRUEFT WIRD, alles in einem leeren Ordner unter /tmp:
  1. Das Bild: ein gueltiges PNG 1920x1080, das Logo unten rechts, die
     Flaeche in der Farbe seiner Ecke (keine Kante), oben links frei.
  2. Einschalten ohne eigenes Bild: menu.png und Merker, atomar.
  3. Ein eigenes menu.png oder menu.jpg bleibt Byte fuer Byte.
  4. Ausschalten nimmt nur unseres weg - auch nicht ein inzwischen
     ersetztes. Wallpapers bleiben, werden gezaehlt.
  5. Kann der Merker nicht geschrieben werden, bleibt auch kein Bild
     stehen (sonst liesse es sich nie mehr wegnehmen).
  6. Das Frontend: Menuepunkt (nach dem Boot-Logo), Beschriftung je
     Zustand, Umschalten mit Meldung, Fehler ohne Absturz, Bild aus
     dem echten Logo. Texte in beiden Sprachen, Sicherung laesst den
     Merker draussen.

Ausfuehren:
    python3 tools/test_menu_bild.py
"""
import hashlib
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

import fe.menu_bild as MB                                # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.translations as TR                             # noqa: E402
import fe.sicherung as SI                                # noqa: E402

fm = H.fm
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


def png_lesen(daten):
    """(Breite, Hoehe, Zeilen als RGB-Bytes) - nur fuer unser Format."""
    assert daten[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, ihdr = 8, b"", None
    while pos < len(daten):
        n = struct.unpack(">I", daten[pos:pos + 4])[0]
        art = daten[pos + 4:pos + 8]
        inhalt = daten[pos + 8:pos + 8 + n]
        crc = struct.unpack(">I", daten[pos + 8 + n:pos + 12 + n])[0]
        assert crc == zlib.crc32(art + inhalt) & 0xFFFFFFFF, art
        if art == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", inhalt)
        elif art == b"IDAT":
            idat += inhalt
        pos += 12 + n
    w, h = ihdr[0], ihdr[1]
    roh = zlib.decompress(idat)
    assert len(roh) == h * (1 + w * 3)
    zeilen = []
    for y in range(h):
        z = roh[y * (1 + w * 3):(y + 1) * (1 + w * 3)]
        assert z[0] == 0
        zeilen.append(z[1:])
    return w, h, zeilen, ihdr


TMP = tempfile.mkdtemp(prefix="menu_bild_")
ALT = (MB.MENU_PNG, MB.MENU_JPG, MB.WALLPAPER_DIR, MB.MERKER)


def frisch():
    for n in os.listdir(TMP):
        p = os.path.join(TMP, n)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
    os.makedirs(os.path.join(TMP, "frontend"))
    MB.MENU_PNG = os.path.join(TMP, "menu.png")
    MB.MENU_JPG = os.path.join(TMP, "menu.jpg")
    MB.WALLPAPER_DIR = os.path.join(TMP, "wallpapers")
    MB.MERKER = os.path.join(TMP, "frontend", "menu_bild.json")
    MB._pruef_cache.clear()


def lies(p):
    with open(p, "rb") as f:
        return f.read()


def schreib(p, daten):
    with open(p, "wb") as f:
        f.write(daten)


# Ein kleines Testlogo: 40x30, Ecke fast schwarz, in der Mitte ein
# roter Block (BGRA).
LW, LH = 40, 30
_px = bytearray()
for y in range(LH):
    for x in range(LW):
        if 10 <= x < 30 and 8 <= y < 22:
            _px += bytes((0, 0, 200, 255))
        else:
            _px += bytes((4, 1, 0, 255))
LOGO = (LW, LH, bytes(_px))

try:
    # -------------------------------------------------------------------
    print("Test 1: das Bild")
    # -------------------------------------------------------------------
    daten = MB.bild_bauen(LOGO)
    w, h, zeilen, ihdr = png_lesen(daten)
    check("ein gueltiges PNG, 1920x1080, RGB 8 Bit",
          (w, h) == (1920, 1080) and ihdr[2:5] == (8, 2, 0), ihdr)
    ecke = (0, 1, 4)        # RGB der Logo-Ecke (BGRA 4,1,0)
    check("die Flaeche hat die Farbe der Logo-Ecke (keine Kante)",
          tuple(zeilen[0][0:3]) == ecke and tuple(zeilen[-1][0:3]) == ecke)
    rand = int(1080 * MB.RAND_ANTEIL)
    x0, y0 = 1920 - rand - LW, 1080 - rand - LH
    mitte = zeilen[y0 + 15][(x0 + 20) * 3:(x0 + 20) * 3 + 3]
    check("das Logo steht unten rechts (sein roter Block)",
          tuple(mitte) == (200, 0, 0), tuple(mitte))
    check("oben links (MiSTers Logo) und in der Mitte (OSD) ist es nicht",
          all(tuple(zeilen[y][x * 3:x * 3 + 3]) == ecke
              for y in (0, 100, 540) for x in (0, 300, 960)))
    check("rechts und unten bleibt der Rand",
          tuple(zeilen[y0 + 15][(1920 - rand) * 3:(1920 - rand) * 3 + 3])
          == ecke and tuple(zeilen[1080 - rand][(x0 + 20) * 3:
                                                (x0 + 20) * 3 + 3]) == ecke)
    w2, h2, z2, _i = png_lesen(MB.bild_bauen(None))
    check("ohne Logo: nur die Flaeche", (w2, h2) == (1920, 1080)
          and len(set(z2[0])) <= 3)
    check("ein zu kurzes Logo wird nicht verwendet (kein Absturz)",
          png_lesen(MB.bild_bauen((40, 30, b"\x00" * 10)))[0] == 1920)
    zw, zh = MB.logo_masse(600, 550)
    check("Logogroesse: 42 % der Hoehe, Seitenverhaeltnis bleibt",
          zh == int(1080 * 0.42) and abs(zw / zh - 600 / 550.0) < 0.01,
          (zw, zh))
    check("ein sehr breites Logo hoechstens halb so breit wie das Bild",
          MB.logo_masse(4000, 100)[0] == 960)
    check("unsinnige Masse: 0x0", MB.logo_masse(0, 10) == (0, 0))
    # Build 372: das Bild in der Mitte (wie das Intro)
    wm, hm, zm, _i = png_lesen(MB.bild_mitte_bauen(LOGO, 100, 50, 320, 240))
    check("bild_mitte_bauen: Groesse, schwarz, Logo an seiner Stelle",
          (wm, hm) == (320, 240) and tuple(zm[0][0:3]) == (0, 0, 0)
          and tuple(zm[50 + 15][(100 + 20) * 3:(100 + 20) * 3 + 3])
          == (200, 0, 0))
    wr, hr, zr, _i = png_lesen(MB.bild_mitte_bauen(LOGO, 300, -10, 320, 240))
    check("... ragt es ueber den Rand: abgeschnitten, kein Absturz",
          (wr, hr) == (320, 240) and len(zr[0]) == 320 * 3
          and tuple(zr[5][(300 + 15) * 3:(300 + 15) * 3 + 3]) == (200, 0, 0))
    check("... oben hinaus: die untersten Zeilen bleiben schwarz",
          set(zr[-1]) == {0} and set(zr[-5]) == {0})
    try:
        _u = png_lesen(MB.bild_mitte_bauen(LOGO, 10, 230, 320, 240))
        _ok = _u[0:2] == (320, 240) and tuple(
            _u[2][238][(10 + 15) * 3:(10 + 15) * 3 + 3]) == (200, 0, 0)
    except Exception as _e:                              # noqa: BLE001
        _ok = _e
    check("... unten hinaus: abgeschnitten, kein Absturz", _ok is True, _ok)
    check("... ohne Logo: nur schwarz",
          set(png_lesen(MB.bild_mitte_bauen(None, 0, 0, 64, 32))[2][5])
          == {0})

    # -------------------------------------------------------------------
    print("Test 2: einschalten ohne eigenes Bild")
    # -------------------------------------------------------------------
    frisch()
    check("Ausgang: keins", MB.zustand() == "keins")
    check("einschalten: gesetzt", MB.einschalten(daten) == "gesetzt")
    check("menu.png ist genau unser Bild", lies(MB.MENU_PNG) == daten)
    check("keine Zwischendatei bleibt liegen",
          sorted(os.listdir(TMP)) == ["frontend", "menu.png"]
          and os.listdir(os.path.join(TMP, "frontend")) == ["menu_bild.json"])
    check("der Merker kennt die Pruefsumme",
          MB._merker_lesen()["sha1"] == hashlib.sha1(daten).hexdigest())
    check("Zustand: dragend", MB.zustand() == "dragend")
    check("noch einmal: schon", MB.einschalten(daten) == "schon")

    # -------------------------------------------------------------------
    print("Test 3: ein eigenes Bild bleibt")
    # -------------------------------------------------------------------
    frisch()
    eigen = b"\x89PNG eigenes Bild des Nutzers" * 100
    schreib(MB.MENU_PNG, eigen)
    check("eigenes menu.png: Zustand eigenes", MB.zustand() == "eigenes")
    check("einschalten tut nichts", MB.einschalten(daten) == "eigenes"
          and lies(MB.MENU_PNG) == eigen
          and not os.path.exists(MB.MERKER))
    check("ausschalten auch nicht", MB.ausschalten() == "fremd"
          and lies(MB.MENU_PNG) == eigen)
    frisch()
    schreib(MB.MENU_JPG, b"\xff\xd8 jpg")
    check("eigenes menu.jpg: Zustand eigenes, und es kommt KEIN menu.png "
          "dazu (es verdeckte das jpg)",
          MB.zustand() == "eigenes" and MB.einschalten(daten) == "eigenes"
          and not os.path.exists(MB.MENU_PNG))
    # Ein alter Merker zu einem Bild, das der Nutzer ersetzt hat.
    frisch()
    MB.einschalten(daten)
    ersetzt = daten[:-5] + b"XXXXX"
    schreib(MB.MENU_PNG, ersetzt)
    check("inzwischen ersetzt: Zustand eigenes", MB.zustand() == "eigenes")
    check("ersetzen (Build 372) laesst ein fremdes Bild stehen",
          MB.ersetzen(daten, "bootlogo", [1, 1, "x"]) == "eigenes"
          and lies(MB.MENU_PNG) == ersetzt)
    check("ausschalten laesst es stehen", MB.ausschalten() == "fremd"
          and lies(MB.MENU_PNG) == ersetzt)

    # -------------------------------------------------------------------
    print("Test 4: ausschalten, wallpapers")
    # -------------------------------------------------------------------
    frisch()
    os.makedirs(MB.WALLPAPER_DIR)
    for n in ("a.png", "b.JPG", "c.jpeg", "liesmich.txt", ".versteckt.png"):
        schreib(os.path.join(MB.WALLPAPER_DIR, n), b"x")
    check("gezaehlt werden die Bilder (3)", MB.wallpapers_anzahl() == 3)
    vorher = {n: lies(os.path.join(MB.WALLPAPER_DIR, n))
              for n in os.listdir(MB.WALLPAPER_DIR)}
    MB.einschalten(daten)
    check("ausschalten: entfernt", MB.ausschalten() == "entfernt")
    check("menu.png und Merker sind weg",
          not os.path.exists(MB.MENU_PNG) and not os.path.exists(MB.MERKER))
    check("die Wallpaper sind unberuehrt", vorher == {
        n: lies(os.path.join(MB.WALLPAPER_DIR, n))
        for n in os.listdir(MB.WALLPAPER_DIR)})
    check("Zustand wieder keins", MB.zustand() == "keins")
    check("ohne Bild: nichts", MB.ausschalten() == "nichts")
    frisch()
    check("ohne Ordner wallpapers: 0", MB.wallpapers_anzahl() == 0)

    # -------------------------------------------------------------------
    print("Test 5: kein Merker, kein Bild")
    # -------------------------------------------------------------------
    frisch()
    MB.MERKER = os.path.join(TMP, "gibtsnicht", "menu_bild.json")
    try:
        MB.einschalten(daten)
        ok = False
    except OSError:
        ok = True
    check("der Merker scheitert: Fehler, und menu.png ist wieder weg",
          ok and not os.path.exists(MB.MENU_PNG)
          and not os.path.exists(MB.MENU_PNG + ".tmp"))
    frisch()
    MB.MENU_PNG = os.path.join(TMP, "gibtsnicht", "menu.png")
    try:
        MB.einschalten(daten)
        ok = False
    except OSError:
        ok = True
    check("menu.png scheitert: Fehler, kein Merker",
          ok and not os.path.exists(MB.MERKER))

    # -------------------------------------------------------------------
    print("Test 6: im Frontend")
    # -------------------------------------------------------------------
    frisch()
    gruppen = MENU.system_items()["folders"]
    arten = [kk for g in gruppen.values()
             if not g.get("suche")
             for k in [g] + list(g["folders"].values()) for _l, kk, _a in k["items"]]
    check("der Menuepunkt steht direkt nach dem Boot-Logo",
          "menu_bild" in arten
          and arten.index("menu_bild") == arten.index("dragend_logo") + 1)

    def beschriftung():
        for g in MENU.system_items()["folders"].values():
            if g.get("suche"):
                continue
            for l, kk, _a in [e for k in [g] + list(g["folders"].values())
                              for e in k["items"]]:
                if kk == "menu_bild":
                    return l
    check("Beschriftung ohne Bild: MiSTers eigener",
          beschriftung() == TR.t("sys_menu_bild_mister"), beschriftung())
    f = H.make_frontend(page=0, titles=["Alpha"])
    # Das Logo aus dem Repo, wenn es (ausserhalb des MiSTer) nicht unter
    # /media/fat liegt - sonst baute der Test nur die leere Flaeche.
    _logo_alt = fm.DRAGEND_LOGO_FILE
    if not os.path.isfile(fm.DRAGEND_LOGO_FILE):
        fm.DRAGEND_LOGO_FILE = os.path.join(
            os.path.dirname(fm.__file__), "boot_logo", "dragend_logo.art")
    f._menu_bild_umschalten()
    check("umschalten: gesetzt, mit Meldung",
          MB.zustand() == "dragend"
          and f._popup_message == TR.t("menu_bild_an"), f._popup_message)
    check("das Bild ist aus dem echten Logo gebaut (gueltig, 1920x1080)",
          png_lesen(lies(MB.MENU_PNG))[:2] == (1920, 1080))
    art = fm.ART.get(fm.DRAGEND_LOGO_FILE)
    check("das echte Logo ist da", bool(art), fm.DRAGEND_LOGO_FILE)
    if art:
        zw, zh = MB.logo_masse(art[0], art[1])
        _w, _h, zz, _i = png_lesen(lies(MB.MENU_PNG))
        x = 1920 - int(1080 * MB.RAND_ANTEIL) - zw // 2
        y = 1080 - int(1080 * MB.RAND_ANTEIL) - zh // 2
        hell = max(zz[y][x * 3 - 300:x * 3 + 300])
        check("... und das Logo ist darin zu sehen (nicht nur Flaeche)",
              hell > 60, hell)
    check("Beschriftung jetzt: Dragend",
          beschriftung() == TR.t("sys_menu_bild_dragend"))
    # Build 372: die zweite Stellung - das gewaehlte Bootlogo, gross und
    # mittig wie im Intro, in der Aufloesung des Frontends.
    _bw, _bd = fm.boot_logo_wahl, fm.boot_logo_datei
    fm.boot_logo_wahl = lambda: "dragend"
    fm.boot_logo_datei = lambda wahl=None, zufall=None: (
        None if wahl in ("zufall", "neutral") else fm.DRAGEND_LOGO_FILE)
    try:
        W, H = f.fb.width, f.fb.height
        f._menu_bild_umschalten()
        check("noch einmal: Bootlogo, mit Meldung",
              MB.zustand() == "bootlogo"
              and f._popup_message == TR.t("menu_bild_bootlogo"),
              (MB.zustand(), f._popup_message))
        check("Beschriftung jetzt: Bootlogo",
              beschriftung() == TR.t("sys_menu_bild_bootlogo"))
        check("der Merker weiss, wofuer es gebaut ist",
              MB.fuer() == [W, H, fm.DRAGEND_LOGO_FILE], MB.fuer())
        bw, bh, bz, _i = png_lesen(lies(MB.MENU_PNG))
        check("in der Aufloesung des Frontends", (bw, bh) == (W, H),
              (bw, bh))
        # Dasselbe Bild wie das Intro: das Intro zeichnen und Zeile fuer
        # Zeile im Bereich des Logos vergleichen.
        dw, dh, _pix, ax, ay = f._bootlogo_platz(fm.DRAGEND_LOGO_FILE, W, H)
        # Die Stelle des Intros ist seit Build 326 dieselbe - die
        # gemeinsame Rechnung darf sie nicht verschieben.
        _art = fm.ART.get(fm.DRAGEND_LOGO_FILE)
        _sc = min(1.0, int(min(W, H) * 0.7) / max(_art[0], _art[1]))
        _dw, _dh = max(1, int(_art[0] * _sc)), max(1, int(_art[1] * _sc))
        check("das Logo steht, wo das Intro es immer hingelegt hat",
              (dw, dh, ax, ay) == (_dw, _dh, (W - _dw) // 2,
                                   (H - _dh) // 2 - 10 * fm._skala(W, H)),
              (dw, dh, ax, ay))
        _ra = f.inp.read_action
        _rufe = []
        f.inp.read_action = lambda timeout=None: _rufe.append(timeout)
        try:
            f._draw_dragend_logo_boot(fm.DRAGEND_LOGO_FILE)
        finally:
            f.inp.read_action = _ra
        buf = bytes(f.fb.buf)
        gleich = True
        for y in range(ay, ay + dh, 7):
            z = buf[y * f.fb.stride:(y + 1) * f.fb.stride]
            rgb = bytearray(W * 3)
            rgb[0::3] = z[2::4]
            rgb[1::3] = z[1::4]
            rgb[2::3] = z[0::4]
            if bytes(rgb) != bytes(bz[y]):
                gleich = False
                break
        check("Bildpunkt fuer Bildpunkt wie das Intro (Bereich des Logos)",
              gleich)
        check("... und darum ohne Flackern: gleich das volle Bild",
              _rufe == [0.55], _rufe)
        check("oben und unten schwarz wie im Intro",
              set(bz[0]) == {0} and set(bz[-1]) == {0})
        check("nichts zu tun, solange es passt",
              f._menu_bild_bootlogo_pruefen(faden=False) is None)
        _m = json.loads(lies(MB.MERKER).decode("utf-8"))
        _m["fuer"] = [W, H, "anderes_logo.art"]
        schreib(MB.MERKER, json.dumps(_m).encode("utf-8"))
        _rufe2 = []
        f.inp.read_action = lambda timeout=None: _rufe2.append(timeout)
        try:
            f._draw_dragend_logo_boot(fm.DRAGEND_LOGO_FILE)
        finally:
            f.inp.read_action = _ra
        check("passt es nicht (anderes Logo): das Intro flackert wie immer",
              len(_rufe2) == 7, _rufe2)
        check("... und wird neu gebaut",
              f._menu_bild_bootlogo_pruefen(faden=False) is True
              and MB.fuer() == [W, H, fm.DRAGEND_LOGO_FILE]
              and MB.zustand() == "bootlogo")
        th = None
        _m = json.loads(lies(MB.MERKER).decode("utf-8"))
        _m["fuer"] = [1, 1, "x"]
        schreib(MB.MERKER, json.dumps(_m).encode("utf-8"))
        th = f._menu_bild_bootlogo_pruefen()
        if th is not None and th is not True:
            th.join(20)
        check("im Faden genauso", MB.fuer() == [W, H, fm.DRAGEND_LOGO_FILE])
        fm.boot_logo_wahl = lambda: "zufall"
        f._menu_bild_bootlogo_pruefen(faden=False)
        _w, _h, zz, _i = png_lesen(lies(MB.MENU_PNG))
        check("Zufall: schwarze Flaeche ohne Logo (das Logo steht erst beim "
              "Start fest)", MB.fuer() == [W, H, "zufall"]
              and all(set(zz[y]) == {0} for y in range(0, H, 17)))
        fm.boot_logo_wahl = lambda: "dragend"
        q = open(fm.__file__, encoding="utf-8").read()
        i = q.index('elif kind == "dragend_logo":')
        check("Bootlogo gewechselt: der Hintergrund kommt mit",
              "self._menu_bild_bootlogo_pruefen()" in q[i:i + 500])
        check("und im Leerlauf einmal je Aufloesung",
              "_menu_bild_geprueft" in q
              and q.count("self._menu_bild_bootlogo_pruefen()") >= 2)
        f._menu_bild_umschalten()
        check("ein drittes Mal: wieder weg, mit Meldung",
              MB.zustand() == "keins"
              and f._popup_message == TR.t("menu_bild_aus"))
        check("ohne unser Bild: nichts zu pruefen",
              f._menu_bild_bootlogo_pruefen(faden=False) is None)
        check("ersetzen ohne unser Bild: nichts (dafuer gibt es "
              "einschalten)", MB.ersetzen(b"x") == "nichts"
              and not os.path.exists(MB.MENU_PNG))
    finally:
        fm.boot_logo_wahl, fm.boot_logo_datei = _bw, _bd
    os.makedirs(MB.WALLPAPER_DIR)
    schreib(os.path.join(MB.WALLPAPER_DIR, "w.png"), b"x")
    f._menu_bild_umschalten()
    check("mit Wallpapers: der Hinweis, dass sie bleiben",
          TR.t("menu_bild_wallpapers") in f._popup_message)
    f._menu_bild_umschalten()
    f._menu_bild_umschalten()
    schreib(MB.MENU_PNG, eigen)
    f._menu_bild_umschalten()
    check("eigenes Bild: Meldung, Datei unberuehrt",
          f._popup_message == TR.t("menu_bild_eigenes")
          and lies(MB.MENU_PNG) == eigen)
    check("Beschriftung: dein Bild",
          beschriftung() == TR.t("sys_menu_bild_eigenes"))
    frisch()
    MB.MENU_PNG = os.path.join(TMP, "gibtsnicht", "menu.png")
    f._menu_bild_umschalten()
    check("ein Schreibfehler: Meldung, kein Absturz",
          f._popup_message == TR.t("menu_bild_fehler"))
    q = open(os.path.join(os.path.dirname(fm.__file__), "frontend.py"),
             encoding="utf-8").read()
    i = q.index('elif kind == "menu_bild":')
    check("die Menueaktion ruft es auf und baut das Menue neu",
          "self._menu_bild_umschalten()" in q[i:i + 400]
          and "self._refresh_system_category()" in q[i:i + 400])
    for key in ("sys_menu_bild_dragend", "sys_menu_bild_mister",
                "sys_menu_bild_eigenes", "menu_bild_an",
                "menu_bild_wallpapers", "menu_bild_aus",
                "menu_bild_eigenes", "menu_bild_fremd", "menu_bild_fehler",
                "sys_menu_bild_bootlogo", "menu_bild_bootlogo"):
        e = TR.TRANSLATIONS.get(key) or {}
        check("Text %s in beiden Sprachen" % key,
              bool(e.get("de")) and bool(e.get("en")))
    check("die Sicherung laesst den Merker draussen",
          not SI.gehoert_hinein("menu_bild.json"))
    check("Vorgabe: MiSTers Ordner, der Merker in unserem",
          ALT[0] == "/media/fat/menu.png" and ALT[1] == "/media/fat/menu.jpg"
          and ALT[2] == "/media/fat/wallpapers"
          and ALT[3] == "/media/fat/frontend/menu_bild.json")
finally:
    MB.MENU_PNG, MB.MENU_JPG, MB.WALLPAPER_DIR, MB.MERKER = ALT
    try:
        fm.DRAGEND_LOGO_FILE = _logo_alt
    except NameError:
        pass
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
