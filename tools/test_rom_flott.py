#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Der ROM-Waechter, flotter (Build 361).

NUTZERWUNSCH: "koennen wir den ROM-Waechter flotter bekommen, so dass
hinzukopierte ROMs direkt mit angezeigt werden?" - "alle zusammen":

  1. oefter nachsehen (4 statt 20 s), kuerzer warten (2 s Ruhe nach der
     letzten Bewegung statt "ein ganzer Blick ohne Aenderung + 3 s"),
  2. auch in der offenen Liste nachlesen, auf demselben Spiel bleiben,
  3. Linux meldet selbst (inotify) - sofort, auch fuer den geoeffneten
     Unterordner.

GEPRUEFT WIRD:
  1. Der Melder (echtes inotify, in einem Ordner unter /tmp): neue
     Datei, noch offen / geschlossen, WinSCP-Zwischendatei mit
     Umbenennung, Loeschen, versteckte Dateien, Ueberlauf, entfernte
     Beobachtung, Obergrenzen, ohne libc.
  2. Der Blick schreibt Bewegung und Systeme mit - auch nach der ersten
     Meldung.
  3. scan_games(erzwingen=...) liest ein System neu, obwohl sich die
     oberste Ebene nicht geaendert hat (die Aenderung lag im
     Unterordner) - und nur dieses.
  4. Von Anfang bis Ende im Frontend: ROM in den Systemordner kopiert,
     waehrend man in der Liste steht -> nach 2 s Ruhe steht es in der
     Liste, man steht noch auf demselben Spiel. Dasselbe im
     geoeffneten Unterordner. Waehrend noch geschrieben wird: nichts.

Ausfuehren:
    python3 tools/test_rom_flott.py
