# -*- coding: utf-8 -*-
"""Welcher Punkt des Systemmenues in welcher Gruppe steht (Build 468).

NUTZERWUNSCH: "wir sollten auch mal unter der kategorie system die ganzen
einstellungssachen gut sortieren ... da gibt es glaube mittlerweile zuviel".
Bis Build 467 waren es sieben Gruppen, die vollste mit rund 40 Zeilen. Jetzt
sind es fuenfzehn mit hoechstens zwoelf, geordnet nach dem, was man sucht.
Was man einmal einstellt und dann vergisst, steht in "Erweitert".

fe/menu.py baut die Eintraege (Beschriftung und Aktion), hier steht nur, wo
sie hingehoeren. Die Aktionsnamen sind dieselben wie immer. Ein Punkt, der
hier fehlt, landet in "Sicherung & Hilfe" statt zu verschwinden -
tools/test_menue_468.py wird dann rot.

DREI DINGE, DIE EIN KNOTEN DAFUER BRAUCHT (siehe _display_items() und
_liste_anpassen() in frontend.py):
    "folge"        diese Ordner zuerst und in dieser Reihenfolge
    "ordner_unten" die Ordner hinter die Eintraege ("Erweitert")
    "fest"         "Ordner: hinter den Spielen" gilt hier nicht

"EINSTELLUNG SUCHEN" ist ein Ordner mit allen Punkten ("suche"). Beim
Oeffnen geht die Suche auf, und es bleiben nur die Treffer stehen.
"""
# (Gruppe, Punkte, Punkte im Unterordner). Punkte mit dosd_ kommen vom
# Dragend-OSD (dragend_osd/menue_dazu.py, einordnen()).
GRUPPEN = (
    ("sys_group_look",
     ("pakete", "theme", "hintergrund", "schrift",
      "feinheiten", "pulse_effect", "dosd_weich", "zeitmaschine_an",
      "zeitreise_effekt_an", "weihnachten", "ladebild"),
     ("theme_eigen_speichern", "theme_eigen_bearbeiten",
      "dragend_logo", "menu_bild", "masken")),
    ("sys_group_lists",
     ("ansicht", "ansicht_haupt", "hauptseite", "versteckt",
      "ordner_zuerst", "favoriten_zuerst", "versionen", "multidisc",
      "scroll_tempo", "tastenlegende"),
     ("ordner_zahlen", "einzelordner", "curated", "rom_filter",
      "cover_sofort", "fast_scroll")),
    ("sys_group_picture",
     ("crtmenu", "dosd_fein", "dosd_blende", "dosd_gleiten", "overscan_x",
      "overscan_y", "crt_test", "fb_size"), ()),
    ("sys_group_sound",
     ("music", "music_source", "volume", "sfx", "track_marquee",
      "eq_effect"), ()),
    ("sys_group_covers",
     ("boxart_download", "gameinfo_download", "thumb_prewarm",
      "thumb_pruefen", "fremdquellen", "cover_basis", "kultboy_an"),
     ("scharf_verkleinern", "arbeitskopien", "thumb_auftrag",
      "thumb_clear")),
    ("sys_group_games",
     ("nachscan", "rescan", "rom_suche", "romwacht", "cores",
      "core_uebersicht", "core_neu", "arcade_check", "computer_check",
      "rom_loeschen_an", "rom_papierkorb"),
     ("stelle_an", "eigen_liste", "romwacht_auto", "ra_umgehung",
      "zaparoo")),
    ("sys_group_attract",
     ("attract", "attract_delay", "attract_art", "attract_spielzeit",
      "attract_systeme", "zufall_systeme", "ziehung_spannung"), ()),
    ("sys_group_input",
     ("language", "remap", "remap_reset", "padtest", "pad_wie_osd",
      "swap_ok_back", "y_favorit", "pad_ausstieg"), ()),
    ("sys_group_net",
     ("netzwerk", "verwaltung", "verwaltung_pin", "handy",
      "stream_overlay"), ()),
    ("sys_group_start",
     ("autostart", "osd_beta", "dosd_auto", "dosd_sofort", "network_wait",
      "timezone", "update_check", "update_all", "rueckfall",
      "setup_wizard"), ()),
    ("sys_group_help",
     ("erste_hilfe", "sicherung", "spielstaende", "speicherplatz",
      "aufraeumen", "fehlerbericht", "redraw"), ()),
    ("sys_group_ra",
     ("ra_status", "ra_toggle", "ra_profil", "ra_settings",
      "ra_settings_missing"), ()),
    ("sys_group_town",
     ("town_anmelden", "town_test", "town_fenster", "town_post",
      "town_tafel", "town_quiz", "town_vergleich", "netplay_raeume",
      "netplay_einrichten"),
     ("town_spielt", "town_erfolge", "town_netplay_an", "town_tafel_an",
      "town_ticker_an", "town_post_an", "town_dm_an",
      "town_wertungen_an")),
    ("sys_group_stats",
     ("top10_time", "top10_launches", "milestones", "trophy_room",
      "year_review", "diary", "wertungen", "wertung_monatsheft"),
     ("wertung_fragen", "wertung_fragen_ab", "wertung_liste",
      "wertung_kategorien", "wertung_stempel", "wertung_zweit",
      "wertung_heft", "wertung_csv")),
    ("sys_group_info",
     ("help", "vorfuehrung", "version", "secrets", "credits",
      "invade_a_load"), ()),
)
# Ohne Ordner, unter allen Gruppen
DIREKT = ("osd", "reboot", "quit")
# So heisst der Unterordner einer Gruppe, sonst "sys_mehr" (Erweitert)
MEHR = {"sys_group_stats": "sys_mehr_wertungen"}
# Zeilen des Dragend-OSD, die Dragend seit Build 478 selbst hat (osd_beta)
UEBERHOLT = ("dosd_osd",)
AUFFANG = "sys_group_help"
SUCHE = "sys_suche"

