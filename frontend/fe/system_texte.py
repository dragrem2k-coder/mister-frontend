# -*- coding: utf-8 -*-
"""Die Texte fuer "Das Systemmenue erklaert" (Build 357).

SEIT BUILD 369 HIER, in fe/ statt in tools/: dieselben Texte erscheinen
jetzt auch im Frontend selbst (Kontextmenue -> "Was macht das?" an einem
Punkt des Systemmenues, siehe erklaerung_zu()). tools/ wird nicht
installiert; tools/system_erklaert.py holt die Daten von hier.

NUTZERWUNSCH: "eine PDF, die die Kategorie System und die ganzen
Einstellungen erklaert ... alles, was unter System ist, einmal
aufgelistet und darunter in einem Kasten beschrieben, was die
Einstellung fuer eine Funktion hat" - gewaehlt: Variante C (Karte mit
Bildschirm).

EINE QUELLE FUER JEDEN MENUEPUNKT. Hier steht je Aktion (der zweite Wert
eines Menue-Eintrags in fe/menu.py, z. B. "fast_scroll") ein fester
Name, die Erklaerung, die Vorgabe und die Marken. Daraus baut
tools/system_pdf_erzeugen.py die Seite und die PDF.
tools/test_system_erklaert.py haelt fest, dass jede Aktion des Menues
hier steht, in ihrer Gruppe und in der Reihenfolge des Menues - ein
neuer Menuepunkt ohne Erklaerung macht den Test rot.

FELDER JE EINTRAG (ein dict):
    kinds     die Aktionen, die dieser Eintrag erklaert (meist eine;
              zwei, wenn ein Punkt je nach Zustand eine andere Aktion hat,
              etwa ra_settings / ra_settings_missing)
    titel     der Name - fest, ohne den wechselnden Zustand
    text      was es tut, in ganzen Saetzen
    vorgabe   wie es nach der Installation steht; None = eine Aktion
    marken    "sofort", "neustart", "netz", "hdmi", "bedingt"
    bedingt   nur bei der Marke "bedingt": wann der Punkt erscheint

Die englischen Texte stehen in fe/system_texte_en.py (Build 462).
"""
import sys

