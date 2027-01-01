#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kern des ROM-Scans: Cores durchsuchen, Ordnerbaeume aufbauen,
Cache-Verwaltung (Pickle), USB-/Netzwerk-Bereitschaft abwarten.
Ausgelagert aus frontend.py (Modularisierung, Git-Branch
'modular-refactor').

BASE, SKIP_DIRS, GAMES_CACHE, GAMES_CACHE_OLD_JSON hierher verschoben
(waren vorher an frontend.py-Stellen definiert, die NUR von diesem
Bereich gebraucht wurden - reine Verschiebung, keine Duplikate noetig,
siehe Namensabgleich beim Commit).

GAMES_BASES kommt aus fe.paths (siehe dortiger Modul-Kommentar zur
Einfrier-Falle) - modul-qualifizierter Zugriff, nicht per direktem
Import. _wait_for_network_ready() haelt fe.paths.GAMES_BASES bei
jeder Neuermittlung synchron.
"""
import os, glob, re, struct, time, pickle, socket, threading, traceback, zlib
import fe.atomar as ATOMAR  # Build 423: ganz oder gar nicht
import threading as _threading
from fe.log import LOG
from fe.systems import (GAME_SYSTEMS, OPTIONAL_GAME_SYSTEMS,
                        optional_core_file)
from fe.naming import IGNORE_ROM_BASENAMES, JUNK_TAGS, REGION_PRIORITY, nice_name, _is_junk, _is_japan_only
from fe.naming import disc_basis, disc_marker, disc_rang
from fe.game_state import _folder_items
import fe.hybride as HYBRIDE  # Build 483
from fe.settings import rom_filter_enabled, einzelordner_aufloesen
from fe.settings import multidisc_buendeln
import fe.paths

BASE = "/media/fat"
SKIP_DIRS = {"_Scripts"}
GAMES_CACHE = "/media/fat/frontend/games_cache.pkl"
GAMES_CACHE_OLD_JSON = "/media/fat/frontend/games_cache.json"

# ======================================================================
# DER SPIELELISTEN-CACHE, JE SYSTEM LESBAR (Build 248)
# ======================================================================
#
# WOHER DIE FRAGE KOMMT. Die Messung vom 18.09.
# (claude/FUND_Speicher_je_Eintrag.md) hat die Posten aufgeteilt:
#
#     Spielebaum                       383 B je Eintrag
#     Anzeigenamen-Cache               123 B je Eintrag
#     Pickle-Puffer beim Schreiben     144 B je Eintrag
#     zweite Kopie beim Einlesen       439 B je Eintrag
#     ------------------------------------------------
#     Dauerlast                        506 B je Eintrag
#     SPITZE                          1089 B je Eintrag
#
# Der begrenzende Faktor ist NICHT der Ruhezustand - 50.000 Spiele sind
# im Betrieb rund 24 MB, auf einem Geraet mit 1 GB nichts. Der
# begrenzende Faktor ist die SPITZE, und die entsteht beim RESCAN:
# der alte Baum ist noch referenziert, waehrend der neue entsteht.
#
# GEMESSEN mit tools/diag_startspitze.py, 20.000 Eintraege:
#
#     wie bisher                      1005 B je Eintrag
#     alter Baum vorher freigegeben    594 B je Eintrag   -41 %
#     dazu je System geschrieben       514 B je Eintrag   -49 %
#
# WAS DAS FORMAT DAFUER KOENNEN MUSS: einzelne Systeme lesen, ohne die
# ganze Datei zu einem Baum zu machen. Beim inkrementellen Rescan
# werden die geaenderten Systeme gerade frisch von der Platte gelesen -
# sie zusaetzlich aus dem Cache mitzulesen heisst, sie doppelt im
# Speicher zu halten, nur um sie gleich wegzuwerfen.
#
# DER AUFBAU, bewusst einfach gehalten:
#
#     [Pickle System 1][Pickle System 2]...[Pickle Kopf][8 Byte Zeiger]
#
# Jedes System liegt als eigenes Pickle hintereinander. Am Ende steht
# der Kopf (Fassung, Signatur, per_syskey, und je System Anzeigename,
# Kuerzel, Offset und Laenge), und die letzten acht Byte sagen, wo der
# Kopf anfaengt. Lesen heisst also: acht Byte vom Ende, Kopf lesen,
# dann GENAU die gebrauchten Stuecke.
#
# WARUM DER KOPF HINTEN STEHT: die Offsets sind erst bekannt, wenn
# alles geschrieben ist. Vorne haette es einen zweiten Durchlauf oder
# eine Platzhalter-Luecke gebraucht - beides mehr Code und mehr, was
# schiefgehen kann.
#
# DIE ALTE DATEI WIRD WEITER GELESEN. Jeder vorhandene Nutzer hat eine
# Datei im alten Format ({"sig","per_syskey","cats"} in einem Stueck).
# Sie wird erkannt und ganz gelesen - langsamer und speicherhungriger,
# aber richtig, und nach dem ersten Schreiben ist sie weg. Ohne diesen
# Rueckfall haette jeder nach dem Update EINEN vollen Scan - bei 30.000
# Spielen Minuten, fuer nichts.
CACHE_FASSUNG = 2
_CACHE_ZEIGER = 8          # Byte am Dateiende, die auf den Kopf zeigen


def _cache_schreiben(sig, per_syskey, cats):
    """Den Cache schreiben: je System ein Pickle, Kopf am Ende.

    Geschrieben wird ueber eine .tmp-Datei und os.replace() - ein
    abgebrochener Schreibvorgang (Stromausfall, voll gelaufene Karte)
    darf keine halbe Datei hinterlassen, die beim naechsten Start als
    gueltig gelesen wird.

    JE SYSTEM EIN pickle.dump IN DIE DATEI, nicht in einen Puffer: das
    ist der Posten 'Pickle-Puffer beim Schreiben' aus der Messung oben
    (144 B je Eintrag). Ein pickle.dumps() des ganzen Baums haette die
    komplette Serialisierung zusaetzlich im Speicher."""
    verzeichnis = os.path.dirname(GAMES_CACHE)
    if verzeichnis:
        os.makedirs(verzeichnis, exist_ok=True)
    tmp = GAMES_CACHE + ".tmp%d" % os.getpid()
    try:
        with open(tmp, "wb") as f:
            inhalt = []
            for eintrag in cats:
                disp, node, sk = eintrag[0], eintrag[1], eintrag[2]
                start = f.tell()
                pickle.dump(node, f, protocol=pickle.HIGHEST_PROTOCOL)
                inhalt.append((disp, sk, start, f.tell() - start))
            kopf_start = f.tell()
            pickle.dump({"fassung": CACHE_FASSUNG, "sig": sig,
                         "per_syskey": per_syskey, "inhalt": inhalt},
                        f, protocol=pickle.HIGHEST_PROTOCOL)
            f.write(struct.pack("<Q", kopf_start))
        os.replace(tmp, GAMES_CACHE)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _cache_kopf_lesen():
    """(sig, per_syskey, handle) - und der handle enthaelt NOCH KEINEN
    Baum.

    Das ist der ganze Zweck: die Signatur entscheidet, ob der Cache
    ueberhaupt taugt, und diese Entscheidung soll nicht erst nach dem
    Aufbau von dreissigtausend Tupeln fallen.

    Faellt beim neuen Format irgendetwas aus dem Rahmen, wird die alte
    Fassung versucht (ein Stueck). Bleibt auch die unlesbar, fliegt der
    Fehler nach oben - scan_games() faengt genau diese Sorte ab und
    scannt neu."""
    with open(GAMES_CACHE, "rb") as f:
        try:
            f.seek(0, os.SEEK_END)
            gesamt = f.tell()
            if gesamt <= _CACHE_ZEIGER:
                raise ValueError("Cache-Datei zu kurz")
            f.seek(gesamt - _CACHE_ZEIGER)
            (kopf_start,) = struct.unpack("<Q", f.read(_CACHE_ZEIGER))
            if not 0 < kopf_start < gesamt - _CACHE_ZEIGER:
                raise ValueError("Kopf-Zeiger ausserhalb der Datei")
            f.seek(kopf_start)
            kopf = pickle.load(f)
            if (not isinstance(kopf, dict)
                    or kopf.get("fassung") != CACHE_FASSUNG):
                raise ValueError("fremde Cache-Fassung")
            inhalt = kopf["inhalt"]
        except Exception:
            # DIE ALTE FASSUNG: alles in einem Stueck. Sie wird ganz
            # gelesen - anders geht es nicht, dafuer war sie nicht
            # gebaut.
            f.seek(0)
            alt = pickle.load(f)
            if not isinstance(alt, dict):
                raise ValueError("Cache ist kein Verzeichnis")
            return (alt["sig"], alt.get("per_syskey"),
                    ("alt", alt["cats"]))
    return (kopf["sig"], kopf.get("per_syskey"),
            ("neu", GAMES_CACHE, inhalt))


def _cache_systeme_lesen(handle, nur=None):
    """Aus einem handle von _cache_kopf_lesen() die Liste
    [(Anzeigename, Knoten, Kuerzel), ...] bauen.

    nur=None liefert alle Systeme, nur={"NES", "SNES"} genau diese.
    Beim inkrementellen Rescan ist das der Punkt: die geaenderten
    Systeme stehen schon frisch eingelesen da und werden hier
    ausgelassen, statt den Speicher zweimal zu belegen.

    Die Reihenfolge der Datei bleibt erhalten - der Aufrufer sortiert
    anschliessend ohnehin nach GAME_SYSTEMS, aber eine Funktion, die
    je Aufruf eine andere Reihenfolge liefert, waere eine Falle fuer
    den naechsten Leser."""
    if not handle:
        return []
    if handle[0] == "alt":
        if nur is None:
            return handle[1]
        return [e for e in handle[1] if e[2] in nur]
    _, pfad, inhalt = handle
    raus = []
    with open(pfad, "rb") as f:
        for disp, sk, start, laenge in inhalt:
            if nur is not None and sk not in nur:
                continue
            f.seek(start)
            # Nur dieses Stueck - pickle.loads() auf den gelesenen
            # Bytes statt pickle.load(f), damit ein beschaedigter
            # Eintrag nicht ueber seine Grenze hinaus weiterliest.
            raus.append((disp, pickle.loads(f.read(laenge)), sk))
    return raus

def _has_network():
    """Prueft, ob irgendein Netzwerk-Interface eine Adresse hat -
    ueber den klassischen 'UDP connect'-Trick: verbindet einen UDP-
    Socket zu einer beliebigen externen Adresse (verschickt dabei
    KEIN einziges Paket, UDP-connect() ist rein lokales Routing) und
    schaut, welche lokale Adresse das Betriebssystem dafuer waehlen
    wuerde. Funktioniert auch ohne echten Internetzugang, solange das
    lokale Netzwerk (WLAN/LAN) steht - genau das, wonach gefragt war,
    nicht ob das Internet erreichbar ist."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.1)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return bool(ip) and not ip.startswith("127.")
    except OSError:
        return False

def _ordner_eintraege(path):
    """Die Eintraege EINES Ordners als [(Name, ist_ordner, ist_link)],
    nach Namen ohne Gross/Klein sortiert, Punkt-Dateien weggelassen.
    Wirft OSError wie os.listdir(), wenn der Ordner nicht lesbar ist.

    BUILD 336, DER GRUND (Nutzer: "neue MiSTer ... restart. Aber nix zu
    sehen"; im Log "davon _partition_core_cats() 106632 ms"): bisher
    stand an beiden Stellen os.listdir() und danach os.path.isdir() fuer
    JEDEN Eintrag - ein stat() je Datei. Auf der exFAT-Karte des MiSTer
    sucht der Kernel bei jedem stat() den Namen erneut im Verzeichnis,
    in einem Ordner mit Tausenden .mra also Tausende Male durch Tausende
    Eintraege. os.scandir() liefert die Art des Eintrags gleich beim
    Lesen des Verzeichnisses mit (d_type) - ein Durchlauf statt
    Tausender. Wo das Dateisystem die Art nicht mitliefert, fragt
    Python selbst per stat() nach; das Ergebnis ist also dasselbe wie
    vorher, nur ohne den Umweg.

    is_dir() folgt Links wie os.path.isdir(); ein kaputter Link oder ein
    Lesefehler zaehlt wie dort als "kein Ordner"."""
    raus = []
    with os.scandir(path) as it:
        for e in it:
            name = e.name
            if name.startswith("."):
                continue
            try:
                ist_ordner = e.is_dir()
            except OSError:
                ist_ordner = False
            ist_link = False
            if ist_ordner:
                try:
                    ist_link = e.is_symlink()
                except OSError:
                    ist_link = False
            raus.append((name, ist_ordner, ist_link))
    raus.sort(key=lambda x: x[0].lower())
    return raus


def _arcade_folder_tree(path, melden=None, _stand=None):
    """Wie _folder_items(), aber REKURSIV - nur fuer den Arcade-Ordner
    gedacht (siehe scan_cores() unten).

    NEU (Nutzerfrage: "wenn ich ueber das OSD auf Arcade gehe werden
    mir noch Ordner angezeigt 'alternatives' 'insert Coin' 'organized'
    'st-v' - warum sehe ich diese nicht im Frontend?"): kuratierte
    Arcade-Sammlungen legen ihre .mra-Dateien haeufig NICHT direkt in
    _Arcade/ ab, sondern in frei benannten Unterordnern zur eigenen
    Organisation (nach Hersteller/Board/Status usw.) - MiSTers eigenes
    OSD durchsucht Ordner ganz normal rekursiv, zeigt diese Unterordner
    also anstandslos an. _folder_items() (bisher fuer Arcade genutzt,
    siehe scan_cores()) macht dagegen bewusst nur einen FLACHEN
    glob() OHNE Rekursion - alles, was nicht DIREKT in _Arcade/ selbst
    liegt, blieb dadurch fuers Frontend unsichtbar, ganz ohne
    Fehlermeldung. Baut - genau wie _scan_folder_tree() fuer die
    regulaeren Spielesysteme (siehe dort) - einen beliebig tief
    verschachtelten Baumknoten, der die eigene Ordnerstruktur 1:1
    widerspiegelt, damit Unterordner im Frontend genauso als eigene,
    oeffenbare Eintraege erscheinen wie im OSD. Bewusst NUR fuer Arcade
    eingefuehrt - die anderen generischen _*-Core-Ordner (Console/
    Computer/Utility/...) bleiben unveraendert flach, dort ist eine
    tiefe Ordnerorganisation in der Praxis kaum gebraeuchlich."""
    #
    # BUILD 336: melden(dateien, ordner) wird nach jedem gelesenen
    # Ordner mit dem bisherigen Stand gerufen - das Frontend zeigt
    # damit beim ersten Einlesen einen Fortschritt, statt zwei Minuten
    # lang nichts. _stand traegt [Dateien, Ordner, Anzeige aus] durch
    # die Rekursion und ist nur fuer sie gedacht.
    if _stand is None:
        _stand = [0, 0, False]
    while len(_stand) < 3:
        _stand.append(False)
    node = _empty_node()
    try:
        entries = _ordner_eintraege(path)
    except OSError:
        return node
    _stand[1] += 1
    files = []
    for entry, ist_ordner, _ist_link in entries:
        full = os.path.join(path, entry)
        if ist_ordner:
            sub = _arcade_folder_tree(full, melden, _stand)
            if sub["folders"] or sub["items"]:
                node["folders"][entry] = sub
        else:
            ext = os.path.splitext(entry)[1].lower()
            if ext in (".mra", ".rbf", ".mgl"):
                files.append(full)
    _stand[0] += len(files)
    if melden is not None and not _stand[2]:
        try:
            melden(_stand[0], _stand[1])
        except Exception:                                # noqa: BLE001
            # Eine Anzeige darf das Einlesen nie abbrechen - und nach
            # dem ersten Fehler wird sie fuer den ganzen Durchlauf
            # abgeschaltet, sonst stuende derselbe Fehler je Ordner
            # im Log.
            _stand[2] = True
            LOG("Arcade einlesen: Fortschrittsanzeige fehlgeschlagen:\n"
                + traceback.format_exc())
    items = []
    for f in sorted(files, key=lambda p: os.path.basename(p).lower()):
        name = os.path.splitext(os.path.basename(f))[0]
        name = re.sub(r"_\d{8}[a-zA-Z]?$", "", name)
        items.append((name, "core", f))
    node["items"] = items
    return node

# BUGFIX/PERFORMANCE (Nutzer-Rueckmeldung: "warum braucht das Frontend
# nach dem letzten Update jetzt solange zum starten??? das ist sehr
# schlecht!"): direkte, selbst verschuldete Folge der Arcade-Unterordner-
# Rekursion von eben. _arcade_folder_tree() durchsucht den KOMPLETTEN
# Ordnerbaum - bei einer grossen, tief organisierten Arcade-Sammlung
# (Hersteller-/Board-/Status-Unterordner wie "alternatives"/"organized"/
# "ST-V", oft mehrere Tausend .mra-Dateien in Dutzenden Unterordnern)
# potenziell viele einzelne os.listdir()-Aufrufe. Eigene Messung dazu:
# rein in dieser Sandbox (RAM statt SD-Karte) bereits ca. 22x teurer als
# der alte flache Scan bei ~3000 Dateien/97 Ordnern - auf echter SD-
# Karten-Hardware (siehe fruehere, aehnliche Messung zu kalten Cover-
# Verzeichnissen: ueber 1000ms fuer EIN einziges os.listdir()) faellt der
# Unterschied erfahrungsgemaess noch deutlich staerker aus. Und anders
# als scan_games() (siehe GAMES_CACHE/_games_signature() oben - dort
# laengst eine ausgereifte Mtime-Signatur+Pickle-Cache-Loesung) hatte
# scan_cores() BISHER UEBERHAUPT KEINEN Cache - lief bei jedem einzelnen
# build_categories()-Aufruf (JEDEN Boot, JEDEN manuellen/automatischen
# Kategorien-Neuaufbau) komplett frisch von der Platte. Das war bisher
# harmlos, weil der alte, flache Arcade-Scan nur EINEN einzigen
# os.listdir()-Aufruf kostete - durch die Rekursion jetzt nicht mehr.
#
# Fix: genau dieselbe Grund-Idee wie bei _games_signature() (siehe
# dortiger Kommentar) - ein SCHNELLER, flacher Fingerabdruck (nur die
# eigene Mtime des _Arcade-Ordners selbst, kein tieferer Baumdurchlauf
# dafuer) genuegt, um zu erkennen, ob sich an der OBERSTEN Ebene etwas
# getan hat (neuer/entfernter Ordner oder neue/entfernte Datei DIREKT in
# _Arcade/). Passt der Fingerabdruck noch zum letzten Cache-Eintrag,
# wird der bereits fertige Baum aus dem Pickle-Cache uebernommen, KEIN
# erneuter Rekursions-Durchlauf. EHRLICH DOKUMENTIERTE, bewusst in Kauf
# genommene Einschraenkung (identisch zu scan_games()s eigener, laengst
# akzeptierter Grenze): eine Aenderung TIEF in einem bereits bestehenden
# Unterordner (z.B. eine neue .mra-Datei in "organized/Capcom/", ohne
# dass sich "organized" selbst oder _Arcade/ selbst aendert) aendert
# unter Linux NICHT die Mtime des Elternordners - wird dadurch nicht
# automatisch erkannt, genau wie bei allen anderen Systemen auch. Ein
# manueller Rescan (System -> Spiele & Cores -> "Spieleliste neu einlesen",
# force=True) erzwingt in dem Fall wie gewohnt einen vollstaendigen
# Neuaufbau.
ARCADE_TREE_CACHE = "/media/fat/frontend/arcade_tree_cache.pkl"

