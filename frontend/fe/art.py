#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Boxart-Verwaltung: eigener PNG-Decoder (fuer RA-Erfolgs-Icons),
ArtCache (Cover/Logos im eigenen .art-Format), Metadaten-Cache.
Ausgelagert aus frontend.py (Modularisierung, Git-Branch
'modular-refactor').

Pfad-Konstanten (ART_BASE/ART_HD/SYSART_BASE/META_BASE) leben
jetzt HIER als ihr eigentliches Zuhause (vorher in frontend.py, an
mehreren weit entfernten Stellen im restlichen Code verwendet) -
frontend.py importiert sie von hier zurueck, damit alle bisherigen
Verwendungsstellen unveraendert weiterlaufen.
"""
import os, re, struct, zlib, json, time, hashlib, threading, traceback
import fe.atomar as ATOMAR  # Build 423: ganz oder gar nicht
import errno
import operator
import itertools
from fe.log import LOG
from fe.translations import t, alle_fassungen
# Build 408: erst beim ersten Gebrauch geladen (fe/faul.py).
from fe.faul import Modul as _Modul
urllib = _Modul("urllib")

# Systembibliotheken fuer Bilder (Build 115). Bewusst mit Netz und
# doppeltem Boden geladen: fehlt das Modul oder laesst sich keine
# Bibliothek finden, bleibt _BILDLIB None und alles laeuft wie vorher
# ueber den Python-Dekoder weiter.
try:
    import fe.bildlib as _BILDLIB
    if not (_BILDLIB.png_verfuegbar() or _BILDLIB.verfuegbar()):
        _BILDLIB = None
except Exception:       # pragma: no cover - nur auf kaputten Installationen
    _BILDLIB = None

ART_BASE    = "/media/fat/frontend/art"
ART_HD      = "/media/fat/frontend/art_hd"
SYSART_BASE = "/media/fat/frontend/sysart"
# BUILD 314: der zweite Satz Kategoriebilder - Geraetefotos statt
# Abzeichen. Ein EIGENER ORDNER und keine Ersetzung der vorhandenen
# Dateien, aus drei Gruenden:
#   1. Er hat die Fotos ausdruecklich "fuer das neue" gewuenscht; die
#      drei klassischen Ansichten sollen bleiben, wie sie sind.
#   2. Es gibt 20 Fotos und 60 Abzeichen. Ein Satz, der nur zu einem
#      Viertel bestueckt ist, darf den vollstaendigen nicht ueberdecken
#      - er wird ihm vorangestellt, mit Rueckfall.
#   3. Eigene Dateien des Nutzers unter sysart/ blieben sonst beim
#      naechsten Update auf der Strecke.
# Erzeugt von PC-Tools/sysart_foto_convert.py, gleiches Mass wie die
# Abzeichen (320x420) und gleicher Grund (C_PANEL).
SYSART_FOTO_BASE = "/media/fat/frontend/sysart_foto"
META_BASE   = "/media/fat/frontend/meta"

# FREMDE QUELLE (Build 115): die Handbuch-/Artwork-Datenbank, die viele
# MiSTer-Nutzer ueber den Downloader installiert haben. Aufbau:
#
#   /media/fat/docs/<Core>/Artwork/<ROM-Name>.jpg
#   /media/fat/docs/<Core>/Artwork/gameinfo.tsv
#   /media/fat/docs/<Core>/Manuals/*.pdf
#
# Auf dem Geraet des Nutzers liegen dort 21.198 Cover und 147
# Systemordner, benannt wie die MiSTer-Cores - also genau wie die
# Ordnernamen, die unsere eigene Systemliste ohnehin schon fuehrt.
# Gefunden wurde das erst, nachdem die Suche nach Ordnern namens
# "*artwork*" und nach gamelist.xml zweimal ins Leere lief: der
# Elternordner heisst "docs", dort wurden Handbuecher vermutet.
#
# WIR SCHREIBEN DORT NIE HIN. Reiner Lesepfad, und nur als Rueckfall -
# eigenes Artwork hat immer Vorrang.
DOCS_BASE   = "/media/fat/docs"
DOCS_INFO   = "gameinfo.tsv"

# NEUES FEATURE (Build 139, Nutzerfund): neben gameinfo.tsv liegt in
# denselben Ordnern eine BESCHREIBUNG je Spiel - und zwar in sechs
# Sprachen, eine Datei je Sprache:
#
#   synopsis_de.tsv  synopsis_en.tsv  synopsis_es.tsv
#   synopsis_fr.tsv  synopsis_it.tsv  synopsis_pt.tsv
#
# Aufbau wie gameinfo.tsv: "#key<TAB>synopsis", ein Spiel je Zeile.
#
# NACHGEMESSEN an der SNES-Datei des Nutzers: 1785 von 1802
# Schluesseln haben eine Beschreibung (99%), das Einlesen einer
# Systemdatei dauert 4 ms, sie belegt danach 1,3 MB, und ein Text ist
# im Mittel 640 Zeichen lang.
#
# Das Frontend fuehrt nur Deutsch und Englisch (siehe
# fe/translations.py) - die uebrigen vier Dateien werden bewusst nicht
# gelesen. Wer Deutsch eingestellt hat und fuer ein Spiel keinen
# deutschen Text findet, bekommt den englischen; umgekehrt nicht, das
# waere in einer englischen Oberflaeche ein deutscher Absatz.
DOCS_SYNOPSIS = "synopsis_%s.tsv"
DOCS_SPRACHEN = ("de", "en")
# Wie viele Systemdateien gleichzeitig im Speicher bleiben duerfen.
# Anders als gameinfo.tsv (168 kB) ist eine Synopsis-Datei 1,3 MB
# gross - wer durch zwanzig Systeme blaettert, haette sonst 26 MB
# Text im Speicher, den niemand mehr anschaut. Zwei reichen: das
# aktuelle System und das, aus dem man gerade gekommen ist.
DOCS_SYNOPSIS_MAX = 2

# Weitere Orte, an denen Artpacks landen (Build 120). Nicht jedes Paket
# legt sich unter "docs" ab - manche bringen einen eigenen
# Artwork-Ordner mit. Die Spiele-Wurzeln kommen zusaetzlich dazu, siehe
# fremd_wurzeln().
FREMD_ZUSATZ_WURZELN = (
    "/media/fat/Artwork",
    "/media/fat/artwork",
    "/media/fat/boxart",
    "/media/fat/Boxart",
)

# Unterordner, in denen ein Paket seine Bilder ablegt - "" steht fuer
# "direkt im Systemordner", das kommt ebenfalls vor. Reihenfolge =
# Suchreihenfolge.
#
# Die Named_*-Namen stammen aus der libretro-/EmulationStation-Welt und
# sind bei Artpacks die verbreitetste Schreibweise. Bewusst NUR
# Boxarts: Named_Snaps und Named_Titles sind Bildschirmfotos, und ein
# Bildschirmfoto an der Stelle einer Verpackung waere eine unangenehme
# Ueberraschung. Wer sie will, legt sie in einen der obigen Ordner.
#
# DIESER SATZ GILT WEITER (Build 294), und er ist der Grund fuer den
# ganzen Aufbau darunter: ein Bildschirmfoto landet NIEMALS an der
# Stelle einer Verpackung. Es kommt nur dann, wenn der Nutzer es mit
# R2 ausdruecklich anfordert - siehe DOCS_BILDARTEN.
DOCS_UNTERORDNER = ("Artwork", "Named_Boxarts", "Boxarts", "boxart",
                    "Covers", "covers", "")

# ======================================================================
# DIE DREI BILDARTEN (Build 294)
# ======================================================================
#
# NUTZERWUNSCH: "mister update_all stellt ja in denn settings unter
# punkt 6 extra content, dann punkt 3. game artwork dbs dort die
# jeweiligen boxarts, screenshots, title screens zur verfuegung wenn
# man diese runterlaedt. hast du eine gute idee zusaetzlich zu denn
# boxarts die wir eh schon verwenden die anderen beiden noch mit ins
# frontend in denn ansichten mit einzubinden?"
#
# DIE ORDNERNAMEN SIND GEMESSEN, NICHT GERATEN. Ich hatte nach der
# libretro-Konvention "Named_Snaps" und "Named_Titles" vermutet und
# deshalb vor dem Bauen um ein ls gebeten. Auf seinem Geraet steht:
#
#     /media/fat/docs/SNES/    -> Artwork  Manuals  README.md
#                                 Screenshots  Titles
#     /media/fat/docs/Genesis/ -> Artwork  Screenshots  Titles
#
# Also "Screenshots" und "Titles". Die Struktur war wie erwartet
# (Geschwister neben "Artwork", das wir schon kennen), die Namen waren
# es nicht - auf Verdacht gebaut haette gar nichts gefunden. Die
# Named_*-Namen bleiben trotzdem in den Listen: sie kosten einen
# fehlschlagenden Systemaufruf und helfen jedem, der seine Bilder aus
# der libretro-Welt mitgebracht hat.
#
# WAS HIER NICHT PASSIERT: die Rangfolge der Cover-Suche wird NICHT
# angefasst. Eigenes Artwork gewinnt weiter, dann die gamelist, dann
# die fremde Datenbank (siehe _art_path_in()). Die zweite und dritte
# Bildart kommen AUSSCHLIESSLICH aus der fremden Datenbank - dort
# liegen sie, und nur dort. Damit kann diese Aenderung an der
# bestehenden Suche nichts kaputt machen: wer R2 nie drueckt, merkt
# ueberhaupt nichts.
DOCS_BILDARTEN = ("boxart", "snap", "titel")

# Je Bildart die Unterordner, in denen sie liegen kann - dieselbe
# Bedeutung wie DOCS_UNTERORDNER, nur getrennt. Die Reihenfolge ist
# die Suchreihenfolge, und der erste Fund gewinnt.
#
# Fuer "boxart" steht hier bewusst DIESELBE Liste wie oben und nicht
# eine Kopie: zwei Listen, die dasselbe bedeuten, gehen irgendwann
# auseinander, und dann sucht der Zeichenweg woanders als der
# Vorauslader.
DOCS_UNTERORDNER_JE_ART = {
    "boxart": DOCS_UNTERORDNER,
    "snap":   ("Screenshots", "Named_Snaps", "Snaps", "snaps",
               "screenshots", "snap"),
    "titel":  ("Titles", "Named_Titles", "titles", "Titelbilder",
               "title"),
}

# Wie die Arten im Bild benannt werden. Steht hier und nicht in
# frontend.py, damit Fundstelle und Beschriftung nicht auseinander
# laufen koennen.
DOCS_BILDART_NAME = {
    "boxart": "Cover",
    "snap":   "Bildschirmfoto",
    "titel":  "Titelbild",
}

# Obergrenze fuer fremde Bilder: ein Cover ist ein Cover, kein
# Buchseiten-Scan. Siehe ArtCache.get().
FREMD_MAX_KANTE = 1200

# PNG-DECODER (Nutzerwunsch: RA-Erfolgs-Icons direkt im Frontend zeigen,
# nicht nur im Browser-Overlay, das PNGs von selbst versteht). Reines
# Standard-Python (zlib fuer die eigentliche Kompression - das macht der
# schwierige Teil bereits selbst), die PNG-eigene ZEILENFILTERUNG muss
# aber von Hand rekonstruiert werden - das ist der eigentliche Aufwand
# an einem PNG-Decoder.
#
# BEWUSST EINGESCHRAENKT (lieber None als ein falsches/kaputtes Bild):
# nur 8-Bit Farbtiefe, nicht interlaced, Farbtypen 0/2/3/4/6 - deckt
# praktisch jedes uebliche kleine Web-/Icon-Bild ab (fuer RA-Badges
# also die ueberwiegende Mehrheit der Faelle), NICHT aber 16-Bit-Tiefe,
# Adam7-Interlacing oder 1/2/4-Bit-Farbtiefen. Chunk-CRCs werden NICHT
# geprueft (vertrauenswuerdige Quelle: RAs eigenes CDN, keine
# Nutzereingabe) - das spart Aufwand, ohne die eigentliche Bild-
# Rekonstruktion zu beeintraechtigen.
def _paeth_predictor(a, b, c):
    """PNG-Paeth-Praediktor (siehe PNG-Spezifikation) - waehlt von den
    drei Nachbarn (links/oben/oben-links) den, der dem linearen
    Schaetzwert am naechsten liegt."""
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c

def _png_unfilter(raw, width, height, bpp):
    """Entfernt die PNG-Zeilenfilterung - jede Zeile im entpackten
    IDAT-Strom beginnt mit einem Filtertyp-Byte (0-4), gefolgt von den
    GEFILTERTEN (nicht den echten) Pixel-Bytes dieser Zeile. Liefert
    die rekonstruierten Rohpixel OHNE die Filter-Byte-Praefixe, oder
    None bei einem unbekannten Filtertyp oder zu kurzen Daten.
    bpp: Bytes pro Pixel (fuer den Filter-Rueckbezug - z.B. 4 bei
    RGBA/8-Bit, 1 bei Graustufen/8-Bit)."""
    stride = width * bpp
    row_len = stride + 1
    if len(raw) < row_len * height:
        return None
    out = bytearray(stride * height)
    prev_row = bytearray(stride)
    for y in range(height):
        off = y * row_len
        ftype = raw[off]
        line = raw[off + 1:off + 1 + stride]
        cur = bytearray(stride)
        if ftype == 0:      # None - unveraendert
            cur[:] = line
        elif ftype == 1:    # Sub - relativ zum Pixel LINKS
            for i in range(stride):
                a = cur[i - bpp] if i >= bpp else 0
                cur[i] = (line[i] + a) & 0xff
        elif ftype == 2:    # Up - relativ zum Pixel DARUEBER
            for i in range(stride):
                cur[i] = (line[i] + prev_row[i]) & 0xff
        elif ftype == 3:    # Average - Mittelwert aus links+oben
            for i in range(stride):
                a = cur[i - bpp] if i >= bpp else 0
                cur[i] = (line[i] + ((a + prev_row[i]) // 2)) & 0xff
        elif ftype == 4:    # Paeth - siehe _paeth_predictor()
            for i in range(stride):
                a = cur[i - bpp] if i >= bpp else 0
                c = prev_row[i - bpp] if i >= bpp else 0
                cur[i] = (line[i] + _paeth_predictor(a, prev_row[i], c)) & 0xff
        else:
            return None   # unbekannter Filtertyp - lieber abbrechen als raten
        out[y * stride:(y + 1) * stride] = cur
        prev_row = cur
    return bytes(out)

def decode_png(data):
    """Dekodiert eine PNG-Bilddatei (Bytes) zu (breite, hoehe,
    rgba_bytes). Liefert None bei JEDEM nicht unterstuetzten oder
    fehlerhaften Fall - NIE eine Ausnahme nach aussen.

    GEAENDERT (Build 115): zuerst wird libpng ueber fe/bildlib.py
    versucht. Auf dem MiSTer liegt die Bibliothek da, nur eben weder
    als Python-Modul noch als Kommandozeilenwerkzeug - deshalb ist sie
    jahrelang uebersehen worden. Der Unterschied ist kein Feinschliff:
    gemessen 2,6 ms gegen 140 ms fuer dasselbe Bild, auf dem Geraet
    also grob 30 ms statt 200-500 ms.

    Die Fassung darunter bleibt vollstaendig erhalten und uebernimmt,
    wenn die Bibliothek fehlt. Damit kann diese Aenderung nichts
    verschlechtern: entweder es wird schneller, oder es bleibt genau
    wie es war. Dass beide Wege dasselbe Bild liefern, ist ueber alle
    Farbtypen bitgenau nachgewiesen (tools/test_bildlib.py)."""
    if _BILDLIB is not None:
        fertig = _BILDLIB.decode_png_lib(data)
        if fertig is not None:
            return fertig
        # Kein stiller Verzicht: libpng kann an einem Bild scheitern,
        # das unsere Fassung noch schafft (und umgekehrt). Wer hier
        # ankommt, hat nichts verloren ausser ein paar Mikrosekunden.
    return _decode_png_python(data)


def _decode_png_python(data):
    """Der urspruengliche, reine Python-Dekoder (siehe decode_png()).

    BEWUSST EINGESCHRAENKT (lieber None als ein falsches Bild): nur
    8-Bit Farbtiefe, nicht interlaced, Farbtypen 0/2/3/4/6."""
    try:
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            return None
        pos = 8
        width = height = bitdepth = colortype = None
        palette = None
        trns = None
        idat_parts = []
        n = len(data)
        while pos + 8 <= n:
            length = struct.unpack(">I", data[pos:pos + 4])[0]
            ctype = data[pos + 4:pos + 8]
            cstart = pos + 8
            cdata = data[cstart:cstart + length]
            pos = cstart + length + 4   # +4 = CRC, bewusst nicht geprueft
            if ctype == b"IHDR":
                if len(cdata) != 13:
                    return None
                (width, height, bitdepth, colortype,
                 comp, filt, interlace) = struct.unpack(">IIBBBBB", cdata)
                if comp != 0 or filt != 0 or interlace != 0:
                    return None   # Interlacing/exotische Kompression: nicht unterstuetzt
                if bitdepth != 8:
                    return None   # nur 8-Bit-Tiefe unterstuetzt
                if width <= 0 or height <= 0 or width * height > 4_000_000:
                    return None   # Groessen-Notbremse gegen kaputte/boesartige Header
            elif ctype == b"PLTE":
                palette = cdata
            elif ctype == b"tRNS":
                trns = cdata
            elif ctype == b"IDAT":
                idat_parts.append(cdata)
            elif ctype == b"IEND":
                break
        if width is None or not idat_parts:
            return None
        if colortype not in (0, 2, 3, 4, 6):
            return None

        channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[colortype]
        raw = zlib.decompress(b"".join(idat_parts))
        pixels = _png_unfilter(raw, width, height, channels)
        if pixels is None:
            return None

        # Zu BGRA vereinheitlichen, unabhaengig vom Quell-Farbtyp - so
        # muss der Rest des Frontends (blit() usw.) nur EIN Format
        # kennen, egal welcher PNG-Farbtyp reinkam.
        #
        # BUGFIX (Build 126, Nutzer-Rueckmeldung: "die Farben von den
        # Boxarts passen nicht"): hier stand RGBA. Der Bildspeicher des
        # MiSTer ist aber BGRA - dieselbe Farbe, die fb.rect((255,0,0))
        # als (0,0,255,a) ablegt, und dasselbe, was der .art-Dekoder
        # liefert. Rot und Blau waren auf jedem PNG vertauscht.
        #
        # PNG legt seine Bytes als R,G,B ab. Umgedreht wird deshalb
        # HIER, an der einen Stelle, an der aus Quellbytes unsere
        # Bildpunkte werden - nicht spaeter mit einem zweiten Durchlauf
        # ueber Millionen Bytes.
        n_px = width * height
        out = bytearray(n_px * 4)
        if colortype == 6:      # RGBA -> BGRA
            out[:] = pixels
            out[0::4] = pixels[2::4]
            out[2::4] = pixels[0::4]
        elif colortype == 2:    # RGB -> BGRA (Alpha immer deckend)
            for i in range(n_px):
                r, g, b = pixels[i * 3], pixels[i * 3 + 1], pixels[i * 3 + 2]
                out[i * 4] = b
                out[i * 4 + 1] = g
                out[i * 4 + 2] = r
                out[i * 4 + 3] = 255
        elif colortype == 0:    # Graustufen - Reihenfolge egal
            for i in range(n_px):
                g = pixels[i]
                out[i * 4] = out[i * 4 + 1] = out[i * 4 + 2] = g
                out[i * 4 + 3] = 255
        elif colortype == 4:    # Graustufen+Alpha - Reihenfolge egal
            for i in range(n_px):
                g = pixels[i * 2]
                out[i * 4] = out[i * 4 + 1] = out[i * 4 + 2] = g
                out[i * 4 + 3] = pixels[i * 2 + 1]
        elif colortype == 3:    # Palette -> BGRA
            if not palette:
                return None
            for i in range(n_px):
                idx = pixels[i]
                p = idx * 3
                if p + 3 > len(palette):
                    return None
                out[i * 4] = palette[p + 2]
                out[i * 4 + 1] = palette[p + 1]
                out[i * 4 + 2] = palette[p]
                out[i * 4 + 3] = (trns[idx] if trns and idx < len(trns) else 255)
        return (width, height, bytes(out))
    except (struct.error, zlib.error, IndexError, ValueError):
        return None

# ----------------------------------------------------------------------------
# RA-ERFOLGS-ICONS (Badges) FUERS FRONTEND SELBST - baut auf decode_png()
# auf (siehe oben). Gleiches Grundprinzip wie ArtCache: dauerhaft als
# rohe PNG-Bytes lokal zwischengespeichert (Icons aendern sich nie mehr,
# sobald ein Erfolg veroeffentlicht ist), zusaetzlich die BEREITS
# DEKODIERTEN Bilder im Speicher gehalten (begrenzt, wie bei ArtCache).
# ----------------------------------------------------------------------------
BADGE_DIR = "/media/fat/frontend/ra_badges"
RA_BADGE_URL = "https://media.retroachievements.org/Badge/%s.png"

class BadgeCache:
    LIMIT = 60   # gleicher Gedanke wie ArtCache - Icons sind winzig,
                # koennte durchaus hoeher, aber kein Grund zur Eile

    def __init__(self):
        self.cache = {}   # badge_name -> (w, h, rgba) oder None
        self.order = []

    def get(self, badge_name):
        """Liefert (breite, hoehe, rgba) fuer ein RA-Badge, oder None,
        wenn der Name unbrauchbar ist oder das Icon nicht geladen/
        dekodiert werden konnte. Laedt/dekodiert bei Bedarf, danach
        aus dem Speicher-Cache."""
        if not badge_name or not re.match(r"^[A-Za-z0-9_-]+$", badge_name):
            return None   # kein Pfad-Trick moeglich, siehe _load_bytes()
        if badge_name in self.cache:
            return self.cache[badge_name]
        data = self._load_bytes(badge_name)
        result = decode_png(data) if data else None
        self.cache[badge_name] = result
        self.order.append(badge_name)
        if len(self.order) > self.LIMIT:
            old = self.order.pop(0)
            self.cache.pop(old, None)
        return result

    def _load_bytes(self, badge_name):
        """Rohe PNG-Bytes eines Badges - aus dem lokalen Dauer-Cache,
        falls vorhanden, sonst live von RA heruntergeladen und
        gespeichert. NIE eine Ausnahme nach aussen."""
        try:
            os.makedirs(BADGE_DIR, exist_ok=True)
        except OSError:
            pass
        path = os.path.join(BADGE_DIR, badge_name + ".png")
        try:
            with open(path, "rb") as f:
                return f.read()
        except OSError:
            pass
        try:
            req = urllib.request.Request(
                RA_BADGE_URL % badge_name,
                headers={"User-Agent": "MiSTerFrontend/1.0"})
            with urllib.request.urlopen(req, timeout=5.0) as resp:
                if resp.status != 200:
                    return None
                data = resp.read()
        except (urllib.error.URLError, OSError, TimeoutError):
            return None
        try:
            # Build 423: ueber .tmp - kein halbes Bild im Zwischenspeicher
            with ATOMAR.datei(path, "wb", sync=False) as f:
                f.write(data)
        except OSError:
            pass
        return data

BADGES = BadgeCache()

# ----------------------------------------------------------------------------
# ARTWORK (.art) UND METADATEN
# .art-Format: b"ART1" + uint16 Breite + uint16 Hoehe + zlib(BGRA-Rohpixel)
# Die Dateien werden am PC mit art_convert.py erzeugt - der MiSTer
# muss nur noch entpacken (zlib ist Standardbibliothek) und blitten.
# ----------------------------------------------------------------------------

# ----------------------------------------------------------------------------
# MINIATUREN-CACHE AUF DER SD-KARTE (Nutzerwunsch: "beim Scrollen wird
# staendig dekodiert/skaliert, das kostet auf schwacher Hardware Zeit -
# koennte man fertige Miniaturen speichern?")
#
# Prinzip: Original -> dekodieren -> skalieren -> fertige Miniatur EINMAL
# auf der SD-Karte ablegen. Beim naechsten Mal (auch nach einem Neustart,
# der RAM-Cache ist dann ja leer) wird nur noch die kleine, fertige
# Miniatur eingelesen statt erneut zu dekodieren+skalieren.
#
# WICHTIGE QUALITAETS-REGEL (Nutzer-Rueckfrage: "darf die Bildqualitaet
# nicht leiden"): eine gespeicherte Miniatur wird NIEMALS erneut skaliert,
# um sie an eine ANDERE Zielgroesse anzupassen (das wuerde sichtbar
# schlechter aussehen als eine frische Skalierung vom Original). Bei
# einem Cache-Fehltreffer (andere Zielgroesse als gespeichert, z.B. weil
# ein anderer Titeltext mehr/weniger Zeilen braucht) wird IMMER frisch
# vom Original aus skaliert - der Festplatten-Cache liefert dann einfach
# keinen Treffer, kein Qualitaetsverlust, nur kein Geschwindigkeitsvorteil
# in diesem einen Fall.
#
# Format: dieselbe simple ART1-Kopfstruktur wie normale .art-Dateien -
# kein neues Format noetig, derselbe Lesecode funktioniert fuer beides.
# GEAENDERT (Build 85, Nutzerwunsch: "bitte fuer jeden Modus, also CRT
# und HDMI, einen eigenen Cache anlegen - quasi einmal SD-Variante fuer
# CRT-Modus und einmal HD-Variante fuer HDMI-Modus").
#
# Ab jetzt drei Ebenen statt einer:
#
#   thumb_cache/hd/a7/a7f3....art      HDMI-Miniaturen
#   thumb_cache/sd/1c/1c90....art      CRT-Miniaturen
#
# WARUM getrennt nach Modus: die Kastengroessen der beiden Modi haben
# nichts miteinander zu tun, und wer nur einen davon benutzt, schleppt
# den anderen als toten Ballast mit. Getrennt laesst sich der ungenutzte
# Teil in einem Rutsch loeschen, und eine lange HDMI-Sitzung kann die
# CRT-Eintraege nicht mehr nach und nach verdraengen.
#
# WARUM die zusaetzliche Zwischenebene aus zwei Zeichen des Schluessels:
# /media/fat ist ueblicherweise exFAT, und dort ist das Nachschlagen in
# einem Verzeichnis LINEAR - jedes Oeffnen einer Datei laeuft die
# Verzeichniseintraege durch. Mit der auf Nutzerwunsch angehobenen
# Obergrenze von 40000 waere ein einzelner flacher Ordner doppelt so
# teuer wie der bisherige. 256 Unterordner machen daraus rund 156
# Eintraege je Ordner - der Punkt faellt damit ganz weg.
#
# EHRLICH BENANNT: die Umstellung entwertet den bestehenden
# Zwischenspeicher nicht (die Schluessel bleiben gleich), aber die alten
# Dateien liegen am falschen Ort und werden nicht mehr gefunden. Sie
# werden beim ersten Start nach dem Update im Hintergrund aufgeraeumt -
# siehe alten_flachen_cache_aufraeumen().
THUMB_CACHE_BASE = "/media/fat/frontend/thumb_cache"
THUMB_CACHE_DIR = os.path.join(THUMB_CACHE_BASE, "hd")

# Mit welcher Stufe eine Miniatur gepackt wird. Die Begruendung fuer
# die 1 steht unten bei _thumb_cache_put() - hier steht nur die ZAHL,
# und zwar aus einem Grund, der Build 178 gekostet hat:
#
# Der Bench-Modus hat das Schreiben einer Miniatur nachgebaut und
# dabei Stufe 6 genommen, weil das der Vorgabewert von zlib ist. Die
# gemeldeten 1176 ms waren dadurch rund doppelt so hoch wie das, was
# das Frontend wirklich zahlt - eine Zahl, die nach Produktionskosten
# aussah und keine war. Genau die Sorte Fehler, die eine Optimierung
# an der falschen Stelle ausloest.
#
# Deshalb steht die Stufe ab jetzt an EINER Stelle, und wer sie
# nachmisst, nimmt dieselbe.
THUMB_PACKSTUFE = 1

# ---------------------------------------------------------------------
# MINIATUREN ALS JPEG (Build 201)
#
# DER ANLASS, aus einem DRAGEND_PROFILE-Lauf des Nutzers auf dem Geraet.
# Das Oeffnen eines Ordners kostete 241 ms, und die Aufschluesselung war
# eindeutig:
#
#   _draw_page_items_impl        241 ms
#     draw_art_panel             197 ms
#       get_scaled               136 ms
#         _thumb_cache_get       132 ms
#           3x read()             66 ms   <- von der Karte lesen
#           zlib.decompress       64 ms   <- auspacken
#
# Das ganze Oeffnen war das Cover. Und im Kommentar bei
# _thumb_cache_get() stand die Annahme, die das jahrelang gedeckt hat:
# eine Cache-Datei zu lesen koste gemessen 5.9 ms. Das WAR richtig - bei
# der damaligen Kastengroesse. Auf 1080p sind daraus 132 ms geworden,
# zweiundzwanzigmal so viel. Die Messung war korrekt und ist mit der
# gewachsenen Cover-Groesse stillschweigend falsch geworden.
#
# WARUM NICHT EINFACH ALLES AUF JPEG. Nachgemessen an echtem Material
# aus diesem Repo (320x420, also die HDMI-Kastengroesse) statt geraten:
#
#   Bild                       roh      zlib Stufe 1      JPEG Guete 97
#   echtes Abzeichen 3DO.art   525 KB   111 KB / 2.06 ms   38 KB / 1.3 ms
#   glattes, gemaltes Cover    525 KB    42 KB / 1.03 ms   12 KB / 1.0 ms
#   Rauschen (Grenzfall)       525 KB   363 KB / 3.10 ms  253 KB / 3.3 ms
#
# Die dritte Zeile ist der Grund fuer eine Schwelle: bei einem Bild, das
# sich NICHT packen laesst, ist JPEG beim Auspacken sogar langsamer und
# spart nur ein Drittel der Datei. Und ein wirklich flaechiges Bild ist
# gepackt so klein, dass dort ueberhaupt nichts zu holen ist.
#
# NEBENBEI KORRIGIERT: der alte Kommentar unten bei _thumb_cache_put()
# fuehrt "flaechig (wie ein Logo)" mit 2.5 KB. Das mag fuer ein echtes
# Logo stimmen - unsere Kategorie-Abzeichen sind mit 111 KB aber keine
# flaechigen Logos, sondern ausgearbeitete Marken mit Schrift. Wer sich
# auf die alte Zahl verlaesst, schaetzt sie um Faktor vierzig zu klein
# ein.
#
# Entschieden wird deshalb nach GROESSE, nicht nach Vermutung: gepackt
# wird beim Schreiben ohnehin, und nur wenn dabei mehr als
# THUMB_JPEG_AB_BYTES herauskommen, lohnt JPEG.
#
# Beide Formate stehen in DERSELBEN Datei, der Kopf entscheidet - wie
# schon bei der Marke ORIGINAL_PASST. Alte Dateien bleiben also gueltig,
# es muss nichts neu aufgebaut werden, und die 97.000 Eintraege des
# Nutzers behalten ihren Wert. Wer als ART1 gelesen wird und gross genug
# ist, wird NEBENHER als JPG nachgezogen (siehe
# _thumb_als_jpg_nachziehen) - jeder Eintrag zahlt die alten Kosten
# genau einmal.
_KOPF_ART = b"ART1"
_KOPF_JPG = b"JPG1"

# Guete 97 bei TJSAMP_444, also OHNE Farbunterabtastung (siehe
# fe/bildlib.py). Die 97 sind NACHGEMESSEN, nicht gewaehlt - an den
# echten Abzeichen dieses Repos, weil die das Schwerste sind, was hier
# durch JPEG geht: grosse Flaechen mit harten Kanten und Schrift, wo
# Ringing am ehesten auffaellt.
#
#   Bild                  Guete 92                     Guete 97
#   3DO.art               24 KB, Fehler 0.63 / max 31  38 KB, 0.37 / 12
#   ARCADE.art            21 KB, Fehler 0.56 / max 24  34 KB, 0.32 / 13
#   SNES_ALTTP_TRACKER    26 KB, Fehler 0.66 / max 25  41 KB, 0.37 / 12
#
# (mittlerer und groesster Fehler je Farbkanal, von 255)
#
# Bei 92 stehen an harten Kanten einzelne Bildpunkte um bis zu 31 von
# 255 daneben - ein schwacher Ring, den man bei einem Abzeichen in
# Artbox-Groesse finden KANN, wenn man danach sucht. Bei 97 ist der
# groesste Fehler 12 und der mittlere 0.37; das ist unterhalb von allem,
# was ein Bildschirm zeigt. Der Preis sind 14 KB je Bild - die Datei
# bleibt damit immer noch dreimal kleiner als die gepackte Fassung.
# Lieber die drei statt zehn Prozent Ersparnis als ein Abzeichen, bei
# dem der Nutzer zu Recht fragt, warum es jetzt schlechter aussieht.
THUMB_JPEG_GUETE = 97

# Ab welcher gepackten Groesse JPEG genommen wird. 64 KB liegt bequem
# zwischen den beiden gemessenen Faellen (2.5 KB flaechig, 373 KB Foto)
# und trennt sie damit ohne Grenzfaelle.
THUMB_JPEG_AB_BYTES = 64 * 1024

# Ab welcher KASTENGROESSE (roh, in Byte) eine Miniatur waehrend der
# Navigation nicht mehr im Zeichenweg gelesen wird (Build 320, siehe
# _get_scaled_impl). Ein Megabyte: das Cover der Listenansicht liegt
# mit 2,7 MB (1080p) bzw. 1,2 MB (720p) darueber, alles andere
# darunter - die Kachel des Rasters hat 0,17 MB, das grosse Bild der
# Galerie 0,62 MB, das Abzeichen der Hauptseite 0,96 MB. Gemessen
# kostet das Megabyte rund 55 ms (Abschnitt C: 99 ms fuer 1,7 MB),
# also mehr als drei Bilder.
GROSSE_MINIATUR_BYTES = 1024 * 1024
# Und ab welcher DATEIGROESSE die Datei auf der Karte als echte
# Miniatur gilt. Die Marke "das Original passt" hat acht Byte.
GROSSE_MINIATUR_DATEI_MIN = 8


def _jpeg_moeglich():
    """Kann dieses Geraet JPEG schreiben? Verzoegert geholt, weil
    fe/bildlib.py die Bibliothek erst beim ersten Zugriff sucht."""
    try:
        from fe import bildlib as _bl
        return _bl.schreiben_verfuegbar()
    except Exception:                                    # noqa: BLE001
        return False


def _jpeg_packen(tw, th, pix):
    """BGRA-Bildpunkte zu JPEG-Bytes, None wenn es nicht geht."""
    try:
        from fe import bildlib as _bl
        return _bl.encode_jpeg(tw, th, pix, THUMB_JPEG_GUETE)
    except Exception:                                    # noqa: BLE001
        return None


def _jpeg_auspacken(daten):
    """JPEG-Bytes zu (breite, hoehe, bgra), None bei jedem Fehler."""
    try:
        from fe import bildlib as _bl
        return _bl.decode_jpeg(daten)
    except Exception:                                    # noqa: BLE001
        return None


# Welche Cache-Dateien in dieser Sitzung schon zum Nachziehen angemeldet
# wurden. Gedeckelt, damit die Menge bei einem Riesenbestand nicht
# selbst zum Speicherposten wird - und noetig, weil ein Nachziehen, das
# fehlschlaegt (kein libjpeg, Karte voll), sonst bei JEDEM Lesen erneut
# versucht wuerde.
_jpg_nachgezogen = set()
_JPG_NACHZIEHEN_MAX = 20000


# Wann zuletzt eine Miniatur nachgezogen wurde, und wie dicht das
# ueberhaupt passieren darf. Siehe die Begruendung in
# _thumb_als_jpg_nachziehen() - das ist die Lehre aus Build 203.
_jpg_letzte = [0.0]
JPG_NACHZIEHEN_TAKT = 2.0


def _thumb_als_jpg_nachziehen(path, w, h, tw, th, pix, gepackt_bytes):
    """Eine alte ART1-Miniatur nebenher als JPG neu schreiben.

    NICHT hier im Zeichenweg packen und schreiben - genau das war der
    Fehler, den _thumb_cache_put_async() schon einmal beheben musste
    ("_thumb_cache_put: 380ms" mitten in einem Zeichenvorgang). Das
    Umschreiben geht an denselben Weg: der Aufrufer hat sein Bild schon,
    die Datei ist reine Vorsorge fuer das naechste Mal.

    ZWEI BREMSEN, UND SIE SIND TEUER BEZAHLT (Build 203).

    Build 201 hat hier ohne Bremse nachgezogen, und die Zahlen des
    Nutzers danach waren schlechter als vorher:

        vorher   down/S1  69x Mittel  72 ms (max  192)
        danach   down/S1   7x Mittel 492 ms (max  750)
                 right/S1 59x Mittel 265 ms (max 1831)

    Die Ursache steht im Docstring von _thumb_cache_put_async(), und ich
    hatte sie gelesen: der startet einen eigenen Thread PRO AUFRUF, und
    das ist ausdruecklich nur deshalb in Ordnung, weil es "nur beim
    Wegschreiben einer frisch berechneten Miniatur passiert (nicht bei
    jedem Scrollschritt)". Genau diese Annahme habe ich gebrochen - beim
    Scrollen wurde je Schritt ein Thread gestartet, der packte, JPEG
    kodierte und dabei _thumb_cache_evict_if_needed() mitzog, also einen
    Verzeichnisdurchlauf. Auf zwei schwachen Kernen konkurriert das
    direkt mit dem Zeichnen und um dieselbe SD-Karte.

    Deshalb jetzt:

      1. NICHT WAEHREND DER NAVIGATION. Der Aufrufer sagt es (siehe
         nachziehen_erlaubt in _thumb_cache_get): waehrend aktiv
         geblaettert wird, steht _defer_uncached, und dann wird nichts
         umgeschrieben. Umgezogen wird im Stillstand, wo ohnehin Luft
         ist.
      2. HOECHSTENS EINE JE JPG_NACHZIEHEN_TAKT. Selbst im Leerlauf soll
         daraus kein Sturm werden; bei 97.000 Eintraegen ist die
         Umstellung ohnehin eine Sache von Wochen der normalen Nutzung,
         und genau so soll sie sich anfuehlen: gar nicht."""
    if gepackt_bytes < THUMB_JPEG_AB_BYTES:
        return                # flaechig und winzig - dort holt JPG nichts
    jetzt = time.monotonic()
    if jetzt - _jpg_letzte[0] < JPG_NACHZIEHEN_TAKT:
        return
    if not _jpeg_moeglich():
        return
    schluessel = (path, w, h)
    if schluessel in _jpg_nachgezogen:
        return
    if len(_jpg_nachgezogen) >= _JPG_NACHZIEHEN_MAX:
        return
    _jpg_nachgezogen.add(schluessel)
    _jpg_letzte[0] = jetzt
    try:
        _thumb_cache_put_async(path, w, h, tw, th, pix)
    except Exception:                                    # noqa: BLE001
        pass                  # Vorsorge darf den Betrieb nie stoeren


def thumb_cache_modus_setzen(hd):
    """Legt fest, ob der HD- oder der SD-Zwischenspeicher benutzt wird.

    Aufgerufen vom Frontend beim Start (und nach einem Aufloesungs-
    wechsel) anhand derselben Bedingung, nach der auch die Cover-Quelle
    gewaehlt wird: ART_HD ab 720 Bildzeilen, sonst ART_BASE."""
    global THUMB_CACHE_DIR, _thumb_cache_anzahl, _thumb_cache_seit_zaehlung
    neu_dir = os.path.join(THUMB_CACHE_BASE, "hd" if hd else "sd")
    if neu_dir == THUMB_CACHE_DIR:
        return THUMB_CACHE_DIR
    THUMB_CACHE_DIR = neu_dir
    # Der mitgefuehrte Zaehler gilt fuer den ALTEN Ordner - verwerfen,
    # sonst wuerde im neuen sofort falsch verdraengt.
    _thumb_cache_anzahl = None
    _thumb_cache_seit_zaehlung = 0
    LOG("THUMB_CACHE: Modus %s -> %s" % ("HD" if hd else "SD", THUMB_CACHE_DIR))
    return THUMB_CACHE_DIR


def alten_flachen_cache_aufraeumen():
    """Die Dateien der Vorgaengerfassung entfernen, die direkt in
    thumb_cache/ liegen statt in hd/ bzw. sd/.

    Sie werden nach der Umstellung nie wieder gefunden - liegen bleiben
    wuerden sie trotzdem, bei einer grossen Sammlung mehrere Gigabyte.
    Bewusst nur die losen .art-Dateien der obersten Ebene, die
    Unterordner bleiben unangetastet."""
    entfernt = 0
    try:
        for fn in os.listdir(THUMB_CACHE_BASE):
            if not (fn.endswith(".art") or ".art.tmp" in fn):
                continue
            try:
                os.remove(os.path.join(THUMB_CACHE_BASE, fn))
                entfernt += 1
            except OSError:
                pass
    except OSError:
        return 0
    if entfernt:
        LOG("THUMB_CACHE: %d Dateien der alten, flachen Ablage entfernt "
            "(liegen seit Build 85 in hd/ bzw. sd/)" % entfernt)
    return entfernt

# Obergrenze nach ANZAHL Dateien (nicht Speicherplatz) - einfach zu
# pruefen, verhindert zuverlaessig "irgendwann liegen Zehntausende
# Dateien herum" unabhaengig von der tatsaechlichen Dateigroesse.
#
# ERHOEHT 800 -> 4000 (Nutzer-Rueckmeldung: "rendert der die ganzen
# Boxarts jetzt immer neu? Ich bin schon mehrmals neu gestartet und
# denke jedes Mal: warum macht der das").
#
# 800 war fuer eine grosse Sammlung schlicht zu wenig. Jedes Cover
# braucht einen eigenen Eintrag JE Zielgroesse - und CRT und HDMI haben
# unterschiedliche Zielgroessen, ebenso aendert sich die Cover-Hoehe mit
# der Zahl der Metadatenzeilen eines Spiels. Wer ein paar tausend Spiele
# hat, verdraengt sich damit dauerhaft selbst: einmal quer durch zwei
# Systeme gescrollt, und die Eintraege des ersten sind schon wieder weg.
# Nach aussen sieht das genau so aus, wie es gemeldet wurde - "der
# rendert alles immer wieder neu".
#
# ZWEITE ERHOEHUNG 4000 -> 20000 (Nutzer: "koennen wir den Cache noch
# hoeher setzen? Platz genug ist auf einer 128GB-SD-Karte sowieso").
# Damit passt praktisch jede realistische Sammlung vollstaendig hinein,
# in beiden Aufloesungen - der Zwischenspeicher waermt sich einmal auf
# und bleibt danach warm, auch ueber Neustarts.
#
# EHRLICH BENANNTER PREIS: Platz auf der SD-Karte. Eine CRT-Miniatur
# liegt bei grob 10-20 KB, eine HDMI-Miniatur bei grob 100-200 KB.
# 20000 Eintraege koennen also im Extremfall (alles HDMI) mehrere GB
# belegen - auf einer 128-GB-Karte unkritisch, auf einer 16-GB-Karte
# nicht. Wer knapp bei Platz ist, setzt den Wert hier herunter oder
# loescht den Ordner thumb_cache; er wird bei Bedarf neu aufgebaut, es
# geht dabei nichts verloren ausser Wartezeit.
#
# Die Obergrenze wird nur beim SCHREIBEN geprueft, und die Pruefung ist
# ein einzelnes os.listdir() - auch bei 20000 Dateien kostet das nichts
# Spuerbares, zumal sie nur nach einer neu berechneten Miniatur laeuft.
# DRITTE ERHOEHUNG 20000 -> 40000 (Nutzerwunsch, nachdem sein Ordner mit
# 20008 Dateien exakt an der Grenze klebte): 10000 Spiele mit Cover in
# zwei Modi sind 20000 Eintraege - die alte Grenze war damit auf Kante
# genaeht. Die Grenze gilt jetzt JE MODUS (hd/ und sd/ getrennt), es
# koennen also bis zu 80000 Dateien zusammenkommen. Bei grob 150 KB je
# HDMI- und 15 KB je CRT-Miniatur sind das im Extremfall rund 6.6 GB -
# auf einer 128-GB-Karte unkritisch, auf einer kleinen nicht. Wer knapp
# bei Platz ist, setzt den Wert hier herunter; thumb_cache_stand()
# schreibt die tatsaechliche Belegung nach jedem Durchlauf ins Log.
# GEAENDERT (Build 128): 40000 -> 150000.
#
# Der Nutzer, der Build 128 ausgeloest hat, meldete einen Durchlauf von
# "Miniaturen vorbereiten", der nach SECHS STUNDEN nicht fertig war. Die
# Zahlen von seinem Geraet:
#
#     28517 Cover
#      x  4 Kastengroessen (Build 122-127)
#     -------------------------------------
#    114068 Dateien noetig  -  bei einer Obergrenze von 40000
#
# Das war kein Geschwindigkeitsproblem. Der Durchlauf haette NIE fertig
# werden koennen: ab 40000 Dateien raeumt die Verdraengung auf 36000
# herunter, und das Aelteste ist genau das, was derselbe Durchlauf zwei
# Stunden vorher gerechnet hat. Er hat sich im Kreis gedreht, und die
# Zeile "THUMB_CACHE Verdraengung" haette es gesagt - nur steht das Log
# in /tmp und ist nach einem Neustart weg.
#
# Build 128 nimmt eine der vier Kastengroessen wieder heraus (siehe
# kachel_cover_kasten() in frontend.py), es bleiben 85551. Die Grenze
# muss also darueber liegen, mit Luft fuer eine groessere Sammlung.
#
# WARUM UEBERHAUPT EINE GRENZE, und warum diese: sie schuetzt nicht den
# Speicherplatz - die Dateien sind klein und der Ordner darf jederzeit
# von Hand geleert werden -, sondern die Verdraengung selbst. Die
# durchlaeuft im Ernstfall den ganzen Ordner mit einem
# os.path.getmtime je Datei. Bei 150000 Dateien auf einer SD-Karte
# dauert das, und deshalb steht daneben, dass es hoechstens alle 15000
# Schreibvorgaenge passiert (Zielfuellung 90 %).
#
# EHRLICH DAZU: bei sehr grossen Sammlungen braucht der Zwischenspeicher
# Platz. Auf dem Geraet des Nutzers lagen bei 26403 Dateien 9.8 GB. Die
# Marke aus Build 128 (siehe ORIGINAL_PASST) nimmt davon den groessten
# Einzelposten weg, aber zweistellige Gigabyte bleiben moeglich. Wer das
# nicht hat, kann den Ordner jederzeit loeschen oder ueber
# "Zwischenspeicher leeren" im Menue leeren - es geht dabei nichts
# verloren ausser Rechenzeit.
THUMB_CACHE_MAX_FILES = 150000

# BUILD 376: DIE GRENZE WAECHST MIT DER SAMMLUNG.
#
# Die 150000 sind eine Zahl von vor dem Coverflow. Wer ihn benutzt,
# braucht je Cover bis zu sechs Miniaturen (Liste, Raster, Galerie,
# drei Coverflow-Groessen) - bei 28000 Covern sind das 168000, mehr als
# erlaubt. Dann verdraengt die Sammlung sich selbst, und genau das
# sieht von aussen aus wie "die Covers werden immer wieder neu
# gemacht". "Miniaturen vorbereiten" kennt die tatsaechlich noetige
# Zahl und legt sie je Modus als bedarf.txt in den Ordner; die Grenze
# ist dann dieser Bedarf plus 15 % Luft fuer den Vorauslader, nie
# weniger als THUMB_CACHE_MAX_FILES und nie mehr als
# THUMB_CACHE_DECKEL.
THUMB_CACHE_DECKEL = 600000
THUMB_CACHE_BEDARF_DATEI = "bedarf.txt"
_bedarf_je_ordner = {}


def _bedarf_lesen(ordner):
    if ordner in _bedarf_je_ordner:
        return _bedarf_je_ordner[ordner]
    n = 0
    try:
        with open(os.path.join(ordner, THUMB_CACHE_BEDARF_DATEI)) as f:
            n = max(0, int(f.read().strip() or 0))
    except (OSError, ValueError):
        n = 0
    _bedarf_je_ordner[ordner] = n
    return n


def thumb_cache_grenze(ordner=None):
    """Die Obergrenze fuer den Ordner des aktuellen (oder angegebenen)
    Modus - siehe THUMB_CACHE_DECKEL."""
    bedarf = _bedarf_lesen(ordner or THUMB_CACHE_DIR)
    if not bedarf:
        return THUMB_CACHE_MAX_FILES
    return max(THUMB_CACHE_MAX_FILES,
               min(THUMB_CACHE_DECKEL, bedarf + bedarf * 15 // 100))


def thumb_cache_bedarf_setzen(n):
    """Wieviele Miniaturen die Sammlung in diesem Modus braucht - von
    "Miniaturen vorbereiten" gezaehlt, bevor es rechnet."""
    ordner = THUMB_CACHE_DIR
    n = max(0, int(n))
    try:
        os.makedirs(ordner, exist_ok=True)
        tmp = os.path.join(ordner, THUMB_CACHE_BEDARF_DATEI + ".tmp")
        with open(tmp, "w") as f:
            f.write("%d\n" % n)
        os.replace(tmp, os.path.join(ordner, THUMB_CACHE_BEDARF_DATEI))
    except OSError:
        pass
    _bedarf_je_ordner[ordner] = n
    return thumb_cache_grenze(ordner)

# BUILD 376: WECHSELNDE LAUFWERKSNUMMERN GEHOEREN NICHT IN DEN SCHLUESSEL.
#
# NUTZER: "wenn ich zwischen CRT-Modus und HDMI-Modus wechsle, kann es
# sein, dass die vorbereiteten Covers neu gemacht werden muessen? ...
# das sollte schon auf der SD-Karte gespeichert werden".
#
# Gespeichert IST es - getrennt nach Modus (hd/ und sd/), und beide
# Haelften bleiben beim Umschalten liegen. Aber der Schluessel enthielt
# den vollen Pfad des Covers, und MiSTer haengt USB-Laufwerke der Reihe
# nach unter /media/usb0, usb1 ... ein. Ein Umschalten mit Neustart,
# ein zweiter Stick, eine andere Reihenfolge beim Erkennen - und
# dieselben Cover liegen ploetzlich unter usb1 statt usb0. Fuer den
# Zwischenspeicher waren das neue Dateien, und alles wurde neu
# gerechnet. Jetzt steht im Schluessel "/media/usb*/..." - Groesse und
# Aenderungszeit des Bildes bleiben drin und unterscheiden zwei
# Laufwerke mit demselben Ordner nach wie vor.
#
# Was unter dem alten Schluessel schon liegt, wird beim ersten Treffer
# umbenannt statt neu gerechnet (_alten_schluessel_uebernehmen).
_WECHSEL_LAUFWERK = re.compile(r"^/media/usb\d+/")


def _schluessel_pfad(path):
    """Der Pfad, wie er in den Schluessel eingeht - ohne die Nummer des
    USB-Laufwerks."""
    if path and path.startswith("/media/usb"):
        return _WECHSEL_LAUFWERK.sub("/media/usb*/", path, count=1)
    return path


# (Pfad, Breite, Hoehe), fuer die der alte Schluessel schon angesehen
# wurde - einmal je Sitzung reicht. Notbremse wie bei _quell_stat.
_umzug_gesehen = set()
_UMZUG_GESEHEN_MAX = 60000


def _alten_schluessel_uebernehmen(path, w, h, alt_sig, neu_key):
    """Liegt die Miniatur noch unter dem Schluessel von vor Build 376,
    wird sie umbenannt - kein Neurechnen, keine Kopie."""
    merk = (path, w, h)
    if merk in _umzug_gesehen:
        return
    if len(_umzug_gesehen) >= _UMZUG_GESEHEN_MAX:
        _umzug_gesehen.clear()
    _umzug_gesehen.add(merk)
    try:
        neu_p = _thumb_cache_path(neu_key)
        if os.path.exists(neu_p):
            return
        alt_key = hashlib.sha1(alt_sig.encode(
            "utf-8", "surrogateescape")).hexdigest()[:24]
        alt_p = _thumb_cache_path(alt_key)
        if os.path.exists(alt_p):
            os.makedirs(os.path.dirname(neu_p), exist_ok=True)
            os.replace(alt_p, neu_p)
            _thumb_fehlt.discard(neu_p)
    except OSError:
        pass


def _thumb_cache_key(path, w, h):
    """Cache-Schluessel aus Quellpfad + Zielgroesse + Dateigroesse/
    Aenderungszeitpunkt der Quelle - letzteres sorgt fuer automatische
    Entwertung, falls jemand ein Cover durch ein anderes ersetzt (neue
    Datei an derselben Stelle -> anderer Schluessel -> alter Cache-
    Eintrag wird einfach nie wieder getroffen, veraltet spurlos aus dem
    Cache heraus statt ein falsches Bild zu zeigen).

    EHRLICH DOKUMENTIERTE GRENZE: die MiSTer-SD-Karte laeuft ueblicher-
    weise auf FAT32, das teils nur 2-Sekunden-Genauigkeit bei
    Aenderungszeiten kennt. Wird ein Cover durch ein ANDERES mit exakt
    derselben Dateigroesse ersetzt UND das passiert innerhalb desselben
    2-Sekunden-Fensters, koennte kurzzeitig noch die alte Miniatur
    getroffen werden (bis sie irgendwann verdraengt wird). Ein voller
    Inhaltsvergleich waere zuverlaessiger, wuerde aber bei JEDEM Aufruf
    die komplette Datei lesen muessen - genau der Aufwand, den der
    Cache ja vermeiden soll. Fuer den ueblichen Fall (Cover wird einmal
    ersetzt, danach lange nicht mehr angefasst) ist das unproblematisch."""
    st = _quelldaten(path)
    sp = _schluessel_pfad(path)
    if st is None:
        rest = "|%d|%d|%s%s" % (w, h, THUMB_ALGO_VERSION,
                                verkleinern_modus_kuerzel())
    else:
        rest = "|%d|%d|%d|%.6f|%s%s" % (w, h, st[0], st[1],
                                        THUMB_ALGO_VERSION,
                                        verkleinern_modus_kuerzel())
    key = hashlib.sha1((sp + rest).encode(
        "utf-8", "surrogateescape")).hexdigest()[:24]
    if sp != path and st is not None:
        _alten_schluessel_uebernehmen(path, w, h, path + rest, key)
    return key


# "Diese Datei gibt es nicht" - als Eintrag, nicht als Luecke. Siehe
# _quelldaten() und negativ_vergessen().
_NICHTS = object()

# Cache-Dateien, die nachweislich fehlen. Dasselbe in Gruen fuer den
# Karten-Cache: ein Eintrag ohne Miniatur liess _thumb_cache_get() bei
# jedem Schritt ein open() ins Leere laufen.
_thumb_fehlt = set()

# BUILD 298: AUCH DAS NEIN BRAUCHT EINE OBERGRENZE.
#
# Bis hierher war diese Menge unbegrenzt - und das ging nur gut, weil
# negativ_vergessen() sie alle 30 Sekunden komplett geleert hat. Genau
# das wird mit diesem Build an eine Messung gebunden (siehe
# artwork_geaendert()), also kann die Leerung beliebig lange ausbleiben.
# Ohne Deckel waere aus einem behobenen Ruckler ein Speicherleck
# geworden: wer durch 31.000 Eintraege blaettert, legt fuer jeden ohne
# Cover einen Pfad ab.
_THUMB_FEHLT_MAX = 16000

# Groesse und Aenderungszeit der QUELLBILDER, einmal je Pfad und
# Sitzung geholt. Siehe _quelldaten().
_quell_stat = {}

# BUILD 298: GROESSER, UND VOR ALLEM NICHT MEHR ALLES AUF EINMAL.
#
# BEFUND DES NUTZERS: "mir fehlen immer noch einige boxarts zu vielen
# spielen ... ich meine immer wenn ich durch scrolle das es genau an
# diesen ohne cover immer etwas hakt."
#
# Die alte Notbremse lautete `if len(_quell_stat) >= _QUELL_STAT_MAX:
# _quell_stat.clear()` - bei 6000 Eintraegen wurde ALLES verworfen,
# Treffer eingeschlossen. Der Nutzer hat 30.965 Spiele; in einem System
# mit mehr als 6000 Eintraegen lief beim Durchscrollen also regelmaessig
# der ganze Zwischenspeicher aus Build 212 ins Leere, und danach war
# jeder Eintrag wieder kalt. Das ist genau der beschriebene Ruckler, und
# er trat auf, OHNE dass sich an den Dateien etwas geaendert hatte.
#
# ZWEI AENDERUNGEN, und die zweite ist die wichtige:
#   (1) Die Grenze steigt auf 16000, deckt also ein grosses Einzelsystem
#       ab. Gemessen (sys.getsizeof ueber Schluessel und Werte, 20000
#       Eintraege mit echten Pfadlaengen): 219 Byte je Treffer, 111 Byte
#       je Nein. 16000 Treffer sind damit 3,3 MB - die alte Grenze war
#       mit 6000 rund 1,3 MB, und der Docstring unten nannte dafuer
#       "im Bereich von einem Megabyte". Die Zahl stimmte also, nur die
#       Grenze war zu niedrig angesetzt.
#   (2) Ist sie erreicht, fliegt nur noch das AELTESTE Viertel. Python
#       behaelt die Einfuegereihenfolge, und beim Scrollen ist die
#       Reihenfolge des Einfuegens die Reihenfolge des Vorbeikommens -
#       was am laengsten zurueckliegt, wird am ehesten nicht mehr
#       gebraucht. Das ist keine echte LRU (ein Treffer wandert nicht
#       nach hinten, weil _quelldaten() bei einem Treffer sofort
#       zurueckkommt), und es muss keine sein: gegen das gemeldete
#       Problem reicht es, dass nicht mehr alles auf einmal verschwindet.
_QUELL_STAT_MAX = 16000
_QUELL_STAT_RAUS = _QUELL_STAT_MAX // 4


def _platz_schaffen():
    """Das aelteste Viertel der Quelldaten verwerfen (Build 298).

    Steht als eigene Funktion da, weil _quelldaten() sie an ZWEI Stellen
    braucht (vor dem Ablegen eines Neins und vor dem Ablegen eines
    Treffers) und beide dasselbe tun muessen. Vorher stand an beiden
    Stellen ein clear(), und zwei Stellen mit derselben Regel laufen
    irgendwann auseinander."""
    if len(_quell_stat) < _QUELL_STAT_MAX:
        return
    for pfad in list(itertools.islice(_quell_stat, _QUELL_STAT_RAUS)):
        _quell_stat.pop(pfad, None)


def _nein_platz_schaffen():
    """Dasselbe fuer die Menge der fehlenden Cache-Dateien.

    EIN UNTERSCHIED, UND DER GEHOERT BENANNT: eine Menge hat keine
    Reihenfolge, also ist hier nicht das AELTESTE Viertel gemeint,
    sondern ein beliebiges. Das ist vertretbar, weil dieser Deckel eine
    Notbremse ist und keine Strategie - ein zu frueh vergessenes Nein
    kostet einen Dateizugriff, kein falsches Bild. Eine geordnete
    Fassung waere ein Wortbuch statt einer Menge, und das wuerde jede
    Aufrufstelle anfassen, ohne dass dafuer etwas gemessen waere."""
    if len(_thumb_fehlt) < _THUMB_FEHLT_MAX:
        return
    for cpath in list(itertools.islice(_thumb_fehlt, _THUMB_FEHLT_MAX // 4)):
        _thumb_fehlt.discard(cpath)


def _quelldaten(path):
    """(Groesse, Aenderungszeit) des Quellbildes - oder None.

    NEU (Build 212). _thumb_cache_key() hat bis hierher bei JEDEM
    Nachschlagen ein os.stat() auf das Cover gemacht, also im
    Zeichenweg: bei einer Rasterseite mit 21 Kacheln 21 Dateisystem-
    Abfragen je Aufbau, dazu bei jedem Blaettern erneut.

    WAS ES BRINGT, SAGE ICH NICHT - ich habe dafuer keine Messung von
    echter Hardware, und in diesem Projekt sind schon mehrfach
    PC-Messungen zu falschen Schluessen geworden. Der Bench misst es
    deshalb selbst (Abschnitt G): stat mit kaltem und mit warmem
    Zwischenspeicher, nebeneinander.

    DER PREIS, und der gehoert offen benannt: die Marke, an der ein
    AUSGETAUSCHTES Cover erkannt wird, ist genau diese Aenderungszeit
    (siehe Docstring von _thumb_cache_key()). Wird sie gemerkt, faellt
    ein Austausch innerhalb derselben Sitzung nicht mehr auf - das Cover
    wird erst nach "Spieleliste neu einlesen" oder einem Neustart
    aktuell. Dafuer gibt es quelldaten_vergessen(), und der
    Neueinlese-Pfad ruft es (siehe Aufrufstelle in frontend.py).

    Die Obergrenze ist eine Notbremse gegen den Fall "jemand blaettert
    durch 97000 Eintraege". Ein Eintrag ist ein kurzer Pfad plus zwei
    Zahlen - gemessen 219 Byte, bei 16000 Eintraegen also 3,3 MB.

    GEAENDERT IN BUILD 298: ist sie erreicht, fliegt nur das AELTESTE
    VIERTEL, nicht mehr der ganze Zwischenspeicher. Die Begruendung
    steht bei _QUELL_STAT_MAX, und sie kommt aus einem Nutzerbefund -
    die alte Fassung hat beim Scrollen durch ein grosses System
    regelmaessig alles auf kalt zurueckgesetzt, obwohl sich an keiner
    Datei etwas geaendert hatte."""
    daten = _quell_stat.get(path)
    if daten is not None:
        return None if daten is _NICHTS else daten
    try:
        st = os.stat(path)
    except OSError:
        # AUCH DAS NEIN WIRD GEMERKT (Build 222), und das ist der
        # eigentliche Gewinn. Bis hierher wurde nur ein TREFFER gemerkt -
        # ein Spiel OHNE Cover fragte die Karte bei JEDEM Scrollschritt
        # erneut, und zwar zweimal (hier und in
        # _auslagern_versuchen()). Im Bericht vom 29.09. steht fuer die
        # Spieleliste "davon Karte 13,44 ms in 20 Zugriffen" JE SCHRITT,
        # und der Posten "cover" daneben mit 0,00 - die Zugriffe liefen
        # also an der Messung vorbei, mitten durch den REST.
        #
        # Das Nein gilt bis zum naechsten Stillstand: negativ_vergessen()
        # raeumt es weg, sobald nicht mehr geblaettert wird (siehe
        # _sync_cover_defer in frontend.py). Wer waehrend des Scrollens
        # ein Cover auf die Karte kopiert, sieht es also nach dem
        # Loslassen - nicht erst nach einem Neustart.
        _platz_schaffen()
        _quell_stat[path] = _NICHTS
        return None
    _platz_schaffen()
    daten = (st.st_size, st.st_mtime)
    _quell_stat[path] = daten
    return daten


def quelldaten_vergessen():
    """Den Zwischenspeicher der Quelldaten verwerfen - nach einem
    Neueinlesen der Spieleliste, damit ausgetauschte Cover wieder
    erkannt werden. Siehe _quelldaten().

    BUILD 298: UND ALLES, WAS SEITHER AN DIESER STELLE HAENGT. Das ist
    der Weg, den die Anleitung fuer "ich habe Artwork getauscht"
    nennt - also muss er wirklich alles wegraeumen, sonst zeigt er auf
    eine Grenze, die er nicht hat. Die beobachteten Ordner werden
    mitgeleert: ihre Aenderungszeiten traegt der naechste
    Verzeichnisbau frisch ein, und bis dahin ist nichts zu melden."""
    global _cover_basis_eigen
    _quell_stat.clear()
    _thumb_fehlt.clear()
    _basis_cover_cache.clear()
    _index_ordner.clear()
    _cover_basis_eigen = None


# WIE OFT das Nein hoechstens weggeworfen wird (Build 229).
#
# DER BEFUND DES NUTZERS: "wenn ich durch eine grosse sammlung scrolle,
# die roms die keine boxarts haben ploppen immer etwas spaeter auf oder
# werden nachgerechnet."
#
# Er beschreibt genau das, was hier passiert ist. negativ_vergessen()
# lief bei JEDEM Stillstand - also jedesmal, wenn man aufhoert zu
# scrollen. Das gemerkte Nein aus Build 222 galt damit nur WAEHREND des
# Blaetterns; kaum hielt man an, wurden fuer jeden Eintrag ohne Artwork
# wieder drei Dateizugriffe faellig. Im Bericht vom 03.10. steht dazu in
# Abschnitt J fuer die Galerie: "cover 1.91 (davon Karte 2.83 in 23
# Zugriffen)" - 23 Zugriffe auf die Karte, und sichtbar wird das als
# Nachladen genau in dem Moment, in dem man hinschaut.
#
# Weggeworfen werden MUSS es trotzdem, aus zwei Gruenden: der
# Arbeitsprozess schreibt Miniaturen, waehrend wir blaettern, und jemand
# kann waehrend des Betriebs Artwork auf die Karte kopieren. Der erste
# Grund ist aber schon anders geloest - wer liefert, raeumt selbst auf
# (siehe _thumb_fehlt.clear() im Warteblock). Bleibt der zweite, und der
# vertraegt eine halbe Minute: wer Dateien auf die Karte kopiert, hat
# ohnehin gerade etwas anderes zu tun.
NEGATIV_TAKT = 30.0
_NEGATIV_ZULETZT = -1e9


def negativ_faellig(jetzt=None):
    """Ist ein neuer Blick faellig? Beantwortet die Frage, raeumt nicht.

    Steht hier und nicht im Aufrufer, damit die REGEL pruefbar ist,
    ohne einen Bildschirm zu bauen."""
    if jetzt is None:
        jetzt = time.monotonic()
    return (jetzt - _NEGATIV_ZULETZT) >= NEGATIV_TAKT


def negativ_vergessen(jetzt=None):
    """Nur das gemerkte NEIN wegwerfen - die Treffer bleiben stehen.

    Gerufen wird das beim Stillstand (siehe _sync_cover_defer in
    frontend.py), aber hoechstens alle NEGATIV_TAKT Sekunden - die
    Begruendung steht dort.

    Raeumt IMMER, wenn es gerufen wird: ueber das "ob" entscheidet
    negativ_faellig(). Zwei Fragen in einer Funktion waeren eine, die
    man irgendwann falsch beantwortet."""
    global _NEGATIV_ZULETZT
    _NEGATIV_ZULETZT = time.monotonic() if jetzt is None else jetzt
    for _p in [k for k, v in _quell_stat.items() if v is _NICHTS]:
        _quell_stat.pop(_p, None)
    _thumb_fehlt.clear()


# ---------------------------------------------------------------------------
# BUILD 298: DAS NEIN WIRD NUR NOCH WEGGEWORFEN, WENN SICH WIRKLICH
# ETWAS GEAENDERT HAT
# ---------------------------------------------------------------------------
#
# DER BEFUND, aus demselben Nutzerbericht wie _QUELL_STAT_MAX: "immer
# wenn ich durch scrolle das es genau an diesen ohne cover immer etwas
# hakt". Build 229 hatte das Wegwerfen auf NEGATIV_TAKT = 30 s
# gedrosselt, aber nicht abgeschafft: alle 30 Sekunden flog beim
# Stillstand jedes gemerkte Nein weg, und der naechste Durchlauf durch
# eine Liste ohne Cover kostete wieder drei Dateizugriffe JE EINTRAG.
#
# Der Grund fuer das Wegwerfen war ein EINZIGER (der zweite aus Build
# 229, der erste ist seit damals anders geloest): jemand koennte
# waehrend des Betriebs Artwork auf die Karte kopieren. Das ist aber
# keine Sache des Glaubens, sondern eine Messung - ein Ordner, in dem
# eine Datei dazukommt, aendert seine Aenderungszeit. Also wird
# nachgesehen statt vergessen.
#
# WAS DAS KOSTET: ein os.stat je Ordner, den wir tatsaechlich indiziert
# haben, hoechstens alle NEGATIV_TAKT Sekunden, und nur im Stillstand.
# Laut Bench-Abschnitt G kostet ein warmes os.stat 0,20 ms; bei 25
# Systemen mit drei Bildarten plus zwei eigenen Cover-Ordnern sind das
# gut 100 Abfragen, also rund 20 ms - einmal in 30 Sekunden, waehrend
# niemand eine Taste haelt. Dafuer entfaellt der Ruckler, der bisher
# alle 30 Sekunden beim Weiterscrollen wieder anfing.
#
# DIE GRENZE GEHOERT OFFEN BENANNT: die Aenderungszeit eines ORDNERS
# aendert sich, wenn ein Eintrag dazukommt, verschwindet oder umbenannt
# wird - NICHT, wenn eine vorhandene Datei an Ort und Stelle
# ueberschrieben wird. Wer ein schlechtes Cover durch ein besseres
# gleichen Namens ersetzt, sieht es also nicht von allein. Dafuer gibt
# es "Spieleliste neu einlesen" (ruft quelldaten_vergessen()) und
# "Zwischenspeicher leeren" - beide Wege raeumen wie bisher alles weg.
# Dieselbe Grenze hat der Zwischenspeicher aus Build 212 ohnehin schon
# (siehe _quelldaten(): "faellt ein Austausch innerhalb derselben
# Sitzung nicht mehr auf"), hier kommt also keine neue dazu.

# Ordner, aus denen ein Namensverzeichnis gebaut wurde -> ihre
# Aenderungszeit zu diesem Zeitpunkt. None heisst "gab es damals
# nicht", und das ist der interessanteste Fall: wer die fremde
# Datenbank erst nachtraeglich installiert, hat vorher einen Ordner
# ohne Aenderungszeit.
_index_ordner = {}
_INDEX_ORDNER_MAX = 400


def _ordner_mtime(ordner):
    """Aenderungszeit eines Ordners, oder None wenn es ihn nicht gibt."""
    try:
        return os.stat(ordner).st_mtime
    except OSError:
        return None


def _ordner_merken(ordner):
    """Diesen Ordner ab jetzt im Blick behalten (Build 298).

    Gerufen beim Bau eines Namensverzeichnisses, also genau einmal je
    Ordner und Sitzung - nicht im Zeichenweg.

    Die Obergrenze ist eine Notbremse wie bei _quell_stat: 400 Ordner
    sind mehr, als es Systeme mal Bildarten gibt. Ist sie erreicht,
    wird NICHTS mehr dazugenommen, statt etwas zu verwerfen - ein
    vergessener Ordner wuerde eine Aenderung uebersehen, ein nicht
    aufgenommener fuehrt nur dazu, dass dieser eine Ordner nicht
    beobachtet wird. Von zwei unvollstaendigen Antworten ist die
    vorhersagbare die bessere."""
    if ordner in _index_ordner or len(_index_ordner) >= _INDEX_ORDNER_MAX:
        return
    _index_ordner[ordner] = _ordner_mtime(ordner)


def artwork_geaendert():
    """Hat sich in einem der beobachteten Artwork-Ordner etwas getan?

    Beantwortet die Frage UND zieht die Merker nach - denn eine
    Aenderung, die zweimal gemeldet wird, waere zweimal ein
    Aufraeumen. Das ist derselbe Grund, aus dem negativ_faellig()
    seinen Takt stempelt.

    Ohne beobachtete Ordner (noch kein Verzeichnis gebaut) ist die
    Antwort False: es gibt dann auch kein Nein, das sich lohnen
    wuerde."""
    geaendert = False
    # Build 347: der Nachpruef-Faden hat in einem gemerkten leeren
    # Ordner doch Bilder gefunden.
    if _leer_widerlegt[0]:
        _leer_widerlegt[0] = False
        geaendert = True
    for ordner, alt in list(_index_ordner.items()):
        neu = _ordner_mtime(ordner)
        if neu != alt:
            _index_ordner[ordner] = neu
            geaendert = True
    return geaendert


def negativ_pruefen(jetzt=None):
    """Im Stillstand zu rufen. Sagt, ob geraeumt wurde (Build 298).

    DREI SCHRITTE, UND JEDER GEHOERT EINER FUNKTION:
      1. negativ_faellig() - ist der Takt um? (reine Frage)
      2. artwork_geaendert() - gibt es ueberhaupt einen Grund?
      3. negativ_vergessen() - raeumen. Raeumt IMMER, wenn gerufen.

    Der Takt wird in JEDEM Fall gestempelt, auch wenn nichts geraeumt
    wird. Sonst waere Schritt 1 dauerhaft faellig und Schritt 2 liefe
    bei jedem Stillstand - also die hundert os.stat statt einmal in
    dreissig Sekunden.

    WIRD GERAEUMT, DANN AUCH DIE NAMENSVERZEICHNISSE: ein neu
    hinzugekommenes Cover steht in keinem von ihnen, und ohne diesen
    Schritt waere das vergessene Nein wirkungslos - _art_path_in()
    haette weiter aus dem alten Verzeichnis geantwortet. Genau das war
    bis Build 297 der Fall, nur hat es niemand gemerkt, weil ohnehin
    alle 30 Sekunden alles weggeworfen wurde."""
    if not negativ_faellig(jetzt):
        return False
    global _NEGATIV_ZULETZT
    _NEGATIV_ZULETZT = time.monotonic() if jetzt is None else jetzt
    if not artwork_geaendert():
        return False
    LOG("Artwork-Ordner haben sich geaendert - Verzeichnisse neu")
    docs_caches_leeren()
    negativ_vergessen(jetzt)
    return True

# VERSION DES SKALIERVERFAHRENS - Teil des Cache-Schluessels.
#
# Wird das Verkleinerungsverfahren geaendert, muessen die bereits auf der
# SD-Karte liegenden Miniaturen entwertet werden: sie wurden mit dem ALTEN
# Verfahren berechnet und wuerden sonst weiterhin getroffen, wodurch die
# Verbesserung bei genau den Covern NICHT ankaeme, die man am haeufigsten
# anschaut (die naemlich liegen sicher im Cache). Die Nummer hier einfach
# hochzaehlen - alte Eintraege werden dann nie wieder getroffen und
# veralten von selbst aus dem Cache heraus (siehe
# _thumb_cache_evict_if_needed()), es muss nichts von Hand geloescht
# werden.
#
# 2 = Flaechenmittel beim Verkleinern (vorher: Nearest-Neighbor)
# GEAENDERT (Build 126): von "2" auf "3". Alle Miniaturen, die aus
# einem PNG oder JPG gerechnet wurden, liegen mit vertauschtem Rot und
# Blau auf der Karte (siehe _decode_png_python() oben). Sie sind nicht
# daran zu erkennen - im Schluessel steht der Quellpfad, nicht das
# Quellformat -, also muessen sie alle einmal neu.
#
# Der Preis ist ein einmaliger Durchlauf von "Miniaturen vorbereiten".
# Die Alternative waere, nach der Dateiendung der Quelle zu
# unterscheiden und nur die betroffenen zu verwerfen - mehr Code, mehr
# Wege, etwas zu uebersehen, und am Ende blieben genau die falschen
# Bilder liegen, die man loswerden will.
THUMB_ALGO_VERSION = "3"


# Die beiden Rechenoperationen als fertige Funktionen - map() ruft sie
# dann in C auf, statt fuer jedes Element einen Python-Rahmen zu bauen.
# Siehe _verkleinern_flaechenmittel().
# ===========================================================================
# libdragend - die beiden Bildrechnungen in C, falls vorhanden
# ===========================================================================
#
# WARUM (gemessen auf dem Geraet des Nutzers, Build 153): ein 497x680-Cover
# in den HDMI-Listenkasten zu verkleinern kostet in Python
#
#     1888 ms
#
# und in C
#
#       18 ms.
#
# Faktor 102. Beim Rasterkasten sind es 1748 gegen 12 ms, Faktor 143. Das
# ist der Unterschied zwischen "das Cover poppt nach zwei Sekunden rein"
# und "es ist einfach da". Meine frueheren 145 ms stammten von einer
# Entwicklungsmaschine - der DE10-Nano ist an dieser Stelle dreizehnmal
# langsamer, als ich geschaetzt hatte.
#
# BEWUSST ALS OPTION, NICHT ALS PFLICHT: fehlt die Bibliothek, passt sie
# nicht zur libc oder meldet sie eine fremde Version, laeuft alles
# unveraendert in Python weiter. Es gibt keinen Pfad, auf dem ein
# fehlendes .so etwas kaputt macht - nur einen langsameren.
#
# Die Python-Fassungen bleiben vollstaendig erhalten (..._py) und sind
# weiterhin die Wahrheit: tools/test_c_modul.py vergleicht beide ueber
# Zufallsbilder BYTE FUER BYTE. Eine einzige Abweichung waere fatal und
# unsichtbar zugleich - der Miniaturen-Zwischenspeicher verlangt, dass
# eine gespeicherte Miniatur bit-identisch zu einer frisch berechneten
# ist, und zweierlei Bilder unter demselben Schluessel wuerde niemandem
# auffallen.
#
# Quelle und Bauanleitung: frontend/c/dragend.c und frontend/c/bauen.sh
import ctypes as _ctypes
import array as _array

# GEAENDERT (Build 219): eine SPANNE statt einer festen Nummer.
#
# Bisher wurde jede Fassung verworfen, deren Nummer nicht genau passte.
# Bei einem Teil-Update (neue frontend.py, alte libdragend.so) hiess das:
# KEIN C mehr, auch nicht fuer das Verkleinern - und das ist auf dem
# Geraet der Faktor 124 (Abschnitt C des Benchs). Der Preis fuer eine
# hinzugefuegte Funktion war also, dass alle anderen ausfallen.
#
# Jetzt gilt: alles von MIN bis VERSION wird genommen, und die Funktionen
# der neueren Fassungen werden einzeln nachgefragt. Fehlt eine, rechnet
# genau ihr Aufrufer in Python weiter, der Rest laeuft in C.
DRAGEND_LIB_VERSION = 10
DRAGEND_LIB_VERSION_MIN = 4
_LIB = None
# Was die gefundene Fassung kann - wird beim Laden gesetzt.
_HAT_FARBEN = False
_HAT_ZEILEN = False
_HAT_MASKE = False
_HAT_TEXT = False
_HAT_WIRBEL = False
_HAT_AUFTRAG = False


def _lib_laden():
    """Die Bibliothek suchen und pruefen. Liefert sie oder None."""
    global _LIB
    pfad = os.environ.get("DRAGEND_LIB") or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "libdragend.so")
    if not os.path.exists(pfad):
        return None
    try:
        lib = _ctypes.CDLL(pfad)
        lib.dragend_version.restype = _ctypes.c_int
        _v = lib.dragend_version()
        if not (DRAGEND_LIB_VERSION_MIN <= _v <= DRAGEND_LIB_VERSION):
            LOG("libdragend: Version %d bis %d erwartet, %d gefunden "
                "- ignoriert"
                % (DRAGEND_LIB_VERSION_MIN, DRAGEND_LIB_VERSION, _v))
            return None
        lib.skalieren_flaechenmittel.restype = _ctypes.c_int
        lib.skalieren_flaechenmittel.argtypes = [
            _ctypes.c_char_p, _ctypes.c_int, _ctypes.c_int,
            _ctypes.c_int, _ctypes.c_int, _ctypes.c_char_p]
        # Build 175: scharf verkleinern (Nearest-Neighbor).
        lib.skalieren_nearest.restype = _ctypes.c_int
        lib.skalieren_nearest.argtypes = [
            _ctypes.c_char_p, _ctypes.c_int, _ctypes.c_int,
            _ctypes.c_int, _ctypes.c_int, _ctypes.c_char_p]
        lib.hochskalieren.restype = _ctypes.c_int
        lib.hochskalieren.argtypes = [
            _ctypes.c_char_p, _ctypes.c_int, _ctypes.c_int,
            _ctypes.c_int, _ctypes.c_char_p]
        # Hier bewusst c_void_p statt c_char_p: Quelle und Ziel sind mal
        # bytes, mal bytearray. Die Adresse besorgt _roh_zeiger() - ohne
        # Kopie, denn es geht um acht Megabyte je Seitenaufbau.
        lib.rechtecke_kopieren.restype = _ctypes.c_int
        lib.rechtecke_kopieren.argtypes = [
            _ctypes.c_void_p, _ctypes.c_void_p, _ctypes.c_int,
            _ctypes.c_int, _ctypes.c_int, _ctypes.c_void_p, _ctypes.c_int]
        # Build 209: der Zaehler fuer fremde Ausgabe. Arbeitet auf mm
        # und buf, also auf mmap und bytearray - deshalb c_void_p und
        # _roh_zeiger(), wie bei rechtecke_kopieren darueber.
        #
        # Der BILDWAECHTER steht hier bewusst NICHT, obwohl er in
        # derselben Ecke arbeitet - die Messung hat ihn in Python
        # gelassen, siehe den Kommentarblock in c/dragend.c.
        lib.fremd_zaehlen.restype = _ctypes.c_int
        lib.fremd_zaehlen.argtypes = [
            _ctypes.c_void_p, _ctypes.c_void_p, _ctypes.c_int,
            _ctypes.c_int, _ctypes.c_int, _ctypes.c_int, _ctypes.c_int]
        # Build 219: das Fuellen von Flaechen. IN EINEM EIGENEN try, und
        # das ist der Punkt: eine 4er-Fassung hat diese Funktion nicht,
        # und sie darf deshalb nicht die ganze Bibliothek mitnehmen.
        # Siehe DRAGEND_LIB_VERSION_MIN oben.
        global _HAT_FARBEN
        _HAT_FARBEN = False
        try:
            lib.rechtecke_farben.restype = _ctypes.c_int
            lib.rechtecke_farben.argtypes = [
                _ctypes.c_void_p, _ctypes.c_int, _ctypes.c_int,
                _ctypes.c_int, _ctypes.c_void_p, _ctypes.c_int]
            _HAT_FARBEN = True
        except AttributeError:
            LOG("libdragend: Version %d ohne rechtecke_farben - Flaechen "
                "rechnet Python" % _v)
        # Build 225: Zeilen mit ZWEI Schrittweiten (blit und text).
        # Wieder ein EIGENES try - eine 5er-Fassung hat sie nicht, und
        # sie darf weder die Bibliothek noch rechtecke_farben mitnehmen.
        # Build 226: die Shadow Mask. Wieder ein eigenes try.
        global _HAT_MASKE
        _HAT_MASKE = False
        try:
            lib.rechtecke_maske.restype = _ctypes.c_int
            lib.rechtecke_maske.argtypes = [
                _ctypes.c_void_p, _ctypes.c_void_p, _ctypes.c_int,
                _ctypes.c_int, _ctypes.c_int, _ctypes.c_void_p,
                _ctypes.c_int, _ctypes.c_void_p, _ctypes.c_int,
                _ctypes.c_int]
            _HAT_MASKE = True
        except AttributeError:
            LOG("libdragend: Version %d ohne rechtecke_maske - keine "
                "Lochmaske" % _v)
        global _HAT_ZEILEN
        _HAT_ZEILEN = False
        try:
            lib.zeilen_kopieren.restype = _ctypes.c_int
            lib.zeilen_kopieren.argtypes = [
                _ctypes.c_void_p, _ctypes.c_int, _ctypes.c_int,
                _ctypes.c_void_p, _ctypes.c_int, _ctypes.c_int,
                _ctypes.c_int, _ctypes.c_int, _ctypes.c_int, _ctypes.c_int]
            _HAT_ZEILEN = True
        except AttributeError:
            LOG("libdragend: Version %d ohne zeilen_kopieren - Bilder und "
                "Text kopiert Python" % _v)
        # Build 227: der Textzeichner. Zum fuenften Mal ein EIGENES try,
        # und zum fuenften Mal aus demselben Grund - eine 7er-Fassung
        # kennt ihn nicht und darf weder die Bibliothek noch die vier
        # Funktionen darueber mitnehmen.
        global _HAT_TEXT
        _HAT_TEXT = False
        try:
            lib.texte_zeichnen.restype = _ctypes.c_int
            lib.texte_zeichnen.argtypes = [
                _ctypes.c_void_p, _ctypes.c_int, _ctypes.c_int,
                _ctypes.c_int, _ctypes.c_int,
                _ctypes.c_void_p, _ctypes.c_int,
                _ctypes.c_void_p, _ctypes.c_int]
            _HAT_TEXT = True
        except AttributeError:
            LOG("libdragend: Version %d ohne texte_zeichnen - Text baut "
                "Python" % _v)
        # Build 352: der Wirbel der Zeitmaschine. Zum sechsten Mal ein
        # EIGENES try - eine 8er-Fassung kennt ihn nicht, dann zeigt die
        # Zeitreise den Ringtunnel aus Python, und alles andere bleibt
        # in C.
        global _HAT_WIRBEL
        _HAT_WIRBEL = False
        try:
            lib.wirbel_zeichnen.restype = _ctypes.c_int
            lib.wirbel_zeichnen.argtypes = [
                _ctypes.c_void_p, _ctypes.c_int, _ctypes.c_int,
                _ctypes.c_int, _ctypes.c_int, _ctypes.c_int, _ctypes.c_int]
            lib.wirbel_freigeben.restype = None
            lib.wirbel_freigeben.argtypes = []
            _HAT_WIRBEL = True
        except AttributeError:
            LOG("libdragend: Version %d ohne wirbel_zeichnen - die "
                "Zeitreise zeigt den Ringtunnel" % _v)
        # Build 445: der Zeichenschritt als EIN Auftrag. Eine 9er-Fassung
        # kennt ihn nicht - dann zeichnet jeder Aufruf fuer sich.
        global _HAT_AUFTRAG
        _HAT_AUFTRAG = False
        try:
            lib.auftraege_ausfuehren.restype = _ctypes.c_int
            lib.auftraege_ausfuehren.argtypes = [
                _ctypes.c_void_p, _ctypes.c_int, _ctypes.c_int,
                _ctypes.c_int, _ctypes.c_int, _ctypes.c_void_p,
                _ctypes.c_int, _ctypes.c_void_p, _ctypes.c_void_p,
                _ctypes.c_int]
            _HAT_AUFTRAG = True
        except AttributeError:
            LOG("libdragend: Version %d ohne auftraege_ausfuehren - "
                "gezeichnet wird einzeln" % _v)
    except (OSError, AttributeError) as e:
        LOG("libdragend nicht nutzbar (%s) - rechne in Python" % e)
        return None
    LOG("libdragend geladen: %s" % pfad)
    _LIB = lib
    return lib


_LIB = _lib_laden()


def _als_bytes(pix):
    """ctypes braucht ein bytes-Objekt. Ist es schon eines, kostet das
    nichts - CPython gibt dasselbe Objekt zurueck."""
    return pix if isinstance(pix, bytes) else bytes(pix)


def _verkleinern_flaechenmittel(pix, w, h, tw, th):
    """Verteiler: C, wenn verfuegbar - sonst Python. Ergebnis identisch."""
    if _LIB is not None:
        if tw <= 0 or th <= 0 or w <= 0 or h <= 0:
            return None
        try:
            n = tw * th * 4
            ziel = _ctypes.create_string_buffer(n)
            if _LIB.skalieren_flaechenmittel(
                    _als_bytes(pix), w, h, tw, th, ziel) == 0:
                return ziel.raw[:n]
        except Exception:                                # noqa: BLE001
            LOG("libdragend: Verkleinern fehlgeschlagen, nehme Python")
    return _verkleinern_flaechenmittel_py(pix, w, h, tw, th)


def _verkleinern_nearest_py(pix, w, h, tw, th):
    """Scharf verkleinern ohne C: je Zielpunkt genau ein Quellpunkt.

    Deutlich billiger als das Flaechenmittel - es wird nichts
    summiert, nur ausgewaehlt. Die Zeile wird in einem Rutsch aus
    Stuecken zusammengesetzt, damit nicht je Bildpunkt ein
    Python-Rahmen entsteht.

    Die Quellindizes sind GENAU dieselben wie in der C-Fassung und
    liegen auf demselben Raster wie das Flaechenmittel: der
    Umschalter aendert die Schaerfe, nicht den Ausschnitt."""
    if tw <= 0 or th <= 0 or w <= 0 or h <= 0:
        return None
    mv = memoryview(pix if isinstance(pix, (bytes, bytearray))
                    else bytes(pix))
    spalten = []
    for x in range(tw):
        sx = min(w - 1, (x * w) // tw)
        spalten.append(sx * 4)
    raus = bytearray(tw * th * 4)
    rw = w * 4
    ro = tw * 4
    for ty in range(th):
        sy = min(h - 1, (ty * h) // th)
        zeile = mv[sy * rw:(sy + 1) * rw]
        ziel = ty * ro
        for x, off in enumerate(spalten):
            raus[ziel + x * 4:ziel + x * 4 + 4] = zeile[off:off + 4]
    return bytes(raus)


def _verkleinern_nearest(pix, w, h, tw, th):
    """Verteiler: C, wenn verfuegbar - sonst Python."""
    if _LIB is not None:
        if tw <= 0 or th <= 0 or w <= 0 or h <= 0:
            return None
        try:
            n = tw * th * 4
            ziel = _ctypes.create_string_buffer(n)
            if _LIB.skalieren_nearest(
                    _als_bytes(pix), w, h, tw, th, ziel) == 0:
                return ziel.raw[:n]
        except Exception:                                # noqa: BLE001
            LOG("libdragend: scharf Verkleinern fehlgeschlagen, "
                "nehme Python")
    return _verkleinern_nearest_py(pix, w, h, tw, th)


def scharf_verkleinern_an():
    """Ist "scharf verkleinern" eingeschaltet?

    Wie fremdquellen_enabled() weiter unten verzoegert geholt UND
    gemerkt: fe/settings.py importiert seinerseits aus fe/art.py, ein
    Import oben im Kopf waere ein Ringschluss. Und die Antwort wird
    je Cover gebraucht - eine Dateiabfrage je Bild waere genau die
    Sorte stiller Kosten, gegen die die Builds 104-110 angegangen
    sind.

    Der Umschalter im Menue verwirft den Merker (siehe
    verkleinern_modus_vergessen())."""
    global _scharf_an
    if _scharf_an is None:
        try:
            from fe.settings import scharf_verkleinern as _schalter
            _scharf_an = bool(_schalter())
        except Exception:                                # noqa: BLE001
            _scharf_an = False
    return _scharf_an


def verkleinern_modus_vergessen():
    """Nach einem Schalterwechsel - danach wird neu nachgesehen."""
    global _scharf_an
    _scharf_an = None


def verkleinern_modus_kuerzel():
    """Ein Zeichen fuer den Cache-Schluessel: "s" scharf, "f" weich.

    DAS IST DER WICHTIGE TEIL DER GANZEN SACHE. Ohne diesen Buchstaben
    im Schluessel wuerde nach dem Umschalten weiterhin die alte
    Miniatur getroffen - das Bild bliebe unveraendert, der Schalter
    schiene kaputt, und genau das haetten wir dann tagelang gesucht.

    Beide Fassungen duerfen nebeneinander im Cache liegen: wer
    zurueckschaltet, hat seine alten Miniaturen sofort wieder da,
    statt sie neu rechnen zu muessen."""
    return "s" if scharf_verkleinern_an() else "f"


def _verkleinern(pix, w, h, tw, th):
    """Verkleinern - weich (Flaechenmittel) oder scharf (Nearest).

    DER EINE EINSTIEG fuer den ganzen Zeichenweg. Vorher riefen zwei
    Stellen _verkleinern_flaechenmittel() direkt; mit zwei Verfahren
    waeren daraus zwei Stellen geworden, an denen man den Schalter
    vergessen kann."""
    if scharf_verkleinern_an():
        return _verkleinern_nearest(pix, w, h, tw, th)
    return _verkleinern_flaechenmittel(pix, w, h, tw, th)


def _hochskalieren(pix, w, h, scale):
    """Verteiler wie oben. Rueckgabe wie die Python-Fassung:
    (breite, hoehe, bytearray)."""
    if _LIB is not None and w > 0 and h > 0 and scale > 0:
        try:
            sw, sh = w * scale, h * scale
            n = sw * sh * 4
            ziel = _ctypes.create_string_buffer(n)
            if _LIB.hochskalieren(_als_bytes(pix), w, h, scale, ziel) == 0:
                return sw, sh, bytearray(ziel.raw[:n])
        except Exception:                                # noqa: BLE001
            LOG("libdragend: Vergroessern fehlgeschlagen, nehme Python")
    return _hochskalieren_py(pix, w, h, scale)


# ADRESSEN, DIE SICH NICHT AENDERN - zwischengespeichert (Build 221).
#
# WARUM: der Bericht vom 29.09. zeigt in Abschnitt I/3, was EIN Sprung
# nach C auf dem DE10-Nano kostet, wenn man die Arbeit wegrechnet: ein
# 3x771-Balken braucht dort 1,142 ms, und gefuellt werden 2314 Punkte.
# Der Sprung selbst ist also rund eine ganze Millisekunde, und ein
# leichter Scrollschritt macht acht bis sechzehn davon.
#
# Auf dem Entwicklungsrechner besteht dieser Grundaufwand zu ueber der
# Haelfte aus diesen zwei Zeilen: from_buffer() und cast() zusammen
# 2,29 Mikrosekunden, mit Zwischenspeicher 0,15. Und es sind IMMER
# dieselben Puffer - der Bildspeicher, die Hintergrundkopie, die mmap.
#
# DIE FALLE, DIE HIER UMGANGEN WIRD: ueber id() allein darf so ein
# Zwischenspeicher nicht gehen. Wird ein bytearray freigegeben, kann ein
# neues dieselbe id bekommen - und dann zeigt der gemerkte Zeiger auf
# fremden Speicher, in den C dann schreibt. Deshalb haelt jeder Eintrag
# eine echte Referenz auf den Puffer: solange er im Speicher steht, kann
# seine id gar nicht neu vergeben werden. Geprueft wird zusaetzlich mit
# "is".
#
# Der Preis dafuer: ein gemerkter Puffer bleibt am Leben und laesst sich
# nicht in der Groesse aendern (BufferError). Beides ist hier
# unschaedlich - es sind langlebige Puffer, und ihre Groesse haengt an
# der Bildschirmaufloesung, die einen neuen Framebuffer baut. Die
# Obergrenze raeumt den alten dann weg.
# BUILD 319: DREI AENDERUNGEN AN DIESEM ZWISCHENSPEICHER, und alle drei
# kommen aus EINER Zaehlung (tools/diag_zeiger.py):
#
#     Ansicht            Zeiger/Schritt   NEU angelegt   geleert
#     Spieleliste Liste       21,5            7,2          1,20
#     Spieleliste Galerie     27,1            7,5          1,25
#     Hauptseite Kachelwand   29,0           13,5          2,25
#     Spieleliste Raster      15,0            0,0          0,00
#
# Der Speicher wurde also in JEDEM Schritt mindestens einmal geleert,
# und sieben bis dreizehn Zeiger wurden je Schritt neu gebaut - in
# jeder Ansicht, die eine Karte mit Schatten zeichnet. Das Raster
# zeichnet keine, und genau dort steht eine Null. Das ist kein
# Messrauschen, das ist Abzaehlen, und es ist geraeteunabhaengig.
#
# DIE URSACHE WAR DIE OBERGRENZE, nicht der Gedanke. Sechs Plaetze
# reichten in Build 221 fuer Bildspeicher, Hintergrundkopie, mmap und
# den Zeichensatz. Seit Build 299 kopiert die Karte aus einer Vorlage, und
# zwar in bis zu VIER Scheiben um das Cover herum - jede Scheibe eine
# eigene memoryview, jede ein eigener Platz. Vier plus drei sind
# sieben, und "voll" hiess hier: ALLES wegwerfen.
#
#   1. Die Karte braucht nur noch EINEN Platz: zeilen_kopieren() nimmt
#      einen Versatz in die Quelle (quell_off), die Scheiben sind
#      damit Zahlen und keine Objekte mehr (fe/framebuffer.py).
#   2. Die Adresse steht als ZAHL im Eintrag, ohne ctypes.cast(). Der
#      Umweg ueber cast() war der teure Teil: gemessen 1,81 gegen 0,46
#      Mikrosekunden je neuem Zeiger. Eine Zahl nimmt c_void_p
#      genauso an.
#   3. bytes gehen DIREKT durch - c_void_p nimmt ein bytes-Objekt
#      selbst an. Vorher: c_char_p() plus cast() bei JEDEM blit eines
#      Covers, 1,00 gegen 0,04 Mikrosekunden.
#
# Die Obergrenze steigt von 6 auf 16 (Build 320: auf 64, siehe unten).
# Geleert wird weiterhin GANZ und
# nicht einzeln, und das ist Absicht: ein gemerkter Puffer bleibt am
# Leben (siehe oben), und nur das Leeren gibt eine verworfene
# Kartenvorlage oder einen alten Bildspeicher wieder frei. Mit einem
# Platz je Vorlage wird die Grenze im Betrieb nicht mehr erreicht -
# und ob das stimmt, zaehlt ZEIGER_STAND mit, den der Bench in
# Abschnitt J je Ansicht ausweist.
#
# BUILD 320: 16 REICHTEN NICHT, und zwar aus einem Grund, den Build 319
# nicht sehen konnte. Die Kachelwand hat bis zu achtzehn Karten, mit
# eigenem Hintergrundbild also achtzehn Vorlagen und achtzehn Zeiger.
# Jetzt 64 - und damit die groessere Zahl nicht heisst "64 verworfene
# Vorlagen bleiben im Speicher stehen", leert der Framebuffer diesen
# Speicher mit, wenn er seine Vorlagen wegwirft (zeiger_leeren()).
_ZEIGER = {}
_ZEIGER_MAX = 64
# [neu angelegt, geleert] - nur Zaehler, niemand entscheidet danach.
ZEIGER_STAND = [0, 0]


def zeiger_leeren():
    """Alle gemerkten Zeiger wegwerfen (Build 320).

    Gerufen vom Framebuffer, wenn er seine Kartenvorlagen leert: jeder
    Eintrag hier haelt seinen Puffer am Leben, eine verworfene Vorlage
    bliebe also stehen, bis dieser Speicher zufaellig selbst
    ueberlaeuft. Das naechste _roh_zeiger() baut, was gebraucht wird,
    neu - das sind dann eine Handvoll, nicht alle."""
    if _ZEIGER:
        _ZEIGER.clear()
        ZEIGER_STAND[1] += 1


def _roh_zeiger(puffer):
    """Adresse des Speichers hinter bytes oder bytearray - OHNE Kopie.

    Rueckgabe: (halter, zeiger). Der Halter muss bis zum Ende des
    C-Aufrufs am Leben bleiben, sonst gibt Python den Puffer frei
    waehrend C noch hineinschreibt. Deshalb wird er mit zurueckgegeben
    und nicht verworfen - eine Zeile, die harmlos aussieht und es nicht
    ist.

    Der Zeiger ist seit Build 319 bei bytes das Objekt selbst und sonst
    eine ZAHL (die Adresse). Beides nimmt ein c_void_p-Parameter an;
    etwas anderes als c_void_p darf damit nicht gefuettert werden."""
    if isinstance(puffer, bytes):
        return puffer, puffer
    schluessel = id(puffer)
    eintrag = _ZEIGER.get(schluessel)
    if eintrag is not None and eintrag[0] is puffer:
        return eintrag[1], eintrag[2]
    halter = (_ctypes.c_char * len(puffer)).from_buffer(puffer)
    eintrag = (puffer, halter, _ctypes.addressof(halter))
    ZEIGER_STAND[0] += 1
    if len(_ZEIGER) >= _ZEIGER_MAX:
        _ZEIGER.clear()
        ZEIGER_STAND[1] += 1
    _ZEIGER[schluessel] = eintrag
    return eintrag[1], eintrag[2]


def rechtecke_kopieren(src, dst, stride, hoehe, grenze, spuren):
    """Mehrere Rechtecke zeilenweise aus src nach dst kopieren.

    Das ist der Rumpf von frontend.py::_restore_spuren() in C. Gemessen
    lag er bei 9-12 ms je Seitenaufbau (von 43-66 ms) - er kopiert
    achtzehn Rechtecke Zeile fuer Zeile, und jede dieser Zeilen kostet
    in Python einen Schnittaufruf.

    spuren ist eine Folge von (x, y, w, h).

    Rueckgabe: True, wenn C es erledigt hat. Bei False hat sich NICHTS
    veraendert und der Aufrufer muss selbst kopieren."""
    if _LIB is None or not spuren:
        return False
    try:
        anzahl = len(spuren)
        # Build 374: in einem Zug gebaut (array statt eines ctypes-Felds,
        # das Wert fuer Wert gesetzt wurde) - beim Schnee liefen hier je
        # Bild ueber hundert Rechtecke durch.
        flach = _array.array("i", itertools.chain.from_iterable(spuren))
        if len(flach) != 4 * anzahl:
            raise ValueError("Rechteck ohne vier Werte")
        _halt_q, zeiger_q = _roh_zeiger(src)
        _halt_z, zeiger_z = _roh_zeiger(dst)
        return _LIB.rechtecke_kopieren(
            zeiger_q, zeiger_z, stride, hoehe, grenze,
            flach.buffer_info()[0], anzahl) == 0
    except Exception:                                    # noqa: BLE001
        LOG("libdragend: Rechtecke kopieren fehlgeschlagen, nehme Python")
        return False


_MASKEN_FELD = {}


def rechtecke_maske(src, dst, stride, hoehe, grenze, rechtecke, maske):
    """Rechtecke kopieren UND dabei die Lochmaske anwenden.

    `maske` ist (breite, hoehe, faktoren) - die Faktoren in Sechzehnteln
    aus fe/masken.py. Rueckgabe True, wenn C es erledigt hat; bei False
    hat sich NICHTS veraendert, und der Aufrufer muss ohne Maske
    kopieren (das sieht dann aus wie vorher, nur ohne Effekt - besser
    als ein schwarzes Bild)."""
    if _LIB is None or not _HAT_MASKE or not rechtecke or not maske:
        return False
    try:
        mb, mh, faktoren = maske[0], maske[1], maske[2]
        anzahl = len(rechtecke)
        flach = (_ctypes.c_int * (4 * anzahl))()
        i = 0
        for x, y, w, h in rechtecke:
            flach[i] = x; flach[i + 1] = y
            flach[i + 2] = w; flach[i + 3] = h
            i += 4
        # Die Faktorentabelle aendert sich nur beim Umschalten der
        # Maske - sie wird deshalb gemerkt und nicht je Bild neu
        # gebaut (dieselbe Ueberlegung wie bei _FELDER in Build 221).
        schluessel = id(faktoren)
        feld = _MASKEN_FELD.get(schluessel)
        if feld is None or feld[0] is not faktoren:
            tab = (_ctypes.c_int * len(faktoren))(*faktoren)
            feld = (faktoren, tab)
            _MASKEN_FELD.clear()
            _MASKEN_FELD[schluessel] = feld
        _halt_q, zeiger_q = _roh_zeiger(src)
        _halt_z, zeiger_z = _roh_zeiger(dst)
        return _LIB.rechtecke_maske(zeiger_q, zeiger_z, stride, hoehe,
                                    grenze, flach, anzahl, feld[1],
                                    mb, mh) == 0
    except Exception:                                    # noqa: BLE001
        LOG("libdragend: Maske fehlgeschlagen, kopiere ohne")
        return False


def zeilen_kopieren(dst, dst_stride, src, src_stride, x, y, breite, hoehe,
                    quell_off=0):
    """Ein dicht gepacktes Bild (oder einen Textstreifen) zeilenweise in
    den Puffer kopieren - QUELLE UND ZIEL HABEN VERSCHIEDENE
    Schrittweiten.

    Genau das kann rechtecke_kopieren() nicht: dort sind beide Puffer
    gleich gerastert. Ein dekodiertes Cover liegt aber dicht gepackt
    (Breite * 4), ein fertiger Textstreifen ebenso - beide hatten
    deshalb bis Build 225 eine Python-Schleife ueber die Bildzeilen.

    `breite` ist in BYTE, nicht in Bildpunkten. Rueckgabe True, wenn C
    es erledigt hat; bei False hat sich nichts veraendert und der
    Aufrufer muss selbst kopieren.

    quell_off (Build 319): ab welchem BYTE der Quelle gelesen wird.
    Vorher musste, wer mitten aus einem Puffer kopieren wollte, eine
    memoryview mit Versatz schneiden - und jede davon belegte einen
    eigenen Platz im Zeigerspeicher (siehe _roh_zeiger). Die Grenze
    der Quelle wird um denselben Betrag gekuerzt; C prueft sie wie
    bisher und kopiert im Zweifel weniger Zeilen, nie mehr."""
    if _LIB is None or not _HAT_ZEILEN:
        return False
    if breite <= 0 or hoehe <= 0 or x < 0 or y < 0:
        return False
    try:
        _halt_d, zeiger_d = _roh_zeiger(dst)
        _halt_q, zeiger_q = _roh_zeiger(src)
        grenze_q = len(src)
        if quell_off:
            if quell_off < 0 or quell_off >= grenze_q:
                return False
            if not isinstance(zeiger_q, int):
                # bytes mit Versatz: selten, also der ausfuehrliche Weg.
                _halt_q = _ctypes.c_char_p(src)
                zeiger_q = _ctypes.cast(_halt_q, _ctypes.c_void_p).value
            zeiger_q += quell_off
            grenze_q -= quell_off
        return _LIB.zeilen_kopieren(zeiger_d, dst_stride, len(dst),
                                    zeiger_q, src_stride, grenze_q,
                                    x, y, breite, hoehe) == 0
    except Exception:                                    # noqa: BLE001
        LOG("libdragend: Zeilen kopieren fehlgeschlagen, nehme Python")
        return False


# ---------------------------------------------------------------------
# EIN ZEICHENSCHRITT, EIN AUFTRAG (Build 445) - siehe c/dragend.c und
# Framebuffer.sammler in fe/framebuffer.py.
# ---------------------------------------------------------------------
_BYTES_KOPF = bytes.__basicsize__ - 1      # Abstand Objekt -> Inhalt


def _bytes_adresse(b):
    """Die Adresse des Inhalts eines bytes-Objekts - ohne ctypes.cast(),
    das kostet auf dem Geraet je Aufruf mehr als der ganze Auftrag."""
    return id(b) + _BYTES_KOPF


def _bytes_adresse_stimmt():
    """Einmal beim Laden: liegt der Inhalt wirklich dort? Sonst gibt es
    das Sammeln nicht (ein anderer Python als CPython)."""
    try:
        probe = b"Dragend 445"
        return _ctypes.cast(_ctypes.c_char_p(probe),
                            _ctypes.c_void_p).value == _bytes_adresse(probe)
    except Exception:                                    # noqa: BLE001
        return False


def auftraege_da():
    """Kann die geladene libdragend Zeichenschritte am Stueck?"""
    return _LIB is not None and _HAT_AUFTRAG and _bytes_adresse_stimmt()


def puffer_adresse(puffer):
    """Die Adresse eines bytes/bytearray/mmap als Zahl - oder None, wenn
    es sie so nicht gibt. Wer sie weitergibt, muss den Puffer festhalten."""
    if type(puffer) is bytes:
        return _bytes_adresse(puffer)
    if not isinstance(puffer, bytearray):
        return None
    try:
        return _roh_zeiger(puffer)[1]
    except (TypeError, ValueError, BufferError):
        return None


def auftraege_ausfuehren(dst, stride, hoehe, breite, auftraege, schirm=None,
                         flips=()):
    """Eine Liste gesammelter Auftraege (array "q", neun Werte je Auftrag)
    in den Puffer dst zeichnen und danach die Rechtecke `flips` auf den
    Schirm bringen. True, wenn C es erledigt hat."""
    if _LIB is None or not _HAT_AUFTRAG:
        return False
    try:
        flach = _array.array("i", itertools.chain.from_iterable(flips))
        _halt_d, zeiger_d = _roh_zeiger(dst)
        zeiger_s = _roh_zeiger(schirm)[1] if schirm is not None else None
        return _LIB.auftraege_ausfuehren(
            zeiger_d, stride, hoehe, breite, len(dst),
            auftraege.buffer_info()[0], len(auftraege) // 9,
            zeiger_s, flach.buffer_info()[0] if flips else None,
            len(flach) // 4) == 0
    except Exception:                                    # noqa: BLE001
        LOG("libdragend: Auftrag fehlgeschlagen:\n" + traceback.format_exc())
        return False


_TEXTFELD = [None]          # ein wiederverwendetes ctypes-Feld, siehe unten


def texte_zeichnen(dst, stride, grenze, breite, hoehe, glyphen, auftraege):
    """Mehrere Textzeilen in EINEM Sprung nach C zeichnen.

    `glyphen` sind die acht Schriftbytes je Zeichen, hintereinander;
    `auftraege` eine Folge von (x, y, glyph_off, zeichen, scale, fg, bg),
    wobei glyph_off in ZEICHEN zaehlt und fg/bg die vier Bytes eines
    Bildpunktes als 32-Bit-Wert sind (wie bei rechtecke_farben).

    WARUM EINE LISTE UND NICHT EINE ZEILE: ein Sprung nach C kostet auf
    dem DE10-Nano rund eine Millisekunde (Build 221). Acht Datenzeilen
    einzeln waeren acht Millisekunden allein an Aufrufen.

    Rueckgabe True, wenn C es erledigt hat. Bei False hat sich NICHTS
    veraendert und der Aufrufer muss selbst zeichnen."""
    if _LIB is None or not _HAT_TEXT or not auftraege:
        return False
    try:
        anzahl = len(auftraege)
        n = 7 * anzahl
        # Das Feld wird wiederverwendet, solange es gross genug ist -
        # beim Scrollen kommt hier je Schritt derselbe Bund an, und ein
        # frisches ctypes-Feld je Aufruf waere genau die Python-Arbeit,
        # die wir loswerden wollen (dieselbe Ueberlegung wie bei
        # _FELDER in Build 221, nur ohne Schluessel: der Inhalt wechselt
        # ja, nur die Groesse nicht).
        feld = _TEXTFELD[0]
        if feld is None or len(feld) < n:
            feld = (_ctypes.c_int * max(n, 64))()
            _TEXTFELD[0] = feld
        i = 0
        for x, y, goff, zeichen, scale, fg, bg in auftraege:
            feld[i] = x; feld[i + 1] = y; feld[i + 2] = goff
            feld[i + 3] = zeichen; feld[i + 4] = scale
            feld[i + 5] = fg; feld[i + 6] = bg
            i += 7
        _halt_z, zeiger_z = _roh_zeiger(dst)
        _halt_g, zeiger_g = _roh_zeiger(glyphen)
        return _LIB.texte_zeichnen(zeiger_z, stride, grenze, breite, hoehe,
                                   zeiger_g, len(glyphen),
                                   feld, anzahl) == 0
    except Exception:                                    # noqa: BLE001
        LOG("libdragend: Text zeichnen fehlgeschlagen, nehme Python")
        return False


_FELDER = {}
_FELDER_MAX = 64


def rechtecke_farben(dst, stride, hoehe, grenze, rechtecke):
    """Mehrere Rechtecke mit je EINER Farbe fuellen - der Rumpf von
    fb.rect() und der Karte mit Schatten in C.

    rechtecke ist eine Folge von (x, y, w, h, farbe); farbe sind die vier
    Bytes eines Bildpunktes als 32-Bit-Wert (siehe Framebuffer._farbwert,
    beide Ziele sind little-endian).

    Rueckgabe: True, wenn C es erledigt hat. Bei False hat sich NICHTS
    veraendert und der Aufrufer muss selbst fuellen - das ist der Fall
    ohne libdragend und mit einer Fassung vor Version 5."""
    if _LIB is None or not _HAT_FARBEN or not rechtecke:
        return False
    try:
        anzahl = len(rechtecke)
        # DIESELBEN RECHTECKE WIE EBEN? Dann steht das ctypes-Feld schon
        # fertig da (Build 221). Beim Scrollen ist das der Normalfall und
        # nicht die Ausnahme: die Boxart-Karte, der Kachelrahmen und der
        # Platzhalter liegen bei jedem Schritt an derselben Stelle, in
        # derselben Farbe. Gebaut wird das Feld sonst mit einer
        # Python-Schleife je Rechteck - bei einer echten Eckenrundung
        # sind das rund 160 Stueck, auf dem Geraet also Millisekunden.
        # C liest nur daraus, nie hinein; ein fertiges Feld
        # wiederzuverwenden ist deshalb unbedenklich.
        schluessel = tuple(rechtecke)
        flach = _FELDER.get(schluessel)
        if flach is not None:
            _halt, zeiger = _roh_zeiger(dst)
            return _LIB.rechtecke_farben(
                zeiger, stride, hoehe, grenze, flach, anzahl) == 0
        flach = (_ctypes.c_int * (5 * anzahl))()
        i = 0
        for x, y, w, h, farbe in rechtecke:
            flach[i] = x
            flach[i + 1] = y
            flach[i + 2] = w
            flach[i + 3] = h
            # DER FARBWERT MUSS BITGENAU DURCH, alle 32. px() setzt das
            # vierte Byte heute auf 0, der Wert bliebe also ohnehin unter
            # 2^31 - aber darauf soll hier nichts beruhen: waere es
            # einmal anders, muesste ein OverflowError kommen und nicht
            # eine leise falsche Farbe. Deshalb wird umgerechnet und
            # nicht maskiert.
            flach[i + 4] = (farbe - 0x100000000
                            if farbe >= 0x80000000 else farbe)
            i += 5
        if len(_FELDER) >= _FELDER_MAX:
            _FELDER.clear()
        _FELDER[schluessel] = flach
        _halt, zeiger = _roh_zeiger(dst)
        return _LIB.rechtecke_farben(
            zeiger, stride, hoehe, grenze, flach, anzahl) == 0
    except Exception:                                    # noqa: BLE001
        LOG("libdragend: Flaechen fuellen fehlgeschlagen, nehme Python")
        return False


def fremd_zaehlen(mm, buf, stride, zeilen, breite4, hell=0x40, dunkel=0x40):
    """Bildpunkte, die auf dem Schirm hell und im Puffer dunkel sind.

    Liefert die Zahl oder None, wenn C nicht da ist - dann muss der
    Aufrufer selbst zaehlen (frontend.py::_fremdausgabe_zaehlen_py())."""
    if _LIB is None:
        return None
    try:
        _halt_m, zeiger_m = _roh_zeiger(mm)
        _halt_b, zeiger_b = _roh_zeiger(buf)
        erg = _LIB.fremd_zaehlen(zeiger_m, zeiger_b, stride, zeilen,
                                 breite4, hell, dunkel)
    except Exception:                                    # noqa: BLE001
        LOG("libdragend: fremd_zaehlen fehlgeschlagen, nehme Python")
        return None
    if erg < 0:
        return None
    return erg


def wirbel_da():
    """Kann C den Wirbel der Zeitmaschine zeichnen (Build 352)?"""
    return _LIB is not None and _HAT_WIRBEL


def wirbel_zeichnen(buf, stride, breite, hoehe, t_ms, blitz=0):
    """Den Wirbel in den Bildpuffer zeichnen (c/dragend.c). True, wenn
    C es getan hat; bei False ist NICHTS veraendert und der Aufrufer
    zeichnet den Ringtunnel selbst."""
    if not wirbel_da():
        return False
    try:
        _halt, zeiger = _roh_zeiger(buf)
        return _LIB.wirbel_zeichnen(zeiger, stride, len(buf), breite, hoehe,
                                    int(t_ms), int(blitz)) == 0
    except Exception:                                    # noqa: BLE001
        LOG("libdragend: wirbel_zeichnen fehlgeschlagen, nehme Python")
        return False


def wirbel_freigeben():
    """Die Tabelle des Wirbels zurueckgeben (rund 1,4 MB bei 720p)."""
    if not wirbel_da():
        return
    try:
        _LIB.wirbel_freigeben()
    except Exception:                                    # noqa: BLE001
        pass


_addiere = operator.add
_ganzzahlig = operator.floordiv


def _verkleinern_flaechenmittel_py(pix, w, h, tw, th):
    """Bild auf tw x th verkleinern, indem ueber die zusammenfallenden
    Quellpixel GEMITTELT wird (Kastenfilter).

    WARUM (Nutzer-Rueckmeldung: "auf halb und viertel sehen die Boxarts
    verpixelt aus"): das bisherige Verfahren war Nearest-Neighbor - es
    hat schlicht Bildzeilen und -spalten WEGGEWORFEN. Bei Fotos, und
    Boxart ist Foto-artig, erzeugt das genau den ausgefransten,
    "verpixelten" Eindruck: feine Strukturen fallen je nach Rasterlage
    mal ganz weg, mal bleiben sie hart stehen. Wird das Ergebnis danach
    noch von der Hardware vergroessert (kleinerer Framebuffer), faellt
    es doppelt auf.

    Aufgefallen ist es erst mit dem Menuepunkt "Menue-Aufloesung":
    bei voller Aufloesung ist die Cover-Flaeche groesser als ein
    uebliches Cover, es wird also gar nicht verkleinert - der Mangel
    konnte dort nie sichtbar werden.

    ZUR LAUFZEIT (ehrlich benannt, gemessen): das Mitteln ist rund
    zehnmal so teuer wie das blosse Wegwerfen - auf dieser Sandbox
    135 ms statt 11 ms fuer ein 600x800-Cover, auf der schwaecheren
    MiSTer-CPU entsprechend mehr. Das faellt aber NUR beim allerersten
    Betrachten eines Covers in einer bestimmten Groesse an:
      - waehrend aktiven Scrollens wird ohnehin nicht skaliert
        (siehe _defer_uncached weiter unten),
      - das Ergebnis landet im Festplatten-Cache und wird danach nur
        noch gelesen.
    Bewusst kein numpy o.ae. - das Frontend bleibt abhaengigkeitsfrei.

    UMSETZUNG: getrennt nach Achsen. Es wird immer nur EINE Zielzeile
    im Speicher gehalten (kein kompletter Zwischenpuffer) - auf einem
    Geraet mit ~1 GB RAM und HD-Covern ein bewusster Verzicht.

    UMGEBAUT (Build 118). Nach Build 115/116 war dieses Verkleinern der
    ganze Rest: vom kalten Cover auf HDMI entfielen 97 von 101 ms
    darauf. Gemessen steckten 73 % davon in der inneren Summenschleife,
    19 % in den Divisionen.

    Zwei Aenderungen, beide bitgenau ergebnisgleich (nachgewiesen in
    tools/test_verkleinern.py ueber Zufallsgroessen):

    1. EIN SCHNELLER WEG fuer den Fall, dass jede Zielspalte aus
       hoechstens ZWEI Quellspalten entsteht - also fuer jede
       Verkleinerung schwaecher als 3:1. Genau das ist der HDMI-Fall
       (424x768 in einen 360x420-Kasten sind Faktor 1,8). Dort kostete
       ein sum() auf einem Ausschnitt von zwei Werten mehr als die zwei
       Werte selbst: der Ausschnitt muss angelegt, der Aufruf gemacht
       werden. Jetzt werden die beiden Quellwerte direkt adressiert.
       Gemessen 99 -> 46 ms.

    2. Auch der allgemeine Weg arbeitet jetzt auf KANALEBENEN
       (row[0::4] einmal je Zeile) statt auf Ausschnitten mit
       Schrittweite 4, und die Zielzeile wird per Ausschnitt-Zuweisung
       gesetzt statt Bildpunkt fuer Bildpunkt. Gemessen rund 10 %
       weniger, quer ueber alle Verkleinerungsfaktoren.

    Bewusst kein numpy o.ae. - das Frontend bleibt abhaengigkeitsfrei."""
    if tw <= 0 or th <= 0 or w <= 0 or h <= 0:
        return None
    # Quell-Spaltenbereich je Zielspalte, einmal vorab.
    grenzen = []
    nx = []
    for x in range(tw):
        a = int(x * w / tw)
        b = max(a + 1, int((x + 1) * w / tw))
        grenzen.append((a, b))
        nx.append(b - a)
    rw = w * 4
    ro = tw * 4
    out = bytearray(tw * th * 4)
    ziel = memoryview(out)
    schmal = max(nx) <= 2

    if schmal:
        # Zwei feste Quellspalten je Zielspalte. Bei einer Ein-Pixel-
        # Gruppe zeigen beide auf denselben Wert - er zaehlt dann
        # doppelt, weshalb der Teiler unten ebenfalls verdoppelt wird.
        # Das ist billiger als eine Fallunterscheidung im inneren
        # Durchlauf, und das Ergebnis ist dasselbe.
        paare = [(a, b - 1) for a, b in grenzen]
        gewicht = [2 if v == 1 else v for v in nx]
    else:
        paare = None
        gewicht = nx

    for ty in range(th):
        y0 = int(ty * h / th)
        y1 = max(y0 + 1, int((ty + 1) * h / th))
        n = y1 - y0
        teiler = [v * n for v in gewicht]
        acc = None
        for y in range(y0, y1):
            row = pix[y * rw:(y + 1) * rw]
            if schmal:
                cur = [[e[i] + e[j] for i, j in paare]
                       for e in (row[0::4], row[1::4], row[2::4])]
            else:
                cur = [[sum(e[a:b]) for a, b in grenzen]
                       for e in (row[0::4], row[1::4], row[2::4])]
            if acc is None:
                acc = cur
            else:
                acc = [list(map(_addiere, p, q)) for p, q in zip(acc, cur)]
        zeile = ziel[ty * ro:(ty + 1) * ro]
        for k in (0, 1, 2):
            zeile[k::4] = bytes(map(_ganzzahlig, acc[k], teiler))
    return bytes(out)


def _thumb_cache_path(key):
    """Ablageort einer Miniatur: <cache>/<modus>/<2 Zeichen>/<schluessel>.art

    Die Zwischenebene aus den ersten zwei Zeichen des (hexadezimalen)
    Schluessels verteilt die Dateien auf 256 Unterordner - siehe
    Begruendung bei THUMB_CACHE_BASE."""
    return os.path.join(THUMB_CACHE_DIR, key[:2], key + ".art")

# ----------------------------------------------------------------------------
# DIE UHR, DIE NACH DEM START SPRINGT
# ----------------------------------------------------------------------------
# BUGFIX (Build 84, Nutzer-Rueckmeldung - und der entscheidende Hinweis
# kam von ihm selbst: "wenn das an der Uhr liegt, die aktualisiert sich
# ja immer erst nach ein paar Sekunden. Ich starte das Frontend, dann
# steht da 1.00, dann nach ein paar Sekunden springt sie auf die
# tatsaechliche Uhrzeit").
#
# Der MiSTer hat keine batteriegepufferte Uhr. Nach dem Einschalten
# steht sie auf 01:00; ein paar Sekunden spaeter setzt der
# NTP-Hintergrundthread sie auf die echte Zeit - im gemeldeten Fall ein
# Sprung um fast ZWOELF Stunden nach vorn.
#
# Die Verdraengung unten benutzt die Aenderungszeit der Cache-Datei als
# "zuletzt benutzt"-Marke. Damit passierte Folgendes:
#
#   1. Das Frontend liest beim Start alle Kategorie-Logos aus dem Cache
#      und stempelt sie per os.utime mit der FALSCHEN Zeit (01:00).
#   2. Sekunden spaeter springt die Uhr auf 12:48.
#   3. Damit liegen ausgerechnet die eben erst gelesenen Logos rund zwoelf
#      Stunden in der Vergangenheit - sie sind schlagartig die aeltesten
#      Dateien im ganzen Zwischenspeicher.
#   4. Ist der Cache voll, verdraengt der naechste Schreibvorgang genau
#      sie.
#
# Ergebnis: die Logos flogen raus, WEIL sie gerade benutzt wurden - die
# Umkehrung dessen, was eine Verdraengung tun soll. Im Log des Nutzers
# steht beides Sekunden auseinander: erst "THUMB_CACHE Treffer: 6.3ms
# (ATARI2600.art)", dann "PERF cover: 1732 ms (ATARI2600.art)".
#
# Deshalb: solange die Uhr nicht nachweislich steht, wird KEINE
# Aenderungszeit gesetzt (die Datei behaelt ihre alte, richtige Marke).
# Die in dieser Zeit beruehrten Dateien werden gemerkt und nachgeholt,
# sobald die Uhr steht - siehe uhr_ist_gestellt().
_uhr_verlaesslich = False
_vor_uhrstellung_beruehrt = []
_VOR_UHRSTELLUNG_MAX = 500      # Notbremse, falls die Uhr nie gestellt wird


def uhr_ist_gestellt():
    """Meldet, dass die Systemuhr jetzt stimmt (aufgerufen von
    fe/timekeeping.py nach einer erfolgreichen NTP-Synchronisierung).

    Holt fuer alle seit dem Start beruehrten Cache-Dateien die
    "zuletzt benutzt"-Marke nach. Ohne das behielten genau die Dateien,
    die beim Start gebraucht wurden, eine Marke aus der Zeit VOR dem
    Sprung - und waeren weiterhin die ersten Verdraengungsopfer, nur aus
    dem umgekehrten Grund."""
    global _uhr_verlaesslich, _vor_uhrstellung_beruehrt
    _uhr_verlaesslich = True
    nachzuholen, _vor_uhrstellung_beruehrt = _vor_uhrstellung_beruehrt, []
    geholt = 0
    for cpath in nachzuholen:
        try:
            os.utime(cpath, None)
            geholt += 1
        except OSError:
            pass
    if geholt:
        LOG("THUMB_CACHE: %d beim Start gelesene Eintraege auf die jetzt "
            "richtige Uhrzeit gesetzt" % geholt)


# Was noch auf seine "zuletzt benutzt"-Marke wartet. Eine geordnete
# Abbildung Pfad -> None, damit derselbe Pfad nur EINMAL darin steht und
# die Reihenfolge trotzdem erhalten bleibt (dict ist seit Python 3.7
# geordnet).
_marken_offen = {}
_MARKEN_OFFEN_MAX = 4000
_marken_je_durchgang = 40


def _benutzt_vermerken(cpath):
    """Vormerken, dass dieser Cache-Eintrag benutzt wurde.

    GEAENDERT (Build 212): hier wird NICHTS mehr auf die Karte
    geschrieben. Vorher stand an dieser Stelle ein os.utime() je
    Cache-Treffer - bei einer Rasterseite mit 21 Kacheln also 21
    Metadaten-Schreibvorgaenge je Seitenaufbau, mitten im Scrollen, auf
    dieselbe Karte, von der gleichzeitig die Miniaturen gelesen werden.

    EHRLICH ZUM GEWINN, denn die Messung dazu steht schon in diesem
    Projekt (Build 74, auf dem Geraet des Nutzers, siehe
    _thumb_cache_evict_if_needed()):

        lesen     Schnitt 11.2 ms, max 26 ms
        entpacken Schnitt  1.3 ms, max  2 ms
        utime     Schnitt  0.1 ms, max  0 ms

    Ein utime kostet also 0,1 ms. Bei 21 Kacheln sind das 2 ms von rund
    227 ms Seitenaufbau - der Zeitgewinn ist NICHT der Grund fuer
    diesen Umbau, und wer ihn als solchen verkauft, hat die eigene
    Messung nicht gelesen. Der Grund ist der andere: Schreibzugriffe auf
    die Karte, die auch die ROMs des Nutzers traegt, waehrend gescrollt
    wird - Verschleiss und Schreib-Konkurrenz. Beides kostet nichts,
    wenn es in den Stillstand verschoben wird.

    Die Verdraengung braucht die Marken weiterhin (sie geht nach
    Aenderungszeit, siehe _thumb_cache_evict_if_needed()) - deshalb
    werden sie nachgeholt und nicht weggelassen:
    marken_nachziehen() im Leerlaufzweig der Hauptschleife, und
    ausserdem einmal vollstaendig unmittelbar VOR jeder Verdraengung.

    Der Weg war ohnehin schon da: fuer den Fall "Uhr steht noch nicht"
    gibt es diese Nachhol-Liste seit Build 91 (siehe
    uhr_ist_gestellt()). Jetzt laeuft ALLES darueber."""
    if len(_marken_offen) < _MARKEN_OFFEN_MAX:
        _marken_offen[cpath] = None
    if not _uhr_verlaesslich:
        # Zusaetzlich in die alte Liste: dort wird ausdruecklich bei der
        # Uhrstellung nachgeholt, und zwar auch dann, wenn der Eintrag
        # bis dahin schon aus _marken_offen abgearbeitet wurde (mit der
        # dann noch falschen Uhrzeit).
        if len(_vor_uhrstellung_beruehrt) < _VOR_UHRSTELLUNG_MAX:
            _vor_uhrstellung_beruehrt.append(cpath)


def marken_offen():
    """Wieviele "zuletzt benutzt"-Marken noch aussteheh - fuer Bench
    und Test."""
    return len(_marken_offen)


def marken_nachziehen(hoechstens=None):
    """Ein paar der vorgemerkten Marken auf die Karte schreiben.

    Wird im LEERLAUF gerufen (siehe Aufrufstelle in frontend.py), also
    genau dann, wenn die Karte nichts anderes zu tun hat. Portionsweise,
    damit auch ein grosser Rueckstand keinen langen Schreibstoss
    erzeugt: bei 0,1 ms je Marke sind 40 Stueck rund 4 ms.

    Solange die Uhr nicht steht, wird NICHTS geschrieben - eine Marke
    mit falscher Uhrzeit ist schlimmer als keine (siehe den
    Kommentarblock bei _uhr_verlaesslich).

    Rueckgabe: Zahl der geschriebenen Marken."""
    if not _uhr_verlaesslich or not _marken_offen:
        return 0
    if hoechstens is None:
        hoechstens = _marken_je_durchgang
    geschrieben = 0
    while _marken_offen and geschrieben < hoechstens:
        cpath, _ = _marken_offen.popitem()
        try:
            os.utime(cpath, None)
            geschrieben += 1
        except OSError:
            pass
    return geschrieben


# NEU (Build 128): die Antwort "das Original passt, wie es ist".
#
# WARUM ES DAS GIBT. Bis Build 127 legte der Passt-genau-Fall eine
# vollstaendige KOPIE des dekodierten Originals auf der Karte ab (siehe
# die Begruendung von Build 92 in _get_scaled_impl()). Die Absicht war
# richtig - ohne Eintrag meldet thumb_cache_has() fuer immer "nicht da"
# -, der Preis war es nicht. Nachgemessen bei einem 600x800-Cover im
# HDMI-Listenkasten (733x909):
#
#     Cache-Datei                548 KB
#     Cache lesen + entpacken    5.9 ms
#     Original-PNG dekodieren    4.8 ms
#
# Die gespeicherte Miniatur war also GROESSER als das Original und
# gleichzeitig LANGSAMER als es einfach neu zu dekodieren. Ein halbes
# Megabyte SD-Karte, um nichts zu sparen.
#
# Beim Nutzer, der das aufgebracht hat: 28517 Cover, 9.8 GB
# Zwischenspeicher bei erst zwei Dritteln der Arbeit. Dieser eine Fall
# war der groesste Posten darin.
#
# Jetzt steht dort eine acht Byte lange Marke. thumb_cache_has() sagt
# weiterhin "da" (das war der ganze Zweck), "Miniaturen vorbereiten"
# hakt das Cover ab, und der Zeichenpfad dekodiert das Original - was
# er nach der Messung oben ohnehin lieber tut.
ORIGINAL_PASST = "original_passt"

_MARKE = b"ARTO"


def _thumb_cache_get(path, w, h, nachziehen_erlaubt=False, nein_gilt=True):
    """Liefert (breite, hoehe, pixelbytes) bei einem Treffer, sonst
    None. Vermerkt bei einem Treffer die Benutzung (dient als einfacher,
    robuster "zuletzt benutzt"-Zeitstempel fuer die Verdraengung weiter
    unten - keine separate Indexdatei noetig, die nach einem
    Absturz/Stromausfall inkonsistent werden koennte).

    Sonderfall seit Build 128: liegt dort die Marke ORIGINAL_PASST (acht
    Byte statt einer halben Megabyte-Kopie), wird genau diese Zeichen-
    kette zurueckgegeben. Jeder Aufrufer muss sie von einem echten
    Bild-Treffer unterscheiden - siehe den Kommentarblock bei
    ORIGINAL_PASST."""
    cpath = _thumb_cache_path(_thumb_cache_key(path, w, h))
    # DAS GEMERKTE NEIN (Build 222): fehlt die Datei, muss nicht bei
    # jedem Schritt erneut danach gegriffen werden. Siehe
    # negativ_vergessen() - beim Stillstand wird neu nachgesehen.
    #
    # nein_gilt=False SCHALTET ES AB, und dafuer gibt es genau einen
    # Grund: wir WARTEN auf den Arbeitsprozess, der diese Datei gerade
    # schreibt. Sein Ergebnis entsteht in einem anderen Prozess, unser
    # Nein kann davon nichts wissen - und bliebe es stehen, taeuchte das
    # Cover nie auf. Genau das haben tools/test_kaltes_cover.py und
    # test_cover_prewarm.py beim Bauen gemeldet, bevor diese Zeile hier
    # stand. Der haeufige Fall (es gibt ueberhaupt kein Cover) wartet auf
    # niemanden und behaelt die Ersparnis.
    if nein_gilt and cpath in _thumb_fehlt:
        return None
    # BUILD 201: EIN read() statt drei.
    #
    # Im Profil des Nutzers standen "3 x read()" mit zusammen 66 ms. Die
    # Datei wurde in Haeppchen gelesen (Kopf, Masse, Rest), und jeder
    # Zugriff auf die SD-Karte kostet einzeln. Sie ist ohnehin komplett
    # noetig - also in einem Zug.
    try:
        with open(cpath, "rb") as f:
            rohdaten = f.read()
    except FileNotFoundError:
        _nein_platz_schaffen()                           # Build 298
        _thumb_fehlt.add(cpath)
        return None
    except OSError:
        return None
    if len(rohdaten) < 8:
        return None
    kopf = rohdaten[:4]
    if kopf == _MARKE:
        _benutzt_vermerken(cpath)
        return ORIGINAL_PASST
    try:
        tw, th = struct.unpack("<HH", rohdaten[4:8])
        # Build 320: ein Blick statt einer Kopie. rohdaten[8:] hat die
        # ganze Datei noch einmal kopiert - bei einer Miniatur der
        # Listenansicht ein gutes Megabyte, und zwar mit gehaltener
        # GIL. zlib nimmt einen memoryview genauso; der JPEG-Weg
        # bekommt weiter echte bytes.
        if kopf == _KOPF_ART:
            nutzlast = memoryview(rohdaten)[8:]
        else:
            nutzlast = rohdaten[8:]
        if kopf == _KOPF_JPG:
            erg = _jpeg_auspacken(nutzlast)
            if erg is None:
                return None
            jb, jh, pix = erg
            # Die Masse stehen im Kopf UND stecken im JPEG. Stimmen sie
            # nicht ueberein, ist die Datei nicht die, fuer die wir sie
            # halten - dann lieber neu rechnen als ein falsch grosses
            # Bild in den Zeichenweg geben.
            if (jb, jh) != (tw, th):
                return None
        elif kopf == _KOPF_ART:
            pix = zlib.decompress(nutzlast)
        else:
            return None
        if len(pix) != tw * th * 4:
            return None
    except (struct.error, zlib.error, ValueError):
        return None
    _benutzt_vermerken(cpath)
    if kopf == _KOPF_ART and nachziehen_erlaubt:
        # Alte Fassung gelesen - beim naechsten Mal soll es schneller
        # gehen. Siehe _thumb_als_jpg_nachziehen(): nebenher, gedrosselt,
        # und NUR wenn der Aufrufer es erlaubt (Build 203).
        _thumb_als_jpg_nachziehen(path, w, h, tw, th, pix, len(nutzlast))
    return (tw, th, pix)


def _thumb_cache_put_marke(path, w, h):
    """Die Marke "das Original passt, wie es ist" ablegen - acht Byte
    statt einer Kopie. Siehe den Kommentarblock bei ORIGINAL_PASST.

    Geschrieben wird wie jede Cache-Datei ueber .tmp + os.replace(),
    damit ein Abbruch mittendrin keine halbe Datei hinterlaesst."""
    try:
        cpath = _thumb_cache_path(_thumb_cache_key(path, w, h))
        os.makedirs(os.path.dirname(cpath), exist_ok=True)
        tmp = cpath + ".tmp%d_%d" % (os.getpid(), threading.get_ident())
        with open(tmp, "wb") as f:
            f.write(_MARKE + struct.pack("<HH", 0, 0))
        os.replace(tmp, cpath)
        # Ab jetzt ist sie da - ein frueher gemerktes "fehlt" waere
        # falsch (Build 222).
        _thumb_fehlt.discard(cpath)
    except OSError as e:
        LOG("THUMB_CACHE Schreibfehler (%s): %s" % (os.path.basename(path), e))
        return
    if not _uhr_verlaesslich and len(_vor_uhrstellung_beruehrt) < _VOR_UHRSTELLUNG_MAX:
        _vor_uhrstellung_beruehrt.append(cpath)
    _thumb_cache_evict_if_needed()

def thumb_cache_lesen(path, w, h):
    """Oeffentlicher Eingang zu _thumb_cache_get() (Build 125).

    Gibt es, damit der Nachlade-Thread (fe/nachladen.py) eine fertige
    Miniatur von der Karte holen kann, ohne dass dieses Modul den
    privaten Namen exportieren muss - und damit in einem Test eine
    Attrappe an dieselbe Stelle passt.

    Die Marke ORIGINAL_PASST (Build 128) wird hier zu None: der
    Nachlader soll Bilder in den Arbeitsspeicher holen, und eine Marke
    ist kein Bild. Der Zeichenpfad dekodiert das Original dann selbst -
    nachgemessen billiger, als die frueher dort abgelegte Kopie zu lesen
    (4.8 gegen 5.9 ms), es geht also nichts verloren."""
    ergebnis = _thumb_cache_get(path, w, h)
    if ergebnis is ORIGINAL_PASST:
        return None
    return ergebnis


def _thumb_cache_put(path, w, h, tw, th, pix):
    """Speichert eine FRISCH vom Original berechnete Miniatur. Ueber
    eine temporaere Datei + os.replace() geschrieben (atomar) - ein
    Stromausfall/Absturz mitten im Schreiben kann so keine halb
    geschriebene, kaputte Cache-Datei hinterlassen.

    GEAENDERT (Nutzerwunsch: "Performance auf echter Hardware messen") -
    ein Schreibfehler wurde bisher STUMM verschluckt (nur "except
    OSError: return", keine Protokollierung). Auf einem echten Geraet
    koennte z.B. ein Rechte- oder Speicherplatzproblem den Cache
    dadurch dauerhaft wirkungslos machen, OHNE dass irgendwo im Log
    ein Hinweis darauf zu finden waere - genau die Art von stillem
    Fehler, die die Frage "warum wird es nicht schneller?" unbeant-
    wortet laesst. Jetzt wird jeder Fehlschlag explizit geloggt.

    GEAENDERT (Nutzerwunsch: "das muss schneller laufen!!" - echte
    Hardware-Messung via DRAGEND_PROFILE zeigte diesen Aufruf als
    zweitgroessten Einzelposten beim Aufreissen der Anzeige waehrend
    des Scrollens, z.B. "_thumb_cache_put: 380ms (Taekwon-Do (Korea).art)",
    davon 201ms allein fuer zlib.compress). Der Dateiname der
    temporaeren Datei enthaelt jetzt zusaetzlich zur Prozess-ID auch
    die Thread-ID: seit _thumb_cache_put_async() unten mehrere
    Aufrufe gleichzeitig aus verschiedenen Hintergrund-Threads
    passieren koennen (z.B. wenn kurz hintereinander zweimal dieselbe
    noch nicht gecachte Cover-Groesse gebraucht wird), wuerden zwei
    Threads sonst dieselbe .tmp-Datei benutzen und sich gegenseitig
    beim Schreiben ueberschreiben (kaputte/vermischte Bytes vor dem
    finalen os.replace()). Mit der Thread-ID im Namen bekommt jeder
    Aufruf garantiert seine eigene temporaere Datei - os.replace()
    bleibt weiterhin atomar, im schlimmsten Fall "gewinnt" einfach
    der zuletzt fertige Thread mit einem (identischen) Ergebnis."""
    try:
        cpath = _thumb_cache_path(_thumb_cache_key(path, w, h))
        os.makedirs(os.path.dirname(cpath), exist_ok=True)
        tmp = cpath + ".tmp%d_%d" % (os.getpid(), threading.get_ident())
        with open(tmp, "wb") as f:
            # GEAENDERT (Build 154): Packstufe 6 -> 1.
            #
            # Der Kommentar oben nennt die Messung vom Geraet: von 380 ms
            # fuer einen Schreibvorgang gingen 201 ms allein in
            # zlib.compress. Stufe 6 ist fuer einen Zwischenspeicher auf
            # SD-Karte zu ehrgeizig - hier wird nicht archiviert, hier
            # wird zwischengelagert.
            #
            # Nachgemessen an einer 315x420-Miniatur:
            #
            #   fotoaehnlich (wie Boxart)  Stufe 6: 23.2 ms / 363 KB
            #                              Stufe 1: 10.1 ms / 373 KB
            #   -> halb so lange, Datei 3 % groesser
            #
            #   flaechig (wie ein Logo)    Stufe 6:  1.4 ms / 0.5 KB
            #                              Stufe 1:  0.7 ms / 2.5 KB
            #   -> auch halb so lange; die Datei waechst prozentual
            #      stark, bleibt aber absolut winzig
            #
            # BEWUSST NICHT Stufe 0: ungepackt waere das Schreiben noch
            # schneller, aber die Dateien 45 % groesser - und GELESEN
            # wird eine Miniatur viel oefter als geschrieben. Das waere
            # am falschen Ende gespart.
            #
            # Bestehende Dateien bleiben gueltig: zlib entpackt jede
            # Stufe. Und der Cache-Schluessel haengt am Bild, nicht an
            # den Dateibytes - die entpackten Bildpunkte sind identisch.
            # BUILD 201: gepackt wird ohnehin - und erst die gepackte
            # Groesse sagt, ob JPEG hier etwas holt. Siehe den Block bei
            # THUMB_JPEG_AB_BYTES: flaechige Bilder sind gepackt winzig
            # (2.5 KB) und in 0.7 ms ausgepackt, dort waere JPEG groesser
            # UND schlechter. Fotos sind 373 KB und kosten beim Lesen
            # 132 ms - dort ist es der ganze Gewinn.
            _gepackt = zlib.compress(pix, THUMB_PACKSTUFE)
            _jpg = None
            if len(_gepackt) >= THUMB_JPEG_AB_BYTES:
                _jpg = _jpeg_packen(tw, th, pix)
            # UND es muss sich lohnen. Beim Grenzfall "Bild laesst sich
            # nicht packen" liefert JPEG 360 gegen 363 KB - also nichts -
            # bei minimal langsamerem Auspacken. Beide Groessen liegen
            # hier ohnehin vor, die Entscheidung ist damit gratis: wer
            # nicht mindestens die Haelfte spart, bleibt verlustfrei.
            # Beim gutartigen Material sind es 38 gegen 111 KB, das
            # besteht die Huerde mit Abstand.
            if _jpg is not None and len(_jpg) * 2 > len(_gepackt):
                _jpg = None
            if _jpg is not None:
                f.write(_KOPF_JPG + struct.pack("<HH", tw, th) + _jpg)
            else:
                f.write(_KOPF_ART + struct.pack("<HH", tw, th) + _gepackt)
        os.replace(tmp, cpath)
        # Ab jetzt ist sie da - ein frueher gemerktes "fehlt" waere
        # falsch (Build 222).
        _thumb_fehlt.discard(cpath)
    except OSError as e:
        LOG("THUMB_CACHE Schreibfehler (%s): %s" % (os.path.basename(path), e))
        return
    # Auch frisch geschriebene Dateien bekommen ihre Marke von der
    # Systemuhr - steht die noch nicht (siehe Kommentarblock bei
    # uhr_ist_gestellt()), wird sie hier vorgemerkt und nachgeholt.
    if not _uhr_verlaesslich and len(_vor_uhrstellung_beruehrt) < _VOR_UHRSTELLUNG_MAX:
        _vor_uhrstellung_beruehrt.append(cpath)
    _thumb_cache_evict_if_needed()

# ======================================================================
# DIE SCHREIB-WARTESCHLANGE (Build 247)
# ======================================================================
#
# DER BEFUND, der sie noetig gemacht hat, steht im Bench vom 04.10.
# (Abschnitt B, neu seit Build 245):
#
#     Spieleliste liste    je Schritt kalt      294.61 ms
#        davon dekodieren 94.4, verkleinern 43.3, Rest 156.9 ms
#        DANEBEN (eigene Threads, nicht im Schritt enthalten):
#          Miniaturen packen und schreiben 590.1 ms (44 x)
#
# 590 ms Hintergrundarbeit JE SCHRITT, bei einem Schritt von 294 ms.
# Ueber 60 Schritte sind das 35 Sekunden Packen und Schreiben waehrend
# eines Durchlaufs von knapp 18 Sekunden - auf einem Geraet mit ZWEI
# Kernen. Beide Kerne sind also durchgehend mit zlib und SD-Schreiben
# belegt, waehrend daneben gezeichnet wird. Damit ist der unbenannte
# Rest von 156,9 ms erklaert: es ist die Rechenzeit, die der
# Zeichenschleife fehlt.
#
# WAS VORHER DASTAND, und die Begruendung war nicht falsch, nur
# widerlegt: "Bewusst ein eigener, kurzlebiger Thread PRO AUFRUF statt
# eines dauerhaften Warteschlangen-Worker-Threads: das Schreiben
# passiert ohnehin nur bei einem echten Skalierungs-Fehltreffer (nicht
# bei jedem Scrollschritt)". Die Zahl sagt: 44 Schreibvorgaenge in 60
# Schritten. Beim Scrollen durch neues Gebiet ist es fast jeder.
#
# JETZT: EIN Arbeitsfaden, eine Warteschlange. Damit belegt das
# Wegschreiben hoechstens einen Kern und laesst den anderen dem
# Zeichnen.
#
# ZWEI ENTSCHEIDUNGEN DAZU, beide bewusst:
#
# 1. DIE SCHLANGE IST BEGRENZT, und zwar nach BYTES, nicht nach
#    Eintraegen. Ein Boxart-Cover der Listenansicht sind 578x770x4 =
#    1,78 MB, eine Rasterkachel 176x235x4 = 165 kB - eine Grenze "20
#    Eintraege" waere also einmal 3 MB und einmal 36 MB. Ohne Grenze
#    waechst die Schlange beim Schnellscrollen durch neues Gebiet
#    schneller, als die Karte schreiben kann, und der Speicher laeuft
#    voll.
#
# 2. IST SIE VOLL, FAELLT DER AELTESTE EINTRAG HERAUS - und das ist
#    hier erlaubt, weil der Festplatten-Cache REINE OPTIMIERUNG fuer
#    spaetere Zugriffe ist. Ein verworfener Eintrag heisst: dieses
#    Cover wird beim naechsten Vorbeiscrollen noch einmal gerechnet.
#    Nichts geht kaputt, nichts fehlt auf dem Schirm.
#
#    WICHTIG ZUR ABGRENZUNG: "Miniaturen vorbereiten" (prewarm_thumb()
#    und _prewarm_aus_gelesenem()) schreibt NICHT ueber diese Schlange,
#    sondern direkt und synchron ueber _thumb_cache_put(). Dort darf
#    nichts verworfen werden - genau das ist der Zweck des Durchlaufs.
#    Diese Schlange bedient ausschliesslich den ZEICHENWEG
#    (ArtCache.get_scaled() und _thumb_als_jpg_nachziehen()).
#
# Beim Beenden gehen noch wartende Eintraege verloren. Das war vorher
# genauso (daemon=True), und es ist aus demselben Grund in Ordnung.
SCHREIB_QUEUE_MAX_BYTES = 24 * 1024 * 1024

# ======================================================================
# BUILD 293: WER ZUERST DRAN IST, UND WAS GAR NICHT ERST GEPACKT WIRD
# ======================================================================
#
# DER BEFUND aus Bench 13 (Build 292, Geraet des Nutzers):
#
#     Spieleliste galerie: 58 wartend (19.0 MB), 291 erledigt, 87 verworfen
#     Spieleliste raster : 65 wartend (21.1 MB), 183 erledigt, 20 verworfen
#     Spieleliste liste  : 12 wartend (13.8 MB), 142 erledigt, 15 verworfen
#
# Die Grenze tut also ihre Arbeit (der Speicher laeuft nicht voll), aber
# 87 von 378 Eintraegen wurden weggeworfen - jeder davon ein Cover, das
# gerechnet und dann nicht aufbewahrt wurde, also beim naechsten
# Vorbeiscrollen wieder gerechnet werden muss.
#
# ZWEI DINGE WAREN DARAN FALSCH, und beide erst zu sehen, seit die
# Zahlen dastehen:
#
# 1. DER ARBEITSFADEN NAHM DEN AELTESTEN AUFTRAG. Build 247 hat die
#    Grenze mit dem richtigen Gedanken gebaut - "was gerade auf dem
#    Schirm war, ist wahrscheinlicher gleich wieder gebraucht als etwas
#    von vor zwanzig Schritten" - und ihn dann nur beim VERWERFEN
#    angewandt, nicht beim ARBEITEN. Herausgefallen ist vorn der
#    aelteste, abgearbeitet wurde aber ebenfalls vorn der aelteste.
#
#    Beim Schnellscrollen durch neues Gebiet heisst das: der Faden packt
#    mit Hunderten von Millisekunden gerade das Cover, das am
#    wenigsten wahrscheinlich noch gebraucht wird, waehrend das vom
#    letzten Schritt hinten wartet und selbst wieder hinausfaellt,
#    bevor es dran war. Genau dieselbe Ueberlegung, nur konsequent:
#    DER FADEN NIMMT JETZT DEN NEUESTEN (siehe _schreib_arbeiter()).
#
#    Das heisst nicht, dass der aelteste verhungert: hoert das Scrollen
#    auf, kommen keine neuen dazu, und die Schlange laeuft komplett
#    leer. Es heisst nur, dass die Reihenfolge nach Nuetzlichkeit geht
#    statt nach Ankunft.
#
# 2. DERSELBE AUFTRAG KONNTE MEHRFACH IN DER SCHLANGE STEHEN. Wer
#    hin- und herscrollt, sieht dasselbe Cover zweimal, und bisher
#    wurde es zweimal eingestellt und zweimal gepackt - bei 833 ms je
#    Packvorgang (Abschnitt C) ist das kein Rundungsfehler. Jetzt
#    ersetzt ein neuer Auftrag den gleichlautenden alten
#    (_schreib_index), und zwar an der NEUEN Stelle: er ist eben
#    wieder gebraucht worden.
#
# WAS DIESE AENDERUNG NICHT TUT: sie macht die Karte nicht schneller.
# Verworfen wird weiter, wenn schneller gescrollt als geschrieben wird -
# das ist eine Eigenschaft der SD-Karte. Was sich aendert, ist WELCHE
# Cover aufbewahrt werden: die in der Naehe dessen, wo der Nutzer gerade
# steht, statt der zufaelligen Mitte.
#
# UND DESHALB WIRD AB JETZT GETRENNT GEZAEHLT: ein Eintrag, der
# hinausfaellt, OHNE je gepackt worden zu sein, hat nichts gekostet -
# er ist gespartes Packen, kein Verlust. Eine einzige Zahl "verworfen"
# wirft beides zusammen und liest sich deshalb schlechter, als es ist.
# Siehe thumb_schreib_stand() und thumb_schreib_zusatz().

_schreib_lock = threading.Condition()
_schreib_queue = []            # [("bild"|"marke", ...)], aeltestes vorn

# ---------------------------------------------------------------------------
# BUILD 301: KEINE HINTERGRUNDARBEIT WAEHREND AKTIVER EINGABE
# ---------------------------------------------------------------------------
#
# DAS IST PUNKT 1 DER PRIORITAETENLISTE DES NUTZERS, woertlich: "Keine
# Hintergrundaufgaben waehrend aktiver Eingabe, wenn sie die Bedienung
# bremsen." Und es ist die Erklaerung fuer den Befund, den er dreimal
# beschrieben hat: "fuehlt sich an als wuerde das Frontend immer neu
# berechnen oder nachrechnen".
#
# DIE ZAHLEN, alle aus seinem Bericht vom 31.10. (Build 300):
#
#   Abschnitt C:  Miniatur packen und schreiben     709,73 ms
#   Abschnitt B:  "Miniaturen packen und schreiben  202,7 ms (21 x)"
#   Abschnitt J:  "_schreib_arbeiter > _thumb_cache_put" taucht MITTEN
#                 im Scrollschritt auf, mit 0,13 bis 0,31 ms je Schritt
#   Abschnitt L:  Raster Mittel 22,67 ms, GROESSTES 68,08 ms
#                 Galerie Mittel 36,10 ms, groesstes 72,94 ms
#
# Das Mittel ist in Ordnung, die Ausreisser sind es nicht - zwei bis
# drei Mal so gross. Und genau so fuehlt sich das an: der Zeiger
# bewegt sich ungleichmaessig, nicht langsam. Der Bench sagt auch, WER
# die Ausreisser macht: dieses Geraet hat ZWEI Kerne, und auf dem
# zweiten packt und schreibt der Arbeiter Miniaturen - Hunderte von
# Millisekunden, die um dieselbe Speicherbandbreite konkurrieren
# (Abschnitt H.1: 2,69 ms je MB, und die ist geteilt).
#
# WARUM DAS PAUSIEREN NICHTS KOSTET: waehrend des Scrollens werden
# noch nicht gerechnete Cover ohnehin uebersprungen (Build 244,
# _defer_uncached). Was der Arbeiter gerade schreibt, braucht das
# aktuelle Bild also nicht - er arbeitet fuer SPAETER. Dann kann er
# auch spaeter arbeiten, naemlich sobald die Hand still haelt.
#
# EINE EINZIGE QUELLE: gefragt wird dasselbe _defer_uncached, das auch
# die Cover (Build 244) und die Beschreibung (Build 300) steuert. Ein
# eigener Merker waere einer, der irgendwann anders antwortet.
_aktive_instanz = [None]

# Wie oft der pausierte Arbeiter nachsieht, ob er weitermachen darf.
# 50 ms sind kurz genug, dass nach dem Loslassen nichts merkbar
# liegenbleibt (der Nachlader kommt ohnehin erst nach COVER_SETTLE =
# 150 ms), und lang genug, dass ein wartender Faden nichts kostet.
SCHREIB_PAUSE_TAKT = 0.05

# Obergrenze fuer das Pausieren. SIE IST DER SICHERHEITSGURT: wer eine
# Taste minutenlang gedrueckt haelt, soll nicht dazu fuehren, dass
# ueberhaupt nichts mehr geschrieben wird - irgendwann ist eine
# geschriebene Miniatur wichtiger als ein voellig ruckelfreier
# Schritt. Nach dieser Zeit arbeitet er weiter, auch wenn noch
# gescrollt wird.
SCHREIB_PAUSE_MAX = 3.0

# Nur zum Nachsehen (Bench/Tests): wie oft und wie lange pausiert
# wurde. Eine Zahl, die man nicht abfragen kann, ist eine Behauptung.
_schreib_pausen = 0
_schreib_pause_zeit = 0.0
# BUILD 321: seit wann die LAUFENDE Pause dauert (None = keine).
#
# Bis Build 320 wurde eine Pause erst gezaehlt, wenn sie ENDETE. Der
# Bench (Abschnitt L.4) haelt die Taste 40 Schritte lang - bei 38 ms je
# Schritt sind das 1,5 Sekunden, und die Pause endet erst, wenn die
# Taste los ist oder nach SCHREIB_PAUSE_MAX (3 s). Abgelesen wurde also
# MITTEN in der Pause, und dort stand 0. Sein Bericht vom 14.11. sagte
# deshalb "der Arbeiter hat trotzdem NICHT pausiert" - wahrscheinlich
# zu Unrecht. Jetzt wird beim BEGINN gezaehlt, und die laufende Pause
# ist abfragbar.
_schreib_pause_seit = None


def _navigation_aktiv():
    """Haelt der Nutzer gerade eine Taste? (Build 301)

    Liest das Feld der EINEN ArtCache-Instanz - siehe die
    Rueckreferenz in __init__. Ohne Instanz (frueher Start, Tests)
    lautet die Antwort False: lieber arbeiten als untaetig warten."""
    inst = _aktive_instanz[0]
    if inst is None:
        return False
    return bool(getattr(inst, "_defer_uncached", False))


def schreib_pausen_stand():
    """(Anzahl, Sekunden) der Pausen des Schreib-Arbeiters. Die Anzahl
    zaehlt seit Build 321 BEGONNENE Pausen, die Sekunden nur beendete -
    siehe _schreib_pause_seit."""
    return _schreib_pausen, _schreib_pause_zeit


def schreib_pause_laeuft():
    """Sekunden, die die laufende Pause schon dauert - oder None, wenn
    der Arbeiter gerade nicht pausiert (Build 321)."""
    seit = _schreib_pause_seit
    if seit is None:
        return None
    return max(0.0, time.monotonic() - seit)
_schreib_bytes = 0
_schreib_faden = None
# Build 293: Schluessel -> Auftrag, fuer das Zusammenfassen gleicher
# Auftraege. Haelt genau die Eintraege, die auch in _schreib_queue
# stehen - jede Stelle, die aus der Liste nimmt, nimmt auch hier heraus.
_schreib_index = {}
# Buchfuehrung fuer das Bench und fuer thumb_schreib_stand(). Ohne sie
# waere "die Schlange verwirft" eine Behauptung ohne Zahl.
_schreib_erledigt = 0
_schreib_verworfen = 0
# Build 293: wie oft ein gleichlautender Auftrag einen schon wartenden
# ersetzt hat. Das ist GESPARTES Packen und gehoert nicht zu
# "verworfen".
_schreib_doppelt = 0


def _auftrag_schluessel(auftrag):
    """Woran zwei Auftraege als derselbe erkannt werden (Build 293).

    Fuer ein Bild sind das Art, Pfad und die vier Masse - also alles
    ausser den Bildpunkten selbst. Zwei Auftraege mit demselben
    Schluessel wuerden exakt dieselbe Datei schreiben; der zweite ist
    reine Doppelarbeit.

    Die Bildpunkte gehoeren NICHT in den Schluessel: sie sind bei
    gleichem Pfad und gleichem Mass ohnehin gleich, und ein Vergleich
    von 1,78 MB je Einstellung waere im Zeichenweg genau die Art
    Kosten, die diese Schlange vermeiden soll.

    Eine Marke hat keine Bildpunkte, da ist der ganze Auftrag der
    Schluessel."""
    return auftrag[:6] if auftrag[0] == "bild" else auftrag


def _auftrag_bytes(auftrag):
    """Was ein Auftrag in der Schlange an Speicher belegt. Eine Marke
    belegt nichts Nennenswertes (drei Zahlen und ein Pfad), ein Bild
    seine Bildpunkte - und nur die zaehlen gegen die Grenze.

    EIGENE FUNKTION, weil die Groesse an DREI Stellen gebraucht wird:
    beim Einstellen, beim Verwerfen und beim Abarbeiten. Stuende die
    Rechnung dreimal da, ginge sie irgendwann an einer Stelle
    auseinander - und dann waechst oder schrumpft der Zaehler, ohne
    dass die Schlange sich aendert."""
    return len(auftrag[6]) if auftrag[0] == "bild" else 0


def _schreib_arbeiter():
    """Der EINE Arbeitsfaden. Nimmt den NEUESTEN Auftrag und fuehrt
    ihn aus - ausserhalb des Locks, denn das Packen und Schreiben
    dauert auf diesem Geraet Hunderte von Millisekunden, und solange
    darf der Zeichenweg nicht am Einstellen gehindert werden.

    DEN NEUESTEN, NICHT DEN AELTESTEN (Build 293). Hier stand pop(0).
    Die Begruendung steht oben beim Kopfkommentar der Schlange: Build
    247 hat den richtigen Gedanken beim Verwerfen angewandt und beim
    Arbeiten nicht. Wer gleich wieder gebraucht wird, ist der, den der
    Nutzer eben gesehen hat - nicht der von vor zwanzig Schritten."""
    global _schreib_bytes, _schreib_erledigt
    global _schreib_pausen, _schreib_pause_zeit, _schreib_pause_seit
    while True:
        with _schreib_lock:
            while not _schreib_queue:
                _schreib_lock.wait()
            # BUILD 301: nicht waehrend der Nutzer scrollt. Die lange
            # Begruendung samt Messwerten steht bei _aktive_instanz.
            #
            # GEWARTET WIRD MIT TIMEOUT, nicht auf eine Benachrichtigung:
            # das Ende des Scrollens ist kein Ereignis, das hier
            # ankommt - es ist schlicht das Ausbleiben weiterer
            # Tastendruecke. Ein wait() ohne Timeout wuerde erst beim
            # naechsten eingestellten Auftrag aufwachen, und das kann
            # nach dem Loslassen lange dauern.
            if _navigation_aktiv():
                _pause_start = time.monotonic()
                # Build 321: beim BEGINN zaehlen - siehe _schreib_pause_seit.
                _schreib_pausen += 1
                _schreib_pause_seit = _pause_start
                try:
                    while (_navigation_aktiv() and _schreib_queue
                           and time.monotonic() - _pause_start
                           < SCHREIB_PAUSE_MAX):
                        _schreib_lock.wait(SCHREIB_PAUSE_TAKT)
                finally:
                    _schreib_pause_seit = None
                _schreib_pause_zeit += time.monotonic() - _pause_start
            # WAEHREND DER PAUSE KANN DIE SCHLANGE LEER GEWORDEN SEIN -
            # thumb_schreib_leeren() und das Zusammenfassen gleicher
            # Auftraege laufen weiter. Ohne diese Pruefung waere das
            # ein IndexError, und zwar einer, der nur beim Scrollen
            # auftritt und deshalb in keinem Test auffaellt.
            if not _schreib_queue:
                continue
            auftrag = _schreib_queue.pop()
            _schreib_index.pop(_auftrag_schluessel(auftrag), None)
            _schreib_bytes -= _auftrag_bytes(auftrag)
        try:
            if auftrag[0] == "bild":
                _, path, w, h, tw, th, pix = auftrag
                _thumb_cache_put(path, w, h, tw, th, pix)
            else:
                _thumb_cache_put_marke(auftrag[1], auftrag[2], auftrag[3])
        except Exception:                                # noqa: BLE001
            # Genau wie vorher: ein Fehlschlag beim Wegschreiben ist
            # nicht Sache des Aufrufers. _thumb_cache_put() loggt ihn
            # selbst.
            pass
        with _schreib_lock:
            _schreib_erledigt += 1


def _schreib_einstellen(auftrag):
    """Einen Auftrag anhaengen und den Arbeitsfaden wecken. Laeuft im
    ZEICHENWEG und muss deshalb billig sein: ein Anhaengen, ein
    notify, fertig."""
    global _schreib_faden, _schreib_bytes, _schreib_verworfen
    global _schreib_doppelt
    groesse = _auftrag_bytes(auftrag)
    schluessel = _auftrag_schluessel(auftrag)
    with _schreib_lock:
        if _schreib_faden is None:
            _schreib_faden = threading.Thread(
                target=_schreib_arbeiter, daemon=True,
                name="dragend-thumbschreiber")
            _schreib_faden.start()
        # BUILD 293: STEHT DERSELBE AUFTRAG SCHON DRIN, ERSETZT ER SICH
        # SELBST - und zwar an der NEUEN Stelle, also hinten. Wer
        # hin- und herscrollt, hat dasselbe Cover zweimal gesehen; es
        # zweimal zu packen kostet bei 833 ms je Packvorgang (siehe
        # Abschnitt C des Benchs) echte Zeit. Dass er nach hinten
        # wandert, ist kein Nebeneffekt, sondern der Punkt: er ist eben
        # wieder gebraucht worden.
        alt_gleich = _schreib_index.pop(schluessel, None)
        if alt_gleich is not None:
            try:
                _schreib_queue.remove(alt_gleich)
            except ValueError:
                # Der Faden hat ihn in diesem Moment schon genommen.
                # Dann ist nichts zu entfernen, und der neue Auftrag
                # ist der einzige - kein Grund, hier etwas zu richten.
                pass
            else:
                _schreib_bytes -= _auftrag_bytes(alt_gleich)
                _schreib_doppelt += 1
        # Platz machen: der AELTESTE geht, nicht der neue. Was gerade
        # auf dem Schirm war, ist wahrscheinlicher gleich wieder
        # gebraucht als etwas von vor zwanzig Schritten.
        while (_schreib_bytes + groesse > SCHREIB_QUEUE_MAX_BYTES
               and _schreib_queue):
            alt = _schreib_queue.pop(0)
            _schreib_index.pop(_auftrag_schluessel(alt), None)
            _schreib_bytes -= _auftrag_bytes(alt)
            _schreib_verworfen += 1
        _schreib_queue.append(auftrag)
        _schreib_index[schluessel] = auftrag
        _schreib_bytes += groesse
        _schreib_lock.notify()


def thumb_schreib_stand():
    """(wartende Auftraege, wartende Bytes, erledigt, verworfen).

    Fuer das Bench und fuer die Fehlersuche. 'verworfen' ist die Zahl,
    auf die es ankommt: steht sie dauerhaft hoch, ist die Karte
    langsamer als das Scrollen, und dann werden Cover mehrfach
    gerechnet.

    BLEIBT BEI VIER ZAHLEN (Build 293). Die neue Buchfuehrung haengt
    nicht hier dran, sondern in thumb_schreib_zusatz() - diese Form
    ist in tools/test_schreibschlange.py festgehalten, und eine
    Schnittstelle zu aendern, nur um eine Zahl mehr zu melden, waere
    der Aufwand nicht wert."""
    with _schreib_lock:
        return (len(_schreib_queue), _schreib_bytes,
                _schreib_erledigt, _schreib_verworfen)


def thumb_schreib_zusatz():
    """(zusammengefasst,) - was Build 293 zusaetzlich zaehlt.

    'zusammengefasst' ist die Zahl der Auftraege, die einen schon
    wartenden gleichlautenden ERSETZT haben. Das ist gespartes Packen,
    nicht verlorene Arbeit - deshalb steht sie bewusst NICHT bei
    'verworfen' in thumb_schreib_stand(). Eine einzige Zahl fuer
    beides liest sich schlechter, als die Lage ist, und genau daran
    ist in diesem Projekt schon einmal eine Entscheidung
    danebengegangen (Build 270: eine Zahl ohne Aufteilung schickt
    einen an die falsche Stelle).

    Als Tupel und nicht als Zahl, damit eine zweite Groesse spaeter
    dazukommen kann, ohne die Aufrufer anzufassen."""
    with _schreib_lock:
        return (_schreib_doppelt,)


def thumb_schreib_abwarten(timeout=10.0):
    """Warten, bis die Schlange leer ist (hoechstens 'timeout'
    Sekunden). NUR fuer Pruefstand und Bench - im Betrieb wartet
    niemand auf den Festplatten-Cache."""
    ende = time.monotonic() + timeout
    while time.monotonic() < ende:
        with _schreib_lock:
            if not _schreib_queue:
                return True
        time.sleep(0.02)
    with _schreib_lock:
        return not _schreib_queue


def _thumb_cache_put_marke_async(path, w, h):
    """Wie _thumb_cache_put_marke(), aber nicht-blockierend - gleicher
    Grund wie bei _thumb_cache_put_async() darunter. Die Marke selbst
    ist zwar winzig, aber _thumb_cache_evict_if_needed() haengt daran,
    und das kann ein Verzeichnisdurchlauf sein.

    GEAENDERT (Build 247): laeuft ueber dieselbe Warteschlange wie die
    Bilder. Das ist nicht nur Aufraeumen - die Marke und das Bild
    desselben Covers gehoeren in dieselbe Reihenfolge, und zwei
    getrennte Wege haetten genau das nicht garantiert."""
    _schreib_einstellen(("marke", path, w, h))


def _thumb_cache_put_async(path, w, h, tw, th, pix):
    """Wie _thumb_cache_put(), aber nicht-blockierend.

    NEU (Nutzerwunsch: "das muss schneller laufen!!" - dritte
    DRAGEND_PROFILE-Log-Datei mit echten Scroll-Messungen zeigte:
    das Schreiben der frisch berechneten Miniatur auf die SD-Karte
    (inkl. zlib.compress UND dem Verzeichnis-Scan in
    _thumb_cache_evict_if_needed()) lief bisher SYNCHRON mitten im
    Zeichenpfad - z.B. "_thumb_cache_put: 380ms" bei einem insgesamt
    1210ms-Aufruf fuer 'Taekwon-Do (Korea).art", also rund 30% der
    gesamten gemessenen Blockierzeit, nur fuer das Wegschreiben einer
    Kopie, die fuer die AKTUELLE Anzeige gar nicht mehr gebraucht
    wird (das fertige Bild liegt zu diesem Zeitpunkt schon im
    Speicher-Cache 'self.scaled' UND wird an den Aufrufer zurueck-
    gegeben). Der Festplatten-Cache ist reine Optimierung fuer
    SPAETERE Zugriffe (naechstes Vorbeiscrollen, naechster Start) -
    er muss also nicht fertig sein, bevor der aktuelle Frame steht.

    Bewusst ein eigener, kurzlebiger Thread PRO AUFRUF statt eines
    dauerhaften Warteschlangen-Worker-Threads: das Schreiben passiert
    ohnehin nur bei einem echten Skalierungs-Fehltreffer (nicht bei
    jedem Scrollschritt), der Thread beendet sich von selbst sobald
    die Datei geschrieben ist. daemon=True, damit ein noch laufender
    Schreibvorgang das Beenden des Frontends nicht blockiert. Fehler
    werden bewusst verschluckt (nicht Aufgabe des Aufrufers, auf
    einen Hintergrund-Schreibvorgang zu warten oder zu reagieren -
    _thumb_cache_put() selbst loggt einen etwaigen Fehlschlag ja
    bereits, siehe deren Docstring oben).

    GEAENDERT (Build 247): statt eines Threads JE AUFRUF geht der
    Auftrag in die Schreib-Warteschlange oben, die EIN Arbeitsfaden
    abarbeitet. Die vollstaendige Begruendung samt der Messung, die
    den alten Weg widerlegt hat, steht dort - kurz: 44 Schreibvorgaenge
    in 60 Scrollschritten, 590 ms Hintergrundarbeit je Schritt auf
    einem Geraet mit zwei Kernen.

    Der Aufruf bleibt genauso billig wie vorher (Anhaengen und
    notify statt Thread-Start) und wirft genauso nie etwas nach
    aussen."""
    _schreib_einstellen(("bild", path, w, h, tw, th, pix))

# Mitgefuehrter Dateizaehler - siehe die lange Begruendung in
# _thumb_cache_evict_if_needed(). None = "noch nie gezaehlt".
_thumb_cache_anzahl = None
_thumb_cache_seit_zaehlung = 0

# Nach so vielen Schreibvorgaengen wird trotz gueltigem Zaehler noch
# einmal wirklich nachgezaehlt. Der Zaehler kann naemlich abdriften,
# wenn jemand von aussen Dateien in den Ordner legt oder daraus loescht
# (was ausdruecklich erlaubt ist - der Ordner darf jederzeit von Hand
# geleert werden). Alle 2000 Schreibvorgaenge ist oft genug, damit das
# nie aus dem Ruder laeuft, und selten genug, dass es niemand merkt.
#
# GEAENDERT (Build 128): 2000 -> 15000. Das Nachzaehlen ist ein
# Verzeichnisdurchlauf, und der kostet mit der neuen Obergrenze das
# Vierfache. Bei 2000 waere "Miniaturen vorbereiten" ueber einen ganzen
# Durchlauf hinweg 40 mal durch 150000 Dateien gelaufen, nur um eine
# Zahl zu pruefen, die es selbst mitzaehlt. 15000 ist derselbe Abstand
# wie die Menge, die eine Verdraengung freiraeumt - haeufiger nachsehen
# als aufraeumen bringt nichts.
_THUMB_CACHE_NACHZAEHLEN_ALLE = 15000

# Wie alt eine liegengebliebene ".art.tmp"-Datei sein muss, bevor die
# Verdraengung sie wegraeumen darf (Build 156). Siehe die ausfuehrliche
# Begruendung an der Loeschstelle in _thumb_cache_evict_if_needed():
# ohne diese Grenze hat das Aufraeumen Zwischendateien geloescht, in
# die gerade ein anderer Thread schrieb.
TMP_REST_MINDESTALTER = 60.0


# Cache-Dateien, die niemals verdraengt werden duerfen - siehe
# ausfuehrliche Begruendung in _thumb_cache_evict_if_needed().
_geschuetzte_cache_dateien = set()


def thumb_cache_schuetzen(auftraege):
    """Die uebergebenen (pfad, breite, hoehe)-Tripel vor der Verdraengung
    schuetzen. Ersetzt die bisherige Liste vollstaendig, damit ein
    geaenderter Kategoriesatz (oder eine andere Aufloesung) keine
    veralteten Schutzeintraege hinterlaesst."""
    global _geschuetzte_cache_dateien
    _geschuetzte_cache_dateien = {
        _thumb_cache_path(_thumb_cache_key(p, w, h)) for p, w, h in auftraege}
    return len(_geschuetzte_cache_dateien)


def _thumb_cache_evict_if_needed():
    """Verdraengung nach Anzahl Dateien: die am laengsten nicht mehr
    gelesenen/geschriebenen (aelteste Aenderungszeit) zuerst entfernen,
    bis wieder unter der Obergrenze.

    GEAENDERT (Build 74, Messung auf dem Geraet des Nutzers):

        Ordner durchzaehlen (7700 Dateien): 167 ms
        lesen     Schnitt 11.2 ms, max 26 ms
        entpacken Schnitt  1.3 ms, max  2 ms
        utime     Schnitt  0.1 ms, max  0 ms

    Diese Funktion lief nach JEDEM geschriebenen Miniaturbild und begann
    mit genau diesem os.listdir - 167 ms, die sich der Hintergrund-
    Schreiber mit dem Zeichnen um dieselbe SD-Karte streitet. Im Log
    schlug das als Cache-TREFFER mit 169 ms durch (sonst 1-16 ms), also
    ausgerechnet dort, wo gar nichts gerechnet wird. Ich hatte zuvor
    os.utime bei jedem Lesen verdaechtigt - die Messung sagt 0.1 ms,
    diese Vermutung war falsch.

    Jetzt wird die Anzahl EINMAL ermittelt und danach mitgezaehlt. Im
    Normalbetrieb (Anzahl unter der Obergrenze) findet gar kein
    Verzeichniszugriff mehr statt.
    """
    global _thumb_cache_anzahl, _thumb_cache_seit_zaehlung

    # NEU (Build 212): erst die offenen "zuletzt benutzt"-Marken
    # schreiben, DANN verdraengen. Seit Build 212 werden die Marken im
    # Lesepfad nur vorgemerkt (siehe _benutzt_vermerken()); ohne diese
    # Zeile wuerde die Verdraengung nach Aenderungszeit gehen, die Marke
    # der gerade benutzten Dateien aber noch nicht sehen - und
    # ausgerechnet sie wegwerfen. Genau dieser Fehler ist in Build 91
    # schon einmal passiert, damals wegen der falschen Uhrzeit: "die
    # Logos flogen raus, WEIL sie gerade benutzt wurden".
    #
    # Ohne Portionsgrenze, denn hier kommt es darauf an, dass NICHTS
    # aussteht. Verdraengung ist ohnehin der teure, seltene Fall (ein
    # os.listdir ueber tausende Dateien).
    marken_nachziehen(hoechstens=_MARKEN_OFFEN_MAX)

    if _thumb_cache_anzahl is not None:
        _thumb_cache_anzahl += 1
        _thumb_cache_seit_zaehlung += 1
        if (_thumb_cache_anzahl <= thumb_cache_grenze()
                and _thumb_cache_seit_zaehlung < _THUMB_CACHE_NACHZAEHLEN_ALLE):
            return

    # GEAENDERT (Build 85): die Dateien liegen jetzt in 256 Unterordnern
    # (siehe _thumb_cache_path), es muss also gelaufen statt gelistet
    # werden. Gesammelt wird gleich der VOLLE Pfad - der wird unten
    # ohnehin gebraucht, und ein zweites os.path.join je Datei bei
    # 40000 Dateien ist unnoetig.
    namen = []
    reste = []
    try:
        for unterordner, _dirs, dateien in os.walk(THUMB_CACHE_DIR):
            for f in dateien:
                if f.endswith(".art"):
                    namen.append(os.path.join(unterordner, f))
                elif ".art.tmp" in f:
                    reste.append(os.path.join(unterordner, f))
    except OSError:
        return
    names = namen
    # Liegengebliebene Zwischendateien mitnehmen, wenn wir schon einmal
    # hier sind: _thumb_cache_put() schreibt erst nach "<name>.tmpPID_TID"
    # und benennt dann um. Bricht der Vorgang dazwischen ab (Absturz,
    # Stromausfall), bleibt die Zwischendatei fuer immer liegen - bisher
    # hat sie niemand aufgeraeumt, weil die Verdraengung nur auf ".art"
    # sieht. Beim Nutzer standen 20008 Dateien im Ordner bei einer
    # Obergrenze von 20000.
    #
    # BUGFIX (Build 156): hier wurde JEDE gefundene Zwischendatei
    # geloescht - auch eine, in die gerade ein anderer Thread schreibt.
    # Danach schlug dort das os.replace() mit "No such file or
    # directory" fehl, und die frisch gerechnete Miniatur war weg. Die
    # Meldung landete im Log, der Nutzer sah nur: "Miniaturen
    # vorbereiten sagt fertig, aber das Cover laedt trotzdem nach".
    #
    # Das ist genau der Fehlschlag, den tools/test_kaltes_cover.py seit
    # Build 119 zweimal in einem Sammellauf gemeldet hat und der sich
    # danach nie wiederholen liess (siehe dortiger Kommentar). Es war
    # ein Wettlauf: _thumb_cache_put_async() schreibt im Hintergrund,
    # waehrend der Vordergrund hier aufraeumt. Sichtbar wurde er erst,
    # als libdragend das Rechnen so stark beschleunigt hat, dass sich
    # die beiden Faeden zuverlaessig ueberholen.
    #
    # Das Alter unterscheidet die beiden Faelle sauber: eine Datei, in
    # die gerade geschrieben wird, ist Sekunden alt; eine von einem
    # Absturz liegengebliebene ueberdauert mindestens einen Neustart.
    # Eine Minute ist grosszuegig - selbst ein 900x1200-Cover auf einer
    # langsamen Karte ist weit darunter.
    jetzt = time.time()
    for fp in reste:
        try:
            if jetzt - os.path.getmtime(fp) < TMP_REST_MINDESTALTER:
                continue
            os.remove(fp)
        except OSError:
            pass
    _thumb_cache_anzahl = len(names)
    _thumb_cache_seit_zaehlung = 0
    grenze = thumb_cache_grenze()
    if len(names) <= grenze:
        return
    entries = []
    for fp in names:
        # GESCHUETZTE Eintraege ueberspringen (siehe
        # thumb_cache_schuetzen()): die Kategorie-Logos der Startseite
        # sind nur rund vier Dutzend Dateien, aber die teuersten im
        # ganzen Frontend (auf dem Geraet des Nutzers 1.4-3.7 SEKUNDEN
        # je Neuberechnung, weil sie mit 900 px die groessten Bilder
        # sind). Sie duerfen unter keinen Umstaenden verdraengt werden -
        # sie stehen auf genau der Seite, die man beim Start sieht.
        if fp in _geschuetzte_cache_dateien:
            continue
        try:
            entries.append((os.path.getmtime(fp), fp))
        except OSError:
            pass
    entries.sort()
    # GEAENDERT (Build 84): frueher wurde exakt auf die Obergrenze
    # heruntergeraeumt, also bei einem vollen Cache GENAU EIN Eintrag je
    # Schreibvorgang entfernt - bei vollem Preis. Der Preis ist das
    # os.listdir plus ein os.path.getmtime JE DATEI; beim Nutzer mit
    # 20000 Dateien sind das 20000 Systemaufrufe auf der SD-Karte. Aus
    # seinen Messungen laesst sich das herausrechnen:
    #
    #   Zeit eines Fehltreffers = 1030 ms + 7.4 us je Quellpixel
    #
    # Die 1030 ms sind bildgroessen-UNABHAENGIG - das ist genau dieser
    # Durchgang. Jetzt wird auf ZIELFUELLUNG heruntergeraeumt (90 %),
    # der teure Durchgang laeuft dadurch nur noch etwa alle 2000
    # Schreibvorgaenge statt bei jedem einzelnen.
    ziel = int(grenze * 0.9)
    to_remove = max(0, len(names) - ziel)
    to_remove = min(to_remove, len(entries))
    entfernt = 0
    for _, fp in entries[:to_remove]:
        try:
            os.remove(fp)
            entfernt += 1
        except OSError:
            pass
    _thumb_cache_anzahl = len(names) - entfernt
    # NEU (Nutzer-Rueckmeldung "rendert der die Boxarts immer neu?"):
    # bisher lief die Verdraengung voellig lautlos. Ob der Zwischen-
    # speicher zu klein ist, liess sich damit nur raten. Diese Zeile
    # macht es im Log unmittelbar sichtbar - taucht sie regelmaessig
    # auf, ist die Sammlung groesser als THUMB_CACHE_MAX_FILES und
    # genau DAS ist der Grund fuer wiederkehrendes Neuberechnen.
    LOG("THUMB_CACHE Verdraengung: %d von %d Eintraegen entfernt "
        "(Obergrenze %d) - taucht das oft auf, ist die Obergrenze fuer "
        "diese Sammlung zu klein."
        % (to_remove, len(entries), grenze))

def _ist_kategorie_logo(pfad):
    """Gehoert dieses Bild zu einer Kategorie (SYSART_BASE oder, seit
    Build 314, SYSART_FOTO_BASE)?

    Wird bei JEDER Verdraengung im RAM-Bildspeicher gefragt (siehe
    _scaled_cache_put()) - deshalb bewusst ein reiner
    Praefix-Vergleich ohne Dateizugriff. SYSART_BASE wird bei jedem
    Aufruf frisch gelesen: Tests und der CRT/HDMI-Wechsel biegen die
    Konstante um, ein einmal gemerkter Wert waere danach falsch.

    Der Fotosatz MUSS hier mitgezaehlt werden: die Schonung im
    RAM-Bildspeicher gilt den Kategoriebildern, weil es von ihnen
    wenige gibt und sie bei jedem Bild der Hauptseite gebraucht
    werden. Fuer ein Foto gilt das genauso wie fuer ein Abzeichen -
    haette es hier gefehlt, waere ausgerechnet der neue Satz als
    erstes aus dem Speicher geflogen.

    Siehe die ausfuehrliche Begruendung bei _scaled_cache_put()."""
    return bool(pfad) and isinstance(pfad, str) \
        and (pfad.startswith(SYSART_BASE)
             or pfad.startswith(SYSART_FOTO_BASE))


class ArtCache:
    LIMIT = 60                       # max. Bilder im Speicher halten - moderat
                                      # erhoeht (vorher 40): die tolerante
                                      # Cover-Suche findet jetzt mehr Cover als
                                      # zuvor, wodurch der alte Wert beim Hin-
                                      # und-Herscrollen zu haeufigem erneuten
                                      # Dekodieren fuehrte. Bewusst NICHT so
                                      # stark erhoeht wie urspruenglich
                                      # vorgeschlagen (90) - bei grossen HD-
                                      # Covern (~4MB/Bild unkomprimiert) waere
                                      # das ein spuerbarer RAM-Batzen auf einem
                                      # MiSTer mit typischerweise ~1GB RAM.

    # NEU (Build 170): dazu ein SPEICHER-Budget - siehe
    # _originale_verdraengen() fuer die Begruendung. Die Stueckzahl
    # oben bleibt, sie ist bei kleinen Covern weiterhin die Grenze,
    # die zuerst greift.
    #
    # 48 MB neben den 96 MB des skalierten Caches: zusammen 144 MB
    # fuer Bilder, auf einem Geraet mit rund 1 GB. ORIGINAL_MIN sorgt
    # dafuer, dass auch bei sehr grossen Einzelbildern immer genug
    # Plaetze bleiben, um eine Bildschirmseite zu bedienen - lieber
    # kurz ueber dem Budget als ein Cache, der sich bei jedem Schritt
    # selbst leert.
    ORIGINAL_BUDGET = 48 * 1024 * 1024
    ORIGINAL_MIN = 8

    def __init__(self):
        self.cache = {}              # pfad -> (w, h, pixelbytes) oder None
        self.order = []
        self._original_bytes = 0     # Build 170, siehe ORIGINAL_BUDGET
        # Wird gesetzt, sobald wegen _defer_uncached wirklich etwas
        # uebersprungen wurde - siehe die drei Fundstellen unten und
        # den COVER_SETTLE-Handler in frontend.py.
        self._deferred_something = False
        # NEU (Build 89, Nutzer-Rueckmeldung: "wenn ich durch die ROMs
        # scrolle, ploppt immer erst 'kein Artwork' auf und dann wird das
        # Cover nachgeladen").
        #
        # get_scaled() liefert None fuer ZWEI voellig verschiedene Faelle:
        # "es gibt kein Cover" und "ich habe es waehrend des Scrollens
        # bewusst uebersprungen, es kommt gleich". Der Zeichenpfad konnte
        # die beiden nicht unterscheiden und malte deshalb auch im
        # zweiten Fall den "kein Artwork"-Platzhalter - der 150 ms
        # spaeter vom nachgeladenen Cover wieder ersetzt wurde. Genau
        # dieses Aufblitzen hat der Nutzer beschrieben.
        #
        # _deferred_something reicht dafuer nicht: das Flag bleibt bis
        # zum naechsten Nachladen stehen, sagt also nichts darueber, ob
        # GERADE DIESER Aufruf uebersprungen wurde. Ein Zaehler schon -
        # der Aufrufer merkt sich den Stand davor und vergleicht.
        self._defer_count = 0
        # BUILD 432: siehe abbruch_setzen().
        self.abbruch_frage = None
        self._abgebrochen = False
        self.abbrueche = 0
        self._defer_uncached = False # beim schnellen Scrollen: noch nicht
                                     # dekodierte Cover ueberspringen (siehe
                                     # get_scaled()/COVER_SETTLE)
        # BUILD 301: der Schreib-Arbeiter muss dasselbe wissen, und er
        # ist eine Modulfunktion ohne Zugriff auf diese Instanz.
        # Deshalb hier eine Rueckreferenz - und ausdruecklich KEIN
        # zweites Flag: ein zweiter Merker fuer dieselbe Frage ist
        # einer, der irgendwann anders antwortet. Siehe
        # _navigation_aktiv().
        _aktive_instanz[0] = self
        # NEU (Build 105): ein KALTES Cover im Stillstand nicht mehr hier
        # im Zeichen-Thread rechnen, sondern an den Arbeitsprozess auf dem
        # zweiten CPU-Kern geben und eine Runde spaeter nachzeichnen.
        #
        # WARUM: bis hierher galt "waehrend des Scrollens ueberspringen,
        # im Stillstand rechnen". Der Stillstand ist aber genau der
        # Moment, in dem jemand hinschaut - und eine Erstberechnung
        # kostet auf HDMI 200-500 ms, in denen die Bedienung steht.
        # Nutzer-Rueckmeldung: "wenn ich beim Scrollen schnell die
        # Richtung wechsle, haengt es kurz".
        #
        # auslagern() wird vom Frontend gesetzt (auf PREWARMER.dringend)
        # und liefert True, wenn der Auftrag angenommen wurde. Im
        # Thread-Betrieb liefert sie bewusst False: dort gibt es keinen
        # zweiten Kern, das Rechnen wuerde dem Zeichnen dieselbe Zeit
        # wegnehmen - nur eben spaeter. Dann bleibt es beim bisherigen
        # Verhalten, und schlechter als vorher wird es nirgends.
        self.auslagern = None
        # box_key -> Zeitpunkt, seit wann auf den Arbeitsprozess gewartet
        # wird. Der Eintrag ist zugleich die Notbremse: nach
        # AUSLAGERN_MAX Sekunden rechnet der naechste Aufruf selbst.
        # OHNE diese Grenze haette ein haengender oder abgestuerzter
        # Arbeitsprozess zur Folge, dass ein Cover NIE erscheint - und
        # zwar lautlos.
        self._warte_start = {}
        # NEU (Build 180): wann der Arbeitsprozess zuletzt etwas
        # GELIEFERT hat. Die Geduld wird ab hier gemessen, nicht ab dem
        # einzelnen Auftrag - siehe _geduld_am_ende().
        self._letzte_lieferung = 0.0
        # NEU (Build 116): die ECHTEN Masse der Datei, getrennt vom
        # gemerkten Bild. Bei JPEG kann verkleinert dekodiert werden -
        # dann liegt im Cache etwas Kleineres als in der Datei, und jede
        # Groessenrechnung muss sich trotzdem nach der Datei richten.
        self.nativ = {}
        # Pfade, deren gemerktes Bild die volle Groesse hat. Nur die
        # taugen ohne weitere Pruefung fuer JEDEN Kasten.
        self._voll = set()

    # Wie lange hoechstens auf den Arbeitsprozess gewartet wird, bevor
    # der Zeichen-Thread die Miniatur doch selbst berechnet. Grosszuegig:
    # der Arbeiter kann noch an einer vorigen Miniatur sitzen (bis ~0.5 s)
    # und braucht dann selbst noch einmal so lange. Knapper bemessen
    # wuerde die Notbremse regelmaessig ohne Not ausloesen und damit
    # genau den Ruckler zurueckholen, den die Auslagerung vermeidet.
    AUSLAGERN_MAX = 2.0

    def _auslagern_versuchen(self, box_key, path, max_w, max_h):
        """Das Rechnen an den Arbeitsprozess abgeben. True = abgegeben,
        der Aufrufer soll fuer diese Runde nichts zeichnen."""
        if self.auslagern is None:
            return False
        # WICHTIG: nur auslagern, wenn es ueberhaupt eine Quelldatei
        # gibt. Ohne diese Pruefung wuerde ein Spiel OHNE Cover - in
        # einer frisch installierten Sammlung der Normalfall - zwei
        # Sekunden lang auf einen Arbeitsprozess warten, der nichts
        # finden kann, statt sofort "kein Artwork" zu zeigen.
        #
        # GEAENDERT (Build 222): ueber _quelldaten() statt mit einem
        # eigenen os.path.isfile(). Es ist DIESELBE Datei, nach der
        # _thumb_cache_key() eine Zeile vorher schon gefragt hat - die
        # Antwort lag also bereits vor, und trotzdem ging die Frage ein
        # zweites Mal auf die Karte. Zweimal dasselbe fragen ist auf
        # dieser SD-Karte nichts, was man sich je Scrollschritt leisten
        # sollte.
        if _quelldaten(path) is None:
            return False
        t0 = self._warte_start.get(box_key)
        if t0 is not None and self._geduld_am_ende(t0, time.monotonic()):
            # Notbremse: zu lange nichts gekommen. Eintrag loeschen und
            # selbst rechnen - lieber ein einmaliger Ruckler als ein
            # Cover, das gar nicht mehr auftaucht.
            self._warte_start.pop(box_key, None)
            LOG("COVER: Arbeitsprozess zu langsam, rechne selbst (%s)"
                % os.path.basename(path))
            return False
        try:
            angenommen = self.auslagern(path, max_w, max_h)
        except Exception:                                # noqa: BLE001
            angenommen = False
        if not angenommen:
            return False
        if t0 is None:
            self._warte_start[box_key] = time.monotonic()
        return True

    def warte_pruefen(self):
        """Ist eine ausgelagerte Miniatur inzwischen da (oder die Geduld
        am Ende)? Dann lohnt sich ein Nachzeichnen.

        Wird aus dem Leerlauf-Zweig der Hauptschleife gerufen und ist
        bewusst billig: eine Dateiabfrage je wartendem Cover, und es
        wartet praktisch nie mehr als eines."""
        if not self._warte_start:
            return False
        jetzt = time.monotonic()
        for box_key, t0 in list(self._warte_start.items()):
            pfad, _marke, mw, mh = box_key
            if thumb_cache_has(pfad, mw, mh):
                self._warte_start.pop(box_key, None)
                self._letzte_lieferung = jetzt
                # DER ARBEITSPROZESS HAT GELIEFERT, also ist unser
                # gemerktes "fehlt" ueber SEINE Datei falsch - und
                # moeglicherweise auch ueber andere, die er nebenbei
                # fertig gerechnet hat. Einmal alles vergessen, hier
                # ist der richtige Ort dafuer: es passiert selten, und
                # direkt danach wird ohnehin neu gezeichnet. Ohne diese
                # Zeile meldete tools/test_kaltes_cover.py "und der
                # naechste Aufruf hat das Bild" als FEHL - zu Recht.
                _thumb_fehlt.clear()
                return True
            if self._geduld_am_ende(t0, jetzt):
                # Eintrag bleibt stehen - _auslagern_versuchen() sieht
                # ihn, zieht die Notbremse und rechnet selbst.
                return True
        return False

    def _geduld_am_ende(self, t0, jetzt):
        """Ist die Geduld mit dem Arbeitsprozess fuer diesen Auftrag am
        Ende - so dass der Zeichenweg die Notbremse zieht und SELBST
        rechnet?

        GEAENDERT (Build 180). Bisher: AUSLAGERN_MAX Sekunden ab dem
        Auftrag. Das war fuer die Listenansicht gedacht, und dort
        stimmt es - es wartet immer genau ein Cover.

        Im Raster warten 21 auf einmal. Der Arbeitsprozess rechnet sie
        nacheinander, bei 1080p rund 150-300 ms je Stueck; die letzten
        sind also nach fuenf Sekunden dran - und laengst ueber den zwei
        Sekunden. Die Notbremse hielt den fleissig arbeitenden Prozess
        fuer haengend und liess den ZEICHENWEG die restlichen Kacheln
        selbst rechnen: dekodieren und verkleinern im Vordergrund,
        100-500 ms je Kachel, in denen nichts auf Tasten reagiert.
        Genau das Zucken aus SuTes Video.

        Jetzt zaehlt die Zeit seit der LETZTEN LIEFERUNG. Liefert der
        Prozess, lebt er, und es wird weiter gewartet. Liefert er zwei
        Sekunden lang gar nichts, greift die Notbremse wie bisher. Bei
        einem einzelnen wartenden Cover ist das dasselbe wie vorher."""
        return jetzt - max(t0, self._letzte_lieferung) > self.AUSLAGERN_MAX

    def warten_vergessen(self):
        """Alle offenen Wartevermerke verwerfen.

        NEU (Build 180). Gerufen, wenn eine Eingabe die Auftraege des
        Arbeitsprozesses abbricht (PREWARMER.abbrechen()). Bisher wurde
        dort nur die AUFTRAGSLISTE geleert - die Wartevermerke hier
        blieben stehen.

        Im Raster war das der eigentliche Fehler. Beim Betreten einer
        Seite bekommen alle 21 Kacheln einen Vermerk. Die naechste
        Taste bricht ihre Auftraege ab, der schnelle Pfad zeichnet aber
        nur zwei Kacheln neu - die anderen 19 fragen nie wieder nach.
        Ihre Vermerke veralteten, warte_pruefen() meldete ab da DAUERHAFT
        "es gibt etwas nachzuzeichnen", und die Hauptschleife zeichnete
        im Leerlauf immer und immer wieder, ohne dass je ein Cover kam.

        Ein abgebrochener Auftrag kommt nicht mehr. Auf ihn zu warten
        heisst, auf nichts zu warten. Was nach der Eingabe sichtbar ist,
        fragt beim naechsten Zeichnen ohnehin neu an - mit frischem
        Vermerk."""
        self._warte_start.clear()

    def get(self, path, ziel_b=0, ziel_h=0):
        """Das Original als (breite, hoehe, pix) oder None.

        ziel_b/ziel_h (Build 116): in welchen Kasten es spaeter soll.
        Bei JPEG wird dann gleich verkleinert dekodiert - siehe
        original_lesen(). Die ECHTEN Masse der Datei stehen danach in
        self.nativ[path]; jede Groessenrechnung muss sich nach ihnen
        richten, nicht nach dem, was hier zurueckkommt."""
        # ABSICHERUNG (siehe _art_path_in()): der Pfad kann jetzt None
        # sein, wenn es fuer einen Eintrag gar keinen Cover-Ordner gibt
        # (Sonderkategorie ohne Systemkey). Hier abfangen statt an jeder
        # der acht Aufrufstellen - alle wollen dasselbe: kein Pfad, kein
        # Bild.
        if not path:
            return None
        if path in self.cache:
            vorhanden = self.cache[path]
            # Ein gemerktes Bild taugt nur, wenn es den jetzt
            # verlangten Kasten noch ueberdeckt. Ein voll dekodiertes
            # taugt immer; ein verkleinertes nur fuer Kaesten, die
            # nicht groesser sind als beim ersten Mal. Ohne diese
            # Pruefung bekaeme der Trophaeenraum die Miniatur aus der
            # Spieleliste vorgesetzt und muesste sie hochrechnen.
            if (vorhanden is None or path in self._voll
                    or ziel_b <= 0 or ziel_h <= 0
                    or (vorhanden[0] >= ziel_b and vorhanden[1] >= ziel_h)):
                return vorhanden
        # WICHTIG (Bugfix): "Datei existiert nicht" (FileNotFoundError,
        # eine OSError-Unterklasse) ist ein STABILER Fall - sicher
        # dauerhaft zu cachen, da sich das waehrend der Sitzung normal-
        # erweise nicht mehr aendert. Eine BESCHAEDIGTE oder noch
        # UNVOLLSTAENDIGE Datei (z.B. waehrend eines noch laufenden
        # Kopier-/Downloadvorgangs) ist dagegen ein moeglicherweise
        # VORUEBERGEHENDER Zustand - struct.error/zlib.error traten
        # bisher NICHT gefangen ("except OSError" allein deckt das
        # nicht ab, waere sonst ein Absturz gewesen) und wurden trotzdem
        # als "nicht gefunden" dauerhaft gecacht, was ein spaeteres
        # erneutes Laden verhinderte, selbst wenn die Datei danach
        # vollstaendig und gueltig vorlag. Deshalb: bei einem
        # unerwarteten Format-/Dekomprimierungsfehler NICHT cachen -
        # naechster Zugriff versucht es einfach erneut.
        #
        # GEAENDERT (Build 116): das eigentliche Lesen steht jetzt in
        # original_lesen(), gemeinsam mit prewarm_thumb(). Der
        # Unterschied in der Fehlerbehandlung bleibt: existiert die
        # Datei nicht, ist das ein STABILER Fall und wird gemerkt; ist
        # sie kaputt oder gerade erst halb kopiert, wird nichts gemerkt,
        # damit der naechste Zugriff es erneut versucht.
        vorhanden = os.path.exists(path)
        gelesen = original_lesen(path, ziel_b or FREMD_MAX_KANTE,
                                 ziel_h or FREMD_MAX_KANTE)
        if gelesen is None and vorhanden:
            # Die Datei war da, ergab aber kein Bild - nicht merken.
            return None
        if gelesen is None:
            art, nativ = None, None
        else:
            w, h, pix, nativ = gelesen
            art = (w, h, pix)
        # Build 170: ein schon vorhandener Eintrag wird ueberschrieben -
        # seine Bytes muessen vorher vom Zaehler runter, sonst zaehlt
        # dasselbe Bild doppelt.
        self._original_bytes = (getattr(self, "_original_bytes", 0)
                                - self._bildbytes(self.cache.get(path)))
        self.cache[path] = art
        self._original_bytes += self._bildbytes(art)
        if nativ is not None:
            self.nativ[path] = nativ
            if (w, h) == nativ:
                self._voll.add(path)
            else:
                self._voll.discard(path)
        self.order.append(path)
        self._originale_verdraengen()
        return art

    @staticmethod
    def _bildbytes(art):
        """Wieviel Speicher belegt ein gemerktes Bild? Ein Eintrag
        'hier gibt es kein Cover' (None) belegt praktisch nichts.

        Bewusst mit Typpruefung statt nur try/except: ein
        versehentlich hineingeratener String waere indizierbar und
        haette hier klaglos 1 geliefert - ein Zaehler, der leise
        falsch zaehlt, ist schlimmer als einer, der 0 sagt. (Der
        eigene Test hat genau das gefunden.)"""
        if not isinstance(art, (tuple, list)) or len(art) < 3:
            return 0
        try:
            return len(art[2])
        except TypeError:
            return 0

    def _originale_verdraengen(self):
        """Die unskalierten Originale begrenzen - nach Stueckzahl UND
        nach Speicher.

        WARUM DIE STUECKZAHL ALLEIN NICHT REICHT (Build 170, aus der
        97.000-Spiele-Messung). LIMIT = 60 ist eine STUECKZAHL. Seit
        Build 119 werden Cover im ORIGINAL geladen statt auf
        Kastengroesse gestutzt - und ein Original ist eben nicht
        gleich gross wie das naechste:

            600x800   Cover  ->  1,9 MB   ->  60 Stueck = 115 MB
            1200x1600 Scan   ->  7,7 MB   ->  60 Stueck = 460 MB

        Auf einem Geraet mit rund 1 GB, das sich Linux mit dem
        FPGA-Kern teilt, ist die zweite Zeile kein theoretischer Fall
        mehr. Der Kommentar bei SCALED_BUDGET nennt diesen Cache
        sogar ausdruecklich ("daneben liegen die unskalierten
        Originale, 60 Stueck") - er war nur nie selbst begrenzt.

        Gebaut wie die bereits bewaehrte Verdraengung des skalierten
        Caches: ein Budget, dazu eine Mindestanzahl, damit auch bei
        sehr grossen Einzelbildern nie weniger Plaetze bleiben als
        zum Arbeiten noetig.

        DIE ZUSAGE IST DESHALB NICHT "hoechstens ORIGINAL_BUDGET",
        sondern "hoechstens das Groessere von ORIGINAL_BUDGET und
        ORIGINAL_MIN mal dem groessten Bild". Bei 7,7-MB-Scans sind
        das 62 MB statt der frueheren 460 MB. Die Mindestanzahl hat
        Vorrang, und das ist Absicht: ein Cache, der sich bei jedem
        Schritt selbst leert, liest jedes Cover neu von der Karte -
        genau der Haenger aus Build 120. Wer kleine Cover hat, merkt nichts - bei
        60 CRT-Covern (je ~60 KB) sind 3,6 MB weit unter dem Budget,
        dort greift weiterhin nur die Stueckzahl."""
        while self.order and (
                len(self.order) > self.LIMIT
                or (len(self.order) > self.ORIGINAL_MIN
                    and getattr(self, "_original_bytes", 0)
                    > self.ORIGINAL_BUDGET)):
            old = self.order.pop(0)
            self._original_bytes = (getattr(self, "_original_bytes", 0)
                                    - self._bildbytes(self.cache.get(old)))
            if self._original_bytes < 0:
                self._original_bytes = 0
            self.cache.pop(old, None)
            self.nativ.pop(old, None)
            self._voll.discard(old)

    # GEAENDERT (Build 74): frueher eine feste Stueckzahl (SCALED_LIMIT
    # = 20). Das war fuer CRT viel zu wenig und fuer HDMI eher zu viel -
    # ein CRT-Cover belegt rund 60 KB, ein HDMI-Cover ueber 2 MB. Mit
    # 20 Plaetzen fuer beide passte auf CRT nicht einmal eine ganze
    # Bildschirmseite (13 Zeilen) plus ein bisschen Umfeld hinein: beim
    # Hoch- und Runterscrollen fiel ein Cover schon wieder heraus, bevor
    # man es wiedersah, und musste erneut von der Karte gelesen werden.
    #
    # Genau das kostet laut Messung auf dem Geraet des Nutzers 11 ms im
    # Schnitt (max 26 ms) - nicht dramatisch, aber bei jedem Schritt,
    # und voellig unnoetig fuer ein Bild, das eben noch da war.
    #
    # Deshalb jetzt ein SPEICHER-Budget statt einer Stueckzahl: auf CRT
    # passen damit mehrere hundert Miniaturen hinein (die ganze
    # Umgebung, in der man sich bewegt), auf HDMI weiterhin nur eine
    # Handvoll grosser Bilder. SCALED_MIN sorgt dafuer, dass selbst bei
    # sehr grossen Einzelbildern nie weniger Plaetze bleiben als frueher.
    # ERHOEHT (Build 120, Nutzer-Rueckmeldung auf die Frage, ob der
    # zweite Durchlauf durch eine Liste deshalb schneller ist, weil der
    # erste noch rechnet: "ja, das stoert mich sehr").
    #
    # Er tut es, und dieser Wert war der Grund. Ein HDMI-Cover in der
    # ueblichen Groesse (231x420) belegt rund 388 KB - mit 24 MB passten
    # etwa sechzig Stueck hinein. Bei einer Liste mit tausenden
    # Eintraegen faellt ein Cover damit laengst wieder heraus, bevor man
    # es wiedersieht, und muss beim naechsten Vorbeikommen erneut von
    # der Karte gelesen und entpackt werden (gemessen 5-7 ms je Cover).
    # Genau das ist der Unterschied, den er zwischen erstem und zweitem
    # Durchlauf spuert.
    #
    # 96 MB fassen rund 250 HDMI-Cover - genug fuer die ganze Umgebung,
    # in der man sich beim Blaettern bewegt. Auf CRT belegt ein Cover
    # rund 50 KB, dort sind es entsprechend Tausende.
    #
    # WARUM NICHT NOCH MEHR: der MiSTer hat rund 1 GB, das sich Linux
    # mit dem FPGA-Kern teilt, und dieser Cache ist nicht der einzige -
    # daneben liegen die unskalierten Originale (self.cache, 60 Stueck).
    # 96 MB ist der Punkt, an dem der Nutzen praktisch ausgereizt ist,
    # ohne dass der Speicher zum Thema wird.
    SCALED_BUDGET = 96 * 1024 * 1024
    SCALED_MIN = 20                    # niemals weniger als bisher

    # BUILD 440: WELCHE KATEGORIEBILDER GESCHUETZT SIND. Seit Build 141
    # fliegen Kategoriebilder nie aus dem Speicher - gedacht fuer "zwei
    # Dutzend Bilder". Seit Build 433 laedt der Logo-Lader nach JEDEM
    # Ansichtswechsel alle Bilder der neuen Ansicht vor, in deren
    # Groessen; die der alten blieben geschuetzt liegen. Bei 1080p und
    # rund 30 Kategorien sind das je Ansicht 4 bis 67 MB - nach ein paar
    # Wechseln war kaum noch Platz fuer Spiele-Cover, und jede
    # Verdraengung musste an allen vorbei ("_ist_kategorie_logo <
    # _scaled_cache_put" im Ruckel-Protokoll des Nutzers).
    #
    # logo_schutz: die Kastengroessen (breite, hoehe) der Ansicht, in
    # der die Hauptseite gerade steht - vom Frontend gesetzt. Nur
    # Kategoriebilder in diesen Groessen sind geschuetzt; die anderen
    # werden verdraengt wie jedes Cover. None: alle (wie bis Build 439).
    # LOGO_SCHUTZ_MAX: auch geschuetzte Bilder belegen hoechstens so
    # viel; darueber fliegt das aelteste von ihnen zuerst.
    logo_schutz = None
    LOGO_SCHUTZ_MAX = SCALED_BUDGET // 2

    def _logo_geschuetzt(self, key):
        if not _ist_kategorie_logo(key[0]):
            return False
        schutz = self.logo_schutz
        if schutz is None:
            return True
        try:
            return (key[2], key[3]) in schutz
        except (IndexError, TypeError):
            return True

    def abbruch_setzen(self, frage):
        """BUILD 432 - EIN SEITENAUFBAU, DER AUF EINE TASTE WARTEN LAESST,
        HOERT MIT DEM LADEN AUF.

        GEMESSEN beim Nutzer (Ruckel-Protokoll, 1080p): nach dem Wechsel
        ins Raster lud das Nachzeichnen im Leerlauf alle Kategoriebilder
        in der neuen Groesse von der Karte - "PERF draw_page_cats: 1911
        ms" -, und ein Druck nach rechts lag in dieser Zeit 3433 ms beim
        Kernel. Die Probe zeigte den Hauptfaden in _thumb_cache_get()
        (Lesen, JPEG/zlib auspacken).

        frage ist eine Funktion "wartet eine Taste?" (vom Frontend:
        InputManager.eingabe_anstehend) oder None. Solange sie gesetzt
        ist, fragt get_scaled() VOR jedem Laden, das nicht aus dem
        Arbeitsspeicher kommt. Sagt sie einmal ja, liefert get_scaled()
        fuer den Rest dieses Aufbaus None fuer alles, was nicht schon im
        Speicher liegt - genau wie beim Blaettern (_defer_uncached), mit
        demselben Vermerk _deferred_something: das Nachzeichnen holt es
        nach, sobald wieder Ruhe ist. Das halbe Bild steht damit nie da,
        nur Platzhalter, und die Taste kommt sofort dran.

        Gefragt wird nur bei einem Fehltreffer im Speicher - ein Treffer
        kostet keine Frage."""
        self.abbruch_frage = frage
        self._abgebrochen = False

    def ram_leeren(self):
        """Beide Speicher-Caches leeren, ohne die Karte anzufassen.

        NUR FUER MESSUNGEN (Build 188, siehe fe/bench.py). Im Betrieb
        wird nichts davon gerufen - Verdraengung geschieht dort nach
        Budget, nicht auf Zuruf.

        WOZU. Der Bench kannte bisher zwei Zustaende: "kalt" (die
        Miniatur muss erst gerechnet werden) und "warm" (sie liegt im
        RAM). Dazwischen liegt aber der Fall, der beim Scrollen durch
        eine grosse Sammlung der HAEUFIGSTE ist: die Miniatur liegt auf
        der KARTE, aber nicht mehr im Speicher - verdraengt, oder das
        Frontend wurde neu gestartet. Der Weg dorthin ist Lesen,
        Entpacken und Eintragen, und der stand in keiner Zahl.

        Geleert werden beide Ebenen, sonst misst man sich selbst in die
        Tasche: 'scaled' haelt die fertigen Kaesten, 'cache' die
        entpackten Originale. Bleibt eines davon stehen, ist der
        naechste Durchgang immer noch halb warm."""
        self.scaled = {}
        self.scaled_order = []
        self.scaled_bytes = 0
        self.cache = {}
        self.order = []
        self._original_bytes = 0

    # BUILD 344: wieviel fertige Miniaturen beim Spielstart im Speicher
    # bleiben. Bench 25, Abschnitt T: waehrend eines Spiels belegte das
    # Frontend 131 MB, nach dem Start 72 MB - der Unterschied sind
    # Cover, die niemand ansieht, solange das Spiel laeuft. Linux hat
    # auf dem MiSTer 491 MB fuer alles. Behalten werden die JUENGSTEN
    # Miniaturen bis zu diesem Budget - das ist die Seite, auf die man
    # nach dem Spiel zurueckkommt, und die soll ohne Karte dastehen.
    SPIEL_BEHALTEN = 16 * 1024 * 1024

    def fuer_spiel_freigeben(self, behalten=None):
        """Vor einem Spiel: die Originale ganz, die fertigen Miniaturen
        bis auf die juengsten SPIEL_BEHALTEN Byte aus dem Speicher
        nehmen. Liefert die freigegebenen Bytes.

        Was BLEIBT, und warum:
          - "kein Cover"-Eintraege (None) in den Originalen: sie kosten
            nichts und ersparen beim Zurueckkommen je Spiel einen Blick
            auf die Karte.
          - die juengsten Miniaturen: die Seite, auf der man war. Ohne
            sie kaeme das erste Bild nach dem Spiel von der Karte - genau
            die Zeit, die Build 344 bei der Rueckkehr einspart.
        Auf der Karte wird nichts angefasst; alles Weggenommene kommt
        beim Blaettern von dort wieder (Abschnitt B: "Karte")."""
        grenze = self.SPIEL_BEHALTEN if behalten is None else behalten
        frei = 0
        # Originale: nur die mit Bild
        for pfad in list(self.cache):
            art = self.cache[pfad]
            if art is not None:
                frei += self._bildbytes(art)
                del self.cache[pfad]
                self.nativ.pop(pfad, None)
                self._voll.discard(pfad)
        self.order = [p_ for p_ in self.order if p_ in self.cache]
        self._original_bytes = 0
        # Miniaturen: von hinten (juengste zuerst) bis zum Budget
        alt = getattr(self, "scaled", {})
        reihe = getattr(self, "scaled_order", [])
        behalten_k, gesehen, summe = [], set(), 0
        for k in reversed(reihe):
            if k in gesehen or k not in alt:
                continue
            gesehen.add(k)
            groesse = len(alt[k][2])
            if behalten_k and summe + groesse > grenze:
                continue
            behalten_k.append(k)
            summe += groesse
        behalten_k.reverse()
        bleibt = set(behalten_k)
        frei += sum(len(v[2]) for k, v in alt.items() if k not in bleibt)
        self.scaled = {k: alt[k] for k in behalten_k}
        self.scaled_order = behalten_k
        self.scaled_bytes = summe
        return frei

    def _scaled_cache_put(self, key, result):
        if not hasattr(self, "scaled"):
            self.scaled = {}
            self.scaled_order = []
            self.scaled_bytes = 0
        self.scaled[key] = result
        self.scaled_order.append(key)
        self.scaled_bytes = getattr(self, "scaled_bytes", 0) + len(result[2])
        geschuetzt_bytes = None                  # Build 440: erst bei Bedarf
        while (len(self.scaled_order) > self.SCALED_MIN
               and self.scaled_bytes > self.SCALED_BUDGET):
            # GEAENDERT (Build 141, Nutzer-Rueckmeldung: "wenn man
            # durch die Galerie scrollt und dann zurueck auf die
            # Hauptseite geht, gibt es ab und zu einen kleinen
            # Haenger - nicht immer, ab und zu").
            #
            # Die Verdraengung war reines FIFO: was zuerst hereinkam,
            # flog zuerst raus. Die Kategorie-Logos kommen als ERSTE
            # herein (beim Start, auf der Hauptseite) und sind mit bis
            # zu 900 Bildpunkten Breite die GROESSTEN Bilder im ganzen
            # Frontend. Ein Galerie-Cover belegt auf HDMI 624 KB - nach
            # rund 150 gescrollten Eintraegen sind die 96 MB voll, und
            # die Aeltesten, die fliegen, sind genau die Logos.
            #
            # Beim Zuruecksehen muss das Logo dann neu von der Karte
            # gelesen und entpackt werden. Fuer genau diesen Fall steht
            # weiter oben eine Messung vom Geraet: 722 ms fuer
            # CONTINUE.art. Und es erklaert das "ab und zu" exakt: kurz
            # gescrollt, Logo noch da, kein Haenger.
            #
            # Fuer den Festplatten-Cache gibt es diesen Schutz laengst
            # (_geschuetzte_cache_dateien) - fuer den Arbeitsspeicher
            # fehlte er. Es sind zwei Dutzend Bilder, und ausgerechnet
            # die, zu denen man immer zurueckkommt.
            # Build 440: geschuetzt ist nur, was _logo_geschuetzt() sagt,
            # und auch das nur bis LOGO_SCHUTZ_MAX - darueber geht das
            # aelteste geschuetzte Bild zuerst.
            if geschuetzt_bytes is None:
                geschuetzt_bytes = 0
                for _k in self.scaled_order:
                    if self._logo_geschuetzt(_k):
                        _e = self.scaled.get(_k)
                        if _e is not None:
                            geschuetzt_bytes += len(_e[2])
            logos_zuerst = geschuetzt_bytes > self.LOGO_SCHUTZ_MAX
            old = None
            for _i, _k in enumerate(self.scaled_order):
                if self._logo_geschuetzt(_k) == logos_zuerst:
                    old = self.scaled_order.pop(_i)
                    break
            if old is not None and logos_zuerst:
                _e = self.scaled.get(old)
                if _e is not None:
                    geschuetzt_bytes -= len(_e[2])
            if old is None:
                # Nur noch Logos drin - dann lieber das Budget
                # ueberschreiten als das wegwerfen, was gleich wieder
                # gebraucht wird. Kann in der Praxis nicht vorkommen
                # (zwei Dutzend Logos sprengen keine 96 MB), steht hier
                # aber, damit die Schleife unter keinen Umstaenden
                # endlos laeuft.
                break
            alt = self.scaled.pop(old, None)
            if alt is not None:
                self.scaled_bytes -= len(alt[2])

    def im_ram(self, path, max_w, max_h):
        """Liegt das Bild in dieser Kastengroesse schon im
        Arbeitsspeicher? (Build 320, fuer den Vorausleser - der fragt
        das je Schritt und soll dafuer nicht auf die Karte sehen.)"""
        return (path, "box", max_w, max_h) in getattr(self, "scaled", {})

    def nur_im_ram_fehlt(self, path, max_w, max_h):
        """True, wenn die Miniatur auf der KARTE liegt, aber nicht im
        Arbeitsspeicher.

        Genau diese Faelle lohnt sich nachzuladen (Build 125): rechnen
        muss dafuer niemand mehr, es fehlt nur das Lesen und Auspacken.
        Alles andere - schon im RAM, oder ueberhaupt nicht vorhanden -
        gehoert nicht in die Nachladeliste."""
        if not path:
            return False
        if (path, "box", max_w, max_h) in getattr(self, "scaled", {}):
            return False
        return thumb_cache_has(path, max_w, max_h)

    def nachgeladen_eintragen(self, path, max_w, max_h, ergebnis):
        """Eine vom Nachlade-Thread gelesene Miniatur in den RAM-Cache
        legen. AUSSCHLIESSLICH aus dem Hauptthread zu rufen - siehe den
        Kopfkommentar von fe/nachladen.py fuer die Begruendung."""
        if not ergebnis or len(ergebnis) != 3:
            return False
        box_key = (path, "box", max_w, max_h)
        if box_key in getattr(self, "scaled", {}):
            return False
        self._scaled_cache_put(box_key, ergebnis)
        return True

    def get_scaled(self, path, max_w, max_h, auslagern_ok=False):
        """auslagern_ok (Build 105): darf eine noch nicht berechnete
        Miniatur an den Arbeitsprozess abgegeben werden?

        Standard False, und das ist die wichtige Voreinstellung. True
        heisst "liefert in diesem Fall vielleicht None, obwohl es das
        Cover gibt" - das darf nur setzen, wer damit umgehen kann, also
        ein Zeichenpfad, der gleich darauf noch einmal gerufen wird
        (Cover-Panel und Kategorie-Kasten, beide ueber den
        COVER_SETTLE-Nachlader abgesichert).

        Alle uebrigen Aufrufer brauchen ein Ergebnis: das Vorwaermen
        beim Start wuerde sonst stillschweigend gar nichts waermen, und
        Einmal-Anzeigen wie Trophaeenraum oder Attract-Modus haetten
        einfach ein leeres Bild. Genau das hat
        tools/test_cover_prewarm.py beim ersten Anlauf gefunden, als
        das Auslagern noch fuer alle galt."""
        _t0 = time.monotonic()
        r = self._get_scaled_impl(path, max_w, max_h, auslagern_ok)
        _dt = time.monotonic() - _t0
        if _dt > 0.025:
            LOG("PERF cover: %.0f ms (%s)" % (_dt * 1000, os.path.basename(path)))
        return r

    def _get_scaled_impl(self, path, max_w, max_h, auslagern_ok=False):
        """Bild in die verfuegbare Flaeche einpassen. Kleine Cover werden
        ganzzahlig hochskaliert (Pixel-Look). Cover, die groesser als die
        Box sind, werden seit v1.8.1 per Nearest-Neighbor VERKLEINERT statt
        unskaliert zu bleiben - sonst ragen sie ueber den reservierten
        Platz hinaus und ueberlappen den Info-Text darunter."""
        if not path or max_w <= 0 or max_h <= 0:
            return None
        if not hasattr(self, "scaled"):
            self.scaled = {}
            self.scaled_order = []

        # Festplatten-Cache ZUERST pruefen - noch VOR dem Dekodieren des
        # Originals. Schluessel ist die verfuegbare Kastengroesse
        # (max_w/max_h), nicht die erst noch zu berechnende Zielgroesse -
        # die kennen wir ja erst, nachdem wir das Original (Breite/Hoehe)
        # kennen, und genau DAS Dekodieren wollen wir bei einem Treffer
        # ja gerade vermeiden. Ein Treffer hier ist ein reiner kleiner
        # Lesevorgang - schnell genug, um auch waehrend aktivem Scrollen
        # sofort zurueckgegeben zu werden (keine Defer-Pruefung noetig).
        box_key = (path, "box", max_w, max_h)
        if box_key in self.scaled:
            return self.scaled[box_key]
        # BUILD 432: wartet eine Taste, wird nicht mehr geladen - siehe
        # abbruch_setzen().
        _frage = self.abbruch_frage
        if _frage is not None:
            if not self._abgebrochen:
                try:
                    self._abgebrochen = bool(_frage())
                except Exception:                        # noqa: BLE001
                    self._abgebrochen = False
                if self._abgebrochen:
                    self.abbrueche += 1
            if self._abgebrochen:
                self._deferred_something = True
                self._defer_count += 1
                return None
        # BUILD 320: EINE GROSSE MINIATUR WIRD WAEHREND DER NAVIGATION
        # NICHT IM ZEICHENWEG GELESEN.
        #
        # NUTZERMELDUNG: "was mich auch noch ein wenig stoert ist das
        # scrollen in der listen ansicht mit eingeschalteten cover
        # wechsel das das nicht schneller laeuft".
        #
        # Der Absatz darueber sagt: "Ein Treffer hier ist ein reiner
        # kleiner Lesevorgang - schnell genug, um auch waehrend aktivem
        # Scrollen sofort zurueckgegeben zu werden (keine
        # Defer-Pruefung noetig)." Das stimmt fuer die Kacheln des
        # Rasters. Fuer das Cover der LISTENANSICHT stimmt es nicht,
        # und sein Bench vom 13.11. sagt es in zwei Zeilen:
        #
        #     Spieleliste liste   je Schritt Karte   159,28 ms
        #     Spieleliste liste   je Schritt warm     72,42 ms
        #
        # 87 ms Unterschied. Dieses Cover ist 733x909 - 2,7 MB roh,
        # und Abschnitt C misst fuer eine Miniatur von 1,7 MB schon
        # 99 ms Lesen und Auspacken. Jeder Schritt wartete also auf
        # die Karte, die Wiederholrate richtete sich danach (Abschnitt
        # L.3: Boden 227 ms), und heraus kamen gut vier Schritte je
        # Sekunde.
        #
        # JETZT: wird navigiert UND ist der Kasten gross UND liegt
        # eine echte Miniatur auf der Karte, gibt es hier None - genau
        # wie bei einem noch nicht gerechneten Cover. Geholt wird sie
        # vom Nachlade-Faden auf dem zweiten Kern (Lesen und Auspacken
        # geben die GIL frei), und zwar IM VORAUS, in Scrollrichtung -
        # siehe Frontend._vorauslesen(). Nach dem Loslassen holt der
        # Nachlader den Rest wie bisher.
        #
        # NUR MIT auslagern_ok. Das setzen genau die Zeichenwege, die
        # mit "kommt gleich" umgehen koennen (Boxart-Spalte, Kacheln,
        # Abzeichen). Wer ohne fragt, bekommt sein Bild wie bisher
        # sofort - sonst stuende irgendwo ein leerer Kasten, den
        # niemand nachfuellt.
        #
        # NICHT BEI DER MARKE "das Original passt" (Build 128). Die ist
        # acht Byte gross und heisst: hier gibt es nichts zu lesen, das
        # Original ist klein genug. Sie zu ueberspringen waere genau
        # das Aufblitzen aus Build 92 - siehe den Absatz weiter unten.
        # Deshalb wird nach der GROESSE der Datei gefragt, nicht nur
        # danach, ob es sie gibt.
        if (auslagern_ok and self._defer_uncached
                and max_w * max_h * 4 >= GROSSE_MINIATUR_BYTES
                and thumb_cache_groesse(path, max_w, max_h)
                > GROSSE_MINIATUR_DATEI_MIN):
            self._deferred_something = True
            self._defer_count += 1
            self.gross_aufgeschoben = getattr(
                self, "gross_aufgeschoben", 0) + 1
            return None
        # NEU (Nutzerwunsch: "Performance auf echter Hardware messen") -
        # ein Festplatten-Cache-TREFFER ist so schnell (im Sandbox-Test
        # ~5-7ms), dass er die PERF-Schwelle weiter unten (>25ms) nie
        # erreicht - Treffer blieben dadurch bisher im Log UNSICHTBAR,
        # obwohl gerade DAS die interessante Frage ist ("greift der
        # Cache auf echter Hardware ueberhaupt?"). Deshalb hier ein
        # eigenes, unmittelbares Log-Signal, unabhaengig von der
        # Zeitschwelle - bewusst mit Zeitmessung, damit sich Treffer
        # und Fehltreffer direkt aus echten Log-Daten vergleichen lassen.
        _tcache_t0 = time.monotonic()
        # Build 203: das Nachziehen auf JPG darf nur im Stillstand
        # laufen. _defer_uncached steht, solange aktiv geblaettert
        # wird (siehe _sync_cover_defer in frontend.py) - genau dann
        # hat das Geraet keine Luft fuer einen Schreib-Thread.
        # nein_gilt: das gemerkte "fehlt" NICHT verwenden, solange wir
        # auf den Arbeitsprozess warten - er schreibt die Datei gerade,
        # und zwar in einem anderen Prozess (Build 222).
        disk_hit = _thumb_cache_get(path, max_w, max_h,
                                    not self._defer_uncached,
                                    box_key not in self._warte_start)
        # NEU (Build 128): die Marke "das Original passt" ist KEIN
        # Bildtreffer - sie sagt nur, dass hier nichts zu rechnen ist.
        # Das Original muss trotzdem noch dekodiert werden.
        #
        # WICHTIG ist, was gleich darunter NICHT passiert: bei einer
        # Marke wird die Ueberspring-Pruefung (_defer_uncached)
        # uebergangen. Sonst waere genau der Fehler von Build 92 zur
        # Haelfte zurueck - das Cover wuerde beim Scrollen wieder
        # uebersprungen und danach nachgeladen, also das Aufblitzen aus
        # dem Video des Nutzers.
        #
        # Das ist erlaubt, weil es messbar nichts kostet: die Marke
        # ersetzt eine Cache-Datei, deren Lesen 5.9 ms brauchte, durch
        # ein Dekodieren, das 4.8 ms braucht. Der Zeichenpfad wird an
        # dieser Stelle also nicht langsamer, sondern schneller.
        marke = disk_hit is ORIGINAL_PASST
        if marke:
            disk_hit = None
        if disk_hit is not None:
            _tcache_dt = (time.monotonic() - _tcache_t0) * 1000
            # GEAENDERT (Build 91): die Einzelzeile je Treffer lief bei
            # JEDEM gezeichneten Cover - in einer langen Sitzung sind das
            # Tausende Zeilen, die das eigentlich Interessante zudecken.
            # Sie steht jetzt nur noch bei eingeschalteter Messung; immer
            # mitgezaehlt wird stattdessen die BILANZ (siehe unten).
            if LOG_JEDEN_TREFFER:
                LOG("THUMB_CACHE Treffer: %.1fms (%s, %dx%d)"
                    % (_tcache_dt, os.path.basename(path), max_w, max_h))
            _bilanz_zaehlen(True)
            self._scaled_cache_put(box_key, disk_hit)
            # Falls auf genau dieses Cover gewartet wurde: angekommen.
            self._warte_start.pop(box_key, None)
            return disk_hit

        # Waehrend aktiv gescrollt wird: ein noch nicht dekodiertes Cover
        # NICHT hier (im Zeichen-/Scroll-Pfad) dekodieren - das ruckelt auf
        # der schwachen CPU. Stattdessen ueberspringen; kurz nach dem
        # letzten Tastendruck laedt die Idle-Nachzeichnung es nach (siehe
        # COVER_SETTLE in der Hauptschleife).
        if not marke and self._defer_uncached and path not in self.cache:
            # NEU (siehe _settle_needed in frontend.py): festhalten,
            # DASS hier tatsaechlich etwas uebersprungen wurde. Nur dann
            # muss der COVER_SETTLE-Nachlader spaeter ueberhaupt neu
            # zeichnen - liegen alle Cover bereits im Cache (der
            # Normalfall, sobald der Festplatten-Cache warm ist), gibt es
            # nichts nachzuladen, und der komplette Seitenaufbau nach
            # jedem Stillstand entfaellt.
            self._deferred_something = True
            self._defer_count += 1
            return None
        # NEU (Build 105): im STILLSTAND ist die Miniatur nicht auf der
        # Karte - genau hier stand bisher der 200-500-ms-Ruckler. Erst den
        # Arbeitsprozess fragen; nimmt er an, wird diese Runde nichts
        # gezeichnet und der COVER_SETTLE-Nachlader holt es, sobald die
        # Datei da ist (siehe warte_pruefen() und den Leerlauf-Zweig in
        # frontend.py).
        #
        # Bewusst NACH der Defer-Pruefung darueber: waehrend aktiv
        # gescrollt wird, ist der billige Sprung oben richtig - der
        # Eintrag wechselt ohnehin gleich wieder.
        if (not marke and auslagern_ok and not self._defer_uncached
                and self._auslagern_versuchen(box_key, path, max_w, max_h)):
            self._deferred_something = True
            self._defer_count += 1
            return None
        base = self.get(path, max_w, max_h)
        if not base:
            return None
        w, h, pix = base
        # Build 116: Entscheidungen nach den ECHTEN Massen der Datei.
        # Bei einem verkleinert dekodierten JPEG stimmt (w, h) nicht mehr
        # damit ueberein - wuerde man danach rechnen, landete das Bild
        # mal ein paar Bildpunkte neben der bisherigen Groesse und
        # gelegentlich sogar im Hochskalier-Zweig.
        nw, nh = self.nativ.get(path, (w, h))

        if nw <= max_w and nh <= max_h:
            # Kein hartes Limit mehr wie in v1.8.1 (dort noch 4x) - seit
            # v1.9 hat die Boxart-Spalte deutlich mehr Platz, ein Deckel
            # von 4x liess kleine Cover unnoetig klein und von Leerraum
            # umgeben wirken. 10x ist grosszuegig genug, um jede Box zu
            # fuellen, aber immer noch klein genug, um den Speicher- und
            # Rechenaufwand des Nearest-Neighbor-Upscales im Rahmen zu
            # halten (der Skalierungs-Cache ist ohnehin nach
            # Speicherbudget begrenzt, siehe SCALED_BUDGET).
            scale = max(1, min(max_w // nw, max_h // nh, 10))
            if scale == 1:
                self._scaled_cache_put(box_key, base)
                # BUGFIX (Build 92, Nutzer-Rueckmeldung: "das passiert bei
                # NES, Master System, Atari 2600, Atari 5200, Jaguar, Sega
                # 32X, Arcade ... was mir aufgefallen ist, dass die Boxarts
                # in diesen Kategorien andere GROESSEN haben im Gegensatz
                # zu den anderen - kann es daran liegen?").
                #
                # Ja, genau daran. Hier wurde bisher NICHTS auf der Karte
                # abgelegt, mit der Begruendung "das Bild passt genau, ein
                # Eintrag waere byte-identisch zum Original". Stimmt - und
                # ist trotzdem falsch, wegen zweier Folgen:
                #
                #   1. thumb_cache_has() meldet fuer dieses Cover FUER
                #      IMMER "nicht da". "Miniaturen vorbereiten" rechnet
                #      es also bei JEDEM Durchlauf neu und hakt es nie ab -
                #      diese Systeme konnten durch das Vorbereiten gar
                #      nicht schneller werden.
                #   2. Der Treffer weiter oben (_thumb_cache_get) kommt VOR
                #      der Ueberspring-Pruefung. Ohne Eintrag laeuft jeder
                #      Aufruf in diese Pruefung, und sobald der Rohbild-
                #      Cache (60 Eintraege) das Cover verdraengt hat, wird
                #      beim Scrollen wieder uebersprungen - genau das
                #      Aufblitzen und Nachladen aus dem Video.
                #
                # Betroffen ist ein schmales Band: Cover, die in den Kasten
                # passen, aber nicht um einen GANZZAHLIGEN Faktor >= 2
                # kleiner sind. Deshalb traf es nur die Systeme, deren
                # Scans zufaellig in diesem Bereich liegen.
                #
                # GEAENDERT (Build 128): eine MARKE statt der Kopie. Die
                # beiden oben genannten Folgen bleiben beide behoben -
                # thumb_cache_has() sagt weiterhin "da", und der Treffer
                # kommt weiterhin vor der Ueberspring-Pruefung (siehe
                # dort). Was wegfaellt, ist nur die halbe Megabyte
                # Kopie, die langsamer zu lesen war als das Original zu
                # dekodieren. Siehe den Kommentarblock bei
                # ORIGINAL_PASST.
                if not marke:
                    _thumb_cache_put_marke_async(path, max_w, max_h)
                return base
            # BUGFIX (Nutzer-Rueckmeldung: "beim Scrollen durch viele
            # ROMs ruckelt es spuerbar"): die Defer-Pruefung oben
            # schuetzte bisher NUR vor dem erneuten DEKODIEREN, nicht
            # vor der hier folgenden Skalierung. Bei grossen Sammlungen
            # (mehr Cover, als das Speicherbudget des Skalierungs-
            # Caches gleichzeitig fasst, pro
            # Sitzung) wird der Skalierungs-Cache haeufiger geleert als
            # der Rohbild-Cache (LIMIT=60) - ein bereits dekodiertes,
            # aber "verdraengtes" Cover wurde beim erneuten Vorbeiscrollen
            # trotzdem JEDES Mal neu skaliert, obwohl aktiv gescrollt
            # wurde. Jetzt: dieselbe Verzoegerung gilt auch hier.
            if self._defer_uncached:
                # NEU (siehe _settle_needed in frontend.py): festhalten,
                # DASS hier tatsaechlich etwas uebersprungen wurde. Nur dann
                # muss der COVER_SETTLE-Nachlader spaeter ueberhaupt neu
                # zeichnen - liegen alle Cover bereits im Cache (der
                # Normalfall, sobald der Festplatten-Cache warm ist), gibt es
                # nichts nachzuladen, und der komplette Seitenaufbau nach
                # jedem Stillstand entfaellt.
                self._deferred_something = True
                self._defer_count += 1
                return None
            _bilanz_zaehlen(False)
            sw, sh, out = _hochskalieren(pix, w, h, scale)
            result = (sw, sh, bytes(out))
            self._scaled_cache_put(box_key, result)
            # WICHTIGE QUALITAETS-REGEL (siehe Modul-Kommentar oben):
            # hier wird IMMER vom soeben aus dem Original berechneten
            # "result" gespeichert, NIEMALS von einer schon vorhandenen
            # Miniatur aus - so bleibt die gespeicherte Datei bit-
            # identisch zu einer frischen Berechnung.
            #
            # GEAENDERT: _thumb_cache_put_async() statt _thumb_cache_put()
            # - siehe deren Docstring in fe/art.py (spart ca. 30% der
            # gemessenen Blockierzeit, da das Wegschreiben jetzt im
            # Hintergrund passiert statt die Anzeige des bereits fertig
            # berechneten "result" weiter zu verzoegern).
            _thumb_cache_put_async(path, max_w, max_h, sw, sh, result[2])
            return result

        # Bild ist in mindestens einer Richtung groesser als die Box -
        # verkleinern statt es unskaliert ueberstehen zu lassen.
        # Gerechnet nach den ECHTEN Massen (siehe oben), damit dieselbe
        # Zielgroesse herauskommt wie vor Build 116 - die Miniatur auf
        # der Karte traegt den Kasten im Schluessel, nicht die
        # Zielgroesse, und muss ueber Fassungen hinweg dieselbe bleiben.
        tw, th = zielmass(nw, nh, max_w, max_h)
        # Gleicher Bugfix wie beim Hochskalieren oben (siehe dortiger
        # Kommentar) - auch die (teurere) Verkleinerung wird waehrend
        # aktivem Scrollen verzoegert, wenn sie noch nicht im
        # Skalierungs-Cache liegt.
        if self._defer_uncached:
            # NEU (siehe _settle_needed in frontend.py): festhalten,
            # DASS hier tatsaechlich etwas uebersprungen wurde. Nur dann
            # muss der COVER_SETTLE-Nachlader spaeter ueberhaupt neu
            # zeichnen - liegen alle Cover bereits im Cache (der
            # Normalfall, sobald der Festplatten-Cache warm ist), gibt es
            # nichts nachzuladen, und der komplette Seitenaufbau nach
            # jedem Stillstand entfaellt.
            self._deferred_something = True
            self._defer_count += 1
            return None
        _bilanz_zaehlen(False)
        data = _verkleinern(pix, w, h, tw, th)
        if data is None:
            return None
        result = (tw, th, data)
        self._scaled_cache_put(box_key, result)
        # WICHTIGE QUALITAETS-REGEL (siehe Modul-Kommentar oben): immer
        # das soeben aus dem Original berechnete "result" speichern,
        # niemals eine bereits vorhandene Miniatur weiterverarbeiten.
        #
        # GEAENDERT: _thumb_cache_put_async() statt _thumb_cache_put() -
        # gleicher Grund wie beim Hochskalieren oben.
        _thumb_cache_put_async(path, max_w, max_h, tw, th, result[2])
        return result


# NEU (Build 91, Nutzer-Rueckmeldung: "irgendwie hab ich das Gefuehl,
# dass der letzte Build nicht greift, was das Scrollen angeht - ein paar
# Mal kalt neu gestartet und das Verhalten ist das alte").
#
# Genau diese Frage war bisher nur ueber Umwege zu beantworten. Die
# Bilanz macht aus dem Gefuehl eine Zahl: greift der Zwischenspeicher,
# stehen dort fast nur Treffer. Steht dort eine hohe Fehltreffer-Quote,
# wird tatsaechlich immer wieder neu gerechnet - und DANN lohnt es sich,
# nach dem Warum zu suchen (Vorbereiten nie gelaufen, Verdraengung,
# geaenderte Kastengroesse).
LOG_JEDEN_TREFFER = False     # die Einzelzeile je Cover - nur zum Messen
_bilanz = [0, 0]              # [Treffer, Fehltreffer]
_bilanz_gemeldet = [0]


def _bilanz_zaehlen(treffer):
    _bilanz[0 if treffer else 1] += 1
    gesamt = _bilanz[0] + _bilanz[1]
    # Alle 50 Vorgaenge eine kompakte Zeile - haeufig genug, um beim
    # Mitlesen etwas zu sehen, selten genug, um das Log nicht zu fluten.
    if gesamt - _bilanz_gemeldet[0] >= 50:
        _bilanz_gemeldet[0] = gesamt
        LOG("THUMB_CACHE Bilanz: %d Treffer, %d Fehltreffer (%d%% Treffer)"
            % (_bilanz[0], _bilanz[1], _bilanz[0] * 100 // max(1, gesamt)))


def thumb_cache_bilanz():
    """(Treffer, Fehltreffer) dieser Sitzung."""
    return tuple(_bilanz)


def thumb_cache_stand():
    """(Anzahl Dateien, Obergrenze, belegte Bytes) im Miniaturen-
    Zwischenspeicher des AKTUELLEN Modus (hd/ oder sd/).

    NEU (Nutzerfrage: "die Miniaturen werden ja gecacht, quasi
    gespeichert, und nicht immer neu erstellt? Kam mir gerade so vor").
    Die Frage war bisher nur ueber Umwege zu beantworten. Ein Durchlauf
    von "Miniaturen vorbereiten" schreibt die Zahl jetzt ins Log - steht
    sie an der Obergrenze, verdraengt sich die Sammlung selbst und genau
    dann wird tatsaechlich immer wieder neu gerechnet.

    Kostet ein os.listdir (auf dem Geraet des Nutzers 167 ms bei 7700
    Dateien) - vertretbar, weil es EINMAL am Ende eines Vorgangs laeuft,
    der ohnehin Minuten dauert."""
    n = 0
    bytes_ = 0
    try:
        for unterordner, _dirs, dateien in os.walk(THUMB_CACHE_DIR):
            for f in dateien:
                if not f.endswith(".art"):
                    continue
                n += 1
                try:
                    bytes_ += os.path.getsize(os.path.join(unterordner, f))
                except OSError:
                    pass
    except OSError:
        pass
    return n, thumb_cache_grenze(), bytes_


def thumb_cache_namen(ordner=None):
    """Die Schluessel aller Miniaturen im Ordner des aktuellen (oder
    angegebenen) Modus, als Menge (Build 376, "Miniaturen pruefen").
    256 Verzeichnisse lesen statt hunderttausend Dateien einzeln
    fragen."""
    namen = set()
    try:
        for _u, _d, dateien in os.walk(ordner or THUMB_CACHE_DIR):
            for f in dateien:
                if f.endswith(".art"):
                    namen.add(f[:-4])
    except OSError:
        pass
    return namen


def thumb_cache_stand_modus(hd):
    """Wie thumb_cache_stand(), aber fuer einen BESTIMMTEN Modus statt
    fuer den gerade aktiven. Der Menuepunkt zum Leeren muss beide Zahlen
    nebeneinander zeigen koennen - man raeumt ja meistens genau den
    Modus weg, in dem man gerade NICHT unterwegs ist."""
    ordner = os.path.join(THUMB_CACHE_BASE, "hd" if hd else "sd")
    n = 0
    bytes_ = 0
    try:
        for unter, _d, dateien in os.walk(ordner):
            for f in dateien:
                if not f.endswith(".art"):
                    continue
                n += 1
                try:
                    bytes_ += os.path.getsize(os.path.join(unter, f))
                except OSError:
                    pass
    except OSError:
        pass
    return n, bytes_


def thumb_cache_leeren(hd):
    """Loescht den Miniaturen-Zwischenspeicher EINES Modus.

    NEUES FEATURE (Build 91, Nutzerwunsch: "vielleicht sollten wir noch
    einbauen, dass man per Hand den Cache fuer SD sowie HD unter System/
    Wartung einmal leeren kann"). Bis dahin ging das nur ueber SSH.

    Loescht bewusst NUR .art-Dateien und liegengebliebene .art.tmp -
    alles andere in dem Ordner ruehrt die Funktion nicht an, und die
    Unterordner selbst bleiben stehen (sie werden sofort wieder
    gebraucht). Setzt danach den Mitzaehler zurueck, damit die
    Verdraengung nicht mit einer veralteten Zahl weiterrechnet."""
    global _thumb_cache_anzahl
    ordner = os.path.join(THUMB_CACHE_BASE, "hd" if hd else "sd")
    entfernt = 0
    fehler = 0
    try:
        for unter, _d, dateien in os.walk(ordner):
            for f in dateien:
                if not (f.endswith(".art") or ".art.tmp" in f):
                    continue
                try:
                    os.remove(os.path.join(unter, f))
                    entfernt += 1
                except OSError:
                    fehler += 1
    except OSError:
        pass
    _thumb_cache_anzahl = None
    LOG("THUMB_CACHE geleert (%s): %d Dateien entfernt%s"
        % ("hd" if hd else "sd", entfernt,
           ", %d nicht loeschbar" % fehler if fehler else ""))
    return entfernt


def thumb_cache_neu_zaehlen():
    """Nach dem Aufraeumen (Build 442): die gemerkte Zahl der Miniaturen
    stimmt nicht mehr - beim naechsten Schreiben wird nachgezaehlt."""
    global _thumb_cache_anzahl
    _thumb_cache_anzahl = None


def geschuetzte_miniaturen():
    """Die vollen Pfade, die nie verdraengt werden (Kategorielogos)."""
    return set(_geschuetzte_cache_dateien)


def thumb_cache_groesse(path, w, h):
    """Groesse der Cache-Datei in Byte - oder -1, wenn es sie nicht
    gibt (Build 320).

    Unterschied zu thumb_cache_has(): dort reicht "es gibt sie". Hier
    muss die Marke "das Original passt" (acht Byte) von einer echten
    Miniatur zu unterscheiden sein, ohne die Datei zu oeffnen."""
    try:
        return os.stat(_thumb_cache_path(
            _thumb_cache_key(path, w, h))).st_size
    except OSError:
        return -1


def thumb_cache_has(path, w, h):
    """Liegt die Miniatur fuer diese Kastengroesse schon auf der Karte?
    Nur eine Existenzpruefung - bewusst OHNE die Datei zu lesen und zu
    entpacken (das macht _thumb_cache_get()). Der Vorauslader fragt das
    fuer viele Eintraege hintereinander; ihn dafuer jedes Mal ein
    fertiges Bild entpacken zu lassen, das er gar nicht anzeigen will,
    waere reine Verschwendung."""
    try:
        return os.path.exists(_thumb_cache_path(_thumb_cache_key(path, w, h)))
    except OSError:
        return False


def zielmass(nw, nh, max_w, max_h):
    """Auf welche Groesse ein Bild von nw x nh in einem Kasten von
    max_w x max_h landet - oder None, wenn es hineinpasst und
    stattdessen ganzzahlig VERGROESSERT wird.

    HERAUSGELOEST (Build 116). Diese Rechnung stand an drei Stellen
    (Zeichenpfad, Vorbereitung, Arbeitsprozess) und muss ueberall
    dasselbe ergeben - der Schluessel des Miniaturen-Caches enthaelt den
    KASTEN, nicht die Zielgroesse. Laufen die Fassungen auseinander,
    legt die eine Seite Bilder unter einem Schluessel ab, unter dem die
    andere etwas anderes erwartet, und niemand merkt es.

    Und seit Build 116 braucht sie noch jemand: das verkleinerte
    Dekodieren. Der Unterschied ist nicht klein - ein 424x768-Cover in
    einem 360x420-Kasten wird 231x420, nicht 360x420. Wer den KASTEN
    als Dekodierziel nimmt, bekommt 371x672 statt 265x480 und verschenkt
    den halben Gewinn. Genau so war die erste Fassung, und die Messung
    hat es gezeigt: 89 statt 65 ms."""
    if nw <= max_w and nh <= max_h:
        return None
    sc = min(max_w / float(nw), max_h / float(nh))
    return max(1, int(nw * sc)), max(1, int(nh * sc))


def original_lesen(path, ziel_b=0, ziel_h=0):
    """Ein Bild von der Karte holen: (breite, hoehe, pix, (nb, nh)).
    None, wenn daraus nichts wird - NIE eine Ausnahme nach aussen.

    Das letzte Paar sind die ECHTEN Masse der Datei. Sie koennen von
    (breite, hoehe) abweichen, wenn verkleinert dekodiert wurde (siehe
    unten) - und jede Entscheidung ueber die Zielgroesse muss sich nach
    ihnen richten, nicht nach dem, was gerade im Speicher liegt.

    HERAUSGELOEST (Build 116), weil DREI Stellen dasselbe Bild lesen:
    ArtCache.get(), prewarm_thumb() und der Arbeitsprozess. Der
    Modul-Kommentar verlangt, dass eine gespeicherte Miniatur
    bit-identisch zu einer frisch berechneten ist - mit drei Fassungen
    desselben Ablaufs waere das irgendwann still auseinandergelaufen.
    Genau das war bei prewarm_thumb() schon passiert: die Funktion
    kannte NUR "ART1" und gab bei einem JPG "fehler" zurueck. Die
    fremden Cover aus Build 115 wurden dadurch von "Miniaturen
    vorbereiten" komplett uebergangen - jedes einzelne musste der
    Zeichenpfad berechnen, wieder und wieder.

    ziel_b/ziel_h: die KASTENGROESSE, in die das Bild spaeter soll.
    Bei JPEG dekodiert TurboJPEG dann gleich verkleinert - so klein wie
    moeglich, aber NIE unter der Groesse, die am Ende gebraucht wird.
    Das spart nicht am Dekodieren (das ist ohnehin billig), sondern an
    der Flaechenmittelung danach, und die ist nach Build 115 der ganze
    Rest: gemessen 43,1 -> 13,8 ms auf CRT."""
    try:
        with open(path, "rb") as f:
            kopf = f.read(4)
            if kopf == b"ART1":
                w, h = struct.unpack("<HH", f.read(4))
                pix = zlib.decompress(f.read())
                if len(pix) != w * h * 4 or w <= 0 or h <= 0:
                    return None
                return w, h, pix, (w, h)
            if _BILDLIB is None:
                return None
            daten = kopf + f.read()
    except (OSError, struct.error, zlib.error, ValueError):
        return None
    # Erst die echten Masse aus dem Dateikopf holen (kostet nichts),
    # dann daraus das ECHTE Ziel rechnen - nicht den Kasten nehmen.
    nativ = _BILDLIB.masse(daten)
    dek_b = dek_h = 0
    if nativ and ziel_b > 0 and ziel_h > 0:
        ziel = zielmass(nativ[0], nativ[1], ziel_b, ziel_h)
        if ziel:
            dek_b, dek_h = ziel
    bild = _BILDLIB.decode(daten, dek_b, dek_h)
    if not bild:
        return None
    w, h, pix = bild
    return w, h, pix, (nativ or (w, h))


def prewarm_thumb(path, max_w, max_h):
    """Eine Miniatur berechnen und AUSSCHLIESSLICH auf der Karte ablegen.

    NEU (Build 73). Hintergrund, mit echten Messwerten vom Geraet des
    Nutzers: ein noch nicht vorberechnetes Cover kostet dort 200-500 ms
    (Entpacken des Originals + Verkleinern mit Flaechenmittelung, beides
    reines Python), das Zeichnen der Seite drumherum nur ~20 ms. Beim
    ersten Durchgang durch eine Liste faellt dieser Preis bei JEDEM
    Eintrag an - genau das, was der Nutzer als "das haengt 1-2 Sekunden"
    beschreibt. Beim zweiten Mal kostet dasselbe Cover 1-6 ms. Es geht
    hier also nicht darum, etwas schneller zu machen, sondern darum, den
    einmaligen Preis dorthin zu verschieben, wo niemand wartet.

    Rueckgabe: "treffer" (lag schon da), "fertig" (neu berechnet),
    "uebersprungen" (nichts zu tun - z.B. passt das Bild exakt, dann
    legt auch der Zeichenpfad nichts ab) oder "fehler".

    WICHTIG - was diese Funktion BEWUSST NICHT tut: sie fasst die
    Arbeitsspeicher-Caches von ArtCache (self.cache/self.scaled) mit
    keinem Byte an. Sie ist dafuer gedacht, aus einem HINTERGRUND-Thread
    aufgerufen zu werden, waehrend der Hauptthread zeichnet - und die
    beiden Caches sind Liste+Wurgeboerse ohne Sperre (siehe
    _scaled_cache_put()); zwei Threads darin gleichzeitig waeren genau
    die Sorte Fehler, die sich nie zuverlaessig nachstellen laesst.
    Deshalb liest sie ihr Original selbst ein, rechnet, schreibt die
    Datei - fertig. Der Zeichenpfad findet das Ergebnis spaeter ganz
    normal ueber _thumb_cache_get().
    """
    if max_w <= 0 or max_h <= 0:
        return "uebersprungen"
    if thumb_cache_has(path, max_w, max_h):
        return "treffer"
    # Original selbst einlesen - ueber DIESELBE Funktion wie
    # ArtCache.get(), aber ohne dessen Cache anzufassen (siehe
    # Docstring). Bis Build 115 stand hier eine eigene Fassung, die nur
    # "ART1" kannte; siehe original_lesen() fuer die Folgen.
    gelesen = original_lesen(path, max_w, max_h)
    if gelesen is None:
        return "fehler"
    return _prewarm_aus_gelesenem(path, max_w, max_h, gelesen)


def _skaliert_dekodierbar(path):
    """True, wenn dieses Bild VERKLEINERT dekodiert werden kann - also
    ein JPEG ist und die Bibliothek da ist.

    Das ist der Unterschied, der ueber die Rechenzeit entscheidet:
    TurboJPEG liefert 1/2, 1/4 oder 1/8 direkt aus dem Dekoder, libpng
    kann das nicht (siehe decode() in fe/bildlib.py). Fuer ein Bild, das
    verkleinert ankommt, muss die teure Flaechenmittelung nur noch ueber
    einen Bruchteil der Bildpunkte laufen."""
    if _BILDLIB is None:
        return False
    try:
        with open(path, "rb") as f:
            return f.read(3) == b"\xff\xd8\xff"
    except OSError:
        return False


def _arbeitskopie_aus_pixeln(path, w, h, pix):
    """Neben einem PNG eine JPEG-Arbeitskopie anlegen - aus BEREITS
    dekodierten Bildpunkten (Build 143).

    Der Nutzer fragte, ob die Arbeitskopien aus Build 129 nicht
    nachtraeglich auf dem MiSTer entstehen koennen. Das hier ist die
    billige Antwort: "Miniaturen vorbereiten" dekodiert jedes PNG
    ohnehin in voller Groesse (libpng kann nicht verkleinert
    dekodieren), die Bildpunkte liegen also schon da. Uebrig bleibt
    nur das JPEG-Kodieren. Ein eigener Durchlauf muesste beides tun.

    Was der Zeichenpfad davon hat, steht im Geraete-Profil: PNG-Cover
    kosteten dort 353-410 ms, JPEG-Cover 71-85 ms.

    DREI SICHERUNGEN, jede aus einem eigenen Grund:

    1. NUR IN UNSERE EIGENEN ORDNER. Die fremde Datenbank unter
       DOCS_BASE gehoert uns nicht - siehe den Kopfkommentar dort:
       "WIR SCHREIBEN DORT NIE HIN". Dasselbe gilt fuer Artpacks und
       fuer die Spiele-Ordner.
    2. NUR, WENN NOCH KEINE DA IST. Sonst schriebe jeder Durchlauf
       dieselbe Datei neu.
    3. FEHLER SIND KEINE FEHLER. Klappt das Kodieren oder Schreiben
       nicht (Karte voll, schreibgeschuetzt, Bibliothek fehlt), passiert
       einfach nichts. Ein Cover darf nie deshalb fehlen, weil eine
       Beschleunigung nicht geklappt hat - dieselbe Regel wie in
       mister_boxart.arbeitskopie_schreiben()."""
    if not path or not pix or w <= 0 or h <= 0:
        return False
    if path[-4:].lower() != ".png":
        return False
    eigene = [b for b in (ART_BASE, ART_HD) if b]
    if not any(path.startswith(b + os.sep) or path.startswith(b + "/")
               for b in eigene):
        return False
    ziel = path[:-4] + ".jpg"
    if os.path.exists(ziel):
        return False
    try:
        from fe import bildlib as _bl
        if not _bl.schreiben_verfuegbar():
            return False
        jpg = _bl.encode_jpeg(w, h, pix, 90)
        if not jpg:
            return False
        # Ueber eine .tmp-Datei und os.replace(): ein abgebrochener
        # Durchlauf darf kein halbes JPEG hinterlassen, das der
        # Zeichenpfad danach dem PNG vorzieht.
        tmp = ziel + ".tmp"
        with open(tmp, "wb") as fh:
            fh.write(jpg)
        os.replace(tmp, ziel)
        LOG("Arbeitskopie angelegt: %s" % os.path.basename(ziel))
        return True
    except Exception:                                    # noqa: BLE001
        try:
            os.remove(ziel + ".tmp")
        except OSError:
            pass
        return False


def prewarm_thumb_mehrfach(path, kaesten):
    """Mehrere Kastengroessen desselben Covers - mit EINEM Lesen und
    EINEM Dekodieren. Rueckgabe: Liste der Einzelergebnisse, in der
    Reihenfolge von "kaesten".

    NEU (Build 128). "Miniaturen vorbereiten" rechnet je Cover drei
    Kastengroessen (Liste, Kachel, Galerie-Cover). Bis Build 127 lief
    dafuer dreimal prewarm_thumb() - also dreimal die Datei von der
    SD-Karte lesen und dreimal dasselbe PNG dekodieren, um danach
    dreimal unterschiedlich zu verkleinern.

    Gemessen an einem 900x1200-PNG: Dekodieren 10.6 ms, Verkleinern
    zusammen 482 ms. Das Mehrfach-Dekodieren ist also nicht der grosse
    Posten - aber es ist reine Verschwendung, und auf der SD-Karte des
    MiSTer wiegt das Lesen schwerer als auf der Messmaschine.

    WICHTIG - was hier NICHT passiert: es wird keine fertige Miniatur
    weiterverarbeitet. Jede Kastengroesse wird aus DEMSELBEN dekodierten
    Original gerechnet, genau wie vorher. Die Regel aus dem
    Modul-Kommentar ("eine gespeicherte Miniatur ist bit-identisch zu
    einer frisch berechneten") bleibt damit unberuehrt; die Ergebnisse
    sind bitgenau dieselben wie bei drei Einzelaufrufen. Nachgewiesen in
    tools/test_vorbereiten_tempo.py."""
    ergebnisse = []
    offen = []
    for (bw, bh) in kaesten:
        if bw <= 0 or bh <= 0:
            ergebnisse.append("uebersprungen")
        elif thumb_cache_has(path, bw, bh):
            ergebnisse.append("treffer")
        else:
            ergebnisse.append(None)
            offen.append(len(ergebnisse) - 1)
    if not offen:
        return ergebnisse

    # KORRIGIERT (Build 129): bei JPEG ist gemeinsames Dekodieren FALSCH.
    #
    # Build 128 hat hier einmal auf das groesste Ziel dekodiert und alle
    # Kaesten daraus gerechnet. Bei PNG ist das richtig und schneller.
    # Bei JPEG war es beides nicht:
    #
    #   FALSCH, weil TurboJPEG verkleinert dekodiert (siehe
    #   original_lesen()). Der ZEICHENPFAD fragt sein Bild je Kasten an
    #   und bekommt fuer eine kleine Kachel ein 1/8 dekodiertes Bild.
    #   Die Vorbereitung rechnete dieselbe Kachel aus dem grossen -
    #   andere Bildpunkte. Die gespeicherte Miniatur war damit NICHT
    #   mehr bit-identisch zu einer frisch berechneten, und genau das
    #   verlangt der Modul-Kommentar oben. Aufgefallen ist es nicht,
    #   weil mein Test in Build 128 nur PNG-Quellen benutzt hat.
    #
    #   LANGSAMER, weil die Flaechenmittelung danach ueber das GROSSE
    #   Bild laufen musste. Gemessen an einem 900x1200-JPEG mit den drei
    #   HDMI-Kaesten: 520 ms gemeinsam gegen 438 ms einzeln, bei
    #   600x800 sogar 193 gegen 128 ms.
    #
    # Also: kann die Bibliothek fuer dieses Bild verkleinert dekodieren,
    # wird je Kasten einzeln gerechnet - das ist zugleich der Weg, den
    # der Zeichenpfad geht. Sonst bleibt es beim gemeinsamen Dekodieren.
    if _skaliert_dekodierbar(path):
        for i in offen:
            try:
                ergebnisse[i] = prewarm_thumb(path, *kaesten[i])
            except Exception:                            # noqa: BLE001
                ergebnisse[i] = "fehler"
        return ergebnisse

    # Dekodiert wird EINMAL, und zwar auf das GROESSTE offene Ziel.
    #
    # Warum das groesste: bei JPEG dekodiert TurboJPEG gleich
    # verkleinert (siehe original_lesen()). Naehme man hier das
    # kleinste, bekaeme der grosse Kasten ein zu kleines Bild und muesste
    # es hochskalieren - das Ergebnis waere schlechter UND anders als
    # bei einem Einzelaufruf. Das groesste Ziel ist fuer alle anderen
    # immer noch gross genug.
    max_b = max(kaesten[i][0] for i in offen)
    max_h_ = max(kaesten[i][1] for i in offen)
    gelesen = original_lesen(path, max_b, max_h_)
    if gelesen is None:
        for i in offen:
            ergebnisse[i] = "fehler"
        return ergebnisse
    # Build 143: die Bildpunkte liegen jetzt ohnehin da - siehe
    # _arbeitskopie_aus_pixeln(). Nur wenn der Nutzer es eingeschaltet
    # hat; der Schalter wird hier gelesen und nicht weiter oben, damit
    # er nichts kostet, solange es gar nichts zu schreiben gibt.
    try:
        from fe.settings import arbeitskopien_enabled as _ak_an
        if _ak_an():
            _arbeitskopie_aus_pixeln(path, gelesen[0], gelesen[1],
                                     gelesen[2])
    except Exception:                                    # noqa: BLE001
        pass
    for i in offen:
        bw, bh = kaesten[i]
        try:
            ergebnisse[i] = _prewarm_aus_gelesenem(path, bw, bh, gelesen)
        except Exception:                                # noqa: BLE001
            ergebnisse[i] = "fehler"
    return ergebnisse


def _prewarm_aus_gelesenem(path, max_w, max_h, gelesen):
    """Der Rechenteil von prewarm_thumb(), losgeloest vom Lesen -
    damit prewarm_thumb_mehrfach() dasselbe dekodierte Original
    mehrfach benutzen kann, ohne dass die Rechnung ein zweites Mal
    dasteht und auseinanderlaufen kann."""
    w, h, pix, (nw, nh) = gelesen

    # Alle Groessenentscheidungen nach den ECHTEN Massen der Datei -
    # nicht nach dem, was gerade im Speicher liegt. Sonst faellt ein
    # verkleinert dekodiertes Bild in den Hochskalier-Zweig oder landet
    # ein paar Bildpunkte neben der Groesse, die der Zeichenpfad
    # erwartet, und die Miniatur waere fuer ihn wertlos.
    if nw <= max_w and nh <= max_h:
        scale = max(1, min(max_w // w, max_h // h, 10))
        if scale == 1:
            # GEAENDERT (Build 92): hier stand "der Zeichenpfad gibt das
            # Original unveraendert zurueck und legt nichts ab, ein
            # Eintrag waere einer, den nie jemand abfragt". Der erste Satz
            # stimmte, der Schluss war falsch - siehe die ausfuehrliche
            # Begruendung in _get_scaled_impl(). Kurz: OHNE Eintrag meldet
            # thumb_cache_has() fuer immer "nicht da", das Vorbereiten
            # hakt dieses Cover nie ab, und der Zeichenpfad ueberspringt
            # es beim Scrollen immer wieder neu.
            #
            # GEAENDERT (Build 128): eine MARKE statt der Kopie - acht
            # Byte statt einer halben Megabyte. Siehe den
            # Kommentarblock bei ORIGINAL_PASST; dort steht auch die
            # Messung, nach der die Kopie nicht nur groesser, sondern
            # sogar langsamer war als das Original neu zu dekodieren.
            _thumb_cache_put_marke(path, max_w, max_h)
            return "fertig"
        sw, sh, out = _hochskalieren(pix, w, h, scale)
        _thumb_cache_put(path, max_w, max_h, sw, sh, bytes(out))
        return "fertig"

    tw, th = zielmass(nw, nh, max_w, max_h)
    data = _verkleinern(pix, w, h, tw, th)
    if data is None:
        return "fehler"
    _thumb_cache_put(path, max_w, max_h, tw, th, data)
    return "fertig"


def _hochskalieren_py(pix, w, h, scale):
    """Ganzzahliges Vergroessern (Pixel-Look, Nearest-Neighbor).
    Rueckgabe: (breite, hoehe, bytearray).

    HERAUSGELOEST (Build 73) aus _get_scaled_impl(), damit die
    Vorberechnung fuer den Festplatten-Cache (prewarm_thumb() unten)
    exakt dieselbe Rechnung benutzt. Das ist keine Kosmetik: der
    Modul-Kommentar oben verlangt, dass eine gespeicherte Miniatur
    BIT-IDENTISCH zu einer frisch berechneten ist - mit zwei getrennten
    Fassungen desselben Algorithmus waere genau das irgendwann still
    auseinandergelaufen."""
    sw, sh = w * scale, h * scale
    out = bytearray(sw * sh * 4)
    row_out = sw * 4
    # GEAENDERT (Nutzerwunsch: "das muss schneller laufen!!" -
    # dritte DRAGEND_PROFILE-Log-Datei zeigte diese Schleife als
    # groessten Einzelposten beim Aufreissen der Anzeige, z.B.
    # "fe/art.py:570(<genexpr>): 565ms (65792 Aufrufe)" bei
    # einem 773ms-join fuer ein einzelnes Cover. Zwei kleine,
    # aber MESSBAR wirksame Aenderungen (per Differenzmessung
    # bestaetigt, siehe /tmp/bench_upscale.py):
    # 1) Die Ursprungszeile wird jetzt EINMAL pro Durchlauf aus
    #    "pix" herausgeschnitten ("src_row") statt bei JEDEM der
    #    w Pixel erneut ueber den vollen, viel groesseren "pix"-
    #    Puffer plus Offset-Arithmetik zuzugreifen.
    # 2) Eine LISTENABSTRAKTION ("[... for x in range(w)]") statt
    #    des vorherigen GENERATORS ("... for x in range(w)" ohne
    #    Klammern) - b"".join() kann eine fertige Liste schneller
    #    durchlaufen als einen Generator, der bei jedem Element
    #    einen eigenen Interpreter-Frame-Wechsel braucht. Genau
    #    dasselbe Muster (Liste statt Generator) wird beim
    #    Verkleinern weiter unten schon seit dessen eigenem
    #    Performance-Fix verwendet - hier war es bisher nur
    #    nicht konsequent uebernommen worden.
    # EHRLICH DOKUMENTIERT: das ist eine Verbesserung des
    # Konstantfaktors (in Sandbox-Messungen ca. 10-15% schneller),
    # KEIN grundlegend anderer, asymptotisch schnellerer
    # Algorithmus - die Schleife bleibt weiterhin ein reiner
    # Python-Pixel-Durchlauf ohne numpy/C-Erweiterung (bewusst,
    # um keine zusaetzliche Abhaengigkeit auf der ohnehin schon
    # eng bemessenen MiSTer-SD-Karte/Offline-Installation
    # einzufuehren). In Kombination mit dem asynchronen
    # Festplatten-Cache-Schreiben (siehe _thumb_cache_put_async()
    # in fe/art.py) sollte die spuerbare Blockierzeit trotzdem
    # deutlich sinken, auch wenn ein Rest bleibt - ob und wie
    # viel, muss die naechste echte Hardware-Messung zeigen.
    for y in range(h):
        src_row = pix[y * w * 4:(y + 1) * w * 4]
        row = b"".join([src_row[x*4:x*4 + 4] * scale
                         for x in range(w)])
        base_off = y * scale * row_out
        for rep in range(scale):
            off = base_off + rep * row_out
            out[off:off + row_out] = row
    return sw, sh, out


ART = ArtCache()

# ENTFERNT (Build 87, Nutzerentscheidung: "grossen
# Systembildhintergrund komplett rausnehmen, war eh bloede"). Hier stand
# BgCache: der haelt je System einen fertig zusammengesetzten
# Vollbild-Puffer, den draw_page_items() beim Kategoriewechsel per
# Blockkopie einsetzte. Der Aufbau eines solchen Puffers (_compose())
# setzte den kompletten Bildschirminhalt zeilenweise in Python neu
# zusammen - bei 1920x1080 sind das 8,3 MB und hier gemessene 41-67 ms,
# auf der schwaecheren MiSTer-CPU entsprechend mehr. Dazu kamen bis zu
# vier gehaltene Vollbildpuffer, bei 1080p rund 33 MB Arbeitsspeicher.
# Beides faellt jetzt ersatzlos weg; der Hintergrund ist die einfarbige
# Flaeche mit Vignette, die fb.clear() ohnehin schon aufbaut und in
# fb._rowcache wiederverwendet.

_art_index_cache = {}   # (basis_ordner, syskey) -> {Name ohne "NNN "-Praefix: Dateiname}

def _ohne_fuehrende_nummer(base):
    """"007 Super Mario Kart (USA)" -> "Super Mario Kart (USA)".

    GEAENDERT (Build 107, Nutzer-Rueckmeldung: "warum ist nach einem
    Neustart das Hauptmenue so traege? Das Scrollen ist total langsam,
    wird erst nach ein paar Sekunden besser").

    Hier stand re.sub(r"^\\d+\\s+", "", base) - einmal JE COVER-DATEI, und
    _art_index() laeuft beim Start ueber jeden Cover-Ordner jedes
    Systems, in ART_BASE UND ART_HD. Bei einer grossen Sammlung sind
    das schnell sechsstellig viele Aufrufe, und weil das reines Python
    ist, haelt der Hintergrund-Thread dabei durchgehend die GIL - genau
    in den Sekunden, in denen das Hauptmenue zum ersten Mal bedient
    wird. Nachgemessen an 48 Systemen zu je 1500 Covern: der regulaere
    Ausdruck allein war 69 % des gesamten Index-Aufbaus.

    Diese Fassung braucht ihn nicht. Der entscheidende Teil ist die
    erste Zeile: die allermeisten Cover-Namen fangen gar nicht mit einer
    Ziffer an, und fuer die ist nach EINER Pruefung Schluss. Gemessen
    viermal schneller als der regulaere Ausdruck.

    GLEICHWERTIGKEIT IST HIER NICHT VERHANDELBAR, denn ein Unterschied
    faellt nicht auf, er zeigt nur irgendwann das falsche Cover.
    isdecimal() ist deshalb bewusst gewaehlt und nicht das
    naheliegendere isdigit(): \\d im regulaeren Ausdruck trifft genau die
    Dezimalziffern, isdigit() zusaetzlich Dinge wie die hochgestellte
    Zwei. Nachgewiesen ueber alle 65536 Zeichen der Basic Multilingual
    Plane in vier Stellungen - null Abweichungen, siehe
    tools/test_cover_index.py."""
    if not base[:1].isdecimal():
        return base
    i, n = 0, len(base)
    while i < n and base[i].isdecimal():
        i += 1
    j = i
    while j < n and base[j].isspace():
        j += 1
    return base[j:] if j > i else base


def vergleichsname(base):
    """Ein Name, unter dem sich dasselbe Spiel aus verschiedenen
    Sammlungen wiederfindet: alles in Klammern faellt weg, danach nur
    noch Buchstaben und Ziffern in Grossschreibung.

        "007 - The World is Not Enough (U) [!]"  ->  007THEWORLDISNOTENOUGH
        "007 - The World Is Not Enough (USA)"    ->  007THEWORLDISNOTENOUGH

    NEUES FEATURE (Build 117, Nutzer-Rueckmeldung: "bei N64 und Sega
    32X werden mir keine Boxarts mehr angezeigt"). Die Ursache war
    keine Aenderung am Code, sondern eine ausgetauschte USB-Platte:
    die ROMs darauf tragen die alte GoodTools-Schreibweise mit "(U)"
    und "[!]", die heruntergeladenen Cover die No-Intro-Schreibweise
    mit "(USA)". Zeichenweise verglichen passt davon nichts zusammen -
    auch nicht die Gross-/Kleinschreibung in "is"/"Is".

    Dasselbe gilt fuer die fremde Datenbank aus Build 115: sie ist
    durchgehend No-Intro benannt. Ohne diesen Abgleich trifft sie nur
    bei Sammlungen, die zufaellig dieselbe Schreibweise benutzen.

    WAS DAS KOSTET: die Regionskennung faellt weg, also koennen die
    US- und die japanische Fassung desselben Spiels auf denselben
    Namen fallen. Das ist der Preis und er ist bewusst bezahlt - er
    faellt nur an, wenn der EXAKTE Name nichts gefunden hat, und ein
    Cover der falschen Region ist besser als gar keins. Voellig
    verschiedene Spiele treffen sich dabei nicht: "Super Mario 64"
    und "Super Mario World" bleiben verschieden."""
    # BUILD 321: OHNE SCHLEIFE IN PYTHON. Hier stand eine Schleife ueber
    # jedes einzelne Zeichen (sie steht unten als
    # vergleichsname_zeichenweise() und ist der Massstab, gegen den
    # tools/test_vergleichsname.py diese Fassung Zeichen fuer Zeichen
    # prueft). Gerufen wird die Funktion beim Bau JEDES
    # Namensverzeichnisses fuer JEDE Datei - und die werden in den
    # ersten Sekunden nach dem Start gebaut, genau waehrend jemand das
    # Menue zum ersten Mal bedient (siehe Build 107 und Build 321).
    #
    # Dieselbe Regel, nur von C-Code ausgefuehrt:
    #   1. Klammerpaare von innen nach aussen herausnehmen - jede Art
    #      schliesst jede Art, genau wie der Zaehler "tief" es tat.
    #   2. Bleibt eine oeffnende Klammer ohne Gegenstueck, faellt alles
    #      ab ihr weg (der Zaehler kam dort nie mehr auf null).
    #   3. Nur Buchstaben und Ziffern, gross geschrieben. Bei reinem
    #      ASCII ueber eine Loeschtabelle, sonst ueber str.isalnum -
    #      dieselbe Pruefung, die die Schleife je Zeichen machte.
    s = base
    if "(" in s or "[" in s or "{" in s:
        while True:
            s = _VN_PAAR.sub("", s)
            if "(" not in s and "[" not in s and "{" not in s:
                break
            m = _VN_AUF.search(s)
            if _VN_ZU.search(s, m.start()) is None:
                s = s[:m.start()]
                break
    if s.isascii():
        return s.translate(_VN_ASCII_WEG).upper()
    return "".join(filter(str.isalnum, s)).upper()


# Zu vergleichsname() (Build 321): ein Klammerpaar OHNE weitere Klammer
# darin, die erste oeffnende, irgendeine schliessende, und die
# Loeschtabelle fuer alles in ASCII, was kein Buchstabe und keine Ziffer
# ist.
_VN_PAAR = re.compile(r"[(\[{][^(\[{)\]}]*[)\]}]")
_VN_AUF = re.compile(r"[(\[{]")
_VN_ZU = re.compile(r"[)\]}]")
_VN_ASCII_WEG = {_i: None for _i in range(128) if not chr(_i).isalnum()}


def vergleichsname_zeichenweise(base):
    """Die Fassung von vergleichsname() bis Build 320 - Zeichen fuer
    Zeichen in Python.

    BLEIBT STEHEN ALS MASSSTAB, nicht als Ausweichweg: der Test
    vergleicht die neue Fassung an Hunderttausenden Namen gegen diese,
    und der Bench (Abschnitt P) misst auf dem Geraet, was der Wechsel
    je Aufruf gebracht hat. Gerufen wird sie im Betrieb nirgends."""
    aus = []
    tief = 0
    for c in base:
        if c in "([{":
            tief += 1
            continue
        if c in ")]}":
            if tief:
                tief -= 1
            continue
        if tief:
            continue
        if c.isalnum():
            aus.append(c.upper())
    return "".join(aus)


# BUILD 319: DERSELBE NAME, BIS ZU ACHTMAL JE SCROLLSCHRITT.
#
# vergleichsname() laeuft Zeichen fuer Zeichen in Python, und was das
# auf dem Geraet kostet, steht weiter unten in diesem Modul schon
# gemessen: 1787 Aufrufe fuer eine SNES-Tabelle = 803 ms, also 0,45 ms
# JE AUFRUF. Beim EINLESEN ist das laengst faul gemacht (Build 141) -
# beim NACHSCHLAGEN nicht, und dort wird fuer ein und dasselbe Spiel
# mehrfach gefragt, sobald der exakte Name nichts findet:
#
#     _art_path_in()    das Cover im eigenen Ordner
#     docs_cover()      das Cover in der fremden Datenbank
#     docs_bildart()    Bildschirmfoto / Titelbild
#     get_meta()        Jahr, Genre, Entwickler
#     Beschreibung      je Sprache
#     Anleitung         fe/anleitung.py
#
# In der Galerie kommt das Cover dazu dreimal je Schritt dran (das
# grosse und zwei Kacheln der Leiste). Nachgezaehlt im Profil eines
# Galerieschritts: 6 Aufrufe je Schritt allein fuer die Cover, 16 %
# der Schrittzeit auf dem Entwicklungsrechner - im SCHLECHTESTEN Fall,
# naemlich wenn kein einziges Cover unter dem exakten Namen liegt. Wer
# seine ROMs wie die Datenbank benennt, trifft exakt und kommt hier
# gar nicht vorbei.
#
# GEMERKT WIRD NUR HIER, auf der Nachschlage-Seite, und das ist
# Absicht: der Index-Aufbau ruft die Funktion fuer zehntausende
# VERSCHIEDENE Namen genau je einmal - dort braechte ein Merker nichts
# ausser Speicher. Die Funktion ist rein (gleicher Name, gleiches
# Ergebnis, fuer immer), also gibt es nichts, was veralten koennte.
_VN_MERK = {}
_VN_MERK_MAX = 4096


def vergleichsname_gemerkt(base):
    """vergleichsname() mit Gedaechtnis - fuer das NACHSCHLAGEN eines
    Spiels, nicht fuer den Aufbau eines Index. Siehe den Block
    darueber."""
    v = _VN_MERK.get(base)
    if v is None:
        if len(_VN_MERK) >= _VN_MERK_MAX:
            _VN_MERK.clear()
        v = _VN_MERK[base] = vergleichsname(base)
    return v


class IndexUnterbrochen(Exception):
    """Ein Namensverzeichnis wurde mittendrin abgebrochen (Build 321).

    Geworfen von dem zwischendurch-Aufruf, den _art_index(),
    _docs_index() und index_warmlaufen() alle INDEX_HAPPEN Namen
    machen. Das halbe Verzeichnis wird dann NICHT gespeichert - beim
    naechsten Mal faengt es von vorn an. Ein halbes Verzeichnis im
    Zwischenspeicher waere schlimmer als gar keins: es wuerde Cover
    "nicht finden", die da sind, und zwar fuer den Rest der Sitzung."""


# Alle wieviel Namen ein Namensverzeichnis innehaelt (Build 321). Auf
# dem Geraet kostet ein Name im Aufbau grob 0,05 bis 0,2 ms - ein Happen
# ist damit wenige bis gut zwanzig Millisekunden lang. So lange wartet
# ein Tastendruck hoechstens, wenn er mitten in die Vorarbeit faellt;
# vorher war es das ganze Verzeichnis (Build 295: "ein Durchlauf kostet
# rund 167 ms", ein Tick drei davon).
INDEX_HAPPEN = 128


# Was ein Namensverzeichnis zwischendurch tut, wenn der Aufrufer NICHTS
# uebergeben hat (Build 321) - von frontend.py gesetzt auf
# InputManager.abholen. Das ist der Zeichenweg, der ein Verzeichnis
# sofort braucht (erstes Betreten einer gemischten Kategorie: laut
# index_warmlaufen() bis zu zehn Verzeichnisse, rund 1,7 s). Abbrechen
# darf er nicht - aber das Pad abholen, damit der Kernel in dieser Zeit
# nichts wegwirft. NUR auf dem Hauptfaden: abholen() fasst den Puffer
# von read_action() an (siehe dort).
INDEX_ABHOLER = [None]


def _zwischendurch_oder_abholen(zwischendurch):
    if zwischendurch is not None:
        return zwischendurch
    abholer = INDEX_ABHOLER[0]
    if abholer is None:
        return None
    if threading.current_thread() is not threading.main_thread():
        return None
    return abholer


def _happenweise(namen, zwischendurch):
    """namen durchgehen und alle INDEX_HAPPEN Stueck zwischendurch()
    rufen. Ohne zwischendurch genau die Liste selbst - der Zeichenweg,
    der ein Verzeichnis SOFORT braucht, zahlt nichts dafuer."""
    if zwischendurch is None:
        return namen
    return _happen_gen(namen, zwischendurch)


def _happen_gen(namen, zwischendurch):
    for i, n in enumerate(namen):
        if i and not i % INDEX_HAPPEN:
            zwischendurch()
        yield n


# BUILD 342: auch das LESEN des Ordners in Happen. Bench 24 (Build 341,
# Abschnitt P) zeigte den laengsten Happen ausgerechnet bei kleinen
# Verzeichnissen: Genesis 450,8 ms bei 2229 Eintraegen, MegaCD 337,8 ms
# bei 491. Das ist nicht das Eintragen - das war schon in Happen -,
# sondern das eine os.listdir() davor, das einen ganzen Ordner der
# fremden Datenbank am Stueck von der Karte liest (dort liegen Tausende
# Bilder, von denen nur ein Teil Cover sind). os.scandir() liest
# dieselben Eintraege portionsweise; dazwischen kommt jetzt alle
# LESE_HAPPEN Eintraege der zwischendurch-Aufruf.
LESE_HAPPEN = 256


def _ordner_namen(ordner, zwischendurch=None):
    """Die Namen in `ordner`, wie os.listdir() - mit zwischendurch()
    alle LESE_HAPPEN Eintraege. Ohne zwischendurch genau os.listdir().
    Fehler (OSError) gehen an den Aufrufer wie bei os.listdir(); bricht
    zwischendurch() ab (IndexUnterbrochen), schliesst der with-Block
    das halb gelesene Verzeichnis."""
    if zwischendurch is None:
        return os.listdir(ordner)
    namen = []
    with os.scandir(ordner) as eintraege:
        for i, e in enumerate(eintraege):
            if i and not i % LESE_HAPPEN:
                zwischendurch()
            namen.append(e.name)
    return namen


def _index_ergaenzen(idx, namen, wert_fn, zwischendurch=None):
    """Die zwei Ausweich-Schreibweisen als LUECKENFUELLER nachtragen:
    erst ohne fuehrende Nummer, dann der Vergleichsname.

    Die Reihenfolge ist nicht beliebig. Der exakte Name muss immer
    gewinnen, danach die Nummern-Variante, erst zuletzt der unscharfe
    Vergleich - sonst schlaegt eine zufaellige Dateisystem-Reihenfolge
    durch und mal trifft das eine, mal das andere Cover. Aus demselben
    Grund werden die Namen vorher sortiert: bei zwei Dateien, die
    denselben Vergleichsnamen ergeben, soll immer dieselbe gewinnen."""
    sortiert = sorted(namen)
    for fn in _happenweise(sortiert, zwischendurch):
        base = fn.rsplit(".", 1)[0]
        ohne = _ohne_fuehrende_nummer(base)
        if ohne != base and ohne not in idx:
            idx[ohne] = wert_fn(fn)
    for fn in _happenweise(sortiert, zwischendurch):
        base = fn.rsplit(".", 1)[0]
        knapp = vergleichsname(base)
        if knapp and knapp not in idx:
            idx[knapp] = wert_fn(fn)


def _art_index(base_dir, syskey, zwischendurch=None):
    """Index fuer <base_dir>/<syskey>: Dateiname OHNE ".art" (exakt
    UND ohne fuehrende "NNN "-Nummer) -> tatsaechlicher Dateiname.
    Ermoeglicht sowohl den direkten Treffer als auch Cover aus
    nummerierten (kuratierten) Sets wie "007 Super Mario Kart (USA)
    .art", obwohl das Spiel intern nur "Super Mario Kart (USA)" heisst.
    Pro (Ordner, System) gecacht - wird nur beim ERSTEN Cache-
    Fehltreffer fuer ein System ueberhaupt aufgebaut (siehe
    art_path()), nicht bei jedem Cover-Aufruf.

    PERFORMANCE (Phase 2, Nutzerwunsch "Dateisystemzugriffe
    minimieren"): deckt jetzt AUCH den exakten Namen mit ab (frueher
    nur die "Nummer entfernt"-Variante) - _art_path_in() kommt dadurch
    komplett ohne eigenen os.path.exists()-Aufruf aus, der vorher bei
    JEDEM einzelnen Cover-Aufruf noetig war. Kostet hier nichts
    zusaetzlich (derselbe os.listdir()-Durchlauf wie bisher, nur
    zusaetzlich ausgewertet), spart aber einen Festplattenzugriff pro
    Cover-Anzeige im Aufrufer.

    ZWEI Durchlaeufe bewusst getrennt (nicht in einer Schleife
    gemischt): exakte Namen MUESSEN unabhaengig von der - nicht
    garantiert alphabetischen - Reihenfolge von os.listdir() immer
    Vorrang vor der "Nummer entfernt"-Variante haben (wie es der
    vorherige os.path.exists()-Aufruf VOR dem Index-Zugriff sichergestellt
    hat). Erst wenn alle exakten Namen eingetragen sind, fuellt der
    zweite Durchlauf nur noch LUECKEN mit den nummerierten Varianten -
    sonst koennte je nach Dateisystem-Reihenfolge zufaellig das falsche
    Cover treffen."""
    # BUGFIX (Nutzer-Rueckmeldung: "wenn er mit Miniaturen erstellen
    # fertig ist, springt das Frontend ins OSD"): ohne Systemkey ist
    # os.path.join(base_dir, None) ein TypeError - und der ist KEIN
    # OSError, wurde vom except unten also nicht gefangen. Er flog bis
    # aus run() heraus, wo der Aufraeum-Block den Bildschirm leert und
    # F12 injiziert. Fuer den Nutzer sah das nicht nach einem Absturz
    # aus, sondern nach "das Frontend springt ins OSD".
    #
    # Ohne Systemkey gibt es schlicht keinen Cover-Ordner - das ist ein
    # normaler Fall (Sonderkategorien wie System oder Zufalls-Zock haben
    # bewusst syskey=None, siehe build_categories()), kein Fehler.
    if not syskey:
        return {}
    key = (base_dir, syskey)
    idx = _art_index_cache.get(key)
    if idx is None:
        zwischendurch = _zwischendurch_oder_abholen(zwischendurch)
        idx = {}
        try:
            # GEAENDERT (Build 119): auch PNG und JPG zaehlen als Cover.
            # Der Download legt sie seither im Original ab, statt sie in
            # unser .art-Format umzuwandeln - ohne diese Zeile laege das
            # Cover auf der Karte und wuerde nie gefunden.
            #
            # Reihenfolge: unser eigenes Format zuerst. Liegt zu einem
            # Spiel beides, gewinnt die bereits fertig verkleinerte
            # .art-Datei - sie ist billiger zu zeichnen.
            # KORRIGIERT (Build 129): die Reihenfolge unter den fremden
            # Formaten war bisher die von os.listdir(), also dem Zufall
            # ueberlassen. Liegen zu einem Spiel BEIDE Formate - und
            # genau das passiert seit der JPEG-Arbeitskopie staendig -,
            # entschied das Dateisystem, welches gewinnt. Auf zwei
            # Karten mit demselben Inhalt konnte dasselbe Frontend
            # unterschiedlich schnell sein, ohne dass irgendetwas
            # darauf hingedeutet haette.
            #
            # Feste Reihenfolge: .art, dann JPEG, dann PNG.
            #
            # JPEG vor PNG, weil TurboJPEG verkleinert dekodieren kann
            # und libpng nicht - bei den kleinen Kacheln ist das ein
            # Vielfaches (siehe _skaliert_dekodierbar()). Wer das fuer
            # ein bestimmtes Cover nicht will, loescht die .jpg daneben;
            # das PNG bleibt ja liegen.
            alle = _ordner_namen(os.path.join(base_dir, syskey),
                                 zwischendurch)
            names = [fn for fn in alle if fn.endswith(".art")]
            _jpeg = sorted(fn for fn in alle
                           if fn.rsplit(".", 1)[-1].lower() in ("jpg", "jpeg"))
            _png = sorted(fn for fn in alle
                          if fn.rsplit(".", 1)[-1].lower() == "png")
            fremde = _jpeg + _png
            if zwischendurch is not None:
                zwischendurch()
            for fn in _happenweise(names, zwischendurch):
                idx[fn[:-4]] = fn
            for fn in _happenweise(fremde, zwischendurch):
                idx.setdefault(fn.rsplit(".", 1)[0], fn)
            _index_ergaenzen(idx, names + fremde, lambda fn: fn,
                             zwischendurch)
        except OSError:
            pass
        # BUILD 298: der Ordner wird vermerkt, AUCH wenn das listdir
        # fehlgeschlagen ist. Siehe _ordner_merken() - ein Ordner, den
        # es noch nicht gibt, ist der interessanteste Fall.
        _ordner_merken(os.path.join(base_dir, syskey))
        _art_index_cache[key] = idx
    return idx

# ---------------------------------------------------------------------------
# BUILD 298: DAS COVER DES ORIGINALSPIELS ERBEN
# ---------------------------------------------------------------------------
#
# BEFUND DES NUTZERS: "mir fehlen immer noch einige boxarts zu vielen
# spielen, kann man da noch was aendern?"
#
# Fuer einen Teil seiner Sammlung kann man, und zwar ohne irgendetwas
# herunterzuladen. Seine SMW-Hacks liegen laut der Einrichtungs-
# anleitung unter /media/fat/games/SNES/SMW_HACKS/ und bilden ein
# eigenes System. Die fremde Datenbank unter /media/fat/docs kennt
# dieses System nicht - und selbst wenn sie es kennte, stehen dort
# keine Cover fuer "Brutal Mario" oder "Kaizo Mario World". Fuer JEDEN
# dieser Hacks gibt es also einen Platzhalter, und genau an diesen
# Eintraegen hakt das Scrollen.
#
# WAS NICHT GEMACHT WIRD, UND WARUM: der naechstliegende Gedanke ist,
# den Originalnamen aus dem Hack-Namen zu RATEN - Klammern abschneiden,
# Untertitel weglassen, "(Hack)" entfernen. Den unscharfen Vergleich
# dafuer gibt es sogar schon (vergleichsname(), Build 117), und er
# wuerde bei "Super Mario World (Hack)" auch treffen. Bei "Brutal
# Mario" trifft er nichts, und bei "Zelda - Parallel Worlds" wuerde er
# mit einer weiteren Abschneide-Regel das falsche Zelda finden. Eine
# Regel, die in den haeufigen Faellen nichts bringt und in den seltenen
# ein falsches Bild anhaengt, ist keine gute Regel.
#
# WAS GEMACHT WIRD: ein System darf ein BASIS-SPIEL benennen. Findet
# ein Eintrag dieses Systems auf keinem der bisherigen vier Wege ein
# Cover, bekommt er das des Basis-Spiels. Das ist keine Rateregel
# sondern eine Angabe, sie gilt genau fuer die Systeme, die sie
# eintragen, und sie kann kein fremdes Bild an ein normales SNES-Spiel
# haengen.
#
# NEBENWIRKUNG, UND ES IST DIE ERFREULICHE: alle Hacks zeigen damit
# DENSELBEN Pfad. Der Schluessel des Miniaturen-Zwischenspeichers ist
# der Pfad plus die Kastengroesse (siehe _thumb_cache_key()), also
# wird fuer den ganzen Ordner genau eine Miniatur gerechnet und
# geschrieben statt keiner - und das Durchscrollen des Hack-Ordners
# wird nicht teurer, sondern billiger als heute: statt dreier
# fehlschlagender Dateizugriffe je Eintrag ein Treffer im RAM.
COVER_BASIS = {
    # Mehrere Kandidaten, weil die Schreibweise der Datenbank nicht
    # feststeht: No-Intro schreibt den Artikel hinten ("Legend of
    # Zelda, The - ..."), viele Sammlungen vorne. Der erste Treffer
    # gewinnt, und vergleichsname() faengt den Rest (Region, Klammern).
    "SMW_HACKS": ("Super Mario World",),
    "SNES_ALTTP_TRACKER": ("Legend of Zelda, The - A Link to the Past",
                           "The Legend of Zelda - A Link to the Past"),
}

# Eigene Zuordnungen des Nutzers, eine je Zeile:
#
#     SYSKEY = Spielname
#     SYSKEY = Erster Kandidat | Zweiter Kandidat
#
# "#" beginnt einen Kommentar. WIRD NIE ANGELEGT, nur gelesen - wer die
# Datei nicht hat, merkt von der ganzen Sache nichts (ein
# fehlschlagendes open() beim ersten Bedarf, danach gemerkt).
COVER_BASIS_DATEI = "/media/fat/frontend/cover_basis.txt"
_cover_basis_eigen = None


def _cover_basis_eigene():
    """Die Tabelle des Nutzers - einmal je Sitzung gelesen."""
    global _cover_basis_eigen
    if _cover_basis_eigen is not None:
        return _cover_basis_eigen
    tabelle = {}
    try:
        with open(COVER_BASIS_DATEI, encoding="utf-8",
                  errors="replace") as f:
            for zeile in f:
                zeile = zeile.split("#", 1)[0].strip()
                if not zeile or "=" not in zeile:
                    continue
                sk, rest = zeile.split("=", 1)
                namen = tuple(n.strip() for n in rest.split("|") if n.strip())
                if sk.strip() and namen:
                    tabelle[sk.strip()] = namen
    except OSError:
        pass
    except Exception as e:                               # noqa: BLE001
        # Eine kaputte Zeile darf den Zeichenweg nicht umbringen -
        # dann lieber keine eigenen Zuordnungen.
        LOG("cover_basis.txt nicht lesbar: %s" % e)
    _cover_basis_eigen = tabelle
    return tabelle


_basis_an = None


def cover_basis_an():
    """Darf geerbt werden? Schalter im Systemmenue, Vorgabe AN.

    Verzoegert geholt UND gemerkt, aus demselben Grund wie bei
    fremdquellen_enabled(): fe/settings.py importiert seinerseits aus
    dieser Datei, und eine Dateiabfrage je Eintrag waere genau die
    Sorte stiller Kosten, gegen die die Builds 104 bis 110 angegangen
    sind. Ein Schalterwechsel ruft docs_caches_leeren()."""
    global _basis_an
    if _basis_an is None:
        try:
            from fe.settings import cover_basis_an as _schalter
            _basis_an = bool(_schalter())
        except Exception:                                # noqa: BLE001
            _basis_an = True
    return _basis_an


def cover_basis_namen(syskey):
    """Die Kandidaten fuer das Basis-Spiel eines Systems, sonst ().

    Die Tabelle des Nutzers gewinnt - dieselbe Rangfolge wie ueberall
    sonst in dieser Datei (eigenes Artwork vor gamelist vor fremder
    Datenbank): was der Nutzer selbst eingetragen hat, wiegt schwerer
    als was wir mitliefern.

    DIE ABFRAGE DES SYSTEMS KOMMT VOR DER DES SCHALTERS, und das ist
    kein Zufall: fuer die weitaus meisten Systeme steht hier nichts,
    und dann soll auch nichts weiter passieren."""
    if not syskey:
        return ()
    namen = _cover_basis_eigene().get(syskey) or COVER_BASIS.get(syskey) or ()
    if namen and not cover_basis_an():
        return ()
    return namen


def cover_basis_alle(syskey):
    """Alle Namen, deren Cover ein Basis-Cover sein KANN - unabhaengig
    vom Schalter (Build 442: sie werden nie weggeraeumt)."""
    return (tuple(_cover_basis_eigene().get(syskey) or ())
            + tuple(COVER_BASIS.get(syskey) or ()))


def thumb_cache_ordner():
    """Der Miniaturen-Ordner des aktuellen Modus."""
    return THUMB_CACHE_DIR


# (base_dir, syskey) -> Pfad des Basis-Covers, oder _NICHTS.
#
# OHNE DIESEN ZWISCHENSPEICHER WAERE DIE SACHE EIN RUECKSCHRITT: die
# Suche endet mit einem os.path.exists(), und sie liefe fuer JEDEN
# Eintrag ohne eigenes Cover bei JEDEM Zeichnen. Gesucht wird aber
# immer dasselbe Spiel, also genuegt ein Eintrag je System.
_basis_cover_cache = {}


def _basis_cover(base_dir, syskey, rom_basename):
    """Das Cover des Basis-Spiels - oder None (Build 298).

    erben=False beim Rueckruf in _art_path_in() ist kein Detail,
    sondern die Abbruchbedingung: ohne ihn wuerde die Suche nach dem
    Basis-Spiel wieder beim Basis-Spiel landen und sich selbst
    aufrufen, bis der Stapel voll ist."""
    namen = cover_basis_namen(syskey)
    if not namen:
        return None
    schluessel = (base_dir, syskey)
    gemerkt = _basis_cover_cache.get(schluessel)
    if gemerkt is not None:
        pfad = None if gemerkt is _NICHTS else gemerkt
    else:
        pfad = None
        for name in namen:
            kandidat = _art_path_in(base_dir, syskey, name, erben=False)
            if kandidat and os.path.exists(kandidat):
                pfad = kandidat
                break
        _basis_cover_cache[schluessel] = pfad if pfad else _NICHTS
    if not pfad:
        return None
    # DAS BASIS-SPIEL SELBST bekommt sein Cover auf dem normalen Weg -
    # sonst stuende hier eine Schleife ohne Not, und bei einem
    # Namensgleichstand ein Pfad, der auf sich selbst zeigt.
    if rom_basename in namen:
        return None
    return pfad


def _art_path_in(base_dir, syskey, rom_basename, erben=True):
    """Cover-Pfad innerhalb eines bestimmten Basisordners (ART_BASE
    oder ART_HD) - erst der exakte Name, sonst wird eine fuehrende
    "NNN "-Nummer im tatsaechlichen Dateinamen ignoriert (siehe
    _art_index()). Liefert IMMER einen Pfad zurueck (auch wenn er
    nicht existiert) - der Aufrufer prueft ohnehin schon selbst auf
    Existenz, hier nur der BESSERE Pfad-Kandidat.

    erben=False schaltet das Basis-Spiel aus Build 298 ab und wird
    genau einmal gebraucht: von _basis_cover() selbst, siehe dort."""
    # Siehe _art_index(): ohne Systemkey (oder ohne Namen) gibt es
    # keinen Cover-Ordner. Frueher lief das in einen TypeError, der bis
    # aus run() herausflog - siehe dortigen Kommentar.
    if not syskey or not rom_basename:
        return None
    idx = _art_index(base_dir, syskey)
    fn = idx.get(rom_basename)
    if fn is None:
        # Build 117: zuletzt der unscharfe Vergleich - siehe
        # vergleichsname(). Erst hier, damit der exakte Name immer
        # gewinnt.
        fn = idx.get(vergleichsname_gemerkt(rom_basename))
    if fn:
        return os.path.join(base_dir, syskey, fn)
    # NEU (Build 115): erst wenn es bei UNS nichts gibt, wird in der
    # fremden Datenbank nachgesehen. Diese Reihenfolge ist der ganze
    # Sicherheitsgurt der Aenderung - eigenes Artwork behaelt immer
    # Vorrang, und wer die Datenbank gar nicht hat, merkt von alldem
    # nichts (ein os.listdir() je System, das leer zurueckkommt).
    #
    # Bewusst HIER und nicht an den acht Aufrufstellen: die bekommen
    # damit alle denselben Rueckfall, ohne dass eine davon vergessen
    # werden kann.
    # NEU (Build 191): die Bilder aus der gamelist.xml des Nutzers.
    # Dieselbe Rangfolge wie bei den Metadaten (siehe get_meta()):
    # eigenes Artwork gewinnt, dann die gamelist, dann die fremde
    # Datenbank. Und aus demselben Grund: was der Nutzer selbst
    # gepflegt hat, wiegt schwerer als das, was auf der Karte lag.
    #
    # Der eigentliche Gewinn steckt aber woanders: Skraper ordnet ueber
    # die PRUEFSUMME der ROM-Datei zu, nicht ueber den Namen. Damit
    # entfaellt fuer ein gepflegtes Verzeichnis genau das Problem, an
    # dem der unscharfe Vergleich aus Build 117 arbeitet.
    bild = gamelist_cover(syskey, rom_basename)
    if bild:
        return bild
    if fremdquellen_enabled():
        fremd = docs_cover(syskey, rom_basename)
        if fremd:
            return fremd
    # BUILD 298: ZULETZT das Basis-Spiel - nach allen vier echten
    # Quellen. Die Reihenfolge ist der Sicherheitsgurt: ein Hack, der
    # ein eigenes Cover hat, behaelt es.
    if erben:
        basis = _basis_cover(base_dir, syskey, rom_basename)
        if basis:
            return basis
    return os.path.join(base_dir, syskey, rom_basename + ".art")

def art_path(syskey, rom_basename):
    return _art_path_in(ART_BASE, syskey, rom_basename)


def cover_bekannt(base_dir, syskey, rom_basename):
    """Gibt es in base_dir ein Cover zu diesem Spiel - OHNE die Platte zu
    fragen (Build 334, fuer den Attract-Modus: "nur spiele anzeigen die
    auch ein cover haben").

    _art_path_in() liefert immer einen Pfad; findet es nichts, ist es
    der Rueckfall <base_dir>/<syskey>/<Name>.art. Jeder ANDERE Pfad ist
    ein Treffer (Index, gamelist, fremde Datenbank, Basis-Spiel). Ist es
    der Rueckfall, entscheidet der Index, ob es die Datei wirklich gibt
    - der wurde einmal je System per os.listdir() gebaut. Damit kostet
    ein ganzer Durchgang ueber 30.000 Spiele keinen einzigen stat()."""
    if not syskey or not rom_basename:
        return False
    pfad = _art_path_in(base_dir, syskey, rom_basename)
    if not pfad:
        return False
    if pfad != os.path.join(base_dir, syskey, rom_basename + ".art"):
        return True
    return rom_basename in _art_index(base_dir, syskey)


def sicher_ohne_cover(pfad):
    """Steht zu diesem Pfad (aus _art_path_in()/cover_quelle()) schon ohne
    Kartenzugriff fest, dass es die Datei nicht gibt (Build 444)? Dann ist
    er der Rueckfall <Basis>/<System>/<Name>.art, und der Index kennt den
    Namen nicht. False heisst nur "weiss ich nicht"."""
    if not pfad:
        return True
    if not pfad.endswith(".art"):
        return False
    ordner, datei = os.path.split(pfad)
    basis, syskey = os.path.split(ordner)
    if basis not in (ART_BASE, ART_HD):
        return False
    return datei[:-4] not in _art_index(basis, syskey)


def cover_datei(syskey, rom_basename, basen=None):
    """Der tatsaechlich VORHANDENE Cover-Pfad zu einem Spiel - oder
    None, wenn es keinen gibt. HD zuerst, dann der Standardordner.

    WARUM ES DIESE FUNKTION GIBT (Build 260, Nutzer-Rueckmeldung: "das
    cover wird nicht angezeigt, egal welche rom ich starte" - und die
    Vermutung, die sich als richtig herausstellte: "oder liegt es daran,
    dass wir die Covers alle von .art weg in c-modul als png und jpg
    geaendert haben?"). Der Stream-Server hatte seine EIGENE Cover-Suche
    nachgebaut, und die kannte nur ".art". Seit das Frontend auch JPEG
    und PNG liest (und die gamelist.xml und die fremde Datenbank),
    suchte der Server nach einer Datei, die es bei vielen gar nicht mehr
    gibt, und lieferte "no art" - im Overlay also weder das grosse Cover
    noch das neue Cover an der Erfolgswand.

    Eine zweite, nachgebaute Suche GEHT IRGENDWANN IMMER AUSEINANDER.
    Deshalb hier eine gemeinsame Stelle statt einer dritten Fassung:
    _art_path_in() traegt die ganze Rangfolge (exakter Name, dann der
    unscharfe Vergleich, dann gamelist, dann die fremde Datenbank), und
    die bekommt der Server nun mit, ohne davon etwas wissen zu muessen.

    "basen" gibt es, weil der Stream-Server seine Ordner als Parameter
    bekommt (die Tests arbeiten in temporaeren Verzeichnissen) - ohne
    Angabe gelten ART_HD und ART_BASE."""
    for base in (basen if basen is not None else (ART_HD, ART_BASE)):
        if not base:
            continue
        pfad = _art_path_in(base, syskey, rom_basename)
        if pfad and os.path.exists(pfad):
            return pfad
    return None


# ---------------------------------------------------------------------------
# FREMDE ARTWORK-/METADATENQUELLE unter DOCS_BASE (Build 115)
# ---------------------------------------------------------------------------

_docs_ordner_cache = None     # normalisierter Name -> echter Ordnername
_docs_index_cache = {}        # syskey -> {ROM-Name: voller Bildpfad}
_docs_info_cache = {}         # syskey -> {ROM-Name: {year, genre, ...}}
_docs_info_knapp = {}         # syskey -> {vergleichsname: {...}}, faul
_docs_syn_cache = {}          # (syskey, sprache) -> {ROM-Name: Text}
_docs_syn_knapp = {}          # (syskey, sprache) -> {vergleichsname: Text}
_docs_syn_order = []          # aelteste zuerst, siehe DOCS_SYNOPSIS_MAX
_docs_syn_laeuft = set()      # gerade im Hintergrund eingelesen
_docs_syn_sperre = threading.Lock()
_fremd_an = None
_scharf_an = None   # Build 175, siehe scharf_verkleinern_an()              # Schalterzustand, einmal je Sitzung


def fremdquellen_enabled():
    """Darf die fremde Datenbank gelesen werden?

    Der Schalter selbst wohnt in fe/settings.py - das Modul importiert
    aber seinerseits aus fe/art.py, ein Import oben im Kopf waere also
    ein Ringschluss. Deshalb hier verzoegert geholt UND gemerkt: der
    Wert wird bei jeder Cover-Suche gebraucht, und eine Dateiabfrage
    je Eintrag waere genau die Sorte stiller Kosten, gegen die die
    Builds 104 bis 110 angegangen sind. Ein Schalterwechsel ruft
    docs_caches_leeren() und setzt ihn damit zurueck."""
    global _fremd_an
    if _fremd_an is None:
        try:
            from fe.settings import fremdquellen_enabled as _schalter
            _fremd_an = bool(_schalter())
        except Exception:
            _fremd_an = True
    return _fremd_an


def _schlank(name):
    """Nur Buchstaben und Ziffern, gross. "Mega Drive", "MegaDrive"
    und "mega-drive" werden damit derselbe Name.

    Dieselbe Vergleichsform wie bei den Kategorie-Abzeichen in Build
    112 - dort hat sie sich bewaehrt, weil Ordnernamen auf fremden
    Karten eben nicht genau so geschrieben sind wie bei uns."""
    return "".join(c for c in name.upper() if c.isalnum())


def fremd_wurzeln():
    """Alle Orte, an denen fremdes Artwork liegen kann - in der
    Reihenfolge, in der gesucht wird.

    ERWEITERT (Build 120, Nutzerwunsch "Unterstuetzung fuer
    MiSTer-Artpacks"). Bis dahin war nur die Handbuch-/Artwork-
    Datenbank unter /media/fat/docs gemeint (Build 115). Artpacks
    landen aber je nach Paket woanders - mal in einem eigenen
    Artwork-Ordner, mal neben den ROMs.

    DOCS_BASE steht bewusst zuerst und wird bei jedem Aufruf frisch
    gelesen: die Tests setzen es um, und eine eingefrorene Kopie waere
    genau die Falle, die in diesem Projekt schon mehrfach zugeschnappt
    ist (siehe GAMES_BASES in fe/paths.py).

    Die Spiele-Wurzeln kommen zuletzt: dort liegen die ROMs, und
    manche Pakete legen ihre Bilder direkt daneben."""
    wurzeln = [DOCS_BASE]
    wurzeln.extend(FREMD_ZUSATZ_WURZELN)
    try:
        import fe.paths
        wurzeln.extend(fe.paths.GAMES_BASES)
    except Exception:                                    # noqa: BLE001
        pass
    # Reihenfolge erhalten, Doppelte raus.
    gesehen = set()
    ergebnis = []
    for w in wurzeln:
        if w and w not in gesehen:
            gesehen.add(w)
            ergebnis.append(w)
    return ergebnis


def _docs_ordner():
    """Was unter den Fremdquellen tatsaechlich liegt: normalisierter
    Systemname -> Liste der echten Ordnerpfade, in Suchreihenfolge.
    Einmal je Sitzung gelesen.

    Bewusst dynamisch statt als feste Tabelle: welche Systeme dort
    liegen, entscheidet der Nutzer mit dem, was er installiert hat -
    eine einprogrammierte Liste waere schon beim naechsten
    Datenbank-Update falsch."""
    global _docs_ordner_cache
    if _docs_ordner_cache is None:
        gefunden = {}
        for wurzel in fremd_wurzeln():
            try:
                namen = os.listdir(wurzel)
            except OSError:
                continue
            for name in namen:
                voll = os.path.join(wurzel, name)
                if os.path.isdir(voll):
                    gefunden.setdefault(_schlank(name), []).append(voll)
        _docs_ordner_cache = gefunden
    return _docs_ordner_cache


def _docs_ordner_alle(syskey):
    """Alle passenden Fremdordner zu einem Systemschluessel, in
    Suchreihenfolge. Ein System kann in mehreren Paketen vorkommen -
    dann ergaenzen sie sich, statt dass eines gewinnt."""
    if not syskey:
        return []
    ordner = _docs_ordner()
    if not ordner:
        return []
    kandidaten = [syskey]
    try:
        from fe.systems import GAME_SYSTEMS, OPTIONAL_GAME_SYSTEMS
        alle = list(GAME_SYSTEMS) + list(OPTIONAL_GAME_SYSTEMS)
    except Exception:
        alle = []
    for eintrag in alle:
        if eintrag[1] != syskey:
            continue
        for rom_ordner in eintrag[2]:
            # "SNES/SMW_HACKS" -> "SNES": Unterordner einer Sammlung
            # haben in der Datenbank keinen eigenen Eintrag, ihre
            # Spiele aber sehr wohl.
            kandidaten.append(rom_ordner.split("/")[0])
    treffer = []
    gesehen = set()
    for k in kandidaten:
        for pfad in ordner.get(_schlank(k), ()):
            if pfad not in gesehen:
                gesehen.add(pfad)
                treffer.append(pfad)
    return treffer


# ======================================================================
# BUILD 347: BEKANNT LEERE BILDORDNER (Bench 26, Abschnitt P)
# ======================================================================
#
# DER BEFUND: Bench 26 hat den laengsten Happen der Vorarbeit
# aufgeschluesselt - Genesis 433,6 ms, davon EIN os.stat auf
# /media/usb0/games/MegaDrive/Artwork mit 402,3 ms. Den Ordner gibt es
# nicht. Gefragt wird trotzdem, bei jedem Start, und zwar in einem
# ROM-Ordner mit Tausenden Eintraegen auf einer USB-Platte: um zu
# wissen, dass ein Name FEHLT, muss das Dateisystem das ganze
# Verzeichnis lesen. Dasselbe bei MegaCD: 230 ms, um im ROM-Ordner
# selbst nach Bildern zu suchen, die dort nicht liegen.
#
# DIE ABHILFE: was einmal fehlte (oder keine Bilder hatte), wird mit
# einem ZEUGEN gemerkt - dem Ordner, dessen Aenderungszeit sich
# aendern muss, wenn sich daran etwas aendert: bei einem fehlenden
# Ordner sein Elternordner (dort entsteht er), bei einem leeren er
# selbst. Beim naechsten Start kostet die Frage einen stat auf den
# Zeugen - und der liegt im kleinen Ordner darueber, den _docs_ordner()
# ohnehin schon angesehen hat.
#
# DIE GRENZE, UND WARUM ES DAS NACHPRUEFEN GIBT: Windows aendert auf
# FAT-Datentraegern die Aenderungszeit eines Ordners nicht, wenn man
# etwas hineinkopiert. Wer seine Artwork am PC auf den Stick kopiert,
# wuerde hier sonst nie bemerkt. Deshalb prueft ein Faden die
# uebersprungenen Ordner einmal je Sitzung nach, LEER_NACHPRUEFEN_NACH
# Sekunden spaeter, abseits von allem, was auf eine Taste wartet. Ist
# doch etwas da, faellt der Merker und artwork_geaendert() baut die
# Verzeichnisse neu - wie bei jeder anderen Aenderung an Artwork.
# "Neu einlesen" vergisst die Merker ebenfalls.
#
# NUR UNTER /media/: dort liegen SD, USB und Netzlaufwerke des MiSTer.
# Die Pruefstaende arbeiten in Temp-Ordnern und bleiben so unberuehrt,
# es sei denn, sie stellen LEER_NUR_UNTER ausdruecklich um.
LEER_MERKER_FILE = "/media/fat/frontend/art_leer.json"
LEER_NUR_UNTER = ("/media/",)
LEER_MAX = 2000
LEER_NACHPRUEFEN_NACH = 20.0
LEER_UEBERSPRUNGEN = [0]                 # fuer den Bench: je Sitzung
_leer = [None]                           # {ordner: [zeuge, mtime]}
_leer_geaendert = [False]
_leer_offen = []                         # in dieser Sitzung uebersprungen
_leer_widerlegt = [False]
_leer_faden = [None]
_leer_sperre = threading.Lock()


def _leer_merker():
    if _leer[0] is None:
        daten = {}
        try:
            with open(LEER_MERKER_FILE, encoding="utf-8") as f:
                roh = json.load(f)
            if isinstance(roh, dict):
                for k, v in roh.items():
                    if (isinstance(v, list) and len(v) == 2
                            and isinstance(v[0], str)):
                        daten[k] = v
        except (OSError, ValueError):
            pass
        _leer[0] = daten
    return _leer[0]


def _zeugen_mtime(zeuge, zeugen):
    if zeuge not in zeugen:
        zeugen[zeuge] = _ordner_mtime(zeuge)
    return zeugen[zeuge]


def _leer_bekannt(ordner, zeugen):
    """Ist `ordner` als fehlend/leer gemerkt, und gilt das noch?"""
    if not ordner.startswith(LEER_NUR_UNTER):
        return False
    with _leer_sperre:
        e = _leer_merker().get(ordner)
    if not e:
        return False
    mt = _zeugen_mtime(e[0], zeugen)
    return mt is not None and mt == e[1]


def _leer_vermerken(ordner, zeuge, zeugen):
    if not ordner.startswith(LEER_NUR_UNTER):
        return
    mt = _zeugen_mtime(zeuge, zeugen)
    if mt is None:
        return
    with _leer_sperre:
        merker = _leer_merker()
        if merker.get(ordner) == [zeuge, mt]:
            return
        if ordner not in merker and len(merker) >= LEER_MAX:
            return
        merker[ordner] = [zeuge, mt]
        _leer_geaendert[0] = True


def _leer_vergessen(ordner):
    with _leer_sperre:
        if _leer_merker().pop(ordner, None) is not None:
            _leer_geaendert[0] = True


def _leer_speichern():
    """Nur wenn sich etwas geaendert hat; ueber .tmp geschrieben."""
    with _leer_sperre:
        if not _leer_geaendert[0]:
            return
        daten = dict(_leer_merker())
        _leer_geaendert[0] = False
    try:
        os.makedirs(os.path.dirname(LEER_MERKER_FILE), exist_ok=True)
        tmp = LEER_MERKER_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(daten, f, sort_keys=True)
        os.replace(tmp, LEER_MERKER_FILE)
    except OSError:
        pass


def leere_bildordner_vergessen():
    """Alle Merker weg - nach "Neu einlesen"."""
    with _leer_sperre:
        if _leer_merker():
            _leer[0] = {}
            _leer_geaendert[0] = True
    _leer_speichern()


def _hat_bilder(ordner):
    try:
        return any(fn.rsplit(".", 1)[-1].lower() in ("jpg", "jpeg", "png")
                   for fn in os.listdir(ordner))
    except OSError:
        return False


def _leer_nachpruefen(warten=None):
    """Der Faden: einmal nachsehen, ob die uebersprungenen Ordner
    inzwischen Bilder haben. Haelt keine Sperre, waehrend er auf das
    Dateisystem wartet."""
    try:
        time.sleep(LEER_NACHPRUEFEN_NACH if warten is None else warten)
        with _leer_sperre:
            offen = list(_leer_offen)
            del _leer_offen[:]
        widerlegt = [o for o in offen if _hat_bilder(o)]
        for o in widerlegt:
            _leer_vergessen(o)
        if widerlegt:
            LOG("Bildordner: %d gemerkte leere Ordner haben jetzt Bilder"
                % len(widerlegt))
            _leer_speichern()
            _leer_widerlegt[0] = True
    except Exception:                                    # noqa: BLE001
        pass
    finally:
        _leer_faden[0] = None


def _leer_nachpruefen_starten():
    with _leer_sperre:
        if _leer_faden[0] is not None:
            return
        f = threading.Thread(target=_leer_nachpruefen,
                             name="Bildordner-Nachpruefung", daemon=True)
        _leer_faden[0] = f
    f.start()


def _docs_index(syskey, bildart="boxart", zwischendurch=None):
    """{ROM-Name ohne Endung: voller Bildpfad} fuer ein System.

    Aufgebaut nach demselben Muster wie _art_index(): ein os.listdir()
    je System, beim ersten Fehltreffer, danach gecacht. Zusaetzlich
    wird - wie dort - die Fassung ohne fuehrende "NNN "-Nummer als
    Luecke nachgetragen, damit kuratierte Sammlungen ihre Cover
    wiederfinden.

    BILDART (Build 294): "boxart", "snap" oder "titel". Je Art ein
    EIGENER Index unter einem eigenen Schluessel - und das ist keine
    Formalie: stuenden Cover und Bildschirmfotos in demselben Index,
    wuerde der erste Fund gewinnen, und welcher das ist, haengt an der
    Ordnerreihenfolge. Dann bekaeme man Bildschirmfotos an der Stelle
    von Verpackungen, genau das, was der Kommentar bei
    DOCS_UNTERORDNER seit Build 115 ausschliesst.

    Der Schluessel bleibt fuer "boxart" der nackte syskey - sonst
    waeren alle bestehenden Zwischenspeicher-Eintraege und die Tests,
    die sie zaehlen (tools/test_kategorie_warmlauf.py), auf einen
    Schlag ungueltig."""
    if not syskey:
        return {}
    unter = DOCS_UNTERORDNER_JE_ART.get(bildart)
    if unter is None:
        return {}
    schluessel = syskey if bildart == "boxart" else (syskey, bildart)
    idx = _docs_index_cache.get(schluessel)
    if idx is not None:
        return idx
    zwischendurch = _zwischendurch_oder_abholen(zwischendurch)
    idx = {}
    # ERWEITERT (Build 120): mehrere Wurzeln, mehrere Unterordner. Der
    # erste Fund gewinnt - deshalb ergaenzen weitere Pakete nur, was das
    # erste nicht hatte, statt es zu ueberschreiben.
    #
    # Der Aufwand bleibt derselbe wie vorher: ein os.listdir() je
    # tatsaechlich vorhandenem Ordner, beim ersten Fehltreffer, danach
    # gecacht. Ordner, die es nicht gibt, kosten einen fehlschlagenden
    # Systemaufruf.
    zeugen = {}
    uebersprungen = False
    for basis in _docs_ordner_alle(syskey):
        for unterordner in unter:
            ordner = os.path.join(basis, unterordner) if unterordner \
                else basis
            # Build 347: als fehlend/leer bekannt -> nicht fragen, aber
            # den Zeugen beobachten (entsteht der Ordner, aendert sich
            # dessen Aenderungszeit) und spaeter im Faden nachsehen.
            if _leer_bekannt(ordner, zeugen):
                with _leer_sperre:
                    _leer_offen.append(ordner)
                    _zeuge = _leer_merker().get(ordner, [ordner])[0]
                _ordner_merken(_zeuge)
                LEER_UEBERSPRUNGEN[0] += 1
                uebersprungen = True
                continue
            _ordner_merken(ordner)                       # Build 298
            try:
                namen = [fn for fn in _ordner_namen(ordner, zwischendurch)
                         if fn.rsplit(".", 1)[-1].lower()
                         in ("jpg", "jpeg", "png")]
            except OSError as e:
                # Nur ein echtes "gibt es nicht" wird gemerkt - ein
                # Lesefehler einer schlafenden Platte nicht.
                if getattr(e, "errno", None) in (errno.ENOENT,
                                                 errno.ENOTDIR):
                    _leer_vermerken(ordner, os.path.dirname(ordner),
                                    zeugen)
                continue
            if not namen:
                _leer_vermerken(ordner, ordner, zeugen)
                continue
            _leer_vergessen(ordner)
            if zwischendurch is not None:
                zwischendurch()
            for fn in _happenweise(namen, zwischendurch):
                idx.setdefault(fn.rsplit(".", 1)[0], os.path.join(ordner, fn))
            _index_ergaenzen(idx, namen,
                             lambda fn, _o=ordner: os.path.join(_o, fn),
                             zwischendurch)
    _docs_index_cache[schluessel] = idx
    _leer_speichern()
    if uebersprungen:
        _leer_nachpruefen_starten()
    return idx


INDEX_WARM_WURZELN = (ART_HD, ART_BASE)


def cover_index_bereit(syskey):
    """Stehen die Namensverzeichnisse, die das COVER dieses Systems
    braucht, schon im Zwischenspeicher? (Build 324)

    Dieselbe Gruppe, die ein Warmlauf-Tick baut (beide Cover-Ordner und
    das Cover der fremden Datenbank). Der Vorauslader fragt das, bevor
    er fuer einen Eintrag den Cover-Pfad bestimmt: sonst baut ihm
    cover_quelle() das fehlende Verzeichnis gleich mit - auf dem
    Hauptfaden und am Stueck (Bench 22, Abschnitt P: ARCADE 2,2 s). Das
    ist Arbeit fuer den VorarbeitFaden in frontend.py, nicht fuer den
    Leerlauf."""
    if not syskey:
        return True
    return (_docs_index_fertig(syskey, "boxart")
            and all((w, syskey) in _art_index_cache
                    for w in INDEX_WARM_WURZELN))


def index_warm_offen(syskeys):
    """Die Systeme aus syskeys, deren Namensverzeichnisse noch FEHLEN -
    in der uebergebenen Reihenfolge, ohne Doppelte.

    GEFRAGT WERDEN DIE VERZEICHNISSE SELBST, und ein eigener Merker
    "dieses System ist durch" waere genau der Fehler, den der erste
    Entwurf gemacht hat: er stand hier, er stand VOR der Abfrage der
    Verzeichnisse, und damit gewann er gegen die Wirklichkeit. Sobald
    die Verzeichnisse irgendwo geleert werden ("Zwischenspeicher
    leeren" im Menue tut das), behauptete er weiter, alles sei warm -
    und der Warmlauf haette nie wieder gearbeitet. Aufgefallen ist es
    in tools/diag_kategorie_betreten.py: dort war im Raster nach dem
    Ruhemoment alles kalt, obwohl in der Liste davor alles gewarmt
    worden war.

    Die Abfrage kostet drei Wortbuch-Zugriffe je System. Dagegen war
    kein Merker noetig; was teuer ist, ist das ABTASTEN der Eintraege,
    und das verhindert der Aufrufer (siehe _warmlauf_tick() in
    frontend.py)."""
    offen = []
    gesehen = set()
    for sk in syskeys:
        if not sk or sk in gesehen:
            continue
        gesehen.add(sk)
        # BUILD 294: fertig ist ein System erst, wenn ALLE DREI
        # Bildarten stehen. Ohne diese Erweiterung waere ein System
        # mit gebautem Cover-Index als "fertig" gezaehlt worden, und
        # die beiden neuen Indizes haette der Warmlauf nie angefasst -
        # womit sie im Zeichenweg gebaut worden waeren, also genau
        # dort, wo sie nicht hingehoeren (siehe index_warmlaufen()).
        if (all(_docs_index_fertig(sk, art) for art in DOCS_BILDARTEN)
                and all((w, sk) in _art_index_cache
                        for w in INDEX_WARM_WURZELN)):
            continue
        offen.append(sk)
    return offen


def index_warmlaufen(syskeys, hoechstens=1, zwischendurch=None):
    """Die Namensverzeichnisse fuer bis zu "hoechstens" Systeme JETZT
    aufbauen. Liefert die Zahl der tatsaechlich aufgebauten Systeme.

    WOFUER DAS DA IST, steht in tools/diag_kategorie_betreten.py und
    kommt von einer Meldung vom Geraet, die fuenf Kategorien nannte und
    keine sechste: "wenn ich in die kategorie weiterspielen gehe haengt
    er am anfang ganz schoen bis das frontend wahrscheinlich die covers
    dort geladen hat. RA-Erfolgsjaeger genauso. bei sammlung und 2026
    entdeckt sowie kurzweilige spiele genauso."

    Alle fuenf haben eine Eigenschaft, die kein Systemordner hat: ihre
    Eintraege kommen aus VERSCHIEDENEN Systemen. Und beide
    Namensverzeichnisse werden je System gebaut, beim ersten
    Fehltreffer. Gemessen im Raster: ein System = 1
    Verzeichnisdurchlauf, zwoelf Systeme = 10 - alle in dem einen
    Moment, in dem die Seite zum ersten Mal gezeichnet wird. Auf dem
    Geraet kostet ein Durchlauf ueber einen Cover-Ordner rund 167 ms
    (Abschnitt H). Das ist die Wartezeit, die gemeldet wurde, und sie
    steckt nicht im Zeichnen.

    WARUM "hoechstens 1" DIE VORGABE IST und kein Hintergrund-Thread,
    der einfach alles durchlaeuft: der Aufbau ist nur zum Teil Warten
    auf die Karte. Der andere Teil ist eine Python-Schleife ueber
    JEDEN Dateinamen, und die haelt durchgehend die GIL. Genau daran
    ist Build 107 schon einmal haengengeblieben - "warum ist nach einem
    Neustart das Hauptmenue so traege?" war ein Hintergrund-Thread, der
    waehrend der ersten Sekunden Bedienung Namen zerlegte. Ein System je
    Ruhemoment kostet dagegen nichts, was jemand sehen kann: es laeuft
    nur, wenn gerade keine Taste kommt, und zwischen zwei Systemen darf
    jederzeit wieder gezeichnet werden.

    EHRLICH DAZU: wer eine gemischte Kategorie SOFORT betritt, ohne auf
    ihr stehenzubleiben, wartet weiter - nur eben nicht mehr fuer alle
    Systeme, sondern fuer die, die bis dahin nicht fertig wurden. Wer
    einen Moment stehenbleibt (und das tut man, wenn man eine Kategorie
    aussucht), wartet gar nicht mehr.

    BUILD 295 - ZWEI DURCHGAENGE, UND WARUM DAS NOETIG WURDE.

    Build 294 hat hier alle drei Bildarten je System gebaut, in einem
    Stueck, mit dem Kommentar "'hoechstens 1' zaehlt Systeme, nicht
    Verzeichnisse". Das war richtig gezaehlt und trotzdem falsch, und
    der Nutzer hat es gemeldet: "wenn ich das frontend starte reagiert
    fuer ein paar sekunden die joypad eingabe manchmal nicht oder
    klemmt oder lagt ein wenig".

    ZWEI FEHLER IN EINEM:

    1. EIN TICK WURDE DREIMAL SO TEUER. Ein Verzeichnisdurchlauf
       kostet auf dem Geraet rund 167 ms; drei davon in einem Tick
       sind eine halbe Sekunde, in der eine Taste wartet. Der Tick
       laeuft zwar nur im Stillstand - aber ein BEGONNENER Tick laeuft
       durch.

    2. UND, DAS IST DER SCHLIMMERE: DIE REIHENFOLGE WAR FALSCH. Der
       ZEICHENWEG blockiert ausschliesslich auf dem COVER-Index (ueber
       docs_cover() in _art_path_in()). Bildschirmfoto und Titelbild
       braucht nur der kleine Vermerk "R2 1/3", und der darf
       ausdruecklich spaeter kommen (docs_bildarten(nur_fertig=True)
       liefert dafuer None statt zu warten).

       Vorher: Tick 1 = SNES-Cover, Tick 2 = Genesis-Cover, ...
       Nach 294: Tick 1 = SNES Cover+Foto+Titel, Tick 2 = Genesis ...

       Das Cover des ZWEITEN Systems war damit erst nach dreimal so
       viel Vorarbeit da. Ich habe also genau das Mittel, das den
       Ruckler verhindert, dreimal langsamer gemacht - waehrend die
       Arbeit, die es verhindern soll, unveraendert blieb.

    JETZT: erst die blockierende Gruppe fuer ALLE offenen Systeme
    (unsere eigenen Artindizes plus das Cover - genau das, was vor
    Build 294 ein Tick war), danach in eigenen Ticks die Extras. Ein
    Tick kostet damit wieder so viel wie vor 294, und das Cover jedes
    Systems ist so frueh da wie vor 294.

    GEZAEHLT WIRD JETZT ARBEIT, NICHT SYSTEME: 'hoechstens' meint ein
    Stueck Vorarbeit. Fuer die blockierende Gruppe ist das genau ein
    System (wie vorher), fuer die Extras genau ein Verzeichnis.

    BUILD 321 - EIN BEGONNENER TICK LAEUFT NICHT MEHR DURCH.

    Der Absatz darueber nennt die Grenze selbst: "Der Tick laeuft zwar
    nur im Stillstand - aber ein BEGONNENER Tick laeuft durch." Drei
    Verzeichnisse zu rund 167 ms sind eine halbe Sekunde. Faellt ein
    Tastendruck hinein, wartet er so lange - und waehrenddessen liest
    niemand das Pad, dessen Warteschlange im Kernel bei einem Pro
    Controller nach gut einer Sekunde Rauschen ueberlaeuft (dann wirft
    der Kernel ALLES Ungelesene weg, Druck und Loslassen eingeschlossen).
    Das ist die Meldung vom 14.11.: "die ersten 10 sekunden das joypad
    manchmal wie eingefroren ... eingaben uebersprungen".

    zwischendurch wird alle INDEX_HAPPEN Namen gerufen. Die Hauptschleife
    uebergibt dort eine Funktion, die das Pad abholt und bei einer
    echten Eingabe IndexUnterbrochen wirft - dann endet der Tick sofort,
    das halbe Verzeichnis wird verworfen und beim naechsten Ruhemoment
    neu begonnen. Gezaehlt wird es dann NICHT als gebaut.
    """
    offen = index_warm_offen(syskeys)
    if not offen:
        return 0
    gebaut = 0
    # DURCHGANG 1: was den Zeichenweg aufhaelt.
    for sk in offen:
        if gebaut >= hoechstens:
            return gebaut
        if (_docs_index_fertig(sk, "boxart")
                and all((w, sk) in _art_index_cache
                        for w in INDEX_WARM_WURZELN)):
            continue
        _t0 = time.monotonic()
        try:
            for wurzel in INDEX_WARM_WURZELN:
                _art_index(wurzel, sk, zwischendurch)
            _docs_index(sk, "boxart", zwischendurch)
        except IndexUnterbrochen:
            # Eine Taste kam - sofort zurueck, siehe Docstring.
            return gebaut
        except Exception:                                # noqa: BLE001
            # Ein Warmlauf darf NIE etwas kaputtmachen, was ohne ihn
            # funktioniert haette - er ist reine Vorarbeit.
            pass
        gebaut += 1
        # Build 321: mit Dauer. Ohne sie stand im Log nur, DASS gebaut
        # wurde - und genau die Frage "wie lange war das Pad dabei
        # taub?" liess sich daraus nicht beantworten.
        LOG("Warmlauf: %s Cover-Index gebaut (%.0f ms)"
            % (sk, (time.monotonic() - _t0) * 1000.0))
    # DURCHGANG 2: was nur der Vermerk braucht, einzeln.
    for art in DOCS_BILDARTEN:
        if art == "boxart":
            continue
        for sk in offen:
            if gebaut >= hoechstens:
                return gebaut
            if _docs_index_fertig(sk, art):
                continue
            _t0 = time.monotonic()
            try:
                _docs_index(sk, art, zwischendurch)
            except IndexUnterbrochen:
                return gebaut
            except Exception:                            # noqa: BLE001
                pass
            gebaut += 1
            LOG("Warmlauf: %s %s-Index gebaut (%.0f ms)"
                % (sk, art, (time.monotonic() - _t0) * 1000.0))
    return gebaut


def docs_cover(syskey, rom_basename):
    """Pfad zu einem fremden Cover, sonst None.

    Der unscharfe Vergleich (Build 117) ist hier besonders wichtig: die
    Datenbank ist durchgehend No-Intro benannt. Wer seine ROMs anders
    benannt hat, haette sonst 21.198 Cover auf der Karte, von denen
    keines gefunden wird."""
    if not syskey or not rom_basename:
        return None
    idx = _docs_index(syskey)
    return (idx.get(rom_basename)
            or idx.get(vergleichsname_gemerkt(rom_basename)))


def _docs_index_fertig(syskey, bildart="boxart"):
    """Steht der Index dieser Bildart schon im Zwischenspeicher?
    (Build 294)

    EINE STELLE FUER DIE SCHLUESSELRECHNUNG. Der Schluessel ist fuer
    "boxart" der nackte syskey und sonst das Paar (syskey, bildart) -
    das steht in _docs_index() und darf nicht ein zweites Mal
    ausgeschrieben werden, sonst suchen Warmlauf und Aufbau an
    verschiedenen Stellen und der Warmlauf laeuft fuer immer."""
    if not syskey:
        return True
    schluessel = syskey if bildart == "boxart" else (syskey, bildart)
    return schluessel in _docs_index_cache


def docs_bildart(syskey, rom_basename, bildart):
    """Pfad zu Bildschirmfoto oder Titelbild eines Spiels, sonst None.

    BUILD 294. Derselbe Weg wie docs_cover(), nur in den Ordnern der
    gewuenschten Bildart - inklusive des unscharfen Vergleichs, und
    zwar aus demselben Grund: die Datenbank ist No-Intro benannt, die
    ROMs des Nutzers sind es nicht zwangslaeufig.

    "boxart" fuehrt bewusst durch DIESELBE Funktion und liefert
    dasselbe wie docs_cover(). Eine zweite Fassung fuer den Normalfall
    waere ein Zwilling, der irgendwann auseinanderlaeuft."""
    if not syskey or not rom_basename or not bildart:
        return None
    idx = _docs_index(syskey, bildart)
    if not idx:
        return None
    return (idx.get(rom_basename)
            or idx.get(vergleichsname_gemerkt(rom_basename)))


def docs_bildarten(syskey, rom_basename, nur_fertig=False):
    """Welche Bildarten es fuer DIESES Spiel wirklich gibt - als Tupel
    in der Reihenfolge von DOCS_BILDARTEN (Build 294).

    nur_fertig=True liefert None, solange noch nicht alle Indizes im
    Zwischenspeicher stehen - "weiss ich noch nicht", nicht "gibt es
    nicht". DAS IST FUER DEN ZEICHENWEG GEBAUT: ein Aufbau kostet je
    Ordner ein os.listdir, und ein Durchlauf ueber einen Bilderordner
    liegt auf dem Geraet des Nutzers bei rund 167 ms (Abschnitt H des
    Benchs). Zwei davon auf einem Bild waeren beim Betreten jedes
    Systems ein Ruckler von einer Drittelsekunde - der Fehler aus
    Build 107 an neuer Stelle. Der Vermerk im Bild erscheint deshalb
    erst, wenn der Warmlauf (index_warmlaufen()) durch ist; das ist
    ein Ruhemoment, also praktisch sofort.

    Beim TASTENDRUCK wird dagegen mit nur_fertig=False gefragt und
    notfalls gewartet: wer R2 drueckt, hat ausdruecklich danach
    gefragt, und einmalig ein Drittel einer Sekunde ist dort
    vertretbar - anders als bei jedem Systemwechsel.

    DAS IST DIE FUNKTION, DIE DEN HINWEIS IM BILD ENTSCHEIDET: steht
    hier nur eine Art, gibt es nichts zum Durchwechseln, und dann
    erscheint auch kein Vermerk. Ein Hinweis auf eine Taste, die
    nichts tut, ist schlimmer als kein Hinweis - das stand schon beim
    Kommentar zur Tastenlegende ("eine Legende, die 'Oeffnen' sagt, wo
    gestartet wird, waere schlimmer als keine").

    "boxart" ist IMMER dabei, wenn ueberhaupt ein Cover existiert -
    und ob eines existiert, entscheidet nicht diese Funktion: ein
    Cover kann auch aus unserem eigenen art/-Ordner oder aus der
    gamelist kommen, wovon die fremde Datenbank nichts weiss. Dafuer
    ist der Aufrufer zustaendig, der das sowieso schon wissen muss
    (siehe cover_quelle() in frontend.py). Hier steht nur, was die
    DATENBANK hergibt.

    KOSTEN: je Art ein Blick in einen bereits gebauten Index, beim
    ersten Mal je Art ein os.listdir() je Ordner. Das laeuft NICHT im
    Zeichenweg je Bild, sondern nur fuer das MARKIERTE Spiel - siehe
    den Aufrufer."""
    if nur_fertig and not all(_docs_index_fertig(syskey, art)
                              for art in DOCS_BILDARTEN):
        return None
    da = []
    for art in DOCS_BILDARTEN:
        if docs_bildart(syskey, rom_basename, art):
            da.append(art)
    return tuple(da)


def _docs_infos(syskey):
    """gameinfo.tsv eines Systems als {ROM-Name: {...}}.

    Spalten laut Kopfzeile der Datei:
        #key  name  year  genre  developer  players

    Das ist dieselbe Schluesselung wie in unserem eigenen
    meta/<system>.json (ROM-Basisname), nur mit einem Feld mehr - den
    Entwickler kannte unsere libretro-Quelle nicht. Und es steht
    bereits auf der Karte: wer seinen MiSTer nicht am Netz hat,
    bekommt damit ueberhaupt zum ersten Mal Spieledaten."""
    if not syskey:
        return {}
    daten = _docs_info_cache.get(syskey)
    if daten is not None:
        return daten
    daten = {}
    # Build 120: dieselbe Tabelle kann in mehreren Paketen liegen. Die
    # erste gefundene gewinnt - danach wird nicht weitergesucht, weil
    # zwei Tabellen desselben Systems sich sonst gegenseitig
    # ueberschreiben wuerden, je nach Reihenfolge mal so, mal so.
    for pfad in _docs_info_pfade(syskey):
        try:
            with open(pfad, "r", encoding="utf-8", errors="replace") as fh:
                for zeile in fh:
                    if not zeile or zeile.startswith("#"):
                        continue
                    teile = zeile.rstrip("\r\n").split("\t")
                    if len(teile) < 2 or not teile[0]:
                        continue
                    eintrag = {}
                    for spalte, feld in ((2, "year"), (3, "genre"),
                                         (4, "developer"), (5, "players")):
                        if len(teile) > spalte and teile[spalte].strip():
                            eintrag[feld] = teile[spalte].strip()
                    if eintrag:
                        daten[teile[0]] = eintrag
                        # ENTFERNT (Build 141): hier stand der
                        # Ausweich-Schluessel aus Build 117 -
                        # vergleichsname() JE ZEILE, beim Einlesen.
                        #
                        # Im DRAGEND_PROFILE des Nutzers kostete das
                        # 803 ms von 1089 ms, also 74 % des ganzen
                        # Einlesens, und zwar mitten im Zeichenweg.
                        # Gebraucht wird der Schluessel aber nur, wenn
                        # der exakte Name NICHT trifft - bei einer
                        # No-Intro-benannten Sammlung also nie. Er
                        # entsteht jetzt faul, siehe _knapp_index().
        except OSError:
            continue
        except Exception:
            # Eine kaputte Tabelle darf nichts umwerfen - lieber keine
            # Zusatzdaten als ein Absturz beim Zeichnen einer Zeile.
            daten = {}
        if daten:
            break
    _docs_info_cache[syskey] = daten
    return daten


def _docs_info_pfade(syskey):
    """Wo eine gameinfo.tsv fuer dieses System liegen koennte - in
    Suchreihenfolge. Dieselben Ordner wie bei den Covern."""
    pfade = []
    for basis in _docs_ordner_alle(syskey):
        for unter in DOCS_UNTERORDNER:
            ordner = os.path.join(basis, unter) if unter else basis
            pfade.append(os.path.join(ordner, DOCS_INFO))
    return pfade


def _knapp_index(daten, cache, schluessel):
    """Der Ausweich-Index (Build 141): {vergleichsname: Wert}.

    Wird ERST GEBAUT, wenn ihn jemand braucht - also wenn ein exakter
    Name nicht getroffen hat. Vorher entstand er beim Einlesen, fuer
    jede Zeile, ob gebraucht oder nicht: 1787 Aufrufe von
    vergleichsname() fuer eine SNES-Tabelle, gemessen 803 ms auf dem
    Geraet, mitten im Zeichenweg.

    Wer seine ROMs wie die Datenbank benennt (No-Intro, der Normalfall
    seit dem Boxart-Download), trifft immer exakt und zahlt jetzt gar
    nichts mehr. Wer anders benennt, zahlt es einmal je System.

    Der Index liegt im mitgegebenen Cache-Dict unter demselben
    Schluessel wie die Tabelle - so verschwindet er zusammen mit ihr,
    wenn docs_caches_leeren() oder die Verdraengung zuschlaegt."""
    idx = cache.get(schluessel)
    if idx is not None:
        return idx
    idx = {}
    for name, wert in daten.items():
        knapp = vergleichsname(name)
        if knapp and knapp not in idx:
            idx[knapp] = wert
    cache[schluessel] = idx
    return idx


def docs_meta(syskey, rom_basename):
    """Metadaten aus der fremden Datenbank, sonst {}."""
    if not syskey or not rom_basename:
        return {}
    daten = _docs_infos(syskey)
    if not daten:
        return {}
    treffer = daten.get(rom_basename)
    if treffer is None:
        treffer = _knapp_index(daten, _docs_info_knapp,
                               syskey).get(
            vergleichsname_gemerkt(rom_basename))
    return treffer or {}


def _docs_synopsis_lesen(syskey, sprache):
    """Die eigentliche Lesearbeit - OHNE Cache, OHNE Verdraengung.

    Bewusst herausgeloest (Build 141), damit derselbe Code aus dem
    Hintergrund-Thread laufen kann. Der Ausweich-Schluessel aus
    Build 117 entsteht hier NICHT mehr mit: siehe _knapp_index()."""
    daten = {}
    for pfad in _docs_synopsis_pfade(syskey, sprache):
        try:
            with open(pfad, "r", encoding="utf-8", errors="replace") as fh:
                for zeile in fh:
                    if not zeile or zeile.startswith("#"):
                        continue
                    teile = zeile.rstrip("\r\n").split("\t", 1)
                    if len(teile) < 2 or not teile[0] or not teile[1].strip():
                        continue
                    daten[teile[0]] = teile[1].strip()
        except OSError:
            continue
        except Exception:
            # Eine kaputte Tabelle darf nichts umwerfen - lieber keine
            # Beschreibung als ein Absturz beim Zeichnen.
            daten = {}
        if daten:
            break
    return daten


def _docs_synopsis_eintragen(schluessel, daten):
    """Fertig gelesene Tabelle in den Speicher legen und verdraengen."""
    _docs_syn_cache[schluessel] = daten
    _docs_syn_order.append(schluessel)
    while len(_docs_syn_order) > DOCS_SYNOPSIS_MAX:
        alt = _docs_syn_order.pop(0)
        if alt != schluessel:
            _docs_syn_cache.pop(alt, None)
            _docs_syn_knapp.pop(alt, None)


def _docs_synopsis_tabelle(syskey, sprache, im_hintergrund=True):
    """synopsis_<sprache>.tsv eines Systems als {ROM-Name: Text}.

    GEAENDERT (Build 141, aus einem Profil vom Geraet): das Einlesen
    stand vorher MITTEN IM ZEICHENWEG und kostete dort gemessen
    1089 ms - einmal je System, aber als voll sichtbarer Haenger.
    Davon entfielen 803 ms auf vergleichsname() je Zeile (jetzt faul,
    siehe _knapp_index()) und der Rest auf das Lesen selbst.

    Die verbleibenden rund 300 ms gehoeren trotzdem nicht in den
    Zeichenweg. Sie laufen deshalb in einem Hintergrund-Thread; bis er
    fertig ist, gibt es einfach noch keine Beschreibung, und der
    COVER_SETTLE-Nachlader zeichnet sie nach - genau wie bei einem
    Cover, das der zweite Kern gerade rechnet.

    Der Thread liest nur (open/read), traegt das Ergebnis mit EINER
    Zuweisung ein und fasst sonst nichts an. Deshalb braucht es hier
    keine weitere Absicherung ausser dem Merker, dass derselbe
    Schluessel nicht zweimal gleichzeitig gelesen wird."""
    if not syskey or sprache not in DOCS_SPRACHEN:
        return {}
    schluessel = (syskey, sprache)
    daten = _docs_syn_cache.get(schluessel)
    if daten is not None:
        return daten
    if not im_hintergrund:
        daten = _docs_synopsis_lesen(syskey, sprache)
        _docs_synopsis_eintragen(schluessel, daten)
        return daten
    with _docs_syn_sperre:
        if schluessel in _docs_syn_laeuft:
            return {}
        _docs_syn_laeuft.add(schluessel)

    def _arbeit():
        try:
            erg = _docs_synopsis_lesen(syskey, sprache)
        except Exception:                                    # noqa: BLE001
            erg = {}
        _docs_synopsis_eintragen(schluessel, erg)
        with _docs_syn_sperre:
            _docs_syn_laeuft.discard(schluessel)
        # Den Nachlader wecken, damit die fertige Tabelle auch auf den
        # Schirm kommt, ohne dass jemand eine Taste druecken muss.
        ART._deferred_something = True

    threading.Thread(target=_arbeit, daemon=True).start()
    return {}


def _docs_synopsis_pfade(syskey, sprache):
    """Wo eine synopsis_<sprache>.tsv liegen koennte - dieselben Ordner
    wie bei den Covern und bei gameinfo.tsv."""
    datei = DOCS_SYNOPSIS % sprache
    pfade = []
    for basis in _docs_ordner_alle(syskey):
        for unter in DOCS_UNTERORDNER:
            ordner = os.path.join(basis, unter) if unter else basis
            pfade.append(os.path.join(ordner, datei))
    return pfade


def docs_synopsis(syskey, rom_basename, sprache="en"):
    """Beschreibung eines Spiels aus der fremden Datenbank, sonst "".

    Reihenfolge: gewuenschte Sprache, dann Englisch als Rueckfall -
    und zwar je Spiel, nicht je Datei: die deutsche Tabelle hat
    einzelne Luecken, die die englische fuellt. Umgekehrt NICHT, damit
    in einer englischen Oberflaeche kein deutscher Absatz auftaucht."""
    if not syskey or not rom_basename:
        return ""
    # NEU (Build 188): steht in der gamelist.xml des Nutzers eine
    # Beschreibung, hat sie Vorrang - dieselbe Rangfolge wie bei
    # get_meta(). Und sie gilt auch dann, wenn die fremden Quellen
    # abgeschaltet sind: die gamelist ist keine fremde Quelle.
    eigene_beschreibung = gamelist_synopsis(syskey, rom_basename)
    if eigene_beschreibung:
        return eigene_beschreibung
    # Der Schalter "fremde Quellen" gilt hier genauso wie fuer Cover
    # und Spieledaten (siehe get_meta()). Bewusst HIER geprueft und
    # nicht beim Aufrufer: eine Quelle, die man abschalten kann, darf
    # nicht davon abhaengen, dass jeder Aufrufer daran denkt.
    if not fremdquellen_enabled():
        return ""
    # Wir fuehren nur Deutsch und Englisch (DOCS_SPRACHEN). Kaeme doch
    # einmal etwas anderes an, gilt Englisch - und die fremde Datei
    # wird gar nicht erst gesucht.
    if sprache not in DOCS_SPRACHEN:
        sprache = "en"
    knapp = None
    reihe = [sprache] if sprache == "en" else [sprache, "en"]
    for spr in reihe:
        tabelle = _docs_synopsis_tabelle(syskey, spr)
        if not tabelle:
            # Noch nicht da (wird gerade im Hintergrund gelesen) oder
            # gibt es nicht. In BEIDEN Faellen hier aufhoeren statt zur
            # naechsten Sprache zu gehen: sonst wuerde eine einzige
            # fehlende deutsche Zeile die komplette englische Tabelle
            # von der Karte holen. Genau das stand im Profil des
            # Nutzers - _docs_synopsis_tabelle() zweimal, 1051 ms.
            # Ist die deutsche Tabelle erst da, greift der Rueckfall
            # beim naechsten Zeichnen ganz normal.
            if spr == reihe[0]:
                return ""
            continue
        treffer = tabelle.get(rom_basename)
        if treffer is None:
            if knapp is None:
                knapp = vergleichsname_gemerkt(rom_basename)
            treffer = _knapp_index(tabelle, _docs_syn_knapp,
                                   (syskey, spr)).get(knapp)
        if treffer:
            return treffer
    return ""


def cover_ordner_neu(syskey):
    """BUILD 435: in den Cover-Ordnern dieses Systems ist etwas dazu-
    gekommen (der Download im Hintergrund hat es fertig). Den Index
    dieses Ordners und jedes gemerkte NEIN vergessen - beim naechsten
    Zeichnen wird frisch gesucht. Die Treffer bleiben stehen."""
    for basis in (ART_BASE, ART_HD):
        _art_index_cache.pop((basis, syskey), None)
    negativ_vergessen()
    leere_bildordner_vergessen()


def docs_caches_leeren():
    """Nach einem erneuten Einlesen oder einem Schalterwechsel."""
    global _docs_ordner_cache, _fremd_an, _basis_an
    _docs_ordner_cache = None
    _fremd_an = None
    _basis_an = None                                     # Build 298
    _docs_index_cache.clear()
    _docs_info_cache.clear()
    _docs_info_knapp.clear()
    _docs_syn_cache.clear()
    _docs_syn_knapp.clear()
    del _docs_syn_order[:]
    # Der eigene Cover-Index wird vorsichtshalber mit geleert. Noetig
    # ist es nach heutigem Stand nicht - _art_path_in() fragt die
    # fremde Quelle bei jedem Aufruf frisch -, aber ein Schalterwechsel
    # passiert einmal im Jahr, und die Alternative waere, sich diese
    # Feinheit dauerhaft merken zu muessen.
    _art_index_cache.clear()
    # BUILD 298: und das gefundene Basis-Cover. Es steckt in denselben
    # Verzeichnissen - bliebe es stehen, zeigte der Hack-Ordner auf
    # eine Datei, die es vielleicht nicht mehr gibt.
    _basis_cover_cache.clear()

def _category_art_key(name, syskey):
    """Kuenstlicher Schluessel NUR fuer die Sysart-Suche
    (SYSART_BASE) - fuer echte Systeme identisch mit syskey.

    NEU (Nutzerwunsch: eigenes Artwork fuer "Weiterspielen" und
    "Zuletzt gespielt"): diese beiden Kategorien mischen mehrere
    Systeme und haben deshalb bewusst syskey=None (siehe
    build_categories()) - das darf NICHT geaendert werden, da mehrere
    andere Stellen (z.B. filter_curated(), das Kategorien ohne syskey
    unangetastet laesst) genau daran erkennen, dass es sich um eine
    gemischte Spezialkategorie statt eines echten Spielesystems
    handelt. Stattdessen wird hier - NUR fuer die Kunstwerk-Suche -
    ueber den (uebersetzten) Kategorienamen ein fester, aber
    sprachunabhaengiger Ersatzschluessel ermittelt, exakt nach dem
    bereits bewaehrten Muster aus dem Core-Auswahl-Fix fuer Favoriten
    (Vergleich gegen t(...) zur Laufzeit statt eines gespeicherten
    festen Strings)."""
    if syskey:
        return syskey
    if name == t("continue_cat"):
        return "CONTINUE"
    if name == t("recent_cat"):
        return "RECENT"
    # NEU (Nutzerwunsch: "solltest du das als sysart anlegen, wenn man
    # auf Zufalls-Zock geht wird es in der Art-Box angezeigt" -
    # bisher zeigte die Art-Box beim Markieren dieses Menuepunkts nur
    # den generischen Platzhalter, da "Zufalls-Zock" wie
    # Weiterspielen/Zuletzt gespielt mit syskey=None angelegt wird,
    # aber hier oben noch fehlte): gleiches Prinzip, fester
    # sprachunabhaengiger Schluessel "ZUFALLSZOCK" - Bilddatei liegt unter
    # SYSART_BASE/ZUFALLSZOCK.art.
    # Build 342: beide Fassungen - in der Weihnachtszeit heisst die
    # Kategorie "Wichtel-Zock" (UMLEITUNG in fe/translations.py), und
    # der gespeicherte Name kann aus der anderen Jahreszeit stammen.
    if name in alle_fassungen("zufallszock_title"):
        return "ZUFALLSZOCK"
    # NEU (Nutzerwunsch: "fuer Arcade, Computer und System im Hauptmenue
    # kleine Sysart erstellen, da steht noch kein Artwork vorhanden") -
    # "Arcade" bekommt seinen Schluessel bereits automatisch (siehe
    # scan.py: syskey="ARCADE", sobald der Ordnername "arcade" enthaelt),
    # "System" und "Computer" aber nicht - beide werden mit syskey=None
    # angelegt (System: fest in frontend.py, "Computer": Name eines
    # Ordners auf der SD-Karte des Nutzers, kommt ueber scan_games()).
    # Bewusst GEGEN den woertlichen String verglichen, nicht ueber t() -
    # "System" ist im Code selbst nicht uebersetzt (siehe
    # self.cats.append(("System", ...)) in frontend.py), und
    # "Computer" ist kein Uebersetzungsschluessel, sondern exakt der
    # Ordnername des Nutzers, wie er im Menue erscheint - bei anderen
    # Nutzern mit anders benanntem Ordner greift dieser Sonderfall
    # entsprechend nicht, das ist eine bekannte, hier bewusst in Kauf
    # genommene Einschraenkung (im Gegensatz zu "System", das bei
    # JEDEM Nutzer identisch heisst).
    if name == "System":
        return "SYSTEM"
    if name == "Computer":
        return "COMPUTER"
    # NEU (Nutzerwunsch: eigenes Artwork auch fuer "Favoriten" und
    # "Sammlungen" im Hauptmenue) - gleiches Prinzip wie oben bei
    # Weiterspielen/Zuletzt gespielt/Zufalls-Zock: beide Kategorien
    # werden mit syskey=None angelegt (build_categories(): eigene,
    # kuratierte bzw. gemischte Auswahl statt eines echten Systems),
    # der Vergleich laeuft daher wieder ueber t(...) statt eines festen
    # Strings. "Sammlungen" bekommt im Menuenamen zusaetzlich die
    # Anzahl angehaengt ("%s (%d)" % (t("collections_cat"), count)) -
    # deshalb hier bewusst startswith() statt "==", "Favoriten" bleibt
    # dagegen ein exakter Vergleich wie "Weiterspielen"/"Zuletzt
    # gespielt" (keine Zahl im Namen).
    if name == t("favorites_cat"):
        return "FAVORITES"
    if name.startswith(t("collections_cat")):
        return "COLLECTIONS"
    # NEU (Nutzerwunsch: "wir braeuchten fuer diese Kategorie auch noch
    # eine Artwork die dann daneben in der Boxart erscheint" - RA-
    # Erfolgsjaeger zeigte bisher nur den generischen "kein Artwork"-
    # Platzhalter): exakt dasselbe Muster wie bei "Sammlungen" - die
    # Kategorie wird mit syskey=None angelegt (build_ra_hunter_category()
    # mischt ja RA-Spiele aus mehreren Systemen) und der Menuename traegt
    # zusaetzlich die Trefferanzahl ("%s (%d)" % (t("ra_hunter_cat"),
    # count), siehe build_categories()) - deshalb wieder startswith()
    # statt "==". Bilddatei liegt unter SYSART_BASE/RA_HUNTER.art
    # (eigens erstelltes Pokal-/Controller-Motiv, bewusst KEIN Nachbau
    # des echten RetroAchievements-Markenlogos).
    if name.startswith(t("ra_hunter_cat")):
        return "RA_HUNTER"
    # Build 353 (Nutzerwunsch: "fuer Testarchiv und Zeitmaschine ...
    # dort steht jetzt ja nur der Name"): beide mit syskey=None, beide
    # mit eigenem Abzeichen (PC-Tools/sysart_eigene_abzeichen.py). Die
    # Zeitmaschine heisst auf der Reise "Zeitmaschine \xb7 1991" - der
    # Teil vor dem Punkt zaehlt. Beide Sprachen, wie beim Zufalls-Zock:
    # der gespeicherte Name kann aus der anderen Sprache stammen.
    if name in alle_fassungen("testarchiv_cat"):
        return "TESTARCHIV"
    if name.split(" \xb7 ")[0] in alle_fassungen("zm_cat"):
        return "ZEITMASCHINE"
    # NEU (Build 112, Nutzerwunsch: zwei weitere Abzeichen fuer "Custom
    # Cores" und "Physical Disc Cores").
    #
    # Das sind Ordner auf der SD-Karte, also derselbe Fall wie
    # "Computer" weiter oben: syskey=None, der Kategoriename ist genau
    # der Ordnername. Bei "Computer" steht dort ein woertlicher
    # Vergleich, samt der ehrlichen Einschraenkung "bei anderen Nutzern
    # mit anders benanntem Ordner greift dieser Sonderfall nicht".
    #
    # Fuer diese beiden wird es etwas nachsichtiger gemacht: verglichen
    # wird der auf Buchstaben und Ziffern eingedampfte Name. Damit
    # treffen "Custom Cores", "custom cores", "CustomCores" und
    # "_Custom Cores" alle dasselbe Abzeichen - Ordnernamen schreibt
    # jeder ein bisschen anders, und ein fehlendes Bild waere die
    # unnoetigste aller Enttaeuschungen.
    schlank = "".join(c for c in name.upper() if c.isalnum())
    return ORDNER_ABZEICHEN.get(schlank)


# Ordnername (eingedampft auf Buchstaben/Ziffern) -> Abzeichen-Datei.
# Siehe _category_art_key() fuer die Begruendung des nachsichtigen
# Vergleichs.
ORDNER_ABZEICHEN = {
    "CUSTOMCORES": "CUSTOM_CORES",
    "PHYSICALDISCCORES": "PHYSICAL_DISC_CORES",
    # Die beiden folgenden sind nur Abkuerzungen derselben Ordner, wie
    # sie in freier Wildbahn ebenfalls vorkommen.
    "DISCCORES": "PHYSICAL_DISC_CORES",
    "PHYSICALDISC": "PHYSICAL_DISC_CORES",
}

_meta_cache = {}
_mra_cache = {}

def mra_meta(path):
    """Jahr/Hersteller/Kategorie/Spieler aus einer MRA-Datei lesen."""
    if path in _mra_cache:
        return _mra_cache[path]
    meta = {}
    try:
        with open(path, "r", errors="replace") as f:
            head = f.read(4096)
        for tag, key in (("year", "year"), ("manufacturer", "manufacturer"),
                         ("category", "genre"), ("players", "players")):
            m = re.search(r"<%s>\s*([^<]+?)\s*</%s>" % (tag, tag), head,
                          re.I)
            if m:
                meta[key] = m.group(1)
    except OSError:
        pass
    _mra_cache[path] = meta
    if len(_mra_cache) > 200:
        _mra_cache.pop(next(iter(_mra_cache)))
    return meta

# ---------------------------------------------------------------------------
# gamelist.xml - die Metadatenquelle, die viele schon haben (Build 188)
# ---------------------------------------------------------------------------
# WOZU. Wer sein ROM-Verzeichnis mit Skraper, ScreenScraper oder einem
# aehnlichen Werkzeug gepflegt hat, hat neben den Spielen eine
# gamelist.xml im EmulationStation-Format liegen - mit Jahr, Genre,
# Spielerzahl, Hersteller und einer Beschreibung. Das ist genau das,
# was wir sonst ueber unsere eigene meta/<system>.json und die fremde
# Datenbank zusammensuchen.
#
# Wir lesen sie mit. Kein Werkzeug, kein Download, kein Vorbereiten:
# liegt die Datei da, wird sie benutzt; liegt sie nicht da, aendert
# sich nichts.
#
# RANGFOLGE, und die ist mit Absicht so: eigene Daten schlagen die
# gamelist, die gamelist schlaegt die fremde Datenbank. Begruendung wie
# schon bei get_meta(): was der Nutzer selbst angelegt oder
# heruntergeladen hat, wiegt schwerer als das, was zufaellig auf der
# Karte lag - und eine gamelist.xml legt niemand aus Versehen an.
#
# GELESEN WIRD STROMWEISE (iterparse + clear). Eine gamelist.xml mit
# 10.000 Eintraegen ist schnell 20 MB gross; sie am Stueck in einen
# DOM-Baum zu laden waere auf einem Geraet mit 1 GB RAM genau die
# Sorte stiller Kosten, gegen die die Builds 104-110 angegangen sind.
GAMELIST_NAME = "gamelist.xml"
GAMELIST_MAX_EINTRAEGE = 40000
GAMELIST_AUS_FLAG = "/media/fat/frontend/gamelist_aus"

_gamelist_cache = {}


def gamelist_enabled():
    """Aus, wenn jemand die Schalterdatei anlegt.

    Absichtlich andersherum als bei den fremden Quellen: die gamelist
    gehoert dem Nutzer, sie kostet nichts, solange keine da ist, und
    wer sie angelegt hat, will sie auch benutzt sehen."""
    try:
        return not os.path.exists(GAMELIST_AUS_FLAG)
    except OSError:
        return True


def _gamelist_dateien(syskey):
    """Alle gamelist.xml, die zu diesem System gehoeren koennten.

    Ein System kann mehrere Ordnernamen haben (MegaDrive/Genesis), und
    ROMs koennen auf SD, USB oder einer Netzfreigabe liegen - deshalb
    das Kreuzprodukt aus beidem. Gelesen werden ALLE gefundenen: wer
    seine Sammlung auf zwei Laufwerke verteilt hat, hat dort auch zwei
    Listen."""
    try:
        import fe.paths
        import fe.systems
        ordner = []
        for _disp, key, folders, _rbf, _ext in fe.systems.alle_systeme():
            if key == syskey:
                ordner = list(folders)
                break
        if not ordner:
            return []
        raus = []
        for basis in fe.paths.GAMES_BASES:
            for o in ordner:
                pfad = os.path.join(basis, o, GAMELIST_NAME)
                if os.path.isfile(pfad) and pfad not in raus:
                    raus.append(pfad)
        return raus
    except Exception:                                    # noqa: BLE001
        return []


def _gamelist_jahr(text):
    """Aus <releasedate>19920101T000000</releasedate> wird 1992.

    Nur die ersten vier Ziffern, und nur wenn sie wie eine Jahreszahl
    aussehen. Ein falsch geratenes Jahr waere schlimmer als keines:
    es steht danach in der Spielansicht, und niemand wuerde es
    hinterfragen."""
    if not text:
        return ""
    ziffern = "".join(c for c in text[:4] if c.isdigit())
    if len(ziffern) == 4 and "1900" <= ziffern <= "2099":
        return ziffern
    return ""


# Aus welchen Feldern ein Bild kommen darf, in dieser Reihenfolge.
# <image> ist bei Skraper das, was man sehen will; <thumbnail> ist oft
# nur ein kleines Vorschaubild, <cover>/<boxart> kommen bei anderen
# Werkzeugen vor. Wer mehrere hat, bekommt das beste zuerst.
GAMELIST_BILDFELDER = ("image", "cover", "boxart", "thumbnail", "marquee")


def _gamelist_lesen(pfad, raus, sprache_egal=True):
    """Eine gamelist.xml stromweise einlesen.

    Fehler werden geschluckt und nur geloggt. Eine kaputte oder halb
    geschriebene Datei darf das Frontend nicht aufhalten - sie liegt
    im Verzeichnis des Nutzers, und dort kann alles Moegliche stehen.

    KEINE DOCTYPE- UND ENTITY-ERKLAERUNGEN (Build 251). Das ist die
    einzige Flanke, die beim Nachsehen offen war, und sie gehoert
    geschlossen, obwohl sie kaum jemand trifft:

    ElementTree aus der Standardbibliothek holt KEINE externen Dateien
    nachgeladen (kein XXE), expandiert aber INTERNE Entities. Eine
    Datei mit zehn verschachtelten Entities, die sich je zehnmal auf
    die naechste beziehen, wird beim Einlesen zu einem Gigabyte Text -
    "Billion Laughs". Auf einem Geraet mit 1 GB RAM heisst das: das
    Frontend ist weg, mitten im Start.

    Niemand baut so eine Datei versehentlich. Aber eine gamelist.xml
    kommt aus dem Verzeichnis des Nutzers und kann aus einem Forum,
    einem Sammelpaket oder von einem fremden Rechner stammen - und der
    Rest dieser Funktion ist genau darauf gebaut ("dort kann alles
    Moegliche stehen"). Ein Fremdpaket (defusedxml) dafuer zu
    verlangen waere unverhaeltnismaessig; abgewiesen wird deshalb
    einfach jede Datei, die eine solche Erklaerung ueberhaupt enthaelt.
    Eine echte gamelist von Skraper oder EmulationStation hat keine.

    Geprueft wird auf den ersten vier Kilobyte: eine
    DOCTYPE-Erklaerung steht am Anfang eines XML-Dokuments, nach ihr
    ist sie wirkungslos."""
    import xml.etree.ElementTree as ET
    n = 0
    try:
        with open(pfad, "rb") as _fh:
            _kopf = _fh.read(4096).upper()
        if b"<!DOCTYPE" in _kopf or b"<!ENTITY" in _kopf:
            LOG("gamelist.xml: %s uebergangen - sie enthaelt eine "
                "DOCTYPE/ENTITY-Erklaerung, und die wird nicht "
                "ausgewertet" % pfad)
            return 0
    except OSError as e:
        LOG("gamelist.xml: %s liess sich nicht oeffnen (%s)" % (pfad, e))
        return 0
    try:
        for _ereignis, elem in ET.iterparse(pfad, events=("end",)):
            if elem.tag != "game":
                continue
            try:
                pfad_txt = (elem.findtext("path") or "").strip()
                name_txt = (elem.findtext("name") or "").strip()
                eintrag = {}
                jahr = _gamelist_jahr(elem.findtext("releasedate") or "")
                if jahr:
                    eintrag["year"] = jahr
                for tag, key in (("genre", "genre"),
                                 ("players", "players"),
                                 ("publisher", "manufacturer")):
                    wert = (elem.findtext(tag) or "").strip()
                    if wert:
                        eintrag[key] = wert
                if "manufacturer" not in eintrag:
                    dev = (elem.findtext("developer") or "").strip()
                    if dev:
                        eintrag["manufacturer"] = dev
                # NEU (Build 191): der Bildpfad. Skraper hat das Cover
                # bereits heruntergeladen UND ueber die Pruefsumme der
                # ROM-Datei richtig zugeordnet - das ist genau der
                # Abgleich, an dem unser Namensvergleich seit Build 117
                # arbeitet. Wer eine gepflegte gamelist.xml hat, braucht
                # die ganze Kette gar nicht.
                #
                # Die Pfade stehen relativ zur gamelist.xml ("./media/
                # images/Foo.png"), also wird hier gegen deren Ordner
                # aufgeloest. Absolute Pfade laesst os.path.join in
                # Ruhe.
                for feld in GAMELIST_BILDFELDER:
                    bild = (elem.findtext(feld) or "").strip()
                    if not bild:
                        continue
                    eintrag["bild"] = os.path.normpath(
                        os.path.join(os.path.dirname(pfad), bild))
                    break
                beschreibung = (elem.findtext("desc") or "").strip()
                if beschreibung:
                    # Zeilenumbrueche aus der Datei sind Absatzreste und
                    # wuerden den Umbruch in der Galerie durcheinander-
                    # bringen - dort wird selbst gebrochen.
                    eintrag["desc"] = " ".join(beschreibung.split())
                if not eintrag:
                    continue
                for roh in (pfad_txt, name_txt):
                    if not roh:
                        continue
                    basis = os.path.splitext(os.path.basename(roh))[0]
                    if basis:
                        raus.setdefault(basis.lower(), eintrag)
                n += 1
                if n >= GAMELIST_MAX_EINTRAEGE:
                    LOG("gamelist.xml: %s hat mehr als %d Eintraege - "
                        "der Rest wird uebergangen"
                        % (pfad, GAMELIST_MAX_EINTRAEGE))
                    break
            finally:
                # OHNE DAS WAECHST DER BAUM WEITER, und dann ist das
                # stromweise Lesen nur noch Zierde.
                elem.clear()
    except Exception as e:                               # noqa: BLE001
        LOG("gamelist.xml: %s liess sich nicht lesen (%s)" % (pfad, e))
    return n


def _gamelist_laden(syskey):
    if syskey in _gamelist_cache:
        return _gamelist_cache[syskey]
    raus = {}
    if gamelist_enabled():
        t0 = time.perf_counter()
        dateien = _gamelist_dateien(syskey)
        gesamt = 0
        for pfad in dateien:
            gesamt += _gamelist_lesen(pfad, raus)
        if dateien:
            LOG("gamelist.xml: %s - %d Eintraege aus %d Datei(en) in %.0f ms"
                % (syskey, gesamt, len(dateien),
                   (time.perf_counter() - t0) * 1000))
    _gamelist_cache[syskey] = raus
    # Dieselbe Obergrenze wie bei _meta_cache: mehr als eine Handvoll
    # Systeme hat niemand gleichzeitig offen.
    if len(_gamelist_cache) > 20:
        _gamelist_cache.pop(next(iter(_gamelist_cache)))
    return raus


def gamelist_meta(syskey, rom_basename):
    """Metadaten aus einer gamelist.xml, oder {}."""
    if not syskey or not rom_basename:
        return {}
    try:
        return _gamelist_laden(syskey).get(rom_basename.lower(), {})
    except Exception:                                    # noqa: BLE001
        return {}


def gamelist_cover(syskey, rom_basename):
    """Pfad zu einem Cover aus der gamelist.xml, sonst None.

    Geprueft wird, ob die Datei WIRKLICH da ist. Eine gamelist.xml
    ueberlebt das Aufraeumen eines Bilderordners muehelos, und ein
    Pfad ins Leere waere schlimmer als gar keiner: der Aufrufer wuerde
    ihn fuer ein Cover halten und den naechsten Kandidaten nicht mehr
    ansehen."""
    bild = gamelist_meta(syskey, rom_basename).get("bild")
    if not bild:
        return None
    try:
        return bild if os.path.isfile(bild) else None
    except OSError:
        return None


def gamelist_synopsis(syskey, rom_basename):
    """Die Beschreibung aus einer gamelist.xml, oder ""."""
    return gamelist_meta(syskey, rom_basename).get("desc", "")


def get_meta(syskey, rom_basename):
    """Metadaten (players/year/genre) fuer ein Spiel, lazy geladen.

    PHASE 2 (Nutzerwunsch "RAM-Verbrauch optimieren"): vorsorgliche
    Obergrenze ergaenzt. Aktuell durch die feste, kleine Anzahl an
    Systemen (GAME_SYSTEMS) ohnehin praktisch von selbst begrenzt (max.
    ein Eintrag pro System) - falls die Systemliste kuenftig waechst
    oder ein System eine ungewoehnlich grosse Metadaten-Datei hat,
    verhindert diese Grenze trotzdem unbegrenztes Wachstum, nach
    demselben einfachen Verdraengungs-Prinzip wie bei _mra_cache."""
    # Build 354: ohne System gibt es keine Tabelle - und vor allem
    # keinen TypeError aus None + ".json" mitten im Zeichnen (so hat sich
    # das Frontend beim Scrollen durch die Zeitmaschine beendet).
    if not syskey or not isinstance(syskey, str):
        return {}
    if syskey not in _meta_cache:
        data = {}
        try:
            with open(os.path.join(META_BASE, syskey + ".json")) as f:
                data = json.load(f)
        except (OSError, ValueError):
            pass
        _meta_cache[syskey] = data
        if len(_meta_cache) > 20:
            _meta_cache.pop(next(iter(_meta_cache)))
    eigene = _meta_cache[syskey].get(rom_basename, {})
    # NEU (Build 115): die fremde Tabelle fuellt Luecken auf, ersetzt
    # aber nichts. Sie kennt ein Feld mehr als unsere libretro-Quelle
    # (den Entwickler), deshalb wird auch bei einem vorhandenen
    # eigenen Eintrag nachgesehen - aber nur fuer Felder, die wir
    # selbst nicht haben.
    #
    # Der Reihenfolge wegen: unsere eigenen Daten hat der Nutzer
    # bewusst heruntergeladen, die fremden lagen zufaellig auf der
    # Karte. Bei Widerspruch gewinnt das Gewollte.
    # NEU (Build 188): die gamelist.xml des Nutzers, siehe
    # gamelist_meta(). Sie fuellt Luecken und ersetzt nichts - genau
    # wie die fremde Tabelle darunter, nur eine Stufe hoeher.
    liste = gamelist_meta(syskey, rom_basename)
    if liste:
        zusammen = dict(liste)
        zusammen.update(eigene)
        eigene = zusammen
    if not fremdquellen_enabled():
        return eigene
    fremd = docs_meta(syskey, rom_basename)
    if not fremd:
        return eigene
    if not eigene:
        return fremd
    zusammen = dict(fremd)
    zusammen.update(eigene)
    return zusammen


def meta_stand(syskey):
    """Der Stand der Quellen, aus denen get_meta() fuer dieses System
    liest - als Text, gleich solange sich keine Datei geaendert hat
    (Build 353, fuer den Merker der Zeitmaschine).

    Genau die Dateien, die get_meta() auch fragt: unsere Tabelle, die
    gamelist.xml des Nutzers, die fremde gameinfo.tsv - und ob die
    beiden letzten ueberhaupt gefragt werden. Je Datei Pfad, Zeitstempel
    und Groesse; fehlt eine, steht sie nicht drin. Nur os.stat(), nichts
    wird gelesen."""
    teile = []

    def _st(pfad):
        try:
            s = os.stat(pfad)
        except OSError:
            return
        teile.append("%s:%d:%d" % (pfad, int(s.st_mtime), s.st_size))
    _st(os.path.join(META_BASE, str(syskey) + ".json"))
    if gamelist_enabled():
        for pfad in _gamelist_dateien(syskey):
            _st(pfad)
    else:
        teile.append("gamelist:aus")
    if fremdquellen_enabled():
        for pfad in _docs_info_pfade(syskey):
            _st(pfad)
    else:
        teile.append("fremd:aus")
    return "|".join(teile)


def metadaten_vorwaermen(syskey):
    """Alles laden, was get_meta() beim ALLERERSTEN Aufruf fuer ein
    System einmalig laedt - damit es woanders passieren kann als im
    Startweg.

    WOZU (Build 165). Ein einziger gemerkter Filter kostete beim Start
    des Nutzers gemessene 2218 ms. Die Filterarbeit selbst ist es
    nicht: in einem Nachbau mit 1800 Spielen brauchen
    get_meta()+passt() zusammen 8 ms, selbst im schlechtesten Fall
    (kein Name trifft exakt, der Ausweich-Index muss gebaut werden).
    Auch bei zehnfach langsamerer Hardware bleiben davon keine zwei
    Sekunden uebrig.

    Was 2218 ms kosten KANN, sind die drei einmaligen Ladevorgaenge,
    die der erste get_meta()-Aufruf ausloest:

        1. meta/<system>.json einlesen (unsere eigene Tabelle)
        2. gameinfo.tsv der fremden Datenbank suchen und einlesen
        3. deren Ausweich-Index bauen (Build 141)

    Alle drei sind Platten- und Parsearbeit auf einer SD-Karte, alle
    drei fallen sowieso an, sobald jemand das System oeffnet - sie
    gehoeren nur nicht in die Sekunden, in denen der Nutzer auf ein
    leeres Bild sieht.

    Diese Funktion macht genau diese drei Schritte, misst sie einzeln
    und liefert die Zeiten in Millisekunden zurueck. Der Aufrufer
    startet sie in einem Hintergrund-Thread und schreibt die Zeiten
    ins Log - damit ist zugleich beantwortet, welcher der drei
    Schritte es war. Raten war in dieser Sache schon zweimal falsch.

    Nur Lesen, und das Ergebnis wird mit je einer Zuweisung in die
    bestehenden Caches gelegt - dasselbe Muster wie beim Synopsis-
    Thread aus Build 141."""
    if not syskey:
        return (0.0, 0.0, 0.0)
    t0 = time.perf_counter()
    # Leerer ROM-Name: laedt meta/<system>.json und kehrt danach sofort
    # zurueck (docs_meta() steigt bei leerem Namen in der ersten Zeile
    # aus) - misst also sauber nur Schritt 1.
    try:
        get_meta(syskey, "")
    except Exception:                                    # noqa: BLE001
        pass
    t1 = time.perf_counter()
    daten = {}
    try:
        if fremdquellen_enabled():
            daten = _docs_infos(syskey)
    except Exception:                                    # noqa: BLE001
        pass
    t2 = time.perf_counter()
    try:
        if daten:
            _knapp_index(daten, _docs_info_knapp, syskey)
    except Exception:                                    # noqa: BLE001
        pass
    t3 = time.perf_counter()
    return ((t1 - t0) * 1000.0, (t2 - t1) * 1000.0, (t3 - t2) * 1000.0)


def meta_bereit(syskey):
    """Kostet get_meta() fuer dieses System nichts Einmaliges mehr?
    (Build 325)

    DER ANLASS steht im Log vom 15.11., beim Betreten einer Kategorie:

        RUCKLER: 956 ms busy (stream=224 haus=3 zeichnen=53 rest=676
        | ... vorige Aktion=ok Seite=1 Ansicht=liste)

    stream= ist die Zustandsmeldung fuers Web-Overlay. Sie fragt nach
    dem ersten Spiel der neuen Liste Genre und Jahr - und dieser ERSTE
    get_meta()-Aufruf fuer ein System laedt einmalig alles, was er
    braucht (siehe metadaten_vorwaermen()). 224 ms, in denen die
    Hauptschleife keine Eingabe gelesen hat.

    Geprueft wird der WIRKLICHE Stand der Zwischenspeicher, kein
    eigener Merker: die Verdraengung (hoechstens 20 Systeme) kann
    einen Eintrag jederzeit wieder entfernen, und ein Merker, der das
    nicht mitbekommt, wuerde genau den teuren Weg wieder freigeben."""
    if not syskey:
        return True
    if syskey not in _meta_cache:
        return False
    if syskey not in _gamelist_cache and gamelist_enabled():
        return False
    if fremdquellen_enabled():
        if syskey not in _docs_info_cache:
            return False
        # Der Ausweich-Index entsteht nur, wenn die Tabelle Eintraege
        # hat (siehe metadaten_vorwaermen()).
        if _docs_info_cache.get(syskey) and syskey not in _docs_info_knapp:
            return False
    return True


def metadaten_ganz_vorwaermen(syskey):
    """metadaten_vorwaermen() und dazu die gamelist.xml (Build 325).

    metadaten_vorwaermen() fragt mit leerem Namen und laedt deshalb die
    gamelist.xml NICHT (gamelist_meta() steigt bei leerem Namen sofort
    aus) - die ist aber ebenfalls ein einmaliger Ladevorgang des ersten
    get_meta()-Aufrufs. Danach gilt meta_bereit(syskey).

    Liefert vier Zeiten in Millisekunden: eigene Tabelle, fremde
    Tabelle, Ausweich-Index, gamelist."""
    eigen, fremd, index = metadaten_vorwaermen(syskey)
    t0 = time.perf_counter()
    try:
        if syskey:
            _gamelist_laden(syskey)
    except Exception:                                    # noqa: BLE001
        pass
    return (eigen, fremd, index, (time.perf_counter() - t0) * 1000.0)



# ---------------------------------------------------------------------
# Build 374: fertige Felder fuer den Weihnachts-Schnee.
#
# Gemessen am Geraet (Bench 32, Abschnitt W): ein Schneebild kostete
# 34 ms - mehr als der ganze Takt (33 ms). Fast alles davon sind
# Python-Schnitte je Zeile je Flocke. Mit diesen drei Funktionen ist ein
# Schneebild drei Spruenge nach C: retten, fuellen, zurueckschreiben.
# Die Felder baut der Aufrufer EINMAL je Bild aus einer flachen Liste
# (ctypes-Konstruktor statt einer Python-Schleife je Wert), und das Feld
# zum Zurueckschreiben ist das vom letzten Bild - es wird nicht neu
# gebaut.
# ---------------------------------------------------------------------
def c_feld(flach):
    """Ein Feld aus einer flachen Liste von ganzen Zahlen - oder None ohne
    libdragend. Ein array.array und kein ctypes-Feld: der ctypes-
    Konstruktor mit *flach kostete hier mehr als der ganze C-Aufruf;
    array baut es in einem Zug. Uebergeben wird die Adresse - das Feld
    selbst haelt der Aufrufer am Leben."""
    if _LIB is None:
        return None
    return _array.array("i", flach)


def _feld_zeiger(feld):
    if isinstance(feld, _array.array):
        return feld.buffer_info()[0]
    return feld


def feld_kopieren(src, dst, stride, hoehe, grenze, feld, anzahl):
    """rechtecke_kopieren() mit einem fertigen Feld (je vier Werte).
    True, wenn C es erledigt hat."""
    if _LIB is None or feld is None:
        return False
    if anzahl <= 0:
        return True
    try:
        _hq, zq = _roh_zeiger(src)
        _hz, zz = _roh_zeiger(dst)
        return _LIB.rechtecke_kopieren(zq, zz, stride, hoehe, grenze,
                                       _feld_zeiger(feld), anzahl) == 0
    except Exception:                                    # noqa: BLE001
        return False


def feld_fuellen(dst, stride, hoehe, grenze, feld, anzahl):
    """rechtecke_farben() mit einem fertigen Feld (je fuenf Werte).
    True, wenn C es erledigt hat."""
    if _LIB is None or not _HAT_FARBEN or feld is None:
        return False
    if anzahl <= 0:
        return True
    try:
        _h, z = _roh_zeiger(dst)
        return _LIB.rechtecke_farben(z, stride, hoehe, grenze,
                                     _feld_zeiger(feld), anzahl) == 0
    except Exception:                                    # noqa: BLE001
        return False