GRUPPEN = [
    ("sys_group_look", "Aussehen",
     "Wie Dragend aussieht: Farben, Schrift, Hintergrund und "
     "Effekte.",
     [
         dict(kinds=("pakete",), titel="Layout-Pakete",
              text="Sieben fertige Zusammenstellungen aus Farben und "
                   "Ansichten, direkt auf der Hauptseite anprobieren. Links "
                   "und Rechts wechselt, A nimmt, B stellt alles zurück. Dein "
                   "bisheriges Aussehen bleibt in der Auswahl.",
              vorgabe=None, marken=("sofort",)),
         dict(kinds=("theme",), titel="Farbschema",
              text="Schaltet durch die Farbschemata: Dunkel, Hell, Retro-Grün, "
                   "Nachtblau, Kino, Neon, Papier, Bernstein, "
                   "dein eigenes und die freigeschalteten geheimen. Die "
                   "Akzentfarben der Systeme bleiben.",
              vorgabe="Dunkel", marken=("sofort",)),
         dict(kinds=("hintergrund",), titel="Hintergrundbild",
              text="Ein eigenes Bild hinter der Liste – aus "
                   "/media/fat/frontend/backgrounds (PNG oder JPEG), "
                   "abgedunkelt, damit die Schrift lesbar bleibt. Kostet beim "
                   "Scrollen nichts.",
              vorgabe="keines", marken=("sofort",)),
         dict(kinds=("schrift",), titel="Schrift",
              text="Die eigene Schrift von Dragend, die Schrift des MiSTer-OSD "
                   "oder eine bestimmte aus /media/fat/font – mit Probezeile "
                   "zum Vergleichen. Umlaute kommen immer aus der eigenen.",
              vorgabe="eigene", marken=("sofort",)),
         dict(kinds=("feinheiten",), titel="Feinheiten",
              text="Scrollbalken, Akzentbalken und Trennlinie. Sie werden mit "
                   "der Seite gezeichnet, nicht bei jedem Scrollschritt.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("pulse_effect",), titel="Markierungs-Schimmer",
              text="Die Auswahl hellt sich langsam auf und ab. Aus: eine "
                   "ruhige Fläche mit einem Strich in der Systemfarbe.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("zeitmaschine_an",),
              titel="Zeitmaschine",
              text="Die Kategorie Zeitmaschine: ein Jahr wählen und die Spiele "
                   "deiner Sammlung sehen, die genau in diesem Jahr erschienen "
                   "sind – mit deinen Wertungen von damals.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("zeitreise_effekt_an",), titel="Reise-Effekt",
              text="Blitz, Wirbel, ratternde Jahreszahl und Sound, wenn die "
                   "Zeitmaschine reist. Jede Taste überspringt ihn; aus geht "
                   "die Reise sofort los.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("weihnachten",), titel="Weihnachts-Deko",
              text="Schnee, Lichterkette, Mütze und Wichtel-Zock. "
                   "„automatisch“ schmückt vom 1. Dezember bis 6. Januar, "
                   "dazu „immer an“ und „aus“. Solange du blätterst, fällt kein "
                   "Schnee; nach etwa einer Sekunde Ruhe setzt er wieder "
                   "ein.",
              vorgabe="automatisch", marken=("sofort",)),
         dict(kinds=("ladebild",), titel="Ladebildschirm",
              text="Vor dem Start eines Spiels gut anderthalb Sekunden eine "
                   "kleine Animation mit Klang und dem Cover des Spiels, im "
                   "Stil des Systems: Streifen beim C64, Diskettenlaufwerk "
                   "beim Amiga, Modul, CD-Hülle oder Münzeinwurf. Jeder "
                   "Knopf startet sofort. „NUR BILD“ ohne Klang.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("theme_eigen_speichern",),
              titel="Farben als eigenes Schema speichern",
              text="Nimmt das gerade aktive Schema als Grundlage für dein "
                   "eigenes und schaltet es ein.",
              vorgabe=None, marken=("sofort",)),
         dict(kinds=("theme_eigen_bearbeiten",), titel="Eigenes Farbschema bearbeiten",
              text="Der Farb-Editor: jede Farbe im laufenden Betrieb ändern und "
                   "an einer Vorschauzeile sofort sehen. Gespeichert wird mit "
                   "„Speichern und aktivieren“. Bequemer mit Farbwählern, "
                   "Kontrast-Warnung, Export und Import: im Browser "
                   "(Verwaltung, Reiter „Farben“).",
              vorgabe=None, marken=("sofort",)),
         dict(kinds=("dragend_logo",), titel="Boot-Logo",
              text="Welches Logo beim Start erscheint: eines der mitgelieferten, "
                   "jedes Mal ein zufälliges oder neutral ohne Logo.",
              vorgabe="Dragend", marken=()),
         dict(kinds=("menu_bild",), titel="MiSTer-Hintergrund",
              text="Das Bild, das MiSTer beim Einschalten zeigt, bis Dragend "
                   "übernimmt: Dragend-Optik (Logo unten rechts) oder das "
                   "gewählte Bootlogo, groß und mittig wie im Intro – dann "
                   "geht MiSTers Bild nahtlos in Dragend über. Nur bei "
                   "MiSTer-Hintergrund „Bild“ (F1 im MiSTer-Menü). "
                   "Geschrieben wird menu.png – nie über ein eigenes menu.png "
                   "oder menu.jpg; Wallpaper bleiben.",
              vorgabe="MiSTers eigener", marken=("neustart",)),
         dict(kinds=("masken",), titel="Lochmaske",
              text="Legt eine von MiSTers Masken (Shadow_Masks, Presets) als "
                   "Gitter über das Bild – der Röhren-Look der Cores, auch im "
                   "Menü. Vier Modi: 1x, 2x, jeweils auch gedreht.",
              vorgabe="keine", marken=("sofort",)),
     ]),
    ("sys_group_lists", "Listen & Hauptseite",
     "Was in den Listen steht, in welcher Ordnung und wie sie sich "
     "bewegen.",
     [
         dict(kinds=("ansicht",), titel="Ansicht Spieleliste",
              text="Liste, Raster, Galerie oder Coverflow (nur HDMI). Geht "
                   "auch direkt mit F10 bzw. Select+Y am Pad.",
              vorgabe="Liste", marken=("sofort",)),
         dict(kinds=("ansicht_haupt",), titel="Ansicht Hauptseite",
              text="Liste, Raster, Galerie, Kachelwand, Dashboard oder "
                   "Karussell. Auch mit F10 auf der Hauptseite, Dragend "
                   "merkt sich beides.",
              vorgabe="Liste", marken=("sofort",)),
         dict(kinds=("hauptseite",), titel="Kategorien sortieren und ausblenden",
              text="Kategorien sortieren und ausblenden: links/rechts blendet "
                   "ein oder aus, Enter nimmt einen Eintrag auf und legt ihn "
                   "woanders ab. „System“ bleibt immer sichtbar und zuletzt.",
              vorgabe=None, marken=("sofort",)),
         dict(kinds=("versteckt",), titel="Ausgeblendete Einträge",
              text="Alles, was du über das Kontextmenü ausgeblendet hast – "
                   "einzeln oder alles auf einmal zurückholen. Auf der Karte "
                   "wird beim Ausblenden nichts gelöscht.",
              vorgabe=None, marken=("sofort",)),
         dict(kinds=("ordner_zuerst",), titel="Ordner: zuerst / hinten",
              text="Ob Ordner in der Liste vor oder hinter den Spielen stehen.",
              vorgabe="zuerst", marken=("sofort",)),
         dict(kinds=("favoriten_zuerst",), titel="Favoriten zuerst",
              text="Sammelt die Favoriten eines Ordners an seinem Anfang.",
              vorgabe="AUS", marken=("sofort",)),
         dict(kinds=("versionen",),
              titel="Ein Eintrag je Titel",
              text="Liegt ein Spiel in mehreren Fassungen vor (USA, Europe, "
                   "Rev 1 …), steht es einmal in der Liste. Die anderen: "
                   "Kontextmenü → Version wählen – die gewählte startet und "
                   "steht beim nächsten Mal vorn. Arcade-Spiele ebenso, mit "
                   "den Fassungen aus _alternatives – dort fragt der Start, "
                   "welche Version. Hacks bleiben eigene Einträge.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("multidisc",), titel="Mehrteilige Spiele bündeln",
              text="Spiele mit mehreren Discs (PSX, Mega-CD, Saturn) stehen "
                   "als ein Eintrag da; beim Start fragt Dragend „Welche "
                   "Disc?“.",
              vorgabe="AN", marken=()),
         dict(kinds=("scroll_tempo",), titel="Scrolltempo",
              text="0,5x bis 4x beim Halten einer Taste. Schneller geht nur "
                   "bis zu dem, was dein Gerät zeichnen kann; 3x und 4x "
                   "springen dafür mehrere Zeilen je Schritt.",
              vorgabe="1x", marken=("sofort",)),
         dict(kinds=("tastenlegende",), titel="Tastenlegende",
              text="„A:Öffnen B:Zurück X:Menü Y:Musik“ unten rechts, in den "
                   "Listen auch „L2:Favorit“ – nur auf HDMI und nur, wenn "
                   "Platz ist.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("ordner_zahlen",), titel="Spielzahl am Ordner",
              text="Zeigt am Ordner, wie viele Spiele darin stecken – durch "
                   "alle Unterordner gezählt, z. B. „Hacks [412]“. Nur in der "
                   "Listenansicht.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("einzelordner",),
              titel="Ordner mit einem Spiel",
              text="Liegt in einem Ordner nur ein Spiel, steht es als Spiel "
                   "da – mit Cover, Raster und Galerie – statt als Ordner. Die "
                   "Liste wird danach neu eingelesen.",
              vorgabe="als Spiel", marken=()),
         dict(kinds=("curated",), titel="Nur bekannte Spiele (Datenbank)",
              text="Zeigt nur Spiele, die in der Datenbank gefunden werden. "
                   "Hacks und Unbekanntes verschwinden aus der Liste.",
              vorgabe="AUS", marken=()),
         dict(kinds=("rom_filter",), titel="Beta, Demo, Nur-Japan ausblenden",
              text="Eine aufgeräumtere Liste ohne Vorabversionen und rein "
                   "japanische Fassungen. Aus erscheint jede ROM aus deinen "
                   "Ordnern. Die Liste wird danach neu eingelesen.",
              vorgabe="AUS", marken=()),
         dict(kinds=("cover_sofort",), titel="Cover beim Scrollen",
              text="In der Listenansicht erscheint das Cover auch beim "
                   "Blättern, nicht erst im Stillstand – wie in der Galerie. "
                   "Hältst du die Taste ganz durch, bleibt die Spalte bei "
                   "einzelnen Spielen kurz leer.",
              vorgabe="AUS", marken=("sofort",)),
         dict(kinds=("fast_scroll",), titel="Schnelles Scrollen",
              text="Beim Blättern wartet Dragend nicht auf den Bildaufbau – "
                   "jeder Schritt kommt schneller. Dafür kann währenddessen "
                   "kurz ein Bildriss zu sehen sein; im Stillstand ist das Bild "
                   "sauber wie immer.",
              vorgabe="AUS", marken=("sofort",)),
     ]),
    ("sys_group_picture", "Bild & Röhre",
     "Die Ausgabe auf Fernseher und Röhre: Ausgang, Rand und "
     "Testbild.",
     [
         dict(kinds=("crtmenu",), titel="Menü-Video: HDMI / CRT",
              text="Schaltet das Menü zwischen HDMI und Röhre (15 kHz) um und "
                   "trägt dafür den [Menu]-Block in MiSTer.ini ein (mit "
                   "Sicherung). Kommt nach dem Wechsel 20 Sekunden lang keine "
                   "Taste, schaltet Dragend von selbst zurück.",
              vorgabe="HDMI", marken=("neustart",)),
         dict(kinds=("overscan_x",), titel="Rand seitlich",
              text="Abstand zum linken und rechten Bildrand in Prozent – für "
                   "Röhren, die an den Seiten abschneiden.",
              vorgabe="7 %", marken=("sofort",)),
         dict(kinds=("overscan_y",), titel="Rand oben/unten",
              text="Abstand zum oberen und unteren Bildrand in Prozent – für "
                   "Röhren, die oben und unten abschneiden.",
              vorgabe="5 %", marken=("sofort",)),
         dict(kinds=("crt_test",), titel="Röhren-Testbild",
              text="Ein Service-Testbild wie bei echten Röhren: "
                   "Geometrie-Rahmen, Raster, Zentrierkreuz und Farbbalken. "
                   "Jede Taste führt zurück.",
              vorgabe=None, marken=()),
         dict(kinds=("fb_size",), titel="Menü-Auflösung",
              text="Stellt eine früher gewählte halbe oder viertel Auflösung "
                   "wieder auf voll. Nur zu sehen, solange so ein Wert in "
                   "der MiSTer.ini steht.",
              vorgabe=None, marken=("neustart", "hdmi")),
     ]),
    ("sys_group_sound", "Musik & Ton",
     "Alles, was man hört: Musik, Lautstärke und Navigationstöne.",
     [
         dict(kinds=("music",), titel="Musik",
              text="Hintergrundmusik an oder aus. Sie pausiert von selbst, "
                   "wenn ein Spiel startet. Y am Pad oder F5: nächstes Lied.",
              vorgabe="an", marken=("sofort",)),
         dict(kinds=("music_source",), titel="Musik-Quelle",
              text="Eigene MP3s aus /media/fat/music oder Internetradio "
                   "Rainwave mit fünf Kanälen (Game, OCReMix, Covers, "
                   "Chiptune, All).",
              vorgabe="MP3", marken=("sofort",)),
         dict(kinds=("volume",), titel="Lautstärke",
              text="Für Musik und Klicktöne zusammen, in Schritten von 20 % – "
                   "0 % ist stumm.",
              vorgabe="100 %", marken=("sofort",)),
         dict(kinds=("sfx",),
              titel="Navigationstöne",
              text="Kurze Klicktöne beim Bewegen, Bestätigen und Zurückgehen – "
                   "laufen neben der Musik.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("track_marquee",), titel="Musiktitel als Laufschrift",
              text="Der Titel des laufenden Liedes läuft als Laufschrift; aus "
                   "steht er fest.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("eq_effect",), titel="Equalizer-Balken",
              text="Kleine animierte Balken neben dem laufenden Musiktitel.",
              vorgabe="AN", marken=("sofort",)),
     ]),
    ("sys_group_covers", "Cover & Spieldaten",
     "Bilder und Texte zu den Spielen: nachladen, vorbereiten, "
     "prüfen.",
     [
         dict(kinds=("boxart_download",),
              titel="Cover nachladen",
              text="Lädt fehlende Cover: zuerst was MiSTer schon hat (Update "
                   "All, Artpacks), dann aus dem Netz (Webhost von Dragend, "
                   "Libretro, GitHub). Am besten "
                   "geeignet sind Boxarts, Screenshots und Anleitungen aus "
                   "Update All (Settings → Extra Content) – sie liegen genau "
                   "dort, wo das Frontend sucht. Seit Build 435 auf Wunsch "
                   "im Hintergrund: das Frontend bleibt bedienbar, im Spiel "
                   "pausiert der Download.",
              vorgabe=None, marken=("netz",)),
         dict(kinds=("gameinfo_download",), titel="Spieldaten nachladen",
              text="Lädt Jahr, Genre, Spielerzahl, Entwickler, Publisher "
                   "und Spielreihe zu deinen Spielen (libretro-Datenbank). "
                   "Ein zweiter Lauf lädt nur fehlende Datenbanken nach.",
              vorgabe=None, marken=("netz",)),
         dict(kinds=("thumb_prewarm",), titel="Miniaturen vorbereiten",
              text="Rechnet einmal alle Cover-Miniaturen vor, damit das "
                   "Blättern danach überall flüssig ist. Seit Build 436 "
                   "zuerst im Hintergrund: das Frontend bleibt bedienbar, "
                   "im Spiel pausiert es. „Jetzt hier“ ist schneller, dafür wartet man: "
            "je nach Sammlung Minuten bis Stunden.",
              vorgabe=None, marken=()),
         dict(kinds=("thumb_pruefen",), titel="Miniaturen prüfen",
              text="Zeigt je Kategorie, wie viele Cover es gibt und ob ihre "
                   "Miniaturen für den aktuellen Modus (CRT oder HDMI) schon "
                   "auf der SD-Karte liegen. Fehlt etwas, bereitet A genau "
                   "das nach. Beide Modi werden getrennt gespeichert und "
                   "bleiben beim Umschalten erhalten.",
              vorgabe=None, marken=()),
         dict(kinds=("fremdquellen",), titel="Fremdes Artwork",
              text="Füllt fehlende Cover und Spieldaten aus der "
                   "MiSTer-Datenbank unter /media/fat/docs (z. B. von "
                   "Update All). Eigene Cover werden nie ersetzt.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("cover_basis",), titel="Cover vom Basis-Spiel",
              text="Hacks ohne eigenes Cover zeigen das des Originals – etwa "
                   "alle Super-Mario-World-Hacks das Cover von Super Mario "
                   "World.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("kultboy_an",), titel="Heft-Tests (Kultboy)",
              text="Zeigt im Kontextmenü eines Spiels die Tests aus alten "
                   "Magazinen – Heft, Ausgabe, Wertung und die gescannte "
                   "Heftseite. Gespeichert wird nur, welche Kultboy-Seite zu "
                   "welchem Spiel gehört.",
              vorgabe="AUS", marken=("netz", "sofort")),
         dict(kinds=("scharf_verkleinern",), titel="Cover verkleinern",
              text="„weich“ mittelt beim Verkleinern über die Bildpunkte, "
                   "„scharf“ behält den Pixel-Look – auf der Röhre oft das "
                   "schönere Bild. Die Miniaturen werden beim Blättern neu "
                   "gerechnet.",
              vorgabe="weich", marken=("sofort",)),
         dict(kinds=("arbeitskopien",), titel="JPEG-Arbeitskopien",
              text="Legt beim Miniaturen-Vorbereiten neben jedes PNG-Cover "
                   "eine JPEG-Kopie – damit geht das Vorbereiten etwa fünfmal "
                   "schneller.",
              vorgabe="AUS", marken=()),
         dict(kinds=("thumb_auftrag",),
              titel="Miniaturen-Auftrag für den PC",
              text="Dieselbe Arbeit, an einen PC abgegeben: schreibt nur die "
                   "Auftragsdatei; das Programm pc_tools/dragend_miniaturen.py "
                   "rechnet dann am PC.",
              vorgabe=None, marken=()),
         dict(kinds=("thumb_clear",), titel="Miniaturen leeren",
              text="Löscht die vorgerechneten kleinen Cover, getrennt für CRT "
                   "und HDMI. Die Original-Cover bleiben; die Miniaturen "
                   "entstehen beim Blättern neu.",
              vorgabe=None, marken=()),
     ]),
    ("sys_group_games", "Spiele & Cores",
     "Was auf der Karte liegt und womit es startet.",
     [
         dict(kinds=("nachscan",), titel="Nur Geändertes nachlesen",
              text="Liest nur die Systeme neu, die sich geändert haben – nach "
                   "einem eingesteckten USB-Stick in Sekunden statt Minuten.",
              vorgabe=None, marken=("bedingt",),
              bedingt="nach einer gemeldeten Änderung an Speicher oder ROMs"),
         dict(kinds=("rescan",), titel="Spieleliste neu einlesen",
              text="Liest alle Spieleordner neu ein – SD-Karte, USB und Netz – "
                   "und vergisst dabei auch die gemerkten leeren Bildordner. "
                   "Bei großen Sammlungen dauert das eine Weile.",
              vorgabe=None, marken=()),
         dict(kinds=("rom_suche",), titel="ROM-Ordner suchen",
              text="Findet ROM-Ordner, die anders heißen („Super Nintendo“, "
                   "„SFC“) oder woanders liegen (z. B. /media/usb0/ROMs/snes) "
                   "– am Namen oder an den Dateien. Jeder Fund wird einzeln "
                   "bestätigt und gemerkt; verschoben wird nichts. Läuft "
                   "auch am Ende der Einrichtung.",
              vorgabe=None, marken=()),
         dict(kinds=("romwacht",), titel="ROM-Wächter",
              text="Merkt sofort, wenn in den ROM-Ordnern etwas dazukommt "
                   "oder fehlt (Linux meldet es), Netzlaufwerke prüft er "
                   "alle 4 Sekunden im Ruhemoment.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("cores",),
              titel="Core je System wählen",
              text="Liegen mehrere Fassungen eines Cores auf der Karte, wählst "
                   "du je System die, die startet. „automatisch“ nimmt die "
                   "neueste. Die Filtertaste zeigt alle, mehrere Fassungen "
                   "oder Systeme ohne Core.",
              vorgabe="automatisch", marken=("sofort",)),
         dict(kinds=("core_uebersicht",), titel="Core-Übersicht",
              text="Alle installierten Cores mit Ordner, Fassung und Alter in "
                   "Tagen; älter als ein Jahr ist hervorgehoben. OK wechselt "
                   "die Sortierung.",
              vorgabe=None, marken=()),
         dict(kinds=("core_neu",), titel="Core-Updates: was ist neu",
              text="Was der letzte update_all-Lauf geändert hat: neue, "
                   "verschwundene und aktualisierte Cores.",
              vorgabe=None, marken=("bedingt",),
              bedingt="wenn es einen Bericht gibt"),
         dict(kinds=("arcade_check",), titel="Arcade-Prüfung",
              text="Prüft jedes Arcade-Spiel: Core da, ROM-Datei da, jedes "
                   "Teil mit passender Prüfsumme. Zeigt, welche so nicht "
                   "starten und warum; alles steht in "
                   "frontend/arcade_pruefung.txt. Ändert nichts. Ein "
                   "einzelnes Spiel: Kontextmenü → Arcade-Spiel prüfen.",
              vorgabe=None, marken=()),
         dict(kinds=("computer_check",), titel="Computer-Check",
              text="Zeigt für C64, Amiga, CPC und DOS, was da ist und was "
                   "fehlt: Core, Spieleordner, Einstellungen, Kickstart, "
                   "Boot-ROMs.",
              vorgabe=None, marken=()),
         dict(kinds=("rom_loeschen_an",), titel="Spiele löschen",
              text="Erlaubt, dann steht bei X auf einem Spiel „Spiel "
                   "löschen“, auch bei Arcade. Es kommt erst in einen "
                   "Papierkorb. Mehrteilige Spiele gehen komplett, "
                   "Spielstände bleiben. Arcade-Dateien, die ein anderes "
                   "Spiel braucht, bleiben liegen.",
              vorgabe="AUS", marken=()),
         dict(kinds=("rom_papierkorb",), titel="Papierkorb",
              text="Gelöschte Spiele zurückholen oder endgültig löschen. "
                   "Erst das Leeren macht den Platz frei.",
              vorgabe=None, marken=()),
         dict(kinds=("stelle_an",), titel="Stelle im Spiel merken",
              text="Verlässt du ein Spiel mit der Pad-Kombination oder Esc, "
                   "merkt sich Dragend die Stelle samt Bild. Beim nächsten "
                   "Start wählst du „Weiterspielen“ oder „Neu starten“. Geht "
                   "bei NES, SNES, PSX, Game Boy, GBA, DS und Master System und "
                   "nutzt Savestate-Platz 4, wenn er frei ist.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("eigen_liste",), titel="Eigene Einstellungen je Spiel",
              text="Die Spiele, für die du im Kontextmenü eigene "
                   "Einstellungen eingeschaltet hast. Tasten, Filter und "
                   "Optionen des Cores gelten dort nur für dieses eine "
                   "Spiel. Hier schaltest du das wieder aus.",
              vorgabe=None, marken=()),
         dict(kinds=("romwacht_auto",), titel="Änderungen automatisch nachlesen",
              text="Liest ein geändertes System von selbst nach – 2 Sekunden "
                   "nach dem Kopieren, auch in der offenen Liste; du bleibst "
                   "auf demselben Spiel.",
              vorgabe="AN", marken=("sofort", "bedingt"),
              bedingt="wenn der ROM-Wächter an ist"),
         dict(kinds=("ra_umgehung",), titel="NES/SNES über RA-Core",
              text="Notlösung aus Build 378 für das MiSTer-Hauptprogramm vom "
                   "3.12.2026. Seit Build 385 schreibt das Frontend die "
                   "Ladenummer, die es verlangt, und NES und SNES laden "
                   "wieder mit dem normalen Core. Auf AUTOMATISCH startet "
                   "das Frontend sie trotzdem über den RA-Core.",
              vorgabe="AUS", marken=()),
         dict(kinds=("zaparoo",), titel="Zaparoo (NFC-Tags)",
              text="Startet Spiele per NFC-Kärtchen über das eigene Projekt "
                   "Zaparoo. Die Zeile nennt den Stand; darin stehen deine "
                   "zuletzt gespielten Spiele mit der Zeile, die du auf einen "
                   "Tag schreibst.",
              vorgabe=None, marken=()),
     ]),
    ("sys_group_attract", "Attract & Zufall",
     "Wenn niemand drückt, und wenn man sich nicht entscheiden kann.",
     [
         dict(kinds=("attract",), titel="Attract-Modus",
              text="Zeigt nach einer Weile ohne Eingabe nacheinander Spiele "
                   "mit Cover. OK startet das gezeigte, links/rechts wechselt "
                   "das System, jede andere Taste weckt auf.",
              vorgabe="AN", marken=("sofort",)),
         dict(kinds=("attract_delay",), titel="Attract startet nach",
              text="Wie lange ohne Eingabe, bis der Bildschirmschoner "
                   "startet – von 30 Sekunden bis 15 Minuten.",
              vorgabe="1,5 Minuten", marken=("sofort",)),
         dict(kinds=("attract_art",), titel="Attract zeigt",
              text="Nur Cover (wie bisher), Cover und Gameplay im Wechsel "
                   "(30 Sekunden Cover, dann läuft ein Spiel) oder nur "
                   "Gameplay. Gespielt wird nur auf Arcade und Modul-"
                   "Konsolen, die ohne BIOS und ohne Eingabe anlaufen. "
                   "Jede Taste beendet; Spielzeit, Erfolge und Spielstände "
                   "bleiben unberührt.",
              vorgabe="nur Cover", marken=("sofort",)),
         dict(kinds=("attract_spielzeit",),
              titel="Gameplay je Spiel",
              text="Wie lange ein Spiel im Attract-Modus läuft: 30 Sekunden "
                   "bis 3 Minuten. Viele Spiele zeigen ihre eigene Demo erst "
                   "nach 20 bis 60 Sekunden – darunter sieht man oft nur den "
                   "Titelbildschirm.",
              vorgabe="1 Minute", marken=("sofort", "bedingt"),
              bedingt="wenn der Attract-Modus Gameplay zeigt"),
         dict(kinds=("attract_systeme",), titel="Attract-Systeme",
              text="Welche Systeme der Attract-Modus zeigt – Cover und "
                   "Gameplay. Jedes System einzeln an oder aus, etwa nur "
                   "SNES und NES. Ist keines gewählt, zeigt er alle – auch "
                   "neu dazukommende.",
              vorgabe="alle", marken=("sofort",)),
         dict(kinds=("zufall_systeme",), titel="Zufalls-Zock-Systeme",
              text="Aus welchen Systemen der Zufalls-Zock zieht. Ist keines "
                   "gewählt, zieht er aus allen – auch aus neu dazukommenden.",
              vorgabe="alle", marken=("sofort",)),
         dict(kinds=("ziehung_spannung",), titel="Ziehung Spannung",
              text="Wie lange beim Zufalls-Zock die Titel mit Ton wie auf "
                   "einem Rad laufen: aus, 1, 2, 3 oder 5 Sekunden. Jede Taste "
                   "überspringt.",
              vorgabe="2 Sekunden", marken=("sofort",)),
     ]),
    ("sys_group_input", "Eingabe & Sprache",
     "Tasten, Pads und die Sprache der Oberfläche.",
     [
         dict(kinds=("language",), titel="Sprache",
              text="Deutsch oder Englisch – für alle Texte im Frontend.",
              vorgabe="bei der Einrichtung gewählt", marken=("sofort",)),
         dict(kinds=("remap",), titel="Tastenbelegung anpassen",
              text="Ein Assistent fragt nacheinander nach den Tasten – "
                   "Tastatur oder Pad. Esc bricht ab, ohne etwas zu ändern.",
              vorgabe=None, marken=()),
         dict(kinds=("remap_reset",), titel="Standardbelegung zurückholen",
              text="Setzt alle Tasten auf die Werkseinstellung zurück.",
              vorgabe=None, marken=("sofort",)),
         dict(kinds=("padtest",), titel="Controller-Test",
              text="Zeigt je Gerät, welche Taste gerade gedrückt ist. Eine "
                   "Taste 2 Sekunden halten oder Esc führt zurück.",
              vorgabe=None, marken=()),
         dict(kinds=("pad_wie_osd",), titel="Pad-Tasten wie im OSD",
              text="Jedes Pad, das im MiSTer-OSD unter „Define joypad "
                   "buttons“ eingerichtet ist, liegt im Frontend genauso: A "
                   "bestätigt, B geht zurück, dazu Steuerkreuz und L2/R2 "
                   "von dort. Automatisch an – außer du hast im Frontend "
                   "schon selbst getauscht oder eine eigene Pad-Belegung.",
              vorgabe="automatisch", marken=("sofort",)),
         dict(kinds=("swap_ok_back",), titel="Bestätigen/Abbrechen tauschen",
              text="Für Pads, auf denen A und B andersherum liegen als "
                   "erwartet – ein Schalter statt der ganzen Belegung.",
              vorgabe="AUS", marken=("sofort",)),
         dict(kinds=("y_favorit",), titel="Y-Taste in Listen",
              text="Was Y am Pad in den Listen macht: den nächsten Titel "
                   "der Musik oder den Favoriten. Bei „Favorit“ wechselt "
                   "L2 dort den Titel. Die Hauptseite, Select + Y und die "
                   "Tastatur bleiben, wie sie sind.",
              vorgabe="Musik", marken=("sofort",)),
         dict(kinds=("pad_ausstieg",),
              titel="Ausstieg am Pad",
              text="Welche Tasten im Spiel zurück ins Frontend führen: "
                   "L+R+Select+Start oder L+R+L2+R2. Automatisch nehmen "
                   "Pads im PlayStation-Classic-Modus die Schultertasten – "
                   "ihr Empfänger meldet sich bei Select-Kombinationen neu an.",
              vorgabe="automatisch", marken=("sofort",)),
     ]),
    ("sys_group_net", "Netzwerk & Stream",
     "Die Verbindung nach draußen: WLAN, Verwaltung im Browser, "
     "Stream.",
     [
         dict(kinds=("netzwerk",), titel="Netzwerk & Bluetooth",
              text="Zeigt LAN und WLAN mit IP-Adresse, beim WLAN Netz und "
                   "Signal, und ob ein Bluetooth-Stick erkannt ist. Von hier "
                   "startet MiSTers eigenes wifi.sh zum Einrichten des WLANs "
                   "und btpair zum Koppeln eines Pads.",
              vorgabe=None, marken=()),
         dict(kinds=("verwaltung",), titel="Verwaltung im Browser",
              text="Eine Seite im Heimnetz (Adresse steht in der Zeile, "
                   "Port 8090): ROMs je System ansehen, am Fernseher "
                   "starten, hochladen und löschen – gelöschte landen im "
                   "Papierkorb des Laufwerks und lassen sich "
                   "wiederherstellen. Nur aus dem Heimnetz erreichbar.",
              vorgabe="AUS", marken=("sofort", "netz")),
         dict(kinds=("verwaltung_pin",), titel="Browser-PIN",
              text="Schützt die Verwaltung im Browser mit vier Ziffern. "
                   "Einschalten lost eine neue PIN aus, die hier steht; "
                   "der Browser fragt einmal danach. Fünf falsche Versuche "
                   "sperren eine Minute.",
              vorgabe="AUS", marken=("sofort",)),
         dict(kinds=("handy",), titel="Handy-Seite",
              text="Zeigt einen QR-Code für das Handy. Die Seite dahinter "
                   "sucht in allen Spielen, auch Arcade und gezippten ROMs, "
                   "und startet sie am Fernseher. Gehört zur Verwaltung im "
                   "Browser: gleicher Schalter, gleiche PIN.",
              vorgabe=None, marken=("netz",)),
         dict(kinds=("stream_overlay",), titel="Stream-Overlay",
              text="Eine Seite für OBS, die im Stream zeigt, was gerade "
                   "ausgewählt ist – Cover, Titel, System, Spielzeit, "
                   "RetroAchievements. Dazu Tasten-Anzeige, Timer, "
                   "Todeszähler und Chat-Abstimmung. Eingestellt wird im "
                   "Browser unter :8080/admin.",
              vorgabe="AUS", marken=("neustart", "netz")),
     ]),
    ("sys_group_start", "Start & Updates",
     "Was beim Einschalten passiert, und wie Neues auf die Karte "
     "kommt.",
     [
         dict(kinds=("autostart",), titel="Autostart",
              text="Ob Dragend zusammen mit dem MiSTer startet. Ohne Autostart "
                   "startest du es über Scripts → Frontend_Start.",
              vorgabe="AN nach der Installation", marken=("neustart",)),
         dict(kinds=("osd_beta",), titel="Dragend-OSD (Beta)",
              text="Dragend ersetzt das MiSTer-Menü, auf Wunsch auf HDMI und "
                   "Röhre gleichzeitig. Hier schaltest du es ein und wieder "
                   "aus. Beim ersten Mal wird es eingerichtet, dafür ist "
                   "Internet nötig. Das Original bleibt auf der Karte. Ganz "
                   "entfernen: Scripts, Frontend_OSD_Beta.",
              vorgabe="AUS", marken=("netz", "neustart")),
         dict(kinds=("network_wait",), titel="Auf NAS warten",
              text="Wartet beim Start auf das Netz und darauf, dass sich die "
                   "ROM-Ordner nicht mehr ändern – für ROMs auf einem NAS. "
                   "Steht eine Netzfreigabe im MiSTer-Autostart, schaltet "
                   "Dragend das von selbst an („automatisch erkannt“).",
              vorgabe="automatisch", marken=()),
         dict(kinds=("timezone",), titel="Zeitzone",
              text="Der Versatz zu UTC in halben Stunden (z. B. UTC+1 Winter, "
                   "UTC+2 Sommer). Die Uhr holt Dragend selbst aus dem Netz – "
                   "MiSTer hat keine Uhr mit Batterie.",
              vorgabe="UTC", marken=("sofort",)),
         dict(kinds=("update_check",), titel="Auf Updates prüfen",
              text="Fragt beim Start nach, ob es eine neue Fassung gibt, und "
                   "bietet sie zum Installieren an. Vor jedem Update sichert "
                   "Dragend seit Build 357 die laufende Fassung.",
              vorgabe="AN", marken=("netz",)),
         dict(kinds=("update_all",), titel="update_all ausführen",
              text="Startet MiSTers vorhandenes update_all (Cores und "
                   "Firmware). Die Zeile nennt den letzten Lauf; fehlt "
                   "update_all, sagt sie das.",
              vorgabe=None, marken=("netz",)),
         dict(kinds=("rueckfall",), titel="Vorige Version zurückholen",
              text="Läuft ein neuer Build nicht rund, kommt die vorige "
                   "Fassung zurück (zweimal A, dann Neustart). Wertungen und "
                   "Einstellungen bleiben. Startet Dragend gar nicht mehr: "
                   "MiSTer-Menü → Scripts → Frontend_Rueckfall.",
              vorgabe=None, marken=("neustart",)),
         dict(kinds=("setup_wizard",), titel="Einrichtung erneut starten",
              text="Der Einrichtungs-Assistent: Sprache, Bildschirm, Zeitzone, "
                   "RetroAchievements, Boxart, Spieldaten und das Suchen der "
                   "Spiele. Jeder Schritt lässt sich überspringen.",
              vorgabe=None, marken=()),
     ]),
    ("sys_group_help", "Sicherung & Hilfe",
     "Damit nichts verloren geht, und wenn etwas klemmt.",
     [
         dict(kinds=("erste_hilfe",), titel="Erste Hilfe",
              text="Sieht nach, ob alles am richtigen Platz liegt: Spiele "
                   "im Ordner games, Spiele in fremden Ordnern wie „roms“, "
                   "falsch benannte Systemordner, Arcade-ROMs, Cover, "
                   "Speicherplatz und Internet. Zu "
                   "jedem Befund steht, was zu tun ist. Es wird nichts "
                   "verändert.",
              vorgabe=None, marken=()),
         dict(kinds=("sicherung",), titel="Sicherung & Umzug",
              text="Wertungen, Favoriten, Sammlungen, Spielzeiten, Merker und "
                   "Einstellungen in eine ZIP – ohne Passwörter und "
                   "Schlüssel. Zurückspielen mit zweimal A, danach Neustart. "
                   "Automatisch jede Woche und vor jedem Update.",
              vorgabe="automatisch AN", marken=()),
         dict(kinds=("spielstaende",), titel="Spielstände sichern",
              text="Kopiert saves/ und savestates/ auf einen USB-Stick, eine "
                   "USB-Platte oder ein NAS – nur, was sich geändert hat. Auf "
                   "dem Ziel wird nie etwas gelöscht; ersetzte Fassungen "
                   "wandern nach „alt“. Auf Wunsch automatisch jede Woche. "
                   "Zurückgespielt wird einzeln und mit Rückfrage, damit nie "
                   "ein neuerer Spielstand überschrieben wird.",
              vorgabe="automatisch AUS", marken=()),
         dict(kinds=("speicherplatz",), titel="Speicherplatz",
              text="Wie viel auf SD-Karte, USB und NAS frei ist, und wie viel "
                   "jedes System belegt – größtes zuerst. Das Zählen läuft "
                   "im Hintergrund; es wird nur gelesen.",
              vorgabe=None, marken=()),
         dict(kinds=("aufraeumen",), titel="Aufräumen",
              text="Sucht Cover und Miniaturen von Spielen, die es nicht "
                   "mehr gibt, und zeigt je System Anzahl und Größe. Cover "
                   "kommen erst in einen Papierkorb und lassen sich "
                   "zurückholen, bis du ihn leerst. Fehlt ein USB-Laufwerk "
                   "oder NAS, werden dessen Systeme übersprungen. Spiele "
                   "und /media/fat/docs bleiben unberührt.",
              vorgabe=None, marken=()),
         dict(kinds=("fehlerbericht",), titel="Fehler melden",
              text="Packt Protokoll, Absturzprotokoll, den letzten Bench und "
                   "einen Steckbrief des Geräts in eine ZIP in "
                   "frontend/fehlerbericht – Namen, Schlüssel und Passwörter "
                   "geschwärzt. Am besten direkt nach dem Fehler.",
              vorgabe=None, marken=()),
         dict(kinds=("redraw",), titel="Anzeige neu aufbauen",
              text="Liest die Bildschirmgröße neu und zeichnet alles neu – "
                   "falls das Bild nach einer Änderung im MiSTer-OSD "
                   "verschoben oder falsch groß ist.",
              vorgabe=None, marken=()),
     ]),
    ("sys_group_ra", "RetroAchievements",
     "Erfolge von retroachievements.org: Fortschritt, Profil und die "
     "Popups, die MiSTer selbst zeigt.",
     [
         dict(kinds=("ra_status",), titel="RetroAchievements: Konto",
              text="Zeigt, mit welchem RA-Namen Dragend verbunden ist, und holt "
                   "den Fortschritt neu. Ohne Einrichtung steht hier „nicht "
                   "eingerichtet“: dazu gehören zwei Zeilen – RA-Name und "
                   "Web-API-Schlüssel – in /media/fat/frontend/retroachievements.cfg.",
              vorgabe=None, marken=("netz",)),
         dict(kinds=("ra_toggle",), titel="Erfolge anzeigen",
              text="Pausiert Fortschritt, Abzeichen und RA-Listen in Dragend. "
                   "Spiele mit RA-fähigem Core starten trotzdem ganz normal.",
              vorgabe="AN", marken=("sofort", "bedingt"),
              bedingt="wenn ein RA-Konto eingerichtet ist"),
         dict(kinds=("ra_profil",), titel="RA-Profil",
              text="Deine Punkte (Hardcore, Softcore, True Points), dein Rang, "
                   "wie viele Spiele deiner Sammlung gemeistert oder angefangen "
                   "sind und die zuletzt freigeschalteten Erfolge. Ohne Netz "
                   "wenigstens die Zahlen deiner Sammlung.",
              vorgabe=None, marken=("netz", "bedingt"),
              bedingt="wenn RetroAchievements eingerichtet und an ist"),
         dict(kinds=("ra_settings", "ra_settings_missing"),
              titel="Popups & Anzeige",
              text="Stellt die Popups ein, die MiSTer selbst bei einem Erfolg "
                   "zeigt – und Ton und Hardcore, wenn dein RA-Programm sie "
                   "kennt. Das hängt an MiSTers eigener Datei "
                   "/media/fat/retroachievements.cfg; Dragend ändert darin nur "
                   "die eine Zeile, um die es geht, und legt sie nie an.",
              vorgabe=None, marken=("bedingt",),
              bedingt="sinnvoll, wenn RA in MiSTer selbst eingerichtet ist"),
     ]),
    ("sys_group_town", "Dragend Town",
     "Chatten, Nachrichten schreiben und sehen, wer gerade da ist und was "
     "er spielt. Zum Anmelden brauchst du nur die Adresse der Town und einen "
     "Spitznamen, Discord ist nicht nötig. Danach steht Dragend Town auch "
     "auf der Hauptseite. Gemeldet wird nur, was du einschaltest.",
     [
         dict(kinds=("town_anmelden",), titel="Bei der Town anmelden / Mein Zugang",
              text="Adresse der Town (vom Betreiber) und Spitzname eingeben, "
                   "mit dem Pad oder einer Tastatur, und wählen, was andere "
                   "sehen dürfen. Den Schlüssel legt Dragend selbst an. Bist "
                   "du schon angemeldet, kannst du dich hier neu anmelden "
                   "oder abmelden: Dabei werden deine Daten in der Town "
                   "gelöscht. Der Town-Bot muss 2.4 oder neuer sein.",
              vorgabe=None, marken=("netz",)),
         dict(kinds=("town_test",), titel="Testnachricht / Einrichten",
              text="Ist Town eingerichtet, schickt dieser Punkt eine "
                   "Testnachricht – mit dem Town-Bot prüft er die "
                   "Verbindung. Sonst steht hier der Weg über Discord: im Browser "
                   "die Verwaltung öffnen (http://<MiSTer>:8090), Reiter "
                   "„Town“, Webhook-Adresse oder Server und Schlüssel aus "
                   "/anmelden eintragen. Beides ist geheim und wird im "
                   "Fehlerbericht geschwärzt.",
              vorgabe=None, marken=("netz",)),
         dict(kinds=("town_fenster",), titel="Verlauf & Nachrichten",
              text="Links der Chat, auch mit dem, was direkt in Discord "
                   "geschrieben wird, rechts, wer was spielt und welche "
                   "Erfolge es gab. Links/Rechts wechselt. A oder ein "
                   "Buchstabe auf der Tastatur schreibt in den Kanal, mit "
                   "dem Pad gibt es Schnellnachrichten. Y öffnet die Post. "
                   "Auch im Kontextmenü.",
              vorgabe=None, marken=("netz", "bedingt"),
              bedingt="mit dem Town-Bot"),
         dict(kinds=("town_post",), titel="Post",
              text="Nachrichten von Spieler zu Spieler: lesen, antworten, "
                   "löschen, jemanden blockieren oder wieder freigeben. "
                   "Neue Post steht unten auf der Hauptseite. Die "
                   "Nachrichten laufen über den Town-Bot – wer ihn "
                   "betreibt, könnte sie lesen.",
              vorgabe=None, marken=("netz", "bedingt"),
              bedingt="mit dem Town-Bot"),
         dict(kinds=("town_tafel",), titel="Wer ist am MiSTer",
              text="Fragt den Town-Bot, wer gerade am MiSTer ist und was "
                   "gespielt wird, dazu die Bestenlisten der Woche "
                   "(Spielzeit und RA-Erfolge). Alle 30 Sekunden neu; "
                   "jede Taste führt zurück.",
              vorgabe=None, marken=("netz", "bedingt"),
              bedingt="mit dem Town-Bot (Server und Schlüssel aus "
                      "/anmelden)"),
         dict(kinds=("town_quiz",), titel="Retro-Quiz des Tages",
              text="Zehn Fragen aus den Daten deiner Spiele: Entwickler, "
                   "Jahr, Gattung. Richtig gibt 100 Punkte, wer schnell ist, "
                   "bis zu 50 dazu. Jeden Tag neue Fragen; es zählt der "
                   "erste Versuch des Tages, danach ist es Übung. Mit Town geht das Ergebnis in die Tagesliste "
                   "(Discord: /quiz). Braucht nachgeladene Spieledaten.",
              vorgabe=None, marken=()),
         dict(kinds=("town_vergleich",),
              titel="Geschmack vergleichen",
              text="Einen Mitspieler wählen: wie viele Spiele ihr beide "
                   "bewertet habt, wie gleich euer Geschmack ist (100 % "
                   "heißt: immer dieselbe Wertung), wo ihr am weitesten "
                   "auseinanderliegt – und was er mag, das in deiner "
                   "Sammlung steht und du noch nicht bewertet hast.",
              vorgabe=None, marken=("bedingt",),
              bedingt="wenn Wertungen geteilt werden"),
         dict(kinds=("netplay_raeume",), titel="Netplay-Räume",
              text="Zeigt die offenen Räume deines Netplay-Servers "
                   "(misternetplay ab v0.8): wer wartet, mit welchem Spiel. "
                   "A tritt bei – Dragend startet die Raum-Datei, die das "
                   "Netplay-Hauptprogramm des MiSTer anlegt, genau wie "
                   "Netplay → Join im MiSTer-Menü. Der Punkt erscheint nur, "
                   "wenn Netplay-Cores auf der Karte liegen; fehlt noch "
                   "etwas (netplay_on, server= in netplay.ini), steht dort, "
                   "was. Geht auch ohne Town.",
              vorgabe=None, marken=("netz", "bedingt"),
              bedingt="wenn Netplay-Cores auf der Karte liegen"),
         dict(kinds=("netplay_einrichten",), titel="Netplay einrichten",
              text="Holt Adresse und Schlüssel des Netplay-Servers beim "
                   "Town-Bot (ab 2.1), schlägt deinen Town-Namen vor, lädt "
                   "misternetplay v0.8, prüft jede Datei und trägt alles in "
                   "netplay.ini ein – mit dem Pad, ohne Tastatur. Danach "
                   "auf Wunsch netplay_on (Neustart). Der Schlüssel wird "
                   "nie angezeigt. Ohne Town: Scripts → Frontend Netplay "
                   "Einrichten (mit Tastatur).",
              vorgabe=None, marken=("netz", "bedingt"),
              bedingt="mit dem Town-Bot"),
         dict(kinds=("town_spielt",), titel="„Spielt gerade“ melden",
              text="Beim Start eines Spiels schreibt Dragend „<Spitzname> "
                   "spielt <Spiel> (<System>)“ in den Kanal. Dasselbe Spiel "
                   "wird höchstens alle 15 Minuten gemeldet; die Vorführung "
                   "meldet nichts.",
              vorgabe="AUS", marken=("sofort", "netz", "bedingt"),
              bedingt="wenn Town eingerichtet ist"),
         dict(kinds=("town_erfolge",), titel="RA-Erfolge melden",
              text="Schaltest du im Spiel einen RetroAchievements-Erfolg "
                   "frei, steht er mit Punkten im Kanal. Braucht ein "
                   "eingerichtetes RA-Konto in Dragend.",
              vorgabe="AUS", marken=("sofort", "netz", "bedingt"),
              bedingt="wenn Town eingerichtet ist"),
         dict(kinds=("town_netplay_an",), titel="Netplay-Suche im Kontextmenü",
              text="Bringt im Kontextmenü jedes Spiels den Punkt „Mitspieler "
                   "suchen (Discord)“. Er schreibt „<Spitzname> sucht "
                   "Mitspieler fürs Netplay: <Spiel>“ in den Kanal – "
                   "verabreden kann man sich dann dort.",
              vorgabe="AUS", marken=("sofort", "bedingt"),
              bedingt="wenn Town eingerichtet ist"),
         dict(kinds=("town_tafel_an",), titel="Mich auf der Tafel zeigen",
              text="Schickt dem Town-Bot jede Minute ein Lebenszeichen – "
                   "„im Menü“ oder das Spiel, wenn auch „Spielt gerade“ an "
                   "ist. Ausschalten nimmt dich sofort von der Tafel.",
              vorgabe="AUS", marken=("sofort", "netz", "bedingt"),
              bedingt="mit dem Town-Bot"),
         dict(kinds=("town_ticker_an",), titel="Ticker auf der Hauptseite",
              text="Unten auf der Hauptseite läuft durch, was in der Town "
                   "passiert: wer was spielt, Erfolge, Wertungen, Quiz und "
                   "Nachrichten – alle 8 Sekunden die nächste Meldung der "
                   "letzten 12 Stunden, die eigenen nicht. Nur ab 640 "
                   "Punkten Breite (HDMI); geholt wird einmal je Minute.",
              vorgabe="AUS", marken=("sofort", "netz", "hdmi", "bedingt"),
              bedingt="mit dem Town-Bot"),
         dict(kinds=("town_post_an",), titel="Nachrichten empfangen",
              text="Erst wenn das an ist, können dir andere schreiben und du "
                   "ihnen. Ausschalten nimmt dich aus der Liste der "
                   "Empfänger.",
              vorgabe="AUS", marken=("sofort", "netz", "bedingt"),
              bedingt="mit dem Town-Bot"),
         dict(kinds=("town_dm_an",), titel="Auch als Discord-Nachricht",
              text="Schickt jede Freundesnachricht zusätzlich als "
                   "Direktnachricht in Discord – praktisch, wenn du gerade "
                   "nicht am MiSTer bist.",
              vorgabe="AUS", marken=("sofort", "netz", "bedingt"),
              bedingt="wenn Freundesnachrichten an sind"),
         dict(kinds=("town_wertungen_an",),
              titel="Wertungen teilen",
              text="Deine Wertungen gehen an den Town-Bot, und du siehst "
                   "die der anderen: die Town-Wertung (Schnitt ab 2 "
                   "Wertungen) im Steckbrief, „Town-Meinungen“ im "
                   "Kontextmenü, den Ordner „Dragend Town“ im Testarchiv "
                   "und das Spiel der Woche auf der Tafel. Geschickt werden "
                   "nur Spielname, System und Prozente. Wer nicht teilt, "
                   "sieht keine fremden Wertungen; Ausschalten löscht deine "
                   "beim Bot.",
              vorgabe="AUS", marken=("sofort", "netz", "bedingt"),
              bedingt="mit dem Town-Bot (ab 1.7) und eingeschalteten "
                      "Wertungen"),
     ]),
    ("sys_group_stats", "Statistiken & Erfolge",
     "Was Dragend über dein Spielen mitzählt – und die eigenen "
     "Wertungen im Heft-Stil.",
     [
         dict(kinds=("top10_time",), titel="Top 10: meistgespielt",
              text="Die zehn Spiele mit der längsten Gesamtspielzeit. Ladezeiten "
                   "und abgebrochene Starts zählen nicht mit.",
              vorgabe=None, marken=()),
         dict(kinds=("top10_launches",), titel="Top 10: meistgestartet",
              text="Die zehn Spiele, die du am häufigsten gestartet hast.",
              vorgabe=None, marken=()),
         dict(kinds=("milestones",), titel="Meine Erfolge",
              text="Dragends eigene Meilensteine – Spielzeit, Starts, entdeckte "
                   "Systeme, durchgespielte Spiele – mit Fortschritt, dazu "
                   "versteckte Erfolge, die erst nach dem Erreichen verraten, "
                   "worum es ging. Unabhängig von RetroAchievements.",
              vorgabe=None, marken=()),
         dict(kinds=("trophy_room",), titel="Mein Trophäenraum",
              text="Dein Profil auf einer Seite: das meistgespielte Spiel groß "
                   "mit Cover, dein Lieblingssystem und deine Zahlen.",
              vorgabe=None, marken=()),
         dict(kinds=("year_review",), titel="Jahresrückblick",
              text="Das laufende Jahr in Zahlen: Spielzeit, Starts, "
                   "verschiedene Spiele und Systeme, das meistgespielte Spiel "
                   "und was du dieses Jahr neu entdeckt hast.",
              vorgabe=None, marken=()),
         dict(kinds=("diary",), titel="Spieltagebuch",
              text="Deine Spielsitzungen der letzten Tage, nach Tagen geordnet "
                   "– was du wann wie lange gespielt hast.",
              vorgabe=None, marken=()),
         dict(kinds=("wertungen",), titel="Wertungen",
              text="Spiele bewerten wie früher im Heft: Spielspaß in Prozent, "
                   "auf Wunsch Grafik, Sound und mehr. Aus ist davon nichts zu "
                   "sehen; vergebene Wertungen bleiben erhalten. Bewertet wird "
                   "über das Kontextmenü (X am Pad) → Bewerten.",
              vorgabe="AUS", marken=("sofort",)),
         dict(kinds=("wertung_monatsheft",), titel="Monatsheft ansehen",
              text="Öffnet die Ausgaben – links und rechts blättert durch die "
                   "Monate.",
              vorgabe=None, marken=("bedingt",),
              bedingt="wenn Wertungen und das Monatsheft an sind"),
         dict(kinds=("wertung_fragen",), titel="Nach dem Spielen fragen",
              text="Nach einer längeren Runde fragt unten eine schmale Leiste "
                   "„Wie war’s?“ – mit einem Vorschlag aus deiner Spielzeit. "
                   "A speichert, B heißt „später“.",
              vorgabe="AN", marken=("sofort", "bedingt"),
              bedingt="wenn Wertungen an sind"),
         dict(kinds=("wertung_fragen_ab",), titel="Fragen ab … Minuten",
              text="Ab wie vielen Minuten Spielzeit die Frage kommt: 5, 10 "
                   "oder 20.",
              vorgabe="5 Minuten", marken=("sofort", "bedingt"),
              bedingt="wenn Wertungen an sind"),
         dict(kinds=("wertung_liste",), titel="Wertung in Listen",
              text="Zeigt die eigene Prozentzahl in der Spieleliste neben dem "
                   "Spiel.",
              vorgabe="AN", marken=("sofort", "bedingt"),
              bedingt="wenn Wertungen an sind"),
         dict(kinds=("wertung_kategorien",), titel="Wertungs-Kategorien",
              text="„alle“ fragt neben dem Spielspaß auch Grafik, Sound und "
                   "die Kategorien des Systems ab; „nur Spielspaß“ nur die "
                   "eine Zahl.",
              vorgabe="alle", marken=("sofort", "bedingt"),
              bedingt="wenn Wertungen an sind"),
         dict(kinds=("wertung_stempel",), titel="Wertungs-Stempel",
              text="Stempel wie im Heft: ab 85 % „Dragend-Hit“, ab 90 % mit "
                   "über 10 Stunden „Dragend-Klassiker“, unter 30 % „Gurke“.",
              vorgabe="AN", marken=("sofort", "bedingt"),
              bedingt="wenn Wertungen an sind"),
         dict(kinds=("wertung_zweit",), titel="Zweitmeinung",
              text="Eine zweite Spielspaß-Zahl mit eigenem Fazit – für einen "
                   "Mitspieler. Der Steckbrief zeigt dann den Schnitt.",
              vorgabe="AUS", marken=("sofort", "bedingt"),
              bedingt="wenn Wertungen an sind"),
         dict(kinds=("wertung_heft",), titel="Monatsheft",
              text="Fasst jeden Monat deine Wertungen wie eine Heftausgabe "
                   "zusammen: Spiel des Monats, neu und nachgetestet, Hits, "
                   "Gurke und deine Charts.",
              vorgabe="AN", marken=("sofort", "bedingt"),
              bedingt="wenn Wertungen an sind"),
         dict(kinds=("wertung_csv",), titel="Testarchiv speichern (CSV)",
              text="Schreibt alle Wertungen als Tabelle nach "
                   "/media/fat/frontend/bewertungen.csv – mit Semikolon und "
                   "Umlauten, so dass Excel sie direkt öffnet.",
              vorgabe=None, marken=("bedingt",),
              bedingt="wenn Wertungen an sind"),
     ]),
    ("sys_group_info", "Info",
     "Hilfe, Einrichtung und ein paar Dinge zum Entdecken.",
     [
         dict(kinds=("help",), titel="Hilfe / Übersicht",
              text="Die Tasten und Funktionen auf einen Blick.",
              vorgabe=None, marken=()),
         dict(kinds=("vorfuehrung",), titel="Vorführung",
              text="Dragend in neun Kapiteln, mit dem echten Frontend live – "
                   "bis hin zu einem kurz angespielten SNES-Spiel, "
                   "Anleitung, Heft-Test, eigenem Test und Zeitmaschine; "
                   "dazu Dragend Town und Netplay und alles, was Dragend "
                   "sonst kann: jede Gruppe des Systemmenüs, Erste Hilfe, "
                   "Speicherplatz, Netzwerk, Geheimnisse, Testbild. Läuft "
                   "von selbst oder mit Weiter/Zurück. Danach steht alles "
                   "wie vorher.",
              vorgabe=None, marken=()),
         dict(kinds=("version",), titel="Dragend v… – Build …",
              text="Version und Build auf deiner Karte. A zeigt, was in "
                   "diesem Build neu ist.",
              vorgabe=None, marken=()),
         dict(kinds=("secrets",), titel="Geheimnisse",
              text="Dein Frontend-Level und die gefundenen Geheimnisse. Die "
                   "Codes gibt es nur per Tastatur auf der Hauptseite – "
                   "verraten wird hier keiner.",
              vorgabe=None, marken=()),
         dict(kinds=("credits",), titel="Mitwirkende",
              text="Wer Dragend gebaut hat und wer mitgeholfen hat.",
              vorgabe=None, marken=()),
         dict(kinds=("invade_a_load",),
              titel="Invade-a-Load (C64)",
              text="Der C64-Kassettenlader von 1987, in dem man Space Invaders "
                   "spielt, während das Spiel lädt. Wird nicht mitgeliefert.",
              vorgabe=None, marken=("bedingt",),
              bedingt="wenn die Datei und der C64-Core auf der Karte liegen"),
     ]),
    ("sys_direkt", "Direkt unter System",
     "Ohne Ordner, ganz unten im Systemmenü.",
     [
         dict(kinds=("menue_einfach",), titel="Weniger Einstellungen zeigen",
              text="Zeigt im Systemmenü nur die wichtigsten Punkte, in "
                   "sechs Ordnern. „Alle Einstellungen zeigen“ bringt den "
                   "Rest zurück. Was nicht zu sehen ist, wirkt weiter wie "
                   "eingestellt, und „Einstellung suchen“ findet immer "
                   "alles.",
              vorgabe="an auf neuen Karten, sonst aus",
              marken=("sofort",)),
         dict(kinds=("osd",), titel="MiSTer-OSD öffnen",
              text="Öffnet MiSTers eigenes Menü – Einstellungen und "
                   "Tastenbelegung. X am Pad führt zurück.",
              vorgabe=None, marken=()),
         dict(kinds=("reboot",), titel="MiSTer neu starten",
              text="Startet den ganzen MiSTer neu – mit Autostart ist Dragend "
                   "danach wieder da.",
              vorgabe=None, marken=()),
         dict(kinds=("quit",), titel="Dragend beenden",
              text="Beendet Dragend nach einer Rückfrage und kehrt ins "
                   "MiSTer-Menü zurück.",
              vorgabe=None, marken=()),
     ]),
]