def _load_arcade_tree_cache():
    try:
        with open(ARCADE_TREE_CACHE, "rb") as f:
            data = pickle.load(f)
            return data if isinstance(data, dict) else {}
    except (OSError, ValueError, EOFError, pickle.UnpicklingError,
            KeyError, AttributeError):
        return {}

def _save_arcade_tree_cache(data):
    try:
        os.makedirs(os.path.dirname(ARCADE_TREE_CACHE), exist_ok=True)
        # Build 423: ueber .tmp, ohne fsync (nur ein Zwischenspeicher)
        with ATOMAR.datei(ARCADE_TREE_CACHE, "wb", sync=False) as f:
            pickle.dump(data, f)
    except OSError:
        pass

def _arcade_tree_cached(path, force=False, melden=None):
    """_arcade_folder_tree(path), aber mit Mtime-Signatur-Cache (siehe
    ausfuehrliche Begruendung oben) - baut den Baum nur dann wirklich
    neu auf, wenn sich die Mtime von 'path' selbst seit dem letzten
    Aufruf geaendert hat, oder force=True (manueller Rescan)."""
    try:
        sig = int(os.path.getmtime(path))
    except OSError:
        sig = None
    if not force:
        cached = _load_arcade_tree_cache()
        if cached.get("path") == path and cached.get("sig") == sig:
            return cached.get("node", _empty_node())
    # Build 336: der teure Fall soll im Log stehen - mit Zahlen, damit
    # ein langsamer erster Start nachzulesen ist und nicht vermutet
    # werden muss.
    t0 = time.monotonic()
    stand = [0, 0, False]
    node = _arcade_folder_tree(path, melden, stand)
    LOG("Arcade-Ordner eingelesen: %d Dateien in %d Ordnern, %.0f ms (%s)"
        % (stand[0], stand[1], (time.monotonic() - t0) * 1000.0,
           "Neu einlesen erzwungen" if force else "kein passender "
           "Zwischenspeicher"))
    _save_arcade_tree_cache({"path": path, "sig": sig, "node": node})
    return node

def arcade_baum_vergessen():
    """Beim naechsten Aufbau neu einlesen (Build 451)."""
    try:
        os.remove(ARCADE_TREE_CACHE)
    except OSError:
        pass


def scan_cores(skip_dir=None, force=False, melden=None, nur=None, ohne=()):
    """Alle /media/fat/_*-Ordner nach .rbf/.mra/.mgl durchsuchen.
    skip_dir wird ausgelassen (der markierte Recently-Ordner, der bereits
    separat als "Zuletzt gespielt" gefuehrt wird - sonst doppelt).

    GEAENDERT: liefert fuer den Arcade-Ordner jetzt einen echten,
    rekursiven Baumknoten (siehe _arcade_folder_tree()/_arcade_tree_
    cached()) statt einer flachen Liste - Unterordner wie "alternatives"/
    "organized"/"ST-V" werden dadurch sichtbar, per Mtime-Signatur-Cache
    OHNE bei jedem Aufruf neu von der Platte zu lesen (siehe Kommentar
    dort). Alle anderen _*-Ordner liefern weiterhin eine flache Liste
    wie bisher, der Aufrufer (Frontend._partition_core_cats())
    unterscheidet anhand des Rueckgabetyps (dict = bereits fertiger
    Baumknoten, Liste = wie bisher noch in _wrap_flat() zu verpacken).

    force=True (manueller Rescan) erzwingt fuer Arcade einen
    vollstaendigen Neuaufbau des Baums, ignoriert also einen eventuell
    noch passenden Cache-Eintrag.

    melden (Build 336) geht an _arcade_folder_tree() - siehe dort.

    Build 408: die Zeit steht danach in CORES_ZEITEN (Arcade-Baum und
    die uebrigen Ordner getrennt) - Bench 32 nannte fuer den ganzen
    Aufruf 230 ms beim Start, ohne zu sagen, wofuer.

    nur/ohne (Build 465): Anzeigenamen - nur diese Ordner bzw. alle ausser
    diesen. Die anderen werden gar nicht erst gelesen.

    Build 483: _Custom Cores, _Pinedra Collection und die Hybride aus
    _Other bilden zusammen die Kategorie "Hybrid & Ports" (fe/hybride.py),
    an der Stelle, an der bisher "Custom Cores" stand."""
    cats = []
    hybrid_ordner, hybrid_platz = [], None
    mit_hybriden = HYBRIDE.ANZEIGE not in ohne and (
        nur is None or HYBRIDE.ANZEIGE in nur)
    t_start = time.monotonic()
    t_arcade = 0.0
    n_ordner = 0
    skip_real = os.path.realpath(skip_dir) if skip_dir else None
    for d in sorted(glob.glob(os.path.join(BASE, "_*"))):
        if not os.path.isdir(d) or os.path.basename(d) in SKIP_DIRS:
            continue
        anzeige = nice_name(os.path.basename(d))
        if HYBRIDE.ist_ordner(d) or HYBRIDE.ist_sammelordner(d):
            if mit_hybriden and not (
                    skip_real and os.path.realpath(d) == skip_real):
                if hybrid_platz is None:
                    hybrid_platz = len(cats)
                hybrid_ordner.append(d)
            if HYBRIDE.ist_ordner(d):
                continue
        if anzeige in ohne or (nur is not None and anzeige not in nur):
            continue
        if skip_real and os.path.realpath(d) == skip_real:
            continue
        # Arcade-Ordner bekommen ein Info-Panel (MRA-Metadaten)
        base = os.path.basename(d).lstrip("_").lower()
        syskey = "ARCADE" if "arcade" in base else None
        if syskey == "ARCADE":
            t_a = time.monotonic()
            node = _arcade_tree_cached(d, force=force, melden=melden)
            t_arcade += time.monotonic() - t_a
            if node["folders"] or node["items"]:
                cats.append((anzeige, node, syskey))
            continue
        # .mgl mit aufnehmen: so tauchen MGL-Shortcut-Ordner (z.B. das
        # "Recently Played"-Skript) auf und sind direkt startbar - der
        # Start-Pfad (load_core) verarbeitet .mgl genauso wie .rbf/.mra.
        n_ordner += 1
        items = _folder_items(d)
        if items:
            cats.append((anzeige, items, syskey))
    if hybrid_ordner:
        n_ordner += len(hybrid_ordner)
        items = HYBRIDE.sammeln(hybrid_ordner)
        if items:
            cats.insert(hybrid_platz, (HYBRIDE.ANZEIGE, items, None))
    gesamt = time.monotonic() - t_start
    CORES_ZEITEN.update(arcade=t_arcade, uebrige=gesamt - t_arcade,
                        ordner=n_ordner)
    return cats


def core_ordner_stand():
    """Name und Zeit aller _*-Ordner (Build 464) - daran sieht man, ob
    scan_cores() etwas anderes liefern wuerde als beim letzten Mal. Eine
    Datei oder den Merker eines Zuletzt-gespielt-Skripts anlegen oder
    loeschen aendert die Zeit ihres Ordners. None: nicht lesbar.
    Aenderungen tief im Arcade-Baum sieht man hier nicht, der gehoert
    aber auch nicht ins Systemmenue."""
    try:
        with os.scandir(BASE) as es:
            return tuple(sorted(
                (e.name, e.stat().st_mtime_ns) for e in es
                if e.name.startswith("_") and e.is_dir()))
    except OSError:
        return None


# Build 408: wofuer scan_cores() zuletzt seine Zeit brauchte (Sekunden).
CORES_ZEITEN = {"arcade": 0.0, "uebrige": 0.0, "ordner": 0}

# BUGFIX (Nutzer-Rueckmeldung anhand einer echten Verzeichnisliste mit
# 3202 Dateien: "es werden immer noch nur zwei Spiele angezeigt" - TROTZ
# des vorherigen (unl)/(pirate)-Fixes): _games_signature() (siehe unten)
# ist bewusst NUR ein schneller Fingerabdruck basierend auf Ordner-
# Aenderungszeiten, keine Tiefensuche (Performance-Grund, siehe
# Kommentar dort). Aendert sich NUR unsere FILTER-LOGIK im Code (z.B.
# JUNK_TAGS), nicht aber die Dateien selbst, bleibt die Ordner-mtime
# UNVERAENDERT - der alte, noch mit der alten Logik erzeugte
# Cache-Eintrag wurde dadurch munter weiterverwendet, obwohl der Code
# laengst repariert war. Nur ein manueller Rescan (System -> Spiele & Cores)
# half bisher, JEDE zukuenftige Filter-Logik-Aenderung haette denselben
# Effekt gehabt. Fix: eine eigene Versionsnummer, die bei jeder
# Aenderung an der FILTER-/DEDUPE-Logik selbst (nicht bei jedem Code-
# Release) von Hand hochgezaehlt wird - fliesst mit in die Signatur
# ein, macht den Cache dadurch automatisch ungueltig, sobald sich die
# Auswertung selbst geaendert hat, ganz unabhaengig von Datei-mtimes.
SCAN_LOGIC_VERSION = 6   # 1 = Basis, 2 = "(unl)"/"(pirate)" nicht mehr Junk,
                         # 3 = OPTIONAL_GAME_SYSTEMS (SNES_Tracker-Core),
                         # 4 = SMW Hacks (games/SNES/SMW_HACKS),
                         # 5 = Einzelspiel-Ordner aufloesen (Build 156)

_LETZTER_ABDRUCK = [None]


def letzter_abdruck():
    """Build 452: der Fingerabdruck je System, den das letzte
    _games_signature() geliefert hat - oder None."""
    return _LETZTER_ABDRUCK[0]


def _ortskennung(base, netz):
    """"nas:", "usb:" oder "fat:" - siehe _games_signature()."""
    if any(base == mp or base.startswith(mp.rstrip("/") + "/")
           for mp in netz):
        return "nas:"
    return "usb:" if "/media/usb" in base else "fat:"


def _abdruck_ordnung(e):
    """Sortierung der Eintraege im Fingerabdruck."""
    return (e[0], e[1] is None, e[1])


def _abdruck_schalter():
    """Die Eintraege des Fingerabdrucks, die an keinem Ordner haengen:
    Fassung des Einlesens und die Schalter, die es veraendern."""
    raus = []
    raus.append(("__scan_logic_version__", SCAN_LOGIC_VERSION))
    # NEU: der Filterschalter gehoert in den Fingerabdruck. Die Filter
    # wirken beim EINLESEN - ohne diesen Eintrag wuerde ein Umschalten
    # erst beim naechsten ohnehin faelligen Neuscan sichtbar, und der
    # Nutzer haette den Eindruck, der Schalter tue nichts.
    raus.append(("__rom_filter__", 1 if rom_filter_enabled() else 0))
    # Build 156: derselbe Grund - der Schalter formt den Baum beim
    # Einlesen, nicht beim Anzeigen.
    raus.append(("__einzelordner__", 1 if einzelordner_aufloesen() else 0))
    # Build 259: derselbe Grund - das Buendeln formt den Baum beim
    # EINLESEN, nicht beim Anzeigen. Ohne diesen Eintrag taete der
    # Schalter bis zum naechsten ohnehin faelligen Neuscan nichts.
    raus.append(("__multidisc__", 1 if multidisc_buendeln() else 0))
    return raus


# ---------------------------------------------------------------------------
# BUILD 487: ZELDA_MSU UND SMW_HACKS BIS IN DEN LETZTEN UNTERORDNER
#
# NUTZER: neue MSU-Spiele und Randomizer-Seeds sieht der ROM-Waechter nicht.
# Dort hat jedes Spiel seinen eigenen Ordner, und der Fingerabdruck sah nur
# die oberste Ebene. Gemeint sind die Systeme, deren Ordner IN einem anderen
# Systemordner liegt ("SNES/ZELDA_MSU"): klein und ueberschaubar. Fuer alle
# anderen bleibt es bei der obersten Ebene, siehe _games_signature().
#
# In den Fingerabdruck gehen die NAMEN der Ordner und ROMs ein, keine Zeiten:
# Windows aendert auf einer exFAT-Karte die Zeit eines Ordners nicht, wenn
# etwas hineinkopiert wird. Die Musikdateien zaehlen nicht mit.
# ---------------------------------------------------------------------------
TIEF_KENNUNG = "tief:"
TIEF_HOECHSTENS = 600       # Ordner je System, danach ist Schluss
TIEF_RUHE = 3.0             # so lange muss ein Ordner gleich geblieben sein
_TIEF_STAND = {}            # Ordner -> (Zeit, seit wann, fertig, Namen, Unter)
_TIEF_ORDNER = [()]


def tief_ordner():
    """Alle Unterordner aus dem letzten _games_signature(), ohne die Karte
    zu fragen - der ROM-Waechter meldet sie bei Linux an."""
    return _TIEF_ORDNER[0]


def _tief_ein_ordner(ordner, endungen):
    """(Namen der ROMs, Unterordner). Gelesen wird ein Ordner nur, wenn sich
    seine Zeit geaendert hat - und noch einmal TIEF_RUHE danach, denn die
    Zeit ist auf exFAT grob."""
    zeit = os.stat(ordner).st_mtime_ns
    jetzt = time.monotonic()
    alt = _TIEF_STAND.get(ordner)
    seit = alt[1] if alt and alt[0] == zeit else jetzt
    if alt and alt[0] == zeit and alt[2]:
        return alt[3], alt[4]
    namen, unter = [], []
    for name, ist_ordner, ist_link in _ordner_eintraege(ordner):
        if ist_ordner:
            # Ein Link auf einen Ordner darueber waere eine Schleife
            if ist_link and (os.path.realpath(ordner) + os.sep).startswith(
                    os.path.realpath(os.path.join(ordner, name)) + os.sep):
                continue
            unter.append(name)
        elif os.path.splitext(name)[1].lower() in endungen:
            namen.append(name)
    _TIEF_STAND[ordner] = (zeit, seit, jetzt - seit >= TIEF_RUHE,
                           namen, unter)
    return namen, unter


def tief_lesen(wurzel, extmap):
    """(Liste der Unterordner, Pruefsumme ueber alle Namen)."""
    endungen = set(extmap) | {".zip"}
    ordner, summe = [], 0
    offen = [("", 0)]
    while offen and len(ordner) <= TIEF_HOECHSTENS:
        rel, tiefe = offen.pop()
        voll = os.path.join(wurzel, rel) if rel else wurzel
        try:
            namen, unter = _tief_ein_ordner(voll, endungen)
        except OSError:
            continue
        ordner.append(voll)
        summe = zlib.crc32("\0".join([rel + "/"] + namen + [""]).encode(
            "utf-8", "surrogateescape"), summe)
        if tiefe + 1 < SCAN_MAX_TIEFE:
            offen.extend((rel + "/" + u if rel else u, tiefe + 1)
                         for u in reversed(unter))
    return ordner[1:], summe


