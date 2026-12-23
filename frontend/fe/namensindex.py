# -*- coding: utf-8 -*-
"""Namensverzeichnisse der Cover-Ordner: bauen, merken, laden (Build 446).

Ein Namensverzeichnis sagt zu einem Spielnamen, welche Bilddatei dazu
gehoert - genau, ohne fuehrende Nummer, oder unscharf (vergleichsname()).
Bis Build 445 entstand jedes nach jedem Start neu, im Frontend selbst. Auf
dem MiSTer sind das 9,5 Sekunden Python (Bench 33, Abschnitt P), allein
ARCADE mit 17.000 Eintraegen 3,5. Ein Faden hilft dagegen nur halb: er
haelt die GIL, und solange wartet die Taste.

JETZT rechnet ein eigener Prozess (fe/index_worker.py) auf dem zweiten
Kern, und das Ergebnis bleibt auf der Karte liegen. Beim naechsten Start
liest er nur die Namen im Ordner und vergleicht eine Pruefsumme darueber:
hat sich nichts geaendert, gilt die Datei weiter. Es zaehlt also der
INHALT des Ordners, keine Uhrzeit - Windows zum Beispiel laesst die
Aenderungszeit eines Ordners auf der SD-Karte stehen.

Dieses Modul importiert nichts vom Frontend, damit der Prozess schnell
steht. fe/art.py nimmt die Funktionen von hier."""
import hashlib
import os
import pickle
import re
import zlib


def _fassung():
    """Die Pruefsumme dieser Datei. Aendert sich hier irgendetwas - etwa
    vergleichsname() -, gelten die gemerkten Verzeichnisse von selbst
    nicht mehr. Eine Nummer, die man erhoehen muss, vergisst man."""
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            return zlib.crc32(f.read())
    except OSError:
        return 0


FASSUNG = _fassung()
SPEICHER = "/media/fat/frontend/index_cache"
# Kleinere Ordner sind schneller gelesen als nachgeschlagen.
AB_NAMEN = 64
# So viele Eintraege liest laden() am Stueck - auf dem Geraet wenige
# Millisekunden, danach kommt der zwischendurch-Aufruf.
LADE_HAPPEN = 400

ART = "art"             # unser Cover-Ordner: Name -> Dateiname
DOCS = "docs"           # fremde Datenbank: Name -> voller Pfad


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


def bauen_art(alle, zwischendurch=None):
    """Das Verzeichnis zu einem unserer Cover-Ordner. alle: seine Namen."""
    idx = {}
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
    return idx


def bauen_docs(ordner, alle, zwischendurch=None):
    """Das Verzeichnis zu einem Ordner der fremden Datenbank - leer, wenn
    keine Bilder darin liegen."""
    namen = [fn for fn in alle
             if fn.rsplit(".", 1)[-1].lower() in ("jpg", "jpeg", "png")]
    idx = {}
    if not namen:
        return idx
    if zwischendurch is not None:
        zwischendurch()
    for fn in _happenweise(namen, zwischendurch):
        idx.setdefault(fn.rsplit(".", 1)[0], os.path.join(ordner, fn))
    _index_ergaenzen(idx, namen, lambda fn: os.path.join(ordner, fn),
                     zwischendurch)
    return idx


def bauen(art, ordner, alle, zwischendurch=None):
    if art == ART:
        return bauen_art(alle, zwischendurch)
    return bauen_docs(ordner, alle, zwischendurch)


def kennung(art, ordner, alle):
    """Woran man sieht, ob ein gemerktes Verzeichnis noch stimmt: die Namen
    im Ordner, in der Reihenfolge, in der er sie nennt."""
    h = hashlib.sha1(("%d|%s|%s|%d\0" % (FASSUNG, art, ordner, len(alle)))
                     .encode("utf-8", "surrogateescape"))
    h.update("\0".join(alle).encode("utf-8", "surrogateescape"))
    return h.hexdigest()


def datei_fuer(speicher, art, ordner):
    name = hashlib.sha1(("%s|%s" % (art, ordner))
                        .encode("utf-8", "surrogateescape")).hexdigest()
    return os.path.join(speicher, name[:24] + ".idx")


def gilt(datei, soll):
    """Steht in der Datei das Verzeichnis mit dieser Kennung?"""
    try:
        with open(datei, "rb") as f:
            return pickle.load(f) == (FASSUNG, soll)
    except Exception:                                    # noqa: BLE001
        return False


def speichern(datei, soll, idx):
    """Ueber .tmp und os.replace(). OSError geht an den Aufrufer."""
    os.makedirs(os.path.dirname(datei), exist_ok=True)
    tmp = datei + ".tmp"
    with open(tmp, "wb") as f:
        pickle.dump((FASSUNG, soll), f, protocol=4)
        teil = {}
        for k, v in idx.items():
            teil[k] = v
            if len(teil) >= LADE_HAPPEN:
                pickle.dump(teil, f, protocol=4)
                teil = {}
        if teil:
            pickle.dump(teil, f, protocol=4)
        pickle.dump(len(idx), f, protocol=4)      # der Schlussstein
    os.replace(tmp, datei)


def laden(datei, soll, zwischendurch=None):
    """Das gemerkte Verzeichnis - oder None, wenn es nicht (mehr) stimmt.
    Eine kaputte Datei wird weggeraeumt, sonst staende sie fuer immer da.
    IndexUnterbrochen geht durch."""
    idx = {}
    try:
        with open(datei, "rb") as f:
            if pickle.load(f) != (FASSUNG, soll):
                return None
            while True:
                teil = pickle.load(f)
                if not isinstance(teil, dict):
                    if teil == len(idx):
                        return idx
                    break
                idx.update(teil)
                if zwischendurch is not None:
                    zwischendurch()
    except IndexUnterbrochen:
        raise
    except FileNotFoundError:
        return None
    except Exception:                                    # noqa: BLE001
        pass
    try:
        os.remove(datei)
    except OSError:
        pass
    return None
