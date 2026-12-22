#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aufraeumen: Cover und Miniaturen ohne Spiel (Build 442).

NUTZER: "wenn man spiele loescht brauchen alte covers ja nicht im cache
oder auf der sd karte bleiben sonst muellt die sich irgendwann zu".

  1. Welche Cover ein Spiel haben: genau, unscharf, mit Nummer, in
     Unterordnern, in Zips, in der Spieleliste. Gegenprobe gegen die
     echte Cover-Suche: was _art_path_in() findet, gilt nie als uebrig.
  2. Fehlt ein Laufwerk, das schon einmal da war, bleibt alles liegen.
  3. Papierkorb: hinein, zurueck, leeren - nichts anderes angefasst.
  4. Miniaturen: gebrauchte bleiben, alte ohne Cover gehen, frische nicht.
  5. Durch den echten Bildschirm: suchen, fragen, aufraeumen, zurueck.
  6. Der Hinweis nach dem Loeschen von Spielen.
  7. Menuepunkt, Erklaerung, Texte (auch auf der Roehre).

Ausfuehren:
    python3 tools/test_aufraeumen_442.py
"""
import os
import random
import shutil
import sys
import tempfile
import time
import zipfile
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)
import _harness as H                                        # noqa: E402

fm = H.fm
import fe.art as A                                          # noqa: E402
import fe.aufraeumen as R                                   # noqa: E402
import fe.paths as P                                        # noqa: E402
import fe.scan as S                                         # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra != "" else ""))
    if not cond:
        fails.append(label)


D = tempfile.mkdtemp(prefix="aufr442_")
SPIELE = os.path.join(D, "fat", "games")
USB = os.path.join(D, "media", "usb0", "games")
HD, SD = os.path.join(D, "art_hd"), os.path.join(D, "art")
BASEN = (HD, SD)
KORB = os.path.join(D, "papierkorb")
STAND = os.path.join(D, "aufraeumen.json")


def datei(pfad, inhalt=b"x"):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "wb") as f:
        f.write(inhalt)
    return pfad


def baum(ordner):
    return sorted(os.path.relpath(os.path.join(o, f), ordner)
                  for o, _d, fs in os.walk(ordner) for f in fs)


def suchen(keys, wurzeln, liste=None, gesperrt=None, fort=None):
    return R.cover_suchen(BASEN, keys, wurzeln, liste or {},
                          A.vergleichsname, A._ohne_fuehrende_nummer,
                          S._zip_namen, gesperrt, fort)


_alt = (A.THUMB_CACHE_BASE, A.THUMB_CACHE_DIR, A.ART_HD, A.ART_BASE,
        fm.ART_HD, fm.ART_BASE, P.GAMES_BASES, S.BASE, R.PAPIERKORB,
        R.STAND_DATEI, S._netz_mountpunkte)
try:
    # -----------------------------------------------------------------------
    print("Test 1: welche Cover ein Spiel haben")
    # -----------------------------------------------------------------------
    SN = os.path.join(SPIELE, "SNES")
    datei(os.path.join(SN, "Super Metroid (USA).sfc"))
    datei(os.path.join(SN, "Hacks", "Tief", "Kaizo (Hack).sfc"))
    datei(os.path.join(SN, "nur_gefiltert (Beta).sfc"))
    os.makedirs(os.path.join(SN, "Ordner mit Bild"))
    with zipfile.ZipFile(os.path.join(SN, "Paket.zip"), "w") as z:
        z.writestr("innen/Axelay (Europe).sfc", b"x")
    da = ["Super Metroid (USA).jpg", "Super Metroid (U) [!].png",
          "007 Super Metroid (USA).art", "Kaizo (Hack).jpg",
          "nur_gefiltert (Beta).jpg", "Ordner mit Bild.png",
          "Axelay (Europe).jpg", "Aus der Liste.jpg", "!!!.jpg"]
    weg = ["Zelda (USA).jpg", "Zelda (USA).png", "012 F-Zero.art"]
    andere = ["notiz.txt", ".versteckt.jpg", "bild.gif"]
    for n in da + weg + andere:
        datei(os.path.join(HD, "SNES", n), b"1234")
    datei(os.path.join(SD, "SNES", "Zelda (USA).jpg"), b"12")
    datei(os.path.join(HD, "UnbekanntesSystem", "Irgendwas.jpg"))
    f = suchen(["SNES", "NES"], {"SNES": [SN]},
               {"SNES": {"Aus der Liste"}})
    check("ein Fund: SNES", [x.syskey for x in f] == ["SNES"])
    check("genau die ohne Spiel, in beiden Ordnern",
          sorted(os.path.relpath(p, D) for p, _g in f[0].dateien)
          == sorted(["art_hd/SNES/" + n for n in weg]
                    + ["art/SNES/Zelda (USA).jpg"]),
          [os.path.basename(p) for p, _g in f[0].dateien])
    check("Groesse und Gesamtzahl", f[0].groesse == 14
          and f[0].gesamt == len(da) + len(weg) + 1,
          (f[0].groesse, f[0].gesamt))
    check("nicht auffaellig (4 von 13)", not f[0].auffaellig)
    check("ohne ROM-Ordner und Liste: auffaellig",
          suchen(["SNES"], {})[0].auffaellig)
    check("alles da: kein Fund", suchen(
        ["SNES"], {"SNES": [SN]},
        {"SNES": {"Aus der Liste", "Zelda", "F-Zero"}}) == [])
    # Gegenprobe an Zufallsnamen: findet die echte Suche zu IRGENDEINEM
    # vorhandenen Spiel dieses Bild, darf es nie uebrig sein.
    rng = random.Random(442)
    teile = ["Mario", "Zelda", "007", "Turbo", "II", "- The Game", "1942"]
    zusatz = ["", " (USA)", " (U) [!]", " (Europe)", " (Disc 1)"]

    def name():
        n = " ".join(rng.sample(teile, rng.randint(1, 3)))
        return (rng.choice(["", "", "12 ", "003 "]) + n
                + rng.choice(zusatz))
    falsch = uebrig = 0
    for runde in range(150):
        o = os.path.join(D, "z%d" % runde)
        roms = set(name() for _ in range(6))
        for n in roms:
            datei(os.path.join(o, "roms", n + ".sfc"))
        for _ in range(12):
            datei(os.path.join(o, "art", "NES", name()
                               + rng.choice([".jpg", ".png", ".art"])))
        fund = R.cover_suchen(
            (os.path.join(o, "art"),), ["NES"],
            {"NES": [os.path.join(o, "roms")]}, {}, A.vergleichsname,
            A._ohne_fuehrende_nummer, S._zip_namen)
        frei = set(p for x in fund for p, _g in x.dateien)
        uebrig += len(frei)
        benutzt = set(A._art_path_in(os.path.join(o, "art"), "NES", n,
                                     erben=False) for n in roms)
        falsch += len(frei & benutzt)
        shutil.rmtree(o)
    check("Gegenprobe gegen _art_path_in(): nie eines, das benutzt wird",
          falsch == 0 and uebrig > 200, (falsch, uebrig))
    check("Basis-Cover sind genannt", "Super Mario World"
          in A.cover_basis_alle("SMW_HACKS")
          and A.cover_basis_alle("PSX") == ())

    # -----------------------------------------------------------------------
    print()
    print("Test 2: fehlende Laufwerke")
    # -----------------------------------------------------------------------
    SYS = [("SNES", "SNES", ["SNES"], None, None),
           ("Game Boy", "GB", ["GAMEBOY"], None, None),
           ("GBC", "GBC", ["GBC", "GAMEBOY"], None, None)]
    check("nur USB und NAS werden gemerkt",
          R.merken({"fat:SNES", "usb:SNES", "nas:GAMEBOY",
                    "usb:/media/usb0/x", "core:y"}, STAND)
          and R.stand_laden(STAND)["ordner"] == ["nas:GAMEBOY", "usb:SNES"])
    check("nichts Neues: nicht geschrieben",
          not R.merken({"usb:SNES"}, STAND))
    fehlt = R.fehlende({"fat:SNES", "usb:SNES"}, STAND)
    check("das NAS fehlt", fehlt == ["nas:GAMEBOY"], fehlt)
    check("gesperrt ist jedes System mit diesem Ordner",
          R.sperren(SYS, fehlt) == {"GB": "nas:GAMEBOY",
                                    "GBC": "nas:GAMEBOY"})
    check("selbst gefundener Ordner weg: ebenso",
          R.sperren(SYS, [], [(os.path.join(D, "gibtsnicht"), "SNES"),
                              (SN, "GAMEBOY")])
          == {"SNES": os.path.join(D, "gibtsnicht")})
    f = suchen(["SNES"], {"SNES": [SN]}, gesperrt={"SNES": "usb:SNES"})
    check("gesperrtes System: gemeldet, aber keine Datei",
          len(f) == 1 and f[0].gesperrt == "usb:SNES" and not f[0].dateien)
    R.ordner_vergessen(["nas:GAMEBOY"], STAND)
    check("vergessen: sperrt nicht mehr", R.fehlende(
        {"usb:SNES"}, STAND) == [])
    f = suchen(["SNES"], {"SNES": [SN, os.path.join(D, "weg")]})
    check("ein nicht lesbarer ROM-Ordner sperrt das System",
          f[0].gesperrt and not f[0].dateien, f[0].gesperrt)
    kaputt = datei(os.path.join(SN, "kaputt.zip"), b"kein zip")
    f = suchen(["SNES"], {"SNES": [SN]})
    check("ein kaputtes Archiv ebenso", f[0].gesperrt
          and not f[0].dateien, f[0].gesperrt)
    os.remove(kaputt)
    os.symlink(SN, os.path.join(SN, "Hacks", "rund"))
    f = suchen(["SNES"], {"SNES": [SN]}, {"SNES": {"Aus der Liste"}})
    check("Verknuepfung im Kreis: kein Haenger, gleiches Ergebnis",
          len(f[0].dateien) == 4 and not f[0].gesperrt)
    os.remove(os.path.join(SN, "Hacks", "rund"))
    try:
        suchen(["SNES"], {"SNES": [SN]}, fort=lambda *a: True)
        ab = False
    except R.Abgebrochen:
        ab = True
    check("eine Taste bricht ab", ab)
    datei(STAND, b"{kaputt")
    check("kaputte Standdatei: leer, kein Absturz",
          R.stand_laden(STAND) == {"ordner": [], "spiele": {},
                                   "form": None, "weg": 0})

    # -----------------------------------------------------------------------
    print()
    print("Test 3: der Papierkorb")
    # -----------------------------------------------------------------------
    vorher = baum(D)
    f = suchen(["SNES"], {"SNES": [SN]}, {"SNES": {"Aus der Liste"}})
    zeit = os.stat(f[0].dateien[0][0]).st_mtime_ns
    erg = R.in_den_papierkorb(f[0].dateien, BASEN, KORB)
    check("vier Cover verschoben", len(erg) == 4
          and R.korb_stand(BASEN, KORB) == (4, 14),
          R.korb_stand(BASEN, KORB))
    check("nichts verloren, nur verschoben", len(baum(D)) == len(vorher)
          and len(baum(KORB)) == 4)
    neu = datei(os.path.join(SD, "SNES", "Zelda (USA).jpg"), b"neues")
    check("zurueck: drei, das neue Cover gewinnt",
          R.korb_zurueck(BASEN, KORB) == 3
          and open(neu, "rb").read() == b"neues"
          and R.korb_stand(BASEN, KORB)[0] == 1)
    check("die Aenderungszeit bleibt (sonst neue Miniaturen)",
          os.stat(f[0].dateien[0][0]).st_mtime_ns == zeit)
    fremd = datei(os.path.join(KORB, "art", "SNES", "brief.txt"))
    check("leeren: nur Bilder, Fremdes bleibt",
          R.korb_leeren(BASEN, KORB)[0] == 1 and os.path.exists(fremd))
    os.remove(fremd)
    check("danach ist der leere Korb weg",
          R.korb_leeren(BASEN, KORB) == (0, 0) and not os.path.exists(KORB))
    check("was nicht unter art/ liegt, wird nie verschoben",
          R.in_den_papierkorb([(os.path.join(SN, "Super Metroid (USA).sfc"),
                                1)], BASEN, KORB) == [])

    # -----------------------------------------------------------------------
    print()
    print("Test 4: die Miniaturen")
    # -----------------------------------------------------------------------
    T = os.path.join(D, "thumbs")
    jetzt = 1800000000.0

    def mini(k, tage):
        p = datei(os.path.join(T, k[:2], k + ".art"), b"abc")
        os.utime(p, (jetzt - tage * 86400, jetzt - tage * 86400))
        return p
    alt_gebraucht = mini("aa1", 400)
    alt_uebrig = mini("aa2", 31)
    frisch = mini("bb3", 29)
    von_weg = mini("bb4", 1)
    logo = mini("cc5", 400)
    marke = datei(os.path.join(T, ".jpg_umgestellt"))
    m = R.miniaturen_suchen(T, {"aa1"}, {"bb4": "SNES"}, {logo}, jetzt)
    check("gebrauchte, frische und geschuetzte bleiben",
          sorted(m) == sorted([(alt_uebrig, 3, None), (von_weg, 3, "SNES")]),
          [os.path.basename(x[0]) for x in m])
    check("loeschen() nimmt genau die Liste",
          R.loeschen([x[:2] for x in m]) == (2, 6)
          and all(os.path.exists(p) for p in (alt_gebraucht, frisch, logo,
                                              marke))
          and not os.path.exists(alt_uebrig))

    # -----------------------------------------------------------------------
    print()
    print("Test 5: durch den echten Bildschirm")
    # -----------------------------------------------------------------------
    shutil.rmtree(HD)
    shutil.rmtree(SD)
    shutil.rmtree(SPIELE)
    shutil.rmtree(T)
    A.THUMB_CACHE_BASE = os.path.join(D, "thumb_cache")
    A.ART_HD = fm.ART_HD = HD
    A.ART_BASE = fm.ART_BASE = SD
    S.BASE = os.path.join(D, "fat")
    P.GAMES_BASES = [SPIELE, USB]
    R.PAPIERKORB, R.STAND_DATEI = KORB, STAND
    S._netz_mountpunkte = lambda: []
    os.remove(STAND)

    seiten = []

    def tasten(f_, folge):
        """Drueckt der Reihe nach; danach immer zurueck."""
        rest = list(folge)

        def read_action(timeout=None, **_k):
            if timeout == 0:
                return None
            return rest.pop(0) if rest else "back"

        def seite(titel, zeilen, hint=None):
            """Die Meldungsseite wartet auf eine eigene Taste."""
            seiten.append(zeilen[0][0])
            if hint is None:
                rest.insert(0, "ok")
        f_._textseite = seite
        f_.inp.read_action = read_action

    for w, h, modus in ((1920, 1080, "hd"), (320, 240, "sd")):
        art = HD if modus == "hd" else SD
        for o in (HD, SD, SPIELE, A.THUMB_CACHE_BASE):
            shutil.rmtree(o, ignore_errors=True)
        A.docs_caches_leeren()
        A.quelldaten_vergessen()
        H.set_screen(w, h)
        titel = ["Spiel %02d" % i for i in range(8)]
        fe = H.make_frontend(page=1, titles=titel)
        A.THUMB_CACHE_DIR = os.path.join(A.THUMB_CACHE_BASE, modus)
        for n in titel:
            datei(os.path.join(SPIELE, "SNES", n + ".sfc"))
        # ein Cover, das jedes Mal da ist - und zwei ohne Spiel
        bild = b"ART1" + b"\x04\x00\x04\x00" + zlib.compress(b"\x10\x20\x30\xff" * 16)
        for n in titel + ["Geloescht A", "Geloescht B"]:
            datei(os.path.join(art, "SNES", n + ".art"), bild)
        fe.cats = [
            ("SNES", {"folders": {}, "items": [
                (n, "game", (os.path.join(SPIELE, "SNES", n + ".sfc"),
                             ".sfc", "SNES", None, None))
                for n in titel]}, "SNES")]
        fe.cat_i = 0
        fe.draw = lambda *a, **k: None       # keine neuen Miniaturen
        geo = fe._vorbereitung_geo()
        kaesten = set()
        gebraucht = []
        for it in fe._alle_spiel_eintraege():
            for g in fe.vorbereitungs_kaesten(geo):
                z = fe.cover_pfad_und_kasten(it[0], it[1], g)
                kaesten.add(z[1:])
                gebraucht.append(z)

        def mini_ab(z, tage):
            p = datei(A._thumb_cache_path(A._thumb_cache_key(*z)), b"m" * 9)
            t_ = time.time() - tage * 86400
            os.utime(p, (t_, t_))
            return p
        bleiben = [mini_ab(z, 400) for z in gebraucht]
        gehen = [mini_ab((os.path.join(art, "SNES", "Geloescht A.art"),)
                         + k, 0) for k in kaesten]
        gehen.append(mini_ab(("/irgend/was.png", 5, 5), 60))
        neulich = mini_ab(("/irgend/was2.png", 5, 5), 2)
        roms = baum(SPIELE)
        # Nachsehen - Abbrechen in der Liste: nichts passiert
        stand0 = baum(D)
        tasten(fe, ["ok", "back", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: ansehen und zurueck aendert nichts" % modus,
              baum(D) == stand0)
        # Nachsehen - jetzt aufraeumen - "Nein" steht vorn
        tasten(fe, ["ok", "ok", "ok", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: OK, OK, OK raeumt NICHT auf (Nein steht vorn)" % modus,
              baum(D) == stand0)
        tasten(fe, ["ok", "down", "down", "right", "down", "back",
                    "up", "up", "ok", "down", "ok", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: beide Cover im Papierkorb, die anderen da" % modus,
              R.korb_stand(BASEN)[0] == 2
              and len(os.listdir(os.path.join(art, "SNES"))) == 8,
              R.korb_stand(BASEN))
        check("%s: ihre Miniaturen und die alten sind weg" % modus,
              not any(os.path.exists(p) for p in gehen))
        check("%s: jede gebrauchte und die frische sind noch da" % modus,
              all(os.path.exists(p) for p in bleiben + [neulich]))
        check("%s: und es steht da" % modus, "2" in seiten[-1]
              and str(len(gehen)) in seiten[-1], seiten[-1])
        check("%s: kein Spiel angefasst" % modus, baum(SPIELE) == roms)
        # dritter Punkt: alles zurueck
        tasten(fe, ["down", "down", "ok", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: zurueckgeholt" % modus,
              len(os.listdir(os.path.join(art, "SNES"))) == 10
              and not os.path.exists(KORB))
        # nur die Haken: SNES abwaehlen -> nichts mehr zu tun
        tasten(fe, ["ok", "down", "ok", "up", "ok", "back", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: abgewaehlt bleibt liegen" % modus,
              len(os.listdir(os.path.join(art, "SNES"))) == 10)
        einzeln = mini_ab(("/irgend/was4.png", 5, 5), 60)
        tasten(fe, ["ok", "down", "down", "ok", "up", "up", "ok", "down",
                    "ok", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: nur Angehaktes - Miniatur weg, Cover bleiben" % modus,
              not os.path.exists(einzeln)
              and len(os.listdir(os.path.join(art, "SNES"))) == 10)
        # endgueltig leeren: Nein vorn, dann Ja
        tasten(fe, ["ok", "ok", "down", "ok", "back"])
        fe.aufraeumen_bildschirm()
        tasten(fe, ["down", "ok", "ok", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: leeren fragt nach (Nein vorn)" % modus,
              R.korb_stand(BASEN)[0] == 2)
        tasten(fe, ["down", "ok", "down", "ok", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: mit Ja ist er leer" % modus, R.korb_stand(BASEN)[0] == 0
              and len(os.listdir(os.path.join(art, "SNES"))) == 8)
        # Laufwerk fehlt: gar nichts, auch keine Miniaturen
        datei(os.path.join(art, "SNES", "Noch eins.art"), bild)
        alte = mini_ab(("/irgend/was3.png", 5, 5), 60)
        R.stand_speichern({"ordner": ["usb:SNES"], "spiele": {},
                           "form": None, "weg": 0})
        A.docs_caches_leeren()
        stand1 = baum(D)
        funde, alt_m, je, grund = fe.aufraeumen_suchen()
        check("%s: USB fehlt - gesperrt, keine Miniaturen" % modus,
              grund == "usb:SNES" and not alt_m and not je
              and not any(x.dateien for x in funde))
        tasten(fe, ["ok", "ok", "down", "ok", "ok", "back", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: und es bleibt alles liegen" % modus, baum(D) == stand1)
        tasten(fe, ["ok", "down", "down", "ok", "down", "ok", "back",
                         "back"])
        fe.aufraeumen_bildschirm()
        check("%s: 'gibt es nicht mehr' gibt es wieder frei" % modus,
              R.stand_laden()["ordner"] == [] and os.path.exists(alte)
              and fe.aufraeumen_suchen()[3] is None)
        # waehrend Cover geladen werden: nicht
        class _CL(object):
            proc = object()
        _cl, fe.cover_laden = fe.cover_laden, _CL()
        gesucht = []
        fe.aufraeumen_suchen = lambda: gesucht.append(1)
        tasten(fe, ["ok", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: nicht neben dem Cover-Download" % modus, not gesucht)
        class _Fremd(object):
            proc = None

            def fremd_laeuft(self):
                return True
        fe.cover_laden = _Fremd()
        tasten(fe, ["ok", "back"])
        fe.aufraeumen_bildschirm()
        check("%s: auch nicht neben einem aus einer frueheren Sitzung"
              % modus, not gesucht)
        del fe.aufraeumen_suchen
        fe.cover_laden = _cl
        os.remove(STAND)

    # -----------------------------------------------------------------------
    print()
    print("Test 6: der Hinweis")
    # -----------------------------------------------------------------------
    F1, F2 = [0, 0, 0], [1, 0, 0]
    check("erstes Mal: nur merken", R.spiele_vergleichen(
        {"SNES": 100, "NES": 50}, F1) == 0)
    check("gleich: nichts", R.spiele_vergleichen(
        {"SNES": 100, "NES": 50}, F1) == 0)
    check("sieben weg, drei dazu: sieben", R.spiele_vergleichen(
        {"SNES": 93, "NES": 53}, F1) == 7)
    check("danach nicht noch einmal", R.spiele_vergleichen(
        {"SNES": 93, "NES": 53}, F1) == 0)
    check("wieder zwei: neun zusammen", R.spiele_vergleichen(
        {"SNES": 91, "NES": 53}, F1) == 9)
    check("Filter umgestellt: kein Hinweis", R.spiele_vergleichen(
        {"SNES": 40, "NES": 20}, F2) == 0)
    check("Laufwerk fehlt: kein Hinweis, auch nicht bei der Rueckkehr",
          R.spiele_vergleichen({"NES": 20}, F2, {"SNES"}) == 0
          and R.spiele_vergleichen({"SNES": 40, "NES": 20}, F2) == 0)
    R.erledigt()
    check("nach dem Aufraeumen von vorn", R.spiele_vergleichen(
        {"SNES": 39, "NES": 20}, F2) == 1)
    os.remove(STAND)
    H.set_screen(640, 480)
    fe = H.make_frontend(page=1, titles=["A", "B", "C"])
    fe.cats[0] = (fe.cats[0][0], fe.cats[0][1], "SNES")
    gezeigt = []
    _draw = fe.draw
    fe.draw = lambda *a, **k: gezeigt.append(a)
    prot = []
    _log, fm.LOG = fm.LOG, prot.append
    fe._aufr_faellig = True
    fe._last_input_time = H.NOW[0]
    check("waehrend der Bedienung: warten", not fe._aufraeum_tick()
          and fe._aufr_faellig)
    H.NOW[0] += fe.AUFR_RUHE + 1
    check("in der Ruhe: gezaehlt, einmal", fe._aufraeum_tick()
          and not fe._aufraeum_tick() and not gezeigt
          and R.stand_laden()["spiele"].get("SNES") == 3,
          R.stand_laden()["spiele"])
    fe.cats[0][1]["items"].pop()
    fe._aufr_faellig = True
    fe._aufraeum_tick()
    check("ein Spiel weniger: ein Hinweis", len(gezeigt) == 1
          and "1" in gezeigt[0][0], gezeigt)
    fe.draw, fm.LOG = _draw, _log
    if fails:
        print("\n".join(prot))
    with open(H.FRONTEND_PY, encoding="utf-8") as fh:
        quelle = fh.read()
    check("nach jedem Einlesen faellig, im Leerlauf gefragt",
          "self._aufr_faellig = True"
          in H.nur_code(H.koerper(quelle, "build_categories"))
          and "self._aufraeum_tick()" in H.nur_code(quelle))

    # -----------------------------------------------------------------------
    print()
    print("Test 7: Menue und Texte")
    # -----------------------------------------------------------------------
    import fe.system_texte as ST
    from fe.translations import TRANSLATIONS as TT
    with open(os.path.join(os.path.dirname(H.FRONTEND_PY), "fe", "menu.py"),
              encoding="utf-8") as fh:
        check("steht im Menue und wird ausgefuehrt",
              '"aufraeumen", None)' in fh.read()
              and 'kind == "aufraeumen"' in quelle)
    check("hat eine Erklaerung", bool(ST.erklaerung_zu("aufraeumen")))
    neue = [k for k in TT if k.startswith("ar_")]
    check("jeder Text in beiden Sprachen, gleich viele Platzhalter",
          len(neue) > 25 and all(
              TT[k]["de"].count("%") == TT[k]["en"].count("%")
              for k in neue), len(neue))
    check("jeder Text wird benutzt",
          all('"%s"' % k in quelle for k in neue),
          [k for k in neue if '"%s"' % k not in quelle])
    platz = (320 - 2 * (320 * fm.OVERSCAN_X // 100)) // 8
    check("der Hinweis passt auf die Roehre", all(
        len(TT["ar_spiele_weg"][l_] % 999) <= platz for l_ in ("de", "en")),
        platz)
finally:
    (A.THUMB_CACHE_BASE, A.THUMB_CACHE_DIR, A.ART_HD, A.ART_BASE,
     fm.ART_HD, fm.ART_BASE, P.GAMES_BASES, S.BASE, R.PAPIERKORB,
     R.STAND_DATEI, S._netz_mountpunkte) = _alt
    shutil.rmtree(D, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
