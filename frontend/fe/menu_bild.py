# -*- coding: utf-8 -*-
"""MiSTers Hintergrundbild in Dragend-Optik (Build 362).

NUTZERWUNSCH: "gibt es irgendeine Moeglichkeit, dass wenn ich den
MiSTer starte, man nicht erst das normale OSD-Menue sieht, sondern
unser Frontend gleich gezeigt wird?" - und als Teil der Antwort: das,
was in den ersten Sekunden zu sehen ist, sieht schon nach Dragend aus.

WIE MISTER SEIN HINTERGRUNDBILD FINDET (Main_MiSTer, video.cpp,
load_bg()): zuerst /media/fat/menu.png, dann menu.jpg, und nur wenn es
keines davon gibt, ein zufaelliges Bild aus /media/fat/wallpapers/. Es
wird einmal beim Start geladen und auf den ganzen Schirm gezogen; das
OSD liegt in der Mitte darueber, MiSTers eigenes Logo oben links.
Deshalb steht unser Logo unten rechts, auf derselben fast schwarzen
Farbe, auf der es gemalt ist - ohne Kante.

DIE REGELN, und jede hat einen Grund:
  * NUR AUF AUSDRUECKLICHEN WUNSCH (Menuepunkt). Geschrieben wird in
    MiSTers Ordner, nicht in unseren.
  * EIN EIGENES BILD BLEIBT: gibt es schon eine menu.png oder menu.jpg,
    die nicht von uns ist, wird nichts geschrieben. Eine menu.png
    verdeckte sonst auch eine menu.jpg.
  * WALLPAPERS BLEIBEN LIEGEN: eine menu.png hat Vorrang vor
    /media/fat/wallpapers/, geloescht wird dort nichts - nach dem
    Ausschalten sind sie wieder da.
  * WEG KOMMT NUR UNSERES: beim Ausschalten wird menu.png nur geloescht,
    wenn sie noch Byte fuer Byte die ist, die wir geschrieben haben
    (SHA-1 im Merker). Hat der Nutzer sie inzwischen ersetzt, bleibt sie.
  * ATOMAR: ueber .tmp und os.replace() - ein Stromausfall hinterlaesst
    das alte Bild oder das neue, nie ein halbes (MiSTer zeigte sonst
    beim Start gar keines).

BUILD 372: DAS BOOTLOGO SCHON BEIM EINSCHALTEN. Nutzer: "anstatt den
Hintergrund beim Start zu sehen, koennen wir eventuell das Dragend-
Intro-Logo frueher erscheinen lassen? Oder welches gerade ausgewaehlt
ist?" Unser Bild kann erst kommen, wenn MiSTer das F9 annimmt (rund
2 s) - davor zeichnet nur MiSTer, und zwar seine menu.png. Die zweite
Art ("bootlogo") ist deshalb genau das erste volle Bild unseres Intros:
schwarz, das gewaehlte Logo in derselben Groesse an derselben Stelle,
in der Aufloesung des Frontends. Der Merker haelt fest, fuer welche
Aufloesung und welches Logo es gebaut ist ("fuer"); passt das nicht
mehr (anderes Logo, CRT/HDMI gewechselt), baut das Frontend es neu.
Bei "Zufall" und "neutral" ist die Flaeche schwarz - welches Logo kommt,
steht erst beim Start fest.

Nur Standardbibliothek; Python 3.9.
"""
import hashlib
import json
import os
import struct
import zlib

MISTER_DIR = "/media/fat"
MENU_PNG = os.path.join(MISTER_DIR, "menu.png")
MENU_JPG = os.path.join(MISTER_DIR, "menu.jpg")
WALLPAPER_DIR = os.path.join(MISTER_DIR, "wallpapers")
MERKER = "/media/fat/frontend/menu_bild.json"

# Die Groesse des Bildes. MiSTer zieht es ohnehin auf seinen Schirm -
# Full HD ist dort die haeufigste Aufloesung, und auf der Roehre wird
# verkleinert, nicht vergroessert.
BREITE, HOEHE = 1920, 1080
# Das Logo: so hoch wie dieser Anteil der Bildhoehe, mit diesem Rand.
LOGO_ANTEIL = 0.42
RAND_ANTEIL = 0.04

BILDENDUNGEN = (".png", ".jpg", ".jpeg", ".bmp")


def _sha1_datei(pfad):
    h = hashlib.sha1()
    with open(pfad, "rb") as f:
        while True:
            stueck = f.read(1 << 16)
            if not stueck:
                break
            h.update(stueck)
    return h.hexdigest()