def _games_signature():
    """Schneller Fingerabdruck der ROM-Ordner (ohne Tiefensuche):
    existierende Wurzeln + deren mtime. Aendert sich der Inhalt einer
    Wurzel direkt, aendert sich die Signatur; bei Aenderungen tief in
    Unterordnern hilft der System-Eintrag 'Spieleliste neu einlesen'.

    HINWEIS (v1.32 zurueckgerollt): Ein Zwischenstand hat versucht,
    hierfuer ALLE Unterordner rekursiv mit einzubeziehen, um Aende-
    rungen tief in Sammlungen (z.B. 'Favoriten') automatisch zu
    erkennen. Das hat sich bei einer echten, grossen Sammlung (v.a.
    ueber USB mit hoeherer Zugriffszeit als ein schneller lokaler
    Datentraeger) als deutlich zu langsam herausgestellt - der
    komplette Ordnerbaum wurde dadurch bei JEDEM Boot durchlaufen,
    bevor der Bildschirm ueberhaupt wechselt (Musik lief bereits,
    das Frontend blieb aber minutenlang unsichtbar). Zurueck auf die
    schnelle, nur-oberste-Ebene-Pruefung - das war der urspruengliche,
    bewusste Kompromiss: schneller Boot immer, dafuer Aenderungen tief
    in Unterordnern nur per manuellem Rescan erkannt.

    WICHTIG (v1.53): statt des ABSOLUTEN Pfads geht nur eine Ort-
    Kennung ("usb:" oder "fat:") + der relative Ordnername in die
    Signatur ein. Eine USB-Platte mountet nach einem Kaltstart nicht
    immer unter derselben Nummer (mal /media/usb0, mal /media/usb1) -
    mit dem absoluten Pfad haette sich die Signatur dadurch bei jedem
    Boot geaendert, obwohl sich am Inhalt nichts geaendert hat, und
    jedes Mal einen unnoetigen kompletten Neuscan ausgeloest. Sortiert,
    damit auch die Reihenfolge der Basispfade die Signatur nicht
    veraendert.

    NEU (Phase 2, Nutzerwunsch "ROM-Index/inkrementelles Scannen"):
    liefert zusaetzlich per_syskey - dieselben Fingerabdruck-Eintraege,
    aber nach Systemkey aufgeschluesselt statt in einer einzigen
    flachen Liste. Kostet NICHTS zusaetzlich an Festplattenzugriffen
    (dieselben os.path.getmtime()-Aufrufe wie bisher, nur anders
    einsortiert) - ermoeglicht aber scan_games(), bei einer Aenderung
    NUR die tatsaechlich betroffenen Systeme neu zu scannen, statt wie
    bisher immer ALLE 14+ Systeme neu einzulesen, auch wenn sich nur an
    einem einzigen etwas veraendert hat."""
    sig = []
    per_syskey = {}
    tief = []
    netz = _netz_mountpunkte()
    for base in fe.paths.GAMES_BASES:
        if not os.path.isdir(base):
            continue
        # BUGFIX (Nutzer-Rueckmeldung ueber einen Bekannten: "seine Spiele
        # liegen auf einem NAS, bei JEDEM Neustart werden sie neu
        # eingelesen"): hier stand bisher nur
        #     tag = "usb:" if "/media/usb" in base else "fat:"
        # Ein NAS haengt ueblicherweise unter /media/fat/cifs/... - es
        # bekam damit dieselbe Kennung wie die SD-Karte. Zwei Folgen,
        # beide schlecht:
        #
        # 1. Beim Kaltstart ist die Freigabe oft noch nicht eingehaengt.
        #    Die frisch gebildete Signatur enthaelt die NAS-Ordner dann
        #    nicht, der Cache (vom letzten Lauf MIT NAS) schon - die
        #    Signaturen weichen ab, es wird komplett neu eingelesen.
        #    Genau dafuer gibt es in scan_games() bereits ein
        #    Sicherheitsnetz ("Cache erwartet X, X fehlt -> warten"),
        #    das aber ausschliesslich auf "usb:" geprueft hat und beim
        #    NAS deshalb nie ansprang.
        # 2. Ein Ordner "SNES" auf der SD-Karte und einer auf dem NAS
        #    ergaben denselben Signatur-Schluessel "fat:SNES" - beim
        #    inkrementellen Vergleich waren sie nicht auseinanderzuhalten.
        #
        # Eine eigene Kennung "nas:" loest beides. Sie ist genauso
        # ortsunabhaengig wie "usb:"/"fat:" (nur Kennung + relativer
        # Ordnername, siehe Erklaerung oben), aendert sich also nicht,
        # wenn die Freigabe einmal woanders eingehaengt wird.
        tag = _ortskennung(base, netz)
        for eintrag in list(GAME_SYSTEMS) + list(OPTIONAL_GAME_SYSTEMS):
            sk, folders, extmap = eintrag[1], eintrag[2], eintrag[4]
            for folder in folders:
                root = os.path.join(base, folder)
                try:
                    mtime = int(os.path.getmtime(root))
                except OSError:
                    continue
                entry = (tag + folder, mtime)
                sig.append(entry)
                per_syskey.setdefault(sk, []).append(entry)
                if "/" in folder:                        # Build 487
                    unter, summe = tief_lesen(root, extmap)
                    tief.extend(unter)
                    entry = (TIEF_KENNUNG + tag + folder, summe)
                    sig.append(entry)
                    per_syskey[sk].append(entry)
    _TIEF_ORDNER[0] = tuple(tief)
    # Core-Datei der optionalen Systeme selbst mit in die Signatur
    # aufnehmen (nicht nur den ROM-Ordner oben) - sonst wuerde ein
    # nachtraeglich installierter/entfernter SNES_Tracker-Core NICHT
    # erkannt, solange sich am ROM-Ordner nichts aendert, und die neue
    # Kategorie bliebe bis zum naechsten manuellen Rescan unsichtbar.
    for _d, sk, _f, _r, _e, core_check_path in OPTIONAL_GAME_SYSTEMS:
        # Als Schluessel bewusst das MUSTER verwenden, nicht den gefundenen
        # Dateinamen: sonst wuerde schon ein reines Core-Update (neuer
        # Datumsstempel im Namen) die Signatur aendern und einen kompletten
        # Neuaufbau ausloesen, obwohl sich an der Spieleliste nichts getan
        # hat. Der Zeitstempel unten faengt eine echte Aenderung ohnehin ab.
        _core_file = optional_core_file(core_check_path)
        try:
            entry = ("core:" + core_check_path,
                     int(os.path.getmtime(_core_file)))
        except (OSError, TypeError):
            entry = ("core:" + core_check_path, None)
        sig.append(entry)
        per_syskey.setdefault(sk, []).append(entry)
    # Build 330: die Sammlungen der Computer liegen NICHT in den
    # Spieleordnern oben - die 0MHz-MGLs in /media/fat/_DOS Games, die
    # AmigaVision-Liste in games/Amiga/listings. Ohne diese Eintraege
    # erschiene ein neu kopiertes DOS-Spiel erst beim naechsten
    # manuellen Neueinlesen. SCAN_LOGIC_VERSION bleibt: die vier neuen
    # core:-Eintraege aendern die Signatur beim ersten Start ohnehin.
    try:
        import fe.computer as _comp
        for _o in sorted(glob.glob(_comp.DOS_MGL_MUSTER)):
            try:
                entry = ("dos:" + os.path.basename(_o),
                         int(os.path.getmtime(_o)))
            except OSError:
                continue
            sig.append(entry)
            per_syskey.setdefault("AO486", []).append(entry)
        # Build 334: der Amiga-Knoten ist anders gebaut (keine
        # AmigaVision-Liste mehr) - ein vorhandener Zwischenspeicher
        # haette die alten Ordner weiter gezeigt. Nur AMIGA wird dadurch
        # einmal neu gelesen, nicht alles.
        entry = ("amiga_form", 334)
        sig.append(entry)
        per_syskey.setdefault("AMIGA", []).append(entry)
        _inst = _comp.amigavision_installation()
        if _inst:
            # Build 333: die vom Amiga geschriebene Liste der Startnamen
            # (MiSTer:games_canonical.txt) gehoert mit in den
            # Fingerabdruck - sonst erschiene sie erst beim naechsten
            # vollen Neueinlesen.
            for _datei, _n in _comp.AMIGAVISION_LISTEN:
                try:
                    entry = ("agsstart:" + _datei, int(os.path.getmtime(
                        _comp.startnamen_datei(_datei))))
                except OSError:
                    continue
                sig.append(entry)
                per_syskey.setdefault("AMIGA", []).append(entry)
            for _datei, _n in _comp.AMIGAVISION_LISTEN:
                try:
                    entry = ("ags:" + _datei, int(os.path.getmtime(
                        os.path.join(_inst, "listings", _datei))))
                except OSError:
                    continue
                sig.append(entry)
                per_syskey.setdefault("AMIGA", []).append(entry)
    except Exception:                                    # noqa: BLE001
        pass
    sig.sort(key=_abdruck_ordnung)
    global _LETZTE_SIGNATUR_MIT_NAS
    _LETZTE_SIGNATUR_MIT_NAS = any(e[0].startswith("nas:") for e in sig)
    sig.extend(_abdruck_schalter())
    for sk in per_syskey:
        per_syskey[sk].sort(key=_abdruck_ordnung)
    _LETZTER_ABDRUCK[0] = per_syskey
    return sig, per_syskey

# Merker (siehe _maybe_rescan_for_late_mount() in frontend.py): enthielt
# die zuletzt verwendete Signatur bereits Eintraege von einer Netzwerk-
# Freigabe? Nur wenn NICHT, lohnt sich spaeter ein automatisches
# Nachziehen, sobald eine Freigabe auftaucht.
_LETZTE_SIGNATUR_MIT_NAS = False


def letzter_scan_hatte_nas():
    """True, wenn beim letzten Ermitteln der Spieleliste bereits Ordner
    von einer Netzwerk-Freigabe dabei waren."""
    return _LETZTE_SIGNATUR_MIT_NAS


# Welche ROM-Ordner beim letzten Einlesen ueberhaupt DA waren (nur die
# Kennungen, ohne Zeitstempel). Siehe ordner_sind_dazugekommen().
_LETZTE_ORDNER = set()

# Die Selbstsperre von ordner_sind_dazugekommen() - siehe dort.
DAZU_SPERRE = 8.0
_DAZU_BIS = 0.0
_DAZU_WERT = False

# NEU (Build 229): der Fingerabdruck wird NEBENHER gebildet.
#
# DER BEFUND DES NUTZERS: "ab und an wenn ich ordner und kategorien
# wechseln hab ich manchmal denn eindruck das es kleine haenger gibt."
# Im Bericht vom 03.10. steht dazu, Abschnitt J, Liste galerie:
#
#     20.9/Schritt  _games_signature > getmtime
#      0.6/Schritt  _games_signature > isdir
#
# Ueber 30 Schritte sind das rund 630 getmtime-Aufrufe. Abschnitt G
# nennt ein warmes os.stat mit 0,18 ms - also rund 110 ms, und zwar in
# EINEM einzigen Schritt. Das ist kein Rauschen, das ist genau der
# Haenger, den er beschreibt.
#
# WARUM AUSGERECHNET BEIM WECHSELN: der Aufrufer in frontend.py schiebt
# die Frage auf, solange eine Taste gehalten wird (_nav_active()). Sie
# laeuft also genau dann, wenn man AUFHOERT zu scrollen oder die
# Kategorie wechselt.
#
# Die Sperre von Build 224 war richtig, aber sie macht die Frage nur
# selten - nicht billig. Jetzt laeuft die Arbeit in einem eigenen
# Faden, und der Zeichenweg bekommt sofort die zuletzt bekannte
# Antwort. Die ist hoechstens acht Sekunden alt, und genau das stand
# schon bei Build 224 hier: es geht um ein Laufwerk, das ohnehin erst
# irgendwann auftaucht.
_DAZU_FADEN = None
_DAZU_SPERRE_OBJ = _threading.Lock()

# NACHGEMESSEN (Build 230): nebenher war nicht genug.
#
# Der Bericht vom 03.10., 10:43, mit Build 229: REST in der Galerie von
# 14,04 auf 6,83 ms - der Zeichenweg wartet also wirklich nicht mehr.
# ABER: "cover 1.91 (davon Karte 19.68 in 22 Zugriffen)", vorher 2,83 ms
# fuer dieselben 23 Zugriffe. Die Arbeit war nicht weg, sie lag jetzt
# NEBENAN - und streitet sich mit dem Zeichenweg um dieselbe SD-Karte.
# "20.8/Schritt _games_signature > getmtime" steht unveraendert da.
#
# Also der Blick in die Funktion statt noch eine Verlagerung, und dort
# steht der eigentliche Fehler schwarz auf weiss: die Frage lautet "ist
# ein Ordner DAZUGEKOMMEN", verglichen werden ueber _ordner_kennungen()
# nur die NAMEN - und trotzdem holt _games_signature() fuer jeden
# Systemordner jedes Basispfads einen Zeitstempel. Rund 630 stat-Aufrufe
# je Durchgang, deren Ergebnis anschliessend weggeworfen wird.
#
# Ein neuer Name kann aber nur auftauchen, wenn sich an einem BASISPFAD
# etwas getan hat: entweder ist einer aufgetaucht (die spaet angelaufene
# USB-Platte, um die es hier geht), oder in einem ist etwas angelegt
# worden - und das steht in seinem eigenen Zeitstempel. Das sind eine
# Handvoll stat-Aufrufe statt sechshundert. Erst wenn sich dort etwas
# geruehrt hat, lohnt der teure Durchgang.
_LETZTE_BASEN = ()


def _basen_merkmal():
    """Welche Basispfade gibt es, und wann wurden sie zuletzt angefasst?

    Eine Handvoll stat-Aufrufe - die billige Vorfrage zu
    ordner_sind_dazugekommen(). Ein Basispfad, den es nicht gibt, faellt
    weg; taucht er auf, ist das Merkmal allein dadurch ein anderes."""
    merkmal = []
    for base in fe.paths.GAMES_BASES:
        try:
            merkmal.append((base, int(os.path.getmtime(base))))
        except OSError:
            continue
    merkmal.sort()
    return tuple(merkmal)


def dazu_sperre_loesen():
    """Die Selbstsperre sofort aufheben.

    Zwei Aufrufer, und beide aus gutem Grund: nach einem echten
    Einlesen aendert sich _LETZTE_ORDNER, die gemerkte Antwort waere
    also auf eine andere Frage gegeben worden - und die Tests pruefen
    die Erkennung selbst, nicht die Sperre."""
    global _DAZU_BIS, _DAZU_WERT
    _DAZU_BIS = 0.0
    _DAZU_WERT = False


def dazu_fertig_abwarten(sekunden=5.0):
    """Auf einen laufenden Hintergrundfaden warten - NUR fuer Tests.

    Im Betrieb wartet niemand: der Zeichenweg nimmt die zuletzt
    bekannte Antwort. Ein Test, der die ERKENNUNG prueft, braucht aber
    ein Ergebnis und keine Zusage."""
    faden = _DAZU_FADEN
    if faden is not None and faden.is_alive():
        faden.join(sekunden)
    return faden is None or not faden.is_alive()


def _dazu_nachsehen():
    """Der Fingerabdruck - laeuft im Hintergrundfaden.

    _games_signature() setzt _LETZTE_SIGNATUR_MIT_NAS als Nebenwirkung.
    Diese Abfrage hier ist aber nur eine ZWISCHENDURCH-Frage und darf
    den Merker des letzten echten Einlesens nicht ueberschreiben -
    sonst haette letzter_scan_hatte_nas() nach dem ersten Aufruf eine
    andere Bedeutung als sein Name sagt."""
    global _DAZU_WERT, _LETZTE_SIGNATUR_MIT_NAS
    merker = _LETZTE_SIGNATUR_MIT_NAS
    try:
        sig, _per = _games_signature()
    except Exception:                                    # noqa: BLE001
        return
    finally:
        _LETZTE_SIGNATUR_MIT_NAS = merker
    # EINE Zuweisung, und zwar die letzte: wer die Antwort liest,
    # bekommt entweder die alte oder die neue, nie etwas dazwischen.
    _DAZU_WERT = bool(_ordner_kennungen(sig) - _LETZTE_ORDNER)


def ordner_sind_dazugekommen():
    """Gibt es JETZT Spieleordner, die es beim letzten Einlesen noch
    nicht gab?

    NEUES FEATURE (Build 117, Nutzer-Rueckmeldung: "ich habe mal eine
    andere USB-Festplatte angeschlossen, die startet wohl etwas
    langsamer - also wird bei jedem Frontendstart versucht, die
    Spieleliste neu aufzubauen, und ich muss immer erst unter Wartung
    von Hand neu einlesen").

    Fuer genau dieses Problem gab es schon ein Sicherheitsnetz
    (_maybe_rescan_for_late_mount() in frontend.py) - es hat aber nur
    nach NETZLAUFWERKEN gesehen, weil es fuer einen NAS-Nutzer gebaut
    wurde. Eine langsam anlaufende USB-Platte fiel durchs Raster,
    obwohl es dasselbe Problem ist: beim Scan war der Ordner noch nicht
    da, kurz darauf schon.

    Bewusst NUR "dazugekommen", nicht "veraendert": ein veraenderter
    Zeitstempel passiert im Alltag staendig (ein gestartetes Spiel
    reicht) und wuerde das Netz in einen Dauerscanner verwandeln. Ein
    Ordner, den es vorher GAR NICHT gab, ist dagegen genau das Signal,
    auf das es ankommt.

    Der Aufruf kostet dasselbe wie der Fingerabdruck beim Start: ein
    os.path.isdir() je Basispfad und Systemordner, keine Tiefensuche."""
    global _LETZTE_SIGNATUR_MIT_NAS, _DAZU_BIS, _DAZU_WERT
    if not _LETZTE_ORDNER:
        return False        # noch gar nicht eingelesen - nichts zu vergleichen
    # EIGENE SPERRE, unabhaengig vom Aufrufer (Build 224).
    #
    # Der Aufrufer in frontend.py drosselt diese Frage bereits auf alle
    # acht Sekunden - und trotzdem stand im Bericht des Nutzers vom
    # 02.10. in Abschnitt J "20,9/Schritt _games_signature > getmtime",
    # also rund ein kompletter Durchlauf JE SCROLLSCHRITT. Woran die
    # Drosselung dort vorbeigeht, liess sich hier nicht nachstellen (der
    # Pruefstand friert die Uhr ein, siehe tools/_harness.py).
    #
    # Statt weiter zu raten, sperrt die Funktion sich jetzt SELBST: wer
    # auch immer sie ruft, bekommt innerhalb von acht Sekunden dieselbe
    # Antwort ohne einen einzigen Zugriff auf die Karte. Das ist genau
    # die Zusicherung, die der Zeichenweg braucht, und sie haengt nicht
    # mehr daran, dass eine zweite Stelle richtig zaehlt.
    #
    # Die Frage lautet "ist ein Ordner DAZUGEKOMMEN" - eine Antwort, die
    # acht Sekunden alt ist, war noch nie ein Problem: es geht um ein
    # Laufwerk, das ohnehin irgendwann auftaucht.
    jetzt = time.monotonic()
    if jetzt < _DAZU_BIS:
        return _DAZU_WERT
    _DAZU_BIS = jetzt + DAZU_SPERRE
    # DIE BILLIGE VORFRAGE (Build 230): hat sich an den Basispfaden
    # ueberhaupt etwas geruehrt? Wenn nicht, kann kein Ordner
    # dazugekommen sein - und der teure Durchgang entfaellt ganz. Siehe
    # den Block bei _basen_merkmal(): das sind eine Handvoll
    # stat-Aufrufe statt rund sechshundert.
    try:
        if _basen_merkmal() == _LETZTE_BASEN:
            return _DAZU_WERT
    except Exception:                                    # noqa: BLE001
        return _DAZU_WERT
    # GEAENDERT (Build 229): hier wird nichts mehr GERECHNET, hier wird
    # nur angestossen. Der Aufrufer sitzt im Zeichenweg und bekommt die
    # zuletzt bekannte Antwort - siehe den Block bei _DAZU_FADEN.
    global _DAZU_FADEN
    with _DAZU_SPERRE_OBJ:
        if _DAZU_FADEN is None or not _DAZU_FADEN.is_alive():
            _DAZU_FADEN = _threading.Thread(target=_dazu_nachsehen,
                                            name="dragend-ordnerblick",
                                            daemon=True)
            try:
                _DAZU_FADEN.start()
            except RuntimeError:
                # Kein Faden mehr zu haben ist kein Grund, das Frontend
                # aufzuhalten - dann eben beim naechsten Mal.
                _DAZU_FADEN = None
    return _DAZU_WERT


def _ordner_kennungen(sig):
    """Nur die Ort-Kennungen aus einem Fingerabdruck, ohne Zeitstempel
    und ohne die __-Sondereintraege."""
    return set(e[0] for e in sig
               if ":" in e[0] and not e[0].startswith(("__", TIEF_KENNUNG)))


def ordner_jetzt():
    """Die Ort-Kennungen der Systemordner, die es GERADE gibt ("usb:SNES",
    Build 442, fuer fe/aufraeumen.py)."""
    return _ordner_kennungen(_games_signature()[0])


def ordner_zuletzt():
    """Dasselbe vom letzten Einlesen - ohne die Karte zu fragen."""
    return set(_LETZTE_ORDNER)


def ordner_merken(sig):
    """Festhalten, welche Ordner beim jetzt verwendeten Einlesen da
    waren - Grundlage fuer ordner_sind_dazugekommen()."""
    global _LETZTE_ORDNER, _LETZTE_BASEN
    _LETZTE_ORDNER = _ordner_kennungen(sig)
    # Build 230: dieselbe Momentaufnahme fuer die billige Vorfrage -
    # beide muessen vom selben Zeitpunkt stammen, sonst vergleicht die
    # eine Haelfte mit einem Stand, den die andere nie gesehen hat.
    _LETZTE_BASEN = _basen_merkmal()
    # Die Vergleichsgrundlage ist eine andere - was eben gemerkt wurde,
    # war die Antwort auf eine andere Frage (Build 224).
    dazu_sperre_loesen()


def _netz_mountpunkte():
    """Alle aktuell eingehaengten Netzwerk-Freigaben (CIFS/NFS) als Liste
    von Einhaengepunkten. Ein Lesevorgang auf /proc/mounts - kostet
    praktisch nichts und ist die einzige zuverlaessige Auskunft darueber,
    ob ein Pfad ueber das Netz kommt oder von der Karte."""
    punkte = []
    try:
        with open("/proc/mounts") as f:
            for line in f:
                teile = line.split()
                if len(teile) >= 3 and teile[2] in (
                        "cifs", "smb3", "smbfs", "nfs", "nfs4"):
                    punkte.append(teile[1].replace("\\040", " "))
    except OSError:
        pass
    return punkte


