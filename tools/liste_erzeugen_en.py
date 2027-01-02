#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Funktionsliste auf Englisch: docs/FEATURE_LIST_EN.md und .html.

Was aus dem Quelltext kommt (Menue, Kontextmenue, Tasten, Schalterdateien,
Optionen, Pfade), liefert tools/liste_erzeugen.py - das Menue hier mit
Dragend auf Englisch. Von Hand uebersetzt sind nur die Beschreibungen:
AKTION, MODULE und PFADE. Fehlt eine, bricht bauen() ab; dasselbe prueft
tools/test_doku_englisch.py.

Wird von tools/liste_erzeugen.py gleich mit erzeugt.

Aufruf:
    python3 tools/liste_erzeugen_en.py
"""
import io
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)

ZIEL = os.path.join(_REPO, "docs", "FEATURE_LIST_EN.md")
ZIEL_HTML = os.path.join(_REPO, "docs", "FEATURE_LIST_EN.html")

AKTION = {
    "up": "one row up",
    "down": "one row down",
    "left": "one page back (main menu: previous category)",
    "right": "one page forward (main menu: next category)",
    "ok": "open / start / confirm",
    "back": "back",
    "exit": "back (Esc)",
    "back_fe": "context menu; while a game is running: back to the frontend",
    "menu": "open the context menu",
    "filter": "filter",
    "search": "search",
    "ansicht": "switch view (list / grid / gallery)",
    "favorite": "mark as favourite",
    "bildart": "change picture: cover, screenshot, title screen (only those "
               "available)",
    "music": "music on/off",
    "music_next": "next song",
    "volume_up": "louder",
    "volume_down": "quieter",
    "select": "Select (alone: back; held: combinations)",
    "quit": "quit the frontend",
    "random": "random game",
    "page_up": "one page up",
    "page_down": "one page down",
    "completed": "mark as completed",
    "list_start": "to the start of the list",
    "list_end": "to the end of the list",
    "osd": "open MiSTer's own OSD",
    "ra_showcase": "show the achievements of the game",
    "search_backspace": "delete one character in the search",
}

RICHTUNG = {"left": "Left", "right": "Right", "up": "Up", "down": "Down"}

PFADE = {
    "/": "the same as /overlay",
    "/overlay": "the overlay for OBS (cover, title, achievements)",
    "/admin": "the control page - this is where you set which fields appear",
    "/steuern": "timer and death counter, on the phone or in the browser",
    "/state": "the current state as JSON (for your own projects)",
    "/config": "read and write the settings of the overlay",
    "/art": "the cover of the highlighted or running game",
    "/badge": "an achievement badge as an image",
    "/events": "running messages, so that the page updates without reloading",
}

MODULE = {
    # -- Funktionen ---------------------------------------------------------
    "achievements": "Dragend's own achievements: hidden ones triggered by "
        "events (night owl, marathon, weekend warrior, comeback, "
        "all-rounder), profile statistics, frontend level, secret codes",
    "aehnlich": "Similar games - without a network (build 412)",
    "anleitung": "The game manual for the highlighted entry (build 263)",
    "arcade": "The arcade check (build 359): does this arcade game start, and "
        "if not, why not?",
    "atomar": "Write a file completely or not at all (build 423)",
    "attract_spiel": "Attract mode with gameplay (build 419)",
    "audio": "Audio: volume, navigation sounds (generated WAVs), music player "
        "(MP3 and Rainwave internet radio)",
    "aufraeumen": "Clean up: covers and thumbnails without a game (build 442)",
    "computer": "The computer systems with games (build 330): Commodore 64, "
        "Amiga, Amstrad CPC and DOS (ao486)",
    "cores": "Core management: which core starts a system? (build 174)",
    "corestand": "What did update_all change? (build 250)",
    "cover_laden": "Download covers in the background (build 435)",
    "ersatzbild": "A picture for everything that has no cover (build 444)",
    "faul": "Load modules only when they are needed (build 408)",
    "fehlerbericht": "Report a bug (build 356)",
    "filter": "List filter by genre, year, number of players and developer "
        "(build 142)",
    "game_state": "Stored state of your games: completed, recently played, "
        "favourites, the core last used for each game",
    "gimmick": "The gimmick under System -> Info: Invade-a-Load on the "
        "C64 core (build 329)",
    "hauptseite": "Arrange the main page yourself - order and visibility of "
        "the categories (build 250)",
    "hybride": "The category Hybrid & Ports (build 483)",
    "hintergrund": "Your own background picture instead of a plain colour "
        "(build 235)",
    "index_helfer": "Name indexes on the second CPU core - the frontend side "
        "(build 446)",
    "index_worker": "The second CPU core for the name indexes (build 446)",
    "kultboy": "Magazine reviews from kultboy.com (build 350)",
    "ladebild": "Loading screens for each system (build 383)",
    "ladeszene": "Loading screens in the style of the system (build 472)",
    "masken": "MiSTer's own shadow masks - read, not supplied (build 226)",
    "menu_bild": "MiSTer's background picture in the Dragend look (build 362)",
    "messwerte": "Measurements from real use (build 343)",
    "miniaturen_hg": "Prepare thumbnails in the background (build 436)",
    "miniaturen_jpg": "Convert old thumbnails to JPG once (build 439)",
    "mister_favs": "Read MiSTer's own favourites (build 213)",
    "namensindex": "Name indexes of the cover folders: build, keep, load "
        "(build 446)",
    "netplay_einrichten": "Set up netplay on the MiSTer - in one go (build "
        "425)",
    "netplay_raeume": "Netplay rooms on the TV (build 424)",
    "netzabruf": "Downloads by the scripts on the MiSTer - robust, with clear "
        "messages (build 415)",
    "netzstatus": "Network & Bluetooth: the state at a glance (build 386)",
    "obs_websocket": "Small OBS WebSocket v5 client, built for exactly one "
        "purpose: switching a scene",
    "osd_belegung": "Read the pad layout from MiSTer's OSD (\"Define joypad "
        "buttons\") (build 395)",
    "padtest": "The controller test under System -> Input & language (build "
        "335)",
    "playtime": "Play time tracking, diary, year in review, milestones",
    "prewarm": "Compute cover thumbnails in advance while idle",
    "problemloeser": "First aid: the troubleshooter (build 377)",
    "quiz": "The retro quiz of the day (build 413)",
    "ra_settings": "Read and write the RetroAchievements settings of the "
        "MiSTer main program (build 95)",
    "eigen": "Own buttons and settings for a single game (build 469)",
    "ra_umgehung": "NES and SNES via the RA core - a workaround (build 378)",
    "stelle": "Continue right where you stopped: savestate and last picture "
        "(build 470)",
    "reiseeffekt": "The travel effect of the time machine (build 352)",
    "reset_trigger": "Reset in the running core with F5, for all cores, "
        "without loading the core again",
    "retroachievements": "RetroAchievements (optional - invisible until it is "
        "set up): settings, progress and achievements from the RA web API, "
        "matching of game names",
    "rom_loeschen": "Delete games on the MiSTer (build 451)",
    "rom_orte": "Find ROM folders with other names or in other places (build "
        "437)",
    "romwacht": "The ROM watcher (build 258)",
    "ruckel": "The stutter log: what was computing during a stutter? (build "
        "429)",
    "rueckfall": "Update with a way back: bring back the previous version "
        "(build 357)",
    "rueckkehr_wache": "The guard after returning to the frontend (build 363)",
    "schriften": "MiSTer's own OSD fonts, browsed by folder (build 228)",
    "seasonal": "Seasonal decoration (Easter egg) on 24 and 31 December",
    "sicherung": "Backup & move to a new card (build 356)",
    "skripte": "Tidies the Scripts folder: rarely used scripts move to "
               "frontend/skripte (build 493)",
    "skript_schutz": "Leave other programs in /media/fat/Scripts alone (build "
        "456)",
    "skript_wache": "Is a script started by MiSTer running right now? (build "
        "398)",
    "speicherplatz": "Storage overview (build 369)",
    "spielstaende": "Back up game saves (build 369)",
    "startbild": "The boot logo, right away (build 450)",
    "startweg": "The way from power-on to Dragend: how long was MiSTer's OSD "
        "visible? (build 362)",
    "system_texte": "The texts for \"The system menu explained\" (build 357)",
    "system_texte_en": "The English texts for \"What does this do?\" in the "
        "system menu (build 462)",
    "town": "Dragend Town - Dragend writes to a Discord channel (build 399)",
    "town_anmelden": "Signing up for Dragend Town without Discord (build 477, "
                     "bot 2.4 or newer)",
    "pc_zugriff": "What Dragend PC reads and writes on the MiSTer over the "
                  "network (build 477)",
    "town_wertung": "Shared ratings through Dragend Town (build 411)",
    "uhrfest": "Waiting that survives a jump of the clock (build 431)",
    "versionen": "Regions and versions under one title (build 360)",
    "versteckt": "Hidden entries (build 256)",
    "verwaltung": "The browser management (build 387)",
    "handy": "The phone page: search games and start them (build 490)",
    "pakete": "Layout packages: ready-made looks (build 491)",
    "qr": "A QR code for short texts (build 490)",
    "virtuelle_tastatur": "A virtual keyboard of its own for F9 (build 395)",
    "vorfuehrung": "The presentation: Dragend in nine chapters (build 345)",
    "weihnacht_bilder": "Pictures of the Christmas decoration (build 342) - "
        "generated, not to be edited by hand",
    "weihnachten": "The Christmas decoration (build 342)",
    "wertungen": "Your own ratings in magazine style (build 346)",
    "zaparoo": "Zaparoo (NFC tags) - detect it, start it and show the "
        "ZapScript command (build 251)",
    "zeitmaschine": "The time machine (build 351)",
    "zufallsauswahl": "Which systems does Random Pick (the random game draw) "
        "pick from? (build 354)",
    "stream_server": "Web overlay and settings page for OBS",
    "snac": "Beta: the buttons of a SNAC pad for the input display",
    "streamer": "For streamers: input display, timer, death counter and "
                "Twitch chat vote",
    # -- Innenleben ------------------------------------------------------------
    "art": "Box art: PNG decoder (for RA achievement icons), cache for covers "
        "and logos, metadata cache",
    "bench": "Benchmark (build 177): a fixed, repeatable measurement. python3 "
        "/media/fat/frontend/frontend.py --bench",
    "bildlib": "Decode images with the system libraries of the MiSTer",
    "dateibaum": "Browse a folder level by level (build 228)",
    "demo": "--demo: three minutes that show everything once (build 233)",
    "framebuffer": "Framebuffer - the basic drawing functions",
    "hidraw": "Emergency exit while a core is running (F1 at once or Esc held "
        "for longer) through the raw HID layer, because MiSTer locks the "
        "normal input devices",
    "input": "Input: keyboard and gamepads in parallel, with hotplug and "
        "exclusive access",
    "launch": "Starting cores: write the MGL start file, list the scripts "
        "folder, query and change the running core",
    "log": "Logging",
    "menu": "Builds the 'System' category with its subfolders",
    "menue_ordnung": "Which entry of the system menu belongs to which group, "
        "\"Find a setting\" (build 468) and the simple view (build 492)",
    "mister_system": "Close to MiSTer: update_all and the storage watcher "
        "(build 213)",
    "nachladen": "Fetch finished thumbnails from the card into memory",
    "naming": "Names for the scan: remove bracket tags, region and duplicate "
        "keys, detection of junk, Japan-only and boot files, friendly folder "
        "names",
    "osd_paket": "Set up, update and remove the Dragend OSD (beta, build "
        "467)",
    "paths": "The folders where games are looked for",
    "prewarm_worker": "Worker process that prepares covers (build 102)",
    "ra_core": "Detection of RA cores (sage2050's \"MiSTer_RetroAchievements\" "
        "tool puts RA-capable cores in a separate folder)",
    "scan": "The heart of the ROM scan: search cores, build folder trees, "
        "manage the cache, wait for USB and network",
    "search": "Search in lists: jump to a first letter and real full-text "
        "search anywhere in the name",
    "settings": "Small on/off settings: boot logo, setup wizard done, CRT menu "
        "mode (MiSTer.ini), curated list, attract mode",
    "show": "--show: what is inside, how it is set, how fast it runs",
    "single_instance": "Prevents two instances from drawing to the screen and "
        "grabbing the input devices at the same time",
    "systems": "Definitions of the game systems: display name, key, ROM "
        "folder, core, file extensions",
    "fern_update": "Start update_all from the PC and follow it (build 478)",
    "pc_erfolge": "RetroAchievements for Dragend PC (build 480)",
    "pc_lesen": "Game manuals and magazine reviews for Dragend PC "
        "(build 480)",
    "glas": "Transparent areas and text on your own background image "
        "(build 499)",
    "kacheln": "Tiles of the same size and cut-out console photos for the "
        "main page (build 499)",
    "mini_neu": "Thumbnails for just a few games, for Dragend PC (build 499)",
    "symbole": "The small pixel pictures on the tiles of the menu on X "
        "(build 499)",
    "pc_docs": "Images and manuals from the net, put on the MiSTer by "
        "Dragend PC (build 498)",
    "pc_dateien": "Files on the SD card, USB drive and network drive, for "
        "Dragend PC (build 478)",
    "timekeeping": "NTP time sync at start (MiSTer's own clock is near zero "
        "when booting) and timezone for the display",
    "translations": "Translations (German/English)",
    "update_check": "Update notice: checks the VERSION file on GitHub",
    "zwischenspeicher": "Short-lived cache for settings (build 135)",
}


def _menue(L):
    """Das Systemmenue, wie es mit Dragend auf Englisch aussieht."""
    import fe.translations as T
    vorher = T.CURRENT_LANG
    T.CURRENT_LANG = "en"
    try:
        return L.systemmenue()
    finally:
        T.CURRENT_LANG = vorher


def bauen(L):
    def en(key, *fmt):
        text = L.TEXTE[key]["en"]
        return text % fmt if fmt else text

    fehlt = []

    def holen(tabelle, k):
        if k not in tabelle:
            fehlt.append(k)
        return tabelle.get(k, "")

    gruppen = _menue(L)
    z = []
    a = z.append

    def absatz(*zeilen):
        z.extend(zeilen)
        z.append("")

    a("# Dragend - everything the frontend can do")
    a("")
    absatz("Complete list of all features and settings.")
    absatz("**This file is generated, not written.** The system menu below",
           "comes from `fe.menu.system_items()` - the very code that builds",
           "the entries in use. Buttons, switch files and command line options",
           "are read from the source code.")
    absatz("Create it again: `python3 tools/liste_erzeugen.py`")
    absatz("---")
    absatz("## 1. The views")
    absatz("The game list has four views, the main page six; switch with",
           "**F10** (Select+Y on the pad) or from the context menu",
           "(*Switch view*).")
    a("| View | What you see |")
    a("|---|---|")
    a("| **List** | one row per entry, the box art of the highlighted game on "
      "the right |")
    a("| **Grid** | tiles with covers, several columns |")
    a("| **Gallery** | large covers, one in the centre |")
    a("| **Coverflow** | game list only, HDMI: the cover in the middle, its "
      "neighbours smaller next to it |")
    absatz("| **Tile wall**, **Dashboard**, **Carousel** | main page only, "
           "HDMI |")
    absatz("Plus two pages: the **main page** with the categories and the",
           "**game list** inside a category. Each has its own view setting.")
    absatz("---")
    absatz("## 2. The system menu, group by group")
    absatz("The entries are in the order in which they appear in the menu.",
           "Texts with `->` say what pressing them does; texts with numbers or",
           "names show the current state and move on to the next.")
    for name, eintraege in gruppen:
        absatz("### %s (%d entries)" % (name, len(eintraege)))
        for e in eintraege:
            a("- `%s`" % e)
        a("")
        if name == en("sys_group_ra"):
            absatz("If RetroAchievements is set up, these are added:")
            for k, w in (("sys_ra_configured", ("<user name>",)),
                         ("sys_ra_toggle_on", ()), ("sys_ra_profil", ()),
                         ("sys_ra_settings", ())):
                a("- `%s`" % en(k, *w))
            a("")
            absatz("And in **MiSTer itself** (not in the frontend) user name",
                   "and password must be in",
                   "`/media/fat/retroachievements.cfg`. The frontend reads this",
                   "file but never creates it, and at most changes the one line",
                   "in question.")
    absatz("### Plus three groups that depend on the device")
    absatz("They are not listed above because their content comes from the SD",
           "card and not from the frontend:")
    a("- **Cores** - all FPGA cores found, grouped by type")
    a("- **Standalone** - independent programs, by folder")
    absatz("- **Scripts** - everything from `/media/fat/Scripts`")
    absatz("---")
    absatz("## 3. The context menu")
    absatz("Opens with **X** on the pad or **F1** on an entry. What is in it",
           "depends on where you are - a game, a folder or a category.")
    for k, _text in L.kontextmenue():
        a("- %s" % en(k).replace(" (%d)", ""))
    a("")
    absatz("---")
    absatz("## 4. The buttons")
    absatz("This is the assignment as it is in the source code. Each of them",
           "can be changed in the menu under *Input & language* ->",
           "*Configure buttons*.")
    a("| Button | Action | What it does |")
    a("|---|---|---|")
    for taste, aktion, text in L.tasten():
        if aktion == "letter:...":
            taste = "A - Z, Space"
            text = ("jumps to the letter; in the search it types (%s keys)"
                    % text.rsplit("(", 1)[1].split()[0])
        else:
            text = holen(AKTION, aktion)
        a("| `%s` | %s | %s |" % (taste, aktion, text))
    a("")
    import fe.input as INP
    kombis = getattr(INP, "SELECT_COMBOS", None) or {}
    if kombis:
        absatz("### Select held")
        a("| Combination | Action |")
        a("|---|---|")
        for richtung, aktion in sorted(kombis.items()):
            a("| Select + %s | %s |" % (RICHTUNG.get(richtung, richtung),
                                        aktion))
        a("")
    absatz("---")
    absatz("## 5. Switch files")
    absatz("You create or delete these switches by hand - they are in no menu.",
           "That is what they are for: when you need them, you usually can't",
           "get into the menu.")
    absatz("```",
           "touch   /media/fat/frontend/<name>     # create = switch on",
           "rm      /media/fat/frontend/<name>     # delete = switch off",
           "```")
    schalter, werte = L.schalterdateien()
    for name in schalter:
        a("- `%s`" % name)
    a("")
    absatz("Names ending in `_aus` (off) switch something OFF when the file "
           "exists.")
    absatz("### And these files hold a value or content")
    absatz("They are written by the menu and are only here for completeness.",
           "Creating them by hand is no use - an empty file is a state the menu",
           "never produces. Deleting one safely resets the setting to its",
           "default.")
    for name in werte:
        a("- `%s`" % name)
    a("")
    absatz("---")
    absatz("## 6. Command line options")
    absatz("```", "python3 /media/fat/frontend/frontend.py <option>", "```")
    for o in L.optionen():
        a("- `%s`" % o)
    a("")
    absatz("---")
    absatz("## 7. The built-in overview")
    absatz("The frontend brings its own help, under *System -> Info -> Help /",
           "Overview*. This is what it says:")
    paare = []
    for k in L.TEXTE:
        if k.startswith("help_") and k.endswith("_desc"):
            taste = k[:-5] + "_key"
            if taste in L.TEXTE:
                paare.append((en(taste), en(k)))
    for titel, beschreibung in sorted(paare):
        a("- **%s** - %s" % (titel, beschreibung))
    a("")
    absatz("---")
    funk, innen = L.module_beschreibung()
    absatz("## 8. The big features, one by one")
    absatz("The system menu above shows the SWITCHES. What is behind them is",
           "listed here, by the name of the module in the source code.")
    for name, _satz in funk:
        a("- **%s** - %s" % (name, holen(MODULE, name)))
    a("")
    absatz("### The overlay for OBS and the browser")
    port, pfade = L.overlay_pfade()
    absatz("With *Stream overlay* switched on, a small web server runs in the",
           "frontend. From the same network it can be reached at",
           "`http://<IP of the MiSTer>:%s` - in OBS add it as a **browser" % port,
           "source**, not as a window capture.")
    a("| Path | What for |")
    a("|---|---|")
    for pf in pfade:
        a("| `%s` | %s |" % (pf, holen(PFADE, pf)))
    a("")
    absatz("There is also **OBS scene switching** (`obs_websocket`): through",
           "WebSocket the frontend can tell OBS when to switch from the",
           "frontend scene to the capture card scene - when a game starts and",
           "when you come back. Only the frontend knows this reliably.")
    absatz("### And the inner workings")
    absatz("These modules have no setting of their own - they are here so that",
           "the list is complete and nobody looks for them in the menu in",
           "vain.")
    for name, _satz in innen:
        a("- `%s` - %s" % (name, holen(MODULE, name)))
    a("")
    absatz("---")
    absatz("## What is NOT in this list")
    a("- **What is on the card** - cores, scripts, standalone programs, games,")
    a("  covers. The frontend shows what it finds.")
    a("- **The settings of MiSTer itself** (`MiSTer.ini`, button definitions of")
    a("  the cores, video). The frontend touches exactly one place there: the")
    a("  `[Menu]` block for the CRT mode, and only if you ask for it in the")
    a("  menu.")
    a("- **What runs in the background** and has no setting - thumbnails,")
    a("  preloading, the ROM watcher.")
    fremd = set(MODULE) - set(L.alle_module())
    if fehlt or fremd:
        raise ValueError("Uebersetzung fehlt: %s / ueberzaehlig: %s" % (
            ", ".join(fehlt) or "-", ", ".join(sorted(fremd)) or "-"))
    return "\n".join(z) + "\n", gruppen


def html_bauen(L, text):
    import markdown
    return ("<!doctype html><html lang=en><meta charset=utf-8>"
            "<title>Dragend - Feature list</title><style>%s</style>%s"
            "</html>" % (L.HTML_STIL, markdown.markdown(
                text, extensions=["tables", "fenced_code"])))


def schreiben(L):
    text, _gruppen = bauen(L)
    with io.open(ZIEL, "w", encoding="utf-8") as f:
        f.write(text)
    print("Geschrieben: %s (%d Zeilen)" % (ZIEL, text.count("\n")))
    try:
        h = html_bauen(L, text)
    except ImportError:
        print("(kein markdown-Modul - HTML uebersprungen)")
        return
    with io.open(ZIEL_HTML, "w", encoding="utf-8") as f:
        f.write(h)
    print("Geschrieben: %s" % ZIEL_HTML)


if __name__ == "__main__":
    import liste_erzeugen
    schreiben(liste_erzeugen)