# Woran man noch denkt, wenn man etwas sucht. Name, Gruppe und Erklaerung
# (fe/system_texte.py) werden ohnehin durchsucht.
STICHWORTE = {
    "crtmenu": "crt roehre fernseher tv ausgabe tube output",
    "overscan_x": "overscan bildrand crt roehre border",
    "overscan_y": "overscan bildrand crt roehre border",
    "crt_test": "crt roehre geometrie testbild test pattern",
    "fb_size": "aufloesung resolution 1080p 720p",
    "pakete": "aussehen design skin vorlage fertig preset layout look",
    "theme": "farbe farben dunkel hell theme colour color dark light",
    "schrift": "font zeichen",
    "masken": "scanlines shadow mask crt",
    "netzwerk": "wlan wifi lan bluetooth internet ip",
    "verwaltung": "web handy browser pc smartphone",
    "handy": "smartphone phone qr code app suche search fernbedienung remote",
    "language": "deutsch englisch english german sprache",
    "sicherung": "backup umzug sd karte restore",
    "spielstaende": "saves savestates backup",
    "attract": "bildschirmschoner screensaver",
    "zufall_systeme": "random zufallsspiel",
    "remap": "tasten buttons controller gamepad joystick",
    "padtest": "tasten buttons controller gamepad joystick",
    "boxart_download": "boxart cover bilder artwork",
    "stelle_an": "savestate fortsetzen resume continue speichern",
    "rom_loeschen_an": "roms loeschen papierkorb delete",
    "rescan": "roms neu suchen scan aktualisieren refresh",
    "autostart": "booten boot einschalten",
    "osd_beta": "dragend osd beta menue crt roehre hdmi testen test menu",
    "update_check": "update neue version build",
    "update_all": "cores updater downloader",
    "volume": "ton leiser lauter",
    "sfx": "ton klick sound",
    "music": "ton mp3 radio",
    "timezone": "uhr uhrzeit clock time",
    "quit": "beenden exit",
    "reboot": "neustart restart",
}


# Punkt -> (Gruppe, im Unterordner?, Rang darin), einmal gerechnet: Das
# Menue wird nach jedem Umschalten neu gebaut.
_PLATZ = dict((k, (None, False, i)) for i, k in enumerate(DIREKT))
for _g, _vorn, _mehr in GRUPPEN:
    _PLATZ.update((k, (_g, False, i)) for i, k in enumerate(_vorn))
    _PLATZ.update((k, (_g, True, i)) for i, k in enumerate(_mehr))