# Die drei Gruppen, deren Inhalt von der Karte kommt - eine Seite.
VOM_GERAET = [
    ("Cores", "Alle gefundenen FPGA-Kerne, nach Art gruppiert (Konsolen, "
              "Computer, Arcade …). Ein Eintrag startet den Core ohne Spiel."),
    ("Standalone", "Eigenständige Programme aus ihren Ordnern auf der Karte."),
    ("Scripts", "Alles aus /media/fat/Scripts – auch Frontend_Start, "
                "Frontend_Install und der Notweg Frontend_Rueckfall."),
]

MARKEN = {
    "sofort": ("wirkt sofort", "sofort"),
    "neustart": ("nach Neustart", "neustart"),
    "netz": ("braucht Netzwerk", "netz"),
    "hdmi": ("nur HDMI", "hdmi"),
    "bedingt": ("erscheint nicht immer", "bedingt"),
}


def alle_eintraege():
    for schluessel, name, _intro, eintraege in GRUPPEN:
        for e in eintraege:
            yield schluessel, name, e


_NACH_KIND = None


def erklaerung_zu(kind):
    """(Gruppenname, Eintrag) zur Aktion `kind` - oder None."""
    global _NACH_KIND
    if _NACH_KIND is None:
        m = {}
        for _s, name, e in alle_eintraege():
            for k in e["kinds"]:
                m.setdefault(k, (name, e))
        _NACH_KIND = m
    return _NACH_KIND.get(kind)


