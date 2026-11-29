#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Arcade-Pruefung (Build 359).

NUTZERWUNSCH: "startet dieses Arcade-Spiel, und wenn nicht - warum
nicht?" Auf dem MiSTer sagt ein Arcade-Spiel, das nicht startet, nichts
dazu. In der .mra steht aber alles, was es braucht: der Core, die
ROM-Dateien und jedes Teil mit seiner Pruefsumme.

GEPRUEFT WIRD (alles in einem nachgebauten Kartenbaum):
  1. Die .mra lesen: Core, ROM-Dateien, Teile mit CRC, Teile in
     interleave, Teile mit eigener ZIP, Fuellbytes ohne Datei.
  2. Der Core: neuester Stand gewinnt, Gross/Klein egal, "jtcps15"
     ist nicht "jtcps1", aus _alternatives wird _Arcade/cores gefunden.
  3. Die Ergebnisse: ok, fehlender Core, fehlende ROM-Datei, fehlendes
     Teil (mit Name und CRC), anderer Stand (Name da, CRC anders =
     unsicher), kaputte ZIP, kaputte .mra, Klon in zwei ZIPs, ROM auf
     USB, hbmame.
  4. Alle pruefen: zaehlt richtig, ohne cores und versteckte Ordner,
     Abbruch, Bericht mit allen Einzelheiten - und die Pruefung
     veraendert NICHTS ausser ihrem Bericht.
  5. Im Frontend: der Punkt im Kontextmenue nur bei Arcade-Spielen, die
     Seite eines Spiels, alle Spiele mit Fortschritt und Abbruch, der
     Punkt im Systemmenue, alle Texte in beiden Sprachen.

Ausfuehren:
    python3 tools/test_arcade_pruefung.py
