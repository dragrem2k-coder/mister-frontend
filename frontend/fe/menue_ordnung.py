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

DIE EINFACHE ANSICHT (Build 492) zeigt nur die Punkte aus EINFACH, in
sechs eigenen Ordnern. Der volle Baum steckt dabei unter "voll" im Knoten:
Daraus fuellt sie sich, und die Suche findet weiter jeden Punkt.
"""
import re

import fe.translations as TR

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
DIREKT = ("menue_einfach", "osd", "reboot", "quit")
# Die einfache Ansicht (Build 492). Ein Tupel darin ist ein Unterordner:
# (Name, Punkte). Von Dragrem abgenickt, 36 Punkte (der Bildrand als einer).
EINFACH = (
    ("sys_einf_look",
     ("pakete", "theme", "hintergrund", "ansicht_haupt", "ansicht",
      "hauptseite")),
    ("sys_einf_picture",
     ("crtmenu", "music", "volume", "remap", "padtest", "language",
      ("sys_einf_rand", ("overscan_x", "overscan_y")))),
    ("sys_einf_games",
     ("boxart_download", "gameinfo_download", "rescan", "cores",
      "attract")),
    ("sys_einf_net", ("netzwerk", "handy", "verwaltung")),
    ("sys_einf_town",
     ("town_anmelden", "town_fenster", "town_tafel", "netplay_raeume",
      "ra_status", "top10_time", "milestones")),
    ("sys_einf_system",
     ("autostart", "update_all", "setup_wizard", "erste_hilfe",
      "sicherung", "speicherplatz", "help", "version")),
)
# Texte, die einen Weg durchs Systemmenue nennen: In der einfachen Ansicht
# gibt es ihn so nicht. Ein Name: So heisst der Ordner dort. None: nur in
# der vollen Ansicht, der Schalter steht dann davor. "": Der Ort steht
# auch auf der Hauptseite. Ein Paar: Ordner und ein anderer Punkt.
WEGE = {
    "help_playing_exit_pad_desc": None, "town_bot_fehlt": "sys_einf_town",
    "town_post_aus": None, "town_bot_schluessel": "sys_einf_town",
    "ne_ohne_town": None, "town_post_box": "", "town_post_box_ohne": "",
    "rom_geaendert": ("sys_einf_games", "sys_rescan"),
    "stelle_nicht_neustart_2": None, "pl_ra_umgehung": None,
    "pl_fremd": "sys_einf_games", "pl_name": "sys_einf_games",
    "pl_unter": "sys_einf_games", "pl_unter_name": "sys_einf_games",
    "pl_rando": "sys_einf_games", "pl_cover": "sys_einf_games",
    "skripte_kaputt": "sys_einf_system", "pl_ausstieg_art": None,
    "pl_ausstieg_gewaehlt": None, "zz_keine_spiele": None,
    "rl_korb_erklaerung": None, "wizard_wertungen_2": None,
    "zufallszock_pool_keine_spiele": "sys_einf_games",
}
_WEG = re.compile(r"System(\s*(?:->|→|>)\s*)")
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
    "menue_einfach": "einfache ansicht erweitert experte simple view reduced "
                     "advanced expert all",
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


def baum(eintraege, t, einfach=False):
    """Der Knoten der Kategorie "System" aus einer flachen Liste."""
    wege_anpassen(einfach)
    wurzel = _leer()
    wurzel["fest"] = True
    wurzel["folge"] = [t(SUCHE)] + [t(g) for g, _v, _m in GRUPPEN]
    ordner = wurzel["folders"]
    ordner[t(SUCHE)] = _leer()
    for g, _v, _m in GRUPPEN:
        k = ordner[t(g)] = _leer()
        k["fest"] = k["ordner_unten"] = True
    einordnen(wurzel, eintraege, t)
    if not einfach:
        return wurzel
    kurz = _leer()
    kurz.update(fest=True, voll=wurzel,
                folge=[t(SUCHE)] + [t(g) for g, _p in EINFACH])
    _einfach_fuellen(kurz, t)
    return kurz


def _einfach_fuellen(kurz, t):
    """Die einfache Ansicht aus dem vollen Baum (kurz["voll"])."""
    voll = kurz["voll"]
    da, ort = {}, {}
    for e, g in _alle(voll, t):
        da[e[1]] = e
        ort[e[1]] = g and t("sys_einf_ort", t(g))
    ordner = kurz["folders"]
    ordner.clear()
    suche = ordner[t(SUCHE)] = _leer()
    for g, punkte in EINFACH:
        k = _leer()
        k["fest"] = k["ordner_unten"] = True
        for p in punkte:
            ziel, kinds = k, (p,)
            if isinstance(p, tuple):
                ziel, kinds = _leer(), p[1]
            ziel["items"] += [da[x] for x in kinds if x in da]
            ort.update((x, t(g)) for x in kinds)
            if ziel is not k and ziel["items"]:
                k["folders"][t(p[0])] = ziel
        if k["items"] or k["folders"]:
            ordner[t(g)] = k
    kurz["items"] = list(voll["items"])
    kurz.pop("_display_items_cache", None)
    suche.update(suche=True, fest=True,
                 items=[_mit_ort(e, ort[k]) for k, e in da.items()])


_WEGE_ALT = {}


def wege_anpassen(einfach):
    """Die Texte aus WEGE auf die Ansicht umstellen, in beiden Sprachen.
    Kostet nur beim Umschalten etwas: t() bleibt, wie es ist."""
    if bool(einfach) == bool(_WEGE_ALT):
        return
    texte = TR.TRANSLATIONS
    if not einfach:
        texte.update(_WEGE_ALT)
        _WEGE_ALT.clear()
        return
    for key, ziel in WEGE.items():
        _WEGE_ALT[key] = texte[key]
        texte[key] = dict((l_, _weg_einfach(s, ziel, l_))
                          for l_, s in texte[key].items())


def _weg_einfach(text, ziel, lang):
    def n(key):
        return TR.TRANSLATIONS[key][lang]
    m = _WEG.search(text)
    if not m:
        return text
    vor, pfeil, rest = text[:m.start()], m.group(1), text[m.end():]
    if ziel == "":
        return vor + rest
    if ziel is None:
        return vor + m.group(0) + n("sys_einf_aus") + pfeil + rest
    if isinstance(ziel, tuple):
        return vor + m.group(0) + pfeil.join(n(z) for z in ziel)
    for g, _v, _m in GRUPPEN:
        if rest.startswith(n(g)):
            rest = n(ziel) + rest[len(n(g)):]
            break
    return vor + m.group(0) + rest


def einordnen(wurzel, eintraege, t):
    """Punkte an ihren Platz stellen, auch nachtraeglich: Das Dragend-OSD
    ergaenzt so seine eigenen. Ein Punkt, den es schon gibt, wird ersetzt."""
    if "voll" in wurzel:
        einordnen(wurzel["voll"], eintraege, t)
        _einfach_fuellen(wurzel, t)
        return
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
    suche.update(_leer(), suche=True, fest=True, items=[
        _mit_ort(e, g and t(g)) for e, g in _alle(wurzel, t)])


def _mit_ort(e, ort):
    """Der Punkt mit dem Ort dahinter - der steht dabei, damit man ihn
    beim naechsten Mal ohne Suche findet."""
    return ("%s  (%s)" % (e[0], ort),) + tuple(e[1:]) if ort else e


def _alle(wurzel, t):
    """Jeder Punkt einmal: (Punkt, Gruppe oder None)."""
    for g, _v, _m in GRUPPEN:
        knoten = wurzel["folders"][t(g)]
        for k in [knoten] + list(knoten["folders"].values()):
            for e in k["items"]:
                yield e, g
    for e in wurzel["items"]:
        yield e, None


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
