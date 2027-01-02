#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Uebersetzungen (Deutsch/Englisch) - ausgelagert aus frontend.py als
ersten Schritt der schrittweisen Modularisierung (siehe Git-Branch
'modular-refactor'). Komplett in sich geschlossen: TRANSLATIONS,
Sprachauswahl-Persistierung (LANGUAGE_FILE), und die t()-Hilfsfunktion,
die im restlichen Code an ueber 200 Stellen verwendet wird.

WICHTIG (Python-Import-Falle bei mutierbaren Modul-Variablen):
CURRENT_LANG wird von set_language() nachtraeglich per "global"
umgeschrieben. Ein einfaches "from fe.translations import CURRENT_LANG"
an anderer Stelle wuerde dort eine EINGEFRORENE Kopie zum Import-
Zeitpunkt erzeugen, die spaetere Aenderungen NICHT mehr mitbekommt -
deshalb gibt es zusaetzlich current_lang() als Funktion, die man
stattdessen aufruft (liest IMMER den aktuellen Wert aus diesem Modul).
"""
import os
import fe.atomar as ATOMAR  # Build 423: ganz oder gar nicht

LANGUAGE_FILE = "/media/fat/frontend/language"

TRANSLATIONS = {
    "categories":      {"en": "%d categories",  "de": "%d Kategorien"},
    "entries":         {"en": "%d entries",      "de": "%d Einträge"},
    "quit_confirm":    {"en": "Quit the frontend?", "de": "Frontend wirklich beenden?"},
    "yes":             {"en": "Yes", "de": "Ja"},
    "no":              {"en": "No",  "de": "Nein"},
    # NEU (Nutzer-Rueckmeldung: "Frontend beenden" schien nicht zu
    # funktionieren - ein echtes frontend.log zeigte, dass wiederholt
    # NUR "ok" gedrueckt wurde, nie "links"/"rechts" davor, wodurch
    # immer die vorausgewaehlte "Nein"-Option bestaetigt wurde, siehe
    # draw_confirm_dialog()/_confirm_dialog_toggle()): sichtbarer
    # Hinweistext direkt im Ja/Nein-Dialog, analog zum bereits
    # bestehenden core_choice_hint.
    "confirm_dialog_hint": {"en": "Left/Right or Up/Down to choose, OK to confirm",
                            "de": "Links/Rechts oder Hoch/Runter wählen, OK bestätigen"},
    # NEUES FEATURE (Nutzerwunsch: "koennen wir das Update-Popup um eine
    # Abfrage 'jetzt installieren oder spaeter' erweitern?") - siehe
    # _start_update_install_dialog()/draw_confirm_dialog() in frontend.py.
    "update_install_confirm": {"en": "Update v%s available. Install now?",
                               "de": "Update v%s verfügbar. Jetzt installieren?"},
    "build_install_confirm": {"en": "New: %s. Install now?",
                              "de": "Neu: %s. Jetzt installieren?"},
    "install_now":     {"en": "Now",   "de": "Jetzt"},
    "install_later":   {"en": "Later", "de": "Später"},
    "players":         {"en": "Players: %s", "de": "Spieler: %s"},
    "year":            {"en": "Year: %s",    "de": "Jahr: %s"},
    "playtime_shown":  {"en": "Played: %s",  "de": "Gespielt: %s"},
    "ra_progress_shown": {"en": "RA: %d/%d", "de": "RA: %d/%d"},
    # Build 327: die RA-Auszeichnung hinter dem Fortschritt und auf dem
    # Cover (siehe _ra_abzeichen() in frontend.py).
    "ra_award_mastered": {"en": "mastered", "de": "gemeistert"},
    "ra_award_completed": {"en": "completed", "de": "abgeschlossen"},
    "ra_award_beaten_hardcore": {"en": "beaten (hardcore)",
                                 "de": "beendet (Hardcore)"},
    "ra_award_beaten_softcore": {"en": "beaten", "de": "beendet"},
    "ra_badge_mastered": {"en": "MASTERED", "de": "MEISTER"},
    "ra_badge_beaten": {"en": "BEATEN", "de": "BEENDET"},
    # Build 327: Sitzungsbilanz und RA-Profil.
    "ra_bilanz_holen": {"en": "RetroAchievements: checking this session ...",
                        "de": "RetroAchievements: Sitzung wird ausgewertet ..."},
    "ra_bilanz_titel": {"en": "RETROACHIEVEMENTS - SESSION",
                        "de": "RETROACHIEVEMENTS - SITZUNG"},
    "ra_bilanz_neu": {"en": "+%d achievements  +%d points",
                      "de": "+%d Erfolge  +%d Punkte"},
    "ra_bilanz_stand": {"en": "Now %d of %d (%d %%)",
                        "de": "Stand: %d von %d (%d %%)"},
    "ra_bilanz_mastered": {"en": "Game mastered - everything in hardcore!",
                           "de": "Spiel gemeistert - alles im Hardcore-Modus!"},
    "ra_bilanz_completed": {"en": "Game completed - every achievement!",
                            "de": "Spiel abgeschlossen - alle Erfolge!"},
    "ra_bilanz_hinweis": {"en": "Any button: continue",
                          "de": "Beliebige Taste: weiter"},
    "sys_ra_profil": {"en": "RA profile", "de": "RA-Profil"},
    "ra_profil_titel": {"en": "RA PROFILE: %s", "de": "RA-PROFIL: %s"},
    "ra_profil_punkte": {"en": "%d points", "de": "%d Punkte"},
    "ra_profil_softcore": {"en": "Softcore points: %d",
                           "de": "Softcore-Punkte: %d"},
    "ra_profil_true": {"en": "True points: %d", "de": "True Points: %d"},
    "ra_profil_rang": {"en": "Rank: %d", "de": "Rang: %d"},
    "ra_profil_rang_von": {"en": "Rank: %d of %d", "de": "Rang: %d von %d"},
    "ra_profil_seit": {"en": "Member since: %s", "de": "Mitglied seit: %s"},
    "ra_profil_offline": {"en": "No connection to RetroAchievements - showing your collection only.",
                          "de": "Keine Verbindung zu RetroAchievements - nur deine Sammlung."},
    "ra_profil_sammlung": {"en": "Mastered %d | completed %d | beaten %d | started %d",
                           "de": "Gemeistert %d | abgeschlossen %d | beendet %d | angefangen %d"},
    "ra_profil_letzte": {"en": "Recent achievements:",
                         "de": "Zuletzt freigeschaltet:"},
    "completed_shown": {"en": "Completed", "de": "Durchgespielt"},
    "milestone_playtime_1h": {"en": "Played 1 hour total", "de": "Insgesamt 1 Stunde gespielt"},
    "milestone_playtime_10h": {"en": "Played 10 hours total", "de": "Insgesamt 10 Stunden gespielt"},
    "milestone_playtime_50h": {"en": "Played 50 hours total", "de": "Insgesamt 50 Stunden gespielt"},
    "milestone_playtime_100h": {"en": "Played 100 hours total", "de": "Insgesamt 100 Stunden gespielt"},
    "milestone_launches_10": {"en": "Launched 10 games", "de": "10 Spiele gestartet"},
    "milestone_launches_50": {"en": "Launched 50 games", "de": "50 Spiele gestartet"},
    "milestone_launches_100": {"en": "Launched 100 games", "de": "100 Spiele gestartet"},
    "milestone_launches_500": {"en": "Launched 500 games", "de": "500 Spiele gestartet"},
    "milestone_systems_3": {"en": "Explorer: 3 different systems", "de": "Entdecker: 3 verschiedene Systeme"},
    "milestone_systems_5": {"en": "Explorer: 5 different systems", "de": "Entdecker: 5 verschiedene Systeme"},
    "milestone_systems_10": {"en": "Explorer: 10 different systems", "de": "Entdecker: 10 verschiedene Systeme"},
    "milestone_completed_1": {"en": "First game completed", "de": "Erstes Spiel durchgespielt"},
    "milestone_completed_5": {"en": "5 games completed", "de": "5 Spiele durchgespielt"},
    "milestone_completed_10": {"en": "10 games completed", "de": "10 Spiele durchgespielt"},
    "milestone_completed_25": {"en": "25 games completed", "de": "25 Spiele durchgespielt"},
    "milestones_title": {"en": "MY ACHIEVEMENTS", "de": "MEINE ERFOLGE"},
    "milestones_summary": {"en": "%d of %d unlocked", "de": "%d von %d freigeschaltet"},
    "hidden_section_title": {"en": "Hidden achievements (%d/%d)",
                             "de": "Versteckte Erfolge (%d/%d)"},
    "hidden_mystery": {"en": "??? (keep playing to find out)",
                       "de": "??? (einfach weiterspielen)"},
    "hidden_night_owl": {"en": "Night Owl: played between midnight and 5am",
                         "de": "Nachteule: zwischen 0 und 5 Uhr gespielt"},
    "hidden_marathon": {"en": "Marathon: a single session over 3 hours",
                        "de": "Marathon: eine Sitzung über 3 Stunden am Stück"},
    "hidden_collector": {"en": "Collector: 10 favorites at once",
                         "de": "Sammlerin: 10 Favoriten gleichzeitig"},
    "hidden_completionist": {"en": "Regular: one game launched 20+ times",
                             "de": "Stammspieler: ein Spiel 20+ mal gestartet"},
    "hidden_legend": {"en": "Legend: reached every top-tier milestone at once",
                      "de": "Legende: alle höchsten Meilensteine gleichzeitig erreicht"},
    "hidden_early_bird": {"en": "Early Bird: played between 5am and 7am",
                          "de": "Frühaufsteher: zwischen 5 und 7 Uhr gespielt"},
    "hidden_weekend_warrior": {"en": "Weekend Warrior: played both Saturday and Sunday of the same week",
                               "de": "Wochenend-Krieger: an Samstag UND Sonntag derselben Woche gespielt"},
    "hidden_comeback": {"en": "Comeback: returned to a game after 6+ months away",
                        "de": "Comeback: ein Spiel nach 6+ Monaten Pause wieder gestartet"},
    "hidden_versatile": {"en": "Versatile: 4+ different systems in a single day",
                         "de": "Vielseitig: an einem Tag Spiele aus 4+ verschiedenen Systemen gestartet"},
    "hidden_perfectionist": {"en": "Perfectionist: 100% RetroAchievements completion on a game",
                             "de": "Perfektionist: ein Spiel zu 100% bei RetroAchievements abgeschlossen"},
    "achievement_popup": {"en": "Achievement unlocked: %s",
                          "de": "Erfolg freigeschaltet: %s"},
    "achievement_popup_multi": {"en": "%d achievements unlocked!",
                                "de": "%d Erfolge freigeschaltet!"},
    "secret_unlocked": {"en": "Secret unlocked: %s", "de": "Geheimnis freigeschaltet: %s"},
    "secret_sound_replay": {"en": "\u2669 secret sound \u2669", "de": "\u2669 geheimer Sound \u2669"},
    "secrets_title": {"en": "SECRETS", "de": "GEHEIMNISSE"},
    "secrets_summary": {"en": "%d of %d found", "de": "%d von %d gefunden"},
    "secrets_keyboard_hint": {"en": "Codes only work via keyboard, not gamepad",
                              "de": "Codes funktionieren nur per Tastatur, nicht per Gamepad"},
    "secret_origin_secret_theme_1": {"en": "Origin: the Konami Code (Contra, Gradius, ...)",
                                     "de": "Herkunft: der Konami-Code (Contra, Gradius, ...)"},
    "secret_origin_entwicklerraum": {"en": "Origin: the Capcom Code (Street Fighter II)",
                                     "de": "Herkunft: der Capcom-Code (Street Fighter II)"},
    "secret_origin_secret_sound": {"en": "Origin: the Ikari Warriors continue code",
                                   "de": "Herkunft: der Ikari-Warriors-Weiterspielen-Code"},
    "secret_origin_dev_room_bonus": {"en": "Origin: found by trying things inside a secret itself",
                                     "de": "Herkunft: gefunden, indem im Geheimnis selbst weiterprobiert wurde"},
    "secret_origin_rainbow_cursor": {"en": "Origin: just spell it out",
                                     "de": "Herkunft: einfach buchstabieren"},
    "secret_origin_chiptune_sound": {"en": "Origin: an 8-bit state of mind",
                                     "de": "Herkunft: eine 8-Bit-Geisteshaltung"},
    "max_level_boot_effect": {"en": "FRONTEND LEVEL MAX", "de": "FRONTEND-LEVEL MAX"},
    "secret_name_secret_theme_1": {"en": "hidden theme", "de": "geheimes Theme"},
    "secret_name_entwicklerraum": {"en": "developer room", "de": "Entwicklerraum"},
    "secret_name_secret_sound": {"en": "hidden sound", "de": "geheimer Sound"},
    "secret_name_dev_room_bonus": {"en": "a secret within a secret", "de": "ein Geheimnis im Geheimnis"},
    "secret_name_rainbow_cursor": {"en": "rainbow cursor", "de": "Regenbogen-Cursor"},
    "secret_name_chiptune_sound": {"en": "chiptune jingle", "de": "Chiptune-Jingle"},
    "secret_origin_theme_snes": {"en": "Origin: Batman Forever (SNES) stage select",
                                 "de": "Herkunft: Batman Forever (SNES) Stage-Auswahl"},
    "secret_name_theme_snes": {"en": "hidden theme: SNES", "de": "geheimes Theme: SNES"},
    "secret_origin_theme_gb": {"en": "Origin: Game Genie \"Message 2\" (Game Boy)",
                               "de": "Herkunft: Game Genie \"Message 2\" (Game Boy)"},
    "secret_name_theme_gb": {"en": "hidden theme: Game Boy", "de": "geheimes Theme: Game Boy"},
    "secret_origin_theme_gbc": {"en": "Origin: cheat menu code from Space Invaders (Game Boy Color)",
                                "de": "Herkunft: Cheat-Menü-Code aus Space Invaders (Game Boy Color)"},
    "secret_name_theme_gbc": {"en": "hidden theme: Game Boy Color", "de": "geheimes Theme: Game Boy Color"},
    "secret_origin_theme_n64": {"en": "Origin: Robotron 64 (N64)",
                                "de": "Herkunft: Robotron 64 (N64)"},
    "secret_name_theme_n64": {"en": "hidden theme: N64", "de": "geheimes Theme: N64"},
    "secret_origin_theme_ps1": {"en": "Origin: Aladdin (PS1)",
                                "de": "Herkunft: Aladdin (PS1)"},
    "secret_name_theme_ps1": {"en": "hidden theme: PS1", "de": "geheimes Theme: PS1"},
    "secret_origin_theme_megadrive": {"en": "Origin: Sonic 2 (Mega Drive) sound test code",
                                      "de": "Herkunft: Sonic 2 (Mega Drive) Sound-Test-Code"},
    "secret_name_theme_megadrive": {"en": "hidden theme: Mega Drive", "de": "geheimes Theme: Mega Drive"},
    "secret_origin_theme_sms": {"en": "Origin: Sonic Chaos (Master System) sound test code",
                                "de": "Herkunft: Sonic Chaos (Master System) Sound-Test-Code"},
    "secret_name_theme_sms": {"en": "hidden theme: Master System", "de": "geheimes Theme: Master System"},
    "secret_origin_theme_gamegear": {"en": "Origin: Sonic Chaos (Game Gear) sound test code",
                                     "de": "Herkunft: Sonic Chaos (Game Gear) Sound-Test-Code"},
    "secret_name_theme_gamegear": {"en": "hidden theme: Game Gear", "de": "geheimes Theme: Game Gear"},
    "secret_origin_theme_saturn": {"en": "Origin: Sonic Jam / Sonic 2 level select (Saturn)",
                                   "de": "Herkunft: Sonic Jam / Sonic 2 Level-Auswahl (Saturn)"},
    "secret_name_theme_saturn": {"en": "hidden theme: Saturn", "de": "geheimes Theme: Saturn"},
    "flourish_snes": {"en": "SUPER NINTENDO MODE", "de": "SUPER-NINTENDO-MODUS"},
    "flourish_gb": {"en": "GAME BOY MODE", "de": "GAME-BOY-MODUS"},
    "flourish_gbc": {"en": "GAME BOY COLOR MODE", "de": "GAME-BOY-COLOR-MODUS"},
    "flourish_n64": {"en": "N64 TURBO MODE", "de": "N64-TURBO-MODUS"},
    "flourish_ps1": {"en": "PLAYSTATION MODE", "de": "PLAYSTATION-MODUS"},
    "flourish_megadrive": {"en": "MEGA DRIVE MODE", "de": "MEGA-DRIVE-MODUS"},
    "flourish_sms": {"en": "MASTER SYSTEM MODE", "de": "MASTER-SYSTEM-MODUS"},
    "flourish_gamegear": {"en": "GAME GEAR MODE", "de": "GAME-GEAR-MODUS"},
    "flourish_saturn": {"en": "SATURN MODE", "de": "SATURN-MODUS"},
    "dev_room_title": {"en": "DEVELOPER ROOM", "de": "ENTWICKLERRAUM"},
    "dev_room_level": {"en": "Frontend level: %d of %d", "de": "Frontend-Level: %d von %d"},
    "dev_room_secrets": {"en": "Secrets found: %d of %d", "de": "Geheimnisse gefunden: %d von %d"},
    "dev_room_credits_1": {"en": "Built by Dragrem.",
                           "de": "Gebaut von Dragrem."},
    "dev_room_credits_2": {"en": "With contributions from TheRealSutefan and Dfense1980.",
                           "de": "Mit Beiträgen von TheRealSutefan und Dfense1980."},
    "dev_room_thanks": {"en": "Thanks for playing around with hidden things.",
                        "de": "Danke, dass du an geheimen Dingen herumprobierst."},
    "dev_room_bonus_message": {
        "en": "Thanks for looking closely!",
        "de": "Danke fürs genaue Hinschauen!"},
    "seasonal_xmas": {"en": "* Merry Christmas! *", "de": "* Frohe Weihnachten! *"},
    "seasonal_nye": {"en": "* Happy New Year! *", "de": "* Guten Rutsch! *"},
    "credits_title": {"en": "CREDITS", "de": "MITWIRKENDE"},
    "credits_creator_heading": {"en": "Created by", "de": "Erstellt von"},
    "credits_creator_entry": {"en": "Dragrem", "de": "Dragrem"},
    "credits_contrib_heading": {"en": "Contributions", "de": "Beiträge"},
    "credits_contrib_sutefan": {"en": "TheRealSutefan - patches, RA tools, bugfixes",
                                "de": "TheRealSutefan - Patches, RA-Werkzeuge, Bugfixes"},
    "credits_contrib_dfense": {"en": "Dfense1980 - contributions",
                               "de": "Dfense1980 - Mitwirkung"},
    "credits_thanks_heading": {"en": "Thanks", "de": "Danke"},
    "credits_thanks_entry": {"en": "To everyone playing, testing and reporting bugs.",
                             "de": "An alle, die spielen, testen und Fehler melden."},
    "trophy_room_title": {"en": "TROPHY ROOM", "de": "TROPHÄENRAUM"},
    "trophy_favorite_system": {"en": "Favorite system: %s",
                               "de": "Lieblingssystem: %s"},
    "trophy_top_game": {"en": "Most played: %s", "de": "Meistgespielt: %s"},
    "trophy_total_playtime": {"en": "Total playtime: %s",
                              "de": "Insgesamt gespielt: %s"},
    "trophy_launches": {"en": "Games launched: %d", "de": "Spiele gestartet: %d"},
    "trophy_systems": {"en": "Systems explored: %d",
                       "de": "Systeme ausprobiert: %d"},
    "trophy_achievements": {"en": "Achievements: %d of %d",
                            "de": "Erfolge: %d von %d"},
    "trophy_summary": {"en": "A retro gamer on %d systems, %d of %d achievements unlocked.",
                       "de": "Retro-Spieler(in) auf %d Systemen, %d von %d Erfolgen freigeschaltet."},
    "year_review_title": {"en": "YEAR IN REVIEW %s", "de": "JAHRESRÜCKBLICK %s"},
    "year_review_empty": {"en": "Nothing recorded for this year yet - keep playing!",
                          "de": "Für dieses Jahr noch nichts aufgezeichnet - einfach weiterspielen!"},
    "year_review_favorite_system": {"en": "Favorite system this year: %s",
                                    "de": "Lieblingssystem dieses Jahr: %s"},
    "year_review_top_game": {"en": "Most played this year: %s",
                             "de": "Meistgespielt dieses Jahr: %s"},
    "year_review_total_playtime": {"en": "Played this year: %s",
                                   "de": "Dieses Jahr gespielt: %s"},
    "year_review_launches": {"en": "Games launched: %d", "de": "Spiele gestartet: %d"},
    "year_review_games": {"en": "Different games: %d", "de": "Verschiedene Spiele: %d"},
    "year_review_systems": {"en": "Systems used: %d", "de": "Genutzte Systeme: %d"},
    "year_review_discovered": {"en": "Discovered this year: %d",
                               "de": "Dieses Jahr entdeckt: %d"},
    "year_review_summary": {"en": "Your %s: %d games, %d of them brand new discoveries.",
                            "de": "Dein %s: %d Spiele, davon %d ganz neu entdeckt."},
    "diary_title": {"en": "GAME DIARY", "de": "SPIELTAGEBUCH"},
    "diary_summary": {"en": "%d sessions in the last %d days",
                      "de": "%d Sitzungen in den letzten %d Tagen"},
    "diary_empty": {"en": "Nothing recorded yet - keep playing!",
                    "de": "Noch nichts aufgezeichnet - einfach weiterspielen!"},
    "diary_today": {"en": "Today", "de": "Heute"},
    "diary_yesterday": {"en": "Yesterday", "de": "Gestern"},
    "sys_diary_action": {"en": "Game diary", "de": "Spieltagebuch"},
    "sys_help_action": {"en": "Help / overview", "de": "Hilfe / Übersicht"},
    # Build 345: die Vorfuehrung (fe/vorfuehrung.py).
    "sys_vorfuehrung": {"en": "Presentation", "de": "Vorführung"},
    "boot_default_title": {"en": "MISTER FRONTEND", "de": "MISTER FRONTEND"},
    "help_title": {"en": "HELP / OVERVIEW", "de": "HILFE / UEBERSICHT"},
    "help_section_nav": {"en": "Navigation", "de": "Navigation"},
    "help_nav_move_key": {"en": "Arrow keys", "de": "Pfeiltasten"},
    "help_nav_move_desc": {"en": "Move around", "de": "Bewegen"},
    "help_nav_ok_key": {"en": "OK / A", "de": "OK / A"},
    "help_nav_ok_desc": {"en": "Select, enter category/folder",
                         "de": "Auswählen, Kategorie/Ordner betreten"},
    "help_nav_back_key": {"en": "Back / B", "de": "Zurück / B"},
    "help_nav_back_desc": {"en": "One level back, at the top: exit dialog",
                           "de": "Eine Ebene zurück, ganz oben: Beenden-Dialog"},
    "help_nav_letter_key": {"en": "Letter key (keyboard)",
                            "de": "Buchstabentaste (Tastatur)"},
    "help_nav_letter_desc": {"en": "Jump to next entry with that letter",
                             "de": "Springt zum nächsten Eintrag mit diesem Buchstaben"},
    "help_nav_search_key": {"en": "/ or F2 (keyboard), Select+A (pad)",
                            "de": "/ oder F2 (Tastatur), Select+A (Pad)"},
    "help_nav_search_desc":
        {"en": "Search the game list, jumps to the first match. Up/down step through "
               "the matches, the bar counts them (3/17). Started from the pad "
               "an on-screen letter grid opens (A picks, B goes back, the OK field "
               "finishes)",
         "de": "Spieleliste durchsuchen, springt zum ersten Treffer. Hoch/runter "
               "blättert durch die Treffer, der Balken zählt sie mit (3/17). Vom Pad "
               "aus erscheint ein Buchstabenraster auf dem Bildschirm (A wählt, "
               "B zurück, das Feld OK beendet)"},
    # Build 114: F3/F4 waren die letzten unbelegten Funktionstasten.
    "help_nav_ends_key": {"en": "F3 / F4 (keyboard), Select+L / Select+R (pad)",
                          "de": "F3 / F4 (Tastatur), Select+L / Select+R (Pad)"},
    "help_nav_ends_desc": {"en": "Jump to the start / the end of the list",
                           "de": "An den Anfang / ans Ende der Liste springen"},
    "help_nav_select_key": {"en": "Select (pad)", "de": "Select (Pad)"},
    "help_nav_select_desc": {"en": "Shows the combos; held down it is the modifier "
                                   "for Select+A, Select+X and Select+L/R "
                                   "(B goes back)",
                             "de": "Zeigt die Kombinationen an; GEHALTEN ist Select "
                                   "der Umschalter für Select+A, Select+X und "
                                   "Select+L/R (zurück geht B)"},
    "help_section_list": {"en": "In the game list", "de": "In der Spieleliste"},
    "help_list_showcase_key": {"en": "F6 (keyboard), Select+X (pad)",
                               "de": "F6 (Tastatur), Select+X (Pad)"},
    "help_list_showcase_desc": {"en": "RA achievements of the selected game, also in the menu on X",
                                "de": "RA-Erfolge zum markierten Spiel, auch im Menü auf X"},
    "help_list_completed_key": {"en": "F7 (keyboard only)",
                                "de": "F7 (nur Tastatur)"},
    "help_list_completed_desc": {"en": "Toggle completed status",
                                 "de": "Durchgespielt-Status umschalten"},
    # GEAENDERT (Build 294): R2 ist nicht mehr der Zwilling von L2.
    # Beide hiessen "favorite"; R2 wechselt jetzt die Bildart. Dieser
    # Text stand hier als "F8 / L2 oder R2" - eine Hilfe, die eine
    # Taste nennt, die etwas anderes tut, ist schlimmer als keine.
    "help_list_favorite_key": {"en": "F8 / L2", "de": "F8 / L2"},
    # Build 489: Schalter "Y-Taste in Listen"
    "help_list_favorite_key_y": {"en": "F8 / Y", "de": "F8 / Y"},
    "help_list_favorite_desc": {"en": "Toggle favorite", "de": "Favorit umschalten"},
    # NEU (Build 294): die drei Bildarten. Steht direkt neben dem
    # Favoriten, weil es dieselbe Schultertaste nebenan ist - wer das
    # eine sucht, findet so das andere mit.
    "help_list_bildart_key": {"en": "R2 (pad)", "de": "R2 (Pad)"},
    "help_list_bildart_desc": {
        "en": "Switch picture: cover, screenshot, title screen "
              "(only what exists)",
        "de": "Bild wechseln: Cover, Bildschirmfoto, Titelbild "
              "(nur was vorhanden ist)"},
    # NEU (Build 122): die Ansichts-Umschaltung gehoert genau hierhin -
    # "In der Spieleliste" ist die einzige Stelle, an der sie wirkt.
    "help_list_ansicht_key": {"en": "F10 / Select+Y (pad)",
                              "de": "F10 / Select+Y (Pad)"},
    "help_list_ansicht_desc": {
        "en": "Switch view: list, grid, gallery, coverflow (main page: six views)",
        "de": "Ansicht wechseln: Liste, Raster, Galerie, Coverflow (Hauptseite: sechs Ansichten)"},
    "help_list_random_key": {"en": "F11 (keyboard only)",
                             "de": "F11 (nur Tastatur)"},
    "help_list_random_desc": {"en": "Start a random game across all systems",
                              "de": "Zufälliges Spiel über alle Systeme starten"},
    "help_section_menu": {"en": "Special entries in the main menu",
                          "de": "Besondere Einträge im Hauptmenü"},
    "help_menu_continue_key": {"en": "Continue playing", "de": "Weiterspielen"},
    "help_menu_continue_desc": {"en": "Your last unfinished game",
                                "de": "Dein zuletzt offenes Spiel"},
    "help_menu_collections_key": {"en": "Collections", "de": "Sammlungen"},
    "help_menu_collections_desc": {"en": "Automatic groupings",
                                   "de": "Automatische Gruppierungen"},
    "help_menu_hunter_key": {"en": "RA Achievement Hunter", "de": "RA-Erfolgsjäger"},
    "help_menu_hunter_desc": {"en": "Open achievements in your library",
                              "de": "Offene Erfolge in deiner Bibliothek"},
    "help_section_system": {"en": "System menu", "de": "System-Menü"},
    "help_system_stats_key": {"en": "Statistics & achievements",
                              "de": "Statistiken & Erfolge"},
    "help_system_stats_desc": {"en": "Top-10 lists, trophy room, year in review, diary",
                               "de": "Top-10-Listen, Trophäenraum, Jahresrückblick, Spieltagebuch"},
    "help_system_secrets_key": {"en": "Secrets", "de": "Geheimnisse"},
    "help_system_secrets_desc": {"en": "Hidden things to discover for yourself",
                                 "de": "Verstecktes, das du selbst entdecken kannst"},
    "help_system_credits_key": {"en": "Credits", "de": "Mitwirkende"},
    "help_system_credits_desc": {"en": "Who made this", "de": "Wer das gebaut hat"},
    # NEU (Build 88): die beiden Nachlade-Punkte gab es bis dahin nur im
    # Ersteinrichtungs-Assistenten - entsprechend wusste auch niemand,
    # dass man sie spaeter noch braucht.
    "help_system_downloads_key": {"en": "Find a setting",
                                  "de": "Einstellung suchen"},
    "help_system_downloads_desc":
        {"en": "First folder in the system menu: type a few letters, "
               "for example to download covers or rescan the game list",
         "de": "Oberster Ordner im Systemmenü: ein paar Buchstaben tippen, "
               "zum Beispiel für Cover nachladen oder neu einlesen"},
    "help_section_playing": {"en": "While playing", "de": "Während des Spielens"},
    # KORRIGIERT (Build 88, Nutzer-Rueckmeldung: "die Hilfe muss eh
    # ueberarbeitet werden, da stehen Sachen drin die sind nicht mehr
    # aktuell"). Hier stand "Esc oder F10 (ca. 0,6s halten)" - F10 ist
    # seit Build 77 ERSATZLOS ENTFALLEN (es lief ueber die evdev-Ebene,
    # die MiSTer waehrend eines Cores sperrt, und die HID-Pruefung dafuer
    # verglich versehentlich F11). F1 hat die Aufgabe uebernommen und
    # stand bisher gar nicht in der Hilfe.
    "help_playing_exit_key": {"en": "F1 (keyboard)", "de": "F1 (Tastatur)"},
    "help_playing_exit_desc": {"en": "Back to the menu immediately",
                               "de": "Sofort zurück ins Menü"},
    "help_playing_exit_esc_key": {"en": "Esc (keyboard, hold ~0.6s)",
                                  "de": "Esc (Tastatur, ca. 0,6s halten)"},
    "help_playing_exit_esc_desc":
        {"en": "Also back to the menu - Esc keeps the hold time because many "
               "games use Esc themselves for their own pause menu",
         "de": "Ebenfalls zurück ins Menü - Esc behält die Haltezeit, weil viele "
               "Spiele Esc selbst für ihr eigenes Pausenmenü benutzen"},
    # EHRLICH GEMACHT (Build 88): hier stand "Start + Select (Pad, ca.
    # 0,8s halten) - Sofort zurueck ins Menue", als waere das ein
    # gleichwertiger Weg. Ist es nicht. MiSTer sperrt waehrend eines
    # laufenden Cores die evdev-Ebene exklusiv; bei einer Tastatur liegt
    # darunter noch der hidraw-Kanal, bei den bisher getesteten
    # Controller-Empfaengern kam dort aber nichts an. Der Code-Zweig
    # bleibt als Absicherung bestehen, falls es auf anderer Hardware
    # doch geht - die Hilfe darf es aber nicht als sichere Zusage
    # verkaufen.
    # Build 338: die Hilfe nannte noch Start+Select - seit Build 326
    # fuehrt am Nintendo-Pad Start+Select+L+R zurueck (rohe HID-Ebene,
    # auch wenn MiSTer den Controller sperrt). Start+Select bleibt fuer
    # andere Pads, solange MiSTer sie nicht sperrt.
    "help_playing_exit_pad_key": {"en": "Start+Select+L+R (pad, hold briefly)",
                                  "de": "Start+Select+L+R (Pad, kurz halten)"},
    "help_playing_exit_pad_desc":
        # Build 396: seit Build 380 mit jedem Pad; Pads im PlayStation-
        # Classic-Modus nehmen die Schultertasten (fe/osd_belegung.py).
        {"en": "L+R+Start+Select works with every pad, even while MiSTer "
               "locks it. Pads in PlayStation Classic mode use L+R+L2+R2 - "
               "set under System > Input & language > Exit on the pad.",
         "de": "L+R+Start+Select geht mit jedem Pad, auch wenn MiSTer es "
               "sperrt. Pads im PlayStation-Classic-Modus nehmen L+R+L2+R2 "
               "- einstellbar unter System → Eingabe & Sprache → Ausstieg am "
               "Pad."},
    # KORRIGIERT (Build 88): stand als "ca. 0,6s halten" drin. Seit
    # Build 75 ist RESET_HOLD = 0.0, der Reset loest also beim ersten
    # erkannten Tastendruck aus - genau so war es damals gewuenscht.
    "help_playing_reset_key": {"en": "F5 (keyboard)",
                               "de": "F5 (Tastatur)"},
    "help_playing_reset_desc": {"en": "Reset the running core, without reloading it "
                                       "(experimental, RA progress is kept)",
                                "de": "Laufenden Core zurücksetzen, ohne ihn neu zu laden "
                                      "(experimentell, RA-Fortschritt bleibt erhalten)"},
    "help_section_general": {"en": "Anywhere", "de": "Überall"},
    "help_general_music_key": {"en": "Y (pad) / F5 (keyboard)",
                               "de": "Y (Pad) / F5 (Tastatur)"},
    "help_general_music_key_y": {"en": "L2 / F5 (main page: Y)",
                                 "de": "L2 / F5 (Hauptseite: Y)"},
    "help_general_music_desc": {"en": "Next music track (menu only)",
                                "de": "Nächster Musiktitel (nur im Menü)"},
    "help_general_osd_key": {"en": "F12 / Mode (pad)", "de": "F12 / Mode-Taste (Pad)"},
    "help_general_osd_desc": {"en": "Open the MiSTer OSD (joystick setup, settings)",
                              "de": "MiSTer-OSD öffnen (Joystick-Definition, Einstellungen)"},
    # ENTFERNT (Nutzer-Rueckmeldung: "unter System/Hilfe steht ganz
    # unten noch F10/X zurueck ins Frontend, das muss raus, das
    # funktioniert ja garnicht"): "help_general_osd_back"-Eintrag aus
    # der Hilfe-Uebersicht (draw_help_screen()) entfernt - die
    # Uebersetzungen selbst bleiben absichtlich NICHT hier stehen
    # (nirgends mehr referenziert), um niemanden ueber eine tote
    # Uebersetzung zu verwirren, falls der Eintrag spaeter versehentlich
    # wieder aufgenommen wuerde.
    "sys_trophy_action": {"en": "My trophy room", "de": "Mein Trophäenraum"},
    "sys_year_review_action": {"en": "Year in review", "de": "Jahresrückblick"},
    "sys_secrets_action": {"en": "Secrets", "de": "Geheimnisse"},
    "sys_credits_action": {"en": "Credits", "de": "Mitwirkende"},
    "sys_crt_test_action": {"en": "CRT test pattern", "de": "Röhren-Testbild"},
    "ra_showcase_title": {"en": "RA ACHIEVEMENTS - %s", "de": "RA-ERFOLGE - %s"},
    "ra_showcase_loading": {"en": "Loading achievements ...",
                            "de": "Erfolge werden geladen ..."},
    "ra_showcase_error": {"en": "Could not load achievements (no network/timeout)",
                          "de": "Erfolge konnten nicht geladen werden (kein Netz/Zeitlimit)"},
    "ra_showcase_empty": {"en": "No achievements found for this game",
                          "de": "Keine Erfolge für dieses Spiel gefunden"},
    "ra_showcase_none": {"en": "No RetroAchievements data for this game",
                         "de": "Keine RetroAchievements-Daten für dieses Spiel"},
    "ra_showcase_netz": {
        "en": "List of achievements not available - is the network up?",
        "de": "Erfolgsliste nicht erreichbar - ist das Netz da?"},
    "ra_showcase_not_setup": {"en": "RetroAchievements not set up (see README)",
                              "de": "RetroAchievements nicht eingerichtet (siehe README)"},
    "sys_milestones_action": {"en": "My achievements", "de": "Meine Erfolge"},
    "sys_ra_setup": {"en": "RetroAchievements: not set up",
                     "de": "RetroAchievements: nicht eingerichtet"},
    "sys_ra_configured": {
        "en": "RetroAchievements: %s",
        "de": "RetroAchievements: %s"},
    # NEU (Nutzerwunsch: RetroAchievements aus dem System-Menue heraus
    # an-/ausschalten koennen, ohne die Zugangsdaten per SSH loeschen zu
    # muessen) - gleiches "AN -> ausschalten"/"AUS -> einschalten"-Muster
    # wie die uebrigen Ein/Aus-Menuepunkte (siehe z.B. sys_fast_scroll_on).
    "sys_ra_toggle_on": {
        "en": "Show achievements: ON",
        "de": "Erfolge anzeigen: AN"},
    "sys_ra_toggle_off": {
        "en": "Show achievements: OFF",
        "de": "Erfolge anzeigen: AUS"},

    # NEU (Build 95, Nutzerwunsch: "Sute hat eine neue Main MiSTer
    # gebaut, die hat nun RA Settings - koennen wir das mit ins Frontend
    # einbauen?" und spaeter: "Das haette ich auch gerne bei uns im
    # Frontend, einstellbar unter System und dann RetroAchievements").
    #
    # Die Beschriftungen sind bewusst NICHT die englischen Kuerzel aus
    # dem OSD ("Multiline Description"), sondern ausgeschrieben: wer im
    # Wohnzimmer sitzt, soll lesen koennen, was der Schalter tut. Die
    # Reihenfolge im Menue entspricht dagegen genau dem OSD, damit sich
    # niemand umgewoehnen muss, der beides benutzt.
    # Kurzform AN/AUS. Die uebrigen Ein/Aus-Menuepunkte im System-Menue
    # tragen jeweils einen ganzen Satz ("AN -> ausschalten (...)"), weil
    # sie einzeln in einer langen Liste stehen und sich selbst erklaeren
    # muessen. Auf dem RA-Bildschirm stehen neun Schalter untereinander
    # in einer Spalte - dort waeren ganze Saetze nur Rauschen.
    # NEU (Build 113): Bildrand/Bildlage, einstellbar im Menue statt
    # als feste Zahl im Quelltext. Der Zusatz nennt ausdruecklich die
    # Roehre - auf HDMI braucht das praktisch niemand.
    "sys_overscan_x": {
        "en": "Side margin: %d %%",
        "de": "Rand seitlich: %d %%"},
    "sys_overscan_y": {
        "en": "Top/bottom margin: %d %%",
        "de": "Rand oben/unten: %d %%"},
    "ra_on": {"en": "ON", "de": "AN"},
    "ra_off": {"en": "OFF", "de": "AUS"},
    "sys_ra_settings": {"en": "Popups & display", "de": "Popups & Anzeige"},
    "sys_ra_settings_missing": {
        "en": "Popups & display: not set up",
        "de": "Popups & Anzeige: nicht eingerichtet"},
    "ra_set_title": {"en": "RETROACHIEVEMENTS - POPUPS",
                     "de": "RETROACHIEVEMENTS - POPUPS"},
    "ra_set_group_popups": {"en": "Popups", "de": "Popups"},
    "ra_set_group_list": {"en": "List", "de": "Liste"},
    # Build 397: nur, wenn das RA-Programm die Schluessel kennt
    "ra_set_group_extra": {"en": "Sound & mode", "de": "Ton & Modus"},
    # --- Build 399: Dragend Town (Discord) ---
    "sys_group_town": {"en": "Dragend Town", "de": "Dragend Town"},
    # Build 477: anmelden ohne Discord (Bot ab 2.4)
    "sys_town_anmelden": {"en": "Sign up for the town",
                          "de": "Bei der Town anmelden"},
    "sys_town_zugang": {"en": "My access (%s)", "de": "Mein Zugang (%s)"},
    "town_mit_pad": {"en": "Write with the pad ...",
                     "de": "Mit dem Pad schreiben ..."},
    "town_an_titel": {"en": "Dragend Town", "de": "Dragend Town"},
    "town_an_pad": {"en": "Enter with the pad", "de": "Mit dem Pad eingeben"},
    "town_an_tastatur": {"en": "Type on a keyboard",
                         "de": "Mit Tastatur eingeben"},
    "town_an_eingabe": {"en": "Type on the keyboard - Enter: next  Esc/B: cancel",
                        "de": "Auf der Tastatur tippen - Enter: weiter  Esc/B: abbrechen"},
    "town_an_schon": {"en": "Signed up as %s", "de": "Angemeldet als %s"},
    "town_an_neu": {"en": "Sign up again", "de": "Neu anmelden"},
    "town_an_ab": {"en": "Sign off and delete my data",
                   "de": "Abmelden und meine Daten löschen"},
    "town_an_ab_frage": {"en": "Really sign off?", "de": "Wirklich abmelden?"},
    "town_an_ab_text": {"en": "Your name, messages, playtime and ratings in the town are deleted. This cannot be undone.",
                        "de": "Dein Name, deine Nachrichten, Spielzeiten und Wertungen in der Town werden gelöscht. Das lässt sich nicht zurückholen."},
    "town_an_ab_ja": {"en": "Yes, delete everything", "de": "Ja, alles löschen"},
    "town_an_ab_fertig": {"en": "Signed off. Your data in the town is deleted.",
                          "de": "Abgemeldet. Deine Daten in der Town sind gelöscht."},
    "town_an_adresse_titel": {"en": "Address of the town",
                              "de": "Adresse der Town"},
    "town_an_erklaerung": {"en": "You get the address from whoever runs the town. You do not need Discord.",
                           "de": "Die Adresse bekommst du vom Betreiber der Town. Discord brauchst du nicht."},
    "town_an_name_titel": {"en": "Your nickname", "de": "Dein Spitzname"},
    "town_an_sicht_titel": {"en": "What may others see?",
                            "de": "Was dürfen andere sehen?"},
    "town_an_sicht_text": {"en": "You can chat either way. Change it later under Advanced.",
                           "de": "Chatten kannst du immer. Ändern geht später unter Erweitert."},
    "town_an_sicht_alles": {"en": "Online, and what I play",
                            "de": "Online und was ich spiele"},
    "town_an_sicht_online": {"en": "Only that I am online",
                             "de": "Nur, dass ich online bin"},
    "town_an_sicht_nichts": {"en": "Nothing", "de": "Nichts"},
    "town_an_sucht": {"en": "Looking for the town ...", "de": "Suche die Town ..."},
    "town_an_laeuft": {"en": "One moment ...", "de": "Einen Moment ..."},
    "town_an_nochmal": {"en": "Try again", "de": "Noch einmal"},
    "town_an_fertig": {"en": "Welcome to the town, %s! It is on the main page now.",
                       "de": "Willkommen in der Town, %s! Sie steht jetzt auf der Hauptseite."},
    "town_an_adresse": {"en": "That is not an address. Example: 192.168.178.30:8091",
                        "de": "Das ist keine Adresse. Beispiel: 192.168.178.30:8091"},
    "town_an_name": {"en": "The nickname needs at least 2 characters.",
                     "de": "Der Spitzname braucht mindestens 2 Zeichen."},
    "town_an_vergeben": {"en": "Someone in the town already has this name. Please choose another one.",
                         "de": "Den Namen hat in der Town schon jemand. Bitte einen anderen wählen."},
    "town_an_zu": {"en": "The town does not take new players right now. Ask whoever runs it.",
                   "de": "Die Town nimmt gerade niemanden neu auf. Frag den Betreiber."},
    "town_an_alt": {"en": "The Town bot there is too old for this (2.4 or newer needed). Ask whoever runs it.",
                    "de": "Der Town-Bot dort ist zu alt dafür (nötig ist 2.4). Frag den Betreiber."},
    "town_an_fremd": {"en": "Something answers there, but it is not a Dragend Town. Is the address right?",
                      "de": "Dort antwortet etwas, aber keine Dragend Town. Stimmt die Adresse?"},
    "town_an_weg": {"en": "Nobody answers there. Is the address right, and does the MiSTer have internet?",
                    "de": "Dort antwortet niemand. Stimmt die Adresse, und hat der MiSTer Internet?"},
    "town_an_oft": {"en": "Too many attempts. Please try again later.",
                    "de": "Zu viele Versuche. Bitte später noch einmal."},
    "town_an_voll": {"en": "The town is full.", "de": "Die Town ist voll."},
    "town_an_speichern": {"en": "Could not be saved on the MiSTer. Is the SD card full?",
                          "de": "Ließ sich auf dem MiSTer nicht speichern. Ist die SD-Karte voll?"},
    "town_an_fehler": {"en": "That did not work. Please try again.",
                       "de": "Das hat nicht geklappt. Bitte noch einmal."},
    "town_gesperrt": {"en": "The owner of the town has blocked this access.",
                      "de": "Der Betreiber der Town hat diesen Zugang gesperrt."},
    "sys_town_einrichten": {
        "en": "Set up: in the browser",
        "de": "Einrichten: im Browser"},
    "sys_town_test": {"en": "Send test message (as %s)",
                      "de": "Testnachricht senden (als %s)"},
    # Build 400: Dragend Town mit dem Town-Bot
    "sys_town_tafel": {
        "en": "Who is on the MiSTer",
        "de": "Wer ist am MiSTer"},
    "sys_town_tafel_an": {
        "en": "Show me on the board: ON",
        "de": "Mich auf der Tafel zeigen: AN"},
    "sys_town_tafel_aus": {
        "en": "Show me on the board: OFF",
        "de": "Mich auf der Tafel zeigen: AUS"},
    "town_tafel_titel": {"en": "Dragend Town - board",
                         "de": "Dragend Town - Tafel"},
    "town_tafel_holt": {"en": "Asking the Town bot ...",
                        "de": "Frage den Town-Bot ..."},
    "town_tafel_leer": {"en": "Nobody on the MiSTer right now.",
                        "de": "Gerade ist niemand am MiSTer."},
    "town_tafel_spielt": {"en": "%s - %s (%s), for %d min",
                          "de": "%s - %s (%s), seit %d Min"},
    "town_tafel_da": {"en": "%s - on the MiSTer",
                      "de": "%s - am MiSTer"},
    "town_tafel_menue": {"en": "%s - in the menu",
                         "de": "%s - im Menü"},
    "town_tafel_woche": {"en": "Play time this week",
                         "de": "Spielzeit diese Woche"},
    "town_tafel_erfolge": {"en": "RA achievements this week",
                           "de": "RA-Erfolge diese Woche"},
    "town_tafel_punkte": {"en": "%d. %s - %d points",
                          "de": "%d. %s - %d Punkte"},
    "town_tafel_fehler": {"en": "The Town bot is not answering (%s) - is it running?",
                          "de": "Der Town-Bot antwortet nicht (%s) - läuft er?"},
    "town_tafel_hinweis": {"en": "Refreshes every 30 s - any button: back",
                           "de": "Alle 30 s neu - beliebige Taste: zurück"},
    "town_bot_fehlt": {"en": "The board needs the Town bot: sign up under System -> Dragend Town, or type /anmelden in Discord and enter server and key in the browser (Town tab).",
                       "de": "Die Tafel braucht den Town-Bot: unter System -> Dragend Town anmelden oder in Discord /anmelden, dann Server und Schlüssel im Browser eintragen (Reiter Town)."},
    "town_online": {"en": "%d online", "de": "%d online"},
    # Build 409: Tafel und Town-Fenster als Anzeigetafel/Chat (ab 640 Breite)
    "town_tafel_jetzt": {"en": "On the MiSTer now", "de": "Jetzt am MiSTer"},
    "town_tafel_kopf": {"en": "Week %d  * %d online", "de": "KW %d  * %d online"},
    "town_tafel_min": {"en": "%d min", "de": "%d Min"},
    "town_tafel_im_menue": {"en": "in the menu", "de": "im Menü"},
    "town_tafel_am_mister": {"en": "on the MiSTer", "de": "am MiSTer"},
    "town_tafel_weitere": {"en": "+%d more", "de": "+%d weitere"},
    "town_tafel_woche_leer": {"en": "No play time this week yet.",
                              "de": "Diese Woche noch keine Spielzeit."},
    "town_tafel_erfolge_leer": {"en": "No achievements this week yet.",
                                "de": "Diese Woche noch keine Erfolge."},
    "town_tafel_pkt": {"en": "%d pts (%d achievements)",
                       "de": "%d Pkt (%d Erfolge)"},
    "town_tafel_pkt_1": {"en": "%d pts (1 achievement)", "de": "%d Pkt (1 Erfolg)"},
    "town_tafel_pkt_0": {"en": "%d pts", "de": "%d Pkt"},
    # ohne Umlaut: im Stempel steht er in Grossbuchstaben, und das grosse
    # Oe der Schrift ist kaum lesbar
    "town_tafel_koenig": {"en": "Player of the week", "de": "Wochensieger"},
    "town_fenster_heute": {"en": "Today", "de": "Heute"},
    "town_fenster_tippen": {"en": "> Start typing or press A ...",
                            "de": "> Lostippen oder A drücken ..."},
    "town_f_spielt": {"en": "%s is playing %s", "de": "%s spielt %s"},
    "town_f_erfolg": {"en": "%s: %s", "de": "%s: %s"},
    "town_f_netplay": {"en": "%s looks for a partner: %s",
                       "de": "%s sucht Mitspieler: %s"},
    # Build 405: Town-Fenster und Freundesnachrichten
    "town_post_neu_zeile": {"en": "Post: %d", "de": "Post: %d"},
    "sys_town_fenster": {
        "en": "History & messages",
        "de": "Verlauf & Nachrichten"},
    "sys_town_post_kurz": {"en": "Post", "de": "Post"},
    "sys_town_post_an": {
        "en": "Receive messages: ON",
        "de": "Nachrichten empfangen: AN"},
    "sys_town_post_aus": {
        "en": "Receive messages: OFF",
        "de": "Nachrichten empfangen: AUS"},
    "sys_town_dm_an": {
        "en": "Also as Discord message: ON",
        "de": "Auch als Discord-Nachricht: AN"},
    "sys_town_dm_aus": {
        "en": "Also as Discord message: OFF",
        "de": "Auch als Discord-Nachricht: AUS"},
    # Build 411: gemeinsame Wertungen ueber Dragend Town
    "sys_town_wertungen_an": {
        "en": "Share my ratings: ON",
        "de": "Wertungen teilen: AN"},
    "sys_town_wertungen_aus": {
        "en": "Share my ratings: OFF",
        "de": "Wertungen teilen: AUS"},
    "sys_town_vergleich": {
        "en": "Compare tastes",
        "de": "Geschmack vergleichen"},
    # Build 413: Town-Ticker und Retro-Quiz des Tages
    "sys_town_ticker_an": {
        "en": "Ticker on the main page: ON",
        "de": "Ticker auf der Hauptseite: AN"},
    "sys_town_ticker_aus": {
        "en": "Ticker on the main page: OFF",
        "de": "Ticker auf der Hauptseite: AUS"},
    "sys_town_quiz": {"en": "Retro quiz of the day", "de": "Retro-Quiz des Tages"},
    "town_ticker_marke": {"en": "TOWN", "de": "TOWN"},
    "town_f_quiz": {"en": "%s: %s", "de": "%s: %s"},
    "town_v_quiz": {"en": "%s  %s: %s", "de": "%s  %s: %s"},
    "town_quiz_text": {"en": "%d points in the retro quiz (%d/%d)",
                       "de": "%d Punkte im Retro-Quiz (%d/%d)"},
    "town_quiz": {"en": "🧠 **%s** in the retro quiz: %d points (%d of %d right)",
                  "de": "🧠 **%s** im Retro-Quiz: %d Punkte (%d von %d richtig)"},
    "quiz_titel": {"en": "Retro quiz of the day", "de": "Retro-Quiz des Tages"},
    "quiz_kopf_rechts": {"en": "Question %d/%d   %d points",
                         "de": "Frage %d/%d   %d Punkte"},
    "quiz_baut": {"en": "Picking today's questions ...",
                  "de": "Die Fragen von heute werden ausgesucht ..."},
    "quiz_zu_wenig": {"en": "Not enough game data for a quiz. The questions come from developer, year and genre of your games - with game info downloaded (System menu: Download game info) there are plenty.",
                      "de": "Zu wenige Spieldaten für ein Quiz. Die Fragen kommen aus Entwickler, Jahr und Gattung deiner Spiele - mit nachgeladenen Spieldaten (Systemmenü: Spieldaten nachladen) gibt es genug."},
    "quiz_f_entwickler": {"en": "Who developed %s?", "de": "Wer hat %s entwickelt?"},
    "quiz_f_jahr": {"en": "In which year was %s released?",
                    "de": "In welchem Jahr erschien %s?"},
    "quiz_f_gattung": {"en": "What kind of game is %s?",
                       "de": "Was für ein Spiel ist %s?"},
    "quiz_f_spiel": {"en": "Which game came out in %d from %s?",
                     "de": "Welches Spiel erschien %d von %s?"},
    "quiz_richtig": {"en": "Right! +%d", "de": "Richtig! +%d"},
    "quiz_falsch": {"en": "Wrong - it was: %s", "de": "Falsch - richtig war: %s"},
    "quiz_hinweis": {"en": "D-pad: choose   A: answer   B: stop",
                     "de": "Steuerkreuz: wählen   A: antworten   B: aufhören"},
    "quiz_hinweis_crt": {"en": "Up/Down  A: answer  B: stop",
                         "de": "Hoch/Runter  A: antworten  B: Ende"},
    "quiz_tempo": {"en": "Speed bonus", "de": "Tempo-Bonus"},
    "quiz_aufhoeren": {"en": "Stop the quiz?", "de": "Quiz beenden?"},
    "quiz_weiter": {"en": "No, keep playing", "de": "Nein, weiterspielen"},
    "quiz_beenden": {"en": "Yes, stop (the points so far count)",
                     "de": "Ja, beenden (die Punkte bis hier zählen)"},
    "quiz_ergebnis": {"en": "%d points - %d of %d right",
                      "de": "%d Punkte - %d von %d richtig"},
    "quiz_gemeldet": {"en": "Sent to Dragend Town.",
                      "de": "An Dragend Town gemeldet."},
    "quiz_uebung": {"en": "Practice round - only the first try of the day counts (%d points).",
                    "de": "Übungsrunde - es zählt nur der erste Versuch des Tages (%d Punkte)."},
    "quiz_morgen": {"en": "New questions tomorrow.",
                    "de": "Morgen gibt es neue Fragen."},
    "quiz_town_kopf": {"en": "Today in the town:", "de": "Heute in der Town:"},
    "quiz_town_zeile": {"en": "%d. %s - %d (%d/%d)", "de": "%d. %s - %d (%d/%d)"},
    "quiz_town_leer": {"en": "Nobody else has played yet today.",
                       "de": "Heute hat sonst noch niemand gespielt."},
    "quiz_town_fehler": {"en": "The town list could not be loaded.",
                         "de": "Die Town-Liste ließ sich nicht holen."},
    "ctx_town_meinungen": {"en": "Town opinions", "de": "Town-Meinungen"},
    "info_town_wertung": {"en": "Town rating", "de": "Town-Wertung"},
    "info_town_wertung_wert": {"en": "%d%% (%d ratings)",
                               "de": "%d%% (%d Wertungen)"},
    "info_town_andere": {"en": "Town", "de": "Town"},
    "tw_ich": {"en": "Me", "de": "Ich"},
    "tw_ordner": {"en": "Dragend Town", "de": "Dragend Town"},
    "tw_ordner_hits": {"en": "Town hits", "de": "Town-Hits"},
    "tw_ordner_streit": {"en": "Disputed", "de": "Streitfälle"},
    "tw_ordner_nur_du": {"en": "Only you love it", "de": "Nur du liebst es"},
    "tw_ordner_empfohlen": {"en": "Recommended by the town",
                            "de": "Von der Town empfohlen"},
    "tw_town_wertung": {"en": "Town rating", "de": "Town-Wertung"},
    "tw_town_wertung_zeile": {"en": "Town rating: %d%% (%d ratings)",
                              "de": "Town-Wertung: %d%% (%d Wertungen)"},
    "tw_aus_wertungen": {"en": "from %d ratings", "de": "aus %d Wertungen"},
    "tw_noch_zu_wenige": {"en": "A town rating needs %d ratings.",
                          "de": "Eine Town-Wertung gibt es ab %d Wertungen."},
    "tw_stempel_town_hit": {"en": "TOWN HIT", "de": "TOWN HIT"},
    "tw_stempel_town_gurke": {"en": "TOWN DUD", "de": "TOWN GURKE"},
    "tw_tester": {"en": "The testers", "de": "Die Tester"},
    "tw_weitere": {"en": "+%d more", "de": "+%d weitere"},
    "tw_hinweis": {"en": "Any button: back", "de": "Beliebige Taste: zurück"},
    "tw_meinungen_titel": {"en": "Town opinions", "de": "Town-Meinungen"},
    "tw_vergleich_titel": {"en": "Compare tastes", "de": "Geschmack vergleichen"},
    "tw_keine_daten": {"en": "No town ratings yet. They come from the Town bot "
                             "about a minute after switching on sharing.",
                       "de": "Noch keine Town-Wertungen. Sie kommen etwa eine "
                             "Minute nach dem Einschalten vom Town-Bot."},
    "tw_keine_anderen": {"en": "Nobody else shares ratings yet.",
                         "de": "Noch teilt niemand sonst seine Wertungen."},
    "tw_spieler_zeile": {"en": "%s (%d ratings)", "de": "%s (%d Wertungen)"},
    "tw_du_und": {"en": "You and %s", "de": "Du und %s"},
    "tw_gemeinsam": {"en": "%d games rated by both",
                     "de": "%d gemeinsam bewertete Spiele"},
    "tw_geschmack": {"en": "Taste: %d%% the same", "de": "Geschmack: %d%% gleich"},
    "tw_einig": {"en": "Agree (10 or less apart): %d",
                 "de": "Einig (höchstens 10 auseinander): %d"},
    "tw_nichts_gemeinsam": {"en": "You and %s have not rated the same game yet.",
                            "de": "Du und %s habt noch kein Spiel gemeinsam bewertet."},
    "tw_streit": {"en": "Biggest disagreements:", "de": "Größter Streit:"},
    "tw_streit_zeile": {"en": "%s (%s): you %d%%, %s %d%%",
                        "de": "%s (%s): du %d%%, %s %d%%"},
    "tw_empfehlung": {"en": "%s likes it, you have not rated it yet:",
                      "de": "%s mag, kennst du noch nicht:"},
    "tw_empfehlung_zeile": {"en": "%s (%s): %d%%", "de": "%s (%s): %d%%"},
    "tw_empfehlung_keine": {"en": "Nothing in your collection yet.",
                            "de": "Nichts davon in deiner Sammlung."},
    "town_f_wertung": {"en": "%s rated %s", "de": "%s bewertet %s"},
    "town_f_wertung_pz": {"en": "%s: %d%% for %s", "de": "%s: %d%% für %s"},
    "town_v_wertung": {"en": "%s  %s rated %s", "de": "%s  %s bewertet %s"},
    "town_tafel_spiel_woche": {"en": "Game of the week", "de": "Spiel der Woche"},
    "town_tafel_sdw_zeile": {"en": "%s (%s): %d%% (%d ratings)",
                             "de": "%s (%s): %d%% (%d Wertungen)"},
    "town_tafel_sdw_unter": {"en": "%s - %d ratings", "de": "%s - %d Wertungen"},
    "ctx_town_fenster": {"en": "Dragend Town (history & messages)",
                         "de": "Dragend Town (Verlauf & Nachrichten)"},
    "town_fenster_titel": {"en": "Dragend Town", "de": "Dragend Town"},
    "town_fenster_hinweis": {"en": "A: write  Left/Right: view  Up/Down: scroll  Y: Post  B: back",
                             "de": "A: schreiben  Links/Rechts: Ansicht  Hoch/Runter: blättern  Y: Post  B: zurück"},
    # Build 472: die Ansichten des Town-Fensters
    "town_reiter_chat": {"en": "Chat", "de": "Chat"},
    "town_reiter_geschehen": {"en": "What's going on", "de": "Was passiert"},
    "town_reiter_spielt": {"en": "Playing", "de": "Spielt"},
    "town_reiter_erfolge": {"en": "Achievements", "de": "Erfolge"},
    "town_f_erfolge": {"en": "%s: %d achievements (+%d) - %s",
                       "de": "%s: %d Erfolge (+%d) - %s"},
    "town_reiter_hinweis": {"en": "Left/Right: view  A: write  Y: Post  B: back",
                            "de": "Links/Rechts: Ansicht  A: schreiben  Y: Post  B: zurück"},
    "town_chat_leer": {"en": "Nobody has written anything yet.",
                       "de": "Noch hat niemand geschrieben."},
    "town_fenster_leer": {"en": "Nothing here yet.", "de": "Noch nichts los."},
    "town_fenster_holt": {"en": "Asking the Town bot ...",
                          "de": "Frage den Town-Bot ..."},
    "town_v_spielt": {"en": "%s  %s is playing %s", "de": "%s  %s spielt %s"},
    "town_v_erfolg": {"en": "%s  %s: %s", "de": "%s  %s: %s"},
    "town_v_netplay": {"en": "%s  %s looks for a netplay partner: %s",
                       "de": "%s  %s sucht Mitspieler: %s"},
    "town_v_nachricht": {"en": "%s  %s: %s", "de": "%s  %s: %s"},
    "town_v_discord": {"en": "%s  %s (Discord): %s", "de": "%s  %s (Discord): %s"},
    "town_schreiben_titel": {"en": "Write to the Town channel",
                             "de": "In den Town-Kanal schreiben"},
    "town_mit_tastatur": {"en": "Type with keyboard ...",
                          "de": "Mit Tastatur schreiben ..."},
    "town_schnell_1": {"en": "I'm in!", "de": "Bin dabei!"},
    "town_schnell_2": {"en": "Netplay, anyone?", "de": "Jemand Lust auf Netplay?"},
    "town_schnell_3": {"en": "Back in a minute", "de": "Gleich zurück"},
    "town_schnell_4": {"en": "Good game!", "de": "Gute Runde!"},
    "town_schnell_5": {"en": "Who's playing along?", "de": "Wer spielt mit?"},
    "town_schnell_6": {"en": "Good night!", "de": "Gute Nacht!"},
    "town_eingabe_hinweis": {"en": "Type on the keyboard - Enter: send  Esc/B: cancel",
                             "de": "Auf der Tastatur tippen - Enter: senden  Esc/B: abbrechen"},
    "town_gesendet_kanal": {"en": "Sent.", "de": "Gesendet."},
    "town_zu_schnell": {"en": "Not so fast - try again in a few seconds.",
                        "de": "Nicht so schnell - in ein paar Sekunden noch einmal."},
    "town_post_titel": {"en": "Post", "de": "Post"},
    "town_post_aus": {"en": "Friend messages are off. Switch them on under System -> Dragend Town -> Advanced -> Receive messages - then others can write to you, and you to them.",
                      "de": "Freundesnachrichten sind aus. Einschalten unter System -> Dragend Town -> Erweitert -> Nachrichten empfangen - dann können dir andere schreiben und du ihnen."},
    "town_post_schreiben": {"en": "+ Write a new message ...",
                            "de": "+ Neue Nachricht schreiben ..."},
    "town_post_blockierte": {"en": "Blocked players ...", "de": "Blockierte Spieler ..."},
    "town_post_alle_loeschen": {"en": "Delete all messages", "de": "Alle Nachrichten löschen"},
    "town_post_eintrag": {"en": "%s%s, %s: %s", "de": "%s%s, %s: %s"},
    "town_post_von": {"en": "From %s, %s", "de": "Von %s, %s"},
    "town_post_antworten": {"en": "Reply", "de": "Antworten"},
    "town_post_loeschen": {"en": "Delete", "de": "Löschen"},
    "town_post_blockieren": {"en": "Block %s", "de": "%s blockieren"},
    "town_post_zurueck": {"en": "Back", "de": "Zurück"},
    "town_post_an_wen": {"en": "Write to whom?", "de": "An wen?"},
    "town_post_niemand": {"en": "Nobody to write to yet - the others have to switch on friend messages too.",
                          "de": "Noch niemand zum Schreiben da - die anderen müssen Freundesnachrichten auch einschalten."},
    "town_post_an_titel": {"en": "Message to %s", "de": "Nachricht an %s"},
    "town_post_gesendet": {"en": "Message sent.", "de": "Nachricht gesendet."},
    "town_post_geloescht": {"en": "Deleted.", "de": "Gelöscht."},
    "town_post_blockiert": {"en": "%s is blocked - you get no more messages from them.",
                            "de": "%s ist blockiert - von ihm kommen keine Nachrichten mehr."},
    "town_post_frei": {"en": "%s is unblocked.", "de": "%s ist wieder freigegeben."},
    "town_post_keine_blockierten": {"en": "You have not blocked anyone.",
                                    "de": "Du hast niemanden blockiert."},
    "town_post_freigeben_titel": {"en": "Unblock whom?", "de": "Wen freigeben?"},
    "town_post_hinweis": {"en": "Messages run through the Town bot - whoever runs it could read them. Read messages are deleted after 14 days.",
                          "de": "Nachrichten laufen über den Town-Bot - wer ihn betreibt, könnte sie lesen. Gelesene werden nach 14 Tagen gelöscht."},
    "town_nicht_geklappt": {"en": "Did not work (%s).", "de": "Hat nicht geklappt (%s)."},
    "town_abgleich_fehler": {"en": "The Town bot is not answering - switch not changed.",
                             "de": "Der Town-Bot antwortet nicht - Schalter nicht geändert."},
    "town_bot_ok": {"en": "Connected to the Town bot as %s - a test message is in the Discord channel.",
                    "de": "Mit dem Town-Bot verbunden als %s - die Testnachricht steht im Discord-Kanal."},
    # Build 404: WARUM es nicht geht, statt nur einer Zahl
    "town_bot_weg": {"en": "Town bot not reachable. Is the bot window open? Is the Town server right? Windows firewall: allow port 8091 on the private network.",
                     "de": "Town-Bot nicht erreichbar. Läuft das Bot-Fenster? Stimmt der Town-Server? Windows-Firewall: Port 8091 im privaten Netz erlauben."},
    # Build 407: ueber eine https-Adresse (Tailscale Funnel, Server) laeuft
    # der Bot beim Betreiber - die Firewall-Frage gilt dann nicht dem, der
    # am MiSTer sitzt.
    "town_bot_weg_https": {"en": "Town bot not reachable. Is the Town server right? Is the bot running right now (ask whoever runs it)? Does the MiSTer have internet?",
                           "de": "Town-Bot nicht erreichbar. Stimmt der Town-Server? Läuft der Bot gerade (frag den Betreiber)? Hat der MiSTer Internet?"},
    "town_bot_schluessel": {"en": "The Town bot does not know this key - sign up again under System -> Dragend Town, or type /anmelden in Discord and enter the new key.",
                            "de": "Der Town-Bot kennt den Schlüssel nicht - unter System -> Dragend Town neu anmelden oder in Discord /anmelden und den neuen Schlüssel eintragen."},
    "town_bot_gesperrt": {"en": "Too many failed attempts - wait a minute.",
                          "de": "Zu viele Fehlversuche - eine Minute warten."},
    "sys_town_spielt_an": {
        "en": "Post \"now playing\": ON",
        "de": "\"Spielt gerade\" melden: AN"},
    "sys_town_spielt_aus": {
        "en": "Post \"now playing\": OFF",
        "de": "\"Spielt gerade\" melden: AUS"},
    "sys_town_erfolge_an": {
        "en": "Post RA achievements: ON",
        "de": "RA-Erfolge melden: AN"},
    "sys_town_erfolge_aus": {
        "en": "Post RA achievements: OFF",
        "de": "RA-Erfolge melden: AUS"},
    "sys_town_netplay_an": {
        "en": "Netplay search in context menu: ON",
        "de": "Netplay-Suche im Kontextmenü: AN"},
    "sys_town_netplay_aus": {
        "en": "Netplay search in context menu: OFF",
        "de": "Netplay-Suche im Kontextmenü: AUS"},
    "town_spielt": {"en": "🎮 **%s** is playing %s (%s)",
                    "de": "🎮 **%s** spielt %s (%s)"},
    "town_erfolg": {"en": "🏆 **%s**: %s (+%d) - %s",
                    "de": "🏆 **%s**: %s (+%d) - %s"},
    "town_netplay": {"en": "🤝 **%s** is looking for a netplay partner: %s (%s)",
                     "de": "🤝 **%s** sucht Mitspieler fürs Netplay: %s (%s)"},
    "town_test_text": {"en": "👋 Test from Dragend - **%s** is connected to the town.",
                       "de": "👋 Test aus Dragend - **%s** ist mit der Town verbunden."},
    "ctx_town_netplay": {"en": "Look for netplay partner (Discord)",
                         "de": "Mitspieler suchen (Discord)"},
    "town_gesendet": {"en": "Posted to Dragend Town.",
                      "de": "An Dragend Town geschickt."},
    "town_nicht_gesendet": {"en": "Not sent - is Dragend Town set up?",
                            "de": "Nicht geschickt - ist Dragend Town eingerichtet?"},
    "town_nicht_eingerichtet": {
        "en": "Dragend Town is not set up yet. Easiest: Sign up for the town, one line above. Or open the management page in the browser (http://<MiSTer>:8090), tab Town, and enter the webhook address from your Discord admin - or server and key from /anmelden (Town bot).",
        "de": "Dragend Town ist noch nicht eingerichtet. Am einfachsten: Bei der Town anmelden, eine Zeile darüber. Oder im Browser die Verwaltung öffnen (http://<MiSTer>:8090), Reiter Town, und die Webhook-Adresse vom Discord-Admin eintragen - oder Server und Schlüssel aus /anmelden (Town-Bot)."},
    "town_sende": {"en": "Sending test message ...",
                   "de": "Sende Testnachricht ..."},
    "town_test_ok": {"en": "Test message sent - have a look in Discord.",
                     "de": "Testnachricht geschickt - schau in Discord nach."},
    "town_test_fehler": {"en": "Test message failed (%s) - check the webhook address and the network.",
                         "de": "Testnachricht ging nicht (%s) - Webhook-Adresse und Netz prüfen."},
    "ra_set_sound": {"en": "Achievement sound", "de": "Ton bei einem Erfolg"},
    "ra_set_sound_standard": {"en": "built-in", "de": "eingebaut"},
    "ra_set_hardcore": {"en": "Hardcore mode", "de": "Hardcore-Modus"},
    # Build 398: erst sichtbar, wenn das RA-Programm sie kennt
    "ra_set_unlock_popup": {"en": "Popup on achievement",
                            "de": "Popup bei einem Erfolg"},
    "ra_set_game_info": {"en": "Info box at game start",
                         "de": "Infofenster beim Spielstart"},
    "ra_set_group_pos": {"en": "Position", "de": "Position"},
    "ra_set_challenge_start": {"en": "Challenge start popup",
                               "de": "Popup bei Herausforderungs-Start"},
    "ra_set_challenge_end": {"en": "Challenge end popup",
                             "de": "Popup bei Herausforderungs-Ende"},
    "ra_set_progress": {"en": "Progress popups",
                        "de": "Fortschritts-Popups"},
    "ra_set_progress_name": {"en": "Show name in progress popup",
                             "de": "Name im Fortschritts-Popup"},
    "ra_set_lb_updates": {"en": "Leaderboard updates",
                          "de": "Bestenlisten-Aktualisierungen"},
    "ra_set_lb_submission": {"en": "Leaderboard submission",
                             "de": "Bestenlisten-Eintrag"},
    "ra_set_multiline": {"en": "Multi-line description",
                         "de": "Beschreibung mehrzeilig"},
    "ra_set_list_ticker": {"en": "Scrolling description in list",
                           "de": "Laufschrift in der Erfolgsliste"},
    "ra_set_list_hotkey": {"en": "Open list with Menu+Y",
                           "de": "Erfolgsliste mit Menü+Y öffnen"},
    "ra_set_position": {"en": "Popup position: %s",
                        "de": "Popup-Position: %s"},
    "ra_set_pos_left": {"en": "left", "de": "links"},
    "ra_set_pos_center": {"en": "centre", "de": "mittig"},
    "ra_set_pos_right": {"en": "right", "de": "rechts"},
    "ra_set_h": {"en": "Horizontal", "de": "Waagerecht"},
    "ra_set_v": {"en": "Vertical", "de": "Senkrecht"},
    "ra_set_scope_global": {"en": "applies to all cores",
                            "de": "gilt für alle Cores"},
    "ra_set_scope_all": {"en": "all cores", "de": "alle Cores"},
    "ra_set_scope_core": {"en": "applies to the %s core",
                          "de": "gilt für den %s-Core"},
    # Wenn mehrere Systeme denselben Core benutzen (Game Boy und Game
    # Boy Color teilen sich "Gameboy", SNES und SMW Hacks teilen sich
    # "SNES"), gilt die Einstellung zwangslaeufig fuer alle davon. Das
    # ist keine Eigenart unserer Umsetzung, sondern die Art, wie MiSTer
    # die Werte ablegt - also sagen wir es dazu, statt es zu verstecken.
    "ra_set_scope_shared": {"en": "applies to the %s core - also used by: %s",
                            "de": "gilt für den %s-Core – den nutzt auch: %s"},
    # Bewusst SEHR kurz: die Marke haengt rechts hinter dem Wert, und
    # dort ist auf CRT (34 Zeichen Gesamtbreite) fast kein Platz. Der
    # ausgeschriebene Satz stand hier zuerst und liess auf CRT vom Wert
    # selbst nichts mehr uebrig ("+0  (vom globalen~").
    "ra_set_inherited": {"en": "inherited", "de": "geerbt"},
    "ra_set_own": {"en": "own", "de": "eigen"},
    "ra_set_reset": {"en": "Back to the global values",
                     "de": "Zurück auf die globalen Werte"},
    "ra_set_scope_label": {"en": "Applies to", "de": "Gilt für"},
    "ra_set_hint": {"en": "Up/Down: choose   Left/Right: change   "
                          "Back: done",
                    "de": "Hoch/Runter: wählen   Links/Rechts: ändern   "
                          "Zurück: fertig"},
    # Kurzfassung fuer CRT - die lange Zeile passt bei 320 Bildpunkten
    # Breite nicht und wurde mitten im Wort abgeschnitten.
    "ra_set_hint_kurz": {"en": "Left/Right: change   Back: done",
                         "de": "Links/Rechts: ändern   Zurück: fertig"},
    # Und noch eine Stufe kuerzer - bei 320 Bildpunkten Breite bleiben
    # nach Overscan nur 34 Zeichen, da passt auch die mittlere nicht.
    "ra_set_hint_minimal": {"en": "L/R: change   B: back",
                            "de": "L/R: ändern   B: zurück"},
    "ra_set_takes_effect": {"en": "Takes effect the next time a core starts.",
                            "de": "Wirkt ab dem nächsten Core-Start."},
    "ra_set_write_failed": {"en": "Could not save - is the SD card write-protected?",
                            "de": "Konnte nicht gespeichert werden – SD-Karte schreibgeschützt?"},
    "core_choice_title": {"en": "%s - CHOOSE CORE",
                          "de": "%s - CORE WÄHLEN"},
    "core_choice_normal": {"en": "Standard core",
                           "de": "Standard-Core"},
    "core_choice_ra": {"en": "RetroAchievements core",
                       "de": "RetroAchievements-Core"},
    "core_choice_hint": {"en": "Up/Down to choose, OK to confirm",
                         "de": "Hoch/Runter wählen, OK bestätigen"},
    "zufallszock_title": {"en": "Random Pick", "de": "ZUFALLS-ZOCK"},
    # Build 342: in der Weihnachtszeit heisst die Kategorie anders -
    # siehe UMLEITUNG unten und fe/weihnachten.py.
    "zufallszock_title_xmas": {"en": "Santa's Pick", "de": "WICHTEL-ZOCK"},
    "zufallszock_hint": {"en": "Up/Down: select   OK: confirm   ESC: back",
                 "de": "Hoch/Runter: wählen   OK: bestätigen   ESC: zurück"},
    # GEAENDERT (Build 144): bis Build 143 bekamen zwei voellig verschiedene
    # Lagen dieselbe Meldung - "gar keine Spiele gescannt" und "alle Spiele
    # waren schon einmal dran". Im ersten Fall ist ein Scan faellig, im
    # zweiten hilft nur das Zuruecksetzen der gespielt-Liste. Deshalb jetzt
    # getrennte Texte, und im zweiten Fall eine Wahl statt einer Sackgasse.
    "zufallszock_pool_empty": {
        "en": "All %d games have been drawn already. The list remembers "
              "every start.",
        "de": "Alle %d Spiele waren schon dran. Die Liste merkt sich "
              "jeden Start."},
    "zufallszock_pool_keine_spiele": {
        "en": "No games found. Scan the game list first (System > Games & cores > Rescan game list).",
        "de": "Keine Spiele gefunden. Bitte zuerst die Spieleliste einlesen "
              "(System > Spiele & Cores > Spieleliste neu einlesen)."},
    "zufallszock_reset_option": {
        "en": "Reset list", "de": "Liste zurücksetzen"},
    "zufallszock_reset_done": {
        "en": "List reset - all %d games are back in the pool.",
        "de": "Liste zurückgesetzt - alle %d Spiele sind wieder dabei."},
    "zufallszock_option_start": {"en": "Start", "de": "Starten"},
    "zufallszock_option_redraw": {"en": "Draw again", "de": "Neu ziehen"},
    # NEU (Build 246): Hinweiszeile während der Ziehung.
    "zufallszock_drawing": {"en": "Drawing...   any button: skip",
                    "de": "Es wird gezogen...   beliebige Taste: überspringen"},
    "zufallszock_option_back": {"en": "Back", "de": "Zurück"},
    # NEU (Build 145): den Rechenauftrag an einen PC abgeben.
    "sys_thumb_auftrag_action": {
        "en": "Thumbnail job for the PC",
        "de": "Miniaturen-Auftrag für den PC"},
    "thumb_auftrag_done": {
        "en": "Job written: %d thumbnails. Now run the PC tool.",
        "de": "Auftrag geschrieben: %d Miniaturen. Jetzt das PC-Programm starten."},
    "thumb_auftrag_failed": {
        "en": "Could not write the job file.",
        "de": "Auftragsdatei konnte nicht geschrieben werden."},
    # Build 473: Chat-Abstimmung, Timer und Todeszaehler (fe/streamer.py)
    "wahl_option": {"en": "Chat decides", "de": "Chat entscheidet"},
    "wahl_verbindet": {"en": "Connecting to chat...",
                       "de": "Verbinde mit dem Chat..."},
    "wahl_laeuft": {"en": "Chat is voting: %d s left, %d votes",
                    "de": "Der Chat stimmt ab: noch %d s, %d Stimmen"},
    "wahl_sieger": {"en": "Chat picked number %d!",
                    "de": "Der Chat will Nummer %d!"},
    "wahl_keine": {"en": "Nobody voted.", "de": "Niemand hat abgestimmt."},
    "wahl_fehler": {"en": "No connection to the Twitch chat.",
                    "de": "Keine Verbindung zum Twitch-Chat."},
    "wahl_hinweis": {"en": "In chat: 1, 2 or 3   ESC: cancel",
                     "de": "Im Chat: 1, 2 oder 3   ESC: abbrechen"},
    "wahl_overlay": {"en": "You decide! Type 1, 2 or 3",
                     "de": "Ihr entscheidet! Tippt 1, 2 oder 3"},
    "zaehler_tode": {"en": "Deaths", "de": "Tode"},
    "sys_zufallszock_action": {"en": "Random Pick - draw a game", "de": "Zufalls-Zock - Spiel ziehen"},
    "sys_zufallszock_action_xmas": {"en": "Santa's Pick - draw a game", "de": "Wichtel-Zock - Spiel ziehen"},
    "ra_setup_title": {"en": "RETROACHIEVEMENTS SETUP",
                       "de": "RETROACHIEVEMENTS EINRICHTEN"},
    "ra_setup_line1": {"en": "Create this file via SSH/text editor:",
                       "de": "Diese Datei per SSH/Texteditor anlegen:"},
    "ra_setup_line2": {"en": "Line 1: your RA username",
                       "de": "Zeile 1: dein RA-Benutzername"},
    "ra_setup_line3": {"en": "Line 2: your RA web API key (from your",
                       "de": "Zeile 2: dein RA-Web-API-Schlüssel (aus"},
    "ra_setup_line4": {"en": "RA control panel, section \"Keys\")",
                       "de": "deinem RA-Kontrollbereich, Abschnitt \"Keys\")"},

    # Ersteinrichtungs-Assistent (Nutzerwunsch: vereinfachte
    # Installation, einmalig durch alle wichtigen Schritte fuehren).
    "wizard_step_title": {"en": "Setup %d/%d - %s", "de": "Einrichtung %d/%d - %s"},
    "wizard_step_language": {"en": "Language", "de": "Sprache"},
    "wizard_step_timezone": {"en": "Time zone", "de": "Zeitzone"},
    "wizard_step_boxart": {"en": "Box art", "de": "Boxart"},
    "wizard_step_gameinfo": {"en": "Game info", "de": "Gameinfos"},
    "wizard_step_scan": {"en": "Finding your games", "de": "Spiele werden gesucht"},
    "wizard_step_esc_hint": {"en": "Good to know", "de": "Gut zu wissen"},
    "wizard_choice_hint": {"en": "Up/Down: select   OK: confirm   ESC: cancel setup",
                           "de": "Hoch/Runter: wählen   OK: bestätigen   ESC: Einrichtung abbrechen"},
    "wizard_skip_hint": {"en": "OK: continue   ESC: skip this step",
                         "de": "OK: weiter   ESC: diesen Schritt überspringen"},
    "wizard_continue_hint": {"en": "Any key: continue", "de": "Beliebige Taste: weiter"},
    "wizard_timezone_current": {"en": "Current: %s -> change", "de": "Aktuell: %s -> ändern"},
    "wizard_continue_option": {"en": "Continue", "de": "Weiter"},
    "wizard_download_now": {"en": "Download now", "de": "Jetzt herunterladen"},
    "wizard_download_skip": {"en": "Skip (can be done later under System)",
                             "de": "Überspringen (später jederzeit unter System möglich)"},
    "wizard_scan_patience": {
        "en": "If you have a lot of ROMs, this can take a while - that's normal, not frozen.",
        "de": "Bei vielen ROMs kann das etwas dauern - das ist normal, kein Einfrieren."},
    "wizard_scan_progress": {"en": "%d/%d - %s", "de": "%d/%d - %s"},
    "wizard_scan_done": {"en": "Done: %d systems, %d games found.",
                         "de": "Fertig: %d Systeme, %d Spiele gefunden."},
    "wizard_esc_hint_1": {
        "en": "To exit a running game, hold Esc on a connected keyboard.",
        "de": "Um ein laufendes Spiel zu verlassen: Esc auf einer angeschlossenen Tastatur halten."},
    # Build 338: seit Build 326 geht es am Nintendo-Pad auch ohne
    # Tastatur (Start+Select+L+R) - der Satz "mit einem Controller
    # allein geht das nicht" stimmte nicht mehr.
    "wizard_esc_hint_2": {
        "en": "Nintendo pad (Pro Controller, Joy-Con): Start+Select+L+R briefly.",
        "de": "Nintendo-Pad (Pro Controller, Joy-Con): Start+Select+L+R kurz halten."},
    "sys_setup_wizard": {"en": "Run setup wizard again", "de": "Einrichtung erneut starten"},

    "ra_reload_done": {"en": "RetroAchievements: %d games matched",
                       "de": "RetroAchievements: %d Spiele zugeordnet"},
    "ra_reload_failed": {"en": "RetroAchievements: could not reach server",
                         "de": "RetroAchievements: Server nicht erreichbar"},
    "top10_time_action": {"en": "Top 10: most played",
                          "de": "Top 10: meistgespielt"},
    "top10_launches_action": {"en": "Top 10: most launched",
                              "de": "Top 10: meistgestartet"},
    "top10_time_title": {"en": "TOP 10 - MOST PLAYED",
                         "de": "TOP 10 - MEISTGESPIELT"},
    "top10_launches_title": {"en": "TOP 10 - MOST LAUNCHED",
                             "de": "TOP 10 - MEISTGESTARTET"},
    "top10_empty": {"en": "No games played yet",
                    "de": "Noch keine Spiele gespielt"},
    "top10_launches_count": {"en": "%dx", "de": "%dx"},
    "top10_scroll_hint": {"en": "%d-%d of %d - Up/Down to scroll",
                          "de": "%d-%d von %d - Hoch/Runter zum Scrollen"},
    # Build 444: im hellen Feld der Ersatzbilder (fe/ersatzbild.py)
    "ersatz_kein_bild": {"en": "no box art available",
                         "de": "keine Boxart vorhanden"},
    "ersatz_ordner":   {"en": "Folder", "de": "Ordner"},
    "no_artwork_1":    {"en": "no",      "de": "kein"},
    "no_artwork_2":    {"en": "artwork", "de": "Artwork"},
    # Build 468: das Systemmenue neu geordnet (fe/menue_ordnung.py)
    "sys_group_look": {"en": "Appearance", "de": "Aussehen"},
    "sys_group_lists": {
        "en": "Lists & main page",
        "de": "Listen & Hauptseite"},
    "sys_group_picture": {"en": "Picture & CRT", "de": "Bild & Röhre"},
    "sys_group_sound": {"en": "Music & sound", "de": "Musik & Ton"},
    "sys_group_covers": {
        "en": "Covers & game data",
        "de": "Cover & Spieldaten"},
    "sys_group_games": {"en": "Games & cores", "de": "Spiele & Cores"},
    "sys_group_attract": {"en": "Attract & random", "de": "Attract & Zufall"},
    "sys_group_net": {"en": "Network & stream", "de": "Netzwerk & Stream"},
    "sys_group_start": {"en": "Start & updates", "de": "Start & Updates"},
    "sys_group_help": {"en": "Backup & help", "de": "Sicherung & Hilfe"},
    "sys_mehr": {"en": "Advanced", "de": "Erweitert"},
    "sys_mehr_wertungen": {
        "en": "Rating settings",
        "de": "Wertungen einstellen"},
    "sys_direkt": {"en": "Directly under System", "de": "Direkt unter System"},
    # Build 492: die einfache Ansicht
    "sys_einf_an": {"en": "Show fewer settings",
                    "de": "Weniger Einstellungen zeigen"},
    "sys_einf_aus": {"en": "Show all settings",
                     "de": "Alle Einstellungen zeigen"},
    "sys_einf_ort": {"en": "All: %s", "de": "Alle: %s"},
    "sys_einf_look": {"en": "Appearance", "de": "Aussehen"},
    "sys_einf_picture": {"en": "Picture, sound & buttons",
                         "de": "Bild, Ton & Tasten"},
    "sys_einf_rand": {"en": "Picture margins", "de": "Bildrand"},
    "sys_einf_games": {"en": "Games & covers", "de": "Spiele & Cover"},
    "sys_einf_net": {"en": "Network & phone", "de": "Netzwerk & Handy"},
    "sys_einf_town": {"en": "Town & achievements", "de": "Town & Erfolge"},
    "sys_einf_system": {"en": "System & help", "de": "System & Hilfe"},
    "sys_suche": {"en": "Find a setting", "de": "Einstellung suchen"},
    "sys_suche_nichts": {"en": "Nothing found", "de": "Nichts gefunden"},
    "sys_nach_neustart": {
        "en": "Takes effect after the next restart",
        "de": "Wirkt nach dem nächsten Neustart"},
    "sys_group_ra": {"en": "RetroAchievements", "de": "RetroAchievements"},
    "sys_group_stats": {"en": "Statistics & achievements", "de": "Statistiken & Erfolge"},
    "sys_group_input": {"en": "Input & language", "de": "Eingabe & Sprache"},
    "sys_group_info": {"en": "Info", "de": "Info"},
    # Build 329: das Gimmick unter Wartung (siehe fe/gimmick.py).
    "sys_invade_a_load": {
        "en": "Invade-a-Load (C64)",
        "de": "Invade-a-Load (C64)"},
    "gimmick_fehlt": {"en": "Invade-a-Load or the C64 core is missing",
                      "de": "Invade-a-Load oder der C64-Core fehlt"},
    "gimmick_kaputt": {"en": "Invade-a-Load: file cannot be read",
                       "de": "Invade-a-Load: Datei nicht lesbar"},
    # Build 330: die Computer (siehe fe/computer.py).
    "sys_computer_check": {"en": "Computer check", "de": "Computer-Check"},
    "computer_check_titel": {"en": "Computer check", "de": "Computer-Check"},
    # Build 359: die Arcade-Pruefung (siehe fe/arcade.py).
    "sys_arcade_check": {"en": "Arcade check", "de": "Arcade-Prüfung"},
    "ctx_arcade_pruefen": {"en": "Check arcade game",
                           "de": "Arcade-Spiel prüfen"},
    "arcade_check_titel": {"en": "Arcade check", "de": "Arcade-Prüfung"},
    "arc_fazit_ok": {"en": "Should start.", "de": "Sollte starten."},
    "arc_fazit_unsicher": {"en": "May start - see below.",
                           "de": "Startet vielleicht - siehe unten."},
    "arc_fazit_fehler": {"en": "Will not start like this.",
                         "de": "Startet so nicht."},
    "arc_core_da": {"en": "Core: %s", "de": "Core: %s"},
    "arc_core_fehlt": {"en": "Core missing: %s (searched in _Arcade/cores)",
                       "de": "Core fehlt: %s (gesucht in _Arcade/cores)"},
    "arc_zip_da": {"en": "ROM file: %s", "de": "ROM-Datei: %s"},
    "arc_zip_fehlt": {"en": "ROM file missing: %s (games/mame or "
                            "games/hbmame)",
                      "de": "ROM-Datei fehlt: %s (games/mame oder "
                            "games/hbmame)"},
    "arc_zip_kaputt": {"en": "ROM file damaged: %s",
                       "de": "ROM-Datei beschädigt: %s"},
    "arc_ohne_zip": {"en": "Needs no ROM file",
                     "de": "Braucht keine ROM-Datei"},
    "arc_teile_ok": {"en": "All %d parts with matching checksum",
                     "de": "Alle %d Teile mit passender Prüfsumme"},
    "arc_teile_fehlen": {"en": "%d of %d parts missing",
                         "de": "%d von %d Teilen fehlen"},
    "arc_teil_fehlt": {"en": "missing: %s (CRC %s)",
                       "de": "fehlt: %s (CRC %s)"},
    "arc_teile_anders": {"en": "%d of %d parts from another ROM set "
                               "version",
                         "de": "%d von %d Teilen aus einem anderen Stand "
                               "des ROM-Sets"},
    "arc_teil_anders": {"en": "other version: %s (CRC %s expected)",
                        "de": "anderer Stand: %s (erwartet CRC %s)"},
    "arc_mra_kaputt": {"en": "MRA file not readable: %s",
                       "de": "MRA-Datei nicht lesbar: %s"},
    "arc_ohne_md5_kurz": {"en": "Checked: parts and their CRC, not the "
                                "md5 of the whole ROM",
                          "de": "Geprüft: Teile und ihre CRC, nicht die "
                                "md5 der ganzen ROM"},
    "arc_alle_titel": {"en": "Arcade check - all games",
                       "de": "Arcade-Prüfung - alle Spiele"},
    "arc_alle_laeuft": {"en": "Checking %d of %d ...",
                        "de": "Prüfe %d von %d ..."},
    "arc_alle_abbrechen": {"en": "Back cancels", "de": "Zurück bricht ab"},
    "arc_alle_fertig": {"en": "%d checked: %d fine, %d with errors, "
                              "%d uncertain",
                        "de": "%d geprüft: %d in Ordnung, %d mit Fehlern, "
                              "%d unsicher"},
    "arc_alle_abbruch": {"en": "Cancelled after %d of %d",
                         "de": "Abgebrochen nach %d von %d"},
    "arc_alle_ergebnis": {"en": "Result", "de": "Ergebnis"},
    "arc_alle_keine": {"en": "No arcade games (.mra) found in _Arcade",
                       "de": "Keine Arcade-Spiele (.mra) in _Arcade "
                             "gefunden"},
    "arc_alle_fehler": {"en": "Will not start", "de": "Starten so nicht"},
    "arc_alle_unsicher": {"en": "Uncertain", "de": "Unsicher"},
    "arc_alle_zeile": {"en": "%s: %s", "de": "%s: %s"},
    "arc_alle_bericht": {"en": "Full report: %s",
                         "de": "Ganzer Bericht: %s"},
    "arc_alle_bericht_fehlt": {"en": "Report could not be written",
                               "de": "Bericht konnte nicht geschrieben "
                                     "werden"},
    "arc_alle_ohne_md5": {"en": "Checked: core, ROM files, every part and "
                                "its CRC. Not checked: the md5 of the "
                                "assembled ROM.",
                          "de": "Geprüft: Core, ROM-Dateien, jedes Teil und "
                                "seine CRC. Nicht geprüft: die md5 der "
                                "fertig zusammengesetzten ROM."},
    "check_core": {"en": "Core: %s", "de": "Core: %s"},
    "check_ordner": {"en": "Folder: %s", "de": "Ordner: %s"},
    "check_spiele": {"en": "%d game files found",
                     "de": "%d Spieldateien gefunden"},
    "check_amigavision": {"en": "AmigaVision: %s", "de": "AmigaVision: %s"},
    "check_amigavision_fehlt": {
        "en": "AmigaVision.hdf not found (games/Amiga)",
        "de": "AmigaVision.hdf nicht gefunden (games/Amiga)"},
    "check_ao486_roms": {"en": "boot0.rom and boot1.rom (games/AO486)",
                         "de": "boot0.rom und boot1.rom (games/AO486)"},
    "check_dos_mgls": {"en": "%d 0MHz games in /media/fat/_DOS Games",
                       "de": "%d 0MHz-Spiele in /media/fat/_DOS Games"},
    "hinweis_c64_titel": {"en": "C64 - type after the start:",
                          "de": "C64 - nach dem Start eintippen:"},
    "hinweis_cpc_titel": {"en": "Amstrad CPC - type after the start:",
                          "de": "Amstrad CPC - nach dem Start eintippen:"},
    "hinweis_c64_disk": {"en": 'LOAD"*",8,1  (Return), then  RUN  (Return)',
                         "de": 'LOAD"*",8,1  (Return), dann  RUN  (Return)'},
    "hinweis_c64_tap": {"en": "LOAD  (Return) - the tape plays by itself",
                        "de": "LOAD  (Return) - das Band läuft von selbst"},
    "hinweis_cpc_run": {"en": "%s  (Return)", "de": "%s  (Return)"},
    "hinweis_cpc_cat": {"en": 'CAT lists the programs, then RUN"NAME',
                        "de": 'CAT zeigt die Programme, dann RUN"NAME'},
    "hinweis_cpc_tape": {"en": '|TAPE  (Return), then  RUN"  (Return)',
                         "de": '|TAPE  (Return), dann  RUN"  (Return)'},
    # Build 331: was der Minimig beim Start liest, und 0MHz ohne Dateien.
    "check_av_mgl": {"en": "AmigaVision start: settings \"%s\" (from _Computer)",
                     "de": "AmigaVision-Start: Einstellung \"%s\" (aus _Computer)"},
    "check_av_cfg": {"en": "Settings file: %s", "de": "Einstellungsdatei: %s"},
    "check_av_kick": {"en": "Kickstart: %s", "de": "Kickstart: %s"},
    "check_av_hdf": {"en": "Hard disk: %s", "de": "Festplatte: %s"},
    # Build 332
    "check_av_hdf_fehlt": {
        "en": "AmigaVision.hdf is not set as hard disk (F12 > Drives > Primary Master)",
        "de": "AmigaVision.hdf ist nicht als Festplatte eingetragen (F12 > Drives > Primary Master)"},
    # Build 334: "Amiga 500" fragt beim Betreten
    "amiga_titel": {"en": "Amiga 500", "de": "Amiga 500"},
    "amiga_av": {"en": "Start AmigaVision", "de": "AmigaVision starten"},
    "amiga_adf": {"en": "ADF disks (game list)",
                  "de": "ADF-Disketten (Spieleliste)"},
    "amiga_av_fehlt": {"en": "AmigaVision could not be started",
                       "de": "AmigaVision ließ sich nicht starten"},
    # Build 335: der Controller-Test
    "sys_padtest": {"en": "Controller test", "de": "Controller-Test"},
    "padtest_titel": {"en": "Controller test", "de": "Controller-Test"},
    "padtest_keine": {"en": "No button pressed", "de": "Keine Taste gedrückt"},
    "padtest_keine_geraete": {"en": "No controller or keyboard found",
                              "de": "Kein Controller und keine Tastatur gefunden"},
    "padtest_hinweis": {"en": "Hold a button 2 s or press Esc: back",
                        "de": "Taste 2 s halten oder Esc: zurück"},
    "padtest_rest": {"en": "Back in %.1f s", "de": "Zurück in %.1f s"},
    "pt_hoch": {"en": "Up", "de": "Hoch"},
    "pt_runter": {"en": "Down", "de": "Runter"},
    "pt_links": {"en": "Left", "de": "Links"},
    "pt_rechts": {"en": "Right", "de": "Rechts"},
    "pt_leer": {"en": "Space", "de": "Leertaste"},
    "pt_rueck": {"en": "Backspace", "de": "Rücktaste"},
    "pt_pfeil_hoch": {"en": "Arrow up", "de": "Pfeil hoch"},
    "pt_pfeil_runter": {"en": "Arrow down", "de": "Pfeil runter"},
    "pt_pfeil_links": {"en": "Arrow left", "de": "Pfeil links"},
    "pt_pfeil_rechts": {"en": "Arrow right", "de": "Pfeil rechts"},
    "pt_taste": {"en": "Button %d", "de": "Taste %d"},
    "pt_kreuz": {"en": "D-pad", "de": "Steuerkreuz"},
    "pt_stick": {"en": "Stick", "de": "Stick"},
    "pt_gedrueckt": {"en": "pressed", "de": "gedrückt"},
    "check_adf_mit": {"en": "ADF disks start with settings: %s",
                      "de": "ADF-Disketten starten mit Einstellung: %s"},
    "check_dos_fehlt": {"en": "%d of them without game files (zip not unpacked?)",
                        "de": "%d davon ohne Spieldateien (ZIP nicht entpackt?)"},
    "hinweis_dos_titel": {"en": "DOS - game files missing",
                          "de": "DOS - Spieldateien fehlen"},
    "hinweis_dos_fehlt": {"en": "Not found: %s", "de": "Nicht gefunden: %s"},
    "hinweis_dos_zip": {"en": "Unpack the game's zip onto the card (games/ao486/media/...).",
                        "de": "ZIP des Spiels auf die Karte entpacken (games/ao486/media/...)."},
    "hinweis_tasten_trotzdem": {"en": "OK: start anyway   ESC: back",
                                "de": "OK: trotzdem starten   ESC: zurück"},
    "hinweis_tastatur": {"en": "This needs a keyboard on the MiSTer.",
                         "de": "Dafür braucht es eine Tastatur am MiSTer."},
    "hinweis_tasten": {"en": "OK: start   ESC: back",
                       "de": "OK: starten   ESC: zurück"},
    "sys_osd": {"en": "Open MiSTer OSD", "de": "MiSTer-OSD öffnen"},
    "sys_video_crt": {
        "en": "Menu video: CRT (reboot)",
        "de": "Menü-Video: CRT (Neustart)"},
    "sys_video_hdmi": {
        "en": "Menu video: HDMI (reboot)",
        "de": "Menü-Video: HDMI (Neustart)"},
    # NEUES FEATURE (CRT-Sicherheitsnetz, siehe mark_crt_pending_confirm()
    # in fe/settings.py): kurz genug gehalten, um auch auf CRT (320px
    # Breite) sicher in eine Zeile zu passen.
    "crt_pending_notice": {"en": "CRT active - else HDMI in %ds",
                           "de": "CRT aktiv - sonst HDMI in %ds"},
    "sys_music_on": {"en": "Music: ON", "de": "Musik: AN"},
    "sys_music_off": {"en": "Music: OFF", "de": "Musik: AUS"},
    "sys_music_source": {"en": "Music source: %s", "de": "Musik-Quelle: %s"},
    "sys_volume": {"en": "Volume: %d %%", "de": "Lautstärke: %d %%"},
    "sys_language": {"en": "Language: English", "de": "Sprache: Deutsch"},
    "sys_configure_buttons": {"en": "Configure buttons",
                              "de": "Tastenbelegung anpassen"},
    "sys_reset_buttons": {
        "en": "Restore default buttons",
        "de": "Standardbelegung zurückholen"},
    "sys_curated_on": {
        "en": "Known games only (database): ON",
        "de": "Nur bekannte Spiele (Datenbank): AN"},
    "sys_curated_off": {
        "en": "Known games only (database): OFF",
        "de": "Nur bekannte Spiele (Datenbank): AUS"},
    "sys_attract_on": {"en": "Attract mode: ON", "de": "Attract-Modus: AN"},
    "sys_attract_off": {"en": "Attract mode: OFF", "de": "Attract-Modus: AUS"},
    "sys_attract_delay": {
        "en": "Attract starts after: %s",
        "de": "Attract startet nach: %s"},
    # Build 419: Attract-Modus mit Gameplay.
    "sys_attract_art": {"en": "Attract shows: %s", "de": "Attract zeigt: %s"},
    "attract_art_cover": {"en": "covers only", "de": "nur Cover"},
    "attract_art_wechsel": {"en": "covers + gameplay",
                            "de": "Cover + Gameplay"},
    "attract_art_gameplay": {"en": "gameplay only", "de": "nur Gameplay"},
    "sys_attract_spielzeit": {
        "en": "Gameplay per game: %s",
        "de": "Gameplay je Spiel: %s"},
    # Build 426: Netplay mit dem Pad einrichten (Zugang vom Town-Bot)
    "sys_netplay_einrichten": {
        "en": "Set up netplay",
        "de": "Netplay einrichten"},
    "ne_titel": {"en": "SET UP NETPLAY", "de": "NETPLAY EINRICHTEN"},
    "ne_frage_town": {"en": "Asking the Town bot for address and key ...",
                      "de": "Frage den Town-Bot nach Adresse und Schlüssel ..."},
    "ne_geht_nicht": {"en": "The town cannot hand out the netplay access:",
                      "de": "Die Town kann den Netplay-Zugang nicht geben:"},
    "ne_ohne_town": {"en": "By hand (needs a keyboard): System -> Scripts -> Frontend Netplay Einrichten.",
                     "de": "Von Hand (mit Tastatur): System -> Scripts -> Frontend Netplay Einrichten."},
    "ne_server": {"en": "Server: %s (key from the town)",
                  "de": "Server: %s (Schlüssel von der Town)"},
    "ne_server_ok": {"en": "The server answers: %s", "de": "Der Server antwortet: %s"},
    "ne_server_still": {"en": "The server does not answer right now - setting it up works anyway.",
                        "de": "Der Server antwortet gerade nicht - einrichten geht trotzdem."},
    "ne_name": {"en": "Your name in the room list: %s",
                "de": "Dein Name in der Raumliste: %s"},
    "ne_schon_da": {"en": "Netplay is on the card already - only the access data is written.",
                    "de": "Netplay ist schon auf der Karte - es werden nur die Zugangsdaten eingetragen."},
    "ne_wird_geladen": {"en": "Netplay (misternetplay v0.8, about 30 MB) is downloaded and checked first.",
                        "de": "Netplay (misternetplay v0.8, gut 30 MB) wird erst geladen und geprüft."},
    "ne_hinweis_ok": {"en": "A set up  B back", "de": "A einrichten  B zurück"},
    "ne_laeuft": {"en": "Setting up - please wait ...",
                  "de": "Richte ein - bitte warten ..."},
    "ne_fehler": {"en": "That did not work:", "de": "Das hat nicht geklappt:"},
    "ne_fertig": {"en": "Done - address, key and name are in netplay.ini.",
                  "de": "Fertig - Adresse, Schlüssel und Name stehen in netplay.ini."},
    "ne_einschalten": {"en": "Turn netplay on now? The MiSTer restarts (netplay_on).",
                       "de": "Netplay jetzt einschalten? Der MiSTer startet neu (netplay_on)."},
    "ne_hinweis_an": {"en": "A turn on  B later", "de": "A einschalten  B später"},
    # Build 424: Netplay-Raeume (misternetplay)
    "sys_netplay_raeume": {"en": "Netplay rooms: %d open",
                           "de": "Netplay-Räume: %d offen"},
    "sys_netplay_raeume_aus": {"en": "Netplay rooms",
                               "de": "Netplay-Räume"},
    "np_nur_town": {"en": "Open right now, as the Town sees it:",
                    "de": "Gerade offen, laut der Town:"},
    "np_nur_town_wie": {"en": "To join: start the matching netplay core, then OSD Netplay -> Join.",
                        "de": "Beitreten: den passenden Netplay-Core starten, dann OSD Netplay -> Join."},
    "np_noch_andere": {"en": "Also open: %s", "de": "Außerdem offen: %s"},
    "town_post_box": {"en": "New message from %s - System -> Dragend Town -> Post",
                      "de": "Neue Nachricht von %s - System -> Dragend Town -> Post"},
    "town_post_box_ohne": {"en": "%d new messages - System -> Dragend Town -> Post",
                           "de": "%d neue Nachrichten - System -> Dragend Town -> Post"},
    "stand_titel": {"en": "ABOUT DRAGEND", "de": "ÜBER DRAGEND"},
    "stand_neu": {"en": "New in this build:", "de": "Neu in diesem Build:"},
    "stand_technik": {"en": "Build id %s, C module %s, Python %s",
                        "de": "Build-Kennung %s, C-Modul %s, Python %s"},
    "stand_ohne_c": {"en": "not loaded", "de": "nicht geladen"},
    "np_titel": {"en": "NETPLAY ROOMS", "de": "NETPLAY-RÄUME"},
    "np_raum_zeile": {"en": "%s - %s (%s)", "de": "%s – %s (%s)"},
    "np_hinweis": {"en": "A join  B back", "de": "A beitreten  B zurück"},
    "np_hinweis_zurueck": {"en": "B back", "de": "B zurück"},
    "np_leer": {"en": "Nobody is waiting right now. New rooms show up here by themselves.",
                "de": "Gerade wartet niemand. Neue Räume erscheinen hier von selbst."},
    "np_selbst_hosten": {"en": "Open a room yourself: start a game with the Netplay core (core choice: Netplay), then OSD Netplay -> Host.",
                         "de": "Selbst einen Raum öffnen: ein Spiel mit dem Netplay-Core starten (Core-Wahl: Netplay), dann im OSD Netplay -> Host."},
    "np_raum_weg": {"en": "That room is not open any more.",
                    "de": "Der Raum ist nicht mehr offen."},
    "np_zustand_kein_netplay": {"en": "No netplay cores on the card. Easiest: Scripts -> Frontend Netplay Einrichten (needs a keyboard) - or copy the folder \"SD card\" of misternetplay (v0.8 or newer) onto the card, then Scripts -> netplay_on.",
                                "de": "Keine Netplay-Cores auf der Karte. Am einfachsten: Scripts -> Frontend Netplay Einrichten (braucht eine Tastatur) - oder den Ordner \"SD card\" von misternetplay (ab v0.8) auf die Karte kopieren, dann Scripts -> netplay_on."},
    "np_zustand_aus": {"en": "Netplay is off: the normal MiSTer program is running. Scripts -> netplay_on (the MiSTer restarts).",
                       "de": "Netplay ist aus: das normale MiSTer-Programm läuft. Scripts -> netplay_on (der MiSTer startet neu)."},
    "np_zustand_kein_server": {"en": "No netplay server set: in /media/fat/netplay.ini add server=<address>:7845, key= and name=, then restart the MiSTer.",
                               "de": "Kein Netplay-Server eingetragen: in /media/fat/netplay.ini server=<Adresse>:7845, key= und name= eintragen, dann den MiSTer neu starten."},
    "np_zustand_nicht_bereit": {"en": "The MiSTer has not fetched any rooms yet (only in its main menu, a few seconds after a start). Try again in a moment.",
                                "de": "Der MiSTer hat noch keine Räume geholt (nur in seinem Hauptmenü, ein paar Sekunden nach dem Start). Gleich noch einmal versuchen."},
    # Build 421: welche Systeme der Attract-Modus zeigt
    "sys_attract_systeme": {
        "en": "Attract systems: %s",
        "de": "Attract-Systeme: %s"},
    "as_titel": {"en": "ATTRACT MODE: SYSTEMS",
                 "de": "ATTRACT-MODUS: SYSTEME"},
    "as_gespeichert": {"en": "Attract systems saved.",
                       "de": "Attract-Systeme gespeichert."},
    "as_keins_alle": {"en": "No system chosen - the attract mode shows all systems again.",
                      "de": "Kein System gewählt - der Attract-Modus zeigt wieder alle."},
    # NEU (Build 246): Dauer der Ziehung in Zufalls-Zock. Steht bei
    # "Verhalten & Optionen" neben der Attract-Verzögerung - beides
    # sind Zeiten, die bestimmen, wie sich das Frontend anfühlt.
    # Build 259: mehrteilige Spiele.
    "disc_titel": {"en": "Which disc?", "de": "Welche Disc?"},
    "sys_multidisc_an": {"en": "Bundle multi-disc games: ON",
                         "de": "Mehrteilige Spiele b\u00fcndeln: AN"},
    "sys_multidisc_aus": {"en": "Bundle multi-disc games: OFF",
                          "de": "Mehrteilige Spiele b\u00fcndeln: AUS"},
    "multidisc_hinweis": {
        "en": "Takes effect at the next read of the game list",
        "de": "Wirkt beim n\u00e4chsten Einlesen der Spieleliste"},
    # Build 360: Regionen und Versionen unter einem Titel.
    "sys_versionen_an": {
        "en": "One entry per title: ON",
        "de": "Ein Eintrag je Titel: AN"},
    "sys_versionen_aus": {
        "en": "One entry per title: OFF",
        "de": "Ein Eintrag je Titel: AUS"},
    "versionen_hinweis_an": {
        "en": "Versions bundled - context menu: Choose version",
        "de": "Versionen gebündelt - Kontextmenü: Version wählen"},
    "versionen_hinweis_aus": {"en": "Every version is its own entry",
                              "de": "Jede Version steht einzeln da"},
    "ctx_version": {"en": "Choose version... (%d)",
                    "de": "Version wählen… (%d)"},
    "version_titel": {"en": "Which version?", "de": "Welche Version?"},
    "info_versionen": {"en": "Versions", "de": "Versionen"},
    "info_versionen_wert": {"en": "%d (context menu)",
                            "de": "%d (Kontextmenü)"},
    # Build 258: der ROM-Waechter.
    "rom_geaendert": {
        "en": "ROMs changed (%s) - System -> re-read what changed",
        "de": "ROMs ge\u00e4ndert (%s) - System -> nur Ge\u00e4ndertes nachlesen"},
    "sys_romwacht_an": {"en": "Watch for ROM changes: ON",
                        "de": "ROM-W\u00e4chter: AN"},
    "sys_romwacht_aus": {"en": "Watch for ROM changes: OFF",
                         "de": "ROM-W\u00e4chter: AUS"},
    # BUILD 296: das automatische Nachlesen (seit Build 361 ohne eigene
    # Ankuendigung - nur diese Zeile, wenn es fertig ist).
    "rom_nachgelesen": {
        "en": "ROMs re-read (%s)",
        "de": "ROMs nachgelesen (%s)"},
    "sys_romwacht_auto_an": {
        "en": "Re-read changes automatically: ON",
        "de": "Änderungen automatisch nachlesen: AN"},
    "sys_romwacht_auto_aus": {
        "en": "Re-read changes automatically: OFF",
        "de": "Änderungen automatisch nachlesen: AUS"},
    # Build 257: die Tastenlegende unten rechts.
    "legende_a": {"en": "A", "de": "A"},
    "legende_b": {"en": "B", "de": "B"},
    "legende_x": {"en": "X", "de": "X"},
    "legende_y": {"en": "Y", "de": "Y"},
    "legende_oeffnen": {"en": "Open", "de": "\u00d6ffnen"},
    "legende_zurueck": {"en": "Back", "de": "Zur\u00fcck"},
    "legende_menue": {"en": "Menu", "de": "Men\u00fc"},
    "legende_musik": {"en": "Music", "de": "Musik"},
    # Build 488: in den Listen
    "legende_l2": {"en": "L2", "de": "L2"},
    "legende_starten": {"en": "Start", "de": "Starten"},
    "legende_waehlen": {"en": "Select", "de": "Wählen"},
    "legende_favorit": {"en": "Favorite", "de": "Favorit"},
    "sys_tastenlegende_an": {"en": "Button legend: ON",
                             "de": "Tastenlegende: AN"},
    "sys_tastenlegende_aus": {"en": "Button legend: OFF",
                              "de": "Tastenlegende: AUS"},
    # Build 256: das Kontextmenue und die vier Kleinigkeiten.
    "ctx_titel": {"en": "What would you like to do?",
                  "de": "Was möchtest du tun?"},
    "ctx_fav_an": {"en": "Mark as favourite",
                   "de": "Als Favorit merken"},
    "ctx_fav_aus": {"en": "Remove from favourites",
                    "de": "Favorit entfernen"},
    "ctx_done_an": {"en": "Mark as completed",
                    "de": "Als durchgespielt merken"},
    "ctx_done_aus": {"en": "No longer completed",
                     "de": "Nicht mehr durchgespielt"},
    "ctx_anleitung": {"en": "Show manual",
                      "de": "Anleitung anzeigen"},
    # Die Tastenhilfe steht ABSICHTLICH in dieser Meldung (Build 268):
    # sie ist das Letzte, was im Frontend zu sehen ist, bevor der
    # Betrachter den Bildschirm uebernimmt - und danach gibt es
    # niemanden mehr, der sie zeigen koennte.
    "anleitung_oeffnet": {"en": "Opening manual ...  L/R or left/right: "
                                "page \u00b7 up/down: scroll \u00b7 B or "
                                "Esc: close",
                          "de": "Anleitung wird ge\u00f6ffnet \u2026  "
                                "L/R oder links/rechts: bl\u00e4ttern \u00b7 "
                                "hoch/runter: scrollen \u00b7 B oder Esc: "
                                "schlie\u00dfen"},
    "anleitung_keine": {"en": "No manual for this game",
                        "de": "Keine Anleitung zu diesem Spiel"},
    "anleitung_kein_betrachter": {
        "en": "Viewer missing - install it with update_all (\"linux\")",
        "de": "Betrachter fehlt - mit update_all nachladen (\u201elinux\u201c)"},
    "ctx_verstecken": {"en": "Hide this entry",
                       "de": "Diesen Eintrag ausblenden"},
    "ctx_versteckt_ok": {"en": "Hidden: %s",
                         "de": "Ausgeblendet: %s"},
    "ctx_system_bleibt": {"en": "\"System\" always stays",
                          "de": "\u201eSystem\u201c bleibt immer"},
    "ctx_suche": {"en": "Search", "de": "Suchen"},
    # Build 412: aehnliche Spiele (ohne Netz)
    "ctx_aehnlich": {"en": "Similar games", "de": "Ähnliche Spiele"},
    "aehnlich_cat": {"en": "Similar to %s", "de": "Ähnlich wie %s"},
    "aehnlich_keine": {"en": "No similar games found (genre, year, developer)",
                       "de": "Keine ähnlichen Spiele gefunden (Genre, Jahr, Entwickler)"},
    "aehnlich_gefunden": {"en": "%d similar games - B goes back",
                          "de": "%d ähnliche Spiele - B führt zurück"},
    "ctx_filter": {"en": "Filter", "de": "Filter"},
    "ctx_buchstabe": {"en": "Jump to letter",
                      "de": "Zu Buchstabe springen"},
    "ctx_ansicht": {"en": "Switch view", "de": "Ansicht wechseln"},
    "ctx_zufall": {"en": "Random game", "de": "Zufälliges Spiel"},
    "ctx_zufall_fav": {"en": "Random favourite",
                       "de": "Zufälliger Favorit"},
    "ctx_zufall_fav_leer": {
        "en": "No favourite can be started right now",
        "de": "Gerade ist kein Favorit startbar"},
    # Build 499: kurze Namen auf den Kacheln, hoechstens zehn Zeichen
    "kachel_erklaerung": {"en": "Explain", "de": "Erklärung"},
    "kachel_spiel_info": {"en": "Info", "de": "Infos"},
    "kachel_anleitung": {"en": "Manual", "de": "Anleitung"},
    "kachel_ra_showcase": {"en": "Trophies", "de": "Erfolge"},
    "kachel_version_waehlen": {"en": "Versions", "de": "Fassungen"},
    "kachel_core_spiel": {"en": "Core", "de": "Core"},
    "kachel_stelle_weg": {"en": "Drop spot", "de": "Stelle weg"},
    "kachel_eigen": {"en": "Set up", "de": "Einstellen"},
    "kachel_favorite": {"en": "Favourite", "de": "Favorit"},
    "kachel_completed": {"en": "Completed", "de": "Geschafft"},
    "kachel_bewerten": {"en": "Rate", "de": "Bewerten"},
    "kachel_town_meinungen": {"en": "Opinions", "de": "Meinungen"},
    "kachel_kultboy": {"en": "Kultboy", "de": "Kultboy"},
    "kachel_aehnlich": {"en": "Similar", "de": "Ähnliche"},
    "kachel_town_netplay": {"en": "Netplay", "de": "Netplay"},
    "kachel_arcade_pruefen": {"en": "Check", "de": "Prüfen"},
    "kachel_verstecken": {"en": "Hide", "de": "Ausblenden"},
    "kachel_rom_loeschen": {"en": "Delete", "de": "Löschen"},
    "kachel_search": {"en": "Search", "de": "Suchen"},
    "kachel_filter": {"en": "Filter", "de": "Filter"},
    "kachel_buchstabe": {"en": "Letter", "de": "Buchstabe"},
    "kachel_town_fenster": {"en": "Town", "de": "Town"},
    "kachel_ansicht": {"en": "View", "de": "Ansicht"},
    "kachel_random": {"en": "Random", "de": "Zufall"},
    "kachel_zufall_fav": {"en": "Random fav", "de": "Zufall-Fav"},
    "kachel_hint": {"en": "OK: confirm   B: back",
                    "de": "OK: bestätigen   B: zurück"},
    "kachel_mehr": {"en": "%d of %d", "de": "%d von %d"},
    "kopf_gespielt": {"en": "%s played", "de": "%s gespielt"},
    "kopf_kurz": {"en": "%s, %d/%d earned", "de": "%s, %d/%d Erfolge"},
    "kopf_erfolge": {"en": "%d of %d achievements",
                     "de": "%d von %d Erfolgen"},
    "ra_hc": {"en": "Hardcore %d", "de": "Hardcore %d"},
    "ra_sc": {"en": "Softcore %d", "de": "Softcore %d"},
    "ra_offen": {"en": "Open %d", "de": "Offen %d"},
    "ra_punkte": {"en": "%d of %d points", "de": "%d von %d Punkten"},
    "ra_punkt": {"en": "%d points", "de": "%d Punkte"},
    "ra_am_hc": {"en": "Hardcore - earned on %s",
                 "de": "Hardcore - erreicht am %s"},
    "ra_am_sc": {"en": "Softcore - earned on %s",
                 "de": "Softcore - erreicht am %s"},
    "ra_noch_offen": {"en": "Not earned yet", "de": "Noch offen"},
    "ra_zeigt_alle": {"en": "All", "de": "Alle"},
    "ra_zeigt_da": {"en": "Earned", "de": "Geschafft"},
    "ra_zeigt_offen": {"en": "Open", "de": "Offen"},
    "ra_seite": {"en": "Page %d of %d", "de": "Seite %d von %d"},
    "ra_raster_hint": {"en": "OK: switch view   B: back",
                       "de": "OK: umschalten   B: zurück"},
    "ctx_hauptseite": {"en": "Hide this category",
                       "de": "Diese Kategorie ausblenden"},
    "sys_scroll_tempo": {"en": "Scroll speed: %s", "de": "Scrolltempo: %s"},
    # Build 342: die Weihnachts-Deko (fe/weihnachten.py).
    "sys_weihnachten": {
        "en": "Christmas decoration: %s",
        "de": "Weihnachts-Deko: %s"},
    "weihnachten_auto": {"en": "automatic (Dec 1 - Jan 6)",
                         "de": "automatisch (1.12. - 6.1.)"},
    "weihnachten_an": {"en": "always on", "de": "immer an"},
    "weihnachten_aus": {"en": "off", "de": "aus"},
    "sys_ordner_zuerst": {"en": "Folders: first",
                          "de": "Ordner: zuerst"},
    "sys_ordner_hinten": {"en": "Folders: after the games",
                          "de": "Ordner: hinter den Spielen"},
    "sys_favoriten_zuerst_an": {"en": "Favourites first: ON",
                                "de": "Favoriten zuerst: AN"},
    "sys_favoriten_zuerst_aus": {"en": "Favourites first: OFF",
                                 "de": "Favoriten zuerst: AUS"},
    "sys_ordner_zahlen_an": {"en": "Game count on folders: ON",
                             "de": "Spielzahl am Ordner: AN"},
    "sys_ordner_zahlen_aus": {"en": "Game count on folders: OFF",
                              "de": "Spielzahl am Ordner: AUS"},
    "sys_versteckt": {
        "en": "Hidden entries: %d",
        "de": "Ausgeblendete Einträge: %d"},
    "versteckt_titel": {"en": "Hidden entries",
                        "de": "Ausgeblendete Einträge"},
    "versteckt_leer": {"en": "Nothing is hidden",
                       "de": "Nichts ausgeblendet"},
    "versteckt_alle": {"en": "Show everything again (%d)",
                       "de": "Alles wieder einblenden (%d)"},
    "versteckt_zurueck": {"en": "Back", "de": "Zurück"},
    "versteckt_system": {"en": "%s (whole system)",
                         "de": "%s (ganzes System)"},
    "sys_ziehung_spannung": {
        "en": "Draw suspense: %s",
        "de": "Ziehung Spannung: %s"},
    "sys_ziehung_aus": {"en": "off", "de": "aus"},
    "sys_theme": {"en": "Color theme: %s", "de": "Farbschema: %s"},
    "sys_timezone": {"en": "Timezone: %s", "de": "Zeitzone: %s"},
    "sys_network_wait_off": {
        "en": "Wait for NAS: OFF",
        "de": "Auf NAS warten: AUS"},
    "sys_network_wait_on": {
        "en": "Wait for NAS: ON",
        "de": "Auf NAS warten: AN"},
    "sys_network_wait_auto_hint": {"en": "(auto-detected)",
                                   "de": "(automatisch erkannt)"},
    # Build 489
    "sys_y_favorit_an": {"en": "Y button in lists: favorite",
                         "de": "Y-Taste in Listen: Favorit"},
    "sys_y_favorit_aus": {"en": "Y button in lists: music",
                          "de": "Y-Taste in Listen: Musik"},
    "sys_swap_ok_back_off": {
        "en": "Swap confirm/cancel: OFF",
        "de": "Bestätigen/Abbrechen tauschen: AUS"},
    "sys_swap_ok_back_on": {
        "en": "Swap confirm/cancel: ON",
        "de": "Bestätigen/Abbrechen tauschen: AN"},
    # Build 396: die Pad-Kombination zurueck ins Frontend
    "sys_pad_ausstieg": {
        "en": "Exit on the pad: %s",
        "de": "Ausstieg am Pad: %s"},
    "sys_pad_ausstieg_auto": {"en": "automatic", "de": "automatisch"},
    # Build 434: Pad-Tasten wie im OSD ("Define joypad buttons")
    "sys_pad_wie_osd": {
        "en": "Pad buttons as in the OSD: %s",
        "de": "Pad-Tasten wie im OSD: %s"},
    "sys_pad_wie_osd_auto_an": {"en": "automatic (on)",
                                "de": "automatisch (an)"},
    "sys_pad_wie_osd_auto_aus": {"en": "automatic (off)",
                                 "de": "automatisch (aus)"},
    "sys_pad_wie_osd_an": {"en": "ON", "de": "AN"},
    "sys_pad_wie_osd_aus": {"en": "OFF", "de": "AUS"},
    "sys_pad_ausstieg_lrss": {"en": "L+R+Select+Start",
                              "de": "L+R+Select+Start"},
    "sys_pad_ausstieg_schultern": {"en": "L+R+L2+R2", "de": "L+R+L2+R2"},
    "sys_sfx_on": {"en": "Navigation sounds: ON", "de": "Navigationstöne: AN"},
    "sys_sfx_off": {
        "en": "Navigation sounds: OFF",
        "de": "Navigationstöne: AUS"},
    # Build 326: das Bootlogo zum Aussuchen (siehe BOOT_LOGO_WAHLEN in
    # fe/settings.py). Die beiden Zeilen darueber bleiben fuer aeltere
    # Uebersetzungsdateien stehen, das Menue benutzt sie nicht mehr.
    "sys_boot_logo": {"en": "Boot logo: %s", "de": "Boot-Logo: %s"},
    "sys_boot_logo_zufall": {"en": "random", "de": "Zufall"},
    "sys_boot_logo_neutral": {"en": "plain", "de": "neutral"},
    # Build 362: MiSTers eigenes Hintergrundbild (das hinter dem OSD,
    # beim Einschalten zu sehen) in Dragend-Optik - fe/menu_bild.py.
    "sys_menu_bild_dragend": {"en": "MiSTer background: Dragend",
                              "de": "MiSTer-Hintergrund: Dragend"},
    "sys_menu_bild_mister": {"en": "MiSTer background: MiSTer's own",
                             "de": "MiSTer-Hintergrund: MiSTers eigener"},
    "sys_menu_bild_eigenes": {"en": "MiSTer background: your picture",
                              "de": "MiSTer-Hintergrund: dein Bild"},
    # Build 372: das gewaehlte Bootlogo schon beim Einschalten.
    "sys_menu_bild_bootlogo": {"en": "MiSTer background: boot logo",
                               "de": "MiSTer-Hintergrund: Bootlogo"},
    "menu_bild_bootlogo": {
        "en": "From the next start MiSTer shows the boot logo (with "
              "background type 'picture' - F1 in the MiSTer menu)",
        "de": "Ab dem naechsten Start zeigt MiSTer das Bootlogo (bei "
              "Hintergrund 'Bild' - F1 im MiSTer-Menue)"},
    "menu_bild_an": {
        "en": "Dragend background set - visible from the next start",
        "de": "Dragend-Hintergrund gesetzt - zu sehen ab dem naechsten Start"},
    "menu_bild_wallpapers": {
        "en": "(your wallpapers stay and come back when you switch it off)",
        "de": "(deine Wallpaper bleiben und kommen beim Ausschalten zurueck)"},
    "menu_bild_aus": {
        "en": "MiSTer's own background again - from the next start",
        "de": "Wieder MiSTers eigener Hintergrund - ab dem naechsten Start"},
    "menu_bild_eigenes": {
        "en": "You already have your own menu.png/menu.jpg - it stays",
        "de": "Du hast schon ein eigenes menu.png/menu.jpg - es bleibt"},
    "menu_bild_fremd": {
        "en": "menu.png was replaced meanwhile - it stays",
        "de": "menu.png wurde inzwischen ersetzt - es bleibt"},
    "menu_bild_fehler": {
        "en": "Could not write the background (details in the log)",
        "de": "Hintergrund nicht geschrieben (Details im Log)"},
    # Build 119: waehrend auf eine noch anlaufende USB-Platte gewartet
    # wird. Der Hinweis nennt den Grund, damit niemand den Stecker
    # zieht, weil er einen Absturz vermutet.
    "warte_laufwerk": {
        "en": "Waiting for the USB drive ...",
        "de": "Warte auf das USB-Laufwerk ..."},
    "warte_laufwerk_hinweis": {
        "en": "Your games are on it. Spinning up takes a moment after a "
              "cold start.",
        "de": "Dort liegen deine Spiele. Nach einem Kaltstart braucht "
              "das Anlaufen einen Moment."},
    # Build 115. Bewusst ohne den Pfad im Text - der interessiert
    # niemanden, der das Menue bedient; wichtig ist, was der Schalter
    # bewirkt und dass eigenes Artwork Vorrang behaelt.
    "sys_fremdquellen_on": {
        "en": "Foreign artwork: ON",
        "de": "Fremdes Artwork: AN"},
    "sys_fremdquellen_off": {
        "en": "Foreign artwork: OFF",
        "de": "Fremdes Artwork: AUS"},
    # BUILD 298: geerbte Cover. Der Text nennt den Hack-Fall, weil
    # genau der der Anlass war - und er sagt, dass es eine ANNAHME ist
    # und kein Fund. Wer in der Galerie eine Wand aus demselben Bild
    # sieht, soll am Menuepunkt ablesen koennen, woher das kommt.
    "sys_cover_basis_an": {
        "en": "Cover from the base game: ON",
        "de": "Cover vom Basis-Spiel: AN"},
    "sys_cover_basis_aus": {
        "en": "Cover from the base game: OFF",
        "de": "Cover vom Basis-Spiel: AUS"},
    # NEU (Build 122): Ansicht der Spieleliste. Der Menuepunkt zeigt,
    # was gerade eingestellt ist, und schaltet eine Stufe weiter - genau
    # wie der Bildrand darueber. Die Taste steht mit im Text, sonst
    # findet sie niemand.
    "sys_ansicht": {
        "en": "Game list view: %s",
        "de": "Ansicht Spieleliste: %s"},
    "sys_ansicht_haupt": {
        "en": "Main page view: %s",
        "de": "Ansicht Hauptseite: %s"},
    "ansicht_umgeschaltet": {"en": "View: %s", "de": "Ansicht: %s"},
    "ansicht_nur_spieleliste": {
        "en": "No covers here - the view stays a list",
        "de": "Hier gibt es keine Cover - die Ansicht bleibt eine Liste"},
    # NEUES FEATURE (Build 142): Listenfilter, siehe fe/filter.py.
    # NEUES FEATURE (Build 143): JPEG-Arbeitskopien beim Vorbereiten.
    "sys_arbeitskopien_on": {
        "en": "JPEG working copies: ON",
        "de": "JPEG-Arbeitskopien: AN"},
    "sys_arbeitskopien_off": {
        "en": "JPEG working copies: OFF",
        "de": "JPEG-Arbeitskopien: AUS"},
    "filter_titel": {"en": "FILTER", "de": "FILTER"},
    "filter_merken": {"en": "Save as category",
                      "de": "Als Kategorie merken"},
    "filter_vergessen": {"en": "Remove this category",
                         "de": "Diese Kategorie entfernen"},
    "filter_gemerkt": {"en": "Saved - now in the main menu",
                       "de": "Gemerkt - steht jetzt im Hauptmenü"},
    "filter_genre": {"en": "Genre", "de": "Genre"},
    "filter_jahr": {"en": "Year", "de": "Jahr"},
    "filter_spieler": {"en": "Players", "de": "Spieler"},
    "filter_entwickler": {"en": "Developer", "de": "Entwickler"},
    # Build 412: gespielt / nie gespielt (aus der eigenen Spielzeit)
    "filter_gespielt": {"en": "Played", "de": "Gespielt"},
    "filter_gespielt_gespielt": {"en": "played", "de": "gespielt"},
    "filter_gespielt_ungespielt": {"en": "never played", "de": "nie gespielt"},
    "filter_alle": {"en": "all", "de": "alle"},
    "filter_leer": {"en": "(no data)", "de": "(keine Daten)"},
    "filter_spieler_min": {"en": "%d or more", "de": "ab %d"},
    "filter_treffer": {"en": "%d of %d games", "de": "%d von %d Spielen"},
    # Kurz genug, dass es auf der Roehre in zwei Zeilen passt (dort
    # sind es 40 Zeichen je Zeile) - siehe filter_bildschirm().
    "filter_hinweis": {
        "en": "L/R changes · OK applies · Back cancels · "
              "Favourite resets",
        "de": "L/R ändert · OK übernimmt · Zurück verwirft · "
              "Favorit setzt zurück"},
    "filter_keine_daten": {
        "en": "No game data for this category - nothing to filter",
        "de": "Keine Spieledaten für diese Kategorie - nichts zu filtern"},
    "ansicht_liste":   {"en": "list",    "de": "Liste"},
    "ansicht_raster":  {"en": "grid",    "de": "Raster"},
    "ansicht_galerie": {"en": "gallery", "de": "Galerie"},
    "sys_fast_scroll_on": {
        "en": "Fast scroll: ON",
        "de": "Schnelles Scrollen: AN"},
    "sys_fast_scroll_off": {
        "en": "Fast scroll: OFF",
        "de": "Schnelles Scrollen: AUS"},
    # NEUES FEATURE (Build 138, Nutzerwunsch: "ich haette gerne mal
    # ausprobiert, ob wir in der Listenansicht das Cover sofort anzeigen
    # lassen"). Die Beschriftung nennt bewusst den Preis mit: waehrend
    # des Scrollens wird mehr gezeichnet.
    "sys_cover_sofort_on": {
        "en": "Cover while scrolling: ON",
        "de": "Cover beim Scrollen: AN"},
    "sys_cover_sofort_off": {
        "en": "Cover while scrolling: OFF",
        "de": "Cover beim Scrollen: AUS"},
    # NEUES FEATURE (Nutzerwunsch: Schalter fuer die Framebuffer-Groesse):
    # drei Stufen statt AN/AUS, deshalb keine on/off-Paare wie sonst -
    # jede Zeile nennt den AKTUELLEN Wert und wohin der naechste
    # Tastendruck schaltet. Der Neustart-Hinweis steht bewusst in JEDER
    # der drei Zeilen: die Aenderung wirkt erst nach einem Neustart, und
    # ohne diesen Hinweis wirkt ein "es aendert sich ja nichts" wie ein
    # Fehler.
    "sys_fb_size_zurueck": {
        "en": "Menu resolution back to full",
        "de": "Menü-Auflösung zurück auf voll"},
    "sys_fb_size_changed": {
        "en": "Menu resolution is full again - takes effect after the next restart.",
        "de": "Menü-Auflösung wieder voll - wirkt nach dem nächsten Neustart."},
    "sys_fb_size_failed": {
        "en": "Could not write MiSTer.ini - menu resolution unchanged.",
        "de": "MiSTer.ini nicht beschreibbar - Menü-Auflösung unverändert."},
    # NEUES FEATURE (Nutzerfrage: "ist da jetzt quasi ein Schalter unter
    # System/Optionen drin, der den Autostart an- und ausschaltbar
    # macht?"). Der Neustart-Hinweis steht in beiden Meldungen: die
    # Autostart-Zeile liest MiSTer nur beim Booten, ein laufendes
    # Frontend merkt von der Umschaltung nichts - ohne den Hinweis
    # wirkt genau das wie ein Fehler.
    "sys_autostart_on": {"en": "Autostart: ON", "de": "Autostart: AN"},
    "sys_autostart_off": {"en": "Autostart: OFF", "de": "Autostart: AUS"},
    "sys_autostart_enabled": {
        "en": "Autostart on - the frontend starts from the next boot onwards.",
        "de": "Autostart an - das Frontend startet ab dem nächsten Neustart wieder mit."},
    "sys_autostart_disabled": {
        "en": "Autostart off from the next boot. You can still start it from the OSD under Scripts -> Frontend_Start.",
        "de": "Autostart ab dem nächsten Neustart aus. Starten geht weiter über OSD -> Scripts -> Frontend_Start."},
    "sys_autostart_failed": {
        "en": "Could not write user-startup.sh - autostart unchanged.",
        "de": "user-startup.sh nicht beschreibbar - Autostart unverändert."},
    # NEUES FEATURE (Nutzerwunsch: "dass jeder wirklich das angezeigt
    # bekommt, was er auch in seinen ROM-Ordnern sieht"). Die Zeilen
    # nennen bewusst, WAS gefiltert wird - "Filter an/aus" allein sagt
    # niemandem, welche Dateien dann fehlen. Genau diese Unsichtbarkeit
    # war das eigentliche Problem.
    "sys_rom_filter_on": {
        "en": "Hide beta, demo, Japan-only: ON",
        "de": "Beta, Demo, Nur-Japan ausblenden: AN"},
    "sys_rom_filter_off": {
        "en": "Hide beta, demo, Japan-only: OFF",
        "de": "Beta, Demo, Nur-Japan ausblenden: AUS"},
    "sys_rom_filter_changed": {
        "en": "Filter changed - reading the game list again now.",
        "de": "Filter geändert - die Spieleliste wird jetzt neu eingelesen."},
    # NEU (Build 156): Ordner, in denen genau ein Spiel liegt, werden
    # aufgeloest. Der Text nennt bewusst den Grund und nicht nur den
    # Schalter - "Einzelordner auflösen" allein sagt niemandem, warum
    # er das wollen sollte.
    # NEU (Build 171): das eigene Farbschema. Der Menuepunkt sagt
    # ausdruecklich, WO die Datei liegt - wer die Farben feiner
    # einstellen will, bearbeitet sie direkt, bis der Editor da ist.
    "sys_theme_eigen_speichern": {
        "en": "Save colours as your own scheme",
        "de": "Farben als eigenes Schema speichern"},
    "sys_theme_eigen_gespeichert": {
        "en": "Saved as your own scheme and activated. The colours are "
              "in frontend/theme_eigen.json.",
        "de": "Als eigenes Schema gespeichert und aktiviert. Die Farben "
              "stehen in frontend/theme_eigen.json."},
    "sys_theme_eigen_fehler": {
        "en": "Could not save the colour scheme.",
        "de": "Das Farbschema liess sich nicht speichern."},
    # NEU (Build 172): der Farbschema-Editor.
    "theme_edit_titel": {
        "en": "Your own colour scheme", "de": "Eigenes Farbschema"},
    "theme_edit_grundlage": {
        "en": "Based on: %s", "de": "Grundlage: %s"},
    "theme_edit_C_BG": {"en": "Background", "de": "Hintergrund"},
    "theme_edit_C_PANEL": {"en": "Cards and boxes",
                           "de": "Karten und Kaesten"},
    "theme_edit_C_TEXT": {"en": "Text", "de": "Schrift"},
    "theme_edit_C_DIM": {"en": "Secondary text", "de": "Nebentext"},
    "theme_edit_C_TITLE": {"en": "Titles", "de": "Titel"},
    "theme_edit_C_ACCENT": {"en": "Highlight", "de": "Akzent"},
    "theme_edit_mono": {
        "en": "Blend system colours towards the highlight",
        "de": "Systemfarben zum Akzent hin abmischen"},
    "theme_edit_ja": {"en": "yes", "de": "ja"},
    "theme_edit_nein": {"en": "no", "de": "nein"},
    "theme_edit_speichern": {
        "en": "Save and activate", "de": "Speichern und aktivieren"},
    "theme_edit_vorschau": {"en": "Preview", "de": "Vorschau"},
    "theme_edit_v_titel": {"en": "Super Game Boy", "de": "Super Game Boy"},
    "theme_edit_v_zeile": {"en": "Another game", "de": "Noch ein Spiel"},
    "theme_edit_v_dim": {"en": "1992 - Platform - 2 players",
                         "de": "1992 - Platform - 2 Spieler"},
    "theme_edit_hinweis": {
        "en": "Up/Down: row - Left/Right: change - Enter: next of R/G/B "
              "- ESC: leave without saving",
        "de": "Hoch/Runter: Zeile - Links/Rechts: aendern - Enter: "
              "naechstes von R/G/B - ESC: ohne Speichern zurueck"},
    "theme_edit_gespeichert": {
        "en": "Colour scheme saved and activated.",
        "de": "Farbschema gespeichert und aktiviert."},
    "sys_theme_eigen_bearbeiten": {
        "en": "Edit your own colour scheme",
        "de": "Eigenes Farbschema bearbeiten"},
    # NEU (Build 174): Core-Verwaltung.
    # NEU (Build 175): scharf verkleinern. Der Text sagt, WOFUER es
    # gedacht ist - auf einer Roehre ist hart oft das bessere Bild,
    # auf HDMI meistens nicht.
    # Build 211: das MiSTer-OSD laesst sich nicht von uns aus oeffnen -
    # belegt durch das Exit-Log des Nutzers (dreimal F12 eingespeist,
    # dreimal MiSTers Last bei 6-7 %). Statt einzufrieren sagt das
    # Frontend jetzt, welche Taste hilft.
    # Build 459: die Tafel am Ende eines Skripts, siehe _skript_tafel()
    "skript_fertig": {
        "en": "Script finished - press any key",
        "de": "Skript fertig - Taste drücken"},
    "skript_fehler": {
        "en": "Script ended with an error (code %s) - press any key",
        "de": "Skript mit Fehler beendet (Code %s) - Taste drücken"},
    "osd_kam_nicht": {
        "en": "The MiSTer menu did not open. Please press F12 on the "
              "keyboard - injected keys do not reach MiSTer on this "
              "device.",
        "de": "Das MiSTer-Menue hat sich nicht geoeffnet. Bitte F12 auf "
              "der Tastatur druecken - eingespeiste Tasten erreichen "
              "MiSTer auf diesem Geraet nicht."},
    "sys_scharf_on": {
        "en": "Shrink covers: sharp",
        "de": "Cover verkleinern: scharf"},
    "sys_scharf_off": {
        "en": "Shrink covers: soft",
        "de": "Cover verkleinern: weich"},
    "sys_scharf_changed": {
        "en": "Changed. Thumbnails are recomputed as you browse - the "
              "old ones stay, so switching back is instant.",
        "de": "Geändert. Die Miniaturen werden beim Blättern neu "
              "gerechnet - die alten bleiben liegen, zurückschalten "
              "geht also sofort."},
    "sys_schrift": {
        "en": "Font: %s",
        "de": "Schrift: %s"},
    "sys_schrift_eigen": {
        "en": "Dragend's own",
        "de": "eigene"},
    "sys_schrift_osd": {
        "en": "like the MiSTer OSD",
        "de": "wie im MiSTer-OSD"},
    "sys_schrift_changed": {
        "en": "Font changed. Accented characters keep coming from "
              "Dragend's own font - a MiSTer .pf file has 96 characters "
              "and ends at 'z'.",
        "de": "Schrift geändert. Umlaute kommen weiterhin aus der "
              "eigenen Schrift - eine MiSTer-.pf-Datei hat 96 Zeichen "
              "und endet beim 'z'."},
    "sys_schrift_keine": {
        "en": "No fonts found in /media/fat/font - MiSTer brings its "
              "own, and whatever is there can be picked here.",
        "de": "Keine Schriften in /media/fat/font gefunden - MiSTer "
              "bringt eigene mit, und was dort liegt, steht hier zur "
              "Wahl."},
    "sys_maske": {
        "en": "Shadow mask: %s",
        "de": "Lochmaske: %s"},
    "sys_maske_aus": {"en": "off", "de": "aus"},
    "sys_maske_keine": {"en": "none chosen", "de": "keine gewählt"},
    "sys_fein_an": {"en": "Fine details: ON", "de": "Feinheiten: AN"},
    "sys_fein_aus": {"en": "Fine details: OFF", "de": "Feinheiten: AUS"},
    "sys_fein_changed": {
        "en": "Fine details switched. They are drawn with the page, not "
              "with every scroll step.",
        "de": "Feinheiten umgeschaltet. Sie werden mit der Seite "
              "gezeichnet, nicht bei jedem Scrollschritt."},
    "sys_hg": {"en": "Background: %s", "de": "Hintergrundbild: %s"},
    "sys_hg_aus": {"en": "off", "de": "aus"},
    "sys_hg_keiner": {"en": "none chosen", "de": "keines gewählt"},
    "hg_titel": {"en": "Background image", "de": "Hintergrundbild"},
    "hg_keiner": {"en": "none (plain colour)",
                  "de": "keines (einfarbig)"},
    "hg_dim": {"en": "Darken", "de": "Abdunkeln"},
    "hg_an": {"en": "Background: ON", "de": "Hintergrund: AN"},
    "hg_aus": {"en": "Background: OFF", "de": "Hintergrund: AUS"},
    "hg_hinweis": {
        "en": "up/down choose, OK opens/takes, back one level up, "
              "left/right on/off",
        "de": "hoch/runter waehlen, OK oeffnet/uebernimmt, Zurueck eine "
              "Ebene hoch, links/rechts an/aus"},
    "hg_leer": {
        "en": "No images found in %s - put your own .png or .jpg there, "
              "Dragend ships none.",
        "de": "Keine Bilder in %s gefunden - lege eigene .png oder .jpg "
              "hinein, Dragend liefert keine mit."},
    "hg_gewaehlt": {
        "en": "Background: %s. It costs nothing while drawing - the "
              "screen is copied from a template either way.",
        "de": "Hintergrundbild: %s. Es kostet beim Zeichnen nichts - "
              "der Hintergrund wird ohnehin aus einer Vorlage kopiert."},
    "hg_keiner_gewaehlt": {
        "en": "Background image off.",
        "de": "Hintergrundbild aus."},
    "schriften_titel": {"en": "Font", "de": "Schrift"},
    "schriften_probe": {
        "en": "0O 1lI 8B 5S  Gg Qq  123 ABC abc",
        "de": "0O 1lI 8B 5S  Gg Qq  123 ABC abc"},
    "schriften_hinweis": {
        "en": "up/down choose, OK opens/takes, back one level up",
        "de": "hoch/runter waehlen, OK oeffnet/uebernimmt, Zurueck eine "
              "Ebene hoch"},
    "masken_titel": {"en": "Shadow mask", "de": "Lochmaske"},
    "masken_keine": {"en": "none", "de": "keine"},
    "masken_zurueck": {"en": "back", "de": "zurueck"},
    "masken_modus": {"en": "Mode", "de": "Modus"},
    "masken_modus_1x": {"en": "1x", "de": "1x"},
    "masken_modus_2x": {"en": "2x", "de": "2x"},
    "masken_modus_1x_gedreht": {"en": "1x rotated", "de": "1x gedreht"},
    "masken_modus_2x_gedreht": {"en": "2x rotated", "de": "2x gedreht"},
    "masken_presets": {
        "en": "MiSTer presets (recommended)",
        "de": "MiSTer-Presets (Empfehlungen)"},
    "masken_wurzel": {"en": "all folders", "de": "alle Ordner"},
    "masken_an": {"en": "Effect: ON", "de": "Effekt: AN"},
    "masken_aus": {"en": "Effect: OFF", "de": "Effekt: AUS"},
    "masken_hinweis": {
        "en": "up/down choose, OK opens/takes, back one level up, "
              "left/right on/off (mode on its own line)",
        "de": "hoch/runter waehlen, OK oeffnet/uebernimmt, Zurueck eine "
              "Ebene hoch, links/rechts an/aus (Modus in seiner Zeile)"},
    "masken_leer": {
        "en": "No shadow masks found in /media/fat/Shadow_Masks - MiSTer "
              "brings its own, install them with update_all.",
        "de": "Keine Lochmasken in /media/fat/Shadow_Masks gefunden - "
              "MiSTer bringt eigene mit, zu holen ueber update_all."},
    "masken_gewaehlt": {
        "en": "Shadow mask: %s. It is applied to Dragend's own picture, "
              "not to the games.",
        "de": "Lochmaske: %s. Sie liegt auf Dragends eigenem Bild, nicht "
              "auf den Spielen."},
    "masken_keine_gewaehlt": {
        "en": "Shadow mask off.",
        "de": "Lochmaske aus."},
    # Build 250: die Hauptseite selbst einrichten.
    # Build 250: eigener Name fuer eine gemerkte Filter-Kategorie.
    "filter_merken_name": {
        "en": "...or under a name of your own",
        "de": "...oder mit eigenem Namen merken"},
    "filter_umbenennen": {
        "en": "Rename this category",
        "de": "Diese Kategorie umbenennen"},
    "filter_name_titel": {
        "en": "A name for this category",
        "de": "Ein Name fuer diese Kategorie"},
    "filter_umbenannt": {"en": "Category renamed.",
                         "de": "Kategorie umbenannt."},
    "filter_name_belegt": {
        "en": "That name is already taken - the old one stays.",
        "de": "Der Name ist schon vergeben - der alte bleibt."},
    # Build 250: was update_all geaendert hat.
    "sys_core_neu": {
        "en": "Core updates: what is new (%d)",
        "de": "Core-Updates: was ist neu (%d)"},
    "core_neu_titel": {"en": "What update_all changed",
                       "de": "Was update_all geaendert hat"},
    "core_neu_gruppe_neu": {"en": "New (%d)", "de": "Neu (%d)"},
    "core_neu_gruppe_weg": {"en": "Gone (%d)", "de": "Weg (%d)"},
    "core_neu_gruppe_aktualisiert": {"en": "Updated (%d)",
                                     "de": "Aktualisiert (%d)"},
    "core_neu_von": {"en": "%d-%d of %d", "de": "%d-%d von %d"},
    "core_neu_hinweis": {
        "en": "Up/Down scrolls - any other key goes back. Compared is "
              "the card with itself, before and after the run.",
        "de": "Hoch/Runter blaettert - jede andere Taste geht zurueck. "
              "Verglichen wird die Karte mit sich selbst, vor und nach "
              "dem Lauf."},
    "core_neu_nichts": {
        "en": "No core files changed.",
        "de": "Keine Core-Dateien haben sich geaendert."},
    # Build 251: Zaparoo (NFC-Tags).
    # Build 251: gezielter Nachscan nach einer Speicher-Aenderung.
    "sys_nachscan": {
        "en": "Rescan only what changed (%s: %s)",
        "de": "Nur Geändertes nachlesen (%s: %s)"},
    "sys_nachscan_rom": {
        "en": "Rescan only what changed (%s)",
        "de": "Nur Geändertes nachlesen (%s)"},
    "nachscan_laeuft": {"en": "Rescanning what changed ...",
                        "de": "Lese das Geaenderte nach ..."},
    "nachscan_fertig": {"en": "Rescan done.",
                        "de": "Nachlesen fertig."},
    "medium_usb": {"en": "USB", "de": "USB"},
    "medium_netz": {"en": "network drive", "de": "Netzlaufwerk"},
    "medium_karte": {"en": "card", "de": "Karte"},
    "medium_unbekannt": {"en": "storage", "de": "Speicher"},
    "sys_zaparoo": {
        "en": "Zaparoo (NFC tags): %s",
        "de": "Zaparoo (NFC-Tags): %s"},
    "sys_zaparoo_fehlt": {
        "en": "Zaparoo (NFC tags): not installed",
        "de": "Zaparoo (NFC-Tags): nicht installiert"},
    "zaparoo_titel": {"en": "Zaparoo (NFC tags)",
                      "de": "Zaparoo (NFC-Tags)"},
    "zaparoo_installiert": {"en": "Script found.",
                            "de": "Skript gefunden."},
    "zaparoo_dienst_an": {
        "en": "Service entered in user-startup.sh",
        "de": "Dienst in user-startup.sh eingetragen"},
    "zaparoo_dienst_aus": {
        "en": "Service not entered - start the script once and let it "
              "set itself up",
        "de": "Dienst nicht eingetragen - Skript einmal starten und "
              "einrichten lassen"},
    "zaparoo_laeuft": {"en": "Running", "de": "Laeuft"},
    "zaparoo_laeuft_nicht": {"en": "Not running", "de": "Laeuft nicht"},
    "zaparoo_tags": {"en": "%d mapping files (at least)",
                     "de": "%d Zuordnungsdateien (mindestens)"},
    "zaparoo_spiele": {"en": "Recently played - pick one for a tag:",
                       "de": "Zuletzt gespielt - eines fuer einen Tag:"},
    "zaparoo_befehl": {"en": "Write this on the tag:",
                       "de": "Das hier auf den Tag schreiben:"},
    "zaparoo_keine_spiele": {
        "en": "Nothing played yet - start a game, then its command "
              "appears here.",
        "de": "Noch nichts gespielt - starte ein Spiel, dann steht "
              "hier sein Befehl."},
    "zaparoo_fehlt": {
        "en": "Zaparoo is not installed. It is a separate project that "
              "reads NFC tags on the MiSTer and starts the game written "
              "on them. Get it from zaparoo.org and put zaparoo.sh in "
              "Scripts/.",
        "de": "Zaparoo ist nicht installiert. Es ist ein eigenes "
              "Projekt, das am MiSTer NFC-Tags liest und das Spiel "
              "startet, das darauf steht. Bei zaparoo.org holen und "
              "zaparoo.sh nach Scripts/ legen."},
    "zaparoo_hinweis": {
        "en": "Up/Down picks a game - Enter starts the Zaparoo script - "
              "ESC: back. Nothing is written to Zaparoo's own folder.",
        "de": "Hoch/Runter waehlt ein Spiel - Enter startet das "
              "Zaparoo-Skript - ESC: zurueck. In Zaparoos eigenen "
              "Ordner wird nichts geschrieben."},
    "zaparoo_hinweis_fehlt": {
        "en": "ESC: back.",
        "de": "ESC: zurueck."},
    "sys_hauptseite": {
        "en": "Order and hide categories",
        "de": "Kategorien sortieren und ausblenden"},
    "hauptseite_titel": {"en": "Home page", "de": "Hauptseite"},
    "hauptseite_an": {"en": "shown", "de": "an"},
    "hauptseite_aus": {"en": "hidden", "de": "aus"},
    "hauptseite_anzahl": {"en": "%d of %d shown",
                          "de": "%d von %d sichtbar"},
    "hauptseite_hinweis": {
        "en": "Enter: pick up an entry to move it - Left/Right: show or "
              "hide - ESC: save. System always stays, at the end.",
        "de": "Enter: Eintrag aufnehmen und verschieben - Links/Rechts: "
              "ein/aus - ESC: speichern. System bleibt immer, zuletzt."},
    "hauptseite_hinweis_griff": {
        "en": "Entry picked up - Up/Down moves it, Enter puts it down.",
        "de": "Eintrag aufgenommen - Hoch/Runter verschiebt ihn, Enter "
              "legt ihn ab."},
    "hauptseite_gespeichert": {"en": "Home page saved.",
                               "de": "Hauptseite gespeichert."},
    "hauptseite_leer": {
        "en": "There is nothing to arrange yet - the game list has not "
              "been read in.",
        "de": "Hier gibt es noch nichts zu ordnen - die Spieleliste ist "
              "nicht eingelesen."},
    "sys_cores": {
        "en": "Choose the core per system",
        "de": "Core je System wählen"},
    "cores_titel": {"en": "Cores", "de": "Cores"},
    # Build 318: der Coverflow ist eine eigene ANSICHT geworden -
    # der Name steht deshalb bei den Ansichten und nicht mehr bei
    # einem eigenen Schalter. Die Schluessel sys_galerie_stil und
    # galerie_stil_* sind ersatzlos entfallen.
    "ansicht_coverflow": {
        "en": "coverflow (HDMI)", "de": "Coverflow (HDMI)"},
    # Build 316: die drei neuen Hauptseiten sind ANSICHTEN geworden
    # (siehe ANSICHTEN_HAUPT in fe/settings.py) - die Namen stehen
    # deshalb bei den Ansichten, nicht bei einem eigenen Schalter.
    "ansicht_kachelwand": {
        "en": "tile wall (HDMI)", "de": "Kachelwand (HDMI)"},
    "ansicht_dashboard": {
        "en": "dashboard (HDMI)", "de": "Dashboard (HDMI)"},
    "ansicht_karussell": {
        "en": "carousel (HDMI)", "de": "Karussell (HDMI)"},
    "dash_eintraege": {"en": "entries", "de": "Einträge"},
    "dash_ordner": {"en": "folders", "de": "Ordner"},
    "dash_favoriten": {"en": "favorites", "de": "Favoriten"},
    "dash_anteil": {
        "en": "share of the largest category",
        "de": "Anteil an der größten Kategorie"},
    # Build 315: die Netplay-Fassung als dritte Moeglichkeit in der
    # Core-Auswahl. Siehe draw_core_choice_screen() in frontend.py und
    # netplay_fassungen() in fe/cores.py.
    "core_choice_netplay": {
        "en": "Netplay core", "de": "Netplay-Core"},
    # Build 312: die Core-Auswahl zeigt jetzt ALLE Systeme und laesst
    # sich filtern. Siehe cores_bildschirm() in frontend.py.
    "cores_ra": {"en": "[RA]", "de": "[RA]"},
    "cores_kein_core": {
        "en": "no core on the card", "de": "kein Core auf der Karte"},
    "cores_filter_alle": {"en": "all", "de": "alle"},
    "cores_filter_waehlbar": {
        "en": "several builds", "de": "mehrere Fassungen"},
    "cores_filter_ohne": {"en": "without core", "de": "ohne Core"},
    "cores_fuss": {
        "en": "%s: %d of %d systems  -  %d with several builds, "
              "%d without core",
        "de": "%s: %d von %d Systemen  -  %d mit mehreren Fassungen, "
              "%d ohne Core"},
    # Build 311: der Steckbrief eines Spiels. Siehe
    # spiel_info_bildschirm() in frontend.py - keine neue Quelle, nur
    # eine Seite, die zusammenlegt, was ohnehin da ist.
    "ctx_spiel_info": {
        "en": "Game info", "de": "Spiel-Infos"},
    "info_kein_spiel": {
        "en": "Only games have an info page",
        "de": "Eine Infoseite gibt es nur zu Spielen"},
    "info_jahr": {"en": "Year", "de": "Jahr"},
    "info_genre": {"en": "Genre", "de": "Genre"},
    "info_entwickler": {"en": "Developer", "de": "Entwickler"},
    "info_spieler": {"en": "Players", "de": "Spieler"},
    "info_spieler_kurz": {"en": "%s players", "de": "%s Spieler"},
    "info_spielzeit": {"en": "Play time", "de": "Spielzeit"},
    "info_starts": {"en": "Launches", "de": "Starts"},
    "info_system": {"en": "System", "de": "System"},
    "info_core": {"en": "Starts with", "de": "Startet mit"},
    "info_datei": {"en": "File", "de": "Datei"},
    "info_marken": {"en": "Marked", "de": "Markiert"},
    "info_favorit": {"en": "favourite", "de": "Favorit"},
    "info_durchgespielt": {"en": "completed", "de": "durchgespielt"},
    "info_anleitung": {"en": "manual", "de": "Anleitung"},
    "info_unbekannt": {"en": "unknown", "de": "unbekannt"},
    # Build 310: eine Core-Fassung fuer GENAU EIN Spiel. Siehe
    # core_spiel_bildschirm() in frontend.py und den Kopf von
    # fe/cores.py - der Schluessel ist der ROM-Pfad, nicht der Name.
    "ctx_core_spiel": {
        "en": "Core build for this game...",
        "de": "Core-Fassung fuer dieses Spiel..."},
    "corespiel_titel": {
        "en": "Core build for: %s",
        "de": "Core-Fassung fuer: %s"},
    "corespiel_auto": {
        "en": "automatic (system choice) - %s",
        "de": "automatisch (Wahl des Systems) - %s"},
    "corespiel_leer": {
        "en": "Only one build of this core is on the card.",
        "de": "Von diesem Core liegt nur eine Fassung auf der Karte."},
    "corespiel_gesetzt": {
        "en": "This game now starts with %s",
        "de": "Dieses Spiel startet jetzt mit %s"},
    "corespiel_auto_gesetzt": {
        "en": "This game follows the system choice again",
        "de": "Dieses Spiel folgt wieder der Wahl des Systems"},
    "corespiel_fehler": {
        "en": "The choice could not be saved",
        "de": "Die Wahl konnte nicht gespeichert werden"},
    # Build 470: sofort weiterspielen (fe/stelle.py)
    "sys_stelle_an": {"en": "Remember where you stopped: ON",
                      "de": "Stelle im Spiel merken: AN"},
    "sys_stelle_aus": {"en": "Remember where you stopped: OFF",
                       "de": "Stelle im Spiel merken: AUS"},
    "stelle_titel": {"en": "Continue: %s", "de": "Weiterspielen: %s"},
    "stelle_weiter": {"en": "Continue", "de": "Weiterspielen"},
    "stelle_ohne_ra": {"en": "Continue without achievements",
                       "de": "Weiterspielen ohne Erfolge"},
    "stelle_neu": {"en": "Start over", "de": "Neu starten"},
    # Zusammen hoechstens drei Zeilen auf der Roehre (rund 34 Zeichen)
    "stelle_vom": {"en": "Saved on %s.", "de": "Gemerkt am %s."},
    "stelle_datum": {"en": "%Y-%m-%d, %H:%M", "de": "%d.%m.%Y, %H:%M"},
    "stelle_hardcore": {
        "en": "Hardcore mode does not allow it with achievements.",
        "de": "Mit Erfolgen erlaubt es der Hardcore-Modus nicht."},
    "stelle_veraltet": {
        "en": "Careful: your normal save game is newer.",
        "de": "Achtung: Dein normaler Spielstand ist neuer."},
    # Je Seite zusammen hoechstens fuenf Zeilen auf der Roehre
    "stelle_nicht_titel": {"en": "Spot not remembered",
                           "de": "Stelle nicht gemerkt"},
    "stelle_nicht_neustart_1": {
        "en": "The picture was blank. Many games restart on "
              "L+R+Select+Start.",
        "de": "Das Bild war leer. Viele Spiele starten bei "
              "L+R+Select+Start neu."},
    "stelle_nicht_neustart_2": {
        "en": "Remedy: System > Input & language > Exit on the pad: L+R+L2+R2.",
        "de": "Abhilfe: System > Eingabe & Sprache > Ausstieg am Pad: L+R+L2+R2."},
    "stelle_nicht_platz_1": {
        "en": "Your own savestate is in slot 4. Dragend does not touch it.",
        "de": "Auf Platz 4 liegt ein Savestate von dir. Dragend rührt ihn "
              "nicht an."},
    "stelle_nicht_platz_2": {
        "en": "If you do not need it, delete it in savestates/.",
        "de": "Brauchst du ihn nicht mehr, lösche ihn unter savestates/."},
    "ctx_stelle_weg": {"en": "Delete remembered spot...",
                       "de": "Gemerkte Stelle löschen..."},
    "stelle_weg_text": {
        "en": "Only Dragend's savestate is deleted, your save games stay.",
        "de": "Nur Dragends Savestate geht weg, deine Spielstände "
              "bleiben."},
    "stelle_weg_ja": {"en": "Delete", "de": "Löschen"},
    "stelle_weg_nein": {"en": "Back", "de": "Zurück"},
    "stelle_ist_weg": {"en": "The remembered spot is deleted.",
                       "de": "Die gemerkte Stelle ist gelöscht."},
    "info_stelle": {"en": "Spot", "de": "Stelle"},
    "info_stelle_da": {"en": "remembered", "de": "gemerkt"},
    "info_stelle_belegt": {"en": "slot 4 is taken",
                           "de": "Platz 4 ist belegt"},
    # Build 469: eigene Tasten und Einstellungen je Spiel (fe/eigen.py)
    "ctx_eigen_aus": {
        "en": "Own settings...",
        "de": "Eigene Einstellungen..."},
    "ctx_eigen_an": {
        "en": "Own settings: ON...",
        "de": "Eigene Einstellungen: AN..."},
    "eigen_titel": {"en": "Own settings: %s",
                    "de": "Eigene Einstellungen: %s"},
    # Beide hoechstens zwei Zeilen auf der Roehre (rund 34 Zeichen je Zeile)
    "eigen_text_aus": {
        "en": "Applies to this game only. Save games and achievements stay.",
        "de": "Gilt nur für dieses Spiel. Spielstände und Erfolge bleiben."},
    "eigen_text_an": {
        "en": "The core's settings then apply again. Nothing is deleted.",
        "de": "Danach gelten wieder die des Cores. Gelöscht wird nichts."},
    "eigen_einschalten": {"en": "Switch on", "de": "Einschalten"},
    "eigen_ausschalten": {"en": "Switch off", "de": "Ausschalten"},
    "eigen_zurueck": {"en": "Back", "de": "Zurück"},
    # Zusammen hoechstens fuenf Zeilen auf der Roehre
    "eigen_so_1": {
        "en": "In the game press F12 or the OSD button, change things, save.",
        "de": "Im Spiel F12 oder OSD-Taste drücken, einstellen, speichern."},
    "eigen_so_2": {
        "en": "The core's settings are the starting point. Only buttons "
              "have to be defined anew.",
        "de": "Die Einstellungen des Cores sind die Vorlage. Nur Tasten "
              "legst du neu fest."},
    "eigen_ist_aus": {
        "en": "This game uses the core's settings again.",
        "de": "Dieses Spiel nimmt wieder die Einstellungen des Cores."},
    "eigen_fehler": {
        "en": "Could not be saved",
        "de": "Konnte nicht gespeichert werden"},
    "info_optionen": {"en": "Settings", "de": "Optionen"},
    "info_eigen": {"en": "own", "de": "eigene"},
    "sys_eigen_liste": {"en": "Games with own settings (%d)",
                        "de": "Spiele mit eigenen Einstellungen (%d)"},
    "eigen_liste_titel": {"en": "Games with own settings",
                          "de": "Spiele mit eigenen Einstellungen"},
    "eigen_liste_leer": {
        "en": "No game has its own settings yet. Select a game, open the "
              "context menu (X or F1) and choose \"Own "
              "settings\".",
        "de": "Noch hat kein Spiel eigene Einstellungen. Markiere ein "
              "Spiel, öffne das Kontextmenü (X oder F1) und wähle „Eigene "
              "Einstellungen“."},
    # Build 309: die Core-Uebersicht. Siehe
    # core_uebersicht_bildschirm() in frontend.py - was dort NICHT
    # steht ("Update verfuegbar"), steht auch hier nicht.
    "sys_core_uebersicht": {"en": "Core overview", "de": "Core-Übersicht"},
    "coreueb_titel": {"en": "Core overview", "de": "Core-Uebersicht"},
    "coreueb_bestand": {
        "en": "%d cores on the card",
        "de": "%d Cores auf der Karte"},
    "coreueb_leer": {
        "en": "No cores found in the core folders.",
        "de": "In den Core-Ordnern liegt kein einziger Core."},
    "coreueb_ohne_datum": {"en": "no date", "de": "ohne Datum"},
    "coreueb_sort_alter": {"en": "by age", "de": "nach Alter"},
    "coreueb_sort_name": {"en": "by name", "de": "nach Name"},
    "coreueb_sort_ordner": {"en": "by folder", "de": "nach Ordner"},
    "coreueb_fuss": {
        "en": "%d-%d of %d  -  sorted %s",
        "de": "%d-%d von %d  -  sortiert %s"},
    "coreueb_hinweis": {
        "en": "OK switches the sorting, left/right pages, any other "
              "button goes back. The date comes from the file name on "
              "your card - this page says nothing about what is "
              "available online.",
        "de": "OK wechselt die Sortierung, links/rechts blaettert "
              "seitenweise, jede andere Taste geht zurueck. Das Datum "
              "steht im Dateinamen auf deiner Karte - diese Seite sagt "
              "nichts darueber, was es im Netz gibt."},
    "heute": {"en": "today", "de": "heute"},
    "vor_tagen": {"en": "%d days ago", "de": "vor %d Tagen"},
    # Build 478: der Schalter fuer das Dragend-OSD
    "sys_osd_beta_fehlt": {"en": "Dragend OSD (beta): OFF",
                           "de": "Dragend-OSD (Beta): AUS"},
    "sys_osd_beta_aus": {"en": "Dragend OSD (beta): OFF",
                         "de": "Dragend-OSD (Beta): AUS"},
    "sys_osd_beta_an": {"en": "Dragend OSD (beta): ON",
                        "de": "Dragend-OSD (Beta): AN"},
    "sys_osd_beta_neuer": {
        "en": "Dragend OSD (beta): ON (MiSTer is newer)",
        "de": "Dragend-OSD (Beta): AN (MiSTer ist neuer)"},
    "osd_beta_titel": {"en": "Dragend OSD (beta)",
                       "de": "Dragend-OSD (Beta)"},
    "osd_beta_was": {
        "en": "Dragend replaces the MiSTer menu, and HDMI and a CRT can run "
              "at the same time. The original stays on the card and takes "
              "over if something goes wrong.",
        "de": "Dragend ersetzt das MiSTer-Menü, HDMI und Röhre können "
              "gleichzeitig laufen. Das Original bleibt auf der Karte und "
              "springt ein, wenn etwas schiefgeht."},
    "osd_beta_laden": {
        "en": "Setting it up needs the internet: Dragend installs its newest "
              "version, then the MiSTer restarts.",
        "de": "Zum Einrichten ist Internet nötig: Dragend installiert seine "
              "neueste Fassung, danach startet der MiSTer neu."},
    "osd_beta_kurz": {
        "en": "Dragend restarts briefly for this.",
        "de": "Dragend startet dafür kurz neu."},
    "osd_beta_lassen": {"en": "Change nothing", "de": "Nichts ändern"},
    "osd_beta_einrichten": {"en": "Set up and switch on",
                            "de": "Einrichten und einschalten"},
    "osd_beta_einschalten": {"en": "Switch on", "de": "Einschalten"},
    "osd_beta_ausschalten": {"en": "Switch off", "de": "Ausschalten"},
    "osd_beta_nur_jetzt": {"en": "Off until the next power-on",
                           "de": "Aus bis zum nächsten Einschalten"},
    "osd_beta_neustart": {
        "en": "One moment, Dragend restarts ...",
        "de": "Einen Moment, Dragend startet kurz neu ..."},
    "osd_beta_fehler": {
        "en": "Switching failed, nothing changed",
        "de": "Umschalten ging nicht, alles bleibt wie es war"},
    "osd_beta_installer": {
        "en": "Frontend_Install.sh is missing in Scripts",
        "de": "Frontend_Install.sh fehlt in Scripts"},
    "sys_update_all": {"en": "Run update_all", "de": "update_all ausführen"},
    "sys_update_all_fehlt": {
        "en": "update_all: not installed",
        "de": "update_all: nicht installiert"},
    "sys_update_all_lauf": {
        "en": "update_all, last run: %s",
        "de": "update_all, letzter Lauf: %s"},
    "mount_neu": {
        "en": "Storage changed (%s). Reload the game list to see new "
              "games.",
        "de": "Speicher geaendert (%s). Spieleliste neu einlesen, damit "
              "neue Spiele erscheinen."},
    "cores_leer": {
        "en": "No cores with several versions found. Nothing to choose "
              "here - MiSTer then uses the one that is installed.",
        "de": "Keine Cores mit mehreren Fassungen gefunden. Hier gibt es "
              "nichts zu waehlen - MiSTer nimmt dann den, der da ist."},
    "cores_automatisch": {"en": "automatic", "de": "automatisch"},
    "cores_fehlt": {"en": "chosen version is gone - automatic",
                    "de": "gewaehlte Fassung fehlt - automatisch"},
    "cores_hinweis": {
        "en": "Left/Right: pick a build - Filter: switch list - ESC: "
              "back. A chosen build only applies while its file exists.",
        "de": "Links/Rechts: Fassung waehlen - Filter: Liste "
              "umschalten - ESC: zurueck. Eine gewaehlte Fassung gilt "
              "nur, solange ihre Datei da ist."},
    "cores_gespeichert": {"en": "Core selection saved.",
                          "de": "Core-Auswahl gespeichert."},
    "sys_einzelordner_on": {
        "en": "Folders with one game: as a game",
        "de": "Ordner mit einem Spiel: als Spiel"},
    "sys_einzelordner_off": {
        "en": "Folders with one game: as a folder",
        "de": "Ordner mit einem Spiel: als Ordner"},
    "sys_einzelordner_changed": {
        "en": "Changed - reading the game list again now.",
        "de": "Geändert - die Spieleliste wird jetzt neu eingelesen."},
    # NEU (Build 73): Cover-Miniaturen einmalig vorberechnen. Die Texte
    # sagen bewusst, WAS das bringt und WAS es kostet - ein Vorgang, der
    # Minuten dauern kann, darf nicht als harmloser Schalter aussehen.
    # --- Build 379: Arcade, eine Zeile je Spiel ---
    "arcade_version_titel": {"en": "%s - which version?",
                             "de": "%s - welche Version?"},
    # --- Build 387: Verwaltung im Browser (fe/verwaltung.py) ---
    "sys_verwaltung_an": {"en": "Browser management: ON - %s",
                          "de": "Verwaltung im Browser: AN – %s"},
    "sys_verwaltung_aus": {"en": "Browser management: OFF",
                           "de": "Verwaltung im Browser: AUS"},
    "sys_verwaltung_pin": {"en": "Browser PIN: %s", "de": "Browser-PIN: %s"},
    "sys_verwaltung_pin_aus": {
        "en": "Browser PIN: OFF",
        "de": "Browser-PIN: AUS"},
    "sys_pakete": {"en": "Layout packages: pick a ready-made look",
                   "de": "Layout-Pakete: fertiges Aussehen wählen"},
    "pakete_zeile": {
        "en": "%d/%d %s - games: %s\nLeft/Right: switch - A: take it - B: back",
        "de": "%d/%d %s – Spiele: %s\nLinks/Rechts: wechseln – A: nehmen – B: zurück"},
    "paket_bisher": {"en": "My own look", "de": "Mein Aussehen"},
    "paket_klassisch": {"en": "Dragend Classic", "de": "Dragend klassisch"},
    "paket_kacheln": {"en": "Tile Wall", "de": "Kachelwand"},
    "paket_kino": {"en": "Cinema", "de": "Kino"},
    "paket_spielhalle": {"en": "Arcade Hall", "de": "Spielhalle"},
    "paket_papier": {"en": "Magazine", "de": "Spieleheft"},
    "paket_handheld": {"en": "Handheld", "de": "Handheld"},
    "paket_terminal": {"en": "Terminal", "de": "Terminal"},
    "sys_handy": {"en": "Phone page: search and start games",
                  "de": "Handy-Seite: Spiele suchen und starten"},
    "handy_titel": {"en": "Phone page", "de": "Handy-Seite"},
    "handy_scannen": {
        "en": "Scan this with your phone's camera, or type the address.",
        "de": "Mit der Kamera des Handys scannen oder die Adresse eintippen."},
    "handy_netz": {"en": "The phone must be in the same home network.",
                   "de": "Das Handy muss im selben Heimnetz sein."},
    "handy_pin": {"en": "PIN: %s", "de": "PIN: %s"},
    "handy_ohne_pin": {
        "en": "No PIN is set. Anyone in your home network can use the page.",
        "de": "Keine PIN gesetzt. Jeder im Heimnetz kann die Seite benutzen."},
    "handy_kein_netz": {
        "en": "The MiSTer is not connected to a network.",
        "de": "Der MiSTer ist mit keinem Netz verbunden."},
    "handy_aus": {
        "en": "The phone page is part of the browser management, and that is "
              "switched off. It is only reachable from your home network.",
        "de": "Die Handy-Seite gehört zur Verwaltung im Browser, und die ist "
              "ausgeschaltet. Erreichbar ist sie nur aus dem Heimnetz."},
    "handy_an": {"en": "Switch on", "de": "Einschalten"},
    "handy_nicht": {"en": "Not now", "de": "Jetzt nicht"},
    "vw_adresse": {"en": "Browser management: %s",
                   "de": "Verwaltung im Browser: %s"},
    "vw_port_belegt": {"en": "Port %d is in use - browser management not started.",
                       "de": "Port %d ist belegt – die Verwaltung im Browser startet nicht."},
    # --- Build 386: Netzwerk & Bluetooth (fe/netzstatus.py) ---
    "sys_netzwerk": {"en": "Network & Bluetooth", "de": "Netzwerk & Bluetooth"},
    "nw_titel": {"en": "Network & Bluetooth", "de": "Netzwerk & Bluetooth"},
    "nw_lan_an": {"en": "LAN (%s): connected, IP %s",
                  "de": "LAN (%s): verbunden, IP %s"},
    "nw_lan_aus": {"en": "LAN (%s): no cable / not connected",
                   "de": "LAN (%s): kein Kabel / nicht verbunden"},
    "nw_wlan_an": {"en": "WiFi (%s): %s, IP %s, signal %s",
                   "de": "WLAN (%s): %s, IP %s, Signal %s"},
    "nw_wlan_aus": {"en": "WiFi (%s): not connected",
                    "de": "WLAN (%s): nicht verbunden"},
    "nw_kein_wlan": {"en": "WiFi: no WiFi stick detected",
                     "de": "WLAN: kein WLAN-Stick erkannt"},
    "nw_bt": {"en": "Bluetooth: adapter %s detected",
              "de": "Bluetooth: Stick %s erkannt"},
    "nw_kein_bt": {"en": "Bluetooth: no adapter detected",
                   "de": "Bluetooth: kein Stick erkannt"},
    "nw_wlan_einrichten": {"en": "Set up WiFi (MiSTer's wifi.sh)",
                           "de": "WLAN einrichten (MiSTers wifi.sh)"},
    "nw_wifi_fehlt": {"en": "Set up WiFi - wifi.sh missing (Update All)",
                      "de": "WLAN einrichten - wifi.sh fehlt (Update All)"},
    "nw_bt_koppeln": {"en": "Pair Bluetooth pad (MiSTer's btpair)",
                      "de": "Bluetooth-Pad koppeln (MiSTers btpair)"},
    "nw_bt_fehlt": {"en": "Pair Bluetooth pad - no adapter detected",
                    "de": "Bluetooth-Pad koppeln - kein Stick erkannt"},
    "nw_neu": {"en": "Check again", "de": "Neu prüfen"},
    "nw_hinweis_wifi": {
        "en": "wifi.sh is part of MiSTer's scripts - Update All brings it back. Without a WiFi stick it reports that no adapter was found.",
        "de": "wifi.sh gehört zu MiSTers Scripts – Update All bringt es zurück. Ohne WLAN-Stick meldet es, dass kein Adapter gefunden wurde."},
    "nw_hinweis_bt": {
        "en": "Plug in a Bluetooth stick and choose \"Check again\". Pads can also be paired in the MiSTer menu with F11 or by holding the OSD button.",
        "de": "Steck einen Bluetooth-Stick ein und wähle „Neu prüfen“. Koppeln geht auch im MiSTer-Menü mit F11 oder durch langes Drücken der OSD-Taste."},

    "sys_ladebild_an": {"en": "Loading screen: ON",
                        "de": "Ladebildschirm: AN"},
    "sys_ladebild_bild": {"en": "Loading screen: PICTURE ONLY",
                          "de": "Ladebildschirm: NUR BILD"},
    "sys_ladebild_aus": {"en": "Loading screen: OFF",
                         "de": "Ladebildschirm: AUS"},
    # --- Build 378: NES/SNES ueber den RA-Core (fe/ra_umgehung.py) ---
    "sys_ra_umgehung_an": {
        "en": "NES/SNES via RA core: AUTO",
        "de": "NES/SNES über RA-Core: AUTOMATISCH"},
    "sys_ra_umgehung_aus": {
        "en": "NES/SNES via RA core: OFF",
        "de": "NES/SNES über RA-Core: AUS"},
    "pl_ra_umgehung_t": {"en": "NES/SNES start via the RA core",
                         "de": "NES/SNES starten über den RA-Core"},
    "pl_ra_umgehung": {
        "en": "The stopgap \"NES/SNES via RA core\" is on (MiSTer main program version %s). Since build 385 it is no longer needed: the frontend now writes the slot number the new main program expects, and NES and SNES load with the normal core again. Switch it OFF in System > Games & cores > Advanced.",
        "de": "Die Notlösung „NES/SNES über RA-Core“ ist an (MiSTer-Hauptprogramm Fassung %s). Seit Build 385 braucht es sie nicht mehr: das Frontend schreibt jetzt die Ladenummer, die das neue Hauptprogramm verlangt, und NES und SNES laden wieder mit dem normalen Core. Unter System → Spiele & Cores → Erweitert auf AUS stellen."},
    # --- Build 377: Erste Hilfe (fe/problemloeser.py) ---
    "sys_erste_hilfe": {"en": "First aid", "de": "Erste Hilfe"},
    "eh_titel": {"en": "First aid", "de": "Erste Hilfe"},
    "eh_pruefe": {"en": "Checking drives, games and covers ...",
                  "de": "Laufwerke, Spiele und Cover werden geprüft ..."},
    "eh_stand": {"en": "Problems: %d  Tips: %d  OK: %d",
                 "de": "Probleme: %d  Tipps: %d  OK: %d"},
    "eh_problem": {"en": "PROBLEM", "de": "PROBLEM"},
    "eh_hinweis": {"en": "TIP", "de": "TIPP"},
    "eh_ok": {"en": "OK", "de": "OK"},
    "eh_tasten": {"en": "A details  Up/Down choose  B back",
                  "de": "A Details  Hoch/Runter wählen  B zurück"},
    "eh_nichts_geaendert": {"en": "Nothing was changed - First aid only looks.",
                            "de": "Es wurde nichts verändert - die Erste Hilfe sieht nur nach."},
    "pl_keine_spiele_t": {"en": "No games found", "de": "Keine Spiele gefunden"},
    "pl_keine_spiele": {
        "en": "MiSTer looks for games in the folder \"games\" - on the SD card (/media/fat/games), on a USB stick (/media/usb0/games) or on the network. None of the system folders there (e.g. games/SNES) contains a game. Copy your games into these folders on your PC, e.g. the SNES games to games/SNES.",
        "de": "MiSTer sucht Spiele im Ordner „games“ – auf der SD-Karte (/media/fat/games), auf einem USB-Stick (/media/usb0/games) oder im Netz. Dort liegt in keinem Systemordner (z. B. games/SNES) ein Spiel. Lege deine Spiele am PC in diese Ordner, etwa die SNES-Spiele nach games/SNES."},
    "pl_spiele_t": {"en": "Games found", "de": "Spiele gefunden"},
    "pl_spiele": {"en": "%d systems with games, on: %s.",
                  "de": "%d Systeme mit Spielen, auf: %s."},
    "pl_fremd_t": {"en": "Games in the wrong place: %s",
                   "de": "Spiele am falschen Ort: %s"},
    "pl_fremd": {
        "en": "There are games in %s: %s. MiSTer does not look there - only in %s. How to fix it: on your PC rename the folder \"%s\" to \"games\" (if \"games\" already exists, move the sub-folders into it). Then System > Games & cores > Rescan game list.",
        "de": "In %s liegen Spiele: %s. MiSTer sucht dort nicht – nur in %s. So geht es: am PC den Ordner „%s“ in „games“ umbenennen (gibt es „games“ schon, die Unterordner hineinschieben). Danach System → Spiele & Cores → Spieleliste neu einlesen."},
    "pl_name_t": {"en": "Folder named wrongly: %s",
                  "de": "Ordner falsch benannt: %s"},
    "pl_name": {
        "en": "%s contains %d games, but is not named the way MiSTer expects. The right name is \"%s\". Rename the folder on your PC, then System > Games & cores > Rescan game list.",
        "de": "%s enthält %d Spiele, heißt aber nicht so, wie MiSTer es erwartet. Richtig ist „%s“. Benenne den Ordner am PC um, dann System → Spiele & Cores → Spieleliste neu einlesen."},
    # --- Build 382: SMW-Hacks und Zelda-Randomizer ---
    "pl_unter_t": {"en": "Folder in the wrong place: %s",
                   "de": "Ordner am falschen Platz: %s"},
    "pl_unter": {
        "en": "Nobody looks in %s (games: %d). The right place is %s - on your PC move the folder into SNES and name it \"%s\". Then System > Games & cores > Rescan game list.",
        "de": "Im Ordner %s (Spiele: %d) sucht niemand. Richtig ist %s – am PC den Ordner nach SNES schieben und „%s“ nennen. Danach System → Spiele & Cores → Spieleliste neu einlesen."},
    "pl_unter_name": {
        "en": "The games in %s (%d) show up in the normal SNES list instead of their own category, because the folder must be %s. On your PC rename it to \"%s\", then System > Games & cores > Rescan game list.",
        "de": "Die Spiele in %s (%d) stehen in der normalen SNES-Liste statt in ihrer eigenen Kategorie, denn der Ordner muss %s heißen. Am PC in „%s“ umbenennen, dann System → Spiele & Cores → Spieleliste neu einlesen."},
    "pl_rando_t": {"en": "Zelda randomizer outside ZELDA_MSU",
                   "de": "Zelda-Randomizer außerhalb von ZELDA_MSU"},
    "pl_rando": {
        "en": "In %s there are Zelda randomizer ROMs (%d, e.g. \"%s\"). The SNES ALTTP Tracker category only shows what is in %s - move them there on your PC, then System > Games & cores > Rescan game list.",
        "de": "In %s liegen Zelda-Randomizer-ROMs (%d, z. B. „%s“). Die Kategorie SNES ALTTP Tracker zeigt nur, was in %s liegt – am PC dorthin verschieben, dann System → Spiele & Cores → Spieleliste neu einlesen."},
    "pl_arcade_t": {"en": "Arcade: the ROMs are missing",
                    "de": "Arcade: die ROMs fehlen"},
    "pl_arcade": {
        "en": "There are %d arcade games (_Arcade), but no folder games/mame for their ROMs. Easiest: run Update All and switch on the arcade ROMs in its settings.",
        "de": "Es gibt %d Arcade-Spiele (_Arcade), aber keinen Ordner games/mame für ihre ROMs. Am einfachsten: Update All starten und dort in den Einstellungen die Arcade-ROMs einschalten."},
    "pl_cover_t": {"en": "No covers", "de": "Keine Cover"},
    "pl_cover": {
        "en": "There are no covers for %s. Box art, screenshots and manuals are best taken from Update All (Settings > Extra Content) - they land exactly where the frontend looks. Then: System > Games & cores > Rescan game list.",
        "de": "Für %s sind keine Cover da. Boxarts, Screenshots und Anleitungen bekommst du am besten über Update All (Settings → Extra Content) – sie liegen genau dort, wo das Frontend sucht. Danach: System → Spiele & Cores → Spieleliste neu einlesen."},
    "pl_cover_wenig_t": {"en": "Few covers", "de": "Wenige Cover"},
    "pl_cover_wenig": {
        "en": "For %s fewer than half of the games have a cover. More are best taken from Update All (Settings > Extra Content).",
        "de": "Für %s hat weniger als die Hälfte der Spiele ein Cover. Mehr gibt es am besten über Update All (Settings → Extra Content)."},
    "pl_cover_ok_t": {"en": "Covers found", "de": "Cover vorhanden"},
    "pl_cover_ok": {"en": "Most games have a cover.",
                    "de": "Die meisten Spiele haben ein Cover."},
    "pl_platz_t": {"en": "Almost full: %s", "de": "Fast voll: %s"},
    "pl_platz": {
        "en": "Only %s has %d MB left. Save states and downloads need space - delete on your PC what you no longer need.",
        "de": "Auf %s sind nur noch %d MB frei. Spielstände und Downloads brauchen Platz – lösche am PC, was du nicht mehr brauchst."},
    "skripte_kaputt": {
        "en": "%d programs in Scripts are damaged. System > Backup & help > First aid says which ones and what to do.",
        "de": "%d Programme in Scripts sind beschädigt. System → Sicherung & Hilfe → Erste Hilfe sagt, welche und was zu tun ist."},
    "pl_skripte_t": {"en": "Damaged programs in Scripts", "de": "Beschädigte Programme in Scripts"},
    "pl_skripte": {
        "en": "%s: these programs no longer start. The cause was a bug in Dragend's installer (fixed in build 456), sorry! Please download them again from their projects, e.g. mrext or Zaparoo, and copy them to Scripts.",
        "de": "%s: Diese Programme starten nicht mehr. Schuld war ein Fehler im Installer von Dragend (behoben in Build 456), tut uns leid! Bitte bei ihren Projekten neu herunterladen, z. B. mrext oder Zaparoo, und nach Scripts kopieren."},
    "pl_netz_t": {"en": "No internet", "de": "Kein Internet"},
    "pl_netz": {
        "en": "The MiSTer is not online. Update All, box art and RetroAchievements need internet: plug in a LAN cable or set up Wi-Fi in the MiSTer menu (Scripts > wifi).",
        "de": "Der MiSTer ist nicht im Netz. Für Update All, Boxarts und RetroAchievements braucht er Internet: LAN-Kabel einstecken oder WLAN im MiSTer-Menü einrichten (Scripts → wifi)."},
    "pl_netz_ok_t": {"en": "Internet available", "de": "Internet vorhanden"},
    "pl_netz_ok": {"en": "The MiSTer is online.", "de": "Der MiSTer ist online."},
    "pl_pad_t": {"en": "Pad in Xbox mode", "de": "Pad im Xbox-Modus"},
    "pl_pad": {
        "en": "\"%s\" runs in Xbox mode (XInput). While a game runs, MiSTer locks the pad for every other program, and in this mode there is no second way in - so L+R+Start+Select cannot bring you back to the frontend. Switch the pad to Switch mode (see its manual), or use Home > OSD > exit the core; on the keyboard F1 works.",
        "de": "„%s“ läuft im Xbox-Modus (XInput). Während ein Spiel läuft, sperrt MiSTer das Pad für alle anderen Programme, und in diesem Modus gibt es keinen zweiten Zugang – L+R+Start+Select kann dich dann nicht ins Frontend zurückbringen. Stell das Pad auf den Switch-Modus (siehe seine Anleitung) oder nimm Home → OSD → Core beenden; an der Tastatur geht F1."},
    # --- Build 395: die Kombination nach MiSTers OSD-Belegung ---
    "pl_ausstieg_t": {"en": "Back to the frontend: %s",
                      "de": "Zurück ins Frontend: %s"},
    "pl_ausstieg": {
        "en": "On \"%s\" the MiSTer OSD opens with buttons that are part of L+R+Select+Start (your setting under Define joypad buttons). So that the OSD stays closed, the frontend takes %s on this pad - hold it for one second during a game. If you prefer all four buttons: set the OSD to \"hold a button\" in Define joypad buttons.",
        "de": "Bei „%s“ öffnet sich MiSTers OSD mit Tasten, die in L+R+Select+Start stecken (deine Einstellung unter Define joypad buttons). Damit das OSD zu bleibt, nimmt das Frontend an diesem Pad %s – im Spiel eine Sekunde halten. Lieber alle vier Tasten? Dann im OSD unter Define joypad buttons das OSD auf „Taste halten“ legen."},
    "pl_ausstieg_art": {
        "en": "On \"%s\" the frontend takes %s to leave a game (hold briefly). Pads like this one (PlayStation Classic mode) often catch Select combinations themselves and reconnect - so the frontend uses the shoulder buttons. Change it under System > Input & language > Exit on the pad.",
        "de": "An „%s“ führt %s aus dem Spiel zurück (kurz halten). Pads wie dieses (PlayStation-Classic-Modus) fangen Select-Kombinationen oft selbst ab und melden sich neu an – deshalb nimmt das Frontend die Schultertasten. Umstellen unter System → Eingabe & Sprache → Ausstieg am Pad."},
    "pl_ausstieg_gewaehlt": {
        "en": "On \"%s\" %s leads back from a game (your setting under System > Input & language).",
        "de": "An „%s“ führt %s aus dem Spiel zurück (deine Einstellung unter System → Eingabe & Sprache)."},
    # --- Build 377: Update All im Frontend ---
    "ua_tipp": {
        "en": "Tip: box art, screenshots and manuals are best taken from Update All (Settings > Extra Content) - they land exactly where the frontend looks.",
        "de": "Tipp: Boxarts, Screenshots und Anleitungen bekommst du am besten über Update All (Settings → Extra Content) – sie liegen genau dort, wo das Frontend sucht."},
    "ua_boxart_titel": {"en": "Load box art", "de": "Cover nachladen"},
    "ua_jetzt": {"en": "Load here now (console, you wait)",
                 "de": "Jetzt hier laden (Konsole, du wartest)"},
    # Build 435: Cover im Hintergrund (fe/cover_laden.py)
    "cl_hintergrund": {"en": "Load in the background (keep playing)",
                       "de": "Im Hintergrund laden (weiter bedienen)"},
    "cl_erklaerung": {
        "en": "In the background the frontend stays usable; covers appear "
              "as they arrive. While a game runs the download pauses.",
        "de": "Im Hintergrund bleibt das Frontend bedienbar, die Cover "
              "erscheinen nach und nach. Während ein Spiel läuft, pausiert "
              "der Download."},
    "cl_gestartet": {"en": "Loading covers in the background ...",
                     "de": "Cover werden im Hintergrund geladen ..."},
    "cl_start_fehler": {"en": "Could not start the download.",
                        "de": "Der Download konnte nicht starten."},
    "cl_fertig_mh": {"en": "Covers loaded: %d new, %d without a cover. "
                           "Thumbnails are now prepared in the background.",
                     "de": "Cover geladen: %d neu, %d ohne Cover. Die "
                           "Miniaturen werden jetzt im Hintergrund vorbereitet."},
    # Build 436: Miniaturen im Hintergrund (fe/miniaturen_hg.py)
    "mh_hintergrund": {"en": "In the background (keep playing)",
                       "de": "Im Hintergrund (weiter bedienen)"},
    "mh_jetzt": {"en": "Now, here (faster, you wait)",
                 "de": "Jetzt hier (schnell, du wartest)"},
    "mh_erklaerung": {
        "en": "In the background the frontend stays usable and the "
              "thumbnails are prepared at the lowest priority; while a "
              "game runs it pauses.",
        "de": "Im Hintergrund bleibt das Frontend bedienbar, die "
              "Miniaturen entstehen mit niedrigster Priorität; während "
              "ein Spiel läuft, pausiert es."},
    "mh_gestartet": {"en": "Thumbnails are prepared in the background ...",
                     "de": "Miniaturen werden im Hintergrund vorbereitet ..."},
    "mh_laeuft": {"en": "Thumbnails are prepared in the background: %s",
                  "de": "Miniaturen werden im Hintergrund vorbereitet: %s"},
    "mh_weiterlaufen": {"en": "Keep preparing", "de": "Weiter vorbereiten lassen"},
    "mh_abbrechen": {"en": "Stop", "de": "Abbrechen (Fertiges bleibt)"},
    "cl_laeuft_schon": {"en": "A cover download from before is still running.",
                        "de": "Ein Cover-Download von vorhin läuft noch."},
    "cl_laeuft": {"en": "Covers are loading in the background: %s",
                  "de": "Cover werden im Hintergrund geladen: %s"},
    "cl_weiterlaufen": {"en": "Keep loading", "de": "Weiter laden lassen"},
    "cl_abbrechen": {"en": "Stop the download", "de": "Download abbrechen"},
    "cl_fertig": {"en": "Covers loaded: %d new, %d without a cover.",
                  "de": "Cover geladen: %d neu, %d ohne Cover."},
    "cl_abgebrochen": {"en": "Cover download stopped - next time it "
                             "continues where it was.",
                       "de": "Cover-Download abgebrochen - beim nächsten Mal "
                             "geht es dort weiter."},
    "cl_fehler": {"en": "Cover download ended without a result - see the log.",
                  "de": "Cover-Download ohne Ergebnis beendet - siehe Protokoll."},
    "ua_abbrechen": {"en": "Cancel", "de": "Abbrechen"},
    "mp_ohne_cover": {
        "en": "Categories without covers: best fetched from Update All (Settings > Extra Content).",
        "de": "Kategorien ohne Cover: am besten über Update All holen (Settings → Extra Content)."},
    # --- Build 376: Miniaturen pruefen, je Kategorie ---
    "sys_thumb_pruefen_action": {
        "en": "Check thumbnails",
        "de": "Miniaturen prüfen"},
    "mp_titel": {"en": "Thumbnails - %s", "de": "Miniaturen - %s"},
    "mp_stand": {"en": "Stored: %d of at most %d files, %.1f GB",
                 "de": "Gespeichert: %d von höchstens %d Dateien, %.1f GB"},
    "mp_stand_kurz": {"en": "%d / %d files, %.1f GB",
                      "de": "%d / %d Dateien, %.1f GB"},
    "mp_zeile_ok_kurz": {"en": "%d ok", "de": "%d fertig"},
    "mp_zeile_fehlt_kurz": {"en": "%d missing", "de": "%d fehlen"},
    "mp_alles_da": {"en": "Everything is prepared.",
                    "de": "Alles ist vorbereitet."},
    "mp_fehlen": {"en": "%d thumbnails are still missing.",
                  "de": "Es fehlen noch %d Miniaturen."},
    "mp_kein_cover": {"en": "no covers", "de": "keine Cover"},
    "mp_zeile_ok": {"en": "%d covers, all ready",
                    "de": "%d Cover, alle fertig"},
    "mp_zeile_fehlt": {"en": "%d covers, %d missing",
                       "de": "%d Cover, %d fehlen"},
    "mp_hinweis": {"en": "A prepare missing  Up/Down scroll  B back",
                   "de": "A Fehlende vorbereiten  Hoch/Runter blättern  B zurück"},
    "sys_thumb_prewarm_action": {
        "en": "Prepare thumbnails",
        "de": "Miniaturen vorbereiten"},
    "thumb_prewarm": {"en": "Preparing cover thumbnails",
                      "de": "Miniaturen werden vorbereitet"},
    # NEU (Build 82): das Zusammenstellen der Liste kann bei mehreren
    # zehntausend Eintraegen selbst ein paar Sekunden dauern. Ohne
    # eigene Ueberschrift sah das aus, als haenge der Vorgang gleich
    # zu Beginn.
    "thumb_prewarm_collect": {"en": "Collecting covers",
                              "de": "Cover werden zusammengestellt"},
    # Build 393: die zweite Phase beim Schreiben des Auftrags
    "thumb_auftrag_pruefen": {"en": "Job: checking what is there already",
                              "de": "Auftrag: was liegt schon da?"},
    "thumb_prewarm_cancel": {"en": "Any button cancels - what is done stays done.",
                             "de": "Jede Taste bricht ab - Gerechnetes bleibt erhalten."},
    "thumb_prewarm_eta_min": {"en": "about %d min left",
                              "de": "noch etwa %d Min."},
    "thumb_prewarm_eta_sec": {"en": "about %d s left",
                              "de": "noch etwa %d Sek."},
    "thumb_prewarm_done": {
        "en": "Done: %d thumbnails computed in %d s. Scrolling should feel smooth now.",
        "de": "Fertig: %d Miniaturen in %d Sek. berechnet. Das Scrollen sollte jetzt fluessig sein."},
    "thumb_prewarm_aborted": {
        "en": "Cancelled - %d thumbnails computed in %d s. They are kept; you can continue later.",
        "de": "Abgebrochen - %d Miniaturen in %d Sek. berechnet. Sie bleiben erhalten, du kannst später weitermachen."},
    "thumb_prewarm_nothing": {"en": "No games found - nothing to prepare.",
                              "de": "Keine Spiele gefunden - nichts vorzubereiten."},
    "thumb_prewarm_failed": {"en": "Could not determine the cover size - nothing prepared.",
                             "de": "Cover-Größe nicht ermittelbar - nichts vorbereitet."},
    "sys_pulse_on": {
        "en": "Selection glow: ON",
        "de": "Markierungs-Schimmer: AN"},
    "sys_pulse_off": {
        "en": "Selection glow: OFF",
        "de": "Markierungs-Schimmer: AUS"},
    "sys_eq_on": {"en": "Equalizer bars: ON", "de": "Equalizer-Balken: AN"},
    "sys_eq_off": {"en": "Equalizer bars: OFF", "de": "Equalizer-Balken: AUS"},
    "sys_track_marquee_on": {
        "en": "Scrolling music title: ON",
        "de": "Musiktitel als Laufschrift: AN"},
    "sys_track_marquee_off": {
        "en": "Scrolling music title: OFF",
        "de": "Musiktitel als Laufschrift: AUS"},
    "sys_stream_on": {"en": "Stream overlay: ON", "de": "Stream-Overlay: AN"},
    "sys_stream_off": {
        "en": "Stream overlay: OFF",
        "de": "Stream-Overlay: AUS"},
    "search_prompt": {"en": "Search: ", "de": "Suche: "},
    # Build 88: Bedienhilfe unter dem Buchstabenwaehler (Suche per Pad).
    # Bewusst kurz - auf CRT steht dafuer eine einzige schmale Zeile zur
    # Verfuegung.
    "picker_hint": {"en": "A pick   B back",
                    "de": "A waehlen  B zurueck"},
    # Build 90: Select allein geht nicht mehr zurueck (das macht B) -
    # stattdessen sagt es, wofuer es jetzt da ist.
    "select_hint": {"en": "Hold Select + A = search, + X = RA showcase",
                    "de": "Select halten + A = Suche, + X = RA-Schaukasten"},
    "select_hint_kurz": {"en": "Select+A: search  Select+X: RA",
                         "de": "Select+A: Suche  Select+X: RA"},
    "sys_update_on": {
        "en": "Check for updates: ON",
        "de": "Auf Updates prüfen: AN"},
    "sys_update_off": {
        "en": "Check for updates: OFF",
        "de": "Auf Updates prüfen: AUS"},
    "sys_update_available": {
        "en": "Update available: v%s",
        "de": "Update verfügbar: v%s"},
    "build_available_popup": {"en": "GitHub: %s", "de": "Neu: %s"},
    "on_this_day_popup": {"en": "%d years ago today, you first started %s",
                          "de": "Vor %d Jahren hast du an diesem Tag zum ersten Mal %s gestartet"},
    # Build 335: OK startet das gezeigte Spiel, Links/Rechts das System.
    # Kurz gehalten - auf der Roehre passen 40 Zeichen in die Zeile.
    "attract_hint": {"en": "OK play  </> system  other: back",
                     "de": "OK spielen  </> System  sonst zurück"},
    "scanning":  {"en": "Scanning: %s", "de": "Durchsuche: %s"},
    # Build 336: die Anzeige beim ersten Einlesen des Arcade-Ordners
    "arcade_einlesen": {"en": "Reading the arcade folder ...",
                        "de": "Arcade-Ordner wird eingelesen ..."},
    "arcade_einlesen_stand": {"en": "%d files in %d folders",
                              "de": "%d Dateien in %d Ordnern"},
    "arcade_einlesen_hinweis": {"en": "Only on the first start",
                                "de": "Nur beim ersten Start"},
    "recent_cat": {"en": "Recently Played", "de": "Zuletzt gespielt"},
    "continue_cat": {"en": "Continue Playing", "de": "Weiterspielen"},
    "ra_hunter_cat": {"en": "RA Achievement Hunter", "de": "RA-Erfolgsjäger"},
    "ra_almost_done_cat": {"en": "Almost there", "de": "Fast geschafft"},
    "collections_cat": {"en": "Collections", "de": "Sammlungen"},
    "collection_discovered_this_year": {"en": "Discovered in %s", "de": "%s entdeckt"},
    "collection_quick_games": {"en": "Quick games", "de": "Kurzweilige Spiele"},
    "favorites_cat": {"en": "Favorites", "de": "Favoriten"},
    "favorite_added": {"en": "Added to favorites", "de": "Zu Favoriten hinzugefügt"},
    "favorite_removed": {"en": "Removed from favorites", "de": "Aus Favoriten entfernt"},
    # Build 294: die drei Bildarten (R2). Die NAMEN der Arten stehen
    # bewusst in fe/art.py bei DOCS_BILDART_NAME, direkt neben den
    # Ordnern, in denen sie gefunden werden - zwei Orte fuer dieselbe
    # Sache waeren zwei Orte, an denen man eine Art vergessen kann.
    # Hier steht nur, was das Frontend sagt, wenn es nichts zu
    # wechseln gibt.
    "bildart_nur_eine": {"en": "Only one picture for this game",
                         "de": "Nur ein Bild zu diesem Spiel"},
    "completed_added": {"en": "Marked as completed", "de": "Als durchgespielt markiert"},
    "completed_removed": {"en": "Completed mark removed", "de": "Durchgespielt-Markierung entfernt"},
    "sys_rescan":      {"en": "Rescan game list", "de": "Spieleliste neu einlesen"},
    "sys_redraw":      {"en": "Redraw display",   "de": "Anzeige neu aufbauen"},
    # Build 88: bis dahin nur im Ersteinrichtungs-Assistenten erreichbar.
    # Die Beschriftung nennt bewusst, dass es dauert und Netz braucht -
    # beides sieht man dem Menuepunkt sonst nicht an.
    # Build 91: Miniaturen-Zwischenspeicher von Hand leeren.
    "sys_thumb_clear": {"en": "Clear thumbnails", "de": "Miniaturen leeren"},
    "choice_hint_plain": {"en": "Up/Down: choose   OK: confirm   ESC: back",
                          "de": "Hoch/Runter: wählen   OK: bestätigen   ESC: zurück"},
    "thumb_clear_title": {"en": "Clear thumbnails",
                          "de": "Miniaturen leeren"},
    "thumb_clear_sd": {"en": "CRT (SD): %s files, %s",
                       "de": "CRT (SD): %s Dateien, %s"},
    "thumb_clear_hd": {"en": "HDMI (HD): %s files, %s",
                       "de": "HDMI (HD): %s Dateien, %s"},
    "thumb_clear_both": {"en": "Clear both", "de": "Beide leeren"},
    "thumb_clear_cancel": {"en": "Cancel", "de": "Abbrechen"},
    "thumb_clear_done": {"en": "%d files removed - they are rebuilt as needed",
                         "de": "%d Dateien entfernt - sie entstehen bei Bedarf neu"},
    "thumb_clear_empty": {"en": "Nothing to clear",
                          "de": "Da war nichts zu leeren"},
    # Build 437: ROM-Ordner finden (fe/rom_orte.py)
    "sys_rom_suche": {"en": "Find ROM folders", "de": "ROM-Ordner suchen"},
    "rs_titel": {"en": "Find ROM folders", "de": "ROM-Ordner suchen"},
    "rs_neu_suchen": {"en": "Search again", "de": "Neu suchen"},
    "rs_vergessen": {"en": "Forget the saved folders",
                     "de": "Gespeicherte Ordner vergessen"},
    "rs_gespeichert": {"en": "%d folder(s) saved so far:",
                       "de": "Bisher %d Ordner gespeichert:"},
    "rs_vergessen_fertig": {"en": "Saved ROM folders forgotten.",
                            "de": "Gespeicherte ROM-Ordner vergessen."},
    "rs_sucht": {"en": "Looking for ROM folders ...",
                 "de": "Suche ROM-Ordner ..."},
    "rs_nichts": {"en": "No other ROM folders found - everything is "
                        "where the frontend looks.",
                  "de": "Keine weiteren ROM-Ordner gefunden - alles liegt "
                        "dort, wo das Frontend sucht."},
    "rs_fund_titel": {"en": "ROM folder found (%d of %d)",
                      "de": "ROM-Ordner gefunden (%d von %d)"},
    "rs_als": {"en": "as: %s", "de": "als: %s"},
    "rs_grund_name": {"en": "recognised by its name",
                      "de": "am Namen erkannt"},
    "rs_grund_dateien": {"en": "recognised by the files in it",
                         "de": "an den Dateien darin erkannt"},
    "rs_uebernehmen": {"en": "Use it", "de": "Übernehmen"},
    "rs_alle": {"en": "Use this and all others", "de": "Diesen und alle weiteren übernehmen"},
    "rs_ueberspringen": {"en": "Skip", "de": "Überspringen"},
    "rs_aufhoeren": {"en": "Stop asking", "de": "Nicht weiter fragen"},
    "rs_fertig": {"en": "%d ROM folder(s) added - nothing was moved.",
                  "de": "%d ROM-Ordner übernommen - verschoben wurde nichts."},
    "sys_boxart_download": {"en": "Download covers", "de": "Cover nachladen"},
    "sys_gameinfo_download": {
        "en": "Download game info",
        "de": "Spieldaten nachladen"},
    "sys_reboot":      {"en": "Restart MiSTer",   "de": "MiSTer neu starten"},
    "sys_quit": {"en": "Quit Dragend", "de": "Dragend beenden"},
    "remap_prompt":    {"en": "Press a button for: %s",
                        "de": "Taste drücken für: %s"},
    "remap_action_up":     {"en": "Up",     "de": "Hoch"},
    "remap_action_down":   {"en": "Down",   "de": "Runter"},
    "remap_action_left":   {"en": "Left",   "de": "Links"},
    "remap_action_right":  {"en": "Right",  "de": "Rechts"},
    "remap_action_ok":     {"en": "OK / Start", "de": "OK / Start"},
    "remap_action_back":   {"en": "Back",   "de": "Zurück"},
    "remap_action_osd":    {"en": "Open MiSTer menu", "de": "MiSTer-Menü öffnen"},
    "remap_action_back_fe": {"en": "Back to frontend (from MiSTer menu)",
                             "de": "Zurück ins Frontend (aus dem MiSTer-Menü)"},
    "remap_action_random": {"en": "Random game", "de": "Zufälliges Spiel"},
    "remap_action_favorite": {"en": "Toggle favorite", "de": "Favorit umschalten"},
    "remap_action_completed": {"en": "Toggle completed", "de": "Durchgespielt umschalten"},
    "remap_action_music_next": {"en": "Next song", "de": "Nächster Song"},
    "remap_done":      {"en": "Button mapping saved!",
                        "de": "Tastenbelegung gespeichert!"},
    "remap_cancelled": {"en": "Cancelled - keeping previous mapping",
                        "de": "Abgebrochen - alte Belegung bleibt aktiv"},
    "remap_esc_hint":  {"en": "(ESC to cancel)", "de": "(ESC zum Abbrechen)"},
    "remap_f9_blocked": {"en": "F9 is reserved for MiSTer - press another key",
                        "de": "F9 ist für MiSTer reserviert - andere Taste drücken"},
    "now_playing":     {"en": "Now playing: %s", "de": "Es läuft: %s"},
    # --- Build 346: eigene Wertungen im Heft-Stil (fe/wertungen.py) ---
    "sys_wertungen_an": {"en": "Ratings: ON", "de": "Wertungen: AN"},
    "sys_wertungen_aus": {"en": "Ratings: OFF", "de": "Wertungen: AUS"},
    "sys_wertung_fragen_an": {"en": "Ask after playing: ON",
                              "de": "Nach dem Spielen fragen: AN"},
    "sys_wertung_fragen_aus": {"en": "Ask after playing: OFF",
                               "de": "Nach dem Spielen fragen: AUS"},
    "sys_wertung_fragen_ab": {
        "en": "Ask after: %d minutes",
        "de": "Fragen ab: %d Minuten"},
    "sys_wertung_liste_an": {"en": "Rating in lists: ON",
                             "de": "Wertung in Listen: AN"},
    "sys_wertung_liste_aus": {"en": "Rating in lists: OFF",
                              "de": "Wertung in Listen: AUS"},
    "sys_wertung_kat_alle": {"en": "Rating categories: all",
                             "de": "Wertungs-Kategorien: alle"},
    "sys_wertung_kat_spass": {"en": "Rating categories: fun only",
                              "de": "Wertungs-Kategorien: nur Spielspaß"},
    "sys_wertung_stempel_an": {"en": "Rating stamps: ON",
                               "de": "Wertungs-Stempel: AN"},
    "sys_wertung_stempel_aus": {"en": "Rating stamps: OFF",
                                "de": "Wertungs-Stempel: AUS"},
    "testarchiv_cat": {"en": "Test archive", "de": "Testarchiv"},
    "testarchiv_hits": {"en": "All hits", "de": "Alle Hits"},
    "ctx_bewerten": {"en": "Rate...", "de": "Bewerten..."},
    "wertung_titel": {"en": "RATING", "de": "WERTUNG"},
    "wertung_spass": {"en": "Fun", "de": "Spielspaß"},
    "wertung_grafik": {"en": "Graphics", "de": "Grafik"},
    "wertung_sound": {"en": "Sound", "de": "Sound"},
    "wertung_musik": {"en": "Music", "de": "Musik"},
    "wertung_effekte": {"en": "Sound effects", "de": "Soundeffekte"},
    "wertung_steuerung": {"en": "Controls", "de": "Steuerung"},
    "wertung_credit": {"en": "One more credit", "de": "Nur noch ein Credit"},
    "wertung_schwierigkeit": {"en": "Difficulty", "de": "Schwierigkeit"},
    "wertung_spieler": {"en": "Players", "de": "Spieler"},
    "wertung_leicht": {"en": "easy", "de": "leicht"},
    "wertung_mittel": {"en": "medium", "de": "mittel"},
    "wertung_knackig": {"en": "tough", "de": "knackig"},
    "wertung_unfair": {"en": "unfair", "de": "unfair"},
    "wertung_spieler_1": {"en": "1 player", "de": "1 Spieler"},
    "wertung_spieler_1-2": {"en": "1-2 players", "de": "1-2 Spieler"},
    "wertung_spieler_2": {"en": "2 at once", "de": "2 gleichzeitig"},
    "wertung_leer": {"en": "-", "de": "-"},
    "wertung_loeschen": {"en": "Delete rating", "de": "Wertung löschen"},
    "wertung_hinweis": {"en": "Up/Down row  Left/Right change  Select empty  A save  B cancel",
                        "de": "Hoch/Runter Zeile  Links/Rechts ändern  Select leer  A speichern  B abbrechen"},
    "wertung_hinweis_kurz": {"en": "<> change  A save  B cancel",
                             "de": "<> ändern  A speichern  B abbrechen"},
    "wertung_stempel_klassiker": {"en": "DRAGEND CLASSIC",
                                  "de": "DRAGEND-KLASSIKER"},
    "wertung_stempel_hit": {"en": "DRAGEND HIT", "de": "DRAGEND-HIT"},
    "wertung_stempel_gurke": {"en": "LEMON", "de": "GURKE"},
    "wertung_gespeichert": {"en": "Rating saved: %d%%",
                            "de": "Wertung gespeichert: %d%%"},
    "wertung_gespeichert_stempel": {"en": "Rating saved: %d%% - %s",
                                    "de": "Wertung gespeichert: %d%% - %s"},
    "wertung_geloescht": {"en": "Rating deleted", "de": "Wertung gelöscht"},
    "wertung_leiste_frage": {"en": "How was it?", "de": "Wie war's?"},
    "wertung_leiste_hinweis": {"en": "A save  B later  Select details",
                               "de": "A speichern  B später  Select mehr"},
    "wertung_leiste_hinweis_kurz": {"en": "A save  B later",
                                    "de": "A speichern  B später"},
    "info_wertung": {"en": "Rating", "de": "Wertung"},
    "info_wertung_wert": {"en": "%d%% fun", "de": "%d%% Spielspaß"},
    "wizard_step_wertungen": {"en": "Ratings", "de": "Wertungen"},
    "wizard_wertungen_1": {"en": "Rate your games like a magazine: fun in percent, plus graphics and sound if you like.",
                           "de": "Bewerte deine Spiele wie früher im Heft: Spielspaß in Prozent, auf Wunsch dazu Grafik und Sound."},
    "wizard_wertungen_2": {"en": "You can switch it on or off any time under System > Statistics & achievements.",
                           "de": "Ein- und ausschalten kannst du es jederzeit unter System > Statistiken & Erfolge."},
    "wizard_wertungen_ja": {"en": "Yes, rate my games", "de": "Ja, Spiele bewerten"},
    "wizard_wertungen_nein": {"en": "No thanks", "de": "Nein, danke"},
    # --- Build 347: Wertungen, zweite Stufe ---
    "sys_wertung_zweit_an": {"en": "Second opinion: ON",
                             "de": "Zweitmeinung: AN"},
    "sys_wertung_zweit_aus": {"en": "Second opinion: OFF",
                              "de": "Zweitmeinung: AUS"},
    "sys_wertung_heft_an": {"en": "Monthly issue: ON",
                            "de": "Monatsheft: AN"},
    "sys_wertung_heft_aus": {"en": "Monthly issue: OFF",
                             "de": "Monatsheft: AUS"},
    "sys_wertung_monatsheft": {"en": "Read the monthly issue",
                               "de": "Monatsheft ansehen"},
    "sys_wertung_csv": {
        "en": "Save test archive (CSV)",
        "de": "Testarchiv speichern (CSV)"},
    "wertung_fazit": {"en": "Verdict", "de": "Kurzfazit"},
    "wertung_zweit": {"en": "Second opinion", "de": "Zweitmeinung"},
    "wertung_zweit_fazit": {"en": "Its verdict", "de": "Ihr Fazit"},
    "wertung_fazit_pflicht": {"en": "A must!", "de": "Pflicht!"},
    "wertung_fazit_fans": {"en": "For fans", "de": "Für Fans"},
    "wertung_fazit_zu_zweit": {"en": "Best with two",
                               "de": "Nur zu zweit"},
    # Build 349: "Hat gut gealtert" klang dem Nutzer komisch. Der
    # Schluessel bleibt - so zeigen gespeicherte Wertungen den neuen Text.
    "wertung_fazit_gut_gealtert": {"en": "Old but Gold",
                                   "de": "Old but Gold"},
    "wertung_fazit_nostalgie": {"en": "Pure nostalgia",
                                "de": "Nostalgie pur"},
    "wertung_fazit_zu_schwer": {"en": "Too hard", "de": "Zu schwer"},
    "wertung_fazit_finger_weg": {"en": "Hands off", "de": "Finger weg"},
    "info_fazit": {"en": "Verdict", "de": "Kurzfazit"},
    "info_zweit": {"en": "Second opinion", "de": "Zweitmeinung"},
    "info_schnitt": {"en": "Average", "de": "Schnitt"},
    "info_verlauf": {"en": "Then and now", "de": "Damals - heute"},
    "heft_titel": {"en": "DRAGEND", "de": "DRAGEND"},
    "heft_ausgabe": {"en": "Issue %02d/%d", "de": "Ausgabe %02d/%d"},
    "heft_spiel": {"en": "Game of the month", "de": "Spiel des Monats"},
    "heft_neu": {"en": "Newly tested: %d", "de": "Neu getestet: %d"},
    "heft_nach": {"en": "Re-tested: %d", "de": "Nachgetestet: %d"},
    "heft_hits": {"en": "Hits: %d", "de": "Hits: %d"},
    "heft_gurke": {"en": "Lemon: %s", "de": "Gurke: %s"},
    "heft_charts": {"en": "Your charts", "de": "Deine Charts"},
    "heft_leer": {"en": "No ratings yet - rate a game from the context menu.",
                  "de": "Noch keine Wertungen - bewerte ein Spiel über das Kontextmenü."},
    "heft_hinweis": {"en": "Left/Right: other issue   B: back",
                     "de": "Links/Rechts: andere Ausgabe   B: zurück"},
    "csv_gespeichert": {"en": "Saved: %s (%d games)",
                        "de": "Gespeichert: %s (%d Spiele)"},
    "csv_fehler": {"en": "Could not write the CSV file",
                   "de": "CSV-Datei konnte nicht geschrieben werden"},
    "csv_leer": {"en": "No ratings to save yet",
                 "de": "Noch keine Wertungen zum Speichern"},
    "csv_system": {"en": "System", "de": "System"},
    "csv_spiel": {"en": "Game", "de": "Spiel"},
    "csv_stempel": {"en": "Stamp", "de": "Stempel"},
    "csv_datum": {"en": "Rated on", "de": "Bewertet am"},
    "csv_erste_wertung": {"en": "First rated", "de": "Erste Wertung"},
    "csv_spielzeit_h": {"en": "Play time (h)", "de": "Spielzeit (h)"},
    # --- Build 350: Heft-Tests von kultboy.com (fe/kultboy.py) ---
    "sys_kultboy_an": {
        "en": "Magazine reviews (Kultboy): ON",
        "de": "Heft-Tests (Kultboy): AN"},
    "sys_kultboy_aus": {
        "en": "Magazine reviews (Kultboy): OFF",
        "de": "Heft-Tests (Kultboy): AUS"},
    # Build 494
    "ctx_erfolge": {"en": "Achievements (RetroAchievements)",
                    "de": "Erfolge (RetroAchievements)"},
    "ctx_kultboy": {"en": "Magazine reviews (Kultboy)",
                    "de": "Heft-Tests (Kultboy)"},
    "kb_titel": {"en": "MAGAZINE REVIEWS", "de": "HEFT-TESTS"},
    "kb_suche": {"en": "Searching kultboy.com for %s ...",
                 "de": "Suche %s bei kultboy.com ..."},
    "kb_welches": {"en": "Which game is %s?", "de": "Welches Spiel ist %s?"},
    "kb_lade_liste": {"en": "Loading the reviews ...",
                      "de": "Lade die Tests ..."},
    "kb_lade_seite": {"en": "Loading %s ...", "de": "Lade %s ..."},
    "kb_lade_bild": {"en": "Loading page %d of %d ...",
                     "de": "Lade Seite %d von %d ..."},
    "kb_tests_titel": {"en": "Reviews: %s", "de": "Tests: %s"},
    "kb_abbrechen": {"en": "B: cancel", "de": "B: abbrechen"},
    "kb_weiter": {"en": "Any button: back", "de": "Beliebige Taste: zurück"},
    "kb_quelle": {"en": "Source: kultboy.com", "de": "Quelle: kultboy.com"},
    "kb_fehler_netz": {"en": "No network - magazine reviews need an internet connection.",
                       "de": "Kein Netz - Heft-Tests brauchen eine Internetverbindung."},
    "kb_fehler_zeit": {"en": "Kultboy is not answering right now.",
                       "de": "Kultboy antwortet gerade nicht."},
    "kb_fehler_nichts": {"en": "No review of this game found on Kultboy.",
                         "de": "Bei Kultboy kein Test zu diesem Spiel gefunden."},
    "kb_fehler_seite": {"en": "The Kultboy page could not be read.",
                        "de": "Die Kultboy-Seite war nicht lesbar."},
    "kb_fehler_gesperrt": {"en": "Kultboy refuses the request (not allowed there yet).",
                           "de": "Kultboy lehnt den Zugriff ab (dort noch nicht freigegeben)."},
    "kb_kein_scan": {"en": "This review has no scanned page.",
                     "de": "Zu diesem Test gibt es keine Heftseite."},
    "kb_bild_fehler": {"en": "The scanned page could not be shown.",
                       "de": "Die Heftseite ließ sich nicht anzeigen."},
    "kb_seite": {"en": "Page %d/%d", "de": "Seite %d/%d"},
    "kb_passend": {"en": "fitted", "de": "passend"},
    "kb_hinweis": {"en": "A zoom  D-pad move  L/R or Select turn page  B back",
                   "de": "A Zoom  Steuerkreuz verschieben  L/R oder Select blättern  B zurück"},
    # --- Build 351: die Zeitmaschine (fe/zeitmaschine.py) ---
    "zm_cat": {"en": "Time machine", "de": "Zeitmaschine"},
    "town_cat": {"en": "Dragend Town", "de": "Dragend Town"},
    "zm_titel": {"en": "TIME MACHINE", "de": "ZEITMASCHINE"},
    "zm_starten": {"en": "Start a time trip ...",
                   "de": "Zeitreise starten ..."},
    "zm_zurueck": {"en": "Back to the present",
                   "de": "Zurück in die Gegenwart"},
    "zm_anderes": {"en": "Another year ...", "de": "Anderes Jahr ..."},
    "zm_alle": {"en": "All games from %d", "de": "Alle Spiele aus %d"},
    "zm_wertungen": {"en": "Your ratings", "de": "Deine Wertungen"},
    "zm_vorbereiten": {"en": "Reading the years of your games - only once, Dragend remembers them.",
                       "de": "Die Jahre deiner Spiele werden gelesen - nur einmal, Dragend merkt sie sich."},
    "zm_fortschritt": {"en": "%d of %d games", "de": "%d von %d Spielen"},
    "zm_abbrechen": {"en": "B: cancel", "de": "B: abbrechen"},
    "zm_zaehlen": {"en": "Games from %d: %d",
                   "de": "Spiele aus %d: %d"},
    "zm_bereich": {"en": "Your collection: %d to %d",
                   "de": "Deine Sammlung: %d bis %d"},
    "zm_ohne": {"en": "No year known (left out): %d",
                "de": "Ohne Jahr (nicht dabei): %d"},
    "zm_hinweis": {"en": "Left/Right 1 year  Up/Down 10 years  A travel  B cancel",
                   "de": "Links/Rechts 1 Jahr  Hoch/Runter 10 Jahre  A reisen  B abbrechen"},
    "zm_keine": {"en": "None of your games has a known year yet - the time machine needs game info (System menu: Download game info).",
                 "de": "Noch keines deiner Spiele hat ein bekanntes Jahr - die Zeitmaschine braucht Spieledaten (Systemmenü: Spieldaten nachladen)."},
    "zm_gegenwart": {"en": "Back in the present.",
                     "de": "Zurück in der Gegenwart."},
    "sys_zm_an": {"en": "Time machine: ON", "de": "Zeitmaschine: AN"},
    "sys_zm_aus": {"en": "Time machine: OFF", "de": "Zeitmaschine: AUS"},
    # --- Build 354: Zufalls-Zock nur aus gewaehlten Systemen ---
    "sys_zz_systeme": {
        "en": "Random Pick systems: %s",
        "de": "Zufalls-Zock-Systeme: %s"},
    "zz_alle_kurz": {"en": "all", "de": "alle"},
    "zz_titel": {"en": "RANDOM PICK: SYSTEMS", "de": "ZUFALLS-ZOCK: SYSTEME"},
    "zz_alle_an": {"en": "All systems on", "de": "Alle Systeme an"},
    "zz_alle_aus": {"en": "All systems off", "de": "Alle Systeme aus"},
    "zz_anzahl": {"en": "%d of %d systems on, %d games in the pot",
                  "de": "%d von %d Systemen an, %d Spiele im Topf"},
    "zz_hinweis": {"en": "A/Left/Right on/off  B save",
                   "de": "A/Links/Rechts an/aus  B speichern"},
    "zz_gespeichert": {"en": "Random Pick systems saved.",
                       "de": "Zufalls-Zock-Systeme gespeichert."},
    "zz_keins_alle": {"en": "No system chosen - Random Pick draws from all systems again.",
                      "de": "Kein System gewählt - der Zufalls-Zock zieht wieder aus allen."},
    "zz_keine_spiele": {"en": "No games in the chosen systems - change them under System > Attract & random > Random Pick systems.",
                        "de": "In den gewählten Systemen gibt es keine Spiele - Auswahl unter System > Attract & Zufall > Zufalls-Zock-Systeme."},
    # --- Build 352: der Reise-Effekt (fe/reiseeffekt.py) ---
    "sys_zm_effekt_an": {
        "en": "Time travel effect: ON",
        "de": "Reise-Effekt: AN"},
    "sys_zm_effekt_aus": {
        "en": "Time travel effect: OFF",
        "de": "Reise-Effekt: AUS"},
    # --- Build 356: Sicherung & Umzug (fe/sicherung.py), Fehler melden
    # (fe/fehlerbericht.py) ---
    "sys_sicherung": {"en": "Backup & move to a new card",
                      "de": "Sicherung & Umzug"},
    # Build 369: Spielstaende sichern, Speicherplatz, Erklaerung im Menue.
    "sys_spielstaende": {"en": "Back up game saves",
                         "de": "Spielstände sichern"},
    # Build 442: Aufraeumen (fe/aufraeumen.py)
    "sys_aufraeumen": {"en": "Clean up (covers without a game)",
                       "de": "Aufräumen (Cover ohne Spiel)"},
    # Build 451: Spiele loeschen (fe/rom_loeschen.py)
    "sys_rom_loeschen_an": {
        "en": "Delete games: ALLOWED",
        "de": "Spiele löschen: ERLAUBT"},
    "sys_rom_loeschen_aus": {
        "en": "Delete games: OFF",
        "de": "Spiele löschen: AUS"},
    "sys_rom_papierkorb": {
        "en": "Game bin: %d games, %s",
        "de": "Papierkorb: %d Spiele, %s"},
    "ctx_rom_loeschen": {"en": "Delete game ...", "de": "Spiel löschen ..."},
    "rl_an_titel": {"en": "Allow deleting games?",
                    "de": "Spiele löschen erlauben?"},
    "rl_an_text": {
        "en": "Then X on a game shows \"Delete game\". It goes to a bin first and can be brought back. Save games always stay.",
        "de": "Dann steht bei X auf einem Spiel \"Spiel löschen\". Es kommt erst in einen Papierkorb und lässt sich zurückholen. Spielstände bleiben immer."},
    "rl_titel": {"en": "DELETE GAME", "de": "SPIEL LÖSCHEN"},
    "rl_welche": {"en": "Which version?", "de": "Welche Fassung?"},
    "rl_nur_diese": {"en": "Only: %s", "de": "Nur: %s"},
    "rl_alle_fassungen": {"en": "All %d versions", "de": "Alle %d Fassungen"},
    "rl_prueft": {"en": "Checking which files other games need",
                  "de": "Prüfe, welche Dateien andere Spiele brauchen"},
    "rl_dateien": {"en": "To the bin: %d files, %s",
                   "de": "In den Papierkorb: %d Dateien, %s"},
    "rl_zip_bleibt": {"en": "%s stays: %d other games need it.",
                      "de": "%s bleibt: %d andere Spiele brauchen sie."},
    "rl_zip_bleibt_immer": {"en": "%s stays, to be on the safe side.",
                            "de": "%s bleibt zur Sicherheit liegen."},
    "rl_korb_erklaerung": {
        "en": "Save games stay. Space is freed only when you empty the bin (System -> Games & cores).",
        "de": "Spielstände bleiben. Platz wird erst frei, wenn du den Papierkorb leerst (System -> Spiele & Cores)."},
    "rl_update_all": {
        "en": "Update All may download arcade games again.",
        "de": "Update All lädt Arcade-Spiele unter Umständen wieder herunter."},
    "rl_hinweis_weiter": {"en": "A continue   B cancel",
                          "de": "A weiter   B abbrechen"},
    "rl_hinweis_erlauben": {"en": "A allow   B cancel",
                            "de": "A erlauben   B abbrechen"},
    "rl_hinweis_zurueck": {"en": "B back", "de": "B zurück"},
    "rl_frage": {"en": "Delete this game?", "de": "Dieses Spiel löschen?"},
    "rl_abgebrochen": {"en": "Cancelled - nothing was deleted.",
                       "de": "Abgebrochen - nichts gelöscht."},
    "rl_fertig": {"en": "In the bin: %s", "de": "Im Papierkorb: %s"},
    "rl_abbild": {
        "en": "This is a hard disk image. It can hold several games and your save games - please delete it on the PC.",
        "de": "Das ist ein Festplatten-Abbild. Darin können mehrere Spiele und deine Spielstände liegen - bitte am PC löschen."},
    "rl_im_archiv": {
        "en": "The game is inside %s together with %d others. Dragend does not change archives.",
        "de": "Das Spiel liegt in %s zusammen mit %d anderen. Archive verändert Dragend nicht."},
    "rl_verknuepfung": {
        "en": "This is only a link to a file somewhere else - please delete it on the PC.",
        "de": "Das ist nur eine Verknüpfung auf eine Datei an anderer Stelle - bitte am PC löschen."},
    "rl_ausserhalb": {
        "en": "The file is not in a games folder. Dragend leaves it alone.",
        "de": "Die Datei liegt nicht in einem Spieleordner. Dragend fasst sie nicht an."},
    "rl_weg": {
        "en": "A file of this game is missing or cannot be read. Is the drive connected?",
        "de": "Eine Datei dieses Spiels fehlt oder ist nicht lesbar. Ist das Laufwerk angeschlossen?"},
    "rl_grund_leer": {"en": "There is nothing to delete.",
                      "de": "Es gibt nichts zu löschen."},
    "rl_grund_laufwerk": {"en": "Not possible on this drive.",
                          "de": "Auf diesem Laufwerk geht das nicht."},
    "rl_grund_karte": {"en": "The SD card is full or write-protected - nothing was deleted.",
                       "de": "Die SD-Karte ist voll oder schreibgeschützt - nichts gelöscht."},
    "rl_grund_schreibschutz": {
        "en": "A file could not be moved (write-protected?) - nothing was deleted.",
        "de": "Eine Datei ließ sich nicht verschieben (schreibgeschützt?) - nichts gelöscht."},
    "rl_korb_titel": {"en": "GAME BIN", "de": "SPIELE-PAPIERKORB"},
    "rl_korb_leer": {"en": "The bin is empty.", "de": "Der Papierkorb ist leer."},
    "rl_korb_leeren": {"en": "Empty the bin (%d games, %s)",
                       "de": "Papierkorb leeren (%d Spiele, %s)"},
    "rl_korb_frage": {"en": "Delete for good?", "de": "Endgültig löschen?"},
    "rl_korb_text": {"en": "%d games, %s. This cannot be undone.",
                     "de": "%d Spiele, %s. Das lässt sich nicht rückgängig machen."},
    "rl_unwiderruflich": {"en": "This cannot be undone.",
                          "de": "Das lässt sich nicht rückgängig machen."},
    "rl_korb_geleert": {"en": "Deleted for good: %d games, %s free.",
                        "de": "Endgültig gelöscht: %d Spiele, %s frei."},
    "rl_korb_rest": {"en": "%d stay: their drive is missing.",
                     "de": "%d bleiben: ihr Laufwerk fehlt."},
    "rl_zurueckholen": {"en": "Bring back", "de": "Zurückholen"},
    "rl_endgueltig": {"en": "Delete for good", "de": "Endgültig löschen"},
    "rl_wieder_da": {"en": "Back again: %s", "de": "Wieder da: %s"},
    "rl_zurueck_besetzt": {
        "en": "There is already a file with that name - nothing was changed.",
        "de": "Dort liegt schon eine Datei mit diesem Namen - nichts geändert."},
    "rl_zurueck_laufwerk": {
        "en": "The drive with this game is not connected.",
        "de": "Das Laufwerk mit diesem Spiel ist nicht angeschlossen."},
    "rl_zurueck_fehler": {"en": "That did not work - see the log.",
                          "de": "Das hat nicht geklappt - siehe Log."},
    "ar_titel": {"en": "CLEAN UP", "de": "AUFRÄUMEN"},
    "ar_erklaerung": {
        "en": "Finds covers and thumbnails of games that are gone. "
              "Nothing is removed before you confirm.",
        "de": "Sucht Cover und Miniaturen von Spielen, die es nicht mehr "
              "gibt. Ohne deine Bestätigung kommt nichts weg."},
    "ar_suchen": {"en": "See what can go", "de": "Nachsehen, was weg kann"},
    "ar_korb_leeren": {"en": "Empty the bin (%d, %s)",
                       "de": "Papierkorb leeren (%d, %s)"},
    "ar_korb_zurueck": {"en": "Bring everything back",
                        "de": "Alles zurückholen"},
    "ar_sucht": {"en": "Looking for covers without a game",
                 "de": "Suche Cover ohne Spiel"},
    "ar_sucht_mini": {"en": "Looking through thumbnails",
                      "de": "Sehe Miniaturen durch"},
    "ar_raeumt": {"en": "Cleaning up", "de": "Räume auf"},
    "ar_nichts": {"en": "All tidy - nothing to remove.",
                  "de": "Alles sauber - nichts zu tun."},
    "ar_abgebrochen": {"en": "Cancelled - nothing was removed.",
                       "de": "Abgebrochen - nichts entfernt."},
    "ar_fehler": {"en": "That did not work - see the log.",
                  "de": "Das ging nicht - siehe Protokoll."},
    "ar_download": {"en": "Covers are being downloaded - try again later.",
                    "de": "Cover werden gerade geladen - bitte später."},
    "ar_los": {"en": "Clean up: %d files, %s",
               "de": "Aufräumen: %d Dateien, %s"},
    "ar_mini": {"en": "Thumbnails: %d, %s",
                "de": "Miniaturen: %d, %s"},
    "ar_zeile": {"en": "%s: %d covers, %s", "de": "%s: %d Cover, %s"},
    "ar_viele": {"en": " - many, please check",
                 "de": " - viele, bitte prüfen"},
    "ar_gesperrt": {"en": "%s: drive missing",
                    "de": "%s: Laufwerk fehlt"},
    "ar_unlesbar": {"en": "%s: cannot be read",
                    "de": "%s: nicht lesbar"},
    "ar_mini_gesperrt": {
        "en": "Thumbnails: drive missing",
        "de": "Miniaturen: Laufwerk fehlt"},
    "ar_hinweis": {"en": "OK: on/off   Right: names   ESC: back",
                   "de": "OK: an/aus   Rechts: Namen   ESC: zurück"},
    "ar_namen_hinweis": {"en": "Up/Down: scroll   ESC: back",
                         "de": "Hoch/Runter: blättern   ESC: zurück"},
    "ar_weg_titel": {"en": "Is this folder gone for good?",
                     "de": "Gibt es diesen Ordner nicht mehr?"},
    "ar_weg_text": {
        "en": "%s was there before and is missing now. If the drive is "
              "just not connected, answer No.",
        "de": "%s war früher da und fehlt jetzt. Ist das Laufwerk nur "
              "nicht angeschlossen, dann Nein."},
    "ar_weg_ja": {"en": "Yes, forget it", "de": "Ja, vergessen"},
    "ar_nein": {"en": "No", "de": "Nein"},
    "ar_ja": {"en": "Yes", "de": "Ja"},
    "ar_frage": {"en": "Clean up now?", "de": "Jetzt aufräumen?"},
    "ar_frage_text": {
        "en": "%d covers go to the bin, %d thumbnails are deleted.",
        "de": "%d Cover in den Papierkorb, %d Miniaturen löschen."},
    "ar_korb_frage": {"en": "Delete the bin for good?",
                      "de": "Papierkorb endgültig leeren?"},
    "ar_korb_text": {"en": "%d covers, %s. This cannot be undone.",
                     "de": "%d Cover, %s. Das lässt sich nicht rückgängig "
                           "machen."},
    "ar_fertig": {
        "en": "Done: %d covers in the bin, %d thumbnails deleted (%s).",
        "de": "Fertig: %d Cover im Papierkorb, %d Miniaturen gelöscht "
              "(%s)."},
    "ar_korb_geleert": {"en": "Bin emptied: %d covers, %s.",
                        "de": "Papierkorb geleert: %d Cover, %s."},
    "ar_zurueckgeholt": {"en": "%d covers are back.",
                         "de": "%d Cover sind wieder da."},
    "ar_spiele_weg": {"en": "%d games gone - see: Clean up",
                      "de": "%d Spiele weg - siehe Aufräumen"},
    "sys_speicherplatz": {"en": "Storage overview",
                          "de": "Speicherplatz"},
    "spst_titel": {"en": "BACK UP GAME SAVES", "de": "SPIELSTÄNDE SICHERN"},
    "spst_jetzt": {"en": "Back up now", "de": "Jetzt sichern"},
    "spst_ziel": {"en": "Target: %s", "de": "Ziel: %s"},
    "spst_ziel_keins": {"en": "Target: none chosen - choose",
                        "de": "Ziel: keins gewählt - wählen"},
    "spst_ziel_weg": {"en": "Target: %s (not connected)",
                      "de": "Ziel: %s (nicht angeschlossen)"},
    "spst_auto_an": {"en": "Automatically every week: ON",
                     "de": "Automatisch jede Woche: AN"},
    "spst_auto_aus": {"en": "Automatically every week: OFF",
                      "de": "Automatisch jede Woche: AUS"},
    "spst_zurueck": {"en": "Restore a single save ...",
                     "de": "Einzeln zurückspielen ..."},
    "spst_zuletzt": {"en": "Last backup: %s", "de": "Zuletzt gesichert: %s"},
    "spst_nie": {"en": "never", "de": "noch nie"},
    "spst_info": {
        "en": "Copies saves/ and savestates/ to USB or NAS - only what "
              "changed. Nothing is ever deleted on the target; replaced "
              "versions go to 'alt'.",
        "de": "Kopiert saves/ und savestates/ auf USB oder NAS - nur, was "
              "sich geändert hat. Auf dem Ziel wird nie gelöscht; ersetzte "
              "Fassungen wandern nach 'alt'."},
    "spst_kein_ziel": {
        "en": "No USB drive or NAS found. Connect one, then choose it as "
              "target.",
        "de": "Kein USB-Laufwerk und kein NAS gefunden. Anschließen, dann "
              "als Ziel wählen."},
    "spst_ziel_waehlen": {"en": "WHERE TO?", "de": "WOHIN?"},
    "spst_art_usb": {"en": "USB", "de": "USB"},
    "spst_art_netz": {"en": "network", "de": "Netz"},
    "spst_laeuft": {"en": "Backing up ... %d of %d",
                    "de": "Sichere ... %d von %d"},
    "spst_fertig": {"en": "Done: %d new, %d changed, %d unchanged (%s)",
                    "de": "Fertig: %d neu, %d geändert, %d unverändert (%s)"},
    "spst_abgebrochen": {"en": "Stopped - the rest follows next time.",
                         "de": "Abgebrochen - der Rest kommt beim nächsten "
                               "Mal."},
    "spst_fehler": {"en": "Not backed up: %s", "de": "Nicht gesichert: %s"},
    "spst_wo": {"en": "On the target: %s", "de": "Auf dem Ziel: %s"},
    "spst_leer": {"en": "Nothing backed up on this target yet.",
                  "de": "Auf diesem Ziel ist noch nichts gesichert."},
    "spst_system_waehlen": {"en": "WHICH SYSTEM?", "de": "WELCHES SYSTEM?"},
    "spst_datei_waehlen": {"en": "%s - WHICH SAVE?",
                           "de": "%s - WELCHER SPIELSTAND?"},
    "spst_stand_fehlt": {"en": "not on card", "de": "fehlt auf Karte"},
    "spst_stand_gleich": {"en": "same", "de": "gleich"},
    "spst_stand_aelter": {"en": "card older", "de": "Karte älter"},
    "spst_stand_neuer": {"en": "CARD NEWER", "de": "KARTE NEUER"},
    "spst_frage": {"en": "Restore %s?", "de": "%s zurückspielen?"},
    "spst_ja": {"en": "Yes, restore", "de": "Ja, zurückspielen"},
    "spst_nein": {"en": "No", "de": "Nein"},
    "spst_frage_neuer": {
        "en": "The save on the card is NEWER (%s) than the backup (%s). "
              "Replace it anyway? The card's version is kept on the target "
              "under 'alt'.",
        "de": "Der Spielstand auf der Karte ist NEUER (%s) als die "
              "Sicherung (%s). Trotzdem ersetzen? Der Stand der Karte bleibt "
              "auf dem Ziel unter 'alt'."},
    "spst_frage_aelter": {
        "en": "Backup from %s. The card's version (%s) is kept on the target "
              "under 'alt'.",
        "de": "Sicherung vom %s. Der Stand der Karte (%s) bleibt auf dem "
              "Ziel unter 'alt'."},
    "spst_frage_fehlt": {"en": "Backup from %s. Not on the card yet.",
                         "de": "Sicherung vom %s. Auf der Karte noch nicht "
                               "da."},
    "spst_schon_gleich": {"en": "The card already has exactly this save.",
                          "de": "Auf der Karte liegt schon genau dieser "
                                "Spielstand."},
    "spst_zurueck_ok": {"en": "Restored: %s", "de": "Zurückgespielt: %s"},
    "spst_auto_gemacht": {"en": "Game saves backed up (%d new, %d changed)",
                          "de": "Spielstände gesichert (%d neu, %d geändert)"},
    "sp_titel": {"en": "STORAGE", "de": "SPEICHERPLATZ"},
    "sp_laufwerk": {"en": "%s: %s free of %s", "de": "%s: %s frei von %s"},
    "sp_knapp": {"en": "  - almost full!", "de": "  - fast voll!"},
    "sp_zaehle": {"en": "Counting ... %d of %d folders",
                  "de": "Zähle ... %d von %d Ordnern"},
    "sp_systeme": {"en": "Space per system (largest first):",
                   "de": "Platz je System (größtes zuerst):"},
    "sp_zeile": {"en": "%s  %s  (%d files, %s)",
                 "de": "%s  %s  (%d Dateien, %s)"},
    "sp_keine": {"en": "No game folders found.",
                 "de": "Keine Spieleordner gefunden."},
    "sp_hinweis": {"en": "Up/Down scroll - B back",
                   "de": "Hoch/Runter blättern - B zurück"},
    "ctx_erklaerung": {"en": "What does this do?", "de": "Was macht das?"},
    "erkl_vorgabe": {"en": "Default: %s", "de": "Vorgabe: %s"},
    "erkl_bedingt": {"en": "Shown: %s", "de": "Erscheint: %s"},
    "erkl_nur_de": {"en": "(this explanation is in German only)",
                    "de": ""},
    "sys_fehlerbericht": {"en": "Report a bug", "de": "Fehler melden"},
    "sich_titel": {"en": "BACKUP & MOVE", "de": "SICHERUNG & UMZUG"},
    "sich_jetzt": {"en": "Back up now", "de": "Jetzt sichern"},
    "sich_eintrag": {"en": "Restore %s  (%d files)",
                     "de": "Zurückspielen: %s  (%d Dateien)"},
    "sich_vorher": {"en": "before restore", "de": "vor dem Zurückspielen"},
    "sich_keine": {"en": "No backup yet.",
                   "de": "Noch keine Sicherung vorhanden."},
    "sich_nochmal": {"en": "Press A again to restore - B cancels",
                     "de": "A noch einmal: zurückspielen - B: abbrechen"},
    "sich_tasten": {"en": "A choose  B back",
                    "de": "A wählen  B zurück"},
    "sich_hinweis": {"en": "Ratings, favorites, collections, bookmarks and settings - no passwords or keys. To move: copy the ZIP from frontend/sicherung on the SD card into the same folder on the new card.",
                     "de": "Wertungen, Favoriten, Sammlungen, Merker und Einstellungen - ohne Passwörter und Schlüssel. Zum Umzug die ZIP aus frontend/sicherung auf der SD-Karte in denselben Ordner der neuen Karte kopieren."},
    "sich_gesichert": {"en": "Backed up: %d files.",
                       "de": "Gesichert: %d Dateien."},
    "sich_fehler": {"en": "Backup failed: %s", "de": "Sicherung fehlgeschlagen: %s"},
    "sich_abgebrochen": {"en": "Restore cancelled: %s - nothing was changed.",
                         "de": "Zurückspielen abgebrochen: %s - nichts verändert."},
    "sich_schreibfehler": {"en": "Writing failed: %s - the previous state is saved as a backup.",
                           "de": "Schreiben fehlgeschlagen: %s - der vorige Stand liegt als Sicherung bereit."},
    "sich_zurueck_titel": {"en": "RESTORED", "de": "ZURÜCKGESPIELT"},
    "sich_zurueck_zahlen": {"en": "%d files restored, %d removed.",
                            "de": "%d Dateien zurückgeschrieben, %d entfernt."},
    "sich_zurueck_vorher": {"en": "The previous state was saved as a backup as well.",
                            "de": "Der vorige Stand liegt zusätzlich als Sicherung bereit."},
    "sich_neustart": {"en": "The MiSTer restarts now so that everything takes effect.",
                      "de": "Der MiSTer startet jetzt neu, damit alles gilt."},
    "fb_titel": {"en": "ERROR REPORT", "de": "FEHLERBERICHT"},
    "fb_wird": {"en": "Creating error report ...",
                "de": "Fehlerbericht wird erstellt ..."},
    "fb_gespeichert": {"en": "Saved to:", "de": "Gespeichert unter:"},
    "fb_inhalt": {"en": "Contains: %s", "de": "Enthalten: %s"},
    "fb_hinweis": {"en": "On the PC: SD card, folder frontend/fehlerbericht - or over the network. Names, keys and passwords are blacked out.",
                   "de": "Am PC: SD-Karte, Ordner frontend/fehlerbericht - oder übers Netzwerk. Namen, Schlüssel und Passwörter sind geschwärzt."},
    "fb_fehler": {"en": "Error report failed: %s",
                  "de": "Fehlerbericht fehlgeschlagen: %s"},
    # --- Build 357: automatische Sicherung, Update mit Rueckfall ---
    "sich_auto_an": {"en": "Automatic (every week and before each update): ON",
                     "de": "Automatisch (jede Woche und vor jedem Update): AN"},
    "sich_auto_aus": {"en": "Automatic (every week and before each update): OFF",
                      "de": "Automatisch (jede Woche und vor jedem Update): AUS"},
    "sich_auto_meldung_an": {"en": "Automatic backup on.",
                             "de": "Automatische Sicherung an."},
    "sich_auto_meldung_aus": {"en": "Automatic backup off.",
                              "de": "Automatische Sicherung aus."},
    "sich_art_auto": {"en": "automatic", "de": "automatisch"},
    "sich_art_update": {"en": "before update", "de": "vor Update"},
    "sys_rueckfall": {"en": "Bring back the previous version",
                      "de": "Vorige Version zurückholen"},
    "rf_titel": {"en": "PREVIOUS VERSION", "de": "VORIGE VERSION"},
    "rf_installiert": {"en": "Installed: build %s", "de": "Installiert: Build %s"},
    "rf_eintrag": {"en": "Build %s  (saved %s)", "de": "Build %s  (gesichert %s)"},
    "rf_ist_installiert": {"en": "installed", "de": "installiert"},
    "rf_keine": {"en": "No version saved yet - from now on this happens by itself before every update.",
                 "de": "Noch keine Version gesichert - das passiert ab jetzt vor jedem Update von selbst."},
    "rf_nochmal": {"en": "Press A again to bring it back - B cancels",
                   "de": "A noch einmal: zurückholen - B: abbrechen"},
    "rf_schon": {"en": "This version is already installed.",
                 "de": "Diese Version ist schon installiert."},
    "rf_hinweis": {"en": "Before every update Dragend saves the running version (the last three). Ratings and settings stay. If Dragend does not start at all: MiSTer menu > Scripts > Frontend_Rueckfall.",
                   "de": "Vor jedem Update sichert Dragend die laufende Version (die letzten drei). Wertungen und Einstellungen bleiben. Startet Dragend gar nicht mehr: MiSTer-Menü > Scripts > Frontend_Rueckfall."},
    "rf_abgebrochen": {"en": "Not brought back: %s - nothing was changed.",
                       "de": "Zurückholen abgebrochen: %s - nichts verändert."},
    "rf_schreibfehler": {"en": "Writing failed: %s - the newer version is saved as well.",
                         "de": "Schreiben fehlgeschlagen: %s - die neuere Version liegt als Sicherung bereit."},
    "rf_fertig_titel": {"en": "VERSION BROUGHT BACK", "de": "VERSION ZURÜCKGEHOLT"},
    "rf_fertig": {"en": "Build %s is back (%d files).",
                  "de": "Build %s ist zurück (%d Dateien)."},
    "rf_daten_bleiben": {"en": "Ratings, favorites and settings are unchanged.",
                         "de": "Wertungen, Favoriten und Einstellungen sind unverändert."},
}

def _load_language():
    try:
        lang = open(LANGUAGE_FILE).read().strip()
        return lang if lang in ("en", "de") else "en"
    except OSError:
        return "en"

CURRENT_LANG = _load_language()

def set_language(lang):
    global CURRENT_LANG
    CURRENT_LANG = lang
    try:
        os.makedirs(os.path.dirname(LANGUAGE_FILE), exist_ok=True)
        with ATOMAR.datei(LANGUAGE_FILE) as f:
            f.write(lang)
    except OSError:
        pass

# BUILD 342: UMLEITUNG fuer die Weihnachtszeit. Solange die Deko laeuft,
# setzt fe/weihnachten.py hier "zufallszock_title" auf
# "zufallszock_title_xmas" (und die Aktion darunter genauso) - aus
# Zufalls-Zock wird Wichtel-Zock, an JEDER Stelle, die den Namen zeigt,
# ohne dass eine davon etwas davon wissen muss. Ausserhalb der Zeit ist
# das Woerterbuch leer, und t() kostet ein einziges dict.get mehr.
#
# SAISON_FASSUNGEN ist die feste Liste aller moeglichen Umleitungen -
# fuer die Stellen, die einen gespeicherten Namen wiedererkennen
# muessen, egal in welcher Jahreszeit er gespeichert wurde
# (fe/hauptseite.py, fe/art.py).
SAISON_FASSUNGEN = {
    "zufallszock_title": "zufallszock_title_xmas",
    "sys_zufallszock_action": "sys_zufallszock_action_xmas",
}
UMLEITUNG = {}


def alle_fassungen(key):
    """Alle Texte, unter denen dieser Schluessel je erscheinen kann -
    ueber alle Sprachen und beide Jahreszeiten."""
    raus = set()
    for k in (key, SAISON_FASSUNGEN.get(key)):
        for text in (TRANSLATIONS.get(k) or {}).values():
            if isinstance(text, str) and text:
                raus.add(text)
    return raus


def t(key, *fmt_args):
    """Uebersetzten Text fuer den aktuellen Sprachstand liefern.
    Faellt bei fehlendem Schluessel/fehlender Sprache auf Englisch
    bzw. den Schluessel selbst zurueck, statt abzustuerzen."""
    if UMLEITUNG:
        key = UMLEITUNG.get(key, key)
    entry = TRANSLATIONS.get(key)
    if entry is None:
        return key
    text = entry.get(CURRENT_LANG, entry.get("en", key))
    if fmt_args:
        try:
            return text % fmt_args
        except (TypeError, ValueError):
            return text
    return text

def current_lang():
    """Liefert IMMER den aktuellen Sprachstand - siehe Modul-Kommentar
    oben, warum ein direktes 'from fe.translations import CURRENT_LANG'
    an anderer Stelle gefaehrlich waere (eingefrorene Kopie)."""
    return CURRENT_LANG
