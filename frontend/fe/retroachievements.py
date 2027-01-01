#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RetroAchievements-Integration (optional - komplett unsichtbar, solange
nicht eingerichtet): Konfiguration, Fortschritts-/Erfolgs-Abruf per
RA-Web-API, Erfolgs-Cache, Name/System-Zuordnung zwischen unseren
Spielenamen und RAs Datenbank. Ausgelagert aus frontend.py
(Modularisierung, Git-Branch 'modular-refactor').
"""
import os, json, time, re, threading, traceback
import fe.atomar as ATOMAR  # Build 423: ganz oder gar nicht
# Build 408: erst beim ersten Gebrauch geladen (fe/faul.py) - der Abruf
# laeuft ohnehin in einem Faden nach dem ersten Bild.
from fe.faul import Modul as _Modul
urllib = _Modul("urllib")
from fe.log import LOG
from fe.zwischenspeicher import hole as _hole, vergessen as _vergessen
from fe.art import BADGES

def _has_network():
    """Prueft, ob irgendein Netzwerk-Interface eine Adresse hat - siehe
    ausfuehrlichen Kommentar in fe/scan.py (dort dieselbe Funktion,
    bewusst dupliziert statt importiert, gleicher Grund: frontend.py
    braucht die Original-Kopie ebenfalls, ein Ruecksfall-Import haette
    einen Zirkelbezug ausgeloest)."""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.1)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return bool(ip) and not ip.startswith("127.")
    except OSError:
        return False

def _load_json_dict(path):
    """Generischer JSON-Dict-Lader - bewusst dupliziert (siehe
    frontend.py, wird auch von der 'Versteckte Erfolge'-Sektion
    gebraucht, die noch nicht ausgelagert ist)."""
    try:
        with open(path) as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}

def _save_json_dict(path, data):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with ATOMAR.datei(path) as f:
            json.dump(data, f)
    except OSError:
        pass

# RETROACHIEVEMENTS (optional - komplett unsichtbar, solange nicht
# eingerichtet)
#
# Einrichtung per SSH/Texteditor (keine Bildschirmtastatur im Frontend -
# ein API-Schluessel waere per Steuerkreuz kaum eintippbar): Datei mit
# zwei Zeilen, erste der RA-Benutzername, zweite der Web-API-Schluessel
# (aus dem eigenen RA-Kontrollbereich, Abschnitt "Keys").
RA_CONFIG_FILE = "/media/fat/frontend/retroachievements.cfg"

def load_ra_config():
    """Liest Benutzername + API-Schluessel aus RA_CONFIG_FILE. Liefert
    (benutzername, schluessel) oder (None, None), wenn die Datei fehlt,
    leer ist oder nicht mindestens zwei nicht-leere Zeilen enthaelt -
    JEDER Fehlerfall wird als "nicht eingerichtet" behandelt, nie als
    Absturz. Das ist bewusst die EINZIGE Stelle, die entscheidet, ob
    RetroAchievements ueberhaupt aktiv ist - alle anderen RA-Funktionen
    bauen darauf auf."""
    try:
        with open(RA_CONFIG_FILE) as f:
            lines = [ln.strip() for ln in f.readlines()]
    except OSError:
        return None, None
    lines = [ln for ln in lines if ln]   # leere Zeilen ueberspringen
    if len(lines) < 2:
        return None, None
    return lines[0], lines[1]

# NEUES FEATURE (Nutzerwunsch: "ich würde gerne die Option haben, die
# RetroAchievements von dort [System-Menue] an und aus zu schalten" -
# bisher gab es im System-Menue unter "RetroAchievements" NUR "neu
# laden", ein tatsaechliches Abschalten ging ausschliesslich durch
# Loeschen/Umbenennen von RA_CONFIG_FILE per SSH). Bewusst GETRENNT von
# der Einrichtung selbst (Benutzername+API-Schluessel bleiben beim
# Deaktivieren unangetastet - ein spaeteres Wiedereinschalten braucht
# keine erneute Einrichtung) - reiner lokaler Ein/Aus-Schalter nach
# demselben "Standard an, per Markierungsdatei abschaltbar"-Muster wie
# die uebrigen kleinen Ein/Aus-Einstellungen (siehe fe/settings.py).
RA_DISABLED_FLAG = "/media/fat/frontend/retroachievements_disabled"

def ra_toggle_enabled():
    """NUR der lokale Ein/Aus-Schalter selbst (unabhaengig davon, ob
    ueberhaupt Zugangsdaten hinterlegt sind) - fuer die tatsaechlich
    massgebliche Kombination aus beidem siehe ra_enabled() unten."""
    return not os.path.exists(RA_DISABLED_FLAG)

def toggle_ra_enabled():
    # Der Zwischenspeicher muss weg, sonst wirkt das Umschalten erst
    # nach einer halben Sekunde - und genau dort schaut man hin.
    _vergessen()
    if ra_toggle_enabled():
        try:
            os.makedirs(os.path.dirname(RA_DISABLED_FLAG), exist_ok=True)
            open(RA_DISABLED_FLAG, "w").close()
        except OSError:
            pass
    else:
        try:
            os.remove(RA_DISABLED_FLAG)
        except OSError:
            pass
    _vergessen()

def ra_enabled():
    """Kurzform: ist RetroAchievements gerade tatsaechlich aktiv? Das
    ist der Fall, wenn (a) Zugangsdaten hinterlegt sind UND (b) der
    Nutzer es nicht ueber den Ein/Aus-Schalter (ra_toggle_enabled())
    manuell pausiert hat. Bewusst als EINZIGE kombinierte Pruefung -
    ALLE anderen RA-Funktionen im Frontend (Fortschrittsanzeige,
    Abzeichen, Erfolgs-Vitrine, Bestenlisten/Meilensteine) bauen
    darauf auf, ein Aus-/Wiedereinschalten wirkt dadurch ueberall
    sofort konsistent, ohne jede einzelne Aufrufstelle einzeln
    anzupassen. Betrifft NICHT find_ra_core()/die RA-Core-Auswahl beim
    Betreten eines Systems (fe/ra_core.py) - das ist ein unabhaengiger
    Mechanismus (welche Core-BINARY gestartet wird), der weiterhin
    unveraendert funktioniert, auch wenn hier pausiert wurde."""
    # GEAENDERT (Build 135): ueber den kurzlebigen Zwischenspeicher.
    #
    # Diese Funktion ist die EINE gemeinsame Pruefung fuer alles rund um
    # RetroAchievements und wird entsprechend oft gerufen - unter
    # anderem bei jedem Bild. Jeder Aufruf oeffnete dabei
    # /media/fat/frontend/retroachievements.cfg. Auf einer SD-Karte
    # kostet das 1-5 ms, gelegentlich mehr, und es war einer der fuenf
    # Kartenzugriffe je Scrollschritt (siehe fe/zwischenspeicher.py).
    #
    # Gemerkt wird nur das ERGEBNIS (ja/nein), nicht die Zugangsdaten.
    # Der Schreibweg dieser Datei bleibt voellig unberuehrt.
    def _pruefen():
        u, k = load_ra_config()
        return u is not None and k is not None and ra_toggle_enabled()
    return _hole(("ra_enabled", RA_CONFIG_FILE, RA_DISABLED_FLAG), _pruefen)

RA_API_URL = "https://retroachievements.org/API/API_GetUserCompletionProgress.php"

def fetch_ra_progress(username, api_key, timeout=5.0):
    """Fragt bei RetroAchievements die komplette Fortschrittsliste des
    Nutzers ab (ein Aufruf fuer ALLE Spiele, mit denen er je zu tun
    hatte). Liefert eine Liste von (titel, systemname, erreicht,
    moeglich)-Tupeln, oder None bei JEDEM Fehler (kein Internet,
    falscher Schluessel, Zeitueberschreitung, unerwartete Antwort) -
    NIE eine Ausnahme nach aussen, das ruft aus einem Hintergrund-
    Thread heraus auf (siehe Schritt 3) und darf den Rest des
    Frontends unter keinen Umstaenden beeintraechtigen.

    EHRLICHER HINWEIS: die genauen Feldnamen der Antwort sind anhand
    der oeffentlichen RA-API-Dokumentation nachgebaut, aber NICHT gegen
    den echten Server verifiziert (in dieser Umgebung nicht moeglich).
    Deshalb werden mehrere plausible Feldnamen-Varianten akzeptiert und
    JEDES fehlende/anders benannte Feld fuehrt zu einem stillen
    Auslassen dieses EINEN Eintrags statt einem Abbruch - falls sich
    beim ersten echten Test ein Feldname als falsch herausstellt,
    liefert die Funktion einfach eine leere oder unvollstaendige Liste
    statt abzustuerzen."""
    entries = ra_fortschritt_roh(username, api_key, timeout)
    return None if entries is None else _ra_fortschritt_lesen(entries)


def ra_fortschritt_roh(username, api_key, timeout=5.0):
    """Die Eintraege, wie RA sie schickt (Build 480 auch fuer
    fe/pc_erfolge.py), oder None. Bricht es auf einer spaeteren Seite ab,
    zaehlt, was schon da ist."""
    # BUILD 327: ALLE SEITEN. Die Abfrage liefert ohne Angabe nur die
    # ersten 100 Spiele (Parameter c, hoechstens 500, dazu o = Versatz) -
    # wer mit mehr Spielen zu tun hatte, sah bei den uebrigen nie einen
    # Fortschritt. Jetzt Seite fuer Seite, bis "Total" erreicht ist oder
    # eine Seite leer bleibt; hoechstens RA_SEITEN_MAX Seiten.
    entries = []
    versatz = 0
    for _seite in range(RA_SEITEN_MAX):
        try:
            params = urllib.parse.urlencode(
                {"u": username, "y": api_key, "c": RA_SEITE, "o": versatz})
            url = RA_API_URL + "?" + params
            req = urllib.request.Request(url, headers={"User-Agent": "MiSTerFrontend/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status != 200:
                    LOG("fetch_ra_progress: HTTP-Status %d" % resp.status)
                    return entries or None
                raw = resp.read()
            data = json.loads(raw)
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as e:
            LOG("fetch_ra_progress: fehlgeschlagen: %s" % e)
            return entries or None
        gesamt = None
        if isinstance(data, dict):
            seite = data.get("Results") or data.get("results") or []
            try:
                gesamt = int(data.get("Total") or data.get("total") or 0)
            except (TypeError, ValueError):
                gesamt = None
        elif isinstance(data, list):
            seite = data
        else:
            seite = []
        if not isinstance(seite, list) or not seite:
            break
        entries.extend(seite)
        versatz += len(seite)
        if not gesamt or versatz >= gesamt or len(seite) < RA_SEITE:
            break
    return entries


# Build 327: Seitengroesse und Obergrenze fuer fetch_ra_progress().
RA_SEITE = 500
RA_SEITEN_MAX = 20

# Build 327: die hoechste Auszeichnung je RA-Spielnummer, aus derselben
# Abfrage wie der Fortschritt (Feld HighestAwardKind): "mastered"
# (alles im Hardcore-Modus), "completed" (alles, Softcore), "beaten-
# hardcore" / "beaten-softcore" (Spiel durchgespielt, nicht alle Erfolge).
# Fehlt das Feld, wird aus den Zahlen abgeleitet, was sich ableiten laesst
# (mastered/completed - "beaten" kennt nur der Server).
RA_AUSZEICHNUNGEN = {}
RA_AUSZEICHNUNGEN_STAND = [0]      # zaehlt jede neue Liste hoch
RA_AUSZEICHNUNG_ARTEN = ("mastered", "completed", "beaten-hardcore",
                         "beaten-softcore")


def ra_auszeichnung_art(roh, moeglich=0, erreicht=0, erreicht_hc=0):
    """Die Auszeichnung in einer der vier Formen aus
    RA_AUSZEICHNUNG_ARTEN - oder None. roh ist das Feld des Servers."""
    art = str(roh or "").strip().lower()
    if art in RA_AUSZEICHNUNG_ARTEN:
        return art
    try:
        moeglich, erreicht, erreicht_hc = (int(moeglich or 0),
                                           int(erreicht or 0),
                                           int(erreicht_hc or 0))
    except (TypeError, ValueError):
        return None
    if moeglich > 0 and erreicht_hc >= moeglich:
        return "mastered"
    if moeglich > 0 and erreicht >= moeglich:
        return "completed"
    return None


def _ra_fortschritt_lesen(entries):
    """Die Eintraege aller Seiten in (titel, system, erreicht, moeglich,
    spielnummer) wandeln - und nebenbei RA_AUSZEICHNUNGEN neu fuellen."""
    auszeichnungen = {}
    out = []
    for e in entries:
        if not isinstance(e, dict):
            continue
        title = e.get("Title") or e.get("title")
        system = e.get("ConsoleName") or e.get("consoleName") or e.get("console")
        total = e.get("MaxPossible") or e.get("maxPossible") or e.get("NumAchievements")
        earned = e.get("NumAwarded") or e.get("numAwarded") or e.get("NumAwardedHardcore")
        game_id = e.get("GameID") or e.get("gameId") or e.get("ID")
        if not title or not total:
            continue   # Eintrag ohne verwertbare Kernangaben - auslassen statt raten
        try:
            total = int(total)
            earned = int(earned) if earned is not None else 0
            game_id = int(game_id) if game_id is not None else None
        except (TypeError, ValueError):
            continue
        if total <= 0:
            continue
        out.append((str(title), str(system) if system else "", earned, total, game_id))
        if game_id is not None:
            art = ra_auszeichnung_art(
                e.get("HighestAwardKind") or e.get("highestAwardKind"),
                total, e.get("NumAwarded") or e.get("numAwarded") or 0,
                e.get("NumAwardedHardcore") or e.get("numAwardedHardcore")
                or 0)
            if art:
                auszeichnungen[game_id] = art
    if out:
        # Nur bei einer echten Liste ersetzen - ein leerer oder
        # fehlgeschlagener Abruf darf bekannte Auszeichnungen nicht
        # wegwischen (dieselbe Regel wie bei build_ra_lookup()).
        RA_AUSZEICHNUNGEN.clear()
        RA_AUSZEICHNUNGEN.update(auszeichnungen)
        RA_AUSZEICHNUNGEN_STAND[0] += 1
    return out

def fetch_ra_progress_bounded(timeout=5.0):
    """Holt die RA-Fortschrittsliste, FALLS eingerichtet und ein
    lokales Netzwerk vorhanden ist - in einem separaten Thread mit
    hartem Zeitlimit, exakt dasselbe Prinzip wie
    sync_system_clock_from_ntp() (siehe dort fuer die Begruendung:
    haengende DNS-Aufloesung wird von urlopen()s eigenem timeout NICHT
    zuverlaessig erfasst). Liefert None, wenn nicht eingerichtet, kein
    Netzwerk vorhanden ist, oder die Abfrage fehlschlaegt/zu lange
    braucht - NIE eine Ausnahme, NIE eine Verzoegerung ueber `timeout`
    Sekunden hinaus."""
    username, api_key = load_ra_config()
    if username is None:
        return None
    if not _has_network():
        return None
    result = {"data": None}
    def worker():
        result["data"] = fetch_ra_progress(username, api_key, timeout=timeout)
    th = threading.Thread(target=worker, daemon=True)
    th.start()
    th.join(timeout=timeout + 0.5)
    return result["data"]

# ----------------------------------------------------------------------------
# EINZELNE ERFOLGSLISTE EINES SPIELS (Nutzerwunsch: "Trophaeen-Vitrine")
#
# Bewusst als EIGENSTAENDIGE, separate Funktion aufgebaut - nutzt zwar
# dieselben Grundbausteine (load_ra_config(), _has_network(), dasselbe
# Zeitlimit-Prinzip) wie die bestehende Fortschrittsabfrage, aendert
# aber NICHTS an ihr. Ruft einen ANDEREN RA-Endpunkt auf (Erfolgsdetails
# zu EINEM Spiel statt der Sammelliste ueber alle Spiele).
RA_GAME_API_URL = "https://retroachievements.org/API/API_GetGameInfoAndUserProgress.php"

def fetch_ra_game_achievements(game_id, timeout=5.0):
    """Fragt bei RetroAchievements die komplette Erfolgsliste EINES
    Spiels ab (Name, Beschreibung, Punkte, Badge-Name, freigeschaltet/
    wann, Hardcore-Status). Liefert eine Liste von (titel, beschreibung,
    punkte, badge_name, freigeschaltet, datum, hardcore)-Tupeln,
    sortiert nach RAs eigener Anzeigereihenfolge, oder None bei JEDEM
    Fehler - NIE eine Ausnahme nach aussen.

    NEU (Nutzerwunsch: "wir unterscheiden gar nicht zwischen Softcore-
    oder Hardcore-Mode bei den Erfolgen"): RA liefert pro Erfolg zwei
    getrennte Freischalt-Zeitstempel - "DateEarned" (Softcore) und
    "DateEarnedHardcore" (Hardcore, wird bei einem Hardcore-Unlock
    IMMER zusaetzlich zum Softcore-Zeitstempel gesetzt, RA behandelt
    einen Hardcore-Unlock also als "beides"). Bisher wurde nur EINER
    von beiden ausgewertet ("welcher zuerst da ist"), der Modus selbst
    ging dabei verloren - ein Hardcore- und ein Softcore-Erfolg sahen
    in der F6-Vitrine identisch aus. Das neue siebte Tupel-Element
    "hardcore" haelt jetzt fest, ob ausdruecklich ein
    Hardcore-Zeitstempel vorlag.

    EHRLICHER HINWEIS: wie bei fetch_ra_progress() sind die genauen
    Feldnamen anhand der oeffentlichen API-Dokumentation nachgebaut,
    nicht gegen den echten Server verifiziert. Mehrere plausible
    Feldnamen-Varianten werden akzeptiert, ein einzelner fehlerhafter
    Erfolgs-Eintrag wird stillschweigend ausgelassen statt die ganze
    Liste abzubrechen."""
    username, api_key = load_ra_config()
    if username is None:
        return None
    try:
        params = urllib.parse.urlencode({"u": username, "y": api_key, "g": game_id})
        url = RA_GAME_API_URL + "?" + params
        req = urllib.request.Request(url, headers={"User-Agent": "MiSTerFrontend/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                LOG("fetch_ra_game_achievements: HTTP-Status %d" % resp.status)
                return None
            raw = resp.read()
        data = json.loads(raw)
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as e:
        LOG("fetch_ra_game_achievements: fehlgeschlagen: %s" % e)
        return None
    if not isinstance(data, dict):
        return None
    achievements = data.get("Achievements") or data.get("achievements")
    if not isinstance(achievements, dict):
        return None

    out = []
    for ach in achievements.values():
        if not isinstance(ach, dict):
            continue
        title = ach.get("Title") or ach.get("title")
        desc = ach.get("Description") or ach.get("description") or ""
        points = ach.get("Points") or ach.get("points")
        badge = ach.get("BadgeName") or ach.get("badgeName")
        order = ach.get("DisplayOrder") or ach.get("displayOrder") or 0
        date_earned_sc = ach.get("DateEarned") or ach.get("dateEarned")
        date_earned_hc = ach.get("DateEarnedHardcore") or ach.get("dateEarnedHardcore")
        date_earned = date_earned_hc or date_earned_sc
        if not title:
            continue
        try:
            points = int(points) if points is not None else 0
            order = int(order) if order is not None else 0
        except (TypeError, ValueError):
            points, order = 0, 0
        out.append((str(title), str(desc), points, str(badge) if badge else None,
                    bool(date_earned), str(date_earned) if date_earned else None, order,
                    bool(date_earned_hc)))
    out.sort(key=lambda a: a[6])   # RAs eigene Anzeigereihenfolge
    return [(a[0], a[1], a[2], a[3], a[4], a[5], a[7]) for a in out]

def fetch_ra_game_achievements_bounded(game_id, timeout=5.0):
    """Wie fetch_ra_game_achievements(), aber zeitlich hart begrenzt in
    einem separaten Thread - exakt dasselbe Prinzip wie
    fetch_ra_progress_bounded() (siehe dort fuer die Begruendung)."""
    if not _has_network():
        return None
    result = {"data": None}
    def worker():
        result["data"] = fetch_ra_game_achievements(game_id, timeout=timeout)
    th = threading.Thread(target=worker, daemon=True)
    th.start()
    th.join(timeout=timeout + 0.5)
    return result["data"]

# BUGFIX/NEUES FEATURE (Nutzerwunsch: F6-Erfolgsliste dauert "ganz
# schoen" lang, laesst sich das speichern/beschleunigen?): bisher
# holte draw_ra_showcase_screen() die komplette Erfolgsliste bei
# JEDEM Aufruf frisch aus dem Netz (bis zu 5s Zeitlimit), auch wenn
# man kurz zuvor schon dasselbe Spiel angesehen hatte - kein eigener
# Cache in der ersten Fassung (siehe damaliger Kommentar: "kann
# spaeter ergaenzt werden, sobald sich das Format in der Praxis
# bewaehrt hat" - hat es jetzt). Kurzlebiger, dateibasierter Cache
# (15 Minuten) nach demselben Prinzip wie BadgeCache/ArtCache: kurz
# genug, dass frisch verdiente Erfolge zeitnah als "freigeschaltet"
# auftauchen, lang genug, um wiederholtes Ansehen desselben Spiels
# (z.B. waehrend einer Session mehrfach F6 druecken) spuerbar zu
# beschleunigen.
RA_ACHIEVEMENTS_CACHE_FILE = "/media/fat/frontend/ra_achievements_cache.json"
RA_ACHIEVEMENTS_CACHE_TTL = 900   # 15 Minuten

def _load_ra_achievements_cache():
    try:
        with open(RA_ACHIEVEMENTS_CACHE_FILE) as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}

def _save_ra_achievements_cache(cache):
    try:
        os.makedirs(os.path.dirname(RA_ACHIEVEMENTS_CACHE_FILE), exist_ok=True)
        with ATOMAR.datei(RA_ACHIEVEMENTS_CACHE_FILE) as f:
            json.dump(cache, f)
    except OSError:
        pass

# NEUES FEATURE (Nutzerwunsch: F6-Erfolgsvitrine soll "schneller
# einblenden" - bisher blockierte draw_ra_showcase_screen() bei
# abgelaufenem/fehlendem Cache-Eintrag bis zu 5s auf den Netzwerkabruf,
# bevor ueberhaupt eine Erfolgsliste zu sehen war): Stale-while-
# revalidate - IST bereits ein (auch veralteter) Cache-Eintrag da,
# wird der SOFORT zurueckgegeben (kein Warten), waehrend im
# Hintergrund-Thread ein frischer Abruf angestossen wird, der den
# Cache fuer den NAECHSTEN F6-Aufruf desselben Spiels aktualisiert.
# Nur beim ALLERERSTEN Ansehen eines Spiels (noch gar kein Cache-
# Eintrag vorhanden) bleibt ein einmaliger, kurzer synchroner Abruf
# noetig - da gibt es schlicht noch nichts Vorhandenes zum Anzeigen.
# _ra_achievements_refresh_inflight verhindert parallele Mehrfach-
# abrufe fuer dasselbe Spiel bei schnell wiederholtem F6-Druecken.
_ra_achievements_refresh_inflight = set()
_ra_achievements_refresh_lock = threading.Lock()

# NEU (Nutzerwunsch: F6-Erfolgs-Vitrine soll spuerbar schneller
# erscheinen): der Stale-while-revalidate-Cache oben beschleunigt
# bislang nur die TEXT-Erfolgsliste selbst - die Badge-ICONS wurden
# bisher ausschliesslich beim tatsaechlichen F6-Aufruf nachgeladen
# (draw_ra_showcase_screen() in frontend.py, dort noch dazu
# NACHEINANDER statt parallel), nie im Voraus. Bei einem zwar
# vorgewaermten (Text schon da), aber noch nie zuvor ANGESEHENEN Spiel
# mit vielen Erfolgen war genau das der spuerbare Rest-Bremsklotz.
# BADGES.get() (siehe fe/art.py, BadgeCache) cacht dauerhaft auf der
# SD-Karte - ein Icon wird dadurch nie zweimal aus dem Netz geholt,
# dieser Aufruf hier kostet fuer bereits vorhandene Icons praktisch
# nichts.
# BUGFIX/PERFORMANCE (Nutzer-Rueckmeldung: "es nervt total wenn ich in
# meiner gameboy sammlung oder sonst einer sammlung rumscrolle und
# wieder auf zurueck gehe das das teilweise sekunden braucht"):
# _prewarm_ra_achievements() in frontend.py prueft zwar VOR jedem Spiel,
# ob der Nutzer gerade aktiv ist (pausiert sonst) - aber einmal
# gestartet, dekodierte diese Funktion hier bislang ALLE Badge-Icons
# eines Spiels am Stueck durch, ohne zwischendurch nochmal nachzusehen.
# decode_png() (fe/art.py) ist reiner, interpretierter Python-Code ohne
# C-Beschleunigung (~3ms/Icon schon auf schneller x86-Hardware, auf dem
# MiSTer-ARM-Kern deutlich mehr) - bei einem Spiel mit vielen Erfolgen
# (30-80 Icons) hielt der Hintergrund-Thread den GIL damit am Stueck
# potenziell mehrere hundert Millisekunden bis über eine Sekunde fest
# und bremste dadurch den Haupt-Zeichen-/Eingabe-Thread genau dann aus,
# wenn der Nutzer zufaellig mitten in diesem Fenster wieder anfing zu
# scrollen/zurueckzugehen - das erklaert das "teilweise Sekunden"-
# Stocken, das dabei nicht auf Arcade beschraenkt war.
#
# Fix: optionaler should_abort()-Callback wird jetzt nach JEDEM
# einzelnen Icon geprueft (nicht nur einmal vor dem ganzen Spiel) -
# wird der Nutzer waehrenddessen aktiv, bricht das Vorwaermen fuer
# dieses Spiel sofort ab. Die uebrigen Icons dieses Spiels werden dann
# einfach beim naechsten echten Leerlauf nachgeholt (oder ganz normal
# erst beim tatsaechlichen F6-Aufruf geladen, wie vor dem Icon-
# Vorwaermen-Feature) - kein Datenverlust, nur etwas weniger
# Vorab-Beschleunigung fuer dieses eine unterbrochene Spiel.
# should_abort bleibt None (= nie abbrechen) fuer den stale-while-
# revalidate-Refresh unten in fetch_ra_game_achievements_cached() -
# der laeuft ja bereits WAEHREND der Nutzer sich das Spiel auf dem
# F6-Bildschirm ansieht, dort ist ein Abbruch nicht sinnvoll.
def _prewarm_badge_icons(achievements, should_abort=None):
    for entry in achievements or []:
        if should_abort is not None and should_abort():
            break
        badge = entry[3] if len(entry) > 3 else None
        if badge:
            try:
                BADGES.get(badge)
            except Exception:
                pass   # Icon-Vorwaermen darf den Hintergrund-Thread nie stoeren

def _refresh_ra_achievements_background(game_id, timeout=5.0, should_abort=None):
    key = str(game_id)
    with _ra_achievements_refresh_lock:
        if key in _ra_achievements_refresh_inflight:
            return
        _ra_achievements_refresh_inflight.add(key)
    try:
        data = fetch_ra_game_achievements_bounded(game_id, timeout=timeout)
        if data is not None:
            cache = _load_ra_achievements_cache()
            cache[key] = {"ts": time.time(), "data": data}
            _save_ra_achievements_cache(cache)
            _prewarm_badge_icons(data, should_abort=should_abort)
    finally:
        with _ra_achievements_refresh_lock:
            _ra_achievements_refresh_inflight.discard(key)

# BUGFIX/ABSTURZ (Nutzer-Rueckmeldung: "nach dem letzten Update, wenn
# ich jetzt ein Spiel auswaehle und F6 druecke, flieg ich komplett aus
# dem Frontend raus und lande im OSD"): direkte Folge der neuen
# Hardcore/Softcore-Unterscheidung von eben - fetch_ra_game_achievements()
# liefert seitdem pro Erfolg ein 7-Tupel (mit dem neuen "hardcore"-Feld
# am Ende) statt wie vorher ein 6-Tupel. draw_ra_showcase_screen() in
# frontend.py wurde zwar entsprechend angepasst - ABER: RA_ACHIEVEMENTS_
# CACHE_FILE auf der SD-Karte enthaelt bei jedem, der das Frontend
# schon vor diesem Update benutzt hat, noch massenhaft Eintraege im
# ALTEN 6-Tupel-Format. fetch_ra_game_achievements_cached() gibt einen
# vorhandenen Cache-Eintrag laut Stale-while-revalidate-Prinzip IMMER
# sofort zurueck, ganz ohne Formatpruefung - beim ersten F6-Druck auf
# ein Spiel, das schon VOR diesem Update einmal angesehen (oder vom
# Hintergrund-Vorwaermen erfasst) wurde, bekam draw_ra_showcase_screen()
# dadurch ploetzlich 6-elementige statt der jetzt erwarteten
# 7-elementigen Zeilen - "ValueError: not enough values to unpack"
# direkt in der Haupt-Eingabeschleife, dort NICHT abgefangen (siehe
# run()-Aufruf ganz unten in dieser Datei: ein Absturz dort wird
# geloggt und dann bewusst weitergereicht, nicht stillschweigend
# geschluckt) - genau das "raus aus dem Frontend, rein ins OSD".
#
# Fix: jede aus dem Cache gelesene Zeile wird jetzt IMMER auf exakt 7
# Elemente normalisiert - fehlt das "hardcore"-Feld (altes Format),
# wird es mit False ergaenzt (sicherste Annahme: ein vor diesem Update
# gecachter Erfolg zeigt dann uebergangsweise als "[SC]" statt "[HC]",
# bis der naechste Hintergrund-Refresh die echten Daten nachliefert -
# NIEMALS ein Absturz). Kein manuelles Loeschen von
# ra_achievements_cache.json noetig, das raeumt sich von selbst ueber
# das ohnehin bestehende 15-Minuten-TTL/Stale-while-revalidate auf.
def _normalize_achievement_row(row):
    try:
        row = tuple(row)
    except TypeError:
        return None
    if len(row) >= 7:
        return row[:7]
    if len(row) == 6:
        return row + (False,)   # altes Cache-Format ohne Hardcore-Feld
    return None   # unbrauchbare Zeile - auslassen statt abstuerzen

def _normalize_achievements_list(data):
    if data is None:
        return None
    out = []
    for row in data:
        norm = _normalize_achievement_row(row)
        if norm is not None:
            out.append(norm)
    return out

def fetch_ra_game_achievements_cached(game_id, timeout=5.0):
    """Wie fetch_ra_game_achievements_bounded(), aber mit kurzlebigem
    Cache nach dem Stale-while-revalidate-Prinzip (siehe Kommentar
    oben): ein VORHANDENER Cache-Eintrag wird IMMER sofort
    zurueckgegeben, auch wenn er aelter als RA_ACHIEVEMENTS_CACHE_TTL
    ist - in dem Fall wird zusaetzlich, nicht-blockierend, ein
    Hintergrund-Abruf gestartet, der den Cache fuer naechstes Mal
    aktualisiert. Nur wenn NOCH GAR NICHTS im Cache steht (allererster
    Blick auf dieses Spiel), erfolgt ein einmaliger synchroner Abruf.

    Jede zurueckgegebene Zeile laeuft durch _normalize_achievement_row()
    (siehe dortiger Kommentar) - schuetzt gegen Cache-Eintraege in
    einem aelteren Format, egal ob durch dieses oder ein kuenftiges
    Update entstanden."""
    cache = _load_ra_achievements_cache()
    key = str(game_id)
    entry = cache.get(key)
    now = time.time()
    if entry:
        if (now - entry.get("ts", 0)) >= RA_ACHIEVEMENTS_CACHE_TTL:
            threading.Thread(
                target=_refresh_ra_achievements_background,
                args=(game_id,), kwargs={"timeout": timeout},
                daemon=True).start()
        return _normalize_achievements_list(entry.get("data"))
    data = fetch_ra_game_achievements_bounded(game_id, timeout=timeout)
    if data is not None:
        cache[key] = {"ts": now, "data": data}
        _save_ra_achievements_cache(cache)
    return data

# ----------------------------------------------------------------------------
# NAMENS-/SYSTEM-ABGLEICH
#
# RA liefert Spieltitel + Systemnamen, keine Dateipfade - der Abgleich
# mit unserer Bibliothek laeuft ueber einen NORMALISIERTEN Namen
# (Region-/Versionsangaben, Satzzeichen, Gross-/Kleinschreibung werden
# ignoriert), zusaetzlich ueber das System abgesichert. Bewusst
# KONSERVATIV: fehlt fuer unser System eine bekannte RA-Entsprechung,
# wird lieber GAR NICHTS angezeigt als ein potenziell falscher Treffer.
# Vorbereitet statt bei jedem Aufruf neu (Build 160). Siehe die
# Begruendung bei _ra_normalize_name() darunter.
_RA_KLAMMERN = re.compile(r"\([^)]*\)|\[[^\]]*\]")
_RA_ERLAUBT = frozenset("abcdefghijklmnopqrstuvwxyz0123456789 ")


class _RaTabelle(dict):
    """Ersetzungstabelle fuer str.translate().

    WARUM EINE EIGENE KLASSE UND KEIN EINFACHES DICT: eine Tabelle mit
    den Eintraegen 0..255 laesst alles DARUEBER unveraendert stehen -
    Gedankenstrich, Sternchen, japanische Schrift. Die alte
    Regex-Fassung hat genau diese Zeichen durch ein Leerzeichen
    ersetzt. Ein Titel wie "Ys - The Oath" (mit langem Gedankenstrich)
    waere damit auf einen anderen Schluessel gefallen als vorher, und
    sein RA-Fortschritt waere lautlos verschwunden.

    Beim Schreiben von tools/test_ra_namen.py ist mir das zuerst NICHT
    aufgefallen, weil der Zufallstest dort nur Latin-1-Zeichen benutzt
    hat. Der Test kennt jetzt auch die anderen."""

    def __missing__(self, code):
        return " "


_RA_TABELLE = _RaTabelle(
    (i, (chr(i) if chr(i) in _RA_ERLAUBT else " ")) for i in range(256))
# Gemerkte Ergebnisse. Derselbe Gedanke wie bei _DISPLAY_NAME_CACHE in
# fe/naming.py, und dieselbe Begruendung fuer das fehlende Groessen-
# limit: die Eingabe sind ausschliesslich echte Dateinamen der
# gescannten Sammlung, also eine begrenzte Menge - keine unbegrenzte
# oder gegnerische Eingabe.
_RA_NAME_CACHE = {}


def _ra_normalize_name(name):
    """Normalisiert einen Titel fuer den Abgleich.

    GEAENDERT (Build 160, Messung auf dem Geraet): diese Funktion lief
    einmal je Spiel der ganzen Sammlung, jedes Mal wenn die
    RA-Erfolgsjaeger-Kategorie gebaut wurde - und das war beim Start
    der mit Abstand groesste Einzelposten:

        START davon build_ra_hunter_category()   2229 ms (von 4970 ms)

    Vier Regex-Durchlaeufe je Name. Zwei davon brauchen gar keine
    Regex: Zeichen ersetzen kann str.translate() mit einer fertigen
    Tabelle, und Leerraum zusammenziehen macht " ".join(split())
    schneller als \\s+. Die beiden Klammer-Ausdruecke sind zu einem
    vorbereiteten Muster zusammengefasst.

    Gemessen an 20000 Namen: 3,6 -> 1,6 Mikrosekunden je Name, also
    2,2-mal schneller, bei BITGENAU demselben Ergebnis (im Test gegen
    die alte Fassung geprueft, siehe tools/test_ra_namen.py).

    Der Merker darunter bringt beim ersten Durchlauf nichts - jeder
    Name kommt dort genau einmal vor. Er zahlt sich beim ZWEITEN aus:
    sobald der RA-Abruf im Hintergrund fertig ist, werden die
    Kategorien noch einmal gebaut, und dann ist dieser Schritt
    praktisch kostenlos."""
    fertig = _RA_NAME_CACHE.get(name)
    if fertig is not None:
        return fertig
    n = _RA_KLAMMERN.sub(" ", name.lower())   # (USA), [T-En] usw.
    n = n.translate(_RA_TABELLE)              # Satzzeichen -> Leerzeichen
    n = " ".join(n.split())
    _RA_NAME_CACHE[name] = n
    return n

# Bekannte Entsprechungen unserer Systemschluessel zu RA-Konsolennamen.
# BUGFIX (Nutzer-Rueckmeldung, zweite Runde: RA-Fortschritt fehlte bei
# NES/SNES und weiteren Systemen, obwohl dort laengst Achievements
# gesammelt wurden): per Recherche gegen echte RA-API-Beispiele
# bestaetigt, dass RA fuer manche Systeme LAENGERE, kombinierte Namen
# verwendet als hier eingetragen - z.B. "SNES/Super Famicom" statt
# nur "SNES", "Mega Drive" statt "Genesis Mega Drive". Der bisherige
# EXAKTE Abgleich (voller String muss 1:1 passen) schlug dadurch fuer
# genau diese Systeme IMMER fehl, obwohl die Kernbezeichnung eigentlich
# passte. Fix: siehe _ra_console_matches() weiter unten - prueft jetzt,
# ob unsere erwartete Bezeichnung als zusammenhaengende WORTFOLGE in
# RAs tatsaechlichem Namen vorkommt, nicht mehr per exaktem Vergleich.
#
# EHRLICHER HINWEIS bleibt bestehen: auch diese Kurzbezeichnungen sind
# anhand allgemeiner Kenntnis/einzelner API-Beispiele zusammengestellt,
# nicht vollstaendig gegen jedes einzelne System verifiziert - fehlt
# eine Zuordnung oder stimmt sie nicht, fuehrt das zu KEINER Anzeige
# fuer dieses System (sicherer Fehlerfall), nie zu einer falschen.
RA_CONSOLE_MAP = {
    "NES": "nes", "SNES": "snes", "Genesis": "mega drive",
    "GAMEBOY": "game boy", "GBC": "game boy color", "GBA": "game boy advance",
    "PSX": "playstation", "N64": "nintendo 64", "ARCADE": "arcade",
    "SMS": "master system", "TGFX16": "pc engine",
    # Build 494: RA fuehrt die Neo-Geo-Module unter "Arcade". "neo geo" traf
    # dort nur "Neo Geo Pocket", also ein anderes Geraet.
    "NEOGEO": "arcade", "MegaCD": "sega cd", "Saturn": "saturn",
}

# ----------------------------------------------------------------------------
# DERSELBE TITEL, ANDERS GESCHRIEBEN (Build 494)
#
# Dateien heissen "Simpsons, The - Bart vs. the World", RA sagt "The
# Simpsons: Bart vs. the World". Und manche Dateien tragen zwei Titel:
# "Bare Knuckle - Ikari no Tetsuken ~ Streets of Rage".
#
# Zuerst zaehlt immer der genaue Vergleich wie bisher. Erst wenn der
# nichts findet, werden Artikel, "and" und Wortgrenzen uebergangen.
# Geraten wird weiterhin nicht: Die Buchstaben muessen alle stimmen.
_RA_FUELL = frozenset(("the", "a", "an", "and"))
_RA_DICHT = {}


def _ra_schluessel(name):
    """Alle Schluessel eines Dateinamens: der ganze Name, dann jeder Titel
    zwischen " ~ "."""
    teile = [name]
    if " ~ " in name:
        teile += name.split(" ~ ")
    return [k for k in map(_ra_normalize_name, teile) if k]


def _ra_dicht(schluessel):
    return "".join(w for w in schluessel.split() if w not in _RA_FUELL)


def _ra_dichte_tabelle(tabelle):
    """({dichter Name: [Schluessel in tabelle]}, {ihre ersten zwei Zeichen}),
    je Tabelle einmal gerechnet.
    Die Tabelle selbst wird mitgemerkt, sonst koennte ihre id() spaeter
    einer anderen gehoeren."""
    alt = _RA_DICHT.get(id(tabelle))
    if alt is not None and alt[0] is tabelle and alt[1] == len(tabelle):
        return alt[2], alt[3]
    dicht = {}
    for k in list(tabelle):
        d = _ra_dicht(k)
        if d:
            dicht.setdefault(d, []).append(k)
    if len(_RA_DICHT) > 24:
        _RA_DICHT.clear()
    vorn = frozenset(d[:2] for d in dicht)
    _RA_DICHT[id(tabelle)] = (tabelle, len(tabelle), dicht, vorn)
    return dicht, vorn


def _ra_suchen(tabelle, name):
    """Die Werte aus tabelle, die zu diesem Dateinamen passen koennen, die
    sichersten zuerst."""
    schluessel = _ra_schluessel(name)
    for k in schluessel:
        wert = tabelle.get(k)
        if wert is not None:
            yield wert
    dicht, vorn = _ra_dichte_tabelle(tabelle)
    for k in schluessel:
        # Der Erfolgsjaeger fragt fuer jedes Spiel der Sammlung: Was schon
        # am Anfang nicht passt, wird gar nicht erst umgerechnet.
        anfang = k[:2]
        if anfang not in vorn and anfang not in ("th", "an") \
                and " " not in anfang:
            continue
        for treffer in dicht.get(_ra_dicht(k), ()):
            wert = tabelle.get(treffer) if treffer != k else None
            if wert is not None:
                yield wert


def _ra_console_matches(expected, ra_console_normalized):
    """Prueft, ob die erwartete (bereits normalisierte, ggf. mehrteilige)
    Systembezeichnung als ZUSAMMENHAENGENDE Wortfolge in RAs
    tatsaechlichem, normalisierten Konsolennamen vorkommt - z.B.
    "snes" in "snes super famicom" (Treffer), aber NICHT "nes" in
    "snes super famicom" (kein Treffer trotz Teilstring-Uebereinstimmung
    auf Zeichenebene) - reiner Wortgrenzen-Vergleich, sonst wuerde NES
    faelschlich jedes SNES-Spiel treffen."""
    exp_words = expected.split()
    ra_words = ra_console_normalized.split()
    n = len(exp_words)
    if n == 0 or n > len(ra_words):
        return False
    for i in range(len(ra_words) - n + 1):
        if ra_words[i:i + n] == exp_words:
            return True
    return False

# ----------------------------------------------------------------------------
# DIE SPIEL-NUMMER FUER EIN SPIEL, DAS NOCH NIE GESPIELT WURDE
# (Build 254)
#
# DER FEHLER, den der Nutzer gemeldet hat: "wenn ich ein Spiel starte,
# wo ich noch keine Achievements geholt habe, sehe ich kein Raster im
# OBS. Erst wenn ich was freigespielt habe, laedt das Raster beim
# naechsten Spielstart mit rein."
#
# Die Ursache liegt eine Ebene tiefer als das Overlay. Der Waechter,
# der waehrend des Spielens die Erfolge beobachtet, braucht die
# RA-GameID, und die kam bisher ausschliesslich aus
# lookup_ra_game_id() - also aus der Fortschrittsliste des Nutzers
# (API_GetUserCompletionProgress). Die enthaelt die Spiele, mit denen
# er SCHON EINMAL ZU TUN HATTE. Ein Spiel, in dem er noch nie einen
# Erfolg hatte, steht dort nicht; der Waechter startete gar nicht
# erst, und es gab weder Wand noch Einblendung. Sobald ein Erfolg
# faellt, nimmt RA das Spiel in die Liste auf - und beim naechsten
# Start des Frontends war es dann da. Genau das Verhalten.
#
# DER WEG DORTHIN, und er benutzt nur, was RA oeffentlich anbietet:
#
#   1. API_GetConsoleIDs.php?a=1&g=1  -> welche Konsole hat welche
#      Nummer. Klein, aendert sich praktisch nie.
#   2. API_GetGameList.php?i=<nr>&f=1 -> alle Spiele DIESER Konsole,
#      die ueberhaupt Erfolge haben. f=1 ist dabei wichtig: ohne den
#      Schalter kaemen auch alle Spiele ohne Erfolge mit, und die
#      interessieren hier niemanden.
#
# BEIDES WIRD DAUERHAFT AUF DER KARTE GEMERKT. Die RA-Dokumentation
# sagt das ausdruecklich selbst ("cache aggressively, responses can be
# very large and the data changes infrequently"), und sie hat recht:
# die Spieleliste einer Konsole hat schnell tausend Eintraege.
#
# DIE ZUORDNUNG UNSERER SYSTEME ZU RAs KONSOLEN GIBT ES SCHON -
# RA_CONSOLE_MAP und _ra_console_matches() oben, seit der
# Fortschrittsanzeige. Hier wird nichts Neues geraten, sondern
# dieselbe Tabelle benutzt; ein System, das dort nicht steht, bekommt
# weiterhin keine Nummer (bewusst kein Rateversuch).
#
# GEHOLT WIRD NUR AUF VERLANGEN: wenn ein Spiel startet, dessen Nummer
# die Fortschrittsliste nicht kennt - und dann einmal je Konsole, nie
# wieder. Wer nie etwas startet, laedt auch nichts.
RA_CONSOLES_URL = "https://retroachievements.org/API/API_GetConsoleIDs.php"
RA_GAMELIST_URL = "https://retroachievements.org/API/API_GetGameList.php"
RA_SPIELNUMMERN_FILE = "/media/fat/frontend/ra_spielnummern.json"

# Wie lange ein gemerkter Konsolen-Katalog gilt. Ein halbes Jahr: neue
# Spiele bekommen bei RA staendig Erfolge, aber ein Katalog, der ein
# paar Monate alt ist, kennt alles, was der Nutzer besitzt. Wer ein
# ganz frisch unterstuetztes Spiel startet, bekommt die Wand eben erst
# nach dem naechsten Auffrischen - das ist besser, als bei jedem
# Spielstart eine Liste mit tausend Eintraegen zu laden.
RA_SPIELNUMMERN_TTL = 180 * 24 * 3600


def _spielnummern_laden(pfad=None):
    """{"konsolen": {...}, "spiele": {konsole: {titel: id}}, ...}"""
    p = pfad or RA_SPIELNUMMERN_FILE
    try:
        if not os.path.exists(p):
            return {}
        with open(p, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except Exception:                                    # noqa: BLE001
        return {}


def _spielnummern_speichern(daten, pfad=None):
    """Ueber .tmp und os.replace() - wie ueberall in diesem Projekt."""
    p = pfad or RA_SPIELNUMMERN_FILE
    try:
        ordner = os.path.dirname(p)
        if ordner:
            os.makedirs(ordner, exist_ok=True)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(daten, fh, ensure_ascii=False)
        os.replace(tmp, p)
        return True
    except Exception:                                    # noqa: BLE001
        return False


def _ra_json(url, params, timeout):
    """Eine RA-Abfrage, die NIE eine Ausnahme nach aussen laesst -
    dasselbe Muster wie die uebrigen Abfragen in dieser Datei."""
    try:
        voll = url + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(
            voll, headers={"User-Agent": "MiSTerFrontend/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                LOG("RA-Abfrage %s: HTTP-Status %d" % (url, resp.status))
                return None
            return json.loads(resp.read())
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as e:
        LOG("RA-Abfrage %s fehlgeschlagen: %s" % (url, e))
        return None


def _katalog_von(syskey):
    """Unter welchem Namen der Katalog gemerkt wird. Neo Geo steht bei RA im
    Arcade-Katalog; der alte Eintrag "NEOGEO" in der Datei stammt noch vom
    Neo Geo Pocket und wird nicht mehr gelesen (Build 494)."""
    return "ARCADE" if syskey == "NEOGEO" else syskey


_KATALOG_MERK = {}


def _katalog_lesen(syskey, pfad=None):
    """(Katalog, zu alt) aus der Datei, oder (None, True). Die Datei wird nur
    neu gelesen, wenn sie sich geaendert hat: Das Kontextmenue fragt bei
    jedem Oeffnen, und das Lesen kostet am MiSTer spuerbar Zeit."""
    p = pfad or RA_SPIELNUMMERN_FILE
    try:
        st = os.stat(p)
        stempel = (st.st_mtime_ns, st.st_size)
    except OSError:
        return None, True
    merk = _KATALOG_MERK.get(p)
    if merk is None or merk[0] != stempel:
        merk = (stempel, _spielnummern_laden(p))
        _KATALOG_MERK[p] = merk
    daten = merk[1]
    spiele, zeiten = daten.get("spiele"), daten.get("geholt")
    name = _katalog_von(syskey)
    katalog = spiele.get(name) if isinstance(spiele, dict) else None
    if not isinstance(katalog, dict) or not katalog:
        return None, True
    try:
        geholt = float(zeiten.get(name) or 0)
    except (AttributeError, TypeError, ValueError):
        geholt = 0.0
    return katalog, time.time() - geholt > RA_SPIELNUMMERN_TTL


def _katalog_nummer(katalog, name, syskey):
    """Die GameID aus einem Katalog, oder None."""
    if syskey == "NEOGEO":
        # "Double Dragon" gibt es im Arcade-Katalog zweimal, das von Neo Geo
        # traegt den Zusatz "(Neo-Geo)".
        for k in _ra_schluessel(name):
            if _NEOGEO_ZUSATZ + k in katalog:
                return int(katalog[_NEOGEO_ZUSATZ + k])
    for wert in _ra_suchen(katalog, name):
        return int(wert)
    return None


_NEOGEO_ZUSATZ = "neogeo: "


def ra_im_katalog(name, syskey, pfad=None):
    """Hat dieses Spiel bei RA Erfolge? True oder False, und None, wenn das
    erst ein neuer Katalog sagen kann: Er fehlt noch, oder er ist zu alt und
    kennt das Spiel nicht. Fragt selbst nie im Netz nach."""
    if not name or syskey not in RA_CONSOLE_MAP:
        return False
    katalog, alt = _katalog_lesen(syskey, pfad)
    if katalog is not None and _katalog_nummer(katalog, name,
                                               syskey) is not None:
        return True
    return None if alt else False


def ra_konsolennummer(syskey, timeout=8.0, pfad=None):
    """RAs Konsolennummer fuer eines UNSERER Systeme, oder None.

    Einmal geholt und dann gemerkt. Steht das System nicht in
    RA_CONSOLE_MAP, gibt es keine Nummer - und ausdruecklich keinen
    Rateversuch."""
    erwartet = RA_CONSOLE_MAP.get(syskey)
    if not erwartet:
        return None
    daten = _spielnummern_laden(pfad)
    konsolen = daten.get("konsolen")
    if not isinstance(konsolen, dict) or not konsolen:
        _user, api_key = load_ra_config()
        if api_key is None:
            return None
        roh = _ra_json(RA_CONSOLES_URL,
                       {"y": api_key, "a": 1, "g": 1}, timeout)
        if not isinstance(roh, list):
            return None
        konsolen = {}
        for e in roh:
            if not isinstance(e, dict):
                continue
            name = e.get("Name") or e.get("name")
            nr = e.get("ID") or e.get("id")
            if name and nr is not None:
                try:
                    konsolen[str(name)] = int(nr)
                except (TypeError, ValueError):
                    continue
        if not konsolen:
            return None
        daten["konsolen"] = konsolen
        _spielnummern_speichern(daten, pfad)
    for name, nr in konsolen.items():
        if _ra_console_matches(erwartet, _ra_normalize_name(name)):
            return nr
    return None


def ra_spiel_nummer(our_name, syskey, timeout=12.0, pfad=None):
    """Die RA-GameID eines Spiels, das nicht in der Fortschrittsliste
    steht - aus dem Katalog seiner Konsole. None, wenn es sie nicht
    gibt.

    Der Katalog wird einmal je Konsole geholt und dann gemerkt. Das
    ist der teure Teil (RA liefert fuer SNES weit ueber tausend
    Eintraege), und genau deshalb passiert er nur, wenn ein Spiel
    startet, dessen Nummer sonst niemand kennt."""
    if not our_name or not syskey:
        return None
    if not _ra_schluessel(our_name):
        return None
    katalog, alt = _katalog_lesen(syskey, pfad)
    if katalog is not None:
        # Build 494: Ein Treffer gilt auch in einem alten Katalog, Nummern
        # aendert RA nicht. Neu geholt wird nur, wenn er fehlt.
        wert = _katalog_nummer(katalog, our_name, syskey)
        if wert is not None or not alt:
            return wert

    nr = ra_konsolennummer(syskey, timeout=timeout, pfad=pfad)
    if nr is None:
        return None
    _user, api_key = load_ra_config()
    if api_key is None:
        return None
    roh = _ra_json(RA_GAMELIST_URL,
                   {"y": api_key, "i": nr, "f": 1}, timeout)
    if not isinstance(roh, list):
        return None
    katalog = {}
    for e in roh:
        if not isinstance(e, dict):
            continue
        titel = e.get("Title") or e.get("title")
        gid = e.get("ID") or e.get("id")
        if not titel or gid is None:
            continue
        try:
            gid = int(gid)
        except (TypeError, ValueError):
            continue
        # setdefault: bei mehreren Eintraegen gleichen Namens gewinnt
        # der erste. RA listet gelegentlich Varianten (Demo,
        # Prototype) unter aehnlichem Titel - eine davon ist besser
        # als keine, und raten welche waere schlimmer.
        katalog.setdefault(_ra_normalize_name(titel), gid)
        if "(neo-geo)" in str(titel).lower():
            katalog.setdefault(
                _NEOGEO_ZUSATZ + _ra_normalize_name(titel), gid)
    if not katalog:
        return None
    # Neu geholte Katalogdaten frisch von der Platte zusammenfuehren -
    # zwischen Laden und Speichern kann eine andere Konsole dazu-
    # gekommen sein (der Waechter laeuft in einem eigenen Faden).
    daten = _spielnummern_laden(pfad)
    spiele = daten.get("spiele")
    if not isinstance(spiele, dict):
        spiele = {}
    zeiten = daten.get("geholt")
    if not isinstance(zeiten, dict):
        zeiten = {}
    spiele[_katalog_von(syskey)] = katalog
    zeiten[_katalog_von(syskey)] = time.time()
    daten["spiele"] = spiele
    daten["geholt"] = zeiten
    _spielnummern_speichern(daten, pfad)
    LOG("RA: Katalog fuer %s geholt (%d Spiele mit Erfolgen)"
        % (_katalog_von(syskey), len(katalog)))
    return _katalog_nummer(katalog, our_name, syskey)


def ra_spiel_nummer_finden(lookup, our_name, our_syskey, timeout=12.0,
                           pfad=None):
    """Die RA-GameID - erst aus der Fortschrittsliste, dann aus dem
    Konsolen-Katalog.

    DIE REIHENFOLGE IST DER GANZE PUNKT: die Fortschrittsliste liegt
    ohnehin im Speicher und kostet nichts. Nur wenn sie das Spiel
    nicht kennt - weil nie ein Erfolg darin faellig war -, wird
    nachgesehen. Wer seine Spiele kennt, geht also nie ins Netz."""
    gid = lookup_ra_game_id(lookup, our_name, our_syskey)
    if gid:
        return gid
    if our_syskey not in RA_CONSOLE_MAP or not our_name:
        return None
    # Build 494: erst der Katalog auf der Karte, der braucht kein Netz.
    katalog, alt = _katalog_lesen(our_syskey, pfad)
    if katalog is not None:
        gid = _katalog_nummer(katalog, our_name, our_syskey)
        if gid or not alt:
            return gid
    if not _has_network():
        return None
    return ra_spiel_nummer(our_name, our_syskey, timeout=timeout, pfad=pfad)


def ra_nummer_holen(lookup, our_name, our_syskey, grenze=15.0, pfad=None):
    """Fuer "Erfolge" im Kontextmenue und Select + X (Build 494):
    (GameID, "") oder (None, Grund). Grund ist "keine" (RA hat zu diesem
    Spiel nichts) oder "netz" (der Katalog fehlt und war nicht zu holen).
    Nach grenze Sekunden ist Schluss, hier wartet jemand davor."""
    erg = []

    def suchen():
        try:
            erg.append(ra_spiel_nummer_finden(lookup, our_name, our_syskey,
                                              pfad=pfad))
        except Exception:                                # noqa: BLE001
            LOG("RA-Spielnummer nicht ermittelbar:\n"
                + traceback.format_exc())
    faden = threading.Thread(target=suchen, daemon=True, name="ra-nummer")
    faden.start()
    faden.join(grenze)
    if erg and erg[0]:
        return erg[0], ""
    if ra_im_katalog(our_name, our_syskey, pfad) is None:
        return None, "netz"
    return None, "keine"


RA_PROGRESS_SUMMARY_FILE = "/media/fat/frontend/ra_progress_summary.json"

def build_ra_lookup(ra_entries):
    """Baut aus der RA-Fortschrittsliste ein Nachschlage-Woerterbuch:
    normalisierter_titel -> Liste von (normalisiertes_system, erreicht,
    moeglich, game_id)-Tupeln. Mehrere Eintraege pro Titel sind normal
    (dasselbe Spiel kann auf mehreren Konsolen erschienen sein) - die
    eigentliche System-Auswahl passiert erst in lookup_ra_progress().

    NEU (Nutzerwunsch: 'Perfektionist'-Erfolg fuer 100% RA-Abschluss):
    persistiert nebenbei eine winzige Zusammenfassung (nur ein
    Wahrheitswert), damit auch reine Anzeige-Funktionen ohne Zugriff
    auf die lebende self._ra_lookup (z.B. get_hidden_achievements(),
    ueberall als einfache Modulfunktion aufgerufen) wissen, ob
    mindestens ein Spiel zu 100% abgeschlossen ist - OHNE selbst RA
    abfragen zu muessen. Nur geschrieben, wenn tatsaechlich Eintraege
    da waren (ein leerer/fehlgeschlagener Abruf darf einen bereits
    bekannten 100%-Abschluss nicht faelschlich wieder loeschen)."""
    lookup = {}
    any_100pct = False
    for title, system, earned, total, game_id in ra_entries or []:
        key = _ra_normalize_name(title)
        lookup.setdefault(key, []).append(
            (_ra_normalize_name(system), earned, total, game_id))
        if total and total > 0 and earned >= total:
            any_100pct = True
    if ra_entries:
        _save_json_dict(RA_PROGRESS_SUMMARY_FILE,
                        {"any_100pct": any_100pct, "ts": time.time()})
    return lookup

def lookup_ra_progress(lookup, our_name, our_syskey):
    """Sucht den RA-Fortschritt fuer ein Spiel aus unserer Bibliothek.
    Liefert (erreicht, moeglich) oder None, wenn kein Treffer - auch
    wenn fuer our_syskey keine bekannte RA-Entsprechung existiert
    (bewusst KEIN Rateversuch). Bei mehreren zum System passenden
    Eintraegen (sollte selten vorkommen) gewinnt der mit den meisten
    erreichten Achievements.

    UNVERAENDERTE Rueckgabe (nur (erreicht, moeglich) oder None) trotz
    jetzt zusaetzlich gespeicherter GameID - keine bestehende
    Aufrufstelle soll sich anpassen muessen. Fuer die GameID selbst
    siehe die separate lookup_ra_game_id()."""
    best = _lookup_ra_candidate(lookup, our_name, our_syskey)
    return (best[0], best[1]) if best else None

def lookup_ra_game_id(lookup, our_name, our_syskey):
    """Wie lookup_ra_progress(), liefert aber die RA-GameID des
    Treffers (fuer die Erfolgsdetails, siehe fetch_ra_game_achievements())
    statt des Fortschritts - oder None, wenn kein Treffer oder keine
    GameID bekannt ist (z.B. bei aelteren zwischengespeicherten Daten
    ohne dieses Feld)."""
    best = _lookup_ra_candidate(lookup, our_name, our_syskey)
    return best[2] if best else None

def _lookup_ra_candidate(lookup, our_name, our_syskey):
    """Gemeinsamer Kern von lookup_ra_progress()/lookup_ra_game_id():
    liefert (erreicht, moeglich, game_id) des besten Treffers oder
    None."""
    expected = RA_CONSOLE_MAP.get(our_syskey)
    if not expected:
        return None
    if not lookup:
        return None
    for candidates in _ra_suchen(lookup, our_name):
        best = None
        for ra_system, earned, total, game_id in candidates:
            if _ra_console_matches(expected, ra_system):
                if best is None or earned > best[0]:
                    best = (earned, total, game_id)
        if best is not None:
            return best
    return None




def lookup_ra_auszeichnung(lookup, our_name, our_syskey):
    """Die hoechste RA-Auszeichnung fuer ein Spiel unserer Bibliothek
    (Build 327) - "mastered", "completed", "beaten-hardcore",
    "beaten-softcore" oder None. Ueber dieselbe Zuordnung wie der
    Fortschritt (lookup_ra_game_id())."""
    best = _lookup_ra_candidate(lookup, our_name, our_syskey)
    if not best:
        return None
    art = RA_AUSZEICHNUNGEN.get(best[2]) if best[2] is not None else None
    if art:
        return art
    # Ohne Eintrag (alte Liste, Feld fehlte): aus den Zahlen, soweit
    # moeglich. Ohne Hardcore-Zahl ist "alles erreicht" ein completed.
    if best[1] > 0 and best[0] >= best[1]:
        return "completed"
    return None


def ra_auszeichnung_aendern(game_id, art):
    """Nach einer Sitzung (Build 327): die Auszeichnung eines Spiels
    selbst nachtragen, bis die naechste volle Liste kommt. Nur eine
    HOEHERE Auszeichnung ersetzt eine vorhandene."""
    if game_id is None or art not in RA_AUSZEICHNUNG_ARTEN:
        return
    alt = RA_AUSZEICHNUNGEN.get(game_id)
    rang = {a: i for i, a in enumerate(RA_AUSZEICHNUNG_ARTEN)}
    if alt is None or rang[art] < rang.get(alt, 99):
        RA_AUSZEICHNUNGEN[game_id] = art
        RA_AUSZEICHNUNGEN_STAND[0] += 1


def ra_lookup_fortschritt_setzen(lookup, game_id, erreicht):
    """Nach einer Sitzung (Build 327): den Fortschritt EINES Spiels in
    der Nachschlagetabelle nachziehen, ohne die ganze Liste neu zu holen.
    Liefert die Zahl der geaenderten Eintraege."""
    if not lookup or game_id is None:
        return 0
    n = 0
    for schluessel, liste in lookup.items():
        for i, (system, alt, moeglich, gid) in enumerate(liste):
            if gid == game_id and alt != erreicht:
                liste[i] = (system, erreicht, moeglich, gid)
                n += 1
    return n


RA_SUMMARY_URL = "https://retroachievements.org/API/API_GetUserSummary.php"


def fetch_ra_profil(username, api_key, timeout=6.0, letzte=10):
    """Das RA-Profil fuer den Profil-Bildschirm (Build 327), oder None.

    Aus API_GetUserSummary: Punkte (Hardcore, Softcore, "True Points"),
    Rang und Zahl der Gewerteten, Mitglied seit, Motto und die letzten
    Erfolge. Wie ueberall in dieser Datei: jedes Feld wird einzeln und
    nachsichtig gelesen, ein fehlendes Feld ist eine fehlende Zeile und
    kein Absturz."""
    data = _ra_json(RA_SUMMARY_URL, {"u": username, "y": api_key,
                                     "g": 0, "a": int(letzte)}, timeout)
    if not isinstance(data, dict):
        return None
    return ra_profil_lesen(data, letzte)


def _zahl(wert):
    try:
        return int(wert)
    except (TypeError, ValueError):
        try:
            return int(float(wert))
        except (TypeError, ValueError):
            return None


def ra_profil_lesen(data, letzte=10):
    """Die Antwort von API_GetUserSummary in ein schlichtes dict - fuer
    den Test getrennt von der Abfrage."""
    profil = {
        "punkte": _zahl(data.get("TotalPoints")),
        "softcore": _zahl(data.get("TotalSoftcorePoints")),
        "true_points": _zahl(data.get("TotalTruePoints")),
        "rang": _zahl(data.get("Rank")),
        "gewertet": _zahl(data.get("TotalRanked")),
        "seit": str(data.get("MemberSince") or "")[:10],
        "motto": str(data.get("Motto") or "").strip(),
        "letzte": [],
    }
    neu = data.get("RecentAchievements")
    zeilen = []
    # Form laut Dokumentation: {Spielnummer: {Erfolgsnummer: {...}}};
    # nachsichtig auch eine flache Liste.
    if isinstance(neu, dict):
        for spiel in neu.values():
            if isinstance(spiel, dict):
                zeilen.extend(v for v in spiel.values() if isinstance(v, dict))
    elif isinstance(neu, list):
        zeilen = [v for v in neu if isinstance(v, dict)]
    for z in zeilen:
        titel = z.get("Title")
        if not titel:
            continue
        profil["letzte"].append({
            "titel": str(titel),
            "spiel": str(z.get("GameTitle") or ""),
            "punkte": _zahl(z.get("Points")) or 0,
            "datum": str(z.get("DateAwarded") or z.get("Date") or ""),
            "hardcore": str(z.get("HardcoreAchieved") or "0")
            not in ("0", "False", "false", ""),
        })
    profil["letzte"].sort(key=lambda e: e["datum"], reverse=True)
    profil["letzte"] = profil["letzte"][:int(letzte)]
    return profil


def fetch_ra_profil_bounded(timeout=6.0):
    """fetch_ra_profil() mit hartem Zeitlimit in einem Faden - dasselbe
    Prinzip wie fetch_ra_progress_bounded()."""
    username, api_key = load_ra_config()
    if username is None:
        return None
    if not _has_network():
        return None
    result = {"data": None}

    def worker():
        result["data"] = fetch_ra_profil(username, api_key, timeout=timeout)
    th = threading.Thread(target=worker, daemon=True)
    th.start()
    th.join(timeout=timeout + 0.5)
    return result["data"]


def ra_sitzung_neu(vorher, achievements, start_utc=None):
    """Welche Erfolge in einer Sitzung dazugekommen sind (Build 327).

    vorher: die Namen, die beim Start schon frei waren - oder None, wenn
    der Abruf beim Start nicht geklappt hat. Dann entscheidet das Datum:
    frei seit start_utc ("JJJJ-MM-TT hh:mm:ss", UTC, wie RA es liefert).
    Ohne beides: keine Aussage (leere Liste) - lieber keine Bilanz als
    eine, die alte Erfolge als neu meldet.

    achievements: Tupel wie von fetch_ra_game_achievements() -
    (name, beschreibung, punkte, badge, frei, datum, hardcore)."""
    neu = []
    for a in achievements or ():
        try:
            name, _desc, _punkte, _badge, frei, datum = a[:6]
        except (TypeError, ValueError):
            continue
        if not frei:
            continue
        if vorher is not None:
            if name not in vorher:
                neu.append(a)
        elif start_utc and datum and str(datum) >= start_utc:
            neu.append(a)
    return neu