"""
import os
import shutil
import struct
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
import fe.paths as P                                     # noqa: E402
import fe.romwacht as RW                                 # noqa: E402
import fe.scan as SC                                     # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="rom_flott_")


def datei(pfad, inhalt=b"x"):
    with open(pfad, "wb") as f:
        f.write(inhalt)


try:
    # -------------------------------------------------------------------
    print("Test 1: der Melder (inotify)")
    # -------------------------------------------------------------------
    d = os.path.join(TMP, "w")
    os.makedirs(d)
    m = RW.Melder()
    check("inotify ist auf diesem Rechner da", m.starten([d]) and m.aktiv
          and m.anzahl == 1)
    check("ohne Ereignis: nichts", m.abholen(10.0) == set())
    f = open(os.path.join(d, "Neu (USA).sfc"), "wb")
    f.write(b"halb")
    check("angelegt, noch offen: geaendert, und es wird noch geschrieben",
          m.abholen(10.0) == {d} and m.schreibt_noch(10.0))
    f.close()
    check("geschlossen: geaendert, nichts mehr offen",
          m.abholen(11.0) == {d} and not m.schreibt_noch(11.0)
          and m.letztes_ereignis == 11.0)
    datei(os.path.join(d, "Gross.chd.filepart"))
    check("WinSCP-Zwischendatei: zaehlt nicht",
          m.abholen(12.0) == set() and not m.schreibt_noch(12.0))
    os.rename(os.path.join(d, "Gross.chd.filepart"),
              os.path.join(d, "Gross.chd"))
    check("... die Umbenennung schon", m.abholen(13.0) == {d})
    datei(os.path.join(d, ".versteckt"))
    check("versteckte Datei: zaehlt nicht", m.abholen(14.0) == set())
    os.remove(os.path.join(d, "Gross.chd"))
    check("geloescht: geaendert", m.abholen(15.0) == {d})
    f = open(os.path.join(d, "Ewig.sfc"), "wb")
    m.abholen(20.0)
    check("eine Datei, die nie geschlossen wird, haelt nicht ewig auf",
          m.schreibt_noch(20.0 + RW.OFFEN_HOECHSTENS - 1)
          and not m.schreibt_noch(20.0 + RW.OFFEN_HOECHSTENS + 1))
    f.close()
    m.abholen(30.0)
    g = set()
    m._zerlegen(struct.pack("iIII", -1, RW.IN_Q_OVERFLOW, 0, 0), 31.0, g)
    check("Ueberlauf: jeder beobachtete Ordner gilt als geaendert",
          g == {d} and m.ueberlauf)
    sub = os.path.join(d, "Hacks")
    os.makedirs(sub)
    m.abholen(32.0)
    m.ordner_dazu(sub)
    datei(os.path.join(sub, "Hack.sfc"))
    check("ein geoeffneter Ordner kommt dazu und meldet",
          sub in m.abholen(33.0) and m.anzahl == 2)
    shutil.rmtree(sub)
    m.abholen(34.0)
    check("geloeschter Ordner: Beobachtung entfernt", m.anzahl == 1,
          m.anzahl)
    _max = RW.MAX_ORDNER_DAZU
    RW.MAX_ORDNER_DAZU = 2
    try:
        dazu = []
        for i in range(4):
            o = os.path.join(d, "o%d" % i)
            os.makedirs(o)
            dazu.append(o)
            m.ordner_dazu(o)
        check("hoechstens MAX_ORDNER_DAZU dazugenommene, die aeltesten "
              "gehen", m.anzahl == 3 and dazu[0] not in m._ordner
              and dazu[3] in m._ordner, m.anzahl)
    finally:
        RW.MAX_ORDNER_DAZU = _max
    klein = RW.Melder(limit=8)
    klein.starten([os.path.join(d, "o%d" % i) for i in range(4)] + [d])
    check("die Obergrenze (ein Viertel des Limits, mindestens 16) gilt",
          klein._grenze == 16 and klein.anzahl == 5)
    klein.beenden()

    class KeineLibc(object):
        pass
    leer = RW.Melder(libc=KeineLibc())
    check("ohne inotify: nichts aktiv, nichts gemeldet, kein Absturz",
          not leer.starten([d]) and not leer.aktiv
          and leer.abholen() == set())
    m.beenden()
    check("beenden schliesst", m.fd is None and not m.aktiv
          and m.abholen() == set())

    # -------------------------------------------------------------------
    print()
    print("Test 2: der Blick schreibt mit")
    # -------------------------------------------------------------------
    stand = {"SNES": [("fat:SNES", 1)], "NES": [("fat:NES", 1)]}
    w = RW.RomWaechter(signatur_fn=lambda: {k: list(v)
                                            for k, v in stand.items()})
    w.merken()
    check("der Takt: 4 s", RW.ROMWACHT_TAKT == 4.0)
    stand["SNES"] = [("fat:SNES", 2)]
    r = w.pruefen(jetzt=100.0)
    check("erste Aenderung: gemeldet, Bewegung, System",
          r == "SNES" and w.letzte_bewegung == 100.0
          and w.geaendert_sk == {"SNES"} and w.letzter_blick == 100.0)
    stand["SNES"] = [("fat:SNES", 3)]
    r = w.pruefen(jetzt=104.5)
    check("es kopiert weiter: nicht noch einmal gemeldet, aber die "
          "Bewegung steht", r is None and w.letzte_bewegung == 104.5)
    r = w.pruefen(jetzt=109.0)
    check("Ruhe: keine neue Bewegung, der Blick ist mitgeschrieben",
          r is None and w.letzte_bewegung == 104.5
          and w.letzter_blick == 109.0)
    w.merken()
    check("nach dem Nachlesen ist alles zurueckgesetzt",
          w.geaendert_sk == set() and w.letzte_bewegung is None)
    w.wurzeln_fn = lambda: [("/g/SNES", "SNES"), ("/g/NES", "NES")]
    check("ein Unterordner gehoert zu seinem System",
          w._system_zu("/g/SNES/Hacks/Mehr") == "SNES"
          and w._system_zu("/anderswo") is None)

    # -------------------------------------------------------------------
    print()
    print("Test 3: scan_games(erzwingen=...)")
    # -------------------------------------------------------------------
    basis = os.path.join(TMP, "games")
    snes = os.path.join(basis, "SNES")
    nes = os.path.join(basis, "NES")
    os.makedirs(os.path.join(snes, "Hacks"))
    os.makedirs(nes)
    for n in ("Alpha (USA)", "Beta (USA)", "Gamma (USA)"):
        datei(os.path.join(snes, n + ".sfc"))
    datei(os.path.join(snes, "Hacks", "Hack Eins.sfc"))
    datei(os.path.join(nes, "Zelda (USA).nes"))
    _alt = (P.GAMES_BASES, SC.GAMES_CACHE, SC.GAMES_CACHE_OLD_JSON)
    P.GAMES_BASES = [basis]
    SC.GAMES_CACHE = os.path.join(TMP, "games_cache.pkl")
    SC.GAMES_CACHE_OLD_JSON = os.path.join(TMP, "games_cache.json")
    try:
        check("rom_wurzeln: SNES und NES",
              sorted(sk for _r, sk in SC.rom_wurzeln()
                     if sk in ("SNES", "NES")) == ["NES", "SNES"])
        SC.scan_games(force=True)

        def namen(cats, sk, ordner=None):
            for _d, node, k in cats:
                if k == sk:
                    if ordner:
                        node = node["folders"].get(ordner, {"items": []})
                    return sorted(i[0] for i in node["items"])
            return []
        # Ein ROM in den UNTERORDNER - die oberste Ebene aendert sich
        # nicht (os.path.getmtime(SNES) bleibt).
        mt = os.path.getmtime(snes)
        datei(os.path.join(snes, "Hacks", "Hack Zwei.sfc"))
        os.utime(snes, (mt, mt))
        ohne = SC.scan_games()
        check("ohne erzwingen: der Zwischenspeicher, der neue Hack fehlt",
              "Hack Zwei" not in namen(ohne, "SNES", "Hacks"),
              namen(ohne, "SNES", "Hacks"))
        zaehler = []
        _echt = SC._scan_games_disk

        def disk(*a, **k):
            zaehler.append(k.get("only_syskeys"))
            return _echt(*a, **k)
        SC._scan_games_disk = disk
        try:
            mit = SC.scan_games(erzwingen={"SNES"})
        finally:
            SC._scan_games_disk = _echt
        check("mit erzwingen={'SNES'}: der neue Hack ist da",
              "Hack Zwei" in namen(mit, "SNES", "Hacks"),
              namen(mit, "SNES", "Hacks"))
        check("... und nur SNES wurde von der Karte gelesen",
              zaehler == [{"SNES"}], zaehler)
        check("NES kam aus dem Zwischenspeicher, vollstaendig",
              namen(mit, "NES") == ["Zelda (USA)"])
        nochmal = SC.scan_games()
        check("der Zwischenspeicher hat den neuen Stand",
              "Hack Zwei" in namen(nochmal, "SNES", "Hacks"))
    finally:
        P.GAMES_BASES, SC.GAMES_CACHE, SC.GAMES_CACHE_OLD_JSON = _alt

    # -------------------------------------------------------------------
    print()
    print("Test 4: von Anfang bis Ende im Frontend")
    # -------------------------------------------------------------------
    _alt = (P.GAMES_BASES, SC.GAMES_CACHE, SC.GAMES_CACHE_OLD_JSON,
            fm.romwacht_an, fm.romwacht_auto_an)
    P.GAMES_BASES = [basis]
    SC.GAMES_CACHE = os.path.join(TMP, "games_cache2.pkl")
    SC.GAMES_CACHE_OLD_JSON = os.path.join(TMP, "games_cache2.json")
    fm.romwacht_an = lambda: True
    fm.romwacht_auto_an = lambda: True
    try:
        H._zwischenspeicher_leeren()
        f = H.make_frontend(page=0)
        f.build_categories(force_rescan=True)
        sk_i = [i for i, c in enumerate(f.cats) if c[2] == "SNES"][0]
        f.cat_i = sk_i
        f.page = 1
        f.nav_path = []
        f.item_i = 0
        items = f._display_items()
        beta = [i for i, it in enumerate(items) if it[0] == "Beta (USA)"][0]
        f.item_i = beta
        f._force_full_redraw = True
        f.draw()
        check("der Melder beobachtet die Systemordner",
              f._rom_melder.aktiv and snes in f._rom_melder._ordner
              and nes in f._rom_melder._ordner)
        jetzt = H.NOW[0]
        f._last_input_time = jetzt - 60.0
        # Ein ROM VOR Beta: danach steht Beta eine Zeile tiefer.
        datei(os.path.join(snes, "Aaa Neu (USA).sfc"))
        meldung = f._rom_beobachten(jetzt)
        check("inotify meldet SNES sofort", meldung == "SNES"
              and f._rom_sk_offen >= {"SNES"}, (meldung, f._rom_sk_offen))
        f._rom_auto_offen = meldung
        _bilder = []
        _echt_fs = f._draw_scan_progress
        f._draw_scan_progress = lambda *a, **k: _bilder.append(a)
        check("sofort danach: noch nicht nachgelesen (2 s Ruhe)",
              f._rom_nachscan_pruefen(jetzt + 1.0) is False)
        H.NOW[0] = jetzt + 2.5
        check("nach 2 s Ruhe: nachgelesen",
              f._rom_nachscan_pruefen(jetzt + 2.5) is True)
        items = f._display_items()
        check("das neue ROM steht in der Liste",
              any(it[0] == "Aaa Neu (USA)" for it in items))
        f._draw_scan_progress = _echt_fs
        check("kein Fortschrittsbildschirm beim automatischen Nachlesen",
              not _bilder, len(_bilder))
        check("und man steht noch auf Beta",
              f.page == 1 and items[f.item_i][0] == "Beta (USA)"
              and f.item_i == beta + 1, (f.item_i, items[f.item_i][0]))
        # Im geoeffneten Unterordner.
        f.nav_path = ["Hacks"]
        f.item_i = 0
        f._force_full_redraw = True
        f.draw()
        jetzt = H.NOW[0]
        f._rom_beobachten(jetzt)        # meldet den Ordner bei inotify an
        f._rom_auto_offen = None
        f._rom_melder.abholen(jetzt)
        datei(os.path.join(snes, "Hacks", "Hack Drei.sfc"))
        meldung = f._rom_beobachten(jetzt + 0.1)
        f._rom_auto_offen = meldung
        H.NOW[0] = jetzt + 3.0
        f._last_input_time = jetzt - 60.0
        ok = f._rom_nachscan_pruefen(jetzt + 3.0)
        namen_h = [it[0] for it in f._display_items()]
        check("im geoeffneten Unterordner: gemeldet und nachgelesen",
              meldung == "SNES" and ok and "Hack Drei" in namen_h,
              (meldung, ok, namen_h))
        check("man bleibt im Unterordner", f.nav_path == ["Hacks"])
        # Waehrend noch geschrieben wird.
        jetzt = H.NOW[0]
        offen = open(os.path.join(snes, "Gross (USA).sfc"), "wb")
        f._rom_auto_offen = f._rom_beobachten(jetzt)
        H.NOW[0] = jetzt + 10.0
        check("eine Datei, die noch geschrieben wird: nicht nachgelesen",
              f._rom_nachscan_pruefen(jetzt + 10.0) is False)
        offen.close()
        f._rom_beobachten(jetzt + 10.5)
        H.NOW[0] = jetzt + 13.0
        check("fertig geschrieben, 2 s Ruhe: nachgelesen",
              f._rom_nachscan_pruefen(jetzt + 13.0) is True)
        check("nichts mehr offen danach",
              f._rom_auto_offen is None and not f._rom_sk_offen)
        f._rom_melder.beenden()
    finally:
        (P.GAMES_BASES, SC.GAMES_CACHE, SC.GAMES_CACHE_OLD_JSON,
         fm.romwacht_an, fm.romwacht_auto_an) = _alt
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("ROT: %d Pruefung(en) fehlgeschlagen:" % len(fails))
    for f_ in fails:
        print("   - " + f_)
    sys.exit(1)
print("ALLES GRUEN")
