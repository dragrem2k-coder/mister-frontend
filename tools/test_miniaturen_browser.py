#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Miniaturen im Browser rechnen (Build 390).

NUTZER: "1,2,4 das machen wir bitte fehlerfrei!!" - 4 = die Miniaturen
im Browser des PCs vorbereiten und hochladen. Der Auftrag kommt vom
Frontend (derselbe wie fuers PC-Werkzeug, Schluessel fertig), der Browser
holt die Cover, rechnet und laedt hoch; der MiSTer prueft Kennung und
Masse und legt ab.

GEPRUEFT WIRD:
  1. bild_masse(): ART1, PNG, JPEG (auch hinter einem grossen EXIF-
     Block, auch progressiv), Unsinn -> None.
  2. miniatur_mass() trifft dieselben Entscheidungen wie der Rechenkern
     (Marke / Vergroessern / zielmass), 400 Zufallsfaelle.
  3. MiniaturAuftrag: Stand, Teile (nur offene Kaesten), Quelle,
     Ablegen - mit allen Ablehnungen (fremder/kaputter Schluessel,
     falsche Masse, Marke statt Bild und umgekehrt, kaputte/zu kurze
     Bildpunkte, Eintrag ausserhalb); abgelegt am Ort, den das Frontend
     fragt (thumb_cache_has()).
  4. Der echte Server: Anfragen, Auftrag anfordern ("angefordert" bis die
     Datei neu ist), eine angenommene Miniatur laesst die Verbindung
     offen, PIN.
  5. Der JS-Kern im Browser BYTE FUER BYTE gegen fe/art.py: zielmass,
     Flaechenmittel, scharf, Vergroessern, PNG-Dekoder (alle Farbtypen,
     alle Zeilenfilter, Palette mit tRNS; 16 Bit und interlaced -> null),
     ganze Miniaturen gegen den PC-Kern.
  6. Die Seite: Auftrag anfordern, Start - alle Miniaturen liegen da,
     PNG/ART1 bitgenau wie vom Frontend, JPEG mit den richtigen Massen;
     "scharf" aus dem Auftrag; zweiter Lauf "nichts mehr"; Anhalten;
     Worker laufen wirklich; danach 'miniaturen' ans Frontend.
  7. Im Frontend: next_action "mini_auftrag", uebernehmen leert das
     gemerkte "fehlt" und die Zaehlung; Verdrahtung und Pfade.

Ausfuehren:
    python3 tools/test_miniaturen_browser.py
