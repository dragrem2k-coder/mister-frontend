#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend PC: fehlende Cover am PC holen und gleich die Miniaturen
(Build 416).

NUTZER: "das mit dem Covern find ich immer noch etwas langsam" - Punkt 2
(Komplettlauf in Dragend PC): "machen, aber wer das nicht nutzt, dann
soll es auch weiterhin am MiSTer selbst gehen. Fehlerfrei".

GEPRUEFT WIRD:
  1. dragend_pc_cover: die Zuordnung ist WORTGLEICH zu mister_boxart.py
     (Quelltext je Funktion und Konstante) und kommt auf denselben Namen
     zum selben Ergebnis; auswahl() laesst weg, was auch der MiSTer nicht
     laedt (Boot, Beta/Hack, rein japanisch, ohne Datenbank) und nimmt je
     Spiel die beste Region; list_covers() mit Rueckfall GitHub;
     download_cover() nur echte Bilder; als_jpeg(): deckendes PNG ->
     kleineres JPEG, durchsichtiges PNG und JPEG bleiben.
  2. Die Verwaltung auf dem MiSTer (echter Server): /api/info nennt das
     Profil; cover_stand nennt je Spiel die libretro-Datenbank (Arcade:
     MAME); POST /api/cover mit nur=hd legt nur in art_hd ab, ohne nur wie
     bisher in beide, Unsinn wird abgelehnt; Arcade-Cover gehen; der
     Auftrag nennt den Pfad ("p").
  3. KomplettLauf gegen den echten Server mit einem nachgestellten
     libretro: geladen wird nur, was fehlt und was der MiSTer auch laden
     wuerde, je Spiel einmal; als JPEG nur in den Ordner der Betriebsart;
     nicht gefunden / Liste nicht abrufbar wird gezaehlt; der Auftrag wird
     angestossen und abgewartet; die Miniaturen liegen danach da, ohne
     dass die eben geladenen Bilder noch einmal geholt werden; zweiter
     Lauf: nichts mehr zu laden. Ein altes Frontend (ohne Profil): klare
     Meldung, nichts geladen. Anhalten.
  4. Oberflaeche: Fortschrittstext je Abschnitt, Texte de/en, Knopf,
     Bau (Workflow, bauen_pc.bat), Version 1.8.
  5. Am MiSTer selbst bleibt alles wie es war (Boxarts nachladen,
     Miniaturen vorbereiten) - nur ergaenzt, nichts ersetzt.