def _sig_expects(sig, praefix):
    """True, wenn eine Signatur mindestens einen Eintrag mit dieser
    Ortskennung enthaelt."""
    return any(entry[0].startswith(praefix) for entry in sig)


def _wait_for_nas_mount(max_wait=60.0, poll=0.5):
    """Auf eine Netzwerk-Freigabe warten.

    Bewusst UNABHAENGIG von der Option "Beim Start auf NAS/Netzwerk
    warten": diese Funktion wird nur aufgerufen, wenn der Cache selbst
    beweist, dass zuletzt Spiele von einer Freigabe gelesen wurden.
    Dann ist Warten keine Vermutung mehr, sondern die richtige Antwort -
    genau dieselbe Ueberlegung wie beim USB-Zweig, der ebenfalls ohne
    Option auskommt.

    Wartet nicht nur auf die Einhaengung selbst, sondern danach noch auf
    einen stabilen Ordnerinhalt: eine frisch eingehaengte Freigabe kann
    einen Moment lang leer erscheinen.
    """
    t0 = time.monotonic()
    while not _has_network_mount():
        if time.monotonic() - t0 >= max_wait:
            LOG("_wait_for_nas_mount: keine Freigabe nach %.0fs - "
                "fahre trotzdem fort" % max_wait)
            return False
        time.sleep(poll)
    fe.paths.GAMES_BASES = fe.paths._discover_games_bases()
    letzte = None
    while time.monotonic() - t0 < max_wait:
        netz = _netz_mountpunkte()
        jetzt = []
        for base in fe.paths.GAMES_BASES:
            if not any(base == mp or base.startswith(mp.rstrip("/") + "/")
                       for mp in netz):
                continue
            try:
                jetzt.append((base, len(os.listdir(base))))
            except OSError:
                jetzt.append((base, -1))
        if jetzt and jetzt == letzte:
            LOG("_wait_for_nas_mount: Freigabe da und stabil nach %.1fs"
                % (time.monotonic() - t0))
            return True
        letzte = jetzt
        time.sleep(poll)
        fe.paths.GAMES_BASES = fe.paths._discover_games_bases()
    LOG("_wait_for_nas_mount: Zeitlimit (%.0fs) erreicht" % max_wait)
    return False


def _sig_expects_usb(sig):
    """True, wenn eine Signatur mindestens einen USB-Ordner enthaelt -
    genutzt, um zu entscheiden, ob sich das Warten auf einen USB-Mount
    ueberhaupt lohnt (siehe scan_games())."""
    return any(entry[0].startswith("usb:") for entry in sig)

# Wie lange beim KALTSTART auf eine USB-Platte gewartet wird, von der
# der Cache weiss, dass dort Spiele liegen. Grosszuegig, weil die
# Alternative teurer ist: ein kompletter Scan ohne die Platte, und kurz
# darauf der automatische zweite mit ihr (siehe scan_games()). Im
# Regelfall - Platte rechtzeitig oben - wird hier keine einzige Sekunde
# gewartet, weil der Zweig gar nicht betreten wird.
USB_WARTEN_KALTSTART = 45.0


def _wait_for_usb_stable(max_wait=10.0, poll=0.5, min_wait_if_none=3.0):
    """Kurz warten, falls USB-Laufwerke gerade erst einhaengen - nur
    relevant fuer den (seltenen) tatsaechlichen Scan-Fall, verzoegert
    NICHT den schnellen Cache-Treffer-Normalfall.

    Prueft nicht nur, OB der Mountpunkt existiert (das kann bei einer
    langsam hochlaufenden Festplatte schon der Fall sein, WAEHREND die
    Dateiliste dahinter noch nachzieht) - sondern die tatsaechliche
    Anzahl an Eintraegen in jedem USB-Basisordner (os.listdir). Erst
    wenn sich diese Anzahl zwischen zwei Abfragen nicht mehr aendert,
    gilt das Laufwerk als wirklich fertig eingehaengt.

    Rueckgabe (v1.53): drei moegliche Zustaende, damit der Aufrufer
    weiss, ob das Ergebnis vertrauenswuerdig genug zum Zwischen-
    speichern ist:
    - True  = mindestens ein USB-Pfad gefunden UND stabil - Ergebnis
      vollstaendig, cachen ist sicher.
    - None  = ueberhaupt kein USB im Spiel (Setup ohne USB-Laufwerk) -
      Ergebnis vollstaendig, cachen ist sicher.
    - False = ein USB-Mountpunkt wurde gesehen, ist aber bis zum
      Zeitlimit nicht stabil geworden - das Scan-Ergebnis KOENNTE
      unvollstaendig sein, cachen ist NICHT sicher (siehe scan_games()).

    Hintergrund: seit v1.48 passiert der Bildschirmwechsel VOR dem
    Scan (behebt das Haengenbleiben im MiSTer-OSD) - das aendert aber
    nichts daran, WANN der Scan selbst startet. Laeuft er, bevor ein
    USB-Laufwerk nach einem Kaltstart wirklich fertig eingehaengt ist,
    fehlen dessen Spiele im Ergebnis."""
    usb_candidates = [b for b in fe.paths.GAMES_BASES if "/media/usb" in b]
    if not usb_candidates:
        return None

    def snapshot():
        found = False
        total = 0
        for b in usb_candidates:
            if os.path.isdir(b):
                found = True
                try:
                    total += len(os.listdir(b))
                except OSError:
                    pass
        return found, total

    t0 = time.monotonic()
    last_total = None
    stable_streak = 0
    while True:
        elapsed = time.monotonic() - t0
        found, total = snapshot()
        if elapsed >= max_wait:
            LOG("_wait_for_usb_stable: Zeitlimit (%.1fs) erreicht, fahre trotzdem fort"
               % max_wait)
            # Beim Zeitlimit unterscheiden: ist ueberhaupt ein
            # Mountpunkt da? Wenn ja, ist er evtl. nur noch nicht
            # stabil - trotzdem unsicher, also nicht cachen (False).
            # Wenn gar keiner kam, ist es ein Setup ohne USB (None).
            return False if found else None
        # BUGFIX (Nutzer-Rueckmeldung): ein durchgehend LEERER, aber
        # STABILER Ordner (Anzahl bleibt bei 0) wurde bisher NIE als
        # stabil erkannt, weil "has_content" das ausdruecklich
        # voraussetzte - nur ein durchgehend GEFUELLTER Ordner konnte
        # jemals "stabil" werden. MiSTer legt aber haeufig leere
        # /media/usb0, /media/usb1 usw. als Platzhalter an, VOELLIG
        # unabhaengig davon, ob dort tatsaechlich ein USB-Laufwerk
        # angeschlossen ist. Bei so einem Setup blieb die Anzahl immer
        # bei 0, "stable_streak" wurde nie hochgezaehlt, das Zeitlimit
        # wurde dadurch IMMER erreicht - das Scan-Ergebnis wurde NIE
        # gecacht, die Spieleliste wurde bei JEDEM Start komplett neu
        # gescannt. Jetzt zaehlt auch eine durchgehend stabile Null als
        # stabil (mit etwas mehr Vorsicht: doppelt so viele
        # aufeinanderfolgende Abfragen wie bei echtem Inhalt, damit ein
        # Laufwerk, das gerade erst zu befuellen beginnt, nicht zu
        # frueh faelschlich als "leer und fertig" gilt).
        if total == last_total:
            stable_streak += 1
            required = 2 if total > 0 else 4
            if stable_streak >= required:
                LOG("_wait_for_usb_stable: USB-Inhalt stabil (%d Eintraege) nach %.1fs"
                   % (total, elapsed))
                return True if total > 0 else None
        else:
            stable_streak = 0
        if not found and elapsed >= min_wait_if_none:
            return None
        last_total = total
        time.sleep(poll)

# ----------------------------------------------------------------------------
# NETZWERK/NAS-WARTEOPTION (Nutzerwunsch): liegen die ROMs auf einem
# Netzlaufwerk (NAS, ueber CIFS/SMB oder NFS eingebunden - MiSTer haengt
# das typischerweise unter /media/fat/cifs ein bzw. blendet es direkt in
# die games-Ordner ein, siehe cifs_mount.sh), kann der Scan starten,
# BEVOR die Verbindung wirklich steht - das Ergebnis (leer oder
# unvollstaendig) wuerde dann sogar dauerhaft gecacht werden. Standard
# AUS (die meisten Nutzer haben SD-Karte/USB, fuer die das nur unnoetig
# verzoegern wuerde) - NUR fuer NAS-Nutzer per Option einschaltbar.
NETWORK_WAIT_FILE = "/media/fat/frontend/network_wait"

# NEU (Nutzer-Rueckmeldung: "Option 'wait for Network' habe ich gesetzt,
# kein Effekt. Besser waere hier eher, zu pruefen, ob im Autostart
# ueberhaupt ein Cifs_Mount konfiguriert ist - dann spart man sich den
# haendischen Eingriff"): MiSTers eigener Autostart-Mechanismus haengt
# ALLE Zeilen in user-startup.sh beim Booten aus - typischerweise auch
# den Aufruf eines cifs_mount.sh o.ae. Steht dort tatsaechlich ein
# CIFS-Bezug drin, ist ziemlich sicher ein NAS im Spiel, OHNE dass der
# Nutzer das erst manuell im Frontend-Menue nachtragen muesste.
USER_STARTUP_FILE = "/media/fat/linux/user-startup.sh"

def _autostart_has_cifs_entry():
    """True, wenn user-startup.sh eine (nicht auskommentierte) Zeile
    mit einem CIFS-Bezug enthaelt (z.B. ein Aufruf von cifs_mount.sh) -
    reines Textmuster, absichtlich simpel/tolerant gehalten (keine
    Annahme ueber den genauen Skriptnamen), damit auch abweichend
    benannte eigene Mount-Skripte erkannt werden. Fehlt die Datei oder
    ist sie nicht lesbar, wird sicherheitshalber NEIN angenommen (wie
    bisher - kein Verhalten fuer den ganz ueberwiegenden Regelfall ohne
    NAS aendert sich dadurch)."""
    try:
        # Build 339: errors="replace" - ein Kommentar mit Umlaut in
        # latin-1 warf sonst UnicodeDecodeError (kein OSError) beim Start.
        with open(USER_STARTUP_FILE, encoding="utf-8", errors="replace") as f:
            for line in f:
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                if "cifs" in stripped.lower():
                    return True
    except OSError:
        pass
    return False

def network_wait_enabled():
    """Liest die Einstellung "beim Start auf Netzwerk/NAS warten".

    NEU: wurde die Option noch NIE von Hand gesetzt (Datei fehlt ganz),
    wird nicht mehr stur NEIN angenommen, sondern automatisch anhand
    von _autostart_has_cifs_entry() entschieden - steht dort ein
    CIFS-Mount im Autostart, ist die Wartezeit von Anfang an sinnvoll
    aktiv, ganz ohne manuellen Eingriff im Menue. Eine einmal explizit
    getroffene Nutzerentscheidung (Datei vorhanden, "yes"/"no") hat
    IMMER Vorrang vor dieser automatischen Erkennung - siehe auch
    network_wait_is_auto() fuer den entsprechenden Menue-Hinweis."""
    try:
        with open(NETWORK_WAIT_FILE) as f:
            return f.read().strip().lower() in ("yes", "1", "ja", "true")
    except OSError:
        return _autostart_has_cifs_entry()

def network_wait_is_auto():
    """True, wenn die Warteoption (noch) nicht von Hand gesetzt wurde,
    ihr aktueller AN/AUS-Stand also rein automatisch (ueber
    _autostart_has_cifs_entry()) zustande kommt - nur fuer einen
    kleinen "(automatisch erkannt)"-Hinweis im Menue gedacht, damit ein
    von selbst aktiviertes "AN" niemanden verwirrt."""
    return not os.path.exists(NETWORK_WAIT_FILE)

def save_network_wait(enabled):
    try:
        os.makedirs(os.path.dirname(NETWORK_WAIT_FILE), exist_ok=True)
        with ATOMAR.datei(NETWORK_WAIT_FILE) as f:
            f.write("yes" if enabled else "no")
    except OSError:
        pass

def _has_network_mount():
    """True, wenn eine Netzwerk-Freigabe (CIFS/NFS) gemountet ist - das
    eigentliche Signal, dass das NAS jetzt wirklich da ist. Uebernommener
    Vorschlag - siehe _wait_for_network_ready()."""
    try:
        with open("/proc/mounts") as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 3 and parts[2] in (
                        "cifs", "smb3", "smbfs", "nfs", "nfs4"):
                    return True
    except OSError:
        pass
    return False

def _wait_for_network_ready(max_wait=45.0, poll=0.5):
    """NUR aktiv, wenn network_wait_enabled() - sonst sofortige
    Rueckkehr (kein Einfluss auf den ganz ueberwiegenden Regelfall SD-
    Karte/USB).

    ERWEITERT (uebernommener Vorschlag - loest eine Luecke der
    urspruenglichen Fassung): die vorherige Version wartete nur auf
    "irgendeine Netzwerkverbindung" und dann auf einen stabilen Inhalt
    von GAMES_BASES - GAMES_BASES war aber beim Modul-Import bereits
    (leer) eingefroren, BEVOR das NAS ueberhaupt gemountet war, und ein
    schon stabiler, aber rein LOKALER Ordner (nur Cores, kein NAS)
    konnte das Warten faelschlich vorzeitig beenden lassen. Jetzt wird
    zusaetzlich echt geprueft, ob eine CIFS/NFS-Freigabe TATSAECHLICH
    gemountet ist (_has_network_mount()) - erst NACHDEM das gesehen
    wurde, zaehlt ein stabiler Inhalt. GAMES_BASES wird ausserdem bei
    jeder Pruefung sowie am Ende neu ermittelt (_discover_games_bases()),
    damit ein erst waehrend der Wartezeit erscheinendes NAS-Mount auch
    tatsaechlich erfasst wird."""
    if not network_wait_enabled():
        return
    t0 = time.monotonic()
    while not _has_network():
        if time.monotonic() - t0 >= max_wait:
            LOG("_wait_for_network_ready: keine Netzwerkverbindung nach %.0fs - fahre trotzdem fort"
               % max_wait)
            fe.paths.GAMES_BASES = fe.paths._discover_games_bases()
            return
        time.sleep(poll)

    def snapshot():
        # Wurzeln JEDES Mal neu ermitteln - erfasst ein erst jetzt
        # erscheinendes NFS/CIFS-Mount (GAMES_BASES ist eingefroren).
        total = 0
        for b in fe.paths._discover_games_bases():
            if os.path.isdir(b):
                try:
                    total += len(os.listdir(b))
                except OSError:
                    pass
        return total

    last_total = None
    stable_streak = 0
    saw_mount = False
    while True:
        elapsed = time.monotonic() - t0
        if elapsed >= max_wait:
            LOG("_wait_for_network_ready: Zeitlimit (%.0fs) erreicht, fahre trotzdem fort"
               % max_wait)
            break
        if _has_network_mount():
            saw_mount = True
        total = snapshot()
        # Erst als fertig gelten, wenn das NAS-Mount GESEHEN wurde - sonst
        # bricht der schon stabile LOKALE Ordner (nur Cores) das Warten ab,
        # bevor das NAS ueberhaupt gemountet ist.
        if saw_mount and total == last_total:
            stable_streak += 1
            required = 2 if total > 0 else 4   # bei leer vorsichtiger, siehe _wait_for_usb_stable()
            if stable_streak >= required:
                LOG("_wait_for_network_ready: NAS gemountet, Inhalt stabil (%d Eintraege) nach %.1fs"
                   % (total, elapsed))
                break
        else:
            stable_streak = 0
        last_total = total
        time.sleep(poll)
    fe.paths.GAMES_BASES = fe.paths._discover_games_bases()

# ---------------------------------------------------------------------------
# BUILD 303: DAS EINLESEN WAEHREND DER F9-FRIST ERLEDIGEN
# ---------------------------------------------------------------------------
# DER BEFUND, aus Abschnitt A seines Berichts (Bench 17):
#
#     F9 eingespeist                   218 ms   12 %
#     Erstes Bild gerechnet            153 ms    8 %
#     Restfrist fuer MiSTer abgewartet 247 ms   14 %
#     davon scan_games()               538 ms   29 %
#     Start bis Kategorien bereit     1825 ms
#
# 218 + 247 = 465 ms, in denen das Frontend NICHTS tut. Es sind
# time.sleep()-Aufrufe: 0,1 s vor der F9-Injektion, zweimal 0,05 s
# darin, und der Rest der 0,4-Sekunden-Frist danach. Daneben steht der
# groesste Einzelposten des ganzen Starts mit 538 ms.
#
# DAS IST GENAU DAS MUSTER AUS BUILD 292, eine Etage hoeher. Dort
# wanderte die Vignetten-Rechnung (153 ms) in die Frist; die Zusage
# lautet "zwischen dem F9 und dem Wiederergreifen der Eingabegeraete
# liegen 0,4 s" und sagt nicht, dass wir dabei untaetig sein muessen.
# Hier wandert das Einlesen hinein - und weil Schlafen die GIL
# freigibt, laeuft der Faden in diesen 465 ms wirklich.
#
# WARUM NUR DER SCHNELLE WEG, und das ist die ganze Vorsicht dieses
# Stuecks: scan_games() hat zwei Gesichter. Passt der Fingerabdruck,
# ist es reine Dateiarbeit - Signatur bilden, Kopf lesen, Baeume
# entpacken. Passt er nicht, WARTET es auf USB oder NAS und ZEICHNET
# dabei (warte_cb, progress_cb). Zeichnen aus einem Faden, waehrend der
# Hauptfaden die Konsole uebernimmt und das erste Bild noch nicht steht,
# waere genau die Sorte Fehler, die man nicht mehr findet.
#
# Deshalb gibt dieser Vorlauf beim ersten Zweifel AUF: stimmt die
# Signatur nicht, liefert er nichts und veraendert nichts, und der
# normale Aufruf macht alles wie bisher - mit seinen Rueckmeldungen,
# seinem Warten, seinem Fortschrittsbalken.
#
# UND ER BEHAUPTET NICHTS. Wie lange der Hauptfaden am Ende noch auf
# ihn warten musste, wird gemessen (vorladen_stand()) und steht im
# Startprotokoll. Steht dort eine grosse Zahl, hat die Ueberlappung
# nicht funktioniert - dann ist das zu sehen und nicht zu glauben.
#
# BUILD 461: ERST ZEIGEN, DANN PRUEFEN.
#
# Gemessen beim Nutzer nach dem Einschalten: "davon scan_games() 1564 ms",
# trotz Vorlauf. Der Fingerabdruck fragt jeden moeglichen Systemordner auf
# jedem Laufwerk nach seiner Zeit, und direkt nach dem Einschalten steht
# davon nichts im Speicher. Die gemerkte Liste selbst ist schnell gelesen.
#
# Deshalb liest der Vorlauf jetzt ZUERST die Liste und gibt sie heraus. Der
# Fingerabdruck laeuft im selben Faden weiter. Stimmt er (der Normalfall),
# war sie richtig. Stimmt er nicht, wird in der naechsten Ruhe nachgelesen
# (vorlauf_veraltet(), Frontend._vorlauf_nachher()) - nur die geaenderten
# Systeme, wie sonst auch.
#
# NUR WENN ALLE LAUFWERKE DA SIND, die in der gemerkten Liste vorkommen
# (_gemerktes_brauchbar()). Fehlt die USB-Platte oder das NAS noch, bleibt alles
# wie vorher: warten, bis es klar ist. Sonst staende eine Liste da, deren
# Spiele sich nicht starten lassen.
_VORLADEN = {"faden": None, "ergebnis": None, "warten": 0.0,
             "dauer": 0.0, "grund": "nicht angestossen",
             "gemerkt": None, "weiter": threading.Event()}