"""
import base64
import http.client
import io
import json
import os
import random
import shutil
import struct
import sys
import tempfile
import time
import zlib

_HIER = os.path.dirname(os.path.abspath(__file__))
_WURZEL = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
sys.path.insert(0, os.path.join(_WURZEL, "pc_tools"))

import _harness as H                                     # noqa: E402
import dragend_kern as KERN                              # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.verwaltung as VW                               # noqa: E402
import fe.systems as SY                                  # noqa: E402
ART = sys.modules["fe.art"]
from PIL import Image                                    # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:                                      # pragma: no cover
    sync_playwright = None

fails = []
random.seed(390)


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)[:300]) if extra else ""))
    if not cond:
        fails.append(label)


def b64(b):
    return base64.b64encode(bytes(b)).decode("ascii")


def zufall(n):
    return bytes(random.getrandbits(8) for _ in range(n))


def art1(w, h, pix):
    return b"ART1" + struct.pack("<HH", w, h) + zlib.compress(pix, 6)


# ---------------------------------------------------------------- PNG
def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def png_bauen(w, h, ct, roh, plte=None, trns=None, tiefe=8, interlace=0,
              filter_fn=None):
    """Ein PNG von Hand - mit frei gewaehlten Zeilenfiltern (PIL nimmt
    seine eigenen, so kaemen nicht alle vor)."""
    bpp = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct] * max(1, tiefe // 8)
    stride = w * bpp
    vor = bytes(stride)
    strom = bytearray()
    for y in range(h):
        z = roh[y * stride:(y + 1) * stride]
        ft = filter_fn(y) if filter_fn else 0
        aus = bytearray(stride)
        for i in range(stride):
            a = z[i - bpp] if i >= bpp else 0
            b = vor[i]
            c = vor[i - bpp] if i >= bpp else 0
            pr = (0, a, b, (a + b) // 2, _paeth(a, b, c))[ft]
            aus[i] = (z[i] - pr) & 255
        strom.append(ft)
        strom += aus
        vor = z
    gepackt = zlib.compress(bytes(strom), 9)

    def chunk(t, d):
        return (struct.pack(">I", len(d)) + t + d
                + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff))
    teile = [chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, tiefe, ct, 0, 0,
                                       interlace))]
    if plte:
        teile.append(chunk(b"PLTE", plte))
    if trns:
        teile.append(chunk(b"tRNS", trns))
    mitte = len(gepackt) // 2
    teile.append(chunk(b"IDAT", gepackt[:mitte]))   # zwei IDAT-Stuecke
    teile.append(chunk(b"IDAT", gepackt[mitte:]))
    teile.append(chunk(b"IEND", b""))
    return b"\x89PNG\r\n\x1a\n" + b"".join(teile)


TMP = tempfile.mkdtemp(prefix="mini_browser_")
_cache_alt = ART.THUMB_CACHE_BASE
_scharf_alt = ART.scharf_verkleinern_an
try:
    ART.THUMB_CACHE_BASE = os.path.join(TMP, "thumb_cache")
    ART.thumb_cache_modus_setzen(False)
    ART.thumb_cache_modus_setzen(True)
    fm.THUMB_CACHE_BASE = ART.THUMB_CACHE_BASE

    # -----------------------------------------------------------------
    print("Test 1: bild_masse()")
    # -----------------------------------------------------------------
    p_art = os.path.join(TMP, "Art Spiel (USA).art")
    art_pix = zufall(260 * 340 * 4)
    open(p_art, "wb").write(art1(260, 340, art_pix))
    p_png = os.path.join(TMP, "Grüße Spiel (Europe).png")
    Image.frombytes("RGB", (600, 800), zufall(600 * 800 * 3)).save(p_png)
    p_jpg = os.path.join(TMP, "Foto Spiel (Japan).jpg")
    # einfarbig: so laesst sich nach dem Rechnen pruefen, dass Rot und
    # Blau nicht vertauscht sind (BGRA im Zwischenspeicher)
    Image.new("RGB", (500, 700), (190, 60, 20)).save(p_jpg, quality=95)
    roh = open(p_jpg, "rb").read()
    exif = b"\xff\xe1" + struct.pack(">H", 2 + 40000) + b"Exif\x00\x00" \
        + bytes(40000 - 6)
    p_exif = os.path.join(TMP, "exif.jpg")
    open(p_exif, "wb").write(roh[:2] + exif + roh[2:])
    p_prog = os.path.join(TMP, "prog.jpg")
    Image.frombytes("RGB", (123, 77), zufall(123 * 77 * 3)).save(
        p_prog, progressive=True)
    # DHT (Huffman-Tabellen, FFC4) VOR dem SOF - erlaubt und kommt vor;
    # FFC4 liegt mitten im SOF-Bereich C0-CF und ist KEIN SOF
    seg, pos_ = [], 2
    while roh[pos_ + 1] != 0xDA:
        n_ = struct.unpack(">H", roh[pos_ + 2:pos_ + 4])[0]
        seg.append(roh[pos_:pos_ + 2 + n_])
        pos_ += 2 + n_
    dht = [x for x in seg if x[1] == 0xC4]
    rest_ = [x for x in seg if x[1] != 0xC4]
    p_dht = os.path.join(TMP, "dht.jpg")
    open(p_dht, "wb").write(roh[:2] + b"".join(dht + rest_) + roh[pos_:])
    p_mist = os.path.join(TMP, "mist.jpg")
    open(p_mist, "wb").write(b"\xff\xd8\xff\xe0\x00\x10JFIF")
    p_txt = os.path.join(TMP, "liesmich.txt")
    open(p_txt, "wb").write(b"Hallo")
    check("ART1, PNG, JPEG, EXIF davor, progressiv",
          [VW.bild_masse(p) for p in (p_art, p_png, p_jpg, p_exif, p_prog)]
          == [(260, 340), (600, 800), (500, 700), (500, 700), (123, 77)])
    check("JPEG mit den Huffman-Tabellen vor dem SOF",
          dht and VW.bild_masse(p_dht) == (500, 700)
          and Image.open(p_dht).size == (500, 700), VW.bild_masse(p_dht))
    check("abgeschnittenes JPEG, Text, fehlende Datei: None",
          VW.bild_masse(p_mist) is None and VW.bild_masse(p_txt) is None
          and VW.bild_masse(os.path.join(TMP, "gibtsnicht.png")) is None)

    # -----------------------------------------------------------------
    print()
    print("Test 2: miniatur_mass() wie der Rechenkern")
    # -----------------------------------------------------------------
    abw = []
    pix1 = bytes(4)
    for _ in range(400):
        nw, nh = random.randint(1, 900), random.randint(1, 900)
        bw, bh = random.randint(1, 900), random.randint(1, 900)
        erw = None
        if nw <= bw and nh <= bh:
            s = max(1, min(bw // nw, bh // nh, 10))
            erw = None if s == 1 else (nw * s, nh * s)
        else:
            erw = ART.zielmass(nw, nh, bw, bh)
        if VW.miniatur_mass(nw, nh, bw, bh) != erw:
            abw.append((nw, nh, bw, bh))
    # und gegen den Kern selbst (der gegen fe/art.py geprueft ist)
    for nw, nh, bw, bh in ((10, 10, 10, 10), (10, 12, 35, 70), (90, 40, 30, 30)):
        b = KERN.miniatur_bauen(nw, nh, bytes(nw * nh * 4), bw, bh)
        m = VW.miniatur_mass(nw, nh, bw, bh)
        if (m is None) != (b[:4] == b"ARTO") or (
                m and struct.unpack("<HH", b[4:8]) != tuple(m)):
            abw.append(("kern", nw, nh, bw, bh))
    check("400 Zufallsfaelle und der Kern: gleich", not abw, abw[:3])

    # -----------------------------------------------------------------
    print()
    print("Test 3: MiniaturAuftrag")
    # -----------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=1)
    fe.AUFTRAG_DATEI = os.path.join(TMP, "miniatur_auftrag.json")
    p_pal = os.path.join(TMP, "Klein (USA).png")
    pal = bytes(range(0, 48)) * 2                      # 32 Farben
    open(p_pal, "wb").write(png_bauen(
        40, 30, 3, bytes(random.randrange(32) for _ in range(1200)),
        plte=pal[:96], trns=bytes([0, 128, 255, 7]),
        filter_fn=lambda y: y % 5))
    KAESTEN = [(360, 420), (137, 183), (900, 1200)]
    COVER = [p_png, p_jpg, p_art, p_pal]
    fe._prewarm_auftrag_schreiben([(p, KAESTEN) for p in COVER], [])
    M = VW.MiniaturAuftrag(fe.AUFTRAG_DATEI)
    st = M.stand()
    check("Stand: 4 Cover, 12 Miniaturen, HDMI, weich, passt",
          st["da"] and st["cover"] == 4 and st["miniaturen"] == 12
          and st["hd"] is True and st["scharf"] is False and st["passt"],
          st)
    fremd = dict(json.load(open(fe.AUFTRAG_DATEI, encoding="utf-8")),
                 algo="2")
    p_fremd = os.path.join(TMP, "fremd.json")
    json.dump(fremd, open(p_fremd, "w"))
    check("Auftrag einer anderen Fassung: passt nicht",
          VW.MiniaturAuftrag(p_fremd).stand()["passt"] is False)
    boese = dict(json.load(open(fe.AUFTRAG_DATEI, encoding="utf-8")))
    boese["cover"] = [dict(boese["cover"][0], k=[
        {"b": 360, "h": 420, "k": "../../../../boese_x1234567"},
        {"b": 360, "h": 420, "k": "ABCDEF0123456789ABCDEF01"}])]
    p_boese = os.path.join(TMP, "boese.json")
    json.dump(boese, open(p_boese, "w"))
    MB = VW.MiniaturAuftrag(p_boese)
    try:
        MB.ablegen(0, "../../../../boese_x1234567", b"ART1" + bytes(20))
        _boese_ok = False
    except ValueError:
        _boese_ok = True
    check("manipulierter Auftrag: Schluessel, die keine 24 Hex-Zeichen "
          "sind, werden weder angeboten noch abgelegt",
          MB.teil(0, 10) == [] and _boese_ok
          and not os.path.exists(os.path.join(TMP, "boese_x1234567.art")))
    check("ohne Datei: nicht da",
          VW.MiniaturAuftrag(os.path.join(TMP, "x.json")).stand()
          == {"da": False})
    t = M.teil(0, 500)
    check("Teil: alle vier mit je drei offenen Kaesten, nur der Dateiname",
          [len(e["k"]) for e in t] == [3, 3, 3, 3]
          and t[0]["name"] == os.path.basename(p_png) and "p" not in t[0])
    check("Quelle: genau die Datei", M.quelle(2) == open(p_art, "rb").read())
    auftrag = json.load(open(fe.AUFTRAG_DATEI, encoding="utf-8"))

    def soll(pfad, b, h_, scharf=False):
        """Was das Frontend selbst ablegen wuerde (PNG/ART1 bitgenau)."""
        if pfad.endswith(".art"):
            w, h2, pix = 260, 340, art_pix
        else:
            w, h2, pix = ART._decode_png_python(open(pfad, "rb").read())
        return KERN.miniatur_bauen(w, h2, pix, b, h_, scharf=scharf)

    k0 = auftrag["cover"][0]["k"][0]           # PNG 600x800 in 360x420
    gut = soll(p_png, k0["b"], k0["h"])

    def abgelehnt(i, k, daten):
        try:
            M.ablegen(i, k, daten)
        except ValueError as e:
            return str(e)
        return None
    falsch_mass = b"ART1" + struct.pack("<HH", 10, 10) + zlib.compress(
        bytes(400))
    tw, th = struct.unpack("<HH", gut[4:8])
    kurz = b"ART1" + gut[4:8] + zlib.compress(bytes(tw * th * 4 - 4))
    lang = b"ART1" + gut[4:8] + zlib.compress(bytes(tw * th * 4 + 4))
    k_marke = auftrag["cover"][2]["k"][0]      # ART1 260x340 in 360x420
    proben = [
        ("fremder Schluessel", (0, "0" * 24, gut)),
        ("Schluessel eines anderen Eintrags",
         (1, k0["k"], gut)),
        ("kein Schluessel", (0, "../../etc", gut)),
        ("Eintrag ausserhalb", (99, k0["k"], gut)),
        ("negativer Eintrag", (-1, k0["k"], gut)),
        ("falsche Masse", (0, k0["k"], falsch_mass)),
        ("Marke statt Bild", (0, k0["k"], b"ARTO" + bytes(4))),
        ("zu wenig Bildpunkte", (0, k0["k"], kurz)),
        ("zu viele Bildpunkte", (0, k0["k"], lang)),
        ("kaputt gepackt", (0, k0["k"], gut[:8] + b"\x78\x9c" + zufall(300))),
        ("abgeschnitten", (0, k0["k"], gut[:len(gut) // 2])),
        ("leer", (0, k0["k"], b"")),
    ]
    raus = [(n, abgelehnt(*a)) for n, a in proben]
    check("alles Falsche abgelehnt", all(r for _n, r in raus),
          [n for n, r in raus if not r])
    check("nichts davon liegt im Zwischenspeicher",
          not ART.thumb_cache_has(p_png, k0["b"], k0["h"]))
    s_marke = soll(p_art, k_marke["b"], k_marke["h"])
    check("260x340 in 360x420 braucht die Marke", s_marke[:4] == b"ARTO")
    check("Bild, wo die Marke hingehoert: abgelehnt",
          abgelehnt(2, k_marke["k"], gut) is not None)
    check("richtig: 'neu', dann 'da'",
          M.ablegen(0, k0["k"], gut) == "neu"
          and M.ablegen(0, k0["k"], gut) == "da")
    check("die Marke: 'neu'", M.ablegen(2, k_marke["k"], s_marke) == "neu")
    check("das Frontend findet beide (thumb_cache_has)",
          ART.thumb_cache_has(p_png, k0["b"], k0["h"])
          and ART.thumb_cache_has(p_art, k_marke["b"], k_marke["h"]))
    check("... und die Marke als 'Original passt'",
          ART._thumb_cache_get(p_art, k_marke["b"], k_marke["h"])
          is ART.ORIGINAL_PASST)
    erg = ART._thumb_cache_get(p_png, k0["b"], k0["h"])
    check("und liest dieselben Bildpunkte",
          erg is not None and erg is not ART.ORIGINAL_PASST
          and bytes(erg[2]) == zlib.decompress(gut[8:]))
    t = M.teil(0, 500)
    check("Teil: die abgelegten fehlen jetzt", [len(e["k"]) for e in t]
          == [2, 3, 2, 3], [len(e["k"]) for e in t])
    keine_tmp = [f_ for _w, _d, fs in os.walk(ART.THUMB_CACHE_BASE)
                 for f_ in fs if ".tmp" in f_]
    check("keine .tmp-Reste", not keine_tmp, keine_tmp)
    for von, n in ((0, 0), (0, 501), (-1, 5), ("0", 5)):
        try:
            M.teil(von, n)
            check("Teil %r/%r abgelehnt" % (von, n), False)
        except ValueError:
            pass

    # -----------------------------------------------------------------
    print()
    print("Test 4: der echte Server")
    # -----------------------------------------------------------------
    angefordert = []
    arten = []
    os.makedirs(os.path.join(TMP, "fat", "games"))
    BEST = VW.Bestand(list(SY.GAME_SYSTEMS) + list(SY.OPTIONAL_GAME_SYSTEMS),
                      lambda: [os.path.join(TMP, "fat")])
    V = VW.Verwaltung(BEST, port=0, host="127.0.0.1", pin_fn=lambda: None,
                      auftrag_fn=lambda: angefordert.append(1),
                      auftrag_datei=fe.AUFTRAG_DATEI,
                      geaendert_fn=arten.append)
    check("startet", V.start())
    port = V.port
    KP = {"X-Dragend": "1", "Host": "127.0.0.1:%d" % port}

    def anfrage(methode, pfad, body=None, kopf=None, verb=None):
        c = verb or http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        k = dict(KP)
        k.update(kopf or {})
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        c.request(methode, pfad, body=body, headers=k)
        r = c.getresponse()
        return r.status, r.read(), c, r
    s_, b_, _c, _r = anfrage("GET", "/api/miniaturen")
    j = json.loads(b_)
    check("GET /api/miniaturen", s_ == 200 and j["cover"] == 4
          and j["angefordert"] is False, j)
    s_, b_, _c, _r = anfrage("POST", "/api/miniaturen_auftrag", {})
    j = json.loads(anfrage("GET", "/api/miniaturen")[1])
    check("Auftrag angefordert: das Frontend erfaehrt es, 'angefordert'",
          s_ == 200 and angefordert == [1] and j["angefordert"] is True, j)
    j = json.loads(anfrage("GET", "/api/miniaturen")[1])
    check("bleibt 'angefordert', bis das Frontend fertig meldet",
          j["angefordert"] is True, j)
    V.auftrag_erledigt()
    j = json.loads(anfrage("GET", "/api/miniaturen")[1])
    check("erledigt: nicht mehr 'angefordert'", j["angefordert"] is False,
          j)
    s_, b_, _c, _r = anfrage("GET", "/api/miniatur_quelle?i=2")
    check("Quelle ueber die Anfrage", s_ == 200
          and b_ == open(p_art, "rb").read())
    check("Quelle: Unsinn 400", anfrage("GET", "/api/miniatur_quelle?i=x")[0]
          == 400 and anfrage("GET", "/api/miniatur_quelle?i=9")[0] == 400)
    k1 = auftrag["cover"][0]["k"][1]
    gut1 = soll(p_png, k1["b"], k1["h"])
    k2 = auftrag["cover"][2]["k"][1]
    gut2 = soll(p_art, k2["b"], k2["h"])
    s1, b1, verb, r1 = anfrage("POST", "/api/miniatur?i=0&k=" + k1["k"], gut1)
    s2, b2, verb2, r2 = anfrage("POST", "/api/miniatur?i=2&k=" + k2["k"],
                                gut2, verb=verb)
    check("zwei Miniaturen ueber EINE Verbindung (bleibt offen)",
          s1 == 200 and s2 == 200 and json.loads(b1)["ergebnis"] == "neu"
          and json.loads(b2)["ergebnis"] == "neu" and verb2 is verb,
          (s1, b1, s2, b2))
    s3, b3, _c, r3 = anfrage("POST", "/api/miniatur?i=0&k=" + k1["k"],
                             falsch_mass)
    check("falsche Masse ueber die Anfrage: 400, Verbindung zu",
          s3 == 400 and r3.getheader("Connection", "").lower() == "close"
          and b"Masse falsch" in b3, (s3, b3))
    check("angenommen: ohne 'Connection: close'",
          (r2.getheader("Connection") or "").lower() != "close")
    check("zu gross angekuendigt: 400 (ohne zu lesen)", anfrage(
        "POST", "/api/miniatur?i=0&k=" + k1["k"], b"x" * 8,
        {"Content-Length": str(VW.MINI_MAX + 1)})[0] == 400)
    s4 = anfrage("POST", "/api/miniaturen_ende", {"neu": 3})[0]
    check("Ende: 'miniaturen' ans Frontend", s4 == 200
          and arten == ["miniaturen"], arten)
    V.stop()
    Vp = VW.Verwaltung(BEST, port=0, host="127.0.0.1", pin_fn=lambda: "1234",
                       auftrag_datei=fe.AUFTRAG_DATEI)
    Vp.start()
    _alt_port, port = port, Vp.port
    KP["Host"] = "127.0.0.1:%d" % port
    check("mit PIN: Quelle und Ablegen nur mit PIN",
          anfrage("GET", "/api/miniatur_quelle?i=0")[0] == 401
          and anfrage("POST", "/api/miniatur?i=0&k=" + k1["k"], gut1)[0]
          == 401 and anfrage("GET", "/api/miniatur_quelle?i=0", None,
                             {"X-Dragend-PIN": "1234"})[0] == 200)
    check("ohne auftrag_fn: Anfordern abgelehnt",
          anfrage("POST", "/api/miniaturen_auftrag", {},
                  {"X-Dragend-PIN": "1234"})[0] == 400)
    Vp.stop()

    # -----------------------------------------------------------------
    print()
    print("Test 5: der JS-Kern, Byte fuer Byte")
    # -----------------------------------------------------------------
    if not sync_playwright:
        print("  --   ohne Playwright nicht geprueft")
    else:
        V5 = VW.Verwaltung(BEST, port=0, host="127.0.0.1",
                           pin_fn=lambda: None,
                           auftrag_fn=lambda: angefordert.append(2),
                           auftrag_datei=fe.AUFTRAG_DATEI,
                           geaendert_fn=arten.append)
        V5.start()
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            seite = br.new_page()
            fehler = []
            seite.on("pageerror", lambda e: fehler.append(str(e)))
            seite.goto("http://127.0.0.1:%d/" % V5.port)
            seite.wait_for_function("typeof MK === 'object'")
            JS_HILF = """
              const ein = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
              const aus = u => { let s = ""; for(let i = 0; i < u.length; i += 32768)
                s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
            """
            faelle = [(random.randint(1, 3000), random.randint(1, 3000),
                       random.randint(1, 1200), random.randint(1, 1200))
                      for _ in range(500)]
            js = seite.evaluate("f => f.map(x => MK.zielmass(...x))", faelle)
            py = [ART.zielmass(*x) for x in faelle]
            check("zielmass: 500 Faelle gleich",
                  [tuple(x) if x else None for x in js] == py)
            bilder = []
            for nr in range(30):
                w, h = random.randint(2, 300), random.randint(2, 300)
                if nr >= 24:        # Ziel groesser als Quelle (wie Python)
                    w, h = random.randint(2, 40), random.randint(2, 40)
                    tw, th = random.randint(w + 1, 3 * w), random.randint(
                        h + 1, 3 * h)
                elif nr % 3 == 0:   # schwach verkleinert (schmaler Weg)
                    tw = max(1, int(w / random.uniform(1.05, 2.0)))
                    th = max(1, int(h / random.uniform(1.05, 2.0)))
                else:
                    tw, th = random.randint(1, w), random.randint(1, h)
                bilder.append((w, h, tw, th, zufall(w * h * 4)))
            js = seite.evaluate("""a => { %s
                return a.map(([w, h, tw, th, p]) => {
                  const px = ein(p);
                  return [aus(MK.verkleinernFlaeche(px, w, h, tw, th)),
                          aus(MK.verkleinernScharf(px, w, h, tw, th))]; }); }"""
                                % JS_HILF,
                                [[w, h, tw, th, b64(p)]
                                 for w, h, tw, th, p in bilder])
            abw_f = [i for i, (w, h, tw, th, p) in enumerate(bilder)
                     if base64.b64decode(js[i][0])
                     != ART._verkleinern_flaechenmittel_py(p, w, h, tw, th)
                     or (i < 24 and base64.b64decode(js[i][0]) != bytes(
                         ART._verkleinern_flaechenmittel(p, w, h, tw, th)))]
            abw_s = [i for i, (w, h, tw, th, p) in enumerate(bilder)
                     if base64.b64decode(js[i][1])
                     != ART._verkleinern_nearest_py(p, w, h, tw, th)]
            check("Flaechenmittel: 30 Bilder bitgenau (Python, C; auch "
                  "Ziel groesser als Quelle)", not abw_f, abw_f)
            check("scharf: 30 Bilder bitgenau", not abw_s, abw_s)
            klein = [(random.randint(1, 40), random.randint(1, 40),
                      random.randint(2, 7)) for _ in range(12)]
            klein = [(w, h, s, zufall(w * h * 4)) for w, h, s in klein]
            js = seite.evaluate("""a => { %s
                return a.map(([w, h, s, p]) => { const r = MK.hochskalieren(ein(p), w, h, s);
                  return [r[0], r[1], aus(r[2])]; }); }""" % JS_HILF,
                                [[w, h, s, b64(p)] for w, h, s, p in klein])
            abw = [i for i, (w, h, s, p) in enumerate(klein)
                   if (js[i][0], js[i][1], base64.b64decode(js[i][2]))
                   != (lambda r: (r[0], r[1], bytes(r[2])))(
                       ART._hochskalieren_py(p, w, h, s))]
            check("Vergroessern: 12 Bilder bitgenau", not abw, abw)

            # PNG: alle Farbtypen, alle Filter, Palette mit tRNS
            pngs = []
            for ct, ch in ((0, 1), (2, 3), (3, 1), (4, 2), (6, 4)):
                for _ in range(2):
                    w, h = random.randint(1, 70), random.randint(1, 50)
                    if ct == 3:
                        n = random.randint(1, 256)
                        roh_ = bytes(random.randrange(n) for _ in range(w * h))
                        pngs.append(png_bauen(w, h, 3, roh_, plte=zufall(n * 3),
                                              trns=zufall(random.randint(0, n))
                                              or None,
                                              filter_fn=lambda y: random.randrange(5)))
                    else:
                        pngs.append(png_bauen(w, h, ct, zufall(w * h * ch),
                                              filter_fn=lambda y: random.randrange(5)))
            pngs.append(open(p_png, "rb").read())            # von PIL
            pngs.append(open(p_pal, "rb").read())
            # 16 Bit mit Nullen: auch falsch gelesen kaeme hier etwas
            # heraus - es muss also wirklich an der Tiefe scheitern
            nicht = [png_bauen(5, 4, 2, bytes(5 * 4 * 6), tiefe=16),
                     png_bauen(5, 4, 2, zufall(60), interlace=1),
                     png_bauen(3, 3, 3, bytes(9))]           # Palette fehlt
            js = seite.evaluate("""async a => { %s
                const r = [];
                for(const p of a){ const d = await MK.pngDekodieren(ein(p));
                  r.push(d ? [d.w, d.h, aus(d.pix)] : null); }
                return r; }""" % JS_HILF, [b64(p) for p in pngs + nicht])
            abw = []
            for i, p in enumerate(pngs):
                py = ART._decode_png_python(p)
                if js[i] is None or (js[i][0], js[i][1],
                                     base64.b64decode(js[i][2])) != py:
                    abw.append(i)
            check("PNG: %d Bilder (Farbtypen 0/2/3/4/6, alle Filter, "
                  "tRNS, PIL) bitgenau wie _decode_png_python" % len(pngs),
                  not abw, abw)
            check("16 Bit, interlaced, Palette fehlt: null (wie Python: "
                  "None)", js[len(pngs):] == [None, None, None]
                  and all(ART._decode_png_python(p) is None for p in nicht))
            # ganze Miniaturen
            fall = [(p_png, 360, 420, False), (p_png, 137, 183, True),
                    (p_pal, 137, 183, False), (p_pal, 900, 1200, False),
                    (p_art, 137, 183, False), (p_art, 137, 183, True),
                    (p_art, 900, 1200, False)]
            js = seite.evaluate("""async a => { %s
                const r = [];
                for(const [p, b, h, s] of a){
                  const x = await MK.rechnen(ein(p), [{b, h, k: "x"}], s);
                  r.push([x.genau, aus(x.erg[0].bytes)]); }
                return r; }""" % JS_HILF,
                                [[b64(open(p, "rb").read()), b, h_, s]
                                 for p, b, h_, s in fall])
            abw = []
            for i, (p, b, h_, s) in enumerate(fall):
                mein = base64.b64decode(js[i][1])
                kern = soll(p, b, h_, s)
                if not js[i][0] or mein[:8] != kern[:8] or (
                        mein[:4] == b"ART1"
                        and zlib.decompress(mein[8:])
                        != zlib.decompress(kern[8:])) or (
                        mein[:4] == b"ARTO" and mein != kern):
                    abw.append(i)
            check("ganze Miniaturen (Marke, Vergroessern, weich, scharf; "
                  "PNG und ART1) wie der PC-Kern", not abw, abw)
            check("keine Skriptfehler (Kern)", not fehler, fehler)

            # ---------------------------------------------------------
            print()
            print("Test 6: die Seite")
            # ---------------------------------------------------------
            check("ein Worker laeuft wirklich",
                  seite.evaluate("() => { const s = miSpur(); const w = s.worker;"
                                 " s.ende(); return w; }") is True)
            seite.click("#tab-mini")
            seite.wait_for_function(
                "document.getElementById('mi-stand').textContent.length > 0")
            check("Stand wird gezeigt",
                  "10 Miniaturen" in seite.text_content("#mi-stand")
                  or "Miniaturen" in seite.text_content("#mi-stand"),
                  seite.text_content("#mi-stand"))
            # Auftrag anfordern: wartet, bis die Datei neu ist
            seite.click("#mi-auftrag")
            seite.wait_for_function(
                "document.getElementById('mi-start').disabled")
            check("angefordert: das Frontend erfaehrt es, Start gesperrt",
                  angefordert[-1:] == [2] and seite.is_disabled("#mi-start"),
                  seite.text_content("#mi-stand"))
            # das Frontend schreibt ihn (wie die Hauptschleife)
            for p in COVER:
                for b, h_ in KAESTEN:
                    pfad_ = ART._thumb_cache_path(ART._thumb_cache_key(p, b, h_))
                    if os.path.exists(pfad_):
                        os.remove(pfad_)
            fe._prewarm_auftrag_schreiben([(p, KAESTEN) for p in COVER], [])
            V5.auftrag_erledigt()
            seite.wait_for_function(
                "!document.getElementById('mi-start').disabled",
                timeout=15000)
            check("neuer Auftrag: Start frei",
                  "12" in seite.text_content("#mi-stand"),
                  seite.text_content("#mi-stand"))
            arten[:] = []
            # Build 413: die Miniaturen gehen in Paketen hoch
            posts = []
            seite.on("request", lambda r: posts.append(
                r.url.split("?")[0].rsplit("/", 1)[-1])
                if r.method == "POST" else None)
            laeufe = seite.evaluate("() => miFertig")
            seite.click("#mi-start")
            seite.wait_for_function("n => miFertig > n", arg=laeufe,
                                    timeout=60000)
            alle_da = all(ART.thumb_cache_has(p, b, h_)
                          for p in COVER for b, h_ in KAESTEN)
            check("Build 413: in Paketen hoch (keine Einzel-Anfragen, "
                  "weniger Anfragen als Miniaturen)",
                  "miniatur" not in posts
                  and 1 <= posts.count("miniaturen_paket")
                  < len(COVER) * len(KAESTEN), posts)
            check("alle 12 Miniaturen liegen da (thumb_cache_has)", alle_da,
                  seite.text_content("#mi-fortschritt"))
            abw = []
            for p in (p_png, p_art, p_pal):
                for b, h_ in KAESTEN:
                    datei_ = open(ART._thumb_cache_path(
                        ART._thumb_cache_key(p, b, h_)), "rb").read()
                    kern = soll(p, b, h_)
                    if datei_[:8] != kern[:8] or (
                            datei_[:4] == b"ART1"
                            and zlib.decompress(datei_[8:])
                            != zlib.decompress(kern[8:])):
                        abw.append((os.path.basename(p), b, h_))
            check("PNG, ART1, Palette: bitgenau, was das Frontend rechnet",
                  not abw, abw)
            masse_ok = []
            for b, h_ in KAESTEN:
                e_ = ART._thumb_cache_get(p_jpg, b, h_)
                m = VW.miniatur_mass(500, 700, b, h_)
                masse_ok.append(e_ is ART.ORIGINAL_PASST if m is None
                                else (e_ is not None
                                      and (e_[0], e_[1]) == tuple(m)))
            check("JPEG: das Frontend liest sie, Masse stimmen", all(masse_ok),
                  masse_ok)
            e_ = ART._thumb_cache_get(p_jpg, 137, 183)
            bgr = tuple(e_[2][0:3]) if e_ else None
            check("JPEG: Farben richtig herum (B, G, R)", bgr is not None
                  and abs(bgr[0] - 20) < 8 and abs(bgr[1] - 60) < 8
                  and abs(bgr[2] - 190) < 8, bgr)
            check("Fortschritt nennt das vom Browser dekodierte JPEG",
                  "1 Cover" in seite.text_content("#mi-fortschritt"),
                  seite.text_content("#mi-fortschritt"))
            check("danach 'miniaturen' ans Frontend", arten == ["miniaturen"],
                  arten)
            # zweiter Lauf: nichts mehr offen
            seite.click("#mi-start")
            seite.wait_for_function(
                "document.getElementById('mi-fortschritt').textContent"
                ".indexOf('nichts') >= 0 || document.getElementById("
                "'mi-fortschritt').textContent.indexOf('Nothing') >= 0",
                timeout=30000)
            check("zweiter Lauf: nichts mehr zu tun", True)
            # scharf
            ART.scharf_verkleinern_an = lambda: True
            try:
                time.sleep(1.2)
                fe._prewarm_auftrag_schreiben([(p, KAESTEN) for p in COVER],
                                              [])
                seite.evaluate("() => miStand()")
                seite.wait_for_function(
                    "document.getElementById('mi-stand').textContent"
                    ".indexOf('scharf') >= 0")
                laeufe = seite.evaluate("() => miFertig")
                seite.click("#mi-start")
                seite.wait_for_function("n => miFertig > n", arg=laeufe,
                                        timeout=60000)
                abw = []
                for b, h_ in KAESTEN[:2]:
                    datei_ = open(ART._thumb_cache_path(
                        ART._thumb_cache_key(p_png, b, h_)), "rb").read()
                    if zlib.decompress(datei_[8:]) != zlib.decompress(
                            soll(p_png, b, h_, True)[8:]):
                        abw.append((b, h_))
                check("Auftrag 'scharf': scharf gerechnet, unter dem "
                      "scharfen Schluessel", not abw, abw)
            finally:
                ART.scharf_verkleinern_an = _scharf_alt
            # Anhalten
            for p in COVER:
                for b, h_ in KAESTEN:
                    pfad_ = ART._thumb_cache_path(ART._thumb_cache_key(p, b, h_))
                    if os.path.exists(pfad_):
                        os.remove(pfad_)
            time.sleep(1.2)
            fe._prewarm_auftrag_schreiben([(p, KAESTEN) for p in COVER], [])
            _q = V5.mini.quelle

            def _langsam(i):
                time.sleep(1.0)
                return _q(i)
            V5.mini.quelle = _langsam
            try:
                seite.evaluate("() => miStand()")
                seite.wait_for_function(
                    "!document.getElementById('mi-start').disabled")
                seite.evaluate("() => Object.defineProperty(navigator, "
                               "'hardwareConcurrency', {get: () => 1})")
                laeufe = seite.evaluate("() => miFertig")
                seite.click("#mi-start")
                seite.click("#mi-stopp")
                seite.wait_for_function("n => miFertig > n", arg=laeufe,
                                        timeout=30000)
                da_ = sum(ART.thumb_cache_has(p, b, h_)
                          for p in COVER for b, h_ in KAESTEN)
                check("Anhalten: hoert auf (nicht alle gerechnet)",
                      da_ < 12, da_)
            finally:
                V5.mini.quelle = _q
            check("keine Skriptfehler (Seite)", not fehler, fehler)
            br.close()
        V5.stop()

    # -----------------------------------------------------------------
    print()
    print("Test 7: im Frontend")
    # -----------------------------------------------------------------
    fe2 = H.make_frontend(page=1)
    fe2.inp.read_action = lambda timeout=None: None
    fe2._mini_auftrag_setzen()
    check("next_action(): 'mini_auftrag'",
          fe2.next_action() == "mini_auftrag")
    ART._thumb_fehlt.add("/x/y.art")
    ART._thumb_cache_anzahl = 77
    ART._quell_stat["/x/quelle.png"] = ART._NICHTS
    fe2._verwaltung_geaendert("miniaturen")
    arten2 = fe2._verwaltung_uebernehmen()
    check("uebernommen: 'Miniatur fehlt' vergessen, Zaehlung neu; das "
          "Nein der Quellbilder bleibt",
          arten2 == {"miniaturen"} and not ART._thumb_fehlt
          and ART._thumb_cache_anzahl is None
          and ART._quell_stat.get("/x/quelle.png") is ART._NICHTS)
    ART._quell_stat.pop("/x/quelle.png", None)
    fq = open(H.FRONTEND_PY, encoding="utf-8").read()
    zweig = fq.split('elif act == "mini_auftrag":')[1].split("elif act")[0]
    check("Hauptschleife: Flag weg, Auftrag mit dem Code des Menuepunkts, "
          "danach erledigt gemeldet (auch bei Fehler)",
          "self._mini_auftrag = False" in zweig
          and "self.run_thumb_prewarm_all(nur_auftrag=True)" in zweig
          and "finally:" in zweig
          and "self.verwaltung.auftrag_erledigt()"
          in zweig.split("finally:")[1])
    check("Verdrahtung: auftrag_fn und die Auftragsdatei des Frontends",
          "auftrag_fn=self._mini_auftrag_setzen" in fq
          and "auftrag_datei=self.AUFTRAG_DATEI" in fq)
    check("gleiche Datei, gleiches Verfahren",
          VW.MINI_AUFTRAG == fm.Frontend.AUFTRAG_DATEI
          and VW.MINI_ALGO == ART.THUMB_ALGO_VERSION)
    fe2._mini_auftrag = True
    fe2._verwaltung_stoppen()
    check("Verwaltung aus: Anforderung verworfen", fe2._mini_auftrag is False)
    html = open(VW.HTML, encoding="utf-8").read()
    import re
    check("Seite: nichts von aussen geladen", "http://" not in html
          and "https://" not in html
          and not re.search(r"<(script|link|img|iframe)[^>]*(src|href)=",
                            html))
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