"""
import inspect
import io
import json
import os
import sys
import tempfile
import threading
import time

_HIER = os.path.dirname(os.path.abspath(__file__))
_WURZEL = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
sys.path.insert(0, os.path.join(_WURZEL, "pc_tools"))
sys.path.insert(0, os.path.join(_WURZEL, "frontend"))

_ECHTE_UHR = time.monotonic
import _harness as H                                     # noqa: E402
fm = H.fm
time.monotonic = _ECHTE_UHR
import fe.verwaltung as VW                               # noqa: E402
import fe.systems as SY                                  # noqa: E402
import mister_boxart as MB                               # noqa: E402
import dragend_pc_cover as COVER                         # noqa: E402
import dragend_pc_netz as NETZ                           # noqa: E402
import dragend_pc_arbeit as ARB                          # noqa: E402
import dragend_pc as PC                                  # noqa: E402
from PIL import Image                                    # noqa: E402

ART = sys.modules["fe.art"]
fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra else ""))
    if not cond:
        fails.append(label)


def png(b, h, farbe=(200, 30, 30), alpha=None, rauschen=True):
    if alpha is None:
        bild = Image.new("RGB", (b, h), farbe)
        if rauschen:
            # wie ein Foto: Verlauf mit Rauschen (ein echtes Cover laesst
            # sich als JPEG deutlich kleiner speichern als als PNG)
            bild = Image.blend(
                Image.radial_gradient("L").resize((b, h)).convert("RGB"),
                Image.effect_noise((b, h), 20).convert("RGB"), 0.3)
    else:
        bild = Image.new("RGBA", (b, h), farbe + (alpha,))
    out = io.BytesIO()
    bild.save(out, "PNG")
    return out.getvalue()


print("Test 1: dragend_pc_cover")
NAMEN = ("IGNORE_ROM_BASENAMES", "JUNK_TAGS", "_JAPAN_ONLY", "REGION_PRIORITY",
         "BADCHARS", "MATCH_TOPK", "_DISC")
FUNKTIONEN = ("_is_japan_only", "region_rank", "sanitize", "norm",
              "strip_tags", "build_index", "_trigrams",
              "build_trigram_index", "match_rom", "dedupe_key")
abw = [n for n in NAMEN if getattr(COVER, n) != getattr(MB, n)]
abw += [n for n in FUNKTIONEN if inspect.getsource(getattr(COVER, n))
        != inspect.getsource(getattr(MB, n))]
check("Zuordnung wortgleich zu mister_boxart.py", not abw, abw)
covers = ["Super Mario World (USA).png", "Super Mario World (Europe).png",
          "Legend of Zelda, The - A Link to the Past (USA).png",
          "F-Zero (USA).png", "Donkey Kong Country (USA) (Rev 1).png"]
roms = ["Super Mario World (Europe) (Rev 1)", "F-Zero (Japan)",
        "Legend of Zelda, The - A Link to the Past (Germany)",
        "Donkey Kong Country (USA)", "Gibts nicht (USA)", "Super Mari World"]
gleich = True
for mod in (COVER, MB):
    ie, is_ = mod.build_index(covers)
    tri = mod.build_trigram_index(is_)
    erg = [mod.match_rom(r, ie, is_, tri) for r in roms]
    if mod is COVER:
        erg_pc = erg
    else:
        gleich = erg == erg_pc
check("dieselben Treffer wie am MiSTer (beste Region, ohne Tags, "
      "aehnlich, keiner)", gleich and erg_pc[0] == (
          "Super Mario World (USA).png", "ohne-tags")
      and erg_pc[4] == (None, None) and erg_pc[5][1] == "aehnlich", erg_pc)

DB = "Nintendo - Super Nintendo Entertainment System"


def f(name, db=DB, pfad=None):
    return {"name": name, "anzeige": name, "pfad": pfad or "/g/%s.sfc" % name,
            "ordner": "", "db": db}


aus = COVER.auswahl([
    f("Super Mario World (Europe)"), f("Super Mario World (USA)"),
    f("Beta Spiel (Beta)"), f("Hack (Hack)"), f("Nur Japan (Japan)"),
    f("boot"), f("Ohne DB", db=None), f("Spiel (USA) (Disc 1)"),
    f("Spiel (USA) (Disc 2)"), {"kaputt": 1}, None,
    f("Super Mario World (USA)", db="Andere DB")])
check("auswahl: beste Region je Spiel, Discs getrennt, ohne Beta/Hack/"
      "Japan/Boot/ohne DB, je Datenbank",
      [(e["name"], e["db"]) for e in aus] == [
          ("Spiel (USA) (Disc 1)", DB), ("Spiel (USA) (Disc 2)", DB),
          ("Super Mario World (USA)", "Andere DB"),
          ("Super Mario World (USA)", DB)],
      [(e["name"], e["db"]) for e in aus])

LISTE = ('<a href="Super%20Mario%20World%20%28USA%29.png">x</a>'
         '<a href="http://fremd/x.png">y</a>'
         '<a href="F-Zero%20%28USA%29.png">z</a>').encode()
BILD_SMW = png(320, 440)
abrufe = []


def holen_fake(url, timeout=45, kaputt=()):
    abrufe.append(url)
    if any(k in url for k in kaputt):
        raise OSError("weg")
    if url.startswith(COVER.LIBRETRO_BASE) and url.endswith("Named_Boxarts/"):
        if "Super%20Nintendo" in url:
            return LISTE
        raise OSError("404")
    if url.startswith(COVER.GITHUB_API):
        raise OSError("403")
    if "Super%20Mario%20World%20%28USA%29.png" in url:
        return BILD_SMW
    if "F-Zero" in url:
        return b"<html>kein Bild</html>"
    raise OSError("404")


namen, quelle = COVER.list_covers(DB, holen_fake)
check("list_covers: libretro, fremde Links weg",
      namen == ["Super Mario World (USA).png", "F-Zero (USA).png"]
      and quelle == "thumbnails.libretro.com", namen)
gh = json.dumps({"tree": [{"path": "Named_Boxarts/A (USA).png"},
                          {"path": "Named_Titles/B.png"}]}).encode()
check("list_covers: Rueckfall GitHub", COVER.list_covers(
    "X", lambda u, timeout=45: gh if "api.github" in u else (_ for _ in ())
    .throw(OSError("x"))) == (["A (USA).png"], "GitHub"))
check("list_covers: beides weg -> leer", COVER.list_covers(
    "X", lambda *a, **k: (_ for _ in ()).throw(OSError("x"))) == ([], None))
abrufe[:] = []
check("download_cover: Bild; zweite Quelle, wenn die erste nicht geht",
      COVER.download_cover(DB, "Super Mario World (USA).png", holen_fake)
      == BILD_SMW and COVER.download_cover(
          DB, "Super Mario World (USA).png",
          lambda u, timeout=45: holen_fake(
              u, kaputt=("thumbnails.libretro.com",)))
      == BILD_SMW)
check("download_cover: kein Bild -> None",
      COVER.download_cover(DB, "F-Zero (USA).png", holen_fake) is None)
jpg, art = COVER.als_jpeg(BILD_SMW)
check("als_jpeg: deckendes PNG -> kleineres JPEG gleicher Masse",
      art == "jpeg" and jpg[:3] == b"\xff\xd8\xff" and len(jpg) < len(
          BILD_SMW) and Image.open(io.BytesIO(jpg)).size == (320, 440))
foto = Image.blend(
    Image.radial_gradient("L").resize((300, 400)).convert("RGB"),
    Image.effect_noise((300, 400), 20).convert("RGB"), 0.3).convert("RGBA")
foto.putalpha(100)
_o = io.BytesIO()
foto.save(_o, "PNG")
durch = _o.getvalue()
check("als_jpeg: durchsichtig bleibt PNG (auch wenn JPEG kleiner waere)",
      COVER.als_jpeg(durch) == (durch, "png"))
# 1.8: Farbprofil mit falscher Pruefsumme, das Bild selbst ist heil
_icc = b"iCCPicc\0\0" + b"x" * 20
kaputt = (BILD_SMW[:33] + (len(_icc) - 4).to_bytes(4, "big") + _icc
          + b"\0\0\0\0" + BILD_SMW[33:])
try:
    Image.open(io.BytesIO(kaputt))
    _abgelehnt = False
except Exception:                                        # noqa: BLE001
    _abgelehnt = True
check("als_jpeg und Vorschau: beschaedigtes Farbprofil stoert nicht",
      _abgelehnt and COVER.als_jpeg(kaputt) == (jpg, art)
      and PC.miniatur_bild(kaputt) is not None
      and PC.miniatur_bild(kaputt).tobytes()
      == PC.miniatur_bild(BILD_SMW).tobytes())
flach = png(8, 8, rauschen=False)        # PNG ~70 Byte, JPEG mehr
check("als_jpeg: waere das JPEG groesser, bleibt das PNG",
      COVER.als_jpeg(flach) == (flach, "png"))
deckend_rgba = png(80, 90, alpha=255)
check("als_jpeg: RGBA ganz deckend -> JPEG oder (falls groesser) PNG",
      COVER.als_jpeg(deckend_rgba)[1] in ("jpeg", "png")
      and Image.open(io.BytesIO(COVER.als_jpeg(deckend_rgba)[0])).size
      == (80, 90))
check("als_jpeg: JPEG und Unsinn bleiben", COVER.als_jpeg(jpg) ==
      (jpg, "jpeg") and COVER.als_jpeg(b"\x89PNG\r\n\x1a\nkaputt")[1]
      == "png")

print("Test 2: die Verwaltung")
TMP = tempfile.mkdtemp(prefix="pc_cover_")
FAT = os.path.join(TMP, "fat")
G = os.path.join(FAT, "games")


def datei(p, inhalt=b"rom"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(inhalt)
    return p


for n in ("Super Mario World (USA)", "Super Mario World (Europe)",
          "F-Zero (USA)", "Gibts nicht (USA)", "Beta (Beta)"):
    datei(os.path.join(G, "SNES", n + ".sfc"))
datei(os.path.join(G, "NES", "Zelda (USA).nes"))
A_HD, A_SD = os.path.join(TMP, "art_hd"), os.path.join(TMP, "art_sd")
datei(os.path.join(A_HD, "SNES", "F-Zero (USA).png"), png(300, 400))
ART.THUMB_CACHE_BASE = os.path.join(TMP, "thumb_cache")
ART.thumb_cache_modus_setzen(False)
ART.thumb_cache_modus_setzen(True)
fm.THUMB_CACHE_BASE = ART.THUMB_CACHE_BASE
BEST = VW.Bestand(list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS),
                  lambda: [FAT], art_basen=(A_HD, A_SD))
H.set_screen(1920, 1080)
fe = H.make_frontend(page=1)
time.monotonic = _ECHTE_UHR
fe.AUFTRAG_DATEI = os.path.join(TMP, "miniatur_auftrag.json")
KAESTEN = [(360, 420), (137, 183)]
V = None
profil = ["hd"]


def auftrag_bauen():
    """Wie das Frontend: alle Cover im HD-Ordner in den Auftrag - im
    Hintergrund, danach auftrag_erledigt()."""
    def bauen():
        time.sleep(0.3)
        cover = []
        for wurzel, _o, dateien in os.walk(A_HD):
            for d in sorted(dateien):
                if d.lower().endswith((".png", ".jpg")):
                    cover.append((os.path.join(wurzel, d), KAESTEN))
        fe._prewarm_auftrag_schreiben(cover, [])
        V.auftrag_erledigt()
    threading.Thread(target=bauen, daemon=True).start()


arten = []
V = VW.Verwaltung(BEST, port=0, host="127.0.0.1", pin_fn=lambda: None,
                  auftrag_fn=auftrag_bauen, auftrag_datei=fe.AUFTRAG_DATEI,
                  geaendert_fn=arten.append, profil_fn=lambda: profil[0])
V.start()
K = NETZ.Klient("127.0.0.1", V.port)
try:
    check("/api/info nennt das Profil", K.info().get("profil") == "hd")
    st = K.cover_stand("SNES")
    dbs = {e["name"]: e.get("db") for e in st["fehlend"]}
    check("cover_stand: je Spiel die Datenbank, F-Zero hat ein Cover",
          dbs.get("Super Mario World (USA)") == DB and "F-Zero (USA)" not in
          dbs and st["boxart"], dbs)
    check("cover_stand NES: eigene Datenbank", {e.get("db") for e in
          K.cover_stand("NES")["fehlend"]} ==
          {"Nintendo - Nintendo Entertainment System"})
    sp = os.path.join(G, "SNES", "Gibts nicht (USA).sfc")
    erg = K.cover_hochladen("SNES", sp, png(40, 50), nur="hd")
    check("nur=hd: nur in art_hd", erg["pfade"] == [os.path.join(
        A_HD, "SNES", "Gibts nicht (USA).png")] and not os.path.exists(
            os.path.join(A_SD, "SNES", "Gibts nicht (USA).png")), erg)
    erg = K.cover_hochladen("SNES", sp, png(40, 50))
    check("ohne nur: wie bisher in beide", len(erg["pfade"]) == 2)
    try:
        K.cover_hochladen("SNES", sp, png(40, 50), nur="xx")
        check("nur=Unsinn: abgelehnt", False)
    except NETZ.Fehler as e:
        check("nur=Unsinn: abgelehnt", e.status == 400, e)
    for p_ in ("Gibts nicht (USA).png", "Gibts nicht (USA).png.dragend_alt"):
        for b_ in (A_HD, A_SD):
            if os.path.exists(os.path.join(b_, "SNES", p_)):
                os.remove(os.path.join(b_, "SNES", p_))
    ARC = os.path.join(FAT, "_Arcade")
    datei(os.path.join(ARC, "Pac-Man_20230101.mra"), b"<misterromdescription/>")
    BEST2 = VW.Bestand(list(SY.GAME_SYSTEMS), lambda: [FAT],
                       art_basen=(A_HD, A_SD))
    st_a = BEST2.cover_stand("ARCADE")
    check("Arcade: Datenbank MAME", st_a["fehlend"] and all(
        e["db"] == "MAME" for e in st_a["fehlend"]), st_a["fehlend"][:1])
    zp = BEST2.cover_setzen("ARCADE", st_a["fehlend"][0]["pfad"],
                            png(30, 40), nur="sd")
    check("Arcade-Cover nur in art (sd)", zp == [os.path.join(
        A_SD, "ARCADE", "Pac-Man.png")], zp)
    os.remove(zp[0])
    os.remove(os.path.join(ARC, "Pac-Man_20230101.mra"))
    datei(os.path.join(A_HD, "SNES", "Leer (USA).png"), png(200, 260))
    fe._prewarm_auftrag_schreiben([(os.path.join(A_HD, "SNES",
                                                 "Leer (USA).png"),
                                    KAESTEN)], [])
    t0 = K.teil(0, 10, pfade=True)
    check("Auftrag nennt den Pfad - nur auf Wunsch", t0 and t0[0].get("p")
          == os.path.join(A_HD, "SNES", "Leer (USA).png")
          and "p" not in K.teil(0, 10)[0], t0)
    os.remove(os.path.join(A_HD, "SNES", "Leer (USA).png"))

    print("Test 3: KomplettLauf")
    abrufe[:] = []
    quellen = []
    _quelle = NETZ.Klient.quelle
    NETZ.Klient.quelle = lambda self, i: (quellen.append(i),
                                          _quelle(self, i))[1]
    try:
        L = ARB.KomplettLauf(K, prozesse=0, faeden=3, holen=holen_fake,
                             schlaf=lambda s: time.sleep(0.1))
        L.starten()
        L.warten(120)
    finally:
        NETZ.Klient.quelle = _quelle
    st = L.stand()
    smw = [n for n in os.listdir(os.path.join(A_HD, "SNES"))
           if n.startswith("Super Mario")]
    check("fertig", st["phase"] == "fertig", st.get("fehlertext"))
    check("Super Mario World einmal (USA), als JPEG, nur in art_hd",
          smw == ["Super Mario World (USA).jpg"] and not [
              n for n in os.listdir(os.path.join(A_SD, "SNES"))
              if n.startswith("Super Mario")], smw)
    check("gezaehlt: 1 geladen, nicht gefunden (Gibts nicht, Zelda: Liste "
          "nicht abrufbar), Beta gar nicht gefragt, gespart > 0",
          st["geladen"] == 1 and st["nicht_gefunden"] == 2
          and st["gesamt"] == 3 and st["fehler"] == 0 and st["gespart"] > 0,
          {k: st[k] for k in ("geladen", "nicht_gefunden", "gesamt",
                              "fehler", "gespart")})
    check("Meldung: Coverliste nicht abrufbar",
          any("Nintendo Entertainment System" in m
              and "nicht abrufbar" in m for m in st["meldungen"]),
          st["meldungen"])
    check("Abschnitt am Ende: miniaturen, mit dem Stand des Miniaturlaufs",
          st["abschnitt"] == "miniaturen" and st["mini"]["phase"] in (
              "laeuft", "fertig") and st["mini"]["neu"] >= 2, st.get("mini"))
    pf = os.path.join(A_HD, "SNES", "Super Mario World (USA).jpg")
    fehlt = [b for b, h_ in KAESTEN if not os.path.exists(
        ART._thumb_cache_path(ART._thumb_cache_key(pf, b, h_)))]
    check("die Miniaturen des neuen Covers liegen da", not fehlt, fehlt)
    n_auftrag = len(json.load(open(fe.AUFTRAG_DATEI))["cover"])
    check("das eben geladene Bild nicht noch einmal geholt (nur F-Zero)",
          len(quellen) == n_auftrag - 1, (quellen, n_auftrag))
    check("Cover-Aenderung gemeldet", "cover" in arten)
    abrufe[:] = []
    L2 = ARB.KomplettLauf(K, prozesse=0, holen=holen_fake,
                          schlaf=lambda s: time.sleep(0.1))
    L2.starten()
    L2.warten(120)
    st2 = L2.stand()
    check("zweiter Lauf: SMW nicht noch einmal, keine Miniaturen neu",
          st2["phase"] == "fertig" and st2["geladen"] == 0
          and st2["mini"]["neu"] == 0
          and not any("Super%20Mario" in u for u in abrufe), st2)

    class AltK(NETZ.Klient):
        def info(self):
            d = NETZ.Klient.info(self)
            d.pop("profil", None)
            return d
    vorher = sorted(os.listdir(os.path.join(A_HD, "SNES")))
    L3 = ARB.KomplettLauf(AltK("127.0.0.1", V.port), prozesse=0,
                          holen=holen_fake)
    L3.starten()
    L3.warten(30)
    st3 = L3.stand()
    check("altes Frontend: klare Meldung, nichts geladen",
          st3["phase"] == "fehler" and "zu alt" in st3["fehlertext"]
          and sorted(os.listdir(os.path.join(A_HD, "SNES"))) == vorher,
          st3.get("fehlertext"))
    os.remove(pf)
    langsam = threading.Event()

    def holen_langsam(url, timeout=45):
        langsam.wait(5)
        return holen_fake(url, timeout)
    L4 = ARB.KomplettLauf(K, prozesse=0, holen=holen_langsam)
    L4.starten()
    time.sleep(0.5)
    L4.anhalten()
    langsam.set()
    L4.warten(30)
    check("Anhalten: angehalten, kein Auftrag angestossen",
          L4.stand()["phase"] == "angehalten"
          and L4.stand()["abschnitt"] in ("suchen", "laden"), L4.stand())
finally:
    V.stop()

print("Test 4: Oberflaeche und Bau")
de, en = PC.TEXTE["de"], PC.TEXTE["en"]
neu = [k for k in de if k.startswith("ko_")]
check("Texte de/en vollstaendig", len(neu) == 8 and all(k in en
                                                        for k in neu), neu)
for ab, st_, soll in (
        ("suchen", {"abschnitt": "suchen", "sys_fertig": 2,
                    "sys_gesamt": 9}, (2, 9)),
        ("laden", {"abschnitt": "laden", "fertig": 3, "gesamt": 7,
                   "geladen": 2, "nicht_gefunden": 1, "fehler": 0}, (3, 7)),
        ("auftrag", {"abschnitt": "auftrag"}, (0, 0)),
        ("miniaturen", {"abschnitt": "miniaturen", "mini": {
            "cover": 4, "weg": 1, "cover_gesamt": 10, "neu": 3, "da": 1,
            "fehler": 0, "mini": 6, "t0": time.time() - 2}}, (5, 10))):
    txt, n, g = PC.fortschritt_text("komplett", st_, de)
    check("Fortschritt %s" % ab, (n, g) == soll and txt, (txt, n, g))
quelle = open(os.path.join(_WURZEL, "pc_tools", "dragend_pc.py"),
              encoding="utf-8").read()
check("Knopf und Start auf der Miniaturen-Seite",
      "self.mi_k_komplett = self._knopf(k2, t[\"ko_start\"]" in quelle
      and 'ARB.KomplettLauf(self.klient)' in quelle
      and '"komplett": (self.mi_balken' in quelle)
check("Version 1.8 (Cover mit beschaedigtem Farbprofil)",
      PC.VERSION == "2.9")
wf = open(os.path.join(_WURZEL, ".github", "workflows", "dragend_pc.yml"),
          encoding="utf-8").read()
bat = open(os.path.join(_WURZEL, "pc_tools", "bauen_pc.bat"),
           encoding="utf-8").read()
check("EXE-Bau nimmt das neue Modul mit",
      "--hidden-import dragend_pc_cover" in wf
      and "--hidden-import dragend_pc_cover" in bat
      and "dragend_pc_cover;" in wf)

print("Test 5: am MiSTer selbst unveraendert")
mb = open(os.path.join(_WURZEL, "frontend", "mister_boxart.py"),
          encoding="utf-8").read()
check("mister_boxart.py legt weiter ab wie bisher (original_ablegen, "
      "Arbeitskopie)", "def original_ablegen(out_dir, rom, daten):" in mb
      and "arbeitskopie_schreiben(pfad, daten)" in mb)
check("Menue: Boxarts nachladen und Miniaturen vorbereiten gibt es weiter",
      all(k in open(os.path.join(_WURZEL, "frontend", "fe", "menu.py"),
                    encoding="utf-8").read()
          for k in ('"boxart_download"', '"thumb_prewarm"')))

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for x in fails:
        print("  - " + x)
    sys.exit(1)
print("ALLES GRUEN")
os._exit(0)