_HINTEN = (AUFFANG, False, 999)


def platz(kind):
    """(Gruppe, im Unterordner?) - Gruppe None: direkt unter System."""
    return _PLATZ.get(kind, _HINTEN)[:2]


def _leer():
    return {"folders": {}, "items": []}


def _rang(e):
    return _PLATZ.get(e[1], _HINTEN)[2]


def baum(eintraege, t):
    """Der Knoten der Kategorie "System" aus einer flachen Liste."""
    wurzel = _leer()
    wurzel["fest"] = True
    wurzel["folge"] = [t(SUCHE)] + [t(g) for g, _v, _m in GRUPPEN]
    ordner = wurzel["folders"]
    ordner[t(SUCHE)] = _leer()
    for g, _v, _m in GRUPPEN:
        k = ordner[t(g)] = _leer()
        k["fest"] = k["ordner_unten"] = True
    einordnen(wurzel, eintraege, t)
    return wurzel


def einordnen(wurzel, eintraege, t):
    """Punkte an ihren Platz stellen, auch nachtraeglich: Das Dragend-OSD
    ergaenzt so seine eigenen. Ein Punkt, den es schon gibt, wird ersetzt."""
    neu = {}
    for e in eintraege:
        if e[1] in UEBERHOLT:
            continue
        neu.setdefault(platz(e[1]), {})[e[1]] = e
    for (g, tief), dazu in neu.items():
        ziel = wurzel
        if g is not None:
            ziel = wurzel["folders"][t(g)]
            if tief:
                ziel = ziel["folders"].setdefault(
                    t(MEHR.get(g, "sys_mehr")), _leer())
        ziel["items"] = sorted(
            [x for x in ziel["items"] if x[1] not in dazu]
            + list(dazu.values()), key=_rang)
        ziel.pop("_display_items_cache", None)
    suche = wurzel["folders"][t(SUCHE)]
    suche.clear()
    suche.update(_leer(), suche=True, fest=True, items=list(_alle(wurzel, t)))


def _alle(wurzel, t):
    """Jeder Punkt einmal, mit dem Ort dahinter - der steht dabei, damit
    man ihn beim naechsten Mal ohne Suche findet."""
    for g, _v, _m in GRUPPEN:
        knoten = wurzel["folders"][t(g)]
        for k in [knoten] + list(knoten["folders"].values()):
            for e in k["items"]:
                yield ("%s  (%s)" % (e[0], t(g)),) + tuple(e[1:])
    for e in wurzel["items"]:
        yield e


_UMLAUT = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss",
                         "Ä": "ae", "Ö": "oe", "Ü": "ue"})


def _text(s, normal):
    """Zum Vergleichen: "Röhre" soll mit rohre und mit roehre gehen - am
    Pad gibt es nur A bis Z."""
    ae = s.translate(_UMLAUT)
    return normal(s) if ae == s else normal(s) + " " + normal(ae)


# Erklaerung -> so aufbereitet, wie verglichen wird. Das kostet am MiSTer
# rund 1 ms je Punkt und waere sonst bei jedem Buchstaben faellig.
_GELESEN = {}


def suchen(eintraege, anfrage, normal, erklaerung_zu):
    """Die Punkte, auf die jedes Wort der Anfrage passt: zuerst die, bei
    denen es im Namen steht, dann die mit einem Stichwort, dann die, bei
    denen es nur in der Erklaerung vorkommt."""
    worte = normal(anfrage).split()
    if not worte:
        return eintraege
    raus = ([], [], [])
    for e in eintraege:
        name = _text(e[0], normal)
        stich = name + " " + STICHWORTE.get(e[1], "")
        if all(w in name for w in worte):
            raus[0].append(e)
        elif all(w in stich for w in worte):
            raus[1].append(e)
        else:
            erkl = erklaerung_zu(e[1])
            if erkl:
                roh = erkl[1]["titel"] + " " + erkl[1]["text"]
                if roh not in _GELESEN:
                    _GELESEN[roh] = _text(roh, normal)
                lang = stich + " " + _GELESEN[roh]
                if all(w in lang for w in worte):
                    raus[2].append(e)
    return raus[0] + raus[1] + raus[2]