# Der Faden, der noch prueft, waehrend die Liste schon benutzt wird
_PRUEFUNG = {"faden": None, "sig": None, "passt": None}


def _gemerktes_brauchbar(sig):
    """Darf die gemerkte Liste schon vor der Pruefung gezeigt werden?

    Nur mit derselben Fassung und denselben Schaltern - nach einem Update
    oder einem umgelegten Filter waere sie sicher falsch - und nur, wenn es
    zu jeder Art von Laufwerk darin gerade einen Spiele-Ordner gibt."""
    if [tuple(e) for e in sig if e[0].startswith("__")] \
            != _abdruck_schalter():
        return False
    netz = _netz_mountpunkte()
    da = set(_ortskennung(base, netz) for base in fe.paths.GAMES_BASES
             if os.path.isdir(base))
    return all(art in da for art in ("usb:", "fat:", "nas:")
               if _sig_expects(sig, art))


def pruefung_abwarten():
    """Laeuft die Pruefung noch, auf sie warten - bevor jemand anderes den
    Fingerabdruck bildet oder die Liste aendert."""
    faden = _PRUEFUNG["faden"]
    if faden is not None:
        faden.join()
        _PRUEFUNG["faden"] = None


def vorlauf_laeuft():
    """Wird die beim Start gezeigte Liste gerade noch geprueft?"""
    faden = _PRUEFUNG["faden"]
    return faden is not None and faden.is_alive()


def vorlauf_geprueft():
    """None: nichts zu pruefen oder noch nicht fertig. True: die beim Start
    gezeigte Liste stimmt. False: es hat sich etwas geaendert."""
    return None if vorlauf_laeuft() else _PRUEFUNG["passt"]


def vorlauf_veraltet():
    """Gilt noch die beim Start gezeigte Liste, obwohl sie nicht stimmt?
    (Der ROM-Waechter kann schneller gewesen sein.)"""
    return (vorlauf_geprueft() is False
            and _SPEICHER["sig"] == _PRUEFUNG["sig"])


def scan_games_vorladen():
    """Das Einlesen in einem Faden anstossen - nur der schnelle Weg.

    Mehrfachaufrufe sind harmlos: der zweite sieht den Faden und tut
    nichts."""
    if _VORLADEN["faden"] is not None:
        return
    _VORLADEN["ergebnis"] = _VORLADEN["gemerkt"] = None
    _VORLADEN["grund"] = "laeuft"
    _VORLADEN["weiter"].clear()
    _PRUEFUNG.update(faden=None, sig=None, passt=None)

    def _arbeit():
        t0 = time.monotonic()
        try:
            cats = None
            cached_sig, cached_per, data = _cache_kopf_lesen()
            if (cached_sig is not None and cached_per
                    and _gemerktes_brauchbar(cached_sig)):
                cats = _cache_systeme_lesen(data)
                _VORLADEN["gemerkt"] = (cached_sig, cached_per, cats)
                _VORLADEN["weiter"].set()
            t1 = time.monotonic()
            sig, _per = _games_signature()
            LOG("Vorlauf der Spieleliste: gemerkte Liste %.0f ms, "
                "Fingerabdruck %.0f ms, %s"
                % ((t1 - t0) * 1000.0, (time.monotonic() - t1) * 1000.0,
                   "passt" if sig == cached_sig else "passt nicht"))
            _PRUEFUNG["passt"] = cached_sig == sig
            if cached_sig != sig:
                # DER LANGSAME WEG GEHOERT NICHT HIERHER - siehe oben.
                _VORLADEN["grund"] = "Fingerabdruck passt nicht"
                return
            if cats is None:
                cats = _cache_systeme_lesen(data)
            _VORLADEN["ergebnis"] = (sig, cats)
            _VORLADEN["grund"] = "aus dem Cache vorgeladen"
        except (OSError, ValueError, KeyError, IndexError, TypeError,
                pickle.UnpicklingError, EOFError, AttributeError) as e:
            # GENAU DIE LISTE, die scan_games() selbst auffaengt - ein
            # beschaedigter Cache darf den Start nicht kosten, und der
            # normale Aufruf behandelt ihn gleich danach richtig.
            _VORLADEN["grund"] = "abgebrochen (%s)" % type(e).__name__
        finally:
            _VORLADEN["dauer"] = time.monotonic() - t0
            _VORLADEN["weiter"].set()

    faden = threading.Thread(target=_arbeit, name="scan-vorladen",
                             daemon=True)
    _VORLADEN["faden"] = faden
    faden.start()


def _vorgeladenes_holen(gemerkt_reicht=False):
    """Auf den Vorlauf warten und sein Ergebnis nehmen (oder None).

    Gewartet wird AUCH, wenn das Ergebnis gar nicht gebraucht wird
    (force=True): _games_signature() schreibt eine Modulvariable, und
    zwei Schreiber zur gleichen Zeit sind eine Frage, die man sich
    nicht stellen muss, wenn man einmal wartet.

    gemerkt_reicht (Build 461): die gemerkte Liste nehmen, sobald sie da
    ist, und den Fingerabdruck nebenher zu Ende bilden lassen."""
    global _LETZTE_SIGNATUR_MIT_NAS
    faden = _VORLADEN["faden"]
    if faden is None:
        return None
    t0 = time.monotonic()
    if gemerkt_reicht:
        while faden.is_alive() and not _VORLADEN["weiter"].wait(0.05):
            pass
        if faden.is_alive() and _VORLADEN["gemerkt"] is not None:
            sig, per, cats = _VORLADEN["gemerkt"]
            _VORLADEN["warten"] = time.monotonic() - t0
            _VORLADEN["grund"] = "gemerkte Liste, geprueft wird nebenher"
            _VORLADEN["faden"] = _VORLADEN["gemerkt"] = None
            _PRUEFUNG.update(faden=faden, sig=sig)
            # was sonst _games_signature() hinterlaesst
            _LETZTER_ABDRUCK[0] = per
            _LETZTE_SIGNATUR_MIT_NAS = _sig_expects(sig, "nas:")
            return sig, cats
    faden.join()
    _VORLADEN["warten"] = time.monotonic() - t0
    _VORLADEN["faden"] = None
    erg = _VORLADEN["ergebnis"]
    _VORLADEN["ergebnis"] = _VORLADEN["gemerkt"] = None
    return erg


def vorladen_stand():
    """(Grund, Dauer des Vorlaufs, Restwartezeit des Hauptfadens).

    Die dritte Zahl ist die ehrliche: sie sagt, wieviel von dem
    Einlesen die Frist NICHT geschluckt hat."""
    return (_VORLADEN["grund"], _VORLADEN["dauer"], _VORLADEN["warten"])


def rom_wurzeln():
    """[(Ordner, Systemkey), ...] - die Systemordner, die es gerade gibt,
    auf allen Spiele-Wurzeln (Karte, USB, Netz). Dieselben Ordner wie in
    _games_signature(), ohne deren Zeitstempel (Build 361, fuer den
    ROM-Waechter: welcher Ordner gehoert zu welchem System?)."""
    raus = []
    for base in fe.paths.GAMES_BASES:
        if not os.path.isdir(base):
            continue
        for eintrag in list(GAME_SYSTEMS) + list(OPTIONAL_GAME_SYSTEMS):
            sk, folders = eintrag[1], eintrag[2]
            for folder in folders:
                root = os.path.join(base, folder)
                if os.path.isdir(root):
                    raus.append((root, sk))
    return raus


def system_zu_pfad(pfad, wurzeln):
    """Der Systemkey, zu dem ein Pfad gehoert - ueber den laengsten
    passenden Systemordner. None, wenn keiner passt."""
    pfad = os.path.normpath(pfad)
    best, best_len = None, -1
    for root, sk in wurzeln:
        r = os.path.normpath(root)
        if (pfad == r or pfad.startswith(r + os.sep)) and len(r) > best_len:
            best, best_len = sk, len(r)
    return best


def _scan_games_innen(force=False, progress_cb=None, warte_cb=None,
                      erzwingen=None):
    """ROM-Listen laden - aus dem Cache, wenn er noch passt.
    progress_cb(i, total, name): wird NUR beim tatsaechlichen Scannen
    von der Platte aufgerufen (nicht beim schnellen Cache-Treffer) -
    normale Boots (Cache passt) bleiben also unveraendert schnell,
    nur der seltene "erster Start"/"ROMs geaendert"-Fall zeigt Fortschritt.

    PERFORMANCE (Nutzerwunsch: "performance-technisch noch was
    rausholen"): Cache-Datei laeuft seit hier auf Pickle statt JSON -
    bei einer grossen Sammlung (getestet mit ~4700 Spielen, angelehnt
    an eine echte Nutzer-Sammlung) ca. 9x schnelleres Schreiben, ca.
    2.7x schnelleres Lesen, UND kleinere Datei. Pickle erhaelt Tupel
    nativ, dadurch entfaellt zusaetzlich der komplette Umweg ueber eine
    Umwandlung Tupel<->Liste fuer JEDES einzelne Spiel - das war selbst
    schon ein spuerbarer Teil der Kosten, nicht nur die Serialisierung.

    NEU (Phase 2, Nutzerwunsch "ROM-Index/inkrementelles Scannen"):
    passt die flache Signatur NICHT mehr komplett (z.B. weil ein
    einziges neues NES-ROM dazukam), wird NICHT mehr zwangslaeufig
    ALLES neu gescannt. Stattdessen wird per-System verglichen -
    NUR die tatsaechlich veraenderten Systeme werden von der Platte
    gelesen, alle anderen unveraendert aus dem alten Cache
    uebernommen. Bei einer grossen Sammlung mit vielen Systemen kann
    das den seltenen 'ROMs geaendert'-Fall deutlich beschleunigen -
    ohne die bewusste Entscheidung von v1.32 anzutasten (siehe
    _games_signature()): es wird weiterhin NUR die oberste Ebene
    geprueft, kein tieferer Ordnerbaum zusaetzlich durchlaufen, um
    diese Entscheidung zu treffen.

    erzwingen (Build 361): eine Menge von Systemkeys, die NEU gelesen
    werden, auch wenn ihr Fingerabdruck gleich geblieben ist - der
    ROM-Waechter hat eine Aenderung in einem UNTERORDNER gesehen
    (inotify oder der geoeffnete Ordner), und die aendert die oberste
    Ebene nicht. Alle anderen Systeme kommen wie immer aus dem
    Zwischenspeicher."""
    erzwingen = set(erzwingen or ())
    # BUILD 303: hat der Vorlauf waehrend der F9-Frist schon alles
    # erledigt, ist hier Schluss. Siehe scan_games_vorladen().
    _vorgeladen = _vorgeladenes_holen(gemerkt_reicht=not force) \
        if not erzwingen else None
    if _vorgeladen is not None and not force:
        _vsig, _vcats = _vorgeladen
        _grund, _dauer, _warten = vorladen_stand()
        LOG("Spieleliste vorgeladen (%d Systeme) - der Vorlauf brauchte "
            "%.0f ms, davon musste der Start noch %.0f ms abwarten"
            % (len(_vcats), _dauer * 1000.0, _warten * 1000.0))
        ordner_merken(_vsig)
        _gilt_wie_cache(_vsig)
        return _vcats
    sig, per_syskey = _games_signature()
    cached_sig = None
    cached_per_syskey = None
    data = None
    if not force:
        try:
            cached_sig, cached_per_syskey, data = _cache_kopf_lesen()
            if cached_sig == sig and not erzwingen:
                cats = _cache_systeme_lesen(data)
                LOG("Spieleliste aus Cache (%d Systeme)" % len(cats))
                ordner_merken(sig)
                _gilt_wie_cache(sig)
                return cats
        except (OSError, ValueError, KeyError, IndexError, TypeError,
                pickle.UnpicklingError, EOFError, AttributeError):
            cached_sig = None
            cached_per_syskey = None
            data = None

    usb_ready = None
    waited_already = False
    # Cache passt (noch) nicht. Haeufigster Grund bei einem KALTSTART:
    # die USB-Platte war in dem Moment, in dem die Signatur oben
    # gebildet wurde, schlicht noch nicht gemountet - die aktuelle
    # Signatur hat dann keine USB-Ordner, der Cache (vom letzten Scan
    # MIT USB) aber schon. Nur in genau diesem Fall lohnt sich das
    # Warten VOR einem kompletten Neuscan: erwartet der Cache USB,
    # sehen wir aber noch keines, dann warten und erneut vergleichen.
    # SD-only-Systeme (Cache ohne USB) und warme Boots (Signatur passt
    # sofort) warten hier gar nicht.
    # NEU (siehe ausfuehrliche Begruendung bei der Ortskennung "nas:" in
    # _games_signature()): dasselbe Sicherheitsnetz fuer Netzwerk-
    # Freigaben. Erwartet der Cache NAS-Ordner, sehen wir aber gerade
    # keine, dann ist die Freigabe schlicht noch nicht eingehaengt -
    # warten und erneut vergleichen, statt die ganze Sammlung sinnlos
    # neu einzulesen. Ohne diesen Zweig passierte genau das bei JEDEM
    # Kaltstart, solange das Netz langsamer hochkam als das Frontend.
    if (not force and cached_sig is not None
            and _sig_expects(cached_sig, "nas:")
            and not _sig_expects(sig, "nas:")):
        LOG("scan_games: Cache erwartet NAS, noch nicht gemountet - warte")
        _wait_for_nas_mount()
        sig, per_syskey = _games_signature()
        if cached_sig == sig and not erzwingen:
            cats = _cache_systeme_lesen(data)
            LOG("Spieleliste aus Cache nach NAS-Mount (%d Systeme)"
                % len(cats))
            _gilt_wie_cache(sig)
            return cats

    if (not force and cached_sig is not None
            and _sig_expects_usb(cached_sig) and not _sig_expects_usb(sig)):
        # GEAENDERT (Build 119, Nutzer-Rueckmeldung: "mit der USB-Platte
        # findet das Frontend sie jetzt zwar, aber er liest sie beim
        # Start quasi nochmal ein, das macht er bei jedem kalten
        # Neustart, das nervt").
        #
        # Das Nachziehen aus Build 117 hat das Symptom behoben, nicht
        # die Ursache: beim Kaltstart war die Platte nach zehn Sekunden
        # immer noch nicht da, also lief ein kompletter Scan OHNE sie -
        # und kurz darauf der automatische zweite MIT ihr. Zwei Scans
        # statt keinem.
        #
        # Hier zu warten kostet dagegen NICHTS im Normalfall: dieser
        # Zweig wird nur betreten, wenn der Cache USB-Ordner erwartet
        # und gerade keine da sind. Ist die Platte rechtzeitig oben -
        # der Regelfall - kommt das Frontend hier gar nicht vorbei. Eine
        # anlaufende Festplatte braucht nach einem Kaltstart durchaus
        # 15 bis 30 Sekunden; zehn waren schlicht zu knapp bemessen.
        LOG("scan_games: Cache erwartet USB, noch nicht gemountet - warte")
        if warte_cb:
            # Ohne ein Lebenszeichen waeren das bis zu 45 Sekunden
            # schwarzer Bildschirm - da haelt es niemand aus, ohne den
            # Stecker zu ziehen.
            try:
                warte_cb()
            except Exception:                            # noqa: BLE001
                pass
        usb_ready = _wait_for_usb_stable(max_wait=USB_WARTEN_KALTSTART)
        waited_already = True
        sig, per_syskey = _games_signature()
        if cached_sig == sig and not erzwingen:
            cats = _cache_systeme_lesen(data)
            LOG("Spieleliste aus Cache nach USB-Mount (%d Systeme)"
                % len(cats))
            ordner_merken(sig)
            _gilt_wie_cache(sig)
            return cats

    if not waited_already:
        usb_ready = _wait_for_usb_stable()

    # DIAGNOSE (Nutzer-Rueckmeldung: "scannt schon wieder" - nach dem
    # nas:-Fix nur noch kurz, also inkrementell, aber eben immer noch).
    # Genau hier ist der Punkt, an dem feststeht: die Signatur passt
    # nicht. WELCHER Eintrag sich unterscheidet, stand bisher nirgends -
    # ohne diese Zeilen bleibt nur Raten. Laeuft ausschliesslich im
    # Fehlerfall (bei passendem Cache ist die Funktion langst zurueck),
    # kostet im Normalbetrieb also nichts.
    if cached_sig is not None:
        alt_map = dict(cached_sig)
        neu_map = dict(sig)
        nur_alt = sorted(set(alt_map) - set(neu_map))
        nur_neu = sorted(set(neu_map) - set(alt_map))
        geaendert = sorted(k for k in (set(alt_map) & set(neu_map))
                           if alt_map[k] != neu_map[k])
        LOG("SIG-DIFF: %d nur im Cache, %d nur jetzt, %d mit anderer Zeit"
            % (len(nur_alt), len(nur_neu), len(geaendert)))
        for k in nur_alt[:8]:
            LOG("SIG-DIFF   nur im Cache: %s (Zeit %s)" % (k, alt_map[k]))
        for k in nur_neu[:8]:
            LOG("SIG-DIFF   nur jetzt   : %s (Zeit %s)" % (k, neu_map[k]))
        for k in geaendert[:8]:
            LOG("SIG-DIFF   Zeit anders : %s  Cache=%s  jetzt=%s"
                % (k, alt_map[k], neu_map[k]))
        LOG("SIG-DIFF: Netz-Einhaengepunkte gerade: %s"
            % (", ".join(_netz_mountpunkte()) or "keine"))
        LOG("SIG-DIFF: Spiele-Wurzeln gerade: %s"
            % ", ".join(b for b in fe.paths.GAMES_BASES if os.path.isdir(b)))

    # Inkrementelles Scannen: nur versuchen, wenn ein gueltiger alter
    # Cache MIT per_syskey-Aufschluesselung vorliegt (aeltere Cache-
    # Dateien vor diesem Feature haben das Feld nicht - dann faellt
    # dies automatisch auf den kompletten Scan zurueck, sicherer
    # Normalfall beim allerersten Lauf nach einem Update). Ein
    # geaenderter SCAN_LOGIC_VERSION-Eintrag betrifft ALLE Systeme
    # gleichermassen (z.B. neue Filterregeln) - in diesem Fall lohnt
    # sich der Versuch, nur einen Teil zu scannen, ohnehin nicht, also
    # bewusst nicht extra behandelt: der Versuch, per-System zu ver-
    # gleichen, findet dann ganz natuerlich JEDES System als 'veraendert'
    # (der Versions-Eintrag ist Teil jeder per_syskey-Teilliste), das
    # Ergebnis ist also automatisch korrekt identisch zu einem vollen Scan.
    cats = None
    if cached_per_syskey:
        changed_syskeys = set()
        all_syskeys = set(per_syskey.keys()) | set(cached_per_syskey.keys())
        for sk in all_syskeys:
            if per_syskey.get(sk) != cached_per_syskey.get(sk):
                changed_syskeys.add(sk)
        # Build 361: was der ROM-Waechter in einem Unterordner gesehen
        # hat, gilt als geaendert.
        changed_syskeys |= (erzwingen & all_syskeys)
        if changed_syskeys and changed_syskeys != all_syskeys:
            LOG("scan_games: inkrementell - %d von %d Systemen veraendert (%s)"
                % (len(changed_syskeys), len(all_syskeys),
                   ", ".join(sorted(changed_syskeys))))
            fresh = _scan_games_disk(progress_cb, only_syskeys=changed_syskeys)
            fresh_by_sk = {sk: (disp, node) for disp, node, sk in fresh}
            # NUR DIE UNVERAENDERTEN SYSTEME aus der Datei holen
            # (Build 248). Die geaenderten sind gerade frisch
            # eingelesen worden - sie aus dem Cache mitzulesen hiesse,
            # sie doppelt im Speicher zu halten, nur um sie gleich
            # wegzuwerfen.
            old_by_sk = {sk: (disp, node) for disp, node, sk
                         in _cache_systeme_lesen(
                             data, nur=(all_syskeys - changed_syskeys))}
            cats = []
            for disp, sk, *_rest in GAME_SYSTEMS:
                if sk in changed_syskeys:
                    if sk in fresh_by_sk:
                        d, node = fresh_by_sk[sk]
                        cats.append((d, node, sk))
                elif sk in old_by_sk:
                    d, node = old_by_sk[sk]
                    cats.append((d, node, sk))
            for disp, sk, *_rest in OPTIONAL_GAME_SYSTEMS:
                if sk in changed_syskeys:
                    if sk in fresh_by_sk:
                        d, node = fresh_by_sk[sk]
                        cats.append((d, node, sk))
                elif sk in old_by_sk:
                    d, node = old_by_sk[sk]
                    cats.append((d, node, sk))
            # Build 248: dieselbe Ueberlegung wie beim vollen Scan
            # unten, nur kleiner. 'cats' benutzt die unveraenderten
            # Knoten WEITER (dieselben Objekte, nicht Kopien) - frei
            # wird hier also nur, was zu den GEAENDERTEN Systemen
            # gehoert, plus die beiden Hilfs-Verzeichnisse. Bei einem
            # einzelnen neu eingelesenen System ist das wenig, bei
            # einem Rescan nach dem Umsortieren einer grossen Platte
            # viel - und es kostet nichts.
            fresh = None
            fresh_by_sk = None
            old_by_sk = None
            data = None
        elif not changed_syskeys:
            # Sollte praktisch nicht vorkommen (sig haette dann oben
            # schon vollstaendig gepasst) - reiner Sicherheits-Rueckfall.
            cats = _cache_systeme_lesen(data)

    if cats is None:
        # DEN ALTEN BAUM FREIGEBEN, BEVOR DER NEUE ENTSTEHT
        # (Build 248). Eine Zeile, und sie ist die groesste
        # Einzelersparnis am Speicher, die dieses Projekt hat.
        #
        # WAS VORHER PASSIERTE: 'data' haelt den komplett
        # eingelesenen alten Spielebaum und bleibt bis zum Ende
        # dieser Funktion referenziert. Der inkrementelle Zweig
        # darueber BRAUCHT ihn (er uebernimmt daraus die
        # unveraenderten Systeme) - dieser hier nicht: er baut alles
        # neu. Bis Build 247 lagen hier also zwei vollstaendige
        # Baeume gleichzeitig im Speicher, und gleich darauf kam der
        # Pickle-Puffer zum Wegschreiben obendrauf.
        #
        # GEMESSEN (tools/diag_startspitze.py, 50.000 Eintraege, je
        # Variante ein eigener Prozess, VmRSS):
        #
        #     wie bisher                 55,2 MB   1158 B je Eintrag
        #     nur diese Freigabe         35,6 MB    746 B je Eintrag
        #     dazu je System schreiben   23,8 MB    498 B je Eintrag
        #
        # Die Freigabe allein bringt 36 %, zusammen mit dem
        # stueckweisen Schreiben (_cache_schreiben() oben) sind es
        # 57 %. Die beiden gehoeren zusammen: diese Zeile nimmt den
        # alten Baum weg, das Schreiben vermeidet den Pickle-Puffer
        # fuer den neuen.
        #
        # Hochgerechnet: bei 250.000 Spielen 124 statt 290 MB. Die
        # DAUERLAST war nie das Problem (50.000 Spiele sind im
        # Betrieb rund 24 MB, siehe FUND_Speicher_je_Eintrag) - die
        # Spitze beim Rescan ist es, und genau sie ist die Grenze
        # fuer den groessten denkbaren Bestand.
        #
        # Kein gc.collect() noetig: der Baum ist eine Liste von
        # Dicts ohne Zyklen, die Zaehlung gibt ihn sofort frei.
        data = None
        cached_per_syskey = None
        cats = _scan_games_disk(progress_cb)

    # usb_ready: True = USB sauber eingehaengt, None = gar kein USB im
    # Spiel (beides -> Ergebnis vollstaendig, cachen ok). False = ein
    # USB-Mountpunkt war da, wurde aber nicht rechtzeitig stabil - das
    # Ergebnis KOENNTE unvollstaendig sein. Dann NICHT cachen, sonst
    # bliebe eine Luecke dauerhaft bestehen (der Cache passt beim
    # naechsten Boot ja wieder) - ohne Cache scannt der naechste Boot
    # einfach erneut, bis die Platte einmal rechtzeitig bereit war.
    if usb_ready is False:
        LOG("scan_games: USB nicht sicher bereit - Ergebnis wird NICHT gecacht")
        # Trotzdem merken, welche Ordner beim Scan da waren - genau
        # DIESER Fall ist der, in dem spaeter welche dazukommen (die
        # Platte laeuft an), und das Sicherheitsnetz soll das sehen.
        ordner_merken(sig)
        return cats

    sig, per_syskey = _games_signature()
    # Festhalten, welche Ordner JETZT da waren - daran erkennt das
    # Sicherheitsnetz spaeter, ob nachtraeglich welche dazugekommen
    # sind (siehe ordner_sind_dazugekommen()).
    ordner_merken(sig)
    try:
        _cache_schreiben(sig, per_syskey, cats)
        _gilt_wie_cache(sig)
        # Einmalige Aufraeumung: eine alte JSON-Cache-Datei aus der Zeit
        # vor dem Pickle-Wechsel wuerde sonst nutzlos auf der SD-Karte
        # liegen bleiben (wird nie wieder gelesen, seit GAMES_CACHE auf
        # .pkl zeigt) - einfach mit entfernen, kein Fehler wenn nicht
        # vorhanden.
        try:
            os.remove(GAMES_CACHE_OLD_JSON)
        except OSError:
            pass
    except OSError:
        pass
    return cats

