#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aufbau der 'System'-Kategorie als Baumknoten mit thematischen
Unterordnern (system_items()). Ausgelagert aus frontend.py
(Modularisierung, Git-Branch 'modular-refactor').

Einige kleine Theme-bezogene Stuecke hier bewusst dupliziert statt
importiert (THEME_FILE, die gueltigen Themennamen, THEME_NAMES_DE/EN,
current_theme_name()) - das VOLLSTAENDIGE Theme-System (apply_theme/
accent_for mit den ueber 80 Farbvariablen-Lesestellen in der
Frontend-Klasse) bleibt bewusst ein spaeterer, eigener Schritt (siehe
fruehere Analyse). system_items() braucht aber nur den Namen des
aktuell aktiven Themes fuer die Menuebeschriftung, nicht die Farben
selbst - dafuer reicht ein schlanker, unabhaengiger
current_theme_name()-Nachbau ohne die riskanten Teile.

FRONTEND_VERSION liegt NICHT mehr dupliziert hier UND in frontend.py
UND in fe/update_check.py (fruesher gleich DREIMAL der Fall, beim
v4.4-Bump als echtes Drift-Risiko gefunden - siehe Kommentar dort).
Kanonische Quelle ist jetzt fe/update_check.py (liegt am tiefsten in
der Abhaengigkeitskette) - hier nur noch importiert, frontend.py
importiert wiederum von hier (transitiv).
"""
import os
from fe.translations import t, current_lang
from fe.audio import get_volume, sfx_enabled_flag
from fe.settings import (
    attract_enabled, crt_menu_active, curated_only_active,
    format_attract_delay, load_attract_delay,
    boot_logo_wahl, boot_logo_anzeigename,
    load_ziehung_spannung,
    load_scroll_tempo, ordner_zuerst, favoriten_zuerst, load_weihnachten,
    ordner_zahlen_an,
    tastenlegende_an, y_favorit, menue_einfach,
    romwacht_an,
    romwacht_auto_an,
    cover_basis_an,
    multidisc_buendeln,
    versionen_buendeln,
    stream_overlay_enabled,
    fast_scroll_enabled, cover_sofort_enabled, arbeitskopien_enabled,
    overscan_lesen, fremdquellen_enabled,
    ansicht_lesen, ansicht_haupt_lesen,
    pulse_effect_enabled, eq_effect_enabled,
    track_marquee_enabled, fb_size_value,
    autostart_enabled, rom_filter_enabled, einzelordner_aufloesen,
    scharf_verkleinern,
    schrift_lesen, SCHRIFT_OSD,
    maske_lesen, maske_an,
    hintergrund_lesen, hintergrund_an,
    feinheiten_an,
)
from fe.timekeeping import format_timezone_offset, load_timezone_offset, zeitzone_text
import fe.mister_system as MSYS
from fe.retroachievements import load_ra_config, ra_toggle_enabled
# Build 329: das Gimmick unter Wartung.
import fe.gimmick as GIMMICK
import fe.wertungen as WT
import fe.kultboy as KB
import fe.zeitmaschine as ZM
import fe.reiseeffekt as RE
import fe.ra_umgehung as RAU
import fe.ladebild as LB
import fe.verwaltung as VW
import fe.netzstatus as NETZ
import fe.town as TOWN
import fe.menue_ordnung as ORDNUNG          # Build 468
import fe.eigen as EIGEN                    # Build 469
import fe.stelle as STELLE                  # Build 470
import fe.rom_loeschen as _RL                # Build 451
import fe.speicherplatz as _SPL


def _verwaltung_label():
    """Build 387: mit der Adresse, unter der man die Seite oeffnet."""
    if not VW.an():
        return t("sys_verwaltung_aus")
    adr = None
    try:
        for e in NETZ.schnittstellen():
            if e["verbunden"] and e["ip"]:
                adr = "http://%s:%d" % (e["ip"], VW.PORT)
                break
    except Exception:                                    # noqa: BLE001
        adr = None
    return t("sys_verwaltung_an", adr or "Port %d" % VW.PORT)


def _verwaltung_pin_label():
    p = VW.pin()
    return t("sys_verwaltung_pin", p) if p else t("sys_verwaltung_pin_aus")
import fe.zufallsauswahl as ZA
# ACHTUNG, zwei verschiedene Dateien mit demselben Namen - siehe den
# ausfuehrlichen Kopf von fe/ra_settings.py. Deshalb hier auch der
# sprechende Aliasname statt eines blanken "vorhanden".
from fe.ra_settings import vorhanden as ra_settings_vorhanden
from fe.update_check import (
    load_update_state, update_check_enabled, _version_newer,
    FRONTEND_VERSION, version_text,
)
from fe.scan import network_wait_enabled, network_wait_is_auto
from fe.input import swap_ok_back_enabled, pad_ausstieg_art
from fe.input import pad_wie_osd_art, pad_wie_osd_aktiv   # Build 434

THEME_FILE = "/media/fat/frontend/theme"
# BUGFIX (Nutzer-Rueckmeldung: "freigeschaltete Geheim-Themes sollten im
# Anzeige-Menue unter Farbschema auswaehlbar erscheinen"): diese Liste/
# diese Namen sind eine BEWUSSTE, unabhaengige Kopie (siehe Modul-
# Kommentar oben) - sie kannte die 9 neuen Konsolen-Geheim-Themes aus
# frontend.py's SECRET_THEME_META (Secret-Themes-Feature) bisher gar
# nicht. Folge: current_theme_name() gab fuer ein aktives, aber HIER
# unbekanntes Geheim-Theme still auf "dark" zurueck (nicht in
# _VALID_THEME_NAMES) - die Menuezeile zeigte dadurch faelschlich
# "Farbschema: Dunkel (Standard)" an, obwohl tatsaechlich laengst ein
# Geheim-Theme aktiv war. Jetzt nachgezogen - bei einem kuenftigen
# neuen Geheim-Theme MUSS diese Liste hier mit aktualisiert werden
# (genau wie THEMES/SECRET_THEME_META in frontend.py selbst).
_VALID_THEME_NAMES = {
    "dark", "light", "green", "secret_gold",
    "nacht", "kino", "neon", "papier", "bernstein",       # Build 491
    "snes_16bit", "dmg_green", "gbc_neon", "n64_turbo", "ps1_classic",
    "sega_sonic", "sms_sonic", "gamegear_sonic", "saturn_sonic",
    # Build 171: das eigene Farbschema. Bewusst EIN fester Name statt
    # beliebig vieler - nur so kann diese Kopie nicht mehr veralten.
    # Die Farben stehen in einer Datei (THEME_EIGEN_FILE in
    # frontend.py), der Name nie woanders als hier und dort.
    "eigen",
}
# Anzeigenamen: sobald ein Geheim-Theme HIER als current_theme_name()
# auftaucht, ist es zwangslaeufig bereits gefunden (siehe Begruendung
# bei SECRET_THEME_DISPLAY_NAMES in frontend.py) - der echte Name kann
# also gefahrlos direkt gezeigt werden statt fuer immer "??? Geheim
# ???" zu bleiben.
THEME_NAMES_DE = {"dark": "Dunkel (Standard)", "light": "Hell",
                  "green": "Retro-Gruen", "nacht": "Nachtblau",
                  "kino": "Kino", "neon": "Neon", "papier": "Papier",
                  "bernstein": "Bernstein", "secret_gold": "Gold (geheim)",
                  "snes_16bit": "SNES (geheim)",
                  "dmg_green": "Game Boy (geheim)",
                  "gbc_neon": "Game Boy Color (geheim)",
                  "n64_turbo": "N64 (geheim)",
                  "ps1_classic": "PS1 (geheim)",
                  "sega_sonic": "Mega Drive (geheim)",
                  "sms_sonic": "Master System (geheim)",
                  "gamegear_sonic": "Game Gear (geheim)",
                  "saturn_sonic": "Saturn (geheim)",
                  "eigen": "Eigenes"}
THEME_NAMES_EN = {"dark": "Dark (default)", "light": "Light",
                  "green": "Retro Green", "nacht": "Midnight Blue",
                  "kino": "Cinema", "neon": "Neon", "papier": "Paper",
                  "bernstein": "Amber", "secret_gold": "Gold (secret)",
                  "snes_16bit": "SNES (secret)",
                  "dmg_green": "Game Boy (secret)",
                  "gbc_neon": "Game Boy Color (secret)",
                  "n64_turbo": "N64 (secret)",
                  "ps1_classic": "PS1 (secret)",
                  "sega_sonic": "Mega Drive (secret)",
                  "sms_sonic": "Master System (secret)",
                  "gamegear_sonic": "Game Gear (secret)",
                  "saturn_sonic": "Saturn (secret)",
                  "eigen": "Custom"}

def current_theme_name():
    """Schlanker, unabhaengiger Nachbau (siehe Modul-Kommentar oben) -
    liefert nur den NAMEN des aktiven Themes, nicht die Farben."""
    try:
        name = open(THEME_FILE).read().strip()
        if name in _VALID_THEME_NAMES:
            return name
    except OSError:
        pass
    return "dark"

def system_items(music_enabled=None, music_source="mp3", music_station="",
                 cores_subcats=None, standalone_items=None, scripts_items=None,
                 nachscan_grund=None, nachscan_rom=False, einfach=None):
    """Liefert die Inhalte der 'System'-Kategorie als Baumknoten mit
    thematischen Unterordnern (Nutzerwunsch: die Liste war auf 23
    flache Eintraege angewachsen, kaum noch ueberschaubar) - nutzt
    dieselbe Ordner-Navigation wie eigene ROM-Unterordner, kein neuer
    Code-Pfad noetig. Die Aktions-"kind"-Werte in jedem Eintrag bleiben
    UNVERAENDERT (siehe Aktions-Dispatch in run()) - nur die
    Gruppierung/Anzeige aendert sich, kein bestehendes Verhalten.

    einfach (Build 492): True nur die wichtigen Punkte, False alle, None
    nach der Einstellung.

    music_source/music_station (neu, Nutzerwunsch: Rainwave-
    Internetradio als zweite Musikquelle, siehe docs/notizen/CHANGES_RAINWAVE.md):
    fuer die Beschriftung des neuen "Musik-Quelle"-Eintrags.

    ERWEITERT (Nutzerwunsch: Hauptmenue aufraeumen, "zu viele
    Eintraege" - Utilities/Other/Scripts sowie Consoles/
    Console (autoboot)/RA Cores waren bisher eigene Top-Level-
    Kategorien): cores_subcats - Liste von (Anzeigename, Items) fuer
    die vormals eigenstaendigen Core-Ordner-Kategorien (Consoles,
    Console (autoboot), RA Cores), die hier gemeinsam unter einem
    NEUEN "Cores"-Unterordner landen (als je EIGENER Unter-Unterordner
    darunter - bleiben so weiterhin unterscheidbar, nur eine Ebene
    tiefer verschachtelt, nicht zu einer einzigen Liste vermischt).
    standalone_items - dict Anzeigename -> Items fuer Kategorien, die
    je einen EIGENEN Unterordner direkt im System-Menue bekommen
    (Utilities, Other). scripts_items - Items fuer einen neuen
    "Scripts"-Unterordner (ehemals eigene Top-Level-Kategorie). Alle
    drei bewusst optional (None/leer = Verhalten unveraendert wie vor
    dieser Erweiterung) - betrifft nur, ob der jeweilige Ordner
    ueberhaupt auftaucht, keine bestehende Logik wird angefasst."""
    crt = crt_menu_active()
    video = t("sys_video_crt") if crt else t("sys_video_hdmi")
    music_label = t("sys_music_on") if music_enabled else t("sys_music_off")
    music_src_label = (t("sys_music_source", "Radio - %s" % (music_station or "?"))
                       if music_source == "radio" else t("sys_music_source", "MP3"))
    volume_label = t("sys_volume", get_volume())
    curated_label = t("sys_curated_on") if curated_only_active() \
        else t("sys_curated_off")
    attract_label = t("sys_attract_on") if attract_enabled() \
        else t("sys_attract_off")
    attract_delay_label = t("sys_attract_delay", format_attract_delay(load_attract_delay()))
    # Build 419: Cover, Cover + Gameplay oder nur Gameplay - und wie lange
    # ein Spiel laeuft (dieser Punkt nur, wenn ueberhaupt gespielt wird).
    import fe.attract_spiel as _ATS
    _attract_art = _ATS.art_laden()
    attract_art_label = t("sys_attract_art", t("attract_art_" + _attract_art))
    attract_zeit_label = t("sys_attract_spielzeit",
                           _ATS.zeit_text(_ATS.zeit_laden()))
    # NEU (Build 246): Dauer der Ziehung in Zufalls-Zock. Die
    # Beschriftung nennt den Wert, damit man ihn nicht durchprobieren
    # muss - genau wie bei der Attract-Verzoegerung darueber. 0 wird
    # ausdruecklich als "aus" geschrieben und nicht als "0,0 s": der
    # Unterschied ist keine Dauer, sondern ein abgeschaltetes Feature.
    _zieh_ms = load_ziehung_spannung()
    # Build 256: die vier Kleinigkeiten an der Liste. Jede
    # Beschriftung nennt ihren Wert - dasselbe Muster wie bei der
    # Ziehung darunter, damit man nichts durchprobieren muss.
    _tempo = load_scroll_tempo()
    # Build 342: die Weihnachts-Deko, drei Stufen (fe/weihnachten.py).
    weihnacht_label = t("sys_weihnachten",
                        t("weihnachten_" + load_weihnachten()))
    scroll_tempo_label = t("sys_scroll_tempo",
                           ("%gx" % _tempo).replace(".", ","))
    ordner_label = t("sys_ordner_zuerst" if ordner_zuerst()
                     else "sys_ordner_hinten")
    favzuerst_label = t("sys_favoriten_zuerst_an" if favoriten_zuerst()
                        else "sys_favoriten_zuerst_aus")
    ordnerzahl_label = t("sys_ordner_zahlen_an" if ordner_zahlen_an()
                         else "sys_ordner_zahlen_aus")
    multidisc_label = t("sys_multidisc_an" if multidisc_buendeln()
                        else "sys_multidisc_aus")
    versionen_label = t("sys_versionen_an" if versionen_buendeln()
                        else "sys_versionen_aus")
    romwacht_label = t("sys_romwacht_an" if romwacht_an()
                       else "sys_romwacht_aus")
    # Build 296: das automatische Nachlesen. Eigener Schalter DIREKT
    # unter dem Waechter - er ist dessen Folge, nicht sein Ersatz, und
    # wer den Waechter abschaltet, braucht diesen Punkt gar nicht
    # (siehe unten: er erscheint nur, wenn der Waechter an ist).
    romwacht_auto_label = t("sys_romwacht_auto_an" if romwacht_auto_an()
                            else "sys_romwacht_auto_aus")
    # Build 298: geerbte Cover fuer eigene Sammlungen (SMW-Hacks und
    # dergleichen). Siehe COVER_BASIS in fe/art.py.
    cover_basis_label = t("sys_cover_basis_an" if cover_basis_an()
                          else "sys_cover_basis_aus")
    legende_label = t("sys_tastenlegende_an" if tastenlegende_an()
                      else "sys_tastenlegende_aus")
    try:
        from fe.versteckt import anzahl as _versteckt_anzahl
        _versteckt_n = _versteckt_anzahl()
    except Exception:                                    # noqa: BLE001
        _versteckt_n = 0
    versteckt_label = t("sys_versteckt", _versteckt_n)
    ziehung_label = t("sys_ziehung_spannung",
                      t("sys_ziehung_aus") if _zieh_ms <= 0
                      else "%.1fs" % (_zieh_ms / 1000.0))
    theme_names = THEME_NAMES_DE if current_lang() == "de" else THEME_NAMES_EN
    theme_label = t("sys_theme", theme_names.get(current_theme_name(), "?"))
    tz_label = t("sys_timezone", zeitzone_text())   # Build 431
    netwait_label = t("sys_network_wait_on" if network_wait_enabled()
                      else "sys_network_wait_off")
    # NEU (siehe network_wait_is_auto() in fe/scan.py): solange der
    # Stand rein automatisch anhand von user-startup.sh erkannt wurde
    # (Nutzer hat den Menuepunkt noch nie selbst angefasst), bekommt
    # die Zeile einen kleinen Hinweis - sonst wirkt ein von selbst
    # aktiviertes "AN" wie ein Bug statt wie ein Feature. Sobald der
    # Nutzer den Punkt einmal selbst umschaltet, verschwindet der
    # Hinweis (network_wait_is_auto() wird dann False).
    if network_wait_is_auto():
        netwait_label = "%s %s" % (netwait_label, t("sys_network_wait_auto_hint"))
    y_favorit_label = t("sys_y_favorit_an" if y_favorit()
                        else "sys_y_favorit_aus")
    swap_ok_back_label = t("sys_swap_ok_back_on" if swap_ok_back_enabled()
                           else "sys_swap_ok_back_off")
    # Build 396: welche Pad-Kombination zurueck ins Frontend fuehrt.
    pad_ausstieg_label = t("sys_pad_ausstieg",
                           t("sys_pad_ausstieg_" + pad_ausstieg_art()))
    # Build 434: Pad-Tasten wie im OSD
    _pwo = pad_wie_osd_art()
    if _pwo == "auto":
        _pwo = "auto_an" if pad_wie_osd_aktiv() else "auto_aus"
    pad_wie_osd_label = t("sys_pad_wie_osd", t("sys_pad_wie_osd_" + _pwo))
    sfx_label = t("sys_sfx_on") if sfx_enabled_flag() else t("sys_sfx_off")
    # Build 326: das Bootlogo zum Aussuchen - Dragend, Cirdan,
    # Zufall, neutral (siehe BOOT_LOGO_WAHLEN in fe/settings.py).
    _bl = boot_logo_wahl()
    if _bl == "zufall":
        _bl_name = t("sys_boot_logo_zufall")
    elif _bl == "neutral":
        _bl_name = t("sys_boot_logo_neutral")
    else:
        _bl_name = boot_logo_anzeigename(_bl)
    dragend_logo_label = t("sys_boot_logo", _bl_name)
    # Build 362: MiSTers Hintergrundbild in Dragend-Optik (fe/menu_bild.py).
    try:
        import fe.menu_bild as _MB
        menu_bild_label = t({"dragend": "sys_menu_bild_dragend",
                             "bootlogo": "sys_menu_bild_bootlogo",
                             "eigenes": "sys_menu_bild_eigenes"}.get(
                                 _MB.zustand(), "sys_menu_bild_mister"))
    except Exception:                                    # noqa: BLE001
        menu_bild_label = t("sys_menu_bild_mister")
    fast_scroll_label = t("sys_fast_scroll_on") if fast_scroll_enabled() \
        else t("sys_fast_scroll_off")
    # Build 138: steht direkt unter "Schnelles Scrollen" - beide
    # beschreiben, was waehrend einer gehaltenen Richtungstaste
    # passiert, und wer das eine sucht, meint oft das andere.
    cover_sofort_label = t("sys_cover_sofort_on") if cover_sofort_enabled() \
        else t("sys_cover_sofort_off")
    # Build 143: gehoert zur Wartung, nicht zur Anzeige - es aendert
    # nichts am Bild, sondern legt beim Vorbereiten Dateien an.
    arbeitskopien_label = t("sys_arbeitskopien_on") if arbeitskopien_enabled() \
        else t("sys_arbeitskopien_off")
    pulse_label = t("sys_pulse_on") if pulse_effect_enabled() \
        else t("sys_pulse_off")
    eq_label = t("sys_eq_on") if eq_effect_enabled() \
        else t("sys_eq_off")
    track_marquee_label = t("sys_track_marquee_on") if track_marquee_enabled() \
        else t("sys_track_marquee_off")
    stream_label = t("sys_stream_on") if stream_overlay_enabled() \
        else t("sys_stream_off")
    if not update_check_enabled():
        update_label = t("sys_update_off")
    else:
        _remote_v = load_update_state().get("remote_version")
        if _remote_v and _version_newer(_remote_v, FRONTEND_VERSION):
            update_label = t("sys_update_available", _remote_v)
        else:
            update_label = t("sys_update_on")
    ra_user, _ra_key = load_ra_config()
    ra_label = t("sys_ra_configured", ra_user) if ra_user else t("sys_ra_setup")
    # NEU (Nutzerwunsch: "ich würde gerne die Option haben, die
    # RetroAchievements von dort an und aus zu schalten" - bisher gab es
    # hier nur "neu laden"): zusaetzliche Ein/Aus-Zeile, NUR sichtbar,
    # wenn ueberhaupt Zugangsdaten hinterlegt sind (ra_user) - ohne
    # Einrichtung gibt es noch nichts zum An-/Ausschalten, siehe
    # ra_toggle_enabled()/ra_enabled() in fe/retroachievements.py.
    ra_toggle_label = (t("sys_ra_toggle_on") if ra_toggle_enabled()
                       else t("sys_ra_toggle_off"))

    # NEUES FEATURE (Nutzerwunsch: "koennen wir das Script
    # Frontend_Start.sh, wenn einer kein Autostart eingerichtet hat,
    # irgendwie auf F4 im OSD einbinden?"). Standard AUS - siehe
    # F4_HOTKEY_FLAG in fe/settings.py fuer die Begruendung.
    # NEUES FEATURE (Nutzerfrage: "ist da jetzt quasi ein Schalter unter
    # System/Optionen drin, der den Autostart an- und ausschaltbar
    # macht?"). Steht bewusst DIREKT ueber dem F4-Schalter: die beiden
    # gehoeren zusammen ("Autostart aus, dafuer F4"), und wer den einen
    # sucht, findet so den anderen gleich mit.
    # NEUES FEATURE (Nutzerwunsch: "dass jeder wirklich das angezeigt
    # bekommt, was er auch in seinen ROM-Ordnern sieht") - siehe
    # rom_filter_enabled() in fe/settings.py. Standard AUS.
    rom_filter_label = t("sys_rom_filter_on") if rom_filter_enabled() \
        else t("sys_rom_filter_off")
    # NEU (Build 156): Ordner mit genau einem Spiel aufloesen. Standard
    # AN - siehe einzelordner_aufloesen() in fe/settings.py.
    # Build 175: scharf/weich verkleinern. Steht bei der ANZEIGE, nicht
    # bei den Optionen - es geht darum, wie das Bild aussieht.
    scharf_label = t("sys_scharf_on") if scharf_verkleinern() \
        else t("sys_scharf_off")
    # Build 223: die Schrift. Steht bei der ANZEIGE, direkt neben
    # scharf/weich - es geht darum, wie das Bild aussieht.
    #
    # Gewaehlt wird aus dem, was AUF DER KARTE LIEGT: MiSTer bringt
    # seine OSD-Schriften in /media/fat/font mit, und die Datei, die in
    # der MiSTer.ini steht, steht hier als "wie im OSD" an zweiter
    # Stelle. Mitgeliefert wird keine einzige - siehe schrift_lesen()
    # in fe/settings.py.
    # Build 226: die Lochmaske. Eigener Eintrag mit eigener Seite -
    # bei ueber tausend Masken in MiSTers Sammlung waere ein
    # Durchschalten mit links/rechts keine Auswahl, sondern eine Strafe.
    _maske = maske_lesen()
    if not maske_an():
        masken_label = t("sys_maske", t("sys_maske_aus"))
    elif not _maske:
        masken_label = t("sys_maske", t("sys_maske_keine"))
    else:
        _mk = _maske.rsplit("/", 1)[-1]
        masken_label = t("sys_maske",
                         _mk[:-4] if _mk.lower().endswith(".txt") else _mk)
    # Build 235: das eigene Hintergrundbild. Eigener Eintrag mit
    # eigener Seite, aus demselben Grund wie bei der Maske - und weil
    # man ein Bild sehen will, bevor man es nimmt.
    _hg = hintergrund_lesen()
    if not hintergrund_an():
        hg_label = t("sys_hg", t("sys_hg_aus"))
    elif not _hg:
        hg_label = t("sys_hg", t("sys_hg_keiner"))
    else:
        _hk = _hg.rsplit("/", 1)[-1]
        for _e in (".png", ".jpg", ".jpeg"):
            if _hk.lower().endswith(_e):
                _hk = _hk[:-len(_e)]
                break
        hg_label = t("sys_hg", _hk)
    _schrift = schrift_lesen()
    if not _schrift:
        schrift_label = t("sys_schrift", t("sys_schrift_eigen"))
    elif _schrift == SCHRIFT_OSD:
        schrift_label = t("sys_schrift", t("sys_schrift_osd"))
    else:
        _kurz = _schrift[:-3] if _schrift.lower().endswith(".pf") \
            else _schrift
        schrift_label = t("sys_schrift", _kurz)
    # Build 213: die Beschriftung des update_all-Eintrags. Drei Faelle,
    # und alle drei sind ehrlich - "nicht installiert", "lief vor N
    # Tagen", und "da, aber kein Protokoll gefunden".
    _ua_pfad = MSYS.update_all_pfad()
    if not _ua_pfad:
        update_all_label = t("sys_update_all_fehlt")
    else:
        _ua_tage = MSYS.tage_seit(MSYS.update_all_letzter_lauf())
        if _ua_tage is None:
            update_all_label = t("sys_update_all")
        elif _ua_tage == 0:
            update_all_label = t("sys_update_all_lauf") % t("heute")
        else:
            update_all_label = t("sys_update_all_lauf") % (
                t("vor_tagen") % _ua_tage)
    # Build 478: das Dragend-OSD von hier aus an- und ausschalten
    try:
        import fe.osd_paket as _OP
        _ort = _OP.Ort()
        _stand = _OP.menue_stand(_ort)
        osd_beta_label = t("sys_osd_beta_" + (
            "neuer" if _stand == "an" and _OP.original_neuer(_ort)
            else _stand))
    except Exception:                                    # noqa: BLE001
        osd_beta_label = t("sys_osd_beta_fehlt")
    # Build 250: der Bericht des letzten update_all-Laufs. Der Punkt
    # erscheint nur, wenn es etwas zu berichten gibt - vor dem ersten
    # Lauf aus dem Menue gibt es keinen Bericht, und ein Menuepunkt,
    # der "nichts da" sagt, ist einer zu viel.
    # Build 251: Zaparoo (NFC-Tags). Die Beschriftung sagt den Stand,
    # damit man nicht erst hineingehen muss, um zu sehen, ob der Dienst
    # laeuft - dieselbe Haltung wie bei update_all ("letzter Lauf: ...").
    try:
        import fe.zaparoo as _ZAP
        _z = _ZAP.stand()
        if not _z["installiert"]:
            zaparoo_label = t("sys_zaparoo_fehlt")
        elif _z["laeuft"]:
            zaparoo_label = t("sys_zaparoo", t("zaparoo_laeuft"))
        elif _z["dienst"]:
            zaparoo_label = t("sys_zaparoo", t("zaparoo_laeuft_nicht"))
        else:
            zaparoo_label = t("sys_zaparoo", t("zaparoo_dienst_aus"))
    except Exception:                                    # noqa: BLE001
        zaparoo_label = t("sys_zaparoo_fehlt")
    # Build 251: "nur das Geaenderte nachlesen" - und zwar NUR, wenn
    # der Speicher-Waechter wirklich etwas gemeldet hat. Ein Punkt, der
    # immer dasteht und meistens nichts zu tun hat, ist einer zu viel;
    # dieselbe Regel wie beim Core-Bericht darunter.
    _nachscan_eintraege = ()
    if nachscan_grund:
        if nachscan_rom:
            # Build 258: der Grund kommt vom ROM-Waechter, nicht vom
            # Speicher-Waechter. Dort steht ein Systemkuerzel ("SNES")
            # und kein Datentraeger - medium_art() wuerde daraus
            # "unbekanntes Medium: SNES" machen, und das waere schlicht
            # falsch. Eigener Text, eine Zeile.
            _nachscan_eintraege = ((t("sys_nachscan_rom", nachscan_grund),
                                    "nachscan", None),)
        else:
            try:
                import fe.mister_system as _MSYS2
                _erstes = str(nachscan_grund).lstrip("+-").split(",")[0].strip()
                _art = _MSYS2.medium_art(_erstes)
            except Exception:                            # noqa: BLE001
                _art = ""
            _was = t("medium_" + _art) if _art else t("medium_unbekannt")
            _nachscan_eintraege = ((t("sys_nachscan", _was, nachscan_grund),
                                    "nachscan", None),)
    _core_neu_eintraege = ()
    try:
        import fe.corestand as _CSTAND
        _ber = _CSTAND.bericht_lesen()
        _anz = _CSTAND.anzahl(_ber)
        if _anz:
            _core_neu_eintraege = ((t("sys_core_neu", _anz),
                                    "core_neu", None),)
    except Exception:                                    # noqa: BLE001
        _core_neu_eintraege = ()
    einzelordner_label = t("sys_einzelordner_on") if einzelordner_aufloesen() \
        else t("sys_einzelordner_off")
    _ovx, _ovy = overscan_lesen()
    _ansicht = ansicht_lesen()
    _ansicht_haupt = ansicht_haupt_lesen()
    autostart_label = t("sys_autostart_on") if autostart_enabled() \
        else t("sys_autostart_off")

    def folder(*items):
        return {"folders": {}, "items": list(items)}

    _rl_n, _rl_b = _RL.stand()                   # Build 451

    def _wertung_items():
        """Build 346: die eigenen Wertungen. Bei AUS steht nur der
        Hauptschalter da - wer keine Lust darauf hat, sieht auch keine
        fuenf Unterschalter."""
        if not WT.an():
            return [(t("sys_wertungen_aus"), "wertungen", None)]
        return [
            (t("sys_wertungen_an"), "wertungen", None),
            (t("sys_wertung_fragen_an") if WT.fragen()
             else t("sys_wertung_fragen_aus"), "wertung_fragen", None),
            (t("sys_wertung_fragen_ab", WT.fragen_ab_minuten()),
             "wertung_fragen_ab", None),
            (t("sys_wertung_liste_an") if WT.in_listen()
             else t("sys_wertung_liste_aus"), "wertung_liste", None),
            (t("sys_wertung_kat_spass") if WT.nur_spielspass()
             else t("sys_wertung_kat_alle"), "wertung_kategorien", None),
            (t("sys_wertung_stempel_an") if WT.stempel_an()
             else t("sys_wertung_stempel_aus"), "wertung_stempel", None),
            # Build 347: Zweitmeinung, Monatsheft, Export.
            (t("sys_wertung_zweit_an") if WT.zweitmeinung_an()
             else t("sys_wertung_zweit_aus"), "wertung_zweit", None),
            (t("sys_wertung_heft_an") if WT.heft_an()
             else t("sys_wertung_heft_aus"), "wertung_heft", None),
        ] + ([(t("sys_wertung_monatsheft"), "wertung_monatsheft", None)]
             if WT.heft_an() else []) + [
            (t("sys_wertung_csv"), "wertung_csv", None),
        ]

    ra_items = [(ra_label, "ra_status", None)]
    if ra_user:
        ra_items.append((ra_toggle_label, "ra_toggle", None))
    # Build 327: das RA-Profil (Punkte, Rang, letzte Erfolge, die
    # Auszeichnungen der eigenen Sammlung) - nur mit Zugangsdaten und
    # eingeschaltetem RA, sonst gaebe es nichts abzufragen.
    if ra_user and ra_toggle_enabled():
        ra_items.append((t("sys_ra_profil"), "ra_profil", None))

    # NEU (Build 95, Nutzerwunsch: "Sute hat eine neue Main MiSTer
    # gebaut, die hat nun RA Settings - koennen wir das mit ins Frontend
    # einbauen?"). Fuehrt auf einen eigenen Bildschirm, nicht auf
    # weitere Menuezeilen: es sind zwoelf Werte, davon zwei mit einem
    # Zahlenbereich von -80 bis +80 - das waere als Liste aus
    # Umschalt-Zeilen unbedienbar.
    #
    # Die Zeile haengt NICHT an ra_user (unseren Web-API-Zugangsdaten),
    # sondern an der MiSTer-eigenen Datei: das sind zwei voellig
    # verschiedene Dateien (siehe Kopf von fe/ra_settings.py). Wer RA in
    # MiSTer eingerichtet hat, aber bei uns keinen API-Schluessel
    # hinterlegt hat, soll die Popups trotzdem einstellen koennen - und
    # umgekehrt nicht in ein Menue laufen, das nichts bewirken kann.
    if ra_settings_vorhanden():
        ra_items.append((t("sys_ra_settings"), "ra_settings", None))
    else:
        ra_items.append((t("sys_ra_settings_missing"), "ra_settings_missing",
                         None))

    # NEUES FEATURE (Nutzerwunsch: Schalter fuer die Framebuffer-Groesse):
    # die Zeile erscheint bewusst NUR, wenn der CRT-Modus AUS ist. Im
    # CRT-Modus ist der Framebuffer ohnehin nur 320x240 - eine halbe oder
    # gar geviertelte Auflösung davon (160x120 bzw. 80x60) waere praktisch
    # unlesbar, und es gaebe dort auch nichts zu gewinnen: der gemessene
    # Aufwand pro Bildaufbau liegt auf CRT bereits bei einem Sechstel des
    # HDMI-Werts. Der Punkt loest also genau das Problem, das es nur auf
    # HDMI gibt, und kann im CRT-Modus gar nicht erst falsch gesetzt werden.
    display_items = [
        (video, "crtmenu", None),
        (t("sys_pakete"), "pakete", None),               # Build 491
        (theme_label, "theme", None),
        # Build 171: aus dem gerade aktiven Schema ein eigenes machen.
        # Steht direkt unter der Farbschema-Zeile - dort sucht man es.
        (t("sys_theme_eigen_speichern"), "theme_eigen_speichern", None),
        # Build 172: der Editor. Steht direkt darunter - erst ein
        # eigenes Schema anlegen, dann daran drehen.
        (t("sys_theme_eigen_bearbeiten"), "theme_eigen_bearbeiten", None),
        (sfx_label, "sfx", None),
        (dragend_logo_label, "dragend_logo", None),
        (menu_bild_label, "menu_bild", None),
        (fast_scroll_label, "fast_scroll", None),
        (cover_sofort_label, "cover_sofort", None),
        (scharf_label, "scharf_verkleinern", None),
        (schrift_label, "schrift", None),
        (t("sys_fein_an") if feinheiten_an() else t("sys_fein_aus"),
         "feinheiten", None),
        (hg_label, "hintergrund", None),
        (masken_label, "masken", None),
        # NEU (Build 113): Bildrand. Steht direkt bei den anderen
        # Anzeige-Punkten; wer eine Roehre hat, sucht genau hier.
        # NEU (Build 122): Ansicht der Spieleliste. Steht direkt
        # ueber dem Bildrand - beides sind Punkte, bei denen man sieht,
        # was passiert, sobald man sie drueckt.
        (t("sys_ansicht", t("ansicht_" + _ansicht)), "ansicht", None),
        (t("sys_ansicht_haupt", t("ansicht_" + _ansicht_haupt)),
         "ansicht_haupt", None),
        # NEU (Build 256): vier Kleinigkeiten an der Liste, direkt
        # unter den beiden Ansichten - es ist dieselbe Frage ("wie
        # sieht meine Liste aus?"), nur feiner.
        (scroll_tempo_label, "scroll_tempo", None),
        (ordner_label, "ordner_zuerst", None),
        (favzuerst_label, "favoriten_zuerst", None),
        (ordnerzahl_label, "ordner_zahlen", None),
        (legende_label, "tastenlegende", None),
        (versteckt_label, "versteckt", None),
        (t("sys_overscan_x", _ovx), "overscan_x", None),
        (t("sys_overscan_y", _ovy), "overscan_y", None),
        # NEU (Build 115): fremde Artwork-/Datenquelle unter
        # /media/fat/docs. Steht hier, weil es sichtbar die Anzeige
        # betrifft - es entscheidet, ob bei einem Spiel ein Cover
        # erscheint oder "kein Artwork".
        (t("sys_fremdquellen_on") if fremdquellen_enabled()
         else t("sys_fremdquellen_off"), "fremdquellen", None),
        # BUILD 298: das Cover des Basis-Spiels erben. Steht DIREKT
        # unter den Fremdquellen, weil es dieselbe Frage beantwortet -
        # erscheint bei diesem Spiel ein Cover oder "kein Artwork" -
        # und weil es der letzte Weg ist, der nach allen anderen
        # probiert wird (siehe _art_path_in() in fe/art.py).
        (cover_basis_label, "cover_basis", None),
    ]
    # Build 474: nur noch der Weg zurueck auf voll (siehe FB_SIZE_KLEINER
    # in fe/settings.py)
    if not crt and fb_size_value():
        display_items.append((t("sys_fb_size_zurueck"), "fb_size", None))
    display_items += [
        (pulse_label, "pulse_effect", None),
        # Build 342: steht bei den anderen Effekten - Schnee, Muetze und
        # Lichterkette sind genau so "Schmuck" wie Puls und Equalizer.
        (weihnacht_label, "weihnachten", None),
        # Build 383: der Ladebildschirm je System - auch "Schmuck",
        # deshalb bei den Effekten.
        (t("sys_ladebild_" + LB.modus()), "ladebild", None),
        (eq_label, "eq_effect", None),
        (track_marquee_label, "track_marquee", None),
        (stream_label, "stream_overlay", None),
        (music_label, "music", None),
        (music_src_label, "music_source", None),
        (volume_label, "volume", None),
    ]

    # Build 399: Dragend Town - Dragend schreibt in einen Discord-Kanal
    # (fe/town.py). Eingerichtet wird im Browser (die Webhook-Adresse
    # tippt niemand mit dem Pad ein), geschaltet hier.
    _town = TOWN.laden()

    def _town_schalter(schl):
        return t("sys_town_%s_%s" % (schl, "an" if _town.get(schl)
                                     else "aus"))
    town_items = [
        # Build 477: ohne Discord anmelden (Bot ab 2.4)
        (t("sys_town_zugang", TOWN.anzeigename(_town))
         if TOWN.modus(_town) == "bot" else t("sys_town_anmelden"),
         "town_anmelden", None),
        (t("sys_town_test", TOWN.anzeigename(_town))
         if TOWN.eingerichtet(_town) else t("sys_town_einrichten"),
         "town_test", None),
        # Build 413: das Retro-Quiz des Tages - geht auch ganz ohne Town
        (t("sys_town_quiz"), "town_quiz", None),
    ]
    # Build 424: die Netplay-Raeume - nur, wenn Netplay-Cores da sind
    # (misternetplay). Geht ohne Town: die Raeume kommen vom MiSTer selbst.
    try:
        import fe.netplay_raeume as _NPR
        if _NPR.kerne_da():
            # Build 449: solange der Punkt zu sehen ist, frischt das
            # Frontend die Zahl auf (_netplay_zahl_auffrischen())
            town_items.append((_NPR.menue_text(t), "netplay_raeume", None))
    except Exception:                                    # noqa: BLE001
        pass
    # Die Schalter erst, wenn es eine Adresse gibt - vorher taeten sie
    # nichts.
    if TOWN.eingerichtet(_town):
        town_items += [
            (_town_schalter("spielt"), "town_spielt", None),
            (_town_schalter("erfolge"), "town_erfolge", None),
            (_town_schalter("netplay"), "town_netplay_an", None),
        ]
    # Build 400: mit dem Town-Bot dazu die Tafel - zum Ansehen und der
    # Schalter, ob man selbst darauf steht.
    if TOWN.modus(_town) == "bot":
        town_items += [
            (t("sys_town_tafel"), "town_tafel", None),
            (_town_schalter("tafel"), "town_tafel_an", None),
            # Build 413: der Ticker unten auf der Hauptseite
            (_town_schalter("ticker"), "town_ticker_an", None),
            # Build 405: Town-Fenster und Freundesnachrichten
            (t("sys_town_fenster"), "town_fenster", None),
            (t("sys_town_post_kurz"), "town_post", None),
            (_town_schalter("post"), "town_post_an", None),
        ]
        if _town.get("post"):
            town_items.append((_town_schalter("dm"), "town_dm_an", None))
        # Build 411: gemeinsame Wertungen - teilen und vergleichen
        town_items.append((_town_schalter("wertungen"), "town_wertungen_an",
                           None))
        if _town.get("wertungen"):
            town_items.append((t("sys_town_vergleich"), "town_vergleich",
                               None))
        # Build 426: Netplay mit dem Pad einrichten - Adresse und Schluessel
        # kommen vom Town-Bot (ab 2.1); ohne Bot bleibt das Script.
        town_items.append((t("sys_netplay_einrichten"), "netplay_einrichten",
                           None))

    # Build 468: eine flache Liste. In welcher Gruppe ein Punkt steht und an
    # welcher Stelle, sagt fe/menue_ordnung.py.
    if einfach is None:
        einfach = menue_einfach()
    eintraege = ra_items + town_items + display_items + [
        (t("top10_time_action"), "top10_time", None),
        (t("top10_launches_action"), "top10_launches", None),
        (t("sys_milestones_action"), "milestones", None),
        (t("sys_trophy_action"), "trophy_room", None),
        (t("sys_year_review_action"), "year_review", None),
        (t("sys_diary_action"), "diary", None),
        *_wertung_items(),
        # Build 350: die Heft-Tests von kultboy.com (Vorgabe AUS).
        (t("sys_kultboy_an") if KB.an() else t("sys_kultboy_aus"),
         "kultboy_an", None),
        # Build 351: die Zeitmaschine (Vorgabe AN).
        (t("sys_zm_an") if ZM.an() else t("sys_zm_aus"),
         "zeitmaschine_an", None),
        # Build 352: Blitz, Wirbel und Sound beim Reisen (Vorgabe AN).
        (t("sys_zm_effekt_an") if RE.an() else t("sys_zm_effekt_aus"),
         "zeitreise_effekt_an", None),
        (t("sys_crt_test_action"), "crt_test", None),
        # NEU (Build 73): einmalig alle Cover-Miniaturen vorberechnen.
        # Bewusst HIER unter "Verhalten" und nicht unter "Anzeige":
        # es aendert nichts am Aussehen, sondern nur daran, wie
        # schnell sich das Frontend anfuehlt.
        (t("sys_thumb_prewarm_action"), "thumb_prewarm", None),
        # Build 376: je Kategorie nachsehen, was fertig ist.
        (t("sys_thumb_pruefen_action"), "thumb_pruefen", None),
        # NEU (Build 145): dieselbe Arbeit, aber an einen PC
        # abgegeben - schreibt nur die Auftragsdatei.
        (t("sys_thumb_auftrag_action"), "thumb_auftrag", None),
        (curated_label, "curated", None),
        (rom_filter_label, "rom_filter", None),
        # Direkt unter dem ROM-Filter: beide formen die Liste beim
        # Einlesen, beide stossen danach einen Neuscan an. Wer den
        # einen sucht, findet so den anderen gleich mit.
        (einzelordner_label, "einzelordner", None),
        # Build 174: Core-Fassung je System. Steht bei den
        # Optionen, nicht bei der Anzeige - es geht ums Starten.
        # Build 250: die Hauptseite einrichten. Steht bei den
        # Optionen und nicht bei der Anzeige - es geht nicht
        # darum, WIE die Kategorien aussehen, sondern WELCHE es
        # gibt und in welcher Reihenfolge.
        (t("sys_hauptseite"), "hauptseite", None),
        # Build 251: NFC-Tags. Steht bei den Optionen neben der
        # Core-Wahl, denn es geht ums Starten von Spielen.
        (zaparoo_label, "zaparoo", None),
        *_core_neu_eintraege,
        (t("sys_cores"), "cores", None),
        # Build 309: der volle Bestand mit Alter. Direkt unter der
        # Core-Wahl, denn es ist dieselbe Frage von der anderen
        # Seite: dort waehlt man eine Fassung, hier sieht man,
        # welche man ueberhaupt hat und wie alt sie sind.
        (t("sys_core_uebersicht"), "core_uebersicht", None),
        # Build 470: sofort weiterspielen
        (t("sys_stelle_an" if STELLE.an() else "sys_stelle_aus"),
         "stelle_an", None),
        # Build 469: eigene Tasten und Einstellungen je Spiel
        (t("sys_eigen_liste", len(EIGEN.laden())), "eigen_liste", None),
        # Build 378: NES/SNES ueber den RA-Core, solange das
        # MiSTer-Hauptprogramm sie aus einer MGL nicht laedt.
        (t("sys_ra_umgehung_an") if RAU.an()
         else t("sys_ra_umgehung_aus"), "ra_umgehung", None),
        # Build 213: update_all starten. Direkt neben der
        # Core-Wahl, denn das ist derselbe Themenbereich - hier
        # waehlt man eine Fassung, dort holt man neue. Die
        # Beschriftung nennt den letzten Lauf, damit die
        # Entscheidung "brauche ich das jetzt?" ohne Nachsehen
        # moeglich ist; fehlt update_all, sagt sie das.
        (update_all_label, "update_all", None),
        # Build 250: was der letzte Lauf geaendert hat. Der
        # Punkt erscheint nur, wenn es einen Bericht gibt - vor dem
        # ersten update_all aus dem Menue gibt es nichts zu zeigen,
        # und ein Punkt, der "nichts da" sagt, ist einer zu viel.
        (attract_label, "attract", None),
        (attract_delay_label, "attract_delay", None),
        (attract_art_label, "attract_art", None),
        *([(attract_zeit_label, "attract_spielzeit", None)]
          if _attract_art != "cover" else []),
        # Build 421: welche Systeme der Attract-Modus zeigt
        (t("sys_attract_systeme",
           t("zz_alle_kurz") if not _ATS.AUSWAHL.laden()
           else len(_ATS.AUSWAHL.laden())), "attract_systeme", None),
        (ziehung_label, "ziehung_spannung", None),
        # Build 354: aus welchen Systemen der Zufalls-Zock zieht.
        (t("sys_zz_systeme",
           t("zz_alle_kurz") if not ZA.laden() else len(ZA.laden())),
         "zufall_systeme", None),
        (tz_label, "timezone", None),
        (netwait_label, "network_wait", None),
        (autostart_label, "autostart", None),
        (t("sys_language"), "language", None),
        (t("sys_configure_buttons"), "remap", None),
        (t("sys_reset_buttons"), "remap_reset", None),
        # NEU (Nutzerwunsch: Bestaetigen/Abbrechen auf manchen Pads
        # andersherum als vom Frontend angenommen - siehe
        # save_swap_ok_back()/swap_ok_back_enabled() in fe/input.py):
        # ein einziger Umschalter statt der kompletten Remap-
        # Prozedur fuer genau diesen (haeufigsten) Einzelfall.
        # Build 434: die Pad-Tasten so, wie sie im OSD liegen.
        (pad_wie_osd_label, "pad_wie_osd", None),
        (swap_ok_back_label, "swap_ok_back", None),
        # Build 489
        (y_favorit_label, "y_favorit", None),
        (pad_ausstieg_label, "pad_ausstieg", None),
        # Build 335: zeigt jede gedrueckte Taste (fe/padtest.py).
        (t("sys_padtest"), "padtest", None),
        # Build 345: die Vorfuehrung - Dragend in neun Kapiteln (427),
        # mit Weiter/Zurueck (fe/vorfuehrung.py).
        (t("sys_vorfuehrung"), "vorfuehrung", None),
        (t("sys_help_action"), "help", None),
        # Build 449: welcher Stand auf der Karte liegt
        ("Dragend " + version_text(), "version", None),
        (t("sys_setup_wizard"), "setup_wizard", None),
        (t("sys_secrets_action"), "secrets", None),
        (t("sys_credits_action"), "credits", None),
        (update_label, "update_check", None),
        (osd_beta_label, "osd_beta", None),
        (t("sys_osd"), "osd", None),
        # Build 377: Erste Hilfe - sieht nach, aendert nichts
        # (fe/problemloeser.py). Ganz oben: wer etwas sucht, weil
        # etwas nicht geht, soll nicht lange suchen muessen.
        (t("sys_erste_hilfe"), "erste_hilfe", None),
        # Build 386: der Stand von LAN/WLAN/Bluetooth, und MiSTers
        # eigene Werkzeuge (wifi.sh, btpair) von hier aus starten.
        (t("sys_netzwerk"), "netzwerk", None),
        # Build 387: die Verwaltung im Browser - Standard AUS. Die
        # Beschriftung nennt die Adresse; die PIN steht darunter.
        (_verwaltung_label(), "verwaltung", None),
        (_verwaltung_pin_label(), "verwaltung_pin", None),
        (t("sys_handy"), "handy", None),                 # Build 490
        # Build 251: der gezielte Nachscan steht DIREKT ueber dem
        # vollen Neueinlesen. Wer das eine sucht, findet das andere
        # gleich mit - und sieht, dass es die schnellere Wahl gibt.
        # Build 258: der Schalter steht beim Nachlesen und
        # nicht bei den Anzeige-Punkten - es geht um das
        # Einlesen der Spieleliste, nicht um das Aussehen.
        (romwacht_label, "romwacht", None),
        # NUR WENN DER WAECHTER AN IST: ein Schalter fuer das
        # Nachlesen von Aenderungen, die niemand sucht, waere ein
        # Menuepunkt ohne Wirkung - und ein Menuepunkt, der nichts
        # tut, ist in diesem Projekt schon einmal als Fehler
        # gemeldet worden (Build 284).
        *([(romwacht_auto_label, "romwacht_auto", None)]
          if romwacht_an() else []),
        (multidisc_label, "multidisc", None),
        # Build 360: Regionen und Versionen unter einem Titel.
        (versionen_label, "versionen", None),
        *_nachscan_eintraege,
        (t("sys_rescan"), "rescan", None),
        # NEU (Build 88, Nutzerwunsch: "Boxarts nachladen sowie
        # Spieledaten nachladen ebenso machen"). Beide Skripte liefen
        # bisher NUR im Ersteinrichtungs-Assistenten (Schritt 4 und
        # 5). Wer spaeter nachladen wollte, musste entweder den
        # ganzen Assistenten erneut durchlaufen oder das Frontend
        # verlassen und das Skript im OSD starten. Der Code dafuer
        # war die ganze Zeit da - er stand nur an einer Stelle, an
        # die man im Alltag nicht kommt.
        # NEU (Build 91, Nutzerwunsch: "vielleicht sollten wir noch
        # einbauen, dass man per Hand den Cache fuer SD sowie HD
        # unter System/Wartung einmal leeren kann"). Bis dahin ging
        # das nur ueber SSH.
        (t("sys_thumb_clear"), "thumb_clear", None),
        # Build 143: die JPEG-Arbeitskopien. Steht direkt beim
        # Miniatur-Zwischenspeicher, weil es genau dort wirkt -
        # geschrieben wird waehrend "Miniaturen vorbereiten".
        (arbeitskopien_label, "arbeitskopien", None),
        # Build 437: ROM-Ordner, die anders heissen/woanders liegen
        (t("sys_rom_suche"), "rom_suche", None),
        (t("sys_boxart_download"), "boxart_download", None),
        (t("sys_gameinfo_download"), "gameinfo_download", None),
        (t("sys_redraw"), "redraw", None),
        # Build 329: das Gimmick - nur, wenn die Datei und der
        # C64-Core auf der Karte liegen (siehe fe/gimmick.py).
        *([(t("sys_invade_a_load"), "invade_a_load", None)]
          if GIMMICK.verfuegbar() else []),
        # Build 330: was den Computern noch fehlt (fe/computer.py).
        (t("sys_computer_check"), "computer_check", None),
        # Build 359: startet jedes Arcade-Spiel? (fe/arcade.py)
        (t("sys_arcade_check"), "arcade_check", None),
        # Build 356: Sicherung & Umzug, Fehler melden
        # (fe/sicherung.py, fe/fehlerbericht.py). Direkt vor dem
        # Neustart: beides sind Dinge, die man tut, bevor man etwas
        # Groesseres tut.
        (t("sys_sicherung"), "sicherung", None),
        # Build 369: Spielstaende sichern (fe/spielstaende.py) und
        # die Speicherplatz-Uebersicht (fe/speicherplatz.py).
        (t("sys_spielstaende"), "spielstaende", None),
        (t("sys_speicherplatz"), "speicherplatz", None),
        # Build 442: Cover und Miniaturen ohne Spiel
        # (fe/aufraeumen.py) - neben der Uebersicht, die zeigt, dass
        # der Platz knapp wird.
        (t("sys_aufraeumen"), "aufraeumen", None),
        # Build 451: Spiele loeschen (fe/rom_loeschen.py). Der
        # Papierkorb steht da, solange etwas darin liegt.
        (t("sys_rom_loeschen_an" if _RL.an()
           else "sys_rom_loeschen_aus"), "rom_loeschen_an", None),
        *([(t("sys_rom_papierkorb", _rl_n, _SPL.menge(_rl_b)),
            "rom_papierkorb", None)] if _RL.an() or _rl_n else []),
        # Build 357: Update mit Rueckfall (fe/rueckfall.py).
        (t("sys_rueckfall"), "rueckfall", None),
        (t("sys_fehlerbericht"), "fehlerbericht", None),
        (t("sys_einf_aus" if einfach else "sys_einf_an"), "menue_einfach",
         None),
        (t("sys_reboot"), "reboot", None),
        (t("sys_quit"), "quit", None),
    ]

    wurzel = ORDNUNG.baum(eintraege, t, einfach)
    if einfach:
        return wurzel
    # Diese Gruppen haengen am Geraet und stehen hinter den eigenen
    groups = wurzel["folders"]
    if cores_subcats:
        groups["Cores"] = {
            "folders": {name: folder(*items) for name, items in cores_subcats if items},
            "items": [],
        }
    if standalone_items:
        for name, items in standalone_items.items():
            if items:
                groups[name] = folder(*items)
    if scripts_items:
        groups["Scripts"] = folder(*scripts_items)
    return wurzel



from fe.search import _normalize_for_search, jump_to_letter

# ----------------------------------------------------------------------------
# FRONTEND
# ----------------------------------------------------------------------------

