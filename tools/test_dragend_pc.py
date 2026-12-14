#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC, das Zusatzprogramm (Build 391).

NUTZER: "a machen mit denn extras und das muss mit auf github angeboten
werden als zusatzprogramm zum download !!" - A: das PC-Werkzeug zu einem
Programm mit Reitern ausbauen, ueber die Verwaltung (kein SSH), mit
MiSTer-Suche, Ordner draufziehen, Fortschritt in der Taskleiste,
"fertig"-Meldung, minimiert weiterrechnen. Gebaut wird die EXE von
GitHub (.github/workflows/dragend_pc.yml) und als Release angeboten.

GEPRUEFT WIRD:
  1. dragend_kern: .art-Cover (ART1) lesen; eintrag_rechnen().
  2. dragend_pc_netz gegen den echten Server (fe/verwaltung.py): alle
     Anfragen, PIN (401 -> PinNoetig, mit PIN geht es), Fehlertexte,
     host_und_port(), netz_kandidaten() (nur private /24, ohne sich),
     suchen() findet den Server unter mehreren Adressen.
  3. MiniaturLauf: mit Rechenprozessen - alle Miniaturen liegen da,
     PNG/ART1 bitgenau wie der MiSTer; "scharf"; Anhalten; danach
     'miniaturen' ans Frontend; zweiter Lauf: nichts mehr.
  4. Cover: dateien_sammeln() (Unterordner, Versteckte, Endungen),
     cover_vorschlag() (genau/aehnlich/keiner/doppelt), CoverLauf legt in
     beide Cover-Ordner; zu gross / kein Bild: Fehler, Rest geht weiter.
  5. ROMs: Ordner mit Unterordnern landet so im System; falsche Endungen
     bleiben draussen; Vorhandenes wird gar nicht erst gesendet; mit
     "ersetzen" kommt das alte in den Papierkorb; Bytes-Fortschritt.
  6. Die echte Oberflaeche (tkinter, unter xvfb-run, mit einem Python,
     das tkinter hat): verbinden, Miniaturen, Cover, ROMs, Statistik.
  7. Bauen und Anbieten: Workflow (Windows, Tag "pc-v*", Release mit der
     EXE), bauen_pc.bat, README; keine Zugangsdaten im Code.

Ausfuehren:
    python3 tools/test_dragend_pc.py