# ----------------------------------------------------------------------
# DIE SPIELELISTE IM SPEICHER (Build 438)
# ----------------------------------------------------------------------
#
# GEMESSEN AUF DEM GERAET (Nutzer-Protokoll nach dem Komplettlauf):
# fuenf Sekunden nachdem das Menue stand, kam die Spieleliste ein
# ZWEITES Mal aus der Cache-Datei - "START davon scan_games() 770 ms".
# Ausgeloest hat es ein ganz normaler Neuaufbau der Kategorien: die
# RetroAchievements-Daten kommen im Hintergrund und bringen die
# Kategorie "Erfolgsjaeger" mit (_maybe_rebuild_ra_categories()).
# Dasselbe passiert bei jedem anderen Neuaufbau ohne Neu-Einlesen
# (Einstellung umgeschaltet, Kategorie versteckt, Assistent fertig):
# 41.000 Spiele wurden jedes Mal aus der Datei entpackt, obwohl sich
# an den Ordnern nichts geaendert hatte.
#
# JETZT: was zuletzt geliefert wurde, bleibt hier liegen - zusammen mit
# dem Fingerabdruck, fuer den es gilt, und dem Stand der Cache-Datei.
# Ein Aufruf ohne force und ohne erzwingen bekommt es zurueck, wenn
# BEIDES noch passt. Damit liefert dieser Weg genau das, was die Datei
# geliefert haette - nur ohne sie zu lesen:
#
#   - Fingerabdruck anders (ROM-Ordner geaendert, Platte dazu)  ->
#     der normale Weg, wie bisher.
#   - Cache-Datei weg oder ersetzt (geloescht, anderes Programm) ->
#     der normale Weg, wie bisher.
#   - force (Spieleliste neu einlesen) oder erzwingen (ROM-Waechter)
#     -> der normale Weg, und das Ergebnis ersetzt den Speicher.
#   - ein Ergebnis, das die Datei NICHT geliefert haette (USB nicht
#     sicher bereit, Schreiben fehlgeschlagen) -> wird gar nicht erst
#     gemerkt; der naechste Aufruf geht den normalen Weg.
#
# JEDER AUFRUF BEKOMMT FRISCHE KNOTEN, so wie aus der Datei. Das ist
# keine Vorsicht, sondern eine Zusage, auf die sich das Frontend
# verlaesst: _display_items() und _ordner_zahlen() merken sich ihr
# Ergebnis AM KNOTEN ("_display_items_cache", "_ordner_zahlen_cache",
# ...), und zwar mit der Begruendung, ein Neuaufbau liefere immer
# einen NEUEN Baum ohne diese Merker - nach dem Umschalten der
# Versionen-Buendelung oder der Favoriten muss die Liste neu entstehen.
# Geteilte Knoten haetten die alten Merker mitgebracht. Kopiert werden
# deshalb die Knoten (ohne die "_"-Merker) und die Listen darin; die
# Eintraege selbst sind Tupel und werden geteilt. Das sind Zeiger,
# keine 41.000 entpackten Spiele - siehe _frisch().
# tools/test_spieleliste_speicher_438.py prueft beides.
_SPEICHER = {"sig": None, "datei": None, "cats": None}
_KANDIDAT = {"sig": None}


def _gilt_wie_cache(sig):
    """Die innere Funktion meldet: dieses Ergebnis entspricht der
    Cache-Datei fuer `sig` (gelesen oder eben geschrieben)."""
    _KANDIDAT["sig"] = sig


def _datei_stand():
    try:
        st = os.stat(GAMES_CACHE)
    except OSError:
        return None
    return (st.st_ino, st.st_size, st.st_mtime_ns)


def _frisch(cats):
    """Eine neue Liste mit neuen Knoten: jeder Knoten ein neues dict
    ohne die "_"-Merker des Frontends, "folders" ein neues dict, jede
    "items"-Liste eine neue Liste. Ohne Rekursion - ein tiefer Baum
    soll hier nicht an Pythons Grenze stossen."""
    def leer_kopie(alt):
        # Build 465: fast alle Knoten haben genau diese beiden Schluessel.
        # Nur die anderen Schluessel fuer Schluessel zu durchsuchen, kostet
        # am Geraet die Haelfte der Zeit.
        neu = dict(alt)
        if len(neu) != 2 or "folders" not in neu or "items" not in neu:
            for k in [k for k in neu
                      if isinstance(k, str) and k.startswith("_")]:
                del neu[k]
        return neu

    raus = []
    for eintrag in cats:
        disp, node, sk = eintrag[0], eintrag[1], eintrag[2]
        if not isinstance(node, dict):
            raus.append(eintrag)
            continue
        wurzel = leer_kopie(node)
        offen = [wurzel]
        while offen:
            neu = offen.pop()
            if isinstance(neu.get("items"), list):
                neu["items"] = list(neu["items"])
            ordner = neu.get("folders")
            if isinstance(ordner, dict):
                kopie = {}
                for name, sub in ordner.items():
                    if isinstance(sub, dict):
                        sub = leer_kopie(sub)
                        offen.append(sub)
                    kopie[name] = sub
                neu["folders"] = kopie
        raus.append((disp, wurzel, sk) + tuple(eintrag[3:]))
    return raus


def spieleliste_vergessen():
    """Den Speicher leeren - der naechste Aufruf liest wieder."""
    _SPEICHER["sig"] = _SPEICHER["datei"] = _SPEICHER["cats"] = None


def scan_games(force=False, progress_cb=None, warte_cb=None,
               erzwingen=None):
    """ROM-Listen laden - siehe _scan_games_innen(); davor der Blick in
    den Speicher (Build 438, siehe oben)."""
    pruefung_abwarten()
    if (not force and not erzwingen and _SPEICHER["cats"] is not None
            and _VORLADEN["faden"] is None):
        try:
            sig, _per = _games_signature()
        except Exception:                                # noqa: BLE001
            sig = None
        if (sig is not None and sig == _SPEICHER["sig"]
                and _datei_stand() == _SPEICHER["datei"]):
            LOG("Spieleliste aus dem Speicher (%d Systeme) - Ordner und "
                "Cache-Datei unveraendert" % len(_SPEICHER["cats"]))
            ordner_merken(sig)
            return _frisch(_SPEICHER["cats"])
    spieleliste_vergessen()
    _KANDIDAT["sig"] = None
    cats = _scan_games_innen(force=force, progress_cb=progress_cb,
                             warte_cb=warte_cb, erzwingen=erzwingen)
    sig = _KANDIDAT["sig"]
    _KANDIDAT["sig"] = None
    if sig is not None and cats is not None:
        stand = _datei_stand()
        if stand is not None:
            _SPEICHER["sig"] = sig
            _SPEICHER["datei"] = stand
            # Eine eigene Kopie, BEVOR der Aufrufer Merker an seine
            # Knoten haengt oder seine Liste umbaut.
            _SPEICHER["cats"] = _frisch(cats)
    return cats


# ----------------------------------------------------------------------
# EIN SPIEL IST WEG - OHNE NEU EINZULESEN (Build 454)
# ----------------------------------------------------------------------
#
# NUTZER: "das loeschen der spiele dauert immer etwas". Nach jedem Loeschen
# wurde das ganze System neu von der Platte gelesen, die Cache-Datei mit
# allen Systemen neu geschrieben und jede Kategorie neu gebaut - obwohl
# Dragend selbst weiss, was es gerade verschoben hat.
#
#   weg_vorbereiten()   VOR dem Verschieben: ist alles auf dem Stand, den
#                       wir kennen? Sonst None, und der Aufrufer nimmt den
#                       alten Weg (neu lesen).
#   weg_nachtragen()    DANACH: den Eintrag aus der gemerkten Liste nehmen,
#                       die neue Zeit des Ordners eintragen, in der Datei
#                       nur dieses eine System ersetzen.
#
# DER FINGERABDRUCK wird nicht neu gebildet, sondern nur beim betroffenen
# Ordner nachgezogen. Hat sich woanders etwas geaendert, passt er danach
# weiterhin nicht - und es wird wie immer nachgelesen.

# Diese Systeme bekommen Eintraege, die nicht aus ihrem Ordner stammen
# (fe/computer.py) - hier wird immer neu gelesen.
NICHT_NACHTRAGEN = ("AMIGA", "AO486")


def _abdruck_wurzeln(dateien):
    """[(Systemkey, Kennung im Fingerabdruck, Ordner)] fuer jeden
    Systemordner, in dem eine dieser Dateien liegt."""
    raus = []
    netz = _netz_mountpunkte()
    for base in fe.paths.GAMES_BASES:
        tag = _ortskennung(base, netz)
        for eintrag in list(GAME_SYSTEMS) + list(OPTIONAL_GAME_SYSTEMS):
            for folder in eintrag[2]:
                root = os.path.join(base, folder)
                if any(d.startswith(root + "/") for d in dateien):
                    raus.append((eintrag[1], tag + folder, root))
    return raus


def _ordnerzeit(pfad):
    try:
        return int(os.path.getmtime(pfad))
    except OSError:
        return None


def weg_vorbereiten(dateien, arcade=False):
    """Vor dem Loeschen: der Stand fuer weg_nachtragen() - oder None."""
    pruefung_abwarten()
    if arcade:
        merker = _load_arcade_tree_cache()
        if not merker.get("node") or merker.get("path") is None \
                or merker.get("sig") != _ordnerzeit(merker["path"]):
            return None
        return {"arcade": merker}
    if (_SPEICHER["cats"] is None or _VORLADEN["faden"] is not None
            or _datei_stand() != _SPEICHER["datei"]):
        return None
    try:
        sig, per, _handle = _cache_kopf_lesen()
    except Exception:                                    # noqa: BLE001
        return None
    wurzeln = _abdruck_wurzeln(dateien)
    if sig != _SPEICHER["sig"] or not per or not wurzeln:
        return None
    for sk, kennung, root in wurzeln:
        if sk in NICHT_NACHTRAGEN or (kennung, _ordnerzeit(root)) \
                not in [tuple(e) for e in per.get(sk, ())]:
            return None
    return {"sig": sig, "per": per, "wurzeln":
            [w + (_ordnerzeit(w[2]),) for w in wurzeln]}


def _spielpfad(item):
    """Der Pfad eines Eintrags ("game": erstes Feld, sonst arg selbst)."""
    arg = item[2] if len(item) > 2 else None
    if isinstance(arg, (tuple, list)):
        arg = arg[0] if arg else None
    return arg if isinstance(arg, str) else None


def _ohne_weg(items, weg):
    """Die Eintraege, deren Pfad nicht in weg steht. Ein System hat bis zu
    20000 davon, deshalb der Blick auf das Feld ohne Funktionsaufruf."""
    try:
        return [it for it in items if (it[2][0] if type(it[2]) is tuple
                                       else it[2]) not in weg]
    except (IndexError, TypeError):
        return [it for it in items if _spielpfad(it) not in weg]


def _knoten(node):
    offen = [node]
    while offen:
        n = offen.pop()
        yield n
        offen.extend(n["folders"].values())


def baum_ohne(node, weg):
    """Eintraege aus einem Baum nehmen; leere Unterordner gehen mit. Die
    Listen werden ersetzt, nicht veraendert (sie koennen geteilt sein), und
    die "_"-Merker aller Knoten fallen. -> Zahl der Eintraege."""
    zahl = 0
    for n in _knoten(node):
        rest = _ohne_weg(n["items"], weg)
        if len(rest) != len(n["items"]):
            zahl += len(n["items"]) - len(rest)
            n["items"] = rest
    if zahl:
        def leere_weg(n):
            for name, sub in list(n["folders"].items()):
                leere_weg(sub)
                if not sub["items"] and not sub["folders"]:
                    del n["folders"][name]
        leere_weg(node)
        for n in _knoten(node):
            for k in [k for k in n if k.startswith("_")]:
                del n[k]
    return zahl