def _merker_lesen(merker=None):
    merker = merker or MERKER
    try:
        with open(merker, "r", encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and d.get("sha1") else None


def _schreiben_atomar(pfad, daten):
    tmp = pfad + ".tmp"
    try:
        with open(tmp, "wb") as f:
            f.write(daten)
            f.flush()
            try:
                os.fsync(f.fileno())
            except OSError:
                pass
        os.replace(tmp, pfad)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


# Das Systemmenue fragt bei jedem Aufbau nach dem Zustand - gerechnet
# wird die Pruefsumme nur, wenn sich die Datei geaendert hat.
_pruef_cache = {}


def ist_unseres(png=None, merker=None):
    """Ist menu.png genau die, die wir geschrieben haben?"""
    png = png or MENU_PNG
    m = _merker_lesen(merker)
    if not m:
        return False
    try:
        st = os.stat(png)
    except OSError:
        return False
    schluessel = (png, st.st_mtime, st.st_size, m.get("sha1"))
    if schluessel in _pruef_cache:
        return _pruef_cache[schluessel]
    try:
        ja = _sha1_datei(png) == m.get("sha1")
    except OSError:
        return False
    _pruef_cache.clear()
    _pruef_cache[schluessel] = ja
    return ja


def zustand(png=None, jpg=None, merker=None):
    """"dragend" (unser Bild ist gesetzt), "bootlogo" (unser Bild mit dem
    Bootlogo, Build 372), "eigenes" (ein Bild, das nicht von uns ist)
    oder "keins" (MiSTer nimmt wallpapers/ oder sein Muster)."""
    png = png or MENU_PNG
    jpg = jpg or MENU_JPG
    if os.path.isfile(png):
        if not ist_unseres(png, merker):
            return "eigenes"
        m = _merker_lesen(merker) or {}
        return "bootlogo" if m.get("art") == "bootlogo" else "dragend"
    if os.path.isfile(jpg):
        return "eigenes"
    return "keins"


def wallpapers_anzahl(ordner=None):
    try:
        return sum(1 for n in os.listdir(ordner or WALLPAPER_DIR)
                   if n.lower().endswith(BILDENDUNGEN)
                   and not n.startswith("."))
    except OSError:
        return 0


def _png(breite, hoehe, rgb_zeilen):
    """Ein PNG (RGB, 8 Bit) aus fertigen Zeilen."""
    roh = b"".join(b"\x00" + z for z in rgb_zeilen)

    def block(art, daten):
        return (struct.pack(">I", len(daten)) + art + daten
                + struct.pack(">I", zlib.crc32(art + daten) & 0xFFFFFFFF))
    return (b"\x89PNG\r\n\x1a\n"
            + block(b"IHDR", struct.pack(">IIBBBBB", breite, hoehe,
                                         8, 2, 0, 0, 0))
            + block(b"IDAT", zlib.compress(roh, 6))
            + block(b"IEND", b""))


def bild_mitte_bauen(logo, x0, y0, breite, hoehe, farbe=(0, 0, 0)):
    """Build 372: das erste volle Bild des Intros als PNG-Bytes - eine
    Flaeche in farbe, das Logo (Breite, Hoehe, BGRA) mit seiner linken
    oberen Ecke bei (x0, y0), so wie es das Intro hinlegt (ohne
    Deckkraft: das Intro blittet es auch so). logo None: nur die
    Flaeche. Was ueber den Rand ragt, wird abgeschnitten."""
    breite = max(1, int(breite))
    hoehe = max(1, int(hoehe))
    leer = bytes(farbe) * breite
    zeilen = [leer] * hoehe
    if logo:
        lw, lh, pix = logo
        if len(pix) >= lw * lh * 4 and lw > 0 and lh > 0:
            xa = max(0, x0)
            xe = min(breite, x0 + lw)
            if xe > xa:
                links = bytes(farbe) * xa
                rechts = bytes(farbe) * (breite - xe)
                for y in range(lh):
                    zy = y0 + y
                    if zy < 0 or zy >= hoehe:
                        continue
                    a = (y * lw + (xa - x0)) * 4
                    zeile = pix[a:a + (xe - xa) * 4]
                    rgb = bytearray((xe - xa) * 3)
                    rgb[0::3] = zeile[2::4]
                    rgb[1::3] = zeile[1::4]
                    rgb[2::3] = zeile[0::4]
                    zeilen[zy] = links + bytes(rgb) + rechts
    return _png(breite, hoehe, zeilen)


def bild_bauen(logo, breite=BREITE, hoehe=HOEHE):
    """Das Hintergrundbild als PNG-Bytes.

    logo: (Breite, Hoehe, BGRA-Bytes) in der Groesse, in der es stehen
    soll (der Aufrufer verkleinert, siehe frontend.py), oder None -
    dann nur die Flaeche. Die Flaechenfarbe ist die der linken oberen
    Ecke des Logos: es ist auf fast Schwarz gemalt, und so hat es keine
    Kante."""
    farbe = (0, 0, 4)
    lw = lh = 0
    pix = None
    if logo:
        lw, lh, pix = logo
        lw = min(lw, breite)
        lh = min(lh, hoehe)
        if len(pix) >= logo[0] * logo[1] * 4 and lw > 0 and lh > 0:
            farbe = (pix[2], pix[1], pix[0])
        else:
            pix = None
    leer = bytes(farbe) * breite
    zeilen = [leer] * hoehe
    if pix is not None:
        rand = int(hoehe * RAND_ANTEIL)
        x0 = max(0, breite - rand - lw)
        y0 = max(0, hoehe - rand - lh)
        quelle_b = logo[0]
        links = bytes(farbe) * x0
        rechts = bytes(farbe) * (breite - x0 - lw)
        for y in range(lh):
            zeile = pix[y * quelle_b * 4:(y * quelle_b + lw) * 4]
            rgb = bytearray(lw * 3)
            rgb[0::3] = zeile[2::4]
            rgb[1::3] = zeile[1::4]
            rgb[2::3] = zeile[0::4]
            zeilen[y0 + y] = links + bytes(rgb) + rechts
    return _png(breite, hoehe, zeilen)


def logo_masse(lw, lh, breite=BREITE, hoehe=HOEHE):
    """Wie gross das Logo im Bild steht (Seitenverhaeltnis bleibt)."""
    zh = max(1, int(hoehe * LOGO_ANTEIL))
    if lh <= 0 or lw <= 0:
        return 0, 0
    zw = max(1, int(lw * zh / float(lh)))
    if zw > breite // 2:
        zw = breite // 2
        zh = max(1, int(lh * zw / float(lw)))
    return zw, zh


def fuer(merker=None):
    """Build 372: wofuer das Bild gebaut ist (Liste [Breite, Hoehe,
    Logo-Datei]) - oder None."""
    m = _merker_lesen(merker) or {}
    f = m.get("fuer")
    return list(f) if isinstance(f, (list, tuple)) else None


def ersetzen(png_bytes, art="bootlogo", fuer_=None, png=None, jpg=None,
             merker=None):
    """Build 372: UNSER Bild durch ein anderes von uns ersetzen (andere
    Art, anderes Logo, andere Aufloesung). Liefert "ersetzt", "eigenes"
    (menu.png ist nicht von uns - nichts getan) oder "nichts" (es ist
    keines von uns gesetzt - nichts getan; einschalten() ist der Weg
    dafuer)."""
    png = png or MENU_PNG
    merker = merker or MERKER
    z = zustand(png, jpg, merker)
    if z == "eigenes":
        return "eigenes"
    if z not in ("dragend", "bootlogo"):
        return "nichts"
    _setzen(png_bytes, png, merker, art, fuer_)
    return "ersetzt"


def _setzen(png_bytes, png, merker, art, fuer_):
    _schreiben_atomar(png, png_bytes)
    d = {"sha1": hashlib.sha1(png_bytes).hexdigest(),
         "groesse": len(png_bytes), "datei": png, "art": art}
    if fuer_ is not None:
        d["fuer"] = list(fuer_)
    try:
        _schreiben_atomar(merker, json.dumps(d).encode("utf-8"))
    except OSError:
        try:
            os.remove(png)
        except OSError:
            pass
        raise


def einschalten(png_bytes, png=None, jpg=None, merker=None,
                art="dragend", fuer_=None):
    """Unser Bild setzen. Liefert "gesetzt", "eigenes" (es gibt schon
    ein fremdes Bild - nichts getan) oder "schon" (ist schon gesetzt).
    art: "dragend" (Logo unten rechts) oder "bootlogo" (Build 372)."""
    png = png or MENU_PNG
    merker = merker or MERKER
    z = zustand(png, jpg, merker)
    if z == "eigenes":
        return "eigenes"
    if z in ("dragend", "bootlogo"):
        return "schon"
    _schreiben_atomar(png, png_bytes)
    d = {"sha1": hashlib.sha1(png_bytes).hexdigest(),
         "groesse": len(png_bytes), "datei": png, "art": art}
    if fuer_ is not None:
        d["fuer"] = list(fuer_)
    try:
        _schreiben_atomar(merker, json.dumps(d).encode("utf-8"))
    except OSError:
        # Ohne Merker wuessten wir spaeter nicht mehr, dass es unseres
        # ist, und koennten es nie wieder wegnehmen - dann lieber gar
        # nicht erst stehen lassen.
        try:
            os.remove(png)
        except OSError:
            pass
        raise
    return "gesetzt"


def ausschalten(png=None, merker=None):
    """Unser Bild wegnehmen. Liefert "entfernt", "fremd" (menu.png ist
    nicht mehr unseres - bleibt) oder "nichts"."""
    png = png or MENU_PNG
    merker = merker or MERKER
    if not os.path.isfile(png):
        try:
            os.remove(merker)
        except OSError:
            pass
        return "nichts"
    if not ist_unseres(png, merker):
        return "fremd"
    os.remove(png)
    try:
        os.remove(merker)
    except OSError:
        pass
    return "entfernt"