"""
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_WURZEL = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
sys.path.insert(0, os.path.join(_WURZEL, "pc_tools"))

import dragend_kern as KERN                              # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402
import dragend_pc_arbeit as ARB                          # noqa: E402

# Der Harness friert time.monotonic ein (fuer das Frontend) - die Laeufe
# hier brauchen die echte Uhr (Faeden, Rechenprozesse, Wartezeiten).
_ECHTE_UHR = time.monotonic

# Das Frontend (Harness) erst in haupt(): die Rechenprozesse laden dieses
# Skript beim Start neu ("spawn"), und der Harness gehoert nicht in sie.
H = fm = VW = SY = ART = Image = None


def _laden():
    global H, fm, VW, SY, ART, Image
    import _harness as H_
    H, fm = H_, H_.fm
    sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
    import fe.verwaltung as VW_
    import fe.systems as SY_
    from PIL import Image as Image_
    VW, SY, ART, Image = VW_, SY_, sys.modules["fe.art"], Image_

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra else ""))
    if not cond:
        fails.append(label)


def datei(p, inhalt=b"rom"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(inhalt)
    return p


def _png_bytes(b, h):
    import io
    out = io.BytesIO()
    Image.new("RGB", (b, h), (200, 30, 30)).save(out, "PNG")
    return out.getvalue()


def zufall(n):
    return os.urandom(n)




def haupt():
    # Die Rechenprozesse starten mit "spawn" und laden dabei dieses
    # Skript neu (als __mp_main__) - deshalb steht alles hier drin.
    global TMP
    _laden()
    TMP = tempfile.mkdtemp(prefix="dragend_pc_")
    _cache_alt = ART.THUMB_CACHE_BASE
    _scharf_alt = ART.scharf_verkleinern_an
    try:
        ART.THUMB_CACHE_BASE = os.path.join(TMP, "thumb_cache")
        ART.thumb_cache_modus_setzen(False)
        ART.thumb_cache_modus_setzen(True)
        fm.THUMB_CACHE_BASE = ART.THUMB_CACHE_BASE

        # -----------------------------------------------------------------
        print("Test 1: der Rechenkern liest .art")
        # -----------------------------------------------------------------
        art_pix = zufall(260 * 340 * 4)
        p_art = datei(os.path.join(TMP, "cover", "Art (USA).art"),
                      b"ART1" + struct.pack("<HH", 260, 340)
                      + zlib.compress(art_pix))
        check("ART1: Masse und Bildpunkte",
              KERN.bild_lesen(open(p_art, "rb").read()) == (260, 340, art_pix))
        try:
            KERN.bild_lesen(b"ART1" + struct.pack("<HH", 9, 9)
                            + zlib.compress(b"kurz"))
            check("ART1 kaputt: Fehler", False)
        except ValueError:
            check("ART1 kaputt: Fehler", True)
        erg = KERN.eintrag_rechnen((open(p_art, "rb").read(),
                                    [{"k": "a", "b": 137, "h": 183},
                                     {"k": "b", "b": 360, "h": 420}], False))
        check("eintrag_rechnen: Verkleinern und Marke",
              erg[0][0] == "a" and erg[0][1][:4] == b"ART1"
              and erg[1][1] == b"ARTO" + bytes(4))

        # -----------------------------------------------------------------
        print()
        print("Test 2: die Verbindung")
        # -----------------------------------------------------------------
        FAT = os.path.join(TMP, "fat")
        G = os.path.join(FAT, "games")
        datei(os.path.join(G, "SNES", "Super Mario World (USA).sfc"))
        datei(os.path.join(G, "SNES", "F-Zero (USA).sfc"))
        datei(os.path.join(G, "SNES", "Alt (USA).sfc"), b"alt")
        datei(os.path.join(G, "NES", "Zelda (USA).nes"))
        A_HD, A_SD = os.path.join(TMP, "art_hd"), os.path.join(TMP, "art_sd")
        BEST = VW.Bestand(list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS),
                          lambda: [FAT], art_basen=(A_HD, A_SD))
        H.set_screen(1920, 1080)
        fe = H.make_frontend(page=1)
        fe.AUFTRAG_DATEI = os.path.join(TMP, "miniatur_auftrag.json")
        time.monotonic = _ECHTE_UHR
        pin = [None]
        angefordert = []
        arten = []
        gestartet = []
        V = VW.Verwaltung(BEST, port=0, host="127.0.0.1", pin_fn=lambda: pin[0],
                          start_fn=lambda sk_, p_: gestartet.append((sk_, p_)),
                          auftrag_fn=lambda: angefordert.append(1),
                          auftrag_datei=fe.AUFTRAG_DATEI,
                          geaendert_fn=arten.append)
        V.start()
        K = NETZ.Klient("127.0.0.1", V.port)
        info = K.info()
        bid = json.load(open(os.path.join(_WURZEL, "frontend",
                                          "LATEST_BUILD.json")))["build_id"]
        check("info (seit Build 394 mit dem Build des Frontends, seit "
              "Build 416 mit dem Profil)",
              info == {"pin": False, "sprache": "de", "build": bid,
                       "profil": "hd"}, info)
        try:
            K.json("GET", "/api/gibtsnicht")
            check("unbekannte Anfrage: Veraltet (Frontend zu alt)", False)
        except NETZ.Veraltet:
            check("unbekannte Anfrage: Veraltet (Frontend zu alt)", True)
        import dragend_pc as PC_
        check("build_nummer: '2026-11-28-394' -> 394, fehlt -> 0",
              PC_.build_nummer("2026-11-28-394") == 394
              and PC_.build_nummer(None) == 0 and PC_.build_nummer("") == 0
              and PC_.build_nummer(bid) >= PC_.MINDEST_BUILD)
        sy = K.systeme()
        snes = [s for s in sy if s["key"] == "SNES"]
        check("systeme: SNES mit Ordner, Zielen, Endungen (mit .zip)", snes
              and snes[0]["ziele"] and ".sfc" in snes[0]["endungen"]
              and ".zip" in snes[0]["endungen"], snes[:1])
        check("spiele", sorted(x["datei"] for x in K.spiele("SNES"))
              == ["Alt (USA).sfc", "F-Zero (USA).sfc",
                  "Super Mario World (USA).sfc"])
        check("miniaturen ohne Auftrag", K.miniaturen() == {
            "da": False, "angefordert": False})
        pin[0] = "4711"
        try:
            K.systeme()
            check("mit PIN am MiSTer: PinNoetig", False)
        except NETZ.PinNoetig:
            check("mit PIN am MiSTer: PinNoetig", True)
        check("info geht ohne PIN (fuer die Suche)", K.info()["pin"] is True)
        K.pin = "4711"
        check("mit der PIN: geht", len(K.systeme()) == len(sy))
        pin[0] = None
        try:
            K.cover_stand("GIBTSNICHT")
            check("Fehlertext des MiSTer", False)
        except NETZ.Fehler as e:
            check("Fehlertext des MiSTer", "unbekanntes System" in str(e)
                  and e.status == 400, str(e))
        try:
            NETZ.Klient("127.0.0.1", 1, timeout=2).info()
            check("nicht erreichbar: Fehler", False)
        except NETZ.Fehler as e:
            check("nicht erreichbar: Fehler", "nicht erreichbar" in str(e))
        check("host_und_port", [NETZ.host_und_port(x) for x in (
            "192.168.1.5", "mister:8091", "", " MiSTer ", "fe80::1")] == [
            ("192.168.1.5", 8090), ("mister", 8091), ("MiSTer", 8090),
            ("MiSTer", 8090), ("fe80::1", 8090)])
        kand = NETZ.netz_kandidaten(["192.168.178.20", "8.8.8.8", "10.1.2.3",
                                     "127.0.0.1", "169.254.3.3"])
        check("netz_kandidaten: nur private /24, ohne sich selbst",
              len(kand) == 253 + 253 and "192.168.178.20" not in kand
              and "192.168.178.1" in kand and "10.1.2.254" in kand
              and not any(k.startswith(("8.8.", "127.", "169.254."))
                          for k in kand))
        gemeldet = []
        gef = NETZ.suchen(["127.0.0.3", "127.0.0.1", "127.0.0.2"], port=V.port,
                          timeout=0.5, fortschritt=lambda n, g: gemeldet.append(
                              (n, g)))
        check("suchen: findet den Server, meldet Fortschritt",
              [a for a, _i in gef] == ["127.0.0.1"] and gemeldet[-1] == (3, 3),
              (gef, gemeldet[-1:]))
        # Ein anderer Dienst auf dem Port ist kein MiSTer
        import http.server
        class _Still(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        fremd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Still)
        threading.Thread(target=fremd.serve_forever, daemon=True).start()
        check("ein anderer Webserver ist kein MiSTer",
              NETZ.pruefen("127.0.0.1", fremd.server_address[1]) is None)
        fremd.shutdown()

        class _JsonFremd(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                b_ = b'{"name": "anderes Geraet"}'
                self.send_response(200)
                self.send_header("Content-Length", str(len(b_)))
                self.end_headers()
                self.wfile.write(b_)

            def log_message(self, *a):
                pass
        fremd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _JsonFremd)
        threading.Thread(target=fremd.serve_forever, daemon=True).start()
        check("... auch nicht, wenn er JSON liefert (ohne pin/sprache)",
              NETZ.pruefen("127.0.0.1", fremd.server_address[1]) is None)
        fremd.shutdown()

        # -----------------------------------------------------------------
        print()
        print("Test 3: MiniaturLauf")
        # -----------------------------------------------------------------
        p_png = os.path.join(TMP, "cover", "Grüße (Europe).png")
        Image.frombytes("RGB", (600, 800), zufall(600 * 800 * 3)).save(p_png)
        p_jpg = os.path.join(TMP, "cover", "Foto (Japan).jpg")
        Image.new("RGB", (500, 700), (190, 60, 20)).save(p_jpg, quality=95)
        KAESTEN = [(360, 420), (137, 183), (900, 1200)]
        COVER = [p_png, p_jpg, p_art]

        def auftrag():
            for p in COVER:
                for b, h_ in KAESTEN:
                    pf = ART._thumb_cache_path(ART._thumb_cache_key(p, b, h_))
                    if os.path.exists(pf):
                        os.remove(pf)
            fe._prewarm_auftrag_schreiben([(p, KAESTEN) for p in COVER], [])

        def soll(p, b, h_, scharf=False):
            if p.endswith(".art"):
                w, h2, pix = 260, 340, art_pix
            else:
                w, h2, pix = ART._decode_png_python(open(p, "rb").read())
            return KERN.miniatur_bauen(w, h2, pix, b, h_, scharf=scharf)

        def gleich(p, scharf=False):
            aus = []
            for b, h_ in KAESTEN:
                d = open(ART._thumb_cache_path(ART._thumb_cache_key(p, b, h_)),
                         "rb").read()
                s_ = soll(p, b, h_, scharf)
                if d[:8] != s_[:8] or (d[:4] == b"ART1" and zlib.decompress(
                        d[8:]) != zlib.decompress(s_[8:])):
                    aus.append((b, h_))
            return aus
        auftrag()
        L = ARB.MiniaturLauf(K, prozesse=2)
        L.starten()
        L.warten(120)
        st = L.stand()
        check("fertig: 9 neu, keine Fehler", st["phase"] == "fertig"
              and st["neu"] == 9 and st["fehler"] == 0 and st["cover"] == 3, st)
        check("alle liegen da (thumb_cache_has)", all(
            ART.thumb_cache_has(p, b, h_) for p in COVER for b, h_ in KAESTEN))
        check("PNG und ART1 bitgenau wie der MiSTer", not gleich(p_png)
              and not gleich(p_art))
        e_ = ART._thumb_cache_get(p_jpg, 137, 183)
        check("JPEG: lesbar, Farben richtig herum", e_ is not None
              and abs(e_[2][0] - 20) < 8 and abs(e_[2][2] - 190) < 8)
        check("danach 'miniaturen' ans Frontend", arten[-1:] == ["miniaturen"])
        L2 = ARB.MiniaturLauf(K, prozesse=0)
        L2.starten()
        L2.warten(60)
        st = L2.stand()
        check("zweiter Lauf: nichts mehr offen", st["phase"] == "fertig"
              and st["neu"] == 0 and st["weg"] == 3, st)
        ART.scharf_verkleinern_an = lambda: True
        try:
            time.sleep(0.05)
            auftrag()
            L3 = ARB.MiniaturLauf(K, prozesse=0)
            L3.starten()
            L3.warten(60)
            check("Auftrag 'scharf': scharf gerechnet", L3.stand()["neu"] == 9
                  and not gleich(p_png, True) and not gleich(p_art, True))
        finally:
            ART.scharf_verkleinern_an = _scharf_alt
        auftrag()
        _q = V.mini.quelle

        geholt = []

        def langsam(i):
            geholt.append(i)
            time.sleep(0.6)
            return _q(i)
        V.mini.quelle = langsam
        try:
            L4 = ARB.MiniaturLauf(K, prozesse=0, faeden=1)
            L4.starten()
            ende_ = time.time() + 10
            while not geholt and time.time() < ende_:
                time.sleep(0.02)        # das erste Cover wird geholt ...
            L4.anhalten()               # ... und waehrenddessen angehalten
            L4.warten(30)
            st = L4.stand()
            check("Anhalten: hoert nach dem laufenden Cover auf (holt "
                  "kein weiteres)", st["phase"] == "angehalten"
                  and st["neu"] <= 3 and len(geholt) == 1, (st, geholt))
        finally:
            V.mini.quelle = _q
        pin[0] = "1111"
        L5 = ARB.MiniaturLauf(NETZ.Klient("127.0.0.1", V.port), prozesse=0)
        L5.starten()
        L5.warten(30)
        check("ohne PIN: Phase 'pin'", L5.stand()["phase"] == "pin")
        pin[0] = None
        fremd_auftrag = dict(json.load(open(fe.AUFTRAG_DATEI)), algo="2")
        json.dump(fremd_auftrag, open(fe.AUFTRAG_DATEI, "w"))
        L6 = ARB.MiniaturLauf(K, prozesse=0)
        L6.starten()
        L6.warten(30)
        check("Auftrag einer anderen Fassung: Fehler, nichts gerechnet",
              L6.stand()["phase"] == "fehler"
              and "Fassung" in L6.stand()["fehlertext"])

        # -----------------------------------------------------------------
        print()
        print("Test 4: Cover")
        # -----------------------------------------------------------------
        CO = os.path.join(TMP, "cover_ordner")
        png_klein = os.path.join(TMP, "k.png")
        Image.new("RGB", (40, 50), (1, 2, 3)).save(png_klein)
        klein = open(png_klein, "rb").read()
        datei(os.path.join(CO, "Super Mario World (Europe).png"), klein)
        datei(os.path.join(CO, "Sub", "F-Zero (USA).png"), klein)
        datei(os.path.join(CO, "Sub", "Super Mario World (Europe).png"), klein)
        datei(os.path.join(CO, "Unbekannt.jpg"), klein)
        datei(os.path.join(CO, "liesmich.txt"), b"x")
        datei(os.path.join(CO, ".versteckt", "Alt (USA).png"), klein)
        bilder, uebrig = ARB.dateien_sammeln([CO], ARB.BILD_ENDUNGEN)
        check("dateien_sammeln: Unterordner ja, Versteckte nein, Text nicht",
              sorted((os.path.basename(b), u) for b, u in bilder) == [
                  ("F-Zero (USA).png", "Sub"),
                  ("Super Mario World (Europe).png", ""),
                  ("Super Mario World (Europe).png", "Sub"),
                  ("Unbekannt.jpg", "")] and uebrig == 1, (bilder, uebrig))
        vor = ARB.cover_vorschlag(K, "SNES", [b for b, _u in bilder])
        kurz = sorted((z["name"], z["art"], os.path.basename(z["pfad"] or ""))
                      for z in vor)
        check("Vorschlag: genau, aehnlich, keiner, doppelt", kurz == [
            ("F-Zero (USA).png", "genau", "F-Zero (USA).sfc"),
            ("Super Mario World (Europe).png", "aehnlich",
             "Super Mario World (USA).sfc"),
            ("Super Mario World (Europe).png", "doppelt", ""),
            ("Unbekannt.jpg", None, "")], kurz)
        gross = datei(os.path.join(TMP, "gross.png"),
                      b"\x89PNG\r\n\x1a\n" + bytes(ARB.COVER_MAX))
        kaputt = datei(os.path.join(TMP, "kaputt.png"), b"kein Bild")
        liste = [(z["datei"], z["pfad"]) for z in vor if z["pfad"]]
        liste += [(gross, liste[0][1]), (kaputt, liste[0][1])]
        CL = ARB.CoverLauf(K, "SNES", liste)
        CL.starten()
        CL.warten(30)
        st = CL.stand()
        check("CoverLauf: 2 hochgeladen, 2 Fehler - schon hier erkannt "
              "(zu gross, kein Bild), nicht erst am MiSTer",
              st["neu"] == 2 and st["fehler"] == 2 and st["fertig"] == 4
              and st["meldungen"] == ["gross.png: groesser als 10 MB",
                                      "kaputt.png: kein JPG/PNG"], st)
        check("in beiden Cover-Ordnern", all(os.path.exists(os.path.join(
            b, "SNES", n)) for b in (A_HD, A_SD) for n in (
                "F-Zero (USA).png", "Super Mario World (USA).png")))
        # Build 394: das Cover zu einem Namen (Miniaturen der Bewertungen)
        roh_ = K.cover_bild("SNES", "F-Zero (USA)")
        import dragend_pc as PC_
        mb_ = PC_.miniatur_bild(roh_)
        check("cover_bild: Bytes zum Namen, als Miniatur 48x64 (Verhaeltnis "
              "bleibt)", roh_ is not None and roh_[:4] == b"\x89PNG"
              and mb_ is not None and mb_.size == (40, 50), mb_ and mb_.size)
        check("cover_bild: keins -> None (kein Fehler)",
              K.cover_bild("SNES", "Alt (USA)") is None)
        try:
            K.cover_bild("SNES", "../SNES/F-Zero (USA)")
            check("cover_bild: Pfad im Namen abgelehnt", False)
        except NETZ.Veraltet:
            check("cover_bild: Pfad im Namen abgelehnt", False, "Veraltet")
        except NETZ.Fehler as e:
            check("cover_bild: Pfad im Namen abgelehnt", e.status == 400,
                  (e.status, str(e)))
        check("miniatur_bild: leer/kaputt -> None, gross -> verkleinert",
              PC_.miniatur_bild(None) is None
              and PC_.miniatur_bild(b"kein Bild") is None
              and PC_.miniatur_bild(_png_bytes(300, 200)).size == (48, 32))
        # ein altes Frontend (kennt /api/cover_bild nicht): Veraltet bleibt
        # Veraltet - nicht "kein Cover" (die Miniaturen hoeren dann auf)
        class _AltK(NETZ.Klient):
            def anfrage(self, *a, **k):
                raise NETZ.Veraltet("alt", 404)
        try:
            _AltK("127.0.0.1", V.port).cover_bild("SNES", "F-Zero (USA)")
            check("cover_bild: altes Frontend -> Veraltet", False)
        except NETZ.Veraltet:
            check("cover_bild: altes Frontend -> Veraltet", True)
        # 404 mit anderem Text ist KEIN veraltetes Frontend
        try:
            K.json("GET", "/api/cover_bild?sys=SNES&name=Alt%20(USA)")
            check("404 'kein Cover' ist nicht Veraltet", False)
        except NETZ.Veraltet:
            check("404 'kein Cover' ist nicht Veraltet", False)
        except NETZ.Fehler as e:
            check("404 'kein Cover' ist nicht Veraltet", e.status == 404
                  and str(e) == "kein Cover", str(e))

        # -----------------------------------------------------------------
        print()
        print("Test 5: ROMs")
        # -----------------------------------------------------------------
        RO = os.path.join(TMP, "rom_ordner")
        datei(os.path.join(RO, "Pilotwings (USA).sfc"), b"P" * 3000)
        datei(os.path.join(RO, "A-E", "ActRaiser (USA).sfc"), b"A" * 5000)
        datei(os.path.join(RO, "A-E", "Tief", "Axelay (USA).zip"), b"Z" * 100)
        datei(os.path.join(RO, "Alt (USA).sfc"), b"neu")
        datei(os.path.join(RO, "bild.png"), b"x")
        datei(os.path.join(RO, ".DS_Store"), b"x")
        endungen = set(snes[0]["endungen"]) | {".zip"}
        roms, uebrig = ARB.dateien_sammeln([RO], endungen)
        check("ROMs sammeln: Endungen des Systems und .zip, Unterordner",
              sorted((os.path.basename(d), u) for d, u in roms) == [
                  ("ActRaiser (USA).sfc", "A-E"), ("Alt (USA).sfc", ""),
                  ("Axelay (USA).zip", "A-E/Tief"),
                  ("Pilotwings (USA).sfc", "")] and uebrig == 1, roms)
        ziel = snes[0]["ziele"][0]
        # Alt liegt direkt im System - also mit leerer Basis pruefen
        gesendet = []
        _hv = BEST.hochladen_vorbereiten

        def _zaehlen(*a, **k):
            gesendet.append(a)
            return _hv(*a, **k)
        BEST.hochladen_vorbereiten = _zaehlen
        RL = ARB.RomLauf(K, "SNES", ziel, "", [r for r in roms
                                              if r[0].endswith("Alt (USA).sfc")])
        RL.starten()
        RL.warten(30)
        BEST.hochladen_vorbereiten = _hv
        check("Vorhandenes: nicht gesendet, als 'schon da' gezaehlt",
              not gesendet
              and RL.stand()["vorhanden"] == 1 and RL.stand()["neu"] == 0
              and open(os.path.join(G, "SNES", "Alt (USA).sfc"), "rb").read()
              == b"alt", RL.stand())
        RL = ARB.RomLauf(K, "SNES", ziel, "", [r for r in roms
                                              if r[0].endswith("Alt (USA).sfc")],
                         ersetzen=True)
        RL.starten()
        RL.warten(30)
        pk = json.loads(V.anfrage("GET", "/api/papierkorb", {
            "Host": "127.0.0.1"}, "127.0.0.1")[2])
        check("ersetzen: neu, das alte im Papierkorb",
              RL.stand()["neu"] == 1 and open(os.path.join(
                  G, "SNES", "Alt (USA).sfc"), "rb").read() == b"neu"
              and any("Alt (USA).sfc" in json.dumps(e) for e in pk), pk)
        rest = [r for r in roms if not r[0].endswith("Alt (USA).sfc")]
        RL = ARB.RomLauf(K, "SNES", ziel, "Neu", rest)
        RL.starten()
        RL.warten(30)
        st = RL.stand()
        check("Ordner mit Unterordnern: unter 'Neu' mit derselben Struktur",
              st["neu"] == 3 and st["fehler"] == 0
              and st["bytes_fertig"] == st["bytes_gesamt"] == 8100
              and os.path.exists(os.path.join(ziel, "Neu", "Pilotwings (USA).sfc"))
              and os.path.exists(os.path.join(ziel, "Neu", "A-E",
                                              "ActRaiser (USA).sfc"))
              and os.path.exists(os.path.join(ziel, "Neu", "A-E", "Tief",
                                              "Axelay (USA).zip")), st)
        check("zielpfad() wie der MiSTer", ARB.zielpfad(
            "/m/games/SNES", "a/../b/./c:d", 'x?y.sfc')
            == "/m/games/SNES/a/b/cd/xy.sfc")

        # -----------------------------------------------------------------
        print()
        print("Test 6: die Oberflaeche (tkinter unter xvfb-run)")
        # -----------------------------------------------------------------
        py_tk = None
        for kand_ in ("python3.12", "python3.11", "python3", "python3.13"):
            pfad_ = shutil.which(kand_)
            if pfad_ and subprocess.run(
                    [pfad_, "-c", "import tkinter, PIL, customtkinter"],
                    capture_output=True).returncode == 0:
                py_tk = pfad_
                break
        xvfb = shutil.which("xvfb-run")
        if not (py_tk and xvfb):
            print("  --   kein Python mit tkinter+Pillow+customtkinter oder "
                  "kein xvfb-run - uebersprungen")
        else:
            # Spielzeit fuer die Statistik
            import fe.playtime as PT
            PT.PLAYTIME_FILE = os.path.join(TMP, "pt.json")
            PT.DIARY_FILE = os.path.join(TMP, "pt_d.json")
            PT.PLAYTIME_YEARLY_FILE = os.path.join(TMP, "pt_y.json")
            PT.FIRST_PLAYED_FILE = os.path.join(TMP, "pt_f.json")
            json.dump({"Super Mario World (USA)": {"seconds": 3600,
                                                  "launches": 2,
                                                  "syskey": "SNES"}},
                      open(PT.PLAYTIME_FILE, "w"))
            # Arcade (Build 393): drei .mra, eine davon mit Datum, dazu
            # eine Verknuepfung in _Organized (zaehlt nicht doppelt)
            AR = os.path.join(FAT, "_Arcade")
            for n_ in ("Pac-Man_20230101.mra", "Galaga.mra",
                       "Donkey Kong.mra"):
                datei(os.path.join(AR, n_), b"<misterromdescription/>")
            os.makedirs(os.path.join(AR, "_Organized"))
            os.symlink(os.path.join(AR, "Galaga.mra"),
                       os.path.join(AR, "_Organized", "Galaga.mra"))
            # eigene Bewertungen
            import fe.wertungen as W
            W.DATEI = os.path.join(TMP, "bewertungen.json")
            W.AN_FLAG = os.path.join(TMP, "wertungen_an")
            open(W.AN_FLAG, "w").close()
            W.schalter_neu_lesen()
            W.vergessen()
            W.speichern("SNES", "Super Mario World (USA)",
                        {"spass": 94, "grafik": 90, "sound": 92,
                         "steuerung": 95, "fazit": "pflicht"})
            W.speichern("SNES", "F-Zero (USA)", {"spass": 82})
            Image.new("RGB", (40, 50), (9, 9, 9)).save(
                os.path.join(TMP, "einzeln.png"))
            auftrag()
            shutil.rmtree(os.path.join(ziel, "Neu"), ignore_errors=True)
            for b in (A_HD, A_SD):
                shutil.rmtree(os.path.join(b, "SNES"), ignore_errors=True)
            # von aussen geloescht: den Namens-Index des Frontends vergessen
            # (cover_bild in Test 4 hat ihn gefuellt)
            ART._art_index_cache.clear()
            arten[:] = []
            ARBEIT = TMP
            r = subprocess.run([xvfb, "-a", py_tk,
                                os.path.join(_HIER, "_dragend_pc_probe.py"),
                                "127.0.0.1:%d" % V.port, ARBEIT],
                               capture_output=True, text=True, timeout=400)
            zeile = [z for z in r.stdout.splitlines()
                     if z.startswith("ERGEBNIS ")]
            if not zeile:
                check("Oberflaeche lief", False, (r.stdout[-800:],
                                                   r.stderr[-1500:]))
            else:
                o = json.loads(zeile[0][9:])
                check("verbinden: Status, Systeme, Ort gemerkt (ohne PIN)",
                      o["verbunden"] and "verbunden" in o["status"]
                      and o["systeme"] > 10
                      and o["einst"].get("host") == "127.0.0.1:%d" % V.port
                      and "pin" not in o["einst"], o)
                check("Miniaturen: Stand, Lauf, fertig gemeldet",
                      o["mi_stand_da"] and o["mi_lief"] and o["mi_fertig"]
                      and "9 Miniaturen neu" in o["mi_meldung"]
                      and o["titel_danach"] == "Dragend PC",
                      {k_: o.get(k_) for k_ in ("mi_lief", "mi_fertig",
                                                "mi_meldung", "mi_text",
                                                "titel_danach")})
                check("... und sie liegen da", all(
                    ART.thumb_cache_has(p, b, h_) for p in COVER
                    for b, h_ in KAESTEN) and not gleich(p_png))
                check("Symbol und Logo da, Fenstertitel",
                      o["symbol"] and o["titel"] == "Dragend PC", o)
                check("Cover: Arcade unter den Systemen, bei den ROMs nicht",
                      "Arcade" in o["cover_systeme"]
                      and "Arcade" not in o["rom_systeme"]
                      and "SNES" in o["rom_systeme"])
                check("Cover: die Spiele OHNE Cover stehen in der Liste "
                      "(Nutzer: 'die 20 fehlenden kann ich nirgends "
                      "anwaehlen')", o["cv_stand"] == "0/3/3"
                      and o["cv_fehlend"] == ["Alt (USA)", "F-Zero (USA)",
                                              "Super Mario World (USA)"]
                      and len(o["cv_fbaum"]) == 3
                      and o["cv_kacheln"] == ["3", "0", "3"], o)
                fb_ = o["cv_fbaum"]
                check("Namen kopieren (Nutzer: 'titel von denn fehlenden "
                      "cover ... makieren ... kopieren'): mehrere markieren, "
                      "Zwischenablage, Meldung",
                      o["k_selectmode"] == "extended" and o["k_nichts"] == ""
                      and o["k_zwei"] == fb_[0] + "\n" + fb_[2]
                      and o["k_ablage"] == o["k_zwei"]
                      and "kopiert: 2" in o["k_meldung"],
                      {k_: v_ for k_, v_ in o.items() if k_[:2] == "k_"})
                check("... Dateinamen, alle, Strg+A, Strg+C",
                      o["k_dateien"] == "Alt (USA).sfc\n"
                      "Super Mario World (USA).sfc"
                      and o["k_alle"] == "\n".join(fb_)
                      and o["k_strg_a"] == 3 and o["k_strg_c"] == fb_[1]
                      and o["k_zurueck"] is True,
                      {k_: v_ for k_, v_ in o.items() if k_[:2] == "k_"})
                check("ROM-Liste: Dateiname kopieren",
                      o["rom_kopiert"] == o["rom_liste_vorher_dateien"][1]
                      and "kopiert: 1" in o["rom_kopiert_meld"], o)
                check("Cover: ein Bild fuer ein einzelnes Spiel",
                      o["cv_einzeln"] == "Alt (USA)"
                      and "Cover gesetzt" in o["cv_einzeln_meldung"]
                      and os.path.exists(os.path.join(A_HD, "SNES",
                                                      "Alt (USA).png")),
                      {k_: o.get(k_) for k_ in ("cv_einzeln",
                                                "cv_einzeln_meldung",
                                                "cv_fehlend_danach",
                                                "cv_meldung")})
                check("Cover: viele auf einmal, danach alle versorgt",
                      o["cv_vorschlag"] and o["cv_fertig"]
                      and "2 von 2" in o["cv_meldung"]
                      and o["cv_danach_an"] == [False] * len(o["cv_zeilen"])
                      and o["cv_fehlend_danach"] == "3/3/0"
                      and os.path.exists(os.path.join(
                          A_HD, "SNES", "F-Zero (USA).png")), o)
                check("Arcade: die .mra ohne Datum, je Name einmal; "
                      "Boxart-Download moeglich", o["arcade"]
                      and o["arcade_boxart"] == "normal", o)
                check("ROMs: die ROMs des Systems stehen in der Liste "
                      "(Nutzer: 'hier werden meine roms immer noch nicht "
                      "angezeigt'), Suche", o["rom_liste_vorher"] == [
                          "Alt", "F-Zero", "Super Mario World"]
                      and o["rom_titel"] == "Im System (3)"
                      and o["rom_suche"] == ["F-Zero"]
                      and o["rom_titel_suche"] == "Im System (1 / 3)", o)
                check("ROMs: nach dem Hochladen in der Liste",
                      o["rom_liste_nachher"] == [
                          "ActRaiser", "Alt", "Alt", "Axelay", "F-Zero",
                          "Pilotwings", "Super Mario World"],
                      {k_: o.get(k_) for k_ in ("rom_liste_nachher",
                                                "rom_fertig", "rom_meldung",
                                                "rom_info")})
                check("ROMs: am Fernseher starten, ZIP nicht",
                      gestartet[-1:] == [("SNES", os.path.join(
                          G, "SNES", "F-Zero (USA).sfc"))]
                      and "Startet am Fernseher" in o["rom_start"]
                      and "ZIP" in o["rom_zip"], (gestartet, o))
                check("ROMs: in den Papierkorb, Liste ohne die Datei",
                      not os.path.exists(os.path.join(
                          ziel, "Neu", "Pilotwings (USA).sfc"))
                      and "Pilotwings" not in o["rom_liste_geloescht"]
                      and "In den Papierkorb gelegt" in o["rom_weg"], o)
                check("Frontend aktuell: kein Hinweis",
                      o["mister_build"] >= 394 and o["alt_hinweis"] == "", o)
                check("ROMs: Ziele, Auswahl, hochgeladen",
                      o["rom_ziele"] == snes[0]["ziele"]
                      and o["rom_info"].startswith("4 Dateien")
                      and o["rom_fertig"] and os.path.exists(os.path.join(
                          ziel, "Neu", "A-E", "Tief", "Axelay (USA).zip")), o)
                check("Statistik: Kacheln und Balken", o["stat"]
                      and "1 h 0 min" in o["stat_kopf"]
                      and o["stat_balken"] >= 4, o.get("stat_kopf"))
                check("Bewertungen: Liste, sortiert nach Wertung und Name",
                      o["wert"] and o["wert_namen"] == ["Super Mario World",
                                                        "F-Zero"]
                      and o["wert_nach_name"] == ["F-Zero",
                                                  "Super Mario World"]
                      and o["wert_zeilen"] == 2
                      and o["wert_cover"] and o["wert_cover_groessen"] == [
                          ["F-Zero (USA)", [40, 50]],
                          ["Super Mario World (USA)", [40, 50]]]
                      and o["wert_cover_im_feld"] == 2
                      and o["wert_cover_neu"] == [2, False, 0]
                      and o["wert_info"].startswith("2 bewertet"), o)
                check("waehrend des Laufs ist Start gesperrt",
                      o["mi_gesperrt_waehrend"] == "disabled")
                check("Fortschrittszeile mit Tempo und Restzeit",
                      o["text_mini"].startswith("15 von 30 Covern")
                      and "noch etwa" in o["text_mini"], o["text_mini"])
                check("Ziehen und Ablegen verfuegbar (tkinterdnd2)",
                      o["dnd"] is True)
                check("keine Fehlerausgabe", "Traceback" not in r.stderr,
                      r.stderr[-800:])

        # -----------------------------------------------------------------
        print()
        print("Test 7: bauen und anbieten")
        # -----------------------------------------------------------------
        wf = open(os.path.join(_WURZEL, ".github", "workflows",
                               "dragend_pc.yml"), encoding="utf-8").read()
        check("Workflow: Windows, Tag pc-v*, Tests, PyInstaller, Release mit "
              "der EXE", "windows-latest" in wf and "pc-v*" in wf
              and "test_pc_kern.py" in wf and "PyInstaller" in wf
              and "Dragend-PC.exe" in wf and "contents: write" in wf
              and "action-gh-release" in wf and "--collect-all tkinterdnd2" in wf)
        bat = open(os.path.join(_WURZEL, "pc_tools", "bauen_pc.bat"),
                   encoding="utf-8").read()
        check("bauen_pc.bat: dieselben Pakete und Dateien",
              "tkinterdnd2" in bat and "pillow" in bat
              and "dragend_pc.py" in bat and "Dragend-PC" in bat
              and "customtkinter==5.2.2" in bat
              and "--icon dragend.ico" in bat)
        check("Workflow: CustomTkinter (fest 5.2.2), Symbol in der EXE",
              "customtkinter==5.2.2" in wf and "--icon dragend.ico" in wf
              and "--collect-all customtkinter" in wf
              and '--add-data "dragend.png;."' in wf)
        # das Symbol: aus dem Dragend-Logo, alle Groessen, nachbaubar
        ico = Image.open(os.path.join(_WURZEL, "pc_tools", "dragend.ico"))
        check("dragend.ico: 16 bis 256 Pixel", sorted(ico.ico.sizes()) == [
            (g, g) for g in (16, 24, 32, 48, 64, 128, 256)])
        sys.path.insert(0, _HIER)
        import pc_icon_erzeugen as PIE
        neu_ = PIE.emblem()
        alt_ = Image.open(os.path.join(_WURZEL, "pc_tools", "dragend.png"))
        check("dragend.png ist das, was pc_icon_erzeugen.py aus dem Logo "
              "macht (rund, ohne Schrift: Ecken durchsichtig)",
              alt_.size == (256, 256) and alt_.mode == "RGBA"
              and alt_.tobytes() == neu_.tobytes()
              and alt_.getpixel((0, 0))[3] == 0
              and alt_.getpixel((128, 128))[3] == 255)
        rd = open(os.path.join(_WURZEL, "README.md"), encoding="utf-8").read()
        check("README: Download-Hinweis auf die Releases",
              "Dragend-PC.exe" in rd and "releases" in rd.lower())
        quelltexte = "".join(open(os.path.join(_WURZEL, "pc_tools", n),
                                  encoding="utf-8").read()
                             for n in ("dragend_pc.py", "dragend_pc_netz.py",
                                       "dragend_pc_arbeit.py"))
        check("keine Zugangsdaten, kein SSH im neuen Programm",
              "1234" not in quelltexte and "paramiko" not in quelltexte
              and "password" not in quelltexte.lower())
        V.stop()
    finally:
        ART.THUMB_CACHE_BASE = _cache_alt
        ART.scharf_verkleinern_an = _scharf_alt
        shutil.rmtree(TMP, ignore_errors=True)

    print()
    if fails:
        print("FEHLGESCHLAGEN: %d" % len(fails))
        for f_ in fails:
            print("  - " + f_)
        sys.exit(1)
    print("Alle Pruefungen bestanden.")


if __name__ == "__main__":
    haupt()