def _form_bleibt(node, weg, wurzeln):
    """Bleibt die Ordnerstruktur, wie sie ist? Ein Ordner mit nur noch
    einem Spiel verschwindet beim Einlesen (_einzelspiel()), und zwar je
    Laufwerk - das bildet hier niemand nach, dann wird neu gelesen."""
    for n in _knoten(node):
        rest = _ohne_weg(n["items"], weg)
        if len(rest) == len(n["items"]):
            continue
        if n is node:
            if not rest and not n["folders"]:
                return False
            continue
        rest = [_spielpfad(it) or "" for it in rest]
        for p in (_spielpfad(it) for it in n["items"]):
            if p not in weg:
                continue
            root = next((w[2] for w in wurzeln
                         if p.startswith(w[2] + "/")), None)
            if root is None or sum(
                    q.startswith(root + "/") for q in rest) < 2:
                return False
    return True


def _cache_teil_schreiben(sig, per, neu):
    """Die Cache-Datei mit neuem Kopf; neu gepackt werden nur die Systeme
    in `neu` ({Systemkey: Knoten}), der Rest wird Byte fuer Byte
    uebernommen."""
    _sig, _per, handle = _cache_kopf_lesen()
    if handle[0] != "neu":
        raise ValueError("alte Cache-Fassung")
    tmp = GAMES_CACHE + ".tmp%d" % os.getpid()
    try:
        with open(handle[1], "rb") as alt, open(tmp, "wb") as f:
            inhalt = []
            for disp, sk, start, laenge in handle[2]:
                ab = f.tell()
                if sk in neu:
                    pickle.dump(neu[sk], f, protocol=pickle.HIGHEST_PROTOCOL)
                else:
                    alt.seek(start)
                    f.write(alt.read(laenge))
                inhalt.append((disp, sk, ab, f.tell() - ab))
            kopf_start = f.tell()
            pickle.dump({"fassung": CACHE_FASSUNG, "sig": sig,
                         "per_syskey": per, "inhalt": inhalt},
                        f, protocol=pickle.HIGHEST_PROTOCOL)
            f.write(struct.pack("<Q", kopf_start))
        os.replace(tmp, GAMES_CACHE)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def weg_nachtragen(vor, weg):
    """Nach dem Loeschen. weg: die Pfade der Spiele und Dateien.
    -> {Systemkey: Fingerabdruck} (Arcade: {}), oder None: neu lesen."""
    weg = set(weg)
    if "arcade" in vor:
        merker = vor["arcade"]
        baum_ohne(merker["node"], weg)
        merker["sig"] = _ordnerzeit(merker["path"])
        _save_arcade_tree_cache(merker)
        return {}
    sks = set(w[0] for w in vor["wurzeln"])
    knoten = {}
    for _disp, node, sk in _SPEICHER["cats"]:
        if sk in sks:
            if not _form_bleibt(node, weg, vor["wurzeln"]):
                spieleliste_vergessen()
                return None
            knoten[sk] = node
    sig = [tuple(e) for e in vor["sig"]]
    per = dict((sk, list(e)) for sk, e in vor["per"].items())
    for sk, kennung, root, zeit in vor["wurzeln"]:
        alt, neu = (kennung, zeit), (kennung, _ordnerzeit(root))
        for liste in (sig, per[sk]):
            liste[liste.index(alt)] = neu
        per[sk].sort(key=_abdruck_ordnung)
    schluss = [e for e in sig if e[0].startswith("__")]
    sig = sorted((e for e in sig if not e[0].startswith("__")),
                 key=_abdruck_ordnung) + schluss
    for node in knoten.values():
        baum_ohne(node, weg)
    try:
        _cache_teil_schreiben(sig, per, knoten)
    except Exception as e:                               # noqa: BLE001
        LOG("Spieleliste: Nachtragen fehlgeschlagen: %s" % e)
        spieleliste_vergessen()
        return None
    _SPEICHER["sig"], _SPEICHER["datei"] = sig, _datei_stand()
    ordner_merken(sig)
    return per


def _wrap_flat(items_list):
    """Eine bestehende flache Liste (Scripts/System/Cores/Zuletzt
    gespielt) als Baumknoten ohne Unterordner einwickeln - macht alle
    Kategorien einheitlich zu Baumknoten, der Rest des Codes muss
    dadurch nicht zwischen 'flacher Liste' und 'Baum' unterscheiden."""
    return {"folders": {}, "items": items_list}

def _count_tree_items(node):
    """Zaehlt rekursiv alle Eintraege in einem Baumknoten - auch in
    verschachtelten Unterordnern (Nutzerwunsch: die Kategorien
    "Sammlungen"/"RA-Erfolgsjaeger" zeigten im Hauptmenue selbst keine
    Anzahl, man musste erst reingehen um zu sehen ob ueberhaupt was
    drinsteckt). Nur fuer die kleinen, abgeleiteten Kategorien gedacht
    (Sammlungen/RA-Erfolgsjaeger haben wenige Dutzend Eintraege) - fuer
    die grossen ROM-Kategorien waere das zu teuer, dort zaehlen wir
    bewusst nicht."""
    if node.get("suche"):        # Build 468: dieselben Punkte noch einmal
        return 0
    total = len(node.get("items", ()))
    for sub in node.get("folders", {}).values():
        total += _count_tree_items(sub)
    return total

def _empty_node():
    """Leerer Baumknoten: {'folders': {Name: Knoten, ...}, 'items':
    [(label,kind,arg), ...]}. Wird fuer ALLE Kategorien einheitlich
    genutzt - auch fuer Scripts/System/Cores/Zuletzt-gespielt, die
    einfach 'folders'={} bekommen (flach, wie bisher)."""
    return {"folders": {}, "items": []}

class SpaeterKnoten(dict):
    """Ein Baumknoten, den erst der erste Zugriff baut (Build 465).

    Gedacht fuer das Systemmenue: beim Start braucht es niemand, sein
    Aufbau hielt das erste Menuebild am Geraet aber um rund 0,3 s auf. Wer
    hineinsieht, bekommt immer den ganzen Knoten und merkt keinen
    Unterschied. Der Knoten selbst bleibt dabei derselbe (gleiche id).

    Bewusst ohne Sperre: das Roehrenbild des Dragend-OSD ist ein
    abgespaltener Prozess, und eine beim Abspalten gehaltene Sperre ginge
    dort nie wieder auf. Greifen zwei Faeden zugleich zu, bauen eben beide,
    und das erste Ergebnis gilt.

    json.dumps() sieht an den Methoden vorbei: davor dict(knoten) nehmen."""
    __slots__ = ("_bau",)

    def __init__(self, bau):
        dict.__init__(self)
        self._bau = bau

    @property
    def fertig(self):
        return self._bau is None

    def bauen(self):
        """True, wenn dieser Aufruf ihn gebaut hat."""
        bau = self._bau
        if bau is None:
            return False
        neu = bau()
        if self._bau is None:
            return False
        dict.update(self, neu)
        self._bau = None
        return True

    def __reduce_ex__(self, protokoll):
        return dict, (dict(self),)


def _erst_bauen(name):
    echt = getattr(dict, name)

    def zugriff(self, *a, **k):
        if self._bau is not None:
            self.bauen()
        return echt(self, *a, **k)
    zugriff.__name__ = name
    return zugriff


for _n in ("__getitem__", "__setitem__", "__delitem__", "__contains__",
           "__iter__", "__reversed__", "__len__", "__eq__", "__ne__",
           "__repr__", "__or__", "__ror__", "__ior__", "get", "keys",
           "values", "items", "copy", "setdefault", "pop", "popitem",
           "update", "clear"):
    if hasattr(dict, _n):
        setattr(SpaeterKnoten, _n, _erst_bauen(_n))
del _n


def _merge_node(dst, src):
    """src-Knoten in dst hineinmischen - noetig, falls derselbe
    Systemordner (z.B. 'SNES') von mehreren GAMES_BASES aus existiert
    (SD-Karte UND ein USB-Laufwerk)."""
    for name, sub in src["folders"].items():
        if name in dst["folders"]:
            _merge_node(dst["folders"][name], sub)
        else:
            dst["folders"][name] = sub
    dst["items"].extend(src["items"])

def _dedupe_items(raw_items):
    """BUGFIX/AENDERUNG (Nutzerwunsch: "mehrere Spielversionen muessen
    auch im Menue zur Auswahl stehen, PAL/NTSC etcpp"): frueher wurde
    hier pro kanonischem Namen (ohne Region-/Versions-Tags) NUR die
    Kopie mit der besten Region behalten (Germany > Europe > World >
    USA > Japan, siehe REGION_PRIORITY), alle anderen Versionen
    verschwanden komplett aus der Liste - nicht mehr auswaehlbar,
    unabhaengig davon, ob man gezielt die PAL- oder NTSC-Fassung
    wollte. Jetzt bleiben ALLE gefundenen Versionen erhalten, nur
    alphabetisch sortiert - REGION_PRIORITY/_region_rank() bleiben im
    Code bestehen (werden an anderer Stelle noch fuer die Boxart-/
    Info-Zuordnung gebraucht), wirken sich hier aber nicht mehr
    aus."""
    items = _discs_buendeln(list(raw_items))
    items.sort(key=lambda t: t[0].lower())
    return items


def _discs_buendeln(items):
    """Mehrteilige Spiele zu EINEM Eintrag zusammenfassen (Build 259).

    "Final Fantasy VII (Disc 1/2/3)" sind drei Zeilen fuer ein Spiel.
    Uebrig bleibt eine, beschriftet mit dem gemeinsamen Namen; welche
    Disc gestartet wird, fragt das Frontend beim Starten (siehe
    disc_geschwister() in fe/launch.py).

    WARUM NICHT UEBER .m3u: MiSTer unterstuetzt die nicht, eine MGL
    verweist immer auf genau eine Datei. Siehe den Kommentarblock bei
    disc_basis() in fe/naming.py.

    DREI BEDINGUNGEN, DAMIT ZUSAMMENGEFASST WIRD - und jede verhindert
    einen Fall, in dem das Zusammenfassen etwas kaputtmachen wuerde:

    1. MINDESTENS ZWEI TEILE. Ein einzelnes "Spiel (Disc 1)" bleibt
       wie es ist. Den Marker bei einem Einzelstueck wegzuschneiden
       waere eine Umbenennung ohne Nutzen - und die Beschriftung
       entscheidet, welches Cover gefunden wird.
    2. DERSELBE ORDNER. Die Teile eines Spiels liegen beieinander.
       Zwei gleichnamige Discs aus verschiedenen Ordnern sind zwei
       verschiedene Sammlungen (etwa eine eigene "Favoriten"-Ablage),
       und die zusammenzuziehen liesse eine davon verschwinden.
    3. DERSELBE RESTNAME. disc_basis() nimmt NUR den Disc-Marker weg;
       Regions- und Versions-Tags bleiben stehen. "Spiel (USA)
       (Disc 1)" und "Spiel (Europe) (Disc 1)" sind zwei Fassungen und
       bleiben zwei Eintraege - genau die Unterscheidung, die
       _dedupe_items() oben seinerzeit absichtlich wiederhergestellt
       hat.

    4. NICHT IN EINEM ARCHIV. Die Teile eines Spiels koennen in einer
       .zip liegen; buendeln duerfen wir sie dort NICHT. Beim Starten
       wird nach den Geschwistern mit os.listdir() gesucht, und ein
       Pfad durch ein Archiv hat kein Verzeichnis - die Frage "Welche
       Disc?" kaeme also nie, und die uebrigen Teile waeren aus der
       Liste verschwunden UND nicht startbar. Lieber drei sichtbare
       Zeilen als eine Zeile und zwei unerreichbare Spiele.

    DER ERSTE TEIL GEWINNT, und zwar nach disc_rang(): "Disc 2" vor
    "Disc 10" (ein reines sorted() ueber die Namen setzte die 10 nach
    vorn). Sein arg bleibt unveraendert - damit funktionieren Start,
    Cover, Spielzeit und RetroAchievements ohne jede weitere
    Anpassung, auch wenn der Nutzer die Auswahl nie benutzt."""
    if not multidisc_buendeln():
        return items
    gruppen = {}
    reihenfolge = []
    for it in items:
        label, kind = it[0], it[1]
        if kind != "game" or not disc_marker(label):
            reihenfolge.append(("einzeln", it))
            continue
        try:
            pfad = it[2][0]
        except (IndexError, TypeError):
            reihenfolge.append(("einzeln", it))
            continue
        if ".zip/" in str(pfad).replace("\\", "/").lower():
            # Bedingung 4: in einem Archiv waeren die anderen Teile
            # danach weder sichtbar noch startbar.
            reihenfolge.append(("einzeln", it))
            continue
        ordner = os.path.dirname(pfad)
        schluessel = (ordner, disc_basis(label).lower())
        if schluessel not in gruppen:
            gruppen[schluessel] = []
            reihenfolge.append(("gruppe", schluessel))
        gruppen[schluessel].append(it)
    raus = []
    for art, wert in reihenfolge:
        if art == "einzeln":
            raus.append(wert)
            continue
        teile = gruppen[wert]
        if len(teile) < 2:
            raus.append(teile[0])
            continue
        teile.sort(key=lambda t: disc_rang(t[0]))
        erster = teile[0]
        raus.append((disc_basis(erster[0]), erster[1], erster[2]))
    return raus

def _einzelspiel(node):
    """Das eine Spiel eines Knotens, der NUR dieses eine Spiel und
    keinen Unterordner enthaelt - sonst None (Build 156).

    Der Aufrufer setzt dieses Spiel dann an die Stelle des Ordners.
    Siehe einzelordner_aufloesen() in fe/settings.py fuer das Warum.

    Warum die Bedingung so eng ist: ein Ordner mit ZWEI Spielen ist
    eine echte Auswahl (Disc 1 / Disc 2), und ein Ordner mit einem
    Spiel UND einem Unterordner ist eine Sammlung. In beiden Faellen
    wuerde das Aufloesen etwas unerreichbar machen."""
    if node["folders"]:
        return None
    if len(node["items"]) != 1:
        return None
    return node["items"][0]


def _node_count(node):
    """Rekursive Gesamtzahl aller Eintraege (inkl. aller Unterordner)
    fuer die Anzeige in der Kategorienliste."""
    n = len(node["items"])
    for sub in node["folders"].values():
        n += _node_count(sub)
    return n

# BUILD 341: DAS INHALTSVERZEICHNIS JEDES ZIPS NUR EINMAL LESEN.
#
# Ein Zip zu oeffnen heisst: Datei oeffnen, ans Ende springen, das
# Inhaltsverzeichnis lesen, schliessen - auf der Karte billig, ueber ein
# NAS mehrere Rueckfragen je Zip. Bei einer gezippten Sammlung mit
# Tausenden Archiven war das bei jedem Neu-Einlesen der groesste Posten.
# Jetzt steht je Zip (Pfad -> Groesse, Aenderungszeit, Namen) in einer
# Datei; passen Groesse und Zeit, wird das Archiv gar nicht geoeffnet -
# es kostet nur noch EINE Abfrage (os.stat). Beim allerersten Einlesen
# muss jedes Zip einmal gelesen werden, das geht nicht anders.
ZIP_INDEX_FILE = "/media/fat/frontend/zip_index_cache.pkl"
_zip_index = None
_zip_index_neu = False
_zip_index_gesehen = set()
_zip_index_sperre = threading.Lock()


def _zip_index_laden():
    global _zip_index
    if _zip_index is None:
        with _zip_index_sperre:
            if _zip_index is None:
                try:
                    with open(ZIP_INDEX_FILE, "rb") as f:
                        daten = pickle.load(f)
                    _zip_index = daten if isinstance(daten, dict) else {}
                except Exception:                        # noqa: BLE001
                    _zip_index = {}
    return _zip_index


def _zip_namen(zip_pfad):
    """Die Namen im Archiv (Liste) - aus dem Zwischenspeicher, wenn
    Groesse und Aenderungszeit noch stimmen, sonst gelesen. None, wenn
    das Archiv nicht lesbar ist."""
    global _zip_index_neu
    try:
        st = os.stat(zip_pfad)
        merkmal = (st.st_size, st.st_mtime_ns)
    except OSError:
        return None
    index = _zip_index_laden()
    _zip_index_gesehen.add(zip_pfad)
    alt = index.get(zip_pfad)
    if alt is not None and alt[0] == merkmal:
        return list(alt[1])
    try:
        import zipfile
        with zipfile.ZipFile(zip_pfad) as archiv:
            namen = archiv.namelist()
    except Exception:                                    # noqa: BLE001
        return None
    index[zip_pfad] = (merkmal, tuple(namen))
    _zip_index_neu = True
    return namen


def zip_index_speichern(alle_gesehen=False):
    """Den Zip-Zwischenspeicher schreiben, wenn sich etwas geaendert hat.
    alle_gesehen=True (ein vollstaendiges Einlesen): Archive, die dabei
    nicht vorkamen, fliegen raus - sonst wuechse die Datei mit jedem
    geloeschten Zip."""
    global _zip_index_neu
    index = _zip_index
    if index is None:
        return False
    with _zip_index_sperre:
        if alle_gesehen:
            weg = [k for k in index if k not in _zip_index_gesehen]
            for k in weg:
                del index[k]
            if weg:
                _zip_index_neu = True
        _zip_index_gesehen.clear()
        if not _zip_index_neu:
            return False
        try:
            os.makedirs(os.path.dirname(ZIP_INDEX_FILE), exist_ok=True)
            tmp = ZIP_INDEX_FILE + ".tmp"
            with open(tmp, "wb") as f:
                pickle.dump(index, f, protocol=pickle.HIGHEST_PROTOCOL)
            os.replace(tmp, ZIP_INDEX_FILE)
            _zip_index_neu = False
            return True
        except OSError as e:
            LOG("Zip-Zwischenspeicher nicht geschrieben: %s" % e)
            return False