"""
import os
import re
import shutil
import sys
import tempfile
import zipfile
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.arcade as AR                                   # noqa: E402
import fe.menu as MENU                                   # noqa: E402
import fe.translations as TR                             # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="arcade_pruefung_")
FAT = os.path.join(TMP, "fat")
USB = os.path.join(TMP, "usb0")
ARC = os.path.join(FAT, "_Arcade")
for d in (os.path.join(ARC, "cores"), os.path.join(ARC, "_alternatives",
                                                   "_Street Fighter"),
          os.path.join(ARC, ".versteckt"),
          os.path.join(FAT, "games", "mame"),
          os.path.join(FAT, "games", "hbmame"),
          os.path.join(USB, "games", "mame")):
    os.makedirs(d)


def datei(pfad, inhalt=b""):
    with open(pfad, "wb") as f:
        f.write(inhalt)


def rom_zip(pfad, teile):
    """teile: {name: bytes}. Rueckgabe {name: crc}."""
    with zipfile.ZipFile(pfad, "w") as z:
        for n, b in teile.items():
            z.writestr(n, b)
    return {n: zlib.crc32(b) & 0xffffffff for n, b in teile.items()}


# "jtcps15" und "jtcps1x" beginnen wie "jtcps1" - der zweite sortiert
# sogar HINTER ihm. Keiner von beiden ist sein Core.
for c in ("jtcps1_20240101.rbf", "JTCPS1_20240501.rbf",
          "jtcps15_20240901.rbf", "jtcps1x_20200101.rbf", "dkong.rbf",
          "pacman_20230101.rbf"):
    datei(os.path.join(ARC, "cores", c))

SF2 = rom_zip(os.path.join(FAT, "games", "mame", "sf2.zip"),
              {"sf2e_30g.11e": b"A" * 64, "sf2e_37g.11f": b"B" * 64,
               "sf2_gfx1.bin": b"C" * 64})
SF2CE = rom_zip(os.path.join(USB, "games", "mame", "sf2ce.zip"),
                {"sf2ce_30.11e": b"D" * 64})
PAC = rom_zip(os.path.join(FAT, "games", "hbmame", "pacplus.zip"),
              {"pac.6e": b"E" * 32, "pac.6f": b"F" * 32})
EXTRA = rom_zip(os.path.join(FAT, "games", "mame", "qsound.zip"),
                {"dl-1425.bin": b"Q" * 16})
datei(os.path.join(FAT, "games", "mame", "kaputt.zip"), b"kein zip")


def mra(pfad, rbf, roms, name=None):
    teile = ["<misterromdescription>"]
    if name:
        teile.append("<name>%s</name>" % name)
    teile.append("<rbf>%s</rbf>" % rbf)
    teile += roms
    teile.append("</misterromdescription>")
    datei(pfad, "\n".join(teile).encode("utf-8"))


def part(name, crc):
    return '<part name="%s" crc="%08x"/>' % (name, crc)


mra(os.path.join(ARC, "Street Fighter II.mra"), "jtcps1", [
    '<rom index="0" zip="sf2.zip|sf2ce.zip" md5="none">',
    part("sf2e_30g.11e", SF2["sf2e_30g.11e"]),
    '<interleave output="16">',
    part("sf2e_37g.11f", SF2["sf2e_37g.11f"]),
    part("sf2_gfx1.bin", SF2["sf2_gfx1.bin"]),
    '</interleave>',
    '<part repeat="16">FF</part>',
    '<part zip="qsound.zip" name="dl-1425.bin" crc="%08x"/>'
    % EXTRA["dl-1425.bin"],
    '</rom>', '<rom index="1"><part>00 01</part></rom>'],
    name="Street Fighter II (World)")
# Klon: Teile auf Eltern (Karte) und Kind (USB) verteilt, aus _alternatives
mra(os.path.join(ARC, "_alternatives", "_Street Fighter", "SF2 CE.mra"),
    "jtcps1", ['<rom index="0" zip="sf2ce.zip|sf2.zip">',
               part("sf2ce_30.11e", SF2CE["sf2ce_30.11e"]),
               part("sf2e_37g.11f", SF2["sf2e_37g.11f"]), '</rom>'])
mra(os.path.join(ARC, "Donkey Kong.mra"), "dkong",
    ['<rom index="0" zip="dkong.zip">', part("c_5et_g.bin", 0xba70b88b),
     '</rom>'])
mra(os.path.join(ARC, "Ohne Core.mra"), "gibtsnicht",
    ['<rom index="0" zip="sf2.zip">',
     part("sf2e_30g.11e", SF2["sf2e_30g.11e"]), '</rom>'])
mra(os.path.join(ARC, "Teil fehlt.mra"), "jtcps1",
    ['<rom index="0" zip="sf2.zip">',
     part("sf2e_30g.11e", SF2["sf2e_30g.11e"]),
     part("weg_1.bin", 0x11111111), part("weg_2.bin", 0x22222222),
     part("weg_3.bin", 0x33333333), part("weg_4.bin", 0x44444444),
     '</rom>'])
mra(os.path.join(ARC, "Anderer Stand.mra"), "jtcps1",
    ['<rom index="0" zip="sf2.zip">', part("sf2e_30g.11e", 0xdeadbeef),
     part("sf2e_37g.11f", SF2["sf2e_37g.11f"]), '</rom>'])
mra(os.path.join(ARC, "Kaputte Zip.mra"), "dkong",
    ['<rom index="0" zip="kaputt.zip">', part("x.bin", 0x1), '</rom>'])
datei(os.path.join(ARC, "Kaputt.mra"), b"<misterromdescription><rbf>dk")
mra(os.path.join(ARC, "Nur Daten.mra"), "pacman",
    ['<rom index="0"><part>00 FF 00</part></rom>'])
mra(os.path.join(ARC, "Pac Plus.mra"), "PACMAN",
    ['<rom index="0" zip="pacplus.zip">', part("pac.6e", PAC["pac.6e"]),
     part("pac.6f", PAC["pac.6f"]), '</rom>'])
mra(os.path.join(ARC, ".versteckt", "Nie.mra"), "dkong", [])
mra(os.path.join(ARC, "cores", "Auch nie.mra"), "dkong", [])


def neue_pruefung():
    return AR.Pruefung(arcade_ordner=ARC, sd_wurzel=FAT,
                       basen=[os.path.join(FAT, "games"),
                              os.path.join(USB, "games")],
                       alte_rom_ordner=(os.path.join(ARC, "mame"),))


def schluessel(e):
    return [k for _ok, k, _a in e["zeilen"]]


def baum():
    raus = {}
    for w, _o, ds in os.walk(TMP):
        for d in ds:
            p = os.path.join(w, d)
            st = os.stat(p)
            raus[p] = (st.st_size, st.st_mtime_ns)
    return raus


try:
    # -------------------------------------------------------------------
    print("Test 1: die .mra lesen")
    # -------------------------------------------------------------------
    m = AR.mra_lesen(os.path.join(ARC, "Street Fighter II.mra"))
    check("Name, Core, ein ROM-Block (der zweite traegt nur Daten)",
          m["name"] == "Street Fighter II (World)" and m["rbf"] == "jtcps1"
          and len(m["roms"]) == 1,
          (m["name"], m["rbf"], len(m["roms"])))
    t0 = m["roms"][0]
    check("die ZIP-Liste, getrennt bei |", t0["zips"] == ["sf2.zip",
                                                          "sf2ce.zip"])
    check("Teile auch aus interleave, Fuellbytes ohne Datei zaehlen nicht",
          [x["name"] for x in t0["teile"]] == [
              "sf2e_30g.11e", "sf2e_37g.11f", "sf2_gfx1.bin", "dl-1425.bin"],
          [x["name"] for x in t0["teile"]])
    check("CRC als Zahl, eigene ZIP am Teil",
          t0["teile"][0]["crc"] == SF2["sf2e_30g.11e"]
          and t0["teile"][3]["zips"] == ["qsound.zip"])
    k = AR.mra_lesen(os.path.join(ARC, "Kaputt.mra"))
    check("kaputte .mra: Fehler statt Absturz", bool(k["fehler"]))

    # -------------------------------------------------------------------
    print()
    print("Test 2: der Core")
    # -------------------------------------------------------------------
    P = neue_pruefung()
    c = P.core_finden("jtcps1", os.path.join(ARC, "x.mra"))
    check("neuester Stand, Gross/Klein egal, jtcps15/jtcps1x sind nicht "
          "jtcps1",
          c and os.path.basename(c) == "JTCPS1_20240501.rbf", c)
    c2 = P.core_finden("jtcps1", os.path.join(
        ARC, "_alternatives", "_Street Fighter", "x.mra"))
    check("aus _alternatives: _Arcade/cores", c2 == c, c2)
    check("ohne Datum: dkong.rbf",
          os.path.basename(P.core_finden("dkong", os.path.join(ARC, "x.mra"))
                           or "") == "dkong.rbf")
    check("gibt es nicht: None",
          P.core_finden("gibtsnicht", os.path.join(ARC, "x.mra")) is None
          and P.core_finden("", os.path.join(ARC, "x.mra")) is None)

    # -------------------------------------------------------------------
    print()
    print("Test 3: die Ergebnisse")
    # -------------------------------------------------------------------
    def p(name):
        return P.pruefen(os.path.join(ARC, name))
    e = p("Street Fighter II.mra")
    check("Street Fighter II: ok, alle 4 Teile (auch das aus qsound.zip)",
          e["stand"] == AR.OK and schluessel(e) == [
              "arc_fazit_ok", "arc_core_da", "arc_zip_da", "arc_teile_ok"]
          and e["zeilen"][3][2] == (4,), e["zeilen"])
    e = p(os.path.join("_alternatives", "_Street Fighter", "SF2 CE.mra"))
    check("Klon: Teile in sf2ce.zip (USB) und sf2.zip (Karte) - ok",
          e["stand"] == AR.OK, e["zeilen"])
    e = p("Donkey Kong.mra")
    check("Donkey Kong: ROM-Datei fehlt, das Teil damit auch",
          e["stand"] == AR.FEHLER and "arc_zip_fehlt" in schluessel(e)
          and AR.grund(e) == ("arc_zip_fehlt", ("dkong.zip",))
          and e["fehlt"] == [("c_5et_g.bin", 0xba70b88b)], e["zeilen"])
    e = p("Ohne Core.mra")
    check("Ohne Core: Core fehlt, der Rest ist da",
          e["stand"] == AR.FEHLER
          and AR.grund(e) == ("arc_core_fehlt", ("gibtsnicht",))
          and "arc_teile_ok" in schluessel(e), e["zeilen"])
    e = p("Teil fehlt.mra")
    check("Teil fehlt: 4 von 5, drei davon mit Name und CRC",
          e["stand"] == AR.FEHLER
          and ("arc_teile_fehlen", (4, 5)) in [(k_, a) for _o, k_, a
                                               in e["zeilen"]]
          and [a for _o, k_, a in e["zeilen"] if k_ == "arc_teil_fehlt"]
          == [("weg_1.bin", "11111111"), ("weg_2.bin", "22222222"),
              ("weg_3.bin", "33333333")], e["zeilen"])
    e = p("Anderer Stand.mra")
    check("Anderer Stand: unsicher, mit erwarteter CRC",
          e["stand"] == AR.UNSICHER
          and AR.grund(e) == ("arc_teile_anders", (1, 2))
          and ("arc_teil_anders", ("sf2e_30g.11e", "deadbeef")) in
          [(k_, a) for _o, k_, a in e["zeilen"]], e["zeilen"])
    e = p("Kaputte Zip.mra")
    check("kaputte ZIP: beschaedigt, nicht 'fehlt'",
          e["stand"] == AR.FEHLER and "arc_zip_kaputt" in schluessel(e)
          and "arc_zip_fehlt" not in schluessel(e), e["zeilen"])
    e = p("Kaputt.mra")
    check("kaputte .mra: Fehler mit Grund",
          e["stand"] == AR.FEHLER and schluessel(e)
          == ["arc_fazit_fehler", "arc_mra_kaputt"]
          and AR.grund(e)[0] == "arc_mra_kaputt", e["zeilen"])
    e = p("Nur Daten.mra")
    check("nur Fuellbytes: braucht keine ROM-Datei, ok",
          e["stand"] == AR.OK and "arc_ohne_zip" in schluessel(e),
          e["zeilen"])
    e = p("Pac Plus.mra")
    check("hbmame, Core in Grossbuchstaben in der .mra: ok",
          e["stand"] == AR.OK, e["zeilen"])
    check("je Zeile ein Schluessel, den es in beiden Sprachen gibt",
          all(k_ in TR.TRANSLATIONS and TR.TRANSLATIONS[k_].get("de")
              and TR.TRANSLATIONS[k_].get("en")
              for f_ in os.listdir(ARC) if f_.endswith(".mra")
              for _o, k_, _a in p(f_)["zeilen"]))
    _ver = 0
    for f_ in os.listdir(ARC):
        if f_.endswith(".mra"):
            for _o, k_, a in p(f_)["zeilen"]:
                for sp in ("de", "en"):
                    txt = TR.TRANSLATIONS[k_][sp]
                    if txt.count("%") != len(a):
                        _ver += 1
    check("Platzhalter und Argumente passen zusammen", _ver == 0, _ver)

    # -------------------------------------------------------------------
    print()
    print("Test 4: alle pruefen, Bericht, und nichts veraendert")
    # -------------------------------------------------------------------
    vorher = baum()
    stufen = []
    erg = AR.alle_pruefen(neue_pruefung(),
                          fortschritt=lambda n, g: stufen.append((n, g)))
    check("10 Spiele, ohne cores/ und versteckte Ordner",
          erg["gesamt"] == 10 and erg["geprueft"] == 10
          and not any("Nie.mra" in x["pfad"] or "Auch nie" in x["pfad"]
                      for x in erg["ergebnisse"]), erg["gesamt"])
    check("gezaehlt: 4 ok, 5 Fehler, 1 unsicher",
          erg["zaehler"] == {AR.OK: 4, AR.FEHLER: 5, AR.UNSICHER: 1},
          erg["zaehler"])
    check("Fortschritt, der letzte Stand ist 10 von 10",
          stufen and stufen[-1] == (10, 10), stufen[-3:])
    check("die Pruefung veraendert nichts", baum() == vorher)
    zaehl = [0]

    def nach_drei():
        zaehl[0] += 1
        return zaehl[0] > 3
    ab = AR.alle_pruefen(neue_pruefung(), abbrechen=nach_drei)
    check("Abbruch: nach 3 von 10", ab["abgebrochen"] and ab["geprueft"] == 3
          and len(ab["ergebnisse"]) == 3)
    text = AR.bericht_text(erg, TR.t)
    check("Bericht: Zahlen, md5-Hinweis, jedes fehlerhafte Spiel mit Pfad "
          "und Grund",
          TR.t("arc_alle_fertig", 10, 4, 5, 1) in text
          and TR.t("arc_alle_ohne_md5") in text
          and "Donkey Kong" in text and "Donkey Kong.mra" in text
          and TR.t("arc_zip_fehlt", "dkong.zip") in text
          and TR.t("arc_teil_anders", "sf2e_30g.11e", "deadbeef") in text
          and "Street Fighter II (World)" not in text, text[:400])
    ziel = os.path.join(TMP, "bericht.txt")
    check("Bericht schreiben: ganz, ohne Zwischendatei",
          AR.bericht_schreiben(text, ziel) == ziel
          and open(ziel, encoding="utf-8").read() == text
          and not os.path.exists(ziel + ".tmp"))
    check("Bericht in einen Ordner, den es nicht gibt: None, kein Absturz",
          AR.bericht_schreiben(text, os.path.join(TMP, "nix", "b.txt"))
          is None)
    check("der Bericht liegt im Frontend-Ordner, nirgends sonst",
          AR.BERICHT_FILE == "/media/fat/frontend/arcade_pruefung.txt")

    # -------------------------------------------------------------------
    print()
    print("Test 5: im Frontend")
    # -------------------------------------------------------------------
    f = H.make_frontend(page=1)
    _n, node, _k = f.cats[f.cat_i]
    sf2 = os.path.join(ARC, "Street Fighter II.mra")
    node["items"] = [("Street Fighter II", "core", sf2),
                     ("Super Mario World", "game",
                      ("/f/1.sfc", ".sfc", "SNES", None, None))]
    node.pop("_display_items_cache", None)
    gezeigt = []
    _wahl = f._wizard_choice
    f._wizard_choice = lambda titel, opts, **k: gezeigt.append(list(opts))
    try:
        f.item_i = 0
        f.kontextmenue()
        f.item_i = 1
        f.kontextmenue()
    finally:
        f._wizard_choice = _wahl
    check("Kontextmenue: der Punkt nur beim Arcade-Spiel",
          TR.t("ctx_arcade_pruefen") in gezeigt[0]
          and TR.t("ctx_arcade_pruefen") not in gezeigt[1])
    f.item_i = 0
    e = f.arcade_pruefen_bildschirm(pruefung=neue_pruefung())
    check("die Seite eines Spiels: Ergebnis, Bild steht",
          e and e["stand"] == AR.OK
          and bytes(f.fb.mm) == bytes(f.fb.buf))
    f.item_i = 1
    check("bei einem anderen Eintrag: nichts",
          f.arcade_pruefen_bildschirm() is None)
    _bericht = AR.BERICHT_FILE
    AR.BERICHT_FILE = os.path.join(TMP, "fe_bericht.txt")
    _ra = f.inp.read_action
    try:
        f.inp.read_action = lambda timeout=None: None
        erg = f.arcade_alle_bildschirm(pruefung=neue_pruefung())
        check("alle Spiele aus dem Menue: gezaehlt, Bericht geschrieben",
              erg["geprueft"] == 10 and os.path.exists(AR.BERICHT_FILE)
              and bytes(f.fb.mm) == bytes(f.fb.buf))
        f.inp.read_action = lambda timeout=None: "back"
        erg = f.arcade_alle_bildschirm(pruefung=neue_pruefung())
        check("Zurueck bricht ab", erg["abgebrochen"]
              and erg["geprueft"] == 0)
        leer = os.path.join(TMP, "leer")
        os.makedirs(leer)
        f.inp.read_action = lambda timeout=None: None
        erg = f.arcade_alle_bildschirm(pruefung=AR.Pruefung(
            arcade_ordner=leer, sd_wurzel=FAT, basen=[]))
        check("keine .mra: sagt es, kein Absturz", erg["gesamt"] == 0)
    finally:
        f.inp.read_action = _ra
        AR.BERICHT_FILE = _bericht
    wartung = MENU.system_items()["folders"][fm.t("sys_group_maintenance")]
    arten = [k for _l, k, _a in wartung["items"]]
    check("System -> Wartung: direkt nach dem Computer-Check",
          "arcade_check" in arten
          and arten.index("arcade_check") == arten.index("computer_check") + 1,
          arten)
    q = open(fm.__file__, encoding="utf-8").read()
    check("beide Wege fangen einen Fehler ab",
          'LOG("arcade_pruefen_bildschirm CRASH:' in q
          and 'LOG("arcade_alle_bildschirm CRASH:' in q)
    benutzt = set(re.findall(r'"(arc_[a-z_]+|arcade_check_titel|'
                             r'ctx_arcade_pruefen|sys_arcade_check)"',
                             q + open(AR.__file__, encoding="utf-8").read()))
    # "arc_alle_" + stand und "arc_fazit_" + stand: zusammengesetzt -
    # die ganzen Schluessel stehen in der Zeile darunter.
    benutzt = set(k_ for k_ in benutzt if not k_.endswith("_"))
    benutzt |= {"arc_fazit_ok", "arc_fazit_unsicher", "arc_fazit_fehler",
                "arc_alle_fehler", "arc_alle_unsicher"}
    halb = [k_ for k_ in benutzt if not (
        k_ in TR.TRANSLATIONS and TR.TRANSLATIONS[k_].get("de")
        and TR.TRANSLATIONS[k_].get("en"))]
    check("alle %d Texte in beiden Sprachen" % len(benutzt), not halb, halb)
    qa = open(AR.__file__, encoding="utf-8").read()
    check("fe/arcade.py schreibt nur seinen Bericht",
          qa.count('open(') == 1 and 'open(tmp, "w"' in qa
          and "os.remove(tmp)" in qa and "shutil" not in qa)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