def in_sprache(lang):
    """Das Modul mit den Texten in dieser Sprache: dieses hier oder
    fe/system_texte_en.py. Beide haben erklaerung_zu(), gruppe_zu() und
    MARKEN. Die englischen werden erst beim ersten Aufruf geladen; geht das
    nicht, bleibt es bei den deutschen (Build 462)."""
    if lang == "en":
        try:
            import fe.system_texte_en as englisch
            return englisch
        except Exception:                                # noqa: BLE001
            pass
    return sys.modules[__name__]


# Die Ordner der einfachen Ansicht (Build 492): (Schluessel, Name, Text)
EINFACH = (
    ("sys_einf_look", "Aussehen",
     "Farben, Hintergrund und wie Hauptseite und Listen aussehen."),
    ("sys_einf_picture", "Bild, Ton & Tasten",
     "Fernseher oder Röhre, Musik, Lautstärke, Controller und Sprache."),
    ("sys_einf_games", "Spiele & Cover",
     "Cover und Texte laden, neue Spiele finden, Cores wählen."),
    ("sys_einf_net", "Netzwerk & Handy",
     "WLAN und Bluetooth, dazu Dragend vom Handy oder PC aus bedienen."),
    ("sys_einf_town", "Town & Erfolge",
     "Mit anderen spielen und schreiben, RetroAchievements und was du am "
     "meisten spielst."),
    ("sys_einf_system", "System & Hilfe",
     "Start, Updates, Sicherung und Hilfe, wenn etwas nicht geht."),
)


def ordner(einfach):
    """Die Schluessel der Ordner, die das Systemmenue gerade zeigt."""
    return [g[0] for g in (EINFACH if einfach else GRUPPEN)]


def gruppe_zu(schluessel):
    """(Name, Einleitung) zur Gruppe mit diesem Uebersetzungsschluessel,
    oder None."""
    for s_, name, intro, _e in GRUPPEN:
        if s_ == schluessel:
            return name, intro
    for s_, name, intro in EINFACH:
        if s_ == schluessel:
            return name, intro
    return None