def _zip_baum(zip_pfad, syskey, rbf, extmap, filter_an):
    """Ein ZIP-Archiv als Baumknoten - genau so, als waere es ein
    Ordner. Unterordner im Archiv werden zu Unterordnern.

    NEUES FEATURE (Build 121, Nutzerwunsch nach dem Vergleich mit
    Degauss: "ZIP nehmen wir mit rein"). Bis dahin waren ROMs in
    Archiven schlicht unsichtbar - der einzige Punkt aus dem Vergleich,
    bei dem uns schlicht etwas fehlte.

    WARUM DAS UEBERHAUPT GEHT, ohne irgendetwas zu entpacken: MiSTer
    behandelt ein Archiv im MGL-Pfad wie einen Ordner. Die offizielle
    Dokumentation zeigt es ausdruecklich so:

        path="some/other.zip/path/dummy.gg"

    Damit aendert sich am Startweg (write_mgl() in fe/launch.py) KEINE
    Zeile - wir setzen den Pfad einfach durch das Archiv hindurch
    zusammen. Das Archiv wird nie entpackt, nicht einmal teilweise;
    gelesen wird nur das Inhaltsverzeichnis am Ende der Datei.

    Zwei Dinge bewusst so und nicht anders:

    - Ein Archiv OHNE passende ROMs taucht gar nicht erst auf. Viele
      Sammlungen legen neben den ROMs noch Handbuecher oder Textdateien
      als Archiv ab; ein leerer Ordner dafuer waere nur im Weg.
    - Ein kaputtes oder halb kopiertes Archiv darf den ganzen Scan
      nicht umwerfen. Es faellt still weg, so wie eine unlesbare Datei
      auch.
    """
    node = _empty_node()
    eintraege = _zip_namen(zip_pfad)
    if eintraege is None:
        # Kaputt, kein echtes Archiv, zu gross, mitten im Kopieren -
        # alles derselbe Fall: es gibt hier nichts zu sehen.
        return node

    for name in sorted(eintraege, key=str.lower):
        if name.endswith("/"):
            continue                                     # reiner Ordnereintrag
        teile = [t for t in name.split("/") if t and t not in (".", "..")]
        if not teile or any(t.startswith(".") for t in teile):
            continue
        basis, ext = os.path.splitext(teile[-1])
        ext = ext.lower()
        if ext not in extmap:
            continue
        if basis.lower() in IGNORE_ROM_BASENAMES:
            continue
        if filter_an and (_is_junk(basis) or _is_japan_only(basis)):
            continue
        # Bis zum Dateinamen absteigen, Unterordner im Archiv anlegen.
        ziel = node
        for ordner in teile[:-1]:
            ziel = ziel["folders"].setdefault(ordner, _empty_node())
        # Der Pfad laeuft DURCH das Archiv - genau die Schreibweise,
        # die MGL erwartet.
        voll = zip_pfad + "/" + "/".join(teile)
        ziel["items"].append((basis, "game",
                              (voll, ext, syskey, rbf, extmap[ext])))

    einzeln = einzelordner_aufloesen()

    def _aufraeumen(n):
        # Von unten nach oben: erst der Unterordner, dann die Frage, ob
        # er danach nur noch ein Spiel enthaelt. Andersherum bliebe ein
        # zweistufiger Ordner stehen, dessen Inhalt sich gerade erst
        # auf ein Spiel zusammengezogen hat.
        hoch = []
        for unter in list(n["folders"]):
            _aufraeumen(n["folders"][unter])
            sub = n["folders"][unter]
            nur = _einzelspiel(sub) if einzeln else None
            if nur is not None:
                hoch.append(nur)
                del n["folders"][unter]
            elif not (sub["items"] or sub["folders"]):
                del n["folders"][unter]
        n["items"] = _dedupe_items(n["items"] + hoch)

    _aufraeumen(node)
    return node


# Build 200: Schutz gegen Symlink-Schleifen beim Einlesen.
#
# ANLASS: Degauss hat in v0.9.0 genau das reparieren muessen ("Arcade
# indexing now excludes top-level cores support directory, preventing
# symlink loops from aborting library rebuilds"). Beim Nachsehen stand
# es bei uns schlechter: die OBERE Ebene ist seit langem abgesichert
# (seen_roots mit realpath in _scan_system()), der rekursive Abstieg
# aber gar nicht. _scan_folder_tree() steigt in jeden Ordner, den
# os.path.isdir() bejaht - und isdir() folgt Symlinks. Ein Link, der
# nach oben zeigt (games/SNES/alles -> /media/fat/games), laesst das
# Einlesen endlos kreisen, bis Python mit RecursionError abbricht. Bei
# 97.000 Eintraegen ist das kein Gedankenspiel, und es trifft den
# unangenehmsten Moment: den Neuaufbau der Bibliothek.
#
# GEPRUEFT WIRD GEGEN DIE VORFAHREN, nicht gegen "schon mal gesehen".
# Der Unterschied ist wichtig: eine globale Menge wuerde auch einen
# Ordner ueberspringen, der voellig legitim ein zweites Mal auftaucht
# (zwei Links auf dieselbe Sammlung), und damit Eintraege verschwinden
# lassen. Nur ein Ordner, der auf dem WEG HIERHER schon vorkam, ist eine
# Schleife. Damit aendert sich fuer alle anderen nichts.
#
# UND FAST OHNE KOSTEN: realpath() ist teuer (mehrere Systemaufrufe je
# Ordner), wird hier aber nur fuer SYMLINKS gebraucht. Ein normaler
# Unterordner kann keine Schleife bauen, sein echter Pfad ist einfach
# der des Vaters plus Name - das rechnet man ohne einen einzigen
# Systemaufruf aus. Bezahlt wird also ein lstat je Ordner, nicht je
# Datei.
SCAN_MAX_TIEFE = 24

_SCAN_GEMELDET = set()


def _scan_schleife_melden(was, pfad):
    """Eine uebersprungene Stelle EINMAL ins Log schreiben.

    Einmal je Pfad, nicht je Versuch: bei einer Schleife kaeme dieselbe
    Meldung sonst dutzendfach, und ein Log, das sich wiederholt, liest
    niemand mehr. Gemeldet wird ueberhaupt, weil ein stillschweigend
    weggelassener Ordner genau die Sorte Fehler ist, die man erst
    bemerkt, wenn Spiele fehlen."""
    if pfad in _SCAN_GEMELDET:
        return
    _SCAN_GEMELDET.add(pfad)
    LOG("Einlesen: %s - uebersprungen: %s" % (was, pfad))


def _scan_folder_tree(path, syskey, rbf, extmap, _tiefe=0, _vorfahren=(),
                      _real=None):
    """Rekursiv EINEN Ordner scannen, gibt einen Baumknoten zurueck -
    beliebig tief verschachtelt, spiegelt die eigene Ordnerstruktur/
    Sortierung 1:1 wider. Bekannte Boot-/Testdateien, Beta/Proto/Hack-
    Tags und rein japanische Titel werden wie bisher ausgefiltert.

    _tiefe, _vorfahren, _real sind der Schleifenschutz aus Build 200 und
    gehen nur an die Rekursion - siehe SCAN_MAX_TIEFE oben. Aufrufer von
    aussen lassen sie weg."""
    node = _empty_node()
    if _real is None:
        try:
            _real = os.path.realpath(path)
        except OSError:
            _real = path
    if not _vorfahren:
        _vorfahren = (_real,)
    # Build 336: _ordner_eintraege() statt listdir() plus isdir() je
    # Eintrag - siehe dort, derselbe Grund wie beim Arcade-Ordner.
    try:
        entries = _ordner_eintraege(path)
    except OSError:
        return node
    # Einmal pro Ordner abfragen statt pro Datei - der Schalter ist eine
    # Dateisystem-Pruefung, und die soll bei mehreren tausend ROMs nicht
    # tausendfach laufen.
    _filter_an = rom_filter_enabled()
    # NEU (Build 156): ein Ordner mit genau einem Spiel wird durch
    # dieses Spiel ersetzt. Betrifft vor allem CD-Systeme, bei denen
    # jedes Spiel in einem eigenen Ordner liegt, weil eine .cue
    # mehrere .bin mitbringt - siehe _einzelspiel() und
    # einzelordner_aufloesen() in fe/settings.py.
    _einzeln = einzelordner_aufloesen()
    raw_items = []
    for entry, ist_ordner, ist_link in entries:
        full = os.path.join(path, entry)
        if ist_ordner:
            # Build 200: der Schleifenschutz, siehe SCAN_MAX_TIEFE.
            if _tiefe + 1 >= SCAN_MAX_TIEFE:
                _scan_schleife_melden("zu tief verschachtelt", full)
                continue
            if ist_link:
                try:
                    _kind_real = os.path.realpath(full)
                except OSError:
                    continue
            else:
                # Kein Link - dann ist der echte Pfad der des Vaters plus
                # Name, ohne einen einzigen Systemaufruf.
                _kind_real = os.path.join(_real, entry)
            if _kind_real in _vorfahren:
                _scan_schleife_melden("Symlink-Schleife", full)
                continue
            sub = _scan_folder_tree(full, syskey, rbf, extmap,
                                    _tiefe + 1,
                                    _vorfahren + (_kind_real,),
                                    _kind_real)
            nur = _einzelspiel(sub) if _einzeln else None
            if nur is not None:
                raw_items.append(nur)
            elif sub["folders"] or sub["items"]:
                node["folders"][entry] = sub
        else:
            name, ext = os.path.splitext(entry)
            ext = ext.lower()
            # NEU (Build 121): ein Archiv ist fuer uns ein Ordner. Kein
            # System fuehrt ".zip" als ROM-Endung, ein Archiv war damit
            # bisher schlicht unsichtbar. _zip_baum() liest nur das
            # Inhaltsverzeichnis - entpackt wird nie etwas.
            if ext == ".zip" and ext not in extmap:
                sub = _zip_baum(full, syskey, rbf, extmap, _filter_an)
                nur = _einzelspiel(sub) if _einzeln else None
                if nur is not None:
                    raw_items.append(nur)
                elif sub["folders"] or sub["items"]:
                    node["folders"][entry] = sub
                continue
            if name.lower() in IGNORE_ROM_BASENAMES:
                continue
            # NEU (Nutzerwunsch: "dass jeder wirklich das angezeigt
            # bekommt, was er auch in seinen ROM-Ordnern sieht"):
            # diese beiden Filter liefen bisher IMMER. Jetzt nur noch,
            # wenn sie ausdruecklich eingeschaltet sind - siehe
            # rom_filter_enabled() in fe/settings.py fuer die
            # Begruendung. Standard ist AUS.
            if _filter_an:
                if _is_junk(name):
                    continue
                if _is_japan_only(name):
                    continue
            if ext in extmap:
                raw_items.append((name, "game",
                                  (full, ext, syskey, rbf, extmap[ext])))
    node["items"] = _dedupe_items(raw_items)
    return node

def _scan_games_disk(progress_cb=None, only_syskeys=None):
    """Fuer jedes bekannte System die ROMs einsammeln. Rueckgabe: Liste
    (Anzeigename, Baumknoten, Systemkey) - der Baumknoten spiegelt die
    eigene Ordnerstruktur 1:1 wider (beliebig tief verschachtelt),
    statt wie bisher alles in eine flache Liste zu quetschen. Das
    Frontend zeigt Unterordner als eigene Eintraege, die man oeffnen
    kann - genau wie auf dem Datentraeger abgelegt.

    Bekannte Boot-/Testdateien (IGNORE_ROM_BASENAMES) sowie Beta/Proto/
    Demo/Hack/Bad-Dump-Tags (JUNK_TAGS) werden ausgefiltert. Mehrfach-
    Regionen desselben Spiels werden INNERHALB jedes einzelnen Ordners
    zu EINEM Eintrag zusammengefasst (beste Region gewinnt,
    REGION_PRIORITY).

    NEU (Phase 2, inkrementelles Scannen): only_syskeys - wenn gesetzt
    (Menge von Systemkeys), werden NUR diese Systeme tatsaechlich von
    der Platte gelesen, alle anderen komplett uebersprungen (kein
    os.listdir(), keine Ordner-Tiefensuche fuer sie). scan_games()
    fuegt die uebersprungenen Systeme anschliessend aus dem
    vorhandenen Cache wieder hinzu - siehe dortiger Kommentar. Bei
    only_syskeys=None (Vorgabe) unveraendertes Verhalten: alle Systeme
    werden gescannt, wie bisher."""
    cats = []
    # Unterordner, die ein ANDERER Eintrag (egal ob GAME_SYSTEMS oder
    # OPTIONAL_GAME_SYSTEMS) exklusiv fuer sich beansprucht (z.B.
    # "ZELDA_MSU" oder "SMW_HACKS" unter "SNES"), muessen aus der
    # REGULAEREN Kategorie desselben Basisordners ausgeschlossen werden -
    # sonst wuerden dieselben ROMs zusaetzlich unter der normalen SNES-
    # Kategorie auftauchen und liessen sich dort versehentlich mit dem
    # falschen Core statt dem dafuer vorgesehenen starten. Nur EIN
    # Ordner tief beruecksichtigt (passend zu den bisherigen
    # Anwendungsfaellen) - Schluessel ist der oberste Ordnername (z.B.
    # "SNES"), Wert die Menge auszuschliessender direkter
    # Unterordnernamen (z.B. {"ZELDA_MSU", "SMW_HACKS"}).
    claimed_subfolders = {}
    for _d, _sk, sub_folders, _r, _e in GAME_SYSTEMS:
        for f in sub_folders:
            if "/" in f:
                top, sub = f.split("/", 1)
                claimed_subfolders.setdefault(top, set()).add(sub.split("/", 1)[0])
    for _d, _sk, opt_folders, _r, _e, _core in OPTIONAL_GAME_SYSTEMS:
        for f in opt_folders:
            if "/" in f:
                top, sub = f.split("/", 1)
                claimed_subfolders.setdefault(top, set()).add(sub.split("/", 1)[0])
    # BUILD 341: JE SYSTEM EIN AUFTRAG, MEHRERE GLEICHZEITIG.
    #
    # Rueckmeldung eines NAS-Nutzers: die erste Einrichtung dauert sehr
    # lange. Das Einlesen lief System fuer System, Ordner fuer Ordner, und
    # jeder Zugriff wartete auf die Antwort des NAS, bevor der naechste
    # losging - auf der Karte Mikrosekunden, ueber das Netz Millisekunden
    # je Zugriff. Die Zeit war fast reines WARTEN, und Warten laesst sich
    # ueberlappen: waehrend ein Faden auf das NAS wartet, gibt Python die
    # GIL frei, und der naechste fragt schon.
    #
    # WAS GLEICH BLEIBT: die Reihenfolge der Kategorien (die Ergebnisse
    # werden nach Auftragsnummer zusammengesetzt, nicht nach Fertigwerden)
    # und JEDES Zeichnen - progress_cb laeuft nur hier im aufrufenden
    # Faden, nie in einem Arbeitsfaden. Ein Fehler in einem System kostet
    # nur dieses System.
    def _system_einlesen(disp, syskey, folders, rbf, extmap, core_check=None,
                         optional=False):
        t0 = time.monotonic()
        if optional and optional_core_file(core_check) is None:
            return None
        sys_node = _empty_node()
        seen_roots = set()
        for base in fe.paths.GAMES_BASES:
            if not os.path.isdir(base):
                continue
            for folder in folders:
                root = os.path.join(base, folder)
                real = os.path.realpath(root)
                if not os.path.isdir(root) or real in seen_roots:
                    continue
                seen_roots.add(real)
                sub_node = _scan_folder_tree(root, syskey, rbf, extmap)
                _merge_node(sys_node, sub_node)
            if not optional:
                for excluded in claimed_subfolders.get(folder, ()):
                    sys_node["folders"].pop(excluded, None)
        if optional:
            # Build 330: die Sammlungen der Computer (AmigaVision-Listen,
            # 0MHz-MGLs) - siehe fe/computer.py. Ein Fehler dort darf das
            # Einlesen der anderen Systeme nicht kosten.
            # ("import fe.computer" hier drin machte "fe" in der ganzen
            # Funktion lokal - deshalb der Umweg ueber "as".)
            try:
                import fe.computer as _computer
                _computer.knoten_ergaenzen(syskey, sys_node, rbf)
            except Exception as e:                       # noqa: BLE001
                LOG("Computer: %s nicht ergaenzt: %s" % (syskey, e))
        if sys_node["folders"] or sys_node["items"]:
            # Build 341: je System eine Zeile - damit ist am Log eines
            # Nutzers zu sehen, WO die Zeit bleibt, statt es zu vermuten.
            LOG("Einlesen: %s - %d Eintraege, %.0f ms"
                % (syskey, _node_count(sys_node),
                   (time.monotonic() - t0) * 1000.0))
            return (disp, sys_node, syskey)
        return None

    auftraege = []
    for disp, syskey, folders, rbf, extmap in GAME_SYSTEMS:
        if only_syskeys is not None and syskey not in only_syskeys:
            continue
        auftraege.append((disp, (disp, syskey, folders, rbf, extmap)))
    # OPTIONALE Systeme (Nutzerwunsch: SNES_Tracker-Core "wie ein
    # eigenes System behandeln, falls installiert - falls NICHT
    # installiert darf das auch nicht mit angezeigt werden"): dieselbe
    # Scan-Logik, aber VORAB die core_check_path-Datei pruefen - fehlt
    # sie, wird gar nicht erst gescannt.
    for disp, syskey, folders, rbf, extmap, core_check_path \
            in OPTIONAL_GAME_SYSTEMS:
        if only_syskeys is not None and syskey not in only_syskeys:
            continue
        auftraege.append((disp, (disp, syskey, folders, rbf, extmap,
                                 core_check_path, True)))

    ergebnisse = [None] * len(auftraege)
    faeden = max(1, min(_scan_faeden(), len(auftraege) or 1))
    t_alle = time.monotonic()
    if faeden == 1:
        for nr, (disp, args) in enumerate(auftraege):
            if progress_cb:
                try:
                    progress_cb(nr, len(auftraege), disp)
                except Exception:                        # noqa: BLE001
                    pass
            try:
                ergebnisse[nr] = _system_einlesen(*args)
            except Exception:                            # noqa: BLE001
                LOG("Einlesen: %s fehlgeschlagen:\n%s"
                    % (disp, traceback.format_exc()))
    else:
        import concurrent.futures as _cf
        with _cf.ThreadPoolExecutor(max_workers=faeden,
                                    thread_name_prefix="einlesen") as pool:
            laufend = {pool.submit(_system_einlesen, *args): (nr, disp)
                       for nr, (disp, args) in enumerate(auftraege)}
            fertig = 0
            for zukunft in _cf.as_completed(laufend):
                nr, disp = laufend[zukunft]
                try:
                    ergebnisse[nr] = zukunft.result()
                except Exception:                        # noqa: BLE001
                    LOG("Einlesen: %s fehlgeschlagen:\n%s"
                        % (disp, traceback.format_exc()))
                if progress_cb:
                    try:
                        progress_cb(fertig, len(auftraege), disp)
                    except Exception:                    # noqa: BLE001
                        pass
                fertig += 1
    cats.extend(e for e in ergebnisse if e is not None)
    # Build 341: was an Zips neu gelesen wurde, fuer das naechste Mal
    # merken. Aufraeumen nur nach einem VOLLSTAENDIGEN Einlesen - bei
    # einem Teil-Einlesen (only_syskeys) waeren die anderen Systeme
    # sonst "nicht gesehen".
    zip_index_speichern(alle_gesehen=only_syskeys is None)
    LOG("Einlesen: %d Systeme in %.0f ms (%d Faeden)"
        % (len(cats), (time.monotonic() - t_alle) * 1000.0, faeden))
    return cats


# Build 341: wieviele Systeme gleichzeitig eingelesen werden. Ueber das
# Netz bringt Ueberlappen am meisten (fast nur Warten); auf der Karte
# weniger, weil dort auch gerechnet wird und der MiSTer zwei Kerne hat.
SCAN_FAEDEN_NETZ = 6
SCAN_FAEDEN_LOKAL = 2


def _scan_faeden():
    """6 Faeden, wenn eine Netzfreigabe eingehaengt ist, sonst 2."""
    try:
        return SCAN_FAEDEN_NETZ if _has_network_mount() else SCAN_FAEDEN_LOKAL
    except Exception:                                    # noqa: BLE001
        return 1
