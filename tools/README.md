# tools/

Entwickler-Werkzeuge, die NICHT auf den MiSTer deployt werden (analog zu
`PC-Tools/`, aber fuer reine Test-/Diagnose-Skripte statt Endnutzer-Tools).

Alle Skripte hier laufen auf jedem PC mit Python 3, OHNE echte
MiSTer-Hardware (kein `/dev/fb0`, keine echten Eingabegeraete noetig) und
ohne zusaetzliche Pakete. Sie finden `frontend/frontend.py` von selbst
(relativ zum `tools/`-Ordner); ein abweichender Pfad laesst sich ueber die
Umgebungsvariable `FRONTEND_PY` setzen:

```
FRONTEND_PY=/pfad/zu/frontend.py python3 tools/regression_test.py
```

Alles auf einmal (Reihenfolge wie beim Ausliefern eines neuen Builds):

```
python3 tools/regression_test.py \
  && python3 tools/test_input_repeat.py \
  && python3 tools/test_overlay_redraw.py \
  && python3 tools/test_fb_size.py \
  && python3 tools/test_virtualboy.py \
  && python3 tools/test_cover_scaling.py \
  && python3 tools/test_nas_cache.py \
  && python3 tools/test_crt_layout.py \
  && python3 tools/test_autostart.py \
  && python3 tools/test_rom_filter.py \
  && python3 tools/test_mister_ini.py \
  && python3 tools/test_cover_prewarm.py \
  && python3 tools/test_reset_sofort.py \
  && python3 tools/test_system_abdeckung.py \
  && python3 tools/test_boxart_streifen.py \
  && python3 tools/test_sysart_logos.py \
  && python3 tools/test_prewarm_abbruch.py \
  && python3 tools/test_prewarm_absturz.py \
  && python3 tools/test_script_eingaben.py \
  && python3 tools/test_thumb_verdraengung.py \
  && python3 tools/test_kastenstufen.py \
  && python3 tools/test_kein_systemhintergrund.py \
  && python3 tools/test_pad_bedienung.py \
  && python3 tools/test_ruhige_boxspalte.py \
  && python3 tools/test_vsync_und_wiederholrate.py \
  && python3 tools/test_hinweisbox_flackern.py \
  && python3 tools/test_ra_einstellungen.py \
  && python3 tools/test_cover_panel.py \
  && python3 tools/test_kategorie_abzeichen.py \
  && python3 tools/test_abzeichen_verteilung.py \
  && python3 tools/test_vorauslader_prozess.py \
  && python3 tools/test_zeilen_spuren.py \
  && python3 tools/test_vorladen_richtung.py \
  && python3 tools/test_kaltes_cover.py \
  && python3 tools/test_cover_index.py \
  && python3 tools/test_hauptseite_spuren.py \
  && python3 tools/test_kernel_wechsel.py \
  && python3 tools/test_bildrand.py \
  && python3 tools/test_suchtreffer.py \
  && python3 tools/test_bildlib.py \
  && python3 tools/test_namensabgleich.py \
  && python3 tools/test_verkleinern.py \
  && python3 tools/test_cover_original.py \
  && python3 tools/test_artpacks.py \
  && python3 tools/test_zip.py \
  && python3 tools/test_ansichten.py \
  && python3 tools/test_quelle_png.py \
  && python3 tools/test_farbkanaele.py \
  && python3 tools/test_vorbereiten_tempo.py \
  && python3 tools/test_arbeitskopie.py \
  && python3 tools/test_cover_quelle.py \
  && python3 tools/test_blit.py \
  && python3 tools/test_kopierpfade.py \
  && python3 tools/test_baender_flip.py \
  && python3 tools/test_kartenzugriffe.py \
  && python3 tools/test_fussmeldung.py \
  && python3 tools/test_cover_sofort.py \
  && python3 tools/test_beschreibung.py \
  && bash tools/test_offline_installer.sh \
  && python3 tools/test_logo_schutz.py \
  && python3 tools/test_select_wachhund.py \
  && python3 tools/test_filter.py \
  && python3 tools/diag_lightpath.py
```

| Skript | Art | Prueft |
|---|---|---|
| `regression_test.py` | Test (Pass/Fail) | Zeichnet jede Kategorie in beiden Aufloesungen ohne Ausnahme |
| `test_input_repeat.py` | Test (Pass/Fail) | Tastenwiederholung: Anlaufsperre, Richtungswechsel, Geister-Wiederholung |
| `test_overlay_redraw.py` | Test (Pass/Fail) | Hinweisbox verschwindet bitgenau restlos |
| `test_fb_size.py` | Test (Pass/Fail) | Menuepunkt "Menue-Aufloesung zurueck auf voll": fb_size in der MiSTer.ini |
| `test_virtualboy.py` | Test (Pass/Fail) | Kategorie "Virtual Boy": Core-/ROM-Pruefung, Logo, Akzentfarbe |
| `test_cover_scaling.py` | Test (Pass/Fail) | Verkleinern der Boxart: Flaechenmittel statt Wegwerfen |
| `test_nas_cache.py` | Test (Pass/Fail) | NAS-Spiele werden nicht bei jedem Start neu eingelesen |
| `test_crt_layout.py` | Test (Pass/Fail) | Engeres Layout auf CRT, keine Reste beim Scrollen, HDMI/480p unveraendert |
| `test_autostart.py` | Test (Pass/Fail) | Autostart-Schalter: user-startup.sh sicher aendern |
| `test_rom_filter.py` | Test (Pass/Fail) | ROMs verschwinden nicht mehr stillschweigend aus der Liste |
| `test_mister_ini.py` | Test (Pass/Fail) | Keine Video-Reste in der MiSTer.ini - und kein Anfassen fremder Bloecke |
| `test_cover_prewarm.py` | Test (Pass/Fail) | Cover-Vorberechnung: gleiche Kastengroesse wie der Zeichenpfad, bitgleiche Miniaturen |
| `test_reset_sofort.py` | Test (Pass/Fail) | F5-Reset und F1-Ausstieg ohne Haltezeit; F10 und der F4-Schnellstart restlos entfernt |
| `test_system_abdeckung.py` | Test (Pass/Fail) | Eine Systemliste fuer alle Werkzeuge; Startparameter der bestehenden Systeme festgenagelt |
| `test_boxart_streifen.py` | Test (Pass/Fail) | Restore-Band knabbert die Boxart-Karte nicht an; Panel-Auslassen nur auf HDMI |
| `test_sysart_logos.py` | Test (Pass/Fail) | Kategorie-Logos: gueltiges ART1, Groesse, Kartenhintergrund, Dateiname = Systemschluessel |
| `test_prewarm_abbruch.py` | Test (Pass/Fail) | read_action(timeout=0) sieht wirklich nach; Fortschrittsbild wird auf CRT nicht abgeschnitten |
| `test_prewarm_absturz.py` | Test (Pass/Fail) | "Miniaturen vorbereiten" kann das Frontend nicht mehr mitreissen; keine doppelten Cover |
| `test_script_eingaben.py` | Test (Pass/Fail) | Abfragen in den Shell-Skripten funktionieren auch mit Wagenruecklauf in der Eingabe |
| `test_thumb_verdraengung.py` | Test (Pass/Fail) | Miniaturen-Cache: Uhrensprung nach dem Start, Schutz der Kategorie-Logos, Aufraeumen auf Vorrat, getrennte Ablagen fuer CRT/HDMI |
| `test_kastenstufen.py` | Test (Pass/Fail) | Boxart-Kasten hat nur drei Hoehen, und der Text passt in jedem Fall noch hinein |
| `test_kein_systemhintergrund.py` | Test (Pass/Fail) | System-Hintergrundbilder sind restlos raus: kein bg-Zugriff, kein zweiter Bildversuch ohne Cover, kein Menuepunkt |
| `test_pad_bedienung.py` | Test (Pass/Fail) | Select als Modifikator (Select+A/Select+X), Buchstabenwaehler, Hilfe gegen die echte Belegung |
| `test_ruhige_boxspalte.py` | Test (Pass/Fail) | Verzoegertes Cover zeigt keinen Platzhalter, Platzhalter ist ein Rahmen, keine Spalte bei reinen Ordnerlisten, Positionsgedaechtnis je Kategorie |
| `test_vsync_und_wiederholrate.py` | Test (Pass/Fail) | Vsync-Auslassen nur noch bei schmalen Baendern, Wiederholrate folgt der gemessenen Zeichendauer |
| `test_hinweisbox_flackern.py` | Test (Pass/Fail) | Hinweisbox: genau ein Flip pro Aufbau, und der kommt NACH der Box |
| `test_ra_einstellungen.py` | Test (Pass/Fail) | MiSTers RA-Datei: nur die gemeinte Zeile wird angefasst, Zugangsdaten und Kommentare bleiben |
| `test_cover_panel.py` | Test (Pass/Fail) | Verkuerzter Schlagschatten ergibt bitgenau dasselbe Bild und spart gezaehlte Zeilen bzw. Bytes (bis Build 249 mit einer Stoppuhr, die unter Last kippte) |
| `test_kategorie_abzeichen.py` | Test (Pass/Fail) | Alle Kategorie-Abzeichen gleich gross, gleicher Hintergrund, gleiche Stelle auf dem Schirm |
| `test_abzeichen_verteilung.py` | Test (Pass/Fail) | Die echten Installer-Bloecke ersetzen die alten Logos wirklich - einmal, und danach nie wieder |
| `test_vorauslader_prozess.py` | Test (Pass/Fail) | Vorauslader als eigener Prozess: rechnet, schreibt in den richtigen Ordner, faellt sauber auf den Thread zurueck |
| `test_zeilen_spuren.py` | Test (Pass/Fail) | Gezieltes Freiraeumen ergibt bitgenau dasselbe Bild wie der volle Aufbau, auch nach 30 Schritten |
| `test_vorladen_richtung.py` | Test (Pass/Fail) | Vorauslader startet fast sofort statt nach einer Sekunde und zielt beim Richtungswechsel neu |
| `test_kaltes_cover.py` | Test (Pass/Fail) | Kaltes Cover geht an den Arbeitsprozess - mit Notbremse, ohne Quelldatei gar nicht, und nur aus dem Zeichenpfad |
| `test_cover_index.py` | Test (Pass/Fail) | Cover-Index ohne regulaeren Ausdruck - bewiesen gleichwertig ueber 65536 Zeichen - und der Start-Thread steckt zurueck |
| `test_hauptseite_spuren.py` | Test (Pass/Fail) | Hauptseite ohne Vollbild-Clear: bitgenau wie der volle Aufbau, auch nach 30 Schritten, bei kuerzerem Songtitel und wegfallendem Netzwerk |
| `test_kernel_wechsel.py` | Test (Pass/Fail) | Bildspeicher wird auf beiden MiSTer-Kerneln erkannt - sysfs zuerst, ioctl als Rueckfall |
| `test_bildrand.py` | Test (Pass/Fail) | Einstellbarer Bildrand: Vorgabe unveraendert, kaputte Datei faellt zurueck, und der Wert kommt wirklich im Layout an |
| `test_suchtreffer.py` | Test (Pass/Fail) | Positionsanzeige und Trefferwechsel: ASCII-Abkuerzung bewiesen gleichwertig, neuer Sprung trifft dasselbe wie der alte, leichter Pfad bitgleich |
| `test_farbkanaele.py` | Test (Pass/Fail) | Jeder Bildweg liefert BGRA - gemessen gegen fb.rect(), nicht gegen einen zweiten Dekoder |
| `test_quelle_png.py` | Test (Pass/Fail) | Zweite Cover-Quelle (png/-Baum des Mirrors): beide Ablageorte, Endung nach Inhalt, Klartext-HTTP, Reihenfolge der Quellen |
| `test_ansichten.py` | Test (Pass/Fail) | Die drei Ansichten von Spieleliste UND Hauptseite, dazu der Nachlade-Thread: Kastengroesse stimmt mit dem Vorauslader ueberein, schneller Rasterpfad bitgenau, leichte Listenpfade halten sich raus |
| `test_kartenzugriffe.py` | Test (Pass/Fail) | Ein Scrollschritt liest keine Einstellung mehr von der SD-Karte; Menue-Aenderungen wirken trotzdem sofort; der Schluessel haengt am Pfad |
| `test_filter.py` | Test (Pass/Fail) | Der Listenfilter: zusammengesetzte Genres, Spieler-Bereiche, Jahres-Spannen, Ordner bleiben drin, der Knoten-Cache bleibt ungefiltert, und die Werte kommen aus dem vollen Bestand
| `test_select_wachhund.py` | Test (Pass/Fail) | Ein verlorenes Select-Loslassen darf nicht dazu fuehren, dass jedes A die Suche oeffnet - Wachhund nach SELECT_MAX_HOLD
| `test_logo_schutz.py` | Test (Pass/Fail) | Die Kategorie-Logos ueberleben im RAM-Bildspeicher eine lange Galerie-Fahrt - sonst kostet das Zurueckgehen auf die Hauptseite bis zu 722 ms; dazu die heile Buchfuehrung der Verdraengung
| `test_offline_installer.sh` | Test (Pass/Fail) | Der Offline-Installer findet sein Paket von allen drei Startorten - und haelt den Zielort selbst NIE fuer ein Paket (sonst legt der OSD-Aufruf die alte Installation ueber sich selbst und meldet "Fertig")
| `test_beschreibung.py` | Test (Pass/Fail) | Spielbeschreibungen aus den synopsis-Tabellen: Finden (auch unscharf), Deutsch vor Englisch (nie umgekehrt), Schalter "fremde Quellen", kein Kartenzugriff beim Scrollen, Speichergrenze, und die Miniatur-Kastengroesse bleibt unberuehrt
| `test_cover_sofort.py` | Test (Pass/Fail) | Schalter "Cover beim Scrollen": aus laesst die Cover-Spalte wie bisher aus, an zeichnet sie auch waehrend des Scrollens - und BEIDE Auslass-Stellen (leichter Schritt und voller Aufbau) kennen ihn
| `test_fussmeldung.py` | Test (Pass/Fail) | Eine Fusszeilen-Meldung (Erfolgs-Popup, "Favorit hinzugefuegt") ueberlebt einen vollen Seitenaufbau - in allen drei Ansichten auf beiden Seiten - und verschwindet nach ihrem Fenster wieder
| `test_baender_flip.py` | Test (Pass/Fail) | Der schnelle Pfad der Kachelansichten kopiert nur die geaenderten Baender auf den Schirm - geprueft an fb.mm, nicht am Zeichenpuffer |
| `test_kopierpfade.py` | Test (Pass/Fail) | Die drei heissen Kopierstellen (blit, _restore_row_bg, text) liefern bitgenau dasselbe; dazu die groesseren Kacheln aus Build 132 und der Nachweis, dass es bei drei Kastengroessen bleibt |
| `test_blit.py` | Test (Pass/Fail) | blit() mit memoryview: bitgenau wie vorher, Randfaelle zerstoeren den Puffer nicht, und es ist messbar schneller |
| `test_cover_quelle.py` | Test (Pass/Fail) | Woher ein Cover kommt (art/ oder art_hd/): halbe Aufloesung findet HD-Cover, die Roehre behaelt art/, volle Aufloesung ohne Rueckfall, und die Wahl steht nur an einer Stelle |
| `test_arbeitskopie.py` | Test (Pass/Fail) | Die JPEG-Arbeitskopie: bei JPEG muss je Kasten einzeln dekodiert werden (Build-128-Fehler), der Encoder haelt die Kanaele, Download legt Original UND Kopie hin, feste Endungsreihenfolge |
| `screenshots_bauen.py` | Werkzeug | Erzeugt alle Bilder fuer README/VORSCHAU aus dem echten Zeichenpfad |
| `test_vorbereiten_tempo.py` | Test (Pass/Fail) | Warum "Miniaturen vorbereiten" sechs Stunden lief: drei Kastengroessen statt vier, einmal dekodieren statt dreimal (bitgenau gleich), Marke statt Kopie, Obergrenze reicht fuer die Sammlung, zweiter Kern in der richtigen Reihenfolge |
| `test_zip.py` | Test (Pass/Fail) | ROMs in ZIP-Archiven: Archiv wird zum Ordner, Pfad laeuft durch das Archiv, nichts wird entpackt, kaputtes Archiv faellt still weg |
| `test_artpacks.py` | Test (Pass/Fail) | Artwork aus Artpacks in allen ueblichen Ablageformen, Arcade beim Vorbereiten, Groesse des Bild-Zwischenspeichers |
| `test_cover_original.py` | Test (Pass/Fail) | Download legt PNG/JPG im Original ab und das Frontend findet sie; Tauschschalter laesst Enter in Ruhe; USB-Wartezeit |
| `test_verkleinern.py` | Test (Pass/Fail) | Der umgebaute Verkleinerer liefert bitgenau dasselbe Bild wie vorher, und ist im HDMI-Fall doppelt so schnell |
| `test_namensabgleich.py` | Test (Pass/Fail) | Cover trotz anderer ROM-Schreibweise (GoodTools gegen No-Intro), und das Nachzieh-Netz fuer spaet anlaufende Laufwerke |
| `test_bildlib.py` | Test (Pass/Fail) | libpng/TurboJPEG ueber ctypes: bitgleich zum Python-Dekoder, Rueckfall ohne Bibliothek, fremde docs-Quelle nur als Luecken-Fueller |
| `diag_ansichten.py` | Diagnose (immer Rueckgabewert 0) | Die drei Ansichten von Spieleliste und Hauptseite in beiden Aufloesungen als PNG - mit dem eingebauten Zeichenweg |
| `diag_kaltes_cover.py` | Diagnose (immer Rueckgabewert 0) | Woraus ein kaltes Cover besteht: lesen, dekodieren, verkleinern - laeuft auch auf dem MiSTer |
| `diag_vorauslader.py` | Diagnose (immer Rueckgabewert 0) | Was der Vorauslader dem Zeichnen wegnimmt - Thread gegen Prozess |
| `diag_zeilen_spuren.py` | Diagnose (immer Rueckgabewert 0) | Was das gezielte Freiraeumen bringt - ganze Spalte gegen Spuren |
| `diag_hintergrundlast.py` | Diagnose (immer Rueckgabewert 0) | Was pro Tastendruck wirklich passiert: Dateizugriffe, Log-Zeilen, doppelte Arbeit |
| `diag_lightpath.py` | Diagnose (immer Rueckgabewert 0) | Leichter Zeichenpfad gegen vollen Neuaufbau |
| `test_panel_bereiche.py` | Test (Pass/Fail) | Das Cover-Panel meldet, welche Rechtecke es WIRKLICH beschrieben hat - und seit Build 250 wird in der ausgesparten Kastenflaeche nichts mehr geschrieben; mit Cover bleibt es bei der ganzen Spalte |
| `test_keine_buchstaben.py` | Test (Pass/Fail) | Der Anfangsbuchstabe beim Schnellscrollen ist raus und bleibt raus - samt gezaehlter Ersparnis, und der Platzhalter 'kein Artwork' kommt NICHT an seine Stelle |
| `test_hauptseite.py` | Test (Pass/Fail) | Reihenfolge und Sichtbarkeit der Kategorien: 'System' bleibt immer und zuletzt, das Kuerzel ueberlebt Sprachwechsel und Zaehler, und die Sync-Funktionen zerstoeren die Reihenfolge nicht |
| `test_filtername.py` | Test (Pass/Fail) | Eigener Name fuer eine gemerkte Filter-Kategorie: Namensdialog mit dem Waehler aus der Suche, Umbenennen laesst die Bedingung in Ruhe, doppelte Namen werden abgewiesen |
| `test_core_neu.py` | Test (Pass/Fail) | Was update_all geaendert hat - neu/weg/aktualisiert aus dem Vergleich der Karte mit sich selbst, kein fremdes Protokoll gelesen, und der erste Lauf meldet nichts |
| `test_ruckler_posten.py` | Test (Pass/Fail) | Die RUCKLER-Zeile verliert ihre Posten nicht mehr: genullt wird an EINER Stelle, und die Posten summieren sich innerhalb einer Aktion |
| `test_zaparoo.py` | Test (Pass/Fail) | NFC-Tags ueber Zaparoo: Pfade gegen die Quelle, alter Name TapTo, der ZapScript-Befehl - und die Unterlassung, dass in /media/fat/zaparoo nichts geschrieben wird |
| `test_nachscan.py` | Test (Pass/Fail) | Nur das Geaenderte nachlesen: der Punkt erscheint nur nach einer Speicher-Aenderung und ruft build_categories OHNE force - force=True schaltet den inkrementellen Zweig ab |
| `test_erfolg_toast.py` | Test (Pass/Fail) | Die Erfolgs-Einblendung im OBS-Overlay: Warteschlange, zaehlende Punkte, und der zweite Toast loest wirklich eine Animation aus |
| `test_erfolg_wand.py` | Test (Pass/Fail) | Die Erfolgs-Wand: geprueft GEGEN DEN ECHTEN SERVER ueber eine SSE-Verbindung - nur bei Aenderung gesendet, Wand im Begruessungspaket, Icons gedrosselt vorgeholt, der Ausschnitt laeuft durch und faehrt zur frisch freigeschalteten Kachel |
| `test_ra_spielnummer.py` | Test (Pass/Fail) | Die RA-Spielnummer auch OHNE Fortschrittsliste: Reihenfolge, dauerhaft gemerkter Katalog, .tmp-Schreiben, keine zweite Zuordnungstabelle - und die Aufloesung laeuft IM Faden, nicht vor dem Spielstart |
| `test_systemkategorie_auffrischen.py` | Test (Pass/Fail) | _refresh_system_category() trifft 'System' und keine andere Kategorie mit syskey=None, ruft keinen Neuaufbau, und die Beschriftung folgt der Einstellung |
| `test_listen_kleinzeug.py` | Test (Pass/Fail) | Die vier Kleinigkeiten aus Build 256: der schnelle Weg bleibt unveraendert, der Merker haengt am Zaehler, die Ordnerzahl wird gemerkt statt gezaehlt - und das Scroll-Tempo wird NIE schneller als die gemessene Zeichendauer |
| `test_kontextmenue.py` | Test (Pass/Fail) | Das Kontextmenue: X bleibt 'back_fe', der Ausstieg aus dem Spiel laeuft weiter ueber rohe HID-Auswertung, das Menue liefert nur NAMEN vorhandener Aktionen, und der Inhalt richtet sich nach dem Markierten |
| `test_tastenlegende.py` | Test (Pass/Fail) | Die Tastenlegende unten rechts: AM ECHTEN BILD geprueft (zwei Aufbauten im Vergleich) - auf HDMI da, auf CRT nicht, weicht jeder Meldung, und der Teil-Neuaufbau raeumt sie mit frei |
| `test_romwacht.py` | Test (Pass/Fail) | Der ROM-Waechter: meldet jede Aenderung genau EINMAL, behaelt den alten Stand bis zum Nachlesen, liest NICHTS von selbst nach - und ein Blick kostet GEZAEHLT hoechstens zwei Zugriffe je System |
| `test_multidisc.py` | Test (Pass/Fail) | Mehrteilige Spiele: aus neun Zeilen werden sechs, zwei Fassungen bleiben zwei, ein einzelnes '(Disc 1)' behaelt seinen Namen, Disc 2 steht vor Disc 10 - und die Auswahl beim Starten kostet genau EIN os.listdir() |
| `test_overlay_cover.py` | Test (Pass/Fail) | Die Cover im Overlay: AM ECHTEN SERVER ueber echte HTTP-Abrufe - JPEG und PNG kommen Byte fuer Byte unveraendert an, unser .art gewandelt als PNG, HD vor Standard, und es gibt nur noch EINE Cover-Suche |
| `test_overlay_zustand.py` | Test (Pass/Fail) | stream_state(): in gemischten Kategorien (Zuletzt gespielt, Sammlungen, ...) kommt der Systemkey vom EINTRAG und nicht von der Kategorie - sonst fehlen Cover, Genre, Jahr und RA-Fortschritt |
| `test_demo_schirme.py` | Test (Pass/Fail) | Die Vorfuehrung zeigt die ECHTEN Bildschirme: die gescriptete Hand am Pad scrollt, hoert puenktlich auf, weicht jeder echten Taste - und die zehn Bildschirme der Tabelle gibt es wirklich und werden wirklich gerufen |
| `test_anleitung.py` | Test (Pass/Fail) | Die Spielanleitung: gefunden wird im UNTERORDNER und mit unscharfem Namen, der Artwork-Ordner wird NICHT betreten, einmal je System gesucht, und ohne Betrachter gibt es den Menuepunkt gar nicht; dazu die eigene Konsole (tty3, Wechsel VOR dem F9) und die Hand am Pad (Tastentabelle aus MiSTers eigener Doku, Grab mit Ausnahme an echten Objekten) |
| `test_konsole_nachfassen.py` | Test (Pass/Fail) | Nach einem Konsolenprogramm wird OHNE Nachsehen gewischt - mit Gegenprobe, dass es in allen anderen Faellen beim alten Verhalten bleibt; dazu an ECHTEN Prozessen: die Grenze beendet ein haengendes Programm, und der Puls (Build 268) macht das Frontend waehrend eines Betrachters wieder ansprechbar |
| `test_overlay_leer.py` | Test (Pass/Fail) | Der leere Kasten im Overlay: AM ECHTEN SKRIPT im Stub-DOM - er verschwindet nur, wenn WIRKLICH nichts sichtbar ist, und die Liste der Teile wird mit dem Markup verglichen |
| `test_hausarbeit.py` | Test (Pass/Fail) | Die Hausarbeit vor dem Zeichnen: bei GEHALTENER Taste faellt sie aus (aber hoechstens zwei Sekunden lang), die Laufschrift laeuft trotzdem, jeder der fuenf Posten wird einzeln gemessen, und eine teure Runde nennt den Namen des teuren Postens |
| `test_form_cache.py` | Test (Pass/Fail) | Die gemerkte FORM einer Rundung: 44 Formen x 3 Varianten bitgenau mit und ohne Cache, mit und ohne C, alle vier Bildraender, dieselbe Form an verschiedenen Stellen - und Test 0 prueft, dass der Cache im Betrieb ueberhaupt an ist |
| `diag_ungeprueft.py` | Diagnose (immer Rueckgabewert 0) | Welche Funktionen betritt KEIN Test - gemessen mit sys.setprofile, nicht ueber Namen im Testtext |
| `_spur.py` | Hilfsmodul | Laesst eine einzelne Testdatei unter sys.setprofile laufen und schreibt jede betretene Funktion mit |
| `_harness.py` | Hilfsmodul | Framebuffer-Attrappe + kuenstliche Uhr fuer die Zeichen-Tests |

## regression_test.py

Standard-Regressionstest fuer `frontend/frontend.py`. Ersetzt nur die
hardwarenahen Teile der `Framebuffer`-Klasse durch eine Attrappe, geht aber
bewusst durch den ECHTEN `Frontend()`-Konstruktor (siehe Kommentar im
Skript, Grund: ein frueherer Reihenfolge-Fehler in `__init__()` blieb
monatelang unentdeckt, weil jeder damalige Test das betroffene Attribut von
Hand vorher gesetzt hatte).

Testet 2 Aufloesungen (CRT 320x240, HDMI 1920x1080) x jede tatsaechlich
vorhandene Kategorie (aus `fe.cats`, skaliert automatisch mit der echten
Spielebibliothek) x mehrere Navigationspositionen/Sonderzustaende
(Beenden-Dialog, Attract-Modus, RA-Core-Auswahlbildschirm inkl. Abbruch).

Prueft NUR, dass `draw()`/verwandte Zeichenfunktionen ohne Ausnahme
durchlaufen (Abdeckung von Strukturfehlern, Index-/Attributfehlern,
Konstruktor-Reihenfolge). Prueft NICHT das tatsaechliche visuelle Ergebnis,
Eingabeverarbeitung oder Core-Start - das bleibt ein Test auf echter
Hardware.

Erwartetes Ergebnis: `18/18 Kombinationen bestanden` (die Zahl waechst mit
der Anzahl vorhandener Kategorien).

## test_input_repeat.py

Prueft die Tastenwiederholung mit der ECHTEN `InputManager`-Logik - ohne
echte Eingabegeraete, indem nur die Zustandsuebergaenge
(`_hold`/`_release`/`_cancel_repeat`) durchgespielt werden.

Sichert zwei Nutzer-Rueckmeldungen ab, die je einen Bugfix ausgeloest haben:

* "wenn ich nach unten gedrueckt halte und dann wieder nach oben druecke
  bleibt der kurz haengen" - beim Richtungswechsel MITTEN im Scrollen lief
  die volle Anlaufsperre erneut an (jetzt: verkuerzte Anlaufzeit, erreichtes
  Tempo bleibt erhalten).
* "der Cursor bewegt sich nicht und dann kommt auf einmal die ploetzliche
  Bewegung" - nach 'Zurueck'/'OK' lief eine Geister-Wiederholung der vorher
  gehaltenen Richtungstaste weiter.

Zusaetzlich abgedeckt: Achswechsel (runter -> rechts) darf NICHT als
Richtungswechsel zaehlen, nach einer Scroll-Pause gilt wieder die volle
Anlaufsperre, und Seiten-Spruenge (links/rechts) haben eine eigene,
langsamere Untergrenze als Zeilen-Spruenge.

## test_overlay_redraw.py

Prueft, dass eine eingeblendete Hinweisbox RESTLOS verschwindet.

Hintergrund (Nutzer-Rueckmeldung): "wenn ich von HDMI auf CRT umschalte
kommt das Popup mit der Info 'CRT aktiv' - sobald ich dann den Cursor
bewege, verschwindet die Infobox nicht ganz". Ursache war der schnelle
Zeichenpfad: er baut den Hintergrund ausserhalb der Listenspalte nicht neu
auf und liess deshalb den ueberstehenden Teil der Box stehen.

Der Test vergleicht BITGENAU mit einer Referenzinstanz, die dieselbe
Position ohne jemals eingeblendete Box zeichnet - bleibt auch nur ein Pixel
uebrig, schlaegt er fehl. Beide Wege werden abgedeckt: Box per Tastendruck
weggeraeumt und Box per Zeitablauf ausgelaufen.

## test_fb_size.py

Prueft den Weg zurueck auf volle Aufloesung. Bis Build 473 schaltete
"Menue-Aufloesung" `fb_size` in der MiSTer.ini durch (voll -> halb ->
viertel), seit Build 474 nimmt der Punkt nur noch einen kleineren Wert
heraus und ist sonst nicht da.

Das ist der einzige Test hier, der eine Datei ausserhalb des Frontends
betrifft: die MiSTer.ini gehoert dem MiSTer, nicht uns, und ein Fehler
dort trifft das ganze Geraet. Entsprechend gruendlich wird geprueft, dass
ausser der einen Zeile NICHTS veraendert wird - insbesondere nicht der
`[Menu]`-Block, den der CRT-Schalter verwaltet. Gearbeitet wird immer auf
einer Kopie in einem temporaeren Ordner, nie auf einer echten MiSTer.ini.

Abgedeckt: Lesen/Schreiben, das Druecken selbst, wortgleiche Wiederherstellung
nach einem Rundlauf, mehrfach vorhandener Schluessel, Eintrag innerhalb
einer Sektion (darf nicht angefasst werden), ini ohne Sektionen,
unbekannter Wert, fehlende Datei, sowie die Menuezeile selbst
(sichtbar im HDMI-Modus, ausgeblendet im CRT-Modus) und die
Vollstaendigkeit der Uebersetzungen.

## test_virtualboy.py

Prueft die Kategorie "Virtual Boy" (Nutzerwunsch: "wenn der Core
verfuegbar ist und ROMs dazu vorhanden sind, wie die anderen Kategorien
auf der Hauptseite hinzufuegen").

Geprueft werden die drei Sichtbarkeits-Bedingungen (Core da + ROMs da ->
erscheint; Core weg -> erscheint nicht; ROM-Ordner leer -> erscheint
nicht), die Stammdaten (Ordner `games/VirtualBoy`, Endung `.vb`,
MGL-Parameter delay 1 / Typ f / Index 1), der Umgang mit dem
Datumsstempel im Core-Dateinamen (`VirtualBoy_20240115.rbf` - bei
mehreren Staenden muss der neueste gewinnen), Anzeigename und
Akzentfarbe sowie die mitgelieferte Logo-Datei `sysart/VIRTUALBOY.art`
(ART1-Kopf, Breite 900 wie die uebrigen Logos, Hintergrundfarbe
28,32,44, kein Rest des Karomusters aus der Bildvorlage).

Gearbeitet wird in einem temporaeren Ordner mit umgebogenen Pfaden, nie
auf echten Spieldaten.

## test_cover_scaling.py

Prueft das Verkleinern der Boxart (Nutzer-Rueckmeldung nach Einfuehrung
der "Menue-Aufloesung": "auf halb sehen die Boxarts pixelig aus").

Bisher wurden beim Verkleinern schlicht Bildzeilen und -spalten
weggeworfen (Nearest-Neighbor); jetzt wird ueber die zusammenfallenden
Bildpunkte gemittelt. "Sieht huebsch aus" kann kein Test pruefen -
geprueft wird deshalb das objektiv Nachrechenbare: unveraenderte
Zielgroesse, exakte Farbtreue bei einfarbigen Flaechen, Mittelung eines
1-Pixel-Streifenmusters (dort lieferte das alte Verfahren reines
Schwarz oder Weiss - genau der sichtbare Mangel), Monotonie eines
Verlaufs, Randfaelle bis hinunter zu 1x1, und dass sich der
Cache-Schluessel geaendert hat (sonst kaeme die Verbesserung bei bereits
zwischengespeicherten Covern nie an).

Gibt am Ende die gemessene Laufzeit aus - als Einordnung, nicht als
Bestehenskriterium.

## test_nas_cache.py

Prueft, dass Spiele auf einer Netzwerk-Freigabe NICHT bei jedem Start neu
eingelesen werden (Nutzer-Rueckmeldung ueber einen Bekannten).

Die Signatur, an der das Frontend "hat sich etwas geaendert?" erkennt,
kennzeichnet jeden Ablageort. Die Kennung lautete
`"usb:" if "/media/usb" in base else "fat:"` - ein NAS unter
`/media/fat/cifs/...` bekam damit dieselbe Kennung wie die SD-Karte.
Beim Kaltstart ist die Freigabe oft noch nicht eingehaengt, die frische
Signatur enthaelt die NAS-Ordner dann nicht, der gespeicherte Stand
schon - Unterschied, alles neu einlesen. Das Sicherheitsnetz
("Cache erwartet X, X fehlt -> warten") gab es nur fuer USB.

Geprueft wird das, was sich ohne echtes NAS objektiv nachstellen laesst:
eigene Kennung `nas:`, keine Kollision gleichnamiger Ordner auf Karte,
NAS und USB, Ortsunabhaengigkeit der Kennung (ein Umhaengen darf keinen
Neuscan ausloesen), das unveraenderte USB-Verhalten und die
Aufschluesselung nach System.

## test_crt_layout.py

Prueft das engere Layout auf CRT (Nutzerwunsch: "haben wir irgendwie
ne Moeglichkeit, das Frontend im CRT-Modus huebscher aussehen zu
lassen?").

Mehrere Abstaende standen als FESTE Pixelzahl im Layout (Kopfblock 46,
Zeilenhoehe 15, Abstand zur Boxart-Karte 20, Kategorie-Zeilenhoehe 22).
Sie skalieren zwar ueber `s = H//360` mit - aber `s` ist bei 240 und bei
480 Zeilen gleich 1, bei 240 Zeilen belegten sie also den doppelten
Bildanteil. Gemessen: 17 statt 35 Zeichen pro Zeile, 10 statt 17
sichtbare Spiele, 7 statt 12 Kategorien.

"Sieht huebscher aus" kann kein Test pruefen. Geprueft wird deshalb der
nachrechenbare Teil: dass der Gewinn da ist, dass HDMI und 640x480
BIT-genau unveraendert bleiben (der eigentliche Sinn des Tests), dass
der Overscan-Sicherheitsrand unangetastet ist, dass die Cover-Spalte
brauchbar breit bleibt - und dass der Kopfbereich nicht mit der ersten
Zeile kollidiert. Letzteres ist beim Bauen ZWEIMAL passiert (der
Auswahlbalken lief in die Eintragszahl) und faellt in reinen Zahlen
nicht auf, deshalb steht die Freiraum-Rechnung ausdruecklich im Test.

## test_autostart.py

Prueft den Autostart-Schalter (Nutzerfrage: "ist da jetzt quasi ein
Schalter unter System/Optionen drin, der den Autostart an- und
ausschaltbar macht?").

Das ist die heikelste Schreiboperation im ganzen Projekt: der Schalter
aendert `/media/fat/linux/user-startup.sh`, eine Datei, die dem MiSTer
gehoert. Ist ihr Inhalt kaputt, bootet das Geraet nicht mehr richtig -
und der Nutzer kaeme an kein Menue mehr, um es zurueckzunehmen.
Entsprechend liegt der Schwerpunkt auf den Faellen, in denen etwas
SCHIEFGEHT.

Abgedeckt: nur die eine Zeile faellt weg (fremde Eintraege UND der
Eintrag des F4-Waechters bleiben zeichengenau stehen, Reihenfolge
inklusive); ein auskommentierter Eintrag zaehlt nicht als "an";
mehrfaches Ein-/Ausschalten traegt nichts doppelt ein; die einmalige
Sicherheitskopie bewahrt den Originalzustand und wird spaeter NICHT
ueberschrieben; nach jeder Aenderung hat die Datei Shebang und
Ausfuehrungsrecht; eine Datei ohne Shebang bekommt einen; nicht sauber
kodierte Bytes ueberleben unveraendert. Und die drei Fehlerwege: nicht
beschreibbares Verzeichnis, scheiterndes `os.replace()` (kuenstlich
ausgeloest - der einzige Weg, der auch als root aussagekraeftig ist),
und eine durchgefallene Rueckleseprobe. In allen dreien muss die
Zieldatei zeichengenau unveraendert bleiben und darf keine halbe
Nebendatei liegen bleiben.

## test_rom_filter.py

Prueft, dass ROMs aus den Ordnern des Nutzers nicht mehr stillschweigend
verschwinden (Nutzer-Rueckmeldung: "Tetris (Japan) (En).gb wurde weder
mit kuratierter Liste noch ohne erkannt - erst als ich sie in Tetris.gb
umbenannt habe").

Zwei Ursachen, beide abgesichert. Erstens kannte der Nur-Japan-Filter
die Ausnahme "(Japan, USA)" (mehrere Regionen in EINER Klammer), aber
nicht "japanisches Release mit englischer Sprachfassung", wo die Sprache
in einer ZWEITEN Klammer steht - in No-Intro-Sets die uebliche
Schreibweise. Zweitens liefen beide Filter beim EINLESEN, immer, ohne
Schalter und ohne Hinweis, und damit VOR der kuratierten Liste; deren
Abschalten half deshalb nicht, die Datei war da schon verworfen.

Geprueft werden zehn uebliche Schreibweisen aus No-Intro/Redump, das
tatsaechliche Einlesen eines Ordners mit und ohne Filter (ohne Filter
muss JEDE Datei erscheinen, mit Filter muss der gemeldete Tetris-Titel
TROTZDEM sichtbar bleiben), dass der Schalter standardmaessig AUS ist,
und dass der Cache-Fingerabdruck den Schalterzustand kennt - sonst
wuerde ein Umschalten erst beim naechsten ohnehin faelligen Neuscan
sichtbar und der Menuepunkt wirkte kaputt.

## test_mister_ini.py

Prueft, dass das Frontend keine Video-Reste in der `MiSTer.ini`
hinterlaesst - und dass es dabei nichts anfasst, was ihm nicht gehoert
(Nutzer-Rueckmeldung nach einem wackelnden HDMI-Bild bei einem
Bekannten: "falls das die Ursache ist, sollten wir da Vorkehrungen
treffen, das heisst bei uninstall mit raus").

Das Frontend setzt selbst KEINEN Videomodus - es liest die Geometrie aus
`/sys/class/graphics/fb0/` und schreibt Pixel. Die einzigen beiden
Stellen, an denen es das Bild ueberhaupt beeinflussen kann, sind der
`[Menu]`-Block (CRT-Modus) und `fb_size` (Menue-Aufloesung).

Der wichtigste Block ist Test 3: ein `[Menu]`-Block kann auch vom Nutzer
selbst stammen (das ist eine ganz normale MiSTer-Funktion), und der darf
durch eine Deinstallation nicht verlorengehen. Entfernt wird nur, was
dem Frontend zuzurechnen ist - erkennbar an der Markierungsdatei ODER an
einem wortgleichen Blockinhalt (Rueckfall fuer Installationen aus der
Zeit vor der Markierung, Test 4). Eine einzige geaenderte Zeile genuegt,
damit der Block als fremd gilt (Test 4b).

Ausserdem: `fb_size` wird in BEIDE Umschaltrichtungen zurueckgesetzt
(Test 5/5b), das sichere Schreiben mit Sicherungskopie und Rueck-Lesen
(Test 6), ein absichtlich fehlgeschlagenes `os.replace` laesst die Datei
unveraendert (Test 6b), eine fehlende `MiSTer.ini` bricht nichts ab
(Test 7), die Log-Zeile beim Start nennt beide Einstellungen (Test 8),
und `frontend/mister_ini_cleanup.py` wird als eigener Prozess gegen eine
Wegwerf-`MiSTer.ini` wirklich ausgefuehrt (Test 9/9b) - einmal mit
eigenem, einmal mit fremdem Block.

## test_cover_prewarm.py

Prueft das Vorberechnen der Cover-Miniaturen (Build 73). Anlass waren
Messwerte vom Geraet des Nutzers: von 251 ms Seitenaufbau entfielen
225 ms auf EIN noch nicht vorberechnetes Cover, das Zeichnen selbst
kostete rund 20 ms.

**Test 1 ist der wichtigste dieser Datei.** Der Schluessel des
Festplatten-Caches enthaelt die KASTENGROESSE, in die das Cover
eingepasst wird - und die haengt am Text darunter, ist also pro Spiel
verschieden (im Log des Nutzers: 96x99, 96x111, 96x135 in derselben
Liste). Fragt der Vorauslader auch nur ein Pixel anders an als der
Zeichenpfad, legt er Miniaturen ab, die nie jemand findet - und es faellt
niemandem auf, weil nichts kaputtgeht, es bleibt nur langsam. Der Test
schneidet deshalb die vom ECHTEN Zeichenpfad angefragten Masse mit
(`ART.get_scaled` wird umgebogen) und vergleicht sie Eintrag fuer
Eintrag mit dem, was der Vorauslader vorhersagt - in beiden
Aufloesungen. Dazu die Gegenprobe, dass die Testtitel ueberhaupt
verschiedene Kastenhoehen erzeugen (auf CRT; auf HDMI deckelt die
85%-Regel alles auf dieselbe Hoehe).

Weiter: die vorberechnete Miniatur ist Byte fuer Byte identisch mit
einer frisch berechneten (Test 2, beide Richtungen - vergroessern und
verkleinern), Sonderfaelle wie fehlende/beschaedigte Dateien (2b), die
Vorberechnung fasst die Arbeitsspeicher-Caches von `ArtCache` NICHT an
(Test 3 - sie laeuft aus einem Hintergrund-Thread, und diese Caches
haben keine Sperre), der Thread arbeitet ab und laesst sich abbrechen
(4/4b), die Auftragsliste laesst schon Vorhandenes weg und schaut in
Scrollrichtung weiter voraus als zurueck (4c/4d), Menuepunkt und
Uebersetzungen (5).

## test_reset_sofort.py

Prueft die beiden Tasten, die waehrend eines laufenden Spiels SOFORT
ausloesen: F5 (Reset im Core) und F1 (zurueck ins Frontend). Ausserdem,
dass F10 und der F4-Schnellstart restlos entfernt sind.

Zum F5-Reset auf sofortigen Tastendruck (Nutzerwunsch:
"F5-Reset-Funktion haette ich gerne auf sofortigen Tastendruck, wenn das
geht"). Vorher lagen drei Verzoegerungen hintereinander: 0,6 s
Haltezeit, bis zu 0,2 s weil die Haltezeit erst am Anfang der naechsten
Schleifenrunde geprueft wurde (die vorher in `select(..., 0.2)` wartet),
und 0,2 s fuer das virtuelle Tastatur-Geraet, das bei JEDEM Reset neu
angelegt wurde. Uebrig bleibt die Tastendruckdauer von 0,1 s.

Der wichtigste Block ist Test 3: ohne Haltezeit darf blosses HALTEN
nicht zum Dauerfeuer werden - es braucht immer erst ein Loslassen. Dazu
geprueft: das Geraet wird nur einmal angelegt und danach
wiederverwendet, der zweite Aufruf wartet nachweislich nicht mehr auf
das Anlegen, Druck UND Loslassen aller drei Tasten werden gesendet
(bleibt eine haengen, kaeme kein weiterer Reset an), und nach einem
Schreibfehler wird das Geraet verworfen und beim naechsten Mal neu
angelegt - sonst waere ein einmal kaputtes Geraet ein Dauerproblem.

## test_system_abdeckung.py

Prueft, dass die Systemliste EINE Quelle hat - und dass beim Erweitern
kein bestehendes System stillschweigend andere Startparameter bekommt.

Ausloeser war die Nutzerfrage "muss ich das Boxart-Skript nochmal
starten, damit ich die fuer Virtual Boy bekomme?" Die Antwort war nein:
das System stand in KEINEM der drei Download-Werkzeuge. Die Liste gab es
viermal - einmal im Frontend, dreimal in den Werkzeugen, alle von Hand
gepflegt. **Das Tueckische ist der fehlende Fehler:** das Skript laeuft
durch, meldet Erfolg und laesst das fehlende System einfach aus.

Seit Build 79 ist `fe/systems.py` die einzige Quelle; die beiden
Werkzeuge auf dem MiSTer lesen direkt von dort, das PC-Werkzeug behaelt
eine erzeugte Kopie (es wird einzeln auf einen Windows-PC kopiert und
kann nichts importieren). Test 1 laedt alle drei und vergleicht ihre
Tabelle mit der Quelle.

**Test 3 ist der wichtigste:** er nagelt Startparameter und ROM-Ordner
der urspruenglichen 16 Systeme auf ihre bekannten Werte fest. Die Liste
wuchs in einem Zug von 16 auf 48 - ein dabei verrutschter Index heisst
"Core startet, ROM laedt nicht", und zwar ohne Fehlermeldung. Test 3b
macht dasselbe fuer die Datenbank-Zuordnung, besonders fuer den Sonder-
fall Game Gear (derselbe Core wie Master System, aber eine eigene
Cover-Datenbank).

Test 4c prueft, dass keine Kombination aus ROM-Ordner und Dateiendung
zweimal vergeben ist - sonst erschiene dieselbe Datei in zwei
Kategorien. Systeme ohne Datenbank stehen in einer Ausnahmeliste MIT
Begruendung (jeweils bei libretro nachgesehen, nicht vermutet).

## test_boxart_streifen.py

Der schnelle Seitenpfad stellt vor dem Neuzeichnen der Zeilen den
Hintergrund der Listenspalte wieder her - mit 10*s Rand nach jeder
Seite. Die Boxart-Karte beginnt aber nicht in festem Abstand: auf HDMI
42 Pixel rechts der Liste, auf CRT 2. Das Band wischte dort acht Pixel
weit in die Karte hinein; sichtbar wurde es erst, als Build 76 die Karte
waehrend des Scrollens nicht mehr jedes Mal darueber malte ("schwarzer
Block ueber Boxart und Gameinfo, beim Loslassen wieder weg").

Test 1 haelt die Voraussetzung fest (der Abstand ist NICHT konstant -
jede feste Pixelzahl an dieser Stelle erzeugt den Fehler erneut), Test 2
beweist auf Pixelebene, dass die Karte einen Scroll-Schritt mit
ausgelassenem Panel unveraendert uebersteht, Test 3 haelt fest, dass das
Auslassen selbst nur auf HDMI greift.

## test_sysart_logos.py

Prueft die Kategorie-Logos unter `frontend/sysart/`. Beide Fehler, die
hier moeglich sind, sind lautlos: ein Logo mit falschem Hintergrund
sieht nur aus wie ein heller Kasten auf der dunklen Karte, ein Logo mit
falsch geschriebenem Dateinamen wird schlicht nie geoeffnet. Zusaetzlich
wird die Groesse gedeckelt - das 3DO-Logo waere sonst bei 900 px Breite
1729 Zeilen hoch (6 MB), um am Ende 234 px breit dargestellt zu werden.

## test_prewarm_abbruch.py

Zwei Fehler an "Miniaturen vorbereiten", die als eine Meldung ankamen.

Der wichtigere Test ist Test 1: `read_action(timeout=0)` hat NIE etwas
gelesen. Bei timeout=0 ist die Deadline sofort erreicht, und die
Pruefung stand ganz am Anfang der Schleife - `select()` wurde also gar
nicht erst aufgerufen. Der Abbruch konnte damit nicht funktionieren, und
zwar lautlos, weil `None` auch der normale Rueckgabewert fuer "keine
Taste" ist. Der Test legt dafuer einen echten evdev-Datensatz in eine
Pipe und prueft, dass der Poll ihn findet UND trotzdem sofort
zurueckkehrt.

Test 3 rechnet nach, dass Titel und Abbruch-Hinweis in beiden Sprachen
und allen drei Aufloesungen in die verfuegbare Breite passen - auf
320x240 waren es vorher 18 bzw. 37 Zeichen Platz bei 29 bzw. 51 Zeichen
Text, und `fb.text()` schneidet still ab.

## test_prewarm_absturz.py

Der Nutzer meldete: "wenn er mit Miniaturen erstellen fertig ist,
springt das Frontend ins OSD". Es ist dort nicht gesprungen, sondern
ABGESTUERZT - der Aufraeum-Block in `run()` leert bei jedem Ende den
Bildschirm und injiziert F12, damit MiSTer sauber sein eigenes Menue
zeigt. Von aussen ist ein Absturz dadurch von einem gewollten Beenden
nicht zu unterscheiden.

Ursache, hier nachgestellt: ein Eintrag ohne Systemkey (Sonder-
kategorien wie System oder Zufalls-Zock haben bewusst `syskey=None`)
fuehrte zu `os.path.join(ART_BASE, None)` - ein **TypeError**, kein
OSError, also von keinem der bestehenden `except`-Zweige gefangen.

Test 3 schickt jede im Frontend vorkommende Eintragsform durch den
kompletten Durchlauf, Test 4 prueft das Sicherheitsnetz selbst (ein
absichtlich ausgeloester Fehler darf hoechstens den Vorgang kosten,
nie die Sitzung), Test 5 die Entdopplung.

## test_script_eingaben.py

`read -r` entfernt den Zeilenumbruch, aber KEIN Wagenruecklauf-Zeichen.
Je nach Startweg (MiSTer-OSD, serielle Konsole, SSH-Client) kommt eine
Eingabe als `"2\r"` an - und

    case "2\r" in 2|hd|HD) ... ;; *) ... ;; esac

trifft dann den `*`-Zweig. In `Frontend_Boxart_Download.sh` bedeutete
der "sd": die Profil-Auswahl war wirkungslos, und zwar lautlos.

Der Test nimmt die ECHTE Skriptdatei, ersetzt nur die letzte Zeile (die
python3 startet) und faehrt das Auswahlmenue mit beiden Eingabeformen.
Test 3 prueft zusaetzlich alle uebrigen Abfragen in `Scripts/`: jede
muss ihre Eingabe entweder saeubern oder ohnehin nur auf ein Praefix
vergleichen (`[nN]*`).

Warum das ueberhaupt ein automatischer Test sein muss: von Hand testet
man mit einer normalen Tastatur, und die liefert kein `\r`. Genau der
Fall, der beim Nutzer auftritt, ist der, den man beim Testen nie
erwischt.

## test_thumb_verdraengung.py

Der MiSTer hat keine gepufferte Uhr: nach dem Start steht sie auf 01:00,
ein paar Sekunden spaeter stellt NTP sie auf die echte Zeit. Die
Verdraengung im Miniaturen-Zwischenspeicher benutzte die Aenderungszeit
der Cache-Datei als "zuletzt benutzt"-Marke und setzte sie bei jedem
Treffer auf die AKTUELLE Systemzeit.

Damit lagen ausgerechnet die beim Start gelesenen Kategorie-Logos nach
dem Uhrensprung zwoelf Stunden in der Vergangenheit - sie waren
schlagartig die aeltesten Dateien im ganzen Zwischenspeicher und flogen
als Erste raus. **Sie wurden weggeworfen, WEIL sie gerade benutzt
wurden.** Im Log des Nutzers stehen die beiden Zeilen Sekunden
auseinander:

    01:00:16  THUMB_CACHE Treffer: 6.3ms (ATARI2600.art, 304x792)
    12:48:33  PERF cover: 1732 ms (ATARI2600.art)

Test 4 stellt genau diesen Sprung nach. Test 1/2 pruefen das Aufraeumen
auf Vorrat (frueher: EIN Eintrag je Schreibvorgang, jeder mit einem
getmtime je Datei - im Gegentest 50 Verzeichnisdurchgaenge bei 50
Schreibvorgaengen, jetzt 4), Test 3 den Schutz der Kategorie-Logos,
Test 6 das Aufraeumen liegengebliebener .tmp-Dateien.

## test_kastenstufen.py

Der Nutzer beschrieb es so: "wenn das Miniaturen vorbereiten
durchgelaufen ist und ich gehe in irgendein System und blaettere durch
die ROMs, kommt es mir so vor, als wuerde das Frontend immer noch
nachjustieren."

Die Ursache: die Hoehe des Boxart-Kastens haengt am TEXT darunter, und
der aendert sich im Betrieb. Startet man ein Spiel zum ersten Mal, kommt
"Gespielt: 12min" als neue Zeile dazu, der Kasten wird um eine
Zeilenhoehe kleiner, der Cache-Schluessel ein anderer - und die beim
Vorbereiten berechnete Miniatur ist wertlos. Dasselbe bei
"Durchgespielt" und bei jeder Aenderung des RA-Fortschritts.
Nachgerechnet gab es bis zu ZWOELF verschiedene Kastenhoehen.

Der Test faehrt den kompletten Kombinationsraum ab (4 Titellaengen x 5
Metadaten-Staende x Spielzeit x Durchgespielt x RA-Fortschritt = 160
Faelle je Aufloesung) und prueft zwei Zusagen:

1. **Hoechstens drei Kastenhoehen** je Aufloesung. Gemessen: CRT
   63/114/165, 480p 279/314/349, HDMI 513/642/771.
2. **Der Text passt IMMER noch vollstaendig** (`cover_h + text_h + 8*s
   <= art_h`). Das ist die wichtigere Zusage - eine Stufung, die Text
   abschneidet, waere schlimmer als das Problem, das sie loest.

Dazu die Gegenprobe, die den eigentlichen Zweck festnagelt: die
"Gespielt"-Zeile, die beim ersten Start eines Spiels dazukommt, darf die
Kastenhoehe NICHT mehr veraendern.

## test_kein_systemhintergrund.py

Build 87 hat die System-Hintergrundbilder komplett entfernt
(Nutzerentscheidung: "grossen Systembildhintergrund komplett
rausnehmen, war eh bloede"). Sie hatten zwei Auftritte, und beide
kosteten Leistung:

1. **Bildschirmfuellend hinter der Spieleliste.** Der Puffer musste bei
   jedem Kategoriewechsel neu zusammengesetzt werden - bei 1920x1080
   8,3 MB, zeilenweise in Python, hier gemessene 41-67 ms und auf der
   MiSTer-CPU entsprechend mehr. Dazu hielt BgCache bis zu VIER solcher
   Vollbildpuffer, bei 1080p rund 33 MB Arbeitsspeicher.
2. **Klein in der Boxart-Spalte**, als Ersatz fuer ein fehlendes Cover.
   Das war mit 200-700+ ms je Skalierung die teuerste Einzeloperation
   im ganzen Frontend - und sie wurde von KEINEM Vorauslader erfasst.

Ein Loeschen quer durch vier Dateien laesst leicht einen Rest stehen,
und ein Rest waere hier heimtueckisch: er kostet nichts, bis ihn ein
spaeterer Umbau versehentlich wieder anschaltet. Der Test prueft
deshalb nicht das Aussehen, sondern die Abwesenheit:

- `fe/art.py` hat kein `BG_BASE`, `BgCache`, `BG` mehr, `fe/settings.py`
  kein `system_bg_enabled`/`toggle_system_bg`/`SYSTEM_BG_DISABLED_FLAG`,
  und im CODE von `frontend.py` (Kommentare ausgenommen, die erklaeren
  ja gerade die Entfernung) taucht keines der Muster mehr auf.
- Ein Eintrag OHNE Cover loest genau EINEN Bildversuch aus - den fuers
  Cover selbst. Frueher kam ein zweiter fuer das Hintergrundbild.
- Zwei Kategorien mit verschiedenem Systemkey haben denselben
  Hintergrund, und der stammt bitgenau aus der `fb.clear()`-Vorlage
  (`fb._rowcache`).
- Im kompletten Systemmenue-Baum (44 Eintraege) gibt es keinen Eintrag
  der Art `system_bg` mehr.

## test_pad_bedienung.py

Build 88 hat drei Dinge zusammengefasst, die alle denselben Ursprung
haben: durchgezaehlt waren FUENF Funktionen ausschliesslich ueber die
Tastatur erreichbar - Volltextsuche, Buchstabensprung, Zufallsspiel,
Durchgespielt-Markierung und der RA-Schaukasten. Am Pad belegt waren nur
A, B, X, Y, Start, Select, L/R, L2/R2 und Mode.

Freie Pad-Tasten gibt es keine mehr, deshalb ist SELECT jetzt ein
Modifikator. Das ist heikler, als es klingt: Select ALLEIN muss weiter
wie Zurueck wirken, darf aber bei einer Kombination NICHT zusaetzlich
ein "zurueck" mitschicken - sonst landet man nach jeder Suche eine
Ebene hoeher. Geloest, indem "select" erst beim LOSLASSEN gemeldet wird
und nur dann, wenn zwischendurch keine Kombination ausgeloest hat.
Genau das prueft Test 1 und 2.

Test 3 nagelt fest, dass die Kombination an der ZIELAKTION der zweiten
Taste haengt und nicht an deren Tastencode - wer sich ueber
"Tastenbelegung anpassen" eine eigene Belegung eingerichtet hat, behaelt
die Kombination sonst nicht.

Test 4 deckt den Fall ab, der im Alltag am ehesten nervt: ein Funkpad
verliert die Verbindung, waehrend Select gehalten wird. Ohne das
Aufraeumen in rescan() waere Select fuer den Rest der Sitzung
"gehalten", und jedes A waere eine Suche.

Test 5/6 der Buchstabenwaehler: das Raster ist vollstaendig, die letzte
Zeile ist kuerzer als die anderen (36 Zeichen + 3 Sondertasten bei 7
Spalten), und keine Bewegung von keinem Feld aus darf ins Leere zeigen.
Test 6 zeichnet ihn in allen drei Aufloesungen - der Framebuffer der
Attrappe ist genau so gross wie der echte, ein Zeichnen ausserhalb
fliegt dort auf.

Test 8 prueft die Hilfe gegen die Wirklichkeit: jeder in section_keys
aufgefuehrte Eintrag muss in BEIDEN Sprachen existieren, F10 darf nicht
mehr als Ausstieg genannt werden (seit Build 77 ersatzlos entfallen),
F1 muss drinstehen, und die F5-Reset-Beschreibung darf keine Haltezeit
mehr nennen (RESET_HOLD ist seit Build 75 auf 0.0). Genau solche
stehengebliebenen Angaben waren der Anlass: "die Hilfe muss eh
ueberarbeitet werden, da stehen Sachen drin die sind nicht mehr
aktuell."

## test_ruhige_boxspalte.py

Vier Rueckmeldungen in einer Nachricht, alle zur Boxart-Spalte.

**Das Aufblitzen.** "Wenn ich durch die ROMs scrolle, etwas langsamer,
ploppt immer erst 'kein Artwork' auf und dann wird das Cover
nachgeladen." Ursache: `get_scaled()` liefert `None` fuer ZWEI voellig
verschiedene Faelle - "es gibt kein Cover" und "ich habe es waehrend des
Scrollens bewusst uebersprungen, es kommt in rund 150 ms"
(COVER_SETTLE, siehe `_defer_uncached` in `fe/art.py`). Der Zeichenpfad
konnte die beiden nicht unterscheiden und malte auch im zweiten Fall den
Platzhalter. Ein Zaehler (`ART._defer_count`) trennt sie jetzt: der
Aufrufer merkt sich den Stand davor und vergleicht.

Test 1 prueft beide Richtungen - wirklich kein Cover MUSS den
Platzhalter zeigen, nur verzoegert darf ihn NICHT zeigen. Test 2
sichert die Voraussetzung dafuer ab: der Zaehler muss an ALLEN drei
Defer-Stellen stehen. Ohne diese Pruefung wuerde Test 1 eine Zusage
pruefen, die er sich selbst nachgestellt hat.

**Der blaue Block.** Der Platzhalter war eine vollflaechig gefuellte
Flaeche in der Akzentfarbe, so gross wie das Cover geworden waere - auf
HDMI gut eine halbe Million Bildpunkte, bei jedem Eintrag ohne Cover neu
gefuellt. Jetzt ein duenner Rahmen. Test 3 zaehlt die gefaerbten
Bildpunkte im Kasten und vergleicht sie mit dem Umfang statt der
Flaeche: gemessen 8.772 statt 537.387 auf HDMI, also rund ein
Einundsechzigstel.

**Keine Spalte bei reinen Ordnerlisten.** Ordner haben praktisch nie ein
eigenes Cover; die Spalte zeigte dort fast immer nur den Platzhalter und
nahm der Liste dafuer knapp die Haelfte der Breite weg. Test 4 deckt die
Faelle ab, in denen die Spalte trotzdem bleiben MUSS - gemischte Ebenen
(Ordner und Spiele nebeneinander) und "Zuletzt gespielt" (syskey=None,
aber echte Spiele). Und er prueft, dass die Bedingung nur noch an EINER
Stelle steht: laufen die drei Aufrufer auseinander, berechnet der
Vorauslader Miniaturen unter einer Kastengroesse, die der Zeichenpfad
nie abfragt.

**Positionsgedaechtnis je Kategorie.** Fuer Unterordner gab es das
laengst (`_nav_position_stack`), eine Ebene hoeher nicht. Test 5 prueft
den Normalfall und die beiden Faelle, in denen ein gemerkter Index
schlimmer waere als keiner: eine kuerzer gewordene Liste und ein
Neu-Einlesen (nach dem sich auch die Kategorie-Nummerierung verschieben
kann).

## test_hinweisbox_flackern.py

Ein Flackern, das der Nutzer per Video gemeldet hat ("das kommt bei
einigen Einstellungen wenn man was veraendert"). Bild fuer Bild
ausgewertet (1920x1080, 60 Bilder/s): die Hinweisbox verschwand **6 mal
pro Sekunde fuer genau zwei Bilder** (33 ms).

Ursache: `draw()` brachte die Seite mit `flip=True` auf den Schirm und
zeichnete die Box ERST DANACH (mit eigenem `flip_rows()` nur ueber das
Box-Band). Zwischen beidem liegt das Rendern der Box - und genau so
lange zeigt der Bildschirm die fertige Seite ohne Box. Der 6-Hz-Takt kam
von der Laufschrift (0.18 s), die wegen `_overlay_active()` bewusst auf
den vollen `draw()` faellt.

Bemerkenswert: der Kommentar bei `any_dialog` in `draw()` beschrieb
diesen Fehler bereits woertlich ("sonst blitzt fuer einen Frame der
Hintergrund ohne Dialog auf") - er war nur fuer die beiden
Bestaetigungsdialoge behoben worden. Die Hinweisbox kam spaeter dazu und
wurde in der Aufzaehlung vergessen.

Geprueft wird deshalb nicht das Aussehen, sondern die **Reihenfolge der
Flips**: solange die Box aktiv ist, darf es pro Aufbau genau EINEN Flip
geben, und der muss NACH dem Zeichnen der Box kommen und ein Vollbild
sein. Test 5 sichert eine Feinheit ab, die beim Bauen auffiel:
`_overlay_active()` prueft die Uhr und darf deshalb pro Aufbau nur
EINMAL ausgewertet werden - liefe die Box genau zwischen zwei Aufrufen
ab, waere der Seiten-Flip unterdrueckt UND die Box nicht gezeichnet, das
Bild bliebe stehen.

## test_vsync_und_wiederholrate.py

Die beiden Latenz-Aenderungen aus Build 93. Beide gehen auf denselben
Satz zurueck: "Ich habe schnelles Scrollen eigentlich standardmaessig
an - und das fuehlt sich manchmal komisch an."

**Das Vsync-Auslassen war zu grob.** Es galt bis Build 92 pauschal fuer
JEDE Kopie, sobald der Schalter an war und gerade gescrollt wurde. Ein
Bildriss in einem zwei Zeilen hohen Streifen sieht niemand - derselbe
Riss quer durch ein 1080-Zeilen-Bild sieht jeder. Ab Build 93
entscheidet zusaetzlich die GROESSE des Bandes
(`VSYNC_SKIP_MAX_ANTEIL`, `Frontend._vsync_ueberspringen()`): bis zu
einem festen Anteil der Bildhoehe wird uebersprungen, darueber und bei
jedem Vollbild wird gewartet. Der Anteil war bis Build 213 25 % und ist
seit Build 214 40 % - warum, steht bei `test_vsync_grenze.py`.

Test 3 ist der wichtigste: er prueft nicht die Schwelle an sich,
sondern dass die tatsaechlich GEMESSENEN Bandhoehen weit von ihr
entfernt liegen - leichter Pfad 11-13 % der Bildhoehe, voller Aufbau
81-84 %. Es gibt also keinen Grenzfall, der bei einer kleinen
Layout-Aenderung zufaellig auf die andere Seite kippt. Test 14 ist der
Regressionsschutz gegen ein versehentliches Zurueckrutschen auf den
alten, pauschalen Aufruf - und prueft zugleich, dass
`_scroll_skip_vsync()` NICHT verschwindet: es beantwortet weiterhin die
andere Frage ("wird gerade schnell gescrollt?") fuer die beiden
Entscheidungen, die gar nichts kopieren.

**Die Wiederholrate war geraten.** Feste 0.08 s bedeuten 12,5
angeforderte Schritte pro Sekunde - unabhaengig davon, ob ein Aufbau
3 ms kostet (CRT, leichter Pfad) oder 110 ms (HDMI, voller Aufbau mit
Cover). Beides ist falsch: im ersten Fall unnoetig traege, im zweiten
kommen mehr Schritte herein als gezeichnet werden koennen. Der
Ueberschuss verschwindet nicht, er staut sich - und der Stau ist genau
das, was man als Lag wahrnimmt. `zeichenzeit_melden()` bekommt die
tatsaechliche Dauer aus `run()` (dieselben Zeitstempel, die der
Ruckler-Detektor ohnehin nimmt - keine einzige zusaetzliche
Zeitabfrage), `_repeat_floor()` leitet den Boden daraus ab.

Test 9 sichert eine bewusste Asymmetrie ab: hoch/runter darf durch die
Messung schneller werden, links/rechts nicht. Bei einem Seitensprung
ist nicht die Rechenzeit die Grenze, sondern das Lesen - schnellere
Hardware aendert daran nichts. Die Tests 10 bis 12 decken ab, was
schiefgehen kann, wenn man eine Regelgroesse aus Messwerten ableitet:
Deckel nach oben, Verwerfen von Unsinn (Uhrensprung, ein
zwischendurch gestartetes Spiel), und Traegheit gegen einen einzelnen
Ausreisser.

## test_vsync_grenze.py

Die Fortsetzung des Absatzes darueber, neun Monate und 121 Builds
spaeter - und ein Lehrstueck darueber, wie eine Zahl still falsch wird,
ohne dass irgendwo etwas kaputtgeht.

Rueckmeldung des Nutzers: "fast scroll enabled bringt gefuehlt
garnichts beim links und rechts scrollen im raster und galerie."

Das war kein Gefuehl. `VSYNC_SKIP_MAX_ANTEIL` stand auf 0.25, gesetzt
fuer die Kacheln von Build 93 - 253 von 1080 Zeilen, 23,4 %, knapp
drunter. Seit Build 211 sind die GROSSEN Kacheln der Standard, und
dasselbe Band misst 379 Zeilen: 35,1 %. Darueber. Der Schalter konnte in
der Kachelansicht gar nicht greifen, und der Absatz darueber sagt genau
das voraus ("kein Grenzfall, der bei einer kleinen Layout-Aenderung
zufaellig auf die andere Seite kippt") - die Aenderung war nur keine
kleine.

**Test 1 ist der eigentliche Wert dieser Datei.** Er rechnet die
Bandhoehen aller acht Aufloesungen mit DERSELBEN Zusammenfassung wie
`_baender_flippen()` und vergleicht sie gegen fest verdrahtete
Messwerte (quer gross: 35,1 / 35,1 / 37,5 / 32,1 %). Messwerte in
Kommentaren veralten still; hier werden sie rot. Wer an der
Kachelgroesse, den Abstaenden oder der Fusszeile dreht, erfaehrt in
dieser Ausgabe, dass er die Grenze mitverschoben hat.

**Test 6 ist der einzige, der etwas beweist.** Die Tests 1 bis 5
rechnen - und eine richtige Rechnung, die der Zeichenweg nicht
benutzt, ist genau der Fehler aus Build 133 (die Aufrufer rechneten mit
`None`, also "Vollbild", und bekamen deshalb immer ein Warten). Test 6
haengt sich also in `flip_rows()` und sieht nach, was wirklich ankommt:
mit Schalter `skip_vsync=True` fuer beide Baender, ohne Schalter fuer
keines. Die Gegenprobe gehoert dazu - ein festes `True` im Zeichenweg
waere sonst genauso gruen.

**Test 7 haelt fest, was NICHT behoben ist.** Der Nutzer hat Raster und
Galerie in einem Satz genannt; die Grenze hilft nur dem Raster, weil
`_draw_items_galerie()` bei jedem Schritt das Vollbild kopiert. Solange
das so ist, prueft der Test es - damit niemand (auch ich nicht) spaeter
glaubt, Build 214 haette die Galerie mitgenommen.

## test_rechteck_flip.py

Der Rechteck-Flip aus Build 215 - und die riskanteste Art von
Optimierung, die es in diesem Frontend gibt: er kopiert WENIGER, und
alles, was er zu wenig kopiert, bleibt als Rest des vorigen Bildes
stehen. Genau diese Sorte Fehler gab es hier schon viermal (Build 80,
122, 125, 128).

Anlass war eine Rueckmeldung ohne Umschweife: "das scrollen koennte echt
ueberall ob nach links rechts oben unten viel schneller sein." Die
Ursache stand in einem Satz: `flip_rows()` kennt keine Spalten. Gemessen
je Scrollschritt auf 1080p:

    Kachelansicht links/rechts   3,74 MB  ->  1,19 MB
    Kachelansicht hoch/runter    6,50 MB  ->  1,19 MB
    Galerie (VOLLBILD)           7,91 MB  ->  3,71 MB

**Der Kern des Tests sind die Bloecke 2 bis 5**: `fb.mm` gegen einen
vollen Aufbau, in allen Ansichten, quer, hochkant und CRT, mit kurzen
und langen Titeln und mit Fussmeldung. Der Puffer wuerde hier nichts
beweisen - er ist in beiden Faellen gleich, egal wie viel davon
anschliessend auf den Schirm wandert.

**Block 6 hat eine Zahl im Quelltext ueberfuehrt.** Dort stand die
Galerie mit 1,02 MB und daraus der Schluss, sie duerfe jetzt auch das
Vsync-Warten auslassen. 1,02 MB sind die wirklich GEAENDERTEN
Bildpunkte; kopiert werden die freigeraeumten RECHTECKE, und die
Textspalte wird auf ihrer ganzen Hoehe freigeraeumt, weil der Titel mal
kuerzer und mal laenger ist. Es sind 3,71 MB, also 47 % der Bildhoehe -
ueber der Grenze. Die Galerie wartet weiterhin, und Block 6b prueft
genau das, auf beiden Seiten.

**Block 8 ist die subtilste Frage des Builds.** Die Proben des
Bildwaechters sind ganze ZEILEN, ein Rechteck schreibt eine Zeile nur
zum Teil. Der Sollwert wird trotzdem aus dem Puffer aufgefrischt - das
ist nur richtig, solange der Puffer ausserhalb der Rechtecke schon
vorher dem Schirm entsprach. Waere es nicht so, meldete der Waechter das
eben selbst Geschriebene als fremdes Bild und kopierte zur "Reparatur"
das Vollbild, bei jedem Schritt: das Bild bliebe richtig, der ganze
Gewinn waere weg, und die Bloecke 2 bis 5 saehen es nicht. Geprueft
werden 40 Schritte auf null Reparaturen - und danach, dass ein echter
Fremdschreiber weiterhin auffaellt.

Beim Bauen ist dieser Block einmal falsch rot geworden, und der Fehler
war meiner: er rief `_waechter_pruefen()` genau EINMAL. Der sieht aber
seit Build 210 nur 4 von 20 Proben je Blick an (Ringverfahren), die
manipulierte Zeile war schlicht nicht dran. Jetzt so viele Blicke, wie
der Ring braucht.

## test_restore_in_c.py

Das Freiraeumen des Hintergrunds in C (Build 216) - und eine vergessene
Haelfte von Build 209.

`_bg_fill()` und `_restore_row_bg()` sind Zwillinge: beide kopieren einen
Ausschnitt der Hintergrund-Vorlage zeilenweise in den Puffer. Build 209
hat den einen nach C geholt und den anderen stehen gelassen -
ausgerechnet den, der in JEDEM Scrollschritt laeuft. Je Schritt sind das
815 Bildzeilen in der Kachelansicht und 1541 in der Galerie.

**Test 3 ist die einzige Zahl in dieser Datei, die etwas ueber Tempo
sagt - und sie ist eine ZAEHLUNG.** Gezaehlt werden die Durchlaeufe der
Python-Schleife; vorher waren das 815 bzw. 1541, jetzt muessen es null
sein. Eine Zaehlung gilt auf jedem Rechner. Millisekunden von hier
bedeuten fuer den DE10-Nano nichts: der Faktor ist bei reinem Python 39
(gemessen an Abschnitt C des Benchs), bei zeilenweisen Kopien noch
groesser.

**Test 1 nimmt die schiefen Formen**, nicht die schoenen: ein Punkt, der
letzte Punkt, Ueberhang rechts und unten, negative Ecken, dazu zwanzig
zufaellige. Genau an den Raendern rechnet die C-Fassung selbst
(`abrunden_div`, `max_rows`), und dort koennte sie um eine Zeile
abweichen, ohne dass es in einer Ansicht auffiele.

**Test 2 prueft, dass der Zeichenweg wirklich durch C geht.** Ein still
fehlgeschlagener C-Aufruf waere richtig, aber ohne Gewinn - und Test 1
saehe es nicht.

**Test 5 haelt die Abkuerzung fest**: deckt der Bereich die ganze Breite
ab, ist er ein zusammenhaengender Block und wird mit EINER Zuweisung
kopiert, ohne C-Aufruf. Das steht seit Build 132 da und war schon damals
gemessen.

## test_rechteck_flip.py, Bloecke 13 und 14 (Build 218)

Die Listenansicht. Ein Navigationsschritt aendert zwei Textzeilen LINKS
und die Boxart-Spalte RECHTS - und weil eine Teilkopie bisher nur Zeilen
kannte, umfasste sie alles dazwischen: auf 1080p 6,83 MB (Spieleliste)
bzw. 5,89 MB (Hauptseite), also 86 und 75 Prozent des Bildes fuer zwei
Zeilen und eine Spalte. Mit Rechtecken sind es 3,12 und 1,30 MB.

**Block 14 prueft die Deckungspruefung, und die ist der Kern des
Builds** - nicht das Kopieren. Rechtecke sind nur richtig, wenn sie
alles enthalten, was der Schritt gezeichnet hat; sonst bleibt ein Rest
des vorigen Bildes stehen (Build 80/122/125/128). Geprueft werden Luecke
am Anfang, am Ende, in der Mitte, aneinandergrenzende Rechtecke, keine
Rechtecke - und am echten Pfad, dass ohne die Spur der Boxart-Spalte
beim Band bleibt.

**Die Grenze dieser Pruefung steht ebenfalls im Test**, weil sie beim
Bauen zugeschlagen hat: sie vergleicht ZEILEN. Auf der Hauptseite hat
das Rechteck der Boxart-Spalte die Zeilen der Listenzeile scheinbar
abgedeckt, obwohl es in einer anderen SPALTE liegt - 210.600 abweichende
Bildpunkte, gefunden vom Pixelvergleich in Block 13. Seither tragen die
leichten Pfade ihre Zeilenbaender ausdruecklich mit ihrer Spalte ein
(`_spalten_rechteck()`).

**UND DIE FALLE, IN DIE ICH ZWEIMAL GETRETEN BIN**, jetzt als Ablauf im
Test: `_force_full_redraw` ist eine EINMAL-Flagge, und der Listenpfad
von `draw()` raeumt sie NICHT ab - das tun nur die leichten Pfade beim
Aussteigen. Wer "voll aufbauen, dann leichten Schritt messen" schreibt,
misst nichts: die Flagge steht noch, der leichte Pfad lehnt ab, das Bild
bleibt stehen, und der Vergleich zeigt 839.175 abweichende Bytes, die
nur von der ausgelassenen Zeichnung kommen. Dieselbe Zahl kam mit
Rechtecken UND mit Band heraus. Richtig ist: voll aufbauen, Flagge mit
einem leichten Aufruf verbrauchen, OHNE Zwang noch einmal aufbauen, dann
messen.

Und noch ein Befund ueber das Messgeraet selbst: `fe.draw()` ruft den
leichten Pfad der Liste NIE (`_draw_navigate_items` haengt an `run()`).
Abschnitt B und J des Benchs haben fuer die Liste deshalb bis Build 217
den vollen Neuaufbau gemessen und "je Schritt" darueber geschrieben.

## diag_flip_deckung.py

DIAGNOSE (kein Pass/Fail-Test): deckt der Rechteck-Flip wirklich alles
ab, was sich geaendert hat?

**Die Frage, an der Build 218 gescheitert ist.** Seit Build 215 geht
nicht mehr das ganze Bild auf den Schirm, sondern nur noch die
Rechtecke, die der Zeichenweg als veraendert gemeldet hat
(_flip_spuren). Meldet eine Stelle ihr Rechteck NICHT, bleibt dort der
alte Inhalt stehen - im Puffer sieht alles richtig aus, auf dem Bild
nicht. In Build 218 waren das 210.600 Bildpunkte auf der Hauptseite,
und gefunden wurden sie durch Zufall.

Das Werkzeug fragt es mechanisch: einen leichten Schritt zeichnen, den
Puffer vorher und nachher vergleichen (welche Punkte haben sich
GEAENDERT), die gemeldeten Rechtecke dagegenhalten (was ginge auf den
Schirm), Differenz bilden. Ausgegeben wird je Ansicht die Zahl der
ungedeckten Punkte und ihr umschliessendes Rechteck - damit man weiss,
WO man suchen muss.

**Zwei Fallen stecken im Werkzeug selbst**, beide beim Bauen
aufgelaufen und beide im Quelltext vermerkt:

1. Gehakt werden muessen die drei flip-Wege SELBST, nicht
   _rechtecke_flippen(). Die Listenansicht schickt ihre Rechtecke am
   Verteiler vorbei direkt an fb.flip_rechtecke() - ein Haken eine
   Ebene zu hoch meldet fuer sie "VOLLBILD", also das Gegenteil dessen,
   was auf dem Geraet passiert.
2. Warmgelaufen werden muss mit ECHTEN Schritten, nicht mit zwei
   draw(). _force_full_redraw ist ein Einmal-Schalter, den der
   Listenpfad von draw() nicht loescht (der Fund aus Build 218) - wer
   nur zweimal zeichnet, misst zweimal den vollen Aufbau.

Die Zahlen decken sich mit dem Geraet: Hauptseite Liste 1,83 MB
(Geraet 1,8), Spieleliste Liste 3,39 (3,5), Hauptseite Raster 1,35
(1,3). Das ist der Grund, dem Werkzeug zu glauben.

## test_text_in_c.py

Der Textzeichner in C (Build 227).

Bis Build 226 ging JEDE Textzeile des Frontends durch dieselbe
Python-Schleife. Jetzt gibt es einen zweiten Weg, der dieselben
Bildpunkte erzeugen MUSS - sonst steht derselbe Text je nach Weg zwei
Punkte weiter rechts, und gefunden wird das erst auf dem Fernseher des
Nutzers. Der Kern des Tests ist deshalb ein stumpfer Vergleich:
dieselbe Zeile zweimal zeichnen, einmal ueber C und einmal ueber
Python, und die Puffer Byte fuer Byte gegeneinanderhalten - ueber den
ganzen ASCII- und Latin-1-Bereich, ueber alle Schriftgroessen, ueber
die Grenzfaelle am rechten und unteren Rand.

**Test 5 ist der, der weh tun wuerde.** In Python schuetzt der Puffer
sich selbst; in C gibt es nur den Zeiger. Ein Auftrag, der nicht
hineinpasst, verwirft den GANZEN Bund - sonst stuende die Haelfte da
und der Aufrufer zeichnete sie in Python noch einmal darueber.
Geprueft mit einem Wachposten hinter dem Nutzbereich.

**Test 7 haelt das gemerkte "schon einmal da" fest.** Der erste
Auftritt eines Textes legt KEINEN Cache-Eintrag an, der zweite schon:
beim Scrollen kommt jeder Titel genau einmal vor, Menuepunkte und
Kopfzeilen bei jedem Bild wieder. Vorher verdraengten die Einmaligen
genau die Eintraege, die getroffen worden waeren.


## test_zeilen_in_c.py

Die Zeilenkopie mit ZWEI Schrittweiten (Build 225, libdragend 6).

rechtecke_kopieren() aus Build 215 kann nur Puffer mit DERSELBEN
Schrittweite. Ein dekodiertes Cover liegt dicht gepackt (Breite * 4),
ein Textstreifen ebenso, das Ziel hat die Schrittweite des Bildschirms
- beide hatten deshalb eine Python-Schleife ueber die Bildzeilen.

**Test 3 ist der eigentliche Inhalt.** Acht Faelle, in denen C
absichtlich mehr angeboten bekommt, als hineinpasst: Hoehe weit zu
gross, Quelle zu kurz, x und y hinter dem Rand, Breite groesser als die
Zeile, negative Masse, Schrittweite null. Hinter dem Zielpuffer steht
ein Wachposten, und der muss unveraendert bleiben. In C gibt es kein
bytearray, das sich beschwert - es gibt nur einen Speicherfehler, und
den sieht man unter Umstaenden erst Wochen spaeter an ganz anderer
Stelle.


## test_update_check.py

Die Update-Info (Build 224) - und die Zahl, die sie neunzehn Builds lang
lahmgelegt hat.

Im Log des Nutzers stand bei jedem Start:

    Update-Check: GitHub meldet Version '4.7' (lokal: '4.7')
    Build-Check fehlgeschlagen: Unterminated string starting at:
        line 4 column 14 (char 229)

und in seinem update_check_state.json:

    "notified_build_id": "2026-09-27-204"

Beides zusammen war die Diagnose. check_for_build_update() las die
Antwort mit resp.read(2000); das Feld "details" in LATEST_BUILD.json ist
die ausfuehrliche Build-Beschreibung und seit Build 205 mehrere Kilobyte
lang. Gelesen wurden also 2000 Byte MITTEN AUS EINEM STRING.

**Test 2 ist der, der gefehlt hat.** Er nimmt die ECHTE Datei aus dem
Paket und prueft sie gegen die Grenze - mit mindestens dem Vierfachen
Luft. Er waere bei Build 205 angeschlagen, als die Beschreibung
hinueberwuchs. Dazu prueft er, dass die Kurzbeschreibung in den Dialog
passt (rund 216 Zeichen auf HDMI); auch das ist schon einmal mitten im
Satz abgeschnitten worden.

**Test 3 trennt zwei Fehler, die gleich aussehen.** Eine abgeschnittene
Antwort und echtes kaputtes JSON melden beide "kein gueltiges JSON" -
nur fuehrt das eine zu einer groesseren Grenze und das andere zur Suche
nach der kaputten Datei. Der Check sagt jetzt im Log, welcher der beiden
Faelle vorliegt, und der Test haelt die Unterscheidung fest.


## test_schrift.py

Die zweite Schrift (Build 223) - MiSTers eigene OSD-Schriften.

Der Nutzer hatte eine Schrift von einer Download-Seite verlinkt und
gefragt, ob wir sie einbauen koennen. Sein eigener Einwand war der
bessere Weg: MiSTer bringt seine OSD-Schriften mit, einstellbar in der
MiSTer.ini. Die liegen bereits auf SEINER Karte - wir lesen nur.

**Test 8 ist der Grund fuer das Ganze.** Er geht durch das komplette
Paket und meldet JEDE .pf-, .ttf-, .otf- oder .woff-Datei. Eine fremde
Schrift mit unklarer Lizenz hat in einem oeffentlichen Repository nichts
verloren, und ein Test ist hier verlaesslicher als ein Vorsatz.

**Test 2 prueft die einzige Formatfrage.** Eine .pf ist 768 Byte, 96
Zeichen zu je 8 Byte ab Leerzeichen - also genau unser FONT8X8. Nur die
Bitfolge ist umgekehrt: dort ist das oberste Bit der linke Bildpunkt.
Der Test schreibt eine Diagonale in eine Datei und liest nach, dass sie
in dieselbe Richtung laeuft. Uebersieht man das, steht jeder Buchstabe
spiegelverkehrt da.

**Test 5 ist die Haelfte, die man vergisst.** _glyphcache und _textcache
halten fertig gerechnete Bildpunkte. Wird nur die Tabelle getauscht,
bleibt jeder schon gezeichnete Text in der alten Schrift stehen - und
zwar genau die haeufigen, denn die liegen sicher im Zwischenspeicher.

**Test 7 haelt fest, dass die MiSTer.ini nur GELESEN wird.** In diese
Datei schreibt das Frontend an genau einer Stelle (dem [Menu]-Block fuer
den Roehrenmodus, mit Sicherungskopie). Die Schriftwahl des Nutzers
fassen wir nicht an - der Test vergleicht die Datei danach byteweise.


**Test 9 kam mit Build 228 dazu.** Die Auswahl ist jetzt eine eigene
Seite mit Ordnern statt links/rechts im Systemmenue - derselbe Grund
wie bei den Masken: MiSTers Schriftsammlung liegt in Unterordnern.
Geprueft wird der Aufbau einer Ebene (eigene Schrift und "wie im OSD"
nur auf der Wurzel, Ordner davor, Dateien dahinter), dass die
OSD-Zeile wegfaellt, wenn in der MiSTer.ini gar kein `font=` steht,
und dass die Vorschau in einem `finally` zurueckgenommen wird - auch
wenn unterwegs etwas schiefgeht, darf das Frontend nicht in einer
halb gewechselten Schrift stehenbleiben.

## test_masken.py

MiSTers Lochmasken im Frontend (Build 226, erweitert in Build 227).

Die Dateien liegen in `/media/fat/Shadow_Masks` auf der Karte des
Nutzers - wir lesen sie nur. **Test 6 geht das ganze Paket durch und
meldet jede Maskendatei, die sich einschleicht.** Ein Test ist hier
verlaesslicher als ein Vorsatz, genau wie bei den Schriften.

**Test 2 ist der, den die Wirklichkeit erzwungen hat.** Eine Maskendatei
kann MEHRERE Muster enthalten, je eines fuer eine Bildhoehe - 106 von
1207 Dateien der echten Sammlung tun das. Der erste Leser kannte nur den
ersten Block und warf ausgerechnet die aufwendigsten Masken weg (Sony
PVM, Commodore 1084, Mitsubishi Megaview).

**Test 4 prueft die Phase.** Das Muster richtet sich an der absoluten
Bildschirmposition aus, nicht an der Ecke des kopierten Rechtecks -
sonst saesse es in jedem Teilstueck woanders und das Bild zerfiele beim
Scrollen in sichtbare Kacheln. Geprueft wird das so: zwei Haelften
einzeln kopiert muessen Byte fuer Byte dasselbe ergeben wie eine Kopie
am Stueck.

**Test 5 haelt die drei Stellen fest, an denen es kippen koennte:** die
Maske darf NICHT in den Puffer (sonst wird das Bild mit jedem
Scrollschritt dunkler, weil der naechste Teilaufbau sie erneut
darueberlegt), beide Bildwaechter muessen sich mit Maske den SCHIRM
merken statt des Puffers (sonst melden sie in jedem Bild fremden Inhalt
und kopieren alles neu), und faellt C aus, wird ohne Maske kopiert -
lieber ein Bild ohne Effekt als gar keines.

**Test 10 kam mit Build 228 dazu**: die vier Modi (1x, 2x, gedreht).
Geprueft wird nicht nur, dass gedreht und verdoppelt wird, sondern die
Eigenschaft, an der C haengt - nach JEDER Umformung muessen alle
Faktoren in 0..31 liegen und die Tabelle genau breite*hoehe*3 Werte
haben. Steht dort etwas anderes, lehnt C den ganzen Aufruf ab und das
Bild bliebe ohne Maske. Mitgeprueft: 16x16 (die groesste Maske) wird in
2x zu 32x32 und bleibt damit unter der C-Grenze von 64.

**Test 7 bis 9 kamen mit Build 227 dazu** - auf Zuruf des Nutzers:
"lochmasken in unterordner anzeigen sonst zuviel auswahl". Eine Liste
aus 1207 Zeilen ist keine Auswahl.

- **Test 7** prueft eine Ebene des Baums: Ordner vorn, Masken dahinter,
  je mit der Zahl der Masken darin; ein Ordner ohne eine einzige Maske
  faellt weg (die Sammlung hat solche - Vorlagen, Lesetexte), und der
  Weg nach oben endet an der Wurzel statt darueber hinauszulaufen.
- **Test 8 ist der Fund in `/media/fat/Presets`.** Ein Preset ist eine
  winzige INI mit einem ganzen Satz Videoeinstellungen; ihre Zeile
  `mask=` nennt genau eine Datei aus `Shadow_Masks`. Geprueft wird vor
  allem, was WEGFALLEN muss: `mask=off`, eine Maske, die nicht auf der
  Karte liegt, und alles, was keine `.ini` ist. Ein Eintrag, der beim
  Druecken nichts tut, ist schlimmer als keiner.
- **Test 9 laeuft den Baum wirklich ab**, statt im Quelltext zu suchen:
  Wurzel, hinein in die Presets, zurueck, zwei Ebenen hinunter und
  Stufe fuer Stufe wieder herauf. Genau dafuer steht `ebene()` in
  `fe/masken.py` und nicht in der Zeichenschleife.



## test_dateibaum.py

Der gemeinsame Dateibaum von Masken und Schriften (Build 228).

Build 227 hat die Lochmasken in Ordnern gezeigt, statt 1207 Dateien in
eine Liste zu kippen. Der Nutzer hat daraufhin gesagt: "das was wir mit
masken gemacht haben sollte auch mit denn fonts also der schrift
passieren." Damit gibt es zwei Sammlungen mit derselben Aufgabe - und
zwei Stellen, die dasselbe tun, laufen auseinander. Also steht das
Blaettern EINMAL in `fe/dateibaum.py`.

Geprueft werden die vier Entscheidungen, die den Baum brauchbar machen:

1. **Ordner vorn, jeder mit seiner Anzahl** (rekursiv gezaehlt). Einen
   Ordner blind zu waehlen waere genau das Blaettern, das abgeschafft
   werden sollte.
2. **Leere Ordner fallen weg.** Beide Sammlungen haben welche
   (Vorlagen, Lesetexte, Bilder) - sie waeren Sackgassen.
3. **Der Weg zurueck endet an der Wurzel** und laeuft nicht darueber
   hinaus. Wer hineinkommt und nicht wieder heraus, ist schlechter
   dran als mit der langen Liste.
4. **Jeder Fehler endet in einer leeren Liste**, nie in einem Absturz -
   auch eine Datei an der Stelle, an der ein Ordner erwartet wird.

**Test 6 ist der eigentliche Zweck.** Er sieht nach, dass beide Module
den Baum wirklich benutzen und keine eigene `os.listdir`-Schleife mehr
haben. Gaebe es daneben eine zweite Implementierung, waere nichts
gewonnen.

## test_negativ_merken.py

Das gemerkte NEIN (Build 222) - und der Stillstand, der es vergisst.

Abschnitt J sagte im Bericht vom 29.09. fuer die Spieleliste:

    cover 0.00   (davon Karte 13.44 in 20 Zugriffen)

Zwanzig Zugriffe auf die SD-Karte JE SCROLLSCHRITT, und der Posten
"cover" daneben mit 0,00 - die Zugriffe liefen also an der Messung
vorbei, mitten durch den REST. Nachgestellt auf dem
Entwicklungsrechner: ein Eintrag OHNE Cover kostete drei Zugriffe, bei
JEDEM Schritt wieder, auch beim zehnten Mal auf denselben Eintrag.
Gemerkt wurde naemlich nur ein TREFFER.

**Die Gegenprobe ist der eigentliche Test.** Das Nein darf nicht
stehenbleiben: der Arbeitsprozess schreibt Miniaturen auf die Karte,
waehrend hier geblaettert wird. Deshalb pruefen Test 3 und 6, dass eine
Datei, die WAEHRENDDESSEN entsteht, nach dem Loslassen gefunden wird -
und dass ein Wartefall dem Nein gar nicht erst traut. Genau diese
beiden Faelle haben beim Bauen test_kaltes_cover.py und
test_cover_prewarm.py rot gemeldet, bevor die Ausnahmen drin waren.

Test 5 prueft, dass negativ_vergessen() an der FLANKE haengt (von
"blaettert" nach "steht") und nicht bei jedem Seitenaufbau laeuft - ein
Zwischenspeicher, den niemand leert, ist ein Fehler mit Ansage, und
einer, der bei jedem Aufbau geleert wird, ist keiner.


**Test 8 kam mit Build 229 dazu**, auf den Befund des Nutzers: "die roms
die keine boxarts haben ploppen immer etwas spaeter auf oder werden
nachgerechnet". Das Nein wurde bei JEDEM Stillstand weggeworfen - also
jedesmal beim Aufhoeren zu scrollen, und damit genau in dem Moment, in
dem man hinsieht. Jetzt hoechstens alle `NEGATIV_TAKT` Sekunden.
Geprueft wird beides: dass gedrosselt wird UND dass wirklich geraeumt
wird, wenn es dran ist - aus "zu oft" darf nicht "nie" werden, denn ein
Cover, das jemand nachtraeglich hinlegt, taeuchte sonst nie auf. Und der
Arbeitsprozess raeumt sein eigenes Nein weiterhin sofort weg.

## test_flaechen_in_c.py

Das Fuellen von Flaechen in C (Build 219) - und die einzige Stelle in
diesem Projekt, an der eine Optimierung ausdruecklich NUR ueber einer
Schwelle gilt.

Auf dem DE10-Nano war "karten" der groesste benannte Posten eines
Scrollschritts (Abschnitt J): 47,0 ms in der Spieleliste, 35,2 in der
Galerie, 28,7 auf der Hauptseite - gefuellte und abgerundete Rechtecke
samt Schatten, alles Schleifen ueber Bildzeilen. Angeschlossen ist genau
EINE Stelle, `fb.rect()`, und die erwischt fast alles: die abgerundeten
Fassungen zeichnen nur ihre Eckenzeilen selbst und lassen den Mittelteil
von dort fuellen - bei der Boxart-Karte 876 von 900 Zeilen.

**Test 3 ist der eigentliche Punkt**, und er hat zwei Irrtuemer
ueberlebt. Der Sprung nach C kostet selbst etwas, also gilt er erst ab
einer Schwelle - und die richtige Schwelle zu finden hat zwei Anlaeufe
gebraucht:

    Build 219, Schwelle in ZEILEN (256):
        700x32    Python 0,010 ms   C 0,007 ms   ->  1,4x   verpasst!
         60x40    Python 0,006 ms   C 0,062 ms   ->  0,1x

    Build 220, Schwelle in PUNKTEN (16384) - und was sie verpasst:
          3x771   Python 0,195 ms   C 0,014 ms   -> 14,5x   verpasst!
          9x361   Python 0,092 ms   C 0,017 ms   ->  5,6x
        288x9     Python 0,004 ms   C 0,008 ms   ->  0,6x
        697x3     Python 0,002 ms   C 0,007 ms   ->  0,3x

Eine Zahl war fuer zwei Gruende zustaendig, und deshalb lag sie beide
Male falsch. Gespart wird (a) eine Zuweisung JE ZEILE - dafuer zaehlt die
Zeilenzahl - und (b) die Nutzlast, die in `memcpy` wandert - dafuer
zaehlt die Flaeche. Ein 3x771-Balken hat 2314 Punkte und trotzdem 771
Zuweisungen. Jetzt gilt `h >= FLAECHEN_C_MIN_ZEILEN` (32) ODER
`w*h >= FLAECHEN_C_MIN_PUNKTE` (16384), und der Test prueft beide
Schwellen in BEIDE Richtungen: eine Zeile bzw. einen Punkt darunter darf
es NICHT nach C gehen. Eine Optimierung, die den haeufigen Fall
verschlechtert, ist keine.

**Die Zahlen stammen seit Build 221 vom GERAET**, und das ist der
wichtigste Satz hier. Aus Abschnitt I/3 eines echten Berichts lassen
sich beide Kostenkurven bestimmen:

    C      = 1,00 ms + 0,0000057 * Punkte
    Python = 0,25 ms + Zeilen * (0,0080 + 0,000012 * Breite)

Der Sprung nach C kostet auf dem DE10-Nano also rund eine MILLISEKUNDE,
auf dem Entwicklungsrechner 0,007. Eine Schwelle, die hier gemessen
wird, ist dort um mehr als den Faktor hundert daneben - genau das ist
Build 220 passiert, und der Bericht hat es gezeigt: "60x40 ... 0,6x -
genutzt: ja". Deshalb halten zwei Pruefungen die Formen namentlich fest,
die dem Geraet nicht gefallen haben (60x40 und 853x21, die
Zeilenmarkierung der Liste).

**Und der Rahmen.** Vier Balken, von denen einzeln keiner die Schwelle
erreicht - zusammen schon. `fb.rect_viele()` schickt sie in EINEM Aufruf
weg (Kachelrahmen 0,199 -> 0,014 ms, Platzhalterrahmen 0,404 -> 0,018
ms). Test 2 prueft, dass dabei Byte fuer Byte dasselbe herauskommt wie
bei einzelnen `rect()`-Aufrufen, auch mit ueberlappenden Ecken, halb
ausserhalb des Bildes und mit leeren Rechtecken dazwischen.

**Test 4 entschaerft eine Falle, die es schon vorher gab.** Bis Build 218
wurde jede libdragend verworfen, deren Version nicht GENAU passte. Ein
Teil-Update (neue frontend.py, alte .so) hiess damit: kein C mehr, auch
nicht fuer das Verkleinern - auf dem Geraet der Faktor 124. Jetzt gilt
eine Spanne, und die neue Funktion wird in einem EIGENEN try angebunden;
geprueft wird, dass ohne sie alles andere weiterlaeuft.

**Test 6 bewacht die Bauanleitung.** `c/bauen.sh` baut seit Build 219
alle drei Fassungen - auch die fuer den Entwicklungsrechner. Blieb sie
aussen vor, verglich "C gegen Python" irgendwann eine alte Fassung mit
neuem Python und meldete Gruen fuer etwas, das auf dem Geraet anders
aussieht.

Zwei bestehende Tests haben diesen Build mitbekommen, und beide zu Recht:
`test_scharf_verkleinern.py` haelt die Versionsnummer fest verdrahtet
("wer die eine anfasst, soll hier stolpern") - genau das ist passiert.
Und `test_cover_panel.py` misst die Ersparnis von Build 97/98; die gilt
fuer den Python-Weg, denn in C verschwindet sie im Grundaufwand des
Sprungs. Gemessen wird sie jetzt dort, wo sie zutrifft.

## test_ra_einstellungen.py

Die RA-Einstellungen der MiSTer-Hauptanwendung, bedienbar aus unserem
System-Menue (Build 95).

**Was hier auf dem Spiel steht.** `/media/fat/retroachievements.cfg`
gehoert NICHT uns. Darin stehen die RA-Zugangsdaten des Nutzers
(Benutzername UND Passwort), moeglicherweise Kommentare, und in einer
kuenftigen MiSTer-Version Schluessel, die es heute noch nicht gibt. Ein
Fehler in `fe/ra_settings.py` kostet nicht ein falsches Pixel, sondern
im schlimmsten Fall den Zugang zu RetroAchievements. Deshalb prueft
Test 1 als erstes und wichtigstes, dass nach einer Aenderung **genau
eine Zeile weg und eine dazugekommen** ist - und zwar die gemeinte.

Die uebrigen Tests decken die Faelle ab, in denen ein naiver
INI-Editor still etwas kaputtmacht:

- **Test 2** - eine auskommentierte Zeile (`#multiline_desc=1`) darf
  nicht als gesetzter Wert gelten und nicht wiederbelebt werden.
- **Test 3** - ein NEUER globaler Wert muss VOR dem ersten
  `[Abschnitt]` landen. Am Dateiende angehaengt stuende er hinter
  `[Gameboy]` und waere damit plötzlich ein Gameboy-Wert.
- **Test 9** - Zuruecksetzen entfernt nur unsere drei Pro-Core-Werte
  und laesst fremde Schluessel im selben Abschnitt stehen.
- **Test 10** - fehlt die Datei, wird sie NICHT angelegt. Sie enthaelt
  Zugangsdaten; eine von uns erzeugte Datei ohne Benutzername waere
  fuer MiSTer wertlos.
- **Test 14** - der gefaehrlichste denkbare Fehler: es gibt ZWEI
  Dateien namens `retroachievements.cfg` (unsere unter
  `/media/fat/frontend/` mit Benutzername + Web-API-Schluessel, MiSTers
  unter `/media/fat/` mit Benutzername + Passwort). Geprueft wird, dass
  die Pfade verschieden sind und `ra_settings.py` nichts aus
  `retroachievements.py` importiert.

**Test 11** haelt eine Eigenart fest, die leicht zu uebersehen ist:
MiSTer legt seine Werte pro CORE ab, nicht pro System. Game Boy und
Game Boy Color benutzen denselben Core ("Gameboy"), SNES und SMW Hacks
ebenfalls ("SNES") - eine Aenderung gilt also zwangslaeufig fuer beide.
Der Bildschirm muss das auch dazusagen.

**Test 12** zeichnet den Bildschirm wirklich, in beiden Aufloesungen.
Zwei Layout-Fehler waren nur so zu finden und sind beide im gerenderten
PNG aufgefallen, nicht im Quelltext: auf CRT frass das lange deutsche
Label den WERT auf ("Bestenlisten-Aktualisierungen: ~" - ausgerechnet
die Information, um die es geht), und die Bedienzeile wurde mitten im
Wort abgeschnitten. Werte stehen jetzt rechtsbuendig und bekommen ihren
Platz zuerst; von der Bedienzeile gibt es drei Laengen.

## Scroll-Blitting (entfernt in Build 102)

Hier standen `test_scroll_blitting.py` und `bench_scrollblit.py`. Die
Idee aus Build 96: sobald die Markierung den Listenrand erreicht hat,
ist jeder weitere Schritt ein kompletter Seitenaufbau - statt ihn zu
bauen, den schon gezeichneten Block um eine Zeilenhoehe im Speicher
verschieben und nur die vier wirklich geaenderten Zeilen neu zeichnen.

**Der Test prüfte nicht die Geschwindigkeit, sondern das Bild**, und
genau das war seine Berechtigung: er hat zwei Fehler gefunden, die man
beim Lesen des Codes nicht sieht - eine falsche Aufrufreihenfolge
(`draw_art_panel()` reicht drei Bildzeilen in die Fusszeile hinein) und
die Zwischenraeume zwischen den Zeilen (`draw_list_row()` raeumt nur
39 von 45 Bildzeilen auf, im Rest stand nach dem Verschieben der
Nachbar).

**Der Benchmark hat den Pfad dann erledigt.** Nachgemessen in allen
drei Aufloesungen kostet das Verschieben mehr, als es spart:

| Aufloesung | voll | geblittet | Faktor |
|---|---|---|---|
| CRT 320x240 | 0.50 ms | 0.65 ms | 0.8x |
| 720p 1280x720 | 1.25 ms | 1.63 ms | 0.8x |
| HDMI 1920x1080 | 2.04 ms | 2.84 ms | 0.7x |

Beide Wege kopieren am Ende dieselbe Flaeche. Das Verschieben spart das
Setzen der Schrift, zahlt die Kopie aber ZUSAETZLICH zu den vier neu
gezeichneten Zeilen und den beiden wiederhergestellten Raendern. Damit
ist die Bedingung eingetreten, unter der der Pfad von Anfang an stand
("bestaetigt sich die Messung, gehoert der ganze Pfad geloescht") - er
ist mitsamt Schalter, Menuepunkt und flachem Vignetten-Band raus.

## test_cover_panel.py

Der Schlagschatten des Cover-Panels (Build 97). Die Messung aus
Build 96 hatte gezeigt, dass beim Scrollen auf HDMI nicht die
Listenzeilen die Zeit kosten, sondern das Cover-Panel - und dort war
der GROESSTE Einzelposten der Schatten.

Er wurde als vollstaendiger abgerundeter Kasten in Kartengroesse gemalt
und die Karte direkt danach darueber. Auf 1080p sind das 769x945 =
726.705 Bildpunkte, von denen **15.210 (2,1 %) jemals zu sehen sind**.
Gemessen 0,461 ms pro Panel-Aufbau, also 35 % des gesamten Panels, fuer
Bildpunkte, die im selben Atemzug wieder verschwinden.

**Die Anforderung ist hart: bitgenau dasselbe Bild.** Der Schatten ist
ein rein optisches Detail - waere er hinterher auch nur an einer Ecke
anders, waere das eine Verschlechterung fuer einen Gewinn, den niemand
sieht. Der Test rechnet deshalb nichts nach, sondern stellt den ALTEN
Weg gegen den NEUEN: derselbe Puffer, einmal volles Schattenrechteck
plus Karte, einmal verkuerzter Schatten plus Karte. Byte fuer Byte.

Zwei Fallen, beide vom Test gefunden:

1. **Der Bildrand.** `rect_rounded()` beschneidet Breite und Hoehe am
   Bildrand ZUERST und rundet danach - eine abgeschnittene Karte
   bekommt also eine ANDERE Rundung als eine freistehende. Die erste
   Fassung bildete das nicht nach und malte am Rand einen anders
   geformten Schatten.
2. **Zu clever ist langsam.** Die erste Fassung rechnete jede Bildzeile
   einzeln aus. Korrekt, aber gemessen VIERMAL LANGSAMER als das volle
   Rechteck, das sie ersetzen sollte - neunhundert Einzelzuweisungen
   schlagen jede eingesparte Flaeche. Jetzt geht der gerade Mittelteil
   in EINEM rect()-Aufruf weg, einzeln gerechnet wird nur an den Ecken.

Build 98 kam ein zweiter Schritt dazu: Karte und Schatten liegen in den
geraden Mittelzeilen direkt NEBENEINANDER und werden seitdem in EINER
Zuweisung geschrieben statt in zwei Zeilenschleifen ueber dieselben 900
Bildzeilen. Test 2b haelt auch das bitgenau fest - inklusive der Faelle,
in denen es NICHT zusammengefasst werden darf (Beschnitt am Bildrand,
Versatz groesser als der Radius).

Test 4 misst beide Schritte mit: eine Aenderung, die nur theoretisch
spart, hat hier nichts verloren. Abwechselnd im selben Lauf gemessen
ergab das auf HDMI 1,155 -> 0,844 ms (-27 %), auf CRT -3 %.

## test_bildrand.py

Der Bildrand (`OVERSCAN_X` / `OVERSCAN_Y`) stand bisher als feste Zahl
im Quelltext. Seit Build 113 laesst er sich im Menue einstellen -
uebernommen von Degauss, wo das ebenfalls moeglich ist. Auf HDMI
braucht das kaum jemand; auf einer Roehre schon, denn jede schneidet
anders ab.

Der Knackpunkt: die beiden Werte werden an SECHSUNDZWANZIG Stellen als
`W * OVERSCAN_X // 100` gelesen. Sie alle auf ein Objektfeld
umzustellen waeren sechsundzwanzig Gelegenheiten, ein Layout zu
verschieben. Stattdessen ueberschreibt `_overscan_anwenden()` die
Modul-Variablen - dieselbe Wirkung, ohne eine einzige dieser Zeilen
anzufassen.

Test 5 ist deshalb der eigentliche Test: er misst nicht die
Einstellung, sondern das Bild. Bei 2 % gegen 10 % muessen auf CRT UND
HDMI sowohl die Hauptseite (`layout_cats`) als auch die Spieleliste
(`layout_items`) einruecken, und zwar auf genau die eingestellten
Prozent und auf beiden Seiten.

Die uebrigen Pruefungen: ohne gespeicherten Wert gilt weiterhin 7/5
(wer nichts einstellt, bekommt exakt das Bild von vorher); eine von
Hand verstellte oder kaputte Datei faellt auf die Vorgabe zurueck statt
ein unbedienbares Menue zu erzeugen; das Weiterschalten laeuft durch
alle Stufen und dreht um; und der Layout-Zwischenspeicher wird beim
Umschalten geleert - ohne das bliebe die alte Aufteilung stehen und die
Einstellung waere sichtbar wirkungslos.

## test_suchtreffer.py

Deckt zwei Aenderungen aus Build 114 ab, die dieselbe Frage
beantworten - wo bin ich gerade?

**Die Positionsanzeige** ("142/3500" rechts in der Fusszeile). Getestet
wird nicht die Zeichenkette, sondern das Bild, auf CRT und HDMI. Zwei
Punkte, die man leicht uebersieht:

- Das Feld wird nach der GESAMTZAHL bemessen, nicht nach der gerade
  angezeigten Zahl. Sonst bliebe beim Wechsel von "1420/3500" auf
  "999/3500" die letzte Ziffer der laengeren Zahl stehen.
- Test 6 ist der eigentliche Test: die Zahl aendert sich bei genau dem
  Schritt, den der LEICHTE Zeichenpfad bedient. Stuende sie nur im
  vollen Aufbau, zeigte sie beim Durchblaettern dauerhaft etwas
  Veraltetes. Geprueft wird deshalb ueber fuenf Schritte hinweg
  bitgenau gegen den vollen Aufbau.

**Der Trefferwechsel** (hoch/runter blaettert durch die Suchtreffer,
der Balken zaehlt mit). Hier liegt das Risiko in der Leistung: die
Zaehlung muss die GANZE Liste normalisieren, statt beim ersten Treffer
aufzuhoeren. Ueber 12.605 Namen waren das 21,8 ms pro Tastendruck - auf
der MiSTer-CPU unbenutzbar. Die Abkuerzung fuer reines ASCII
(`unicodedata.normalize()` ist dort die Identitaet, uebrig bleibt
`.lower()`) bringt das auf 1,6 ms.

Test 1 weist die Gleichwertigkeit ueber alle 128 ASCII-Zeichen plus
3000 Zufallstexte mit Umlauten und CJK nach - dieselbe Beweisform wie
beim Cover-Index in Build 110, weil auch hier eine Abkuerzung eine
korrekte Funktion ersetzt. Test 2 vergleicht den neuen Sprung ueber
1000 Zufallsfaelle gegen die alte `jump_to_substring()`: die Suche
muss sich nach dem Umbau genauso verhalten wie vorher. Test 8 misst
nach, dass die Abkuerzung ueberhaupt etwas bringt - ohne diese Messung
waere Test 1 nur eine Gleichheitsaussage ueber zwei Funktionen, von
denen eine grundlos existiert.

## test_cover_original.py

Drei Aenderungen aus Build 119, die nur gemeinsam haben, dass sie aus
derselben Rueckmeldungsrunde stammen.

**Cover im Original ablegen.** Der Download wandelt nicht mehr in
`.art` um, sondern legt PNG/JPG unveraendert ab. Der Knackpunkt ist
nicht das Ablegen, sondern das WIEDERFINDEN: der Cover-Index kannte bis
dahin nur `.art` - ohne die Erweiterung laege die Datei auf der Karte
und wuerde nie gefunden. Geprueft wird deshalb beides, und dazu die
Reihenfolge (liegt beides, gewinnt `.art` - schon verkleinert, also
billiger), die Endung nach INHALT statt nach Servername, und dass ein
zweiter Durchlauf nichts doppelt laedt.

**Die Enter-Taste.** Der Schalter "Bestaetigen/Abbrechen vertauschen"
lief ueber die ganze Tastenbelegung. Auf der Tastatur ist Enter die
einzige Taste mit "ok" und es gibt dort gar keine mit "back" - nach dem
Umschalten hatte die Tastatur also ueberhaupt keine Bestaetigungstaste
mehr. Geprueft wird, dass Tastatur und Start unangetastet bleiben, A
und B dagegen wirklich tauschen, und dass zweimaliges Anwenden weiterhin
den Ausgangszustand herstellt - darauf baut das Umschalten im Menue.

**Die USB-Wartezeit.** Geprueft wird nicht nur die Zahl, sondern auch,
dass sie NUR in dem einen Fall greift, in dem der Cache USB-Ordner
erwartet und gerade keine da sind - der allgemeine Fall wartet
weiterhin kurz, sonst wuerde jeder Start ohne Not haengen.

## test_verkleinern.py

Nach Build 115 und 116 war das Verkleinern der ganze Rest: von einem
kalten Cover auf HDMI entfielen **97 von 101 ms** darauf. Gemessen
steckten 73 % davon in der inneren Summenschleife, 19 % in den
Divisionen.

Der Gewinn kommt aus einer einzigen Beobachtung. Bei einer
Verkleinerung schwaecher als 3:1 - und genau das ist der HDMI-Fall,
424x768 in einen 360x420-Kasten sind Faktor 1,8 - entsteht jede
Zielspalte aus hoechstens ZWEI Quellspalten. Ein `sum()` auf einem
Ausschnitt von zwei Werten kostet dann mehr als die zwei Werte selbst:
der Ausschnitt muss angelegt, der Aufruf gemacht werden.

| | vorher | nachher |
|---|---|---|
| HDMI, Faktor 1,8 | 98,8 ms | **45,4 ms** |
| genau halb | 21,2 ms | **10,0 ms** |
| CRT, Faktor 5 | 38,4 ms | 34,9 ms |

Der letzte Fall laeuft weiter ueber den allgemeinen Weg (drei
Quellspalten und mehr) und hat nur den Feinschliff bekommen:
Kanalebenen statt Ausschnitten mit Schrittweite 4, und die Zielzeile
per Ausschnitt-Zuweisung statt Bildpunkt fuer Bildpunkt.

**Was der Test beweisen muss, ist nicht das Tempo, sondern die
Gleichheit.** Eine Abweichung faellt nicht auf - sie sitzt einfach fuer
immer in den vorberechneten Miniaturen auf der Karte, gemischt mit den
alten. Der Test traegt deshalb eine wortgleiche Kopie der alten Fassung
und vergleicht ueber 120 Zufallsgroessen, dieselbe Beweisform wie beim
Cover-Index in Build 110. Test 3 zielt eigens auf den Sprung zwischen
schnellem und allgemeinem Weg - dort entscheidet sich, welcher genommen
wird, und genau an solchen Grenzen laufen zwei Fassungen auseinander.

## test_namensabgleich.py

Zwei Aenderungen aus Build 117, die aus DERSELBEN Ursache kamen: der
Nutzer hat eine andere USB-Festplatte angeschlossen.

**Der Namensabgleich.** Gemeldet als "bei N64 und Sega 32X werden mir
keine Boxarts mehr angezeigt" - das sah nach einem Fehler in einem der
letzten Builds aus, war aber keiner. Die ROMs auf der neuen Platte
tragen die alte GoodTools-Schreibweise, die heruntergeladenen Cover die
No-Intro-Schreibweise:

    007 - The World is Not Enough (U) [!]        (ROM)
    007 - The World Is Not Enough (USA).art      (Cover)

Zeichenweise passt davon nichts zusammen, nicht einmal "is" gegen "Is".
`vergleichsname()` wirft alles in Klammern weg und behaelt nur
Buchstaben und Ziffern in Grossschreibung - beide werden damit zu
`007THEWORLDISNOTENOUGH`.

Dasselbe gilt fuer die fremde Datenbank aus Build 115: sie ist
durchgehend No-Intro benannt. Ohne den Abgleich haette jemand 21.198
Cover auf der Karte, von denen keines gefunden wird.

Getestet wird an den ECHTEN Namenspaaren vom Geraet - und in die
Gegenrichtung: "Super Mario 64" darf nicht auf "Super Mario World"
treffen, "Mortal Kombat" nicht auf "Mortal Kombat II". Dazu, dass der
exakte Name immer gewinnt und dass bei mehreren gleichwertigen
Kandidaten stabil derselbe genommen wird (`os.listdir()` liefert keine
verlaessliche Reihenfolge).

**Das Nachzieh-Netz.** Gemeldet als "bei jedem Frontendstart wird
versucht, die Spieleliste neu aufzubauen, ich muss immer erst unter
Wartung von Hand neu einlesen" - die neue Platte laeuft langsamer an.
Dafuer gab es schon ein Sicherheitsnetz, es sah aber nur nach
NETZLAUFWERKEN, weil es fuer einen NAS-Nutzer gebaut wurde.

`ordner_sind_dazugekommen()` fragt jetzt allgemein, ob es Spieleordner
gibt, die es beim letzten Einlesen noch nicht gab. Geprueft wird
besonders, was NICHT ausloesen darf: ein geaenderter Zeitstempel (der
passiert im Alltag staendig und wuerde das Netz in einen Dauerscanner
verwandeln), ein weggefallener Ordner, und der allererste Start ohne
vorheriges Einlesen. Ausserdem, dass die Zwischenfrage den NAS-Merker
nicht ueberschreibt - er beschreibt das letzte echte Einlesen.

## test_bildlib.py

Deckt Build 115 ab: die Systembibliotheken `libpng16` und
`libturbojpeg`, die auf dem MiSTer liegen - nur eben weder als
Python-Modul noch als Kommandozeilenwerkzeug, weshalb mehrere Suchen
daran vorbeigingen. Ueber `ctypes` sind sie erreichbar.

Der Unterschied ist kein Feinschliff. Unser eigener PNG-Dekoder in
Python braucht fuer ein 400x560-Cover **210 ms**, libpng **2,6 ms** -
Faktor 80 hier, auf dem Geraet 200-500 ms gegen grob 30. Genau diese
Zahl ist der Grund fuer den Vorauslader im zweiten Prozess (Build
104), die Notbremse nach zwei Sekunden (Build 105) und das Auslagern
kalter Cover (Build 107).

Zwei Fragen muss der Test beantworten:

**Liefert die Bibliothek wirklich dasselbe Bild?** Ein Unterschied
faellt nicht auf, er zeigt nur irgendwann ein falsches Cover. Geprueft
wird deshalb bitgenau ueber RGB, RGBA, Graustufen und Palette - und in
die Gegenrichtung an einem echten Adam7-verschachtelten PNG, das
unserer gar nicht kann. Dieselbe Beweisform wie beim Cover-Index in
Build 110. Das verschachtelte Testbild steht als Konstante im Test,
weil Pillow keins schreiben kann und der Test nicht von einem
zufaellig installierten ImageMagick abhaengen soll.

**Kann die Aenderung etwas verschlechtern?** Test 3 schaltet die
Bibliothek kuenstlich ab und prueft, dass trotzdem dasselbe Bild
herauskommt - fehlt sie auf einem Geraet, uebernimmt der bisherige
Dekoder unveraendert.

Dazu die fremde Quelle unter `/media/fat/docs`: der Ordner wird sowohl
ueber den Systemschluessel als auch ueber die Core-Namen aus unserer
Systemliste gefunden (Mega Drive heisst dort `MegaDrive`), eigenes
Artwork behaelt immer Vorrang, eigene Spieledaten auch - die fremde
Tabelle fuellt nur Luecken und steuert das Feld bei, das unsere
libretro-Quelle nie hatte (den Entwickler). Kaputte Zeilen, leere
Felder und eine fehlende Datenbank duerfen nichts umwerfen.

Laeuft auch auf einem Rechner ohne diese Bibliotheken - die
betroffenen Pruefungen melden sich dann ausdruecklich als "nicht
pruefbar", statt stillschweigend zu bestehen.

**Test 12 und 13 kamen mit Build 116 dazu** und decken den Fehler ab,
der Build 115 fast wertlos gemacht haette: `prewarm_thumb()` kannte nur
das eigene `.art`-Format und gab bei einem JPG "fehler" zurueck. Die
21.198 neuen Cover wurden von "Miniaturen vorbereiten" also komplett
uebergangen - jedes einzelne musste der Zeichenpfad rechnen, wieder und
wieder. Test 12 prueft jetzt fuer PNG UND JPG, dass Vorbereitung und
Zeichenpfad **bitgenau dasselbe** Bild ergeben, in beiden
Kastengroessen. Dazu, dass `zielmass()` dieselben Masse liefert wie die
Rechnung vor Build 116 - sonst passten alte Miniaturen nicht mehr zu
neuen.

Test 13 prueft das verkleinerte Dekodieren: kleiner als die Datei, aber
nie unter die Zielgroesse; ohne Kastenangabe weiterhin volle Groesse;
und ein einmal klein gelesenes Bild darf einem groesseren Kasten nicht
untergeschoben werden.

## test_zip.py

ROMs in ZIP-Archiven (Build 121). Bis dahin waren sie schlicht
unsichtbar - der einzige Punkt aus dem Vergleich mit Degauss, bei dem
uns wirklich etwas fehlte.

Der ganze Trick steckt in einer Zeile der offiziellen MiSTer-
Dokumentation: im MGL-Pfad darf ein Archiv wie ein Ordner stehen
(`path="some/other.zip/path/dummy.gg"`). Deshalb aendert sich am
Startweg **keine einzige Zeile** - Test 2 prueft das ausdruecklich mit,
indem er nachsieht, dass in `fe/launch.py` das Wort "zip" gar nicht
vorkommt. Geaendert hat sich nur der Scanner.

Geprueft wird vor allem, was schiefgehen koennte:

- **Es darf nichts entpackt werden.** Gelesen wird nur das Inhalts-
  verzeichnis am Ende der Datei. Test 5 sieht deshalb nach dem Scan im
  ROM-Ordner nach, ob eine Datei dazugekommen ist, und liest zusaetzlich
  den Quelltext von `_zip_baum()` gegen. Wuerden wir entpacken, waere
  ein Scan ueber ein paar hundert Archive nicht mehr zu ertragen.
- **Ein kaputtes oder halb kopiertes Archiv darf den Scan nicht
  umwerfen.** Es faellt still weg, so wie eine unlesbare Datei auch.
- **Ein Archiv ohne passende ROMs erscheint gar nicht**, und ein leerer
  Unterordner IM Archiv genauso wenig - sonst stuenden ueberall leere
  Ordner herum. Sammlungen legen neben den ROMs gern Handbuecher ab.
- **Die bekannten Filter greifen im Archiv wie daneben** - Boot-Dateien
  immer, Beta/Proto/Hack nur bei eingeschaltetem ROM-Filter.

Nebenbei erklaert das auch, warum Neo-Geo-Romsets nicht ploetzlich
auseinanderfallen: dort zaehlt nur `.neo` als ROM-Endung, die Teile im
Romset-Archiv passen auf keine davon, und das Archiv bleibt damit
genau das, was es war.

## test_ansichten.py

Die drei Ansichten der Spieleliste (Build 122): Liste, Raster (Entwurf
B), Galerie (Entwurf D).

Bei einer neuen Ansicht ist das Aussehen nicht das, was schiefgeht -
das sieht man ja. Geprueft werden die drei Dinge, die man NICHT sieht:

**Die Kastengroesse.** Der Schluessel des Miniatur-Zwischenspeichers
enthaelt sie (`_thumb_cache_key()` in `fe/art.py`). Fragt der
Zeichenpfad ein Cover in einer anderen Groesse an, als der Vorauslader
vorberechnet, legt der Vorauslader fleissig Miniaturen an, die nie
jemand findet - und es ruckelt, obwohl "Miniaturen vorbereiten"
durchgelaufen ist. Genau das ist bei der Listenansicht schon einmal
passiert (Build 73). Test 2 zeichnet deshalb mit einem Aufzeichner vor
`ART.get_scaled()` und vergleicht die tatsaechlich angefragten Masse
mit dem, was `cover_pfad_und_kasten()` dem Vorauslader nennt.

**Der schnelle Pfad im Raster.** Innerhalb einer Rasterseite werden nur
ZWEI Kacheln neu gezeichnet - die alte und die neue Markierung. Test 3
vergleicht das Ergebnis bitgenau mit einem vollen Neuaufbau, vorwaerts
und rueckwaerts. Dieser Test hat sofort etwas gefunden: auf CRT lag der
3-Punkte-Ueberstand des Markierungsrahmens MITTEN in der Eintragszahl
der Kopfzeile - beim vollen Aufbau blieb sie darunter stehen, beim
schnellen Pfad radierte das Freiraeumen sie weg. 165 Bildpunkte,
zwei verschiedene Bilder fuer denselben Zustand, und beide falsch.
(Dritter Fall derselben Sorte im Projekt - siehe Build 80.)

**Die leichten Pfade der Liste muessen sich raushalten.** Sie kennen
nur Zeilen; griffen sie im Raster, wuerden sie mitten ins Bild
zeichnen. Test 4 prueft, dass `_draw_navigate_items()` und die
Laufschrift dort ablehnen - und dass sie in der Liste weiterhin
greifen. Der zweite Teil ist der wichtigere: ein Test, der nur
"lehnt ab" prueft, waere auch dann gruen, wenn der leichte Pfad
ueberall kaputt waere.

Dazu die Bedienung: eine reine Ordnerauswahl faellt immer auf die Liste
zurueck (ein Raster aus lauter Platzhaltern waere keine Ansicht), und
die Taste merkt sich die Ansicht je Kategorie, waehrend der Menuepunkt
die Vorgabe wegschreibt.

**Test 6 ist seit Build 127 ein anderer Test.** Dort standen drei
Zeichenketten-Vergleiche auf den Quelltext von `frontend.py` - und die
waren gruen, waehrend die Bedienung falsch war: die Galerie lag wie die
Liste verdrahtet, obwohl ihre Nachbarn WAAGERECHT liegen. Der Nutzer
drueckte nach oben, um ein Cover weiter zu kommen. Ein
Zeichenketten-Vergleich kann das nicht finden; er prueft, dass etwas
dasteht, nicht was es bedeutet.

Jetzt wird `_schritte()` aus dem Quelltext herausgeloest und mit einer
Attrappe AUSGEFUEHRT. Geprueft wird die Zuordnung selbst:

| Ansicht | hoch/runter | links/rechts |
|---|---|---|
| Liste | ein Eintrag | eine Seite |
| Raster | eine ganze REIHE | ein Nachbar |
| Galerie | eine Seite | ein Nachbar |

Dazu die Aussage, die den Fehler beschreibt: Galerie und Liste sind
NICHT gleich verdrahtet. Und dass die Hauptseite mit ihrer eigenen
Spaltenzahl rechnet, nicht mit der der Spieleliste.

**Seit Build 125 (Tests 14-18) auch der Galerie-Unterbau.** Drei
Sachen, die zusammen das "die Boxarts laden trotz Vorbereiten nach"
aus der Nutzer-Aufnahme erklaeren:

- **Die Galerie braucht ZWEI Kastengroessen** - das grosse Cover und
  die Miniaturen der Nachbarleiste. `_art_panel_geometrie()` liefert
  nur eine; die Leiste stand deshalb in keiner Vorbereitungsliste, in
  keinem Build. Test 14 prueft, dass `_ansicht_geometrien()` beide
  kennt UND dass der Zeichenpfad genau diese beiden anfragt.
- **Die Leiste blaettert** (Test 15) statt bei jedem Schritt
  mitzulaufen. Erst dadurch ist ein schneller Pfad moeglich; Test 16
  vergleicht ihn bitgenau, fuer Spieleliste und Hauptseite.
- **Test 17** haelt den Fund dieses Vergleichs fest: die Karte um das
  grosse Cover ragte einen Punkt in die Leiste. Im vollen Aufbau
  unsichtbar, auf dem schnellen Pfad 2475 abweichende Bildpunkte.
- **Test 18** prueft den Nachlade-Thread mit einer Attrappe statt
  echter Dateien - inklusive dessen, was er NICHT tut: eine fehlende
  Miniatur wird gezaehlt und nicht weitergereicht, und eine schon im
  RAM liegende kommt gar nicht erst auf die Liste.

**Seit Build 124 dasselbe fuer die HAUPTSEITE** (Tests 10-13). Die
Kachelrechnung ist dieselbe - moeglich, weil alle Sysart-Abzeichen
320x420 sind, also genau das hochkante 3:4 der Spiel-Cover. Geprueft
werden dort dieselben drei Dinge (Kastengroesse, bitgenauer schneller
Pfad, leichte Pfade halten sich raus), dazu:

- **Die Taste liegt auf F10, nicht auf F9.** F9 gehoert bei MiSTer dem
  Wechsel zwischen Konsole und Grafikmodus - wir spielen sie selbst ein
  (`enter_console_mode()`), und der Tastenbelegungs-Assistent lehnt sie
  ausdruecklich ab. Der Test prueft BEIDES: dass F10 schaltet UND dass
  F9 wieder frei ist.
- **`kategorie_logo_auftraege()` deckt alle drei Ansichten ab.**
  Geprueft ueber das, was die Funktion `thumb_cache_schuetzen()`
  uebergibt, nicht ueber ihre Rueckgabe - die enthaelt nur, was noch
  fehlt, und waere nach einem Zeichenversuch leer.

**Test 19 (Build 127): die Abzeichen muessen VOR dem ersten Blick im
Arbeitsspeicher liegen.** Nutzer mit Bildschirmaufnahme: *„das passiert
bei jedem Neustart vom MiSTer, das nervt - die Icons / Logos muessen
schon da sein und nicht jedes Mal neu aufploppen."*

Build 125 hatte den Nachlade-Thread gebaut, aber nur an die
SPIELELISTE angeschlossen. Die Hauptseite hing weiter allein am
Vorauslader - und der rechnet nur, was auf der Karte FEHLT. Nach einem
Neustart liegt alles auf der Karte und nichts im Speicher: genau diese
Luecke sieht man als Aufploppen.

Geprueft wird deshalb die Gegenliste `kategorie_logo_alle()`: dass sie
fuer jede der drei Ansichten genau EINE Kastengroesse liefert, dass es
dieselbe ist, die `_kat_logo_kasten()` beim Zeichnen benutzt, und - der
Kern - dass sie eine **Obermenge** der Fehlliste ist. Waere sie
dieselbe, haette der Lader nach einem Neustart nichts zu tun, und der
Test waere trotzdem gruen.

## test_farbkanaele.py

Rot und Blau waren vertauscht (Build 126). Nutzer-Rueckmeldung mit
Bildschirmfoto: *„die Farben von den Boxarts passen nicht"* - das
goldene Nintendo-Siegel war blau.

Der Bildspeicher des MiSTer ist **BGRA**. Der `.art`-Dekoder liefert
BGRA, der Downloader erzeugt BGRA. Die drei Dekoder fuer PNG und JPEG
lieferten aber **RGBA**:

| Stelle | stand dort | richtig |
|---|---|---|
| `fe/bildlib.py` | `TJPF_RGBX` | `TJPF_BGRX` |
| `fe/bildlib.py` | `PNG_FORMAT_RGBA` (0x03) | `PNG_FORMAT_BGRA` (0x13) |
| `fe/art.py` | `_decode_png_python` baute RGBA | baut BGRA |

**Warum es so lange niemandem auffiel:** bis Build 119 wurde jedes
heruntergeladene Cover in `.art` umgewandelt, und DIESER Weg war immer
richtig. Die Anzeige lief also nie durch diese Dekoder. Seit Build 119
bleiben PNG/JPG im Original liegen, seit Build 123 kommen sie sogar
bevorzugt so vom Spiegel - damit wurde aus einem schlafenden Fehler ein
sichtbarer.

**WAS DIESER TEST ANDERS MACHT als `test_bildlib.py`:** der vergleicht
libpng GEGEN den Python-Dekoder. Beide waren gleich falsch, der Test
blieb gruen - eine Gleichheitsaussage ueber zwei Funktionen sagt nichts
darueber, ob beide richtig liegen. Hier wird gegen einen Massstab
geprueft, der NICHT aus derselben Familie stammt: `fb.rect()`, also
das, was tatsaechlich auf dem Schirm landet.

Geprueft werden alle Wege (libpng, Python-Dekoder mit jedem PNG-Farbtyp
inklusive Palette und Graustufen, TurboJPEG, und `.art` als
Vergleichsmassstab) sowie, dass `THUMB_ALGO_VERSION` erhoeht wurde -
die Miniaturen auf der Karte tragen den Fehler sonst weiter.

## test_quelle_png.py

Die zweite Cover-Quelle (Build 123): der `png/`-Baum desselben Mirrors,
der bisher nur fertige `.art`-Dateien lieferte. Nutzerwunsch aus
Build 120: *„erst auf dem MiSTer schauen, dann als zweites auf einer
Quelle die ich dir noch nachreiche, und dann erst ueber libretro"*.

Geprueft wird, was an dieser Quelle anders ist als an allen anderen:

- **Klartext-HTTP, kein SSL.** Der Host hat bewusst kein Zertifikat.
  Ein versehentliches `https` waere kein Schoenheitsfehler, sondern ein
  Totalausfall der ganzen Stufe - deshalb prueft Test 5 den Quelltext
  darauf.
- **Zwei Ablageorte.** Die Bilder liegen uneinheitlich: bei den meisten
  Systemen unter `<System>/Named_Boxarts/`, bei einigen (Amiga,
  Amstrad) direkt unter `<System>/`. Beide werden gelistet; kommt ein
  Name in beiden vor, gewinnt die direkte. Der Named_Boxarts-Zweig
  bleibt ausdruecklich drin, auch wenn das Ziel irgendwann flach sein
  sollte (Nutzerentscheidung: *„kostet fast nichts und macht die lange
  Migration schmerzfrei"*).
- **Der Server meldet falsche Content-Types** (`.art` z.B. als
  `message/rfc822`). Die Endung kommt deshalb aus den ersten Bytes. Was
  kein Bild ist - eine HTML-Fehlerseite etwa -, darf NICHT geschrieben
  werden: Test 3 laesst den Server bewusst luegen und prueft, dass die
  Datei nicht auf der Karte landet, sondern der Eintrag an die naechste
  Quelle weitergereicht wird.
- **Die Reihenfolge der vier Stufen** (Geraet -> png -> art ->
  libretro), und dass die png-Stufe im "art"-Modus uebersprungen wird -
  sie liefert ja gerade das Original, das dort niemand will.

## diag_ansichten.py

DIAGNOSE, kein Pass/Fail-Test. Zeichnet die drei Ansichten in beiden
Aufloesungen als PNG - mit dem EINGEBAUTEN Weg, nicht nachgebaut wie
seinerzeit `entwurf_kacheln.py`. Fuer die Frage "sieht das auf der
Roehre noch nach etwas aus?", die sich nicht messen, sondern nur
anschauen laesst.

## diag_kaltes_cover.py

DIAGNOSE, kein Pass/Fail-Test. **Laeuft auch auf dem MiSTer selbst** -
dort ist die Messung, auf die es ankommt.

Entstanden aus einer Vermutung, die sich als falsch herausstellte: nach
Build 115 lag nahe, die Schutzschwellen aus den Builds 105 und 107
seien jetzt zu vorsichtig, weil das Dekodieren um ein Vielfaches
schneller geworden ist. Die Messung zeigte etwas anderes - ein kaltes
Cover besteht aus zwei Teilen, und nur einer war schneller geworden:

| | vorher | nach Build 115 |
|---|---|---|
| dekodieren | 341,8 ms | 3,5 ms |
| auf Kastengroesse verkleinern | 97,7 ms | 97,7 ms |

Damit sind es **97 % der Wartezeit auf HDMI und 91 % auf CRT**, die auf
die Flaechenmittelung entfallen. Ein Lockern der Schwellen haette also
nicht das Warten beendet, sondern das Ruckeln zurueckgebracht.

Das Skript misst genau diese Aufteilung an ECHTEN Covern der jeweiligen
Karte (`art_hd`, `art`, `docs`) und geht dabei durch denselben Weg wie
der Zeichenpfad - einschliesslich des verkleinerten Dekodierens aus
Build 116. Auf einem Rechner ohne diese Ordner erzeugt es sich Cover in
typischer Groesse, damit die Aufteilung trotzdem sichtbar wird.

Die Faustregel steht am Ende der Ausgabe: **steht "verkleinern" ueber
der Haelfte, muss das Verkleinern billiger werden, nicht die Schwelle
groesser.**

## diag_lightpath.py

DIAGNOSE, kein Pass/Fail-Test. Prueft die zentrale Annahme hinter dem
schnellen Zeichenpfad: ein Einzelschritt bzw. ein Puls-Tick muss dasselbe
Bild hinterlassen wie ein VOLLER Neuaufbau desselben Zustands.

Aktueller Stand seit Build 114: **0 von 34 Faellen weichen ab.**

Das war jahrelang anders. Die Fallzahl allein taeuschte dabei: als der
Vignette-Fehler in `draw_list_row()` behoben wurde (siehe CHANGELOG,
Build 64), fiel sie nur von 24 auf 22 - im direkt nachgemessenen
Scroll-Versuch fielen die abweichenden BILDPUNKTE dagegen von 2.785 auf
107 (CRT) bzw. von 105.717 auf 2.190 (HDMI). Deshalb gibt das Skript
beide Zahlen aus.

Der REST (22 Faelle, rund 25.000 Bildpunkte) galt als „bekannt, auf
echter Hardware nicht sichtbar, nicht aufgeklaert" und lag laut
damaliger Notiz „fast alle auf einer einzigen Bildzeile am unteren Rand
der Boxart-Karte". Das war naeher dran, als es klang: der Schlagschatten
der Boxart-Karte reicht drei Bildzeilen weit in das Fussband hinein. Der
volle Aufbau raeumt das hinterher weg (`_fusszeile_zeichnen()` stellt
das ganze Band wieder her), der leichte Pfad fasste die Fusszeile gar
nicht an - dazu kam die stehengebliebene Laufschrift. Seit der leichte
Pfad die Fusszeile mitnimmt (Build 114, noetig fuer die
Positionsanzeige), sind beide Ursachen weg und der Vergleich ist
bitgenau.

**Damit ist das Skript zu einem echten Pass/Fail-Kandidaten geworden** -
bewusst noch nicht umgestellt: eine Null will erst ein paar Builds lang
halten, bevor man den Regressionslauf davon abhaengig macht. Es liefert
weiterhin immer den Rueckgabewert 0 und dient als Messinstrument:

> WEDER die Zahl der Faelle NOCH die Zahl abweichender Bildpunkte darf
> bei Aenderungen am Zeichenpfad steigen - die zweite ist dabei die
> aussagekraeftigere. Seit Build 114 heisst das: beide muessen 0
> bleiben.

Vor und nach einer Aenderung ausfuehren und BEIDE Zeilen
(`Abweichungen` und `Abweichende Punkte`) vergleichen.

## test_vorbereiten_tempo.py

Warum "Miniaturen vorbereiten" beim Nutzer sechs Stunden lief - und
warum es nicht am Tempo lag (Build 128).

*"Miniaturen vorbereiten laeuft im HDMI-Modus jetzt schon 6 Stunden,
das ist viel zu lange, das geht garnicht und schreckt ab."*

Die Zahlen von seinem Geraet:

```
28517 Cover  x  4 Kastengroessen  =  114068 Cache-Dateien
                  Obergrenze:            40000
```

Ab 40000 raeumt die Verdraengung auf 36000 herunter, und das Aelteste
ist das, was derselbe Durchlauf zwei Stunden vorher gerechnet hat. Der
Lauf konnte gar nicht fertig werden.

**DIE MESSUNG, DIE DEN AUSSCHLAG GAB.** Die Flaechenmittelung liest
JEDEN QUELLPUNKT, egal wie klein das Ziel ist. Bei einem 900x1200-PNG:

| Kasten | | Zeit |
|---|---|---|
| 733x909 | Liste | 162 ms |
| 411x548 | Galerie | 183 ms |
| 128x171 | Raster | 68 ms |
| 124x166 | Galerie-Leiste | 68 ms |

Die winzige Kachel kostet 40 % der grossen, nicht 3 %. In Build 123
stand als Begruendung fuer das Vorbereiten aller drei Ansichten das
Gegenteil ("die Rasterkacheln sind klein, das Verkleinern kostet dort
einen Bruchteil"). Das war falsch, und keine Pruefung hat es gesagt -
`test_thumb_verdraengung.py` hielt damals `THUMB_CACHE_MAX_FILES ==
40000` gegen sich selbst, was ueber nichts eine Aussage macht. Dieser
Test prueft deshalb Verhaeltnisse statt Zahlen.

**Test 2 ist der wichtigste.** `prewarm_thumb_mehrfach()` dekodiert das
Original einmal und verkleinert daraus alle drei Kaesten. Die
Beschleunigung waere wertlos, wenn dabei etwas anderes herauskaeme -
also wird nachgerechnet statt behauptet: dieselben Kaesten einmal
einzeln und einmal ueber die Mehrfach-Fassung, und die Cache-Dateien
muessen byteweise uebereinstimmen. Drei Quellgroessen, damit alle drei
Zweige drankommen (verkleinern, passt genau, hochskalieren).

**Test 3 prueft die Marke** - und zwar an der Stelle, an der sie
gefaehrlich waere. Der Passt-genau-Fall legte bis Build 127 eine
vollstaendige Kopie ab (Build 92, aus gutem Grund: ohne Eintrag meldet
`thumb_cache_has()` fuer immer "nicht da"). Gemessen war diese Kopie
548 KB gross und mit 5.9 ms langsamer zu lesen, als das Original neu zu
dekodieren (4.8 ms). Jetzt stehen dort acht Byte.

Geprueft wird nicht nur, dass die Marke klein ist, sondern dass beide
Gruende von Build 92 weiterhin gelten: `thumb_cache_has()` sagt "da",
und die Marke umgeht die Ueberspring-Pruefung - sonst waere das
Aufblitzen beim Scrollen zur Haelfte zurueck. Dazu die Probe aufs
Exempel: der ZEICHENPFAD muss mit Marke dasselbe Bild liefern wie ohne.

**Test 5 misst nicht den Gewinn des zweiten Kerns, sondern die
REIHENFOLGE.** Wird erst selbst gerechnet und dann hinuebergereicht,
ist der zweite Kern genau so lange untaetig, wie das eigene Cover
dauert - der ganze Gewinn waere weg, und nichts wuerde davon berichten.
Zum Schluss laeuft der echte Arbeitsprozess einmal an: das Protokoll
hat zwei Seiten, und ein Tippfehler im Trennzeichen faellt sonst erst
auf dem Geraet auf.


## test_show.py

`--show`: der Bericht statt des Messgeraets (Build 231).

`--bench` ist ein **Messgeraet** - seine Zahlen sind auf
Vergleichbarkeit gebaut und fuer jemanden gedacht, der an diesem
Frontend arbeitet. `--show` ist ein **Bericht** fuer jemanden, der
wissen will, was das Ding kann und ob es schnell ist.

**Die eine Gefahr, um die herum dieser Test gebaut ist:** eine von Hand
gepflegte Funktionsliste. So eine Liste ist nach drei Builds falsch,
und zwar still - sie behauptet dann Dinge ueber ein Frontend, das
anders aussieht. **Test 2** sieht deshalb nach, dass alles aus dem
gelesen wird, was das Frontend ohnehin weiss, und nimmt die Probe aufs
Exempel: die ersten 25 Eintraege des echten Systemmenues muessen im
Bericht stehen.

**Test 3 ist die zweite Gefahr:** zwei Fassungen desselben
Scrollschritts. Genau daran ist Abschnitt J des Bench in Build 218
gescheitert - gemessen wurde der volle Neuaufbau statt des leichten
Pfads, 132,87 ms statt des echten Schritts. Seit Build 231 stehen
`schritt_funktion()` und `fenster_spanne()` einmal in `fe/bench.py`,
und der Test prueft, dass **beide** Seiten sie benutzen und `fe/show.py`
den Schritt nicht noch einmal nachbaut.

**Test 1 laeuft den ganzen Bericht durch** - ohne Framebuffer und ohne
Spiele, also genau in dem Fall, in dem so etwas gern mit einer Ausnahme
endet. Ein Bericht, der abstuerzt, ist schlimmer als keiner.

**Und seit Build 232 mit einer Kategorieliste, die der echten gleicht.**
Das ist die Lehre aus Build 231: dort stand im Bericht
`for name, node in kats`, ein Kategorieeintrag hat aber DREI Felder
(Name, Baum, Systemkey). Auf dem Pruefstand war die Liste LEER - die
Schleife lief nie, der Test meldete gruen, und beim Nutzer stuerzte
`--show` in der zweiten Ueberschrift ab. **Ein Test mit einer leeren
Liste prueft die Schleife nicht.**

**Test 5 prueft die Vorfuehrung auf dem Fernseher** (Build 232, auf
"ich dachte bei show sieht man was auf dem bildschirm, der ist
schwarz"). Gemessen wird mit einem Bildspeicher, der mitschreibt:
mehrere Seiten, jede vorher geleert, keine Zeile ueber den rechten oder
unteren Rand, die Seitenzahl dabei, Zurueck bricht ab - und ein
Zeichenfehler beendet die Vorfuehrung, statt das Frontend mitzunehmen.


## test_demo.py

`--demo`: drei Minuten, die alles einmal zeigen (Build 233).

"Fehlerfrei" heisst bei einer Vorfuehrung vor allem drei Dinge, und um
die ist dieser Test gebaut:

1. **Sie muss sich abbrechen lassen.** Drei Minuten ohne Ausweg waeren
   auf einem Geraet ohne Tastatur ein Grund zum Stromziehen. Geprueft
   wird der Abbruch bei der ersten Abfrage UND mitten im Scrollen.
2. **Sie darf nichts hinterlassen.** Sie stellt Seite, Kategorie,
   Eintrag, Ordnerpfad und beide Ansichten um; danach muss alles stehen
   wie vorher - auch nach einem Abbruch mittendrin.
3. **Sie darf das Frontend nicht mitnehmen.** Kein Bildspeicher, keine
   Kategorien, ein Zeichenfehler, eine klemmende Eingabe: nichts davon
   ist ein Grund fuer einen Absturz. Eine Vorfuehrung ist Zubehoer.

**Test 5 haelt fest, dass es keinen zweiten Zeichenweg gibt.** Gezeigt
wird, was das Frontend ohnehin zeichnet; `fe/demo.py` malt nur die
Titelkarten selbst und bewegt sonst nur den Zeiger.

**Die beiden Notbremsen in `fe/demo.py` sind beim Bauen dieses Tests
entstanden** - und sie sind kein Testzubehoer. Beide Schleifen warten
auf die Uhr; steht die Uhr, liefe die Vorfuehrung ewig. Der Pruefstand
friert `time.monotonic()` ein (siehe `_harness.py`), und dieselbe Lage
entsteht im Betrieb, wenn der Eingabe-Faden klemmt und jeder
`read_action()` sofort mit einem Fehler zurueckkommt: dann schlaeft
auch niemand mehr. Der Taster im Test dreht die Uhr deshalb absichtlich
weiter - sonst pruefte er nur noch die Notbremse statt der
Zeiteinteilung.


## diag_kartenkosten.py  /  diag_karte_aussparen.py

Woraus besteht der Posten "karten"? (Build 234)

Abschnitt J des Bench nennt die **Summe**: in der Listenansicht der
Spieleliste ist `karten` mit 13,75 ms der groesste Posten eines
Scrollschritts. Welche Karte davon wie viel kostet, sagt er nicht - und
ohne das waere jede Aenderung geraten.

`diag_kartenkosten.py` haengt sich an die vier Zeichenfunktionen und
schreibt je Aufruf mit, **wie gross** die Flaeche war, **wo** sie lag
und **wie oft** sie kam. Der Befund: EINE Karte, 769x945 Punkte, in
JEDEM Schritt - und darueber liegt gleich darauf das Cover.

`diag_karte_aussparen.py` ist der Gegenbeweis zur daraus folgenden
Aenderung: dieselbe Karte 35-mal gezeichnet, einmal mit und einmal ohne
Aussparung, ueber fuenf Kartengroessen und sieben
Cover-Seitenverhaeltnisse, Byte fuer Byte verglichen. Das ist genau die
Sorte Aenderung, bei der man sich irrt und es nicht merkt: ein Punkt zu
viel ausgespart, und es bleibt ein Streifen Hintergrund stehen -
sichtbar erst auf dem Fernseher des Nutzers.

**Beide benutzen `time.perf_counter()`, nicht `monotonic()`**: der
Pruefstand friert `monotonic()` ein (siehe `_harness.py`), und eine
stehende Uhr taugt zum Messen nicht. Beim ersten Lauf standen deshalb
ueberall 0,00 ms.


## test_hintergrund.py

Das eigene Hintergrundbild (Build 235).

**Die Performance-Zusage ist der Kern dieses Tests**, und sie ist
ueberpruefbar statt behauptet. `fb.clear()` kopiert schon heute einen
Vollbildpuffer - die "einfarbige" Flaeche traegt die Vignette und ist
deshalb gar nicht einfarbig. Dasselbe gilt fuer `_restore_row_bg()` und
`_bg_fill()` beim Scrollen. Was in dieser Vorlage steht, ist dem
Kopieren egal.

**Test 4 misst genau das**: dieselbe Zahl von `clear()`-Aufrufen einmal
mit Farb- und einmal mit Bildvorlage. Weicht es um mehr als ein Drittel
ab, ist die Zusage gebrochen und der Test rot.

**Test 2 ist die zweite Gefahr**: eine falsch grosse Vorlage.
`fb.clear()` macht `buf[:] = bg` - eine Vorlage mit falscher
Schrittweite oder Groesse verschoebe das ganze Bild, und zwar still.
Geprueft wird, dass jede unpassende Vorlage abgewiesen wird und der
Puffer danach noch seine Laenge hat.

**Test 3** haelt fest, dass das Bild im Cache-Schluessel steckt. Ohne
das zeigten `_restore_row_bg()` und `_bg_fill()` nach einem Wechsel
weiter den alten Hintergrund - genau die Sorte Fehler, vor der der
Kommentar bei `bg_key()` schon einmal gewarnt hat.


## test_feinheiten.py  /  diag_feinheiten.py

Scrollbalken, Akzentbalken, Haarlinie (Build 236).

Die Bedingung des Nutzers war eindeutig: "alles aber nur wenn absolut
keine Performance Verluste merkbar sind". Der Test haelt deshalb nicht
fest, dass die drei Elemente huebsch aussehen - das kann er nicht -,
sondern die drei Eigenschaften, von denen abhaengt, ob die Bedingung
erfuellt BLEIBT:

1. **Scrollbalken und Haarlinie haengen am Fenster, nicht am Zeiger.**
   Sie werden nur beim Seitenaufbau gezeichnet. Rutschten sie je in den
   leichten Pfad, kosteten sie bei JEDEM Scrollschritt.
2. **Es gibt sie nur in der Listenansicht.** Beim ersten Entwurf liefen
   sie auch in Raster und Galerie, wo es gar keine Liste gibt - der
   Messlauf zeigte dort prompt einen Unterschied, der nichts mit ihnen
   zu tun hatte.
3. **Der Schalter kostet nichts.** Er steht als Modulvariable da; eine
   Dateiabfrage je Zeile waere genau die Sorte stiller Kosten, gegen
   die Build 212 angetreten ist.

`diag_feinheiten.py` misst jedes Element einzeln, an und aus - und zwar
**abwechselnd**: misst man erst alles ohne und dann alles mit, traegt
jede Haelfte den Zustand des Rechners in genau diesem Moment. Beim
ersten Entwurf stand dort -32 Prozent fuer ein Element, das in der
gemessenen Ansicht gar nicht gezeichnet wird. Genommen wird der
mittlere Lauf, nicht der beste und nicht der Mittelwert.


## diag_restore_flip.py

Woraus bestehen "restore" und "flip"? (Build 237)

Abschnitt J des Bench nennt die **Summe** und die Zahl der Zeilen -
welche Flaeche das ist, sagt er nicht. Dieselbe Luecke gab es bei
"karten", und `diag_kartenkosten.py` hat sie geschlossen.

Dieses Werkzeug schreibt je Aufruf von `_restore_row_bg()` und
`_bg_fill()` Groesse, Ort, Zahl und Zeit mit - und sagt zusaetzlich,
welcher Anteil der **geflippten** Bytes sich zwischen zwei Schritten
ueberhaupt unterscheidet. Alles darunter ist Flaeche, die umsonst in
den Bildspeicher geht, und der ist laut Abschnitt H das Teuerste, was
es hier gibt.

**Der Fund von Build 237 stand gleich im ersten Lauf**: in der Galerie
der Hauptseite wurde die komplette Textspalte freigeraeumt, 1259x507
Punkte, in JEDEM Schritt - fuer einen Titel und ein paar Infozeilen.

**Achtung bei der Prozentzahl:** der Pruefstand hat keine Cover. Was
sich dort "nicht aendert", aendert sich auf dem Geraet sehr wohl. Die
Zahl taugt fuer die Richtung, nicht als Beweis.


## test_kategorie_warmlauf.py  /  diag_kategorie_betreten.py

Warum haengt das Betreten einer **gemischten** Kategorie? (Build 239)

Die Meldung vom Geraet war ungewoehnlich praezise, weil sie fuenf
Kategorien nannte und keine sechste: *"wenn ich in die kategorie
weiterspielen gehe haengt er am anfang ganz schoen bis das frontend
wahrscheinlich die covers dort geladen hat. RA-Erfolgsjaeger genauso.
bei sammlung und 2026 entdeckt sowie kurzweilige spiele genauso."*

Weiterspielen, RA-Erfolgsjaeger, Sammlung, 2026 entdeckt, Kurzweilige
Spiele - und **kein** Systemordner, obwohl die bei 30278 Spielen die
groesseren sind. Mehr Eintraege konnten es also nicht sein. Was diese
fuenf unterscheidet, ist eine einzige Eigenschaft: ihre Eintraege kommen
aus **verschiedenen Systemen**.

Und daran haengt der Cover-Zugriff. Beide Namensverzeichnisse werden **je
System** gebaut, beim ersten Fehltreffer:

| | |
|---|---|
| `_art_index(basis, syskey)` | ein `os.listdir` je Cover-Wurzel |
| `_docs_index(syskey)` | ein `os.listdir` je Fremdordner x Unterordner |

`diag_kategorie_betreten.py` **zaehlt** das - es behauptet keine
Millisekunden, die stehen auf dem Geraet. Gemessen im Container:

```
 ANSICHT RASTER
   ein System (wie SNES)                    1 os.listdir
   zwoelf Systeme, sofort betreten         10 os.listdir   -> auf dem Geraet 1,7 s
   zwoelf Systeme, nach Ruhemoment          0 os.listdir
```

Die Abhilfe ist `index_warmlaufen()` in `fe/art.py`, gerufen aus dem
Leerlauf-Zweig von `run()`: **ein** System je Ruhemoment, und nur wenn
weder eine Taste noch ein Dialog im Weg ist. Warum nicht einfach ein
Hintergrund-Thread, der alles durchlaeuft: der Aufbau ist nur zum Teil
Warten auf die Karte, der andere Teil ist eine Python-Schleife ueber
jeden Dateinamen, und die haelt durchgehend die GIL. Genau daran ist
Build 107 schon einmal haengengeblieben ("warum ist nach einem Neustart
das Hauptmenue so traege?").

**Zwei Fehler hat dieses Werkzeug beim Bauen gefunden**, beide in der
eigenen Arbeit:

1. Der erste Entwurf der Messung leerte zu wenig und zeigte daraufhin
   das **Gegenteil**: der gemischte Lauf kam auf einen einzigen
   Durchlauf, weil `_thumb_fehlt` noch voll war und deshalb gar nicht
   erst nach einem Cover gesucht wurde.
2. Der erste Entwurf des Warmlaufs hatte ein eigenes
   `_index_warm_fertig`-Set, und die Abfrage stand **vor** der Abfrage
   der Verzeichnisse. Wer "Zwischenspeicher leeren" benutzte, haette nie
   wieder einen Warmlauf bekommen. Aufgefallen, weil im Raster nach dem
   Ruhemoment alles kalt war, obwohl in der Liste davor alles gewarmt
   worden war. Das Set ist weg; gefragt werden die Verzeichnisse selbst,
   und Test 4 haelt genau das fest.

`test_kategorie_warmlauf.py` prueft: dass der Warmlauf die Systeme einer
gemischten Kategorie findet, dass er **eins** je Ruhemoment nimmt, dass
das Betreten danach keinen Durchlauf mehr kostet, dass kein Merker
zwischen ihm und der Wirklichkeit steht, dass er nur im Stillstand
laeuft - und dass er bei leeren, kaputten oder systemlosen Eintraegen
nichts wirft. Ein Warmlauf ist reine Vorarbeit und darf nie etwas
kaputtmachen, was ohne ihn funktioniert haette.

**In der Listenansicht gibt es das Problem nicht** und hat es nie
gegeben: dort haengt genau **ein** Cover am Panel, also genau ein
System. Der Befund gilt fuer Raster und Galerie.


## Der Pruefstand nimmt jetzt die passende C-Bibliothek (Build 239)

Das ist kein Werkzeug, sondern ein **Befund** - und der unangenehmste
dieses Builds.

`tools/_harness.py` setzt jetzt `DRAGEND_LIB` auf die zur Architektur
passende Fassung, **bevor** es `frontend.py` laedt (`fe/art.py` laedt
die Bibliothek beim Import; ein spaeter gesetzter Wert kommt zu spaet).
Ein bereits vorhandenes `DRAGEND_LIB` wird **nie** ueberschrieben -
`test_c_modul.py` und Geschwister setzen es selbst.

**Warum das noetig war:** `frontend/libdragend.so` ist die
**ARM**-Fassung fuer das Geraet und laedt auf einem PC gar nicht
(`wrong ELF class: ELFCLASS32`). Die ganze Suite lief damit **ohne C** -
also auf einem Weg, den das Geraet nie geht. Vier Tests sind daran
gescheitert, ohne dass am Frontend etwas falsch war:

| Test | was er dadurch nicht pruefen konnte |
|---|---|
| `test_masken.py` | die Masken-Schleife in C |
| `test_text_in_c.py` | `texte_zeichnen` ueberhaupt |
| `test_zeilen_in_c.py` | `zeilen_kopieren` ueberhaupt |
| `test_beschreibung.py` | dass der erste Auftritt eines Textes keinen Cache-Eintrag anlegt (Build 227) |

**Und sie haben es gesagt.** In `test_text_in_c.py` stand die Zeile
`FEHL libdragend geladen - ohne sie prueft dieser Test nichts`
wortwoertlich im Protokoll. Nur hat niemand sie als Befund gelesen,
sondern als Rauschen - Build 238 ist mit vier roten Tests
ausgeliefert worden.

**Wer die Python-Fassung pruefen will**, setzt `DRAGEND_LIB` auf einen
Pfad, der nicht existiert:

```sh
DRAGEND_LIB=/kein/pfad python3 tools/test_text_in_c.py
```


## diag_hintergrundbild.py

Warum dauert das Durchklicken der Hintergrundbilder so lange? (Build 240)

Die Meldung vom Geraet stellte gleich die richtige Frage mit:

> "wenn ich mehrere background bilder in denn ordner packe und diese
> dann durchklicke dauert das immer sehr lang bis es angezeigt wird.
> **werden diese noch vorbereitet? und jedesmal neu?** sollten dann
> passen abgelegt werden als miniaturen?"

Dieses Werkzeug zerlegt den Weg, den jeder Klick geht, in seine Teile -
damit die Abhilfe an der richtigen Stelle ansetzt und nicht an der, die
man zuerst vermutet. Der erste Lauf:

```
 QUELLE 1920x1080
    skalieren           0.0 ms  ( 0.0 % des Wegs)
    zuschneiden         5.0 ms  ( 2.3 % des Wegs)
    abdunkeln         213.6 ms  (97.7 % des Wegs)
```

**Ein einziger Posten, 90 bis 98 Prozent.** Und es war nicht die Idee,
sondern die Schreibweise: dort stand dreimal
`bytes(tab[b] for b in aus[k::4])` - ein Generator, also eine
**Python-Schleife ueber jedes Byte**. Bei 1920x1080 sind das 8,3
Millionen. `bytes.translate()` macht genau dasselbe in C: **14,6x
schneller, bitgenau dasselbe Ergebnis** (214 -> 15 ms).

### Und was NICHT gebaut wurde, obwohl es fertig war

Der Nutzer hatte selbst vorgeschlagen, die fertigen Vorlagen abzulegen.
Das war gebaut - eigener Ordner, Schluessel aus Pfad/mtime/Groesse/
Zielmass/Abdunklung, JPEG mit Guete 97, Schreiben nebenher, Verdraengung,
zwoelf Tests gruen. Dann kam die Messung:

```
    erster Klick (nichts liegt da)         33.3 ms
    jeder weitere (Vorlage liegt da)       38.1 ms   -> 0.9x
```

**Der warme Weg war teurer als der kalte.** Zerlegt:

| | |
|---|---|
| Vorlage lesen (2.5 MB) | 0.6 ms |
| JPEG dekodieren (1080p) | **33.9 ms** |
| vierten Kanal herstellen | 2.4 ms |
| dagegen: PNG neu lesen und dekodieren | **19.0 ms** |

Ein 1080p-JPEG zu dekodieren kostet mehr, als das PNG neu zu lesen. Der
Vorteil, den JPEG bei den Miniaturen hat - verkleinert dekodieren, siehe
`_skaliert_dekodierbar()` -, gibt es hier nicht: gebraucht wird die volle
Groesse. Also ist der Zwischenspeicher **wieder herausgeflogen, bevor er
ausgeliefert wurde**. Das ist die Lehre aus Build 234 (eine Aussparung,
die drei Builds lang nie gegriffen hat), angewandt vor dem Ausliefern
statt drei Builds spaeter.

Was statt dessen eingebaut ist: **die Teilzeiten stehen im Log**, eine
Zeile je Bildwechsel. Nach der Aenderung an `_abdunkeln()` ist der
groesste Posten das Dekodieren, und den hat das Modul nicht in der Hand -
er haengt am Format, an der Groesse und an der Karte. Die Zahl vom Geraet
entscheidet, ob noch etwas zu tun ist.

**Achtung beim Testbild:** es ist erzeugt, nicht fotografiert. Ein echtes
Wallpaper packt sich schlechter, das PNG wird groesser und sein
Dekodieren teurer - auf dem Geraet steht in Abschnitt C des Bench
"PNG lesen und dekodieren 258 ms". Die Teile oben uebertragen sich der
Groessenordnung nach, nicht als Zahl.


## test_demo.py - die Stationen heissen jetzt, wohin sie gehen (Build 240)

Zwei Meldungen hintereinander zu derselben Stelle:

> Build 233: "system menue und einstellung werden garnicht gezeigt"
>
> Build 239: "ich sehe am ende immer noch zufalls zock anstatt dass dort
> unter der kategorie ein paar einstellungs sachen gezeigt werden. finde
> ich bloed! dann lieber weniger zeit ind denn ansichten zeigen dafuer
> mehr auf die einstellungen hinweisen durchscrollen was man alles
> machen kann mit dem frontend als vorfuehrung!"

**Build 239 hat eine Heuristik eingebaut, und die war der Fehler:** die
Station stieg in den Unterordner mit dem MEISTEN Inhalt ab. Auf dem
Pruefstand ist das "Anzeige & Sound" mit 27 Eintraegen - deshalb war der
Test gruen. Auf einem echten Geraet zaehlen aber `Scripts` und die
Standalone-Cores mit:

```
   Anzeige & Sound          27
   Optionen                 13
   Wartung                   9
   Scripts                  45   <- gewinnt
```

45 Skripte auf der Karte schlagen 27 Einstellungen. Die Vorfuehrung
zeigte Skriptnamen.

**Jetzt stehen die fuenf Gruppen namentlich da**, ueber ihren
Uebersetzungsschluessel (damit es in beiden Sprachen stimmt, siehe Test
8b). Fehlt eine Gruppe auf diesem Geraet, wird ihre Station
**uebersprungen** - es wird nichts ersetzt. Eine Vorfuehrung, die etwas
anderes zeigt als angekuendigt, ist schlimmer als eine, die eine Station
weglaesst.

**Die Gewichte sind verschoben**, wie gewuenscht: Ansichten von 7,8 auf
4,6, Einstellungen von 1,4 auf 6,2. Jede Einstellungs-Station nennt in
ihrer Titelkarte, was man dort machen kann.

**Und jede Station schreibt ins Log, was sie wirklich zeigt:**

```
--demo Station einst:sys_group_display  Seite 1 liste  zeigt 'System'
       (27 Eintraege, nav=['Anzeige & Sound'])
```

Der Grund dafuer steht in Test 8e: zweimal hintereinander hat die
Vorfuehrung etwas anderes gezeigt als angekuendigt, und beide Male war
von hier aus nicht feststellbar WAS - es hing an Dingen, die nur auf dem
Geraet des Nutzers so sind. Eine Zeile je Station beantwortet das beim
naechsten Bericht, statt dass wieder geraten wird.

### Eine Korrektur zu Build 239

Build 239 hat "dann oeffnet er nur zufalls zock und bleibt dort stehen"
dem Attract-Modus zugeschrieben (startet nach 90 s ohne Eingabe, die
Vorfuehrung laeuft 180 s). **Das war falsch:** `--demo` ruft nach
`lauf()` sofort `_beenden()` und `sys.exit(0)` - der Leerlauf-Zweig von
`run()` kommt nie mehr dran. Die Zeile, die die Eingabe-Uhr nachstellt,
bleibt als Aufraeumzeile stehen und ist jetzt auch so benannt.


## diag_cover_panel.py  /  test_fuellaufrufe.py  /  Abschnitt K

Woraus besteht ein Scrollschritt **mit Cover**? (Build 241)

Die Frage vom Geraet: *"wenn ich in arcade ordner gehe mit cover wechsel
anzeigen und nach unten gedrueckt scrolle, kann man da noch was an
anzeigezeit bzw geschwindigkeit rausholen?"*

### Der Pruefstand war an dieser Stelle BLIND

`diag_kartenkosten.py` gibt es seit Build 234 - und es hat den Rahmen um
das Cover nie gesehen. Der Grund: **der Pruefstand hat keine
Cover-Dateien.** `get_scaled()` liefert None, `art` bleibt None, und
damit entstehen der Rahmen, der Schlagschatten darunter und die
Aussparung in der Karte gar nicht. Vier `rect()`-Aufrufe, die es auf dem
Geraet in jedem Schritt gibt, tauchten in keiner Messung auf.

`diag_cover_panel.py` **schiebt ein Cover unter** - ein erzeugtes Bild in
der angefragten Groesse, mit wechselndem Seitenverhaeltnis, wie echte
Boxarts. Damit laeuft derselbe Weg wie auf dem Geraet.

### Der Befund

```
  Liste liste    5.0 Aufrufe je Schritt  (vor Build 241: 8)
        karte_mit_schatten  769x945    1.00 x
        rect_rounded        853x39     1.00 x
        rect_viele          4 Rechtecke 1.00 x   <- war 4 x rect()
        rect                9x27       1.00 x
        rect                ~690x30    1.00 x
```

**Warum die Zahl der Aufrufe zaehlt und nicht die Flaeche** - aus
Abschnitt I.3 seines eigenen Bench:

| Flaeche | Python | C |
|---|---|---|
| 60x40 | 0,543 ms | **0,489 ms** |
| 697x3 | 0,329 ms | **0,318 ms** |

Beides sind winzige Flaechen. Das ist nicht die Flaeche, das ist der
**Aufruf**: ctypes-Feld bauen, Grenzen pruefen, hinein und heraus. Drei
Aufrufe weniger sind auf dem Geraet rund **1,2 ms je Schritt**.

Es ist genau der Griff aus Build 220 - dort wurden der Kachelrahmen und
der **Platzhalter**-Rahmen zusammengefasst; der Rahmen um das
**tatsaechliche** Cover blieb vierteilig und ist seitdem durchgerutscht.

### Und was NICHT erklaert ist

Nach dem Kostenmodell aus Abschnitt H und I muesste `karten` in der
Listenansicht rund 3 ms kosten:

```
    5 Aufrufe x 0,40 ms Aufruf-Overhead    = 2,0 ms
    174.000 Punkte x 0,0000057 ms          = 1,0 ms
```

Im Bericht stehen **13,81 ms**. Zehn Millisekunden ohne Namen, in jedem
Schritt - und auf dem Entwicklungsrechner nicht nachstellbar, weil
derselbe Schritt hier 1,4 statt 39 ms braucht. Deshalb gibt es jetzt
**Abschnitt K** im Bench: dieselbe Messung, auf dem Geraet, mit
untergeschobenem Cover. Er nennt je Ansicht die Zahl der Aufrufe und die
**ms je Aufruf** - liegt die deutlich ueber dem, was die Flaechen
erklaeren, ist Zusammenfassen die Abhilfe; liegt sie darunter, steckt
die Zeit in der Flaeche und die Aussparung zaehlt.

Auf dem Pruefstand stehen in Abschnitt K **Nullen**, weil
`tools/_harness.py` die Uhr einfriert. Das ist kein Fehler - auf dem
Geraet laeuft sie.

### Zwei Berichtsfehler, beim Messen aufgefallen

1. **`(davon Karte 3.35 in 0 Zugriffen)`** - 3,35 ms fuer null Zugriffe.
   Kein Widerspruch im Frontend, sondern `%d` auf 0,7. Jetzt `%.1f`.
2. **`0.6/Schritt _basen_merkmal > getmtime`** - eine Zahl, die man erst
   mit einem anderen Abschnitt multiplizieren muss, um sie zu lesen.
   0,6 Zugriffe x 0,18 ms (Abschnitt G, `os.stat` warm) sind **0,1 ms je
   Schritt**: ein einziger Durchlauf ueber die Spielewurzeln, ueber 30
   Schritte verteilt - die 8-Sekunden-Selbstsperre aus Build 229 greift
   also. **Hier war nichts zu beheben**, und das war ohne die Zeit
   daneben nicht zu sehen. Jetzt steht sie da, und sortiert wird nach
   Zeit statt nach Zahl.


## Was der erste Bericht mit Abschnitt K ueber den Bench selbst sagte (Build 242)

Der Lauf vom 04.10. hat drei Dinge gezeigt, und zwei davon waren Fehler
im Bench, nicht im Frontend.

### 1. Abschnitt K lief lautlos ins Leere

```
 K  Welche Fuellaufrufe macht ein Scrollschritt? (Build 241)
    kein Bild-Zwischenspeicher - uebersprungen
```

`get_scaled()` sitzt auf der ArtCache-**Instanz**, nicht am Modul - und
das Bench bekommt absichtlich das **Modul** uebergeben (dort liegen
`original_lesen`, `_verkleinern`, `art_path`; die Begruendung steht an
der Aufrufstelle in `frontend.py`). Der ganze Abschnitt sprang ab, und
zwar mit einer Zeile, die wie eine Geraete-Eigenschaft klingt statt wie
ein Programmierfehler. Jetzt werden beide Faelle bedient.

### 2. Der Posten `karten` wurde kleiner, weil ich weggesehen habe

Build 241 hat vier `rect()`-Aufrufe zu einem `rect_viele()`
zusammengefasst. `karten` fiel daraufhin von 13,81 auf 13,02 ms - aber
`rect_viele` stand in **keinem** Haken. Ein Teil der Ersparnis war also
keine, sondern Blindheit. **Ein Posten, der kleiner wird, weil man
wegsieht, ist schlimmer als ein grosser.** `rect_viele` haengt jetzt mit
im `karten`-Haken.

### 3. Abschnitt E hat sein Urteil umgedreht

Zwei Laeufe, dasselbe Geraet, zwei Tage auseinander:

| | verschieben + 2 Zeilen | leichter Pfad | Urteil |
|---|---|---|---|
| 03.10. | 42,7 ms | 50,7 ms | "knapp besser (7,9 ms)" |
| 04.10. | 41,4 ms | 37,9 ms | "es lohnt NICHT" |

Nichts hatte sich geaendert - beide Seiten streuen um rund 15 Prozent,
und die Schwelle war scharf. **Ein Bench, der bei gleicher Lage mal so
und mal so urteilt, ist an dieser Stelle kein Werkzeug, sondern ein
Wuerfel.**

Zwei Aenderungen, und beide standen schon in
`tools/diag_feinheiten.py`, wo derselbe Fehler gemacht und behoben
wurde: **abwechselnd** messen (sonst traegt jede Haelfte den Zustand des
Geraets in genau diesem Moment) und die **Streuung** mit ausgeben. Liegt
der Unterschied nicht ueber ihr, sagt der Abschnitt jetzt:

```
   STREUUNG   : 3 Runden, geblittet +-2.1 ms, Schritt +-4.3 ms
   ERGEBNIS   : ZU KNAPP - der Unterschied (3.5 ms) ist
                nicht groesser als die Streuung (4.3 ms).
                Daraus folgt kein Umbau: was im Rauschen
                liegt, merkt beim Scrollen niemand.
```

Das ist die ehrliche Antwort und zugleich die nuetzlichere.

### Und eine echte Luecke: woraus besteht der kalte Fall?

`Spieleliste liste je Schritt kalt 296,82 ms` ist der groesste
Einzelwert des ganzen Berichts. Was darin steckt, stand nirgends.
Zusammengerechnet aus Abschnitt C (Flaechenmittel 110 ms) und D
(dekodieren 70 ms) kam ich auf 180 - die restlichen **116 ms waren
geraten**, und davon haengt ab, ob die naechste Arbeit am Dekodierer
oder am Verkleinerer ansetzt.

Abschnitt B zerlegt den kalten Durchlauf jetzt selbst, an den **echten**
Dateien dieses Geraets in den **echten** Kastengroessen:

```
   Spieleliste liste    je Schritt kalt      296.82 ms
      davon dekodieren  ... ms (19 x), verkleinern ... ms (19 x),
      Rest ... ms
```

Die Haken werden direkt danach im `finally` geloest - bleiben sie
stehen, messen alle folgenden Abschnitte durch sie hindurch, und das
waere ein Messfehler, der nach einem Befund aussieht.


## diag_eckenkosten.py und die vier Verschoenerungen (Build 243)

NUTZERWUNSCH: "hast du noch design vorschlaege zur optischen
verschoenerung aber ohne performence verlust?" - vier Vorschlaege, alle
vier gebaut, alle vier unter dem **Feinheiten-Schalter** aus Build 236.

| | kostet je Scrollschritt |
|---|---|
| Akzentfarbe je System (Laeufer, Haarlinie) | **nichts** - es ist eine Farbe |
| Strich unter der Kopfzeile | **nichts** - der leichte Pfad fasst die Kopfzeile nie an |
| Abgerundete Cover-Ecken | rund **0,71 ms**, und nur wenn ein Cover da ist |
| Anfangsbuchstabe beim Schnellscrollen | ein Textaufruf, genau dann wenn das Cover **ausgelassen** wird |

### Die Ecken: ein Aufruf, 16 Rechtecke

`diag_eckenkosten.py` zaehlt erst den Stempel selbst und misst dann
abwechselnd mit und ohne:

```
 DER STEMPEL SELBST: 1 Aufruf(e), 16 Rechtecke
 -> auf dem Geraet rund 0.71 ms (1 x 0.39 + 16 x 0.02)

   liste    1.197 ms   1.292 ms   +0.096 ms  (Streuung 0.290, im Rauschen)
   raster   0.593 ms   0.549 ms   -0.044 ms  (Streuung 0.136, im Rauschen)
   galerie  0.883 ms   0.935 ms   +0.052 ms  (Streuung 0.796, im Rauschen)
```

Die Form kommt aus `_rounded_indents()` - derselben Tabelle, die
`rect_rounded()` benutzt. **Es gibt im Frontend genau EINE Beschreibung
davon, was "rund" heisst**; eine zweite waere eine zweite Gelegenheit,
um einen Bildpunkt auseinanderzulaufen. Gestempelt wird der
**Aussenrand** (Rahmen plus Cover), nicht das Bild allein - sonst
blieben die Rahmenecken eckig stehen.

### Der Buchstabe: an der Stelle, an der die Karte ohnehin leer ist

Beim gehaltenen Scrollen laesst das Frontend die Boxart aus
(`ART._defer_uncached`) - die Karte wird jeden Schritt gefuellt und
bleibt leer. Genau dort steht jetzt der Anfangsbuchstabe: **kein
zusaetzliches Freiraeumen, kein zusaetzlicher Flip**, und beim
Loslassen zeichnet der COVER_SETTLE-Nachlader das echte Cover darueber.
Es muss nichts zurueckgenommen werden - der Fall, der in Build 237 die
5184 ungedeckten Punkte verursacht hat.

`cachen=False` ist Absicht: ein Zeichen in dieser Groesse ist ein
Streifen von gut hunderttausend Bildpunkten, 26 Buchstaben waeren rund
**zehn Megabyte** im Textcache - und sie wuerden dort alles
verdraengen, was sonst davon lebt.

### Der Kopfstrich: DREI falsche Anker, alle von diag_lightpath gefunden

Das ist der lehrreichste Teil dieses Builds. Gewuenscht war ein
**System-Logo als Wasserzeichen hinter der Liste**. Das geht nicht
umsonst: hinter der Liste liegt der Hintergrund, und den holt der
Scrollweg aus `fb._rowcache` zurueck. Ein Logo dort muesste **in** der
Vollbildvorlage stehen - eine je Kategorie, 8,3 MB das Stueck. Genau
diesen Posten hat Build 235 herausgenommen ("bis zu vier gehaltene
Vollbildpuffer, bei 1080p rund 33 MB"). Und das Systemlogo gibt es
ohnehin schon dort, wo Platz dafuer ist: auf Seite 0, in der Artbox.

Also ein Strich unter der Kopfzeile - und der hat **drei Anlaeufe**
gebraucht:

| Anker | was passierte |
|---|---|
| `oy + 36*s` | lag IM Band der ersten Listenzeile. Voller Aufbau malte ihn, der leichte Pfad raeumte das Band frei → 3 Faelle, **2617** abweichende Punkte |
| `list_y - 5*s` | lag richtig, **wanderte aber**: `list_y` haengt vom markierten Eintrag ab (enge Zeilen bei vielen Infozeilen) → 2 Faelle, **2737** Punkte |
| `oy + 31*s` | passte auf 1080p, lag bei 320x240 zwei Punkte ueber dem Zeilenband → 1 Fall, **160** Punkte |
| `oy + 8*header_scale + 2*s` | **0 Faelle, 0 Punkte** |

Jeder der drei sah beim Hinsehen richtig aus. Keiner haette sich durch
Lesen finden lassen. Gefunden hat alle drei `diag_lightpath.py`, das
jeden leichten Pfad gegen den vollen Aufbau vergleicht - **das ist der
Grund, warum dieses Werkzeug existiert.**

**Nebenbefund:** der Scrollbalken-Laeufer hat dieselbe Eigenschaft
(seine Laenge haengt an `items_visible`, und das haengt am markierten
Eintrag). Bei `C_DIM` fiel das nicht auf; in der Systemfarbe schon. Die
Pruefung in `test_feinheiten.py` Test 8 haelt das jetzt fuer alle vier
Aufloesungen fest.


## diag_panel_kurzweg.py (Build 244)

Abschnitt K hat geliefert, wofuer er gebaut wurde - den groessten
Einzelposten eines Scrollschritts, mit Namen und Zahl:

```
 Liste liste   ges 39,42 ms
   karte_mit_schatten  769x945    8,295 ms
```

**Was dabei passiert**, wenn man die Taste gedrueckt haelt und "Cover
sofort" an ist (die Einstellung des Nutzers): das Cover wird
uebersprungen, die Karte wird trotzdem **jeden Schritt** komplett
gefuellt. Dabei sieht der Cover-Kasten genauso aus wie im Schritt davor
- derselbe leere Kasten, derselbe Anfangsbuchstabe. Nur der **Text**
darunter wechselt.

### Was der kurze Weg tut

Er zeichnet die Karte **weiter** - Ecken, Schatten, Rand, Textbereich -,
spart aber die Flaeche des Cover-Kastens aus. Dafuer gibt es den
Mechanismus schon: `karte_mit_schatten(aussparen=...)` aus Build
234/238.

```
                         ohne          mit      gespart
   gefuellte Zeilen      1824 z       2592 z      -768 z
   gefuellte Bytes       2.71 MB      0.66 MB     2.04 MB
   geflippte Bytes       3.39 MB      3.39 MB     0.00 MB
   Schritt (hier)        1.065 ms     0.833 ms    0.233 ms
```

Nach dem Kostenmodell aus Abschnitt I.1 (je Zeile 0,000576 ms, je MB
2,1 ms - gewonnen aus 136 langen gegen 952 kurze Zeilen in C):

| | |
|---|---|
| ohne | 1824 Zeilen + 2,71 MB = **6,73 ms** |
| mit | 2592 Zeilen + 0,66 MB = **2,89 ms** |

Die Zeilenzahl **steigt** (die Aussparung zerlegt das Band in schmale
Streifen), die Bytes fallen auf ein Viertel - und auf diesem Geraet
ueberwiegen die Bytes deutlich.

**Der Flip aendert sich nicht, und das ist Absicht:** die Karte wird
weiter gezeichnet, also ist die angefasste Flaeche dieselbe.

### Und was NICHT gebaut wurde, obwohl es fertig und schneller war

Der erste Entwurf liess die Karte **ganz** weg und malte nur den
Textblock. Gemessen sah er besser aus:

```
   gefuellte Bytes       2.71 MB      0.44 MB     2.27 MB
   geflippte Bytes       3.62 MB      1.13 MB     2.49 MB   <-- !
```

Dafuer musste zusaetzlich der Flip umgebaut werden
(`_baender_oder_rechtecke()`: getrennte Baender statt einer Spanne,
Deckungspruefung je Band) und `draw_art_panel()` musste melden, was es
angefasst hat. Beides war gebaut und gruen.

**Dann hat `tools/test_rechteck_flip.py` es ueberfuehrt:** 69 Bytes
Unterschied zwischen Puffer und Schirm, an der unteren rechten
Kartenecke, ein Dreieck von 17 Bildpunkten.

Der Grund: die Umgebung der Eckenrundung wird **nicht** von der Karte
gefuellt - sie liegt ausserhalb der Kurve. Ohne den Kartenaufruf blieb
dort, was der vorige Schritt hinterlassen hatte, und ein voller Aufbau
malt dort etwas anderes. Genau die Sorte Rest, die dieses Projekt
fuenfmal gejagt hat (Build 80, 122, 125, 128, 237).

Die Aussparung ist der kleinere, aber erklaerbare Gewinn. Der Rest -
getrennte Baender, Bereichsmeldung - ist **wieder ausgebaut**: er war
fuer einen Entwurf gebaut, den es nicht mehr gibt, und unbenutzte
Maschinerie im Flip-Pfad ist genau dort, wo man sie nicht haben will.

### Drei eigene Messfehler auf dem Weg

1. **Der Pruefstand zaehlte am falschen Objekt.** `_defer_count` sitzt
   auf der ArtCache-**Instanz**; der erste Entwurf setzte es am Modul.
   `nur_verzoegert` blieb falsch, und die Messung zeigte brav, dass der
   kurze Weg nichts bringt.
2. **`flip_rows` fehlte am Haken.** Bei kleiner Aenderungsflaeche
   waehlt das Frontend den Zeilen-Flip statt der Rechtecke. Der erste
   Entwurf meldete daraufhin "0,00 MB geflippt" - er sah besser aus,
   als er war.
3. **Die Bisektion war irrefuehrend**, weil ich drei Teile gleichzeitig
   zurueckgedreht habe. Erst das Zurueckdrehen EINES Teils hat gezeigt,
   dass der kurze Weg selbst die Ursache war und nicht der Flip-Umbau.

Und einer im Frontend, vor dem Ausliefern gefunden: die Kennung des
Covers stand als `id(pix)` da. CPython gibt die Adresse eines
aufgeraeumten Objekts wieder aus - zwei verschiedene Cover gleicher
Groesse haetten dieselbe Kennung bekommen, und auf dem Schirm waere das
Cover des vorigen Spiels stehengeblieben. Jetzt kommt sie aus
`cover_quelle()` plus Kastengroesse. (Der kurze Weg greift inzwischen
ohnehin nur ohne Cover - aber ein Schluessel, der luegen kann, bleibt
ein Schluessel, der luegen kann.)


## Bench 8 - die drei Messluecken des Berichts vom 04.10. (Build 245)

Der Bericht zu Build 244 hat etwas gezeigt, das wichtiger ist als jede
einzelne Zahl darin: **Build 244 kam in ihm nicht vor.**
`karte_mit_schatten` stand mit 8,840 ms sogar minimal ueber den 8,295 ms
des Vorberichts, obwohl `tools/diag_panel_kurzweg.py` fuer denselben
Schritt 2,71 -> 0,66 MB gefuellte Bytes misst.

Der Grund ist Abschnitt K selbst: er schiebt bei **jedem** Aufruf ein
Cover unter, und der kurze Weg aus Build 244 greift ausdruecklich nur,
wenn **keines** da ist. Gemessen wurde also zweimal derselbe Pfad, und
der Unterschied war Rauschen. Das ist dasselbe Muster wie schon
zweimal vorher: **der Pruefstand ist blind, wo er keine Cover hat.**

Dieses Build macht keinen Zeichenweg schneller. Es macht drei Stellen
messbar, an denen der Bericht eine Luecke hatte - und erst danach darf
an ihnen gearbeitet werden.

### 1. Abschnitt K laeuft jede Ansicht zweimal

```
   Liste liste   mit Cover        get_scaled() liefert ein Bild
   Liste liste   Taste gedrueckt  get_scaled() liefert NICHTS und
                                  zaehlt _defer_count hoch
```

Der zweite Durchgang ist der Alltag beim Durchblaettern einer grossen
Kategorie, und der einzige, in dem der kurze Weg ueberhaupt vorkommt.
Gezaehlt wird `_defer_count` auf der ArtCache-**Instanz** - am Modul
gezaehlt hat in Build 244 schon einmal eine ganze Messung entwertet.

**Die Kontrollzahl haengt an keiner Uhr:** greift der kurze Weg, zaehlt
`karte_mit_schatten` rund 174.000 Punkte (0,66 MB) bei etwa 2.600
Zeilen. Greift er nicht, wird die ganze Karte gefuellt - dann stehen
dort rund 678.000 Punkte (2,71 MB).

### 2. Der groesste Posten wird gegen das Kostenmodell gehalten

```
      davon im groessten Posten (karte_mit_schatten):
        1.0 C-Aufrufe, 2587 Zeilen, 182330 Punkte (0.70 MB)
        Modell daraus (I.1: 0.000576 ms/Zeile, 2.1 ms/MB)    2.95 ms
        gemessen                                             8.84 ms
        ungeklaert                                           5.89 ms
```

8,840 ms fuer eine Karte von 769x945 liessen sich mit dem Kostenmodell
nicht erklaeren - die Aussparung lag damals schon drin. **Die Luecke
ist groesser als der Posten, den Build 244 herausgeholt hat.** Also
steht sie jetzt im Bericht, mit Zeilen, Punkten, Modell und Rest
daneben, bevor irgendwer sie wegoptimiert. Geht der Posten gar nicht
nach C, steht genau das dort - dann erklaert die Flaeche nichts.

Das Modell sind Messwerte **dieses** Geraets (`MS_JE_ZEILE`,
`MS_JE_MB`, aus Abschnitt I.1). Auf einem schnelleren Rechner wird der
Rest negativ, und dann sagt die Zeile genau das.

### 3. Abschnitt I.3b: breit und niedrig

Der zweitgroesste Fuellposten der Listenansicht ist die
Zeilenhervorhebung:

```
   rect_rounded  853x39  ->  2,146 ms, in JEDEM Schritt
```

853x39 sind 39 Zeilen (unter der Zeilenschwelle 96) und 33.267 Punkte
(unter der Punktschwelle 65.536) - sie geht also in Python, und zwar
absichtlich. Nur war diese Entscheidung **nie gemessen**: Abschnitt I.3
kannte 60x40 (2.400 Punkte, Python und C gleich teuer) und 128x128
(16.384 Punkte, C 2,8x besser - aber mit 128 Zeilen ohnehin ueber der
Zeilenschwelle). Zwischen 2.400 und 33.267 Punkten bei wenigen Zeilen
stand keine einzige Zahl.

I.3b misst jetzt die Masse der echten Aufrufer - 853x39, 1300x54,
853x20, 853x10, 400x39, 200x39 - und nennt den Punkt, ab dem C
gewinnt. **Danach** wird `FLAECHEN_C_MIN_PUNKTE` gesetzt, als Messwert
und nicht als Schaetzung.

### 4. Der kalte Fall: der Rest wird weiter aufgeteilt

Im Bericht steht der kalte Schritt der Spieleliste mit 309,54 ms, davon
dekodieren 88,9 und verkleinern 47,0 - und **Rest 173,6 ms**. Der Rest
ist damit der groesste unbenannte Posten des ganzen Berichts, groesser
als die beiden benannten zusammen.

Was darin stecken kann, ist aus Abschnitt C ablesbar: "Miniatur packen
und schreiben" 741 ms, "Miniatur lesen und entpacken" 97 ms.
Geschrieben wird in einem **eigenen Thread je Cover**
(`_thumb_cache_put_async`), und dieses Geraet hat zwei Kerne - die Zeit
taucht also nicht als Aufruf im Zeichenweg auf, sondern als Rechenzeit,
die der Zeichenschleife gleichzeitig fehlt. Genau so sieht ein
unbenannter Rest aus.

Gezaehlt wird deshalb beides getrennt:

```
      davon im Rest: auf der Karte nachsehen   X ms (N x)
      DANEBEN (eigene Threads, nicht im Schritt enthalten):
        Miniaturen packen und schreiben        Y ms (N x) - auf zwei Kernen
```

Das Wegschreiben wird **nicht** abgezogen. Es laeuft parallel; eine
Zahl, die man abziehen darf, ist es nicht. Aus den Threads wird mit
`list.append` gesammelt und nicht mit `+=` addiert - `+=` auf ein
Listenfeld ist nicht unteilbar, und bei 60 Threads geht sonst lautlos
eine Messung verloren.


## test_ziehungssound.py (Build 246)

Die Ziehung in Zufalls-Zock mit Ton. Geprueft wird nicht, dass es
klingt - geprueft wird, woran dieses Feature scheitern kann:

1. **Der Sound laeuft weiter, wenn die Spiele schon dastehen.** Die MP3
   des Nutzers ist 7,9 Sekunden lang, die Phase dauert eine bis fuenf.
2. **Der Sound wird erst gestartet, nachdem abgebrochen wurde.** Er
   laeuft in einem eigenen Faden; bei warmem Zwischenspeicher ist die
   Phase regelmaessig vorbei, bevor mpg123 hochgefahren ist. Dann
   faengt der Ton an, wenn er aufhoeren soll - und niemand haelt ihn
   mehr. Genau dafuer gibt es `audio.SoundGriff`, und genau das prueft
   Test 1 ("nach dem Abbruch wird ein Prozess NICHT angenommen").
3. **Die Phase laedt die Cover nicht** - dann wartet man zweimal.
4. **Die Einstellung 0 kostet trotzdem Zeit** - dann gibt es kein
   Zurueck zum Verhalten von vor Build 246.
5. **Eine von Hand verstellte Datei blockiert den Bildschirm.**

### Und was der Test selbst gefunden hat

Der erste Lauf **lief zehn Minuten, bis er abgebrochen wurde**. Die
Phase laeuft, bis `time.monotonic()` die Dauer erreicht - im
Pruefstand steht diese Uhr aber still (`_harness.NOW`). Das war kein
Testfehler, sondern eine echte Luecke: eine Schleife, aus der keine
Taste herausfuehrt, wenn die Uhr nicht weiterlaeuft. Im Frontend steht
deshalb jetzt eine Obergrenze von 400 Bildern daneben, und der Test
stellt die Uhr ausdruecklich auf echte Zeit (wie `test_bench.py`).


## diag_schreibschlange.py / test_schreibschlange.py (Build 247)

Abschnitt B des Bench vom 04.10. sagt es in einer Zeile:

```
   Spieleliste liste    je Schritt kalt      294.61 ms
      davon dekodieren 94.4, verkleinern 43.3, Rest 156.9 ms
      DANEBEN (eigene Threads, nicht im Schritt enthalten):
        Miniaturen packen und schreiben 590.1 ms (44 x) - auf zwei Kernen
```

**590 ms Hintergrundarbeit je Schritt, bei einem Schritt von 294 ms.**
Ueber 60 Schritte: 35 Sekunden Packen und Schreiben in knapp 18
Sekunden Messzeit - auf einem Geraet mit **zwei** Kernen. Beide waren
also durchgehend mit zlib und SD-Schreiben belegt, waehrend daneben
gezeichnet wurde. Damit ist der unbenannte Rest von 156,9 ms erklaert.

Grund war **ein eigener Thread je Cover**. Die Begruendung im
Quelltext lautete, das passiere "ohnehin nur bei einem echten
Fehltreffer, nicht bei jedem Scrollschritt" - die Zahl widerlegt das:
**44 Schreibvorgaenge in 60 Schritten**.

### Die uebertragbare Zahl ist 1

`diag_schreibschlange.py` haengt sich an `_thumb_cache_put` und zaehlt,
wie viele Schreibvorgaenge **gleichzeitig** laufen. Vorher so viele wie
Cover, jetzt genau einer. Diese Zahl haengt an keiner Uhr und gilt auf
jedem Rechner.

### Woran die Aenderung scheitern kann

`test_schreibschlange.py` prueft genau das:

1. es laufen trotzdem mehrere gleichzeitig - dann ist nichts gewonnen
2. die Schlange waechst unbegrenzt (ein Cover der Boxart-Spalte sind
   1,78 MB)
3. beim Verwerfen fliegt der FALSCHE heraus - der neue statt des
   aeltesten
4. die Buchfuehrung driftet: der Byte-Zaehler passt nicht mehr zur
   Schlange
5. **"Miniaturen vorbereiten" verliert Eintraege.** Das darf nicht
   passieren, und darum geht der Vorbereiter weiter direkt und
   synchron ueber `_thumb_cache_put()` - die Schlange bedient
   ausschliesslich den Zeichenweg.

Die Grenze liegt nach **Bytes** (24 MB) und nicht nach Eintraegen: ein
Cover der Listenspalte sind 1,78 MB, eine Rasterkachel 165 kB - "20
Eintraege" waere einmal 3 MB und einmal 36 MB.


## diag_startspitze.py / test_scan_cache.py (Build 248)

Die Messung vom 18.09. (`claude/FUND_Speicher_je_Eintrag.md`) hatte die
Posten aufgeteilt, aber nur als Scratchpad-Skript - ein Befund, der
nicht wiederholbar ist, ist halb verloren. `diag_startspitze.py` ist
dieselbe Messung als Werkzeug, mit frei waehlbarer Eintragszahl:

```
python3 tools/diag_startspitze.py          # 50.000
python3 tools/diag_startspitze.py 100000
```

Gemessen wird VmRSS durch genau die Abfolge, die `scan_games()` nimmt,
wenn der Cache nicht mehr passt - alter Baum lesen, neuen Baum bauen,
wegschreiben - und daneben dieselbe Abfolge mit Freigabe und mit
stueckweisem Schreiben. Bei 50.000 Eintraegen:

| | Spitze | je Eintrag |
|---|---|---|
| wie bisher | 55,2 MB | 1158 B |
| nur die Freigabe | 35,6 MB | 746 B |
| dazu je System geschrieben | **23,8 MB** | **498 B** |

**'je Eintrag' ist die uebertragbare Zahl** - damit laesst sich jede
Bestandsgroesse hochrechnen. Die DAUERLAST war nie das Problem (50.000
Spiele sind im Betrieb rund 24 MB); die Spitze beim Rescan ist es.

### Und der Grund, warum es diese Testdatei gibt

`scan_games()` baut die komplette Spieleliste - die Funktion, ohne die
das Frontend nichts anzeigt. Beim Umbau auf das neue Cache-Format waren
die Aufrufstellen fertig und **die drei Funktionen fehlten**:
`_cache_kopf_lesen`, `_cache_systeme_lesen`, `_cache_schreiben` wurden
an sieben Stellen gerufen und nirgends definiert. Der erste Aufruf
haette einen `NameError` geworfen.

Ausgeliefert wurde das nie. Aber **kein einziger Test hat
`scan_games()` je aufgerufen** - die ganze Suite ging an der
zentralsten Funktion des Programms vorbei. Test 1 in
`test_scan_cache.py` ist deshalb die billigste denkbare Pruefung:
*laeuft sie ueberhaupt durch?* Einmal ohne Cache-Datei, einmal mit.

Der Rest prueft, woran das Format scheitern kann: Hin-und-zurueck,
`nur=` liest wirklich nur die verlangten Systeme, die alte Dateifassung
wird weiter gelesen, fuenf Sorten beschaedigte Datei (leer, Nullbytes,
Unfug mit gueltigem Zeiger, in der Mitte abgeschnitten, Zeiger hinter
das Dateiende verbogen) werfen eine Ausnahme, die `scan_games()` auch
faengt - und ein abgebrochener Schreibvorgang hinterlaesst weder eine
`.tmp`-Leiche noch eine halbe Cache-Datei.


## diag_ungeprueft.py / _spur.py (Build 249)

**Welche Funktionen betritt kein Test?** Zweimal in zwei Tagen hat
dieselbe Luecke zugeschlagen: `scan_games()` war halb umgebaut und warf
einen NameError (Build 248), und die Ziehung rief `read_action()` ohne
Zeitangabe und blieb stehen (Build 247). Beide haette EINE Liste
gefunden.

```
python3 tools/diag_ungeprueft.py sammeln    # 125 Tests mit Spur, ~18 min
python3 tools/diag_ungeprueft.py 20         # auswerten
```

### Der erste Entwurf hat beide Anlassfaelle durchgelassen

Er suchte die Namen im Text von `tools/` und fand:

```
   scan_games     Programm   8, Tests  16
   read_action    Programm  41, Tests  33
```

Beide Namen stehen reichlich in den Tests. Nur **gerufen** wurde die
echte Funktion nie - einmal nur beschrieben, einmal durch eine
Attrappe ersetzt. Eine Liste, die ihre eigenen Anlassfaelle
durchlaesst, ist keine Liste, sondern eine Beruhigung.

Gemessen wird deshalb, **was wirklich laeuft**: jede Testdatei laeuft
unter `sys.setprofile` (siehe `tools/_spur.py`, auch in Nebenfaeden),
aufgeschrieben wird jede betretene Funktion. Kein Fremdpaket
(`coverage` gibt es hier nicht und soll es nicht geben).

### Das Ergebnis vom 09.10.

**1279 Definitionen in `frontend/`, davon 754 von der Suite betreten -
59 %.** Und oben auf der Liste der ungeprueften stand:

```
   GEWICHT NAME                      DATEI                ZEILE
        35 _refresh_system_category  frontend/frontend.py  2799
```

35 Aufrufstellen, von keinem Test betreten - die Funktion, die nach
**jedem** Umschalter im Systemmenue die Kategorie neu beschriftet. Und
sie hat genau dort schon einmal versagt (v1.73 traf die falsche
Kategorie, weil `syskey=None` nicht eindeutig ist). Dafuer gibt es
jetzt `tools/test_systemkategorie_auffrischen.py`.

### Auch die Gewichtung war erst falsch

Global gezaehlt stand oben `sagen` mit 96 (aus `kernel_probe.py`) und
`close` mit 78 (vier unabhaengige Funktionen dieses Namens). Gezaehlt
wird jetzt **je Datei** - dann steht dort, was diese eine Datei
wirklich oft benutzt.

Die Liste ist eine **Spur, kein Urteil**: manches gehoert mit Recht
nicht in einen Test (Neustart, Abschalten, fremde Dateien mit
Passwort). Was davon mit Absicht ungeprueft bleibt, steht in
`MIT_ABSICHT` im Skript - mit Begruendung, damit man nicht jedes Mal
darueber hinwegliest.


## test_panel_bereiche.py (Build 249)

Das Panel sagt jetzt selbst, was es angefasst hat. Der Befund aus dem
Bench vom 09.10.: ein Scrollschritt in der Listenansicht kopiert
**3,21 MB** auf den Schirm, und **2,69 MB davon sind die Boxart-Spalte
als EIN Rechteck** - 84 %. Eingetragen wurde sie, *bevor* das Panel
gezeichnet war, denn vorher weiss niemand, was es anfassen wird.

Seit Build 244 stimmt das nicht mehr: auf dem kurzen Weg wird die
Flaeche des Cover-Kastens **ausgespart** (697x729, rund 2,0 MB) - dort
steht schon das Richtige. Mitkopiert wurde sie trotzdem.

`draw_art_panel()` meldet deshalb in `self._panel_bereiche`, was es
beschrieben hat, und `_art_panel_aktualisieren()` traegt nur das ein:
**erst zeichnen, dann eintragen.** Gemessen 3,21 -> **1,91 MB** je
Schritt.

Vier Arten, wie das schiefgehen kann, und alle vier stehen im Test:

1. Die gemeldeten Streifen decken **nicht alles** ab, was gezeichnet
   wurde - dann bleibt auf dem Schirm ein Rest stehen, waehrend im
   Puffer das Richtige steht. Die Sorte Fehler, die dieses Projekt
   fuenfmal gejagt hat (Build 80, 122, 125, 128, 237), und Build 244
   hat sie sich mit 69 Bytes an einer Kartenecke eingefangen.
2. Der **Anfangsbuchstabe** wird vergessen. Er liegt mitten im
   ausgesparten Kasten und wird seit Build 247 mitgezeichnet - fehlt
   seine Zelle, bleibt der alte Buchstabe stehen.
3. **Mit Cover** wird auch nur ein Teil gemeldet - dort kommt das Bild
   hinein, und das wechselt jeden Schritt.
4. Die Meldung bleibt von einem Schritt im naechsten stehen und wird
   fuer einen anderen Fall benutzt.

Die Pixelgleichheit selbst pruefen weiter `test_rechteck_flip.py`
(Puffer gegen Schirm) und `diag_flip_deckung.py` (ungedeckte Punkte,
gemessen: 0). Diese Datei prueft die **Meldung**.

## Die Stoppuhr in test_cover_panel.py ist raus (Build 249)

Im Suite-Durchlauf vom 09.10. war **ein** Test rot, und zwar dieser:

```
FEHL Karte+Schatten zusammengefasst ist schneller als getrennt
     (getrennt 0,640 ms, zusammen 0,760 ms, Faktor 0,8)
```

Allein gelaufen war die Datei gruen, mit 20 und mit 60 Vorlaeufern
auch - rot wurde sie **unter paralleler Rechenlast**. Dieselbe Zusage
war schon **zweimal** nachgebessert worden: Build 114 nahm das Minimum
statt des Mittelwerts, Build 196 erhoehte auf 15 Runden. Eine dritte
Nachbesserung derselben Art waere nur ein Aufschub gewesen - Abschnitt
E des Benchs sagt seit Build 242, dass eine scharfe Schwelle auf einer
verrauschten Messung ihr Urteil wechselt.

**Gezaehlt wird jetzt, was die Optimierung wirklich tut.** Build 97 und
98 haben Zeilenschleifen gespart; Zeilen und Bytes am Bildpuffer sind
ganze Zahlen, auf jedem Geraet dieselben, und von fremder Last nicht
beeinflussbar. Gezaehlt wird am Puffer selbst (eine `bytearray`-
Unterklasse zaehlt jede Scheibenzuweisung), also unabhaengig davon,
welchen Weg die Funktion innen nimmt. Dass weniger Zeilen schneller
sind, behauptet der Test nicht mehr - das hat das Geraet gemessen:
`MS_JE_ZEILE = 0,000576` und `MS_JE_MB = 2,1` in `fe/bench.py`,
Abschnitt I.1.

**Und das Zaehlen hat sofort etwas aufgedeckt**, was die Uhr verdeckt
hatte:

| | Zeilen | Bytes |
|---|---|---|
| volles Schattenrechteck | 945 | 2838 kB |
| verkuerzter Schatten | **945** | **60 kB** |
| Karte+Schatten getrennt | 1890 | 2898 kB |
| zusammengefasst | **978** | **2898 kB** |

Beim Schatten ist die Zeilen**zahl** gleich - gespart wird die Zeilen-
**laenge** (der sichtbare Schatten ist ein L: in den Mittelzeilen nur
die 9 Punkte rechts neben der Karte statt 769). Beim Zusammenfassen ist
es genau umgekehrt: die Bytes bleiben gleich, **912 Schleifendurchlaeufe
fallen weg**. Zwei verschiedene Ersparnisse - und die Stoppuhr hatte
beide zu "schneller" verrechnet, weshalb nicht auffiel, dass eine davon
an einer Zahl haengt, die sich nie geaendert hat.


## test_keine_buchstaben.py / test_hauptseite.py / test_filtername.py / test_core_neu.py (Build 250)

Vier Dinge in einem Build, und drei davon sind Features - die
ausfuehrliche Bedienung steht im Handbuch (Abschnitte 8h-3 bis 8h-5),
hier steht, was die Tests pruefen und warum gerade das.

### test_keine_buchstaben.py - der Buchstabe ist raus

Auf Nutzerwunsch: "nimm bitte die Buchstaben in der listen ansicht raus
ich finde das bloed das die angezeigt werden wenn ich nach unten mit
gedrueckter taste mit angezeigt werden!"

Er war Build 243. **Kein Schalter, sondern weg**, und das ist eine
Kostenrechnung: ein abschaltbarer Buchstabe haette ein `fb.text()` je
Scrollschritt, ein zusaetzliches Rechteck im Flip (Build 249 musste
seine Zelle gerade erst eintragen, weil sie mitten in der ausgesparten
Kastenflaeche liegt) und einen Menuepunkt behalten muessen - alles drei
auch fuer jeden, der ihn aus hat.

Gemessen: **1,91 -> 1,79 MB** je Scrollschritt. GEZAEHLT, nicht
gestoppt - dieselbe Lehre wie in Build 249 bei `test_cover_panel.py`.

Zwei Fallen, die der Test im ERSTEN Entwurf selbst hatte:

1. Er zaehlte **jeden** Text in der Boxart-Spalte und meldete zwoelf
   Aufrufe als Fehler - darunter stehen Titel und Infozeilen, und die
   sollen bleiben. Gezaehlt wird jetzt nur, was der Buchstabe war: EIN
   Zeichen in Schriftgroesse >= 10 (er war `cover_h // 24`, auf 1080p
   rund 30; normaler Text ist `s` = 3).
2. `"if _kurz:"` steht in `draw_art_panel()` **zweimal** - erst fuer die
   Kastenluecke, dann fuer den Zeichenzweig. Der erste Entwurf nahm die
   erste und pruefte damit den falschen Block.

Geprueft wird ausserdem, dass der Platzhalter "kein Artwork" NICHT an
die frei gewordene Stelle kommt. Das ist die naheliegende, falsche
Reparatur: Build 89 hat sie schon einmal zurueckgenommen, auf Meldung
des Nutzers ("ploppt immer erst kein Artwork auf und dann wird das
Cover nachgeladen").

### test_hauptseite.py - die Reihenfolge der Kategorien

Sechs Arten, wie das Feature scheitern kann, und alle sechs stehen im
Test:

1. **"System" wird ausgeblendet oder vorgezogen.** Dann sitzt man ohne
   Einstellungen da, und ohne Bildschirmtastatur kommt man an die Datei
   nicht heran. Muss auch bei einer VON HAND verstellten Datei
   unmoeglich sein - `laden()` raeumt es schon auf dem Weg heraus,
   `speichern()` schreibt es nie hinein, und `anwenden()` haengt es
   immer hinten an.
2. **Der Schluessel haengt am Anzeigenamen.** Die besonderen Kategorien
   sind uebersetzt (`Favoriten`/`Favorites`), mehrere tragen einen
   Zaehler (`Sammlungen (37)`). Gespeichert wird deshalb ein Kuerzel
   aus dem Uebersetzungsschluessel, gebildet ueber ALLE Sprachen.
3. **Ein gemerkter Filter und sein Quellsystem bekommen dasselbe
   Kuerzel.** Ein Filter ueber SNES traegt `syskey="SNES"` - genau wie
   das System SNES. Geprueft wird auch der boeseste Fall: der Filter
   heisst genau wie sein System.
4. **Die Sync-Funktionen zerstoeren die Reihenfolge wieder.** Der
   wichtigste Punkt, weil es STILL passiert waere - die Einstellung
   stuende weiter in der Datei. Geprueft am Quelltext (ruft die
   Funktion `_hauptseite_anwenden()`, und zwar VOR dem Wiederfinden von
   `cat_i`?) und am echten Frontend (nach `_sync_favorites_category()`
   steht die vorgezogene Kategorie noch vorne?).
5. **Eine kaputte Datei nimmt den Start mit** - fuenf Sorten kaputt.
6. **Eine neu hinzugekommene Kategorie ist unsichtbar**, weil sie in
   der gespeicherten Reihenfolge nicht steht.

Und eine Falle des Tests selbst: **der Pruefstand hat nur zwei
Kategorien** (Zufalls-Zock und System). Damit kann man eine Reihenfolge
nicht pruefen, und der erste Entwurf versuchte deshalb, "System"
auszublenden. Es werden jetzt Kategorien dazugestellt.

### test_filtername.py - eigener Name fuer eine gemerkte Kategorie

Hier wird **nicht** doppelt gebaut: Build 143 merkt eine
Filterbedingung schon als eigene Kategorie, und das bleibt ein
Tastendruck. Neu ist nur der freie Name - und die Korrektur an einer
eigenen Begruendung, die im Kopf von `fe/filter.py` stand ("der
Buchstabenwaehler fuer einen Namen waere drei Bildschirme"). Der
Waehler ist seit Build 88 da, samt Zeichnen fuer Roehre und HDMI.

Die Eingabe-Attrappe des Tests **wirft, wenn sie leer laeuft**, und das
ist Absicht: ein Dialog, der seine Abbruchtaste nicht kennt, wuerde
sonst ewig drehen - genau der Fehler, der in Build 246 die Ziehung zum
Stillstand gebracht und den Test zehn Minuten laufen lassen hat. Sie
hat sich sofort bezahlt: der erste Entwurf der Hilfsfunktion `_zu()`
rechnete den Weg zum Zielfeld immer von Feld 0 los, obwohl der Waehler
nach einem Buchstabendruck noch auf diesem Buchstaben steht. Der Test
landete in der Notbremse ("18 Tasten verbraucht und kehrt nicht
zurueck") statt in einer Endlosschleife.

### test_core_neu.py - was update_all geaendert hat

**Verglichen wird die Karte mit sich selbst**, nicht update_alls
Protokoll gelesen. Das ist die Entscheidung dieses Punktes, und Test 7
haelt sie fest: `fe/corestand.py` darf `/media/fat/Scripts`,
`UPDATE_ALL_SPUREN`, `.log` und `downloader` nicht benutzen, und
`fe/mister_system.py` muss weiterhin nur den Zeitstempel lesen
(`getmtime`), nie den Inhalt.

Vier Punkte, die der Test erzwingt:

1. **Der erste Lauf meldet nichts.** `stand_lesen()` liefert
   `(None, None)` und nicht `(None, [])` - "nie nachgesehen" ist etwas
   anderes als "damals lag dort nichts". Wer das verwechselt, meldet
   beim ersten Mal mehrere Hundert Cores als neu.
2. **Die Praefix-Falle** aus `fe/cores.py`: nach dem Unterstrich muss
   eine ZIFFER kommen, sonst waere `SNES_Tracker` dasselbe wie `SNES`.
3. **Der Ordner gehoert zum Schluessel.** Derselbe Dateiname in
   `_Console` und `_Arcade` ist nicht dieselbe Datei - ein verschobener
   Core ist "weg UND neu", und das ist die ehrliche Auskunft.
4. **Der Stand wird VOR dem Start geschrieben.** Danach ist es zu spaet:
   dann liegt schon der neue Stand auf der Karte. Geprueft an der
   Reihenfolge im Quelltext.

Drei eigene Fehler, die dieser Test beim Schreiben gemacht hat, und
alle drei derselbe Typ - **Teilstring statt genauer Name**:

* `if "NES" in x` wurde rot an `_Console/SNES`. Dieselbe Praefix-Falle,
  die das Programm an dieser Stelle schon abfaengt.
* `Doppelt_1.rbf` ist nach den Regeln von `kopf_und_fassung()` gar kein
  Datum (es braucht vier Ziffern) - der Testfall prueffte damit nicht,
  was er sollte.
* Die Suche nach `"update_all"` im Quelltext wurde rot am **eigenen
  Docstring**, der erklaert, warum das Protokoll nicht gelesen wird.
  Ein Test, der die Begruendung als Verstoss zaehlt, ist kein Test.

Der vierte Fund ging ans Programm, nicht an den Test: `bericht_lesen()`
lieferte bei einer kaputten Datei ein Dict mit drei leeren Listen statt
`None`. Im Systemmenue haette dann "was ist neu (0)" gestanden - ein
Menuepunkt, der sagt, dass er nichts zu sagen hat.


## Build 251 - drei Tests, und einer gegen mein eigenes Messwerkzeug

### test_ruckler_posten.py - die Zeile hat ihren groessten Posten weggeworfen

Aus dem Log des Nutzers zwei Zeilen zu **demselben** Zeichenschritt:

```
PERF split: bg=0 restore=3 rows=9(17) art=107 flip=16 ms
RUCKLER:   142 ms busy (... restore=0 rows=9 art=0 flip=16 ...)
```

**107 gegen 0, und 3 gegen 0.** `draw_page_items()` hat am Ende
`_perf_art` und `_perf_restore` genullt - nachdem die PERF-Zeile sie
benutzt hatte, aber BEVOR die RUCKLER-Zeile in `run()` sie liest.

**WAS DAS GEKOSTET HAT.** Ich habe aus `art=0` geschlossen, die
Coverarbeit koenne es nicht sein, und bin ueber vier Vermutungen
gelaufen: eine Rueckkopplung beim Ueberspringen, einen falschen
Cache-Schluessel, fehlende JPEG-Miniaturen. Dann meldete die
Bilanzzeile 100 % Treffer und die PERF-Zeile daneben 107 ms. Es war von
Anfang an das Cover.

**UND ES IST EINE WIEDERHOLUNG.** Build 193 hat genau diese Klasse
Fehler schon behoben, damals andersherum - die Posten behielten einen
ALTEN Wert vom letzten Vollaufbau. Der Satz aus seinem Docstring gilt
unveraendert:

> Ein Messwerkzeug, das plausibel aussieht und nicht stimmt, ist
> schlimmer als keines.

Genullt wird jetzt an EINER Stelle (`_perf_zuruecksetzen()`, vor jeder
Aktion), und die Posten **summieren** sich innerhalb einer Aktion statt
sich zu ueberschreiben. Das raeumt auch die zweite Unmoeglichkeit weg:

```
flip=16 (davon vsync=53)
flip=27 (davon vsync=644)
```

"Davon" kann nicht groesser sein als das Ganze. Das Warten kam als Summe
ueber den Schritt (`vsync_ms_und_zuruecksetzen()`), `flip` war der
letzte Aufruf - bei mehr als einem Flip je Schritt (Cover-Nachladen) war
die eine Zahl eine Summe und die andere eine Momentaufnahme.

**Die Falle des Tests selbst:** der Pruefstand friert `time.monotonic()`
auf `NOW = [1000.0]` ein, und das ist fuer die Zeichentests richtig.
Messen kann man damit nicht - jedes `time.monotonic() - _t0` ist exakt
0, und genau diese Nullen pruefen wir hier. Der erste Entwurf war
deshalb komplett rot. Gesetzt wird die echte Uhr nur im Modul des
Frontends, nicht global; dasselbe macht `test_bench.py`.

### test_zaparoo.py - eine Unterlassung als wichtigste Zusage

Zaparoo (vormals TapTo) ist ein **eigenes Projekt**: es liest NFC-Tags
und startet das Spiel, das darauf steht. Wir binden es an - erkennen,
starten, und den einen ZapScript-Befehl nennen.

**Die wichtigste Zusage ist eine Unterlassung:** in
`/media/fat/zaparoo` wird NICHTS geschrieben. Dort liegen Konfiguration
und Zuordnungen eines fremden Programms - dieselbe Haltung wie bei
`/media/fat/docs` und MiSTers Favoritendatei. Geprueft wird das am
Quelltext und nicht am Verhalten: ein Verhaltenstest koennte nur
zeigen, dass dieser EINE Durchlauf nichts geschrieben hat.

Die **Pfade stehen im Test noch einmal ausgeschrieben**, statt gegen die
Konstanten des Moduls geprueft zu werden - ein Test, der eine Konstante
gegen sich selbst prueft, prueft nichts. Sie stammen aus
zaparoo.org/docs; wer sie aendert, soll hier stolpern und noch einmal
nachsehen. Dasselbe fuer die Befehlsform `**launch:<Pfad>`: ist sie
falsch, tippt der Nutzer sie ab und nichts passiert.

Und zwei Faelle, die leicht vergessen werden:

* **Der alte Name TapTo.** Wer von damals kommt, hat das Skript noch so
  liegen.
* **Eine auskommentierte Zeile** in `user-startup.sh` zaehlt NICHT als
  eingetragener Dienst - sonst meldet das Frontend einen Dienst, den
  niemand startet.

Der erste Entwurf dieses Tests wurde rot an seinem **eigenen
Modulkopf**: er suchte `core.log` im Quelltext, und der Docstring
erklaert, warum das Protokoll nicht gelesen wird. Derselbe Fehler wie
in Build 250 bei `test_core_neu.py` - ein Test, der die Begruendung als
Verstoss zaehlt, ist kein Test. Jetzt wird der Docstring vorher
abgeschnitten.

### test_nachscan.py - die Mechanik lag seit Build 248 unbenutzt da

Seit Build 213 meldet der Speicher-Waechter eine Aenderung - einmal,
und dann war die Meldung weg. Wer sie verpasste, musste "Spieleliste neu
einlesen" nehmen, und das ist `force_rescan=True`:

```
build_categories(force_rescan=True) -> scan_games(force=True)
```

`force=True` schaltet in `scan_games()` den INKREMENTELLEN Zweig ab -
den, der die Signatur je System vergleicht und alles Unveraenderte aus
dem Cache liest. Gebaut wurde er in Build 248, und benutzt hat ihn
niemand, weil JEDER Rescan-Weg im Frontend `force=True` setzt.

Bei 30.000 Spielen ist das der Unterschied zwischen Minuten und
Sekunden - fuer eine Aenderung an EINEM Ordner.

Geprueft wird deshalb vor allem, dass der neue Punkt `force` NICHT
setzt, dass der alte es weiterhin tut (beide Wege sollen es geben), und
dass **beide** Aufrufe von `system_items()` den Grund durchreichen -
sonst verschwindet der Punkt beim naechsten Umschalten einer beliebigen
Einstellung wieder.

### Und die drei gamelist-Nachtraege in test_gamelist.py

`gamelist.xml` liest das Frontend seit Build 188 - **nicht doppelt
gebaut**. Beim Nachsehen kamen drei Luecken heraus:

1. **Der Entwickler-Filter war blind.** `gameinfo.tsv` schreibt
   `developer`, `gamelist.xml` und die `.mra`-Dateien schreiben
   `manufacturer`, gefiltert wurde nur nach `developer`. Wer seine
   Metadaten aus einer gamelist bezieht, hatte den Filter dauerhaft
   leer - und in ARCADE ebenfalls. Angezeigt wurde der Hersteller die
   ganze Zeit, es sah also nach "keine Daten" aus und nicht nach einem
   Fehler. Deshalb hat es seit Build 188 nie jemand gemeldet.
2. **Entity-Bomben.** `ElementTree` holt keine externen Dateien nach
   (kein XXE), expandiert aber interne Entities. Der Test baut eine
   solche Datei und prueft, dass nichts gelesen wird - **mit
   Gegenprobe**, denn ohne sie waere der Test auch bei einem kaputten
   Leser gruen.
3. **Die Quelle fehlte in der Doku** - jetzt im Handbuch, Abschnitt
   8h-8.


## test_erfolg_toast.py (Build 252)

Drei Aenderungen an der Erfolgs-Einblendung des OBS-Overlays, **alle
im Overlay und keine an der Datenleitung**: dasselbe Ereignis, dieselben
vier Felder, derselbe Badge-Zwischenspeicher. Die Datei laeuft damit
unveraendert mit jedem bestehenden Frontend.

**Warum dieser Test keinen Browser braucht.** `stream_overlay.html` ist
eine einzige Datei ohne Fremdpakete; geprueft wird ihr Inhalt, und das
JavaScript zusaetzlich mit `node` auf Syntax - falls node da ist, sonst
wird der Punkt uebersprungen und es bleibt bei der Klammerprobe. Ein
echter Browsertest waere ein Fremdpaket und eine zweite Baustelle fuer
etwas, das in drei Funktionen passt. Die Syntaxpruefung ist dabei nicht
Zierde: ein Tippfehler im Skript laesst das Overlay **schwarz**, und in
OBS sieht niemand die Browser-Konsole.

**Der Fehler, der dabei fast passiert waere**, und deshalb hat er einen
eigenen Testabschnitt: beim ZWEITEN Erfolg waere gar keine Animation
gelaufen, weil die CSS-Klasse `show` schon dran ist. Das ist der
klassische Fehler bei CSS-Animationen, und dieses Projekt hat ihn bei
der `flash`-Klasse der Hauptkarte schon einmal geloest. Derselbe Weg:

```js
toast.classList.remove('show');
void toast.offsetWidth;        // erzwingt das Neuberechnen
toast.classList.add('show');
```

Der Test prueft die **Reihenfolge** dieser drei Zeilen, nicht nur ihr
Vorhandensein.

**Zwei Zahlen, die zueinander passen muessen:** die Luecke zwischen
zwei Toasts (420 ms) ist laenger als die Ausblendzeit (280 ms) - sonst
laufen sie ineinander. Beide werden aus der Datei gelesen und
verglichen, statt sie im Test noch einmal hinzuschreiben.

**Der Test hatte selbst einen Rechenfehler:** `.28s` sind 280 ms und
nicht 2800. Der erste Entwurf nahm die Nachkommastellen als ganze Zahl
und multiplizierte mit 100 - und meldete prompt "420 ms Pause gegen
2800 ms Ausblenden" als Fehler. Die Zusage stimmte, die Rechnung nicht.

Weiter abgesichert: die Notbremse der Warteschlange (12 Eintraege,
abgeschnitten werden die **aeltesten**), dass der Admin-Schalter
`show_ra_badges` **vor** dem Einreihen wirkt (sonst sammelt sich eine
Schlange an, die niemand sieht, und beim Einschalten kaeme alles auf
einmal), dass ohne Punktangabe nichts statt "0 Punkte" dasteht, und
dass `prefers-reduced-motion` beruecksichtigt wird.


## test_erfolg_wand.py (Build 253)

Die Erfolgs-Wand: alle Erfolge des laufenden Spiels als Raster,
freigeschaltete in Farbe, die uebrigen ausgegraut.

**Geprueft wird GEGEN DEN ECHTEN SERVER.** Der Test startet einen
`StreamServer` auf einem freien Port, haengt sich als SSE-Klient daran
und liest mit, was wirklich ueber die Leitung geht. Eine Textsuche
haette drei dieser Faelle nicht gefunden:

1. **Ein Overlay, das sich MITTEN im Spiel neu verbindet** (OBS-Szene
   gewechselt, Browserquelle neu geladen) bekaeme eine leere Wand und
   muesste bis zum naechsten Abruf warten - und der ist 25 Sekunden
   entfernt. Der Test oeffnet deshalb eine ZWEITE Verbindung, waehrend
   eine Wand steht, und liest ihr Begruessungspaket.
2. **Nach dem Spiel muss die Wand geleert werden** - `null` ueber die
   Leitung. Sonst bleibt die des letzten Spiels stehen und sieht nach
   einem haengengebliebenen Bild aus.
3. **Geschickt wird nur bei Aenderung.** Ohne das gingen alle 25
   Sekunden hundert Eintraege ueber die Leitung, auch wenn sich nichts
   getan hat.

**Das Drosseln der Icons** ist der eine echte Haken dieser Wand und hat
einen eigenen Abschnitt: beim ersten Mal sind es rund 98 Icons von
retroachievements.org, und in genau diesem Moment laeuft ein Spiel.
Geprueft wird, dass es in einem eigenen Faden passiert, paketweise, mit
Pause - und dass jedes Icon nur EINMAL versucht wird, sonst liefe bei
jedem Abruf dasselbe Vorholen wieder los. Das Vorholen selbst laeuft im
Test mit einer Attrappe statt Netz.

**`_ra_wand_daten()` ist bewusst eine eigene, statische Funktion**,
damit sie ohne Netz und ohne Overlay aufgerufen werden kann - der
Abruf-Faden daneben braucht beides. Der Test schneidet sie aus dem
Quelltext heraus und fuehrt sie einzeln aus. Das ist haesslich, aber
ehrlicher als die Logik im Test nachzubauen: dann prueft man die Kopie
und nicht das Original.

**Zwei Zusagen, die man beim Bauen gern vergisst**, beide im Overlay:

* Das Raster wird nur bei einem **anderen Spiel** neu gebaut. Baute man
  es jedes Mal neu, legte der Browser jedes `<img>` neu an - und die
  frisch freigeschaltete Kachel blitzte auf einem Element auf, das es
  im Bild vorher gar nicht gab. Man saehe nichts aufblitzen, sondern
  nur ein fertiges neues Raster.
* **Beim ersten Anzeigen blitzt nichts.** Wer mitten im Spiel neu
  laedt, hat vielleicht 74 freigeschaltete Erfolge, und die sollen da
  sein statt nacheinander aufzuleuchten.

**Zwei eigene Fehler beim Schreiben dieses Tests**, beide derselbe Typ -
eine Pruefung, die enger formuliert war als die Zusage:

* Er fragte nach **null** Abrufen im Schleifenblock. Gemeint war "kein
  ZWEITER Netzzugriff", und der Block enthaelt natuerlich den einen,
  der ohnehin laeuft.
* Er suchte das Speichern eines Zahlenfelds als `feld:$(` - durch
  `parseInt()` steht dort aber `feld:parseInt($(`.

## test_ra_spielnummer.py (Build 254)

Die RA-Spielnummer, wenn sie **nicht** in der Fortschrittsliste steht.

**Der Fehler, den dieser Test festhaelt:** der Waechter, der die
Erfolge beobachtet, startete nur, wenn die RA-Spielnummer **schon
bekannt** war - und die kam allein aus `API_GetUserCompletionProgress`,
also aus der Liste der Spiele, mit denen der Nutzer **schon einmal zu
tun hatte**. Bei einem voellig neuen Spiel startete der Waechter nicht,
und damit gab es weder Toast noch Erfolgs-Wand. Sobald ein Erfolg fiel,
stand das Spiel in der Liste - daher die Beobachtung des Nutzers, dass
die Wand "erst beim naechsten Spielstart" da war.

**Der Test laeuft komplett gegen einen Stub - KEIN Netzzugriff.**
`_ra_json()` wird ersetzt, der Test zaehlt die Aufrufe mit und
beantwortet sie aus einer eigenen Tabelle. Ein Test, der RA wirklich
anfragt, waere von der Erreichbarkeit der Seite abhaengig und damit
kein Test.

Geprueft wird:

1. **Die Reihenfolge.** `ra_spiel_nummer_finden()` nimmt zuerst die
   Fortschrittsliste - die liegt vor und kostet nichts. Steht das Spiel
   dort, wird **gar nicht** gesucht: der Stub darf in diesem Fall
   keinen einzigen Aufruf sehen.
2. **Der Katalog wird gemerkt.** Die RA-Doku sagt zu `GetGameList`
   ausdruecklich "cache aggressively". Der zweite Aufruf fuer dasselbe
   System fragt nichts mehr an, sondern liest
   `/media/fat/frontend/ra_spielnummern.json`.
3. **Geschrieben wird per `.tmp` + `os.replace()`** - ein Stromausfall
   beim Schreiben darf keine halbe Datei hinterlassen, und bei 3000
   Titeln je Konsole ist die Datei nicht klein.
4. **Es gibt keine zweite Zuordnungstabelle.** Benutzt wird die
   vorhandene `RA_CONSOLE_MAP` samt `_ra_console_matches()` aus
   demselben Modul. Eine zweite Tabelle waere eine zweite Quelle der
   Wahrheit fuer dieselbe Frage - und die eine, die niemand pflegt,
   waere bald falsch.
5. **Gesucht wird IM FADEN, nicht davor.** Der Test schneidet den
   Waechter-Start aus `frontend.py` heraus und prueft, dass dort keine
   Aufloesung steht: sie kostet beim ersten Mal je System ein paar
   Sekunden, und ein Spielstart darf darauf nicht warten.
6. **Direkt nach der Aufloesung wird `stop_event` geprueft.** Wer ein
   Spiel sofort wieder verlaesst, soll keinen Waechter zuruecklassen,
   der einem bereits beendeten Spiel nachlaeuft.
7. **Ohne Netz wird nicht gesucht** (`_has_network()`), sonst stuende
   bei jedem Spielstart ein Zeitlimit im Weg.

**Ein eigener Fehler beim Schreiben:**
`_rq.split("RA_CONSOLES_URL")[1]` **ohne `maxsplit=1`**. Der Name kommt
zweimal vor (Definition und Benutzung), und `[1]` liefert dann nur den
Text **zwischen** beiden Vorkommen - rund 3000 Zeichen, in denen das
Gesuchte nicht stand. Dieselbe Sorte Fehler wie das feste
1400-Zeichen-Fenster in `test_mister_integration.py`: eine Pruefung
haengt an der Textlage statt an der Zusage.

### Nachtrag Build 254 zu test_erfolg_wand.py

Zwei Tests dazu:

* **Test 7, das Durchlaufen.** Bei `ra_wall_rows > 0` ist nur ein
  Ausschnitt zu sehen und die Wand laeuft durch. Geprueft wird, dass
  die Hoehe des Ausschnitts aus der **gemessenen** Hoehe der ersten
  Kachel kommt und nicht aus einer geschaetzten Kachelgroesse - die
  Kachel skaliert mit der Spaltenzahl, eine feste Zahl waere bei 6
  Spalten zu klein und bei 20 zu gross. Dazu: der Zeitschritt ist
  begrenzt (liegt der Tab im Hintergrund, kaeme sonst nach Minuten ein
  einziger riesiger Schritt), und `wandZuKachel()` faehrt bei einem
  frisch freigeschalteten Erfolg zu **genau dieser** Kachel und haelt
  dort an. Ohne das blitzte die Kachel womoeglich ausserhalb des
  Ausschnitts auf - und das Aufblitzen ist der ganze Reiz der Wand.
* **Test 8, der Spieltitel laesst sich abschalten.** Geprueft wird, dass
  die **ganze Zeile** verschwindet, nicht nur der Text: Stern und
  Spielzeit stehen in derselben Zeile, ein geleerter Text liesse eine
  Luecke und einen einsamen Stern stehen. Dazu Vorgabe an, Feld im
  Admin, und der Weg vom Haken bis ins Gespeicherte.

**Ein eigener Fehler beim Schreiben:**
`_JS.split("ra_wall_rows")[1][:200]` sah nach **rechts** vom
Feldnamen - das gesuchte `Math.min(40,` steht aber **links** davon.
Gepruft wird jetzt die ganze Zeile.

### Nachtrag Build 255 zu test_erfolg_wand.py

**Test 9: das Fenster ueberlebt den Spielwechsel.**

Der gemeldete Fehler war einer aus Build 254: die Fensterhoehe wurde
gemessen, **solange die Wand noch auf `display:none` stand**. Ein
Element in einem ausgeblendeten Teilbaum hat kein Kaestchen -
`getBoundingClientRect()` liefert 0 -, also griff der else-Zweig, die
Hoehe blieb leer, und die Wand stand in voller Hoehe da, ohne zu
laufen.

Zu sehen war das beim **Wechsel des Spiels** im laufenden Frontend:
beim Verlassen wird die Wand geleert (also ausgeblendet), beim
naechsten Spiel wurde im ausgeblendeten Zustand gemessen. Wer den
Regler dagegen bei *laufendem* Spiel verstellte, sah ihn wirken - die
Wand war da schon sichtbar. Fuer den Nutzer sah das aus wie "das
Backend speichert meine Einstellung nicht", obwohl gespeichert war.

**EINE TEXTSUCHE HAETTE DAS NICHT GEFUNDEN**, denn jede einzelne Zeile
war richtig - nur ihre Reihenfolge nicht. Geprueft wird deshalb mit
einem **Stub-DOM unter node**: das echte Overlay-Skript wird geladen,
die Ereignisse gehen in derselben Folge hinein wie vom Server (`config`
-> `achievements` -> `null` -> `achievements`), und **eine**
Browser-Regel ist nachgebildet - die, um die es geht: in einem
ausgeblendeten Teilbaum sind `getBoundingClientRect().height`,
`scrollHeight` und `clientHeight` gleich 0. Der Rest (Kachelhoehe 26,
Zwischenraum 3) ist ein Modell und wird im Test auch so genannt.

**Gegengeprueft, und das ist der Teil, der die Probe erst wertvoll
macht:** dieselbe Probe laeuft gegen die **ausgelieferte**
`stream_overlay.html` aus Build 254 und ist dort rot - Fenster leer,
kein Durchlauf, und zwar schon beim ersten Spiel. Ein Test, der auch
auf dem kaputten Stand gruen ist, prueft nichts.

**Zwei eigene Fehler beim Schreiben**, beide schon bekannter Sorte:

* Die Reihenfolge-Pruefungen liefen mit `_JS.index(...)` ueber das
  **ganze** Skript. `.index()` findet einen Namen aber zuerst in seiner
  **Funktionsdefinition** weiter oben, nicht an der Aufrufstelle in
  `renderWall()` - die Pruefung sagte also etwas ueber die Textlage und
  nicht ueber die Zusage. Jetzt wird der Rumpf von `renderWall()`
  einmal herausgeschnitten (`_RW`) und nur darin verglichen. Dasselbe
  Muster wie das feste Fenster in `test_mister_integration.py` und die
  beiden Schnittfehler in Build 254 - der dritte Fall in zwei Builds,
  deshalb steht der Grund jetzt als Kommentar an `_RW`.
* Die Probe lief mit **16 ms je Rahmen**. Der Lauf haelt am Rand
  `WAND_PAUSE` = 2200 ms an, also kam er in 40 Rahmen nie aus der
  Anfangspause heraus, und die Probe meldete "laeuft nicht", obwohl sie
  nur zu kurz hingesehen hatte. Jetzt 100 ms je Rahmen - dieselbe
  Obergrenze, die das Overlay selbst gegen Zeitspruenge setzt.

### Nachtrag Build 255 zu test_erfolg_toast.py

**Test 8: die Einblendung hat eine eigene Ecke.**

Nutzerwunsch. Bis Build 254 stand der Toast **fest** oben rechts, und
zwar bewusst: so konnte er sich nie mit der Auswahl-Karte
ueberschneiden, egal welche Ecke dort gewaehlt war. Diese Zusage faellt
jetzt teilweise - wer beide in dieselbe Ecke legt, darf das. Geprueft
wird deshalb vor allem das, was dabei leicht kaputtgeht:

* **Die Vorgabe bleibt die alte Ecke.** Sonst springt die Einblendung
  bei allen, die nie etwas eingestellt haben - eine Aenderung, die
  niemand bestellt hat.
* **Links kommt sie auch von links herein**, und der Farbbalken wandert
  an die linke Kante. Eine Karte, die nach rechts zeigt und von links
  einfaehrt, sieht man sofort als falsch, auch wenn man nicht sagen
  kann, woran es liegt.
* **Gesetzt wird die Ecke ueber `classList.toggle()` und NICHT ueber
  `className`.** Auf demselben Element sitzt `show`; ein
  `className`-Zuweisen mitten in einer laufenden Einblendung bricht sie
  ab - genau dann, wenn man hinsieht. Der Test verbietet die
  `className`-Form ausdruecklich.
* **Und zwar schon im Config-Paket**, nicht erst beim ersten Erfolg -
  sonst stuende die Ecke erst, wenn es zu spaet ist, sie zu pruefen.
* **Das Ausweichen vor der Wand gilt nur noch bei GLEICHER Paarung**
  und nur, wenn die Wand ueberhaupt angezeigt wird (`.on`). Pauschal
  wie bis 254 naehme es dem Nutzer seine Wahl wieder weg, und eine Wand,
  die aus ist, darf den Toast nicht verschieben. Geprueft wird das ueber
  alle Ausweich-Regeln im Stylesheet auf einmal (jede muss `.ach-` und
  `#ra-wall.on.` enthalten) - eine neue Regel ohne beides faellt damit
  auf, auch wenn niemand den Test anpasst.

### Nachtrag Build 255 zu test_vorauslader_prozess.py

**Eine wacklige Pruefung abgestellt.** `check("als 'gerechnet'
gezaehlt", pw.gerechnet >= 1)` stand direkt hinter dem Warten auf die
Cache-Datei - und das ist ein Wettlauf: der Arbeitsprozess schreibt die
Datei, und **erst danach** erfaehrt der Elternprozess davon und zaehlt
hoch. Unter Last (volle Suite parallel) war die Datei da und der Zaehler
noch 0, also wurde der Test rot, obwohl alles richtig lief - allein
gestartet war er gruen.

Das ist die schlechteste Sorte Befund, weil sie nach einem echten
Fehler aussieht und keiner ist: man sucht im Vorauslader, und der ist in
Ordnung. Gewartet wird jetzt auf den Zaehler
(`warten_bis(lambda: pw.gerechnet >= 1)`) statt sofort zu fragen -
dieselbe Regel wie seit Build 249: an einer gezaehlten Zahl haengen,
nicht an einem Zeitpunkt.

## test_listen_kleinzeug.py (Build 256)

Die vier Kleinigkeiten an der Liste - Scrollgeschwindigkeit als Zahl,
Ordner vor oder hinter den Spielen, Favoriten zuerst, Spielzahl am
Ordner - dazu das Ausblenden einzelner Eintraege.

Die Ideen stammen aus einem Blick auf Degauss, **der Code nicht**:
Degauss steht unter PolyForm Noncommercial 1.0.0, und das ist keine
freie Lizenz.

**Die wichtigste Pruefung ist die ueber das Scroll-Tempo**, und sie
haelt die Lehre aus Build 93 fest. Der eingestellte Wert ist ein
FAKTOR auf den gemessenen Boden, keine feste Schrittzahl: langsamer
geht immer, schneller nur bis zu dem, was das Geraet tatsaechlich
zeichnet. Fordert man mehr Wiederholungen an, als das Bild hergibt,
wird die Liste nicht schneller - der Ueberschuss staut sich und sie
laeuft nach dem Loslassen weiter. Der Test rechnet jede Stufe gegen
eine angenommene Zeichendauer von 100 ms durch und verlangt, dass
keine davon darunter faellt. Ein Regler, der auf Stufe 2x die
Bedienung schlechter macht als auf 1x, waere ein Regler, den man
besser nicht gebaut haette.

**Der schnelle Weg muss der unveraenderte bleiben.**
`_liste_anpassen()` liegt im Zeichenweg. Wer nichts einstellt - und
das sind alle, bis sie etwas einstellen - muss DASSELBE Listenobjekt
zurueckbekommen, nicht eine Kopie. Der Test prueft auf Identitaet
(`is`), nicht auf Gleichheit.

**Der Merker haengt an einem Zaehler** (`_anzeige_stand`), den jeder
Favoriten- und jeder Ausblend-Wechsel hochdreht. Ohne ihn bliebe die
Liste stehen, wie sie war - und zwar still. Geprueft wird beides:
dass zweimal Fragen nur einmal rechnet, UND dass eine Aenderung
durchkommt.

**Die Ordnerzahl wird gemerkt, nicht gezaehlt.** Sie wird beim
Zeichnen JEDER sichtbaren Ordnerzeile gebraucht; ohne Merker am Knoten
waere das bei einem Ordner mit 30.000 Eintraegen ein vollstaendiger
Baumdurchlauf pro Bild.

**Beim Ausblenden wird nichts geloescht.** Der Test sucht in
`fe/versteckt.py` ausdruecklich nach `os.remove`, `unlink` und
`rmtree` - und besteht darauf, dass keines davon vorkommt.

**Ein eigener Fehler beim Schreiben:** die Pruefung "das Tempo laeuft
durch alle Stufen" endete im ersten Entwurf auf `or True` und war
damit keine Pruefung, sondern eine Zeile, die immer gruen ist.
Gefunden beim Durchlesen des eigenen Tests, nicht beim Ausfuehren.

## test_kontextmenue.py (Build 256)

X am Pad, F1 auf der Tastatur: eine Liste mit dem, was an dieser
Stelle gerade geht.

**Die erste Pruefung ist die, die wehtun wuerde:** X bleibt
`back_fe`. Das ist die Aktion, mit der man WAEHREND eines Cores ins
Frontend zurueckkommt - wer sie fuer das Menue umbenennt, nimmt dem
Nutzer den Rueckweg aus dem Spiel. Die Aktion bleibt also, was sie
ist, und wird nur dort behandelt, wo sie bisher ins Leere lief.
Ebenso geprueft: der Ausstieg per F1 im Spiel laeuft ueber ROHE
HID-Auswertung (`_hid_report_has_f1_key()`) und nicht ueber die
KEYMAP - deshalb kann der neue Eintrag dort nichts kaputtmachen.

**Das Menue macht die Arbeit nicht selbst.** Es liefert den NAMEN
einer vorhandenen Aktion zurueck, und die Hauptschleife fuehrt sie
aus, als waere die Taste gedrueckt worden. Der Test geht jeden
zurueckgegebenen Namen durch und verlangt, dass die Hauptschleife ihn
behandelt. Genau das hat den ersten Entwurf ueberfuehrt: "Diese
Kategorie ausblenden" lieferte `"hauptseite"` - einen Namen, den
niemand behandelt. Im Menue waere nichts passiert, und es haette
niemand gemerkt.

**Der Inhalt richtet sich nach dem Markierten.** Bei einem Ordner
steht kein "Als Favorit merken", auf der Hauptseite kein Filter, und
ohne Favoriten kein "Zufaelliger Favorit". Geprueft wird das gegen
eine Attrappe, die `_wizard_choice()` ersetzt und nur mitschreibt,
welche Zeilen angeboten wurden.

**Ausblenden legt keine zweite Wahrheit an.** Fuer Kategorien gibt es
seit Build 250 die Hauptseite; das Kontextmenue schreibt dorthin
statt in eine eigene Datei.

**Zwei eigene Fehler beim Schreiben**, beide altbekannt:

* Die Pruefung "wird in der Hauptschleife behandelt" suchte nur nach
  `act == "..."`. Die Suche wird aber ueber
  `act in ("search", "search_pad")` behandelt - die Pruefung hing an
  einer Schreibweise statt an der Zusage.
* Die Pruefung "der Zweig startet selbst kein Spiel" fand
  `write_mgl()` - im KOMMENTAR desselben Zweigs, der erklaert, warum
  dort nichts gestartet wird. Jetzt werden die Kommentarzeilen vorher
  entfernt. Derselbe Fall wie in `test_zaparoo.py` und, im selben
  Build, in `test_cores.py` (siehe `nur_code()` in `test_beenden.py`).

## test_tastenlegende.py (Build 257)

Die Zeile unten rechts: `A:Oeffnen  B:Zurueck  X:Menue  Y:Musik`.

**Geprueft wird AM ECHTEN BILD, nicht an einer Farbe.** Der Test
zeichnet die Hauptseite zweimal - einmal mit, einmal ohne Legende -
und vergleicht die beiden Puffer. Unterscheiden sie sich, war sie da.
Das kommt ohne jede Annahme ueber Theme-Farben aus (die haengen am
gewaehlten Farbschema) und ist dieselbe Technik, mit der in diesem
Projekt schon die schnellen Zeichenwege geprueft werden.

**Die beiden Faelle pruefen sich gegenseitig.** Auf 1920x1080 MUESSEN
sich die Bilder unterscheiden, auf 320x240 duerfen sie es NICHT. Waere
die Umleitung der Flagdatei in den Spielbereich wirkungslos, waere
nicht nur der CRT-Fall gruen, sondern auch der HDMI-Fall rot - ein
stiller Fehlschlag ist damit ausgeschlossen.

**Drei Zusagen, die leicht verlorengehen:**

* **Auf CRT erscheint sie nicht.** Dort ist die Zeile 320 Punkte
  breit, davon gehen Uhr und Netzwerksymbol ab. Geprueft wird dabei
  nicht die Betriebsart, sondern der freie Platz - eine feste
  HDMI-Abfrage waere bei halber Menue-Aufloesung schon wieder falsch.
* **Sie weicht jeder Meldung.** Die Statusmeldung laeuft mittig ueber
  dieselbe Zeile. Der Test zeichnet einmal mit einer langen Meldung
  und verlangt, dass die Legende dann fehlt - und danach wieder da
  ist.
* **Der Teil-Neuaufbau raeumt sie mit frei.** Die Hauptseite raeumt
  auf dem schnellen Weg nur eine schmale Spur um Uhr und Symbol frei.
  Steht die Legende daneben und nicht mit drin, bleibt ihr alter Text
  stehen, sobald sie abgeschaltet wird. Geprueft wird, dass die Spur
  ihre Breite mitrechnet - und zwar mit DERSELBEN Schriftstufe wie das
  Zeichnen; eine andere Stufe hiesse eine andere Breite und damit eine
  Spur, die daneben liegt.

**Und einer, der nicht geprueft, sondern festgehalten wird:** warum
die Legende in der SPIELELISTE fehlt. Dort traegt dieselbe Zeile schon
die Songtitel-Laufschrift und die Statusmeldungen, und die beiden sind
sich bereits einmal in die Quere gekommen. Der Test besteht darauf,
dass diese Begruendung im Quelltext steht - eine Entscheidung, die
niemand mehr begruenden kann, wird irgendwann versehentlich
rueckgaengig gemacht.

**Nicht nur geprueft, sondern angesehen:** die Zeile wurde zusaetzlich
mit `tools/screenshots_bauen.py` gerendert und das Bild betrachtet.
Ein Test sagt "da ist etwas anders"; ob es auch gut aussieht, sagt nur
ein Blick.

## test_romwacht.py (Build 258)

Der ROM-Waechter: faellt es auf, wenn im laufenden Betrieb per WinSCP
oder MiSTer Companion ein ROM dazukommt oder verschwindet?

**Die wichtigste Pruefung ist eine GEZAEHLTE Obergrenze** - und sie
steht gegen einen Fehler, den dieses Projekt schon gemacht hat. v1.32
hat denselben Fingerabdruck **rekursiv** gebaut und musste
zurueckgerollt werden, weil bei einer grossen Sammlung ueber USB jeder
*Start* minutenlang dauerte, bevor ueberhaupt ein Bild kam (die
Begruendung steht woertlich im Docstring von `_games_signature()`).
Wuerde jemand das wieder einbauen, waere der Waechter das erste, was
es merkt - er fragt alle 20 Sekunden.

Der Test zaehlt deshalb die `os.path.getmtime()`-Aufrufe eines Blicks
und verlangt hoechstens zwei je System (gemessen: 34 Aufrufe bei 34
Systemen, also genau einer). **Gezaehlt, nicht gestoppt:** wie lange
das dauert, haengt an der Karte und gehoert auf das Geraet gemessen -
die ZAHL ist auf jedem Geraet dieselbe. Dieselbe Regel wie seit Build
249.

**Drei Zusagen aus dem Verhalten:**

* **Jede Aenderung wird genau EINMAL gemeldet.** Der Ruhemoment laeuft
  staendig durch; ohne Sperre stuende die Meldung bei jedem Durchgang
  wieder da.
* **Der gemerkte Stand bleibt ALT, bis nachgelesen wurde.** Uebernimmt
  der Waechter ihn schon beim Melden, ist die Meldung nach einmal
  Wegklicken endgueltig weg - und wer sie verpasst hat, sitzt wieder
  vor einer Liste, die nicht stimmt. Genau das hat Build 251 beim
  Speicher-Waechter behoben.
* **Ein Ordnerwechsel ist keine Aenderung.** Der beobachtete Ordner
  wechselt staendig; beim ersten Blick auf einen neuen Ordner darf er
  nicht melden.

**Drei Zusagen aus der Anbindung**, geprueft am Quelltext:

* Gefragt wird **im selben Ruhemoment** wie beim Speicher-Waechter -
  ein Fingerabdruck hat im Zeichenweg nichts verloren.
* Es wird **nicht von selbst nachgelesen**: im Zweig kommt weder
  `build_categories` noch `scan_games` vor.
* Es gibt **keinen zweiten Weg zum Nachlesen**. Gesetzt wird derselbe
  Grund wie beim Speicher-Waechter, und der Menuepunkt aus Build 251
  erledigt den Rest - geprueft wird, dass es weiterhin genau EINEN
  `nachscan`-Zweig gibt.

**Und eine Kleinigkeit, die sonst peinlich waere:** der Nachlese-Punkt
nennt bei einem ROM-Grund kein Medium. `medium_art()` macht aus
"SNES" sonst ein "unbekanntes Medium: SNES" - richtig fuer "usb0",
falsch fuer ein Systemkuerzel.

### Nachtrag zu test_cache_dateisystem.py

Dort suchte eine Pruefung `quelldaten_vergessen()` in einem **festen
Fenster von 400 Zeichen** vor `scan_games(...)`. Build 258 fuegte dort
vier Zeilen ein (der ROM-Waechter), und schon lag der Aufruf
ausserhalb des Fensters - rot, ohne dass sich an der Zusage etwas
geaendert hatte. Geschnitten wird jetzt bis zum Anfang der
umgebenden Funktion. Derselbe Fehler wie in Build 251 bei
`test_mister_integration.py`: eine Pruefung haengt an dem, was sie
behauptet, nicht an einer Zeichenzahl.

## test_multidisc.py (Build 259)

Nutzerwunsch: „Multidisk machen". Bei PSX, Sega CD und Saturn besteht
manches Spiel aus mehreren Discs; sie standen als drei Zeilen in der
Liste.

**Was NICHT gebaut wurde, und warum das keine Bequemlichkeit ist:**
`.m3u`-Playlisten. MiSTer unterstuetzt sie nicht - eine MGL verweist
immer auf genau eine Datei, im MiSTer-Forum nennt ein Core-Entwickler
eine m3u-Umsetzung selbst „fairly awkward given how things work now",
und Nutzer berichten, dass m3u-Dateien beim Laden einer CD gar nicht
auswaehlbar sind. Zusammenfassen und beim Start fragen ist deshalb
nicht der zweitbeste Weg, sondern der einzige. **Nachgesehen, nicht
geraten** - dieselbe Regel wie bei den Kernel-Fragen.

**Test 1: die Namenshilfen.** `disc_marker()`, `disc_basis()` und
`disc_rang()` in `fe/naming.py`. Der Rang ist ein Tupel, und das ist
der Punkt: `(0, Zahl)` bei einer Nummer, `(1, Text)` bei einem
Buchstaben, `(2, "")` ohne Marker. Haette man nach dem Text sortiert,
stuende **Disc 10 vor Disc 2** - der klassische Fehler, und bei
Spielen mit zehn Discs ist er echt.

**Test 2: das Buendeln beim Einlesen.** `_discs_buendeln()` haengt in
`_dedupe_items()`, also an der Stelle, die schon Dubletten
zusammenfuehrt - kein zweiter Durchgang ueber die Liste. Geprueft wird
mit einem echten Bestand: neun Zeilen werden sechs. Und die drei
Grenzen, die den Unterschied zwischen „hilfreich" und „kaputt"
ausmachen:

* **mindestens zwei Teile.** Ein alleinstehendes „Spiel (Disc 1)"
  behaelt seinen Namen, denn die Beschriftung entscheidet, welches
  Cover gefunden wird - aus einem Eintrag einen anderen Namen zu
  machen, wuerde ein Bild kosten und nichts sparen.
* **derselbe Ordner.** Gleiche Namen in verschiedenen Ablagen sind
  zwei Sammlungen.
* **derselbe Restname.** „Spiel (USA) (Disc 1)" und „Spiel (Europe)
  (Disc 1)" sind zwei **Fassungen**. Wuerde man sie buendeln,
  verschwaende eine davon aus der Liste - ein Datenverlust fuer den
  Nutzer, nicht eine Vereinfachung.
* **nicht in einem Archiv.** Das ist die vierte Bedingung und die
  unauffaelligste: Teile in einer .zip duerfen NICHT gebuendelt werden.
  Beim Starten wird mit `os.listdir()` nach den Geschwistern gesucht,
  und ein Pfad durch ein Archiv hat kein Verzeichnis - die Frage „Welche
  Disc?" kaeme also nie, und die uebrigen Teile waeren aus der Liste
  verschwunden **und** nicht startbar. Lieber drei sichtbare Zeilen als
  eine Zeile und zwei unerreichbare Spiele.

  Im Gegenzug kennt `fe/launch.py` jetzt **gar keinen** Archiv-Sonderfall
  mehr: der vorhandene `OSError`-Griff um `os.listdir()` traegt ihn - und
  deckt zugleich den Ordner ab, den gerade jemand weggezogen hat.
  `test_zip.py` besteht darauf, dass in dieser Datei das Wort fuer die
  Archivendung nirgends vorkommt; diese Zusage steht wieder.

Die Zeile, die uebrig bleibt, ist der **erste Teil nach `disc_rang`**,
und ihr `arg` bleibt unangetastet: wer nicht gefragt werden will
(Schalter aus), startet weiterhin genau die Datei, die er immer
gestartet hat.

**Test 3: der Schalter steckt im Fingerabdruck.** `__multidisc__` in
`_games_signature()` und `SCAN_LOGIC_VERSION = 6`. Ohne das wuerde ein
Umschalten erst beim naechsten ROM-Wechsel wirken - und der Nutzer
haette eine Einstellung, die scheinbar nichts tut. Dieselbe Mechanik
wie bei `__einzelordner__` und `__rom_filter__`.

**Test 4: die Auswahl beim Starten.** `disc_geschwister()` in
`fe/launch.py`. **Gezaehlt, nicht gestoppt:** genau **ein**
`os.listdir()` je Start, und auch das nur, wenn der Name ueberhaupt
einen Marker traegt - bei einem SNES-ROM wird der Ordner nie gelesen.
Nicht angefasst werden Pfade in ZIP-Archiven (`.zip/` im Pfad): dort
gibt es kein Verzeichnis zum Lesen.

**Test 5: die Anbindung im Startweg.** Die Frage kommt **vor** der
Core-Frage. Das ist keine Geschmacksfrage: welcher Core gefragt wird,
haengt an der Datei-Endung, und die Endung ist bei allen Discs
dieselbe - zuerst die Disc, dann der Core, und die Reihenfolge ist im
Test festgehalten. Abbruch mit B fuehrt zurueck in die Liste, nicht in
einen Start.

**Test 6: Schalter, Texte, Menuepunkt.** Vorgabe **AN**, abschaltbar
unter *Wartung*, beide Sprachen, und der Hinweis „wirkt beim naechsten
Einlesen" steht dort - weil der Schalter eben im Fingerabdruck steckt
und nicht sofort sichtbar wird.

### Nachtrag Build 259 zu test_erfolg_wand.py

**Test 10: das Cover des laufenden Spiels an der Wand.**

Nutzerwunsch: „ein Cover vom Spiel das gerade gespielt wird mit beim
Raster angezeigt, aber mit Auswahl Moeglichkeit wo ich es anzeigen
lasse." Also `ra_wall_cover` mit *aus / oben / unten / links /
rechts*, Vorgabe **aus**.

**Die wichtigste Zusage ist nicht, dass das Bild erscheint - sondern
dass es nicht blinkt.** Die Erfolgsabfrage laeuft alle 25 Sekunden und
zeichnet die Wand jedes Mal neu. Wuerde dabei jedes Mal `src` gesetzt,
laedt der Browser das Bild erneut und es blitzt weg. `wandCover()`
vergleicht deshalb gegen die **gemerkte Adresse** und kehrt bei
Gleichheit sofort um; geprueft wird genau diese Zeile.

**Zwei weitere Punkte, die im Stub-DOM nachgewiesen werden:**

* Das Bild sitzt **im** Kasten der Wand, neben dem neuen
  `#ra-wall-inner` - zwei Kaesten, die zusammengehoeren und sich
  einzeln verschieben lassen, sehen nach zwei Dingen aus.
* Gezeichnet wird es auch aus `applyState()`, nicht nur aus
  `renderWall()`: in welcher Reihenfolge `state` und `achievements`
  ankommen, ist nicht zugesichert, und bei einem Spiel ohne Erfolge
  kommt `achievements` vielleicht gar nicht.

Die Bildquelle ist **dieselbe** wie die der Spieleliste
(`/art?sys=&name=`) - keine zweite Datenquelle und kein zusaetzlicher
Abruf. Ein Ordner bekommt kein Cover, und ein fehlendes Cover zeigt
dank `onerror` kein zerbrochenes Bild.

### Nachtrag Build 259 zu test_einzelordner.py

**Der Test wurde rot, und er hatte recht damit** - nur nicht so, wie es
aussah. Seine Grenze 1 lautete: „zwei Discs bleiben ein Ordner, denn
das ist eine echte Auswahl, und die darf nicht verschwinden." Mit dem
Buendeln werden aus den zwei .cue EIN Eintrag, der Ordner enthaelt
danach ein Spiel - und loest sich auf. Die Zusage war also gebrochen.

**Die Auswahl ist aber nicht verschwunden, sie ist UMGEZOGEN:** vom
Oeffnen eines Ordners in die Frage „Welche Disc?" beim Starten. Und das
Ergebnis ist das bessere - eine Zeile in der Liste statt eines Ordners
mit zwei Zeilen, und das Cover erscheint sofort. Genau der Fall, aus dem
Build 156 ueberhaupt entstanden ist („cover erscheint nur wenn ich in
denn ordner vom spiel reingehe").

Geprueft wird deshalb jetzt **beides**: ohne das Buendeln bleibt der
Disc-Ordner stehen (die alte Begruendung gilt unveraendert), mit dem
Buendeln loest er sich auf, die Zeile startet Disc 1 - und der Ordner
mit zwei **verschiedenen** Spielen bleibt in beiden Stellungen ein
Ordner. Eine Pruefung haengt an dem, was sie behauptet.

**Dabei fiel eine Flatterhaftigkeit auf, die es vorher schon gab:**
`baum()` schaltete ein Flag um und las sofort danach - der
Zwischenspeicher haelt Flag-Werte aber eine halbe Sekunde fest. Dass
das bisher gut ging, lag daran, dass zwischen zwei Aufrufen genug Zeit
lag, also an Glueck. `baum()` verwirft ihn jetzt ausdruecklich.
Derselbe Fehler wie beim Vorauslader-Test.

### Nachtrag Build 259 zu _harness.py: 97 Prozent Warten

`test_hauptseite_spuren.py` kam in der Suite mit **RC=124** zurueck -
der 600-Sekunden-Riegel, nicht eine gebrochene Zusage. Allein lief er
ebenfalls ueber zehn Minuten.

**Gemessen, nicht geraten:** von **2,57 Sekunden** je
`Frontend()`-Instanz sind **2,50 reines `time.sleep`** - sechs Aufrufe
zu je 0,42 Sekunden. `Frontend()` schaltet die Konsole um und laesst
dem Kernel dafuer Zeit. Die eigentliche Arbeit sind 0,07 Sekunden. Der
Test baut Dutzende Instanzen, also wartet er fast die ganze Laufzeit.

**Gegengeprueft, bevor die Ursache festgeschrieben wurde** - dieselbe
Vorsicht wie bei der Probe gegen das ausgelieferte Build 254: auf dem
ausgelieferten Baum von **v4.8** kostet eine Instanz genau dieselben
**2,55 Sekunden**. Build 259 hat daran nichts geaendert; der Test lag
immer schon an der Grenze und ist ihr diesmal zum Opfer gefallen. Ohne
diese Gegenprobe haette hier „Build 259 macht die Tests langsamer"
gestanden - falsch, und in die falsche Richtung gearbeitet.

**Die Behebung gehoert in den Pruefstand, nicht ins Programm.** Vor
einer Framebuffer-Attrappe gibt es keine Konsole, auf die man warten
muesste. `make_frontend()` ersetzt `time.sleep` **nur waehrend des
Bauens** und **zaehlt**, was es ueberspringt
(`SCHLAF_UEBERSPRUNGEN`) - gezaehlt statt behauptet, wie beim
Zeichenweg. Was ein Test **selbst** wartet, etwa auf einen
Hintergrundfaden, bleibt echtes Warten; daraus eine Leerschleife zu
machen waere ein neuer Fehler.

**Danach: 32 Sekunden statt ueber 600**, und schneller wird dabei jeder
Test, der Frontends baut.

## test_overlay_cover.py (Build 260)

Nutzer-Rueckmeldung: „das cover wird nicht angezeigt! egal welche rom
ich starte" - das Raster der Erfolgswand war da, der Rahmen fuers Cover
war da, und er war leer.

**Drei falsche Faehrten, und die Reihenfolge ist der lehrreiche Teil:**

1. „Die Vorgabe steht auf aus." Nein - der Rahmen war sichtbar, also
   griff die Positionsklasse und der Schalter stand richtig.
2. „OBS hat die alte Seite im Cache." Nein, aus demselben Grund.
3. „Der Zustand hat kein `syskey`" (Favoriten und Zuletzt gespielt
   setzen ihn absichtlich leer). Plausibel - und **falsch**. Der Nutzer
   hat gegengeprueft und aus einer echten Systemkategorie gestartet:
   auch kein Cover. Ohne diese Gegenprobe haette ich den falschen Bau
   gemacht.

**Das Bild hat es entschieden.** Ein **leerer, aber sichtbarer** Rahmen
heisst, dass gar kein `src` gesetzt wurde - bei einem fehlgeschlagenen
Abruf haette `onerror` ihn ganz ausgeblendet. Und der Nutzer hatte die
richtige Vermutung: „oder liegt es daran, dass wir die Covers alle von
.art weg in c-modul als png und jpg geaendert haben?"

**Genau daran lag es, und der Fehler ist aelter als Build 259.**
`stream_server.py` hatte eine **zweite, nachgebaute Cover-Suche**, die
ausschliesslich Dateien auf `.art` einsammelte. Das Frontend liest
laengst auch JPEG und PNG (feste Reihenfolge `.art`, JPEG, PNG - siehe
`_art_index()`), dazu die `gamelist.xml` und die fremde Datenbank. Wer
umgestellt hatte, bekam `no art`. Build 259 hat den Fehler nicht
gemacht, nur sichtbar.

**Geprueft wird am echten Server ueber echte HTTP-Abrufe**, nicht an
Funktionsaufrufen: was beim Browser ankommt, ist die Zusage.

* **JPEG und PNG kommen Byte fuer Byte unveraendert an.** Der
  Bytevergleich prueft das schaerfer als ein Bildvergleich - und er
  haelt zugleich fest, dass **nicht** umgepackt wird. Der Browser kann
  beides selbst; entpacken und als PNG neu verpacken waere Arbeit fuer
  nichts, auf dem DE10-Nano spuerbare.
* **Unser `.art` wird weiterhin gewandelt** und kommt als echtes PNG an
  (Signatur geprueft) - und eben **nicht** als Rohdatei, denn ART1
  kennt ausser uns niemand.
* **Ein nummeriertes JPEG** (`012 Spiel D.jpg`, angefragt als
  `Spiel D`) wird gefunden. Das war fuer die alte Suche doppelt
  unsichtbar: falsche Endung **und** der `NNN `-Vorsatz.
* **HD vor Standard**, mit demselben Namen in beiden Ordnern geprueft.
* **Eine Sammlung ganz ohne `.art`** liefert trotzdem Cover - genau der
  gemeldete Fall, in einem Satz.

**Und die Gegenprobe, die die Diagnose erst belegt:** derselbe Test
laeuft gegen den **ausgelieferten** Baum von v4.8
(`FRONTEND_PY=.../v48/frontend/frontend.py`) und ist dort rot - JPEG
und PNG kommen als **404**, `.art` als Bild. Das ist Punkt fuer Punkt
das Fehlerbild des Nutzers. Ein Test, der auch auf dem kaputten Stand
gruen ist, prueft nichts; dieselbe Vorsicht wie bei der Probe gegen
Build 254.

**Die Zusage, die bleiben soll**, steht als eigener Abschnitt im Test:
es gibt nur **eine** Cover-Suche. `_find_art()` fragt `fe/art.py`
(`cover_datei()`, mit den Ordnern des Servers als Parameter, damit
Tests in temporaeren Verzeichnissen laufen), der alte `.art`-Weg steht
nur noch als Rueckfall dahinter, und `cover_datei()` benutzt die
vorhandene Rangfolge aus `_art_path_in()`, statt sie ein drittes Mal
nachzubauen.

## test_overlay_zustand.py (Build 261)

Nutzer-Rueckmeldung, direkt nach Build 260: „aus den Kategorien geht es
jetzt super, wenn ich die Spiele aber aus Zuletzt gespielt,
Weiterspielen, Zufalls-Zock, RA-Erfolgsjaeger, Sammlungen starte, werden
keine Covers mit angezeigt."

**Zwei Builds, zwei verschiedene Ursachen** - und das ist der Grund,
warum dieser Test neben `test_overlay_cover.py` steht und nicht darin:

* **Build 260:** der Server fand die **Datei** nicht (eigene Suche, nur
  `.art`). Das traf *alle* Kategorien.
* **Build 261:** dem Server wird gar nicht gesagt, in **welchem System**
  er suchen soll. Das trifft nur die *gemischten* Kategorien.

Diese fuenf Kategorien mischen Systeme; die Kategorie selbst hat deshalb
keinen Systemkey (`syskey=None`), und `stream_state()` hat genau diesen
weitergereicht. Gefehlt haben damit nicht nur die Cover, sondern auch
**Genre, Jahr und der RA-Fortschritt** - alle drei haengen an derselben
Variablen.

**Bemerkenswert an diesem Fund: ich hatte bei Build 260 auf genau diese
Ursache getippt**, und der Nutzer hat sie mit einer Gegenprobe
widerlegt („aus einer echten Systemkategorie starten - auch kein
Cover"). Die Vermutung war nicht falsch, sie war **verdeckt**: solange
der Server ueberhaupt keine JPEG/PNG fand, war der Systemkey egal.
Deshalb war es richtig, der Gegenprobe zu folgen - und deshalb bleiben
beide Tests stehen, jeder fuer seine Ursache.

**Keine zweite Regel:** benutzt wird `_item_syskey()`, dieselbe
Funktion, mit der auch der Zeichenweg seit Build 122 das Cover eines
gemischten Eintrags findet (der Eintrag traegt seinen Systemkey an
`item[2][2]` mit). Genau die Lehre aus Build 260, eine Zeile spaeter
angewandt.

**Geprueft wird** an einer echten `Frontend()`-Instanz: eine normale
Systemkategorie bleibt unveraendert, eine gemischte liefert fuer drei
Eintraege drei verschiedene Keys (SNES, MEGADRIVE, MEGACD), ohne
Auswahl und bei einem Ordner faellt es sauber auf den Kategorie-Key
zurueck - und zum Schluss, dass der Kategorie-Key fuer Cover, Metadaten
und RA-Fortschritt **nirgends mehr** benutzt wird.

**Gegenprobe:** gegen den ausgelieferten Baum von v4.8 ist der Test rot
und meldet dort genau das leere Feld.

### Nachtrag Build 261 zu test_thumb_jpeg.py: eine Stoppuhr raus

Test 9 hiess „und es ist wirklich schneller" und verlangte
`t_jpg < t_art`. In der Suite ist er **umgekippt** (gemessen 1,36 gegen
1,49 ms, also Faktor 1,1 - das ist Rauschen, kein Befund), allein lief
er gruen. Ein Test, der vom Zufall abhaengt, sagt nichts und kostet
trotzdem jedes Mal eine Untersuchung.

Die **Dauer gehoert auf den MiSTer** (docs/MESSUNG.md), nicht auf einen
geteilten Rechner unter Last - dieselbe Regel wie seit Build 249.
Geprueft wird jetzt, was auf jedem Rechner gleich ausfaellt: die Datei
ist deutlich kleiner, und es sind **gezaehlt** weniger Bytes zu lesen
(39.035 gegen 114.671). Die Zeiten stehen weiterhin im Protokoll - als
Auskunft, nicht als Zusage.

## test_demo_schirme.py (Build 262)

Nutzerwunsch: „kannst du eine erstellen die einmal durch das Frontend
scrollt, Ansichten zeigt und alle Features einmal zeigt? Nicht nur per
Text einblenden ... Sollte so 4 Minuten gehen."

Bis Build 261 konnte die Vorfuehrung zwei Dinge: eine Titelkarte malen
und den Zeiger durch eine Liste laufen lassen. Zufalls-Zock,
Trophaeenraum, Meilensteine, Top 10, Jahresrueckblick, Tagebuch, Hilfe,
Testbild, Kontextmenue und Suche kamen darin nur als **Wort auf einer
Titelkarte** vor.

**Das Hindernis:** diese Bildschirme sind Warteschleifen - sie
zeichnen, rufen `inp.read_action()` ohne Zeitgrenze und warten auf
einen Menschen. Von aussen aufgerufen bleibt die Vorfuehrung im ersten
davon stehen.

**Die Loesung ist eine Hand am Pad**, kein Aufschneiden der zwoelf
erprobten Bildschirme: ein Eingabe-Objekt, das sich wie das echte
verhaelt und die Tasten liefert, die ein Vorfuehrender druecken wuerde.
An den Bildschirmen aendert sich dadurch **keine Zeile**. Alles, was
nicht `read_action()` ist (`grab()`, `flush()`), geht unveraendert ans
echte Objekt weiter - eine zweite Fassung des Eingabe-Managers waere
genau die Sorte Nachbau, die uns in Build 260 eingeholt hat.

**Warum dieser Test NEBEN test_demo.py steht und nicht darin:** jener
arbeitet mit einer Attrappe, die nur kann, was die Vorfuehrung
FRUEHER angefasst hat. Die zehn neuen Stationen wuerden dort
stillschweigend uebersprungen, und der Test bliebe gruen. Ein Test,
der die neue Faehigkeit gar nicht erreicht, prueft sie auch nicht.

**Geprueft werden die beiden echten Schleifenformen**, denn genau ihr
Unterschied begruendet die Tabelle in `demo.py`:

* **scrollbar** (Trophaeenraum, Meilensteine, Top 10, Tagebuch,
  Hilfe): `runter` scrollt **nur, wenn es etwas zu scrollen gibt** -
  sonst ist es eine beliebige Taste und der Bildschirm geht zurueck.
  Auf HDMI passt aber oft alles auf eine Seite. `_schirm()` faengt das
  ab, indem es das fertige Bild stehen laesst, statt die Station zu
  verschlucken; der Test misst, dass die Station trotzdem ihre Zeit
  bekommt.
* **einfach** (Jahresrueckblick, Testbild): jede Taste schliesst sie.
  Sie bekommen deshalb **gar keine**.

**Die wichtigste Zusage** ist Test 2: eine ECHTE Taste bricht alles ab.
„Jede Taste bricht ab" steht seit Build 233 im Modulkopf - sie darf
nicht ausgerechnet dort aufhoeren zu gelten, wo eine gescriptete Hand
am Pad liegt. Dazu der sture Bildschirm (Test 4), der auch auf
„zurueck" nicht zurueckkommt: nach fuenf vergeblichen Versuchen
verlaesst die Hand ihn mit einer Ausnahme - lieber eine Station
abbrechen als die Vorfuehrung.

**Zwei stille Fehler, gegen die hier eigens geprueft wird:**

* `_schirm_station()` holt die Methode mit `getattr(..., None)` und
  ueberspringt still, wenn es sie nicht gibt. **Test 7** haelt fest,
  dass es alle zehn in `frontend.py` wirklich gibt - wird eine
  umbenannt, fiele die Station sonst fuer immer aus, ohne dass etwas
  rot wird. **Test 8** ruft sie zusaetzlich alle einmal auf (die
  Top 10 mit ihrem Parameter).
* Die Hand bleibt am Frontend haengen, wenn `fe.inp` nicht
  zurueckgegeben wird. Geprueft nach jedem Durchlauf.

Zum Schluss druckt der Test die **Zeiteinteilung** aller 23 Stationen
auf 240 Sekunden und besteht darauf, dass keine unter vier Sekunden
faellt - mit zehn Stationen mehr ist das die Zahl, die als erste
kippt.

## test_anleitung.py (Build 263)

Nutzerwunsch: „waere es ja schoen, wenn man im Frontend durch die
Spiele scrollt und per Tastendruck sich die Anleitung dazu ansehen
koennte."

**Was VOR dem Bauen auf dem Geraet geprueft wurde** - an dieser Stelle
haette man sich dreimal vertun koennen, und jedes Mal haette es einen
ganzen Build gekostet:

1. **Gibt es einen Betrachter?** Ja: `/media/fat/linux/pdfviewer` ist
   ein **jfbview 0.6.1** (`jfbview [OPTIONS] FILE`), daneben `glow`
   fuer Markdown. Beide kommen mit `update_all`.
2. **Laeuft er auf diesem Kernel?** Ja - von Hand gestartet, das Bild
   kam, und die Shell kehrte erst nach `q` zurueck. Dass das Bild nach
   einer Sekunde verschwand, war unser eigenes Frontend, das darueber
   zeichnete.
3. **Wo liegen die Dateien?** Nicht im Core-Ordner, sondern in einem
   **Unterordner**: `/media/fat/docs/SMS/SMS Manuals/Ace of Aces.pdf`,
   206 Stueck; neben den ROMs nichts. Haette ich flach nachgesehen
   statt zu suchen, haette das Frontend bei jedem Spiel „keine
   Anleitung" gesagt.

Geprueft wird an einem **echten Verzeichnisbaum**, genauso gebaut wie
der des Nutzers - samt Artwork-Ordner daneben, denn der ist der Grund
fuer die wichtigste Zusage:

* **Der Artwork-Ordner wird NICHT betreten.** Dort liegen bei einer
  gepflegten Sammlung Tausende Dateien; sie bei jeder Suche mitzulesen
  waere genau die Sorte Fehler, die in v1.32 den rekursiven
  Fingerabdruck gekostet hat. Der Test zaehlt die betretenen Ordner
  mit - gezaehlt, nicht vermutet.
* **Einmal je System gesucht**, danach gemerkt: zehn Abfragen kosten
  keinen weiteren Durchlauf, nach `vergessen()` wird wieder gesucht.
* **Die Core-README ist keine Spielanleitung.** In jedem Core-Ordner
  liegt eine `README.md`; gaebe es einen Rueckfall auf „irgendetwas im
  Ordner", bekaeme JEDES Spiel eine Anleitung - und zwar die falsche.
* **Ohne installierten Betrachter gibt es keinen Befehl** und keinen
  Menuepunkt. Der Punkt haengt an BEIDEM, Datei UND Betrachter.
* **In `/media/fat/docs` wird nichts geschrieben:** der Test besteht
  darauf, dass in `fe/anleitung.py` kein `open(`, `os.remove`,
  `os.rename`, `os.makedirs` und kein `shutil.` vorkommt.

**Und die Anbindung im Frontend**, die man leicht falsch macht:
angezeigt wird ueber `_auf_konsole()` (sonst zeichnet das Frontend nach
einer Sekunde darueber - genau das hat der Nutzer gesehen), **ohne**
eigenen Zeichenweg, **ohne** „Taste druecken" hinterher (der Betrachter
wartet selbst auf `q`), und der Systemkey kommt vom **Eintrag** und
nicht von der Kategorie - genau dieser Fehler hat in Build 261 die
Cover im Overlay gekostet.

### Nachtrag zu run_script(): ein Konsolenweg, zwei Aufrufer

`run_script()` hat seinen heiklen Teil abgegeben: Konsolenwechsel,
steuerndes Terminal, Umleitung auf tty1, Musik anhalten, Rueckkehr ins
Frontend stehen jetzt in `_auf_konsole()`. Zwei Fassungen davon waeren
genau die Sorte Nachbau, die uns in Build 260 eingeholt hat; der Test
besteht deshalb darauf, dass es die Funktion **einmal** gibt und
**zweimal** gerufen wird.

## test_konsole_nachfassen.py (Build 264)

Nutzer-Rueckmeldung zu Build 263: „wenn ich dann eine anleitung oeffne
bleib ich ab und zu im login prompt haengen und kann das frontend also
mister einmal neu starten." Geholfen hat **F10** - ein voller
Neuaufbau.

**Das Log des Geraets hat den Fall entschieden**, und zwar gegen zwei
naheliegende Vermutungen (abgestuerzt? blockiert?):

```
13:46:38  _auf_konsole: ... beendet, Ruecksprungwert=0
13:46:39  enter_console_mode (F9) / grab(True)
13:46:39  PERF draw_page_items: 59 ms
13:46:40  aktion: right (Seite 1)
```

Der Betrachter endete **sauber**, `back_to_frontend()` lief, das
Frontend **zeichnete**, und die Tastendruecke kamen an. Es lief die
ganze Zeit - der Login-Gruss stand nur im Bild und blieb dort.

**Warum das vorhandene Nachfassen ihn nicht fand:**
`_konsole_aufraeumen()` vergleicht die **obersten 40 Bildzeilen** und
tut nichts, wenn dort nichts Fremdes steht. Nach einem
Konsolenprogramm steht der Cursor aber nicht mehr oben links; der
Gruss landet irgendwo in der Mitte. Diese enge Pruefung ist seit Build
157 Absicht - ein Neuaufbau bei JEDEM Blick waere das Flackern aus
Build 151.

**Die Abwaegung ist nach einem Konsolenprogramm eine andere**, und
genau das haelt der Test fest: dort **wissen** wir, dass geschrieben
wurde. Nachsehen hiesse, eine sichere Antwort durch eine
unvollstaendige Messung zu ersetzen.

**Mit Gegenprobe**, denn ohne sie waere es eine Verschlimmbesserung:

* **Test 1** stellt dieselbe Lage her (beide Puffer gleich, oben steht
  nichts) **ohne** Konsolenprogramm - und verlangt, dass **nicht**
  aufgebaut wird. Sonst waere das Flackern aus Build 151 zurueck.
* **Test 2** dieselbe Lage **mit** - und verlangt, dass gewischt wird.
* Dazu: der Blindflug gilt **einmal** (danach wieder aus), **nicht vor
  dem Termin** (erst muss der Gruss da sein, sonst wischt man vor ihm
  her), und er wird an **genau einer Stelle** gesetzt.
* Der Termin ist mit 2,5 s **laenger** als die 1,2 s fuer ein Skript:
  ein Skript endet in einer Shell, die weiterlaeuft; ein Betrachter
  gibt die Konsole zurueck, und erst danach meldet sich der
  Login-Prozess.
* Und die alte Pruefung steht **weiterhin da** - fuer das F9 beim
  Start und das F9 des Nutzers, wo gar nicht feststeht, ob jemand
  geschrieben hat.

## test_overlay_leer.py (Build 265)

Nutzerwunsch: „ich haette gerne im backend das man alle einstellungen
an und aus schaltbar macht, sodass wenn ich nix beim overlay sehen will
auch kein kasten mehr angezeigt wird."

**Drei Dinge gehen dabei leicht schief**, und gegen jedes steht hier
eine Pruefung:

1. **Nur die Schalter anzusehen waere falsch.** Ein Feld kann auch
   deshalb leer sein, weil es zu diesem Spiel keine Angabe gibt - kein
   Cover, kein Genre, keine Spielzeit. Geprueft wird deshalb, was
   wirklich SICHTBAR ist; der Test stellt eigens den Fall her
   „alle Schalter AN, aber nichts da".
2. **Den Spieltitel vergessen.** Er wird seit Build 254 ueber
   `style.display` ausgeblendet, nicht ueber die Klasse `hidden`. Wer
   nur auf die Klasse sieht, haelt ihn fuer sichtbar - und der Kasten
   bleibt ewig stehen.
3. **Die Liste der Teile veralten lassen.** Kommt ein neues Element in
   den Kasten und steht nicht in `KARTEN_TEILE`, zaehlt es nicht mit,
   und der Kasten verschwaende, obwohl noch etwas drinsteht. Test 1
   vergleicht die Liste deshalb **mit dem Markup** und nennt fuer jedes
   ausgenommene Element den Grund.

**Geprueft wird am echten Skript** in einem Stub-DOM unter node -
dieselbe Machart wie bei der Erfolgs-Wand (Build 255).

**Und eine Lehre ueber Attrappen:** beim ersten Anlauf war der Test rot
bei „ein einziger sichtbarer Titel genuegt". Der Fehler lag NICHT im
Overlay, sondern in der Attrappe: `textContent` liefert im Browser den
Text des Elements **und aller Kinder**, und `#title` enthaelt Stern und
Titeltext als eigene Spans. Die Attrappe bildet diese Regel jetzt nach
(und die Verschachtelung dazu). Eine Attrappe, die eine Browser-Regel
anders handhabt als der Browser, findet Fehler, die es nicht gibt - und
uebersieht die, die es gibt.

### Nachtrag Build 266 zu test_konsole_nachfassen.py

**Meine Behebung aus Build 264 war am falschen Ende**, und der Nutzer
hat es mit einem Satz belegt: „nach ein paar Sekunden, wenn ich mir die
Anleitung ansehe, kommt der Login-Prompt" - mit 264 und 265 bereits
drauf. Also **waehrend** des Lesens. Ein Nachfassen, das erst nach dem
Betrachter laeuft, konnte das nie treffen.

**Die Ursache sass eine Ebene tiefer:** das eingespeiste F9 weckt den
Login-Prozess, der schreibt nach `/dev/tty1`, und die **Textkonsole**
malt ihn in denselben Bildspeicher, in den der Betrachter zeichnet.
Wegwischen hilft nicht - man wischt das PDF mit.

**Die Abhilfe ist die, die X11 seit jeher benutzt:**
`KDSETMODE`/`KD_GRAPHICS` auf tty1, solange das Bildprogramm laeuft.
Der Kernel malt dann keinen Text mehr in den Bildspeicher.

Geprueft wird: der Schalter steht **am Aufruf** (die Anleitung ruft mit
Grafikmodus, ein **Skript nicht** - dessen Ausgabe soll man ja sehen),
der Modus wird **im finally** zurueckgenommen (eine Konsole, die im
Grafikmodus haengenbleibt, waere schlimmer als das Problem), und es
gibt einen **Notausgang** als Datei.

### Nachtrag Build 267: die Grenze und eine eingefrorene Uhr

**Der Fund stand im Protokoll des Nutzers, nicht im Code:** letzte
Zeile der Start des Betrachters, danach nichts - kein Rueckgabewert,
kein Fehler. Also kein Absturz, sondern ein Warten ohne Ende.
`subprocess.call()` kommt eben erst zurueck, wenn das Programm fertig
ist; fuer ein Skript ist das richtig, fuer einen Betrachter nicht.

`_warten_auf()` hat deshalb eine Grenze (fuer Betrachter 15 Minuten,
fuer Skripte keine), beendet erst mit SIGTERM und dann mit SIGKILL -
und der Aufrufer raeumt wie gehabt im `finally` auf.

**Geprueft wird das mit einem ECHTEN Prozess** (`sleep 30` gegen eine
Grenze von 0,6 s), nicht an einer Textstelle.

**Und dabei die Lehre des Tages ueber Uhren:** beim ersten Anlauf
meldete der Test „0,0 s bei einer Grenze von 0,6 s" - und *diese Zahl
war die eingefrorene Uhr des Pruefstands*, nicht die Wirklichkeit.
`tools/_harness.py` friert `time.monotonic()` ein, und zwar im
`time`-Modul selbst; ein `import time as _zeit` bekommt denselben
eingefrorenen Wert. Gemessen wird deshalb mit `perf_counter()`, und
die getestete Funktion bekommt fuer die Dauer des Tests eine Uhr, die
wirklich laeuft. **Ein Zeittest an einer stehenden Uhr prueft das
Gegenteil dessen, was er behauptet.**

Dieselbe Falle hat in Build 249 eine Stoppuhr gekostet und in Build
261 noch einmal - sie ist hier zum dritten Mal aufgetaucht, diesmal
andersherum.

### Nachtrag Build 268: wenn die Messwerte die eigene Ursache widerlegen

**Build 267 hat eine Ursache benannt, die es nicht war.** Ich hatte um
`dmesg | tail -40` und `free -m` gebeten, um den Seitenspeicher zu
bestaetigen. Gekommen ist das Gegenteil:

```
Mem:  492 total, 272 used, 208 available
dmesg: letzter Eintrag bei Sekunde 174 (ext4 remount)
```

**Kein OOM-Killer, kein Treiberereignis, 208 MB frei.** Die Vermutung
aus 267 ist damit erledigt - und das ist genau der Grund, warum in der
Begruendung dort „dass es der Speicher IST, ist noch nicht gemessen"
stand. Eine Einstellung, die unabhaengig davon richtig ist, bleibt
drin; eine *Erklaerung*, die eine Messung widerlegt, nicht.

**Die zweite Nutzermeldung hat die richtige Ursache dann bewiesen**,
und zwar sichtbar: „wenn ich eine Anleitung oeffne, kommen die
Eingaben auf den Bildschirm und werden so angezeigt, z.B. `^[[B^[[b`".
Das ist ein **Echo** - also liest ein ZWEITER Prozess dieselbe Konsole
und schreibt die Tasten mit. Der Betrachter bekommt sie dann nur noch
teilweise und steht. Kein Absturz, kein Speicher: ein geteiltes
Terminal.

Daraus zwei Zusagen, die jetzt geprueft werden:

- **Die eigene Konsole** (`tty3`) - gewechselt wird **vor** dem
  eingespeisten F9, weil ein F9 nur den Login-Prozess der *vorderen*
  Konsole weckt. Der Test prueft diese **Reihenfolge**, nicht nur das
  Vorhandensein: an der falschen Stelle waere der Wechsel wirkungslos.
- **Der Puls** - `_warten_auf()` ruft waehrend des Betrachters alle
  0,05 s einen Rueckruf, der das Pad liest und die Blaettertasten
  einspeist. Geprueft mit **echten Prozessen**: ein Puls, der beim
  dritten Blick aussteigt, beendet ein `sleep 30` in 0,3 s; ein Puls,
  der eine Ausnahme wirft, laesst ein `sleep 0.4` sauber zu Ende
  laufen (ein Fehler im Puls darf die Seite nicht unter dem Leser
  wegziehen).

**Und der Grab mit Ausnahme an echten Objekten.** `grab(True,
ausser=...)` nimmt das Pad und laesst die Tastatur frei - in ein
gegriffenes Geraet eingespeiste Tasten bekommt nur der Greifer, also
wir selbst. Der Test baut dafuer zwei Geraete-Attrappen und prueft
auch, dass die Ausnahme **gemerkt** wird: `rescan()` greift neu
aufgetauchte Geraete nach `want_grab`, und ohne das Merken waere die
Ausnahme beim naechsten Hotplug-Blick weg. Das ist die Sorte Fehler,
die auf dem Pruefstand nie auftritt und auf dem Geraet nach drei
Sekunden.

**Nachgesehen statt vermutet, zum zweiten Mal in diesem Build:** die
Pad-Tastenzuordnung ist nicht erfunden, sondern aus MiSTers eigener
Dokumentation zum Betrachter (`MiSTer-devel/PDFViewer_MiSTer`,
Abschnitt JOYSTICK: „btn1 - enter", „L - pageup", „R - pagedn"). Dort
steht auch, *dass* MiSTer die Knoepfe in Tasten uebersetzt - die
Erklaerung fuer „ich kann erst blaettern, wenn ich einmal die
Leertaste gedrueckt habe".

### Nachtrag Build 290: ein wortgleiches Symptom ist dieselbe Ursache

> „wenn ich aus dem frontend unter system optionen das update_all
> starte kann ich wenn es dann laeuft nicht mehr hin und her
> navigieren, als wuerde es abstuerzen!"

Auf die Nachfrage - und die eine Frage hat diesen Build entschieden:

> „menue sichtbar tasten ohne wirkung"

**Sichtbar heisst: die Ausgabe kommt an. Ohne Wirkung heisst: die
Eingabe nicht.** Und dieses Symptom stand schon einmal im Projekt,
Wort fuer Wort - im Nachtrag zu Build 268:

> „auf tty1 liest ein Login-Prozess mit und frisst die Tasten"

Seine `inittab` bestaetigt es: `agetty --nohostname -L tty1 linux`.
Zwei Leser an einer Konsole, und wer zuerst liest, bekommt die Taste.

**Fuer ein Skript, das nur laeuft und Text ausgibt, fiel das nie auf.**
`update_all` hat ein MENUE - und dort merkt man es sofort.

**In `tools/test_anleitung.py` stand die Gegenbehauptung als
Pruefung:**

```
check("ein Skript dagegen NICHT",
      "eigene_konsole" not in ...,
      "dort ist der Login-Prozess kein Problem, und die Ausgabe
       gehoert dorthin, wo sie immer war")
```

Das war eine **Annahme in Testform**. Sie hat nichts gesichert, sondern
nur festgeschrieben, was ich damals geglaubt habe - und zwei
Veroeffentlichungen lang verhindert, dass jemand es anders macht.

> **Lehre: wenn ein Symptom wortgleich wiederkehrt, war die Behebung zu
> ENG gefasst - nicht falsch.** Build 268 hat die Ursache richtig
> benannt und nur EINEN der beiden Aufrufer bedient. Und: eine
> Pruefung, die ein Nicht-Verhalten festschreibt, braucht einen
> Grund, der gemessen ist - sonst zementiert sie eine Vermutung.

**Moeglich war das erst jetzt**, und das ist kein Zufall: der Rueckweg
von einer eigenen Konsole hat die Builds 278 bis 288 gebraucht. Haette
ich Scripts schon in 268 umgestellt, waere die ganze tty3-Geschichte
doppelt so oft aufgetreten - bei jedem Skript statt nur bei jeder
Anleitung.

**Entschieden wird an EINER Stelle** (`_konsole_oeffnen()`), also gilt
der Abschalt-Schalter `anleitung_tty1` ab jetzt fuer Anleitung UND
Scripts, ohne ihn zweimal zu pruefen.

### Nachtrag Build 289: ein interner Schluessel ist kein Ordnername

> „bei denn megadrive roms fehlen die anleitungen, kann es sein das
> falsch in denn docs ordner nachgeschaut wird? die liege jetzt unter
> fat/docs/megadrive/Manuals es gibt aber auch noch denn ordner
> fat/docs/Genesis"

**Die Frage war schon die Antwort.** Gesucht wurde in
`<DOCS_BASE>/<Systemschluessel>`, und der heisst bei der Mega Drive
**"Genesis"** (`fe/systems.py`). Seine Anleitungen liegen in
**"megadrive"** - benannt nach dem ROM-ORDNER und nicht nach unserem
internen Schluessel. Beides ist vernuenftig; nur unsere Suche kannte
den halben Namensraum.

> **Lehre: ein interner Schluessel ist kein Ordnername.** Wo ein
> Nutzer selbst Ordner anlegt, muss jeder Name gelten, den er bei uns
> SIEHT - und die stehen schon in der Systemtabelle.

**Die Namen kommen aus `SYSTEMS.alle_systeme()`**, nicht aus einer
zweiten Liste. Jeder Eintrag bringt neben dem Schluessel die Liste
seiner ROM-Ordner mit (`["MegaDrive", "Genesis"]`). Zwei Tabellen fuer
dieselbe Zuordnung laufen auseinander - die Lehre aus Build 260.

**Kleingeschrieben verglichen**, denn sein Ordner heisst "megadrive"
und die Tabelle sagt "MegaDrive". Auf einer FAT-Karte ist das
dasselbe, in `os.path.join` nicht. Gelesen wird `os.listdir(DOCS_BASE)`
einmal, und nur Ordner, die es WIRKLICH gibt, werden durchsucht.

**Es betrifft 30 Systeme** - meist nur Gross/Kleinschreibung
("VirtualBoy" neben "VIRTUALBOY"), bei einigen zwei echte Ordner.

**Und eine Sache ist bewusst in Kauf genommen:** vier Systeme teilen
sich einen Ordner mit einem anderen (FDS mit NES, SG-1000 mit Coleco
und SMS, Atari 2600 mit ATARI7800, WonderSwan Color mit WonderSwan).
Dort kann ein Spiel mit demselben Namen theoretisch die Anleitung des
Nachbarn bekommen. Wer FDS-ROMs in `games/NES` hat, hat die Anleitung
aber mit grosser Wahrscheinlichkeit daneben gelegt, und zwei Spiele
verschiedener Systeme mit identischem Namen UND Anleitung sind selten.
Ein Treffer am falschen Nachbarn ist ausserdem leichter zu bemerken
als eine Anleitung, die gar nicht erscheint - und der
Schluessel-Ordner behaelt den Vortritt, man kann es also
uebersteuern. Das steht als Begruendung im Quelltext, nicht nur hier.

**Zwei meiner Pruefungen waren falsch, nicht der Code:** eine uebergab
den ROM-Namen MIT Endung (`anleitung_finden` erwartet ihn ohne - wie
alle anderen Pruefungen derselben Datei es auch machen), die andere
erwartete von `hat_anleitung()` ein Ja, obwohl die Funktion
zusaetzlich einen BETRACHTER verlangt und den gibt es nur auf dem
MiSTer. Jetzt prueft sie, dass es an genau dem scheitert und nicht am
Finden - sonst pruefte der Test die Ausstattung des Pruefrechners.

### Nachtrag Build 288: die Bedingung stand im Kernel, und ich habe sie nicht gelesen

**Build 287 hat die Wechsel-Betriebsart zurueckgesetzt - es stand sogar
im Protokoll, dass es geklappt hat:**

```
VT: tty3 wieder auf selbsttaetiges Umschalten gestellt (frischer Griff)
VT: tty1 liess sich NICHT nach vorne bringen
```

**Und genau dieses Paar ist der Beweis.** Der ioctl hat nicht geworfen -
sonst stuende die Zeile "VT: Wechsel auf tty1 fehlgeschlagen (...)" mit
dem Fehler darin da. Er ist angenommen worden, und die Konsole hat sich
trotzdem nicht bewegt.

**Dafuer gibt es im Linux-Kernel genau eine Stelle**, `set_console()`:

```c
if (!vc_cons_allocated(nr) || vt_dont_switch ||
    (vc->vt_mode.mode == VT_AUTO && vc->vc_mode == KD_GRAPHICS))
        return -EINVAL;
```

Die vorne liegende Konsole darf **nicht gleichzeitig** selbsttaetig
UND im Grafikmodus sein. Und genau diese Kombination habe ich mit
Build 287 selbst hergestellt:

- **Build 279** legt die Konsole des Betrachters in den Grafikmodus,
  damit der Login-Gruss nicht ins Bild schreibt.
- Zurueckgestellt wurde er oben in `_auf_konsole()` ueber **denselben
  aufgelegten Dateizeiger**, der schon fuer alles andere EIO geliefert
  hat. Also blieb tty3 im Grafikmodus.
- **Build 287** hat dann mit `VT_AUTO` die zweite Haelfte der
  Bedingung gesetzt - und damit aus "wird verweigert, weil ein toter
  Prozess gefragt wird" ein "wird verweigert, weil beides zusammen
  nicht erlaubt ist" gemacht. Von aussen dieselbe Zeile.

> **Lehre: wer zwei Zustaende setzt, muss zwei zuruecksetzen.** Und:
> wer gegen eine Verweigerung des Kernels arbeitet, muss die
> Bedingung LESEN, statt Varianten zu probieren. Sie stand die ganze
> Zeit in `set_console()`, zwoelf Zeichen lang.

**Jetzt wird auf dem frischen Griff BEIDES zurueckgestellt**, der
Textmodus zuerst (sonst steht zwischendurch genau die abgelehnte
Kombination da), und **jeder der beiden Schritte wird einzeln
gemeldet** - scheitert einer, steht im Protokoll welcher. Sonst sucht
man beim naechsten Mal wieder beide.

**Und ein Test musste geschaerft werden:** er verglich die Reihenfolge
anhand der WOERTER `KD_TEXT` und `VT_SETMODE` - und stiess dabei auf
den Beschreibungstext darueber, der `VT_SETMODE` ausdruecklich nennt.
Verglichen werden jetzt die Aufrufe (`self.KDSETMODE`,
`self.VT_SETMODE`). Ein Test, der auf die Begruendung stoesst, prueft
die Begruendung.

### Nachtrag Build 287: ein Dateizeiger ist kein Zugriffsrecht

**Build 286 hat die Betriebsart zurueckgesetzt - und das Protokoll
antwortete:**

```
VT: Betriebsart von tty3 nicht zurueckgestellt ([Errno 5] Input/output error)
```

**EIO heisst: dieser Griff ist tot.** Die Konsole war das steuernde
Terminal des Betrachters (`TIOCSCTTY` in `_auf_konsole`); als der
endete, hat der Kernel sie **aufgelegt**. Seitdem beantwortet unser
Dateizeiger keinen einzigen ioctl mehr - weder den Rueckwechsel (286)
noch das Zuruecksetzen der Betriebsart.

> **Lehre: ein Dateizeiger ist kein Zugriffsrecht.** Wer einen hat, der
> nicht mehr antwortet, braucht einen NEUEN und keinen weiteren
> Versuch mit dem alten. In 282 habe ich spaeter nachgefasst, in 285
> frueher, in 286 in anderer Reihenfolge - dreimal mit demselben
> toten Griff.

**Ein frisch geoeffnetes `/dev/tty3` ist dagegen ein gesunder Griff auf
dieselbe Konsole.** Darueber laesst sich `VT_SETMODE`/`VT_AUTO` setzen,
und erst danach kann der Wechsel ueberhaupt gelingen.

**Dazu hat der Wechsel jetzt zwei Griffe statt einem.** `/dev/tty0` ist
"die Konsole, die gerade vorne ist" - liegt dort eine kaputte, kann
auch sie den Dienst verweigern. `/dev/tty<ziel>` ist der Griff auf das
ZIEL und damit ein ganz anderer Weg; genau so macht es `chvt`.
Scheitern beide, nennt das Protokoll beide Fehler.

**Und mein Test hat sich selbst gefesselt.** Der erste Entwurf liess
`_vt_erzwingen()` auf die ECHTE `/dev/tty1` des Entwicklungsrechners
los und blieb haengen - dieselbe Falle wie in Build 280, wo es
`/dev/tty0` war. Jetzt ist auch das Muster fuer eine einzelne Konsole
eine Konstante (`TTY_PFAD_MUSTER`), und die Tests zeigen auf eigene
Dateien.

> Zum zweiten Mal in dieser Reihe: **ein Test, der echte Geraete
> anfasst, ist kein Test, sondern ein Eingriff.**

### Nachtrag Build 286: zwei Zeilen, die vier Builds umgeworfen haben

```
09:01:45  VT: nach dem Rueckwechsel liegt tty3 vorne, nicht tty1
09:01:46  VT: tty1 liess sich NICHT nach vorne bringen
```

**Das ist UNMITTELBAR nach dem Schliessen der Anleitung** - um 09:01,
und der Ausstieg war erst um 09:02:56. **MiSTer ist unschuldig.** Wir
kommen von tty3 gar nicht mehr weg, und das ab dem ersten Augenblick.

**Vier Builds haben in die falsche Richtung gesehen** (278, 282, 285
und die Diagnose dazwischen), und zwar aus einem Grund, der in der
Messung liegt: der einzige Beweis kam bis dahin aus dem AUSSTIEG - und
dort steht MiSTers `load_core` direkt daneben. Zwei Dinge im selben
Augenblick, und ich habe das falsche fuer die Ursache genommen.

> **Lehre: wenn zwei Ereignisse zusammenfallen, muss man das eine ohne
> das andere sehen koennen.** Die Zeile von 09:01 gab es erst, seit
> Build 285 auch den Rueckweg der ANLEITUNG protokolliert - also seit
> dieselbe Sache an einer Stelle ohne MiSTer sichtbar wurde. Das ist
> dieselbe Lehre wie Build 272, nur fuer ein Protokoll statt fuer
> einen Bench: wer gegen zwei Dinge gleichzeitig misst, misst keines.

**Die Ursache, und sie ist eine Reihenfolge:** ein Programm, das selbst
auf eine Konsole malt, uebernimmt den Konsolenwechsel per
`VT_SETMODE`/`VT_PROCESS` - der Kernel fragt es dann vor JEDEM Wechsel
um Erlaubnis. Genau das macht jfbview, MiSTers Betrachter. Beendet wird
er von uns, aber **der Kernel setzt diese Betriebsart erst zurueck,
wenn der LETZTE Dateizeiger auf die Konsole zugeht** - und den hielten
wir noch, weil `_zurueck_auf_tty1()` VOR `tty.close()` stand.

Der Kernel fragte also einen toten Prozess um Erlaubnis und bekam
keine. Kein Wunder, dass kein zweiter, dritter oder spaeterer Versuch
geholfen hat: der Griff war in allen offen.

**Jetzt in dieser Reihenfolge:**

1. Betriebsart auf `VT_AUTO` stellen - solange wir den Griff noch
   haben, denn danach geht es nicht mehr.
2. Den Dateizeiger schliessen.
3. Dann umschalten (ohne Griff, also ueber `/dev/tty0`).
4. Und erst dann freigeben (Build 285 bleibt).

> **Lehre: wer eine fremde Betriebsart erbt, muss sie zuruecksetzen -
> und das geht nur, solange man den Griff noch hat.** Dieselbe Sorte
> Fehler wie in Build 282, nur umgekehrt: dort war der Konsolenwechsel
> zu FRUEH, hier zu SPAET.

**`_zurueck_auf_tty1()` musste dafuer ohne Dateizeiger auskommen** -
vorher stieg es bei `tty=None` sofort aus, und dann waere nach dem
Schliessen gar nichts mehr passiert.

**Und ein Befehl von mir war zu kurz.** `grep ... | tail -14` hat genau
die Zeile abgeschnitten, auf die es ankam: die drei F12-Versuche
belegen allein neun Zeilen. Zwei Runden Nachfragen gingen dafuer
drauf. Ein Diagnosebefehl, den man selbst nicht an echten Daten
ausprobiert hat, ist eine Vermutung mit Pipe.

### Nachtrag Build 285: wenn ein Zustand nicht zu reparieren ist, darf er nicht entstehen

**Drei Protokolle, drei Stufen - und erst das dritte hat die Sache
entschieden:**

```
281   EXIT-BILANZ: VT=3, tty1=TEXT, Griff=nein, ... (alles andere gut)
282   Exit (zuletzt): tty3 liegt vorne - zweiter Anlauf auf tty1
282   Exit (zuletzt): tty1 liess sich NICHT nach vorne bringen
```

**Der Wechsel wird VERWEIGERT.** Das kann der Kernel tun, wenn der
Besitzer der vorne liegenden Konsole den Wechsel abnicken muss
(`VT_SETMODE`/`VT_PROCESS`) und nicht antwortet. Und in genau diesem
Augenblick gehoert die Maschine wieder MiSTers Main - unmittelbar
davor steht im Protokoll:

```
Exit: load_core /media/fat/menu.rbf ueber /dev/MiSTer_cmd
Exit: MiSTer bei 98% - das Menue ist da
```

**Gegen eine Verweigerung kommt kein weiterer Versuch an.** Ein dritter
Anlauf, noch spaeter, mit noch mehr Geduld - das waere die vierte Runde
Nachfassen an derselben Stelle gewesen.

> **Lehre: wenn ein Zustand nicht mehr zu reparieren ist, darf er nicht
> entstehen.** Statt dem Wechsel nachzuhelfen, wird der Konsole die
> Gelegenheit genommen: **eine Konsole, die es nicht gibt, kann niemand
> nach vorne holen.**

Das ist dasselbe Muster wie Build 268. Dort war die Antwort auf "der
Login-Prozess frisst die Tasten des Betrachters" nicht, ihm die Tasten
wieder abzujagen, sondern dem Betrachter eine EIGENE Konsole zu geben.
Zweimal dieselbe Form: nicht gegen einen fremden Besitzer ankaempfen,
sondern die Ueberschneidung aufloesen.

**Freigegeben wird jetzt an zwei Stellen** (dieselbe Methode, kein
zweiter Weg):

- **sobald die Anleitung zu ist** - nicht erst beim Beenden. Solange
  tty3 existiert, kann MiSTer sie sich jederzeit nehmen.
- **beim Beenden VOR dem F12** - gleich darauf laedt MiSTer seinen
  Menue-Core neu und greift sich eine Konsole. Was es nicht gibt, kann
  es nicht nehmen.

Der Versuch aus Build 282 am Ende des Ausstiegs **bleibt als Netz**,
falls der fruehe Versuch nicht griff. Freigeben geht nur bei einer
Konsole, die nicht vorne liegt, also wird gar nicht erst versucht,
wenn tty1 nicht vorne ist - und ein Misslingen ist eine Auskunft
("benutzt sie noch jemand?"), kein Fehler.

**Zwei meiner Pruefungen waren falsch, nicht der Code:** eine suchte
einen Text, der im Quelltext ueber zwei Zeilen umbrochen ist - ein Test,
der an einem Zeilenumbruch scheitert, prueft die Formatierung. Die
andere suchte das Netz im Rumpf von `_beenden`, wo nur der AUFRUF
steht. Beide pruefen jetzt die Sache.

**Und eine Falle, die ich selbst gebaut habe:** die Builds 283 und 284
waren reine Dokumentations-Pakete ohne `frontend.py`. Wer 282
uebersprungen hat, bekam die Behebung nie - und 283/284 konnten sie
auch nicht nachliefern, weil sie die Datei gar nicht enthielten. Vier
Pakete hintereinander, von denen zwei kein Programm enthalten, gehoeren
dazugesagt.

### Nachtrag Build 284: ein Menuepunkt ist nicht dasselbe wie eine Funktion

> „Hast du auch die Features bedacht, obs ect, was es noch so alles
> kann?"

**Berechtigt, und ich hatte es nicht bedacht.** Build 283 hat das
MENUE aufgezaehlt - vollstaendig, mit Gegenprobe, und trotzdem an der
Frage vorbei. Denn das OBS-Overlay steht im Menue als EINE Zeile:

```
Stream-Overlay: an -> ausschalten
```

Was es ist, dass dahinter ein Webserver laeuft, dass man in OBS eine
**Browserquelle** eintragen muss und keine Fensteraufnahme, unter
welcher Adresse - davon stand nichts darin. Dasselbe gilt fuer
Zaparoo, den ROM-Waechter, das Erfolgssystem, Zaparoo, das Tagebuch.

> **Lehre: eine Liste der Bedienelemente ist keine Liste der
> Funktionen.** Wer "alles" will, will beides - und die Gegenprobe aus
> 283 hat das nicht gemerkt, weil sie nur prueft, dass die MENUE-Liste
> stimmt. Eine Pruefung kann nur falsch werden an dem, was sie
> ueberhaupt ansieht.

**Die Quelle ist diesmal der Beschreibungstext der Module selbst** -
geschrieben von dem, der sie gebaut hat, und damit naeher an der
Wahrheit als alles, was ich hinterher formuliere. Genommen wird der
erste Satz; zwei Module laufen ohne Punkt in eine Codeliste weiter
(`cores`, `art`) und werden vor der ersten Grossbuchstaben-Kopfzeile
abgeschnitten.

**`stream_server.py` hatte gar keinen** - dort stand "(ohne
Beschreibung)". Ein unbenanntes Modul ist in einer Funktionsliste eine
Luecke, also hat es jetzt einen; der ausfuehrliche Erklaerblock
darueber bleibt unveraendert.

**DIE EINTEILUNG IST FEST UND NICHT GERATEN.** Ob ein Modul eine
Funktion fuer den Nutzer ist oder Innenleben, steht nicht im Namen.
`INNENLEBEN` ist deshalb eine ausgeschriebene Menge im Erzeuger - und
der Test prueft, dass **jedes** Modul in genau einer Haelfte landet.
Ein neues Modul macht die Suite rot, bis jemand entscheidet, wohin es
gehoert. Das ist Absicht: eine Liste, aus der neue Funktionen lautlos
herausfallen, waere genau die, die nicht gewollt war.

**Port und Adressen kommen aus dem Quelltext**, nicht aus dem
Gedaechtnis: `STREAM_PORT` aus `frontend.py`, die zehn Pfade aus den
Vergleichen in `stream_server.py`. Eine Dokumentation, die einen Port
NENNT, muss ihn vom Code haben - sonst schickt sie jemanden auf eine
falsche Adresse. Der Test prueft zusaetzlich, dass **jeder** gefundene
Pfad in der Tabelle erklaert ist; ein Pfad ohne Erklaerung ist eine
Zeile, die man nachschlagen muss.

### Nachtrag Build 283: eine Liste, die sich selbst prueft

> „dann haette ich einmal gerne eine liste mit allen funktionen und
> einstellmoeglichkeiten was das frontend alles kann! wirklich alles!
> fehlerfrei!"

**„Fehlerfrei" war die Bedingung, und sie entscheidet die Bauart.** Von
Hand geschrieben waere die Liste am Tag ihrer Fertigstellung schon
knapp daneben und drei Builds spaeter falsch - lautlos, denn eine
Dokumentation beschwert sich nicht. Das Frontend hat 647 Textbausteine,
davon 147 fuer das Systemmenue, dazu 110 Einstellungsfunktionen und 51
Dateien unter `/media/fat/frontend`.

**Also erzeugt, aus dem laufenden Code:**

- Das **Systemmenue** kommt vom ECHTEN Erzeuger,
  `fe.menu.system_items()` - also von genau dem, der im Betrieb die
  Eintraege baut. Nicht nachgebaut, nicht abgeschrieben. Das ist
  derselbe Grundsatz, der in Build 260 teuer war: zwei Wege zu
  derselben Auskunft laufen auseinander.
- **Kontextmenue, Tasten, Schalterdateien, Aufruf-Optionen** sind aus
  dem Quelltext gelesen.
- Die **eingebaute Hilfe** ist selbst eine Funktionsliste und wird
  mitgenommen.

**DIE GEGENPROBE GEHT IN BEIDE RICHTUNGEN**, und das ist der Teil, der
die Liste traegt:

1. Jeder Eintrag, den der Erzeuger liefert, muss in der Liste stehen -
   sonst fehlt etwas.
2. Jede Menuezeile der Liste muss vom Erzeuger kommen - sonst steht
   etwas drin, das es nicht gibt, und **das ist schlimmer als eine
   Luecke, weil man danach sucht.**

Geht eines davon nicht auf, bricht das Werkzeug ab und schreibt keine
Datei. Und `tools/test_funktionsliste.py` laesst denselben Lauf in der
Suite mitlaufen: wer einen Menuepunkt hinzufuegt und die Liste nicht
neu erzeugt, bekommt eine rote Suite statt einer stillen
Falschaussage.

**Drei Dinge hat das Bauen selbst korrigiert**, und alle drei waren
Heuristiken, die am falschen Ort angewendet wurden:

- Die erste Fassung der zweiten Richtung meldete **24 richtige Zeilen
  als ueberfluessig** - sie durchsuchte das ganze Dokument, und
  Schalterdateien stehen in derselben Schreibweise wie Menuepunkte.
  Eine Gegenprobe mit Falschalarm wird abgeschaltet und ist dann
  keine mehr. Jetzt gilt die zweite Richtung nur im Menue-Abschnitt.
- Schalter und Wertdateien zu trennen ist keine Kosmetik: bei einem
  **Schalter** zaehlt, OB die Datei da ist, bei einem **Wert** steht er
  DRIN. Wer einen Wert von Hand anlegt, erzeugt eine leere Datei -
  einen Zustand, den das Menue nie herstellt. Die Unterscheidung
  braucht die Konstante, nicht die Zeile: im ersten Lauf fanden sich
  **null** Schalter, weil die Pfade in Konstanten stehen und woanders
  benutzt werden.
- Und fuenf weitere rutschten in die falsche Spalte, weil ihre
  Konstante ueber eine Fortsetzungszeile (`= \\`) geschrieben ist.

**Was die Liste ueber sich selbst sagt**, steht ebenfalls als Pruefung
da: dass sie erzeugt ist, wie man sie neu erzeugt, welcher Teil vom
Zustand des Geraets abhaengt (bei eingerichteten RetroAchievements
stehen dort mehr Eintraege, und dieses Werkzeug laeuft nicht auf dem
MiSTer) - und was NICHT darin steht. Cores, Scripts und Spiele kommen
von der Karte; eine Liste, die das verschweigt, verspricht zu viel.

**Die PDF kommt aus derselben Quelle** wie die Markdown-Fassung
(`docs/PDF_ERZEUGEN.md`, fuenfter Fall). Zwei Fassungen aus einer
Quelle koennen nicht auseinanderlaufen - und genau davor warnt dieselbe
Datei schon fuer die vier Handbuch-PDFs.

### Nachtrag Build 282: die Bilanz hat in einer Zeile geliefert

**Build 281 hat nichts behoben und die Frage beantwortet:**

```
EXIT-BILANZ: VT=3, tty1=TEXT, Eingaben offen=0, Griff=nein,
             Vorauslader=beendet, Framebuffer=zu
```

**Fuenf von sechs Posten in Ordnung.** Kein liegengebliebener Griff,
keine Textkonsole im Grafikmodus, kein weiterlaufender Vorauslader,
kein offener Bildspeicher - und die Konsole liegt am **Ende** des
Ausstiegs immer noch auf tty3.

Das ist der Befund, auf den es ankommt, denn Build 278 stellt sie
**ganz oben in `_beenden()`** zurueck. Dazwischen liegen
`fb.close()`, das F12 und das Beenden der Kinder. Entweder hat der
erste Anlauf nicht gegriffen, oder etwas holt tty3 danach wieder nach
vorne.

> **Und das muss ich nicht wissen.** Der Ausstieg hat eine LETZTE
> Gelegenheit, und die gehoert dem Zustand, den MiSTer danach braucht.
> **Lehre: wer etwas zurueckgibt, gibt es als Letztes zurueck -
> alles dazwischen kann es wieder nehmen.**

Das ist dieselbe Ueberlegung wie bei Build 165 (der Framebuffer muss
VOR dem F12 frei sein) und 163 (der Griff auf die Eingaben frueh
loesen), nur am anderen Ende: manche Dinge gehoeren nach vorne,
manche nach hinten, und die Konsole gehoert nach hinten.

**Der erste Anlauf bleibt stehen.** Falls MiSTer den Zustand schon vor
dem F12 braucht, ist er dort richtig; der zweite ist das Netz. Und das
Ergebnis steht jetzt in der Bilanz direkt darunter - der Versuch
protokolliert sich selbst.

**Dazu wird die Anleitungs-Konsole freigegeben** (`VT_DISALLOCATE`),
und zwar erst, wenn tty1 nachweislich vorne liegt: freigeben geht nur
bei einer Konsole, die nicht vorne liegt, sonst scheitert es mit
EBUSY. Misslingt es, ist das kein Fehler, sondern eine Auskunft
("benutzt sie noch jemand?") - und genau die waere beim naechsten Mal
der naechste Faden.

**Was dieser Build NICHT behauptet:** dass damit die Ursache gefunden
ist. Gefunden ist der ZUSTAND. Ob der erste Anlauf scheitert oder
jemand zurueckschaltet, sagen beim naechsten Durchgang die beiden
Zeilen "Exit:" und "Exit (zuletzt):" - und wenn tty1 am Ende vorne
liegt und Scripts trotzdem nicht starten, liegt es nicht an unserem
Aufraeumen. Dann ist die Bilanz sechsmal gruen, und das ist auch eine
Antwort.

### Nachtrag Build 281: kein vierter Versuch ins Blaue

> „das einzige was nicht geht ist wenn ich aus dem frontend raus gehe
> also komplett verlasse und dann im osd menü ein script starten will
> geht garnichts mehr dann muss ich denn mister neu starten!"

**Build 278 hat EINE Ursache gefunden und behoben** - die Konsole lag
noch auf tty3, und das war kein Fehlalarm: der Befund stand in seinem
eigenen `cat /sys/class/tty/tty0/active`. **Es war nur nicht die
letzte.**

**An dieser Stelle habe ich heute dreimal geraten.** Erst der
Speicher (267), dann der Kernel (die zuruckgezogene
15-Prozent-Behauptung), dann der Konsolenwechsel (278, richtig aber
unvollstaendig). Dazu drei Builds in Folge, in denen ich eine eigene
Behebung nachbessern musste (276 -> 277, 278 -> 280).

Der gemeinsame Zug ist nicht fehlendes Wissen. Es ist, dass ich **in
einen Zustand hineingeraten habe, den ich nicht sehen kann** - und dann
die wahrscheinlichste Erklaerung genommen habe, statt erst
hinzusehen.

> **Lehre: wo man dreimal geraten hat, baut man eine Anzeige und
> keinen vierten Versuch.** Das Gegenstueck steht im Nachtrag zu 270
> (eine Zahl ohne Richtung kostet einen Muenzwurf) und zu 273 (ein
> Messpunkt, der heute nichts findet, ist nicht umsonst - der
> Hausarbeits-Zaehler lag Monate still und hat dann in einer Zeile
> einen Build entschieden).

**Die `EXIT-BILANZ` nennt genau die Dinge, die wir uns vom System
geholt haben, und in welchem Zustand wir sie zurueckgeben:**

```
EXIT-BILANZ: VT=1, tty1=TEXT, Eingaben offen=3, Griff=nein,
             Vorauslader=beendet, Framebuffer=zu
EXIT-BILANZ: zu lesen als - VT muss 1 sein, tty1 muss TEXT sein,
             Griff muss nein sein. Weicht eines ab, kann MiSTer von
             seinem OSD aus keine Scripts starten.
```

Jeder Posten hat eine Begruendung, und jede steht als Pruefung da:

- **VT** - liegt nicht tty1 vorne, sieht niemand das Script (278).
- **tty1** - steht die Konsole im Grafikmodus, zeigt sie keinen Text
  (279).
- **Griff** - ein liegengebliebener Griff auf die Eingaben war der
  Fehler aus Build 163, und er sieht von aussen genauso aus wie diese
  Meldung.
- **Vorauslader** - ein eigener Prozess seit Build 102; laeuft er
  weiter, schreibt noch jemand von uns auf die Karte.
- **Framebuffer** - ein offener Bildspeicher liegt ueber MiSTers Bild
  (165).

**Drei Eigenschaften, die eine Bilanz haben muss**, und alle drei sind
geprueft: sie laeuft als LETZTES (sonst berichtet sie einen Zustand,
der noch nicht der endgueltige ist), jeder Posten ist einzeln
abgesichert (sie darf den Ausstieg unter keinen Umstaenden aufhalten),
und sie FRAGT ab statt zu setzen - `KDGETMODE`, nicht `KDSETMODE`. Eine
Bilanz, die den Zustand aendert, den sie meldet, ist keine Bilanz.

### Nachtrag Build 280: ein blockierender Aufruf im Aufraeumweg

> „wenn ich jetzt die anleitung schliessen will reagiert nichts mehr!
> das ging vorher!" - „nachdem ich build 278 installiert hab"

**Build 278 enthielt genau eine Quelldatei, und der Fehler stand in
meiner neuen Funktion.** `_vt_erzwingen()` rief `VT_WAITACTIVE`. Dieser
ioctl **wartet**, bis die Konsole vorne liegt - unbegrenzt. Verweigert
der Besitzer der alten Konsole den Wechsel, und ein Programm im
Grafikmodus darf das, kommt er nie zurueck. Das Frontend stand mitten
im Aufraeumen, nachdem der Betrachter beendet war.

Der Tastendruck zum Schliessen hat also funktioniert. Danach kam
nichts mehr.

> **Lehre: ein blockierender Aufruf im Aufraeumweg ist ein Haenger mit
> Anlauf.** Build 247 hat genau das fuer den Zeichenweg gelernt
> („ein blockierender Aufruf und drei Posten"), und die Lehre stand
> schon im Protokoll. Beim Aufraeumweg habe ich sie nicht angewendet -
> obwohl dort seit Build 163 ein ganzer Wachhund existiert, WEIL
> Aufraeumen haengen kann.

**Gewartet wird jetzt selbst**, in Schritten von 20 ms und mit einer
harten Grenze von einer Sekunde, ueber die Auskunft des Kernels
(`/sys/class/tty/tty0/active`). Ein Wechsel, der nicht stattfindet,
kostet damit eine Sekunde und eine Zeile im Protokoll - und nicht das
Geraet. `VT_ACTIVATE` bleibt, das wartet nicht.

**Der Pruefstand fasst keine echte Konsole mehr an.** Der erste Entwurf
dieses Tests lief in `/dev/tty0` des Entwicklungsrechners und blieb
dort zwei Minuten haengen - also genau derselbe Fehler, einen Stock
hoeher. Pfad und Datei sind jetzt Konstanten (`TTY0_PFAD`,
`AKTIVE_VT_DATEI`), und der Test zeigt auf eigene Dateien. Geprueft
wird: `self.VT_WAITACTIVE` kommt im Rumpf nicht vor, es gibt eine
benannte Frist, ein misslungener Wechsel kehrt in unter zwei Sekunden
zurueck, und ein schon erreichtes Ziel kostet nichts.

**Dazu eine zweite Einengung, von der ich NICHT behaupte, dass sie
dieser Fehler war.** Build 277 leert die Eingabe-Warteschlange, damit
ein Loslassen nicht hinter einer faelligen Wiederholung liegenbleibt -
und tat das IMMER. `_anleitung_pult()` macht aber alle 20 ms einen
Blick ohne Warten (`read_action(timeout=0)`), und ein solcher Blick hat
per Bauart genau eine Runde. Wer sie aufs Leeren verwendet, hat nicht
nachgesehen. Besonders heikel bei seinem Pad: sein dmesg zeigt ein
ZWEITES Eingabegeraet,

```
input: Nintendo Co., Ltd. Pro Controller (IMU) as ...
```

dessen Lagesensoren dauernd senden, ohne dass eines davon eine Aktion
ist. Geleert wird jetzt nur noch, wenn eine Wiederholung aussteht und
der Aufruf nicht ein Blick ohne Warten ist.

> **Lehre: eine Behebung gehoert in den Fall, den sie behebt.** Build
> 277 war richtig und an der falschen Stelle allgemein.

### Nachtrag Build 279: alle bisherigen Mittel waren Bitten

**Zum vierten Mal dieselbe Meldung:**

> „was mir immer noch auffällt das nach ein paar sekunden mit dem neuen
> kernel immer nochmal der login prompt aufblitzt"

**Und zum vierten Mal haette ich nachsehen koennen, was wir dagegen
schon haben.** Die Liste der Gegenmittel ist lang: Cursor aus (158),
Abdunklung aus und kein VESA-Abschalten (160), die Kopfzeilen
regelmaessig neu schreiben (199), der Rueckleser als Wache (157), die
Konsole stillhalten (266). Sie haben eine Gemeinsamkeit:

> **Es sind alles BITTEN.** Wir sagen der Textkonsole, was sie tun
> soll, und sehen hinterher nach, ob sie sich daran gehalten hat. Der
> Rueckleser ist genau deshalb entstanden.

**Das Mittel, das keine Bitte ist, lag die ganze Zeit im eigenen
Quelltext.** `_auf_konsole()` legt die Konsole seit Build 263 in den
Grafikmodus, bevor der Anleitungs-Betrachter malt - mit diesem
Kommentar daneben:

```
"_auf_konsole: Textkonsole im Grafikmodus - der Login-Gruss kann
 nicht mehr ins Bild schreiben"
```

Dort hat es funktioniert. **Fuer den eigenen Bildschirm haben wir es
nie gemacht.** Das ist dasselbe Muster wie in Build 273 (ein Zaehler
aus dem Jahr davor hatte die Antwort schon) und 275 (die Aufteilung lag
im Protokoll): dreimal hintereinander lag das, was ich bauen wollte,
bereits im Projekt - nur an einer anderen Stelle.

**Der Grafikmodus nimmt der Konsole die Moeglichkeit**, auf tty1 zu
zeichnen. Kein Aufwachen, kein Neuzeichnen, kein Login-Gruss. Und der
Rueckleser bleibt als Wache stehen: wenn danach weiter „Dauerwache, N
Bildpunkte" im Protokoll steht, war es etwas anderes, und wir wissen es
ohne Rueckfrage.

**DAS RISIKO IST BENANNT UND EINGEHEGT.** Bleibt der Grafikmodus
stehen, zeigt tty1 keinen Text mehr - ein Script aus MiSTers OSD liefe
unsichtbar, also genau der Fehler aus Build 278, eine Ebene tiefer.
Deshalb:

- **Drei Rueckstellungen**, und keine deckt die der anderen mit ab: der
  normale Ausstieg (`_beenden`, vor `fb.close()`), der harte Abbruch
  (der Wachhund endet per `os._exit()`, dort laeuft `_beenden` nie) und
  das `finally` in `main()` fuer einen Absturz mitten im Betrieb.
- **Bei der Uebergabe an ein fremdes Programm geht er aus** und danach
  wieder an - und das Wiederherstellen kommt NACH dem
  Konsolenwechsel, sonst legten wir die Konsole still, die noch
  jemand anderem gehoert.
- **Ein Schalter als Notbremse**
  (`/media/fat/frontend/textkonsole_grafik_aus`). Eine Datei und kein
  Menuepunkt, weil der Fall, in dem man ihn braucht, der ist, dass der
  Bildschirm schwarz bleibt - dann kommt niemand ins Menue.
- **Misslingt das Zurueckstellen, nennt das Protokoll die Folge im
  Klartext** und gleich den Dateinamen des Schalters dazu. Ein stilles
  Scheitern hat denselben Fehler in Build 278 wochenlang verdeckt.

**Zwei Feinheiten in den Zustaenden**, und beide stehen als Pruefung
da: scheitert das ANschalten, gilt der Modus als aus (eine Behauptung
ueber einen Zustand, den wir nicht herstellen konnten, waere schlimmer
als kein Versuch); scheitert das ZURUECKstellen, bleibt der Merker
stehen, damit ein spaeterer Versuch es noch einmal probiert.

**Die Naht fuer den Test** (`_kdsetmode`) fasst Pfad und ioctl
zusammen, damit der Erfolgsfall ohne echte Konsole pruefbar ist. Dazu
die Gegenprobe, dass der echte Weg auf einer gewoehnlichen Datei
fehlschlaegt - sonst waere `_kdsetmode` nur ein Merker, und der Test
pruefte sich selbst (die Lehre aus Build 271 und 274).

### Nachtrag Build 278: ein ioctl, der nicht wirft, ist kein Beweis

**Die Meldung klang nach einem Raetsel:**

> „wenn das frontend länger läuft und ich beende es und gehe ins osd
> zurück und möchte dann aus dem osd ein script ausführen zum beispiel
> frontend_install.sh oder sonst eins passiert nichts mehr, mister muss
> ich dann einmal kalt neustarten"

**Die Diagnose war eine Zeile:**

```
# cat /sys/class/tty/tty0/active
tty3
```

tty3 ist **unsere** Anleitungs-Konsole (`ANLEITUNG_VT`). Sie lag noch
vorne, waehrend das Frontend lief. MiSTers Scripts laufen auf tty1 -
sie starten also, aber niemand sieht und bedient sie. Von aussen ist
das nicht von „haengt" zu unterscheiden.

**Und es war still.** `_zurueck_auf_tty1()` ruft `VT_ACTIVATE` und
`VT_WAITACTIVE` auf dem Griff der eigenen Konsole und protokolliert nur
den Fehlerfall. Geworfen hat nichts. Dass nichts geworfen hat, heisst
aber nicht, dass der Wechsel stattgefunden hat.

> **Lehre: angefordert ist nicht angekommen** - dieselbe, die Build 169
> fuer das F12 und Build 184 fuer das F9 gekostet hat. Beide Male war
> die Behebung, hinterher NACHZUSEHEN. Dass ich diese Lehre beim
> Konsolenwechsel nicht angewendet habe, obwohl `_f12_bis_das_osd_
> kommt()` dreissig Zeilen weiter genau das tut, ist der eigentliche
> Fehler.

**Drei Dinge jetzt:**

- **`_aktive_vt()` fragt den Kernel**, statt zu glauben, was wir
  angefordert haben.
- **Ein ZWEITER Weg**, nicht derselbe zweimal: der erste Aufruf geht an
  den Griff der eigenen Konsole, `_vt_erzwingen()` an `/dev/tty0` -
  also an „die Konsole, die gerade vorne ist". Ein Wiederholen auf
  demselben Griff haette nichts gebracht.
- **Der Ausstieg stellt es in jedem Fall richtig**, vor dem F12 (nach
  dem F12 wird die Konsole nicht mehr angefasst, Build 166). Das ist
  die letzte Stelle, an der wir es koennen - danach gehoert die
  Maschine MiSTer. Dieselbe Begruendung wie beim Griff auf die
  Eingaben (Build 163): was wir uns geholt haben, geben wir zurueck,
  und zwar nachweislich.

Misslingt es trotzdem, steht es im Protokoll - mit der Folge im
Klartext („MiSTer kann von seinem OSD aus keine Scripts starten").
Ein stilles Scheitern hat diesen Fehler ueberhaupt erst so lange
unentdeckt gelassen.

**Der Verhaltenstest** zeigt auf eine untergeschobene Datei statt auf
`/sys` und laesst den ersten ioctl absichtlich scheitern (ENOTTY auf
eine gewoehnliche Datei) - das ist genau der Fall „angefordert, nicht
angekommen". Danach muss der zweite Weg kommen. Dazu die Gegenprobe:
liegt tty1 schon vorne, wird **nichts** erzwungen; auf einem gesunden
Geraet soll kein ueberfluessiger Konsolenwechsel passieren.

### Nachtrag Build 277: die Zusage, die ich in 276 gebrochen habe

**Die Rueckmeldung kam mit demselben Protokoll, das die Behebung
belegte:**

> „läuft deutlich schneller, aber wenn ich nach unten gedrückt halte und
> dann nach 2-3 sekunden los lasse scrollt er von alleine weiter bis ich
> eine andere richtung drücke"

```
LATENZ-AUFTEILUNG: zu spaet dran 4 ms, Arbeit 37 ms je Schritt (2897 x ...)
```

**Beides stimmt gleichzeitig.** „Zu spaet dran" ist von 231 ms auf 4 ms
gefallen - und der Zaehler sagt, dass der Dauerstrom echt war (2897
Durchlaesse). Nur habe ich dafuer die Zusage gebrochen, auf der die
alte Regel beruhte: **ein Loslassen darf nie hinter einer Wiederholung
verloren gehen.**

**Der Fehler ist eine Zeile Arithmetik, die ich nicht gemacht habe.**
Jede Runde liest **EIN** Ereignis je Geraet. Build 276 bog ab, sobald
got_event gesetzt war. Ein Tastendruck liefert aber ein Buendel:

```
EV_MSC (Scancode)  EV_KEY (value=0, DAS LOSLASSEN)  EV_SYN
```

Wer nach dem ersten abbiegt, laesst die anderen liegen - und damit
`held` stehen. Die Liste scrollt weiter, bis eine andere Richtung
`_hold()` ueberschreibt. Genau das hat er beschrieben.

**Behoben, indem beides gilt:** die Warteschlange wird mit
`select(timeout=0)` vollstaendig geleert (die Geraete sind blockierend
geoeffnet, ein Leseversuch auf Verdacht wuerde haengen), und **erst
danach** kommt die Wiederholung dran. Dann kann kein Loslassen mehr
dahinterliegen. Gegen einen Strom, der nie abreisst, steht
`LEEREN_MAX = 64` - weit mehr als jedes Buendel.

**Der Test, der in 276 gefehlt hat**, steht jetzt in
`tools/test_input_repeat.py`: vier Ereignisse in eine Pipe, das
Loslassen an letzter Stelle, Wiederholung faellig - danach darf nichts
mehr gehalten sein. Gegengeprueft mit `LEEREN_MAX = 1`, also mit dem
Verhalten von 276: dort bleibt gehalten, und der Schritt kommt. Der
Test faengt den Fehler also wirklich.

> **Lehre: wer eine Regel aufweicht, muss ihre Begruendung
> nachrechnen.** Die Begruendung stand als Kommentar direkt daneben
> („Geraete-Events haben IMMER Vorrang vor Halte-Wiederholungen, damit
> ein Loslassen nie verloren geht"). Ich habe sie gelesen, zitiert -
> und dann nicht geprueft, ob mein „schlimmster Fall ist EIN Schritt
> zuviel" ueberhaupt stimmt. Er stimmte nicht.

### Nachtrag Build 276: der Stillstand, der keiner war

**Die Meldung:** „das Scrollen bei gedrueckter Taste ist totaler Mist,
lagt ohne Ende und stockt". Dazu sein Protokoll:

```
LATENZ-BILANZ: 49 Schritte, Mittel 291 ms, schlechtester 1157 ms (down)
```

**Und keine einzige RUCKLER-Zeile.** Genau dieses Paar ist der Befund:
291 ms von „Termin" bis „Bild steht", aber Verarbeitung und Zeichnen
unter der Schwelle von 80 ms. Wir waren nicht beschaeftigt - wir waren
nicht abrufbar.

**Die Messung war an der Stelle blind, an der die Zeit lag.** `_busy`
rechnet das Fenster `_rt1 -> _rt2` ausdruecklich heraus, mit der
Begruendung „dessen Wartezeit ist normal und kein Ruckler" - und genau
dort, in `next_action()`, liegt der Leerlaufzweig. Das ist dieselbe
Sorte Luecke wie in Abschnitt K vor Build 270, nur umgekehrt: nicht ein
unbenannter Posten, sondern ein absichtlich ausgeschlossener.

**Gesehen hat der Nutzer es trotzdem, und er hat es genau beschrieben:**

> „galerie ansicht hauptseite wenn ich dort nach links oder rechts
> gedrueckt halte ziehen die sysart nach als wenn die nachgeladen
> werden"

Das IST der Nachlader. Er laeuft zwischen zwei Schritten.

**Die Rueckkopplung:**

```
Schritt kommt spaet  ->  Abstand > 150 ms  ->  gilt als "Stillstand"
->  Nachlader, Warmlauf, Laufschrift, Puls laufen los
->  der naechste Schritt kommt noch spaeter  ->  von vorn
```

`_nav_active()` hing allein an der Uhr: letzte Eingabe weniger als
`FAST_SCROLL_WINDOW` (150 ms) her. Diese Annahme ist richtig, solange
die Schritte schneller als 150 ms kommen - und sie kippt genau dann,
wenn es ohnehin schon klemmt. Ein Schutz, der bei Ueberlast als erster
aufgibt, macht die Ueberlast groesser.

**Die Abhilfe braucht keine Uhr:** solange die Taste physisch gedrueckt
ist (`self.inp.held`), ist kein Stillstand - egal wie lange der letzte
Schritt gebraucht hat. Dieselbe Auskunft, die `_hausarbeit_jetzt()`
seit Build 273 benutzt, also kein zweiter Weg zu derselben Frage.
Dasselbe gilt fuer `_scroll_serie_aktiv()`: dort schaltete sich mitten
im Halten der Cover-Aufschub ab, das naechste Cover wurde in voller
Groesse gerechnet - und damit war der Schritt danach noch spaeter.

**Warum Build 273 das nicht erwischt hat.** 273 hat die Hausarbeit aus
dem ZEICHNEN genommen, und deshalb meldet `haus` seither 0. Die
Hausarbeit im LEERLAUFZWEIG ist ein zweiter Satz derselben Sorte Arbeit
an einer zweiten Stelle, und die hat damals niemand angesehen.

> **Lehre: wenn eine Behebung die gemeldete Zahl auf null bringt und
> das Gefuehl bleibt, ist es eine zweite Stelle und nicht dieselbe.**

**Und die Frage wird jetzt an EINER Stelle beantwortet.** Der
Leerlaufzweig rechnete das Fenster ein zweites Mal selbst nach
(`nav_active = (time.monotonic() - self._last_input_time < ...)`).
Zwei Kopien derselben Regel sind der Grund, warum diese eine Stelle so
lange uebersehen wurde.

**Dazu eine neue Zeile, damit das naechste Mal kein Lesen von Quelltext
nötig ist:**

```
LATENZ-AUFTEILUNG: zu spaet dran 231 ms, Arbeit 60 ms je Schritt (0 x ...)
```

„Zu spaet dran" und „Arbeit" verlangen entgegengesetzte Behebungen -
die eine fuehrt in den Eingabe- und Leerlaufweg, die andere ins
Zeichnen. Beide Zeitstempel lagen ohnehin vor; die Zeile kostet keine
zusaetzliche Uhrabfrage.

**Eine Haertung dazu, ohne Beweis als Ursache.** `read_action()` hat
die Warteschlange bevorzugt („erst leeren, dann Repeat"). Eine
gehaltene Taste erzeugt aber Ereignisse, die keine Aktion sind - die
Auto-Wiederholung der Tastatur (value==2, bewusst verworfen), EV_MSC,
EV_SYN, bei einem Pad die unveraenderten Achsen. Jedes davon schickte
die Schleife zurueck an den Anfang, ohne den faelligen Schritt
auszuliefern. Bei einem lueckenlosen Strom haelt das die Wiederholung
beliebig lange auf. **Ob das auf dem Geraet tatsaechlich passiert, ist
offen** - der Zaehler `repeat_durchgelassen` in der neuen Zeile sagt
es beim naechsten Protokoll. Behoben ist es trotzdem, weil es nichts
kostet: ein faelliger Schritt wird jetzt ausgeliefert, und das
Loslassen liegt beim naechsten Durchlauf unveraendert in der
Warteschlange.

### Nachtrag Build 276 (zweiter Teil): meine eigene Rechnung war falsch

**Build 275 hat „davon ..." als UNTERposten gerechnet** - also als in
der Zeile darueber schon enthalten. Der erste Bericht vom Geraet hat
das in drei Zeilen widerlegt:

```
   Framebuffer und Eingaben offen               85 ms     3 %
        Metadaten-Vorwaermer angestossen       815 ms    28 %
   Summe der Oberposten                        226 ms     8 %
   nicht zugeordnet                           2682 ms   <- hier fehlt eine Marke
```

815 ms koennen nicht in 85 ms stecken. `_startmarke()` rechnet „jetzt
minus letzte Marke" und setzt die letzte Marke neu - die Stuecke liegen
**lueckenlos hintereinander und schneiden sich nie**. „davon" ist eine
Benennung, die sagt, zu welchem Abschnitt ein Schritt gehoert; eine
Verschachtelung der ZEIT ist es nicht. Ich habe die Namenskonvention
fuer eine Struktur gehalten.

> **Lehre: eine Gegenprobe prueft die Rechnung, nicht die Annahme, auf
> der sie steht.** Sie hat hier korrekt „es geht nicht auf" gemeldet -
> und wer nur die Zahl liest, haette aus „nicht zugeordnet 2682 ms"
> geschlossen, der Start bestehe fast nur aus Unbekanntem.

**Zwei echte Funde sind dabei herausgefallen, beide aus Build 158:**

- **815 ms standen auf dem falschen Namen.** Die Marke „davon
  Metadaten-Vorwaermer angestossen" stand VOR der Marke „Musik,
  RA-Abruf angestossen" - und weil jede Marke die Zeit seit der vorigen
  misst, trug die erste alles, was dazwischenlag, und die zweite stand
  bei 2 ms. Reihenfolge getauscht.
- **Der Musikstart hatte gar keine Marke.** `music.tick()` lief nach
  dem Dichtmachen der Liste. Das sind die 850 ms, die der Gegenprobe
  gefehlt haben - und wenn es wirklich eine Dreiviertelsekunde ist, ist
  es der groesste Einzelposten des Starts.

**Drei Tests sind an meinen eigenen Aenderungen rot geworden** - und
alle drei hingen an einer Textposition statt an einer Zusage
(`test_vorwaermen` an der Position einer Messmarke,
`test_kategorie_warmlauf` an der ausgeschriebenen Zeitrechnung,
`test_latenz` an der Argumentliste eines Aufrufs). Dieselbe Falle hat
Build 267, 272 und 275 je einen Anlauf gekostet. Alle drei pruefen
jetzt die Sache.

### Nachtrag Build 275: die Aufteilung lag schon da, nur am falschen Ort

**Die Frage war „kann der Startvorgang schneller werden?", und
Abschnitt A des Benchs sagte dazu eine Zahl:**

```
   Start bis Kategorien bereit                2998 ms
```

Eine Zahl ohne Aufteilung schickt einen an die falsche Stelle - das war
schon die Lehre aus Build 270 (die ungeklaerten Millisekunden in
Abschnitt K). Also dieselbe Behandlung: aufteilen, dann den groessten
Posten angehen.

**Nur: diesmal musste die Aufteilung nicht gebaut werden.** Fuenfzehn
`_startmarke()`-Aufrufe liegen im Startweg, seit **Build 158**, mit
genau dieser Begruendung im Quelltext („der Scan ist der groesste
Einzelposten des Starts ... ohne getrennte Zahl weiss man nicht,
welchen Fall man gerade misst"). Geschrieben wurden sie ins
**Protokoll** - also dorthin, wo man sie nur findet, wenn man weiss,
dass es sie gibt. Im Bericht, der verglichen und verschickt wird, stand
sie nicht.

Das ist der Zwillingsbruder des Befunds aus Build 273: dort hatte ein
Zaehler aus dem Jahr davor die Antwort schon fertig. **Zweimal
hintereinander war die Messung, die ich bauen wollte, bereits
vorhanden** - und zweimal lag sie an einer Stelle, an der niemand
hinsieht. Fuer die Messstellen heisst das: wer eine Zahl ermittelt,
muss sie auch dorthin bringen, wo sie gelesen wird.

**Zwei Dinge, die die Aufteilung richtig machen muessen:**

- **„davon ..." ist ein UNTERposten** (so heissen sie im Quelltext seit
  158) und in der Zeile darueber bereits enthalten. Mitgezaehlt waere
  die Summe doppelt, also werden sie eingerueckt.
- **Nur der erste Aufbau zaehlt.** `build_categories()` laeuft spaeter
  wieder (RA-Daten, Neueinlesen), und dann sind die Marken keine
  STARTzeiten mehr. Die Liste wird am Startende dicht gemacht
  (`_startposten_fertig`, `_startposten = None`); spaetere Aufbauten
  stehen weiterhin im Protokoll, wo sie hingehoeren.

**Und eine Gegenprobe auf die eigene Rechnung:** die Summe der
Oberposten muss die Startdauer ergeben. Geht sie nicht auf, steht
`nicht zugeordnet ... <- hier fehlt eine Marke` darunter. Eine
Aufschluesselung, die nicht aufgeht, schickt einen genauso an die
falsche Stelle wie keine (Build 193).

**Der Test haengt nicht an einer Zeichenposition.** Der erste Entwurf
suchte `except AttributeError` in den ersten 1800 Zeichen nach `def
_startmarke` - und wurde rot, weil die Begruendung darueber laenger ist
als das Fenster. Geprueft wird jetzt der Rumpf bis zur naechsten
Methode. Dieselbe Falle hat Build 267 und Build 272 je einen Anlauf
gekostet.

### Nachtrag Build 274: der Name war die halbe Behebung

**Build 273 hat gefragt, das Geraet hat geantwortet, und zwar in einer
Zeile:**

```
HAUSARBEIT: 1630 ms - ra_kategorien=1627, mount=3 (6 x ausgelassen, ...)
```

Von den fuenf Verdaechtigen war es der **Kategorie-Neubau** - 1627 von
1630 ms. Nicht die Netzabfrage, nicht die Uhr, nicht die
Laufwerkssuche. Ohne die Aufteilung aus 273 haette ich alle vier
nachgesehen; mit ihr war es ein Blick.

**Und die Behebung ist kleiner als die Messung dafuer war:** der Neubau
verlangt jetzt Ruhe (`RA_NEUBAU_RUHE`, eine Sekunde ohne Tastendruck).
Er ist eine Nachholarbeit - dass die Kategorien eine Sekunde spaeter
stimmen, merkt niemand.

**Geprueft wird dabei die ECHTE Methode, nicht die Attrappe** aus den
Tests 1-6 derselben Datei: die Haken werden vorher per `delattr`
entfernt. Ein Test, der seine eigene Attrappe prueft, ist der
Zwillingsbruder des Tests, der sich selbst gruen macht (siehe Build
271).

**Die wichtigste der sechs Pruefungen:** das Flag bleibt stehen,
solange der Neubau nicht gelaufen ist. Wer eine Nachholarbeit
verschiebt, muss dafuer sorgen, dass sie nicht verschwindet.

### Nachtrag Build 273: der Zaehler aus dem Jahr davor hat geliefert

**Die beste Messung dieses Builds habe ich nicht gemacht** - sie stand
schon im Code. In `draw()` lag seit einer frueheren Nutzermeldung
("wenn ich nach unten gedrueckt halte, stockt es nach ein paar
Sekunden einmal kurz") ein Zaehler um die sechs Hausarbeits-Aufrufe,
mit genau dieser Begruendung daneben: *"lange billig, dann einmal
teuer - passt auf die Beschreibung, war aber bisher in KEINER Messung
enthalten."*

Jetzt hat er geliefert:

```
RUCKLER: 1646 ms busy (stream=1 haus=1572 zeichnen=71 rest=3)
LATENZ-JE-AKTION: down/S0 133x Mittel 166 (max 2889)
```

**1572 von 1646 ms in der Hausarbeit, 71 ms im Zeichnen.** Und damit
war auch die Frage "warum nur beim HALTEN?" beantwortet: die Hausarbeit
laeuft vor JEDEM Bild - beim einzelnen Druecken faellt sie in die
Pause, beim Halten zwischen je zwei Schritte.

**LEHRE: ein Messpunkt, der heute nichts findet, ist nicht umsonst.**
Dieser hat ueber Monate `haus=0` gemeldet und dann in einer einzigen
Zeile einen Build entschieden. Das Gegenstueck dazu steht im Nachtrag
zu Build 270: eine Zahl, die keine Richtung hat, kostet einen
Muenzwurf.

**Was der Test festhaelt**, und der dritte Punkt ist der wichtigste:

- bei gehaltener Taste laufen die fuenf Aufgaben nicht,
- die **Laufschrift** laeuft trotzdem (sie ist das einzige Sichtbare),
- **die Obergrenze greift**: nach `HAUSARBEIT_PAUSE_MAX` laufen sie
  auch bei gehaltener Taste wieder. Wer sie dauerhaft abschaltet, baut
  aus einem Ruckler einen Ausfall - RA-Daten, Uhr und spaet
  eingehaengte Laufwerke haben alle einen Grund.
- eine teure Runde nennt den **Namen** des teuren Postens (geprueft mit
  einer kuenstlich 300 ms langen Aufgabe und abgefangenem LOG), eine
  billige schweigt.

### Nachtrag Build 272: der Bench hat gegen ein beschaeftigtes MiSTer gemessen

**Die Nutzermeldung klang nach Kosmetik** - "beim alten Kernel hab ich
den Bench immer mitlaufen sehen, beim neuen bleibt das Bild im
OSD-Menue" - und war ein **Messfehler**.

Zeichnet MiSTer sein eigenes Menue, laeuft es mit 90-100 % Last
(gemessen in `kernel_probe.py`); liegt unser Bild oben, schlaeft es bei
1-2 %. Auf **zwei** Kernen ist das der Unterschied zwischen der ganzen
Maschine und der Haelfte. Der Bench hat auf 6.18 also die ganze Zeit
gegen einen Konkurrenten gemessen - und auf 5.15 nicht, weil dort das
erste F9 aus `Frontend.__init__()` noch sass.

**Das ist moeglicherweise ein Teil der 15 %, die ich dem Kernel
zugeschrieben habe.** Der A/B-Vergleich mit demselben Build bleibt
gueltig, aber er war auf der einen Seite gegen ein schlafendes und auf
der anderen gegen ein beschaeftigtes MiSTer gemessen.

**Daraus zwei Zusagen im Bericht selbst**, nicht in einer Notiz:

1. Der Bench holt sich den Bildschirm **vor** dem Messen - mit
   `_auf_eigenes_bild_warten()`, derselben Funktion wie die
   Boot-Animation.
2. Der Kopf nennt **MiSTers Last** und sagt bei einem beschaeftigten
   MiSTer ausdruecklich, dass die Zahlen darunter nicht mit einem
   ruhigen Lauf vergleichbar sind.

**Und eine alte Pruefung ist dabei gekippt, zu Recht:** sie suchte
`_fe._beenden()` in den ersten **2500 Zeichen** nach dem
`--bench`-Zweig, und davor stand jetzt ein Begruendungsblock.
Dieselbe Sorte Fehler wie in Build 267 bei der Grafikmodus-Pruefung:
**ein Test, der an einer Textstelle haengt statt an einer Zusage, kippt
beim Umformulieren.** Das Fenster ist jetzt gross genug fuer den ganzen
Zweig.

### Build 271: test_form_cache.py - und ein Test, der sich nicht selbst gruen machen darf

**Die Lehre dieses Builds steht in Test 0**, und sie ist mir beim
Suite-Lauf um die Ohren geflogen.

Die gemerkte Form hat eine Vorgabe auf **Klassenebene: None** ("nicht
merken"). Das ist richtig, weil ein ueber `__new__` gebautes
Framebuffer-Objekt sonst mitten im Zeichnen mit einem `AttributeError`
aussteigt - genau das ist im ersten Lauf in **29 Tests** passiert.

**Die Vorgabe hat dann aber eine zweite Wirkung**, und die ist
heimtueckisch: `tools/_harness.py` bildet die Feldliste des echten
`__init__` nach. Fehlt das Feld dort, laeuft die **ganze Suite** mit
abgeschaltetem Cache - und jeder Test ist gruen, weil nichts falsch
gerechnet wird. Es wird nur nichts gemerkt. Auf dem Geraet waere der
Build eine Nullnummer gewesen, und kein Test haette es gesagt.

Schlimmer noch: `test_form_cache.py` setzt `fb._formcache` selbst,
weil es beide Wege vergleichen muss. **Dieser Test konnte sich also
selbst gruen machen.** Deshalb steht jetzt als **Test 0** die einzige
Pruefung, die das nicht kann:

```python
check("das Feld ist ein Wortverzeichnis, kein None",
      isinstance(fb._formcache, dict), ...)
```

**Regel daraus:** wenn ein Test eine Einstellung selbst setzt, um
beide Zustaende zu pruefen, braucht er eine Pruefung VORHER, dass der
Zustand im Betrieb ueberhaupt der erwartete ist.

**Was der Test sonst prueft**, und das ist die eigentliche Zusage: 44
Formen x 3 Varianten, jede zweimal gezeichnet (mit und ohne Cache) und
**Byte fuer Byte** verglichen, **mit und ohne C** - der relative
Streifen geht in beide Wege, ein Fehler im Umrechnen traefe beide, ein
Fehler in der Reihenfolge nur einen. Darunter ausdruecklich:

- alle vier **Bildraender** und halb aus dem Bild haengende Karten
  (dort beschneiden `rect_rounded()` und `gestalt()` die Masse, und
  genau deshalb darf die Form nur an den BESCHNITTENEN Massen haengen),
- dieselbe Form an **verschiedenen Stellen** - wuerde die Position
  mitgemerkt, zeichnete die zweite Karte an der Stelle der ersten, und
  ein Vergleich, der jede Form einzeln prueft, saehe das nicht,
- jede Groesse, die die Form aendert, **einzeln** gegen den Schluessel
  gehalten (Breite, Hoehe, Radius, Versatz),
- und dass zwanzig Karten nur **zwei** Formaufbauten kosten - gezaehlt
  am `_zeilen_buendeln()`-Aufruf, nicht gestoppt (die Lehre aus 267
  und 269).

### Nachtrag Build 270: eine Luecke mit Richtung

**Die Notiz zu Bench 8 vom 04.10. hat das selbst verlangt:** „Naechster
Schritt ist nicht optimieren, sondern messen." Seitdem steht
`karte_mit_schatten` unveraendert mit rund 8,5 ms ungeklaert je
Scrollschritt da - gemessen 12,15 ms (alter Kernel) bzw. 12,55 ms
(neuer), Modell 3,64 ms.

**Warum eine solche Zahl unbrauchbar ist, solange sie keine Richtung
hat:** die beiden moeglichen Ursachen verlangen das GEGENTEIL
voneinander.

| steckt die Zeit in … | dann hilft … | und dann ist falsch … |
|---|---|---|
| der Vorbereitung in Python (Zeilenschleife, Buendeln, Tupelbau) | weniger vorbereiten | eine kleinere Flaeche |
| dem C-Aufruf, bei hunderten Ein-Zeilen-Streifen | zusammenfassen | weniger vorbereiten |

Wer ohne diese Unterscheidung optimiert, hat eine Muenze geworfen.

**Gemessen wird an der Stelle, die es ohnehin schon gibt.** Der
C-Fueller war fuer Zeilen und Punkte bereits eingehakt; er nimmt jetzt
zusaetzlich die ZEIT und die ZAHL DER RECHTECKE. Die Python-Zeit ist
die **Differenz** zur gemessenen Gesamtzeit des aeussersten Aufrufs -
ausdruecklich keine zweite Messstelle, denn zwei Wege zum selben Wert
sind genau die Sorte Nachbau, die Build 260 gekostet hat.

**Und die Kosten des Messens stehen im Bericht.** Zwei Uhrabfragen je
C-Aufruf sind bei drei Aufrufen je Schritt nichts und bei dreihundert
der Messwert selbst - deshalb steht die Zahl der Aufrufe daneben. Ein
Messgeraet, das seinen eigenen Fehlerbalken verschweigt, hat in diesem
Projekt schon zweimal ein Build gekostet (178 und 241/242).

### Nachtrag Build 269: die Gegenprobe des Nutzers hat die Zahl gefunden

**Zwei Saetze, eine Diagnose.** Erst: „l und r Taste funktioniert doch,
aber alles sehr langsam unter dem neuen Kernel." Dann: **„mit der
Tastatur hab ich gerade getestet, da laeuft es besser."**

Das ist eine **Gegenprobe mit eingebauter Kontrolle**, und sie schliesst
in einem Satz zwei Verdaechtige aus: die Tastatur geht DIREKT an den
Betrachter, das Pad ueber unseren Weg. Laeuft die Tastatur schnell,
dann ist weder der Betrachter noch der Kernel langsam - dann sind wir
es. Genau diese Sorte Rueckmeldung ist wertvoller als ein Protokoll:
sie vergleicht zwei Wege auf derselben Maschine zur selben Minute.

**Und der Posten war bezifferbar, ohne eine einzige Messung:**
`inject()` schlaeft ZWEIMAL je Taste. Zweimal 0,05 s sind 0,1 s je
Blaettern - das steht im Quelltext und nicht in einer Uhr.

**Geprueft wird es deshalb auch durch ZAEHLEN.** Der Test ersetzt
`time.sleep` durch einen Zaehler und addiert, wie lange `inject()` zu
schlafen VERLANGT: 0,100 s fuer F9, 0,008 s fuer ein Blaettern. Eine
Stoppuhr waere hier wieder in die eingefrorene Uhr des Pruefstands
gelaufen (siehe den Nachtrag zu Build 267) - der Zaehler kann das
nicht.

**Die Vorgabe bleibt bei 0,05 s**, und der Test haelt das fest: F9 muss
von MiSTers Main in dessen EIGENER Abfrage gesehen werden, das war die
Jagd der Builds 146-152. Ein dritter Einspeise-Fall faellt ebenfalls
auf - der Test zaehlt alle `inject()`-Aufrufe im Frontend und verlangt,
dass jeder einer der beiden bedachten Faelle ist.

---

## Nachtrag Build 291: der Name einer Marke ist keine Messung

Bench 13 hat den Start zerlegt und drei grosse Posten genannt. Zwei von
ihnen hielten nicht, was ihr Name versprach — und das auf zwei
verschiedene Weisen, die man auseinanderhalten muss.

### Der erste: ein Name, der zu viel traegt

```
Musik, RA-Abruf angestossen   820 ms   28 %
```

Der RA-Abruf laeuft seit Build 187 in einem Faden und kostet nichts.
Der Musikspieler wird angelegt. Soweit der Name. Gemessen hat diese
Marke aber **alles seit der vorigen** — und dazwischen lagen **220
Zeilen ohne eine einzige weitere Marke**: zwei Waechter, die Uebernahme
der Konsole mit fuenf Aufrufen, das erste Wischen des Bildschirms, und
erst dann der Musikspieler.

Eine Marke misst die Zeit seit der vorigen. **Wo keine steht, sammelt
die naechste alles ein.** Das ist derselbe Fehler wie in Build 276, nur
eine Ebene tiefer: dort trug eine Marke 815 ms, die ihr nicht
gehoerten, weil die REIHENFOLGE falsch war. Hier trug eine Marke 820 ms,
die ihr nicht gehoerten, weil die Marken **fehlten**.

Vier neue Marken teilen die Scheibe auf. Sie beheben nichts. Beim
letzten Mal hat genau das zwei echte Fehler sichtbar gemacht, die
vorher niemand gesucht haette.

### Der zweite: ein Name, der mehr behauptet, als er messen kann

```
Musik gestartet   942 ms
```

Das war ehrlich gemessen und der groesste Einzelposten des ganzen
Starts. Dahinter steckte ein **blockierender** `music.tick()` als
letzte Anweisung in `__init__()`, also unmittelbar vor dem ersten
`draw()`. Bei Radio als Quelle haengt daran eine Netzabfrage: der Start
wartete auf einen fremden Server, bevor das erste Bild kam.

**Verlegt, nicht entfernt.** Der Unterschied ist wichtig: wuerde man den
Aufruf streichen, begaenne die Musik erst beim ersten `tick()` aus dem
Hauptlauf — und beim ersten Start nach einem MiSTer-Neustart laeuft
davor noch die Boot-Animation, waehrend der heute Musik zu hoeren ist.
Im Faden beginnt die Musik zum **gleichen Zeitpunkt** wie vorher, nur
wartet der Start nicht mehr darauf.

Dass das erlaubt ist, ist keine Annahme: `fe/audio.py` ist dafuer
gebaut. `_proc_lock` ist ein RLock ausdruecklich fuer Hintergrund-
Threads, `tick()` holt die Sperre nicht-blockierend, und
`_start_current()` prueft `self._shutdown` unter der Sperre — der
Kontrollpunkt, der verhindert, dass ein spaeter Faden einen mpg123
hinterlaesst.

Die Marke heisst jetzt **"Musikstart angestossen"**. Sie misst, was sie
messen kann.

### Und noch ein Warten, das an der falschen Stelle stand

In den 820 ms steckte `MusicPlayer()`, und dessen **erste** Anweisung
ist `_kill_stray_mpg123()` — die schiesst einen uebriggebliebenen
mpg123 ab und hat **bis zu 1,1 Sekunden** darauf gewartet. Uebrig-
gebliebene Prozesse gibt es ausgerechnet dann, wenn das Frontend
gerade neu gestartet wurde: im haeufigsten Fall.

Der Grund fuer das Warten bleibt gueltig und ist zweimal gemeldet
worden ("eben nach einem normalen Neustart vom Frontend stotterte die
Musik wieder"): zwei mpg123 gleichzeitig auf derselben Audioausgabe.
**Nur war die Frist am falschen Punkt festgemacht.** Sie galt ab dem
Abschuss — dabei lautet die Zusage "nicht starten, solange ein Fremder
lebt", und `__init__()` startet gar keinen mpg123. Das tut erst
`_start_current_impl()`, und dazwischen liegt der gesamte restliche
Aufbau des Frontends.

Also: SIGTERM bleibt in `__init__()` (ein /proc-Durchgang, messbar
nichts). Das Warten wird zu einem **nicht-blockierenden Tor** in
`_start_current()`: lebt noch ein Opfer, tut dieser Durchgang nichts
und der naechste versucht es wieder — dasselbe Muster, das `tick()` fuer
die Sperre schon benutzt. Nach Ablauf der Frist SIGKILL wie vorher.
Unterm Strich kommt die Gnadenfrist meistens gar nicht mehr zum Tragen:
bis der Aufbau durch ist, ist der alte Prozess laengst von allein weg.

**Die Dauern sind unveraendert** (`FREMD_FRIST = 1.0`,
`FREMD_GNADE = 0.1`), und `tools/test_startweg.py` haelt beide Zahlen
fest. Wer sie aendert, soll das bewusst tun.

### Der Testhelfer hat drei Fassungen gebraucht — und alle drei Fehler
### kannten wir schon

`tools/test_startweg.py` schneidet den Koerper einer Funktion heraus,
um darin zu pruefen. Beim Schreiben ging das dreimal schief, und jedes
Mal war es ein Fehler, der in diesem Projekt schon einmal vorkam:

1. **Zeichenfenster** (`quelle[i:i+1800]`) — wird zu klein, sobald
   jemand einen Kommentar ergaenzt. Hatten wir in `test_bench` und
   `test_konsole_wache`.
2. **Schnitt bis zum naechsten `"\n    def "`** — setzt voraus, dass es
   eine METHODE ist. `_kill_stray_mpg123()` ist eine Modulfunktion; der
   naechste vierfach eingerueckte `def` steht erst in der naechsten
   Klasse, der Schnitt lief also weit ueber das Ende hinaus und fand
   fremden Code.
3. **Schnitt bis zum naechsten `def`/`class` auf gleicher
   Einrueckung** — sieht richtig aus, nimmt aber mit, was zwischen zwei
   Modulfunktionen steht. Hier waren das die beiden neuen Konstanten,
   und in deren **Kommentaren** steht `time.sleep` — also genau der
   Begriff, auf den die Pruefung schaut. Dieselbe Falle wie in
   `test_anleitung`: ein Wort, das auch in der ERKLAERUNG vorkommt.

Die vierte Fassung nimmt `ast`. Der kennt die echten Grenzen, und sie
gibt nur Code zurueck, keine Kommentarzeilen. **Eine Pruefung auf "hier
wird nicht geschlafen" soll den Code lesen, nicht die Prosa darueber.**

### Und die Torlogik wird ausgefuehrt, nicht gelesen

Teil 4 des Tests ruft `_fremde_weg()` wirklich auf — mit einer Attrappe
statt eines echten `MusicPlayer` (dessen `__init__` wuerde `/proc`
durchgehen und Signale verschicken; ein Test hat auf einem fremden
Rechner nichts abzuschiessen) und mit ersetztem `_proc_still_running`
und `os.kill`. Geprueft werden alle vier Ausgaenge, und die eigentliche
Zusage dieses Builds wird **gemessen**: die Pruefung muss unter 50 ms
zurueckkommen, auch wenn ein Opfer noch lebt. Vorher sass dort ein
`time.sleep()` von bis zu 1,1 s.

---

## Nachtrag Build 292: die Marken haben beim ersten Lauf geliefert

Build 291 hat vier Marken in eine Scheibe gelegt, die 220 Zeilen lang
keine hatte, und dazu geschrieben: "Keine dieser vier Marken behebt
etwas. Sie sagen nur, wen man angehen muss." Der erste Bench danach:

```
Konsole uebernommen        609 ms   29 %
Erstes Bild gewischt       182 ms    9 %
Musikspieler angelegt       26 ms    1 %
Musik, RA-Abruf angestossen  4 ms    0 %
```

**Die Rechnung geht auf:** 609 + 182 + 26 + 4 = 821 ms, und der alte
Sammelposten stand bei 820 ms. Die Scheibe war also richtig aufgeteilt
und nichts verlorengegangen — und in ihr standen zwei Posten, die
vorher niemand gesucht haette, weil sie keinen Namen hatten.

### 609 ms, und davon null gerechnet

```python
def enter_console_mode(self):
    self.inp.grab(False)
    time.sleep(0.1)
    self.inp.inject(KEY_F9)   # inject() schlaeft selbst 2 x 0,05
    time.sleep(0.4)
```

0,1 + 0,1 + 0,4 = 600 ms Soll, 609 ms gemessen. **Der groesste Posten
nach `scan_games()` war reines Schlafen.**

An der Zeit selbst wird nicht geschraubt, und das ist wichtig: MiSTers
Main liest die eingespeiste Taste aus denselben Eingabegeraeten, die
wir unmittelbar danach wieder an uns nehmen (`inp.grab(True)`). Sieht
Main das F9 nicht, schaltet es nicht um, und sein Wallpaper uebermalt
unser Bild. Das war die Jagd der Builds 146-152.

**Die Zusage lautet aber "0,4 s zwischen F9 und Griff" — nicht "0,4 s
untaetig".** Also wird die Frist jetzt gesetzt statt abgesessen
(`F9_NACHLAUF_SEK`, mit Namen, wie ihr Zwilling `EXIT_NACH_F12_SEK`
auf dem Ausstiegsweg seit Build 162), der Startweg rechnet darin seinen
Vignetten-Hintergrund, und `_f9_nachlauf_abwarten()` sitzt nur noch den
Rest ab. **Verschoben wird ausschliesslich eine Rechnung im eigenen
Puffer**; die vier Konsolen-Aufrufe, der Griff und das `flip()` stehen
weiter hinter der vollen Frist — und der Test prueft genau das, Zeile
fuer Zeile.

Dasselbe Muster wie `_fremde_weg()` in Build 291: eine blinde
Wartezeit wird zu einer Frist, die dort geprueft wird, wo sie wirklich
gebraucht ist.

### 182 ms, und die Antwort auf eine Frage, die im Quelltext stand

In Build 291 stand bei dieser Marke woertlich: "Ob diese hier
(16,18,24) davon erfasst ist, sagt uns jetzt der Bench statt meiner
Vermutung." Antwort: **nein**, die Farbe war kalt.

Und beim Nachsehen auch, warum. `run()` waermt `C_BG` vor, mit einem
langen Kommentar darueber, dass der Ruck sich hinter der Boot-Animation
verstecken soll. Nur:

```python
C_BG = (16, 18, 24)      # frontend.py, Zeile 560
self.fb.clear((16, 18, 24))   # in __init__
self.fb.clear(C_BG)           # in run(), "zum Vorwaermen"
```

**Dieselbe Farbe, zweimal verschieden geschrieben.** Der Wisch in
`__init__` lief zuerst und hat die Rechnung bezahlt; die "Vorwaermung"
in `run()` war seit jeher ein Treffer im Zwischenspeicher und hat nie
etwas vorgewaermt. Zwei Builds lang nicht aufgefallen, weil ein
Zahlentripel und eine Konstante sich beim Lesen nicht aehnlich sehen.

**Lehre: eine Farbe, die einen Namen hat, wird mit ihrem Namen
geschrieben.** Nicht aus Stilgruenden — sondern weil ein Zwilling, den
man nicht als Zwilling erkennt, nicht gefunden wird.

### Und ein drittes Vorwaermen, das niemand braucht

Beim Nachsehen fiel die Nachbarzeile auf: `clear((0, 0, 0))`. Schwarz
ist eine ECHTE zweite Farbe, also rund 180 ms Rechnung und 7,9 MB, die
im Zwischenspeicher liegenbleiben. Gebraucht wird Schwarz aber nur von
`_draw_default_boot_icon()` — und die Animation laeuft **einmal je
MiSTer-Start**, ihr Marker liegt in `/tmp`.

Bei jedem spaeteren Start des Frontends wurde also eine Farbe
vorgewaermt, die anschliessend niemand benutzt. Das ist das Gegenteil
des Zwecks dieser Stelle: der Ruck sollte sich hinter der Animation
verstecken, und ohne Animation gibt es nichts, wohinter er sich
verstecken koennte. Jetzt haengt das Waermen am Marker.

(Der Max-Level-Effekt wischt ebenfalls schwarz und laeuft ohne Marker.
Der zahlt die Rechnung dann selbst, zu seinem eigenen Zeitpunkt —
unterm Strich dieselbe Zeit wie heute, nur nicht mehr fuer alle
anderen.)

### Die 104 ms, die ich nicht erklaeren kann

Die Gegenprobe meldete "nicht zugeordnet 104 ms <- hier fehlt eine
Marke". Abschnitt A rechnet die Marken gegen `self._t_start` (erste
Anweisung in `__init__`), die Gesamtzahl aber gegen `_t_boot`
unmittelbar vor `Frontend()`. Zwischen diesen beiden Zeilen steht im
Quelltext **nur der Aufruf selbst**.

Ich kann die 104 ms also durch Lesen nicht erklaeren — und deshalb
wird gemessen und nicht vermutet. Die erste Marke heisst jetzt
"Vorlauf bis in den Konstruktor" und zeigt diese Zeit getrennt.
Bleibt sie bei 104 ms, steckt sie nachweislich VOR `__init__`, und die
naechste Frage ist, was dort passiert. **Genau dafuer ist die
Gegenprobe da: sie hat etwas gefunden, das ich nicht erwartet habe.**

### Ein SyntaxError, der jeden Test auf einmal rot gemacht hat

`_T_BOOT` sollte aus `main()` gesetzt werden, also schrieb ich
`global _T_BOOT`. Ergebnis:

```
SyntaxError: name '_T_BOOT' is assigned to before global declaration
```

Und zwar in **jedem** Test gleichzeitig, beim Import. Der Grund: dieser
Block laeuft gar nicht in einer Funktion, sondern auf Modulebene unter
dem `if __name__`-Zweig. Dort IST eine Zuweisung die Modulvariable,
und `global` ist nicht nur unnoetig, sondern ein Fehler, weil `_T_BOOT`
oben schon zugewiesen wurde.

Das Gute daran: so ein Fehler faellt beim ersten Testlauf auf, nicht
auf dem Geraet. Die Reihenfolge "aendern, Suite, dann packen" hat
genau dafuer ihren Sinn.

---

## Nachtrag Build 293: der richtige Gedanke, nur halb angewandt

Der Bench von Build 292 hat die Schlange beziffert:

```
Spieleliste galerie: 58 wartend (19.0 MB), 291 erledigt, 87 verworfen
Spieleliste raster : 65 wartend (21.1 MB), 183 erledigt, 20 verworfen
Spieleliste liste  : 12 wartend (13.8 MB), 142 erledigt, 15 verworfen
```

Die Byte-Grenze aus Build 247 tut also ihre Arbeit — der Speicher laeuft
nicht voll. Aber 87 von 378 Eintraegen wurden weggeworfen, und jeder
davon ist ein Cover, das **gerechnet und dann nicht aufbewahrt** wurde.

Beim Nachlesen stand im Kopfkommentar von Build 247 genau der richtige
Gedanke:

> Platz machen: der AELTESTE geht, nicht der neue. Was gerade auf dem
> Schirm war, ist wahrscheinlicher gleich wieder gebraucht als etwas
> von vor zwanzig Schritten.

**Angewandt wurde er nur beim Verwerfen, nicht beim Arbeiten.** Der
Arbeitsfaden nahm `pop(0)` — also vorn, den aeltesten. Herausgefallen
ist vorn, abgearbeitet wurde vorn.

Beim Schnellscrollen durch neues Gebiet heisst das: der Faden packt mit
Hunderten von Millisekunden ausgerechnet das Cover, das am wenigsten
wahrscheinlich noch gebraucht wird, waehrend das vom letzten Schritt
hinten wartet und selbst wieder hinausfaellt, bevor es dran war.

**Jetzt nimmt der Faden den NEUESTEN.** Dasselbe Argument, nur
konsequent. Und die naheliegende Befuerchtung — der aelteste verhungert
— geht nicht auf: hoert das Scrollen auf, kommt nichts mehr dazu, und
die Schlange laeuft komplett leer. Die Reihenfolge geht nach
Nuetzlichkeit statt nach Ankunft, das ist alles.

### Und derselbe Auftrag stand mehrfach drin

Wer hin- und herscrollt, sieht dasselbe Cover zweimal. Bisher wurde es
zweimal eingestellt und **zweimal gepackt** — bei 833 ms je
Packvorgang (Abschnitt C) kein Rundungsfehler. Jetzt ersetzt ein neuer
Auftrag den gleichlautenden alten, und zwar an der NEUEN Stelle: er ist
eben wieder gebraucht worden, also gehoert er nach hinten.

Der Schluessel ist `auftrag[:6]` — Art, Pfad und die vier Masse, also
alles ausser den Bildpunkten. Die gehoeren **nicht** hinein: bei
gleichem Pfad und Mass sind sie ohnehin gleich, und 1,78 MB je
Einstellung zu vergleichen waere im Zeichenweg genau die Art Kosten,
die diese Schlange vermeiden soll.

### Was diese Aenderung NICHT tut

Sie macht die Karte nicht schneller. Verworfen wird weiter, wenn
schneller gescrollt als geschrieben wird — das ist eine Eigenschaft der
SD-Karte. Was sich aendert, ist **welche** Cover aufbewahrt werden: die
in der Naehe dessen, wo der Nutzer gerade steht, statt der zufaelligen
Mitte.

### Zwei Zahlen statt einer

Ein Eintrag, der hinausfaellt, **ohne** je gepackt worden zu sein, hat
nichts gekostet. Ein zusammengefasster Auftrag ist **gespartes**
Packen. Beides zu "verworfen" zu addieren liest sich schlechter, als die
Lage ist — und daran ist in diesem Projekt schon einmal eine
Entscheidung danebengegangen (Build 270: eine Zahl ohne Aufteilung
schickt einen an die falsche Stelle).

`thumb_schreib_stand()` bleibt deshalb bei seinen vier Zahlen — die
Form steht in `tools/test_schreibschlange.py`, und eine Schnittstelle
zu aendern, nur um eine Zahl mehr zu melden, ist den Aufwand nicht
wert. Die neue Zahl kommt aus `thumb_schreib_zusatz()`, als Tupel,
damit eine zweite spaeter dazukommen kann, ohne die Aufrufer
anzufassen.

`BENCH_VERSION` geht auf **14**: die Zeiten in Abschnitt B bleiben
vergleichbar, aber die Reihenfolge in der Schlange aendert, WELCHE
Cover auf der Karte landen. Ein Bericht 13 neben einem Bericht 14 muss
das sehen lassen — Berichte, die vergleichbar AUSSEHEN, aber unter
verschiedenen Regeln entstanden sind, sind die unangenehmste Sorte
Messfehler.

### Mein Test war zu streng, und das war richtig so

`test_schreibschlange.py` Test 1 stellt zehn Auftraege ein, waehrend
der Faden mitlaeuft. Meine erste Fassung verlangte "genau umgekehrt"
und ging rot — zu Recht: der Faden nimmt den ersten Auftrag, sobald
einer da ist, und was dann obenliegt, haengt davon ab, wie viele in der
Zwischenzeit dazugekommen sind. **Das ist ein Rennen.** Eine exakte
Reihenfolge daran festzuschreiben waere ein Test, der manchmal gruen
ist, und das ist schlimmer als keiner.

Test 1 prueft jetzt nur noch, dass es **nicht** die
Ankunftsreihenfolge ist. Die exakte Reihenfolge prueft der neue
Test 1b, und zwar deterministisch: der erste Auftrag haelt den Faden
an einem `threading.Event` fest, in der Zeit werden fuenf weitere
eingestellt, der Test sieht in die Schlange hinein, und erst dann darf
der Faden weiter. Dieselbe Technik, mit der Test 2 seit Build 247 die
Byte-Grenze prueft — sie stand schon da, ich hatte sie nur nicht
benutzt.

---

## Nachtrag Build 294: gefragt statt geraten, und drei alte Fallen

### Das ls war die halbe Arbeit

Vor dem Bauen habe ich um eine Verzeichnisauflistung gebeten, weil ich
die Ordnernamen nach der libretro-Konvention als `Named_Snaps` und
`Named_Titles` vermutet hatte. Auf dem Geraet steht:

```
/media/fat/docs/SNES/    -> Artwork  Manuals  README.md  Screenshots  Titles
/media/fat/docs/Genesis/ -> Artwork  Screenshots  Titles
```

**Die Struktur war wie erwartet, die Namen nicht.** Auf Verdacht gebaut
haette gar nichts gefunden - und das waere ein Fehler gewesen, der sich
nur auf dem Geraet zeigt, nicht in einem Test, den ich selbst
aufgesetzt habe. Die `Named_*`-Namen bleiben trotzdem in den Listen: sie
kosten je Art einen fehlschlagenden Systemaufruf und helfen jedem, der
seine Bilder aus jener Welt mitgebracht hat.

### R2 war ein Zwilling, und das war der ganze Gewinn

In der Tastentabelle stand:

```python
KEY_F8: "favorite", BTN_TL2: "favorite", BTN_TR2: "favorite",
AXIS_L2: "favorite", AXIS_R2: "favorite",
```

R2 war also **keine eigene Funktion**, sondern dieselbe wie L2. Es
freizugeben nimmt niemandem etwas weg.

Zwei Fallen dabei, und beide stehen jetzt als Pruefung fest:

1. **BEIDE Zeilen muessen wandern.** `BTN_TR2` ist R2 als Knopf,
   `AXIS_R2` ist R2 als Analogtrigger. Aenderte man nur eine,
   verhielte sich ein Xbox-artiges Pad anders als sein Pro
   Controller - ein Fehler, den niemand bei sich nachstellen kann,
   weil er am Pad haengt.
2. **Select+R2 waere still aus dem Filter gefallen.** Die
   Kombinationstabelle ist nach der GRUNDAKTION geschluesselt, nicht
   nach der Beschriftung. R2s Grundaktion heisst jetzt "bildart", also
   braucht sie einen eigenen Eintrag `"bildart": "filter"` - sonst
   haette Select+R2 ohne Fehlermeldung aufgehoert zu funktionieren.

### Gehakt wird an EINER Stelle, und die gab es schon

`cover_quelle()` nennt sich im eigenen Docstring "eine Stelle fuer alle
sechs Zeichenwege", und `cover_pfad_und_kasten()` sagt dazu: "beides
muss mit draw_art_panel() uebereinstimmen, sonst landen die Miniaturen
unter einem Schluessel, den nie jemand abfragt."

Genau deshalb sitzt die Bildart dort und nicht im Zeichenweg:
Vorauslader, Miniaturen-Zwischenspeicher und Bild sehen damit
zwangslaeufig dasselbe. Und der Zwischenspeicher brauchte dafuer keine
Zeile - sein Schluessel ist der PFAD plus die Kastengroesse, und ein
Bildschirmfoto liegt in einem anderen Ordner als das Cover.

### Der Vermerk haette einen Ruckler gekostet

`bildart_stand()` muss wissen, welche Arten es fuer das markierte Spiel
gibt. Naiv gefragt heisst das zwei zusaetzliche
Verzeichnisdurchlaeufe - und einer kostet auf dem Geraet rund **167 ms**
(Abschnitt H des Benchs). Beim Betreten jedes Systems waere das eine
Drittelsekunde Ruckler auf genau dem Bild, auf das der Nutzer schaut.

**Das ist der Fehler aus Build 107 an neuer Stelle** ("warum ist nach
einem Neustart das Hauptmenue so traege?" war Arbeit, die lief, wo sie
nicht laufen durfte). Die Behebung war schon gebaut: `index_warmlaufen()`
laeuft im Ruhemoment, hoechstens ein System je Tick. Es baut jetzt alle
drei Arten, `index_warm_offen()` zaehlt ein System erst dann als fertig,
und der Zeichenweg fragt mit `nur_fertig=True` - das liefert **None**
("weiss ich noch nicht"), nie ein os.listdir.

`None` und `()` sind dabei bewusst verschieden: `()` heisst "gibt es
nicht", `None` heisst "noch nicht nachgesehen". Eine Funktion, die
beides mit demselben Wert beantwortet, zwingt den Aufrufer zum Raten.

### Drei alte Fallen, alle wieder zugeschlagen

**1. Eine Pruefung, die ein Wort sucht, findet es auch in der
Erklaerung.** Zum dritten Mal in diesem Projekt. `test_bildarten`
pruefte `'BTN_TR2: "favorite"' not in quelle` - und fand es, weil ich im
Kommentar daneben aufgeschrieben hatte, was VORHER dastand. Dasselbe mit
`ART.docs_bildart`, dem falschen Griff, den ich als Warnung notiert
hatte. Der Test hat jetzt ein `nur_code()`, das Kommentarzeilen
entfernt, und in dessen Docstring stehen alle drei Faelle.

**2. `ART` ist nicht das Modul.** In `fe/art.py` steht
`ART = ArtCache()` - ART ist die INSTANZ. `ART.docs_bildart(...)` sieht
vollkommen richtig aus und waere auf dem Geraet ein AttributeError
gewesen. Aufgefallen beim Nachsehen, nicht beim Schreiben. Zwei
Docstrings in frontend.py behaupteten dasselbe und sind mitkorrigiert -
eine falsche Dokumentation ist eine Falle fuer den naechsten Leser.

**3. Ein Test, der Eintraege zaehlt, wo er Systeme meint.**
`test_kategorie_warmlauf` prueft "hoechstens EIN System je Ruhemoment,
sonst die GIL-Falle aus Build 107" - und zaehlte dafuer
`len(_docs_index_cache)`. Bis Build 294 war das dasselbe: ein Eintrag je
System. Mit drei Bildarten sind es drei.

Die Versuchung war, die erwartete Zahl von 1 auf 3 zu setzen. **Das
waere falsch gewesen**: beim naechsten Bildart waere der Test wieder rot
geworden, ohne dass sich an dem, was er sichert, etwas geaendert haette.
Gezaehlt werden jetzt Systeme. Die Zusage steht unveraendert, der
Messwert passt wieder zu ihr.

(Und auf den Fix folgte sofort mein eigener Fehler: `SYSTEME[0][2]` -
`SYSTEME` ist eine Liste von STRINGS, nicht von Kategorie-Tupeln, also
war das der Buchstabe "N" aus "SNES". Dieselbe Verwechslung, nur in
klein.)

---

## Nachtrag Build 295: die fehlende Logzeile war kein Beweis

Nutzermeldung: *"wenn ich das frontend starte reagiert fuer ein paar
sekunden die joypad eingabe manchmal nicht oder klemmt oder lagt ein
wenig, koennte man das noch in griff bekommen? oder stockt das weil
gerade im hintergrund zuviel laeuft beim start vom frontend?"*

Ich habe um einen Logauszug gebeten:

```
grep -E "Neuaufbau|RA-Kategorien|Warmlauf|LATENZ" /tmp/frontend.log
```

Zurueck kamen **ausschliesslich LATENZ-Zeilen**. Kein "Warmlauf", kein
"Neuaufbau".

### Fast waere das die falsche Schlussfolgerung geworden

Die naheliegende Lesart ist "dann lief der Warmlauf eben nicht". Vor
dieser Lesart habe ich nachgesehen, ob er ueberhaupt etwas schreibt -
**und er schrieb nichts.** `index_warmlaufen()` hatte keine einzige
LOG-Zeile. Die fehlende Zeile war also kein Beweis fuer irgendwas.

**Das ist dieselbe Falle wie der `grep | tail -14` aus Build 285**, nur
von der anderen Seite: dort hat ein abgeschnittenes Protokoll die
entscheidende Zeile verschluckt, hier gab es sie nie. Eine Abfrage, von
der man nicht weiss, ob die gesuchte Zeile ueberhaupt existiert, kann
nichts widerlegen.

Deshalb loggt der Warmlauf jetzt je gebauten Index eine Zeile. Je
(System, Bildart) genau einmal je Sitzung - `index_warm_offen()`
filtert fertige heraus.

### Was die LATENZ-Zeilen dann wirklich gesagt haben

```
15:43:54  LATENZ: ok   brauchte  369 ms
15:43:57  LATENZ: down brauchte 2359 ms
15:43:57  LATENZ: down brauchte  225 ms
...
LATENZ-JE-AKTION: ok/S1 1x Mittel 369 | down/S1 18x Mittel 284 (max 2359)
                | up/S1 19x Mittel 69 | down/S0 39x Mittel 38
```

Zwei Befunde, und beide stehen in der Aufteilung, nicht im Mittelwert:

**1. Der Ausreisser von 2,36 s steht DIREKT HINTER einem `ok` in S1** -
also unmittelbar nach dem Betreten einer Kategorie. Das ist genau der
Fall, den der Warmlauf verhindern soll, und dessen Preis im Test
beziffert ist ("raster: kalt kostet Durchlaeufe 10 - auf dem Geraet rund
1.7 s").

**2. `down/S1` kostet im Mittel 284 ms, `up/S1` nur 69 ms.** Diese
Asymmetrie ist die ganze Auskunft: runter geht in neues Gebiet (Cover
kalt), rauf in bereits Gesehenes (warm). Der Bench nennt dieselben
Zahlen - `Spieleliste liste` kalt 201 ms, warm 66 ms. Das ist also kein
Fehler, sondern der bekannte Preis des ersten Dekodierens, und Build 293
konnte nur aendern, WELCHE Cover bleiben, nicht wie teuer das erste ist.

Damit war der Verdacht klar: der Warmlauf kommt nicht schnell genug
voraus. Und beim Nachlesen stand die Ursache in meinem eigenen
Build 294.

### Mein Fehler aus 294, in zwei Teilen

```python
for sk in index_warm_offen(syskeys):
    if gebaut >= hoechstens: break
    for wurzel in INDEX_WARM_WURZELN: _art_index(wurzel, sk)
    for art in DOCS_BILDARTEN: _docs_index(sk, art)   # <- Build 294
    gebaut += 1
```

Dazu hatte ich geschrieben: *"Dass es jetzt drei Aufbauten je System
sind statt einem, aendert daran nichts: 'hoechstens 1' zaehlt Systeme,
nicht Verzeichnisse."* Richtig gezaehlt - und trotzdem falsch.

**Teil 1: ein Tick wurde dreimal so teuer.** Ein Verzeichnisdurchlauf
kostet rund 167 ms, drei sind eine halbe Sekunde. Der Tick laeuft nur
im Stillstand, aber ein BEGONNENER Tick laeuft durch. Das ist das
gemeldete "lagt ein wenig".

**Teil 2, und das ist der schwerere: die Reihenfolge war falsch.** Der
Zeichenweg blockiert ausschliesslich auf dem **Cover**-Index (ueber
`docs_cover()` in `_art_path_in()`). Bildschirmfoto und Titelbild
braucht allein der Vermerk `R2 1/3`, und der darf ausdruecklich spaeter
kommen - `docs_bildarten(nur_fertig=True)` liefert dafuer `None`,
anstatt zu warten. Das habe ich in Build 294 selbst so gebaut.

    vorher:    Tick 1 = SNES-Cover    | Tick 2 = Genesis-Cover | ...
    Build 294: Tick 1 = SNES Cover+Foto+Titel | Tick 2 = Genesis ...

Das Cover des **zweiten** Systems war damit erst nach dreimal so viel
Vorarbeit da. **Ich habe das Mittel gegen den Ruckler dreimal langsamer
gemacht, waehrend die Arbeit, die es verhindern soll, unveraendert
blieb.**

### Die Behebung: zwei Durchgaenge

Erst die blockierende Gruppe (unsere `art/`- und `art_hd/`-Indizes plus
das Cover - genau das, was vor Build 294 EIN Tick war) fuer alle offenen
Systeme. Danach, in eigenen Ticks, die Extras einzeln.

Gemessen am Nachbau mit drei Systemen:

```
Tick | Cover fertig fuer        | Extras
  1  | SNES                     | 0
  2  | SNES,Genesis             | 0
  3  | SNES,Genesis,NES         | 0
  4..9| (alle)                  | 1..6
```

Alle Cover nach drei Ticks - **so frueh wie vor Build 294**, und ein
Tick kostet wieder so wenig wie damals.

`hoechstens` zaehlt jetzt **Arbeit**, nicht Systeme: fuer die
blockierende Gruppe ein System, fuer die Extras ein Verzeichnis.

### Drei fest verdrahtete Zahlen im Test, alle derselbe Fehler

`test_kategorie_warmlauf` hatte drei Zahlen, die an "ein Tick = ein
System" hingen:

- `"nach zwoelf Ticks ist Schluss"` → jetzt
  `len(SYSTEME) * len(DOCS_BILDARTEN)`, also 36, und **von kalt
  gezaehlt** statt ab der Stelle im Test: eine Zahl, die davon
  abhaengt, wie viele Pruefungen vorher stehen, ist beim naechsten
  Einschub falsch.
- zweimal `range(30)` als Obergrenze → jetzt abgeleitet. Die eine
  Stelle lief vorher leer, und die Pruefung darunter ging rot, obwohl
  am Warmlauf nichts falsch war.

**Die Zusagen sind alle unveraendert geblieben.** Geaendert wurden nur
die Messwerte, und zwar so, dass sie sich bei der naechsten Bildart von
selbst mitrechnen. Eine Zahl im Test, die man bei jeder Erweiterung
hochsetzen muss, ist eine Zahl, die irgendwann einfach hochgesetzt wird,
ohne dass jemand prueft, ob die Zusage noch gilt.

---

## Nachtrag Build 296: ein Nicht-Verhalten mit halb gueltigem Grund

Nutzerwunsch: *"kannst du bitte noch einrichten das wenn ich neue roms
drauf kopiere, sagt mir der rom waechter ja bescheid, das auch
automatisch aktualisiert wird? ist bloede es immer per hand erst
durchlaufen zu lassen fuer das jeweilige system wo was neu gekommen
ist!"*

Build 258 hat das **ausdruecklich nicht** getan, und der Grund stand
woertlich im Modulkopf von `fe/romwacht.py`:

> Das dauert bei einer grossen Sammlung Sekunden bis Minuten, und
> mitten im Scrollen waere es ein sichtbarer Haenger. Es ist ausserdem
> eine Entscheidung des Nutzers und keine des Programms.

**Das ist die Sorte Satz, bei der man nachrechnen muss, statt ihn zu
glauben oder zu verwerfen.** Er besteht aus drei Behauptungen, und sie
haben nicht denselben Wert:

1. *"Sekunden bis Minuten"* - **war zu vorsichtig, nachweisbar.**
   `scan_games()` vergleicht seit Build 248 den Fingerabdruck JE SYSTEM
   und liest alles Unveraenderte aus dem Zwischenspeicher. Nachgelesen
   wird das eine geaenderte System, also genau das, was der Nutzer
   heute von Hand anstoesst. Der Satz beschreibt den Preis eines
   VOLLEN Neuscans - und der ist hier nicht gemeint. Build 258 hat
   seine eigene Verbesserung aus Build 248 gegen sich selbst zitiert.
2. *"mitten im Scrollen ein sichtbarer Haenger"* - **bleibt richtig,
   ist aber eine Bedingung und kein Verbot.** Genau dafuer gibt es die
   vier Bedingungen unten.
3. *"eine Entscheidung des Nutzers"* - **bleibt richtig.** Deshalb ein
   Schalter, Vorgabe AN, weil er danach gefragt hat.

**Lehre: ein dokumentiertes Nicht-Verhalten ist kein Gesetz, aber auch
kein Versehen.** Es lohnt, die Begruendung in ihre Teile zu zerlegen -
hier war einer messbar ueberholt, zwei galten weiter, und daraus ergab
sich das Design von selbst.

### Die wichtigste Bedingung ist nicht die naheliegende

Naheliegend waere "nicht beim Scrollen". Das Entscheidende ist aber ein
anderes: **wer ueber WinSCP oder das Netz kopiert, veraendert den
Ordner WAEHREND des Kopierens immer weiter.** Sofort nachzulesen hiesse,
in einen halb fertigen Ordner zu lesen - und es gleich wieder tun zu
muessen.

Der Waechter setzt deshalb erst dann eine Frist, wenn ein ganzer Blick
(ROMWACHT_TAKT = 20 s) **keine weitere Aenderung** mehr gesehen hat.
Praktisch: ~20-25 s nach der letzten Datei steht die Liste.

Die anderen drei: ruhige Eingabe, nur Seite 0, und
`_rebuild_categories_preserving_selection()` statt der Menueaktion -
die setzt `cat_i`/`item_i`/`page`/`nav_path` auf null, was beim
bewussten Ausloesen richtig und bei einem automatischen Vorgang ein
Sprung aus dem Nichts waere. Dieselbe Ruecksicht wie beim RA-Neuaufbau
in Build 274.

Der Aufruf steht in der **Hausarbeit-Liste**, nicht im
Ruhemoment-Zweig: `_hausarbeit_jetzt()` laesst die Liste aus, solange
eine Taste GEHALTEN wird (Build 273/276), und das ist genau die
Zusage, die ein Neuaufbau braucht.

### Zwei Fassungen der Meldung

Die alte lautet "ROMs geaendert (SNES) - System -> nur Geaendertes
nachlesen", sagt also, was der Nutzer TUN soll. Bei automatischem
Nachlesen waere dieselbe Zeile eine Anweisung zu etwas, das von selbst
passiert - und er wuerde es zusaetzlich von Hand anstossen. Also haengt
der Text am Schalter.

### Das Pad: die Zahl stand schon da

Nutzermeldung: *"ausserdem ist mir aufgefallen das mein joypad 8bitdo
manchmal erst Recht spaet nach einen Neustart oder Kaltstart reagiert
oder lagt"*.

`RESCAN_EVERY = 3.0` - so lange dauert es hoechstens, bis ein neu
aufgetauchtes Geraet gesehen wird. Ein Funk-Pad braucht zum Anmelden
laenger als unser Start (seit Build 292 knapp zwei Sekunden), taucht
also DANACH auf, und dann wartet man bis zu drei Sekunden.

**Warum der kurze Takt billig ist:** ein Blick ist EIN `os.stat` auf
`/dev/input`. Das teure Teil (`scan_devices()` liest und zerlegt
`/proc/bus/input/devices`) laeuft nur, wenn sich die mtime des Ordners
geaendert hat - also genau dann, wenn wirklich ein Geraet dazukam.
`RESCAN_OHNE_PAD = 0.4` kostet damit zwei zusaetzliche stat()-Aufrufe
je Sekunde, und zwar nur, solange kein Pad offen ist. Danach greift
wieder der normale Takt; der kurze endet von selbst.

Eine FRIST ("nach 30 s aufhoeren zu suchen") waere die naheliegende
Sparmassnahme und genau dann falsch, wenn jemand sein Pad nach einer
Minute einschaltet. Wer gar kein Pad benutzt, zahlt dauerhaft zwei
stat()-Aufrufe je Sekunde - gemessen an einem Verzeichnisdurchlauf von
167 ms ist das nichts.

### Und ein Fund, der nichts mit dem Wunsch zu tun hatte

Beim ersten Suite-Lauf in diesem Arbeitsstand war `test_beenden.py`
rot - **und zwar auch ohne meine Aenderungen.** Die Gegenprobe gegen
den unveraenderten Klon hat das bestaetigt.

Die Prueffung verbot pauschal die Zeichenkette `konsole_` nach dem
F12 ("was nach dem F12 noch schreibt, holt MiSTer die Anzeige wieder
weg", Build 165/166). Ab Build 281/282 steht dort aber
`self._konsole_zuletzt_zurueck()` - und das ist kein Schreiben, sondern
das ZURUECKSCHALTEN der Konsole, also genau das, was seit Build 288
dafuer sorgt, dass MiSTer aus seinem OSD wieder Scripts startet. Es
MUSS dort stehen.

**Ein Verbot per Teilzeichenkette trifft irgendwann etwas Erlaubtes mit
demselben Namensanfang.** Verboten sind jetzt die schreibenden Aufrufe,
einzeln genannt - und daneben steht die Gegenprobe, dass das
Zurueckschalten dort SEHR WOHL vorkommen muss. Ohne die waere die
Praezisierung eine Abschwaechung.

**Der eigentliche Befund ist aber ein anderer, und er betrifft die
Auslieferung:** `tools/test_beenden.py` wurde zuletzt mit **Build 275**
ausgeliefert. Ich hatte die Datei zwischendurch im Arbeitsstand
korrigiert, sie aber in keinem Paket mitgeschickt - also hat die
Korrektur das Repo nie erreicht, und die Suite war dort rund fuenfzehn
Builds lang rot, ohne dass es auffiel. Mein Arbeitsstand war gruen, das
Repo nicht.

**Ein geaenderter Test gehoert ins ZIP, genauso wie geaenderter Code.**
Und wenn der Arbeitsstand verloren geht (dieser hier wurde neu
aufgesetzt und musste aus dem Repo geklont werden), ist das Repo die
einzige Wahrheit - dann faellt so etwas auf, aber erst dann.

---

## Nachtrag Build 297: eine Zahl fuer zwei verschieden teure Richtungen

Nutzerfrage: *"woran liegt das wenn ich in denn menues schnell nach
oben druecke mehrmals hintereinander und dann wieder nach unten druecke
mehrmals hintereinander das die eingabe dann manchmal hackt oder nicht
reagiert und dann nachzieht?"*

**Die Antwort stand in seinem eigenen Protokoll von vor zwei Builds**,
und sie war die ganze Zeit zu sehen:

```
up/S1   19x Mittel  69 ms
down/S1 18x Mittel 284 ms   (max 2359)
```

Faktor 4, und kein Zufall: **rauf** geht in schon Gesehenes (Cover
warm), **runter** in neues Gebiet (Cover kalt). Der Bench nennt
dieselben Zahlen - `Spieleliste liste` 66 ms warm, 201 ms kalt.

Die Wiederholrate ist seit Build 93 an die gemessene Zeichendauer
gekoppelt. Nur stand in `_repeat_floor()`:

```python
gemessen = self._zeichenzeit.get(REPEAT_AXIS.get(act))
REPEAT_AXIS = {"up": "y", "down": "y", ...}
```

**Hoch und runter teilten sich einen Messwert.** Nach schnellem
Hochscrollen stand der Boden bei 69 x 1,15 = rund 80 ms; ein Schritt
nach unten kostet aber 284 ms. Das Frontend forderte also viermal mehr
an, als es zeichnen kann - und weil Build 276 eine FAELLIGE
Wiederholung ausdruecklich durchlaesst, auch wenn frische Ereignisse
warten, wurden alle abgearbeitet. Genau das gemeldete "hackt, reagiert
nicht, zieht nach".

**Dass seine Beschreibung genau EINE Richtungsfolge nennt, war der
entscheidende Hinweis.** Andersherum - erst runter, dann rauf - faellt
es nicht auf: dann steht der Boden hoch und man fragt LANGSAMER als
moeglich. Ein Fehler, der nur in einer Richtung auftritt, zeigt damit
auf eine Groesse, die beide Richtungen in einen Topf wirft.

### Die zweite Haelfte, und warum der Test sie erzwungen hat

Die getrennte Messung behebt den Wechsel - aber nicht den ERSTEN
Wechsel (da ist die neue Richtung noch nicht gemessen) und nicht eine
kalte Strecke innerhalb einer Richtung. Dafuer muss der Mittelwert
schneller reagieren.

Meine erste Fassung war: Verlangsamung SOFORT uebernehmen (Fenster 1).
`tools/test_vsync_und_wiederholrate.py` hat das zu Recht abgelehnt -
Test 12 sichert seit Build 93 zu:

> ein einzelnes langsam geladenes Cover darf die Wiederholrate nicht
> sofort halbieren

**Der Einwand gilt.** Beim Scrollen laesst das Frontend die
Cover-Spalte zwar aus, aber ein einzelner teurer Schritt kommt
trotzdem vor - etwa wenn das sichtbare Fenster ueber seinen Rand hinaus
muss. Ein Ausreisser darf den Takt nicht festnageln.

**Fenster 2 ist der Kompromiss, und er ist nachgerechnet:**

| Fall | vorher (Fenster 8) | jetzt (Fenster 2 nach oben) |
|---|---|---|
| anhaltend 69 -> 284 ms | nach 8 Schritten erfasst | nach **1** Schritt erfasst |
| einzelner Ausreisser 10 -> 300 ms | Boden 40 -> 50 ms | Boden 40 -> 178 ms, nicht 345 |
| Erholung danach | traege in beide Richtungen | 178 -> 109 (4 Schritte) -> 69 (8) -> 45 (12) |

Die Asymmetrie hat einen Grund, der sich aufschreiben laesst:

* zu **langsam** fragen -> man drueckt eben noch einmal, faellt kaum auf
* zu **schnell** fragen -> Stau, Haenger, Nachziehen = der gemeldete Fehler

Bei einer Groesse, deren beide Fehlerrichtungen so verschieden weh tun,
ist ein symmetrischer Mittelwert die falsche Form.

### Was die alte Zusage ersetzt hat

Test 12 hiess "ein Ausreisser aendert den Boden um weniger als 50 %" -
das ist mit Fenster 2 nicht zu halten (40 -> 178 ms). **Umgeschrieben,
nicht gestrichen**, und in zwei Teile, die zusammen STRENGER sind als
vorher:

1. der Ausreisser darf den Boden nicht auf seinen eigenen Wert ziehen
2. **jeder** billige Schritt danach muss ihn wieder senken

Der zweite Teil ist der eigentliche Gewinn: er schliesst eine Ratsche
aus. Die alte Fassung war in BEIDE Richtungen traege und hat die
Erholung ueberhaupt nicht geprueft.

**Und eine Lehre zum Testen selbst:** meine erste Erholungs-Pruefung
lautete "nach vier billigen Schritten unter 80 ms" - gemessen sind es
109 ms. Damit haette der Test meine SCHAETZUNG geprueft, nicht die
Mechanik. Jetzt prueft er die STRUKTUR (monoton fallend) und nennt die
gemessene Reihe im Fehlertext. Eine Zusage, die man als Eigenschaft
formulieren kann, sollte nicht als geratene Zahl dastehen.

---

## Nachtrag Build 298: derselbe Befund zum dritten Mal

> "mir fehlen immer noch einige boxarts zu vielen spielen, kann man da
> noch was aendern? ich meine immer wenn ich durch scrolle das es genau
> an diesen ohne cover immer etwas hakt."

**Build 222, Build 229, jetzt 298 — dreimal dieselbe Beschwerde.** Das
war der eigentliche Hinweis. Wenn ein Befund dreimal wiederkommt,
nachdem man ihn zweimal "gedrosselt" hat, ist nicht die Drosselung zu
schwach, sondern die Richtung falsch.

### Befund 1: geraeumt wurde ohne Anlass

Build 222 merkt sich, welche Cover **fehlen** — sonst fragt jeder
Scrollschritt dieselben Dateien erneut (gemessen auf dem Geraet: 20
Zugriffe und 13,44 ms **je Schritt**). Build 229 hat das Wegwerfen
dieses Merkers auf `NEGATIV_TAKT = 30 s` gedrosselt, aber nicht
abgeschafft: alle 30 Sekunden flog beim Stillstand **jedes** Nein weg,
und zwar **blind** — ohne dass sich an einer Datei etwas geaendert haben
musste.

Der Grund fuer das Wegwerfen war ein einziger: jemand koennte waehrend
des Betriebs Artwork auf die Karte kopieren. Das ist aber keine Sache
des Glaubens, sondern **eine Messung**: ein Ordner, in dem eine Datei
dazukommt, aendert seine Aenderungszeit.

`negativ_pruefen()` macht daraus drei Schritte, jeder in einer eigenen
Funktion:

1. `negativ_faellig()` — ist der Takt um? (reine Frage, unveraendert)
2. `artwork_geaendert()` — gibt es ueberhaupt einen Grund?
3. `negativ_vergessen()` — raeumen. Raeumt **immer**, wenn gerufen.

Der Takt wird in **jedem** Fall gestempelt, auch wenn nichts geraeumt
wird. Sonst waere Schritt 1 dauerhaft faellig und Schritt 2 liefe bei
jedem Stillstand — also rund hundert `os.stat` statt einmal in dreissig
Sekunden (Bench G: ein warmes `os.stat` kostet 0,20 ms).

**Und es raeumt jetzt MEHR als vorher.** `docs_caches_leeren()` kommt
dazu, denn ein neu hinzugekommenes Cover steht in keinem
Namensverzeichnis. Ohne diesen Schritt war das vergessene Nein
wirkungslos — `_art_path_in()` antwortete weiter aus dem alten
Verzeichnis. Das war bis Build 297 so, nur hat es niemand gemerkt, weil
ohnehin alle 30 Sekunden alles weggeworfen wurde. Ein Fehler, der von
einem zweiten Fehler verdeckt wird, faellt erst auf, wenn man den
zweiten behebt.

### Befund 2: die Notbremse war eine Abbruchbremse

```python
if len(_quell_stat) >= _QUELL_STAT_MAX:   # stand auf 6000
    _quell_stat.clear()                   # ALLES, Treffer eingeschlossen
```

Der Nutzer hat **30.965 Spiele**. In einem System mit mehr als 6000
Eintraegen lief beim Durchscrollen also regelmaessig der ganze
Zwischenspeicher aus Build 212 ins Leere, und danach war jeder Eintrag
wieder kalt — **ohne** dass sich an einer Datei etwas geaendert hatte.

Jetzt 16000, und es fliegt nur das **aelteste Viertel**. Python behaelt
die Einfuegereihenfolge, und beim Scrollen ist die Reihenfolge des
Einfuegens die Reihenfolge des Vorbeikommens. Keine echte LRU (ein
Treffer wandert nicht nach hinten, weil `_quelldaten()` bei einem
Treffer sofort zurueckkommt) — und sie muss keine sein: gegen das
gemeldete Problem reicht es, dass nicht mehr alles auf einmal
verschwindet.

**Die Grenze ist GEMESSEN, nicht geschaetzt** (`sys.getsizeof` ueber
Schluessel und Werte, mit echten Pfadlaengen): 219 Byte je Treffer, 111
je Nein. 16000 Treffer sind 3,3 MB. Der alte Docstring nannte fuer 6000
"im Bereich von einem Megabyte" — die Zahl stimmte, nur die Grenze war
zu niedrig angesetzt.

Dazu ein Deckel fuer `_thumb_fehlt`: die Menge war **unbegrenzt** und
lebte nur davon, dass alle 30 Sekunden geleert wurde. Da das Leeren
jetzt ausbleiben kann, waere aus dem behobenen Ruckler sonst ein
Speicherleck geworden. Wer eine Lebensdauer verlaengert, muss die
Obergrenze mitbringen.

### Befund 3: das Cover gab es schon, nur unter anderem Namen

Die SMW-Hacks liegen unter `games/SNES/SMW_HACKS/` und bilden ein
eigenes System. Fuer "Brutal Mario" gibt es in keiner Datenbank eine
Verpackung — fuer Super Mario World schon.

**Was ausdruecklich NICHT gebaut wurde:** den Originalnamen aus dem
Hack-Namen **raten**. Den unscharfen Vergleich dafuer gibt es sogar
schon (`vergleichsname()`, Build 117), und bei "Super Mario World
(Hack)" wuerde er treffen. Bei "Brutal Mario" trifft er nichts, und bei
"Zelda - Parallel Worlds" wuerde er mit einer weiteren Abschneide-Regel
das falsche Zelda finden. **Eine Regel, die in den haeufigen Faellen
nichts bringt und in den seltenen ein falsches Bild anhaengt, ist keine
gute Regel.**

Stattdessen eine **Angabe**: ein System darf ein Basis-Spiel benennen
(`COVER_BASIS`, erweiterbar ueber `/media/fat/frontend/cover_basis.txt`,
die nie angelegt wird). Geerbt wird nur dort, wo ein Eintrag steht, und
erst **nach** allen vier echten Quellen.

**Der eigentliche Gewinn ist ein Nebeneffekt:** alle Hacks zeigen
denselben Pfad, und der Schluessel des Miniaturen-Zwischenspeichers ist
der Pfad plus die Kastengroesse. Also **eine** gerechnete Miniatur fuer
den ganzen Ordner statt keiner — der Hack-Ordner scrollt dadurch
schneller als vorher, nicht langsamer. Test 7 in
`tools/test_cover_basis.py` sichert die Voraussetzung dafuer: gesucht
wird einmal je System, nicht je Eintrag (erster Aufruf 1 Zugriff, die
naechsten 39 keinen).

### Und die teuerste Lehre dieser Runde: drei kaputte Testhelfer

Mein `nur_code()` in `test_cover_basis.py` suchte das **Schlusszeichen**
eines Docstrings am Zeilenanfang. In diesem Projekt steht es fast immer
hinter dem letzten Satz (`... voll ist."""`), also blieb die Funktion
bis zum Dateiende im Docstring und gab **leeren Code** zurueck. Sechs
Pruefungen schlugen an, obwohl der Code in Ordnung war.

Beim Nachsehen fand sich derselbe Fehlertyp in zwei aelteren Tests:

| Test | Fehler | Folge |
|---|---|---|
| test_bildarten (294) | streift `#`-Zeilen ab, Docstrings nicht | gruen aus falschem Grund |
| test_rom_auto (296) | dieselbe Fassung, kopiert | gruen aus falschem Grund |
| test_cover_basis (298) | Schlusszeichen am Zeilenanfang gesucht | **rot** aus falschem Grund |

**Fuenf nachgebaute Fassungen, drei davon kaputt.** Beide Richtungen
sind gleich wertlos: ein Test, der aus dem falschen Grund gruen ist,
sichert nichts — einer, der aus dem falschen Grund rot ist, kostet eine
Stunde Suche an der falschen Stelle.

Die Lehre ist nicht "besser aufpassen", sondern **eine** Fassung statt
fuenf. Sie steht jetzt in `tools/_quelle.py`, fragt `ast` statt nach
Textmerkmalen zu suchen, und `_harness.py` reicht sie weiter. Ein
eigenes Modul, weil das Geruest beim Import das ganze Frontend laedt —
Tests, die nur Quelltext lesen, sollen das nicht brauchen.

Dasselbe Argument stand im Projekt uebrigens schon ausgeschrieben, im
Docstring von `cover_datei()` in `fe/art.py`:

> Eine zweite, nachgebaute Suche GEHT IRGENDWANN IMMER AUSEINANDER.

Das galt dort fuer die Cover-Suche des Stream-Servers. Es gilt genauso
fuer Testhelfer, und ich habe es fuenfmal nicht beachtet.

### Was die Suite diesmal gefunden hat

`test_doku_menue.py` und `test_funktionsliste.py` waren rot, und zwar
genau auf die zwei Doku-Schritte, die noch offen waren: der neue
Menuepunkt fehlte in beiden Handbuechern und in der erzeugten
Funktionsliste. Dafuer sind sie da — die Doku-Tests sind die einzige
Stelle, an der ein vergessener Handbuchsatz ueberhaupt auffaellt.

---

## Nachtrag Build 299: einmal rechnen statt siebenundvierzigmal

> "in raster und galerie ist das seitliche scrollen etwas am ruckeln
> hakt! was da los? und ein paar design vorschlaege bitte!"

### Die Diagnose brauchte keine neue Messung

In Raster und Galerie bewegt links/rechts um EINEN Eintrag (siehe
`_schritte()` in frontend.py) - und genau diesen Schritt misst
Abschnitt J des Benchs, denn die Bewegung steht dort als
`item_i = i % n`. Seine Zahlen SIND also die Seitwaertsbewegung:

| Ansicht | je Schritt | bei 16,6 ms Bildperiode |
|---|---|---|
| Raster seitwaerts | 32,13 ms | ~2 Bilder |
| Galerie seitwaerts | 49,93 ms | ~3 Bilder |

Es ruckelt nicht, weil etwas kaputt ist - ein Schritt passt nicht in
ein Bild. Und in der Galerie faellt es am meisten auf, weil
links/rechts dort die EINZIGE feine Bewegung ist (hoch/runter blaettert
seitenweise).

**Die Lehre fuer die Fehlersuche:** die Zahl lag seit Build 216 im
Bericht, nur hatte niemand gefragt, WELCHE Richtung Abschnitt J
eigentlich messt. Erst der Blick in `schritt_funktion()` hat das
geklaert. Ein Messwert ohne die Frage, auf die er antwortet, ist ein
halber Messwert.

### Die Karte wurde 47-mal zusammengesetzt

Abschnitt K sagt fuer die Galerie: `karte_mit_schatten()` zeichnet **47
Rechtecke in 3 Aufrufen**, davon 2,67 ms reine Python-Vorbereitung. Und
die Leseanweisung von K lautet woertlich: *bei vielen kleinen Rechtecken
hilft Zusammenfassen und nicht eine kleinere Flaeche.*

Die Karte sieht dabei **immer gleich aus**. Also einmal rechnen und
danach kopieren. Das Muster gab es schon: der Hintergrund liegt als
Vorlage in `fb._rowcache`, und `_restore_spuren()` kopiert daraus
(Build 155) - hier dasselbe eine Ebene hoeher.

Kopiert wird mit `zeilen_kopieren()` aus libdragend. Die kann getrennte
Schrittweiten fuer Quelle und Ziel und war schon da: **keine neue
C-Funktion, kein Neubauen von libdragend auf dem Geraet.** Das war die
erste Frage ueberhaupt, bevor eine Zeile entstand.

Die Vorlage entsteht mit **demselben Zeichencode**, nicht mit
nachgerechneter Geometrie - der Framebuffer zeigt fuer die Dauer des
Renderns auf den Vorlagenpuffer (try/finally). Stuende die Form ein
zweites Mal ausgeschrieben, waere das genau der Fehler, den
`rect_rounded_schatten()` in seinem eigenen Docstring beschreibt:
"Statt die sichtbare Form von Hand als zwei Streifen nachzubauen -
naheliegend, aber an den vier gerundeten Ecken nicht exakt".

Gemessen im Container, mit Aussparung (also so, wie der Zeichenweg es
tut): Liste 0,215 -> 0,097 ms (Faktor 2,2), Galerie 0,143 -> 0,039 ms
(Faktor 3,7). Die Vorlage selbst kostet 3,15 ms, **einmal je Groesse**.
Auf dem ARM wird das Verhaeltnis anders ausfallen (memcpy gegen
Flaechenfuellen), deshalb steht hier der Container-Wert und kein
Versprechen.

### Der weiche Schatten ist die Kehrseite derselben Aenderung

Ein Verlauf kostet im Scrollweg **nichts** mehr als eine Flaeche, weil
beides einmal gerechnet und danach nur kopiert wird. Vorher war er
undenkbar - er haette die 47 Rechtecke vervielfacht. Design und Tempo
waren hier dieselbe Arbeit.

Gebaut **ohne neue Geometrie**: `rect_rounded_schatten()` wird mehrfach
mit abnehmendem Versatz gerufen. Jeder Aufruf malt den SICHTBAREN Ring,
und von hell nach dunkel gezeichnet ueberschreibt der dunklere den
helleren. Gemessen am Querschnitt rechts der Karte: (9,10,13) an der
Karte bis (16,18,22) aussen, Hintergrund (18,19,24) - monoton und ohne
Absatz.

### Zwei Fehler, die die Suite gefunden hat

**Erstens: Felder nur in `__init__`.** Der Pruefstand hat eine EIGENE
Init-Fassung (`tools/_harness.py`), und die kennt neue Felder nicht.
Ergebnis: **elf** rote Tests mit `AttributeError`. Jetzt wird beim
Bedarf angelegt, damit das Feld an keiner bestimmten Init-Fassung
haengt. Dieselbe Sorte Fehler wie in Build 271 (`_formcache` fehlte in
der Attrappe), nur andersherum.

**Zweitens, und das ist der wichtige: die Vorlage ist ein Rechteck, die
Karte mit Schatten nicht.** An den vier gerundeten Ecken und im
Versatz-Winkel oben links bleiben LUECKEN, in denen im Bild der
Hintergrund steht. Die erste Fassung kopierte das ganze Rechteck und
schrieb damit Nullen hinein - **schwarze Zacken um jede Karte**.

Und jetzt der Teil, der weh tut: **mein eigenes Diagnosewerkzeug hat
das nicht gefunden.** Dort begannen BEIDE Vergleichspuffer schwarz, die
Luecken stimmten also zufaellig ueberein. Gefunden hat es
`tools/test_cover_panel.py`, weil der vorher `clear()` ruft.

> Ein Vergleich gegen einen leeren Puffer prueft weniger, als er zu
> pruefen verspricht.

Das ist die Lehre dieses Builds, und sie reiht sich an die von Build
298 (fuenf nachgebaute Testhelfer, drei davon kaputt): ein Test ist
kein Beweis, solange sein AUSGANGSZUSTAND nicht zur Frage passt. Der
Helfer heisst jetzt in beiden Dateien gleich, baut den Framebuffer
ueber den Weg des Pruefstands und fuellt den Hintergrund - und sein
Docstring sagt, warum.

Behoben ist der Fehler selbst, indem der **echte** Hintergrund an genau
dieser Stelle in die Vorlage kommt, aus derselben Vorlage, aus der
`_restore_spuren()` ihn holt. Damit sind die Luecken bitgenau richtig,
Vignette eingeschlossen, statt "fast richtig". Deshalb stehen POSITION
und `hintergrund_kennung` im Schluessel - und deshalb gibt es **ohne
bekannten Hintergrund gar keine Vorlage**: lieber der alte Zeichenweg
als geratene Luecken.

### Nebenbei ein alter, unsichtbarer Fehler

`rect_rounded()` hat bei Radius 0 das `ohne` ignoriert - dort stand nur
`self.rect(...)`. Die Zusage "diese Bildzeilen nicht anfassen" galt
also nur fuer gerundete Kaesten, und die Aussparung aus Build 234 war
dort umsonst: die ganze Karte wurde gefuellt und die Streifen darum
noch einmal. Sichtbar war das nie (dieselbe Farbe), bezahlt wurde es
trotzdem.

Dass es niemandem auffiel, hat einen Grund: `radius=None` rechnet immer
mindestens 1 heraus, eine ausdrueckliche 0 kommt im Betrieb praktisch
nicht vor. Ein Fehler, der nur im unbenutzten Fall auftritt, ist
trotzdem einer.

### Umgeschrieben, nicht gestrichen

`test_cover_panel.py` sicherte "Panel bitgenau wie vorher". Das meldet
eine **gewollte** Aenderung als Fehler. Eine Zusage, die das tut, ist
wertlos - eine, die man einfach streicht, war die Arbeit nicht wert.
Jetzt zwei Teile, die zusammen strenger sind:

1. ohne weichen Schatten bitgenau wie vorher (sichert weiterhin das
   Zusammenfassen aus Build 97/98),
2. mit weichem Schatten darf sich **nur der Schattenbereich** aendern -
   in der Karte selbst kein einziges Byte.

Ueber den ORT der Abweichung hat die alte Fassung gar nichts gesagt.

---

## Nachtrag Build 300: der groesste Posten war ein Text, den niemand liest

> "irgendwie kommt es mir so vor als wenn der zuviel nachladen oder
> berechnen muss komisch beim scrollen nach rechts und links ist
> gefuehlt nicht viel besser geworden! bitte fehlerfrei!!!!"

### Zuerst: Build 299 gehoert richtiggestellt

Dort stand "Faktor 2,2 bis 3,7" fuer die Kartenvorlage. **Gemessen im
Container.** Sein Geraetebericht sagt:

| | vor 299 | mit 299 |
|---|---|---|
| `karte_mit_schatten` Liste 769x945 | 8,93 ms | 8,75 ms |
| `karte_mit_schatten` Galerie 378x492 | 4,79 ms | 3,04 ms |

Also in der Galerie etwas, in der Liste **nichts**. Der Grund steht im
selben Bericht, in H.1 und I.2: der DE10-Nano kostet 2,58 ms je MB im
RAM und 2,64 ms je MB fuer die C-Rechteckkopie - er ist
**bandbreitengebunden**. Im Container gewinnt man Aufruf-Overhead, auf
dem Geraet zaehlen Bytes. Eine Kopie ist nicht billiger als ein
Fuellen, wenn beides an derselben Speicherbandbreite haengt.

Das ist exakt die Falle, die in diesem Projekt mehrfach ausgeschrieben
steht - im Docstring von Abschnitt J sogar woertlich: *"Die haben mich
zweimal zu einer falschen Vermutung verleitet, und beide Male stand die
Zahl auf dem Entwicklungsrechner."* Beim dritten Mal war ich es.

Die Vorlage bleibt, denn sie ist in der Galerie messbar besser und
macht den weichen Schatten ueberhaupt erst moeglich. Die **Zusage** war
falsch, nicht der Code.

### Was 299 ausserdem verschlechtert hat

`Spieleliste galerie voller Aufbau` stieg von 131 auf 249 ms - der
**beste** Lauf aber nur von 100 auf 119. Eine Luecke zwischen Mittel
und Bestwert heisst **Einmalposten**, und das war der Bau der Vorlage:
`KARTE_SCHATTEN_STUFEN_MAX` stand auf 12, bei Versatz 9 also neun volle
Aufrufe von `rect_rounded_schatten()`.

Jetzt 4 - Ringe von 9, 7, 5 und 3 Punkten. Was man bei vier Stufen
nicht mehr unterscheiden kann, braucht keine neun.

**Die Lehre zum Lesen eines Berichts:** Mittel und Bestwert
auseinander heisst "etwas passiert nicht jedes Mal". Diese Zahl steht
seit Build 177 im Bench, und sie hat den Fehler gemeldet, bevor
irgendjemand hingesehen hat.

### Und der eigentliche Fund stand die ganze Zeit in Abschnitt J

Ein Seitwaertsschritt in der Galerie kostet 48,69 ms. Die beiden
groessten Posten:

    restore  14,33 ms   ueber 1201 BILDZEILEN
    flip      8,71 ms   ueber 2,6 MB

Von diesen 1201 Zeilen gehoeren rund 650 der **Textspalte** - und die
muss nur deshalb in dieser Hoehe freigeraeumt werden, weil die
**Spielbeschreibung** bis dort hinunter reicht. Dazu der Posten
`beschr` mit 3,08 ms fuers Zeichnen.

Zusammen rund ein Fuenftel des Schritts fuer einen Text, den beim
Durchfliegen niemand liest.

### Behoben mit dem Muster, das es schon gab

Build 244 ueberspringt Cover waehrend der Navigation und holt sie nach
dem Loslassen. Genau das jetzt fuer die Beschreibung - **derselbe**
Schalter (`ART._defer_uncached`), **derselbe** Nachlader
(`ART._deferred_something`). Kein zweiter Mechanismus fuer dieselbe
Frage; ein zweiter waere einer, der irgendwann anders antwortet.

Und der Restore schrumpft **von selbst**, ohne eine einzige neue Zahl:
oben wird nur bis `_galerie_text_unten` freigeraeumt, und das wird beim
Zeichnen fortgeschrieben. Bleibt die Beschreibung weg, endet die Spalte
bei den Datenzeilen.

Gemessen am Mechanismus: **455.560 gegen 969.100 Punkte je Schritt**,
also 53 Prozent weniger und 1,96 MB. Bei 2,58 ms je MB sind das rund
5 ms, plus die 3,08 ms fuers Zeichnen.

### Drei Fehler in meinem eigenen Test, und alle drei waren alte

1. **Zwei Spiele mit verschieden vielen Infozeilen verglichen** und
   "12 Prozent weniger" gemeldet. Das war Rauschen: der Pruefstand hat
   ueberhaupt keine Spielbeschreibungen, es gab nichts zu beobachten.
   Jetzt setzt der Test eine Attrappe mit festem Unterrand - dieselbe
   Lehre wie in Build 299, wo beide Vergleichspuffer schwarz begannen.
2. **`A._deferred_something` statt `ART._deferred_something`.** `ART`
   ist die INSTANZ (`ArtCache()`), `import fe.art as A` das Modul -
   zwei verschiedene Objekte. Derselbe Irrtum wie in Build 294
   (`ART.docs_bildart()`).
3. **`ART._defer_uncached` von Hand gesetzt**, obwohl
   `draw_page_items()` es aus `_last_input_time` neu rechnet. Der Test
   muss den Zustand HERSTELLEN statt ihn zu umgehen - und dass er das
   nicht konnte, ist eine gute Eigenschaft des Codes: eine einzige
   Quelle.

Alle drei haben beim Bauen angeschlagen. Das ist der Zweck.

### Neu: Abschnitt L - wie lange wartet ein Tastendruck?

Zum Eingabeweg hatte der Bench **keine einzige Zahl**, und am Joypad
wurde dreimal nachgefragt. Gemessen wird **ohne Tastendruck** - beim
Bench sitzt niemand am Pad -, naemlich das FENSTER zwischen zwei
Blicken auf die Eingabegeraete. Ein Druck, der direkt nach einem Blick
ankommt, wartet genau so lange. Das ist die Obergrenze, sie ist
reproduzierbar, und sie haengt an keiner Hand.

Dazu: der Preis eines Blicks ohne Warten, die offenen Eingabegeraete
mit Art und Achsenzahl (bei einem 8bitdo ist die erste Frage, ob es
sich als EIN Geraet meldet oder als mehrere), und Teil 3 - die
gemessenen Schrittdauern werden durch die **echte**
Wiederholraten-Rechnung geschickt (`zeichenzeit_melden` /
`_repeat_floor`, Zustand danach zurueckgestellt) statt die Formel ein
zweites Mal hinzuschreiben. Dort steht dann "reicht: ja" oder
"reicht: NEIN", und letzteres ist der Fehler aus Build 297.

### Zur Frage "lohnt C++?" - gerechnet, nicht geschaetzt

| Ansicht | Schritt | schon in C | Python-Anteil |
|---|---|---|---|
| Liste liste | 46,20 ms | 34,76 ms (75 %) | 11,44 ms (25 %) |
| Liste raster | 30,40 ms | 20,01 ms (66 %) | 10,39 ms (34 %) |
| Liste galerie | 48,69 ms | 33,36 ms (69 %) | 15,33 ms (31 %) |

`restore`, `flip`, `text` und `karten` laufen bereits ueber libdragend.
Faellt der ganze Python-Anteil weg - unrealistisch, Schleifen und
Logik bleiben -, dann kommt die Liste auf 34,76 ms, das Raster auf
20,01 und die Galerie auf 33,36. **Ein Bild dauert 16,6 ms: es passt in
keinem Fall danach hinein.**

Der Rest ist Speicherbandbreite und das Warten auf den Bildwechsel, und
beides aendert keine Sprache. Ein Neubau wuerde 1,3 MB Python, 160
gruene Tests und jede dokumentierte Messung wegwerfen fuer etwas, das
die Grenze nicht verschiebt.

Die Antwort ist **nein**, und der Weg heisst: **weniger Bytes je
Schritt.** Genau das tut dieser Build.

---

## Nachtrag Build 301: es rechnet tatsaechlich nach

> "ja irgendwie baust du misst das scrollen seitlich im raster und der
> galerie war vor einigen builds deutlich besser !! das ist scheisse
> !!! fuehlt sich an als wuerde das frontend immer neu berechnen oder
> nachrechnen was auch immer !!!"

Er hat in **beidem** recht, und Abschnitt L aus Build 300 liefert zum
ersten Mal die Zahlen dafuer.

### Ursache 1: es rechnet wirklich nach, auf dem zweiten Kern

Der Schreib-Arbeiter hat **nie geprueft**, ob gerade gescrollt wird.
Aus seinem Bericht vom 31.10.:

| Quelle | Zahl |
|---|---|
| Abschnitt C | Miniatur packen und schreiben **709,73 ms** |
| Abschnitt B | "Miniaturen packen und schreiben 202,7 ms (21 x)" |
| Abschnitt J | `_schreib_arbeiter > _thumb_cache_put` **mitten im Scrollschritt** |
| Abschnitt H.1 | 2,69 ms je MB - und die Bandbreite ist geteilt |

Das Geraet hat zwei Kerne. Was Abschnitt L daraus macht:

| Ansicht | Mittel | groesstes |
|---|---|---|
| Liste raster | 22,67 ms | **68,08 ms** |
| Liste galerie | 36,10 ms | **72,94 ms** |
| Haupt liste | 31,95 ms | **107,08 ms** |

**Das Mittel ist in Ordnung, die Ausreisser sind es nicht.** Zwei bis
drei Mal so gross - und genau so fuehlt sich das an: ungleichmaessig,
nicht langsam. Der Zeiger bewegt sich in unregelmaessigen Spruengen.

Behoben: der Arbeiter pausiert, solange `ART._defer_uncached` gilt -
**derselbe** Schalter wie bei den Covern (Build 244) und der
Beschreibung (Build 300). Kein zweiter Merker; einer, der irgendwann
anders antwortet, waere der naechste Fehler.

Drei Details, die nicht beliebig sind:

* **Gewartet wird mit Zeitschranke** (`SCHREIB_PAUSE_TAKT = 50 ms`).
  Das ENDE des Scrollens ist kein Ereignis, das dort ankommt - es ist
  das Ausbleiben weiterer Tastendruecke. Ein `wait()` ohne Timeout
  wuerde bis zum naechsten eingestellten Auftrag verschlafen.
* **Obergrenze `SCHREIB_PAUSE_MAX = 3 s`.** Wer eine Taste minutenlang
  haelt, soll das Schreiben nicht fuer immer aufhalten.
* **Nach der Pause wird die Schlange erneut geprueft.** Sie kann
  waehrenddessen geleert worden sein - sonst ein `IndexError`, der nur
  beim Scrollen auftritt und deshalb in keinem Test auffaellt.

**Und es kostet nichts:** waehrend des Scrollens werden noch nicht
gerechnete Cover ohnehin uebersprungen. Der Arbeiter arbeitet fuer
SPAETER - also kann er auch spaeter arbeiten. Nebenbei ist es Punkt 1
der Prioritaetenliste des Nutzers, woertlich: *"Keine
Hintergrundaufgaben waehrend aktiver Eingabe, wenn sie die Bedienung
bremsen."*

### Ursache 2: der Boden fiel auf den nackten Mittelwert

`_tempo_anwenden()` hatte als harte Grenze `max(neu, gemessen)` - den
Messwert **ohne** die Reserve aus Build 93. Nachgerechnet:

| gemessen | Boden roh (x 1,15) | ausgegeben |
|---|---|---|
| 39,75 ms | 45,71 ms | **40,00 ms** |
| 46,32 ms | 53,27 ms | **46,32 ms** |

Die zweite Zeile ist der ganze Fehler: gefragt alle 46,32 ms, und genau
46,32 ms dauert ein Schritt **im Mittel**. Die Haelfte aller Schritte
ist langsamer als das Mittel - jeder davon staut sich.

Dieselbe Sorte Fehler wie Build 297, nur eine Etage tiefer: dort
teilten zwei Richtungen einen Messwert, hier wurde der Messwert ohne
Zuschlag benutzt. Beides laeuft auf "mehr anfordern als lieferbar"
hinaus.

### Und so erklaert sich "vor einigen Builds war es besser"

Build 297 hat `REPEAT_MESS_FENSTER_HOCH = 2` eingebaut: eine
Verlangsamung zaehlt nach zwei statt acht Schritten. Nachgerechnet mit
seinen Zahlen (Mittel 22,67 ms, Ausreisser 68,08 ms):

| | Messwert | Boden |
|---|---|---|
| ruhiger Lauf | 22,67 ms | 40,00 ms |
| nach EINEM Ausreisser | 45,38 ms | **52,18 ms** |
| 3 billige Schritte spaeter | 37,88 ms | 43,56 ms |
| 6 billige Schritte spaeter | 32,86 ms | 40,00 ms |

Ein einzelner Ausreisser hebt den Boden um ein Drittel und braucht
**sechs** billige Schritte zum Zurueckkommen. Weil der Schreib-Arbeiter
solche Ausreisser mehrmals je Sekunde erzeugt hat, **pendelte der Boden
dauernd** zwischen 40 und 52 ms.

Vor Build 297 (Fenster 8) wurden dieselben Ausreisser verschluckt und
fielen nicht auf. **Die beiden Aenderungen haben sich gegenseitig
verstaerkt** - 297 war richtig, hatte aber eine Voraussetzung, die
nicht erfuellt war: dass Ausreisser selten sind.

Die Abhilfe ist deshalb, die **Ausreisser** wegzunehmen und nicht die
Reaktion wieder traege zu machen. Fenster 2 bleibt; ohne Ausreisser
feuert es nie.

### Abschnitt L nachrechenbar gemacht - und zwei eigene Fehler dabei

In Build 300 stand bei **allen sechs** Ansichten 40,00 ms. Das ist aus
zwei voellig verschiedenen Gruenden moeglich (das Minimum greift - oder
es gab gar keinen Messwert und 80 ms wurden durch den Tempo-Faktor 2
geteilt), und welcher zutraf, liess sich nicht zurueckrechnen.

> Ein Wert, den man nicht zurueckrechnen kann, ist keine Messung.

Jetzt stehen Scrollgeschwindigkeit, Reserve, alle drei Boeden und je
Ansicht Schritt/noetig/Boden/reicht/groesstes da, dazu ein Teil 4 fuer
die Pausen des Arbeiters. Beim Umbau fanden sich zwei Fehler in meinem
eigenen Abschnitt:

1. **Der Boden wurde NACH der Messschleife gerechnet.** Dort stand dann
   der Eingabe-Zustand der ZULETZT gesetzten Ansicht. Sichtbar daran,
   dass "Haupt liste (down)" einen Boden von 250 ms bekam - den
   Seiten-Boden -, obwohl hoch/runter in der Liste eine einzelne Zeile
   bewegt. Jetzt wird er IN der Schleife gerechnet, wo der Zustand von
   selbst stimmt: `_schritt()` hat gerade gezeichnet, und der
   Zeichenweg meldet der Eingabe dabei die Seitenaktionen.
2. **Gemessen wurde immer mit `right`**, obwohl links/rechts in der
   LISTE eine Seitenaktion ist. Jetzt wird die Aktion aus
   `seiten_aktionen` abgeleitet.

Ein Zustand, den man nachbauen muss, ist ein Zustand, den man falsch
nachbaut.

### Eine Lehre zum Pruefstand selbst

`tools/_harness.py` friert `time.monotonic` **global** ein, und der
Schreib-Arbeiter liest dieselbe Uhr. Meine Pausen-Obergrenze lief im
Test also nie ab - der erste Lauf hing endlos, ohne eine Zeile
Ausgabe. Kein Fehler im Code, eine Eigenschaft des Pruefstands.

Der Test stellt die Uhr jetzt ausdruecklich weiter und prueft damit
gleich mit, dass die Obergrenze ueberhaupt an der Uhr haengt: das
Scrollen laeuft dabei WEITER, und der Arbeiter muss trotzdem
loslegen.

### Was die Suite gefunden hat

`test_version_einheitlich.py` war rot: mein Update-Text hatte 228
Zeichen, das Popup fasst auf HDMI 216. Der Rest waere dem Nutzer mitten
im Satz abgeschnitten worden. Dafuer ist der Test da.

---

## Nachtrag Build 302 - der Regler war tot, und der Takt pendelte

**Befund des Nutzers, zum vierten Mal in Folge:** *"scrollt immer noch
so scheisse !!!!! wie gesagt das war vor einigen builds viel besser !!
echt mist gebaut wurde da!!"*

**Er hat recht - aber nicht aus dem Grund, den die Builds 298 bis 301
vermutet haben.** Erster Schritt war deshalb, die eigene Vermutung zu
widerlegen statt sie weiterzuverfolgen. Aus den Projektunterlagen:

| | damals | Bench 16 |
|---|---|---|
| Rasterschritt (Build 216) | 67,00 ms | 20,32 ms |
| Haupt galerie (Build 236) | 41,89 ms | 28,78 ms |
| Haupt galerie (Build 237) | 34,15 ms | 28,78 ms |

Das Zeichnen ist in **jedem** Vergleich schneller geworden. Es war nie
das Zeichnen. Es war die Frage, **wann ueberhaupt gefragt wird** - und
dort lagen zwei Fehler.

### Fehler 1: eine starre Grenze hat die Einstellung aufgehoben

Aus seinem Abschnitt L, bei Scrollgeschwindigkeit **2.00**:

```
Liste raster  (right)  Schritt 20,32 ms  noetig 23,37 ms  Boden 40,00 ms
Haupt raster  (right)  Schritt 21,38 ms  noetig 24,59 ms  Boden 40,00 ms
Haupt liste   (down)   Schritt 21,81 ms  noetig 25,09 ms  Boden 40,00 ms
```

Dreimal "noetig" weit unter "Boden". Ursache ist die letzte Zeile von
`_tempo_anwenden()`:

```python
return min(REPEAT_FLOOR_MAX, max(minimum, neu))
```

mit `minimum = REPEAT_FLOOR_MIN = 0.04`. `max(40, 23,37)` ist 40 - der
Faktor 2.0 wurde vollstaendig eingesammelt. **Und zwar umso wirksamer,
je billiger das Zeichnen wurde:** die Verbesserungen der Builds 296 bis
301 waren messbar da und verschwanden hinter dieser Zeile.

**Die Pruefung vorweg, dass es keine neue Regression ist:** `git log`
zeigt `REPEAT_FLOOR_MIN = 0.04` und die Schlusszeilen von
`_tempo_anwenden()` identisch bei den Builds 275, 276, 294 und 295.
Der tote Regler ist **alt**. Was neu ist, ist nur, wie stark er stoert
- weil das Zeichnen inzwischen so viel billiger ist.

**Die beiden Minima sind nicht dasselbe**, und das ist der Kern der
Behebung:

* `REPEAT_FLOOR_PAGE` (250 ms) ist eine **menschliche** Grenze. Wer
  mehr als vier ganze Seiten je Sekunde springt, kann nicht mehr
  lesen, wo er gelandet ist. Unangetastet.
* `REPEAT_FLOOR_MIN` (40 ms) ist nur ein **Rausch-Schutz** fuer die
  Vorgabe. Liegt eine Messung vor **und** hat der Nutzer ausdruecklich
  schneller gestellt, ist die Messung die bessere Auskunft.

Die neue Untergrenze ist `REPEAT_FLOOR_BILD = 1/60` - eine
Bildperiode. Nicht aus Geschmack: mehr als ein Schritt je ausgegebenem
Bild ist **nicht darstellbar**. Eine Grenze, die man begruenden kann,
ist einer runden Zahl immer vorzuziehen. In der Praxis bindet sie nie;
wirksam bleibt `gemessen * REPEAT_MESS_RESERVE`.

### Fehler 2: ein Mittelwert ist fuer eine Frist die falsche Groesse

**Das fiel erst beim Nachrechnen der eigenen Behebung auf**, und es
haette Fehler 1 allein zu einem Rueckschritt gemacht:

```
Tempo 1.0: Ruhe 40,00 ms -> ein Ausreisser 46,43 ms ( +16 %), zurueck nach  3
Tempo 2.0: Ruhe 23,37 ms -> ein Ausreisser 46,43 ms ( +99 %), zurueck nach 30
```

Je naeher der Boden an der Lieferzeit liegt, desto mehr faellt ein
Pendeln auf. Mit Fehler 1 behoben und sonst nichts haette **ein
einziger** teurer Schritt den Abfrageabstand verdoppelt und eine halbe
Sekunde gebraucht - genau das gemeldete "ungleichmaessig".

Gesucht ist kein Durchschnitt, sondern eine **Frist**: in welcher Zeit
ist ein Schritt *fast immer* fertig? Ein Mittelwert beantwortet eine
andere Frage, und seine Antwort ist per Definition in der Haelfte der
Faelle zu knapp. `REPEAT_MESS_RESERVE` (15 %) war der Versuch, das
auszubuegeln - bei einer Spanne von Faktor drei (20,32 gegen 60,43 ms)
buegelt das nichts gerade.

Seit Build 302 werden die letzten `REPEAT_MESS_FENSTER` Messungen
aufgehoben, und massgeblich ist der **zweitgroesste** darin
(`REPEAT_MESS_AUSREISSER = 1`). Damit sind beide Zusagen zugleich zu
haben, um die seit Build 93 und 297 gerungen wird:

| | Build 93 | Build 297 | Build 302 |
|---|---|---|---|
| ein Ausreisser hebt den Boden um | 1/8 der Strecke | 1/2 der Strecke | **gar nicht** |
| anhaltende Verlangsamung erfasst nach | 8 Schritten | 3 Schritten | **2 Schritten** |

Mit einem Mittelwert war das nicht zu haben: dort sind "reagiert
schnell" und "laesst sich nicht kapern" **dieselbe Schraube in zwei
Richtungen**. Mit einem Quantil sind es zwei verschiedene Dinge - wie
oft etwas teuer ist, und wie teuer.

**Der ehrliche Preis**, und er steht auch im Changelog: bei einer
Verlangsamung INNERHALB einer Richtung reagiert die neue Form einen
Schritt spaeter als Fenster 2 (Schritt 2 statt teilweise schon
Schritt 1). Das ist keine Nachlaessigkeit, sondern unvermeidlich: aus
**einer** Messung laesst sich ein Ausreisser nicht von einem Trendbeginn
unterscheiden. Die zweite Messung ist der frueheste ehrliche Zeitpunkt.
Ein Schritt zu schnell gefragt kostet eine Wiederholung in der
Warteschlange, die der Leerlauf aus den Builds 277/280 abraeumt; das
Pendeln kostete 30 Schritte.

### Was der Test gefunden hat

`test_vsync_und_wiederholrate.py` Test 12 wurde rot - mit der Ausgabe
`40 -> 40 -> 40 -> ... ms`. Die Zusage lautete *"jeder billige Schritt
senkt den Boden wieder"*, geprueft als **streng fallende** Folge. Sie
setzte voraus, dass der Ausreisser den Boden ueberhaupt erst anhebt.
Seit Build 302 tut er das nicht mehr - der Test meldete also die
Verbesserung als Fehler.

Dieselbe Lage wie `test_cover_panel.py` in Build 299, und dieselbe
Antwort: **strenger fassen, nicht loeschen.** Aus einer Zusage wurden
drei:

1. ein Ausreisser bewegt den Boden **gar nicht** (vorher: "um weniger
   als die halbe Strecke"),
2. keine Ratsche - kein billiger Schritt hebt ihn,
3. **neu, Test 12c:** der **zweite** teure Schritt wirkt sofort.

Punkt 3 ist die Gegenprobe, ohne die Punkt 1 auch durch eine Mechanik
zu bestehen waere, die Messungen schlicht ignoriert. "Bewegt nichts"
ist auch wahr, wenn nie etwas etwas bewegt.

### Und am Bench dieselbe Sorte Fehler wie in Build 301

Abschnitt L speiste bisher den **Mittelwert** achtmal in
`zeichenzeit_melden()`. Das war richtig, solange der Boden an einem
Mittelwert hing - bei echten Werten waere dasselbe herausgekommen. Seit
Build 302 haengt er an einem Quantil, und **ein achtmal wiederholter
Mittelwert hat per Bauart keine Streuung**: der Bericht haette genau die
Groesse verschwiegen, um die es geht.

Jetzt gehen die tatsaechlich gemessenen Luecken hinein, in ihrer
Reihenfolge, und die Tabelle zeigt **Frist** neben **Mittel**. Liegen
sie zusammen, laeuft es ruhig; ist die Frist viel groesser, ist
mindestens jeder vierte Schritt teuer - und das kommt dann nicht aus
der Wiederholrate, sondern von etwas, das nebenher laeuft.

Dazu muss der Bench beim Umhaengen auch `_zeichenproben` sichern und
leeren, sonst zaehlen die Werte der **vorigen** Ansicht mit. Das ist
wortgleich der Fehler, den Build 301 eine Ebene darueber behoben hat.

### Neue und geaenderte Pruefungen

* **neu** `tools/test_scrolltempo_wirkt.py` - 20 Pruefungen, alle mit
  **seinen** Messwerten aus Abschnitt L statt mit erfundenen: die
  Einstellung wirkt; sie wirkt nie zu weit (6 Ansichten x 5 Stufen
  gegen Frist x Reserve und gegen die Bildperiode); die Seitengrenze
  bleibt; bei 1.0 kommt bitgenau der Wert von Build 301; der Regler hat
  keinen Knick; ein Ausreisser bewegt nichts, zwei schon; und am
  Quelltext, dass die Grenzen dort stehen, wo sie wirken.
* **geaendert** `tools/test_vsync_und_wiederholrate.py` - Test 12 neu
  gefasst, Test 12c neu.

---

## Nachtrag Build 303 - zwei Messungen, die nichts gemessen haben

Der Nutzer hat nach Build 302 drei Punkte ausgewaehlt: *Galerie und
Liste schneller*, *beweisen, dass die Pause wirkt*, *Start
beschleunigen*. Der zweite und der dritte sind erledigt. Beim ersten
hat sich beim Nachsehen herausgestellt, dass **zwei meiner eigenen
Messungen in die Irre fuehren** - und das ist der eigentliche Inhalt
dieses Nachtrags.

### Fehler 1: "KEIN C-Aufruf" war falsch, nicht leer

In seinem Bericht steht bei dem groessten Posten eines
Listen-Schritts:

```
karte_mit_schatten  769x945  1.00 x  7.853 ms
   davon im groessten Posten (karte_mit_schatten):
     KEIN C-Aufruf - das Fuellen laeuft hier in
     Python, und dann erklaert die Flaeche nichts.
```

Daraus habe ich zuerst geschlossen, die Kartenvorlage aus Build 299
greife nicht. **Nachgezaehlt im Container trifft sie 7 von 7 Mal.**

Der Haken von Abschnitt K sitzt am C-**Fueller**
(`flaechen_fueller`). Seit Build 299 wird die Karte aber aus einer
Vorlage **kopiert** - sie geht durch den **Zeilenkopierer**, und der
war nicht eingehakt.

> Eine Messung, die die Haelfte der Wege nicht kennt, liefert keinen
> leeren Wert, sondern eine falsche Auskunft.

Und auf die hin haette man an der richtigen Stelle das Falsche getan:
die Vorlage "reparieren", die laengst funktioniert. Behoben - der
Zeilenkopierer ist jetzt genauso eingehakt, und bei einem Posten, der
dort hineingeht, steht die Zahl der Aufrufe, der Zeilen und der
**Megabyte**.

### Was dabei an echter Auskunft herauskam

```
Karte 769x945 = 2.77 MB voll
  ohne Aussparung                      2.83 MB  ->  7.28 ms
  mit Cover-Aussparung 578x770         1.13 MB  ->  2.91 ms
  mit Kasten-Aussparung (Build 244)    0.52 MB  ->  1.34 ms
```

Umgerechnet mit **seinem** Wert (H.1: 2,55 ms je MB im RAM). Gemessen
hat sein Geraet 7,85 ms - das Modell sagt 7,28. **Die Karte haengt an
der Speicherbandbreite**, nicht an einem langsamen Weg. Damit gibt es
genau einen Hebel, und es ist derselbe, der bei der C++-Frage
herauskam: *weniger Byte*.

Die Aussparung entscheidet dabei **60 bis 82 Prozent** der
Kartenbytes. Ob sie beim Scrollen mitgegeben wird, haengt an `_kurz`
in `frontend.py` - und **das ist im Container nicht zu entscheiden**:
der Pruefstand hat keine Cover, also gibt der Aufrufer die Aussparung
dort zu Recht nie mit (gezaehlt: 0 von 6).

**Also nicht gebaut.** Zwei Wege liegen bereit - das Band in C
fuellen statt kopieren (ein Fuellen bewegt N Byte, eine Kopie 2N), und
die Aussparung oefter mitgeben. Welcher gewinnt, kippt mit genau
dieser Zahl: bei voller Karte spart das Fuellen rund 2,4 ms, bei
greifender Aussparung ist die Kopie um 0,6 ms besser. **Eine
Aenderung, die je nach einer unbekannten Zahl in beide Richtungen
wirkt, wird nicht geraten** - das war Build 300, und der Nutzer hat
dafuer deutliche Worte gefunden. Abschnitt K nennt jetzt "mit
Aussparung gerufen x von y mal"; der naechste Bericht entscheidet es.

### Fehler 2: eine Zahl, die in jedem Fall 0 ist

```
4) Hintergrundarbeit waehrend der Eingabe (Build 301)
   Pausen des Schreib-Arbeiters        0
```

Zweimal hintereinander, in Bench 16 und 17. Der Text darunter sagte
sogar selbst, warum: *"Beim Bench haelt niemand eine Taste, also ist 0
hier der NORMALFALL"*. Zwei Builds lang war damit unbekannt, ob die
Pause aus Build 301 im Betrieb ueberhaupt etwas tut.

> Eine Zahl, die in jedem Fall 0 ist, ist keine Messung.

Jetzt wird der Hergang nachgestellt, in dieser Reihenfolge:

1. **langsam blaettern** - der Arbeiter bekommt Auftraege,
2. **Taste halten** - er muss pausieren.

Die zweite Haelfte allein zeigte nichts: waehrend des Scrollens werden
noch nicht gerechnete Cover uebersprungen (Build 244), es kommen also
keine neuen Auftraege dazu. Genau darum muss die Schlange **vorher**
gefuellt werden - das war beim ersten Entwurf nicht so, und er zeigte
weiter 0.

Der Zustand wird **hergestellt, nicht umgangen**: gesetzt wird
`_last_input_time`, woraus der Zeichenweg `_defer_uncached` selbst neu
rechnet. Ein von Hand gesetzter Schalter hat in Build 300 schon einmal
einen Test gruen gemacht, der nichts prueft.

Und der Bericht deutet das Ergebnis selbst - in drei Faellen, weil
"0 Pausen" drei verschiedene Dinge heissen kann: leere Schlange (kein
Befund), Pausen gezaehlt (Beweis), oder Auftraege da und trotzdem
keine Pause (dann ist Build 301 wirkungslos und `_navigation_aktiv()`
ist nachzusehen).

### Der Start: 465 ms, in denen nichts geschah

```
F9 eingespeist                   218 ms   12 %
Restfrist fuer MiSTer abgewartet 247 ms   14 %
davon scan_games()               538 ms   29 %
Start bis Kategorien bereit     1825 ms
```

218 + 247 = **465 ms reines Schlafen** - `time.sleep()` vor und nach
der F9-Injektion. Gleich daneben der groesste Einzelposten des ganzen
Starts. Dasselbe Muster wie Build 292, eine Etage hoeher:

> Die Zeit bleibt, die Untaetigkeit nicht.

`scan_games_vorladen()` stoesst das Einlesen in einem Faden an, bevor
das F9 rausgeht. Schlafen gibt die GIL frei, also laeuft der Faden in
diesen 465 ms wirklich - und das Geraet hat zwei Kerne.

**Die ganze Vorsicht steckt in einer Einschraenkung:** `scan_games()`
hat zwei Gesichter. Passt der Fingerabdruck, ist es reine Dateiarbeit.
Passt er nicht, **wartet** es auf USB oder NAS und **zeichnet** dabei
(`warte_cb`, `progress_cb`). Zeichnen aus einem Faden, waehrend der
Hauptfaden gerade die Konsole uebernimmt und das erste Bild noch nicht
steht, waere die Sorte Fehler, die man nicht mehr findet.

Der Vorlauf nimmt deshalb **nur** den schnellen Weg und gibt beim
ersten Zweifel auf: stimmt die Signatur nicht, liefert er nichts und
veraendert nichts. Das ist nicht als Kommentar zugesagt, sondern als
**Struktur geprueft** - `tools/test_vorlauf_spieleliste.py` liest den
Syntaxbaum von `scan_games_vorladen()` und vergleicht alle
aufgerufenen Namen gegen eine Liste. Wer dort spaeter ein Warten oder
ein Zeichnen hineinschreibt, macht den Test rot.

**Und er behauptet nichts.** Gemessen wird, wie lange der Hauptfaden am
Ende doch noch warten musste; Abschnitt A nennt die drei Zahlen. Steht
dort eine grosse Restwartezeit, hat die Ueberlappung **nicht**
funktioniert - das soll zu sehen sein und nicht geglaubt werden
muessen. Nach Build 300 ist das keine Hoeflichkeit mehr.

### Noch eine Lehre zum Pruefstand

Die erste Fassung von Test 6 liess den Vorlauf "lange brauchen", mit
`time.sleep(0.12)`. Gemessen wurden **0 ms**: `tools/_harness.py`
friert `time.monotonic` global ein **und** macht `time.sleep()` zu
einem Nichts. In Build 301 hat dieselbe Eigenschaft einen Test endlos
haengen lassen.

Ein Wettrennen waere die falsche Antwort gewesen - ob der Faden beim
Abholen noch laeuft, entschiede sonst die Zufaelligkeit der
Umschaltung, und ein Test, der manchmal gruen ist, prueft nichts. Also
tritt an die Stelle des Fadens eine Attrappe, deren `join()` die Uhr
weiterstellt. Damit ist genau das geprueft, was zaehlt: dass die
Messung das Abholen **umschliesst**.

### Abschnitt J nennt jetzt Bytes

Fuer die C++-Frage wurde an seinen Zahlen nachgerechnet, dass
`restore`, `flip`, `text` und `karten` schon durch libdragend laufen -
66 bis 75 Prozent eines Schritts. Uebrig bleibt dann ein Hebel:
weniger Byte. Nur stand im Bericht bei `restore` und `karten` die Zahl
der **Zeilen** und beim Flip die der **Megabyte** - drei Posten, zwei
Masseinheiten, keine Summe.

Jetzt stehen sie in derselben Einheit, mit dem Preis dieses Geraets
daneben, und dazu "= x Bildschirme je Schritt". Der groesste Posten
dieser Zeile ist die naechste Aufgabe, belegt statt geraten.

Dafuer gibt es eine neue Konstante, und sie ist der Grund, warum die
Rechnung vorher nicht aufging:

```python
MS_JE_MB     = 2.1    # Fuellen - geschrieben werden N Byte
MS_JE_MB_KOPIE = 2.55 # Kopieren - gelesen N, geschrieben N, also 2N
```

Mit dem Fuell-Preis gerechnet kaeme eine Kopie um ein Fuenftel zu
billig heraus. Solche stillen Verwechslungen machen aus einem Modell
eine Ausrede.

### Neue und geaenderte Pruefungen

* **neu** `tools/test_vorlauf_spieleliste.py` - 25 Pruefungen: der
  Vorlauf kann den langsamen Weg nicht nehmen (als Syntaxbaum
  geprueft), liefert bei passendem Fingerabdruck, gibt sonst auf,
  ueberlebt einen Fehler, wird von `force=True` ignoriert, laeuft als
  daemon, misst seine Restwartezeit, und im Startweg steht der Anstoss
  vor der Frist.
* **geaendert** `tools/test_nachscan.py` - der Test war rot, und zwar
  aus einem Grund, der nichts mit seinem Gegenstand zu tun hatte: er
  schnitt den Quelltext mit `split("def scan_games")` auf, und
  `scan_games_vorladen()` steht davor. Drei Pruefungen wurden rot, ohne
  dass an `scan_games()` eine Zeile anders war. Jetzt ueber
  `koerper()` aus `tools/_quelle.py` - namensgenau statt auf den
  Namensanfang.

  **Die Falle bleibt anderswo gestellt:** durchgezaehlt stehen in den
  Pruefungen **65** solche Textschnitte auf einen Funktionsnamen. Heute
  ist keiner davon mehrdeutig (nachgesehen: `_abschnitt_b` gegen
  `_abschnitt_bestand` liegen in verschiedenen Dateien), aber jeder
  neue Name, der auf einem alten aufbaut, kann einen davon umwerfen -
  oder, schlimmer, ihn gruen lassen und dabei die falsche Funktion
  pruefen. Das ist wortgleich der Befund aus Build 298. Wer einen
  dieser Tests ohnehin anfasst, stellt ihn bitte auf `koerper()` um.

---

## Nachtrag Build 304 - der Container ist nicht das Geraet

Im Bericht des Nutzers zu Build 303 stand:

```
ABSCHNITT K ABGEBROCHEN: TypeError: 'staticmethod' object is not callable
```

Und weil der Wiederherstell-Zweig denselben Fehler machte, blieb die
Framebuffer-Instanz fuer den **Rest des Laufs** kaputt: vier von sechs
Ansichten in Abschnitt L fielen mit aus, und Teil 4 - der Beweis, um
den es in Build 303 ueberhaupt ging - meldete "nicht abfragbar". **Mein
Fehler, in meiner eigenen neuen Zeile.**

### Was falsch war

```python
fbo.zeilen_kopierer = staticmethod(_haken_kopierer)   # FALSCH
fbo.zeilen_kopierer = _haken_kopierer                 # richtig
```

`staticmethod` ist ein **Deskriptor**, und das Protokoll, das daraus
wieder eine Funktion macht, laeuft nur bei einem Zugriff ueber die
**Klasse**. Gesetzt wurde hier auf eine **Instanz** - danach liegt das
staticmethod-Objekt selbst im Instanz-Verzeichnis.

Die fuenf echten Stellen im Projekt machen es richtig und sehen alle
so aus:

```python
Framebuffer.zeilen_kopierer = staticmethod(_c_zeilen_kopieren)
```

Dazu kam ein zweiter Fehler im Aufraeumen: zurueckgestellt wurde
wieder **auf die Instanz**, womit ein Eintrag im Instanz-Verzeichnis
die Klasse dauerhaft ueberdeckte. Jetzt wird der Eintrag **weggenommen**
(`del`), wenn vorher keiner da war.

### Warum der Test das nicht gefunden hat

`tools/test_bench.py` enthaelt die richtige Pruefung, und zwar schon
lange:

```python
check("kein Abschnitt ist abgebrochen", "ABGEBROCHEN" not in text)
```

Sie war **gruen**. Der Grund:

| | |
|---|---|
| Geraet des Nutzers | **Python 3.9.6** (der Bench schreibt es in den Kopf) |
| Entwicklungscontainer | **Python 3.13** |

**Ab Python 3.10 ist ein staticmethod-Objekt aufrufbar, davor nicht.**

> Ein Test ist nur so gut wie die Maschine, auf der er laeuft.

Das ist dieselbe Sorte Befund wie Build 298 ("gruen aus dem falschen
Grund"), nur eine Ebene tiefer: dort war die Pruefung falsch gebaut,
hier ist die **Umgebung** eine andere. Und es ist derselbe Fehler wie
Build 300, nur in einer anderen Richtung - dort war eine
Container-MESSUNG kein Beweis fuer das Geraet, hier ist ein
Container-LAUF keiner.

### Das Tor dagegen: tools/test_python39.py

Vier Pruefungen, und die erste traegt die Hauptlast:

1. **Jede** Datei unter `frontend/` und `tools/` wird mit
   `ast.parse(quelle, feature_version=(3, 9))` gelesen. Damit lehnt
   **Python selbst** ab, was es in 3.9 nicht gab - `match/case`,
   `except*`, und was spaeter dazukommt. Keine Liste, die ich pflegen
   muss. Durchgezaehlt: 254 Dateien.
2. Kein `staticmethod(...)` wird an etwas anderes als ein
   **Klassen**attribut zugewiesen - genau der Fehler oben, und er ist
   **keine Syntax**, faellt also durch Tor 1.
3. Eine kurze, benannte Liste von Funktionen, die es in 3.9 noch nicht
   gab (`itertools.pairwise`, `int.bit_count`, `zip(strict=...)`,
   `enum.StrEnum`, `itertools.batched`, ...). Bewusst **kurz**:
   Vollstaendigkeit waere nicht zu pflegen, und eine Liste, die man
   fuer vollstaendig haelt, ist schlimmer als eine, von der man weiss,
   dass sie es nicht ist.
4. Der Bench schreibt die Python-Fassung weiter in den Kopf - **ohne
   diese Zeile waere der Befund nicht zu finden gewesen.**

**Und die Gegenprobe ist gelaufen:** der Fehler wurde wieder
eingebaut, der Test wurde rot und nannte Datei und Zeile. Ein Test,
der nicht fehlschlagen kann, beweist nichts.

### Noch ein eigener Fehler, beim Nachdenken gefunden

Die Byte-Zeile aus Build 303 nannte fuer `Liste liste`
`karten 2.94 MB`. Daraus wollte ich lesen, ob die Aussparung greift -
**und das war nicht zu lesen.** Gezaehlt wurde `w * h * 4`, also die
Flaeche, die die Karte **einnimmt**. Die ist dieselbe, ob gespart wird
oder nicht.

> Eine Zahl, die bei beiden Antworten gleich aussieht, beantwortet die
> Frage nicht.

Jetzt stehen beide da - Flaeche und die Bytes, die der Zeilenkopierer
im Auftrag der Karte wirklich bewegt hat. Und die Deutung unterscheidet
**drei** Faelle, denn die erste Fassung hat zwei davon verwechselt und
bei 0 kopierten Byte "100 % gespart" geschrieben:

| kopiert | heisst |
|---|---|
| ~0 | die Vorlage ist gar nicht im Spiel - die Karte wird **gefuellt**. Nicht schlechter (ein Fuellen bewegt N Byte, eine Kopie 2N), nur ein anderer Hebel. |
| ~Flaeche | die Vorlage kopiert, die **Aussparung greift nicht** - das ist dann der groesste einzelne Hebel. |
| deutlich darunter | die Aussparung greift, und der Bericht nennt die Quote. |

### Neue und geaenderte Pruefungen

* **neu** `tools/test_python39.py` - siehe oben.
* **geaendert** `frontend/fe/bench.py` - der Haken ohne
  `staticmethod()`, das Aufraeumen mit `del`, und Abschnitt J mit
  Flaeche **und** kopierten Byte.

---

## Nachtrag Build 305 - null von zwanzig

Abschnitt K lief in Bench 18 zum ersten Mal mit eingehaktem
Zeilenkopierer, und er hat zwei Dinge gesagt, die beide Builds vorher
nur vermutet hatten.

### Was Build 303 vermutet hat, und was davon falsch war

Build 303 schrieb: *"die Karte haengt an der Speicherbandbreite, nicht
an einem langsamen Weg. Damit gibt es genau einen Hebel: weniger
Byte."* Aus seinem Bericht:

```
Liste liste    karte_mit_schatten 769x945            9.628 ms
  C-ZEILENKOPIERER: 4.0 Aufrufe, 1626 Zeilen, 1.06 MB
  Modell daraus (2.55 ms/MB Kopie)                   3.65 ms
  gemessen                                           9.63 ms
  ungeklaert                                         5.98 ms
  mit Aussparung gerufen       20 von 20 mal
```

**Die Aussparung greift in der Liste in JEDEM Schritt** - und dann
erklaeren die Bytes nur **38 Prozent** der Kosten. Die Vermutung aus
Build 303 war fuer die Listenansicht also falsch; dort liegt der
Hebel nicht bei den Byte.

Richtig war sie fuer den Fall OHNE Aussparung - und genau den hat
derselbe Abschnitt gleich daneben gefunden.

### Null von zwanzig

```
Liste galerie  karte_mit_schatten 378x492            3.630 ms
  C-ZEILENKOPIERER: 1.0 Aufrufe, 501 Zeilen, 0.74 MB
  mit Aussparung gerufen       0 von 20 mal
```

Und dasselbe in `Haupt galerie` (Abschnitt J: *"die AUSSPARUNG greift
NICHT"*). **Die Galerie hat die Aussparung aus Build 234/238 nie
benutzt** - und zwar nicht aus einem Grund, sondern aus einer
**Reihenfolge**:

```python
fb.karte_mit_schatten(...)                    # erst die Karte
art, verzoegert = self._ansicht_cover(...)    # dann das Cover holen
```

Wer noch nicht weiss, wo das Cover hinkommt, kann seine Flaeche nicht
aussparen. Genau diesen Tausch hat **Build 234** fuer die
Boxart-Spalte schon gemacht; im Quelltext steht dort bis heute
*"VERSCHOBEN (Build 234): die Karte wird erst gezeichnet, wenn
feststeht, WO das Cover hinkommt"*. In der Galerie blieb er aus.

> Weil die Aussparung dort nie griff, ist auch nie aufgefallen, dass
> sie fehlt.

Behoben in beiden Galerien (Spiele und Kategorien). Gemessen in
Bytes, umgerechnet mit **seinem** Wert (2,55 ms je MB):

```
mit Aussparung    0.97 MB
ohne Aussparung   1.48 MB
gespart           0.51 MB  = 1.31 ms je Karte auf seinem Geraet
```

Die Ersparnis ist **genau die Cover-Flaeche** (537.600 Byte) - nicht
mehr, nicht weniger. Mehr auszusparen als verdeckt wird, waere der
Fehler.

### Der Nachweis ist ein Byte-Vergleich, keine Behauptung

`tools/test_galerie_aussparung.py` zeichnet dieselbe Galerieseite
zweimal - einmal mit, einmal mit erzwungen abgeschalteter Aussparung -
und vergleicht **8.294.400 Byte**. Sie sind gleich.

Das ist die ganze Zusage der Aussparung, und dieses Projekt hat
dreimal Reste in Ecken gejagt, die kleiner waren als ein Streifen: in
Build 299 waren es **69 Byte** an einer unteren Kartenecke, und
gefunden hat sie genau so ein Vergleich.

**Der Test schiebt ein Cover unter**, und das ist der Grund, warum die
Untersuchung in Build 303 noch gescheitert ist (*"im Container nicht
zu entscheiden"*): `tools/_harness.py` hat keine Artwork-Dateien, also
liefert `_ansicht_cover()` dort nichts, also wird die Aussparung gar
nicht berechnet - und zwei Laeufe ohne Cover vergliechen zweimal
denselben Weg. Das erzeugte Cover hat **wechselnde Farbwerte**, damit
ein nicht uebermalter Streifen auffaellt und nicht zufaellig die Farbe
der Karte darunter traegt.

Dazu Test 4, und der ist der wichtigere Teil: **ohne Cover wird nicht
ausgespart.** Das ist der Scroll-Fall - wird das Cover uebersprungen
(Build 244), steht in dem Kasten nichts, was die Karte verdecken
wuerde.

### Und die sechs Millisekunden, die noch fehlen

Fuer die Listenansicht bleibt der Befund offen: 9,63 ms gemessen,
3,65 ms durch Bytes erklaert. Abschnitt K zerlegt das jetzt mit
**demselben Werkzeug wie Build 270**, der bei `rect_viele` genau diese
Frage geklaert hat (*"im C-Fueller selbst"* gegen *"davor in
Python"*). Eingehakt sind die zwei Stellen, an denen die Vorlage
arbeitet:

* `_karte_vorlage()` - anlegen **oder** im Zwischenspeicher finden.
  Gezaehlt wird der Neubau daran, dass der Vorlagenspeicher gewachsen
  ist, nicht an einer Uhr. Ein Neubau rendert die ganze Karte samt
  Schattenringen; passiert das auch nur jeden zwanzigsten Schritt,
  steht es im Mittel.
* `_karte_teile()` - die bis zu vier Scheiben je Aussparung,
  zwischengespeichert nach `lueck_rel`. **Die Cover-Groesse wechselt
  von Spiel zu Spiel**, also kann dieser Speicher bei jedem Schritt
  daneben liegen. Das ist der erste Verdaechtige.

Und darunter "Rest in Python". Ist der der groesste Posten, hilft kein
kleineres Rechteck - dann ist die Vorbereitung teuer.

**Nicht geraten, nicht gebaut.** Der naechste Bericht sagt, welcher
der drei es ist.

### Was im Container nicht zu pruefen war - und was stattdessen geprueft wurde

Im Bench des Containers kommt die Kartenvorlage nicht zum Einsatz (der
Hintergrund liegt dort nicht im `_rowcache`), die neue Aufteilung
zeigt also nichts. Nach Build 304 wollte ich das nicht ungeprueft
ausliefern.

Geprueft wurde deshalb das, was dort zu pruefen ist - und zwar durch
**Aufrufen**, nicht durch Nachdenken: die Haken werden mit 9
Argumenten korrekt gebunden, und nach dem Aushaengen arbeitet
`_karte_vorlage()` weiter.

### Die Regel von beiden Seiten

Beim Schreiben des neuen Tests lief mir der **umgekehrte** Fehler aus
Build 304 in die Hand:

```
TypeError: _kop() takes 8 positional arguments but 9 were given
```

| | |
|---|---|
| Build 304 | `staticmethod` auf eine **Instanz** -> auf Python 3.9 nicht aufrufbar |
| Build 305 | **ohne** `staticmethod` auf die **Klasse** -> Python schiebt `self` davor |

Dieselbe Regel, zweimal verfehlt: das Deskriptor-Protokoll laeuft bei
**Klassen**zugriffen, nicht bei Instanzzugriffen. Auf der Klasse MUSS
`staticmethod` stehen, auf einer Instanz DARF es nicht.

### Und ein Tor gegen den Build-304-Fehler

`tools/test_bench.py` hat zwei Pruefungen dazubekommen, und sie
sichern das, was am **Bericht** nicht zu sehen ist:

1. kein Abschnitt wurde wegen eines `TypeError` uebersprungen - im
   Bericht vom 31.10. standen genau so vier Ansichten,
2. **Test 1b, geprueft am Objekt statt am Text:** nach dem Lauf muss
   jede eingehakte Hilfsfunktion wieder die Originalfunktion sein, im
   Instanz-Verzeichnis darf kein `zeilen_kopierer` liegen, und eine
   Karte muss sich noch ueber die Vorlage zeichnen lassen.

Dass der Bench einen Abschnitt verliert, ist verkraftbar - so ist er
gebaut. Dass er dabei das **Messobjekt beschaedigt**, ist es nicht,
und genau das sieht man am Bericht nicht: die folgenden Abschnitte
melden nur "uebersprungen".

**Gegenprobe gelaufen:** der Fehler aus Build 303 wurde wieder
eingebaut, Test 1b wurde rot.

### Neue und geaenderte Pruefungen

* **neu** `tools/test_galerie_aussparung.py` - 11 Pruefungen, darunter
  der Byte-Vergleich ueber 8.294.400 Byte.
* **geaendert** `tools/test_bench.py` - Test 1b und die
  TypeError-Zeile.

---

## Nachtrag Build 306 - zwei Messungen, die seit Monaten gelogen haben

Nutzermeldung vom 07.11., und sie ist praezise:

> "in jeder listenansicht wenn ich hoch und runter scrolle und dann mal
> eine richtung oben oder unten gedrueckt halte und dann nach oben
> gedrueckt halte reagiert manchmal die eingabe ueberhaupt nicht! oder
> sehr langsam und dauert lange"

Abschnitt L soll genau das erklaeren. Er konnte es nicht, und zwar aus
zwei Gruenden, die beide meine sind.

### Fehler 1: `Offene Eingabegeraete 0` - in jedem Bericht

```python
geraete = list(getattr(inp, "devs", []) or [])     # FALSCH
```

Ein Feld namens `devs` hat `fe/input.py` **nie** gehabt. `read_action()`
arbeitet mit `self.devices` (ein dict, angelegt in `__init__`).
`getattr()` liefert dann die Vorgabe - eine leere Liste.

> `getattr()` mit Vorgabe ist dafuer gebaut, eine aeltere Fassung zu
> ueberleben. Dabei verschweigt es einen Tippfehler.

**Und es war nicht nur eine falsche Zahl.** Teil 1 desselben Abschnitts
misst "ein Blick ohne Warten" - und ohne ein einziges Geraet nimmt
`read_action()` den Zweig

```python
if not fds:
    time.sleep(...)
```

Gemessen wurde also der Preis des **leeren** Wegs, nicht der Preis, auf
seine Pads zu sehen. In genau dem Abschnitt, der die
Eingabe-Verzoegerung erklaeren soll. Dieselbe Sorte wie der tote Haken
unten: der Wert sah nach "nichts zu berichten" aus, war aber "nicht
gemessen".

### Fehler 2: der Build-305-Haken war toter Code

Im Bericht fehlte bei `karte_mit_schatten` die Zeile "AUFGETEILT
(Build 305)" - die 7,08 ms blieben unerklaert. Im Code war **alles** da:
die Hakenfunktionen, die Konten, das Zurueckstellen, die Ausgabe. Nur
**eingehaengt** wurde nichts.

Der Grund stand nicht im Code, sondern in meinem Bauskript: ein
`str.replace()` auf ein Muster, das es nach Build 304 nicht mehr gab
(der lange Kommentar lag inzwischen zwischen `if` und Zuweisung). **Und
`str.replace()` tut dann stillschweigend nichts.** An dieser einen
Stelle hatte ich kein `assert` gesetzt - an den anderen sieben schon.

**Das Tor dagegen, und es haette genau das gefunden:**
`tools/test_bench.py` Test 1c prueft jetzt am Syntaxbaum, dass jede
Funktion, deren Name mit `_haken` oder `h_` beginnt, auch irgendwo
**zugewiesen** wird. Ein Haken, der nur definiert ist, kann nicht
wirken. Gegenprobe gelaufen: mit den entfernten Einhaenge-Zeilen meldet
der Test `toter Haken: ['_haken_teile', '_haken_vorlage']`.

Fuenfzehn Haken geprueft, alle in Ordnung.

### Was jetzt wirklich gebaut wurde: buendelweise lesen

`read_action()` las **genau ein Ereignis je `os.read()`**. Eine
gehaltene Taste liefert aber Buendel (`EV_MSC`, `EV_KEY` mit
`value==2`, `EV_SYN`), und ein Pad mit Lagesensoren sendet dauernd -
der Kommentar bei Build 280 nennt das Geraet, an dem es zuerst
auffiel:

> "Die Lagesensoren senden dauernd, und keines ihrer Ereignisse ist
> eine Aktion."

Jedes dieser Ereignisse kostete einen eigenen Systemaufruf, **und zwar
auf dem Faden, der auch zeichnet**. Bei einem Schritt von 55 ms liegt
beim naechsten Hinsehen ein ganzer Stapel vor, und der musste Stueck
fuer Stueck abgeholt werden, bevor der echte Tastendruck dahinter
sichtbar wurde.

Jetzt holt ein Aufruf bis zu `EREIGNIS_BUENDEL` (64) Ereignisse -
dieselbe Zahl und dieselbe Begruendung, die `flush()` in dieser Datei
seit langem benutzt (`os.read(d.fd, EVENT_SIZE * 64)`). Gemessen im
Test: **ein** Systemaufruf fuer elf Ereignisse statt elf.

### Und was dabei nicht verloren gehen darf

Wird mitten im Buendel eine Aktion gefunden, muss der **Rest
aufgehoben** werden. Sonst faellt ein Loslassen hinter einem
Tastendruck weg - wortgleich der Fehler aus Build 276, den der Nutzer
damals sofort gemeldet hat:

> "wenn ich nach unten gedrueckt halte und dann nach 2-3 Sekunden
> loslasse, scrollt er von alleine weiter"

Dafuer gibt es `_ereignis_rest` und `_aus_rest()`. Drei Zusagen haengen
daran, und alle drei sind geprueft:

1. der Rest bleibt stehen (`popleft()`, nie `clear()`),
2. er wird **vor** dem naechsten `select()` abgearbeitet - er ist
   aelter als alles, was jetzt ankommen koennte, und kann ein
   Loslassen enthalten, das `self.held` raeumen muss, **bevor** die
   Wiederholung geprueft wird,
3. `flush()` leert ihn mit. Ein Buendelrest, der ein `flush()`
   ueberlebt, waere ein Tastendruck aus der Zeit VOR dem Spiel, der
   danach ploetzlich wirkt.

### Was NICHT gebaut wurde, und warum

Der eigene **Lesefaden** fuer die Eingabe. Abschnitt L nennt ihn
selbst als Abhilfe, und er ist wahrscheinlich die richtige Antwort -
aber er ist der groesste Eingriff in das fragilste Stueck dieses
Projekts (Builds 276, 277, 280, 297, 301, 302 haben alle hier
gearbeitet), und die Zahl, die ihn begruenden muesste, **hat es bisher
nicht gegeben**: `Offene Eingabegeraete 0`.

Deshalb der neue **Teil 1b**: wieviele rohe Ereignisse je Sekunde
ankommen, **ohne** dass jemand eine Taste drueckt, je Geraet und
zusammen. Dazu die Umrechnung "bei einem Schritt von 55 ms liegen im
Schnitt N Ereignisse vor" und der Vergleich mit `LEEREN_MAX`.

* Ist die Zahl **null**, schweigen die Geraete, das Leeren kostet
  nichts, und die Verzoegerung kommt allein aus der Schrittdauer.
* Ist sie **gross**, reisst der Strom nicht ab, und dann ist der
  Lesefaden nicht Geschmack, sondern notwendig.

Der naechste Bericht entscheidet das. Eine Umstellung der Eingabe auf
einen zweiten Faden auf Verdacht waere genau Build 300 noch einmal.

### Zwei Lehren fuers Bauen

1. **Jedes `str.replace()` in einem Bauskript braucht ein `assert`.**
   Ohne eines ist ein nicht passendes Muster kein Fehler, sondern
   Schweigen.
2. **`getattr(x, "name", vorgabe)` verschweigt Tippfehler.** Wo die
   Vorgabe plausibel aussieht (eine leere Liste, eine Null), sieht
   niemand den Unterschied zwischen "nicht da" und "nichts da".

### Neue und geaenderte Pruefungen

* **neu** `tools/test_eingabe_buendel.py` - 14 Pruefungen: ein Buendel
  kostet einen Systemaufruf, die Reihenfolge bleibt, der Rest geht
  nicht verloren, ein Loslassen im Buendel raeumt `self.held`, der
  Puffer wird vor dem Lesen abgearbeitet, `flush()` leert ihn.
* **geaendert** `tools/test_bench.py` - Test 1c gegen toten Haken.

---

## Nachtrag Build 307 - zehn Druecker, ein Sprung

Nutzermeldung vom 08.11.:

> "wenn ich 10 mal kurz hintereinander hoch druecke und dann wieder
> nach unten druecke bleibt er auch ab und zu haengen !! fuehlt sich
> bloed an"

### Erst: der Verdacht aus Build 306 ist ausgeraeumt

Teil 1b hat beim ersten Lauf geliefert, und zwar ein klares Nein:

```
event0    0 Ereignisse =  0 je Sekunde
event1    0 Ereignisse =  0 je Sekunde
event2    0 Ereignisse =  0 je Sekunde
```

**Seine Geraete schweigen, wenn niemand druckt.** Es gibt keinen
Dauerstrom, das Leeren kostet nichts, und der **eigene Lesefaden ist
nicht die Antwort** - jedenfalls nicht aus dem Grund, den ich vermutet
hatte. Gut, dass er nicht auf Verdacht gebaut wurde; das waere der
groesste Eingriff ins fragilste Stueck des Projekts gewesen, und zwar
fuer nichts.

> Eine Messung, die eine Vermutung widerlegt, ist genauso wertvoll wie
> eine, die sie bestaetigt. Teuer ist nur die, die man nicht gemacht
> hat.

### Was es stattdessen ist: ein STAU

Ein Listenschritt kostet laut Abschnitt J **46,57 ms**. Zehn Druecker
in wenigen Zehntelsekunden kommen also schneller an, als sie gezeichnet
werden. Sie sammeln sich im Puffer - und wurden danach **einzeln**
abgearbeitet:

* rund **eine halbe Sekunde Nachlauf**, in der die Liste von selbst
  weiterwandert,
* und drueckt er in dieser Zeit die andere Richtung, liegt die
  **hinter** den restlichen neun.

Das ist das "bleibt haengen". Und es ist ein anderer Fehler als das
Halten: beim Halten regelt der Wiederhol-Boden den Takt (Build 302),
beim Tippen regelt ihn gar nichts.

### Zusammenfassen ist kein Wegwerfen

Wer zehnmal drueckt, **will** zehn Eintraege weiter. Er bekommt sie -
nur in **einem** Schritt statt in zehn:

| | vorher | jetzt |
|---|---|---|
| Zeichenschritte fuer 10 Druecker | 10 | **1** |
| bis die andere Richtung wirkt | 11 Schritte (~510 ms) | **2 Schritte** |
| Endposition | 10 Eintraege weiter | **dieselbe** |

Dass die Endposition dieselbe ist, wird nicht behauptet, sondern
gerechnet: `tools/test_gestaute_schritte.py` Test 7 vergleicht
`n`-mal Einzelschritt gegen **einen** Schritt der `n`-fachen Weite,
fuer Listen bis 31.199 Eintraege, alle Schrittweiten, beide Richtungen.
Rundum-Navigation per Modulo macht daraus genau denselben Eintrag.

### Drei Zusagen, an denen es haengt

1. **Nichts wird verschluckt.** Liegt hinter den gleichen Schritten
   etwas anderes - die andere Richtung, ein OK, ein Zurueck -, landet
   es in `_vorgelegt`, und `read_action()` liefert es beim naechsten
   Aufruf **als Erstes**, vor jeder faelligen Wiederholung. Es ist ja
   die aelteste Aktion, die es gibt. Ein verschluckter Tastendruck
   waere ein schlimmerer Fehler als der, den dieser Build behebt.
2. **Nur Navigation.** Zwei OKs hintereinander sind **zwei
   Entscheidungen** und duerfen nicht zu einer werden - bei "ok" waere
   das ein Spielstart, der nicht kommt, oder ein Dialog, der zweimal
   bestaetigt wird. Die Liste dafuer ist `REPEAT_AXIS`, und die
   enthaelt genau die vier Richtungen.
3. **Ohne Stau kostet es nichts.** `gestaute_schritte()` liest
   ausschliesslich aus dem schon vorhandenen Puffer - **kein
   `select()`, kein `os.read()`**, keine Wartezeit. Im Normalfall (ein
   Druck, ein Schritt) ist der Puffer leer und die Funktion kehrt
   sofort mit 0 zurueck. Geprueft: Test 4 verbietet beide Zugriffe
   und laeuft durch.

Dass es moeglich ist, **nur** aus dem Puffer zu zaehlen, ist uebrigens
der Verdienst von Build 306: davor holte ein Leseaufruf genau ein
Ereignis, die zehn Druecker lagen also noch im Kernel. Jetzt holt ein
Aufruf bis zu 64, und zehn Druecker (rund 20 Ereignisse) liegen
danach vollstaendig bei uns. **Die beiden Builds greifen ineinander.**

### Vier Zweige wurden einer

Der Navigationsblock in `frontend.py` hatte vier Zweige
(`up`/`down`/`left`/`right`), die sich nur in **Vorzeichen** und
**Schrittweite** unterschieden. Der Faktor haette also an vier Stellen
gestanden.

Das ist genau die Dopplung, aus der in **Build 293** ein halb
angewandter Fix wurde. Zusammengelegt zu einem Zweig mit `_rueck` und
`_weite`; der Test prueft am Quelltext, dass es **einer** ist.

### Und ein letzter Fund aus Abschnitt K

Der Haken aus Build 305 hat jetzt geliefert, und die Antwort auf die
seit drei Builds offenen 7 ms steht da:

```
karte_mit_schatten 769x945              7.84 ms gemessen
  Bytes erklaeren                       3.65 ms
  Vorlage: 1.0 Aufrufe, davon 0.00 NEU  0.09 ms
  Zeit in _karte_teile()                0.16 ms
  Rest in Python                        3.95 ms
```

**Die Vorlage wird nie neu gebaut, das Zerteilen kostet nichts.** Die
vier Millisekunden liegen in **Python um die Kopien herum**. Damit ist
der naechste Hebel benannt - und es ist nicht die Flaeche, nicht die
Bandbreite und nicht der Zwischenspeicher, sondern die Vorbereitung.
Dieselbe Unterscheidung, die Build 270 bei `rect_viele` getroffen hat.

Dazu ein zweiter Fund, der noch nicht verstanden ist: `rect_viele` mit
denselben 4 Rechtecken und denselben 740 Zeilen kostet im Durchgang
**mit** Cover 4,345 ms und im Durchgang **ohne** 1,000 ms - Faktor 4,3
bei identischem Auftrag. Das ist keine Kosten-, sondern eine
Konkurrenzzahl: im ersten Durchgang arbeitet der Miniaturen-Schreiber,
im zweiten nicht.

### Neue Pruefungen

* **neu** `tools/test_gestaute_schritte.py` - 15 Pruefungen: zehn
  werden einer, die andere Richtung wird zurueckgelegt und kommt
  sofort, nicht-Navigation bleibt unangetastet, ohne Stau kein
  Geraetezugriff, die Obergrenze greift, `flush()` raeumt mit, die
  Endposition ist nachgerechnet, und die vier Zweige sind einer.

## Nachtrag Build 308 - der Bench drueckt jetzt selbst

Nutzerauftrag vom 08.11.:

> *"ich moechte das du in bench tastendruecke mit einbaust und damit
> die listen ansicht durchscrollst 5-8 mal runter 5-8 mal hoch im
> wechsel damit du merkst im bench wo die haenger her kommen"*

### Die Luecke, die er benannt hat

Der Bench hatte nach 19 Fassungen immer noch keine einzige Zahl
darueber, **was beim Druecken passiert**:

* **Abschnitt J** setzt den Index selbst und zeichnet - er misst, was
  ein ZEICHENSCHRITT kostet (46,57 ms in der Liste).
* **Abschnitt L** misst das FENSTER zwischen zwei Blicken auf das Pad.

Beide sind richtig, und beide ueberspringen genau die Stelle, an der
sein Befund entsteht: was passiert, wenn **mehrere Druecker ankommen,
waehrend noch gezeichnet wird**. Build 307 hat dort etwas geaendert,
und der Beweis dafuer stand bisher nur im Container
(`tools/test_gestaute_schritte.py`), nicht auf seinem Geraet.

### Die Falle bei so einem Abschnitt heisst Attrappe

Die naheliegende Loesung waere, dem Frontend die Aktion `"down"` direkt
in die Hand zu druecken. Damit waere aber genau der Weg uebersprungen,
der gemessen werden soll: `select()`, das Buendel-Lesen aus Build 306,
`_translate()`, der aufgehobene Rest, `gestaute_schritte()` aus Build
307 und die Wiederhol-Rechnung. **Gemessen wuerde die Attrappe, nicht
das Frontend** - derselbe Fehler, den Build 300 mit einem von Hand
gesetzten Schalter schon einmal gemacht hat.

> *Ein Zustand, den man nachbauen muss, ist ein Zustand, den man
> falsch nachbaut.* (Abschnitt L.4)

### Deshalb eine Roehre

`_PadAttrappe` legt eine `os.pipe()` an. Die ist ein Dateideskriptor
wie `/dev/input/eventN`: `select()` wartet darauf, `os.read()` liest
daraus, und ganze `input_event`-Strukturen hineinzuschreiben ist genau
das, was der Kernel beim echten Pad tut. **Ab `fe/input.py` aendert
sich nichts** - keine Zeile im Eingabeweg weiss, dass sie beim Bench
laeuft.

Gepackt wird mit `_FI.EVENT_FMT`, nicht mit einer eigenen Zahl.
Abschnitt L.1b hat eine fest eingetippte `24` stehen, und das geht
dort gut aus, weil nur gezaehlt wird. Hier werden die Bytes von
`input.py` **ausgepackt** - eine zweite Formatangabe waere eine zweite
Gelegenheit auseinanderzulaufen, und zwar lautlos: ein um vier Bytes
verschobenes Feld liefert immer noch Zahlen.

Kein `uinput`, und das ist Absicht: dafuer braucht man `/dev/uinput`
und Rechte, das Geraet taucht systemweit auf, und MiSTer selbst liest
mit. Eine Roehre existiert nur in diesem Prozess.

### Zwei Herausloesungen, damit nichts doppelt steht

| neu | aus | warum |
|---|---|---|
| `Frontend.nav_anwenden()` | dem Navigationszweig in `run()` | der Bench soll denselben Weg fahren, nicht einen zweiten |
| `bench.zeichen_funktion()` | `schritt_funktion()` | Abschnitt M braucht nur die Zeichen-Haelfte |

`nav_anwenden()` hat einen Schalter `zusammen=False`. Den braucht
**nur** der Bench, und zwar fuer den A/B-Vergleich am Geraet: ohne ihn
waere "Build 307 wirkt" eine Behauptung, mit ihm sind es zwei Zahlen
nebeneinander, gemessen an seiner Sammlung, in derselben Minute.

In `run()` steht jetzt nur noch die **Schrittweite**, weil die aus dem
Zustand der Hauptschleife kommt (`page_streak` fuer den Turbo-Sprung).
Der Test prueft am Quelltext, dass `gestaute_schritte(` dort **nicht
mehr** vorkommt - sonst stuende der Faktor an zwei Stellen, genau die
Dopplung, aus der in Build 293 ein halb angewandter Fix wurde.

### Was Abschnitt M berichtet

1. **ein Stoss in eine Richtung**, 5/6/7/8 Druecker, je einmal
   einzeln und einmal mit Build 307
2. **der Richtungswechsel im Stoss** (8+5, 5+8, 8+8, 6+7) - mit der
   Spalte *Wechsel*: nach wievielen Millisekunden hat die zweite
   Richtung gewirkt. Das ist das Mass fuer "bleibt haengen".
3. **sechs Runden im Wechsel** (5,8,6,7,8,5)
4. **die Bilanz**: Soll-Weg gegen Ist-Weg, Rest im Puffer, vorgelegte
   Aktion. Die wichtigste Zahl des Abschnitts und nicht die
   schnellste - ein verschluckter Tastendruck waere ein schlimmerer
   Fehler als der, den Build 307 behoben hat, und im Alltag kaum zu
   bemerken, weil man nicht mitzaehlt.

`BENCH_VERSION` ist jetzt **20**.

### Eine Falle, in die dieser Test selbst getappt ist

Die erste Fassung von `test_bench_tastendruck.py` holte den Quelltext
der Klasse mit `koerper(_quelle, "_PadAttrappe")`. **`koerper()` findet
Funktionen, keine Klassen** - bei einem Klassennamen liefert es `""`.
Die Pruefung *"keine eigene Byte-Zahl im Pack-Weg"* lief damit gegen
eine leere Zeichenkette und war **immer wahr**: ein Test, der nicht
fallen kann.

Gefunden hat ihn die Gegenprobe daneben, die `"struct.pack(self._fmt"`
verlangte und rot wurde. Jetzt werden die beiden Methoden einzeln mit
`klasse=` geholt, und der Test prueft **zuerst**, dass ueberhaupt
Quelltext da ist.

> Dieselbe Lehre zum wievielten Mal: ein Test, der nicht fallen kann,
> beweist nichts. Die Gegenprobe ist kein Zusatz, sie ist der Test.

### Neue Pruefungen

* **neu** `tools/test_bench_tastendruck.py` - 40 Pruefungen, und zwar
  durch die **echte** `read_action()` hindurch, mit echtem `select()`
  auf einem echten Dateideskriptor: acht Druecker ergeben eine Aktion
  mit n=8; 8 runter + 5 hoch in einem Stoss ergeben **zwei** Aktionen;
  die Gegenprobe ohne Zusammenfassen ergibt **13**; `nav_anwenden()`
  rechnet in beide Richtungen, rundum und mit Seitenweite richtig;
  `zusammen=False` schaltet wirklich ab; die Endposition ist fuer
  Listen bis 31.199 Eintraege nachgerechnet; `run()` rechnet nicht
  mehr selbst; `schritt_funktion()` zeichnet nicht mehr selbst; die
  Abarbeitungs-Schleife in Abschnitt M setzt den Index **nicht** (per
  Baumsuche, nicht per Textvergleich - das Warmlaufen davor darf ihn
  setzen); `finally` stellt `devices`, `rescan`, `held`, `_vorgelegt`,
  `_zeichenzeit` und `last_scan` zurueck; und Abschnitt M greift kein
  Eingabegeraet.

## Nachtrag Build 309 - die Core-Uebersicht, und was NICHT gebaut wurde

Aus seiner Wunschliste vom 08.11.:

> *„Verbesserungen bei Core-Auswahl und Core-Verwaltung. Core Updates
> mit Anzeige verfuegbarer Aktualisierungen."*

### Der zweite Wunsch wurde NICHT gebaut, und zwar aus unserem eigenen Quelltext heraus

Im Kopf von `fe/corestand.py` steht seit Build 250, mit Verweis auf
`fe/cores.py` und `fe/mister_system.py`:

> *„dafuer muesste das Frontend die Datenbanken des MiSTer-Downloaders
> selbst auswerten und ihre Versionslogik nachbauen - genau die zweite
> Quelle der Wahrheit, die `fe/cores.py` ausschliesst."*

Daran aendert ein Wunsch nichts. Eine Anzeige, die „Update verfuegbar"
sagt und daneben liegt, ist schlechter als keine - und sie laege
irgendwann daneben, weil sie an einem fremden Dateiformat haengt, das
niemand fuer uns stabil haelt.

**Das gehoert gesagt und nicht umgangen.** Build 294 heisst „gefragt
statt geraten"; hier war die Antwort schon aufgeschrieben, man musste
sie nur lesen, bevor man baut.

### Was stattdessen gebaut wurde: die Frage dahinter

Praktisch will man von „welche Updates gibt es" eines wissen: **welche
meiner Cores sind alt?** Und das steht in den Dateinamen auf seiner
eigenen Karte - keine zweite Quelle, keine Netzabfrage, kein fremdes
Format.

Ein Core von 2021 neben lauter Cores von 2026 sagt genug: entweder
wird er nicht mehr gepflegt, oder `update_all` hat ihn nie angefasst.
Beides will man wissen.

### Neu in `fe/corestand.py`

| Funktion | liefert |
|---|---|
| `fassung_datum(f)` | `("20260912_scsi_fix")` → `(2026, 9, 12)`, sonst `None` |
| `alter_tage(d, jetzt)` | Tage, `None` bleibt `None`, negativ erlaubt |
| `uebersicht(...)` | je Core ein Dict: rel, ordner, kopf, fassung, datum, alter |
| `sortiert(l, nach)` | `alter` / `name` / `ordner` |
| `bestand(l)` | gesamt, mit_datum, je Ordner, aeltestes, neuestes |

**Drei Entscheidungen, die im Quelltext begruendet stehen:**

1. **Acht Ziffern sind nicht automatisch ein Datum.** `12345678` waere
   formal eines und ergaebe das Jahr 1234. Geprueft wird der Wert
   (2000–2099, Monat 1–12, Tag 1–31); was durchfaellt, bekommt `None`.
2. **`None` heisst ueberall „unbekannt" und nie „sehr alt".** Deshalb
   stehen undatierte Cores bei „nach Alter" **hinten**, nicht vorn -
   eine Unbekannte gehoert nicht an die Spitze einer Liste, die
   behauptet „das hier ist das aelteste".
3. **Ein negatives Alter wird nicht auf 0 geklemmt.** Der MiSTer hat
   ohne Netz keine richtige Uhr; ein Core „aus der Zukunft" soll
   auffallen und nicht stillschweigend als heute durchgehen.

Dazu, wie ueberall in diesem Modul: die Praefix-Falle aus
`fe/cores.py` gilt - `SNES` und `SNES_Tracker` sind zwei Cores.

### Warum eine EIGENE Seite neben `cores_bildschirm()`

Die alte Seite zeigt **absichtlich** nur Systeme mit *mehreren*
Fassungen; im Quelltext steht warum:

> *„Eine Liste mit fuenfzig Zeilen, bei denen ueberall 'automatisch'
> steht, waere keine Verwaltung, sondern eine Tapete."*

Die neue will genau das Gegenteil - den vollen Bestand. Zwei Fragen,
zwei Seiten; sie in eine zu quetschen haette beide verschlechtert. Im
Systemmenue stehen sie direkt untereinander.

Die Seite ist eine **reine Leseseite**: hoch/runter blaettert,
links/rechts seitenweise, **OK wechselt die Sortierung**, alles andere
geht zurueck. Ein Core aelter als ein Jahr bekommt die Akzentfarbe -
die Farbe ist die Auskunft.

### Ein Fund beim Testen: der zusammengesetzte Schluessel

Erst stand in der Seite `t("coreueb_sort_" + art)`. Der Test prueft,
dass **jeder benutzte Text in beiden Sprachen existiert** - und
genau diese drei Schluessel haette er nie gesehen, weil im Quelltext
nur das Praefix steht. Eine fehlende Uebersetzung faellt sonst erst
auf dem Fernseher auf, und dort steht dann der Schluessel selbst.

Jetzt stehen die drei `t()`-Aufrufe ausgeschrieben da und werden einmal
beim Betreten ausgewertet.

> Lehre, zum wiederholten Mal in anderer Form: was ein Test nicht
> SEHEN kann, prueft er auch nicht. Ein zusammengesetzter Name ist von
> aussen unsichtbar.

### Neue Pruefungen

* **neu** `tools/test_core_uebersicht.py` - 48 Pruefungen: acht Ziffern
  sind nicht automatisch ein Datum (Jahr, Monat und Tag einzeln
  geprueft, Ziffern mittendrin zaehlen nicht); `None` bleibt `None`;
  ein Datum aus der Zukunft gibt ein negatives Alter; an einem
  gebauten Kartenbaum mit sieben `.rbf` und drei Ordnern stimmen
  Ordner, Kopf, Fassung, Datum und Alter, die Praefix-Falle haelt und
  eine `.txt` zaehlt nicht mit; „nach Alter" stellt die Aeltesten oben
  und die Undatierten unten; die Reihenfolge ist bei gleichem Datum
  **stabil** (Gegenprobe mit umgedrehter Eingabe); eine unbekannte
  Sortierart faellt auf „alter" zurueck; der Bestand zaehlt auch ohne
  ein einziges Datum richtig; Menuepunkt, Zweig und Methode sind
  verdrahtet; die Seite enthaelt **keinen** Schreibbefehl (`open(`,
  `os.remove`, `os.rename`, `os.replace`, `os.makedirs`, `shutil.`,
  `os.unlink`, `os.rmdir`) und startet keinen Core; und jeder
  `t()`-Schluessel der Seite existiert in **de und en**, mit der
  richtigen Zahl von Platzhaltern.

## Nachtrag Build 310 - eine Fassung fuer genau ein Spiel

Aus seiner Prioritaetenliste vom 08.11., als wichtigster Punkt des
wichtigsten Bereichs markiert:

> *„Besonders wichtig: Core-Auswahl pro Spiel, damit beispielsweise ein
> bestimmtes Spiel mit einer anderen Core-Version gestartet werden
> kann."*

### Warum das nicht dasselbe ist wie die Wahl je System

Der Kopf von `fe/cores.py` nennt den Fall, aus dem das Modul ueberhaupt
entstanden ist: beim NeXT-Core liegen vier Fassungen nebeneinander, mit
sprechenden Namen wie `scsi_dma_csr_fix`. Wer die eine braucht, die
SEINEN Fehler behebt, musste bisher **das ganze System** darauf
umstellen - und damit auch alle anderen Spiele, bei denen genau diese
Fassung vielleicht etwas anderes kaputtmacht.

Die Wahl je System bleibt die Antwort fuer den Normalfall; die Wahl je
Spiel ist die Antwort fuer die Ausnahme.

### Der Schluessel ist der ROM-Pfad, nicht der Anzeigename

Zwei Spiele koennen in zwei Systemen gleich heissen ("Pac-Man" gibt es
auf jeder Maschine), und der Anzeigename haengt ausserdem an den
Namensregeln aus `fe/naming.py` - aendert der Nutzer dort etwas, zeigte
eine namensbasierte Wahl ins Leere, **ohne dass es jemand merkt**.

Der Pfad ist eindeutig und aendert sich nur, wenn die Datei wirklich
umzieht; dann faellt die Wahl sauber auf die Systemwahl zurueck, und
das ist das richtige Verhalten.

### Die Reihenfolge, und sie steht nur einmal da

```
aufloesen_spiel(rom, syskey, standard)
  1. die Wahl fuer GENAU DIESES SPIEL - wenn ihre Datei noch da ist
  2. sonst: return aufloesen(syskey, standard)
```

Punkt 2 **ruft** `aufloesen()` und baut es nicht nach. Die
Sicherheitsregel des Moduls - *eine gemerkte Auswahl gilt nur, solange
die Datei existiert* - steht damit weiterhin an genau einer Stelle. Der
Test zaehlt `core_existiert(` im Koerper von `aufloesen_spiel()` und
verlangt **genau eins**: das zweite waere die nachgebaute Pruefung.

Der RA-Core hat unveraendert Vorrang vor allem: er wird im Startweg
VOR dieser Funktion entschieden, weil er ausdruecklich gewaehlt wurde.

### Drei Startwege, und der Test zaehlt sie

`CORES.aufloesen()` stand an **drei** Stellen in `frontend.py`:
normaler Spielstart, Zufallsstart (F11) und Zufalls-Zock. Alle drei
sind umgestellt. Der Test zaehlt die Aufrufe:

* `CORES.aufloesen_spiel(` → genau **3**
* `CORES.aufloesen(` → genau **1** (der Auswahlbildschirm, der zeigt,
  was „automatisch" bedeutet)

> Bliebe im Startweg ein alter Aufruf stehen, wuerde die Wahl je Spiel
> dort **stillschweigend** nicht gelten - genau der halb angewandte Fix
> aus Build 293.

### Der Menuepunkt erscheint nur, wenn es etwas zu waehlen gibt

Im Kontextmenue (X am Pad, F1), ganz oben bei der Anleitung und
**ueber** den taeglichen Schaltern: die seltene, bewusste Entscheidung
gehoert nach oben. Und er erscheint nur, wenn **mehr als eine** Fassung
des Cores auf der Karte liegt - dieselbe Regel wie bei der Anleitung
und bei `cores_bildschirm()`:

> *„Ein Menue, das die Haelfte seiner Zeilen nur zum Ausgrauen zeigt,
> ist eine Enttaeuschung pro Zeile."*

Gewaehlt wird mit `_wizard_choice()`, also mit demselben Zeichenweg wie
das Kontextmenue, aus dem man gerade kommt. Die erste Zeile ist immer
`automatisch` und **nennt, was dann gilt** - ohne diese Angabe waere
der Weg zurueck eine Rateaufgabe. Ein `*` markiert, was gerade gilt.

### Eine Falle, in die der Test selbst getappt ist

Die Pruefung „genau ein `CORES.aufloesen(` uebrig" war rot und fand
zwei - der zweite stand in einem **Kommentar** in `run()`. Der Kommentar
war ausserdem veraltet und wurde mitkorrigiert, aber die Lehre ist die
andere: gezaehlt wird jetzt auf `nur_code(quelle)`, nicht auf dem rohen
Text. Ein Test, der Kommentare mitzaehlt, prueft die Schreibweise und
nicht die Zusage.

### Und dieselbe Falle ein zweites Mal, nur andersherum

`tools/test_cores.py` hatte die Zusage „der RA-Core behaelt Vorrang"
als **zwei fest eingetippte Quelltext-Schnipsel samt Einrueckung**
gesichert. Die sind zerbrochen, obwohl die Zusage unveraendert gilt -
der Aufruf ist durch den laengeren Namen nur umgebrochen worden.

Geprueft wird jetzt am **Baum**: jedes `if ra_choice:` wird gesucht und
gefragt, ob in seinem `else`-Zweig aufgeloest wird. Das haelt jede
Umformatierung aus und faellt trotzdem, wenn jemand den Vorrang
wegnimmt.

> Zum wievielten Mal in dieser Reihe: eine Pruefung, die an EINER
> Schreibweise haengt, prueft die Schreibweise und nicht die Zusage.

### Neue und geaenderte Pruefungen

* **neu** `tools/test_core_wahl_spiel.py` - 41 Pruefungen an einem
  gebauten Kartenbaum mit den **echten** vier NeXT-Dateinamen aus dem
  Kopf von `fe/cores.py`: ohne Wahl je Spiel aendert sich **gar
  nichts** (gegen `aufloesen()` geprueft, mit und ohne Systemwahl); die
  Wahl je Spiel schlaegt die Systemwahl, und das Nachbarspiel bleibt
  unberuehrt; die Sicherheitsregel greift (Datei weg → Rueckfall, Wahl
  bleibt **gemerkt**, Datei zurueck → gilt wieder); kaputtes JSON, eine
  Liste statt eines Dicts und Werte, die keine Namen sind, geben „keine
  Wahl" statt eines Absturzes; geschrieben wird ueber `.tmp` +
  `os.replace()` und es bleibt kein `.tmp` liegen; die drei Startwege
  sind umgestellt; der Menuepunkt erscheint nur bei mehreren Fassungen
  und nie bei Ordnern, `None` oder einem Eintrag ohne `rbf`; und jeder
  Text existiert in beiden Sprachen.
* **geaendert** `tools/test_cores.py` - zaehlt jetzt **drei**
  `CORES.aufloesen_spiel(` und **genau eine** `CORES.aufloesen(` (den
  Auswahlbildschirm), und prueft den RA-Vorrang per Baumsuche statt
  per Textschnipsel.
* **geaendert** `tools/test_kontextmenue.py` - die Attrappe kennt jetzt
  `_core_fassungen_zum_eintrag()`, und drei neue Pruefungen: ohne
  mehrere Fassungen steht der Punkt **nicht** drin, mit vier schon, und
  dann **vor** dem Favoriten; bei einem Ordner nie.

## Nachtrag Build 311 - der Steckbrief

Seine Prioritaet 4 vom 08.11., und sein ausgewaehlter Entwurf:

> *„Jedes Spiel sollte eine eigene Informationsseite bekommen: Cover,
> Spielbeschreibung und technische Daten, Erscheinungsjahr,
> Entwickler, Spielerzahl, Spielzeit und zuletzt gespielt,
> Anleitung."* — und dazu: *„design entwurf 3 find ich super!"*

### Warum das in EINEN Build passt

**Jede einzelne Zutat war schon da.** Gefehlt hat nur eine Seite, die
sie nebeneinander legt:

| Angabe | Quelle | seit |
|---|---|---|
| Cover | `_ansicht_cover()` | Build 89/180 |
| Jahr, Genre, Entwickler, Spieler | `get_meta()` | Build 115/142 |
| Beschreibung | `docs_synopsis()` | Build 141 |
| Spielzeit und Starts | `load_playtime()` | v1.79 |
| Anleitung vorhanden? | `_anleitung_zum_eintrag()` | Build 263 |
| welcher Core startet | `CORES.aufloesen_spiel()` | Build 310 |
| Entwickler (developer ODER manufacturer) | `FILTER.entwickler_von()` | Build 251 |
| grobe Gattung statt Rohwert | `FILTER.genre_kurz()` | Build 142 |

**Keine einzige neue Quelle**, kein Netz, kein Scraper. Der Test
verbietet am Quelltext `open(`, `urllib`, `requests`, `socket`,
`fetch_`, `subprocess` und jedes Schreiben: eine Infoseite, die etwas
nachlaedt, waere eine Seite, die beim Oeffnen haengt.

Was es zu einem Spiel nicht gibt, steht gar nicht erst da. Eine Zeile
„Entwickler: unbekannt" ist schlechter als keine Zeile.

### Aufbau nach Entwurf 3

Oben ein Band mit dem Cover links und Titel, Kopfzeile und
Beschreibung rechts; darunter die Fakten. Das Band ist EIN Rechteck -
es kostet einmal und wird nicht gescrollt. Die einzige Farbe auf der
Seite ist die Systemfarbe (`accent_for()`): Kopfzeile und Trennlinie.

Eine **Leseseite ohne Blaettern**: eine beliebige Taste geht zurueck.
Was nicht hinpasst, kuerzt `_wrap()` sichtbar ab.

### Vier Dinge, die erst das erste Bild gezeigt hat

Gebaut, gerendert, angesehen, korrigiert - `tools/screenshots_bauen.py`
erzeugt die Seite jetzt als `preview_11_spiel_info.png` (1080p) und
`preview_crt_4_spiel_info.png` (320x240).

1. **Der Textcache malt seinen eigenen Kasten.** `fb.text()` ohne
   `bg` setzt `C_BG` voraus - auf dem Band standen lauter dunkle
   Rechtecke hinter den Woertern. Behoben mit `bg=C_PANEL`.
2. **Die erste Spalte lief voll statt sich zu teilen.** Bei acht
   Fakten stand alles links untereinander und die halbe Seite war
   leer.
3. **Auf 320x240 ueberlappten die beiden Spalten.** Eine halbe Zeile
   ist dort zu schmal fuer Beschriftung UND Wert; „Rollenspiel" lief
   in „System" hinein. Jetzt: zwei Spalten nur, wenn eine halbe Zeile
   Beschriftung plus zwoelf Zeichen traegt - sonst eine. Und die
   Beschriftungsspalte ist so breit wie die laengste Beschriftung,
   nicht 13 Zeichen auf Verdacht.
4. **Die Kopfzeile wurde mitten im Wort abgeschnitten** („SNES - 1995
   - Rollen"). Jetzt werden nur so viele Teile aufgenommen, wie ganz
   hineinpassen - ein halbes Wort ist schlechter als ein
   weggelassenes. Und die Beschreibung bekommt die Tilde aus
   `_beschreibung_zeichnen()`, wenn sie wegen `max_lines` endet.

> Vier Befunde, die kein Test gefunden haette und jedes Auge sofort
> sieht. Ein Bildschirm gehoert angesehen, bevor er ausgeliefert wird -
> dafuer gibt es `screenshots_bauen.py`, und dafuer ist der Steckbrief
> jetzt dort eingetragen.

### Eine Falle im Test selbst: `get(` endet auf `t(`

Die Pruefung „jeder benutzte Text existiert in beiden Sprachen" suchte
mit `t\("..."` - und fand damit auch jedes `meta.get("genre")`,
`zeit.get("seconds")` und `get("launches")`. Der Test verlangte
danach Uebersetzungen fuer „genre" und „seconds" und war rot, obwohl
nichts fehlte.

Behoben mit einer Wortgrenze (`(?<![A-Za-z0-9_])t\(`) - und in
`test_core_uebersicht.py` und `test_core_wahl_spiel.py` gleich mit,
wo dasselbe Muster stand und nur zufaellig nichts getroffen hat.

> Ein Muster ohne Wortgrenze prueft etwas anderes, als es zu pruefen
> vorgibt.

### Und eine feste Zahl, die zu fest war

`test_cores.py` und `test_core_wahl_spiel.py` verlangten **genau
drei** `CORES.aufloesen_spiel(` - die drei Startwege aus Build 310.
Der Steckbrief zeigt, welche Fassung dieses Spiel starten wuerde, und
fragt dafuer dieselbe Funktion. Damit waren es vier, und beide Tests
waren rot, obwohl die Zusage unveraendert galt.

Jetzt: **mindestens** drei Aufloesungen je Spiel (Anzeigestellen
duerfen dazukommen), aber weiterhin **genau eine** `CORES.aufloesen(`
im ganzen Frontend, und die muss im Auswahlbildschirm stehen. Das ist
die eigentliche Zusage, und sie bleibt scharf: bliebe im Startweg ein
alter Aufruf stehen, stuende dort eine 2.

> Eine Zahl prueft nur dann etwas, wenn sie die Zusage trifft und
> nicht die Gelegenheit.

### Neue Pruefungen

* **geaendert** `tools/test_cores.py` und
  `tools/test_core_wahl_spiel.py` - siehe oben.
* **geaendert** `tools/test_kontextmenue.py` - die Zeile "und zwar
  ganz oben" prueft nicht mehr den Platz eins der Anleitung, sondern
  die REIHENFOLGE: Steckbrief, dann Anleitung, dann die taeglichen
  Schalter. Die Zusage war nie "die Anleitung ist die erste Zeile",
  sondern "sie steht vor den taeglichen Schaltern". Dazu drei neue
  Pruefungen und `spiel_info` in der Liste der Punkte mit eigenem
  Zweig.
* **neu** `tools/test_spiel_info.py` - 41 Pruefungen: die Seite
  zeichnet auf **fuenf** Groessen ohne Fehler (320x240, 640x480,
  1920x1080, hochkant 1080x1920 und sehr schmal 256x224); sie
  zeichnet auch fuer ein Spiel, zu dem es **gar nichts** gibt, und
  fuer einen sehr langen Titel; ein Ordner bekommt eine Meldung statt
  einer leeren Seite; am Quelltext ist **kein** Nachladen und **kein**
  Schreiben erlaubt; jede der neun Angaben kommt nachweislich aus
  ihrer vorhandenen Funktion; der Menuepunkt steht **vor** Anleitung,
  Favorit, durchgespielt und Ausblenden; und jeder Text existiert in
  beiden Sprachen, mit genau der richtigen Zahl von Platzhaltern.

## Nachtrag Build 312 - die Core-Auswahl zeigt alles

Seine Prioritaet 1 vom 08.11., zwei Punkte, die auf dieser Seite
fehlten:

> *„Fehlende oder inkompatible Cores erkennen."*
> *„RetroAchievements-, Unstable- und Turbo-Versionen
> beruecksichtigen."*

### Die alte Begruendung war richtig und ist es nicht mehr

Im Quelltext stand seit Build 174:

> *„Eine Liste mit fuenfzig Zeilen, bei denen ueberall 'automatisch'
> steht, waere keine Verwaltung, sondern eine Tapete."*

Das gilt fuer die **Wahl**. Fuer eine **Auskunft** gilt das Gegenteil:
was fehlt, kann man nicht zeigen, indem man es weglaesst. Beides
zugleich geht nur mit einem Filter.

### Drei Listen, eine Taste

| Filter | zeigt |
|---|---|
| `alle` | jedes System, auch die ohne Core |
| `waehlbar` | nur die mit mehr als einer Fassung (**genau** die alte Liste) |
| `ohne Core` | die Luecken |

Umgeschaltet wird mit der **Filtertaste** (F6 / Select+L2) - derselbe
Griff wie in der Spieleliste. Eine eigene Taste gibt es nicht mehr,
und `ok` war belegt: es verlaesst die Seite.

Gestartet wird mit `waehlbar`, **wenn es dort etwas gibt**: wer die
Seite zum Waehlen oeffnet, soll nicht erst filtern muessen. Sonst
steht `alle` - dann ist die Seite eine Uebersicht statt einer leeren
Meldung.

### Was neu in der Zeile steht

* **`kein Core auf der Karte`** statt „automatisch". Der Unterschied
  ist keine Formulierung: „automatisch" ist die Zusage, dass schon
  irgendetwas startet.
* **`[RA]`** hinter dem Systemnamen, wenn eine RA-faehige Fassung
  vorliegt. Gewaehlt wird sie hier NICHT - der RA-Core wird beim
  Start entschieden und hat dort Vorrang (siehe `fe/ra_core.py`).
* **Bei genau einer Fassung** steht jetzt deren Dateiname statt
  „automatisch" - es gibt ja nichts zu entscheiden.
* **Die Pfeile `< >` nur dort, wo es etwas zu blaettern gibt.** Ein
  `< >` an einer Zeile, die sich nicht aendern laesst, ist ein
  Versprechen, das die Taste nicht haelt.
* **Die Fusszeile zaehlt**: `alle: 48 von 48 Systemen - 7 mit
  mehreren Fassungen, 12 ohne Core`.

### Zu „Unstable und Turbo": ehrlich geraten waere geraten

Im ganzen Projekt gibt es **keinen** Begriff fuer Unstable- oder
Turbo-Cores, und ich habe keinen Ordnernamen dafuer erfunden. Was es
gibt, reicht aber fuer den Zweck: `fassungen()` findet **jede** Datei,
die auf den Core-Namen plus Datum passt - also auch
`SNES_20260914_turbo.rbf`. Solche Varianten tauchen damit von selbst
in der Auswahl auf, sobald sie auf der Karte liegen. Liegen sie
woanders, sagt diese Seite nichts darueber, statt etwas Falsches zu
sagen.

### Zwei Dinge aus dem Quelltext, die der Test festhaelt

1. **`uebersicht()` verhaelt sich ohne das neue Kennzeichen genau wie
   vorher.** Es hat einen zweiten Aufrufer (`fe/show.py`), und der
   soll die Luecken nicht sehen. Welche Betriebsart gilt, entscheidet
   der Aufrufer; eine Liste, die mal so und mal so aussieht, waere an
   beiden Stellen falsch.
2. **Die RA-Fassungen werden EINMAL nachgesehen, nicht je Bild.** Jeder
   Aufruf ist ein `os.path.exists()` auf die Karte, und die Schleife
   zeichnet zwanzig Zeilen sechzig Mal in der Minute - genau die Sorte
   Dateizugriff im Zeichenweg, die Abschnitt G des Bench gemessen hat.
   Der Test prueft am Quelltext, dass die Tabelle **vor** der
   Zeichenschleife gebaut wird.

Und `ra_fassung()` fragt `fe/ra_core.py`, statt dessen Namensliste
nachzubauen - die ist dort samt der ehrlichen Anmerkung
dokumentiert, dass sie fuer manche Systeme geraten ist. Zweimal
gefuehrt hiesse zweimal gepflegt.

### Neue Pruefungen

* **neu** `tools/test_core_verwaltung.py` - 31 Pruefungen an einem
  gebauten Kartenbaum: `uebersicht()` ohne Kennzeichen unveraendert,
  mit Kennzeichen kommen die Luecken dazu (mit **leerer**
  Fassungsliste, aber mit Standardnamen - sonst koennte die Seite
  nicht sagen, WELCHE Datei fehlt); `ra_fassung()` liefert nichts
  ohne den Ordner, den Pfad aus `fe/ra_core.py` mit ihm, und baut
  dessen Namensliste nicht nach; `bestand_cores()` zaehlt Systeme,
  Luecken, Mehrfachfassungen und RA; die Seite zeichnet auf vier
  Groessen **mit Filterwechseln**, und sieben Wechsel hintereinander
  laufen nicht aus den verschieden langen Listen; links/rechts auf
  einer Zeile ohne Wahl aendert nichts und speichert vor allem
  nichts; und jeder Text existiert in beiden Sprachen, inklusive der
  drei zusammengesetzten Filternamen.

## Nachtrag Build 313 - die Galerie im Coverflow (sein Entwurf 6)

Nach drei Entwuerfen fuer Liste, Kachel und Galerie hat er sich
entschieden: **Entwurf 6**. Das gewaehlte Cover gross in der Mitte,
die Nachbarn links und rechts kleiner, Titel und Daten mittig
darunter. Und ausdruecklich: *„nur fuer hdmi modus"*.

### Warum es ein SCHALTER ist und keine Abloesung

Das ist eine Messfrage, keine Geschmacksfrage. Die klassische Galerie
hat seit Build 125 einen schnellen Pfad, und der steht und faellt mit
einem Satz aus ihrem eigenen Quelltext:

> *„Seitenweise bleibt die Leiste die meiste Zeit STEHEN - dann ist
> nur das grosse Cover neu, also EIN Bild statt zwoelf."*

**Ein Coverflow kann das per Bauart nicht.** Dort rueckt bei jedem
Schritt JEDES Cover eine Stelle weiter und wechselt dabei die
Groesse. Statt einem Bild sind es fuenf.

Was das auf SEINEM Geraet kostet, weiss niemand - Abschnitt J des
Bench misst, was eingestellt ist. Die Vorgabe bleibt deshalb
**klassisch**, bis eine Zahl von seinem Geraet vorliegt. Dann
entscheidet die Zahl, nicht ich.

Zur Einordnung, was zu erwarten ist: `Liste galerie` kostet heute
45,78 ms je Schritt (Bench 20). Fuenf Cover statt einem, ein
groesserer Flip-Bereich und fuenf statt zwei Restores lassen rund
55-65 ms erwarten. Die Wiederholrate zieht seit Build 302 von selbst
nach - sie wird also langsamer, nicht ruckelig.

### Fuenf Plaetze, nicht sieben

Jedes zusaetzliche Paar kostet bei jedem Schritt eine Kopie hin und
eine zurueck. Fuenf tragen die Ansicht (man sieht, dass es
weitergeht); was darueber hinausgeht, waere Zierde zum vollen Preis.

Freigeraeumt wird **je Cover**, nicht als Band. Ein Band ueber die
ganze Breite waere bei 1080p rund 6,4 MB je Schritt; die fuenf
Rechtecke zusammen sind knapp ein Drittel davon - dieselbe Rechnung
wie bei den Rechtecken in Build 215.

### Was NICHT aus dem Entwurf uebernommen wurde, und warum

Im Bild stand das gewaehlte Cover zusaetzlich **riesig und
abgedunkelt als Hintergrund**. Das sieht gut aus und ist nicht
bezahlbar: der Hintergrund haengt dort am SPIEL, nicht an der
Kategorie - er muesste also bei jedem Schritt neu gebaut werden.
Vollbild sind 7,9 MB, rund 16 ms je Schritt, und das Abdunkeln kommt
oben drauf.

Alles, was im zwischengespeicherten Hintergrund liegt, kostet **null**
- aber nur, solange es sich nicht je Schritt aendert. Genau daran
scheitert dieser eine Teil des Entwurfs. Er ist weggelassen statt
halb gebaut.

Ebenso weggelassen: das **Abdunkeln der Nachbarn**. Es gibt im
Framebuffer keinen billigen Weg, ein fertiges Bild beim Blitten
abzudunkeln - das waere Arbeit je Bildpunkt. Der Groessenunterschied
traegt die Ansicht auch so.

### Kein zweiter Weg fuer etwas, das es schon gibt

Der Coverflow benutzt `_ansicht_cover()`, `_beschreibung_zeichnen()`,
`_spiel_infozeilen()`, `_kachel_platzhalter()`, `_raster_kopf()`,
`_fusszeile_zeichnen()`, `_restore_row_bg()` und
`_rechtecke_flippen()` - und denselben Uebersprung-Schalter
(`ART._defer_uncached`) samt demselben Nachlader. Der Test prueft
jeden dieser acht Aufrufe einzeln.

Und die Reihenfolge aus **Build 305** gilt auch hier: erst das Cover
holen, dann die Karte zeichnen - wer noch nicht weiss, wo das Cover
hinkommt, kann seine Flaeche nicht aussparen.

### Zwei Dinge, die erst das erste Bild gezeigt hat

1. **Die Beschreibung lief quer durchs Bild**, waehrend Titel und
   Daten mittig standen. Grund: `_beschreibung_zeichnen()` rechnet mit
   der KLEINEREN Schriftstufe (`skala = s - 1`), aus 60 Zeichen werden
   dort also 90. Sie bekommt jetzt ein eigenes, schmaleres Rechteck
   innerhalb der freigeraeumten Spalte.
2. **Die Textspalte war zu breit.** 150 Zeichen waren als Obergrenze
   gedacht und wurden zur Breite - gekuerzt auf 60.

`tools/screenshots_bauen.py` erzeugt die Ansicht jetzt als
`preview_12_galerie_flow.png`, ueber die **echte** Einstellung
gesetzt und nicht ueber eine Attrappe: so laeuft genau der Weg, den
das Frontend auch nimmt, samt HDMI-Schwelle.

### Und eine Zahl, die zwei Galerien zusammengezaehlt hat

`test_hochkant2.py` verlangte, dass `geo["text_y"]` in frontend.py
**genau zweimal** vorkommt - einmal gesetzt, einmal gelesen. Die
Zusage dahinter: *die Galerie rechnet ihre Masse nicht selbst nach,
sie liest sie aus der Geometrie.* Die galt, solange es EINE Galerie
gab. Jetzt gibt es zwei, jede mit ihrer eigenen Geometrie - und eine
Zahl ueber die ganze Datei zaehlt beide zusammen und meldet rot,
obwohl beide sich richtig verhalten.

Geprueft wird jetzt **im Koerper** der jeweiligen Methode, und zwar
fuer beide Galerien einzeln. Dazu zwei neue Zusagen: keine von beiden
rechnet `text_y` oder `gross_x` selbst, und der Coverflow hat seine
EIGENE Geometrie, statt die fremde zu biegen.

> Dieselbe Lehre wie in Build 310: eine Zahl prueft nur dann etwas,
> wenn sie die Zusage trifft und nicht die Gelegenheit.

### Neue Pruefungen

* **geaendert** `tools/test_hochkant2.py` - siehe oben.
* **neu** `tools/test_galerie_flow.py` - 46 Pruefungen: die Vorgabe
  ist „klassisch" und kaputte Werte fallen darauf zurueck (auch
  Nullbytes in der Datei); der Coverflow laeuft auf 1920x1080,
  1280x720 und hochkant, aber NICHT auf 320x240 und 640x480 - und die
  Schwelle 720 ist dieselbe wie im Rest des Hauses; die Reihe hat
  fuenf Plaetze, die Mitte ist Platz 0 und der groesste, die
  Nachbarpaare sind symmetrisch, alles liegt im Bild und der Text
  beginnt unter der Reihe; die Ansicht zeichnet auf vier Groessen
  **vier Schritte hintereinander**, also auch ueber den schnellen
  Pfad und an beiden Raendern der Liste (wo Nachbarn fehlen); der
  klassische Weg zeichnet unveraendert weiter; alle acht geteilten
  Aufrufe sind da; das Cover wird vor der Karte geholt; der Verteiler
  steht **genau einmal** und ganz oben; und Menuepunkt, Zweig und alle
  fuenf Texte existieren in beiden Sprachen.

## Nachtrag Build 314 - drei Hauptseiten und ein Satz Geraetefotos

Nutzerwunsch, woertlich: *„alle drei machen unter menue mit schalter
zum hin und herwechseln, koenntest du bitte diese als systemarts /
boxarts dann verwenden? fuer das neue?"* - dazu 18 Fotos von
Konsolen.

Also: **Kachelwand** (Entwurf 7), **Dashboard** (Entwurf 8) und
**Karussell** (Entwurf 9) als vier Werte an einem Schalter, nur auf
HDMI, und die Geraetefotos als Kategoriebild.

### Drei Wege und nicht einer mit Schaltern drin

Die drei Entwuerfe teilen keine Geometrie. Die Kachelwand ist ein
Raster mit Beschriftung, das Dashboard eine Liste neben einer Tafel,
das Karussell eine Reihe aus fuenf Karten. Ein gemeinsamer
Zeichenweg mit drei Verzweigungen waere an jeder Stelle „wenn Stil X,
dann anders" - und genau so entsteht Code, den niemand mehr anfasst.

Was sie sich sehr wohl teilen, und der Test prueft jeden Aufruf
einzeln: `_kat_logo()`, `_kat_zahlen()`, `_kat_infozeilen()`,
`_kachel_rahmen()`, `_kachel_platzhalter()`, `_kachel_feld()`,
`_kat_bild_luecke()`, `_restore_row_bg()`, `_rechtecke_flippen()`,
`_kat_kopf()` und `_kat_fusszeile()`.

### Der Stil steht UEBER der Ansicht

Die Hauptseite hatte bereits drei Ansichten (Liste, Raster, Galerie).
Die beantworten „wie dicht stehen die Kategorien"; die drei Entwuerfe
beantworten „wie sieht eine Kategorie aus". Beides zu kombinieren
haette zwoelf Bilder ergeben, von denen elf erklaert werden muessten.
Der Verteiler steht deshalb vor dem der Ansicht - steht der Schalter,
entscheidet er allein.

### Warum „klassisch" die Vorgabe bleibt

Dieselbe Begruendung wie bei Build 313, und sie ist eine Messfrage:
die drei neuen Stile zeichnen je Schritt mehr - die Kachelwand eine
Beschriftung je Kachel, das Dashboard eine ganze Tafel, das Karussell
fuenf Karten statt einer. Abschnitt J des Bench misst, was
eingestellt ist. Hier steht deshalb **keine geschaetzte Millisekunde**
fuer die Stile, nur die Flaechen, die nachgerechnet sind: das
Dashboard raeumt je Schritt seine beiden Felder frei, bei 1920x1080
zusammen rund 3,5 MB; das Karussell fuenf Karten plus Textspalte.

### Der Fotosatz: 420x320 quer, Grund C_PANEL

Die Abzeichen unter `sysart/` sind hochkant 320x420, weil ein Kreis
mit Text darunter hochkant ist. Von den Fotos liegen 14 von 17 quer.
Nachgerechnet am Kachelfeld der Kachelwand bei 1920x1080 (260x182
Punkte): eine 4:3-Kachel fuellt davon 239 Punkte Breite, eine
3:4-Kachel nur 139 - der Unterschied zwischen „Konsole" und
„Briefmarke". Der Fotosatz liegt deshalb in einem **eigenen Ordner**
(`frontend/sysart_foto`) und laesst `sysart/` unberuehrt; die drei
klassischen Ansichten rechnen dort unveraendert mit hochkant 3:4.

Der Grund der Fotos ist C_PANEL (28,32,44) und nicht Transparenz: der
Alphakanal in `.art` ist durchgehend 0 und wird vom Frontend gar
nicht angesehen. Genau denselben Weg geht `sysart_abzeichen.py` seit
Build 99 - deshalb passen Foto und Abzeichen auf derselben Karte
nebeneinander, ohne dass man den Wechsel sieht.

**Nicht uebernommen wurde ein Foto:** der beige Roehren-Computer
traegt ein sichtbares Wasserzeichen („Adobe Stock | #113176138"). Ein
lizenzpflichtiges Stockfoto gehoert nicht in ein oeffentliches
MIT-Repository, also bleibt `COMPUTER` beim Abzeichen.

### Die Lochsuche im Konverter - und die Zahlen dahinter

Bei Master System, Mega Drive, TurboGrafx, PlayStation, N64 und
Saturn liegt das Controllerkabel in einer Schleife auf dem Tisch. Das
Weiss INNERHALB dieser Schleife ist vom Bildrand aus nicht
erreichbar - eine Flutfuellung kommt dort nie an, und auf der
fertigen Kachel stand ein weisser Fleck neben dem Geraet.

Alles Weisse zu entfernen geht nicht: Lichter auf dem Gehaeuse sind
auch fast weiss. Entschieden wird deshalb nach **Flaeche**, und die
Grenze ist gemessen und nicht geraten (Anteil der groessten
eingeschlossenen hellen Flaeche je Bild):

| entfernen (Hintergrund) | | behalten (Glanz/Kunststoff) | |
|---|---|---|---|
| SMS | 5,80 % | Neo Geo | 0,31 % |
| Genesis | 2,38 % | GBC | 0,14 % |
| TGFX16 | 2,27 % | Arcade | 0,02 % |
| PSX | 1,23 % | SNES | 0,02 % |
| N64 | 1,21 % | alle uebrigen | < 0,01 % |
| Saturn | 0,66 % | | |

Zwischen 0,31 % und 0,66 % liegt der Faktor zwei; die Vorgabe von
0,45 % steht in der Mitte und laesst sich mit `--loecher-anteil`
verstellen.

> Beim ersten Anlauf lief die Lochsuche wirkungslos durch: sie holte
> sich die Hintergrundfarbe selbst aus den vier Ecken - nur sind die
> zu dem Zeitpunkt laengst durchsichtig, die Liste war leer, und die
> Funktion stieg sofort wieder aus. Der Kontaktbogen sah danach aus
> wie vorher. Die Farbe wird jetzt EINMAL am Anfang bestimmt und
> weitergereicht.

### Ein Fehler aus Build 313, gefunden durch den neuen Test

Der Bildvergleich gegen einen vollen Aufbau ist das staerkste
Werkzeug in diesem Haus, und das neue Karussell hat ihn mitgebracht.
Er fand dort **3.486** stehengebliebene Bildpunkte - und als ich ihn
danach einmal am **Coverflow aus Build 313** laufen liess, waren es
**5.014**.

Dieselbe Ursache in beiden: je Platz freiraeumen und sofort zeichnen.
Dann radiert der Nachbar rechts (er kommt nach der Mitte dran) neun
Spalten aus dem Schlagschatten der grossen Karte, und das
Freiraeumen der Textspalte drei Zeilen darunter ebenfalls. Sichtbar
war das als hauchduenner heller Strich an zwei Kanten - zu wenig, um
es im Standbild zu bemerken.

Man koennte die Luecken vergroessern, bis sich nichts mehr beruehrt;
dann haengt das Bild an einer Rechnung, die beim naechsten
Seitenverhaeltnis wieder knapp wird. **Zwei Durchlaeufe** loesen es
ein fuer alle Mal: erst alles freiraeumen, dann alles zeichnen, die
grosse Karte zuletzt. Wer zuletzt zeichnet, gewinnt.

### Was erst das Bild gezeigt hat

1. **Das Dashboard hatte ein leeres Drittel.** Das Bild bekam einen
   festen Anteil (42 % der Tafelhoehe), und darunter brauchten die
   Zahlen eben nur so viel Platz, wie sie brauchen. Jetzt wird der
   Textblock ausgerechnet und das Bild bekommt den Rest.
2. **Unter den drei Zahlenkaesten standen dieselben drei Zahlen noch
   einmal klein** - `_kat_infozeilen()` liefert genau Eintraege,
   Ordner und Favoriten. Die Zeilen sind raus.
3. **Ein nackter Strich ueber die volle Breite** sieht aus wie eine
   Trennlinie, nicht wie eine Angabe. Der Balken hat jetzt eine
   Beschriftung.
4. **Das Karussell hing oben und die untere Bildhaelfte war leer.**
   Der Grund: die BREITE begrenzt die Karten, nicht die Hoehe - fuenf
   nebeneinander passen quer nur bis zu einer gewissen Groesse, der
   senkrechte Platz bleibt uebrig. Der ganze Block wird jetzt in dem,
   was da ist, zentriert.
5. **Die Nachbarn im Karussell waren harte Rechtecke.** Der Grund der
   Bilder IST C_PANEL - ohne Karte darunter steht da ein
   abgeschnittener Kasten auf dunklem Grund. Eine abgerundete Flaeche
   kostet eine Fuellung und macht daraus eine Karte.

### Neue Pruefungen

* **neu** `tools/test_hauptseite_stil.py` - unter anderem: die Vorgabe
  ist „klassisch", kaputte Werte fallen darauf zurueck und der
  Schalter laeuft durch alle vier; die drei Stile laufen auf
  1920x1080, 1280x720, hochkant und 2560x1440, aber NICHT auf 320x240
  und 640x480 - mit derselben Schwelle 720 wie im Rest des Hauses;
  die Geometrien liegen im Bild, Liste und Tafel ueberlappen nicht,
  die Felder liegen in der Tafel, die Karussellkarten sind
  symmetrisch und liegen **quer**; alle drei zeichnen vier Schritte
  hintereinander auf vier Groessen und auch mit einer **einzigen**
  Kategorie; **der schnelle Pfad ist bitgenau wie ein voller Aufbau**
  (18 Vergleiche); keiner der drei zaehlt selbst durch die Eintraege;
  das Bild wird vor der Karte geholt und die Aussparung an genau
  einer Stelle gerechnet; der Fotosatz wird bevorzugt und faellt bei
  jedem der acht Namen ohne Foto auf das Abzeichen zurueck, waehrend
  `_kat_kachel_zeichnen()` **gar nicht** nach Fotos fragt; die
  `.art`-Dateien sind entpackbar, alle 420x320 und haben C_PANEL in
  der Ecke; der Verteiler steht genau einmal und vor dem der Ansicht.
* **geaendert** `tools/test_galerie_flow.py` - drei Bildvergleiche
  gegen den vollen Aufbau (die den Fehler oben gefunden haben) plus
  die Zusage, dass in zwei Durchlaeufen gearbeitet wird und die
  grosse Karte zuletzt kommt. Erst hashen, dann zaehlen: der Puffer
  ist acht Megabyte, und ihn im gruenen Fall Punkt fuer Punkt in
  Python zu vergleichen dauerte laenger als der ganze uebrige Test.
* **geaendert** `tools/screenshots_bauen.py` - drei neue Szenen
  (`preview_13_haupt_kachelwand.png`, `preview_14_haupt_dashboard.png`,
  `preview_15_haupt_karussell.png`), gesetzt ueber die **echte**
  Einstellung und nicht ueber eine Attrappe.
* **neu** `PC-Tools/sysart_foto_convert.py` - das Werkzeug zum
  Nachliefern eigener Geraetefotos.

## Nachtrag Build 315 - der Netplay-Core, drei Fotos und ein Durcheinander

### Der gemeldete Fehler: zwei Ansichten uebereinander

Nutzer-Rueckmeldung zu Build 314, in zwei Schritten praezisiert:

> *„wenn ich die ansicht wechsel baut sich die alte dahinter auf und
> es gibt ein durcheinander beide ansichten ueberschneiden sich dann"*
>
> *„wenn ich quasi in der listen ansicht auf der hauptseiten nach
> unten durchscrolle und es oben wieder anfaengt"*

**Die Ursache stand in `_draw_navigate_cats_impl()`**, dem leichten
Zeichenweg der klassischen Kategorienliste. Er beginnt mit:

```python
if self.aktuelle_ansicht_haupt() != "liste":
    return False
```

Das war bis Build 313 vollstaendig. Seit Build 314 gibt es ueber der
Ansicht aber noch den **Stil**, und der gewinnt (siehe
`_draw_page_cats_impl()`). Steht die Ansicht auf „liste" und der Stil
auf „kachelwand", zeichnet der Stil - dieser Pfad hielt sich trotzdem
fuer zustaendig, malte zwei klassische Listenzeilen mitten in die
Kachelwand und meldete „erledigt", womit der Stil gar nicht mehr zum
Zug kam.

> Die Lehre ist dieselbe wie in Build 284: wer eine neue
> Entscheidungsebene einzieht, muss JEDE Stelle nachziehen, die die
> alte abfragt - nicht nur die, die man gerade bearbeitet.

**Warum der Test aus Build 314 das nicht gefunden hat**, und das ist
der eigentlich lehrreiche Teil: er ruft `draw_page_cats()` direkt
auf. Die Taste geht aber zuerst durch `_draw_navigate_cats()`. Ein
Test, der den Zeichenweg von unten anstoesst, prueft nie, ob ihn
ueberhaupt jemand erreicht.

Test 12 laeuft deshalb jetzt genau so, wie die Taste es tut
(`nav_anwenden` + `_draw_navigate_cats`, sonst voller Aufbau), einmal
komplett rundherum samt Umlauf von der letzten auf die erste
Kategorie, fuer alle vier Stile, und vergleicht jedes einzelne Bild
mit einem vollen Aufbau.

> **Werkzeugfalle am Rande:** zwei Laeufe dieses Vergleichs meldeten
> Abweichungen, die keine waren - Python hatte den alten Bytecode aus
> `__pycache__/` benutzt. Vor einem Bildvergleich nach einer Aenderung
> an `frontend.py` gehoert ein `find . -name __pycache__ -prune -exec
> rm -rf {} +` davor, sonst misst man die vorletzte Fassung.

### Der Netplay-Core als dritte Moeglichkeit

Nutzerwunsch: *„ausserdem haette ich gerne das core die mit
_netplay.rbf auf dem mister sind mit im core auswahlmenue mit
angezeigt werden! als dritte option!"* - und auf die Rueckfrage, wo:
*„da wo ich zwischen standard core oder Retroachievements core
auswaehle"*.

**Warum sie bisher nirgends auftauchten**, und das ist kein Versehen:
`fassungen()` in `fe/cores.py` verlangt, dass auf den Core-Namen ein
Unterstrich und dann eine ZIFFER folgt. Diese Regel haelt die
Praefix-Falle zu - ohne sie wuerde eine Auswahl fuer `_Console/SNES`
stillschweigend den `SNES_Tracker`-Core einsammeln.
`SNES_netplay_20260101` faellt durch dieselbe Regel heraus, weil nach
dem Unterstrich ein „n" steht.

Die Regel bleibt. Stattdessen wird die Netplay-Fassung
**ausdruecklich** gesucht - eine zweite, eng umrissene Frage statt
einer aufgeweichten ersten.

**Tolerant im Namen, eng im Aufbau.** Wie die Dateien auf seinem
Geraet heissen, weiss ich nicht (seine Antwort: „Bau es tolerant, ich
pruefe danach"). Erkannt wird der Core-Name, ein Unterstrich und
irgendwo danach „netplay" - oder der Core-Name allein in einem
Ordner, dessen Name „netplay" enthaelt, eine Ebene tief wie bei
`_RA_Cores/Cores`. Nicht erkannt wird `SNESNetplay.rbf` ohne
Trennzeichen.

**Kein erfundener `setname`.** Der RA-Core braucht ihn, weil
sage2050s Werkzeug seine Cores in einen eigenen Ordner legt und
MiSTer sie sonst nicht als getrennte Variante behandelt - das ist an
einer echten Installation verifiziert. Fuer die Netplay-Fassung ist
es das NICHT. Einen zu erfinden hiesse, ausgerechnet an der Stelle zu
raten, an der ein Spiel startet oder eben nicht.

**Der Rueckgabewert wechselt von Wahrheitswert auf Namen.**
`draw_core_choice_screen()` lieferte bisher True/False/None. Mit drei
Moeglichkeiten gibt es keinen Wahrheitswert mehr - und ein
stillschweigend stehengebliebenes `if use_ra:` waere bei der dritten
Option **wahr** geworden, ohne dass es jemand bemerkt haette. Jetzt
kommen `"normal"`, `"ra"`, `"netplay"` oder `None` zurueck, und der
Test prueft ausdruecklich, dass im ganzen Quelltext kein
`ra_core if use_ra else None` mehr steht.

Abgebildet wird die Antwort an **einer** Stelle
(`_core_wahl_tupel()`), gerufen von allen drei Aufrufern - Kategorie
betreten, Zufallsstart, Spielstart. Dieselbe Zuordnung dreimal zu
tippen ist genau die Sorte Verdopplung, die hier schon viermal
auseinandergelaufen ist.

### Drei weitere Fotos - und ein drittes Werkzeug im Konverter

32X und Virtual Boy liefen glatt durch. Der Computer ist ein
**3D-Rendering** und brachte ein Problem mit, das kein Studiofoto
hat: das Geraet steht auf einer hellgrauen Flaeche und wirft einen
weichen Schatten darauf.

Mehr Toleranz hilft dort nicht, und das ist nachgemessen: bei 75
reisst es Loecher in den Bildschirm, bei 95 in die Tastenkappen, bei
115 in die Maus. Das Gehaeuse ist genauso grau wie der Schatten, nur
heller.

Ueber die **Saettigung** sind sie zu trennen:

| | Farbe | Saettigung |
|---|---|---|
| Hintergrund | (207,207,207) | 0 |
| Schatten | (169,169,169) | 0 |
| Gehaeuse | (137,138,122) | 16 |
| Monitorrand | (204,225,226) | 22 |
| Monitor oben | (137,140,131) | 9 |
| dunkle Kante | (40,41,36) | 5 |

Grund und Schatten sind exakt neutral, das Geraet ist es nirgends.
`neutral_entfernen()` (Schalter `--neutral`) entfernt deshalb grosse
zusammenhaengende Flaechen mit Saettigung <= 2 - mit derselben
Groessenbedingung wie die Lochsuche, weil einzelne Bildpunkte des
Geraets durch JPEG-Rauschen zufaellig neutral werden koennen.

> Ein **verworfener Versuch**, der hier stehen bleibt, damit ihn
> niemand wiederholt: eine Flutfuellung mit Schritt-Toleranz (jeder
> Punkt gegen seinen NACHBARN statt gegen die Startfarbe), die den
> weichen Verlauf hinunterlaeuft. Sie lief auch das Gehaeuse hinauf -
> dessen Kanten sind in diesem Rendering weicher, als die Idee
> voraussetzt. Der Code ist wieder raus; eine Option, von der ich
> weiss, dass sie schlechte Bilder macht, ist schlechter als keine.

Dicht am Gehaeuse bleibt ein kleiner Rest Schatten stehen: dort faerbt
das zurueckgeworfene Licht ihn beige, und beige ist nicht neutral. In
Kachelgroesse faellt er nicht auf.

### Neue Pruefungen

* **neu** `tools/test_netplay_core.py` - `netplay_fassungen()` findet
  alle plausiblen Schreibweisen (eigener Ordner UND ein Ordner mit
  „netplay" im Namen, auch eine Ebene tief); die Praefix-Falle bleibt
  zu (weder `SNES_Tracker` noch `SNESNetplay`); `finde_netplay()`
  liefert die neueste; **Gegenprobe, dass `fassungen()` unveraendert
  ist** - haette ich die alte Regel aufgeweicht statt eine zweite
  Frage danebenzustellen, waere der Tracker jetzt eine Fassung von
  SNES; `find_netplay_core()` liefert `(name, None)`; der
  Auswahlbildschirm liefert einen Namen, zeigt genau die Optionen,
  die es wirklich gibt, laeuft umlaufend und liefert bei „zurueck"
  weiterhin `None` und nicht `"normal"`; alle drei Aufrufer fragen
  bei RA **oder** Netplay; und ohne Netplay-Datei aendert sich gar
  nichts.
* **geaendert** `tools/test_hauptseite_stil.py` - Test 12 (siehe
  oben): echte Tastenschritte einmal rundherum durch alle vier Stile.

## Nachtrag Build 316 - ein Schalter statt zwei

Build 314 hat die drei neuen Hauptseiten gebaut und dabei einen
Entwurfsfehler gemacht, der zwei Fehlermeldungen nach sich zog:

> *„wenn ich die ansicht wechsel baut sich die alte dahinter auf und
> es gibt ein durcheinander beide ansichten ueberschneiden sich dann"*
>
> *„bleibt aber in der listen ansicht, aber steuerung ist dann zum
> beispiel wie beim raster"*

**Beide haben dieselbe Wurzel: zwei Schalter fuer eine Frage.** Die
Hauptseite hatte eine Ansicht (Liste/Raster/Galerie), und Build 314
stellte einen zweiten Schalter („Hauptseiten-Stil") DARUEBER. Wer
gewinnt, entschied von da an jede Stelle im Code fuer sich - und
prompt kam das Bild von der einen Quelle und die Navigation von der
anderen.

Build 315 hat das Symptom behandelt (eine Abfrage im leichten
Zeichenweg nachgezogen). Build 316 behandelt die Ursache:

```python
ANSICHTEN_HAUPT = ("liste", "raster", "galerie",
                   "kachelwand", "dashboard", "karussell")
ANSICHTEN_HAUPT_NUR_HD = ("kachelwand", "dashboard", "karussell")
```

**Eine Frage, eine Antwort, eine Stelle.** `aktuelle_ansicht_haupt()`
beantwortet sie, `_ansicht_haupt_hd()` haelt die HDMI-Regel an genau
einem Ort, und jeder Zeichenweg und jede Navigation holen sie dort.
Der zweite Schalter ist weg: kein Menuepunkt, kein Zweig, kein
`_haupt_stil()`.

> Die Lehre, und sie ist aelter als dieser Build: eine neue
> Entscheidungsebene neben einer vorhandenen ist fast immer die
> falsche Antwort. Wenn sich zwei Schalter widersprechen koennen,
> werden sie es tun - und zwar an der Stelle, an die man gerade nicht
> gedacht hat.

### Die Taste ueberspringt, was nichts tut

Auf einer Roehre liefert `_ansicht_haupt_weiter()` nur die drei
klassischen Ansichten. Nicht aus Bequemlichkeit: eine Taste, die
dreimal hintereinander nichts sichtbar tut, haelt man fuer kaputt -
und ein Menuepunkt, der dreimal einen Namen anzeigt, hinter dem
nichts steht, erst recht.

### Die Uebernahme

Wer in Build 314/315 „Hauptseite: Kachelwand" eingestellt hatte, soll
nach dem Update nicht wieder vor der Liste sitzen.
`haupt_stil_uebernehmen()` traegt den alten Wert einmalig in die
Ansicht und setzt `haupt_stil.txt` auf „klassisch" - danach tut sie
nichts mehr. Die alte Datei wird NICHT geloescht: eine Datei zu
entfernen, die ein Nutzer vielleicht selbst angelegt hat, ist eine
Entscheidung, die ein Update nicht treffen muss.

> Beim Durchsehen des Builds fiel auf, dass die Funktion zwar
> geschrieben und importiert, aber **nirgends gerufen** war. Sie
> steht jetzt im Konstruktor, direkt neben
> `feinheiten_uebernehmen()`, und in einem `try` - eine Uebernahme,
> die schiefgeht, darf den Start nicht aufhalten. Der Test prueft
> ausdruecklich, dass sie gerufen wird: eine Uebernahme, die niemand
> ruft, ist eine Zeile Doku und sonst nichts.

### Der Game-Boy-Netplay-Core

> *„und warum wird der gameboy_netplay core nicht mit aufgelistet die
> anderen gehen"*

Weil der Vergleich buchstabengenau war. In der Systemtabelle heisst
der Core `_Console/Gameboy` (grosses G, kleines b), die Datei auf der
Karte `gameboy_netplay`. Bei NES, SNES und N64 stimmen beide
Schreibweisen zufaellig ueberein - **der Fehler zeigte sich also
ausgerechnet bei einem einzigen System und bei allen anderen nicht**,
und genau das macht ihn so schwer zu sehen.

Der Vergleich ignoriert jetzt Gross- und Kleinschreibung. Die
Praefix-Falle bleibt zu: es muss weiterhin ein Unterstrich folgen und
„netplay" darin vorkommen, denn kleiner geschrieben ist
`SNES_Tracker` immer noch nicht `SNES_netplay`. In die .mgl geht der
echte Dateiname, nicht eine zurechtgebogene Schreibweise.

### Zwei Werkzeugfallen, die Messungen verfaelscht haben

1. **`__pycache__`.** Zwei Laeufe des Bildvergleichs meldeten
   Abweichungen, die keine waren - Python benutzte den alten Bytecode.
   Nach einer Aenderung an `frontend.py` gehoert
   `find . -name __pycache__ -prune -exec rm -rf {} +` vor jeden
   Bildvergleich.
2. **Der Bildspeicher verdraengt.** `ArtCache.LIMIT` steht auf 60
   Bildern; der Test baut 28 Kategorien in sechs Ansichten mit je
   eigenen Kastengroessen. Der Zwischenspeicher ist modulweit und
   wird von beiden Seiten des Vergleichs geteilt: die eine Seite hat
   ein Bild noch, die andere nicht mehr - und dann vergleicht man ein
   fertiges Bild mit einem Platzhalter und haelt den Unterschied fuer
   einen Zeichenfehler. Bis zu 500.000 „abweichende" Bildpunkte, alle
   unecht. Der Test hebt das Limit deshalb fuer seine Dauer an; dass
   die Verdraengung funktioniert, prueft ein anderer Test.

### Neue Pruefungen

* **neu geschrieben** `tools/test_hauptseite_stil.py` - jetzt gegen
  sechs Ansichten statt zwei Schalter: die Liste und die HD-Teilmenge
  stimmen, Vorgabe und Rueckfall stimmen; es gibt **keinen zweiten
  Schalter mehr** (kein Menuepunkt, kein Zweig, kein `_haupt_stil()`);
  die HD-Regel steht an genau einer Stelle und die Taste ueberspringt
  auf der Roehre die drei HD-Ansichten; ein Ansichtswechsel wirft
  **alle sechs** Zwischenspeicher weg; alle sechs zeichnen auf vier
  Groessen und mit einer einzigen Kategorie; der schnelle Pfad ist
  bitgenau; **echte Tastenschritte einmal rundherum** fuer alle sechs;
  die Uebernahme laeuft, laeuft nur einmal und wird beim Start
  wirklich gerufen; und die alten `haupt_stil_*`-Textschluessel sind
  raus.
* **geaendert** `tools/test_netplay_core.py` - der Game-Boy-Fall mit
  abweichender Schreibweise, samt Gegenprobe, dass die Praefix-Falle
  zubleibt.

## Nachtrag Build 317 - drei Meldungen, zwei Ursachen

Zu Build 316 kamen drei Saetze:

> *„liste mit hoch runter passt, raster galerie und karussell muss mit
> links rechts steuerbar sein, hier greift wohl noch die steuerung aus
> der listen ansicht"*
>
> *„warum werden mir bei snes und anderen kategorien 0 eintraege
> angezeigt obwohl ordner und roms in den kategorien drin sind"*
>
> *„und ab und zu ein paar haenger beim scrollen"*

Der erste ist eine eigene Ursache. Der zweite und der dritte sind
**dieselbe**.

### Die Steuerung: eine Zuordnung, die kein Test erreichen konnte

Die Schrittweiten standen als Verschachtelung `def _schritte(...)`
mitten in `run()`. Von aussen nicht aufrufbar - und
`tools/test_ansichten.py` hat sich deshalb seit Build 127 mit einem
Taschenspielertrick beholfen: die Funktion per Zeichenkettensuche aus
dem Quelltext schneiden, mit `exec()` neu bauen und DIE pruefen.

Das hat funktioniert und war trotzdem falsch:

> **Ein Test, der den Quelltext nachbaut, prueft seine eigene
> Nachbildung mit.**

Und es hatte Folgen. Build 314 brachte drei neue Ansichten, die in
dieser Zuordnung schlicht fehlten - sie fielen in den Rueckfall und
liessen sich wie eine Liste steuern. Gemeldet hat es der Nutzer, nicht
der Test.

Jetzt ist es eine Methode, `nav_schritte()`, und beide Seiten der
Hauptschleife rufen sie. Die Zuordnung folgt weiter dem, was man
SIEHT:

| Form | Ansichten | hoch/runter | links/rechts |
|---|---|---|---|
| senkrecht | Liste, **Dashboard** | ein Schritt | eine Seite |
| Flaeche | Raster, **Kachelwand** | eine REIHE | ein Nachbar |
| waagerecht | Galerie, **Karussell** | eine Seite | ein Nachbar |

Das Dashboard steht bewusst in der ersten Zeile und nicht in einer
eigenen: seine Kategorien liegen untereinander, dort ist der
Rueckfall genau richtig. Es einzutragen, nur damit es erwaehnt ist,
waere eine Zeile, die nichts tut.

### Die Null und die Haenger: dieselbe Zeile

`_kat_zahlen()` aus Build 314 zaehlte die Eintraege **direkt im
Knoten** - und zwar **je Kategorie beim ersten Sichtbarwerden**.

  * Wer seine ROMs in Unterordnern liegen hat (also die meisten),
    bekam eine Null. Die Unterordner wurden nicht mitgezaehlt.
  * Und gezaehlt wurde mitten im Tastendruck, beim ersten Erscheinen
    einer Kachel. Jede neue Kachelseite brachte einen neuen Durchlauf
    mit - das waren die Haenger.

Beides faellt mit derselben Aenderung weg. Nachgemessen an einem Baum
von der Groesse seiner Sammlung (25 Kategorien, 32.500 Eintraege, je
acht Unterordner):

| | Zeit |
|---|---|
| rekursiv ueber **alle 25 auf einmal** (`_count_tree_items`) | **0,041 ms** |
| je Eintrag gefiltert, eine Kategorie nach der anderen (bisher) | 0,365 ms |

Der rekursive Weg ist nicht nur richtiger, sondern **neunmal
billiger**: er zaehlt mit `len()` je Knoten statt mit einer
Python-Schleife je Eintrag. Es gab also nie einen Grund, das
stueckweise zu tun - der alte Code hat teuer bezahlt und dafuer die
falsche Zahl bekommen.

`_kat_zaehlwerk()` fuellt die Tabelle jetzt in einem Zug, und es ist
dieselbe Zahl, die auch der Einrichtungsassistent nennt - zwei
Zaehlweisen waeren zwei Wahrheiten.

**Die Favoriten bleiben getrennt** (`_kat_favoriten()`). Das ist der
teure Teil: jeder Eintrag muss einzeln gegen die Favoritenmenge
gehalten werden. Gebraucht wird er nur in EINEM der drei Zahlenkaesten
des Dashboards, und dort nur fuer die markierte Kategorie. Haette die
Kachelwand ihn mitgezaehlt, waere der Haenger geblieben - nur an einer
anderen Stelle.

### Die vierte Schraube am Bildspeicher

Der Bildvergleich in `test_hauptseite_stil.py` meldete erneut
Abweichungen, die keine waren. In Build 316 stand dazu, man muesse
`ArtCache.LIMIT` anheben - das war **nur die halbe Wahrheit**: seit
Build 74 verdraengt zusaetzlich ein SPEICHER-Budget
(`ORIGINAL_BUDGET`/`SCALED_BUDGET`, je mit eigener Mindestanzahl).
Welche Bilder dabei herausfliegen, haengt an der Reihenfolge, und
damit vergleicht man ein fertiges Bild mit einem Platzhalter. Es sind
vier Schrauben, nicht eine.

### Neue Pruefungen

* **geaendert** `tools/test_ansichten.py` - Test 6 ruft jetzt
  `nav_schritte()` statt einer aus dem Quelltext geschnittenen
  Nachbildung, und prueft alle sechs Ansichten einzeln samt der
  Zusage, dass `run()` nicht selbst rechnet.
* **geaendert** `tools/test_hauptseite_stil.py` - zwei neue
  Abschnitte: die Steuerung aller sechs Ansichten, und die Zaehlung
  (Unterordner zaehlen mit; ein Aufruf fuellt die Tabelle fuer ALLE
  Kategorien; die Favoriten stehen NICHT darin und werden rekursiv
  und nur fuer die markierte Kategorie gezaehlt; eine geaenderte
  Kategorienliste wirft die Tabelle weg).

## Nachtrag Build 318 (v5.0) - der Coverflow wird eine Ansicht, und das Tempo kommt aus einer Tabelle

Drei Dinge auf einmal, weil er es so wollte: *„alles in einem Rutsch
bitte"*.

### Dieselbe Verdopplung, zum dritten Mal

> *„in denn neuen ansichten koennte das scrollen nach links und rechts
> noch schneller gehen so wie in denn alten ansichten auch"*

Die Wiederholrate kennt einen langsamen Boden fuer Seitenspruenge
(`REPEAT_FLOOR_PAGE` = 0,25 s, also vier Schritte je Sekunde). Welche
Richtung eine Seite bewegt, stand in `_seiten_aktionen_melden()` - und
zwar als **zweite Tabelle**, mit dem Kommentar:

> *„Die Zuordnung ist dieselbe wie bei _schritte() in der
> Ereignisschleife, und das ist Absicht: es ist dieselbe Frage, einmal
> fuer die Schrittweite und einmal fuer das Tempo."*

War sie dann nicht. Build 314 brachte drei neue Ansichten, Build 317
trug sie in die Schrittweiten ein - und **hier fehlten sie weiter**.
Sie landeten im Rueckfall, galten damit als Seitensprung und waren auf
vier Schritte je Sekunde gedeckelt, obwohl links/rechts bei ihnen die
billigste Bewegung ueberhaupt ist.

Jetzt wird `nav_schritte()` **gefragt** statt nachgebaut:

```python
_MOVE, _SEITE = 1, -1
hoch_runter, links_rechts = self.nav_schritte(ansicht, merker, _MOVE, _SEITE)
seiten = []
if hoch_runter == _SEITE: seiten += ["up", "down"]
if links_rechts == _SEITE: seiten += ["left", "right"]
```

Eine Richtung ist genau dann ein Seitensprung, wenn ihre Schrittweite
die Seitenweite ist. Der Platzhalter fuer die Seite ist negativ, weil
eine echte Spaltenzahl immer >= 1 ist - eine Verwechslung ist damit
ausgeschlossen.

> **Zum dritten Mal dieselbe Lehre** (Build 316 die Hauptseite, 317 die
> Schrittweiten, 318 das Tempo): wenn zwei Stellen dieselbe Frage
> beantworten, laufen sie auseinander. Nicht vielleicht - sicher.

### Der Coverflow wird eine Ansicht

> *„koennen wir zusaetzlich die alte galerie ansicht auch noch wieder
> dazuholen?"*

Beide gab es - nur hing der Coverflow an einem zweiten Schalter
(*Galerie-Stil*) ueber der Ansicht. Dieselbe Form, die auf der
Hauptseite schon zweimal schiefgegangen ist. Also dieselbe Aufloesung
wie in Build 316:

```python
ANSICHTEN = ("liste", "raster", "galerie", "coverflow")
ANSICHTEN_NUR_HD = ("coverflow",)
```

Der Schalter ist weg (kein Menuepunkt, kein Zweig, kein
`_galerie_flow()`), der Verteiler sitzt dort, wo auch die anderen
Ansichten entschieden werden, und `galerie_stil_uebernehmen()` traegt
eine alte Einstellung einmalig nach.

**Auf der Roehre faellt der Coverflow auf die GALERIE zurueck, nicht
auf die Liste** - wer ihn eingestellt hat, will eine Galerie sehen.

### Die unechten Abweichungen im Bildvergleich - bis zum Ende

Der Bildvergleich zwischen schnellem Pfad und vollem Aufbau ist das
schaerfste Werkzeug im Haus. Er misst aber nur dann das **Zeichnen**,
wenn beide Seiten denselben **Zustand** sehen. Fuenf Dinge standen dem
im Weg - drei davon neu in diesem Build, und zwei, die in Build 316 und
317 als „die Ursache" notiert wurden, obwohl sie es nur mit waren:

| # | Ursache | Loesung |
|---|---------|---------|
| 1 | alte Bytecode-Dateien (`__pycache__`) | vor dem Lauf loeschen |
| 2 | Verdraengung im Bildspeicher - **vier** Schrauben | `LIMIT`, `ORIGINAL_BUDGET/MIN`, `SCALED_BUDGET/MIN` |
| 3 | der Cover-Schutz | `f._last_input_time = 0` |
| 4 | **der Schimmer** | `PULSE_EFFECT_DISABLED_FLAG` |
| 5 | **das Auslagern** | `A.ART.auslagern = None` |

**Zu 3 - der Cover-Schutz.** `_sync_cover_defer()` setzt

```python
ART._defer_uncached = (time.monotonic() - self._last_input_time < COVER_SETTLE)
```

Im Pruefstand steht die Uhr. Die Differenz ist also immer 0, der Schutz
damit immer an - und dann zeigt eine Seite nur die Bilder, die
zufaellig schon im Speicher liegen. Beide Seiten teilen sich diesen
Speicher, und schon vergleicht man ein fertiges Bild mit einem
Platzhalter. Dass der Schutz selbst funktioniert, pruefen die Tests aus
Build 244/300.

**Zu 4 - der Schimmer.** `_pulse_factor()` rechnet
`0,90 + 0,10 * (0,5 + 0,5 * sin((time.monotonic() - _pulse_t0) * 2pi))`.
Beide Seiten bekommen denselben `_pulse_t0` - aber nicht dieselbe
**Phase**, denn die Uhr des Pruefstands wird im Lauf weitergestellt.
Heraus kommt ein Farbwert, der um genau eins danebenliegt: **(28,32,44)
gegen (29,33,45)**. Je laenger der Lauf schon dauert, desto mehr Faelle
trifft es - und genau deshalb lief der Test **allein gruen und im
Pruefstand rot**. Den Schalter dafuer gab es schon
(`PULSE_EFFECT_DISABLED_FLAG`); gefunden wurde die Ursache, indem der
Unterschied nicht gezaehlt, sondern **ausgedruckt** wurde:

```
DIAG schnell=b', \x1c'  voll=b'-!\x1d'
```

Zwei Bytefolgen, drei Kanaele, jeder um eins daneben. Eine Zahl
(„11.369 Bildpunkte") haette das nie gezeigt.

**Zu 5 - das Auslagern.** Die einzige Ursache, die nicht an der Uhr
haengt, sondern an einem **Faden**. `_kat_logo()` fragt mit
`auslagern_ok=True`; hat der Bildspeicher das Bild in dieser
Kastengroesse noch nicht, gibt er es an den Vorauslader ab und liefert
fuer diese Runde `None`. Der Zeichenweg malt dann **absichtlich** den
Platzhalter - auf dem Geraet kommt das Bild eine Runde spaeter nach.
Im Bildvergleich heisst das: die erste Seite malt Platzhalter, bis der
Faden fertig ist, die zweite findet das Bild schon im Speicher und malt
es. **44.192 Bildpunkte** Unterschied, Platzhalterfarbe gegen Foto - und
kein einziger davon ein Zeichenfehler. WER gewinnt, entscheidet allein,
wie schnell der Faden an diesem Tag war; genau deshalb war der Befund
von Lauf zu Lauf ein anderer.

```
DIFF kachelwand 1920x1080 +1 x3: 44192 Punkte  y 198..326  x 215..1477
   schnell RGB(28,32,44)  voll RGB(191,173,133)  x985
```

Links die Platzhalterfarbe, rechts ein Foto. Mit `ART.auslagern = None`
rechnet `get_scaled()` selbst, sofort, und beide Seiten sehen dasselbe.
Gesetzt wird es in `Frontend.__init__` (`ART.auslagern =
PREWARMER.dringend`), also muss es **nach jedem `make_frontend()`**
wieder heraus. Dass das Auslagern selbst funktioniert, pruefen die
Tests aus Build 105.

Erst danach waren alle 36 Vergleiche bitgenau und der Pruefstand
**175 gruen, 0 rot**.

> **Zwei Lehren.** Erstens: ein Unterschied in *Platzhalterfarbe* ist
> eine Frage an den Zustand, kein Befund ueber das Zeichnen. Zweitens:
> 15 -> 7 -> 0 Fehler in drei Schritten heisst nicht, dass der erste
> Schritt falsch war - es heisst, dass mehrere Ursachen dasselbe
> Symptom machen. Wer beim ersten Rueckgang aufhoert, hat eine Ursache
> behoben und drei stehen gelassen, und genau das ist in Build 316 und
> 317 passiert.

### Was v5.0 sonst noch gebraucht hat

* `FRONTEND_VERSION` auf `"5.0"` (die kanonische Quelle in
  `fe/update_check.py`), Kopfzeile in `frontend.py`, beide READMEs.
* Der Changelog-Block „Nach v4.9 - noch nicht veroeffentlicht" ist
  jetzt der v5.0-Block.
* Beide READMEs haben einen neuen Abschnitt „Neu in v5.0" statt des
  alten v4.9-Abschnitts.
* Die vier PDFs und die Funktionsliste neu erzeugt.

### Neue Pruefungen

* **geaendert** `tools/test_galerie_flow.py` - prueft jetzt die
  ANSICHT statt des Schalters: vier Werte, HD-Regel mit Rueckfall auf
  die GALERIE, die Taste ueberspringt den Coverflow auf der Roehre,
  die Uebernahme laeuft genau einmal, der alte Schalter ist samt
  Textschluesseln weg, und `_draw_items_galerie()` entscheidet nichts
  mehr.
* **geaendert** `tools/test_ansichten.py` - vier Ansichten statt drei,
  und `nav_schritte()` wird jetzt an drei Stellen gerufen (zweimal
  run(), einmal die Tempo-Meldung).
* **geaendert** `tools/test_hauptseite_stil.py` - zwei neue
  Abschnitte: der Coverflow als Ansicht samt Uebernahme, und die
  Zusage, dass das Tempo aus derselben Tabelle kommt wie die
  Schrittweite (inklusive der Gegenprobe, dass links/rechts in
  Kachelwand und Karussell NICHT mehr gedeckelt ist).

## Nachtrag Build 319 - gezaehlt statt vermutet: vier Bremsen, und keine lag dort, wo sie stand

> *„Ich moechte das es das beste frontend wird fuer denn Mister !
> Schnell und lag frei !"*

Der Auftrag war: die vier neuen Ansichten messen, die „5,25 ms Rest in
Python" nach C verlagern, und klaeren, warum die Aussparung nur
„16 von 20" mal greift. **Keiner der drei Punkte war das, was sein Name
sagte** - und beim Nachsehen kamen zwei weitere dazu.

### 1. „Rest in Python" war ein Name, keine Messung

Im Bericht stand unter `karte_mit_schatten 769x945`:

```
gemessen                      9,23 ms
Modell daraus (2,55 ms/MB)    ...
Rest in Python                5,25 ms
```

Gerechnet wurde die Zeile als *gemessen minus Modell minus Vorlage
minus Teile*. Das Modell ist ein Preis je Megabyte aus Abschnitt I.
**Die Zeit im Kopierer selbst hat nie jemand genommen** - der Haken dort
zaehlte Aufrufe, Zeilen und Bytes, aber keine Uhr. Was davon Python war
und was C, liess sich aus der Zeile gar nicht ablesen; sie hiess nur
so. Build 270 hat genau diese Luecke beim C-*Fueller* geschlossen, beim
*Kopierer* blieb sie in Build 303 offen.

Nachgemessen auf dem Entwicklungsrechner, mit der Uhr am Kopierer:

```
im Kopierer (Sprung nach C + Kopie)   51,1 us
davor und danach in Python             6,7 us
```

Die Vorbereitung in Python ist ein Achtel. Dort war nichts zu holen -
und „nach C verlagern" haette nichts gebracht. Der Haken nimmt jetzt
die Zeit, und der Bericht nennt beide Zahlen getrennt.

### 2. Was wirklich bremste: der Zeigerspeicher

Jeder Sprung nach `libdragend` braucht die Adresse des Puffers.
`fe/art.py::_roh_zeiger()` merkt sie sich seit Build 221 - mit **sechs
Plaetzen**, und wenn der siebte kommt, wird **alles** weggeworfen. Seit
Build 299 kopiert die Karte aus einer Vorlage, in bis zu **vier
Scheiben** um das Cover herum, und jede Scheibe war eine eigene
`memoryview`. Vier plus Bildspeicher, Hintergrundkopie und `mmap` sind
sieben.

`tools/diag_zeiger.py` zaehlt es je Scrollschritt:

| Ansicht | Zeiger gefragt | NEU gebaut | geleert |
|---|---|---|---|
| Spieleliste Liste | 21,5 | **7,2** | 1,20 |
| Spieleliste Galerie | 27,1 | **7,5** | 1,25 |
| Spieleliste Coverflow | 33,0 | **7,5** | 1,25 |
| Hauptseite Kachelwand | 29,0 | **13,5** | 2,25 |
| Hauptseite Karussell | 43,0 | **7,5** | 1,25 |
| Spieleliste Raster | 15,0 | 0,0 | 0,00 |

In **jedem** Schritt mindestens einmal geleert - in jeder Ansicht, die
eine Karte mit Schatten zeichnet. Das Raster zeichnet keine, und nur
dort stand eine Null. **Das ist Abzaehlen, kein Stoppen; auf dem
DE10-Nano kommt dieselbe Tabelle heraus.**

Der Docstring von `_karte_teile()` hat die Gefahr sogar benannt („der
Zwischenspeicher dort waere dauernd voll und wuerde sich laufend
leeren") und sie mit dem *Merken* der Scheiben fuer erledigt gehalten.
War sie nicht: auch gemerkte Scheiben sind vier Objekte.

Drei Aenderungen:

1. `zeilen_kopieren()` nimmt einen Versatz in die Quelle
   (`quell_off`). Die Scheiben sind damit **Zahlen**; die Vorlage
   belegt **einen** Platz, gleich wieviele Aussparungen es gibt.
2. Die Adresse steht als Zahl im Eintrag, ohne `ctypes.cast()`. Der
   Umweg war der teure Teil: **1,81 gegen 0,46 us** je neuem Zeiger.
3. `bytes` gehen direkt durch - `c_void_p` nimmt sie selbst an.
   Vorher `c_char_p()` plus `cast()` bei jedem Blit eines Covers:
   **1,00 gegen 0,04 us**.

Die Obergrenze steigt von 6 auf 16; geleert wird weiter **ganz** (nur
das gibt eine verworfene Vorlage wieder frei). Danach steht in jeder
Zeile der Tabelle oben eine Null.

### 3. „16 von 20" - gezaehlt statt gefragt

Unter der Zeile stand seit Build 303: *„nachzusehen waere, warum _kurz
nicht in jedem Schritt gilt (full_redraw_gen in _stand?)"* - eine
Vermutung mit Fragezeichen, fuenfzehn Builds lang. Auf dem
Entwicklungsrechner sind es zwanzig von zwanzig, entscheiden laesst es
sich also nur am Geraet.

Zwei Dinge koennen den Stand des Panels aendern, und sie verlangen
entgegengesetzte Abhilfen:

* `fb.full_redraw_gen` - dann war der Schritt ein **voller Aufbau**,
  und *das* ist der Haenger, nicht die Karte.
* die **Geometrie des Cover-Kastens** - `cover_box_size()` rechnet die
  Texthoehe zuerst und gibt dem Cover den Rest, in drei Stufen. Hat
  ein Spiel sieben Infozeilen und das naechste keine, wechselt die
  Stufe. Kein Fehler, sondern die Folge davon, dass die Spalte sich
  dem Text anpasst.

Abschnitt K zaehlt jetzt beides in denselben Schritten. Der Test stellt
den zweiten Fall her (jedes fuenfte Spiel bekommt einen niedrigeren
Kasten) und prueft, dass der Bericht ihn nennt: *6 von 10, Kasten 4 mal
gewechselt, Puffer 0 mal* - vier Wechsel, vier fehlende kurze Wege.

### 4. Der Bench hat drei Dinge falsch gemessen

**Die neuen Ansichten gar nicht.** Vier Schleifen in `fe/bench.py` und
eine in `fe/show.py` liefen fuer **beide** Seiten ueber `S.ANSICHTEN`.
Seit Build 316 hat die Hauptseite eine eigene Liste mit sechs - die
drei neuen kamen nie dran.

**Die Liste unter falschem Namen.** Build 318 haengte `"coverflow"` an
`S.ANSICHTEN`. Damit lief die Hauptseiten-Schleife ueber einen Wert,
den die Hauptseite nicht kennt; `ansicht_haupt_setzen()` macht daraus
stumm `"liste"`. Im naechsten Bericht haette **„Haupt coverflow"**
gestanden, mit den Zahlen der Liste. *Mein eigener Fehler aus Build
318, gefunden vor dem ersten Lauf am Geraet.*

**Einen vollen Aufbau im Mittelwert.** Die neue Verteilung zeigte beim
ersten Lauf in jeder Zeile der Spieleliste:

```
Vollbild-Flips: 1 von 30 Schritten
```

Das Warmlaufen endet bei Eintrag 29, der erste gemessene Schritt
springt auf Eintrag 0 - das Fenster scrollt, der leichte Pfad lehnt
ab. Einer von dreissig, in **jedem Bericht seit Build 219**: bei rund
130 ms fuer einen vollen Aufbau gut drei Millisekunden auf jeder Zeile
der Spieleliste, die kein Scrollschritt je gekostet hat. Abschnitt K
macht es seit Build 239 richtig (`schritt(0)` vorweg); hier fehlte die
Zeile.

Dagegen jetzt:

* `ansichten_der_seite(S, seite)` - **eine** Stelle, die alle fuenf
  Schleifen fragen.
* `ansicht_einstellen(fe, seite, ansicht)` - setzt und gibt zurueck,
  was das Frontend danach **wirklich** zeichnet. Stimmt es nicht
  (Roehre, unbekannter Wert), steht im Bericht „nicht zu haben" statt
  einer Zahl.
* Je Ansicht: Median, schnellster und langsamster Schritt,
  **Vollbild-Flips**, Ausreisser, neu gebaute Zeiger.

> **Warum die Verteilung.** Seine Meldung war nie „es ist im Schnitt
> langsam", sondern *„ab und zu ein paar haenger beim scrollen"* - und
> ein Haenger ist genau das, was ein Mittelwert wegrechnet. Zwanzig
> Schritte zu 42 ms und sechzehn zu 25 plus vier zu 110 ergeben
> dieselbe Zeile.

### 5. Vorbereitet wurde, wonach niemand fragt

Beim Nachsehen, wo die neuen Ansichten sonst noch fehlen:

* **Der Coverflow** fragt jedes Cover in **drei Groessen** an (Mitte,
  naher Nachbar, ferner Nachbar). `_art_panel_geometrie()` kannte die
  Ansicht nicht und gab ihr den Kasten der **Liste**. Vorbereitet
  wurden also Miniaturen in einer Groesse, nach der dort nie jemand
  fragt - woertlich die Falle aus Build 124.
* **Kachelwand, Dashboard, Karussell** kamen im Vorauslader der
  Hauptseite nicht vor: `for _a in ANSICHTEN` - die Liste der
  Spieleliste. Dazu baute `kategorie_logo_auftraege()` sich den Pfad
  selbst, immer aus `sysart/`: vorbereitet worden waere das
  **Abzeichen**, gezeichnet wird das **Foto**.
* **Die Leiste der Galerie auf der Hauptseite** steht seit Build 124
  in keiner Liste. Denselben Fehler hat Build 125 in der Spieleliste
  behoben - `tools/test_ansichten.py` hat ihn auf der Hauptseite sogar
  festgeschrieben („alle in EINER Kastengroesse").

Was ein kaltes Bild kostet, steht seit Build 74 gemessen in
`fe/art.py`: **11,2 ms lesen, 1,3 ms entpacken, bis 26 ms**. Im
Karussell bis zu dreimal je Schritt.

Jetzt:

* `_kat_logo_pfad()` - **eine** Regel fuer „Foto, sonst Abzeichen",
  gefragt vom Zeichenweg *und* vom Vorauslader.
* `_kat_logo_kaesten(ansicht)` - alle Kaesten einer Ansicht, aus
  denselben Geometrie-Funktionen wie der Zeichenweg.
* `_ansicht_geometrien("coverflow")` - die drei Groessen.
* Vorbereitet werden auf der Hauptseite die drei klassischen Ansichten
  **und die, in der man steht**. Nicht alle sechs: das Karussell
  allein sind drei Groessen je Kategorie.
* **„Miniaturen vorbereiten" nimmt den Coverflow nur mit, wenn er die
  Vorgabe ist.** Sieben Miniaturen je Cover laegen bei gut 21.000
  Covern an der Grenze von 150.000 Dateien - der Lauf wuerde am Ende
  verdraengen, was er am Anfang gerechnet hat.

### 6. Und ein Name, der achtmal umgerechnet wurde

`vergleichsname()` laeuft Zeichen fuer Zeichen in Python; auf dem
Geraet gemessen **0,45 ms je Aufruf** (1787 Aufrufe = 803 ms, steht
bei `_knapp_index`). Beim *Einlesen* ist das seit Build 141 faul - beim
*Nachschlagen* nicht: findet der exakte Name nichts, fragen Cover,
fremde Datenbank, Bildart, Metadaten, Beschreibung und Anleitung jede
fuer sich. `vergleichsname_gemerkt()` merkt es sich, nur auf der
Nachschlage-Seite (der Index-Aufbau sieht jeden Namen genau einmal).

**Ehrlich dazu:** das spart die *Wiederholungen* innerhalb eines
Schritts. Wer durch eine Liste laeuft, sieht in jedem Schritt einen
neuen Namen - der wird weiterhin einmal gerechnet. Und es greift nur,
wo der exakte Name nichts findet.

### Was gemessen ist und was nicht

Auf dem Entwicklungsrechner, Build 318 gegen 319, bester von sechs
Laeufen, Cover untergeschoben:

| Ansicht | 318 | 319 | |
|---|---|---|---|
| Liste Liste | 1309 us | 1230 us | -6 % |
| Liste Raster | 629 us | 550 us | -13 % |
| Liste Galerie | 868 us | 775 us | -11 % |
| Liste Coverflow | 1169 us | 1060 us | -9 % |
| Haupt Kachelwand | 528 us | 469 us | -11 % |
| Haupt Galerie | 987 us | 946 us | -4 % |
| uebrige vier | | | innerhalb der Streuung |

**Die Streuung von Lauf zu Lauf liegt dort bei rund zehn Prozent** -
diese Tabelle ist also ein Vorzeichen, keine Zahl fuers Geraet. Dort
ist ein Scrollschritt zu zwei Dritteln Python und nicht Speicher; der
Anteil der Zeiger duerfte groesser sein als hier, **gemessen ist das
nicht**. Belastbar sind die Zaehlungen: 7 bis 13 Zeiger je Schritt
gegen 0, bis zu acht Namensumrechnungen gegen eine, und im Coverflow
drei kalte Cover je Schritt gegen keines.

Der naechste Bench sagt es - und er hat jetzt die Zeilen dafuer.

### Neue Pruefungen

* **neu** `tools/test_zeigerspeicher.py` - der Zeigerspeicher (bytes
  direkt, Zahl als Adresse, Obergrenze), `quell_off` bitgenau gegen die
  geschnittene `memoryview` samt zu kurzer Quelle, die Karte mit
  Aussparung gegen einen Kopierer in reinem Python, **die Zusage** (in
  allen zehn Ansichten je Schritt 0 Zeiger neu, 0 mal geleert) mit
  **Gegenprobe** (bei zwei Plaetzen schlaegt der Zaehler an),
  `vergleichsname_gemerkt()`, und der Bench: jede Ansicht gemessen,
  keine unter falschem Namen, kein Vollbild im Fenster, die Roehre.
* **neu** `tools/test_vorwaermen_alle_ansichten.py` - fragt von der
  **anderen** Seite: zeichnet jede Ansicht mit dem Zeiger auf jedem
  Eintrag, schreibt mit, was der Bildspeicher gefragt wird, und haelt
  das gegen die Vorbereitungsliste - in beide Richtungen. Gegen den
  Stand von Build 318 gelaufen ist er **rot**: Galerie 28 fehlen,
  Kachelwand 28, Dashboard 28, Karussell 84.
* **neu** `tools/diag_zeiger.py` - die Tabelle aus Abschnitt 2.
* **geaendert** `tools/test_ansichten.py` und
  `tools/test_cover_prewarm.py` - fuenf Pruefungen haben die alte
  Zusage festgeschrieben („eine Groesse je Ansicht"); die Galerie hat
  zwei.
* **geaendert** `tools/test_kopierpfade.py`,
  `tools/test_prewarm_absturz.py`, `tools/test_vorbereiten_tempo.py` -
  alle drei hatten die Schleife aus „Miniaturen vorbereiten" **fuer
  sich nachgebaut** (`for a in ANSICHTEN: _ansicht_geometrien(a)`) und
  wurden rot, als der Coverflow seine drei Groessen bekam - obwohl der
  Menuepunkt sie gar nicht mitrechnet. Geprueft wurde die Abschrift,
  nicht der Menuepunkt. Die Schleife steht jetzt als
  `vorbereitungs_kaesten()` in `frontend.py`, und alle drei rufen
  **die**. Dieselbe Lehre wie bei `nav_schritte()` in Build 317, nur
  dreimal auf einmal: *ein Test, der den Quelltext nachbaut, prueft
  seine eigene Nachbildung.*
* **geaendert** `tools/test_hauptseite_stil.py` - die Regel „Foto,
  sonst Abzeichen" wird dort geprueft, wo sie jetzt wohnt
  (`_kat_logo_pfad()`).
* **geaendert** `tools/test_galerie_aussparung.py` - der Haken am
  Kopierer reicht neue Parameter durch.

## Nachtrag Build 320 - der Sensor, der mitgelesen wurde, und das Cover, auf das jeder Schritt gewartet hat

> *„hier der bench , ausserdem moechte ich das die joypad eingabe
> sofort erkannt und angenommen wird ab und an gibt es immer noch
> haenger beim scrollen egal in welche richtung das muss besser laufen
> ! was mich auch noch ein wenig stoert ist das scrollen in der listen
> ansicht mit eingeschalteten cover wechsel das das nicht schneller
> laeuft !! dann noch einmal auf optimierungen oder fehler scannen !!"*

Drei Meldungen und ein Bench (Build 319, 13.11., 31.650 Spiele,
1920x1080). Jede der drei hat in diesem Bench eine Zeile, die sie
erklaert - und zwei davon standen dort schon laenger.

### 1. Die Pad-Eingabe: ein Geraet mit 5150 Meldungen je Sekunde

Abschnitt L.1b listet zwei offene Geraete: `event3` mit 320 Meldungen
je Sekunde, `event4` mit **5150**. `scan_devices()` hat bisher jedes
Geraet aus `/proc/bus/input/devices` geoeffnet, das nicht MiSTers
virtuelles war. Jede Meldung wird in `read_action()` gelesen, entpackt
und uebersetzt - auf dem Faden, der auch zeichnet, in jedem Schritt
und im Leerlauf.

5150 je Sekunde passt auf den Bewegungssensor eines Pads (200
Messungen je Sekunde, je Messung ein Buendel aus sechs Achsen,
Zeitstempel und Abschluss). `hid-nintendo`, `hid-playstation` und
`hid-sony` legen ihn als **eigenes** Geraet neben dem Pad an.
**Das ist ein Schluss aus der Rate, keine Beobachtung** - der Name des
Geraets stand im Bericht nicht.

Jetzt (`fe/input.py::geraet_grund_zum_ueberspringen()`): ein Geraet
wird nicht geoeffnet, wenn

* das Kernel-Merkmal `INPUT_PROP_ACCELEROMETER` gesetzt ist, **oder**
* es keine einzige Taste hat (keine Zeile `B: KEY=`), **oder**
* sein Name ein Sensor-Wort als ganzes Wort traegt (IMU, Motion
  Sensors, Accelerometer, Gyro).

Drei Merkmale, jedes fuer sich: aeltere Treiber setzen das PROP-Bit
nicht, und ein Treiber, der dem Sensor versehentlich eine Taste
mitgibt, haette sonst alles umgangen. **Eine Tastatur bleibt immer** -
sie wird vor jedem Ausschluss geprueft. Was uebersprungen wurde, steht
einmal je Geraet im Log (`Geraet uebersprungen: ...`) und in
Abschnitt L des Bench, **mit Namen** - damit aus dem Schluss beim
naechsten Lauf eine Beobachtung wird.

### 2. Die Haenger: der Schreibfaden hat nie pausiert

Abschnitt L.4: *„69 Auftraege, 0 Pausen ... nachzusehen waere
_navigation_aktiv()"*. Nachgesehen. `_navigation_aktiv()` liest
`ART._defer_uncached`, und das setzt `_sync_cover_defer()` - gerufen am
Anfang der beiden **vollen** Seitenaufbauten und im Leerlauf. Die zwei
**leichten** Zeichenwege (`_draw_navigate_cats_impl`,
`_draw_navigate_items_impl`) haben es nie gerufen. Das sind genau die
Wege, die beim Scrollen laufen. Der Wert blieb also auf dem Stand des
letzten Leerlaufs (False), und der Schreibfaden hat waehrend des
Scrollens weiter Miniaturen gepackt und geschrieben.

Beide rufen es jetzt. Dieselbe Sorte Fehler wie der, den der Docstring
von `_sync_cover_defer()` selbst beschreibt („wurde an GENAU EINER
Stelle gesetzt") - nur zwei Wege weiter.

### 3. Die Listenansicht mit „Cover beim Scrollen"

```
Spieleliste liste   je Schritt Karte   159,28 ms
Spieleliste liste   je Schritt warm     72,42 ms
L.3  Boden Liste liste                 227 ms
```

87 ms Unterschied: das Cover (733x909, 2,7 MB roh) wurde in jedem
Schritt im Zeichenweg von der Karte gelesen. In `_get_scaled_impl()`
stand dazu: *„Ein Treffer hier ist ein reiner kleiner Lesevorgang -
schnell genug, um auch waehrend aktivem Scrollen sofort zurueckgegeben
zu werden"*. Fuer die Kacheln des Rasters stimmt das (0,17 MB). Fuer
dieses Bild nicht.

**Jetzt, in zwei Teilen:**

* `fe/art.py`: wird navigiert **und** ist der Kasten mindestens 1 MB
  gross **und** liegt eine echte Miniatur auf der Karte **und** hat
  der Aufrufer `auslagern_ok` gesetzt, gibt es `None` - wie bei einem
  noch nicht gerechneten Cover. Die Marke „das Original passt" (acht
  Byte) ist ausgenommen: sie zu ueberspringen waere das Aufblitzen aus
  Build 92.
* `frontend.py::_vorauslesen()`: der Nachlade-Faden (`fe/nachladen.py`,
  seit Build 125) holt die Cover der naechsten Eintraege in
  Scrollrichtung. Lesen und Auspacken geben die GIL frei - das laeuft
  auf dem zweiten Kern. Was er fertig hat, wird **vor** dem Zeichnen
  eingetragen (`_lader_einsammeln()`).

**Der Vorgriff - und ein Rechenfehler im ersten Anlauf.** Angemeldet
wird am *Ende* des Zeichnens von Eintrag i, und i+1 wird gleich danach
gezeichnet. Fuer i+1 bleibt dem Faden keine Zeit, fuer i+ab bleiben
(ab - 1) Schrittabstaende. Der erste Anlauf rechnete
`Ladezeit / Abstand + 1` und stellte den Eintrag unter dem Zeiger an
den Anfang der Liste. Der neue Test durch den ganzen Weg
(`tools/test_bench_cover_halten.py`, echter Faden, echte Dateien) hat
gezeigt, was dabei herauskommt:

```
jetzt, so schnell es geht       ohne Cover 22 von 23
```

Der Faden las immer genau das Bild, das eben schon leer gezeichnet
worden war. Jetzt: `ab = 1 + aufgerundet(Bedarf / Abstand)`, Bedarf ist
die gemessene Ladezeit (anderthalbfach, wenn der Faden gerade liest),
die Ziele stehen vorn, die naeheren Eintraege dahinter, der unter dem
Zeiger zuletzt; was der Faden gerade liest, wird nicht noch einmal
angemeldet. Derselbe Test danach:

```
wie bisher               66 ms/Schritt   ohne Cover  0 von 23
jetzt                    33 ms/Schritt   ohne Cover  8 von 23
jetzt, im alten Tempo    66 ms/Schritt   ohne Cover  2 von 23
```

**Das sind Zahlen vom Entwicklungsrechner mit nachgestelltem Geraet**
(30 ms Aufschlag je Lesen und je Spalte) - sie zeigen, dass der Weg
traegt, nicht, was auf dem DE10-Nano herauskommt. Dafuer gibt es
Abschnitt O im Bench: derselbe Code, auf dem Geraet.

**Die ehrliche Grenze:** der zweite Kern holt rund zehn Cover je
Sekunde, gescrollt wird mit bis zu zwanzig Schritten. Bei voll
gehaltener Taste bleibt die Spalte fuer einen Teil der Eintraege leer.

Und `_vorauslesen()` wird aus **beiden** Zeichenwegen gerufen: beim
Halten in einer langen Liste wandert das Fenster mit, und dann ist
jeder Schritt ein voller Aufbau (`_draw_page_items_impl`), nicht der
leichte Pfad. Der erste Anlauf hatte nur den leichten angeschlossen;
gefunden hat es der Test, der prueft, ob der volle Aufbau ihn ruft.

### 4. Die Kachelwand: achtzehn Karten, vier Plaetze

```
Hauptseite kachelwand   voller Aufbau 243,56 ms
Haupt kachelwand        karten 13,07 ms, 1,2 Zeiger neu je Schritt
```

Jede Kachel ist eine Karte mit Schatten aus einer Vorlage (Build 299).
Der Vorlagenspeicher hatte vier Plaetze und die Position im Schluessel.
Abschnitt J schrieb dazu „der Zeigerspeicher haelt seine Eintraege
nicht" - das war die falsche Adresse: der Zeigerspeicher hielt, die
**Vorlagen** nicht, und jede neu gebaute Vorlage ist ein neuer Zeiger.

* 48 Vorlagen / 24 MB statt 4 / 12 MB.
* **Ohne eigenes Hintergrundbild haengt die Vorlage nicht mehr an x.**
  `clear()` baut den Hintergrund dann aus `_vignette_row_variants()`:
  jede Bildzeile ist in sich einfarbig. Zwei Karten in derselben Reihe
  liegen auf demselben Untergrund. Die Kachelwand braucht drei
  Vorlagen statt achtzehn. Mit Hintergrundbild bleibt x im Schluessel.
* Werden die Vorlagen geleert, gehen die gemerkten Zeiger auf sie mit
  (`zeiger_leerer`), sonst hielte der Zeigerspeicher sie am Leben.

Die Voraussetzung („je Zeile einfarbig") prueft der Test **am Puffer**,
nicht am Quelltext, und die Gegenprobe zeigt, dass Teilen mit
Hintergrundbild ein falsches Bild gaebe.

### 5. Das Dashboard: 3,43 MB geholt, um ein Rechteck zu notieren

```
Haupt dashboard   43,55 ms   restore 12,49   karten 12,52   flip 7,30
```

Im schnellen Weg wurden beide Felder der Tafel erst per
`_restore_row_bg()` mit Hintergrund gefuellt und dann mit der
Kartenfarbe uebermalt. Der Kommentar dort sagte es offen: *„das
schreibt das Rechteck fuer den Flip mit"*. Das Rechteck wird jetzt von
Hand eingetragen. Und vom Bildfeld (1079x517) wird nur weggeraeumt,
was der vorige Schritt bemalt hat (`_dash_bild_alt`) - das Foto ist
hoechstens 420x320.

### 6. Die Speicherbereinigung - eingefroren, und NICHT als Ursache belegt

Abschnitt J zeigt Ausreisser **ohne** Vollbild („Dann liegt es nicht am
Zeichenweg, sondern an etwas daneben"). Pythons Speicherbereinigung
laeuft auf dem Zeichenfaden und war bisher weder angefasst noch
gemessen. Nach jedem Aufbau des Spielebaums friert der naechste
Leerlauf den Bestand ein (`gc.freeze()`); eine volle Sammlung geht
danach nur noch ab, was seither dazugekommen ist.

**Dass die Haenger daher kommen, ist nicht gemessen.** Auf dem
Entwicklungsrechner kostet eine volle Sammlung 3,3 ms bei rund 20.000
Objekten (der Spielebaum selbst besteht groesstenteils aus Tupeln von
Zeichenketten, die die Bereinigung gar nicht verwaltet). Was das auf
dem Geraet ist und wie oft es beim Scrollen vorkommt, misst Abschnitt
N - mit einem Haken an `gc.callbacks`, der jede einzelne Sammlung
stoppt. Dazu nennt die RUCKLER-Zeile im Log, wie viele Sammlungen in
die Runde gefallen sind.

### 7. Der Bench (Fassung 21)

* **L** nennt jedes offene Geraet beim Namen und listet die
  uebersprungenen.
* **N** Speicherbereinigung: Stand, volle Sammlung ohne und mit
  Einfrieren, 120 Scrollschritte ohne und mit - jede Sammlung einzeln.
* **O** Listenansicht mit Cover, Taste gehalten: drei Laeufe (wie
  bisher / jetzt / jetzt im alten Tempo), je Lauf ms je Schritt und
  „ohne Cover x von y". Noetig, weil B, J und K im Stillstand messen
  und nach Build 320 dieselben Zahlen zeigen wie vorher.

### 8. Kleineres

* `_thumb_cache_get()`: die Nutzlast einer ART1-Miniatur ist ein
  `memoryview` statt einer Kopie der ganzen Datei.
* Zwei Docstrings in `fe/art.py` enthielten `\d` ohne rohe
  Zeichenkette - unter Python 3.12+ eine Warnung beim Laden.
* Der Zeigerspeicher fasst 64 statt 16.
* **JPEG-Auspacken: zwei Gaenge ueber das Bild statt vier**
  (`fe/bildlib.py::decode_jpeg()`). Dort stand
  `create_string_buffer(b"\xff" * n)` und am Ende `puffer.raw[:n]` -
  das Auspacken nicht mitgezaehlt viermal das ganze Bild, beim Cover
  der Listenansicht viermal 2,7 MB, mit gehaltener GIL (also auch dann
  auf Kosten des Zeichnens, wenn der Nachlade-Faden liest). Jetzt:
  genau n Byte anlegen, einmal mit 0xFF fuellen, einmal herausholen.
  Zuerst zurueckgestellt, weil es auf dem Entwicklungsrechner kein
  `libturbojpeg` gab und die Aenderung ungeprueft aufs Geraet gegangen
  waere; dann die Bibliothek nachinstalliert (dieselbe Fassung
  0.2.0 wie auf dem MiSTer) und geprueft: **Byte fuer Byte dasselbe
  Ergebnis** wie die alte Fassung, in drei Groessen. Gemessen auf dem
  Entwicklungsrechner 6,40 -> 6,00 ms fuer 733x909 - ein kleiner
  Posten, kein Durchbruch; was es auf dem Geraet ist, steht in
  Abschnitt O mit drin.
* Die x-unabhaengige Vorlage (Punkt 4) gilt nur fuer Karten, die
  **ganz im Bild** liegen. Rechts vom Bild kann der Puffer Fuellbytes
  haben; eine Karte, die dort hineinragt, behaelt x im Schluessel.

### Nicht gemacht

* **EVIOCSMASK**, um Achsenrauschen im Kernel zu filtern: erst, wenn
  der naechste Bench zeigt, dass das verbleibende Geraet noch zu viel
  schickt.
* **Karussell**: der restore unter der mittleren Karte (13,38 ms) -
  eigener Build.

### Pruefungen

* **neu** `tools/test_eingabegeraete.py` - die Regel an echten
  Abschnitten aus `/proc/bus/input/devices`, die Tastatur bleibt
  immer, `scan_devices()` und der `InputManager`, Gegenprobe.
* **neu** `tools/test_vorauslesen.py` - leichte Wege frischen den
  Schutz auf, die Regel fuer grosse Miniaturen mit jeder Bedingung
  einzeln zurueckgenommen, die Marke, der Vorausleser (Richtung,
  Vorgriff, Raender, Merker, laufender Auftrag), und **von der anderen
  Seite**: was der Zeichenweg fuer den naechsten Eintrag anfragt, muss
  das sein, was vorher als Erstes angemeldet wurde.
* **neu** `tools/test_bench_cover_halten.py` - durch den ganzen Weg,
  mit echtem Faden und echten Dateien; Gegenprobe mit einem Faden, der
  nichts liefert (23 von 23 ohne Cover).
* **neu** `tools/test_kartenvorlage_reihe.py` - Hintergrund je Zeile
  einfarbig (am Puffer), eine Vorlage je Reihe bitgleich, mit
  Hintergrundbild nicht geteilt (Gegenprobe), Grenzen, Kachelwand
  baut im Schritt nichts neu (Gegenprobe), Dashboard holt keinen
  Hintergrund mehr.
* **neu** `tools/test_gc_messung.py` - Einfrieren an Objekten gezaehlt,
  `gc_lauf()`, Abschnitt N raeumt auf.
* **geaendert** `tools/test_bench_tastendruck.py` - die Bench-Nummer.
* **geaendert** `tools/test_bildlib.py` - Test 14: das JPEG-Auspacken
  gegen die alte Fassung, Byte fuer Byte, samt Gegenprobe (ein
  einziges falsches Deckkraft-Byte faellt auf).

## Nachtrag Build 321 - die Schlange im Kernel, die keiner geleert hat

**Stand:** 14.11.2026, `Dragend_Build_321.zip` (build_id
`2026-11-14-321`). Bench-Fassung 22. C-Bibliothek unveraendert
(Fassung 8).

> *„was mich auch noch stoert, wenn ich denn mister anmache und das
> frontend startet hab ich das gefuehl als wenn die ersten 10 sekunden
> das joypad manchmal wie eingefroren ist ! und eingaben uebersprungen
> oder nicht wahrgenommen werden! danach wirds dann besser"*

Dazu kam sein Bench 21 (Build 320).

### Was Bench 21 ueber Build 320 sagt

* **Der Bewegungssensor ist bestaetigt, jetzt beim Namen:** Abschnitt L
  listet `event4  Bewegungssensor  Nintendo Co., Ltd. Pro Controller
  (IMU`. Der Schluss aus der Rate in Build 320 war richtig.
* **Kachelwand:** voller Aufbau 243,56 -> 113,48 ms, je Schritt 29,26 ->
  21,79 ms, karten 13,07 -> 5,90 ms, Zeiger neu 1,2 -> 0,0.
* **Dashboard:** 43,55 -> 34,01 ms je Schritt, restore 12,49 -> 2,46 ms.
* **Liste liste:** 111,98 -> 97,34 ms je Schritt, panel 65,48 -> 25,74 ms.
* **Abschnitt O** (Taste gehalten, Cover an): wie bisher 65,84 ms /
  Schritt, jetzt 45,49 ms (22 statt 15 Schritte je Sekunde), dabei
  7 von 23 Schritten ohne Cover; im alten Tempo 1 von 23 - so wie
  angekuendigt.
* **Abschnitt N:** eine volle Speicherbereinigung kostet auf dem Geraet
  **100 bis 120 ms** (eingefroren 0,01 ms) - aber in 120 Scrollschritten
  lief keine einzige. Das Einfrieren ist also eine Absicherung, nicht
  die Erklaerung fuer die Haenger beim Scrollen.
* **Abschnitt L.4: wieder „0 Pausen".** Diesmal ein Messfehler, siehe
  unten.

### Die Ursache der Meldung - was belegt ist und was geschlossen

**Belegt aus dem Code:**

1. Jedes geoeffnete Eingabegeraet hat im Kernel eine Warteschlange
   fester Groesse. Laeuft sie ueber, wirft der Kernel ALLES Ungelesene
   weg und legt ein `SYN_DROPPED` hinein. `fe/input.py` hat das nicht
   gekannt - es wurde wie ein gewoehnliches `EV_SYN` uebergangen.
   Folgen: ein Druck ist weg („uebersprungen"); ist nur das LOSLASSEN
   einer Richtung weg, steht `axis_state` weiter auf dieser Richtung,
   und derselbe Druck danach ergibt KEINE Aktion, bis man einmal
   loslaesst („eingefroren").
2. Das Pad schickt auch in Ruhe einen stetigen Strom (Bench L.1b).
3. In den ersten Sekunden baut das Frontend die Namensverzeichnisse der
   Cover - im Leerlauf (`index_warmlaufen`) und im Faden
   `_prewarm_art_dirs`. Der Docstring von `index_warmlaufen()` nannte
   die Grenze selbst: *„ein BEGONNENER Tick laeuft durch"*, drei
   Verzeichnisse zu rund 167 ms. In der Zeit liest niemand das Pad.
4. Waehrend des Starts (1,75 s laut Bench A) sind die Geraete nach
   93 ms offen, gelesen wird erst danach.
5. `eingabe_zeit` wurde beim LESEN genommen, mit der Begruendung *„wir
   haengen in select() und sind sofort dran"*. Die Zeit, die ein Druck
   im Kernel lag, war deshalb in keiner Messung - weder in LATENZ noch
   in RUCKLER (die rechnet die Zeit in `next_action()` ausdruecklich
   heraus).

**Geschlossen, nicht gemessen:** dass genau diese Kette die „ersten 10
Sekunden" sind. Es ist die eine Erklaerung, die zu *„ersten Sekunden"*,
*„uebersprungen"* und *„eingefroren"* gleichzeitig passt. Ob der Kernel
bei ihm wirklich verworfen hat, sagt ab diesem Build das Log
(`SYN_DROPPED`) und der Bench (Abschnitt L).

### Was Build 321 aendert

**`fe/input.py`**

* `SYN_DROPPED` nach dem Protokoll des Kernels: alles bis zum naechsten
  `SYN_REPORT` verwerfen, dann den wirklichen Zustand abfragen
  (`EVIOCGKEY`, `EVIOCGABS`) und `held`, `axis_state` und die
  Select-Taste danach richten. Es wird keine Aktion erfunden. Jedes
  `SYN_DROPPED` steht im Log, mit Sekunden seit dem Start; gezaehlt je
  Geraet (`syn_dropped`).
* `EVIOCSCLOCKID` auf `CLOCK_MONOTONIC`: der Zeitstempel eines
  Ereignisses liegt jetzt auf der Uhr von `time.monotonic()`.
  `eingabe_zeit` ist der Zeitpunkt des DRUCKS, `eingabe_wartezeit` die
  Zeit ungelesen beim Kernel. Unplausible Zeitstempel und Geraete ohne
  monotone Uhr fallen auf „jetzt" zurueck.
* `abholen()`: alles Verfuegbare in den eigenen Puffer, ohne
  auszuwerten (nur vom Hauptfaden). `eingabe_anstehend()`: steht eine
  Eingabe an, die eine Aktion ergeben kann? Rauschen eines Sticks zaehlt
  nicht, Tasten, Richtungsaenderungen, `SYN_DROPPED` und eine vorgelegte
  Aktion schon.
* `_richtung_aus_wert()`: die Achsen-Schwellen standen dreimal im Modul
  (zweimal in `_translate`, einmal in `read_raw_key`), jetzt einmal.

**`fe/art.py`**

* `_art_index`, `_docs_index`, `_index_ergaenzen` und
  `index_warmlaufen` halten alle `INDEX_HAPPEN` = 128 Namen inne
  (`zwischendurch`). Wirft das `IndexUnterbrochen`, wird das halbe
  Verzeichnis NICHT gespeichert und der Tick endet sofort, ohne
  „gebaut" zu zaehlen. Die Warmlauf-Zeilen im Log tragen jetzt die
  Dauer.
* `INDEX_ABHOLER`: ein Verzeichnis, das der Zeichenweg SOFORT braucht,
  holt zwischendurch das Pad ab (nur auf dem Hauptfaden).
* `vergleichsname()` ohne Schleife in Python. Die alte Fassung bleibt
  als `vergleichsname_zeichenweise()` stehen, als Massstab fuer Test und
  Bench. Im Container 1,9 -> 1,2 us je Aufruf - ein kleiner Posten;
  was es auf dem Geraet ist, misst Abschnitt P.
* Der Schreib-Arbeiter zaehlt eine Pause ab ihrem BEGINN;
  `schreib_pause_laeuft()` sagt, ob gerade pausiert wird.

**`frontend.py`**

* `_warmlauf_tick` uebergibt `_leerlauf_zwischendurch` (abholen, bei
  Eingabe abbrechen).
* Der Faden `_prewarm_art_dirs` haelt auch MITTENDRIN an
  (`_faden_innehalten`), solange bedient wird - hoechstens
  `PREWARM_MAX_WARTEN` je Happen. Er fasst dabei die Eingabe nicht an.
* Jede Startmarke (`_startmarke`) holt das Pad ab.
* Neue Logzeile `EINGABE-STAU: <aktion> lag N ms ungelesen beim Kernel
  (x s nach dem Start; laengste Leerlauf-Arbeit davor: ...)` ab 150 ms.
  Dafuer bucht der Leerlauf Warmlauf, Nachzeichnen und Vorauslader.

**`fe/bench.py` (Fassung 22)**

* **L.1b zaehlte falsch:** `_EV = 24` ist die Groesse eines Ereignisses
  auf einem 64-Bit-Rechner; auf dem DE10-Nano sind es 16 Byte. Gezaehlt
  wurde ein Drittel zu wenig. Jetzt `EVENT_SIZE`, eine Sekunde statt
  0,3, und aufgeteilt nach Art und Code.
* **L.4 zaehlte falsch:** eine Pause wurde erst an ihrem Ende gezaehlt,
  abgelesen wurde mitten in der Pause (40 Schritte zu 38 ms = 1,5 s,
  die Pause endet erst nach dem Loslassen oder nach 3 s). Jetzt zaehlt
  der Beginn, und „Arbeiter pausiert gerade" steht in einer eigenen
  Zeile, dazu die Schlange nach dem Halten.
* L nennt „Zeitstempel auf monotoner Uhr" und „Vom Kernel verworfen
  (SYN_DROPPED)".
* **Neu: Abschnitt P** - vergleichsname alt gegen neu (mit Pruefung auf
  gleiches Ergebnis), jedes System kalt neu gebaut, je System die Zeit
  und der laengste Happen, dazu die Summe der Vorarbeit.

### Worauf beim naechsten Bench und Log zu achten ist

* **Log nach einem Kaltstart** (direkt nach dem Einschalten ein paar
  Sekunden bedienen, dann):
  `grep -E "SYN_DROPPED|EINGABE-STAU|Warmlauf|START " /tmp/frontend.log`
  Steht dort `SYN_DROPPED`, war der Ueberlauf die Ursache, und Build 321
  faengt ihn jetzt ab. Stehen nur `EINGABE-STAU`-Zeilen, sagt die
  Spalte „laengste Leerlauf-Arbeit davor", wer die Zeit hatte.
* **Abschnitt P:** „teuerstes System am Stueck" ist die alte
  Wartezeit, „laengster Happen" die neue.
* **Abschnitt L.1b:** welche Achse rauscht. Kommt der Strom von einer
  Achse, die das Frontend nicht braucht (RX/RY), koennte man ihn im
  Kernel abbestellen (`EVIOCSMASK`) - das waere ein eigener Build.
* **Abschnitt L.4:** „Pausen NACH 40 gehaltenen Schritten" muss jetzt
  groesser als „VOR" sein, sofern Auftraege anlagen.

### Nicht gemacht

* **Ein eigener Lesefaden fuer das Pad.** Er wuerde den Ueberlauf in
  jeder Lage verhindern, aber `read_action()` haengt an rund zehn Builds
  Feinarbeit (276, 277, 280, 306, 307), und Abschnitt M prueft sie ueber
  eine Roehre. Erst, wenn das Log trotz Build 321 `SYN_DROPPED` zeigt.
* **EVIOCSMASK** - erst mit der Aufteilung aus L.1b.
* **Die Galerie/Coverflow-Aussparung bei gehaltener Taste** (K: „mit
  Aussparung 0 von 20") - naechster Hebel fuer das Scrollen, eigener
  Build.

### Pruefungen

* **neu** `tools/test_eingabe_ueberlauf.py` - ueber echte Pipes:
  verlorenes Loslassen (Gegenprobe ohne Abgleich: der zweite Druck
  ergibt nichts), Verwerfen bis SYN_REPORT, gehaltene Taste, Select,
  Zaehlen/Melden, `abholen()`, `eingabe_anstehend()` (Rauschen zaehlt
  nicht), Wartezeit aus dem Zeitstempel, ioctl-Nummern aus der Formel
  des Kernels, Schwellen an einer Stelle.
* **neu** `tools/test_vergleichsname.py` - echte Schreibweisen,
  verschachtelte und offene Klammern, 400.000 Zufallsnamen, Gegenprobe
  mit einer falschen Fassung.
* **neu** `tools/test_warmlauf_unterbrechbar.py` - Happen,
  kein halbes Verzeichnis, Warmlauf bricht ab und baut danach, die
  Hauptschleife reicht durch (mit Gegenprobe), Abholen nur im
  Hauptfaden, Startmarken, Faden haelt an, Pause ab Beginn gezaehlt
  (echter Arbeitsfaden), EINGABE-STAU.
* **geaendert** `tools/test_bench_tastendruck.py` - Bench-Nummer
  „mindestens 22" statt „genau 21".
* **geaendert** `tools/test_vorladen_richtung.py` - prueft den Aufruf
  `_art_index(ART_BASE, _syskey` ohne das neue dritte Argument
  festzuschreiben (die Zusage „im Faden" ist dieselbe).

## Nachtrag Build 322 - der Waechter fuer das Pad

**Stand:** 14.11.2026, `Dragend_Build_322.zip` (build_id
`2026-11-14-322`). Bench-Fassung 23. C-Bibliothek unveraendert
(Fassung 8).

Er hat Bench 22 und das Log nach einem Kaltstart geschickt, dazu die
Frage: *„kann es sein das bei denn miniaturen die neuen hdmi ansichten
nicht mit vorbereitet werden?"*

### Was das Log zeigt - der Schluss aus Build 321 ist bestaetigt

```
EINGABE: der Kernel hat ungelesene Ereignisse von /dev/input/event3
'Nintendo Co., Ltd. Pro Controller' verworfen (SYN_DROPPED, 1. Mal,
8.9 s nach dem Start)
```

Sechsmal in 67 Sekunden (8,9 / 19,5 / 33,1 / 35,4 / 51,8 / 66,8 s).
Daneben:

```
EINGABE-STAU: down lag  742 ms ... laengste Leerlauf-Arbeit davor: Warmlauf 55 ms
EINGABE-STAU: down lag  488 ms ... Vorauslader 462 ms
EINGABE-STAU: back lag  591 ms ... Vorauslader 226 ms
EINGABE-STAU: down lag 1408 ms ... Warmlauf 303 ms
```

Zwei Befunde: der Ueberlauf ist echt, und die laengste Leerlauf-Arbeit
erklaert die Wartezeit nur zum Teil. Die Hauptschleife ist an mehreren
Stellen laenger als eine halbe Sekunde ohne Blick auf das Pad.

### Was Bench 22 zeigt

* **L.4:** „Pausen NACH 40 gehaltenen Schritten 1", „Arbeiter pausiert
  gerade: ja, seit 1904 ms". Die Pause aus Build 301 greift; die „0" in
  Bericht 21 war der Messfehler, den Build 321 behoben hat.
* **L.1b, jetzt richtig gezaehlt:** event3 = 162 Ereignisse je Sekunde
  in Ruhe - SYN 33, ABS X 32, ABS Y 32, ABS RX 32, ABS RY 32. RX/RY ist
  der rechte Stick.
* **P:** Vorarbeit nach dem Start zusammen 7,8 s (ARCADE allein 2,2 s,
  PSX 1,3 s); vergleichsname neu 0,043 statt 0,098 ms je Aufruf (Faktor
  2,3), gleiches Ergebnis bei allen 2000 Namen. **Laengster Happen
  452 ms** (Genesis) - das ist kein Python, sondern ein `os.listdir()`
  auf einem kalten Ordner der fremden Datenbank: ein einzelner Aufruf,
  der sich nicht zerteilen laesst.
* **O:** 51 statt 78 ms je Schritt, 3 von 23 ohne Cover, im alten Tempo
  1 von 23.

### Was Build 322 aendert

1. **Der Eingabe-Waechter** (`fe/input.py`: `wache_starten`,
   `_wache_schleife`). Ein Faden, der alle 0,1 s nachsieht, ob die
   Hauptschleife das Pad seit 0,1 s nicht gelesen hat, und es dann mit
   `abholen()` in den Puffer holt. Er wertet nichts aus.
   Alle Lesewege (`read_action`, `abholen`, `eingabe_anstehend`,
   `rescan`, `read_raw_key`, `wait_game_exit`, `flush`) laufen unter
   einer gemeinsamen Sperre (`_mit_lesesperre`, RLock); der Waechter
   nimmt sie nur ohne Warten. Damit liest immer genau einer, und die
   Reihenfolge im Puffer ist die Lesereihenfolge. `wait_game_exit()`
   haelt die Sperre waehrend des ganzen Spiels - dann ruht der Waechter,
   und die Exit-Kombination bekommt jedes Ereignis.
   Gestartet in `run()` vor der Schleife, gestoppt als Erstes im
   `finally`. Der Bench startet ihn nicht (er ruft `run()` nicht auf).
   **Warum kein Signal (SIGALRM):** das waere ohne Sperre gegangen, aber
   jeder blockierende Aufruf des Prozesses haette EINTR bekommen koennen
   - und `wait_vsync()` in `fe/framebuffer.py` schaltet bei einem
   einzigen `OSError` das Warten auf den Bildwechsel fuer immer ab.
2. **EVIOCSMASK.** Jedes Geraet mit Achsen bestellt beim Kernel nur die
   Achsen aus `Device.axis` (X, Y, HAT0X, HAT0Y, Z, RZ). Beim Pro
   Controller fallen RX/RY weg - rund 40 % weniger Ereignisse. Gilt nur
   fuer unseren Dateigriff; ein Kernel ohne den Aufruf aendert nichts.
3. **Der Vorauslader auf dem Hauptfaden** (`_prewarm_anstossen`): ein
   Durchgang je Kasten statt zwei (`auftraege_und_nachladen` in
   `fe/prewarm.py`, dasselbe Ergebnis wie zwei Aufrufe von
   `auftraege_bauen`), und alle acht Eintraege wird nachgesehen, ob eine
   Eingabe ansteht.
4. **EINGABE-STAU nennt jetzt auch die vorige Aktion** und wie lange sie
   gebraucht hat - die Luecke aus „742 ms gewartet, Warmlauf 55 ms".
5. **„Miniaturen vorbereiten" und der Coverflow** - seine Frage war
   berechtigt: bisher nur, wenn er die Vorgabe war. Jetzt auch, wenn er
   seit dem Start in einer Kategorie benutzt wurde
   (`vorbereitungs_kaesten`). Wer ihn nie benutzt, zahlt weiter keinen
   Platz im Zwischenspeicher. Die neuen Hauptseiten (Kachelwand,
   Dashboard, Karussell) brauchen keine Spiele-Cover, nur die
   Kategorie-Abzeichen - die bereitet der Vorauslader fuer die Ansicht
   vor, die gerade eingestellt ist.

### Ehrlich dazu

* Der Waechter verhindert, dass Eingaben **verloren** gehen. Dass ein
  Druck **wartet**, solange die Hauptschleife zeichnet, verhindert er
  nicht - ausgewertet wird weiter nur dort. Wie lange das ist, sagt die
  EINGABE-STAU-Zeile jetzt mit beiden Haelften.
* `os.listdir()` auf kalten Ordnern (P: bis 452 ms) bleibt ein Stueck am
  Stueck, wenn es auf dem Hauptfaden passiert. Mit dem Waechter geht
  dabei nichts mehr verloren.

### Worauf beim naechsten Log und Bench zu achten ist

* `grep -E "SYN_DROPPED|EINGABE-STAU|Waechter|RUCKLER" /tmp/frontend.log`
  nach einem Kaltstart: **SYN_DROPPED darf nicht mehr vorkommen.**
  „Eingabe-Waechter gestartet" muss einmal dastehen.
* Bench L: „Nur genutzte Achsen bestellt (Maske) 1 von 1" (ggf. mehr),
  L.1b ohne ABS RX/RY.

### Pruefungen

* **neu** `tools/test_eingabe_waechter.py` - echter Faden, echte Pipes:
  er holt ab, wenn die Hauptschleife anhaelt (Gegenprobe ohne
  Waechter), wertet nichts aus, die Reihenfolge stimmt auch gemischt,
  er liest nicht, solange jemand die Sperre haelt, nicht, wenn die
  Hauptschleife regelmaessig liest; alle sieben Lesewege unter der
  Sperre; Start/Stopp nur aus `run()`; EVIOCSMASK (Nummer aus der
  Formel, Bitmaske genau X/Y/Z/RZ/HAT0X/HAT0Y, Fallback ohne Kernel).
* **neu** `tools/test_vorauslader_einmal.py` - 400 Zufallslisten gegen
  zwei Aufrufe von `auftraege_bauen`, je Eintrag einmal statt zweimal,
  Abbruch liefert den Anfang, `_prewarm_anstossen` von der anderen
  Seite (Liste und Coverflow), Coverflow in `vorbereitungs_kaesten`
  nur wenn benutzt (Gegenprobe).
* **geaendert** `tools/test_ansichten.py` - prueft die Gegenliste fuer
  den Lader ohne das alte `schon_da=True` im Frontend festzuschreiben.

## Nachtrag Build 323 - die Vorarbeit auf einem eigenen Faden

**Stand:** 14.11.2026, `Dragend_Build_323.zip` (build_id
`2026-11-14-323`). Bench-Fassung 24. C-Bibliothek unveraendert
(Fassung 8).

Er hat nach Build 322 das Log eines Kaltstarts geschickt
(`grep -E "SYN_DROPPED|EINGABE-STAU|Waechter|RUCKLER"`).

### Was das Log sagt

* **Kein einziges SYN_DROPPED mehr.** „Eingabe-Waechter gestartet (alle
  100 ms)" steht einmal da. Der Waechter aus Build 322 haelt die
  Eingaben fest.
* **Aber:**
  ```
  EINGABE-STAU: down lag 2622 ms ungelesen beim Kernel (9.8 s nach dem
  Start; laengste Leerlauf-Arbeit davor: Warmlauf 2601 ms; vorige Aktion: keine)
  ```
  Der Warmlauf-Tick lief 2,6 s am Stueck, obwohl er seit Build 321 alle
  128 Namen innehaelt und bei einer Eingabe abbricht. Das passt nur zu
  einem einzelnen Aufruf, der sich nicht zerteilen laesst: ein
  `os.listdir()` auf einem KALTEN Ordner direkt nach dem Einschalten.
  Bench 22, Abschnitt P, nannte schon bei warmem Speicher 452 ms an
  einem Stueck (Genesis). Der Waechter hat dabei nichts verlieren
  lassen - aber 2,6 s lang hat nichts reagiert.
* **32 RUCKLER-Zeilen auf der Hauptseite** beim Halten von „up", je 80
  bis 110 ms (`zeichnen=` ~ `rows=`), davor mehrmals „ansicht". Welche
  der sechs Ansichten es war, stand nicht in der Zeile. Abschnitt J
  nennt fuer die Hauptseite 20 bis 42 ms je Schritt - aber J pendelt mit
  Absicht innerhalb des Fensters. Wer die Taste haelt, laeuft ueber den
  Rand. Wahrscheinlichste Erklaerung: das Mitwandern des Fensters (in
  der Liste ein voller Aufbau, Bench B: 50 bis 80 ms). Gemessen ist das
  noch nicht - dafuer gibt es jetzt Abschnitt Q.

### Was Build 323 aendert

1. **`VorarbeitFaden` (frontend.py).** `_warmlauf_tick()` baut nicht
   mehr selbst, sondern stoesst einen Faden an und kehrt sofort zurueck.
   Der Faden ruft `index_warmlaufen(systeme, hoechstens=1,
   zwischendurch=self._vorarbeit_innehalten)`: `os.listdir()` gibt die
   GIL frei, das Warten auf die Karte kostet die Hauptschleife also
   nichts; der Python-Teil haelt alle 128 Namen an, solange bedient
   wird (hoechstens `PREWARM_MAX_WARTEN` je Happen). Es bleibt bei EINEM
   Stueck je Ruhemoment; ist der Faden noch beschaeftigt, wird nichts
   nachgelegt. `warten()` zaehlt Runden statt die Uhr zu fragen (der
   Pruefstand friert `time.monotonic()` ein).
   Das Innehalten steht jetzt an EINER Stelle (`_vorarbeit_innehalten`)
   fuer beide Faeden; `_prewarm_art_dirs` ruft es nur.
   Thread-Sicherheit: die Verzeichnisse werden lokal gebaut und mit
   EINER Zuweisung in den Zwischenspeicher gelegt; `_index_ordner`
   (von `_ordner_merken` gefuellt) liest `artwork_geaendert()` ueber
   `list(_index_ordner.items())` - eine Kopie unter der GIL, ein Faden,
   der gleichzeitig einen Ordner hinzufuegt, stoert dabei nicht.
2. **RUCKLER-Zeile mit „Ansicht=...".** `_ansicht_fuer_log()` - auf der
   Hauptseite deren Ansicht, sonst die der Spieleliste.
3. **Bench 24, Abschnitt Q:** je Hauptseiten-Ansicht zweimal durch alle
   Kategorien in Einerschritten, mit Mittel, Median, langsamstem
   Schritt und der Zahl der Vollbilder (`fb.full_redraw_gen`). Gezaehlt
   werden NICHT die draw()-Aufrufe: ausser der Liste nehmen alle
   Ansichten der Hauptseite immer draw() und haben darin ihren eigenen
   schnellen Weg. Im Container auffaellig: das **Dashboard** zeichnet in
   22 von 56 Schritten ein Vollbild.

### Worauf beim naechsten Log und Bench zu achten ist

* `grep -E "SYN_DROPPED|EINGABE-STAU|Warmlauf|RUCKLER" /tmp/frontend.log`
  nach einem Kaltstart: kein EINGABE-STAU mit „Warmlauf" mehr; die
  Warmlauf-Zeilen kommen weiter (jetzt aus dem Faden).
* RUCKLER-Zeilen: welche „Ansicht=" beim Halten 80 bis 110 ms braucht.
* Abschnitt Q: Mittel gegen J. Liegt Q deutlich darueber, ist das
  Mitwandern des Fensters der naechste Hebel.

### Pruefungen

* **geaendert** `tools/test_warmlauf_unterbrechbar.py` - Test 4 prueft
  von der anderen Seite, WER baut (Faden „vorarbeit"), dass der Tick
  sofort zurueckkehrt, dass nichts nachgelegt wird, solange der Faden
  arbeitet, und das Innehalten mit stehender Uhr; Test 7 das Innehalten
  an einer Stelle; Test 9 die Ansicht in der RUCKLER-Zeile.
* **geaendert** `tools/test_kategorie_warmlauf.py` - wartet nach jedem
  Ruhemoment auf den Faden (`_tick()`); die Zusage „ein Stueck je
  Ruhemoment" ist unveraendert und weiter gruen (36 Ticks fuer 12
  Systeme x 3 Bildarten).
* **geaendert** `tools/test_perf_aufschluesselung.py` - schneidet die
  RUCKLER-Zeile am Ende der Liste, nicht am Wort „self.page]))".
* **geaendert** `tools/diag_kategorie_betreten.py` - wartet auf den
  Faden.
* **geaendert** `tools/test_zeigerspeicher.py` - „mindestens vier"
  Schleifen ueber `ansichten_der_seite()` statt „genau vier" (Abschnitt
  Q ist die fuenfte; dass keine daran vorbeigeht, sichern die Pruefungen
  darueber).

## Nachtrag Build 324 - die Hauptseite ohne Vollbild und ohne Nachrechnen

**Stand:** 15.11.2026, `Dragend_Build_324.zip` (build_id
`2026-11-15-324`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Er hat nach Build 323 Log und Bench 24 geschickt.

### Was Log und Bench zeigen

* **Kein SYN_DROPPED im Log.** (In Bench L.1b steht einmal „SYN
  DROPPED 1 je Sekunde" - das ist der Bench selbst: vor L.1b liest
  niemand das Pad, der Waechter laeuft im Bench nicht, und die
  Schlange ist voll, wenn L.1b anfaengt. Kein Befund ueber den
  Betrieb.)
* **Maske wirkt:** „Nur genutzte Achsen bestellt 3 von 3", in L.1b nur
  noch SYN, ABS X, ABS Y.
* **Kein EINGABE-STAU mehr mit „Warmlauf".** Der VorarbeitFaden aus
  Build 323 hat PSX in 9,6 s gebaut - im Hintergrund, und niemand hat
  darauf gewartet.
* **Aber dreimal „Vorauslader" als laengste Leerlauf-Arbeit**, einmal
  **705 ms**, in den ersten 16 Sekunden auf der Hauptseite. Ursache im
  Code: `_prewarm_anstossen()` lief auf der Hauptseite nach JEDER Pause
  und rechnete jedes Mal die ganze Liste der Kategoriebilder neu -
  rund 30 Kategorien x 4 Ansichten x bis zu 3 Groessen, je Eintrag Pfad
  und Schluessel (SHA-1 plus stat() der Quelle), und das dreimal
  (`thumb_cache_schuetzen`, `thumb_cache_has`, `nur_im_ram_fehlt`).
* **RUCKLER mit Ansicht:** Kachelwand „right" 85-244 ms, Dashboard
  „down/up" 80-147 ms.
* **Bench Q** (Hauptseite durchblaettern, ohne Vsync):

  | Ansicht | Mittel | Median | langsamster | Vollbild |
  |---|---|---|---|---|
  | liste | 48,7 | 42,9 | 86,1 | 0/58 |
  | raster | 32,5 | 20,5 | 218,6 | 6/58 |
  | galerie | 47,4 | 41,1 | 154,9 | 8/58 |
  | kachelwand | 28,5 | 19,5 | 281,5 | 4/58 |
  | dashboard | 50,3 | 34,3 | 81,8 | **24/58** |
  | karussell | 61,9 | 55,4 | 99,3 | 0/58 |

### Was Build 324 aendert

1. **Dashboard: Wandern ohne Vollbild** (`_draw_cats_dashboard`). Hat
   sich gegenueber dem vorigen Bild NUR `cat_scroll` geaendert (gleiche
   Groesse, gleiche Kategorien, kein fremdes Vollbild dazwischen, kein
   erzwungener Neuaufbau), werden nur die Zeilen der Liste neu
   geschrieben - jede raeumt ihren Streifen selbst frei
   (`_restore_row_bg`) - und die Tafel nimmt ihren schnellen Weg; hinaus
   gehen nur die Rechtecke. `tools/test_dashboard_blaettern.py`:
   zweimal durch alle Kategorien in beide Richtungen, Bildpunkt fuer
   Bildpunkt wie ein voller Aufbau, 0 Vollbilder (vorher 24 von 58 im
   Bench), Gegenprobe mit einer vergessenen Zeile.
2. **Vorauslader der Hauptseite aus einem Vorrat**
   (`_logo_vorrat`, `_prewarm_hauptseite`). Die Liste haengt nur an
   Bild, Ansicht, Kategorien und den Fotos und wird gemerkt; je Eintrag
   wird gemerkt, dass seine Miniatur auf der Karte LIEGT (ein Ja bleibt
   ein Ja, bis „Zwischenspeicher leeren" den Vorrat verwirft). Nach dem
   ersten Durchgang fragt der Vorauslader nur noch nach Fehlendem; alle
   acht Eintraege ein Blick auf das Pad. Dieselben Listen wie vorher
   (Test 6 in `tools/test_vorauslader_einmal.py`).
3. **Kein Namensverzeichnis nebenbei** (`cover_index_bereit` in
   `fe/art.py`). In der Spieleliste ueberspringt der Vorauslader
   Eintraege, deren Cover-Verzeichnis noch nicht steht - sonst haette
   `cover_quelle()` es auf der Hauptschleife am Stueck gebaut (ARCADE
   2,2 s). Das baut der VorarbeitFaden.

### Was offen ist

* **Kachelwand und Raster: einzelne Schritte bis 220-280 ms** (Q,
  „langsamster"), Median 20 ms - das sind die Schritte mit Vollbild
  (4 bzw. 6 von 58), also wieder das Mitwandern. Derselbe Weg wie beim
  Dashboard waere moeglich, ist aber je Ansicht ein eigener Eingriff
  mit eigenem Bildvergleich.
* **Karussell:** kein Vollbild, aber 55-62 ms je Schritt (restore
  12 ms in J).
* **Liste: 48,7 ms in Q gegen 20 ms in J** - das Mitwandern ist dort
  kein Vollbild, aber ein voller Aufbau der Liste.

### Pruefungen

* **neu** `tools/test_dashboard_blaettern.py` (s. o.; schreibt die
  Ansicht der Hauptseite in eine eigene Datei - beim ersten Anlauf blieb
  „dashboard" in der echten stehen und `test_hauptseite_spuren` wurde
  rot).
* **geaendert** `tools/test_vorauslader_einmal.py` - Test 6
  (Hauptseite: dieselben Listen, dritter Durchgang ohne Frage an die
  Karte, Gegenprobe nach dem Leeren, Abbruch bei Eingabe), Test 7
  (kein Cover-Pfad, solange das Verzeichnis fehlt; Gegenprobe;
  `cover_index_bereit`).
* **geaendert** `tools/test_ansichten.py` - die Quelltext-Pruefung des
  Hauptseiten-Leerlaufs sieht in `_prewarm_hauptseite` und
  `_logo_vorrat` nach.

## Nachtrag Build 325 - das Overlay wartet, der Dialog zaehlt nicht

**Stand:** 15.11.2026, `Dragend_Build_325.zip` (build_id
`2026-11-15-325`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Er hat nach Build 324 einen Log geschickt (nur die Zeilen
EINGABE-STAU und RUCKLER).

### Was der Log zeigt

* **Beim Betreten einer Kategorie:**
  `RUCKLER: 956 ms busy (stream=224 haus=3 zeichnen=53 rest=676 | ...
  vorige Aktion=ok Seite=1 Ansicht=liste)`, danach
  `EINGABE-STAU: down lag 542 ms ... vorige Aktion: ok 4 ms`.
* **stream=224:** `_publish_stream()` -> `stream_state()` fragt das
  erste Spiel der neuen Liste nach Genre und Jahr. Der ERSTE
  `get_meta()`-Aufruf fuer ein System laedt einmalig seine Tabellen
  (`meta/<System>.json`, gamelist.xml, fremde Datenbank,
  Ausweich-Index) - und diese Meldung war der erste.
* **rest=676:** darin liegt alles, was die Verarbeitung von „ok" ausser
  dem Zeichnen tat - UND jedes Warten in einem Dialog, der dabei
  aufging (die Core-Auswahl aus Build 309-316 liest selbst per
  `read_action()`). Wie viel davon die Maschine war, liess sich nicht
  sagen.
* **„vorige Aktion: ok 4 ms" war falsch gemessen.** Seit Build 322 stand
  dort `_rt_prev - _rt2` - und `_rt_prev` wird gesetzt, BEVOR die Aktion
  verarbeitet wird. Gemessen wurde also das Loggen.

### Was Build 325 aendert

1. **`meta_bereit(syskey)`** (`fe/art.py`) prueft den wirklichen Stand
   der Zwischenspeicher (kein eigener Merker - die Verdraengung kann
   jederzeit einen Eintrag entfernen). **`metadaten_ganz_vorwaermen()`**
   = `metadaten_vorwaermen()` plus gamelist.xml (die laedt das alte
   Vorwaermen nicht: `gamelist_meta()` steigt bei leerem Namen aus).
2. **`stream_state()` laedt nie selbst:** bei kalten Metadaten bleiben
   Genre und Jahr leer, und `_meta_im_hintergrund()` startet einen Faden
   (je System hoechstens einer; wartet zuerst ueber
   `_vorarbeit_innehalten()`; Log-Zeile „Metadaten X im Hintergrund
   geladen" mit vier Zeiten). Genre und Jahr stehen jetzt in der
   Signatur von `_publish_stream()` und werden nachgemeldet.
3. **`_publish_stream()` laesst Eingaben vor:** steht eine an
   (`eingabe_anstehend()`), wird nichts gemeldet; der Leerlauf von
   `next_action()` holt es nach (Leerlauf-Posten „Overlay").
4. **`_wartezeit_zaehlen`** (`fe/input.py`) um `read_action()` und
   `read_raw_key()` - aussen um die Lesesperre - bucht deren Zeit auf
   `wartezeit_summe`. Die Hauptschleife nimmt den Stand an `_rt_prev`
   und an `_rt0`; die Differenz (`_gewartet`) wird aus busy, Rest,
   `zeichenzeit_melden()` und `_latenz_buchen(..., gewartet=)`
   herausgerechnet und in der RUCKLER-Zeile als
   „im Dialog gewartet=" genannt.
5. **EINGABE-STAU „vorige Aktion"** = `_rt0 - _rt_prev - _gewartet`, mit
   „(dazu X ms im Dialog gewartet)", wenn ein Dialog dabei war. Der alte
   Merker `_verarbeitung_vorher` ist entfernt.

### Was offen ist

Unveraendert aus Build 324: Kachelwand und Raster (Vollbild beim
Mitwandern bzw. Seitenwechsel), Karussell, Liste beim Mitwandern. Der
naechste Log zeigt ausserdem, wie viel von „rest=676" wirklich Arbeit
war.

### Pruefungen

* **neu** `tools/test_dialog_wartezeit.py` - an der ECHTEN Hauptschleife
  `run()` mit kuenstlicher Uhr und Drehbuch: 200 ms Arbeit plus 600 ms
  Dialog ergeben „200 ms busy ... im Dialog gewartet=600", die
  Wiederholrate und die Latenz bekommen 200 ms; Gegenprobe ohne Dialog;
  EINGABE-STAU nennt 120 ms Zeichnen als 120 ms. Mutationsprobe: ohne
  den Abzug acht rote Pruefungen.
* **neu** `tools/test_overlay_metadaten.py` - `meta_bereit()` vor/nach
  dem Laden und nach dem Verdraengen (Gegenprobe: altes Vorwaermen
  reicht nicht), `stream_state()` ruft kalt kein `get_meta()`
  (Gegenprobe warm), Hintergrundfaden je System einmal, Vorrang der
  Eingabe, Nachmelden von Genre/Jahr, Nachholen im Leerlauf. Drei
  Mutationsproben (Signatur, Vorrang, Leerlauf) werden je rot.
* **geaendert** `tools/test_warmlauf_unterbrechbar.py` - die RUCKLER-
  Zeile endet nicht mehr mit der Ansicht.

## Nachtrag Build 326 - Pad-Ausstieg, Bootlogos, ehrliche Zeile

**Stand:** 15.11.2026, `Dragend_Build_326.zip` (build_id
`2026-11-15-326`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Er hat nach Build 325 Log und Bench 24 geschickt, dazu drei Wuensche:
zwei weitere Logos als Bootlogos, Ideen fuer
RetroAchievements, und der Ausstieg aus dem Spiel per Pad
(Start+Select+L+R).

### Was Log und Bench zeigen

* **Build 325 wirkt:** Kategorie betreten 137 ms busy statt 956
  (`stream=3` statt 224), die Core-Auswahl steht getrennt als
  `im Dialog gewartet=868`. Dashboard in Q: 0 von 58 Vollbildern.
* **Neuer Messfehler:** `flip=20 (davon vsync=138)`,
  `flip=0 (davon vsync=423)`, `zeichnen=230` bei 206 ms busy. Ursache:
  `next_action()` zeichnet im Leerlauf selbst (Nachzeichnen, Puls), und
  das lief in die Posten, die die RUCKLER-Zeile der VORIGEN Aktion
  zuschreibt; das Vsync-Warten wurde nur im RUCKLER-Zweig abgeholt und
  wuchs ueber alle leisen Schritte an.
* **Was bleibt:** Spieleliste mit Cover beim Halten 85-110 ms je
  Schritt, verteilt (Zeilen ~25, Flip ~25, Cover ~17, Hintergrund
  5-12). Kein grosser Block mehr ohne Zugestaendnis.

### Was Build 326 aendert

1. **Pad-Ausstieg** (`fe/hidraw.py`, `wait_game_exit()`): Nintendo-Pads
   (Hersteller 057E oder Name "Pro Controller"/"Joy-Con") werden beim
   Oeffnen erkannt; aus jedem Bericht 0x21/0x30-0x33 werden die Tasten
   gelesen (Byte 3/4/5), ueber alle Geraete vereinigt. Alle vier aus
   `PAD_AUSSTIEG` `PAD_COMBO_HOLD` (0,25 s) gehalten -> `"pad_combo"`,
   `run_core()` wie F1. Fremde Formate bewusst nicht ausgewertet.
2. **Bootlogo zum Aussuchen** (`fe/settings.py`): `BOOT_LOGOS`,
   `boot_logo_wahl()`, `boot_logo_datei()`, `boot_logo_weiter()`;
   Datei `boot_logo_wahl`; der alte Schalter gilt als "neutral", bis
   umgeschaltet wird. Zwei neue `.art` (640x640) in `frontend/boot_logo/`
   - die Installer kopieren alle `*.art` des Ordners.
3. **`_perf_merken()` / `_perf_zurueckholen()`** um `next_action()` in
   jeder Runde: Posten festhalten, Vsync abholen und zuruecksetzen;
   danach den Leerlauf verwerfen.

### Pruefungen

* **neu** `tools/test_pad_ausstieg.py` - Bericht lesen (echte
  Bytefolgen), Geraet erkennen, `wait_game_exit()` Ende-zu-Ende mit
  Paket-Sockets: alle vier, drei von vier (Gegenprobe), fremdes Geraet
  (Gegenprobe), zwei Joy-Con, nur gestreift.
* **neu** `tools/test_bootlogo_wahl.py` - Dateien (ART1, Farbreihenfolge
  BGRA mit Gegenprobe), Wahl, Datei je Wahl, der Start laedt die
  gewaehlte Datei, Menuepunkt.
* **geaendert** `tools/test_dialog_wartezeit.py` (Test 3b: Leerlauf-
  Zeichnen an der echten `run()`-Schleife; Mutationsprobe zeigt genau
  die Logzeilen des Nutzers), `tools/test_perf_aufschluesselung.py`
  (Test 8), `tools/test_beenden.py` und `tools/test_reset_sofort.py`
  (Quelltext-Pruefungen an `boot_logo_datei(` bzw. das Tupel mit
  `"pad_combo"` angepasst).
* Volle Suite: 192 gruen, 0 rot.
* Handbuch/Manual (md und PDF-Quelle), Funktionsliste neu erzeugt.

## Nachtrag Build 327 - RetroAchievements 1, 2, 5 und das Kontextmenue

**Stand:** 15.11.2026, `Dragend_Build_327.zip` (build_id
`2026-11-15-327`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Rueckmeldung nach Build 326: "super pad ausstiegt laeuft !!! 1,2 und 5
machen !!" - dazu: das Kontextmenue (X in der Spieleliste) zeigt die
Eintraege unter "Zu Buchstaben springen" nicht.

### Was Build 327 aendert

1. **`_wizard_choice()` scrollt** (`_wahl_sichtbar`, `_wahl_fenster`):
   nur, was ueber die Bedienhilfe passt (1080p: 7 Zeilen, 240p: 4),
   das Fenster folgt der Auswahl, `^`/`v` am rechten Rand. Kurze
   Listen sehen aus wie vorher. Gilt fuer alle Auswahlen ueber
   `_wizard_choice()`, nicht nur das Kontextmenue.
2. **Fortschritt ueber alle Seiten** (`fetch_ra_progress`): `c=500`,
   `o=Versatz`, bis `Total` - vorher kamen nur die ersten 100 Spiele an.
   Nebenbei `RA_AUSZEICHNUNGEN` aus `HighestAwardKind` (ohne Feld aus
   den Zahlen); ein leerer/fehlgeschlagener Abruf ersetzt nichts.
3. **Vorschlag 1 - Auszeichnungen:** `_zeilen_praefix()` (EINE Stelle
   fuer `draw_list_row()` und `marquee_needed()`, die vorher je eine
   Kopie der Rechnung hatten), `_ra_auszeichnung()` mit Merker je
   (Name, System), ungueltig bei neuer Tabelle oder neuem
   `RA_AUSZEICHNUNGEN_STAND`; `_ra_abzeichen()` fuers Cover; Infozeile.
4. **Vorschlag 2 - Sitzungsbilanz:** `run_core(..., ra=True)` nur beim
   Setnamen `RA_...`; `_ra_bilanz_beginnen()` (Faden: Spielnummer, schon
   freie Erfolge), `_ra_bilanz_auswerten()` (Differenz bzw.
   `ra_sitzung_neu()` nach Datum, Fortschritt und Auszeichnung
   nachziehen), `_ra_bilanz_zeigen()` / `ra_bilanz_bildschirm()`.
5. **Vorschlag 5 - Profil:** `fetch_ra_profil()` (API_GetUserSummary),
   `ra_profil_lesen()`, `ra_profil_zaehlen()`, `ra_profil_bildschirm()`,
   Menuepunkt `ra_profil`.

### Ehrlich dazu

Die Feldnamen der RA-Antworten (HighestAwardKind, Total, Rank,
RecentAchievements) stammen aus der oeffentlichen Dokumentation und
sind hier nicht gegen den echten Server geprueft. Wie ueberall in
`fe/retroachievements.py` wird jedes Feld einzeln und nachsichtig
gelesen - ein anders benanntes Feld ist eine fehlende Zeile, kein
Absturz.

### Pruefungen

* **neu** `tools/test_ra_auszeichnungen.py` - nachgestellter Server
  (1100 Spiele in drei Seiten, Fehler auf Seite 2), Vorzeichen an der
  echten `draw_list_row()`, Laufschrift mit Gegenprobe, Abzeichen,
  Infozeile, Bilanz (Vergleich, Datum, keins), Bildschirm nur bei neuen
  Erfolgen, Profil mit und ohne Verbindung, Menuepunkt mit Gegenproben.
* **neu** `tools/test_auswahl_scrollt.py` - 12 Optionen auf 1080p und
  240p am echten `_wizard_choice()`, jede einmal markiert und sichtbar,
  keine in der Bedienhilfe, `^`/`v` genau dann, wenn etwas fehlt.
* **geaendert** `tools/liste_erzeugen.py` (RA-Profil als vierte Zeile
  der Einrichtungs-Ausnahme), Funktionsliste neu erzeugt.
* **geaendert** `tools/test_erfolg_wand.py` - der Schnitt durch den
  Waechter endete am naechsten `@staticmethod`; seit der Bilanz stehen
  dazwischen weitere Methoden mit eigenen Abrufen (gezaehlt: 3 statt 1).
  Jetzt am Ende des Waechters selbst (`koerper()`).
* Volle Suite: 194 gruen, 0 rot.

## Nachtrag Build 328 - der Seitenwechsel ohne Vollbild

**Stand:** 15.11.2026, `Dragend_Build_328.zip` (build_id
`2026-11-15-328`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Rueckmeldung nach Build 327: "scheint zu laufen", dann "2 noch machen
ansonsten bin ich zufrieden" - Punkt 2 der offenen Liste: Kachelwand
und Raster.

### Was Build 328 aendert

* **`_seite_gewechselt(alt_key, neu_key, alt_gen)`**: nur die Seite
  (`cat_scroll`, Stelle 3 der Schluessel von Raster und Kachelwand) hat
  sich geaendert, sonst gelten die Bedingungen des schnellen Pfads.
* **`_seite_neu_zeichnen(geo, proseite, gesamt, platz_neu, kachel)`**:
  erst alle Kachelfelder freiraeumen, dann die Kacheln der neuen Seite
  zeichnen (Feld fuer Feld raeumen und zeichnen wuerde bei Ueberlappung
  am Rand den Nachbarn anschneiden); hinaus gehen die gesammelten
  Rechtecke. Kein `fb.clear()`, kein Kopf, kein Vollflip.

### Ehrlich dazu

Im Container wird ein Seitenwechsel nur um 5 bis 10 % schneller -
dort kosten Loeschen und Vollflip fast nichts. Am Geraet sind genau
das die teuren Posten (Vollflip 13,4 ms ohne Vsync laut Bench B, dazu
das Warten), das Zeichnen der 10 bzw. 18 Kacheln bleibt. Der naechste
Bench (Abschnitt Q) zeigt die echte Zahl; die Spalte "Vollbild" muss
dort fuer beide Ansichten 0 sein.

### Pruefungen

* **neu** `tools/test_seitenwechsel_hauptseite.py` - je Ansicht zweimal
  durch alle 29 Kategorien in beide Richtungen, Bildpunkt fuer
  Bildpunkt wie ein voller Aufbau, 0 Vollbilder bei 4-6 Seitenwechseln;
  Gegenprobe mit einem ungeraeumten leeren Platz; erzwungener Aufbau und
  fremdes Vollbild nehmen den vollen Weg; Schirm gleich Puffer
  (Mutationsprobe: ohne gesammelte Rechtecke rot).

## Nachtrag Build 329 - das Gimmick

**Stand:** 17.11.2026, `Dragend_Build_329.zip` (build_id
`2026-11-17-329`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Er hat `Invade-a-Load_USA.T64` geschickt: "kann man dieses spiel im
frontend starten? sollte als gimmick unter system wartung sein".

### Die Datei

T64, ein Platz, ein Programm: Ladeadresse `$0801`, Ende `$1D35`, 5428
Bytes, BASIC-Zeile `SYS 2059` - also ein gewoehnliches Programm, kein
Bandformat mit eigenem Lader. Herausgezogen ergibt das eine PRG von 5430
Bytes.

### Was Build 329 aendert

* **neu `fe/gimmick.py`**: `finden()`, `c64_core_da()`,
  `t64_erstes_programm()`, `prg_bereitstellen()`, `verfuegbar()`.
* **Menuepunkt** unter Wartung nur, wenn Datei UND Core da sind.
* **Start** ueber `write_mgl("_Computer/C64", prg, 1, "f", 1)`.

### Ehrlich dazu

* Das Spiel liegt **nicht** im Paket und nicht im Repository - fremdes
  Programm, oeffentliche Verteilung. Er legt es selbst auf die Karte.
* `type="f" index="1"` fuer PRG auf dem C64-Core stammt aus einem
  belegten MGL-Beispiel der MiSTer-Community (misterfpga.org), nicht aus
  einem Test am Geraet. Ob die PRG sofort laeuft, haengt an "Reset &
  Run PRG" im Core.

### Pruefungen

* **neu** `tools/test_gimmick.py` - T64 -> PRG (falsche Endadresse,
  zwei Programme, Unsinn), Finden mit Gegenproben, Bereitstellen nur im
  eigenen Ordner, Menuepunkt nur mit Datei und Core, MGL-Inhalt,
  kein Start ohne Core oder bei unlesbarer Datei.

## Nachtrag Build 330 - die Computer mit Spielen

**Stand:** 20.11.2026, `Dragend_Build_330.zip` (build_id
`2026-11-20-330`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Er fragte: "Wie koennen wir die Computer cores, besonders Amiga, C64,
amstrad, ao486 mit spielen noch schoen mit einbinden?" - und nannte
seine Sammlungen: OneLoad64, AmigaVision, 0MHz-DOS. Spiele in
`games/`, auf USB oder auf dem NAS.

### Was Build 330 aendert

* **`fe/systems.py`**: vier optionale Systeme `C64`, `AMIGA`,
  `AMSTRAD`, `AO486` mit den Werten aus dem CONF_STR der Cores; die
  libretro-Datenbanken dazu. `PC-Tools/boxart_fetch.py` aus der Quelle
  neu erzeugt (test_system_abdeckung verlangt es).
* **neu `fe/computer.py`**: `knoten_ergaenzen()` (AmigaVision-Listen,
  0MHz-MGLs, Doppelte raus), `mgl_inhalt()` (ags_boot, T64->PRG, ao486
  mit CD und Reset), `cpc_dsk_programme()`, `starthinweis()`,
  `computer_check()`.
* **`fe/launch.py`**: `write_mgl()` startet eine fertige MGL (Typ
  `mgl`) unveraendert und fragt fuer alles andere zuerst
  `mgl_inhalt()`.
* **`fe/scan.py`**: der Aufruf im Einlesen (als `import fe.computer as
  _computer` - ein schlichtes `import fe.computer` in der Funktion
  machte `fe` dort lokal und warf UnboundLocalError; der Test hat es
  gefunden); die Signatur kennt `/media/fat/_DOS*` und die
  AmigaVision-Listen. `SCAN_LOGIC_VERSION` bleibt 6: die vier neuen
  `core:`-Eintraege aendern die Signatur beim ersten Start ohnehin.
* **Frontend**: `_computer_hinweis()` vor dem Start (Spielliste und
  Zufallsstart), `computer_check_bildschirm()`, Menuepunkt
  `computer_check`, vier Akzentfarben.

### Pruefungen

`tools/test_computer_systeme.py`, mit Gegenproben. Gegengeprueft durch
Verfaelschen: Doppelte nicht entfernen, PCW-Muster, ags-Zweig aus,
OK/ESC vertauscht - jedes Mal rot. Der Test fuer ESC lief beim ersten
Versuch ewig (der verfaelschte Bildschirm wartete weiter); jetzt bricht
die nachgestellte Taste ab, statt zu haengen.

### Ehrlich dazu

* Die MGL-Werte (Index, Reset, Setname "Amiga") kommen aus dem
  Quelltext der Cores und aus Zaparoo, nicht aus einem Versuch am
  Geraet.
* Die Namen in AmigaVisions `games.txt` sind die Startnamen von
  AmigaVision; ob die libretro-Cover dazu passen, ist Glueckssache.
* Kein eigenes Kategorie-Abzeichen fuer die vier - Platzhalter.

## Nachtrag Build 331 - Amiga, 0MHz, Bilder

**Stand:** 20.11.2026, `Dragend_Build_331.zip` (build_id
`2026-11-20-331`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Seine Rueckmeldung zu Build 330: "c64 spiele starten, amiga spiele
starten nicht da lande ich einfach bei der kickrom anzeige obwohl ich
ein kickrom drauf habe, bei der 0mhz collection muss ich die spiele
entpacken damit die starten?" - dazu vier Geraetefotos und ein Blatt
mit Pixel-Art-Karten.

### Die Ursache beim Amiga

Nachgelesen statt vermutet, in `Main_MiSTer/support/minimig/
minimig_config.cpp`: der Minimig liest `config/<Corename>.cfg`, und der
Corename ist der Setname aus der MGL (ohne Setname "Minimig"). Fehlt
die Datei, nimmt er Vorgaben und sucht einen Kickstart unter dem
Vorgabenamen. Build 330 hat den Setnamen fuer AmigaVision fest
geschrieben und ADF ganz ohne Setnamen gestartet.

Das AmigaVision-Paket (Quelle: chris2fire/fpga-AmigaVision,
`content/distro`) legt `_Computer/Amiga.mgl` (Setname `Amiga`) und
`_Computer/Amiga 500.mgl` (Setname `Amiga500`) an, dazu
`config/Amiga.cfg` (Kickstart `games/Amiga/AmigaVision.rom`, Festplatten
`AmigaVision.hdf` und `AmigaVision-Saves.hdf`) und `config/Amiga500.cfg`
(Kickstart `games/Amiga500/1.3.rom`). Der neue Leser
`minimig_cfg_lesen()` liefert aus genau diesen Dateien genau diese
Pfade - gegengeprueft, bevor der Test geschrieben wurde.

Welche Datei bei ihm fehlt, weiss ich nicht. Der Computer-Check zeigt
es jetzt: Einstellungsdatei, Kickstart, Festplatte.

### Die Bilder

* Abzeichen: neu `PC-Tools/sysart_karten.py` - Geraet aus der weissen
  Karte freigestellt, ins beige Oval der anderen 60, Name neu gesetzt
  (Roboto, Gewicht 900, Breite 75). Erster Versuch: die Achsen der
  variablen Schrift in falscher Reihenfolge (Breite, Gewicht) - die
  Schrift kam duenn heraus; und Reste des Kartenrands an den runden
  Ecken. Beides am gerenderten Bild gesehen, nicht am Test.
* Fotos: `sysart_foto_convert.py` hat drei Schalter dazubekommen
  (`--saum`/`--saum-hell`, `--inseln`, `--weg`). Am Amstrad zuerst zu
  wenig (14 Reihen, der Schattenkranz ist 40 breit), dann zu viel
  (`--weg` ohne Helligkeitsgrenze nahm den ganzen Monitor mit - jetzt
  `hell_min=110`). Bei Amiga und C64 nahm die Lochsuche das Zifferblatt
  und das Diskettenetikett weg - `--loecher-anteil 0.02`.

### Pruefungen

`tools/test_amiga_start.py`. Verfaelscht gegengeprueft: AmigaVision-MGL
nicht suchen, eigene Minimig.cfg ignorieren, "ao486" klein nicht
suchen, Rueckfall in write_mgl() weg, Tastatur-Zeile immer - jedes Mal
rot. Eine Falle dabei: eine Verfaelschung gleicher Laenge ("ags" ->
"nie"), in derselben Sekunde zurueckkopiert, liess Python den alten
Bytecode nehmen - der Test war danach rot, obwohl die Datei stimmte.
`__pycache__` leeren, dann gruen.

### Ehrlich dazu

* Am Geraet nicht ausprobiert.
* Die Bildquellen sind nicht nachpruefbar (siehe
  `docs/LOGOS_NACHLIEFERN.md`, "Bildquellen").

## Nachtrag Build 332 - ags_boot am richtigen Ort

**Stand:** 21.11.2026, `Dragend_Build_332.zip` (build_id
`2026-11-21-332`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Seine Antwort auf die Rueckfrage: die beiden Festplatten waren in der
Amiga-Einstellung nicht ausgewaehlt (das erklaert das Kickstart-Bild).
Danach: "wenn ich jetzt ueber das frontend ein spiel starte lande ich
erst in der amigavision frontend und suche mir dort das spiel nochmal
aus".

### Die Ursache, nachgelesen

* AmigaVision `S/startup-sequence`: `if exists MiSTer:ags_boot` ->
  `cpr ... T:ags_boot MOVE` -> `S/ags-launch` sucht
  `AGS:RunQuiet/Game/<Name>`. Die Datei muss also auf dem Laufwerk
  `MiSTer:` liegen.
* Main `support/minimig/minimig_share.cpp`: `MiSTer:` ist
  `cfg.shared_folder` (MiSTer.ini), sonst `HomeDir()/shared`.
* Main `file_io.cpp`, `findPrefixDir()`: der Heimatordner wird zuerst
  auf `/media/usb0-5` gesucht (`<kern>`, dann `games/<kern>`), dann
  `/media/network`, dann `/media/fat/cifs`, zuletzt die Karte.

Builds 330/331 schrieben `ags_boot` immer neben `AmigaVision.hdf`. Er
hat Spiele auch auf USB und dem NAS - liegt dort ein `games/Amiga`, ist
`MiSTer:` dort. Sicher weiss ich das fuer seine Karte nicht; der
Computer-Check zeigt jetzt, welcher Ordner es ist.

### Was Build 332 aendert

* `heimatordner()`, `_ini_wert()` (auch der mehrzeilige Kopf
  `[Amiga` / `+Amiga500` / ... `]`, den AmigaVision selbst in die
  MiSTer.ini schreiben laesst), `mister_laufwerk()`.
* `ags_boot_schreiben(inst, name, kern)` schreibt nach
  `mister_laufwerk(kern)`; `same_dir="1"` haelt `kern` bei "Amiga".
* Die Bytes kommen aus der Listenzeile selbst (Amiga-Dateinamen sind
  Latin-1).
* Computer-Check: "Laufwerk MiSTer:" und "AmigaVision.hdf ist nicht als
  Festplatte eingetragen" - sein erster Fall.
* `test_computer_systeme.py` schrieb bisher nach `/media/fat/...`, sobald
  `ags_boot` nicht mehr neben der Installation landet - jetzt zeigen
  MEDIA, MISTER_INI, CONFIG und SD_WURZEL im Test in den Temp-Ordner.

### Pruefungen

`tools/test_amiga_start.py` Teil 9. Verfaelscht: alter Ort, USB nicht
durchsucht, mehrzeiliger Kopf nicht erkannt, same_dir ignoriert -
jedes Mal rot.

## Nachtrag Build 333 - Anzeigenamen und Startnamen

**Stand:** 21.11.2026, `Dragend_Build_333.zip` (build_id
`2026-11-21-333`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

### Seine Messung (per SSH, auf meine Bitte)

* `ls /media/usb0/games/Amiga/shared/`: `ags_current`,
  `Amiga_vadjust.dat`, `Disk.info` - **kein ags_boot mehr**. Der Amiga
  hat sie gelesen (`cpr MiSTer:ags_boot T:ags_boot MOVE`). Der Ort aus
  Build 332 stimmt also; AmigaVision liegt nur auf usb0.
* `games.txt`: `1000 Miglia$`, `1000cc Turbo$`, `1869$` - nur LF, und
  **ohne** "(OCS)[en]".
* `shared_folder=` leer.

### Die Ursache

`S/ags-launch` prueft `exists "AGS:RunQuiet/Game/<TITLE>"`; die Dateien
dort heissen nach `make_canonical_name()` "Titel (Hardware)[Sprache]".
Die Ausgabe 2026.04.26 schreibt Anzeigenamen in games.txt (AmigaVision
#465, Degauss #97). Das aktuelle `generate_listings.py` im AmigaVision-
Repository schreibt wieder Startnamen - eine neuere Ausgabe gibt es
aber nicht (amiga.vision/news: neueste 2026.04.26).

Verworfen: (a) Zusatz raten - Hardware und Sprache stehen nur in der HDF;
(b) die HDF selbst lesen - PFS3 (`avs_fs.py`: `fs=PDS3`), ohne Testabbild
nicht fehlerfrei zu bauen; (c) eine Tabelle wie Degauss - an genau eine
Ausgabe gebunden und nicht nachpruefbar.

### Was Build 333 aendert

Der Amiga schreibt die Startnamen selbst: `list AGS:RunQuiet/Game lformat
"%n" >MiSTer:games_canonical.txt` (und Demo). Liegen die Dateien auf
MiSTer:, nimmt `amigavision_namen()` sie (nur Zeilen mit Zusatz - eine
Summenzeile von LIST oder eine .info bleibt draussen). Vor dem Start
eines Anzeigenamens steht diese Anleitung auf dem Schirm, der Check warnt.

### Pruefungen

`tools/test_amiga_start.py` Teil 10, mit seinen echten Zeilen.
Verfaelscht: Amiga-Liste ignoriert, Filter weg, Hinweis weg, Anzeige
mit Zusatz - jedes Mal rot.

## Nachtrag Build 334 - Amiga 500 und Attract nur mit Cover

**Stand:** 21.11.2026, `Dragend_Build_334.zip` (build_id
`2026-11-21-334`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Seine Rueckmeldung zu Build 333: "klappt leider nicht dann machen wir das
anders" - nur noch "Amiga 500" auf der Hauptseite, beim Klick die Wahl
AmigaVision oder ADF. Dazu: Attract-Modus nur Spiele mit Cover.

### Amiga 500

* `fe/systems.py`: Anzeigename "Amiga 500".
* `knoten_ergaenzen()`: keine AmigaVision-Ordner mehr. Ohne jede ADF ein
  Platzhalter `("AmigaVision", "amigavision", inst)` - sonst fiele die
  Kategorie von der Hauptseite (sie entsteht nur bei Inhalt).
* Frontend: `_amiga_auswahl()` am Anfang von `_enter_category()`;
  `_amigavision_starten()` -> `fe.computer.amigavision_mgl()`:
  AmigaVisions eigene `_Computer/Amiga.mgl`, sonst selbst geschrieben.
* Fingerabdruck: `("amiga_form", 334)` unter AMIGA - nur diese Kategorie
  wird einmal neu gelesen, damit die alten AmigaVision-Ordner aus dem
  Zwischenspeicher verschwinden. `SCAN_LOGIC_VERSION` bleibt (die haette
  alles neu lesen lassen, und test_multidisc prueft den Wert woertlich).
* Die Startnamen-Logik aus Build 333 bleibt fuer alte Eintraege in
  "Zuletzt gespielt"/Favoriten; der Shell-Hinweis ist weg.

### Attract nur mit Cover

* neu `fe.art.cover_bekannt(base, syskey, name)`: `_art_path_in()` liefert
  bei Fehlanzeige den Rueckfall `<base>/<syskey>/<Name>.art`; jeder andere
  Pfad ist ein Treffer, beim Rueckfall entscheidet der Index. Kein stat()
  je Spiel - geprueft im Test mit einem gezaehlten `os.path.exists`.
* `_hat_cover()` folgt der Regel von `cover_quelle()` (ab 720 Zeilen nur
  art_hd). Ein Pool ohne Cover-Spiel = kein Attract-Modus.

### Pruefungen

Neu `tools/test_attract_cover.py`, `tools/test_amiga_start.py` Teil 11.
Verfaelscht: Filter weg, Index immer "ja", HD-Regel weg - jedes Mal rot.

## Nachtrag Build 335 - der Start, Attract zum Bedienen, Controller-Test

**Stand:** 21.11.2026, `Dragend_Build_335.zip` (build_id
`2026-11-21-335`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

### Der eigene Fehler aus Build 334 - gefunden im Bench 24

```
Start bis Kategorien bereit             18161.97 ms
     build_collections_category()         15570 ms    86 %
```

Build 334 hat die Cover-Pruefung fuer den Attract-Modus IN
`_attract_games_pool()` gesetzt. Dieser Pool ist aber nicht nur der des
Attract-Modus: `build_collections_category()` baut ihn bei jedem Start,
und Zufalls-Zock und Zufallsstart (F11) ziehen daraus. Ergebnis: 41.379
Cover-Pruefungen je Start (jede ohne Treffer laeuft durch Index,
gamelist, fremde Datenbank und Basis-Spiel), und F11 startete nur noch
Spiele mit Cover. Der Test aus Build 334 hat das nicht gefangen - er hat
die Pruefung selbst geprueft, nicht, wer den Pool sonst noch benutzt.

Jetzt: Pool ungefiltert; `_attract_waehlen()` zieht und fragt nur den
Gezogenen (400 Zuege / 0,25 s, gemerkt je Spiel). Der Test zaehlt jetzt
mit, dass `build_collections_category()` KEIN Cover abfragt, und dass
eine Wahl aus 20.001 Spielen hoechstens 400 Fragen stellt.

### Attract zum Bedienen (aus der Degauss-Einschaetzung, Punkt 1)

OK -> `_attract_start_spiel`, `next_action()` liefert "random", der
Zufallsstart nimmt genau dieses Spiel (Core-Frage, Protokoll wie F11).
Links/Rechts -> `_attract_system_wechseln()`.

### Controller-Test (Punkt 3)

`fe/padtest.py`: Zustand statt Ereignisstrom (EVIOCGKEY/EVIOCGABS), damit
auch Start+Select+L+R zugleich sichtbar ist. Verlassen ueber Halten
(2 s) oder Esc - B allein darf nicht beenden, sonst liesse sich B nicht
testen. Beim Bau aufgefallen: die erste Fassung der F-Tasten-Tabelle
legte F11/F12 auf 69/70 (NumLock/ScrollLock) - richtig sind 87/88; der
Test prueft das jetzt mit Gegenprobe.

### Sonst im Bench 24 aufgefallen (nicht geaendert)

* Pro Controller: 129 Ereignisse je Sekunde in Ruhe (Stick-Zittern ABS
  X/Y), 3x SYN_DROPPED. Abhilfe waere eine Totzone im Kernel (EVIOCSABS
  fuzz) - die gaelte aber auch fuer die Cores. Bewusst nicht.
* Abschnitt P: ARCADE-Namensverzeichnis 4,8 s, laengster Happen 1,1 s.
  Kandidat fuer einen spaeteren Build.

## Nachtrag Build 336 - der erste Start und der Boxart-Download

**Stand:** 21.11.2026, `Dragend_Build_336.zip` (build_id
`2026-11-21-336`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

### Frische Karte: zwei Minuten nichts zu sehen

```
13:18:46  START davon find_continue_game()        80 ms   (gesamt   1.28 s)
14:20:33  START davon _partition_core_cats()  106632 ms   (gesamt 107.91 s)
```

(Der Sprung 13:18 -> 14:20 ist die Uhr: UTC -> Ortszeit waehrend des
Boots. Gemessen sind 106,6 s.) Ursache in zwei Teilen:

1. **Das Einlesen selbst.** `_arcade_folder_tree()` (wie
   `_scan_folder_tree()`) machte `os.listdir()` und dann
   `os.path.isdir()` je Eintrag - ein `stat()` je Datei. Auf exFAT sucht
   der Kernel dabei den Namen jedes Mal neu im Verzeichnis. Jetzt
   `_ordner_eintraege()` mit `os.scandir()`: die Art kommt aus dem
   Verzeichnis selbst (d_type), ohne Systemaufruf je Eintrag. Wo das
   Dateisystem sie nicht liefert, fragt Python selbst nach - das Ergebnis
   ist dasselbe. EHRLICH: im Container (tmpfs) ist kein Unterschied
   messbar (39 ms gegen 43 ms bei 20.000 Dateien, dort ist stat() billig);
   bewiesen ist hier nur "0 statt N stat()". Was es auf der Karte bringt,
   zeigt die neue Logzeile `Arcade-Ordner eingelesen: N Dateien in M
   Ordnern, X ms` beim naechsten ersten Start oder nach "Spieleliste neu
   einlesen".
2. **Das Bild.** Das erste F9 geht nach 0,7 s raus; ein frisch
   startender MiSTer nimmt es nicht an. Die Nachfasser
   (`_konsole_sichern()`) kamen nur aus Hauptschleife und Boot-Animation -
   beide beginnen erst NACH dem Einlesen. Jetzt ruft
   `_einlesen_lebenszeichen()` sie aus allen drei Fortschrittsanzeigen
   (Spiele-Scan, Laufwerk-Warten, neu: Arcade), nur waehrend des ersten
   Einlesens (`self._im_start`) und nur mit eingeschalteter Mechanik.
   `_boot_time` steht jetzt vor dem Einlesen (wird danach wie bisher neu
   gesetzt). Neu `_draw_arcade_einlesen()`: ab 0,4 s, hoechstens 5 Bilder
   je Sekunde, danach `_force_full_redraw`.

### Boxart-Download: Mirror raus, update_all zuerst

Nutzerwunsch. `mister_boxart.py` v4.1: Mirror-Code (.art- und
png/-Baum, samt Fortschritts-Helfern) entfernt; geblieben ist
`original_ablegen()`/Arbeitskopie fuer den libretro-Weg. Neu
`update_all_artwork()`/`update_all_melden()`: zaehlt vor dem Download die
Cover in den Boxart-Unterordnern unter `/media/fat/docs` und daneben
(Orte aus `fe/art.py`, nicht kopiert) und sagt es. Ein Cover, das
update_all schon hat, wird auch im Modus "neu" nicht geladen ("neu"
ersetzt nur EIGENE alte Cover).

### Pruefungen

Neu `tools/test_erster_start.py` (Eintraege, Arcade-Baum gegen den alten
Weg, null isdir/stat, Anzeige und Drossel, F9 nur beim Start, Boxart).
Verfaelscht: isdir zurueck, Log-Sperre weg, flip/Redraw weg, Start-Sperre
weg, update_all im Modus "neu" wieder geladen, Drossel weg - jedes Mal
rot.

## Nachtrag Build 337 - Scrollgeschwindigkeit 3x und 4x

**Stand:** 21.11.2026, `Dragend_Build_337.zip` (build_id
`2026-11-21-337`). Bench-Fassung bleibt 24. C-Bibliothek unveraendert
(Fassung 8).

Nutzerwunsch: "auf 2X stellen. koennen wir das noch schneller machen?"

### Warum nicht einfach eine hoehere Rate

Die Wiederholrate haengt seit Build 93 an der gemessenen Zeichendauer
(mit Reserve, Build 301; Vorsichtsboden fuer >1x seit Build 302 nur
noch die Bildrate). Auf 2x schlaegt sie in teuren Ansichten schon dort
an: `_tempo_anwenden()` liefert dann `gemessen * 1,15`, egal ob 2x, 3x
oder 10x. Eine Stufe, die nur die Rate erhoeht, waere eine Stufe ohne
Wirkung - oder, ohne die Grenze, der Stau aus Build 93.

### Die Weite

`_sprung_merken(act, boden, iv, gemessen, seite)` in `fe/input.py`:
k = round(iv * faktor / boden), 1 bis `SPRUNG_MAX` (4). Ist die Rate
angeschlagen (iv = boden), ergibt das k = faktor; reicht die Rate
(billiges Zeichnen), wird k entsprechend kleiner. Nur fuer hoch/runter,
nicht fuer Seitenspruenge (`seiten_aktionen`), nur mit Messung, nur ueber
`SPRUNG_AB` (2.0) - bis 2x bleibt alles gleich.

`read_action()` setzt `wiederhol_sprung = 1` vor allem anderen und nur
im Wiederholzweig, wenn das Intervall am Boden angekommen ist (Endtempo),
auf k. `sprung_abholen()` liefert den Wert einmal. `nav_anwenden()` holt
ihn VOR `gestaute_schritte()` ab, bewegt um Weite x Schritte und haelt
bei einem Sprung am Listenende an (erst der naechste Schritt vom letzten
Eintrag laeuft wie bisher herum).

### Pruefungen

Neu `tools/test_scrolltempo_sprung.py`: Stufen, Weite je Faktor und
Messung, die Intervall-Grenze auch fuer 3x/4x, `read_action()` echt
durchlaufen (Anlauf 1, Endtempo 4), `nav_anwenden()` mit Anhalten am
Ende. Verfaelscht: Endtempo-Pruefung weg, Schwelle auf 1x, Abholen ohne
Zuruecksetzen, Anhalten weg, links/rechts zugelassen - jedes Mal rot.

## Nachtrag Build 338 - Version 5.1

**Stand:** 21.11.2026, `Dragend_Build_338.zip` (build_id
`2026-11-21-338`). **Version 5.1.** Bench-Fassung bleibt 24.
C-Bibliothek unveraendert (Fassung 8).

### Der Sprung auf "Zufalls-Zock / Anzeige & Sound, 0 Eintraege"

Nutzer: "wenn ich ab und zu mal die musikquellen durchgehe oder aender
lande ich ab und zu mal auf einen bildschirm zufalls-zock / anzeige &
sound 0 eintraege". `build_categories()` baute `self.cats` neu und liess
`cat_i` als Zahl stehen. Kommt dabei eine Kategorie hinzu (Erfolgsjaeger,
sobald die RA-Daten im Hintergrund da sind; Weiterspielen), rutscht
"System" um eins nach hinten - und dieselbe Zahl zeigt auf die Kategorie
davor: Zufalls-Zock. `nav_path` = ["Anzeige & Sound"] gibt es dort nicht.
Jetzt `_position_merken()` am Anfang und `_position_wiederfinden()` am
Ende: Kategorie ueber (Name, Systemkey), vom Ordnerpfad der gueltige
Teil, sonst zur Hauptseite.

### Coverflow beim Vorbereiten

`vorbereitungs_kaesten()` nahm HD-Ansichten nur, wenn sie Vorgabe waren
oder in `_ansicht_je_kat` standen - und das lebt nur im Speicher. Neu
`ANSICHTEN_BENUTZT_FILE` (`fe/settings.py`): `ansicht_setzen()` vermerkt
jede HD-Ansicht einmal, `vorbereitungs_kaesten()` nimmt sie dazu. Der
Harness lenkt die Datei in ein Temp-Verzeichnis (sonst haengt ein Test an
der Suite-Reihenfolge). Computer-Kategorien: im Test nachgewiesen, dass
ihre Spiele (auch in Unterordnern) je Kastengroesse ein Ziel bekommen.

### Hilfe und Einrichtung

`help_list_ansicht_desc` nennt den Coverflow, `help_playing_exit_pad_*`
Start+Select+L+R (Build 326), `wizard_esc_hint_2` sagte noch "mit einem
Controller allein geht das nicht".

### Version 5.1 und die Dokumente

`VERSION`, `frontend/VERSION`, `FRONTEND_VERSION` (fe/update_check.py),
Dateikopf, READMEs ("Neu in v5.1"), Changelogs (Abschnitt v5.1, neuer
offener Kopf). Neu `docs/einsteiger_source.html` -> `Dragend_Einsteiger.pdf`
(11 Seiten; Menuepunkte aus `system_items()` abgeschrieben und gegen die
Texte geprueft; Rechnerfotos aus `frontend/sysart_foto/*.art` nach PNG).
Neu erzeugt: Anleitung, Installation (beide: "Boxarts nachladen" statt des
alten Namens), Funktionsliste. Die englischen PDFs sind unveraendert.

### Pruefungen

Neu `tools/test_neuaufbau_und_vorbereiten.py`. Angepasst `_harness.py`.

### Aus Bench 24 (Build 336) gesehen, nicht geaendert

* K: "Liste galerie/coverflow, Taste gedrueckt" - Aussparung 0 von 20.
* P: laengster Happen Genesis 431,9 ms, MegaCD 336,8 ms.

## Nachtrag Build 339 - Umlaute in MiSTer.ini

**Stand:** 21.11.2026, `Dragend_Build_339.zip` (build_id
`2026-11-21-339`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

### Der Absturz

```
File "fe/settings.py", line 469, in crt_menu_active
    return "[Menu]" in open(MISTER_INI).read()
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe4 in position 17907
```

Der Nutzer hatte einen `[ao486]`-Block fuer seinen B&O-Fernseher
eingetragen, mit dem Kommentar "bei aelterer Main-Version" - das "ae" in
latin-1. `UnicodeDecodeError` ist ein `ValueError`; alle Leser fingen nur
`OSError`. Das Frontend stuerzte im Konstruktor ab, die Textkonsole
zeigte wieder den Login-Gruss.

### Die Abhilfe

* `fe/settings.py`: `_mister_ini_lesen()` mit `MISTER_INI_KODIERUNG =
  "latin-1"` an allen sieben Lesestellen; `_mister_ini_schreiben()`
  schreibt und liest zurueck in derselben Kodierung, die Sicherung ist
  eine Byte-Kopie. latin-1 ordnet jedem Byte ein Zeichen zu: Lesen
  scheitert nie, Lesen+Schreiben ist bitgenau, auch fuer UTF-8-Dateien.
  `errors="replace"` waere falsch gewesen - beim Zurueckschreiben stuende
  dann ein Ersatzzeichen in seiner Datei.
* `fe/ra_settings.py`: derselbe Fehler in schlimmer - gelesen mit
  `errors="replace"`, geschrieben als UTF-8. Ein Passwortzeichen ausserhalb
  von UTF-8 waere beim Umschalten eines RA-Schalters zu U+FFFD geworden.
  Jetzt latin-1 (`KODIERUNG`).
* `fe/scan.py`: `_autostart_has_cifs_entry()` liest user-startup.sh mit
  `errors="replace"` (nur lesend).

### Pruefungen

Neu `tools/test_umlaut_in_ini.py`: beide Kodierungen, alle Leser, Byte-
Vergleich nach dem Schreiben, Sicherung, Passwort in latin-1 und UTF-8,
cifs-Erkennung, Gegenprobe. Verfaelscht (Kodierung zurueck auf UTF-8 in
settings und ra_settings, Sicherung wieder als Text, cifs ohne replace) -
jedes Mal rot.

## Nachtrag Build 340 - zwei Namen entfernt

**Stand:** 21.11.2026, `Dragend_Build_340.zip` (build_id
`2026-11-21-340`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Nutzerwunsch: ein Mitwirkender "sollte noch komplett raus", und der alte
Name des Zufalls-Zocks soll "nirgends mehr auftauchen oder durch
Zufalls-Zock ersetzen". Die Namen stehen auch hier nicht.

### Was weg ist

* Bootlogo (Datei, `BOOT_LOGOS`, Menue), Mitwirkenden-Eintrag, alle
  Nennungen in READMEs, Handbuechern, Changelogs, Archiv,
  Entwicklungshistorie, Notizen, Stream-Admin, Kommentaren und Tests.
* Die Beispiel-CSV des Zufalls-Zocks (eine Bewertungstabelle mit seinen
  Videos). Die CSV-Anreicherung selbst bleibt als optionale Datei
  `zufallszock_games.csv`.
* Im Code heisst alles `zufallszock`: `mister_zufallszock.py`,
  `sysart/ZUFALLSZOCK.art`, `zufallszock_title`, `sys_zufallszock_action`,
  Art `zufallszock_draw`. Ersetzt per Wortgrenze (nur ganze Kuerzel,
  `gewonnen` und Co. blieben unberuehrt), danach von Hand nachgelesen.

### Was auf der Karte erhalten bleibt

* `mister_zufallszock.alte_dateien_umziehen()` (aus `configure()`):
  gespielt-Liste, CSV, Aliase, Katalog-Cache werden einmal umbenannt; ist
  die neue Datei schon da, bleibt die alte unberuehrt.
* `fe/hauptseite.laden()`: das alte Kuerzel in "ausgeblendet" und
  "Reihenfolge" wird auf `zufallszock_title` gelegt.
* Eine gespeicherte Bootlogo-Wahl des entfernten Logos ist ein unbekanntes
  Wort und faellt auf Dragend zurueck.
* Die drei Installer entfernen die alten mitgelieferten Dateien (alter
  Sysart-Name, altes Modul samt .pyc, Beispieldateien, das Logo). Die
  Namen sind dort - wie im Code - nur zusammengesetzt.

### PDFs

Einsteiger-Anleitung und Funktionsliste neu erzeugt. Die SNES-Tracker-
Anleitung hat keine Quelle im Repository (ReportLab); dort wurde nur die
Titelzeile im Inhaltsstrom ersetzt und neu zentriert (qpdf).

### Pruefungen

Neu `tools/test_namen_entfernt.py`: alle Textdateien, Dateinamen, PDFs
(pdftotext), Installer-Aufraeumen in einem Temp-Ordner, Umzug der
gespielt-Liste mit Gegenprobe, altes Hauptseiten-Kuerzel.
`tools/test_bootlogo_wahl.py` neu gefasst (zwei Logos, vier Stufen, alte
Wahl -> Vorgabe).

## Nachtrag Build 341 - das erste Einlesen ueber ein NAS

**Stand:** 21.11.2026, `Dragend_Build_341.zip` (build_id
`2026-11-21-341`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Rueckmeldung eines NAS-Nutzers ueber den Nutzer: die erste Einrichtung
dauert sehr lange. Keine Messung von ihm - die Ursachen sind aus dem
Code gelesen, und die neue Logzeile soll beim naechsten Mal zeigen, wo
die Zeit bleibt.

### Gleichzeitig statt nacheinander

`_scan_games_disk()`: je System ein Auftrag (`_system_einlesen()`),
`ThreadPoolExecutor` mit `SCAN_FAEDEN_NETZ` = 6 bei eingehaengter
Netzfreigabe, sonst `SCAN_FAEDEN_LOKAL` = 2. Die Zeit ueber das Netz ist
fast reines Warten; waehrend ein Faden in `os.scandir()` oder beim Zip
wartet, ist die GIL frei. Ergebnisse nach Auftragsnummer (die Reihenfolge
der Kategorien bleibt), `progress_cb` nur im aufrufenden Faden (Zeichnen
nie aus einem Arbeitsfaden), Fehler kosten nur ihr System. Mit 20 ms
kuenstlicher Wartezeit je Ordner im Test: 978 ms gegen 247 ms.

### Zips einmal

`_zip_namen()`: je Zip (Pfad -> (Groesse, mtime_ns), Namen) in
`zip_index_cache.pkl`. Passt das Merkmal, wird das Archiv nicht geoeffnet
- eine Abfrage (`os.stat`) statt Oeffnen, Ende suchen, Verzeichnis lesen.
`zip_index_speichern()` nach jedem Einlesen; nur nach einem
vollstaendigen fliegt Ungesehenes raus.

### Log

`Einlesen: <SYS> - N Eintraege, X ms` je System, dazu
`Einlesen: N Systeme in X ms (F Faeden)`.

### Pruefungen

Neu `tools/test_nas_einlesen.py`. Verfaelscht (Zip-Treffer aus, Ergebnis
nach Fertigwerden einsortiert, nur ein Faden, Faedenzahl ohne Netzpruefung)
- jedes Mal rot.

## Nachtrag Build 342 - die Weihnachts-Deko

**Stand:** 22.11.2026, `Dragend_Build_342.zip` (build_id
`2026-11-22-342`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Nutzerwunsch nach zwei Runden Beispielbildern: "das ist gut bitte so
machen, wer es nicht will sollte es in system mit schalter an und
ausschalten koennen". Dazu die Einsteiger-Anleitung auf Englisch und
Abschnitt P aus Bench 24.

### Was gezeichnet wird (fe/weihnachten.py)

- **Schnee:** `Schnee` - 55 Flocken auf HDMI (rund in drei Tiefen, ein
  Viertel der nahen als Kristall), 28 auf der Roehre (Pixel-Schnee).
  Jede Flocke merkt sich beim Zeichnen ihren Untergrund; `wischen()`
  schreibt ihn zurueck, aber NUR dort, wo noch genau die Flocke steht -
  was Laufschrift, Uhr oder Equalizer in derselben Runde uebermalt
  haben, bleibt. Geflippt werden alte und neue Rechtecke in einem
  `flip_rechtecke(..., skip_vsync=True)`: die Bedingung des Rechteck-Flips
  (ausserhalb der Rechtecke Puffer = Schirm) bleibt erfuellt, und die
  Leerlaufrunde wartet nicht bis zu 16 ms auf den Bildwechsel.
- **Muetze und Lichterkette:** Bilder mit Deckkraft, vorgerechnet von
  `PC-Tools/weihnacht_bilder.py` (Pillow, vierfach ueberabgetastet, die
  Zeichnung aus den freigegebenen Beispielen) nach
  `fe/weihnacht_bilder.py` - als Modul, weil fe/*.py auf jedem Weg
  installiert wird, ein neuer Bildordner dagegen vier Skripte braeuchte.
  Gemischt wird ohne Punktschleife: je Deckkraftstufe ein
  `bytes.translate()` und ein Und mit einer Maske auf grossen
  Ganzzahlen, 16 Stufen, kein Ueberlauf ins Nachbarbyte (Byte-Summe
  hoechstens 255). Punkt fuer Punkt gegen die Formel geprueft.
- **Zweimal malen:** der Titel wird beim schnellen Teil-Neuaufbau neu
  geschrieben, aber nur in seinen Zeichenzellen. `malen()` merkt sich
  das zuletzt Geschriebene und seinen Untergrund: unveraenderte Punkte
  bekommen den alten Untergrund, veraenderte gelten als neu - sonst
  dunkeln die weichen Raender mit jedem Schritt nach. Dazu ein kleiner
  Zwischenspeicher "Untergrund -> Ergebnis": im Normalfall kostet die
  Muetze beim Scrollen nichts Messbares.
- **Lichterkette:** nur im Rand ueber dem Titel (`kette_plan()`), die
  Birnen samt Lichthof enden darueber - der Teil-Neuaufbau der Kopfzeile
  faengt erst bei oy an und schneidet nichts an. Bei weniger als 8
  Punkten Rand keine Kette.

### Wann (frontend.py)

- `_schnee_tick()` als LETZTES in der Leerlaufrunde von next_action().
  Nur Seite 0/1, kein Fenster, keine Navigation, kein Attract, keine
  Meldung, 0,6 s nach der letzten Taste.
- `_schnee_weg()` vor `return act`, vor der vorgemerkten Aktion, am
  Anfang von draw(), vor dem Nachzeichnen, vor Update-Fenstern und vor
  dem Attract-Modus. Wer zeichnet, zeichnet damit nie auf Schnee.
- `_weihnacht_pruefen()` einmal je Minute und nach dem Umschalten:
  setzt die UMLEITUNG (fe/translations.py) und benennt die Kategorie in
  self.cats an Ort und Stelle um (`_zufallszock_umbenennen()`), ohne
  build_categories() - das wuerde einen Scan anstossen und den Nutzer
  aus dem Menue werfen.
- `kopf_deko()` direkt nach dem Titel in `_draw_page_cats_impl()` (im
  schnellen Weg nur die Muetze) und in `_kat_kopf()` (die anderen fuenf
  Ansichten, dort immer nach fb.clear()).
- `--bench` setzt `WEIHNACHT.ERZWUNGEN = False`, ebenso
  `tools/_harness.py` - im Dezember misst und vergleicht alles wie im
  Juni. Von aussen geht auch `DRAGEND_WEIHNACHTEN=aus/an`.

### Wichtel-Zock

`t()` schaut in `UMLEITUNG` (ausserhalb der Zeit leer: ein dict.get
mehr). `alle_fassungen()` liefert alle Texte eines Schluessels ueber
Sprachen und Jahreszeiten - fe/hauptseite.py (Reihenfolge, Ausblenden)
und fe/art.py (Sysart) erkennen damit beide Namen.

### Bench P: auch das Lesen in Happen

Laengster Happen in Bench 24: Genesis 450,8 ms bei 2229 Eintraegen,
MegaCD 337,8 ms bei 491. Das Eintragen war schon in Happen (Build 321);
uebrig war das eine `os.listdir()` davor. `_ordner_namen()` in
fe/art.py liest ueber `os.scandir()` und ruft alle `LESE_HAPPEN` = 256
Eintraege zwischendurch() - genutzt von `_art_index()` und
`_docs_index()`. Ohne zwischendurch genau `os.listdir()`. Ob es auf dem
Geraet reicht, zeigt der naechste Bench in Abschnitt P.

Abschnitt K (Galerie/Coverflow, Aussparung 0 von 20) ist ein
Messabschnitt mit Gewinn unter 1 ms je Schritt - nicht angefasst.

### Einsteiger-Anleitung auf Englisch

`docs/einsteiger_source_en.html` -> `docs/Dragend_Beginners_EN.pdf`,
dieselben elf Seiten, Menuenamen aus den englischen Uebersetzungen.
Beide Anleitungen nennen die Weihnachts-Deko und Wichtel-Zock.

### Altlasten aus Build 340

Sechs in Build 340 umbenannte bzw. geloeschte Dateien lagen noch im
Repo - ein ZIP kann nichts loeschen, und `git add -A` sieht eine Datei,
die im Arbeitsordner liegen bleibt, nicht als geloescht. Die genaue
`git rm`-Zeile steht in der Antwort zu diesem Build (die alten Namen
duerfen im Repo nicht mehr vorkommen, siehe
`tools/test_namen_entfernt.py`). Der Test hatte sie nicht gefunden,
weil er `git ls-files` fragt und in der Arbeitskopie, in der Build 340
entstand, die Dateien schon entfernt waren.

### Pad-Zittern

Nicht gebaut, nur eingeordnet: das sind die Analogsticks, die um die
Mitte herum kleine Werte melden. Seit Build 321 kostet das keinen
Tastendruck mehr. Eine Totzone im Kernel (EVIOCSABS fuzz/flat) wuerde
auch im Spiel gelten - deshalb nicht.

### Pruefungen

Neu `tools/test_weihnachten.py` (Zeitraum, Schalter, Mischen gegen die
Formel, wiederholbares Malen, Kette ueber dem Titel, Schnee raeumt sich
weg - auch bei Uebermalung, Puffer = Schirm im echten Frontend, alle
sechs Ansichten, schneller Weg bitgleich, Wichtel-Zock hin und zurueck,
Menue, Bench). Test 10 in `tools/test_warmlauf_unterbrechbar.py`.
`tools/test_kategorie_warmlauf.py` zaehlt jetzt auch os.scandir() als
Verzeichnisdurchlauf.

## Nachtrag Build 343 - gemessen statt behauptet

**Stand:** 22.11.2026, `Dragend_Build_343.zip` (build_id
`2026-11-22-343`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Anlass: ein Vergleich mit einem anderen Frontend, den der Nutzer
vorgelegt hat. Bei Dragend stand dort "kein belastbarer Messwert" -
beim Speicher, bei der Rueckkehr aus einem Core und beim Oeffnen eines
grossen Ordners. Zwei davon konnte der Bench bisher wirklich nicht.

### fe/messwerte.py

- `speicher()`: VmRSS (belegt), VmHWM (Spitze), RssAnon (eigene Daten)
  aus `/proc/self/status`; `system_speicher()` aus `/proc/meminfo`.
  Ohne Linux ein leeres dict, nie ein Fehler.
- `rueckkehr_merken()` / `rueckkehr_laden()`:
  `/media/fat/frontend/rueckkehr_zeiten.json`, die letzten 20, geschrieben
  ueber `.tmp` + `os.replace()`. Kaputte Datei oder fremde Eintraege ->
  leere Liste bzw. weg.
- `rueckkehr_zeile()`: die Logzeile, an einer Stelle fuer Log und Bench.

### Die Rueckkehr wird im echten Betrieb gemessen

Der Bench kann keinen Core starten, ohne sich selbst zu beenden - also
misst `run_core()` jede echte Rueckkehr (`_rueckkehr_merken()`):

    gesamt      Menue erkannt -> erstes Bild
    nacharbeit  OBS, RA-Waechter, Spielzeit/Tagebuch speichern
    pause       die feste Sekunde (time.sleep(1.0), UNVERAENDERT)
    listen      Musik, Weiterspielen/Zuletzt gespielt, Overlay
    konsole     back_to_frontend() ohne das Zeichnen
    zeichnen    das erste Bild (back_to_frontend() misst es selbst)

Dazu `ab_ausstieg_ms` bei Pad-Kombination/F1 (ab dem Druck) und
`speicher_im_core_kb` (gemessen, sobald der Core laeuft). Ein Fehler in
der Messung wird geschluckt und ins Log geschrieben - die Rueckkehr
selbst darf nie daran haengen.

Die feste Sekunde ist bewusst NICHT angefasst: sie hat keinen Kommentar,
und ohne Messung waere jede Aenderung geraten. Abschnitt S zeigt jetzt,
welchen Anteil sie hat; dann wird entschieden.

### Bench 25

- **R Kategorie oeffnen:** die groesste Liste direkt in einer Kategorie
  (`_groesste_kategorie()`), Seite 0 -> 1 und erstes Bild in der
  eingestellten Ansicht: erstes Mal, Liste neu aufbereitet (Median von
  3), alles warm (Median von 3). Seite, Kategorie, Pfad und Auswahl
  werden danach wiederhergestellt.
- **S Rueckkehr aus dem Core:** aus der Datei - Median und laengste je
  Abschnitt, Zeit ab der Ausstiegs-Taste, die letzten fuenf. Ohne
  Messung steht dort, was zu tun ist.
- **T Speicher:** beim Start des Bench (vor Abschnitt A gemessen),
  jetzt (ganz am Ende, deshalb laeuft T als letztes), Spitze, Linux
  gesamt/frei, waehrend eines Spiels (aus der Rueckkehr-Datei).

### README

"Gemessen auf dem MiSTer" in README.md und README_EN.md mit den Zahlen
aus Bench 24 (Build 341, 41 401 Spiele): erstes Bild 0,73 s (davon
0,47 s Warten auf MiSTer), Kategorien bereit 1,87 s, Scrollschritte je
Ansicht (Median aus Abschnitt J), volles Bild der Spieleliste. Speicher
und Rueckkehr kommen dazu, sobald Bench 25 vom Geraet vorliegt.

### Pruefungen

Neu `tools/test_messwerte.py`: Lesen mit Beispieldateien, die
Rueckkehr-Datei (Obergrenze, keine .tmp-Reste, kaputt, fremd), ein
echter `run_core()`-Durchlauf mit nachgestelltem Core (Abschnitte
ergeben die Gesamtzeit, Pause 1000 ms, erstes Bild 80 ms, Zeit ab der
Taste, Logzeile), eine Messung, die schiefgeht, und die Bench-Abschnitte
R, S, T.

## Nachtrag Build 344 - schneller zurueck, schlanker im Spiel

**Stand:** 22.11.2026, `Dragend_Build_344.zip` (build_id
`2026-11-22-344`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Grundlage ist Bench 25 vom Geraet des Nutzers (Build 343):

    S  Menue erkannt -> erstes Bild   2032 ms
         Nacharbeit                    194
         feste Pause                  1000
         Musik, Listen, Overlay         92
         Bildschirm uebernehmen        614   (0,1 + F9 0,1 + Frist 0,4)
         erstes Bild zeichnen          131
       Ausstiegs-Taste -> Bild        2637
    T  belegt nach dem Start 72 MB, waehrend eines Spiels 131 MB,
       Spitze 228 MB, Linux gesamt 491 MB
    P  laengster Happen N64 581,8 ms bei 836 Eintraegen

### Rueckkehr

- **Die Pause zaehlt ab dem Menue** (`RUECKKEHR_PAUSE` = 1.0). Vorher
  stand sie HINTER der Nacharbeit; jetzt laufen Spielzeit, OBS, RA und
  `_sync_recent_category()` in ihr, und es wird nur der Rest
  abgewartet. Musik und F9 kommen weiter fruehestens eine Sekunde nach
  dem erkannten Menue - wofuer MiSTer sie braucht, steht nirgends, also
  bleibt sie.
- **Vorzeichnen in der F9-Frist** (`back_to_frontend(vorzeichnen=True)`,
  nur fuer die Rueckkehr aus einem Core): F9 raus, `refresh_geometry()`,
  `_vorzeichnen()` zeichnet mit an der Instanz stillgelegten
  `flip`/`flip_rows`/`flip_rechtecke` in den Puffer, dann der Rest der
  Frist, Konsole, Pad holen, EIN `fb.flip()`. Hat sich die Bildgroesse
  nach der Frist geaendert oder ging das Zeichnen schief, wird normal
  gezeichnet. Dasselbe Muster wie der Start seit Build 292; was sich
  nicht verschiebt, sind Konsole, Pad und das sichtbare Bild - alle
  weiter hinter der vollen Frist.
- **Menue schneller bemerkt:** `KERN_PRUEF_TAKT` = 0,2 s in
  `wait_game_exit()` (vorher 0,7 s; die Schleife wacht ohnehin alle
  0,2 s per select auf), nach der Ausstiegs-Taste alle 0,1 s statt
  0,3 s.

Erwartung, nicht Messung: rund 0,4 s weniger ab dem erkannten Menue,
beim Ausstieg uebers OSD im Mittel weitere 0,25 s fuers Bemerken.
Abschnitt S zeigt es beim naechsten Bench (neu: "darin vorgezeichnet").

### Speicher im Spiel

`ArtCache.fuer_spiel_freigeben()` direkt nach `launch_core()`: die
Originale mit Bild gehen ganz ("kein Cover"-Eintraege bleiben - sie
ersparen beim Zurueckkommen den Blick auf die Karte), von den fertigen
Miniaturen bleiben die juengsten bis `SPIEL_BEHALTEN` = 16 MB (die
Seite, auf die man zurueckkommt), die juengste immer. Danach
`malloc_trim(0)` (fe/messwerte.py, `speicher_zurueckgeben()`), damit
Linux den Speicher auch zurueckbekommt. Logzeile `SPIEL: Cover-Speicher
freigegeben (x MB), belegt a -> b MB`. Fehler werden nur geloggt.

### Bench 26, Abschnitt P

- Wartet vorher den Vorarbeit-Faden ab (bis 15 s) und nennt die
  anderen laufenden Faeden - sonst misst P, wer die GIL hat.
- `_FsUhr` stoppt `os.listdir`, `os.stat` (darueber exists/isdir),
  `os.lstat`, das Oeffnen eines `os.scandir` und jeden Schritt durch
  ihn - NUR im eigenen Faden - und bucht sie auf den laufenden Happen.
- "2b": die drei laengsten Happen mit Dateisystem-Anteil, Zahl der
  Aufrufe, dem Rest (Python oder Warten auf die GIL), wo der Happen
  endete und den drei langsamsten Aufrufen samt Pfad.

### README

"Gemessen auf dem MiSTer" um Kategorie oeffnen (99 ms), Rueckkehr
(2,0 s / 2,6 s) und Speicher (72 / 131 MB) aus Bench 25 ergaenzt, mit
dem Hinweis, dass Build 344 beides angeht.

### Pruefungen

`tools/test_messwerte.py` erweitert: Pause ab dem Menue (300 ms
Nacharbeit + 700 ms Rest), Reihenfolge F9 -> vorzeichnen -> Pad, der
Schirm bleibt beim Vorzeichnen unberuehrt, danach Bild = Puffer, Flips
wieder frei, Rueckfall beim Fehler, das Freigeben (Originale, "kein
Cover", Budget, juengste immer), Fehler halten das Spiel nicht auf,
Pruef-Takte, `_FsUhr` nur im eigenen Faden und os danach wieder frei.

Angepasst: `tools/test_startweg.py` erlaubt jetzt genau ZWEI Aufrufer
von `enter_console_mode(nachlauf=False)` (Start und Rueckkehr) und prueft
fuer die Rueckkehr dieselbe Zusage wie fuer den Start - Restfrist vor
Konsole, Pad und sichtbarem Bild. `tools/test_konsole_wache.py` sucht
den Nachfass-Termin in der ganzen Funktion statt in den ersten 1400
Zeichen.

## Nachtrag Build 345 - die Vorfuehrung

**Stand:** 22.11.2026, `Dragend_Build_345.zip` (build_id
`2026-11-22-345`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

`--show` und `--demo` sind zusammengefuehrt: eine Praesentation in sechs
Kapiteln, neu in `frontend/fe/vorfuehrung.py`.

### Ablauf

25 Schritte, Praesentationsseiten (`Seite`) im Wechsel mit
Live-Stationen auf den echten Bildschirmen (die Stationen aus
`fe/demo.py`):

    01 Willkommen
    02 Deine Spielesammlung      Hauptliste, Liste, Suche, Kontextmenue,
                                 Zufalls-Zock
    03 Gestaltung und Einst.     alle Schemata, Raster/Galerie, Anzeige,
                                 Hilfe
    04 Wie schnell ist Dragend?  Messung, dann die Ergebnisseite
    05 Dein Dragend              Trophaeenraum, Meilensteine, Top 10,
                                 Jahresrueckblick, Tagebuch
    06 Das Ergebnis              Zusammenfassung und Schlusssatz

Der Fortschrittsbalken (ein Segment je Kapitel) steht nur auf den
Seiten. Die Leinwand skaliert mit der Hoehe (`H // 360`, 1 bis 3); bei
weniger als 640 Pixeln Breite bleiben Titel klein und lange Schluessel
bekommen eine eigene Zeile.

### Geschwindigkeit - gemessen, nicht benotet

`tempo_messen()` stellt nacheinander Haupt- und Listenseite in jede
Ansicht, zeichnet je 12 Schritte und misst die Millisekunden pro
Schritt. Daraus mit denselben Funktionen wie die echte Bedienung
(`inp._tempo_anwenden`, `inp._sprung_merken`): moegliche Schritte pro
Sekunde und Zeilen pro Sekunde beim Halten. Keine 60-Hz- oder
16,7-ms-Note (der Test prueft Seiten und Textbericht). Seite, Kategorie, Position und
Navigationspfad stehen danach wie vorher. `--show` nutzt dieselbe
Messung fuer den Textbericht und gibt sie an die Vorfuehrung weiter
(`SHOW.LETZTE_MESSUNG`).

### Einstellungen und Schemata

`GRUPPEN` ordnet jede Menue-Aktion genau EINER von sechs Gruppen zu
(Darstellung, Navigation, Spielebibliothek, Performance, Bedienung,
System); `tools/test_vorfuehrung.py` scheitert, sobald eine neue Aktion
keine Gruppe hat. Die Seite zaehlt aus dem echten Systemmenue und zeigt
die aktuellen Werte. Die Schema-Vorschau zeigt nur freigeschaltete
Schemata als Mini-Oberflaeche (Geheimes wird nur gezaehlt), das aktive
markiert. Die Live-Station wendet Schemata mit `apply_theme()` an, ohne
zu speichern, und stellt das eigene danach wieder her (Zeilen-Caches
werden geleert).

### Tasten

rechts/A weiter, links/B zurueck (auf Seite 1: Ende), hoch/runter
blaettern, Select von vorn, Esc oder B 0,9 s halten (`EVIOCGKEY` am
Geraet) beendet. Die erste Taste schaltet von Automatik auf
Handbetrieb. Wirft die Eingabe einen Fehler, wird sie nicht weiter
gefragt und die Vorfuehrung laeuft von selbst zu Ende - `fe.inp` wird
dabei NICHT angefasst.

### Nichts auf der Karte

`SitzungUnberuehrt` legt waehrend der Vorfuehrung UND waehrend jeder
Messung (also auch der von `--show`) `ansicht_benutzt_merken` still -
genau den Namen, den `ansicht_setzen()` aufruft (seine
`__globals__`, auf dem Geraet `__main__`) - und stellt danach die
Ansichten je Kategorie und die Hauptansicht zurueck. Farbschema, Seite,
Position und Scrollstand stehen danach ebenfalls wie vorher. Fehler landen im Log
(`Vorfuehrung:` mit Traceback), das Frontend zeichnet danach neu.

### Einstieg

System -> Info -> Vorfuehrung (kind `vorfuehrung`, Uebersetzung
`sys_vorfuehrung`). `--show`: Textbericht wie bisher, dann die
Vorfuehrung. `--demo`: die Vorfuehrung. `fe/demo.py` merkt sich in
`LETZTE_TASTE`, welche Taste eine Station abgebrochen hat.

### Pruefungen

`tools/test_vorfuehrung.py` neu: jede Aktion in genau einer Gruppe,
Gruppen aus dem echten Menue, alle Seiten in vier Aufloesungen
(1920x1080 bis 320x240, schmal nichts abgeschnitten), die Messung (ehrlich,
abbrechbar, Zustand danach wie vorher), die Tasten, ein ganzer
Durchlauf ohne Taste (nichts geschrieben, alles wie vorher), mit
Tasten, klemmende Eingabe, nur freigeschaltete Schemata, Menue und
Startoptionen, der Einstieg aus dem Frontend (ein Fehler darin wird
gefangen). Die Messung wird auf Stufe 3x geprueft, damit "gehalten"
sich von der blossen Untergrenze unterscheidet; der Durchlauf ohne
Taste beginnt mit leerer Merkdatei, damit jeder Eintrag auffiele. `tools/test_show.py` und `tools/test_demo.py` auf den
neuen Einstieg angepasst. `tools/test_zeigerspeicher.py`: die Schleife
ueber die Ansichten steht jetzt in `fe/vorfuehrung.py` (genau eine, ueber
`BENCH.ansichten_der_seite()`, gesetzt nur ueber
`BENCH.ansicht_einstellen()`); `fe/show.py` ruft `tempo_messen()`.
Die Messung setzt die Sprungweite der echten Eingabe
(`_sprung_je_akt`) nach dem Ablesen zurueck.

## Nachtrag Build 346 - eigene Wertungen im Heft-Stil

**Stand:** 22.11.2026, `Dragend_Build_346.zip` (build_id
`2026-11-22-346`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Nutzerwunsch: Spiele bewerten wie frueher im Heft - Spielspass in
Prozent, Kategorien je Geraet, Stempel, Schnelleingabe mit Vorschlag,
Testarchiv je System. Und: "Das ganze muss aber an und abschaltbar
sein".

### fe/wertungen.py (neu)

- **Schalter** als Flag-Dateien unter `/media/fat/frontend`:
  `wertungen_an` (Hauptschalter, fehlt = AUS = Vorgabe nach einem
  Update), `wertung_fragen_aus`, `wertung_fragen_ab` (5/10/20 Minuten),
  `wertung_liste_aus`, `wertung_nur_spielspass`, `wertung_stempel_aus`.
  Gelesen einmal, gemerkt bis zum eigenen Umschalten.
- **Datei** `/media/fat/frontend/bewertungen.json`, Schluessel
  `System|Name` (Arcade: `ARCADE|Name`). Geschrieben ueber `.tmp` und
  `os.replace()`; eine unlesbare Datei wird vor dem naechsten Schreiben
  als `.kaputt` beiseitegelegt. Je Eintrag: Spielspass, die
  Kategorien, Schwierigkeit, Spieler, Datum, kind/arg zum Starten,
  Verlauf (ein Punkt je geaendertem Spielspass, hoechstens 20). Bei
  AUS liest keine Abfrage die Datei.
- **Kategorien je Geraet:** Konsole Grafik/Sound/Steuerung, Computer
  (Kernordner `_Computer`) Grafik/Musik/Soundeffekte, Arcade (`.mra`)
  Grafik/Sound/"Nur noch ein Credit". Spielspass ist kein Durchschnitt.
- **Stempel:** Hit ab 85, Klassiker ab 90 und 10 Stunden, Gurke unter
  30. **Vorschlag:** 85 ab 10 h, 80 ab 3 h oder 10 Starts, 75 ab 1 h
  oder 5 Starts, sonst 70.
- **Testarchiv:** ein Ordner "Alle Hits" und einer je System, Namen
  OHNE Zahl (wer darin steht und weiter bewertet, landet nicht in einem
  umbenannten Ordner), darin nach Spielspass sortiert (die Liste
  sortiert nur Ordner nach Namen). Nur Eintraege mit kind/arg.

### Frontend

- **Rueckkehr-Leiste** ganz am Ende von `run_core()`, nach der
  RA-Bilanz: nur bei EIN und "fragen", ab der Mindestspielzeit, nur
  unbewertet und nur fuer ein Spiel aus der Liste (kind/arg aus
  `load_recent()` bzw. dem `.mra`-Pfad - Gimmick und AmigaVision als
  Ganzes werden nicht gefragt). Links/Rechts in 5er-Schritten, A
  speichert, B oder 6 s ohne Taste = spaeter, Select oeffnet den
  Kasten, jede andere Taste geht ueber `_vorgemerkte_aktion` an die
  Hauptschleife. Passt die Bedienung nicht neben den Wert (Roehre),
  bekommt sie eine dritte Zeile. Fehler werden nur geloggt.
- **Wertungskasten** ueber Kontextmenue `Bewerten...` (nur bei EIN,
  nur bei Spiel oder `.mra`): Hoch/Runter, Links/Rechts, Select leert,
  A speichert, B bricht ab, "Wertung loeschen" bei vorhandener Wertung.
  Feste Ampelfarben fuer die Balken.
- **Liste:** `_zeilen_praefix()` setzt "91% " vor den Namen (abschaltbar).
- **Steckbrief:** Wertung, Einzelwerte, Stempel unter "Markiert".
- **Kategorie Testarchiv** vor dem Zufalls-Zock;
  `_sync_testarchiv_category()` nach jedem Speichern/Umschalten
  (Auswahl bleibt, verschwundener Ordner -> zurueck zum letzten
  vorhandenen, bei AUS verschwindet sie).
- **Systemmenue** Statistiken & Erfolge: bei AUS nur der Hauptschalter,
  bei EIN alle sechs (`WERTUNG_SCHALTER`). Die Vorfuehrung ordnet sie
  der Spielebibliothek zu.
- **Einrichtung:** neuer Schritt 6 "Wertungen" (Ja/Nein), jetzt 8
  Schritte.

### Pruefungen

`tools/test_wertungen.py` neu: AUS ist Vorgabe und dann ist nichts da
(Datei nie gelesen), Schalter und Menue, Kategorien/Stempel/Vorschlag,
Datei (tmp, Verlauf, Loeschen, kaputt), Testarchiv, Vorzeichen und
Kategorie im Frontend, Leiste (Schwelle, schon bewertet, A, B, andere
Taste, ohne Taste, Select, Gimmick, Arcade, Fehler), Kasten (Zeilen,
Aendern, Leeren, Speichern, Abbrechen, Loeschen, Grenzen, zwei
Aufloesungen), Kontextmenue, Steckbrief, Einbau in run_core und
Einrichtung, Uebersetzungen. `tools/_harness.py` lenkt die Wertungen
in einen Temp-Ordner (AUS). `tools/test_kontextmenue.py`: Punkt
"Bewerten..." nur bei EIN und nur bei Spielen; "bewerten" hat einen
eigenen Zweig. `tools/test_spiel_info.py`: "info_wertung_wert" darf
genau einen Platzhalter haben (das Prozentzeichen ist verdoppelt). Der
Steckbrief holt die Beschriftungen ueber `_wertung_name()` und
`_wertung_stempel_name()`, damit der Schluessel-Abgleich des Tests
keine halben Namen findet.

## Nachtrag Build 347 - Wertungen Stufe 2 und die leeren Bildordner

**Stand:** 23.11.2026, `Dragend_Build_347.zip` (build_id
`2026-11-23-347`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8). Bench-Fassung 27.

### Wertungen, zweite Stufe (fe/wertungen.py, frontend.py)

- **Kurzfazit:** `FAZITE` (7 feste Saetze), Zeile `fazit` im Kasten
  hinter Schwierigkeit und Spieler (nur mit Kategorien).
- **Zweitmeinung:** Schalter `wertung_zweitmeinung` (Vorgabe AUS),
  Zeilen `zweit` (Prozent) und `zweit_fazit`; das Fazit der
  Zweitmeinung wird nur mit einem Wert gespeichert. Steckbrief:
  Zweitmeinung und Schnitt.
- **Damals - heute:** `damals_heute()` aus dem Verlauf (erste gegen
  letzte Wertung, nur bei Aenderung). Kasten: neben dem System mit
  Daten, Steckbrief kurz.
- **Monatsheft:** `monatsheft(jahr, monat)` - neu (erste Wertung im
  Monat), nachgetestet, Spiel des Monats, Hits, Gurke, Charts (die
  besten 5 bis Monatsende); `monate()` juengster zuerst.
  `monatsheft_bildschirm()`: Links aelter, Rechts neuer, jede andere
  Taste zurueck. Schalter `wertung_heft_aus` (Vorgabe AN), Menuepunkt
  nur bei AN.
- **CSV:** `csv_zeilen()` / `csv_schreiben()` nach
  `/media/fat/frontend/bewertungen.csv`, Semikolon, `utf-8-sig`, ueber
  `.tmp`. Kopf aus den Uebersetzungen.
- **Kasten:** Zeilenhoehe nach dem Platz bis zum Hinweis (bis zu elf
  Zeilen auf 320x240), Stempel neben dem Titel, damals/heute neben dem
  System. `WERTUNG_PROZENT` / `WERTUNG_LISTEN` beschreiben die Zeilen.
- **Steckbrief:** je Kategorie eine eigene Zeile (zusammen wurden sie in
  der Spalte abgeschnitten).

### Die leeren Bildordner (fe/art.py)

Bench 26, Abschnitt P: Genesis 433,6 ms am Stueck, davon EIN `os.stat`
auf `/media/usb0/games/MegaDrive/Artwork` mit 402,3 ms - ein Ordner,
den es nicht gibt; MegaCD 230 ms fuer das Lesen des ROM-Ordners auf der
Suche nach Bildern darin.

- `_docs_index()` merkt fehlende (nur `ENOENT`/`ENOTDIR`, kein
  Lesefehler) und bilderlose Ordner mit einem **Zeugen**: fehlend ->
  Elternordner, bilderlos -> der Ordner selbst, jeweils mit dessen
  mtime. Datei `/media/fat/frontend/art_leer.json` (`LEER_MERKER_FILE`),
  ueber `.tmp`, hoechstens `LEER_MAX` = 2000 Eintraege, nur unter
  `LEER_NUR_UNTER` = `/media/`.
- Beim naechsten Bau: stimmt die mtime des Zeugen, kein Zugriff auf den
  Ordner; beobachtet (`_ordner_merken`) wird der Zeuge.
- **Windows/FAT** aendert die Ordnerzeit beim Hineinkopieren nicht.
  Deshalb `_leer_nachpruefen()` in einem Faden
  (`LEER_NACHPRUEFEN_NACH` = 20 s), ohne Sperre waehrend des Wartens auf
  das Dateisystem: hat ein uebersprungener Ordner doch Bilder, faellt
  der Merker und `artwork_geaendert()` meldet es einmal - danach baut
  `negativ_pruefen()` die Verzeichnisse neu wie bei jeder Aenderung.
- **Spieleliste neu einlesen** ruft `leere_bildordner_vergessen()` -
  importiert aus fe.art, nicht ueber `ART` (die Instanz).
- **Bench 27**, Abschnitt P: gemerkte leere Bildordner und wie viele in
  dieser Sitzung uebersprungen wurden.

### Pruefungen

`tools/test_leere_bildordner.py` neu (Merken mit Zeugen, kein Zugriff
beim naechsten Start, Ordner entsteht, Windows/FAT ueber den Faden,
Lesefehler, LEER_NUR_UNTER, Vergessen, kaputte Datei, Einbau).
`tools/test_wertungen.py` um Test 10 erweitert, Zeilen und Menue
angepasst. `tools/_harness.py` lenkt die neuen Schalter, die CSV und die
Merker-Datei um.

### Nutzermeldung waehrend des Baus: die Auswahl im Kasten

"wenn ich bewerte sehe ich nicht auf welcher bewertung ich gerade stehe"
- das Auswahlband war C_PANEL auf C_BG, in den meisten Schemata kaum zu
unterscheiden. Jetzt: Band in abgedunkelter Akzentfarbe ueber die ganze
Breite, links eine volle Markierung in C_ACCENT, Name und Wert der
markierten Zeile in C_TITLE.

## Nachtrag Build 348 - der Wertungskasten im Heft-Stil

**Stand:** 23.11.2026, `Dragend_Build_348.zip` (build_id
`2026-11-23-348`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Nach Build 347 hat der Nutzer aus drei gezeigten Entwuerfen gewaehlt:
"A mit C mit Cover bild" - der Testkasten (A) mit den Pegel-Segmenten
(C) und dem Cover.

- `_wertungskasten_zeichnen()` neu: Rahmen und Kopfband in
  `accent_for(syskey)` (Arcade: `C_ACCENT`), Name in Weiss, System
  rechts (passt es nicht, entfaellt es, statt den Namen zu kuerzen).
- Ab 640 Punkten Breite links das Cover (`_wertung_cover()`: ueber
  `_ansicht_cover()`, gemerkt nur, wenn eines da ist - ein noch
  verzoegertes wird beim naechsten Bild wieder gefragt; sonst
  `_kachel_platzhalter()`), darunter das Spielspass-Feld in der
  Ampelfarbe mit grosser Zahl; ist die Spielspass-Zeile gewaehlt, traegt
  das Feld einen weissen Rahmen.
- Rechts die Zeilen; Prozentzeilen mit `_wertung_segmente()`: 20
  Segmente (schmal 10), jedes in der Farbe SEINER Stufe (rot bis 49,
  gelb bis 79, gruen ab 80), aus in abgedunkelter Textfarbe.
- Unten rechts `_wertung_stempel_rahmen()`: doppelter roter Rahmen,
  zweizeilig; Mass aus `_wertung_stempel_mass()`. Daneben damals/heute
  (kurz, wenn der Platz fehlt).
- Unter 640 Breite: kein Cover, kein Feld; der Stempel als rote Schrift
  unten rechts. Die Zeilenhoehe richtet sich wie bisher nach dem Platz.

Pruefungen: `tools/test_wertungen.py` Test 11 - Segmentzahl und
-farben, Breite, Cover-Merker, Stempelmass, der Kasten in vier
Aufloesungen mit und ohne Cover und mit jeder Zeile markiert.

## Nachtrag Build 349 - "Old but Gold"

**Stand:** 23.11.2026, `Dragend_Build_349.zip` (build_id
`2026-11-23-349`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Nutzerwunsch: "Hat gut gealtert" klang komisch - gewaehlt aus den
Vorschlaegen: **"Old but Gold"** (in beiden Sprachen). Geaendert ist nur
der Text in `fe/translations.py`; der Schluessel `gut_gealtert` bleibt in
`WT.FAZITE` und in `bewertungen.json`, damit vorhandene Wertungen den
neuen Text zeigen, ohne dass die Datei angefasst wird.
`tools/test_wertungen.py` prueft Text und Schluessel.

## Nachtrag Build 350 - Heft-Tests von kultboy.com

**Stand:** 25.11.2026, `Dragend_Build_350.zip` (build_id
`2026-11-25-350`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Nutzerwunsch: zu einem Spiel die Tests aus den alten Magazinen zeigen,
mit der gescannten Heftseite - online, nur auf Knopfdruck, NICHT
speichern; merken darf Dragend nur, welche Kultboy-Seite zu welchem
Spiel gehoert. Keine Projektkennung beim Abruf, kein QR-Code.

### Der Aufbau der Seiten

Vom Nutzer im Browser gespeichert (11/2026) und in fe/kultboy.py
beschrieben: Suche `index.php?site=testb/testb&q=..&system=<Nr>`
(Ergebniszeilen `tr class="row2"/"row3"`, je Spiel ein Link
`/testbericht-uebersicht/<Nr>/` mit allen Namen durch `<br>`),
Uebersicht (je Test `tr bgcolor="#eee8aa"`: Heft, Art + Link
`index.php?site=t&id=<Nr>`, Grafik, Sound, Wertung oder EINE Zelle
`colspan=3`, System - mehrere Systeme durch `<br>`), Testseite (Heft im
Link `/magazin/<Nr>/`, der Scan als `background="/gfx/..."` einer
Tabellenzelle unter einem durchsichtigen testbericht.gif). Die Seiten
nennen windows-1252, kommen aber auch als UTF-8 - `_text()` nimmt UTF-8
und faellt auf cp1252 zurueck.

### fe/kultboy.py (neu)

- `SYSTEME`: Dragend-Systemschluessel -> Kultboy-Systemnummern (das
  erste fuer die Suche, alle fuer das Sortieren).
- `finden()`: Suche mit System, dann ohne, dann mit dem Namen vor
  `:`/` - `; Umlaute zusaetzlich in cp1252. `_guete()`: 3 gleich, 2
  gleich bis zum Doppelpunkt, 1 beginnt damit. Eindeutig ab 2 (oder ein
  einziger Treffer mit 1) -> `('treffer', nr)`, sonst `('auswahl',
  [(nr, name)])`, nichts -> `KultboyFehler('nichts')`.
- `holen()`: urllib, `ZEITLIMIT` = 8 s, hoechstens 6 MB, Fehler als
  `KultboyFehler` ('netz', 'zeit', 'seite'). User-Agent ohne Projektnamen
  (Wunsch des Nutzers).
- Merker `/media/fat/frontend/kultboy_zuordnung.json` - nur
  "System|Name" -> Nummer, ueber `.tmp`.
- Schalter `kultboy_an`, Vorgabe AUS: die robots.txt von kultboy.com
  schliesst Programme von `/gfx/` aus, wo die Scans liegen.

### Frontend

- Kontextmenue `Heft-Tests (Kultboy)` (nur bei AN, bei Spielen und
  .mra). `_kultboy_ablauf()`: Netzpruefung, gemerkte Nummer oder Suche
  (Auswahl einmal, dann gemerkt), Testliste (`tests_sortiert()`, eigenes
  System zuerst, `zeile()` mit der Wertung des eigenen Systems), Test ->
  Scans -> Betrachter. Ist eine gemerkte Seite nicht mehr lesbar, wird
  der Merker vergessen.
- `_kultboy_warten()`: jeder Abruf im Faden, ein eigener Bildschirm,
  B/Esc bricht ab (der Faden laeuft aus, sein Ergebnis wird verworfen),
  hoechstens 2 x ZEITLIMIT + 2 s.
- `_kultboy_betrachter()`: Zoomstufen `_kultboy_faktoren()` (passend =
  groesste ganze Vergroesserung oder verkleinert, dann 1:1, dann
  doppelt), Ausschnitt `_kultboy_ausschnitt()`, Steuerkreuz verschiebt
  (links/rechts blaettert, wenn nichts zu verschieben ist), Select
  naechste Seite, B zurueck. Bilder nur im Arbeitsspeicher, beim
  Verlassen geleert. Unten Heft, Seite, Zoom und die Quelle.
- Systemmenue Statistiken & Erfolge: `Heft-Tests von kultboy.com:
  AN/AUS`.

### Pruefungen

`tools/test_kultboy.py` neu - ohne Netz, mit nachgebauten Ausschnitten
der Seiten: Schalter und Menue, Lesen (Suche, Uebersicht mit allen
Sonderfaellen, Testseite), Finden (eindeutig, Auswahl, zweiter Versuch,
nichts), Merker, der ganze Ablauf im Frontend mit einem nachgebauten
Netz (Auswahl, Liste, Betrachter, zweites Mal ohne Suche, kaputte
gemerkte Seite, kein Netz, Zeitueberschreitung, nichts, Abbruch mit B),
Betrachter in zwei Aufloesungen (nichts auf die Karte geschrieben).
`tools/test_kontextmenue.py`: Eintrag nur bei AN und nur bei Spielen.
`tools/_harness.py` lenkt Schalter und Merker um. Der Betrachter gibt
nach 50 leeren Antworten der Eingabe auf, statt endlos neu zu zeichnen
(auf dem Geraet wird blockierend gefragt; beim Pruefen einer
Abwandlung hing genau dort ein Lauf).

## Nachtrag Build 351 - Die Zeitmaschine und GPL-3.0

**Stand:** 26.11.2026, `Dragend_Build_351.zip` (build_id
`2026-11-26-351`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 8).

Nutzerwunsch: "das ultimative Feature" - ein Jahr waehlen und die
Sammlung sehen, wie sie damals war; ein- und ausschaltbar, "Zurueck in
die Gegenwart" als eigener Punkt und auf B. Und ausdruecklich: "die
Performance, die wir jetzt haben, darf nicht darunter leiden". Dazu der
Wechsel der Lizenz von MIT auf GPL-3.0-or-later.

### fe/zeitmaschine.py (neu)

- Schalter `zeitmaschine_aus` (Merker fuers AUS), Vorgabe AN.
- `Verzeichnis`: `{jahr: [(syskey, label, kind, arg)]}`, `ohne` (Spiele
  ohne Jahr), `gesehen` (ein Spiel je System nur einmal, auch wenn es in
  mehreren Kategorien steht). `bereich()`, `zaehlen(jahr)` -> (bis,
  neu), `startjahr()` (meiste Neuerscheinungen, bei Gleichstand das
  fruehere).
- `eintraege(cats)`: nur Kategorien mit Systemschluessel, durch alle
  Unterordner; `anzahl()` zaehlt genau, was `bauen()` liest (fuer die
  Fortschrittsanzeige).
- `bauen(cats, meta_fn, mra_fn, bis, zwischendurch)`: Jahr ueber
  `fe.filter.jahr_zahl`, nur 1970 bis naechstes Jahr; Arcade nur `.mra`
  (ueber `mra_meta`), `.rbf`-Cores nicht; ein bekanntes Spiel liest die
  Spieldaten kein zweites Mal. Alle `HAPPEN` (300) Spiele ruft es
  `zwischendurch(n)`; False bricht ab (Rueckgabe None).
- `knoten(vz, jahr, ...)`: `oben` = "Zurueck in die Gegenwart", "Anderes
  Jahr ..."; `folge` = "Neu in <Jahr>", "Deine Wertungen"; dann je
  System ein Ordner (Name wie die Kategorie auf der Hauptseite), das
  Neueste zuerst. Wertungen bester zuerst, Arcade unter `ARCADE`.

### Frontend

- `_display_items()`: ein Knoten darf `folge` (Ordner zuerst in dieser
  Reihenfolge) und `oben` (Eintraege vor den Ordnern) tragen. Alle
  anderen Knoten haben beides nicht und bleiben unveraendert; gerechnet
  wird nur, wenn der Knoten-Cache fehlt.
- `build_categories()`: verwirft Verzeichnis und Reise und haengt die
  Kategorie mit EINEM Eintrag an (vor den Zufalls-Zock) - nur wenn
  eingeschaltet und mindestens eine System-Kategorie da ist.
- `_zm_reisen()`: `_zm_vorbereiten()` (einmal je Sitzung, Fortschritt
  alle 0,25 s, `read_action(timeout=0)` zwischen den Happen, B bricht ab
  und laesst alles wie es war), dann das Drehrad `_zm_waehlen()`
  (Links/Rechts 1, Hoch/Runter 10, geklemmt, A/B, gibt nach 50 leeren
  Antworten auf), dann `_zm_ersetzen(oeffnen=True)`. Ohne ein einziges
  Jahr: Hinweis statt Rad.
- Name auf der Reise `Zeitmaschine · <Jahr>`; `fe/hauptseite.schluessel()`
  liefert dafuer weiter `zm_cat` (neu in BESONDERE), Ausblenden und
  Ordnen gelten also auch auf der Reise.
- Zurueck in die Gegenwart: Eintrag `zeitmaschine_zurueck`, B auf der
  obersten Ebene der Zeitmaschine (`_go_back_or_confirm_quit`), in
  Unterordnern geht B wie immer eine Ebene hoch. Ausschalten und
  Neu-Einlesen beenden die Reise.
- Systemmenue Statistiken & Erfolge: `Zeitmaschine auf der Hauptseite:
  AN/AUS` (`zeitmaschine_an`), auch in der Vorfuehrung.

### Lizenz

- `LICENSE`: unveraenderter Text der GPL Version 3 (aus
  /usr/share/common-licenses/GPL-3). Gilt als GPL-3.0-or-later.
- `LICENSE_MIT_bis_Build_350.txt`: Erklaerung (de/en) und der alte
  MIT-Text mit dem alten Vermerk - fuer die Fassungen bis Build 350 und
  die bis dahin eingebrachten Beitraege.
- README (de/en), VORSCHAU, Handbuch, Manual und der Kopf von
  frontend.py nennen die GPL. `Scripts/MiSTer_RA.sh` (sage2050) behaelt
  seinen eigenen MIT-Vermerk.

### Pruefungen

`tools/test_zeitmaschine.py` neu: Schalter, Menue, Kategorie nur mit
Systemen; nichts gebaut und nichts gelesen beim Start, beim Zeichnen
und nach einem Neu-Aufbau; Verzeichnis (Datumsformen, unplausible
Jahre, doppelte Eintraege, Arcade, Happen, Abbruch, Fehler in den
Spieldaten); Knoten (oben/folge, Neuestes zuerst, nichts aus der
Zukunft, Wertungen mit Arcade); Drehrad (+-1, +-10, Grenzen, A, B,
klemmende Eingabe); die ganze Reise im Frontend (Name, Kuerzel, Liste,
B oben/unten/anderswo, Punkt, Ausschalten, Neu-Einlesen); Abbruch der
Vorbereitung; keine Jahre; Bildschirme 1280x720 und 320x240.
`tools/test_lizenz.py` neu: GPL-Text unveraendert (Zeilen, Pruefsumme),
alter MIT-Text vollstaendig, alle Nennungen, sage2050 unangetastet.
`tools/_harness.py` lenkt den Schalter um.

## Nachtrag Build 352 - Der Reise-Effekt der Zeitmaschine

**Stand:** 27.11.2026, `Dragend_Build_352.zip` (build_id
`2026-11-27-352`). Version bleibt 5.1. **C-Bibliothek: Fassung 9**
(neu: `wirbel_zeichnen()`, `wirbel_freigeben()`).

Nutzerwunsch: beim Start einer Zeitreise ein Effekt wie bei einer
Zeitreise im Rollenspiel - Wirbel mit Blitz, dazu sein Sound (von
Pixabay, vom Nutzer bestaetigt).

### c/dragend.c, Fassung 9

- `wirbel_zeichnen(dst, stride, grenze, breite, hoehe, t_ms, blitz)`:
  halbe Aufloesung (2x2 je Rasterzelle). Einmal je Bildgroesse eine
  Tabelle (zwei Phasen, Helligkeit, Glut) im Heap, danach je Bild nur
  Ganzzahlen: zwei Sinus-Nachschlagungen, eine Farbtafel, Aufhellen
  Richtung Weiss um `blitz`/256. Die Bewegung haengt an `t_ms`.
- Keine libm: Wurzel ueber Bits plus Newton, Winkel als Polynom, Sinus
  als Reihe. Die ARM-Datei verlangt neu nur `malloc`/`free`
  (GLIBC_2.4) - nachgesehen mit `nm -D --undefined-only`.
- Pruefung vor dem Zeichnen: stride, Puffergroesse bis zur letzten
  Zeile, Hoechstmass 4096; sonst -1 und nichts geschrieben.
- `wirbel_freigeben()`: die Tabelle (1280x720: rund 1,4 MB) zurueck.
- Nachgeprueft: x86, ARM und ARM-NEON liefern dasselbe Bild (Pruefsumme
  ueber sechs Bilder, ARM unter qemu-arm).
- Auf dem Entwicklungsrechner 1,6 ms je 720p-Bild. Was es auf dem
  DE10-Nano kostet, zeigt der Bench, Abschnitt C, neue Zeile
  "Zeitreise-Wirbel 1280x720 je Bild (C)".

### fe/reiseeffekt.py (neu)

- Schalter `zeitreise_effekt_aus`, Vorgabe AN.
- Ablauf `phase(t)`: Blitz 0,18 s - Rattern 2,2 s - Halten 0,3 s -
  Blitz 0,22 s - Weiss 0,1 s (gesamt 3,0 s, abgestimmt auf den Sound).
  `jahr_bei()` (schnell los, langsam ins Ziel), `aufhellen()`.
- `ringe(breite, hoehe, t)`: der Ringtunnel ohne C - 18 gefuellte
  Rechtecke, gross nach klein, der erste deckt den Schirm.
- `MAX_BILDER = 240`: steht oder springt die Uhr, endet der Effekt
  trotzdem.

### Frontend

- `_zm_effekt(von, nach)` zwischen Drehrad und Reise. Wirbel aus C,
  sonst (oder wenn C mittendrin -1 meldet) der Tunnel aus Python;
  Jahreszahl im Kasten bei 80 % der Hoehe; der weisse Blitz als
  `fb.rect` (clear() wuerde die Vignette darueberlegen).
- Sound ueber `_play_ducked_sfx("zeitreise", griff)` wie beim
  Zufalls-Zock: Musik leiser, Griff zum Abbrechen. Jede Taste nach den
  ersten 0,3 s ueberspringt und beendet den Sound (die 0,3 s, damit das
  A aus dem Drehrad nicht gleich alles ueberspringt).
- Ein Fehler im Effekt haelt die Reise nie auf (try um den Aufruf).
- Gereist wird vom letzten Reiseziel, bei der ersten Reise vom heutigen
  Jahr.
- Systemmenue Statistiken & Erfolge: `Reise-Effekt (Blitz, Wirbel,
  Sound): AN/AUS` (`zeitreise_effekt_an`), auch in der Vorfuehrung.

### Sound

- `frontend/sfx/zeitreise.mp3`: "Science Fiction Effect 015" von
  AudioPapkin (pixabay.com, Nr. 305473), auf 3,4 s gekuerzt, ab 2,6 s
  ausgeblendet, 192 kbit/s, ohne ID3-Kopf. Pixabay-Inhaltslizenz, nicht
  GPL - vermerkt in `frontend/sfx/QUELLEN.txt`, README, Handbuch,
  Manual.
- Ersatzklang `zeitreise` in `SFX_CHIME_DEFS`, falls die MP3 fehlt.

### Pruefungen

`tools/test_reiseeffekt.py` neu: Schalter und Menue; Ablauf und
Jahreszahl; Ringtunnel in drei Groessen; Wirbel in C (alle Punkte
gesetzt, Rand unberuehrt, ungerade Groessen, Blitz, sechs unsinnige
Aufrufe, Freigeben, neue Groesse, ARM-Dateien enthalten ihn und liegen
gleich in c/ und daneben); der Effekt im Frontend mit C, ohne C, mit C
das mittendrin ausfaellt, Ueberspringen samt Tastensperre, stehende und
rueckwaerts laufende Uhr, Roehre, AUS; die Reise mit Effekt, mit
kaputtem Effekt, das Startjahr; der Sound. `tools/test_lizenz.py`: der
Sound als Ausnahme von der GPL. `tools/_harness.py` lenkt den Schalter
um.

## Nachtrag Build 353 - Zeitmaschine: nur das Jahr, ein Merker, Abzeichen

**Stand:** 28.11.2026, `Dragend_Build_353.zip` (build_id
`2026-11-28-353`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 9).

Vier Nutzerwuensche nach Build 352: (1) "nur die Spiele, die wirklich in
dem ausgewaehlten Jahr erschienen sind"; (2) die Animation "kann ruhig
laenger dauern, quasi so lange wie der Soundeffekt"; (3) Abzeichen fuer
Testarchiv und Zeitmaschine; (4) das Geraetefoto fuer das Famicom Disk
System. Dazu die Meldung mitten im Bau: "wenn ich die Zeitmaschine neu
starte, liest er immer wieder die Spiele neu ein".

### Warum immer wieder gelesen wurde

Das Verzeichnis galt nur bis zum naechsten `build_categories()` - und
das ruft nicht nur das Neu-Einlesen, sondern auch
`_maybe_rebuild_ra_categories()` (RetroAchievements im Hintergrund, auf
Seite 0 bei ruhiger Eingabe) und `_rom_nachscan_pruefen()`. Nach einem
Neustart war es ohnehin weg. Bei 41 469 Spielen (Bench 27 des Nutzers)
heisst das jedes Mal Sekunden.

### fe/zeitmaschine.py

- MERKER `zeitmaschine_jahre.json`: `{"version": 1, "stand": {syskey:
  str}, "jahre": {syskey: {label: jahr}}}`. Gemerkt wird das ROHE Jahr
  (0 = keines), die Plausibilitaet (ab 1970, nicht in der Zukunft)
  wird beim Einsortieren geprueft. Geladen erst bei der ersten Reise
  einer Sitzung; kaputte oder fremde Datei: von vorn.
- `stand_fn(syskey)` = `fe/art.meta_stand()`: Pfad, mtime und Groesse
  von `meta/<SYS>.json`, der gamelist.xml-Dateien und der gameinfo.tsv
  (plus ob gamelist/fremde Quellen an sind) - nur `os.stat()`. Aendert
  er sich, wird NUR dieses System neu gelesen.
- `offen()` zaehlt, was noch zu lesen ist; bei 0 baut das Frontend ohne
  Fortschrittsanzeige.
- `bauen()` liest nur Unbekanntes; `zwischendurch` zaehlt Gelesenes.
  Abbruch: das bis dahin Gelesene bleibt im Merker.
- `merker_speichern()` schreibt einen ABZUG im Hintergrund (.tmp +
  os.replace) - das Drehrad wartet nicht auf 1,5 MB JSON.
- `knoten()` zeigt NUR das Jahr: "Alle Spiele aus <Jahr>", "Deine
  Wertungen" (aus diesem Jahr), je System ein Ordner nach Name.
- `Verzeichnis.weiter(jahr, schritt)`: +-1 zum naechsten Jahr mit
  Spielen, +-10 und dann das naechste mit Spielen, 0 = naechstes.

### Frontend

- `build_categories()`: das Verzeichnis gilt als veraltet
  (`_zm_veraltet`), die Reise bleibt; nur `force_rescan` beendet sie.
- `_zm_vorbereiten()`: aktuell -> nichts; sonst `ZM.offen()`, bei 0 still
  aus dem Merker, sonst mit Fortschritt; danach `merker_speichern()`.
  Beim ersten Mal in der Sitzung ein kurzer Bildschirm, waehrend der
  Merker von der Karte kommt.
- Drehrad ueber `vz.weiter()`; Zeile "Spiele aus <Jahr>: n".
- Reise-Effekt: der Sound jetzt in voller Laenge (6,6 s, ab 6,0 s
  ausgeblendet), Ablauf 0,25 / 4,3 / 0,9 / 0,4 / 0,15 s = 6,0 s,
  `MAX_BILDER` 900. Mit C wird das erste Bild (Tabelle, bei 1080p rund
  0,4 s) VOR Uhr und Sound als weisses Bild gezeigt - sonst liefe der
  Sound dem Bild davon.

### Bilder

- `PC-Tools/sysart_eigene_abzeichen.py` (neu): Taschenuhr mit
  Rueckwaerts-Pfeil und Heftstapel mit "91%" als Pixelgrafik, auf dem
  Oval und mit der Schrift aus `sysart_karten.py` ->
  `sysart/ZEITMASCHINE.art`, `sysart/TESTARCHIV.art`.
- `fe/art._category_art_key()`: Testarchiv und Zeitmaschine (auch mit
  " · <Jahr>"), beide Sprachen.
- `sysart_foto/FDS.art` aus dem Foto des Nutzers mit
  `sysart_foto_convert.py` (Vorgaben). Herkunft wie bei den anderen
  Geraetefotos vermutlich Evan Amos/Wikimedia - nicht nachgeprueft.

### Pruefungen

`tools/test_zeitmaschine.py` neu geschrieben (Merker samt Neustart,
geaenderter Quelle, kaputter Datei, Hintergrund-Speichern; Knoten nur
fuer das Jahr; Drehrad ueber leere Jahre; Neuaufbau laesst die Reise
stehen, Neu-Einlesen beendet sie; Abzeichen-Schluessel).
`tools/test_reiseeffekt.py`: Dauer an der Sound-Laenge, weisses
Vorbild vor dem Sound, C scheitert schon am Vorbild. Die Abzeichen in
`test_sysart_logos.py` und `test_kategorie_abzeichen.py`. Der Harness
lenkt den Merker um.

## Nachtrag Build 354 - Absturz in der Zeitmaschine, Zufalls-Zock-Systeme, Musik bei Anleitungen

**Stand:** 28.11.2026, `Dragend_Build_354.zip` (build_id
`2026-11-28-354`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 9).

### Der Absturz (Nutzermeldung)

"Wenn ich die Zeitmaschine nutze, ein Jahr auswaehle und in 'Neu in
1993' die Spiele durchscrolle, beendet sich das Frontend von selbst."
Nachgestellt mit dem echten `get_meta()`: in einer gemischten Liste
(Kategorie-syskey None) liefert `_item_syskey()` fuer ein `.mra` None -
das arg ist nur der Pfad -, und `_spiel_infozeilen()` ruft
`get_meta(None, name)` -> `None + ".json"` -> TypeError mitten in
`draw()` -> Absturz. Nur sichtbar, wenn die Liste mit einem SPIEL
beginnt (sonst hat sie keine Bildspalte, `hat_artspalte()`).

- `_item_syskey()`: ein `.mra` ohne Kategorie-System ist `ARCADE`
  (wie `WT.ist_automat`), dann greift auch `mra_meta()` fuer die
  Infozeilen.
- `fe/art.get_meta()`: ohne System `{}` statt TypeError.

### Zufalls-Zock: Systeme (fe/zufallsauswahl.py, neu)

- `zufallszock_systeme.json` = `{"nur": [syskeys]}`, keine Datei = alle
  (auch kuenftige). Gemerkt wird das GEWAEHLTE, damit ein spaeter
  eingelesenes System nicht ungefragt dazukommt.
- `zufall_systeme_bildschirm()`: Systeme mit Spielen und ihre Zahl,
  "Alle an"/"Alle aus", A/Links/Rechts, B speichert; keines an = alle;
  ohne Aenderung kein Schreiben; gibt nach 300 leeren Eingaben auf.
- `draw_zufallszock_screen()` filtert den Pool; leer -> ein Satz, wo
  man es aendert. Attract, F11 und Sammlungen filtern NICHT.
- Systemmenue Optionen, direkt unter der Ziehung: `zufall_systeme`.

### Musik bei Anleitungen

`_auf_konsole(..., musik_weiter=True)` fuer den Betrachter: kein
`pause_for_core()`/`resume_after_core()`, statt dessen
`_puls_mit_musik()` - hoechstens einmal je Sekunde `music.tick()`, damit
der naechste Titel kommt (die Hauptschleife steht ja). Skripte wie
bisher.

### Pruefungen

`tools/test_zufallsauswahl.py` und `tools/test_anleitung_musik.py` neu
(das echte `_auf_konsole()` mit einem echten Prozess). In
`tools/test_zeitmaschine.py` Test 10: durch alle Ordner der Zeitmaschine
gescrollt, alle vier Ansichten, beide Groessen, mit dem echten
`get_meta()`.

## Nachtrag Build 355 - HD-Bilder fuer die Sonderkategorien

**Stand:** 28.11.2026, `Dragend_Build_355.zip` (build_id
`2026-11-28-355`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 9).

Nutzerwunsch: "fuer die Kategorien Weiterspielen, Zuletzt gespielt,
Custom Cores, Sammlung, Testarchiv, Zeitmaschine, Zufalls-Zock, System
fuer den HD-Modus ... der Look passt nicht zu den HD-Bildern von den
Konsolen-Kategorien". Nach den Entwuerfen: "Wir nehmen die."

- `PC-Tools/sysart_foto_eigene.py` (neu): zeichnet die acht Kacheln
  420x320 auf C_PANEL - isometrische Koerper mit Verlaeufen,
  Glanzlichtern und weichem Schatten, vierfach gross gerechnet und
  verkleinert. Prueft nach dem Verkleinern, dass die vier Ecken genau
  C_PANEL sind; geschrieben ueber `sysart_karten.schreiben()`.
- `frontend/sysart_foto/`: CONTINUE, RECENT, CUSTOM_CORES, COLLECTIONS,
  TESTARCHIV, ZEITMASCHINE, ZUFALLSZOCK, SYSTEM (`.art`). Die Schluessel
  sind die von `fe/art._category_art_key()` - am Frontend aendert sich
  nichts, `_kat_logo_pfad(..., foto=True)` findet sie ueber
  `_sysart_foto_namen()`.
- Die Installer kopieren `sysart_foto/` mit `cp -rn`: neue Dateinamen
  kommen an.
- `tools/test_hauptseite_stil.py`: CONTINUE, RECENT, COLLECTIONS und
  SYSTEM jetzt mit Foto; fuer alle acht der Weg ueber den echten
  Kategorienamen (auch "Zeitmaschine · 1991", "Sammlungen (3)") und dass
  ohne `foto=True` das Abzeichen bleibt.

## Nachtrag Build 356 - Sicherung & Umzug, Fehler melden, zwei HD-Bilder, USB nachgemessen

**Stand:** 28.11.2026, `Dragend_Build_356.zip` (build_id
`2026-11-28-356`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 9). Bench 28.

Nutzerwunsch: "Langsamer USB Zugriff, Sicherung und Umzug, Fehler
melden, HD Bilder fuer die zwei Kategorien, die anderen merken wir uns".

- `fe/sicherung.py` (neu): was hineingehoert, entscheidet eine Regel
  (Dateien direkt in `/media/fat/frontend`, ohne Endung/.json/.txt,
  hoechstens 2 MB, nichts mit "cache", nichts aus `DRAUSSEN`). Draussen:
  Zugangsdaten (`retroachievements.cfg` im Frontend-Ordner,
  `stream_config.json`), `cover_basis.txt`, was zu dieser Karte gehoert
  (CRT-Merker, `core_neu.json`, `core_stand.json`, `setup_wizard_done`)
  und Zwischenspeicher. ZIP mit Verzeichnis `dragend_sicherung.json`,
  ueber .tmp. Zurueckspielen liest erst alles, sichert dann den
  jetzigen Stand ("Dragend_vor_Zurueckspielen_", fuenf bleiben),
  schreibt je Datei ueber .tmp und entfernt Dateien der Regel, die in
  der Sicherung fehlen - danach ist es wie damals. Fremde Namen in der
  ZIP werden nie geschrieben.
- `fe/fehlerbericht.py` (neu): `info.txt` (Steckbrief, Einstellungen nur
  mit Namen), `/tmp/frontend.log`, das Ende von
  `/media/fat/frontend_crash.log`, `/tmp/dragend_bench.txt`. Geschwaerzt
  VOR dem Packen: RA-Name und -Schluessel (aus der Frontend-cfg), das
  OBS-Passwort, `passwort=`, `token:`, `?y=` usw. MiSTers
  `/media/fat/retroachievements.cfg` wird nicht geoeffnet. Fuenf
  Berichte bleiben.
- `frontend.py`: `sicherung_bildschirm()` (Zeile 0 "Jetzt sichern",
  darunter die Sicherungen; zweimal A mit Rueckfrage in der Statuszeile,
  B bricht ab), `_sicherung_zurueckspielen()`, `fehlerbericht_erstellen()`,
  `_textseite()`. Nach dem Zurueckspielen `sync; reboot` - das Frontend
  haelt Favoriten und Spielzeiten im Speicher und wuerde sie sonst mit
  dem alten Stand ueberschreiben. Menue: System -> Wartung, vor dem
  Neustart; Vorfuehrung: Gruppe System.
- HD-Bilder: `PC-Tools/sysart_foto_eigene.py` hat `favoriten()` (Stern
  mit Dicke und Facetten, Herz) und `ra_jaeger()` (Pokal auf Sockel vor
  einem Zielkreis, kein RA-Logo); neu `glanz_in()`, damit ein Glanzlicht
  nicht neben dem Gegenstand leuchtet. Die anderen acht Dateien sind
  bytegleich neu erzeugt.
- USB: der Befund aus Bench 26 (402 ms fuer ein `stat` auf
  `/media/usb0/games/MegaDrive/Artwork`) ist seit Build 347 behoben;
  Bench 27 zeigt den laengsten Happen bei 127,5 statt 433,6 ms, Genesis
  und MegaCD sind aus den zehn teuersten Systemen verschwunden. Neu:
  Abschnitt P 2c zaehlt jeden Zugriff ausserhalb von `/media/fat/` ueber
  alle Systeme (`_FsUhr.aussen`), Abschnitt A hat die Zeile "Rueckkehr
  aus dem Konstruktor" (Bench 27: 68 ms "nicht zugeordnet"). Die
  schwankende "Restfrist fuer MiSTer" (239/288/296 ms) ist Warten auf
  MiSTer, nicht eigene Arbeit: Restfrist + "Erstes Bild gezeigt" liegt
  in allen drei Laeufen bei 318 bis 331 ms.
- `tools/_harness.py`: leitet `fe/sicherung` und `fe/fehlerbericht` in
  einen Temp-Ordner um.
- `tools/test_sicherung.py` (neu), `tools/test_messwerte.py` (2c,
  Konstruktor-Zeile), `tools/test_hauptseite_stil.py` und
  `tools/test_vorwaermen_alle_ansichten.py` (FAVORITES mit Foto,
  RA_HUNTER ueber den Kategorienamen), `tools/test_leere_bildordner.py`
  (Bench-Nummer "mindestens 27" statt "genau 27").
- Volle Suite gruen (218 Tests), 30 von 30 Mutationsproben rot.

## Nachtrag Build 357 - Update mit Rueckfall, automatische Sicherung, "Das Systemmenue erklaert"

**Stand:** 28.11.2026, `Dragend_Build_357.zip` (build_id
`2026-11-28-357`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 9). Bench 28 unveraendert.

Nutzerwunsch (Vorschlaege nach Build 356): "Punkt 2 machen wir, Punkt 3
auch, PDF als Variante C - fehlerfrei!"

- `fe/rueckfall.py` (neu, nur Standardbibliothek, auch als eigenes
  Skript lauffaehig): sichert die installierte Programmfassung -
  `frontend/*.py|*.sh|*.html`, `LATEST_BUILD.json`, `libdragend*.so`,
  `fe/*.py`, die Skripte des Pakets (sonst `Scripts/Frontend_*.sh`) - je
  Build als `rueckfall/Dragend_Programm_<build>.zip`, die letzten drei.
  `zurueckholen()` liest und prueft erst alles (fremde Namen, fehlendes
  `frontend.py`, neuere Fassung, kaputte ZIP brechen ab, bevor etwas
  geaendert ist), sichert dann die jetzige Fassung (die zurueckgeholte
  wird beim Aufraeumen geschont), schreibt je Datei ueber `.tmp` und
  `os.replace()` und loescht die `__pycache__`-Ordner. Aufruf von
  aussen: `vor-update`, `zeigen`, `zurueck` (Rueckgabe 0/3/2).
- `Scripts/Frontend_Rueckfall.sh` (neu): der Notweg aus dem MiSTer-Menue,
  wenn Dragend nicht mehr startet; fragt einmal (J/Enter), danach
  `sync; reboot`. Pruefbar mit `DRAGEND_FRONTEND_DIR`,
  `DRAGEND_SCRIPTS_DIR`, `DRAGEND_KEIN_NEUSTART`, `DRAGEND_ANTWORT`.
- Die drei Installer rufen vor dem Kopieren
  `python3 <neues Paket>/frontend/fe/rueckfall.py vor-update` - das
  sichert auch die Einstellungen (`Dragend_vor_Update_`), wenn die
  Automatik an ist; ein Fehler bricht die Installation nie ab.
  `Frontend_Uninstall.sh` entfernt auch `Frontend_Rueckfall.sh`.
- `fe/sicherung.py`: `woechentlich()` (nicht vor 2025 auf der Uhr, nicht
  wenn die letzte in der Zukunft liegt), `vor_update()`, Schalter
  `sicherung_auto_aus`, `art()` (hand/auto/update/vorher), Grenzen
  4 Wochen-, 3 Update-, 5 Vorher-Sicherungen; von Hand Gesichertes nie.
  "disable" gehoert jetzt zu DRAUSSEN.
- `frontend.py`: `rueckfall_bildschirm()` (installierte Fassung gedimmt,
  nicht waehlbar; zweimal A), `_rueckfall_ausfuehren()`; in
  "Sicherung & Umzug" Zeile 1 = Automatik AN/AUS; `_auto_sicherung_planen()`
  vor `run()` (nicht bei `--bench/--show/--demo`): nach 90 s, nur wenn
  das MiSTer-Menue vorne ist und 5 s keine Taste kam, sonst alle 30 s
  neu, hoechstens 40 mal.
- `tools/system_erklaert.py` (Texte je Aktion) und
  `tools/system_pdf_erzeugen.py` (HTML, mit `--pdf` die PDF ueber
  Playwright; ein Skript in der Seite verteilt die Karten auf A4 und
  meldet ueberlaufende Seiten) -> `docs/Dragend_System_erklaert.html`
  und `.pdf` (25 Seiten, Variante C).
- `tools/test_rueckfall.py` und `tools/test_system_erklaert.py` neu;
  `tools/test_sicherung.py` an die neue Zeile 1 angepasst;
  `tools/_harness.py` leitet `fe/rueckfall` um.
- Volle Suite gruen (220 Tests), 28 von 28 Mutationsproben rot (eine
  ueberlebte zuerst - "Uhr egal" -, weil schon vorhandene Sicherungen
  den Fall verdeckten; der Test prueft jetzt auch die allererste
  Sicherung bei ungestellter Uhr).

## Nachtrag Build 358 - Offline-Installer mit C-Bibliothek, die Liste wandert ohne Vollbild

**Stand:** 28.11.2026, `Dragend_Build_358.zip` (build_id
`2026-11-28-358`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 9). Bench 29.

Nutzerwunsch: "Erstmal Offline-Installer ... keiner will ein langsames
Frontend, dann 8 ms im Listenschritt, alles soll fluessig und gut
laufen".

- `Scripts/Frontend_Install_Offline.sh`: kopiert `libdragend.so` (die
  beiden anderen Installer tun das seit Build 153). Ohne sie rechnete
  eine Offline-Installation alles in Python.
- DIE 8 MS STANDEN SO NICHT MEHR: "8,04 ms Rest in Python in
  karte_mit_schatten" kam aus dem Fahrplan vom 08.11. (Bench 20). Bench
  28 zeigt in Abschnitt K "Rest in Python (jetzt wirklich) 0,63 ms";
  die Karte kostet 4,7 ms fuer 0,83 MB Kopie, also Speicherbandbreite.
  Der echte Posten beim Halten ist das MITWANDERN: J (im Fenster)
  31 ms, B "Spieleliste liste je Schritt warm" 56 ms, L Frist 62 ms.
- `frontend.py` `_wander_rechtecke()`: auf dem schnellen Weg von
  `_draw_page_items_impl()` (kein clear(), Ansicht Liste) gehen statt
  des ganzen Bildes Kopf, Listenblock bis an die Karte, Fusszeile und -
  wenn gezeichnet - das Panel (gemeldete Streifen oder ganze Karte)
  hinaus. Nicht bei aktiver Suche, nicht bei abgeschaltetem
  Rechteck-Flip, und nicht, wenn ein voller Aufbau verlangt wurde
  (`_force_full_redraw`, oder eines, das der leichte Pfad eben
  verbraucht hat: `_voll_flip_faellig`) - dann kann der Schirm
  ausserhalb der Flaechen etwas anderes zeigen als der Puffer. Im Pruefstand 7,05 statt 7,91 MB mit Panel, 3,79 MB
  wenn das Panel beim schnellen Scrollen ausgelassen wird.
- Leichter Pfad, nebenbei gefunden: die Panel-Flaeche in
  `_art_panel_aktualisieren()` endete an der Spalte statt an der Karte
  (hochkant blieben oben 6 Bildzeilen im Puffer), und
  `_position_auffrischen()` frischte waehrend einer Meldung nichts auf
  (der Kartenschatten im Fussband blieb im Puffer) - die Meldung
  schreibt `_fussmeldung()` ohnehin wieder hinein.
- `fe/bench.py`: Abschnitt U (Spieleliste, das Fenster wandert: Mittel,
  Median, langsamster, Vollbilder, MB je Schritt), BENCH_VERSION 29.
- `tools/test_liste_wandern.py` (neu): durch die ganze Liste runter und
  hoch auf 1920x1080, 1280x720, 320x240 und 1080x1920 - nach JEDEM
  Schritt Schirm = Puffer und Schirm = voller Aufbau einer zweiten
  Instanz; mit Meldung, ohne Cover-Spalte, Panel ausgelassen; Suche
  und Schalter aus nehmen das ganze Bild; Gegenprobe; Bench U.
  `tools/test_installer_dateien.py`: Test 5 (alle drei kopieren
  libdragend.so) und Test 6 (der Offline-Installer laeuft wirklich).
  `tools/test_panel_bereiche.py`: die Quelltextpruefung kennt die
  Kartenflaeche (`_rk`).
- Volle Suite gruen (221 Tests), 13 von 13 Mutationsproben rot.

## Nachtrag Build 359 - schneller zurueck aus dem Spiel, Vorlesen in Raster/Galerie/Coverflow, Arcade-Pruefung

**Stand:** 28.11.2026, `Dragend_Build_359.zip` (build_id
`2026-11-28-359`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 9). Bench 30.

Nutzerwunsch nach Bench 29 und dem Blick auf FrontierMr und Pat's GUI:
"1 2 3 machen wir los gehts fehlerfrei" - Rueckkehr aus dem Spiel,
Coverflow/Raster/Galerie, Arcade-Pruefung.

- RUECKKEHR (Bench 29, Abschnitt S: Median 2,4 s, davon "Musik,
  Overlay" 772 ms VOR dem ersten Bild): `run_core()` ruft
  `back_to_frontend(vorzeichnen=True)` jetzt vor
  `music.resume_after_core()` und `_publish_stream()`. Die Zusage
  "mindestens RUECKKEHR_PAUSE zwischen Menue und Musik/F9" gilt
  unveraendert. Die Messung zaehlt "gesamt" bis zum ersten Bild,
  `listen_ms` danach (`listen_danach`); Logzeile "danach Musik/Overlay".
  Bench S trennt die neuen Messungen von den alten (ein gemeinsamer
  Median waere eine Zahl, die keiner der beiden Wege gemessen hat).
- EINE URSACHE DER 772 MS, wenn das Radio laeuft (bei eigenen MP3s ist
  es der Start von mpg123 und das Overlay - nicht gemessen, deshalb
  steht "danach Musik, Overlay" jetzt einzeln im Bench):
  `RainwaveRadio.tick()` holte den laufenden Titel alle 15 s per HTTPS
  DIREKT - und tick() laeuft am Ende jedes Durchgangs der
  Hauptschleife. Nach einem Spiel war die letzte Abfrage immer aelter
  als 15 s. Nebenbei hiess das beim Scrollen mit Radio: alle 15 s ein
  Haenger (TLS-Handschlag auf dem ARM), bei schlechtem Netz bis 6 s.
  Jetzt auf eigenem Faden (`_holen()`), hoechstens einer gleichzeitig,
  ein Ergebnis fuer eine inzwischen gewechselte Station wird verworfen.
- VORLESEN (Bench 29: Karte gegen warm 82/42 ms Coverflow, 63/31 ms
  Galerie; Raster langsamster Schritt 259 ms beim Seitenwechsel):
  `_kachel_ziele()` nennt die Kaesten der naechsten Schritte - Raster:
  die naechste Seite; Galerie: grosses Cover +1/+2, naechste Leiste,
  +3; Coverflow: zwei Schritte voraus jedes Cover in der Groesse seines
  kuenftigen Platzes, die Mitte zuerst. `_vorauslesen_kacheln()`
  meldet, was auf der Karte liegt und nicht im RAM, beim
  Nachlade-Faden an (Merker je Liste wie in `_vorauslesen()`, ein Nein
  bis zur naechsten Pause). `_draw_items_kacheln()` sammelt vor dem
  Zeichnen bis zu 32 fertige ein (eine Rasterseite sind auf dem Geraet
  28). "Feste Groessen" fuer den Coverflow gab es schon (Build 319:
  drei Kaesten je Cover, alle in "Miniaturen vorbereiten") - das
  "verkleinern 84 x" im Bench ist das einmalige Herstellen, nicht der
  Alltag.
- `fe/arcade.py` (neu, nur lesend): `.mra` lesen (ElementTree), Core
  wie MiSTer (`<rbf>.rbf`/`<rbf>_<Datum>.rbf`, neuester, im Ordner, in
  `cores/` daneben und darueber, `_Arcade/cores`), ZIPs in
  `<games>/mame|hbmame` (alle GAMES_BASES) und `_Arcade/mame|hbmame`,
  je Teil die CRC aus dem Inhaltsverzeichnis (zipfile.infolist, nichts
  entpackt), Teil-eigene ZIPs, Klone ueber mehrere ZIPs. Ergebnis ok /
  unsicher (Name da, CRC anders) / fehler. Bericht
  `/media/fat/frontend/arcade_pruefung.txt` ueber .tmp + os.replace.
  Die md5 der zusammengesetzten ROM wird ausdruecklich NICHT geprueft.
  Kontextmenue `arcade_pruefen` (nur bei .mra), System -> Wartung
  `arcade_check` (Fortschritt, Zurueck bricht ab).
  `computer_check_bildschirm()` hat dafuer `titel`/`fuss` bekommen.
- `fe/bench.py`: Abschnitt V (Raster/Galerie/Coverflow, RAM leer, Taste
  gehalten: ohne Vorlesen, mit, mit im Tempo von ohne), B misst ohne
  Vorlesen (`_ohne_vorlesen()`), S getrennt, BENCH_VERSION 30.
- Docs: Handbuch/Manual (Arcade-Pruefung in 8k, Kontextmenue,
  Menuetabelle, Bench), System-PDF (Eintrag Arcade-Pruefung),
  Funktionsliste.
- PRUEFUNGEN: `test_radio_faden.py` (neu), `test_kacheln_vorlesen.py`
  (neu: jedes Cover, das ein Schritt NEU anfragt, stand vorher auf der
  Liste - drei Ansichten, beide Richtungen, 1080p, hochkant, Roehre;
  mit echtem Faden liest der Zeichenweg nichts mehr selbst, ohne
  Vorlesen 32-49 Mal; 20 fertige Cover kommen in einem Schritt an),
  `test_arcade_pruefung.py` (neu: nachgebauter Kartenbaum mit zehn
  Faellen, nichts veraendert, Abbruch, Bericht, Frontend), erweitert:
  `test_messwerte.py` (Reihenfolge Bild -> Musik, Gesamtzeit, Bench S),
  `test_kontextmenue.py`.
- Volle Suite gruen (224 Tests), 30 von 30 Mutationsproben rot.

## Nachtrag Build 360 - ein Eintrag je Titel mit Versionswahl, voller Aufbau raeumt wirklich frei

**Stand:** 28.11.2026, `Dragend_Build_360.zip` (build_id
`2026-11-28-360`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 9). Bench 31.

Nutzerwunsch mit Foto (Reste unter der Liste nach Resident Evil) und
Bench 30: "ja bitte einmal fixen! Regionen und Versionen unter einem
Titel, wenn ich doppelte ROMs habe bitte nur eine anzeigen und falls es
moeglich sein sollte dann zwischen den ROM-Versionen waehlen".

- DIE RESTE: nicht die Musik (meine erste Einschaetzung war falsch),
  sondern die Leiste "Wie war's?" (Build 346). Sie malt ohne clear()
  ueber das Bild, danach `_force_full_redraw` + `draw()`. Der Aufbau
  der Liste fragte aber nur Kategorie und `full_redraw_gen` und nahm
  den schnellen Weg - Listenblock, Panel, Fusszeile neu, der Rest der
  Leiste blieb. Jetzt: `_draw_page_items_impl()` und
  `_draw_page_cats_impl()` nehmen bei `_force_full_redraw` keinen
  schnellen Weg und loesen das Verlangen ein (setzen es zurueck); die
  leichten Pfade, die es verbrauchen, zaehlen die Generation hoch
  (`fb.mark_full_redraw()`), damit der folgende `draw()` freiraeumt.
  Die Kachelansichten taten das schon immer.
  `tools/test_liste_wandern.py` Test 3: die Meldung steht jetzt vor dem
  ersten Schritt (bis Build 359 setzte sie erst der erste Schritt, weil
  ein schon eingeloestes Verlangen stehen blieb).
- `fe/versionen.py` (neu): `buendeln()` in `_display_items()` beim Bau
  des Knoten-Caches; Schluessel (System, `display_name()` klein) -
  Hacks/Randomizer (`EIGENSTAENDIG`) und Discs bleiben eigen. Vertreter:
  gemerkte Wahl > Favorit > `_region_rank()` > kuerzer > alphabetisch;
  er steht an der Stelle der ersten Fassung. `_versionen` am Knoten
  {Pfad des Vertreters: Fassungen}. Der Cache haengt am Stand (Schalter,
  `VERSIONEN.stand()`, `_anzeige_stand`). Wahl in
  `/media/fat/frontend/versionen.json` (tmp + os.replace, hoechstens
  5000). Eingelesen wird weiter alles (`fe/scan.py` unveraendert).
- Kontextmenue "Version waehlen... (n)" -> `version_waehlen()`: Auswahl
  mit vollem Namen (die jetzige mit `*`, gleiche Namen mit Ort), merkt,
  sucht die Zeile und startet ueber `_vorgemerkte_aktion = "ok"`.
  Steckbrief: Zeile "Versionen". Schalter `versionen`
  (`VERSIONEN_AUS_FLAG`), wirkt sofort. `_draw_page_items_impl()`
  klemmt eine Position hinter dem Listenende.
- `fe/sicherung.py`: `arcade_pruefung.txt` (Build 359) nicht in die
  Sicherung.
- `fe/bench.py`: Abschnitt V rechnet die Miniaturen selbst
  (`ART.auslagern = None` fuer das erste Bild und das Herstellen) und
  nennt "Miniaturen auf der Karte: x von y". Bench 30 zeigte in allen
  drei Laeufen dieselbe Zahl "ohne Cover" und mit Vorlesen 7-10 ms MEHR
  je Schritt: die Miniaturen lagen nicht auf der Karte, gemessen wurden
  nur die Kosten. BENCH_VERSION 31.
- PRUEFUNGEN: `test_versionen.py` (neu), `test_voller_aufbau.py` (neu:
  Leiste und beliebiger Rest, Seite 1 und 0, 1080p und Roehre, gegen
  eine frisch zeichnende Instanz), erweitert: `test_kontextmenue.py`
  (der Zweig reicht bis zur naechsten Aktion statt 4000 Zeichen),
  `test_kacheln_vorlesen.py` (V rechnet selbst, gibt zurueck, zaehlt).
- Volle Suite gruen (226 Tests; die zwei, die die alte Flaggen-Regel
  festschrieben - `test_rechteck_flip.py`, und `test_spiel_info.py` fuer
  den neuen Platzhalter - angepasst und nachgeprueft), 29 von 29
  Mutationsproben rot.

## Nachtrag Build 361 - der ROM-Waechter, flott

**Stand:** 28.11.2026, `Dragend_Build_361.zip` (build_id
`2026-11-28-361`). Enthaelt Build 360 (war beim Bauen noch nicht
hochgeladen). Version bleibt 5.1. C-Bibliothek unveraendert (Fassung 9).
Bench 31.

Nutzerwunsch: "koennen wir den ROM-Waechter flotter bekommen, so dass
hinzukopierte ROMs direkt mit angezeigt werden?" - "alle zusammen".

- VORHER: Blick alle 20 s, danach ein ganzer Blick ohne Aenderung plus
  3 s, nur auf Seite 0 - im ungueastigen Fall 30-45 s, in der offenen
  Liste nie. Und eine Aenderung im geoeffneten Unterordner wurde zwar
  gemeldet, das Nachlesen holte das System aber aus dem
  Zwischenspeicher (der Fingerabdruck sieht nur die oberste Ebene).
- `fe/romwacht.py`: `ROMWACHT_TAKT` 4 s; `pruefen()` schreibt
  `letzte_bewegung` (auch nach der ersten Meldung), `geaendert_sk` und
  `letzter_blick` mit. Neu `Melder`: inotify per ctypes
  (`inotify_init1(IN_NONBLOCK|IN_CLOEXEC)`), Systemordner + bis 256
  geoeffnete Ordner, hoechstens ein Viertel von max_user_watches;
  nicht blockierendes `abholen()` im Ruhemoment; angelegte, noch offene
  Dateien (`schreibt_noch()`, hoechstens 120 s); WinSCP-Zwischendateien
  (`.filepart` u.a.) zaehlen nicht; Ueberlauf = alle Ordner geaendert;
  ohne libc/inotify tut er nichts.
- `fe/scan.py`: `rom_wurzeln()`, `system_zu_pfad()`,
  `scan_games(erzwingen=)` liest die genannten Systeme neu, auch bei
  gleichem Fingerabdruck (auch nach dem USB/NAS-Warten).
- `frontend.py`: `_rom_beobachten()` (inotify + Blick ->
  `_rom_sk_offen`, `_rom_letzte`, `_rom_blick_pflicht`),
  `_rom_nachscan_pruefen()` (2 s nach der letzten Bewegung, nichts mehr
  offen, beim Blick-Fall ein Blick danach, Eingabe 2 s ruhig, Seite 0
  UND 1, nicht bei Suche/Dialog/Attract; jetzt auch direkt im
  Ruhemoment gerufen, danach draw()), `_rom_nachlesen()` (gezielt,
  `still=True` ohne Fortschrittsbildschirm, dasselbe Spiel ueber den
  Pfad, sonst den Namen, Abstand zum Fensterrand bleibt). Bei
  Automatik keine grosse Hinweisbox mehr. Schalter `romwacht`
  startet/beendet den Melder.
- PRUEFUNGEN: `test_rom_flott.py` (neu: echtes inotify unter /tmp,
  Blick, `erzwingen`, Frontend von Anfang bis Ende mit echtem Einlesen:
  ROM vor dem markierten Spiel, Unterordner, Datei noch offen),
  `test_rom_auto.py` und `test_romwacht.py` auf das neue Verhalten
  (Liste, inotify-Faelle, Takt 2-5 s).
  Dazu `test_cover_original.py` und `test_gc_messung.py`: lasen den
  Quelltext und kannten nur die einzeilige Unterschrift von
  `build_categories()` bzw. den alten `warte_cb=`-Aufruf.
- Suite: 227 Pruefungen gruen. Mutationen (`mut361`): 20 von 20 rot
  (u.a. Takt 20 s, keine Ruhefrist, offene Datei egal, Blick-Pflicht
  egal, nur Hauptseite, Position statt Pfad, nicht still, `erzwingen`
  egal, Ueberlauf/IGNORED/Zwischendateien, Melder nie gestartet).

## Nachtrag Build 362 - schneller weg vom OSD, MiSTer-Hintergrund in Dragend-Optik

**Stand:** 29.11.2026, `Dragend_Build_362.zip` (build_id
`2026-11-28-362`). Version bleibt 5.1. C-Bibliothek unveraendert
(Fassung 9). Bench 32.

Nutzerwunsch: "gibt es irgendeine Moeglichkeit, dass wenn ich den MiSTer
starte, man nicht erst das normale OSD-Menue sieht, sondern unser
Frontend gleich gezeigt wird?" - dann: "eigene menu.rbf?" (abgeraten) -
"dann versuchen wir erst deine Empfehlung".

NACHGESEHEN IM MISTER-QUELLTEXT (Main_MiSTer, Stand 29.11.2026):
- `menu.cpp` HandleUI: im Menue-Core geht das OSD nur nach
  `osd_timeout` (mindestens 5 s) weg, oder per F9 (`video_fb_enable`,
  `menustate = MENU_NONE1`). F12 schliesst es dort NICHT. Vorschlag B
  ("OSD per Taste zuklappen") faellt damit mit F9 zusammen - das
  schicken wir schon; es kann nur frueher kommen.
- `video.cpp` load_bg(): `/media/fat/menu.png`, dann `menu.jpg`, sonst
  zufaellig aus `wallpapers/` (bzw. `wallpapers_<alt>`); einmal geladen
  (`static menubg`), ueber den ganzen Schirm gezogen; MiSTers Logo oben
  links (2/7 der Breite, wenn `logo=1`).
- `/tmp/CORENAME` schreibt `SetUARTMode()` in `user_io_init()`, vor der
  Hauptschleife.

DER GROESSTE POSTEN WAR UNSICHTBAR: `frontend.py` (1,68 MB) wurde bei
jedem Einschalten neu uebersetzt - fuer das direkt gestartete Programm
legt Python keinen Zwischenspeicher an. Im Bench stand das nirgends,
weil die erste Marke erst im Konstruktor sitzt. Hier gemessen: 223 ms
Uebersetzen gegen 5,5 ms Laden aus dem Zwischenspeicher; der MiSTer ist
bei reinem Python etwa 40-mal langsamer (Abschnitt C, Testbild 1486 ms
gegen 37 ms) - geschaetzt also einige Sekunden. Die Zahl vom Geraet
liefert die neue Startweg-Messung.

- `frontend/dragend_frontend.py` (neu, der Schnellstart):
  `SourceFileLoader("__main__", frontend.py).get_code()` (Zwischenspeicher
  lesen/schreiben wie beim Import), Ausfuehrung als `__main__` mit
  `sys.argv[0] = frontend.py`, `__spec__ = None` wie beim direkten
  Start. "bad marshal data" (kaputter Zwischenspeicher) -> loeschen,
  neu uebersetzen (Python selbst bricht dort ab). Der Dateiname endet
  auf "frontend.py": die Instanzsperre (`_pid_alive`, sucht das in
  /proc/<pid>/cmdline) erkennt den Prozess. `sys._dragend_schnellstart`
  = {python: CLOCK_BOOTTIME, passte: Zwischenspeicher passte}.
- `frontend_boot.sh`: im MENU-Zweig `/proc/uptime` ->
  `/tmp/dragend_menu_bereit`; Start ueber den Schnellstart, ohne ihn wie
  bisher direkt. `Scripts/Frontend_Start.sh` ebenso. Die `sleep 1`
  bleibt - erst messen.
- Installer (alle drei): nach dem Kopieren `py_compile` fuer
  frontend.py, `|| true`.
- `fe/startweg.py` (neu): menu/python/modul/f9/bild auf CLOCK_BOOTTIME;
  `vom_boot` nur bei 0..120 s zwischen Menue und Python - nur dann
  `/tmp/dragend_startweg.json` (ein Bench von Hand ueberschreibt nichts).
  `frontend.py`: `_T_MODUL_BOOT` direkt nach den Standard-Importen,
  `_start_boot` fuer "F9 eingespeist"/"Erstes Bild gezeigt",
  `_startweg_festhalten()` nach dem ersten Bild (Log "STARTWEG: ...").
  `fe/bench.py` Abschnitt A: "STARTWEG BEIM LETZTEN EINSCHALTEN".
- `fe/menu_bild.py` (neu) + Menuepunkt `menu_bild` (Anzeige & Sound,
  nach dem Boot-Logo): PNG 1920x1080 aus `dragend_logo.art` (Flaeche in
  der Farbe der Logo-Ecke, Logo 42 % der Hoehe unten rechts). Nur ohne
  eigenes menu.png/menu.jpg; Merker `/media/fat/frontend/menu_bild.json`
  mit SHA-1; Ausschalten loescht nur bei passender Pruefsumme; .tmp +
  os.replace; scheitert der Merker, wird auch das Bild entfernt.
  `fe/sicherung.py`: `menu_bild.json` bleibt draussen.
- PRUEFUNGEN: `test_schnellstart.py` (neu: Attrappe als __main__,
  argv, Rueckgabewert, pickle, Instanzsperre; Zwischenspeicher entsteht,
  passt, wird WIRKLICH benutzt (getauschter Inhalt laeuft), nach Update
  neu; kaputter Zwischenspeicher mit Gegenprobe; echtes frontend.py
  --help gleich; frontend_boot.sh ausgefuehrt (mit/ohne Schnellstart,
  Menue-Moment); Installer-Zeile; startweg; Frontend + Bench A),
  `test_menu_bild.py` (neu: PNG zerlegt und geprueft, eigenes png/jpg,
  ersetztes Bild, Wallpapers unberuehrt, Merker-Fehler, Frontend,
  Texte, Sicherung).

## Nachtrag Build 363 - die Wache nach der Rueckkehr, Blaettern ohne ROM-Blick

**Stand:** 29.11.2026, `Dragend_Build_363.zip` (build_id
`2026-11-28-363`). Version bleibt 5.1 (5.2, sobald es laeuft - Wunsch
des Nutzers). C-Bibliothek unveraendert (Fassung 9). Bench 32.

Nutzer: "manchmal bleibe ich, wenn ich aus dem Spiel zurueck ins
Frontend gehe, im OSD haengen, seitdem wir das schneller gemacht haben
... habe den Eindruck, Scrollen ist auch etwas schlechter geworden, vor
allem nach einem Spiel ... das mit dem kuerzeren OSD beim Einschalten
merke ich nicht."

BEFUNDE:
- Rueckkehr: EIN F9 (back_to_frontend()), danach sah niemand nach. Beim
  Start ist das seit Build 148 abgesichert (_konsole_sichern(), nur nach
  dem Start), beim Beenden seit Build 169 (F12 mit Lastmessung). MiSTer
  startet nach einem Core neu (exec, gleiche PID); CORENAME=MENU steht
  frueh in user_io_init(), eingerichtet ist er danach. Seit Build 344
  kommt das F9 1 s nach MENU. Haengt man im OSD, kommt man nicht heraus:
  das Frontend hat die Eingabegeraete gegriffen.
- Laut MiSTer-Quelltext SCHALTET F9 UM (menu.cpp:
  video_fb_enable(!video_fb_state())) - ein Nachfassen ohne Messung
  koennte ein sichtbares Bild wegnehmen. Deshalb Lastmessung und zwei
  Fenster.
- ROM-Waechter: `_rom_beobachten()` lief in JEDER Runde des Ruhemoments,
  ohne nav_active-Pruefung - der Blick (seit Build 361 alle 4 s statt
  20 s) also auch zwischen zwei Schritten einer gehaltenen Taste. Das
  Handbuch versprach "nur, wenn du gerade nichts tust".
- Startweg: Bench 32 zeigte "OSD zu sehen 40468 ms" ohne Python-Zeile -
  das war der Bench selbst (per SSH 40 s nach dem Einschalten, also in
  den 120 s), er hatte die echte Messung ueberschrieben.
- Bench 32 sonst: Q/U gleich oder besser als Bench 31 (Liste 24,6 statt
  27,1 ms; U Liste 68,5 statt 75,7 ms) - im Bench kein schlechteres
  Scrollen; der Bench laeuft aber ohne vorheriges Spiel.

AENDERUNGEN:
- `fe/rueckkehr_wache.py` (neu): `RueckkehrWache` (FENSTER 1 s,
  SCHWELLE 25 %, HOCH_NOETIG 2, RUHIG_NOETIG 2, MAX_F9 3, NACH_F9 0,6 s,
  DAUER 15 s; Ergebnis ok/nachgefasst/aufgegeben/core/gestoppt/
  ohne_messung/zeit/fehler), `MisterCPU` (PID ueber cmdline[0], neu
  suchen, wenn weg).
- `frontend.py`: `back_to_frontend()` ruft am Ende
  `_rueckkehr_wache_starten()` (eigener Faden "rueckkehr-wache", F9 nur,
  solange nicht gestoppt, danach `_f9_aufraeumen_ab`);
  `_rueckkehr_wache_stoppen()` am Anfang von open_osd(), run_core(),
  run_script() und vor dem F12 beim Beenden; eine neue Rueckkehr stoppt
  die alte Wache. ROM-Waechter im Ruhemoment nur `not nav_active` und
  nach `ROM_BLICK_RUHE` = 1 s ohne Eingabe.
- `fe/startweg.py`: `speichern(..., schnellstart=)` - nur ueber den
  Schnellstart, nicht mit --bench, und der erste Start je Einschalten
  gewinnt (Feld "menu"). Pfade zur Laufzeit aufgeloest.
- PRUEFUNGEN: `test_rueckkehr_wache.py` (neu: kuenstliche Uhr und Last,
  Lastspitze, hoch-ruhig-hoch, MAX_F9, Core/Stopp/keine Messung/Fehler,
  MisterCPU mit falschem /proc, Frontend mit echtem Faden, Stopp-Stellen,
  ROM-Blick-Bedingung), `test_schnellstart.py` (Bench speichert nie,
  erster Start gewinnt, neues Einschalten ersetzt), `test_romwacht.py`
  (Fenster fuer die Quelltextpruefung 4500 Zeichen).

## Nachtrag Build 364 - das fruehe F9

**Stand:** 29.11.2026, `Dragend_Build_364.zip` (build_id
`2026-11-28-364`). Version bleibt 5.1. Bench 32.

Nutzer, mit dem ersten echten Startweg (Build 363):
`STARTWEG: Menue bereit -> Python 1.41 s, Programm geladen 0.68 s
(Zwischenspeicher: ja), bis F9 1.63 s, F9 -> erstes Bild 0.45 s, OSD zu
sehen ca. 3.73 s` - "das MiSTer-OSD sehe ich immer noch beim Starten".

- Der Zwischenspeicher wirkt (0,68 s fuer 1,2 MB Code). Das OSD steht
  aber, bis F9 ankommt, und F9 kam nach Laden + Modulen + halbem
  Konstruktor. Das F9 braucht nichts davon.
- `dragend_frontend.py` `frueh_f9()`: sofort nach dem Start von Python,
  VOR dem Laden. Nur mit `DRAGEND_FRUEH_F9=1` (setzt nur
  frontend_boot.sh; wird nach dem Lesen geloescht), nur bei
  CORENAME=MENU, nur wenn MiSTers Prozess fuer die Messung gefunden
  wird, nur auf eine Tastatur (`tastatur_geraet()`: "keyboard" im Namen,
  sonst kbd-Handler, nie "MiSTer virtual"; geschrieben wird wie in
  fe/input.py inject() ins evdev-Geraet, 0,05 s je Richtung).
  Danach cursor_blink 0. Merkt t (monotonic), MiSTer-CPU, PID, Boot-Zeit.
- `frontend.py` `_start_f9()` statt `enter_console_mode(nachlauf=False)`
  im Konstruktor: Last seit dem fruehen F9 (mindestens 0,6 s, normal
  rund 2 s) < 25 % -> kein zweites F9 (F9 schaltet um!), sonst oder ohne
  Messung wie bisher. Die load-gesteuerten Nachfasser beim Start
  (`_konsole_sichern()`) bleiben.
- `frontend_boot.sh`: `sleep 0.5` statt 1; `export DRAGEND_FRUEH_F9=1`.
- `fe/startweg.py`: `frueh` - das OSD endet beim fruehen F9; Log
  "F9 schon vom Schnellstart (nach x s)", Bench-Zeile.
- Erwartung: OSD etwa 0,5 + 0,4 (Python) + 0,1 s = rund 1 s, danach
  rund 2,5 s schwarze Konsole bis zum ersten Bild. Kommt das F9 zu frueh
  und MiSTer nimmt es nicht an: wie vorher (3,7 s).
- PRUEFUNGEN: `test_schnellstart.py` Test 9 (Geraetewahl, Bedingungen,
  einmalige Erlaubnis, die geschriebenen Ereignisse, Konstruktor in drei
  Lastfaellen und ohne fruehes F9, Startweg).
- Suite: 230, alle gruen (test_ruckler_posten einmal rot unter Volllast -
  eine Zeitmessung, allein dreimal gruen, auf dem Stand vor dem Build
  ebenso). Mutationen (`mut364`): 14 von 15 rot; "ohne PID trotzdem" ist
  gleichwertig (ohne PID liefert mister_cpu() None, und das bricht
  ebenso ab).

## Nachtrag Build 365 - das fruehe F9 im richtigen Moment

**Stand:** 29.11.2026, `Dragend_Build_365.zip` (build_id
`2026-11-28-365`). Version bleibt 5.1. Bench 32.

Nutzer, nach Build 364:
`Start: F9 vom Schnellstart sitzt nicht (MiSTer bei 103%) - F9 wie bisher`
`STARTWEG: Menue bereit -> Python 0.92 s, ... OSD zu sehen ca. 3.35 s`

- Das fruehe F9 ging 0,92 s nach "Menue bereit" raus und MiSTer zeichnete
  danach 2,4 s lang weiter sein OSD (103 %) - es ist nicht angekommen.
  MiSTer-Quelltext: CORENAME schreibt `SetUARTMode()` in `user_io_init()`;
  die Eingabegeraete oeffnet `input_poll()` (input.cpp, opendir
  /dev/input, open "/dev/input/eventN") erst in der Hauptschleife.
- `dragend_frontend.py`: `FruehF9` - eigener Faden "frueh-f9", prueft
  alle 50 ms `main_hat_offen()` (readlink auf /proc/<pid>/fd/*), dann
  0,1 s warten, MiSTer-CPU merken, `f9_schreiben()`. FRIST 4 s, danach
  ohne F9 mit Grund. `abwarten()` fuer den Konstruktor (bricht ab, wenn
  es zu lange dauert; laesst ein laufendes Druecken zu Ende kommen).
- `frontend.py` `_start_f9()`: holt das Ergebnis ab (`FRUEH_F9_WARTEN_MAX`
  1,5 s), Log "Start: fruehes F9 auf ... nach x s offen" oder "kein
  fruehes F9 (Grund)"; danach wie Build 364 (Lastmessung, kein zweites
  F9, wenn es sass).
- PRUEFUNGEN: `test_schnellstart.py` Test 9: falsches /proc mit fd-Links;
  nach der Frist kein F9; im Faden erst nach dem Oeffnen; Abbruch durch
  den Konstruktor auch nicht nachtraeglich.
- Suite: 230 gruen. Mutationen (`mut365`): 7 von 7 rot ("Abbruch egal"
  erst nach einer zusaetzlichen Pruefung: der Faden endet nach dem
  Abbruch sofort, nicht erst nach der Frist).

## Nachtrag Build 366 - das fruehe F9 fasst nach

**Stand:** 29.11.2026, `Dragend_Build_366.zip` (build_id
`2026-11-28-366`). Version bleibt 5.1. Bench 32.

Nutzer, nach Build 365:
`Start: fruehes F9 auf /dev/input/event0 - MiSTer hatte das Geraet nach 0.01 s offen`
`Start: F9 vom Schnellstart sitzt nicht (MiSTer bei 106%) - F9 wie bisher`

- Das Geraet war offen, das F9 ging raus, MiSTer zeichnete trotzdem
  weiter sein OSD. Zwei Moeglichkeiten, die ich aus der Ferne nicht
  trennen kann: (a) event0 ist nicht das Geraet, auf das das Frontend
  selbst schreibt (der Schnellstart hatte eine eigene, einfachere Wahl
  ohne die Ausschlussregeln aus fe/input.py), oder (b) MiSTer nimmt das
  F9 so frueh noch nicht an bzw. macht es wieder zunichte (Quelltext:
  `video_menu_bg()` endet mit `video_fb_enable(0)`, gerufen u.a. aus
  user_io beim Laden des Menue-Cores und aus `video_reinit()`).
- (a): `geraet_wie_frontend()` - `fe.input.scan_devices()` und dieselbe
  Reihenfolge wie `InputManager.inject_ziel()`; Name ins Log.
- (b): `FruehF9` fasst nach - nach jedem F9 Fenster von 0,4 s, zwei auf
  Anschlag (>= 25 %) -> erneut, hoechstens `MAX_F9` = 4. `versuche`
  (Sekunden seit Start des Fadens) und `lasten` (je Fenster) ins
  Ergebnis; der Konstruktor loggt beides. `FRUEH_F9_WARTEN_MAX` 0,3 s:
  der Konstruktor bricht den Faden ab und misst ab dem LETZTEN Druck.
- Die naechste Logzeile beantwortet beide Fragen: welches Geraet, und ab
  welchem Druck die Last faellt.
- PRUEFUNGEN: `test_schnellstart.py` Test 9: Geraetewahl (fe.input,
  Rueckfall), Nachfassen mit kuenstlicher Uhr und MiSTer-Last (sitzt
  sofort / beim zweiten / eine hohe Messung allein / nie / Abbruch).
- Suite: 230 gruen. Mutationen (`mut366`): 7 von 7 rot ("Abbruch im
  Messen egal" erst nach der Pruefung, dass nach dem Abbruch keine
  Messung mehr laeuft).

## Nachtrag Build 367 - die Vorfuehrung spielt, das fruehe F9 trifft schneller

**Stand:** 30.11.2026, `Dragend_Build_367.zip` (build_id
`2026-11-28-367`). Version bleibt 5.1. Bench 32.

Nutzer, Log nach Build 366: `fruehes F9 auf /dev/input/event0 (Logitech
Wireless Keyboard PID:4023) - ... F9 bei 0.23, 1.18 s, MiSTer-Last je
0,4 s: 103%, 95%, 2%; sitzt nach 2 F9` und `STARTWEG ... OSD zu sehen ca.
2.42 s` (vorher 3,33 s); `inject(67) -> /dev/input/event0` - dasselbe
Geraet wie das Frontend. Dazu: "die Vorfuehrung besser: durch die
SNES-Liste scrollen, Super Mario World starten, zurueck ins Frontend,
Anleitung oeffnen, blaettern, zurueck, Testbericht oeffnen und
schliessen" - "Zeitmaschine eventuell auch?"

- Fruehes F9: `FruehF9.FENSTER` 0,2 s (vorher 0,4), `MAX_F9` 6 (vorher 4).
- `fe/vorfuehrung.py`: neues Kapitel 3 "EIN SPIEL - VON DER LISTE UND
  ZURUECK" (Kapitel 3-6 werden 4-7). Stationen: `_snes_live` (Kategorie
  mit Systemkey SNES, Liste ohne Core-Frage geoeffnet, `scroll_ziele()`:
  grosse Spruenge, die letzten 8 einzeln, ueber
  `BENCH.zeichen_funktion()`), `_spiel_live`
  (`Frontend.vorfuehrung_spiel_starten()`), `_anleitung_live`,
  `_heft_live` (nur mit bekannter Kultboy-Zuordnung - sonst waehlte die
  Vorfuehrung bei mehreren Treffern blind und merkte sich das),
  `_zeitreise_live` (nur vorbereitet; Rad in Zehnern und Einzeln bis
  `ZEITREISE_JAHR` 1991, Effekt mit einer Hand, die nichts drueckt, Liste
  des Jahres, dann Gegenwart bzw. das vorherige Jahr). `spiel_finden()`:
  genau "super mario world", sonst ein Name, der so beginnt, sonst KEINS.
  `Ablauf`: DEMO._Hand mit festem Drehbuch - die Hand rechnete die
  naechste Taste je Aufruf ab "jetzt", und der Anleitungs-Betrachter
  fragt mit timeout=0.
- `frontend.py`: `run_core(..., vorfuehrung=Sekunden)` - Ende ueber
  `wait_game_exit(bis=)`, dann wie die Pad-Kombination; ohne
  Spielzeit/Jahr/Tagebuch/versteckte Erfolge, ohne Rueckkehr-Messung,
  RA-Bilanz und "Wie war's?". `vorfuehrung_spiel_starten()`: Standard-Core
  ohne Fragen (`CORES.aufloesen_spiel`, `write_mgl`).
- `fe/input.py`: `wait_game_exit(bis=None)` liefert "vorfuehrung".
- Texte: sieben Kapitel (Menue, System erklaert, Handbuch, Manual).
- PRUEFUNGEN: `test_vorfuehrung_spiel.py` (neu), `test_schnellstart.py`
  (Szenario relativ zu FENSTER).
- Suite: 231 gruen. Mutationen (`mut367`): 13 von 13 rot (die
  Zeitpruefung im Ablauf-Test grosszuegiger, und "unvorbereitet" prueft
  jetzt, dass gar nicht erst vorbereitet wird).

## Nachtrag Build 368 - die Vorfuehrung findet das Spiel im Unterordner

**Stand:** 30.11.2026, `Dragend_Build_368.zip` (build_id
`2026-11-28-368`). Version bleibt 5.1.

Nutzer: "Spiel wurde nicht gestartet, keine Anleitung gezeigt, kein Test
- oder weil die ROM Super Mario World (USA) heisst? Oder weil die ROM in
einem Unterordner ist?" - Der Name passt (`grundname()` -> "super mario
world", gepruefte Zusage). Der Unterordner war es: `_snes_live` suchte
nur in `_display_items()` der obersten Ebene; ohne Fund blieb `_spiel`
None, und Spiel, Anleitung und Heft-Test sind davon abhaengig.

- `spiel_pfad_finden()`: Breitensuche ueber den Kategoriebaum (Ordner
  alphabetisch, hoechstens 6 tief), genauer Name zuerst, sonst ein
  Praefix-Treffer; liefert die Ordnerliste.
- `_snes_live`: blaettert zu jedem Ordner (`kind == "folder"`,
  `arg == Ordnername`), geht hinein wie die Taste OK
  (`_nav_position_stack` + `nav_path`), dann zum Spiel.
- `lauf()`: stellt zusaetzlich `_nav_position_stack` wieder her; Listen
  werden als Abzug gesichert.
- PRUEFUNGEN: `test_vorfuehrung_spiel.py` (Unterordner, tiefer genauer
  Treffer gegen flachen Praefix, Rueckweg, Wiederherstellung).
- Suite: 231 gruen. Mutationen (`mut368`): 5 von 6 rot; "Liste nicht als
  Abzug" ist gleichwertig (Kapitel 3 setzt `nav_path` und den Stapel neu,
  statt die alten Listen zu veraendern - der Abzug ist reine Vorsicht).

## Nachtrag Build 369 - Spielstaende sichern, Speicherplatz, "Was macht das?"

**Stand:** 30.11.2026, `Dragend_Build_369.zip` (build_id
`2026-11-28-369`). Version bleibt 5.1.

Nutzer waehlte drei Vorschlaege: Spielstaende sichern (USB/NAS, woechentlich,
einzeln zurueck mit Rueckfrage), Speicherplatz-Uebersicht, Erklaerung
direkt im Menue.

- `fe/spielstaende.py`: Spiegel `<Ziel>/Dragend_Spielstaende/aktuell/`,
  nur Geaendertes (Groesse + Zeit, 2 s FAT-Raster), im Spiegel nie
  loeschen, ersetzte Fassungen nach `alt/<Zeitpunkt>/` (letzte 10),
  Platzpruefung vor dem ersten Byte, Abbruch zwischen zwei Dateien
  (`abbrechen()` in `run_core`), Sperre gegen zwei Laeufe, atomar ueber
  `.tmp` + `os.replace()`. `zurueckspielen()` legt den Stand der Karte
  vorher nach `alt/<Zeitpunkt>_vor_zurueckspielen/` und weist `..`,
  absolute Pfade und fremde Quellen ab. Ziele aus `/proc/mounts`
  (`/media/usb*`, Netz-Typen unter `/media/`), nie die Karte.
- `fe/speicherplatz.py`: `statvfs` je Laufwerk, `ort_fuer()` ueber den
  laengsten Einhaengepunkt (NAS unter `/media/fat/cifs` ist nicht "SD"),
  `Zaehler` im eigenen Faden, `fertig` auch nach einem Fehler.
- `fe/system_texte.py`: die Texte der System-PDF wandern aus
  `tools/system_erklaert.py` ins Frontend (das Werkzeug liest sie von
  dort), dazu `erklaerung_zu(kind)` und `gruppe_zu(schluessel)`.
- `frontend.py`: `spielstaende_bildschirm()` (Rueckfrage "Nein" zuerst,
  bei NEUERER Karte zweimal), `speicherplatz_bildschirm()`,
  `_spst_auto_pruefen()` im Ruhemoment (Takt 600 s, Ruhe 60 s, Faden),
  Kontextpunkt "Was macht das?" nur im Systemmenue (Aktion oder
  Gruppenordner der obersten Ebene). Log des fruehen F9 nennt das echte
  Fenster (0,2 s statt fest "0,4 s").
- PRUEFUNGEN: `test_spielstaende.py`, `test_speicherplatz.py` (neu),
  `test_kontextmenue.py` erweitert.
- Suite: 233 gruen. Mutationen (`mut369`): 31 von 31 rot (zwei erst nach
  schaerferen Tests: "Nein nicht zuerst" lief bei NEUERER Karte in die
  zweite Rueckfrage, "Gruppe auch tiefer" pruefte mit einem Namen, der
  keine Gruppe ist).

## Nachtrag Build 370 - Version 5.2

**Stand:** 30.11.2026, `Dragend_Build_370.zip` (build_id
`2026-11-28-370`). **Version 5.2.**

Nutzer nach dem Test von Build 369: "klappt alles, weiter mit 5.2".

- Versionsnummer an allen Stellen, die `test_version_einheitlich.py`
  prueft: `VERSION`, `frontend/VERSION`, `FRONTEND_VERSION` in
  `fe/update_check.py`, Dateikopf von `frontend.py`, Kopfzeile beider
  READMEs. Wer noch 5.1 hat, bekommt damit das Update-Popup.
- READMEs: "Neu in v5.2" / "New in v5.2" (Builds 339-370 in sechs
  Zeilen). Changelogs: Abschnitt v5.2 mit allem aus "Nach v5.1", darueber
  ein leerer offener Kopf "Nach v5.2".
- Einsteiger-Anleitung DE/EN: Titelblatt und Fusszeilen 5.2, im Kapitel
  "Wenn etwas nicht klappt" zwei Zeilen (Spielstaende sichern,
  Speicherplatz); beide PDFs neu, weiter 11 Seiten.
- PRUEFUNG: `test_version_einheitlich.py` prueft jetzt auch Titelblatt
  und jede Fusszeile der Einsteiger-Quellen (24 Stellen, die bisher
  niemand pruefte).
- Suite: 233 gruen. Mutationen (`mut370`): 7 von 7 rot.

## Nachtrag Build 371 - der Weihnachts-Schnee, fluessiger und beim Bedienen

**Stand:** 01.12.2026, `Dragend_Build_371.zip` (build_id
`2026-11-28-371`). Version 5.2.

Nutzer: "Kriegen wir die Weihnachtsdeko fluessiger? Oder dass es waehrend
der Bedienung weiter laeuft?" - Einschaetzung: fluessiger ja; beim
Bedienen bei einzelnen Tasten ja, beim gehaltenen Blaettern nicht (der
Weg ist ueber viele Builds auf "ohne Ruckeln" gebracht). "Machen".

- `fe/weihnachten.py`: `SCHNEE_TAKT` 1/30 s (vorher 0,05). Jede Flocke hat
  einen festen Schritt in ganzen Bildpunkten; langsamere ruecken alle n
  Bilder um genau einen (mit Versatz). Vorher Tempo * dt, gerundet -
  bei 1,5 Punkten je Bild abwechselnd 1 und 2. `schritt(dt)` geht ein
  Bild weiter (dt > 0), ein spaetes Bild verlangsamt statt zu springen.
  `SCHNEE_RUHE` 0.
- `fe/framebuffer.py`: `vor_flip` - ein einmaliger Haken, den
  `flip()`, `flip_rows()` und `flip_rechtecke()` vor dem Kopieren
  aufrufen; zurueckgegebene Rechtecke gehen mit auf den Schirm. Ein
  Fehler darin kostet kein Bild.
- `frontend.py`: `_schnee_weg(sanft=True)` (in `draw()`, vor
  `return act` in `next_action()`, vor dem Nachzeichnen) raeumt nur im
  Puffer; `_schnee_vor_flip()` setzt die Flocken beim Neuzeichnen der
  Seite an derselben Stelle wieder ein (Rechtecke mit), sonst - ein
  Fenster, eine Hinweisbox, eine andere Seite - gehen die geraeumten
  Stellen mit. Kein Flip dazwischen: `_schnee_offen_aufloesen()` im
  naechsten Takt. Gehaltene Taste: wie bisher ganz weg. Kurz nach einer
  Taste (`_nav_active()`): liegt still. Der Takt laeuft fest
  (`_schnee_zeit + TAKT`), und die Leerlaufrunde wacht auch auf, wenn
  gleich wieder Schnee kommt.
- `fe/bench.py`: Abschnitt W - ein Schneebild (Median, laengstes, Anteil
  am Takt) und ein Tastendruck ohne/mit liegendem Schnee. Schaltet die
  Deko nur fuer sich ein. Am PC: 0,30 ms je Bild bei 1080p, +0,29 ms je
  Tastendruck.
- PRUEFUNGEN: `test_weihnachten.py` (sanft raeumen und wieder einsetzen,
  Fenster, flip_rows, kein Flip, liegt still, gehaltene Taste, Fehler im
  Haken, gleichmaessige Schritte, Bench W).
- `test_kacheln_nachladen.py`: das Fenster um `_nachzeichnen_vorbereiten()`
  von 200 auf 300 Zeichen (davor stehen jetzt zwei Zeilen Schnee).
- Suite: 233, davon 232 gruen im Lauf, `test_kacheln_nachladen` nach der
  Anpassung einzeln gruen. Mutationen (`mut371`): 18 von 18 rot (drei erst
  nach schaerferen Tests: die langsamen Flocken, flip_rows aus einem
  Fenster, doppelt gezeichnete Flocken ohne die Aufloesung im Takt).

## Nachtrag Build 372 - Schnee bleibt beim Druecken, Bootlogo als MiSTer-Hintergrund

**Stand:** 01.12.2026, `Dragend_Build_372.zip` (build_id
`2026-11-28-372`). Version 5.2.

Nutzer: "sieht schon gut aus, fluessiger - und dass es beim Tastendruck
nicht verschwindet, kriegen wir nicht hin?" und "anstatt den Hintergrund
beim Start zu sehen, koennen wir eventuell das Dragend-Intro-Logo frueher
erscheinen lassen? Oder welches gerade ausgewaehlt ist?" -> "machen".

- URSACHE 1: `self.inp.held` wird im Moment des Drueckens gesetzt (mit
  dem Zeitpunkt der ersten Wiederholung in `held[2]`). Jeder normale
  Druck galt damit als "gehalten" -> hart weggeraeumt.
  `_schnee_gehalten()` gilt jetzt erst ab `held[2]`.
- URSACHE 2: Hoch/Runter zeichnet ueber `_draw_navigate_cats/_items`,
  nicht ueber `draw()` - der Flip kam ohne `_schnee_im_draw`, die
  Flocken wurden geraeumt statt wieder eingesetzt. Die beiden und
  `draw_page_cats/_items` melden sich jetzt als Neuzeichnen.
- `fe/menu_bild.py`: Art "bootlogo" im Merker (`art`, `fuer` =
  [Breite, Hoehe, Logo-Datei oder Wahl]), `bild_mitte_bauen()`,
  `ersetzen()` (nur unser Bild), `fuer()`. `zustand()` kennt "bootlogo".
- `frontend.py`: `_bootlogo_platz()` - EINE Rechnung fuer Intro und
  Bild (Stelle wie seit Build 326, per Test festgehalten);
  `_menu_bild_bootlogo_png()` in der Aufloesung des Frontends;
  `_intro_wie_menubild()` -> Intro ohne Flackern (nur das volle Bild,
  0,55 s); `_menu_bild_bootlogo_pruefen()` nach Bootlogo-Wechsel und
  einmal je Aufloesung im Leerlauf (PNG im Faden). Umschalten: MiSTers
  eigener -> Dragend -> Bootlogo -> MiSTers eigener. Zufall/neutral:
  schwarze Flaeche.
- ATTRACT-MODUS (Nutzer, waehrend des Builds: "wenn der Attract-Modus
  laeuft, faellt kein Schnee mehr - geht das dort nicht?"): er raeumt
  nicht mehr weg, der Schnee-Takt laeuft im Attract-Zweig von
  `next_action()` mit, und der Leerlauf wacht dort im Takt des Schnees
  auf statt nur jede Sekunde. Das naechste Spiel zeichnet `draw()` - der
  Schnee bleibt dabei liegen. `_schnee_moeglich()` und
  `_schnee_einsetzen_erlaubt()` lassen den Attract-Modus zu.
- System-PDF: Text "MiSTer-Hintergrund" (unter 420 Zeichen).
- PRUEFUNGEN: `test_weihnachten.py` (Druck ohne Wiederholung, Hoch/Runter
  ueber den leichten Weg, Attract-Modus), `test_menu_bild.py` (Bootlogo-Stellung,
  Bildpunkte wie das Intro, Flackern nur ohne passendes Bild, neu bauen,
  Zufall, Raender, fremdes Bild bleibt).
- Suite: 233 gruen. Mutationen (`mut372`): 20 von 20 rot (vier erst nach schaerferen Tests:
  der Attract-Takt,
  die Stelle des Intros, ersetzen() bei fremdem Bild, die Raender).

## Nachtrag Build 373 - der ROM-Waechter misst im eigenen Faden

**Stand:** 01.12.2026, `Dragend_Build_373.zip` (build_id
`2026-11-28-373`). Version 5.2.

Nutzer: "warum stockt der Schnee alle 5 Sekunden kurz?" - Einschaetzung:
der Blick des ROM-Waechters (alle `ROMWACHT_TAKT` = 4 s, ein
`getmtime()` je Systemordner auf Karte, USB und NAS, dazu der
Fingerabdruck) haelt den Hauptlauf an; ueber USB/NAS bis zu einer halben
Sekunde. Gegenprobe des Nutzers: "ja, ist der ROM-Waechter".

- `fe/romwacht.py`: `pruefen()` getrennt in `messen()` (nur Dateisystem,
  aendert nichts - darf in einem Faden laufen) und `auswerten()` (der
  ganze Zustand, Hauptlauf). `pruefen()` = beides wie bisher.
  `pruefen_im_faden()`: liefert die Meldung eines FERTIGEN Blicks;
  ist einer faellig und keiner unterwegs, startet er einen Faden
  "romwacht". Zeit des Blicks ist sein Start (`letzter_blick`,
  `letzte_bewegung`) - das Nachlesen wartet weiter auf "ein Blick nach
  der letzten Bewegung". `merken()` erhoeht eine Generation; eine
  Messung von vorher wird verworfen (im Faden unter der Sperre).
- `frontend.py`: `_rom_beobachten()` ruft `pruefen_im_faden()`.
  inotify bleibt, wie es war (nicht blockierend).
- PRUEFUNGEN: `test_romwacht.py` Test 7 (ein NAS mit 0,3 s: der Aufruf
  wartet nicht; kein zweiter Faden, auch wenn der Takt um ist; Ergebnis
  beim naechsten Aufruf; Zeit = Start; eigene Uhr; nach `merken()` zaehlt
  eine laufende Messung nicht; Fehler im Faden; mit und ohne Faden
  dieselbe Meldung), `test_rom_auto.py` (Attrappe), Quelltextpruefung in
  `test_romwacht.py`.
- Suite: 233 gruen. Mutationen (`mut373`): 7 von 8 rot; "keine Generation" im Hauptlauf ist
  gleichwertig - der Faden prueft dieselbe Generation unter der Sperre,
  und `merken()` leert ein schon abgelegtes Ergebnis.

## Nachtrag Build 374 - Schnee in C, kein Flackern beim Halten, schmale Markierung, Vorfuehrung laenger

**Stand:** 01.12.2026, `Dragend_Build_374.zip` (build_id
`2026-11-28-374`). Version 5.2.

Nutzer, mit Bench 32 und Fotos: "der Schnee flackert beim Gedrueckthalten,
Schnee im Attract-Modus geht super, alte Projekt-Notizen loeschen,
Stocken beim ROM-Waechter ist weg; bei der Vorfuehrung koennte Super
Mario World ruhig 20-30 Sekunden laufen, und bevor du die Anleitung
zeigst kurz 2 Sekunden laenger warten und den Testbericht auch 2 Sekunden
laenger. Mit Hintergrundbild sind die Markierungsbalken viel laenger als
die Schrift." (Projekt-Notizen geloescht.)

- BEFUND Bench 32, Abschnitt W: ein Schneebild 34,12 ms (102 % des Takts),
  Tastendruck +16 ms. Am PC 0,3 ms - Faktor ~100.
- `fe/weihnachten.py`: schneller Weg ueber libdragend - die Flaechen der
  Flocken (`_flaechen()`, gleiche Zeilen zusammengefasst) werden in einen
  eigenen Puffer gerettet (`rechtecke_kopieren`), gefuellt
  (`rechtecke_farben`) und beim Wischen mit dem Feld vom letzten Bild
  zurueckgeschrieben. Hat jemand dazwischen geflippt (Flip-Protokoll),
  werden nur die Flocken in diesen Bereichen vorsichtig in Python
  zurueckgeschrieben. Ohne libdragend: der alte Python-Weg.
  `naechstes_bild()`: alter und neuer Platz einer Flocke ein Rechteck.
  `ausduennen()`: die fernen Flocken zuerst.
- `fe/framebuffer.py`: `_flip_merken()` an allen fuenf `flip_gen += 1`,
  `geflippt_seit(gen)` (None = Vollbild oder zu weit zurueck).
- `fe/art.py`: `c_feld()` (array statt ctypes-Konstruktor), `feld_kopieren()`,
  `feld_fuellen()`; `rechtecke_kopieren()` baut sein Feld ueber array.
- `frontend.py`: `_schnee_gehalten()` merkt sich den Druckbeginn - held[2]
  ist die NAECHSTE Wiederholung und lag zwischen zwei Wiederholungen
  wieder in der Zukunft (daher das Flackern). Kostet ein Bild mehr als
  `SCHNEE_TEUER` (30 %) des Takts, 15 % Flocken weniger (mindestens 16).
  `_markier_breite()`: mit Hintergrundbild nur Schrift + Rand - in
  `_draw_cat_row`, im Puls-Takt der Hauptseite und in `draw_list_row`
  (der Balken wird dort jetzt nach der Beschriftung gezeichnet; die
  Laufschrift behaelt die volle Breite).
- `fe/vorfuehrung.py`: `SPIEL_SEKUNDEN` 25, `NACH_SPIEL` 3,5 (vorher 1,5),
  `HEFT_ERSTER` 4 (vorher 2), Schritt "heft" 20 statt 18.
- `fe/bench.py`: Abschnitt W in Teilen (schritt, wischen, zeichnen, flip)
  und mit dem Weg (libdragend/Python).
- PRUEFUNGEN: `test_weihnachten.py` Test 10, `test_markierung_schmal.py`
  (neu), `test_vorfuehrung_spiel.py`.
- Suite: 234 gruen. Mutationen (`mut374`): 18 von 18 rot.

## Nachtrag Build 375 - Empfehlung: Update All fuer Boxarts, Screenshots und Anleitungen

**Stand:** 02.12.2026, `Dragend_Build_375.zip` (build_id
`2026-11-28-375`). Version 5.2.

Nutzer: "Ich haette gerne noch in der Anleitung oder Beschreibung drin
stehen, dass bevorzugt die Anleitungen, Boxarts und Screenshots ueber
Update All am besten geeignet sind fuers Frontend."

- README (de/en): eigener Abschnitt "Empfohlen: Boxarts, Screenshots und
  Anleitungen ueber Update All" direkt nach dem Installieren.
- Handbuch/Manual: Abschnitt 6 bekommt den Unterabschnitt "Empfohlen ..."
  (wo die Dateien landen, warum sie passen, was alles genutzt wird);
  8s-3 (Anleitung zum Spiel) verweist darauf.
- PDF-Quellen: Installation (Weg 2 heisst jetzt "EMPFOHLEN", der Text
  nennt Game Artwork DBs und Anleitungen), Einsteiger ("Woher die Cover
  kommen"), Kurzanleitung ("Cover laden") - je de/en; alle sechs PDFs neu
  gebaut, Seitenzahl unveraendert, Seiten angesehen.
- Die Bezeichnungen der Update-All-Eintraege werden bewusst mit "koennen
  je nach Fassung etwas anders heissen" genannt - sie sind nicht unsere.
- `fe/system_texte.py`: Erklaerung zu "Boxarts nachladen", System-PDF neu.
- PRUEFUNG: `tools/test_update_all_empfehlung.py` (neu). Mutationen
  (`mut375`): 4 von 5 rot; "EN ohne manuals" bleibt gruen, weil die
  englische README die Anleitungen im selben Absatz ein zweites Mal nennt.

## Nachtrag Build 376 - Kultboy mehrseitig mit L/R, Miniaturen ueber CRT/HDMI und je Kategorie

**Stand:** 03.12.2026, `Dragend_Build_376.zip` (build_id
`2026-11-28-376`). Version 5.2.

Nutzer: "Mario Kart 64 hat zwei Testberichtseiten in der Maniac-Ausgabe,
die zweite wird mir nicht angezeigt ... mit L und R umblaettern am Joypad,
an der Tastatur natuerlich nicht" - dazu die Adressen `...&id=27557` und
`...&id=27557&s=2`. Und: "wenn ich zwischen CRT und HDMI wechsle ...
muessen die Covers neu gemacht werden? ... nicht alle Kategorien
beruecksichtigt - das sollten wir einmal kontrollieren!"

- `fe/kultboy.py`: `seitenzahl()` liest die Links `site=t&id=<Test>&s=<N>`
  (ohne `&st=`, das ist das Kommentar-Blaettern), `seiten_url()`,
  `alle_scans()` holt jede Seite einmal; faellt eine weitere aus, bleibt
  das Vorhandene. Die Kennung beim Abruf bleibt der Browser-Name.
- `fe/input.py`: `letzter_code` (Taste hinter der letzten Aktion, auch bei
  der Wiederholung), `schulter(act)` - nur BTN_TL/BTN_TR.
- Heft-Betrachter: L/R am Pad blaettern immer (auch vergroessert), die
  Pfeiltasten/das Steuerkreuz verschieben wie bisher, Select blaettert.
- `fe/art.py`: `_schluessel_pfad()` - `/media/usbN/` geht als `/media/usb*/`
  in den Schluessel (Groesse und Zeit bleiben drin); unter dem alten
  Schluessel Liegendes wird einmal je Sitzung umbenannt. Pfade auf der
  Karte behalten ihren Schluessel bitgenau.
- `fe/art.py`: `thumb_cache_grenze()` = max(150000, Bedarf + 15 %),
  hoechstens 600000; den Bedarf schreibt "Miniaturen vorbereiten" vor dem
  Rechnen als `bedarf.txt` je Modus. Mit Coverflow sind es 7 Kaesten je
  Cover - bei 28000 Covern 196000, mehr als die alte Grenze.
- `frontend.py`: `_vorbereitung_geo()` und `_knoten_eintraege()`
  herausgeloest; `miniaturen_bilanz()` zaehlt je Kategorie mit denselben
  Kaesten wie der Durchlauf; `miniaturen_pruefen_bildschirm()` (System ->
  Cover & Spieldaten -> "Miniaturen pruefen (je Kategorie)"), Ergebnis auch im Log.
- PRUEFUNGEN: `test_kultboy_seiten.py`, `test_miniaturen_pruefen.py` (neu),
  `test_vorwaermen_alle_ansichten.py` angepasst.
- Suite: 237 gruen. Mutationen (`mut376`): 24 von 24 rot. Unterwegs
  gefunden: `schulter()` stand zuerst zwischen den Dekoratoren und
  `read_action()` (Zaehler und Lesesperre sassen auf der falschen
  Methode) - `test_dialog_wartezeit.py` und `test_eingabe_waechter.py`
  haben es gemeldet; und der Betrachter-Test gab dem Warten auf ein Bild
  Tasten, das Ergebnis hing damit an der Rechnerlast.

## Nachtrag Build 377 - Erste Hilfe, Pad im Xbox-Modus, Update-All-Tipp, genauer Core-Name

**Stand:** 04.12.2026, `Dragend_Build_377.zip` (build_id
`2026-11-28-377`). Version 5.2.

Ausloeser: nach Update All vom 3.12. (MiSTer-Hauptprogramm vom 3.12.,
Linux "#1 SMP Thu Dec 3 20:31:49 CST 2026") starten NES/SNES aus dem
Frontend nicht und L+R+Start+Select geht bei keinem System. Mit dem
Nutzer per SSH eingegrenzt:

- MGL nur mit `<rbf>`: Core startet. MGL mit `<file>` (relativ, absolut,
  delay 2 und 5, genauer Core-Name `_Console/SNES_20260823`): Core startet,
  Spiel wird NICHT geladen; laeuft Dragend nebenher, startet der MiSTer
  teils neu. OSD: geht. RA-Core (`[RA_*] main=MiSTer_RA`, Binary vom
  20.11.): geht. Andere Systeme: gehen. -> Fehler im Hauptprogramm vom
  3.12. (zeitlich: "mgl: start every item with submenu = -1", 2.12.). Die
  Netplay-Fassungen (`SNES_netplay_20261105.rbf`) waren es NICHT.
- Pad "8BitDo Ultimate Wireless / Pro 2 Wired Controller" mit `js0 event3`,
  kein hidraw dafuer (xpad); `os.read(/dev/input/event3)` im Spiel liefert
  nichts (EVIOCGRAB); `CONFIG_USB_MON is not set`. Kein Weg an MiSTers
  Sperre vorbei.

Gebaut:

- `fe/problemloeser.py` (neu): `wurzeln()`, `spiele_orte()`,
  `fremde_orte()` (roms/Spiele/Emulation/..., "Games" auf Laufwerken mit
  Gross/Klein), `falsche_namen()` (ALIAS, samefile gegen exFAT ohne
  Gross/Klein), `arcade_ohne_roms()`, `befunde()` (sortiert PROBLEM >
  HINWEIS > OK), `pads_ohne_zugang()` (js-Geraet ohne `hidraw` am
  Elternknoten), `pad_hinweis_offen/merken()` (`pad_hinweis.json`). Liest
  flach (2 Ebenen, 500 Dateien Deckel), schreibt nur den Pad-Merker.
- `frontend.py`: `erste_hilfe_bildschirm()` (Wartung, ganz oben),
  `_cover_stichprobe()` (20 Spiele je System), `_pads_ohne_zugang_melden()`
  vor der Warteschleife in `run_core()`, `_pad_hinweis_zeigen()` nach
  Rueckkehr ueber das OSD (je Pad einmal), `boxart_nachladen()` mit
  `ua_tipp`, Assistent Schritt 4 mit `lines=[ua_tipp]`, "Miniaturen
  pruefen" mit Tipp bei Kategorien ohne Cover.
- `fe/framebuffer.py`: `ERSATZ` - „ “ ” ‚ ‘ ’ – — → ← … • eins zu eins auf
  zeichenbare Zeichen (vorher "?", auch in den Erklaerungen seit Build 369).
- `fe/cores.py` `genau()`, `fe/launch.py` `write_mgl()`: genauer Core-Name
  in jeder MGL (neueste Datei nach der Regel von `fassungen()`, nie
  `_netplay`; vorhandener genauer Name bleibt; Fehler -> alter Name).
- Doku: Handbuch/Manual 13g (Erste Hilfe), 13h (nach dem MiSTer-Update),
  Einsteiger-PDFs (de/en) Seite 11 mit zwei neuen Zeilen.
- PRUEFUNGEN: `test_erste_hilfe.py`, `test_core_genau.py` (neu).
- Suite: 239 gruen (`test_system_erklaert.py` verlangte die Erklaerung in
  Menue-Reihenfolge - nachgezogen). Mutationen (`mut377`): 19 von 21 rot;
  "falsch: exakte Namen melden" ist gleichwertig (der samefile-Vergleich
  faengt den exakten Namen ebenfalls ab), "genau erst nach Sonderfall" war
  als Mutation kaputt (Syntax) und deckt sich mit "write_mgl ohne genau".

## Nachtrag Build 378 - NES/SNES ueber den RA-Core, solange MiSTer sie nicht laedt

**Stand:** 04.12.2026, `Dragend_Build_378.zip` (build_id
`2026-11-28-378`). Version 5.2. Enthaelt Build 377.

Nutzer: "Solange das nicht behoben ist, kannst du nicht auch, wenn man im
Frontend den Standard-Core waehlt, dafuer einfach den RA-Core starten?
Mir ist aufgefallen, beim Netplay-Core ist das Problem auch bei NES und
SNES."

- `fe/ra_umgehung.py` (neu): `main_version()` liest `$VER:261203` (oder
  `$VER:20261203`) aus `/media/fat/MiSTer`, einmal je Groesse/Zeit;
  `betroffen()` ab `ERSTE_FEHLERHAFTE = 261202` oder bei unbekannter
  Fassung; `system_zu()` NES/SNES (auch `_netplay`, nie Tracker);
  `umleiten()` -> `find_ra_core()`; Schalter `ra_umgehung_aus`.
- `fe/launch.py` `write_mgl()`: vor `genau()` - Standard- und Netplay-Core
  von NES/SNES werden zum RA-Core mit `<setname same_dir="1">RA_...`
  (Log `write_mgl: UMGEHUNG ...`). Alle Startwege laufen hier durch.
- Menue System -> Optionen -> "NES/SNES ueber RA-Core (MiSTer-Fehler):
  AUTOMATISCH/AUS" (`ra_umgehung`), Erste Hilfe: HINWEIS wenn umgeleitet
  wird, PROBLEM wenn es keinen RA-Core gibt.
- PRUEFUNG: `tools/test_ra_umgehung.py` (neu).
- Suite: 240 gruen (`test_core_uebersicht.py` verlangt "Core-Uebersicht"
  direkt unter "Cores" - der Schalter steht deshalb danach). Unter Last
  hing `test_kultboy_seiten.py` Test 4: die echte Eingabe wartet ihre Frist
  mit der eingefrorenen Uhr des Pruefstands ab; der Test bekommt jetzt eine
  Eingabe, die sofort zurueckkehrt. Mutationen (`mut378`): 11 von 11 rot.

## Nachtrag Build 379 - Arcade: eine Zeile je Spiel, die Version beim Start

**Stand:** 04.12.2026, `Dragend_Build_379.zip` (build_id
`2026-11-28-379`). Version 5.2.

Nutzer: "bitte bei Arcade nur eine Version vom Spiel anzeigen und beim
Start auch fragen, welche Version man starten will!"

- `fe/versionen.py`: `ist_arcade()` (Art "core", arg endet auf `.mra`),
  `pfad()` (arg bei "core", erstes Feld bei "game"), `schluessel()` fuer
  Arcade `("ARCADE", Anzeigename)`, Hacks eigen; `_arcade_rang()` - die
  Region steht in Arcade-Namen IN der Datumsklammer ("(World 910522)"),
  REGION_PRIORITY ("(world)") traefe nie; ohne Klammer zuerst.
  `buendeln(..., extra=)`: weitere Fassungen nur zu Titeln der Liste.
- `frontend.py`: `_arcade_alternativen()` liefert auf der obersten Ebene
  der Arcade-Kategorie alle Spiele unter `_alternatives` (rekursiv);
  `_versionen_zum_eintrag()` und `version_waehlen()` ueber `pfad()`;
  `arcade_version_fragen()` im Startweg (`kind == "core"`) vor
  `run_core()` - nur bei mehreren Fassungen, jetzige vorgewaehlt mit "*",
  Wahl gemerkt, B startet nichts; nach "Version waehlen" im Kontextmenue
  (`_version_schon_gewaehlt`) keine zweite Frage.
- PRUEFUNG: `tools/test_arcade_versionen.py` (neu).
- Suite: 241 gruen (`test_versionen.py` Test 1 verlangte seit Build 360
  "Arcade nicht buendeln" - jetzt gewollt anders, die Pruefung sagt es).
  Mutationen (`mut379`): 11 von 12 rot; "extra ohne Gegenstueck" ist
  gleichwertig - eine Gruppe nur aus extra-Fassungen wird nie ausgegeben,
  weil die Ausgabe nur ueber die Eintraege der Liste laeuft.

## Nachtrag Build 380 - L+R+Start+Select ueber den Tastenzustand, fuer jedes Pad

**Stand:** 04.12.2026, `Dragend_Build_380.zip` (build_id
`2026-11-28-380`). Version 5.2.

Nutzer: mit D-Input geht es auch nicht, Switch-Modus auch nicht (nach dem
MiSTer-Linux vom 3.12.); auf das Angebot, mehr Pads zu unterstuetzen: "Ja
machen". Der D-Input-Tipp aus Build 377 war falsch - hidraw wurde nur im
Nintendo-Format ausgewertet.

- `fe/input.py`: MiSTers EVIOCGRAB sperrt die Ereignisse
  (`input_pass_values`), nicht den Zustand (`input_get_disposition` aendert
  `dev->key` vorher) - EVIOCGKEY liest ihn auch bei einem gesperrten
  Geraet. `ZUSTAND_AUSSTIEG`: Gamepad (BTN_TL/TR/SELECT/START: xpad,
  hid-nintendo, hid-generic Gamepad) und Joystick-Klasse (BTN_BASE/BASE2/
  BASE5/BASE6 = Tasten 7/8/11/12, 8BitDo D-Input). `_zustand_kombi()`
  fragt jede Runde von `wait_game_exit()` (vor dem select, also hoechstens
  0,2 s) jedes Geraet; gehalten `PAD_COMBO_HOLD` -> "pad_combo". Geraete
  mit Fehler einmal geloggt, dann ausgelassen. Ohne Hardware nicht
  pruefbar: dass der Kernel des Nutzers das so tut - Log-Zeile
  "(Tastenzustand, Gamepad)" bestaetigt es am Geraet.
- `frontend.py`: Pad-Hinweis nach dem Spiel (Build 377) und Pad-Befund
  der Ersten Hilfe entfallen; `pl_pad` ohne D-Input.
- Doku: Handbuch/Manual (Notausstieg, 13g, 13h), Einsteiger-PDFs Seite 11.
- PRUEFUNG: `tools/test_pad_zustand.py` (neu), `test_erste_hilfe.py`
  angepasst.
- Suite: 242 gruen. Mutationen (`mut380`): 8 von 8 rot ("loslassen
  vergisst nicht" erst nach einem zusaetzlichen Fall: zweimal kurz mit
  Pause ist kein Halten).

## Nachtrag Build 381 - die Hauptseite zaehlt Titel statt Dateien

**Stand:** 04.12.2026, `Dragend_Build_381.zip` (build_id
`2026-11-28-381`). Version 5.2.

Nutzer: "auf der Hauptseite bei Arcade stehen noch 22876 Eintraege ...
kann man das anpassen, dass nur eine Version gezaehlt wird? Genauso beim
C64 (9212)." Bestaetigt am Geraet: Build 380, Pad-Kombination im
Xbox-Modus geht (`Start+Select+L+R am Pad (Tastenzustand, Gamepad)`);
`type="s"` statt "f" in der MGL hilft bei NES/SNES nicht.

- `fe/versionen.py` `titel_zaehlen(node)`: Menge der Schluessel ueber den
  ganzen Baum; nicht Buendelbares je Pfad (sonst je Objekt).
- `frontend.py` `_kat_titel_bereit()`: Faden "titelzahl" je
  Kategorienliste (Signatur = ids der Knoten) einmal, nur Kategorien mit
  Systemkuerzel, nur mit "Ein Eintrag je Titel"; 41.000 Eintraege kosten
  am PC 80 ms, am MiSTer gut eine Sekunde - deshalb nicht auf dem
  Hauptfaden. `_kat_zaehlwerk()` nimmt die Titel, sobald da; der
  Leerlauf (`_kat_titel_neu`) verwirft den Zaehler und zeichnet die
  Hauptseite einmal nach. `_kat_infozeilen()` dieselbe Zahl.
- PRUEFUNG: `tools/test_titel_zaehlen.py` (neu).
- Suite: 243 gruen. Mutationen (`mut381`): 9 von 9 rot - drei erst nach
  schaerferen Pruefungen (Zaehler muss die Titel ohne Leeren nehmen;
  kein zweiter Faden, solange einer laeuft; dieselbe Datei in zwei
  Ordnern als eigenes Objekt, sonst legt Python gleiche Tupel-Konstanten
  zusammen).

## Nachtrag Build 382 - Erste Hilfe: SMW-Hacks und Zelda-Randomizer

**Stand:** 04.12.2026, `Dragend_Build_382.zip` (build_id
`2026-11-28-382`). Version 5.2.

Nutzer: "haben wir da auch SMW-Hacks und Zelda-Randomizer-ROMs bedacht?"
- am richtigen Ort ja (sie zaehlen zu SNES), am falschen Ort nein.

- `fe/problemloeser.py`:
  - `unterordner_orte()`: die Unterordner-Systeme aus `fe/systems.py`
    (`SNES/SMW_HACKS`, `SNES/ZELDA_MSU`) neben SNES (games/ bzw. USB
    ganz oben) -> PROBLEM; in SNES, aber anders geschrieben
    (`UNTER_ALIAS`, ohne "zelda"/"smw"/"randomizer" allein) -> HINWEIS.
    Leere Ordner melden nichts; derselbe Ordner (samefile) auch nicht.
  - `ist_randomizer()` / `randomizer_lose()`: Seeds (alttpr, ALttP VT_,
    z3r, Zelda/Link to the Past + Rando, nur .sfc/.smc) in games/SNES und
    zwei Ebenen darunter, ohne die beanspruchten und falsch
    geschriebenen ZELDA_MSU-Ordner. Nur mit SNES_Tracker-Core
    (`tracker_da()`, sechstes Feld; `befunde(tracker=)` zum Pruefen).
- Texte `pl_unter_t`, `pl_unter`, `pl_unter_name`, `pl_rando_t`,
  `pl_rando` (de/en).
- Doku: Handbuch/Manual 13g, Changelogs.
- PRUEFUNG: `tools/test_smw_zelda_orte.py` (neu).
- Suite: 244 gruen. Mutationen (`mut382`): 12 von 13 rot ("leere Ordner
  gemeldet" erst nach einem leeren `games/SMW-Hacks` im Test). Gruen
  bleibt "richtiger Ordner gemeldet" (`name == sub` weg): gleichwertig,
  `samefile` mit dem richtigen Pfad faengt ihn ebenso ab.

## Nachtrag Build 383 - Ladebildschirm je System

**Stand:** 04.12.2026, `Dragend_Build_383.zip` (build_id
`2026-11-28-383`). Version 5.2.

Nutzer: Idee "Ladebildschirm je System"; nach zwei Vorschauen (Bild und
Klang, als HTML) "ok machen". Abgelehnt und begruendet: Konsolen im
Aussehen der echten Geraete und der echte Game-Boy-Startklang - statt
dessen Systemname und -farbe, eigener Pling. ZX Spectrum gibt es als
Kategorie nicht; die Kassetten-Streifen bekommt der Amstrad CPC.

- `fe/ladebild.py` (neu): Modus (`/media/fat/frontend/ladebild`: an /
  bild / aus, ueber .tmp), `art_fuer()` (Systemkuerzel, .mra = Arcade),
  `Leinwand` (gedachte 320x240, ganzzahlig vergroessert, mittig; nur
  `rect`/`rect_viele`/`text` - alles C), acht Zeichner, `ring()` fuer CD
  und Muenze (Zeilenstreifen, an den Winkelgrenzen geteilt, grosse Ringe
  in Doppelzeilen), `zeigen()` (20 Bilder/s ueber die Zeit, DAUER 1,7 s,
  Knopf erst nach RUHE 0,25 s, Notbremse RUNDEN_MAX).
- `frontend.py` `ladebild_zeigen()`: in `run_core()` nach
  `pause_for_core()`, vor `launch_core()`, nur ohne `vorfuehrung`;
  Klang ueber `_play_ducked_sfx("lade_<art>", griff)`, am Ende/bei
  Abbruch/bei Fehler gestoppt; ein Fehler loggt und startet trotzdem.
  Log: `Ladebild: <art> (<sys>, <modus>) <ergebnis> nach X s, N Bilder`.
- Klaenge: `tools/ladebild_klaenge.py` (numpy, am PC) erzeugt
  `frontend/sfx_source/lade_*.wav` (16 Bit mono 22050 Hz, 1,7 s, auf 80 %
  normiert, bytegleich wiederholbar). `fe/audio.py`
  `lade_klaenge_sicherstellen()` (aus `_ensure_sfx_files()`, also auch
  nach Lautstaerke-Aenderung) schreibt sie mit `LADE_PEGEL` x Lautstaerke
  nach `frontend/sfx/` (array statt struct, ueber .tmp).
- Menue Anzeige & Sound nach der Weihnachts-Deko: `ladebild`; Texte
  `sys_ladebild_*`; Systemtext.
- `tools/_harness.py`: Ladebild im Pruefstand AUS (sonst liefe es vor
  jedem `run_core()` der anderen Tests mit stehender Uhr).
- Gemessen am PC (1920x1080): 0,5-1,6 ms je Bild ohne Flip.
- PRUEFUNG: `tools/test_ladebild.py` (neu).
- `fe/vorfuehrung.py`: `ladebild` in der Gruppe "Darstellung".
- Suite: 245 gruen (im ersten Lauf unter Last `test_kultboy` rot - der
  bekannte Betrachter-Zeitfall, einzeln und im zweiten Lauf gruen).
  Mutationen (`mut383`): 19 von 19 rot - vier erst nach schaerferen
  Pruefungen (os.replace mitgezaehlt; Notbremse zaehlt die Runden;
  CD-Ring in vier gedrehten Vierteln und in drei Dritteln - bei
  gegenueberliegenden Grenzen faellt ein falsches Vorzeichen nicht auf).

## Nachtrag Build 384 - kein Rest des Ladebildschirms nach dem Spiel

**Stand:** 04.12.2026, `Dragend_Build_384.zip` (build_id
`2026-11-28-384`). Version 5.2.

Nutzer (Foto, SNES-Liste mit Modul und "SNES" dahinter): "Wenn ich ein
Spiel wieder verlasse, sieht man es noch im Hintergrund" - "bei jedem".

- Ursache: der Ladebildschirm schreibt in denselben Puffer wie die Seite.
  `draw()` nach der Rueckkehr zeichnet aber nur, was sich an der SEITE
  geaendert hat; alles dazwischen blieb Ladebildschirm.
- `frontend.py` `ladebild_zeigen()`: im `finally` `fb.mark_full_redraw()`
  und `_force_full_redraw = True` - beide Rueckkehrwege (mit und ohne
  Vorzeichnen) zeichnen damit die ganze Seite.
- Am Pruefstand nachgestellt (1920x1080, Spieleliste, Game-Boy-Bild):
  Punkte im Game-Boy-Gruen nach `draw()` vorher 51.070, jetzt 0.
- PRUEFUNG: `tools/test_ladebild.py` um genau diesen Fall ergaenzt.
- Suite: 245 gruen. Mutationen (`mut384`): "kein Neuzeichnen" rot. Jede
  der beiden Zeilen allein reicht fuer die Liste ("nur Generation", "nur
  Zwang" gruen) - beide bleiben mit Absicht: `full_redraw_gen` sichern
  die Schnellwege der Galerie/Rasteransicht ab, `_force_full_redraw` den
  vollen Aufbau; so macht es auch `back_to_frontend()` bei geaenderter
  Bildgroesse.

## Nachtrag Build 385 - der index in der MGL; Titelzahlen gemerkt

**Stand:** 04.12.2026, `Dragend_Build_385.zip` (build_id
`2026-11-28-385`). Version 5.2.

Nutzer: "32X stuerzt ab, GBA laeuft auch nicht, Super Game Boy auch nicht
- der RA-Core beim GBA startet ... schau nochmal im Netz nach". Und:
"seit 2-3 Builds laggt es, wenn ich aus einem Spiel zurueck auf die
Hauptseite gehe ... erst die grosse Anzahl, dann geht sie runter".

**1. Die Ursache des NES/SNES-Fehlers (Builds 377/378).**
- Quelle: mrext Issue #257 (4.12.2026): NES/SNES-Favoriten "No file
  specified" nach dem MiSTer-Update, behoben durch die index-Ziffer
  (SNES 0 -> 1, NES 1 -> 0). Main_MiSTer menu.cpp (gelesen): der
  Ladeeintrag passt nur, wenn die Ziffer nach F/FS/FC bzw. S/SC im
  CONF_STR (keine = 0) gleich index ist und der Typ stimmt; der letzte
  passende gewinnt; passt keiner, wird das MGL-Element verworfen. Die
  Aenderung vom 2.12. ("mgl: start every item with submenu = -1")
  nahm den Rueckfall auf den ersten Eintrag weg. MiSTer_RA ist aelter -
  darum lief der RA-Core.
- CONF_STR nachgelesen (raw .sv, MiSTer-devel, master): NES `FS,` 0,
  SNES `FS1,` 1, GBA `FS,` 0, S32X `FS,` 0, SGB `FS1,` 1, Gameboy `FS1,`,
  MegaDrive `FS1,`, N64 `FS1,`, SMS `FS1,`/`FS2,`, TGFX16 `FS0,`/`FS1,`/
  `S0,`, PSX `S1,`, MegaCD/Saturn `S0,`, NeoGeo `FS1,`/`S1,`, Atari7800
  `FS1,`, Lynx `FS,` 0, Coleco `F,` 0, Jaguar `FS1,` (vorher s!), Vectrex
  `FS1,`, WonderSwan `FS1,`, VirtualBoy `FS1,`, Odyssey2 `F1,`, Gamate
  `F1,`, CreatiVision `F1,`/`F3,`, GnW `F,` 0, Casio `FC1,`, Astrocade
  `F,` 0, AdventureVision `F1,`, Amstrad `S0,`/`F4,`/`F6,`, ao486
  `S0,`/`S2,`, 3DO `S0,` (vorher s1), CDi `S0,` (vorher s1), C64 `F1,`/
  `S0,`. Nicht lesbar (Rate-Limit/404): Atari5200, Intellivision,
  PokemonMini, ChannelF, VC4000, Arcadia, Minimig, SNES_Tracker (bleibt
  wie SNES: 1 - ein Ableger des SNES-Cores; nicht geprueft).
- Offen: ColecoVision hat zwei Eintraege ohne Ziffer (`F,COLBINROM` und
  `F,SG`) - nach der Regel gewinnt der letzte; ob .col dann geladen
  wird, ist am Geraet zu pruefen. SGB schrieb schon 1 - laedt er nicht,
  ist es etwas anderes (BIOS?).
- `fe/systems.py`: die Ziffern oben. `fe/launch.py`
  `index_aus_system()`: beim Schreiben gilt die Tabelle fuer (Core-Kopf
  ohne Datum, Endung) - gemerkte Startwerte (Zuletzt gespielt,
  Zufalls-Zock, Sammlungen) tragen noch die alten Ziffern; widersprechen
  sich zwei Systeme, bleibt der uebergebene Wert. Log
  `write_mgl: type/index a/b -> c/d (kopf)`.
- `fe/ra_umgehung.py`: Vorgabe AUS (`AN_FLAG` statt `AUS_FLAG`); Erste
  Hilfe meldet nur noch "Notloesung ist an - auf AUS stellen", kein
  Problem mehr ohne RA-Core. Texte und Systemtext angepasst.

**2. Titelzahl gemerkt.**
- Build 381 merkte die Titel an den ids der Knoten; nach einem Spiel
  werden die Listen neu eingelesen -> neue Knoten -> der Faden zaehlte
  alles neu (gut 1 s Last auf dem MiSTer, solange Dateizahlen).
- `fe/versionen.py` `titelzahl_schluessel/laden/speichern()`: je
  Kategorie "Name|System|Dateien" -> Titel, Datei
  `/media/fat/frontend/titelzahl.json` (Stand-Nummer, .tmp +
  os.replace). `frontend.py` `_kat_titel_bereit()`: kennt der Merker
  alle Kategorien, stehen die Titel sofort da (kein Faden); sonst zaehlt
  der Faden nur die unbekannten und schreibt den Merker (nur aktuelle
  Kategorien). Pruefstand: Datei im Temp-Ordner (`_harness.py`).
- PRUEFUNG: `tools/test_mgl_index.py` (neu); `test_titel_zaehlen.py`
  Test 4; `test_ra_umgehung.py`, `test_core_genau.py` angepasst.
- `test_system_abdeckung.py` (BESTAND), `test_amiga_start.py`: die
  geaenderten Ziffern nachgetragen, mit Begruendung.
- Suite: 246 gruen. Mutationen (`mut385`): 15 von 15 rot - drei erst nach
  schaerferen Pruefungen (ags mit einer Endung, die die Tabelle kennt;
  os.replace mitgezaehlt; nur die geaenderte Kategorie wird gezaehlt).

## Nachtrag Build 386 - Netzwerk & Bluetooth

**Stand:** 04.12.2026, `Dragend_Build_386.zip` (build_id
`2026-11-28-386`). Version 5.2.

Nutzer: WLAN und Bluetooth-Pads im Frontend einrichten. Per SSH
nachgesehen: nur `eth0`, kein WLAN- und kein Bluetooth-Stick
("No default controller available"), keine `wpa_supplicant.conf`; da sind
`/media/fat/Scripts/wifi.sh` 2.3.0 (2026-07-27, transaktional, DHCP,
Laendercode, Diagnose), `wpa_cli`, `iw`, `bluetoothctl`, `btpair`,
`btctl`. Beschlossen (Nutzer "ok"): keine eigene WLAN-Einrichtung - die
schriebe die Datei mit dem Passwort, ungetestet -, sondern Stand zeigen
und MiSTers Werkzeuge starten.

- `fe/netzstatus.py` (neu, nur lesend): `schnittstellen()` aus
  /sys/class/net (ohne lo und virtuelle ohne device; operstate, bei
  "unknown" carrier; IP per SIOCGIFADDR; WLAN-Netz/Signal per
  `iw dev <x> link`), `bt_adapter()` (/sys/class/bluetooth, hciN),
  `wifi_skript()`, `btpair()`, `zeilen()`.
- `frontend.py` `netzwerk_bildschirm()`: `_wizard_choice()` mit dem
  Stand als Zeilen; "WLAN einrichten" -> `run_script(wifi.sh)`;
  "Bluetooth-Pad koppeln" nur mit Stick, ueber `/tmp/dragend_btpair.sh`
  (btpair kann ein Programm sein, run_script startet mit bash); "Neu
  pruefen". Menue Wartung nach Erste Hilfe; Systemtext; Vorfuehrung
  (Gruppe System).
- Doku: Handbuch/Manual 13i, Menuetabellen.
- PRUEFUNG: `tools/test_netzstatus.py` (neu).
- Suite: 247 gruen. Mutationen (`mut386`): 11 von 11 rot - zwei erst
  nach schaerferen Pruefungen (eine getrennte Schnittstelle mit Adresse;
  ein WLAN, das nach dem Alphabet vor eth0 kaeme).

## Nachtrag Build 387 - Verwaltung im Browser (Stufe 1)

**Stand:** 04.12.2026, `Dragend_Build_387.zip` (build_id
`2026-11-28-387`). Version 5.2.

Nutzer: Verwaltung am PC im Browser; "das Hinzufuegen und Loeschen von
ROMs sollte beides moeglich sein". Rueckfragen: Papierkorb, PIN optional,
erst WLAN/Bluetooth (Build 386), dann dies.

- `fe/verwaltung.py` (neu):
  - `Bestand`: ROMs je System direkt von der Karte (`basen()`:
    <Wurzel>/games, USB/Netz auch die Wurzel; Tiefe 6; Endungen des
    Systems + .zip; nichts Verstecktes, keine Verknuepfungen; beanspruchte
    Unterordner wie scan.py). `_im_system()` mit realpath. Papierkorb je
    Laufwerk `<Wurzel>/dragend_papierkorb/` mit `papierkorb.json`
    (.tmp + os.replace; scheitert der Index, geht die Datei zurueck).
    `hochladen_vorbereiten()` prueft alles vor dem Lesen (Name/Unterordner
    gesaeubert, Endung, Ziel, Groesse <= 4 GB, freier Platz);
    `hochladen()` ueber `.dragend_upload_*.tmp`; ersetzen legt die alte in
    den Papierkorb.
  - Zugriff: nur private Adressen; Host nur IP/Name ohne Punkt/Heimnetz-
    Endung (DNS-Rebinding); POST nur mit `X-Dragend: 1` (kein CORS);
    PIN (`verwaltung_pin`, 4 Ziffern) mit `Sperre` (5 Versuche, 60 s);
    Antworten ohne Cache, nosniff, X-Frame-Options DENY.
  - `Verwaltung.anfrage()` ohne HTTP pruefbar; Server Port 8090,
    ThreadingHTTPServer im Faden.
- `frontend/verwaltung.html` (neu): Spiele (System, Suche, 200er Seiten,
  Am Fernseher, Loeschen), Hochladen (Ziehen/Klicken, Fortschritt,
  Ersetzen-Frage), Papierkorb (Wiederherstellen, endgueltig, leeren); de/en
  nach der Sprache des Frontends; hell/dunkel; Handy.
- `frontend.py`: `_verwaltung_starten/stoppen()`, `verwaltung_adresse()`;
  der Webserver merkt nur `_fern_auftrag`, `next_action()` liefert
  "fern_start" (Takt 0,5 s, solange die Verwaltung laeuft),
  `_fern_starten()` startet auf dem normalen Weg (Core-Wahl, RA-Wahl der
  Sitzung, Computer-Hinweis, Zuletzt gespielt, write_mgl, run_core);
  aelter als 30 s verfaellt. Netzwerk-Bildschirm nennt die Adresse.
- Menue Wartung nach Netzwerk: `verwaltung` (Beschriftung mit Adresse),
  `verwaltung_pin`. Systemtexte, Vorfuehrung (Gruppe System).
- `tools/_harness.py`: Schalter und PIN im Temp-Ordner.
- Doku: Handbuch/Manual 13j, Menuetabellen.
- PRUEFUNG: `tools/test_verwaltung.py` (neu; Test 7 mit Chromium:
  Liste, Am Fernseher, Loeschen, Papierkorb, Wiederherstellen, Hochladen).
- Beim Bauen passiert: der erste Stand von Test 8 rief `record_recent()`
  echt auf - "Zuletzt gespielt" landete auf der Karte des Pruefstands, und
  vier fremde Tests liefen danach rot (Hauptseite mit "Weiterspielen").
  Jetzt nachgebaut; die Datei geloescht, Suite erneut.
- Angepasst: `test_cores.py` (drei RA-Zweige - der dritte ist
  `_fern_starten()`), `test_computer_systeme.py` (jede Stelle mit
  `record_recent(label, arg)` braucht den Hinweis davor).
- Suite: 248 gruen. Mutationen (`mut387`): 20 von 20 rot - "Index
  scheitert still" erst nach einem eigenen Fall (Papierkorb-Index nicht
  schreibbar: die ROM bleibt an ihrem Platz); "next_action ohne Auftrag"
  endet im Zeitlimit (die Schleife wartet ewig) - auch rot.

## Nachtrag Build 388 - Verwaltung im Browser, Stufe 2

**Stand:** 05.12.2026, `Dragend_Build_388.zip` (build_id
`2026-11-28-388`). Version 5.2.

Nutzer: "Weiter" - die naechste Stufe (Cover, Namen, Favoriten).

- `fe/verwaltung.py`:
  - `cover(sk, pfad)`: ueber `fe.art.cover_datei()` (dieselbe Suche wie
    das Frontend, art_hd vor art); JPEG/PNG unveraendert, ART1 ->
    `art_als_png()`.
  - `cover_setzen()`: nur JPEG/PNG (an den ersten Bytes erkannt), bis
    10 MB, nur fuer ein erlaubtes Spiel; in BEIDE Cover-Ordner (art_hd
    gewinnt ab 720 Zeilen, art darunter - siehe cover_quelle()); ein
    vorhandenes Cover gleichen Namens (.art/.jpg/.png) wird nach
    `<Datei>.dragend_alt` umbenannt (.art gewaenne sonst vor JPEG/PNG).
  - `name_setzen()` -> `fe/naming.py` `eigenen_namen_setzen()`
    (`/media/fat/frontend/eigene_namen.json`, Schluessel = Dateiname ohne
    Endung, .tmp + os.replace); `display_name()` fragt das zuerst
    (Woerterbuch, einmal gelesen, `eigene_namen_neu()` nach Aenderung).
  - `favorit()` -> `toggle_favorite()` mit (rom, ext, sk, rbf, extmap).
  - API: GET/POST `/api/cover` (POST: erst pruefen, dann lesen),
    POST `/api/name`, POST `/api/favorit`; `geaendert_fn(art)`.
  - `spiele()` liefert `anzeige` und `favorit`.
- `frontend.py`: `_verwaltung_geaendert()` merkt (Faden des Servers),
  `next_action()` liefert "verwaltung_neu", `_verwaltung_uebernehmen()`
  in der Hauptschleife: Namen neu lesen, Favoritenmenge + Kategorie,
  Cover-Zwischenspeicher (Index, Quelldaten, skalierte Bilder) leeren,
  voller Neuaufbau.
- `frontend/verwaltung.html`: Name als Link -> Detailfenster (Cover
  ansehen/hochladen, Anzeigename, Favorit, Am Fernseher, Loeschen);
  Stern in der Zeile; Liste zeigt den Anzeigenamen, den Dateinamen
  darunter; Suche auch im Anzeigenamen.
- `tools/_harness.py`: eigene Namen im Temp-Ordner.
- Doku: Handbuch/Manual 13j.
- PRUEFUNG: `tools/test_verwaltung.py` Test 9 (mit Chromium: Stern,
  Name, Cover).
- Suite: 248 gruen. Mutationen (`mut388`): 15 von 15 rot - zwei erst
  nach schaerferen Pruefungen (die Farben des gewandelten .art-Covers;
  die Favoritenmenge vor dem Uebernehmen leer). Drei Mutanten fielen im
  ersten, parallelen Lauf an einem schon vergebenen Port und wurden
  einzeln nachgeprueft (alle rot); Test 8 versucht jetzt bis zu fuenf
  Ports.

## Nachtrag Build 389 - Verwaltung im Browser: Cover-Abgleich und Statistik

**Stand:** 05.12.2026, `Dragend_Build_389.zip` (build_id
`2026-11-28-389`). Version 5.2.

Nutzer: "1,2,4 das machen wir bitte fehlerfrei!!" - 1 (Cover-Abgleich)
und 2 (Statistik) in diesem Build, 4 (Miniaturen im Browser) folgt.

- `fe/verwaltung.py`:
  - `cover_stand(sk)`: Spiele, mit Cover, die fehlenden - gezaehlt ueber
    `fe.art.cover_bekannt()` in beiden Cover-Ordnern, also wie das
    Frontend (gamelist, fremde Datenbanken, Basis-Spiel); dazu
    `boxart`: ob es fuer das System einen Download gibt
    (`boxart_moeglich()` = `fe.systems.download_systeme()`, dieselbe
    Liste wie `mister_boxart.py`; SMW-Hacks, Tracker, Game & Watch,
    Astrocade, Gamate, Mega Duck, Pocket Challenge, VC 4000 nicht).
  - `cover_zuordnen(sk, dateinamen)`: nur Namen (basename), nur
    .png/.jpg/.jpeg, hoechstens 2000; "genau" = gleicher Stamm,
    "aehnlich" = gleicher `vergleichsname_gemerkt()`, ein Spiel ohne
    Cover hat Vorrang.
  - `statistik()`: aus `fe/playtime.py` (nur gelesen) - Summen, je zehn
    Bestenlisten, je System, 30 Tage (heute zuletzt), Jahresrueckblick
    mit Anzeige- und Systemnamen.
  - `BoxartLauf`: startet `mister_boxart.py <sd|hd> <SYS>` im Hintergrund
    (eigene Sitzung, Ausgabe nach `/tmp/dragend_boxart.log`), immer nur
    einer; `stand()` zeigt die letzten 15 Zeilen (bei \r-Fortschritt der
    letzte Stand); danach `geaendert_fn("cover")`.
  - API: GET `/api/cover_stand`, `/api/statistik`, `/api/boxart_stand`;
    POST `/api/cover_zuordnen`, `/api/boxart_laden` (400 ohne Datenbank).
  - Berichtigt: `Verwaltung(port=None)` liest `PORT` erst beim Anlegen
    (vorher als Vorgabewert beim Laden des Moduls festgehalten); Port 0
    = freier Port, `start()` traegt den belegten ein.
- `frontend.py`: `profil_fn` - CRT "sd", sonst "hd" (wie "Boxarts
  nachladen" im Menue).
- `frontend/verwaltung.html`: Reiter *Cover* (Tabelle je System,
  fehlende mit *Bild wählen*, Sammel-Ablage mit Vorschlag und Haken,
  Boxart-Knopf mit Fortschritt) und *Statistik* (Kacheln, 30-Tage-
  Balken, Bestenlisten, je System, Jahr). Berichtigt: schnelles
  Umschalten des Systems - eine spaeter eintreffende Antwort fuer das
  vorige System ueberschrieb die Liste (Laufzaehler, auch im
  Cover-Reiter). Gefunden, weil Test 9 bei parallelen Laeufen wackelte.
- Doku: Handbuch/Manual 13j.
- PRUEFUNG: `tools/test_verwaltung.py` Test 10 (mit Chromium: Cover-
  Reiter, Vorschlag, Hochladen, Boxart-Knopf je System, schnelles
  Umschalten, Statistik); die Server der Pruefung laufen auf Port 0.
- Suite: 248 gruen. Mutationen (`mut389`): 25 von 25 rot - fuenf erst
  nach schaerferen Pruefungen (Cover nur in art_hd; Vorrang des Spiels
  ohne Cover; eine .txt mit passendem Namen; ein Spiel mit 0 Sekunden;
  das Boxart-Profil des Frontends); der Mutant gegen den Laufzaehler im
  Cover-Reiter fiel erst, als die Pruefung die Zaehlung der Tabelle
  abwartet.

## Nachtrag Build 390 - Miniaturen im Browser rechnen

**Stand:** 05.12.2026, `Dragend_Build_390.zip` (build_id
`2026-11-28-390`). Version 5.2. Enthaelt Build 389 (noch nicht gepusht).

Nutzer: "1,2,4 das machen wir bitte fehlerfrei!!" - 4: die Miniaturen im
Browser des PCs vorbereiten und hochladen.

- Weg: derselbe Auftrag wie fuers PC-Werkzeug (`miniatur_auftrag.json`,
  Schluessel und Kaesten fertig vom Frontend). Der Browser holt je Cover
  die Quelldatei, dekodiert, rechnet alle Kaesten, laedt jede Miniatur
  hoch; der MiSTer prueft und legt ab.
- `fe/verwaltung.py`:
  - `bild_masse(pfad)`: Masse aus dem Kopf - ART1, PNG (IHDR), JPEG
    (Segmente bis SOF, FFC4/C8/CC sind keine SOF; EXIF davor egal).
  - `miniatur_mass()`: Marke / Vergroessern (hoechstens x10) / zielmass -
    die Fallunterscheidung aus `_prewarm_aus_gelesenem()`.
  - `MiniaturAuftrag`: `stand()` (Cover, Miniaturen, hd, scharf, passt =
    Verfahren "3"), `teil(von, anzahl<=500)` (nur Kaesten, deren Datei
    fehlt; nur der Dateiname), `quelle(i)` (nur Dateien aus dem Auftrag,
    bis 40 MB), `ablegen(i, k, daten)`: Schluessel muss zu Eintrag i
    gehoeren (24 Hex), Kennung und Masse wie `miniatur_mass()` aus den
    echten Massen der Datei, Bildpunkte vollstaendig (decompressobj mit
    Grenze); dann `.tmp` + `os.replace()` nach
    `THUMB_CACHE_BASE/<hd|sd>/<2>/<k>.art`; "neu"/"da".
  - API: GET `/api/miniaturen`, `/api/miniatur_quelle?i=`; POST
    `/api/miniaturen_teil`, `/api/miniatur?i=&k=` (roh; angenommen ->
    Verbindung bleibt offen, sonst `Connection: close`),
    `/api/miniaturen_auftrag` (-> `auftrag_fn`, "angefordert" bis
    `auftrag_erledigt()`), `/api/miniaturen_ende` (-> 'miniaturen').
- `frontend.py`: `_mini_auftrag_setzen()`, next_action "mini_auftrag" ->
  `run_thumb_prewarm_all(nur_auftrag=True)`, danach (finally)
  `verwaltung.auftrag_erledigt()`; `_verwaltung_uebernehmen()`:
  'miniaturen' -> `_thumb_fehlt.clear()` (nur das Nein der Miniaturen,
  nicht das der Quellbilder - Build 298), `_thumb_cache_anzahl = None`.
  Der Auftrag traegt jetzt `"scharf"`.
- `frontend/verwaltung.html`: `<script id="mini-kern">` (MK: zielmass,
  verkleinernFlaeche, verkleinernScharf, hochskalieren, PNG-Dekoder wie
  `_decode_png_python`, ART1; JPEG/Exoten ueber createImageBitmap mit
  `colorSpaceConversion/premultiplyAlpha "none"`); derselbe Text laeuft
  als Blob in Web Workern (bis 4 Spuren, ohne Worker in der Seite).
  Reiter *Miniaturen*: Stand, Auftrag anfordern, Start/Anhalten,
  Fortschritt, Tempo, Restzeit. Keine neue Dateiart (der Installer
  kopiert *.html).
- Berichtigt, PC-Werkzeug: "scharf verkleinern" stand nicht im Auftrag,
  der PC rechnete immer weich (Schluessel mit "s", Bild weich).
  `dragend_kern.verkleinern_nearest()` (Kopie), `miniatur_bauen(scharf=)`,
  `dragend_miniaturen` reicht `self.scharf` weiter. Die EXE in
  `pc_tools/dist` ist aelter - auf Windows mit `bauen.bat` neu bauen.
- Doku: Handbuch/Manual 13j und "Miniaturen vorbereiten",
  `pc_tools/README.md`.
- PRUEFUNG: `tools/test_miniaturen_browser.py` (neu; JS-Kern Byte fuer
  Byte gegen fe/art.py, Seite mit Chromium durch), `test_pc_kern.py`
  Test 3b, `test_pc_durchstich.py` ("scharf" im Auftrag).
- Suite: 249 (mit dem neuen Test). Im vollen Lauf - parallel zu den
  Mutationen - waren zwei rot: `test_negativ_merken` zu Recht (der
  erste Entwurf rief `negativ_vergessen()` im Frontend; jetzt nur
  `_thumb_fehlt.clear()`), `test_kultboy` (Betrachter) nur unter Last:
  ohne Last gruen, auch mit dem Stand von Build 389 zeitabhaengig
  (`_kultboy_warten` in einem Faden). Danach alle betroffenen einzeln
  gruen. Mutationen (`mut390`): 44 von 44 rot - acht erst nach
  schaerferen Pruefungen (manipulierte Schluessel im Auftrag; Ziel
  groesser als Quelle fuer die Zeilen-/Spaltengrenze; 16-Bit-PNG aus
  Nullen; einfarbiges JPEG fuer Rot/Blau; der Worker-Mutant war erst
  ungueltig) bzw. ersetzt (der Paeth-Mutant "pa < pb" ist gleichwertig:
  pa == pb <= pc geht nur mit a == b).

## Nachtrag Build 391 - Dragend PC, das Zusatzprogramm fuer Windows

**Stand:** 05.12.2026, `Dragend_Build_391.zip` (build_id
`2026-11-28-391`). Version 5.2.

Nutzer: Programm statt Browser - Vorschlag A (das PC-Werkzeug ausbauen)
"mit denn extras und das muss mit auf github angeboten werden als
zusatzprogramm zum download !!".

- `pc_tools/dragend_pc_netz.py`: `Klient` fuer die Verwaltung (Port
  8090; X-Dragend, PIN; eine Keep-Alive-Verbindung je Faden, einmal neu
  bei einer liegengebliebenen; Datei-Uploads gestreamt, immer frisch
  verbunden); `PinNoetig`/`Gesperrt`/`Fehler` mit dem Text des MiSTer;
  `host_und_port()`; `suchen()`: "MiSTer" per Namen, dann die /24-Netze
  der eigenen privaten Adressen (64 Faeden, 0,6 s), erkannt an
  `/api/info` (pin + sprache) - ein anderer Webserver zaehlt nicht.
- `pc_tools/dragend_pc_arbeit.py`: `MiniaturLauf` (Teile zu 200, Faeden
  = Prozesse + 1, `ProcessPoolExecutor` mit **spawn** - unter Windows
  ohnehin, unter Linux waere fork aus einem Programm mit Faeden ein
  Haenger-Risiko), `CoverLauf` (10 MB, JPEG/PNG-Kennung),
  `cover_vorschlag()` (ueber /api/cover_zuordnen, je 2000; gleiche Namen
  aus Unterordnern: der erste, die anderen "doppelt"), `RomLauf` (erst
  `/api/spiele`: Vorhandenes wird nicht gesendet - der MiSTer lehnt vor
  dem Lesen ab, eine grosse Datei liefe sonst ins Leere; `zielpfad()`
  wie `sauberer_name()`), `dateien_sammeln()` (Unterordner, Versteckte
  nicht, Endungen).
- `pc_tools/dragend_pc.py`: tkinter mit tkinterdnd2 (ohne: Knoepfe),
  Reiter Miniaturen/Cover/ROMs/Statistik; Arbeit in Faeden, Ergebnisse
  ueber eine Schlange in den Faden der Oberflaeche; Fortschritt im
  Fenstertitel und per ITaskbarList3 (ctypes, nur Windows, Fehler
  still); am Ende `FlashWindowEx`, Glocke, Meldung; Schliessen waehrend
  eines Laufs -> minimiert weiter oder anhalten. Einstellungen (Adresse,
  Sprache, PIN) in `%APPDATA%\Dragend-PC\einstellungen.json`.
  `multiprocessing.freeze_support()` fuer die EXE.
- `pc_tools/dragend_kern.py`: `bild_lesen()` liest ART1 (Pillow kennt es
  nicht - das alte Werkzeug scheiterte an .art-Covern),
  `eintrag_rechnen()`.
- Anbieten: `.github/workflows/dragend_pc.yml` (windows-latest, Python
  3.12, Pillow/tkinterdnd2/PyInstaller, `test_pc_kern.py`, `--onefile
  --windowed --collect-all tkinterdnd2`, Artefakt; bei Tag `pc-v*`
  Release mit `Dragend-PC.exe` ueber softprops/action-gh-release).
  `bauen_pc.bat`, `starten_pc.bat`, README/README_EN (Download-Link auf
  `releases/latest`), `pc_tools/README.md`, Handbuch/Manual 13k.
- PRUEFUNG: `tools/test_dragend_pc.py` (neu) mit `_dragend_pc_probe.py`:
  die echte Oberflaeche unter `xvfb-run` mit einem Python, das tkinter
  hat. Dabei gefunden: der Harness friert `time.monotonic` fuer das
  Frontend ein - Faeden und Prozess-Pool warten damit ewig; der Test
  stellt die echte Uhr wieder her. Und: mit spawn laedt jeder
  Rechenprozess das Hauptskript neu - Test und Probe stehen deshalb in
  `haupt()`/`main()`.
- Suite: 250 gruen. Mutationen (`mut391`): 27 von 27 rot - drei erst
  nach schaerferen Pruefungen (Anhalten holt kein weiteres Cover; zu
  grosse und kaputte Cover werden schon am PC erkannt, mit eigenem Text).
  Ein vierter Mutant ("ROMs ohne .zip") war gleichwertig: die
  Endungsliste des MiSTer enthaelt .zip schon - das Programm nimmt jetzt
  genau diese Liste.

## Nachtrag Build 392 - Dragend PC: Windows-Bau auf GitHub

**Stand:** 05.12.2026, `Dragend_Build_392.zip` (build_id
`2026-11-28-392`). Version 5.2.

Nutzer: Log des ersten Laufs von `dragend_pc.yml` (Tag `pc-v1.0`) -
`test_pc_kern.py` Test 6 rot: "HD-Pfad identisch
/media/fat/frontend/thumb_cache\hd\af\... gegen .../thumb_cache/hd/af/...".

- Ursache: `fe/art._thumb_cache_path()` baut mit `os.path.join` - unter
  Windows mit "\\". Der Pfad gilt aber auf dem MiSTer, und
  `dragend_kern.cache_pfad()` baut ihn richtig mit "/". Nur die Pruefung
  war falsch, nicht das Programm (Dragend PC benutzt keinen der beiden
  Pfade: es laedt ueber die Verwaltung hoch).
- `tools/test_pc_kern.py` Test 6: verglichen wird `.replace(os.sep, "/")`
  - unter Linux ohne Wirkung. Nachgerechnet mit `ntpath.join`.
- Danach den Tag neu setzen (es gab noch kein Release).
- Suite: 250 gruen. Mutationen: keine - geaendert ist nur eine Pruefung
  (der Vergleich in "/"-Form; die Gegenprobe ist der unveraenderte Rest
  von Test 6: ein falscher Schluessel oder hd/sd vertauscht faellt
  weiterhin auf).

## Nachtrag Build 393 - Dragend PC neu gestaltet, Arcade, Bewertungen

**Stand:** 05.12.2026, `Dragend_Build_393.zip` (build_id
`2026-11-28-393`). Version 5.2.

Nutzer (nach dem ersten Test der EXE): Auftrag haengt "kurz vor ende bei
46501/46991"; die fehlenden Cover sind nirgends anwaehlbar (Master
System: Liste leer); Statistik schoener; eigene Bewertungen ansehen;
Dragend-Logo als Symbol; Arcade fehlt; Aufteilung schoener. Entwuerfe
gezeigt, gewaehlt: **A** (dunkel, Leiste links, Kacheln).

- `frontend.py` `_prewarm_auftrag_schreiben()`: die zweite Phase lief
  ohne Anzeige und fragte je Kasten die Karte (thumb_cache_has + noch
  einmal _thumb_cache_key) - bei ~47.000 Covern weit ueber 100.000
  Zugriffe. Jetzt: die 256 Unterordner des Zwischenspeichers einmal per
  scandir in eine Menge, je Kasten der Schluessel einmal; nur fuer Cover
  auf USB bei einem Fehlen noch einzeln (dort benennt _thumb_cache_key
  eine Miniatur mit alter usb-Nummer gerade um). Anzeige alle 1000 mit
  `titel_key="thumb_auftrag_pruefen"` (neu in translations.py).
- `fe/verwaltung.py`:
  - Arcade: `arcade_ordner()` (wie scan.py: `_*` mit "arcade"),
    `_arcade_spiele()` (.mra, nur echte Dateien - Verknuepfungen aus
    _Organized und nach draussen zaehlen nicht -, Name ohne Datum
    `arcade_name()`, je Name einmal), `bekannt()`, `systemname()`,
    `uebersicht()` mit `nur_cover: True` und ohne Ziele, `_spiel(...,
    nur_cover=True)` nur fuer cover/cover_setzen; Name, Favorit,
    Papierkorb, Start bleiben gesperrt. Boxart: mister_boxart.py kennt
    "ARCADE".
  - `cover_setzen()` vergisst danach den Cover-Index des Ordners
    (`_art_index_cache`) - vorher zaehlte cover_stand() ein eben
    gesetztes Cover nicht mit (auch in der Webseite).
  - `bewertungen()` (fe/wertungen.py, nur gelesen; aus = nicht
    gelesen): Anzeige-/Systemname, Einzelwerte uebersetzt, Stempel
    (Klassiker/Hit/Gurke, mit Spielzeit), Fazit, Schwierigkeit, Spieler,
    Zweitmeinung; nach Wertung. `GET /api/bewertungen`.
- `pc_tools/dragend_pc.py` neu: CustomTkinter 5.2.2 (fest - 6.0 ist
  neu und anders), Farben aus dem Logo; Leiste mit Logo und fuenf
  Bereichen, Verbindung unten; Cover: drei Kacheln, Liste "Ohne Cover"
  (Treeview) mit "Bild waehlen ..." je Zeile und Ablegen auf die Zeile
  (`cv_einzeln()`), Vorschlag fuer Ordner; Statistik mit Canvas-Balken;
  Bewertungen als Wertungskaesten (`kasten_farbe()`,
  `wertungen_sortiert()`); gesperrte Hauptknoepfe gedeckt;
  `fenster_bauen()` (CTk + TkinterDnD.DnDWrapper).
- Symbol: `tools/pc_icon_erzeugen.py` macht aus
  `frontend/boot_logo/dragend_logo.art` das runde Emblem ohne Schrift ->
  `pc_tools/dragend.png` (256) und `dragend.ico` (16-256). Fenster:
  iconphoto/iconbitmap; EXE: `--icon dragend.ico`, beide Dateien per
  `--add-data` hinein. `.gitattributes`: `*.ico binary`.
- Workflow/bauen_pc.bat/starten_pc.bat: `customtkinter==5.2.2`,
  `--collect-all customtkinter`, Symbol.
- Doku: Handbuch/Manual 13k (neu gestaltet, Cover-Liste, Bewertungen),
  13j (Arcade), "Miniaturen vorbereiten" (zweite Phase).
- PRUEFUNG: `test_dragend_pc.py` (Oberflaeche: fehlende Cover, einzelnes
  Bild, Arcade, Bewertungen, Symbol, Workflow/Symbol nachbaubar),
  `test_verwaltung.py` Test 11 (Arcade, Bewertungen),
  `test_pc_durchstich.py` Test 4b (keine Einzelabfrage, Anzeige).
- Suite: 250 gruen. Mutationen (`mut393`): 21 von 21 rot - zwei erst
  nach schaerferen Pruefungen (eine echte fremde .mra statt einer
  fehlenden; Bewertungen absichtlich ungeordnet gespeichert). Ein Mutant
  war gleichwertig und ist mit seiner Zeile entfernt: die zusaetzliche
  Arcade-Sperre in /api/start - Arcade steht nicht in b.systeme,
  `_im_system()` sagt dort ohnehin nein.

## Nachtrag Build 394 - Dragend PC: ROMs sehen, Cover-Miniaturen, Namen kopieren, Frontend zu alt?

**Stand:** 05.12.2026, `Dragend_Build_394.zip` (build_id
`2026-11-28-394`). Version 5.2.

Nutzer mit vier Bildschirmfotos der EXE (pc-v1.1):
"bewertungen_fehler" ("Fehler: unbekannt"), "hier werden meine roms
immer noch nicht angezeigt", "kein arcade bei cover", "das sollte auch
das dragend logo sein" (das Symbol der .exe im Explorer). Danach:
"eine miniatur vom cover wäre dort noch schön" (Bewertungen) und
"schön wäre es wenn ich die titel von denn fehlenden cover im programm
makieren könnte zum text und namen zu kopieren".

- Ursache "unbekannt" und "kein Arcade": das Frontend auf dem MiSTer
  war noch nicht auf Build 393 (die Verwaltung antwortete auf
  /api/bewertungen mit 404 "unbekannt", Arcade kennt sie erst seit 393).
  Damit das Programm das sagen kann:
  - `fe/verwaltung.py`: `build_id()` (LATEST_BUILD.json neben
    frontend.py), `/api/info` liefert `build`.
  - `dragend_pc_netz`: `Veraltet` bei 404 mit dem Text "unbekannt" auf
    /api/ (nur das sagt die Verwaltung zu einer Anfrage, die sie nicht
    kennt - ein 404 "kein Cover" ist kein altes Frontend); `dragend_pc`: `MINDEST_BUILD = 394`,
    `build_nummer()`, Hinweis unten in der Leiste, Meldung mit dem Weg
    (Scripts -> Frontend Install).
- ROMs: die Seite zeigte nur das Hochladen. Jetzt links die Liste der
  ROMs des Systems (`/api/spiele`): Suche (Anzeigename, Datei, Ordner),
  "Am Fernseher" (auch Doppelklick; ZIP nicht - wie im Browser),
  "In den Papierkorb" (Rueckfrage; `/api/loeschen`); nach dem Hochladen
  und Loeschen neu geladen. `Klient.starten()`, `Klient.loeschen()`.
- Symbol: im gepushten Stand stehen `--icon dragend.ico` und die Datei
  - das Fenster zeigte es ja schon. Im Explorer vermutlich der
  Symbol-Zwischenspeicher von Windows (die alte EXE gleichen Namens
  hatte das Python-Symbol). Zusaetzlich jetzt eine eigene
  App-Kennung (`SetCurrentProcessExplicitAppUserModelID`), damit die
  Taskleiste nicht unter Python gruppiert.
- Bewertungen mit Cover-Miniatur: neue Anfrage `GET /api/cover_bild?
  sys=&name=` (`Bestand.cover_nach_name`). Nur ein NAME (so, wie
  Wertungen und Spielzeit ein Spiel nennen), kein Pfad: `/`, `\`,
  fuehrender Punkt, NUL, leer, zu lang, unbekanntes System -> 400;
  gesucht mit `cover_datei` wie im Frontend, gelesen nur, was die findet
  (.art als PNG); keins -> 404 "kein Cover". `Klient.cover_bild()` gibt
  dann None. In `dragend_pc`: ein Feld 48x64 vor jedem Kasten, ein
  Faden holt die fehlenden nacheinander (`w_offen`, `w_lader`), das
  Bild (`miniatur_bild()`, Verhaeltnis bleibt) kommt ueber die
  Warteschlange in die Oberflaeche; Zwischenspeicher je (System, Name),
  beim Neuladen der Wertungen geleert. Ein altes Frontend (Veraltet)
  beendet das Holen still.
- Namen kopieren: Liste *Ohne Cover* mit Mehrfachauswahl
  (`_baum(..., auswahl="extended")`), Strg+C, Strg+A, rechte Maustaste
  (Name / Dateiname / alle). `App.kopieren(baum, art, alle)` legt eine
  Zeile je Spiel in die Zwischenablage und gibt den Text zurueck; die
  Meldung steht vier Sekunden unter der Liste. Die ROM-Liste bleibt
  Einzelauswahl (Start/Papierkorb gelten fuer ein Spiel), kopieren geht
  dort auch.
- PRUEFUNG: `test_dragend_pc.py` (ROM-Liste, Suche, Start, ZIP,
  Papierkorb, Build/Hinweis, Veraltet nur bei "unbekannt", cover_bild
  samt Pfad-Abwehr, miniatur_bild, Miniaturen in den Bewertungen,
  Kopieren: nichts/zwei/Dateinamen/alle, Strg+A, Strg+C),
  `test_verwaltung.py` Test 9 (cover_nach_name, /api/cover_bild 200/
  404/400) und Test 11 (`build` in /api/info, Arcade-Cover per Name).
- Volle Testreihe: 250 von 250 gruen. Mutationen: mut394 11/11 und
  mut394b 18/18 rot (Veraltet nur bei "unbekannt", Namenspruefung von
  cover_nach_name, 404-Weg von cover_bild, Miniaturen laden/aus dem
  Speicher, Kopieren: alle, Dateiname, Mehrfachauswahl, Zwischenablage,
  Strg+C, Strg+A, Meldung). Ein Ueberlebender ("Miniatur aus dem
  Speicher") fuehrte zur Pruefung "neu gezeichnet ohne neue Anfrage".

## Nachtrag Build 395 - Pads nach der OSD-Belegung, F9 ohne Tastatur

**Stand:** 06.12.2026, `Dragend_Build_395.zip` (build_id
`2026-11-28-395`). Version 5.2.

Nutzer, MiSTer Pi mit einem anderen 8BitDo-Empfaenger, ohne Tastatur:
"dort l,r,start,select nicht funktioniert, bei der F1 Variante geht es
aber dann bleib ich im osd hängen und Frontend läuft noch Musik", dann
"können wir die komplette define joypad buttons aus dem osd ins
frontend mit übernehmen?" und "alles andere muss aber auch wie sonst
weiter laufen". Dazu sein `/proc/bus/input/devices`, das Log und seine
`input_054c_0cda_v4.map`.

- Befund Pad: der Empfaenger laeuft im PlayStation-Classic-Modus
  (054c:0cda, hid-generic), Tasten 304-313. Select/Start liegen laut
  OSD auf 312/313 (fuer das Frontend bisher L2/R2), das OSD selbst auf
  Select+Start - die steckten beide in L+R+Select+Start.
- Befund F9: ohne Tastatur ging das F9 an "Sony ... Consumer Control"
  (kbd-Handler, aber kein KEY_F9 in "B: KEY=") - der Kernel verwirft es.
  MiSTers "MiSTer virtual input" hilft nicht: MiSTer liest es selbst nie
  (input.cpp "skip our virtual device"). Nach der Rueckkehr gab es nur
  ein F9 ohne Nachfasser; beim Start brauchte der Pi zwei.
- `fe/osd_belegung.py` (neu): Format gegen Main_MiSTer `input.h`
  geprueft (NUMBUTTONS 38, SYS_BTN_* 0-11, OSD 21/22, L2/R2 32/33,
  KEY_EMU 0x300, Merker 0x10000.., OSD-Halten 0xFFFF in Stelle 21).
  Nur v4 mit genau 152 Bytes, nur lesend. `umbelegung()` nur fuer
  Pads ohne BTN_SELECT/BTN_START (Rollen -> Frontend-Codes); alle
  anderen leer. `ausstieg()`: L/R/Select/Start aus der Datei; liegen
  die OSD-Tasten ganz in der Kombination, faellt die OSD-Taste weg
  (bevorzugt Start), dann `PAD_COMBO_HOLD_LANG` = 1,0 s. Ohne Datei:
  PS-Classic-Pad 310-313.
- `fe/input.py`: `GERAETE_INFO` aus `scan_devices()` (Tastenbits aus
  "B: KEY=", Wortbreite = long des Kernels; vid/pid), `kann_taste()`,
  `ziel_waehlen()` (dieselbe Reihenfolge wie bisher, nur Geraete, die
  die Taste koennen; unbekannt = wie bisher) - auch fuer
  `dragend_frontend.geraet_wie_frontend()`. `osd_belegung_setzen()` je
  neuem Geraet (Medientasten-Schnittstelle ohne Tasten aus der Datei
  und Tastaturen bekommen nichts), `umgelegt()` in `_translate()`,
  `_neu_abgleichen()` und `read_raw_key()`. `_zustand_kombi()`: eigene
  Kombination je Pad ersetzt die festen, Haltezeit je Treffer.
  `inject()`: kein Ziel -> `fe/virtuelle_tastatur.py` (neu, uinput,
  "Dragend virtuelle Tastatur", Tasten 1-255, bleibt bestehen; wird von
  `scan_devices()` nie geoeffnet); `rescan()` legt sie gleich an, wenn
  sicher keins der Geraete F9 kann.
- `frontend.py`: `F9_RUECKKEHR` (1,5/3/5/8/12 s ab dem ersten Bild),
  `_f9_nach_rueckkehr()` nach `back_to_frontend(vorzeichnen=True)`;
  `_konsole_sichern()` mit Plan und Uhr, nach der Rueckkehr nur mit
  Messung (sitzt das Bild, kein einziges F9). Erste Hilfe:
  `befunde(..., ausstiege=)` nennt Pad und Kombination.
- Hardware-Vorbehalt: ob MiSTer die virtuelle Tastatur sofort annimmt,
  zeigt erst das Geraet (Log `inject(67) -> virtuelle Tastatur`,
  `Virtuelle Tastatur: angelegt`).
- PRUEFUNG: `test_osd_belegung.py` (neu, mit seiner echten Datei und
  seinen Geraeteabschnitten: Format, nur lesen, Tastenbits, Umlegen,
  Kombination je Pad, Menue, Spiel, F9-Ziel, Schnellstart, virtuelle
  Tastatur, F9 nach der Rueckkehr, Erste Hilfe); `test_anleitung.py`
  zaehlt die eine Stelle jetzt in `ziel_waehlen()`.
- `test_vt_nachfassen.py`: die Begrenzung gilt jetzt fuer den Plan
  (`F9_WIEDERHOLUNGEN` beim Start, `F9_RUECKKEHR` nach einem Spiel).
- Volle Testreihe: 251 von 251 gruen. Mutationen: mut395 20/20 rot.
  Ueberlebende unterwegs: "Merker als Taste" war gleichwertig (Merker
  liegen ohnehin ueber KEY_EMU) - die ueberfluessige Pruefung ist raus;
  "lang wie kurz" und "alte Belegung zusaetzlich" fuehrten zu laengeren
  Haltefolgen im Test; "Tastatur bekommt Kombination" deckte einen
  echten Fehler auf (eine Tastatur hat auch Codes ueber 0x100) - Pads
  erkennt das Frontend jetzt an Tasten 0x120-0x13f, eine im OSD als Pad
  belegte Tastatur bekommt nichts.

## Nachtrag Build 396 - Ausstieg am Pad: L+R+L2+R2

**Stand:** 06.12.2026, `Dragend_Build_396.zip` (build_id
`2026-11-28-396`). Version 5.2.

Nutzer nach Build 395, mit dem EVIOCGKEY-Pruefskript am MiSTer Pi
(8BitDo-Empfaenger im PlayStation-Classic-Modus, 054c:0cda), waehrend ein
Spiel lief:
- wildes Druecken: alle Codes kommen an (L 310, R 311, Select 312,
  Start 313, L2 308, R2 309) - der Tastenzustand ist im Spiel lesbar;
- L+R+Select+Start gehalten: nach gut einer Sekunde "OSError: [Errno
  19] No such device", im Log das Pad alle paar Sekunden neu
  ("Geraet: /dev/input/event0 ..." 19:57:17, :22, :25);
- L+R+Select (ohne Start): "[310, 311]", dann ebenfalls weg;
- L1+R1+L2+R2: "[308, 309, 310, 311]" vier Abfragen lang, Pad bleibt.
Der Empfaenger faengt Select-Kombinationen selbst ab und meldet sich neu
an; in dem Moment gibt es das Pad fuer Linux nicht.

- `fe/osd_belegung.py`: `ARTEN` = auto/lrss/schultern,
  `ROLLEN_JE_ART`, `ps_artig()` (kein BTN_SELECT/START, aber 308-313),
  `art_fuer()` (auto: schultern nur fuer die PlayStation-Classic-Art,
  sonst lrss - fuer jedes andere Pad also wie bisher; D-Input-Pads der
  Joystick-Klasse ausdruecklich nicht), `ausstieg(..., art)`: Rollen aus
  der Datei, ohne Datei `PS_SCHULTERN` (310, 311, 308, 309) bzw. fuer
  gewoehnliche Pads 310-313; OSD-Regel wie 395 (die letzte Rolle faellt
  bevorzugt weg). `tasten_text()` kennt L2/R2 und die PS-Codes ohne
  Datei.
- `fe/input.py`: `PAD_AUSSTIEG_FILE` (/media/fat/frontend/pad_ausstieg,
  fehlt = auto), `pad_ausstieg_art()`, `pad_ausstieg_weiter()` (.tmp +
  os.replace, auto = Datei weg), `osd_belegung_setzen()` mit Art;
  fehlen L2/R2 als Taste, aber ABS_Z/ABS_RZ sind da (Xbox-Art), werden
  die Trigger als Achse verlangt (`ausstieg_achsen`,
  `_trigger_gedrueckt()` ueber EVIOCGABS und `_richtung_aus_wert()`);
  sonst bleibt fuer dieses Pad L+R+Select+Start (Log).
  `InputManager.pad_ausstieg_neu()` stellt alle Pads nach dem Umstellen
  neu ein.
- Menue System -> Eingabe & Sprache -> "Ausstieg am Pad" (`pad_ausstieg`),
  Erste Hilfe mit Grund (osd/art/gewaehlt), Hilfetext zum Pad-Ausstieg
  (war seit Build 380 veraltet: "nur Nintendo-Pads").
- PRUEFUNG: `test_osd_belegung.py` Test 12 (Arten, seine beiden
  OSD-Einstellungen, PS ohne Datei, Xbox mit Analog-Triggern, im Spiel:
  L1+R1+L2+R2 -> zurueck, L+R+Select -> nichts; Einstellung im Kreis,
  Unsinn in der Datei -> auto; Menue; Erste Hilfe). Test 6-9 laufen mit
  fester Einstellung "lrss" (Stand Build 395). `test_doku_menue.py`:
  Zeile im Handbuch/Manual.
- Dazu (von der Testreihe gefunden): `fe/system_texte.py` (Erklaerung
  "Ausstieg am Pad"), `fe/vorfuehrung.py` (Gruppe Bedienung),
  docs/Dragend_System_erklaert.html/.pdf neu erzeugt.
- Volle Testreihe: 251 von 251 gruen. Mutationen: mut396 14/14 rot
  (eine davon brach mit einem Fehler ab statt an einer Pruefung - die
  OSD-Regel selbst sichert mut395 "OSD-Ueberschneidung egal").

## Nachtrag Build 397 - RetroAchievements: Ton und Hardcore

**Stand:** 07.12.2026, `Dragend_Build_397.zip` (build_id
`2026-11-28-397`). Version 5.2.

Nutzer: "das oben erwähnte sollten wir auch mit rein nehmen" - der
Erfolgs-Ton und Hardcore aus Sutes RA-Fassung (MiSTer-RA-Popups,
v1.17.0-r1; Quelltext achievements.cpp gelesen: `sound_file` = "" fuer
den eingebauten Ton, "off" = keiner, sonst Dateiname in
/media/fat/achievement_sounds, nur global; `hardcore` 1/0, Vorgabe 0).
Sein eigenes MiSTer_RA ist aelter (sein grep zeigte nur popup_position
und die show_*-Schalter, nicht einmal die Offsets).

- `fe/ra_settings.py`: `hauptprogramme()` (/media/fat/MiSTer, jedes
  `main=` aus der MiSTer.ini ohne Pfadanteil, MiSTer_RA - nur vorhandene;
  die ini wird nur gelesen), `kennt()` sucht `<schluessel>\0` im
  Programm (das Ende zaehlt, weil der Linker "hardcore" in
  "force_hardcore" legen darf), je (Pfad, Groesse, Zeit) gemerkt, ueber
  32 MB nicht gelesen. `toene()`, `ton_lesen()`, `ton_weiter(richtung)`
  (eingebaut -> aus -> eigene .wav -> eingebaut), `standard_fuer()`
  (auch HARDCORE). Geschrieben wird wie bisher nur die eine Zeile
  (`roh_schreiben`, latin-1, .tmp + os.replace, nie angelegt).
- `frontend.py`: Gruppe "Ton & Modus" in `_ra_settings_zeilen()` nur,
  wenn `kennt()`; Handler "ton"; Schalter-Vorgabe ueber
  `standard_fuer()`.
- Ein Schalter fuer MiSTers eigenes Erfolgs-Popup oder die Startbox
  gibt es im RA-Programm nicht - Vorschlag an Sute: `show_unlock_popup`,
  `show_game_info`.
- PRUEFUNG: `test_ra_ton_hardcore.py` (neu): Programme, kennt() (alt
  nein, Sute ja, Ende zaehlt, gemerkt), Ton im Kreis und rueckwaerts,
  Passwort mit Umlaut Byte fuer Byte, nie angelegt, Hardcore mit
  Schreibweise der Datei, Menue ohne/mit (13/15 Zeilen), Bedienung, CRT
  und HDMI gezeichnet. `test_ra_einstellungen.py` unveraendert gruen
  (13 Zeilen ohne die Schluessel).
- Volle Testreihe: 252 von 252 gruen. Mutationen: mut397 13/13 rot
  (zwei Ueberlebende unterwegs: "kennt ohne Ende" und "ini-Pfade
  erlaubt" - der Test legt jetzt ein Programm mit "sound_fileX" und eine
  Datei ausserhalb von /media/fat an).

## Nachtrag Build 398 - Update All aus dem OSD: Dragend wartet

**Stand:** 07.12.2026, `Dragend_Build_398.zip` (build_id
`2026-11-28-398`, enthaelt Build 397). Version 5.2.

Cirdan (Foto: Update-All-Ausgabe, darueber Dragends Fortschritt "Disk
System"): Update All aus dem OSD gestartet, Dragend "klingt sich ein und
startet die Ordner Suche", Dialoge "nicht wegklickbar", Update All "sieht
man nicht mehr". Nutzer: "baue das mal um das beim Update all er
abwartet bis es fertig ist".

- Ursache: open_osd() wartet auf eine Rueckkehr-Taste (back_fe, exit,
  back, osd) bei geloestem Grab - die Tasten, mit denen man Update All
  bedient, sind genau solche; oder OSD_WARTEN_MAX (180 s) laeuft ab.
  Dann back_to_frontend() (F9, Grab, Bild), und der ROM-Waechter sieht
  die neuen Dateien von Update All.
- MiSTer startet Skripte mit popen() (Main_MiSTer menu.cpp,
  MENU_SCRIPTS) - Kindprozess des Hauptprogramms.
- `fe/skript_wache.py` (neu): `laufende_skripte()` liest /proc/*/stat und
  cmdline; zaehlt nur Prozesse mit "/Scripts/" im Aufruf, die vom
  MiSTer-Hauptprogramm (comm "MiSTer...") abstammen - nicht Dragend, nicht
  seine Vorfahren (aus Scripts gestartet), nicht seine Kinder (was Dragend
  selbst startet), nicht Dienste an init (zaparoo). `SkriptWache`: einmal
  je Sekunde, `sofort=True` frisch.
- `frontend.py`: `next_action()` -> `_skript_pause()` (Musik aus, Grab
  frei, nichts zeichnen, Eingaben verwerfen, danach Musik an und
  `back_to_frontend()`); `open_osd()`: waehrend des Skripts ruhen
  Rueckkehr-Tasten und Zeitlimit, vor dem Zurueckholen frisch geprueft.
- RA: `VORGESCHLAGEN` (show_unlock_popup, show_game_info, Vorgabe AN)
  erscheinen nur, wenn ein RA-Programm sie kennt (Sute: "Ich baue nix in
  die CFG ein" - heute kennt sie keins).
- PRUEFUNG: `test_skript_wache.py` (neu, nachgebautes /proc): Update All
  erkannt (auch Enkel, MiSTer_RA), zaparoo-Dienst/eigene Kinder/Dragend
  aus Scripts nicht, ohne MiSTer nichts; Takt; Hauptschleife ohne Bild;
  open_osd: B/Esc und 4 s > Zeitlimit waehrend des Skripts ohne
  Rueckkehr, danach B wie bisher; RA-Zeilen nur mit kennt().
- Volle Testreihe: 253 von 253 gruen. Mutationen: mut398 13/13 rot.

## Nachtrag Build 399: Dragend Town (Discord)

Nutzer: "Wäre es möglich eine Art Dragend town zu machen? ... mit
Nickname ... Ra achviements vergleichen, oder man darüber sich zum
netplay core nutzen verabreden kann?" - "Einen Dragend discord Server
gibt es" - "Ja fangen wir mal an".

- Stufe 1 ohne eigenen Server: ein Discord-Webhook. Wer die Adresse
  kennt, kann in diesen einen Kanal schreiben, sonst nichts.
- `fe/town.py` (neu): `town.json` (webhook, name, spielt, erfolge,
  netplay - Vorgabe alles AUS); `webhook_gueltig()` nur
  discord(app).com/api/webhooks/<id>/<token>; `maskiert()`;
  `entschaerfen()` (Markdown, "@" + Nullbreite) und `allowed_mentions`
  leer; `Sender` (eigener Faden, ABSTAND 2 s, hoechstens 20 offen);
  `senden_jetzt()` (429 -> einmal retry_after); `Town` (spielt je Spiel
  hoechstens alle 15 min).
- `frontend.py`: Spielstart (`_town_spielt`, nicht in der Vorfuehrung),
  RA-Waechter mit `town=True` (`_town_erfolg`), Kontextmenue "Mitspieler
  suchen (Discord)" (`town_netplay`), System -> Dragend Town:
  `town_test` (Testnachricht oder Hinweis auf die Verwaltung) und die
  Schalter `town_spielt`/`town_erfolge`/`town_netplay_an` (erst nach der
  Einrichtung sichtbar).
- Verwaltung: Reiter "Town", `GET/POST /api/town` (Adresse nur
  gekuerzt, falsche Adresse 400, `entfernen`), `POST /api/town_test`.
- Geheimnis: `town.json` in `sicherung.DRAUSSEN`; `fehlerbericht`
  schwaerzt die Adresse aus town.json und jede Webhook-Adresse per Muster.
- PRUEFUNG: `test_town.py` (neu): Adresse, Einstellungen, Entschaerfen,
  Senden (429, 404, kein Netz, Protokoll ohne Adresse), Sender-Faden,
  Schalter und 15-min-Sperre, Frontend (Vorfuehrung, Systemmenue,
  Testnachricht, Mitspieler suchen), Verwaltungs-API, Sicherung und
  Fehlerbericht, kein Webhook im Repo. `test_kontextmenue.py`: der neue
  Punkt nur bei Spiel und Netplay-Suche AN.
- Volle Testreihe: 254 von 254 gruen. Mutationen: mut399 24/24 rot.

## Nachtrag Build 400: Dragend Town mit eigenem Bot

Nutzer: "Also Stufe 2 auch mit bot das will ich ausprobieren! Auch wenn es
noch nicht viele nutzen mir egal" - gewaehlt: Live-Tafel in Discord,
Bestenlisten & Befehle, Tafel auch am Fernseher; "erstmal zum testen eine
exe vielleicht später dann als Cloud host".

- `town_bot/town_kern.py` (neu, nur Standardbibliothek): SQLite (spieler,
  status, ereignisse, einstellungen); `/anmelden` gibt einen Schluessel,
  gespeichert wird nur sein SHA-256; `online()` (Tafel AN, nicht "weg",
  Lebenszeichen < 180 s); `bestenliste()` (Spielzeit/Erfolge, Woche/gesamt);
  `spiel_suche()` (LIKE mit Escape); `Api.anfrage()`: GET /api/tafel, POST
  /api/hallo, /api/status, /api/ereignis - 401 ohne Schluessel, 429 nach 10
  Fehlversuchen je Adresse und ueber 60 Anfragen je Schluessel und Minute,
  413 ueber 8 KB, 400 bei kaputten Daten; Meldungen entschaerft in eine
  Warteschlange fuer Discord.
- `town_bot/town_server.py` (neu): ThreadingHTTPServer, Zeitlimit je
  Verbindung, zu grosse Koerper ungelesen abgewiesen.
- `town_bot/dragend_town_bot.py` (neu, discord.py): Ersteinrichtung im
  Fenster (Token verdeckt, town_bot.json), Befehle /town-einrichten (nur
  Admins), /anmelden, /abmelden, /wer, /bestenliste, /spiel; Tafel-Nachricht
  angepinnt, nur bei Aenderung (oder jede Minute) neu; keine Erwaehnungen.
- `.github/workflows/town_bot.yml` (neu): Windows-EXE, Tag `bot-v*`.
- `fe/town.py`: server/schluessel/tafel; `modus()` (Bot vor Webhook);
  `bot_anfrage()`; Sender fuer Bot-Auftraege; Town: Meldungen ueber den
  Bot, `gespielt()` (ab 60 s, mit "spielt"), `zustand()`,
  `herzschlag_einmal()` (Tafel AUS -> einmal "weg"), `herzschlag_starten()`,
  `abschied()`, `tafel()`, `hallo()`.
- Frontend: Zustand bei Spielstart/-ende (nicht in der Vorfuehrung),
  Herzschlag ab run(), abschied() in _beenden(), Tafel am Fernseher
  (`town_tafel`), Schalter `town_tafel_an`; Testnachricht mit Bot = hallo.
- Verwaltung: Town-Server, Schluessel (verdeckt, nur gekuerzt zurueck),
  "Town-Bot entfernen"; Fehlerbericht schwaerzt den Schluessel.
- PRUEFUNG: `test_town_bot.py` (neu): Texte, Schluessel nur als Hash,
  neuer Schluessel/abmelden, Tafel-Regeln, Bestenlisten, Suche mit %/_,
  alle Fehlerfaelle der Api, Sperre und Bremse, HTTP ueber localhost,
  Discord-Teil mit Attrappen (Befehle, Rechte, /anmelden, Tafel anlegen/
  anpinnen/bearbeiten/neu, Meldungen). `test_town.py` Test 10: echter
  Bot-Kern ueber localhost - Tafel/Spiel nach Schaltern, alles an den Bot
  statt Webhook, Tafel AUS = sofort herunter, abschied, falscher Schluessel,
  Tafel am Fernseher (auch ohne Bot), Verwaltung, Fehlerbericht.
- Volle Testreihe: 255 von 255 gruen. Mutationen: mut400 32/32 rot.

## Nachtrag Build 401: Town-Bot - Windows-Bau repariert

Nutzer (GitHub-Lauf "windows" rot): `UnicodeEncodeError: 'charmap' codec
can't encode character '​'` in `tools/test_town_bot.py`.

- Ursache: unter Windows schreibt Python in eine umgeleitete Ausgabe mit
  cp1252. Schon das Ausgeben einer BESTANDENEN Pruefung (mit dem
  Nullbreite-Leerzeichen aus `entschaerfen()`) brach ab. Hier unter Linux
  (UTF-8) nicht zu sehen - nachgestellt mit `PYTHONIOENCODING=cp1252`.
- Dasselbe haette den Bot selbst getroffen, sobald seine Ausgabe nicht in
  ein Konsolenfenster geht (Dienst, Protokolldatei, Cloud) und ein Server-
  oder Nutzername Emoji enthaelt.
- `tools/test_town_bot.py`: stdout/stderr auf UTF-8 mit `errors=replace`;
  neue Pruefung: ein Kindprozess mit `PYTHONIOENCODING=cp1252` gibt nach
  `ausgabe_sicher()` Emoji und Nullbreite-Leerzeichen ohne Absturz aus.
- `town_bot/dragend_town_bot.py`: `ausgabe_sicher()` am Anfang von `main()`.
- Workflow: `PYTHONUTF8=1` fuer den Pruefschritt; Bot-Version 1.1.
- Nutzer: "denn bot braucht ja sonst keiner ueber github zu beziehen der
  sollte ja nur fuer mich sein" - "nur von hand": Workflow nur noch
  `workflow_dispatch`, kein Tag-Ausloeser, kein Release-Schritt,
  `contents: read`, Artefakt 90 Tage. Handbuch/README entsprechend.
- Volle Testreihe: 255 von 255 gruen. Gegenprobe: ohne `ausgabe_sicher()` ist
  die neue Pruefung rot.

## Nachtrag Build 402: Town-Bot 1.2 - Token mit Steuerzeichen

Nutzer (Foto vom ersten Start der EXE): `ValueError: Forbidden control
character detected in headers. Potential header injection attack.` - aus
`discord.http.static_login` -> aiohttp.

- Ursache: im gespeicherten Token steckte ein Steuerzeichen. Unter Windows
  liest `getpass` Taste fuer Taste; Strg+V kommt dort als Zeichen `\x16`
  an, eingefuegter Text kann zusaetzlich `\r` mitbringen. Die alte Pruefung
  (`len >= 50`, `strip()`) liess das durch, der Token wurde so gespeichert
  und aiohttp lehnte die Kopfzeile `Authorization` ab.
- `town_bot/dragend_town_bot.py`: `token_saeubern()` (nicht druckbare
  Zeichen, Leerraum, Anfuehrungszeichen raus), `token_gueltig()` (drei Teile
  mit Punkten); Ersteinrichtung fragt bei Unsinn neu; ein gespeicherter
  Token wird beim Start bereinigt und zurueckgeschrieben, ein ungueltiger
  verworfen (neu eingeben); jeder andere Fehler aus `bot.run()` als Meldung
  ohne den Token, bei Netzfehlern mit Hinweis auf das Internet. Version 1.2.
- Enthaelt den noch nicht hochgeladenen Nachtrag zu Build 401 (Workflow nur
  von Hand).
- PRUEFUNG (`test_town_bot.py`): Token-Form, Reinigung, `main()` mit
  verschmutztem/ungueltigem Token, Startfehler ohne Token in der Ausgabe,
  Netzfehler, Ersteinrichtung mit erst falscher, dann verschmutzter
  Eingabe. Gegenproben: alle 7 Mutanten rot.
- Volle Testreihe: 255 von 255 gruen.

## Nachtrag Build 403: "2 online" auf der Hauptseite

Nutzer: "am mister selber kann ich nicht sehen wer gerade online ist? das
waere nice to have" - "Dann mach das fehlerfrei und ohne Performance
verlust".

- `town_bot/town_kern.py`: `Daten.online(jetzt, ohne=)`; `/api/tafel`
  liefert zusaetzlich `andere` (ohne den Fragenden). Bot 1.3.
- `fe/town.py`: `Town.online_andere` (None = nichts zeigen) und
  `online_stand` (zaehlt Aenderungen); `online_holen()` laeuft im
  Herzschlag-Faden einmal je Minute. Ohne Bot, bei Fehlern, bei einem
  aelteren Bot ohne `andere` oder Unsinn: None.
- `frontend.py`: `_town_online_zeichnen()` in `_draw_status_bar()` - liest
  nur die Zahl (keine Datei, kein Netz), gruener Punkt + "%d online" in der
  Stufe der Tastenlegende, weicht einer Meldung und zu wenig Platz; die
  Tastenlegende rueckt nach links. `_town_online_neu()` im Leerlauf von
  `next_action()`: nur wenn sich `online_stand` geaendert hat, nur auf der
  Hauptseite, nicht in der ersten Sekunde nach einer Taste, nicht ueber
  Suche/Dialogen; sonst nur gemerkt.
- PRUEFUNG: `test_town.py` Test 11 (echter Bot-Kern: man selbst/versteckte/
  abgemeldete zaehlen nicht, Stand nur bei Aenderung, Ablehnung/Webhook/
  aelterer Bot/Unsinn = nichts; Zeichnen auf CRT und HDMI ohne Datei- und
  Netzzugriff, gruener Punkt, weicht langer Meldung; Leerlauf-Regeln),
  `test_town_bot.py` (`andere`).
- Volle Testreihe: 255 von 255 gruen. Mutationen: mut403 15/15 rot (ein gleichwertiger Mutant entfernt: die doppelte Bot-Pruefung in online_holen, tafel() prueft selbst).

## Nachtrag Build 404: Town-Bot 1.4 - Testnachricht sichtbar, Fehler mit Grund

Nutzer (Foto: Bot 1.3 laeuft, "In Discord als Dragend-Town#7756", Town-Reiter
mit Server und Schluessel): "neuer bot macht nichts ich kann keine
testnachricht schicken nicht vom mister selbst und auch nicht aus dem web !
im discord kommt nichts an".

- Zwei Luecken zugleich: (1) im Bot-Modus prueft die Testnachricht nur die
  Verbindung (`/api/hallo`) - in Discord erschien bewusst nichts, das sah
  wie ein Fehler aus; (2) das Bot-Fenster zeigte nicht, ob Dragend
  ueberhaupt ankommt, und Dragend meldete nur "(0)" bzw. "(401)". So war
  nicht zu unterscheiden, ob die Windows-Firewall blockt, der Schluessel
  alt ist oder alles geht.
- `town_kern.Api`: `protokoll` (Zeilen fuers Fenster): "Verbunden: Name (von
  IP)" bei jedem hallo, "Abgewiesen: Schluessel ungueltig (von IP)" je
  Adresse hoechstens einmal je Minute; `_hallo` stellt "👋 Name ist mit der
  Dragend Town verbunden." in den Kanal, je Spieler hoechstens alle 2 min.
- `dragend_town_bot.py`: `fenster_zeile()` mit Uhrzeit; beim Start der
  Town-Kanal (oder der Hinweis auf /town-einrichten) und ein Hinweis auf die
  Firewall. Version 1.4.
- Dragend (`_town_test`) und Verwaltung (`bot: true` in der Antwort, JS):
  Status 0 -> `town_bot_weg` (Fenster, Adresse, Firewall Port 8091), 401 ->
  `town_bot_schluessel`, 429 -> `town_bot_gesperrt`.
- Handbuch 8l-3 / Manual: "Wenn Dragend den Bot nicht erreicht" (Gegenprobe
  mit dem Handy, Netzwerkprofil Privat, App zulassen, netsh-Befehl).
- PRUEFUNG: `test_town_bot.py` (hallo im Kanal nur alle 2 min, entschaerft;
  Fenster-Zeilen; Abweisung je Adresse 1x/min), `test_town.py` (Testnachricht
  im Kanal, falscher Schluessel und Bot aus mit Grund am Fernseher, Antwort
  der Verwaltung mit `bot`).
- Volle Testreihe: 254 gruen, 1 rot (test_hintergrund, Zeitmessung waehrend paralleler Gegenproben) - einzeln dreimal gruen. Gegenproben: 8/8 rot.

## Nachtrag Build 405: Town-Fenster und Freundesnachrichten

Nutzer: "kann man sich wohl auch nachrichten vom mister selbst per
angeschlossener tastatur von benutzer zu benutzer schicken oder dort auch
quasi aehnlich wie im discord ein eigenes fenster anzeigen lassen wo alles
drin steht? ... freundsnachrichten hin und her schicken?" - "alles umsetzen
fehlerfrei!!"

- Bot 1.5, `town_bot/town_kern.py`: Tabellen `verlauf` (300 Eintraege),
  `post`, `block`; Spalten `post`/`dm` in `spieler` (alte town.db per
  ALTER TABLE, Vorgabe AUS). Wege: `GET /api/verlauf` (50), `POST
  /api/nachricht` (200 Zeichen, 3 s Abstand, 10/min, entschaerft in den
  Kanal), `POST /api/einstellung`, `GET /api/spieler` (wer Post AN hat, plus
  selbst Blockierte), `GET /api/post`, `POST /api/post_senden` (beide Post
  AN, 10/min, stilles Blockieren, DM-Auftrag bei `dm`), `post_gelesen`,
  `post_loeschen` (nur eigener Eingang), `blockieren` (loescht auch die
  Post des Blockierten). Ereignisse landen auch im Verlauf. Tafel liefert
  `post_neu`. Aufraeumen: gelesen 14 Tage, sonst 30. `/abmelden` loescht
  Post, Sperren und Verlauf der Person.
- `dragend_town_bot.py`: `on_message` (nur Menschen, nur Town-Kanal) ->
  Verlauf; Message Content Intent mit Rueckfall (`PrivilegedIntentsRequired`
  -> ohne Mitlesen neu starten); Ausgang mit `("dm", discord_id, text)` ->
  Direktnachricht.
- `fe/input.py`: `TEXT_TASTEN`/`zeichen_fuer()` (QWERTZ), `read_text_key()`
  (Zeichen mit Umschalt/AltGr ueber EVIOCGKEY, Ruecktaste, sonst Aktion).
- `fe/town.py`: Schalter `post`/`dm`, `text_saeubern()`, `verlauf()`,
  `nachricht()`, `freunde()`, `post()`, `post_senden()`, `post_gelesen()`,
  `post_loeschen()`, `blockieren()`, `abgleichen()` (nur bei Aenderung; im
  Herzschlag), `post_neu` aus der Tafel-Abfrage.
- `frontend.py`: `town_fenster_bildschirm()` (von unten gefuellt, 15 s,
  blaettern, A/Buchstabe schreibt, Y = Post), `_town_eingabe()`,
  `_town_text_waehlen()` (Tastatur oder Schnellnachricht),
  `town_post_bildschirm()` (Liste, lesen, antworten, loeschen, blockieren,
  freigeben, alle loeschen), "Post: n" in der Statuszeile, Kontextmenue
  "Dragend Town", Systemmenue `town_fenster`/`town_post`/`town_post_an`/
  `town_dm_an` (Schalter erst nach Bestaetigung des Bots).
- Verwaltung: Schalter Post/DM. Handbuch 8l-3 / Manual, system_texte,
  Vorfuehrung, Message Content Intent in der Einrichtung.
- PRUEFUNG: `test_town_bot.py` Test 8 + Discord-Teil (Migration, Verlauf,
  Bremsen, Post mit allen Regeln, Blockieren, Aufraeumen, abmelden,
  on_message, DM, Intent), `test_town.py` Test 12 (Tastatur ueber eine Pipe,
  echter Bot-Kern: Abgleich, Nachricht, Post, Fernseher-Ablaeufe,
  Statuszeile, Schalter), `test_kontextmenue.py`.
- Volle Testreihe: 255 von 255 gruen. Mutationen: mut405 33/33 rot.

## Nachtrag Build 406: Schnee pausiert beim Blaettern, Spieleliste gebuendelt

Nutzer: "Ich will unbedingt noch das es schneller und fluessiger laeuft!"
- "1 und 2 machen" (1 = Taste halten in langen Spielelisten, 2 = Schnee beim
Blaettern pausieren). Grundlage Bench 32: U 58 ms je Wanderschritt (6,64
MB), W Tastendruck 50 ms ohne / 69 ms mit liegendem Schnee.

- `fe/weihnachten.py`: `SCHNEE_RUHE = 1.0`. `frontend.py`
  `_schnee_einsetzen_erlaubt()`: nach einer Taste erst nach 1 s Ruhe wieder
  (nicht im Attract-Modus); der erste Druck raeumt ihn weg, er kommt an
  denselben Stellen zurueck.
- `frontend.py`: im Listenaufbau (`_draw_page_items_impl`, try/finally)
  sammelt `draw_list_row()` Randbalken (FEIN) und gedimmte Namen der nicht
  markierten Zeilen in `self._zeilen_buendel`; `_zeilen_buendel_zeichnen()`
  zeichnet sie mit `rect_viele` je Farbe und EINEM `text_viele`, ohne C
  ueber `text()`. Schalter `ZEILEN_BUENDELN`. Die Abschneideregeln stehen
  nur in C (wie bei `text_viele` vorgesehen).
- `fe/framebuffer.py` `_glyphbytes()`: schneller Weg ueber
  `b"".join(map(tab.__getitem__, s))`, fehlende Zeichen ueber die alte
  Schleife.
- x86 ohne Flip: Wanderschritt ~1,27 -> ~1,06-1,15 ms. Am Geraet ungemessen.
- Handbuch/Manual (Weihnachts-Deko), `system_texte` "Weihnachts-Deko",
  System-PDF neu.
- PRUEFUNG: `test_zeilen_buendel.py` (neu; Byte fuer Byte gegen den alten
  Weg auf 1080p, 720p, 320x240, hochkant, gemischte Systeme, Favoriten,
  Ordner, Feinheiten an/aus, Laufschrift, ohne C; Buendelung gezaehlt;
  `_glyphbytes`; Gegenprobe), `test_weihnachten.py` Block Build 406.
- Volle Testreihe: 256 von 256 gruen (`test_ruckler_posten.py` unter
  Parallellast einmal rot, allein 3x gruen). Mutationen: mut406 11/11 rot
  (eine gleichwertige Mutante - doppelte Randpruefung - durch Entfernen der
  Doppelung erledigt).

## Nachtrag Build 407: Dragend Town von ueberall, Anleitung fuer Mitspieler

Nutzer: "wir braeuchten noch eine pdf fuer die nutzer damit diese wissen was
sie tun muessen um dragend town zu bekommen und einzurichten!" - Hosting:
"Ein kleiner Server in der Cloud mit https ... gibt es irgendwo was das man
kostenlos nutzen kann?" -> Empfehlung Tailscale Funnel jetzt, Oracle "Always
Free" spaeter; "machen wir so und pdf fuer die nutzer auch machen!"

- Bot 1.6, `town_bot/town_server.py`: `echte_ip()` - kommt die Verbindung
  von localhost (Funnel, spaeter Caddy), zaehlt der LETZTE Eintrag von
  `X-Forwarded-For` (die davor kann der Absender selbst schicken); sonst die
  Verbindung. Damit sperrt die Fehlversuch-Sperre nicht alle zugleich.
- `town_kern.adresse_saeubern()` (dieselbe Regel wie Dragends
  `server_saeubern()`). `dragend_town_bot.py`: `/town-adresse` (Admins;
  leer = anzeigen, `auto` = Heimnetz; speichert ueber `adresse_speichern`
  in `town_bot.json`, Token bleibt), Startpruefung der Adresse (ungueltig ->
  Hinweis, automatische), Heimnetz-Hinweis auf Funnel, Ersteinrichtung
  nennt `/town-adresse`.
- Dragend: `town_bot_weg_https` (kein Firewall-Hinweis bei https-Adresse,
  am Fernseher und im Browser; `/api/town_test` meldet `https`).
  `verwaltung.html`: die Meldung "nicht erreichbar" hatte denselben
  Schluessel `town_bot_weg` wie der Knopf "Town-Bot entfernen" im selben
  Objekt - der Knopf trug den Fehlertext (seit Build 404). Jetzt
  `town_bot_fern`/`town_bot_fern_https`.
- docs: `town_mitspieler_source.html` -> `Dragend_Town_Mitspieler.pdf` (11
  Seiten, echte Bilder aus Dragend und der Verwaltung),
  `town_einrichtung_source.html` -> `Dragend_Town_Einrichtung.pdf` (16
  Seiten: EXE von Hand ueber Actions, Message Content Intent, Kapitel 10
  Tailscale Funnel, Bot 1.6). `docs/PDF_ERZEUGEN.md`, Handbuch/Manual 8l-3.
- PRUEFUNG: `test_town_bot.py` (echte_ip, Sperre je Absender hinter dem
  Funnel ueber echten HTTP-Server, `/town-adresse` mit allen Faellen, Start
  mit ungueltiger/gueltiger Adresse, Speichern behaelt Token, die beiden
  Anleitungen: Inhalt, Bilder lokal, PDF da), `test_town.py` (https-Texte,
  `/api/town_test`, kein Text-Schluessel doppelt in der Verwaltung).
- Volle Testreihe: 256 von 256 gruen. Mutationen: mut407 14/14 rot.

## Nachtrag Build 408: schnellerer Start (Punkt 3, sicherer Teil)

Nutzer: "Ja machen" (Punkt 3: der Start, nur der sichere Teil - nicht die
halbe Sekunde im Startskript, nicht die F9-Frist). Grundlage Bench 32
(Build 406): "Programm geladen 899 ms", "davon _partition_core_cats()
230 ms", "davon build_collections_category() 208 ms", "davon scan_games()
536 ms" trotz voll getragenem Vorlauf.

- `fe/faul.py`: `Modul(name)` - Stellvertreter, laedt beim ersten Zugriff,
  Untermodule (urllib -> urllib.request) nach, Setzen trifft das echte
  Modul (so bleiben die Attrappen der Pruefungen gueltig), eine fehlende
  Abhaengigkeit IM Untermodul bleibt ModuleNotFoundError. Umgestellt:
  urllib in frontend.py, fe/town, fe/kultboy, fe/retroachievements,
  fe/art, fe/update_check, fe/verwaltung, stream_server, rainwave;
  http.server in fe/verwaltung und stream_server; xml.etree in fe/arcade.
  NICHT zipfile: fe/rueckfall.py laeuft auch allein (die Installer rufen
  es vor dem Update, ohne das Paket fe) und holt fe/sicherung.py als
  "import sicherung" - beide bleiben ohne fe/faul.py (die volle
  Testreihe hat das gefunden: test_rueckfall).
  Am PC: frontend.py laden 90,9 -> 69,2 ms (Untergrenze mit allem vorab
  48,7 ms).
- `build_collections_category()`: erst die Kandidaten (first_played dieses
  Jahr, Spielzeit), dann `_sammlung_eintraege()` - sucht nur diese im Baum,
  in Pool-Reihenfolge, erster Treffer gewinnt; kein Pool mehr beim Start.
  Ein kaputter Spielzeit-Eintrag wird uebergangen. Am PC bei 40.000
  Spielen 9,5 -> 2,6 ms. `_attract_games_pool()` merkt sich sein Ergebnis
  nur, wenn `self.cats` waehrenddessen dieselbe Liste blieb (der Pool
  entsteht jetzt beim RA-Vorwaermen in dessen Faden).
- Messen statt raten: Startmarken "davon Laufwerke/ROM-Ordner gemerkt" und
  "davon ROM-Waechter angemeldet" (bisher in "davon scan_games()"
  enthalten), `fe/scan.CORES_ZEITEN` + Logzeile "Core-Ordner: ..." + Bench
  A "CORE-ORDNER".
- PRUEFUNG: `test_faul_laden.py` (neu: nach dem Laden keine schwere
  Bibliothek, Stellvertreter, alle Stellen fuehren zum echten Modul, kein
  schwerer Import oben in den Dateien, fe/rueckfall.py und fe/sicherung.py
  laufen ohne Paket fe, Ladezeit), `test_sammlungen_schnell.py`
  (neu: 300 Zufallsbaeume gleich wie der alte Weg, Randfaelle, kein Pool,
  Neuaufbau waehrend des Pool-Baus, Zeit).
- Volle Testreihe: 258 von 258 gruen (der erste Lauf fand test_rueckfall
  und den Stand der Funktionsliste - beides behoben). Mutationen: mut408
  14/14 rot.

## Nachtrag Build 409: Town-Tafel und Town-Fenster neu, Start-Fix

Nutzer (nach fuenf Entwuerfen, mit Dragends Zeichenfunktionen gerendert):
"dann nehmen wir a bei der tafel auch a und denn fix machen ! fehlerfrei".

- Start-Fix: Bench 32 mit Build 408 zeigte "davon Laufwerke/ROM-Ordner
  gemerkt 868 ms" (vorher zusammen mit dem ROM-Waechter 536 ms) - der
  RA-Erstabruf lud seit Build 408 seine Netz-Bibliotheken selbst, genau
  waehrend des Aufbaus, und nahm dem Hauptfaden die Rechenzeit. Der Faden
  wird jetzt im Konstruktor angelegt und erst nach "Rest des Aufbaus"
  gestartet (Marke "RA-Abruf angestossen (nach dem Aufbau)"); bis dahin
  kein Neuversuch (_ra_retry_next + 3600), beim Start wie bisher + 4 s.
  test_start_ra_einmal.py prueft Stelle, Einmaligkeit und Sperre.
- Tafel A (`_town_tafel_zeichnen`): Kopfband (KW, n online), links
  "Jetzt am MiSTer" als Streifen in der Systemfarbe (`_town_sysfarbe`:
  Anzeigename und Schluessel), Punkt gruen/gelb, Name gross, Spiel, System
  und Minuten (rutschen in die zweite Zeile, wenn oben kein Platz ist),
  "+n weitere"; rechts Spielzeit mit Plaketten Gold/Silber/Bronze und
  `_wertung_segmente`, RA-Erfolge (1 Erfolg / n Erfolge / ohne Anzahl);
  Stempel "Wochensieger" (`_town_stempel`, ohne Umlaut - das grosse Oe der
  Schrift ist kaum lesbar). Zahlen vom Bot ueber `_town_zahl` (Unsinn = 0).
- Fenster A (`_town_fenster_zeichnen`): Bloecke statt Zeilen - Tagestrenner,
  Ereignisse (8x8-Symbole `TOWN_SYMBOLE`, Systemfarbe/gelb/lila, "~" am
  Ende), Blasen (umbrochen, hoechstens 6 Zeilen, eigene rechts in
  C_ACCENT, Discord mit Hinweis); unten ausgerichtet, Blaettern in
  Bloecken; Seitenleiste aus `Town.online_liste` (neu: `online_saeubern()`
  in `online_holen()`, beim Oeffnen einmal geholt, wenn unbekannt) und
  Post; Eingabezeile.
- Ab 640x400; darunter (Roehre) und wenn das Zeichnen scheitert die
  bisherigen Textseiten (Log-Eintrag). Die bestehenden Pruefungen laufen
  auf 320x240 und bleiben unveraendert.
- PRUEFUNG: `test_town_bild.py` (neu: 640x480/1280x720/1920x1080 -
  Inhalte, kein Text ueber den Rand, 25 Spieler, lange Namen, leer,
  Unsinn vom Bot, Roehre, Rueckfall; Fenster: Ereignisse, Symbole/Farben,
  Blasen links/rechts, Umbruch, Tagestrenner, Seitenleiste, Blaettern,
  Tastenlogik, Online-Liste geholt/nicht geholt, online_saeubern).
- Volle Testreihe: 259 von 259 gruen. Mutationen: mut409 15/15 rot (eine
  fast gleichwertige Mutante fuehrte zu einer einfacheren Regel: System und
  Minuten weichen nur noch nach unten, wenn der Name sonst gekuerzt wuerde).

## Nachtrag Build 410: Version 5.3 (Release-Vorbereitung)

- Version ueberall 5.3 (`VERSION`, `frontend/VERSION`, `FRONTEND_VERSION`,
  Kopf von `frontend.py`, README-Titel, Einsteiger-Quellen DE/EN). Changelog:
  oben "Nach v5.3" (leer), darunter der Block "v5.3" mit den Builds 371-410.
- Dragend PC: alle Download-Links zeigen auf `releases/tag/pc-v1.2` statt
  `releases/latest` - ab dem 5.3-Release ist "latest" Dragend selbst, und
  dort haengt keine EXE. README, Handbuch, Manual, `pc_tools/README.md` und
  `docs/RELEASE_v5.3.md` (Text fuers GitHub-Release) sagen es ausdruecklich.
  Bei einem neuen Dragend-PC-Release den Tag an allen Stellen nachziehen -
  `test_release_links.py` verlangt ueberall denselben.
- `screenshots_bauen.py`: Platzhalter-Cover mit Titel (`_cover_mit_titel`),
  `alte_bilder_weg()` (nur im screenshots/-Ordner des Repos), neu
  `town_bilder()` (Tafel und Town-Fenster mit Beispieldaten ueber einen
  Bot im selben Prozess) und `weihnachts_bild()`. Alle 23 Bilder neu, die
  alten Reste (`crt_vorher_nachher.png`, `preview_9_liste_raster.jpg`,
  `screenshot_1/2_*.png`) weg. Erzeugen: `TZ=Europe/Berlin python3
  tools/screenshots_bauen.py`.
- Bildpfade: `docs/HANDBUCH.md` und `docs/MANUAL_EN.md` banden
  `screenshots/...` ein (von docs/ aus falsch, auf GitHub leere Bilder),
  jetzt `../screenshots/...`; ebenso `docs/notizen/VORSCHAU.md`. Handbuch und
  Manual zeigen jetzt auch Tafel, Town-Fenster und Weihnachts-Deko.
- PDFs: alle neu (Anleitung, Installation, Einsteiger je DE/EN,
  Funktionsliste, System erklaert, Town Einrichtung/Mitspieler). Die
  Mitspieler-PDF hat die neuen Bilder von Tafel und Fenster (1220x686, siehe
  PDF_ERZEUGEN.md). Unbenutzte `docs/Dragend_Anleitung_1.pdf` (alt) entfernt.
- PRUEFUNG: `test_release_links.py` (neu) - kein `releases/latest`, alle
  Dragend-PC-Links auf denselben festen pc-v-Tag, jedes eingebundene Bild
  existiert relativ zum Dokument, screenshots/ nur `preview_*.png`,
  Changelog-Abschnitte "Nach v<VERSION>" / "v<VERSION>".
- Volle Testreihe: 260 von 260 gruen. Mutationen: mut410 13/13 rot (Links
  zurueck auf latest, alter pc-Tag, Release-Text ohne Tag, Bildpfade alt,
  Weihnachtsbild fehlt, Changelog-Abschnitte, Versionsstellen).

## Nachtrag Build 411: gemeinsame Wertungen ueber Dragend Town

- NUTZER: "wenn andere meine bewerteten Spiele sehen koennen und diese mit
  ihren Wertungen vergleichen koennten! ... gemeinsame Bewertung" - "Wir
  machen alles! Bitte fehlerfrei!"
- `fe/town_wertung.py` (neu, ohne Netz und Bildschirm): Spiel-Schluessel
  `System|titel` aus dem Dateinamen (Klammern weg, II-IX als Ziffern, nicht
  I/V/X, "The" vorne/hinten, "&" = "and"; Hacks/Randomizer/Uebersetzungen
  `|hack`), `lokal()` (neuere Datei gewinnt), `pakete()` (<= 25 und < 7000
  Bytes), `unterschied()` (loescht nie, wenn lokal leer), `saeubern()`,
  Town-Wertung ab 2, Stempel ab 3 (TOWN HIT >= 85, TOWN GURKE < 30),
  `vergleich()`, `ordner()`/`knoten()` fuer das Testarchiv.
- `fe/town.py`: Schalter `wertungen` (Vorgabe AUS), `wertungen_takt()` im
  Herzschlag (teilen an/aus melden, alle 300 s holen, abgleichen, Kopie
  `/media/fat/frontend/town_wertungen.json`, AUS: Kopie weg), alter Bot
  (404) nur alle 300 s, `wertung_melden()`/`wertung_weg()`/`bald_holen()`,
  `bot_anfrage(max_bytes=...)`. Der Faden schlaeft mit dem echten
  `time.sleep` (`_SCHLAF`) - `_harness.make_frontend` ersetzt es kurz, und
  der Faden lief dann im Kreis (429 in test_town.py).
- `frontend.py`: Steckbrief (Town-Wertung, die anderen, "+n"), Kontextmenue
  "Town-Meinungen" -> Meinungskasten (ab 640 Bild, sonst/bei Fehler Text;
  die eigene Wertung kommt von der Karte), System -> Dragend Town:
  teilen (`town_wertungen_an`) und Geschmack vergleichen (`town_vergleich`),
  Testarchiv-Ordner "Dragend Town" (vier Unterordner, nur eigene Sammlung;
  der Sammlungs-Index wird im Hintergrund gebaut - 20000 Spiele: 144 ms am
  PC, auf dem MiSTer gut eine Sekunde), Tafel "Spiel der Woche" (Bild und
  Text), Town-Fenster Art `wertung` (Stern, Prozent vorn).
- Bot 1.7 (`town_kern.py`): Tabelle `wertung`, Spalte `spieler.wertungen`,
  `/api/wertungen_teilen`, `/api/wertung` (Pruefung jeder Wertung, 403 ohne
  Teilen, Meldung nur neu/anderer Spielspass, 4 je Minute), `/api/wertungen`
  (eigene vollstaendig + andere, je Spiel gebuendelt), `spiel_woche` in der
  Tafel, `/wertung`, `/town-hits`, `/abmelden` loescht die Wertungen.
  Die EXE muss einmal neu gebaut werden.
- Verwaltung: Haekchen "Wertungen mit der Town teilen". Bilder:
  `preview_19_town_meinungen.png` (screenshots_bauen.py), Anleitungs-Bilder
  `town_meinungen.png`, `town_verwaltung.png` neu.
- PRUEFUNG: `test_town_wertung.py` (Erkennen, Bot, Rechnen, Dragend gegen
  echten Bot), `test_town_wertung_bild.py` (Frontend: AUS, Steckbrief,
  Meinungskasten 3 Aufloesungen + Roehre + Rueckfall, Vergleich, Testarchiv
  mit Index im Hintergrund, Melden, Tafel, Fenster, Auffrischen);
  angepasst: test_town.py, test_town_bot.py, test_kontextmenue.py.
- Volle Testreihe: 262 von 262 gruen. Mutationen: mut411 20/20 rot (eine
  davon zuerst nur durch Zeitgrenze - der Test wartete ohne Taste; jetzt
  mit Taste, und sie faellt an der Pruefung selbst).

## Nachtrag Build 412: aehnliche Spiele, Filter "nie gespielt", Farben im Browser

- NUTZER (zu den Ideen aus FrontierMr/Degauss 1.3.0/Pat's GUI): "1,2 und 5
  machen wir" - Filter Gespielt/Ungespielt, aehnliche Spiele ohne Netz,
  Theme-Editor im Browser.
- `fe/aehnlich.py` (neu): Merkmale aus den Spieldaten (Gattung = Genre
  hinter dem letzten "/", volles Genre, Jahr, Entwickler, Spieler), Punkte
  3/+1, 2, 2 bzw. 1, 0,5; ab 3 Punkten; Gleichstand: eigene Wertung, Name;
  Fassungen des Ausgangsspiels weg, je Treffer-Titel eine Fassung
  (`town_wertung.titel_norm`), hoechstens 20.
- frontend.py: Kontextmenue "Aehnliche Spiele" (nur Spiel mit Gattung oder
  Entwickler) -> flache Kategorie "Aehnlich wie <Spiel>" direkt hinter der
  aktuellen, geoeffnet; B auf ihrer obersten Ebene (`_aehnlich_zurueck`)
  stellt Kategorie, Ordnerpfad, Zeile und Stapel wieder her und nimmt sie
  heraus; eine neue ersetzt sie; nach einem Neuaufbau ist sie einfach weg.
- `fe/filter.py`: Feld `gespielt` (`GESPIELT_WERTE`), `werte_sammeln`/
  `passt`/`anwenden` mit `gespielt_fn`; frontend `_gespielt_fn()` aus
  `_playtime_cache`; der Listenfilter-Merker traegt die Spielzeit (id) im
  Schluessel; `_sync_gemerkte_gespielt()` nach jedem Spiel (neben
  `_sync_recent_category`). Filterdialog: Zeilenabstand nach Platz (5
  Felder + 2 Aktionen passen auf 320x240).
- Verwaltung: `THEME_FELDER`, `farbe_hex`/`farbe_rgb`, GET/POST
  `/api/theme` (schreibt das Format von `eigenes_theme_speichern`, meldet
  `theme`/`theme_an`), Reiter "Farben" in verwaltung.html (Farbwaehler +
  Hex, Einfarbig, Vorlagen, Vorschau, Kontrast < 3:1, Export/Import
  `dragend_farbschema.json`; nach dem Speichern KEIN Neuladen - das
  Frontend uebernimmt erst in seiner naechsten Runde). Frontend:
  `_theme_stand_web()` (nur durchschaltbare Schemata), `_theme_aus_browser()`.
- PRUEFUNG: `test_aehnlich.py`, `test_theme_browser.py` (mit Playwright);
  angepasst: test_kontextmenue.py.
- Volle Testreihe: 264 Tests, 263 gruen; rot war test_town.py, das die
  Reiterliste der Verwaltung mit "town" am Ende erwartete - angepasst
  ("town","farben"), danach gruen. Mutationen: mut412 18/18 rot.

## Nachtrag Build 413: Town-Ticker, Retro-Quiz des Tages, Miniaturen in Paketen

- NUTZER (zu den Town-Ideen mit Beispielbildern und den Ideen fuer
  schnellere Miniaturen): "4 und 5 machen wir plus die Cover Punkte 1 und
  2" - Live-Ticker, Retro-Quiz, mehrere Miniaturen je Anfrage, Verbindung
  offen halten.
- Miniaturen: `VW.paket_zerlegen()` (b"DMP1", Anzahl u16, je Eintrag i
  u32 + k 24 ASCII + Laenge u32 + Bytes; alles Unpassende -> ValueError),
  `MiniaturAuftrag.ablegen_paket()` (Auftrag einmal je Paket, `bild_masse`
  einmal je Cover, Ergebnis je Eintrag), POST `/api/miniaturen_paket`
  (Content-Length 6..32 MB, Antwort `ergebnisse` + `neu`). verwaltung.html
  buendelt bis 48 Stueck bzw. 4 MB, hoechstens zwei Pakete unterwegs, 401
  haelt an. Keep-alive (HTTP/1.1) gab es fuer `/api/miniatur` schon seit
  Build 390 - es gilt jetzt auch fuer die Pakete (nur bei 200 offen).
- Ticker: `TOWN.ticker_auswahl()` (letzte 12 h, ohne eigene, hoechstens
  10, neueste zuerst), `Town.ticker_holen()` im Herzschlag (nur Bot +
  Schalter `ticker`, Vorgabe AUS; Netz weg -> alte Liste). frontend.py:
  `_town_ticker_band/_zeichnen` (aus `_draw_status_bar`, nur Seite 0, ab
  640 Punkten, im unteren Rand), `_town_ticker_takt()` in `next_action`
  (TICKER_SEK 8, nur im Leerlauf, Index in `_ticker_i` statt Uhr),
  `_town_ereignis()` fuer Fenster und Ticker gemeinsam. Menue
  `town_ticker_an`, Verwaltung-Haekchen `town-ticker`.
- Quiz: `fe/quiz.py` (neu; Fragen entwickler/jahr/gattung/spiel, Zufall
  aus dem Datum, falsche Antworten nie auch richtig, Punkte 100 + bis 50
  Tempo, Merkdatei `/media/fat/frontend/quiz.json`). frontend.py
  `quiz_bildschirm()` (Menue `town_quiz`, immer da): Spiele aus den
  Kategorien ohne Arcade/Testarchiv, 2x2-Kaesten ab 640, Liste auf der
  Roehre, B mit Rueckfrage, erster Versuch zaehlt ab dem Start und wird
  nachgeholt, falls er nicht gemeldet wurde; Tagesliste vom Bot. Bot 1.8:
  Tabelle `quiz`, POST/GET `/api/quiz` (nur das erste Ergebnis des Tages,
  Verlauf "1230 (8/10)" ohne Worte), `/quiz`, `/abmelden` loescht.
- PRUEFUNG: `test_quiz.py`, `test_ticker.py`, `test_miniaturen_paket.py`
  (neu), test_miniaturen_browser.py (Pakete statt Einzel-Anfragen);
  angepasst: test_town_bot.py (Befehl `/quiz`), test_town.py (Quiz und
  Ticker im Systemmenue).
- Volle Testreihe: 267 Tests, 266 gruen; rot war test_town.py, das die
  Town-Gruppe ohne Quiz und Ticker erwartete - angepasst, danach gruen.
  Mutationen: mut413 19/19 rot.

## Nachtrag Build 414: Spieledaten mit Entwickler, ruhigerer Kaltstart

- NUTZER: "SD Karte war voll und Spieledaten nicht geladen, haben wir noch
  andere Quellen fuer die Metadaten? ... es ruckelt nach Kaltstart, haben
  wir irgendwo nen Fehler drin? Letzten 3-4 Builds?" - "Nur 1 und pruefen".
- `mister_gameinfo.py` v1.2: libretro `metadat/developer`, `publisher`,
  `franchise` dazu (`DB_FELDER`; "developer" liest
  `filter.entwickler_von`); Regex am Zeilenanfang, leere Werte weg.
  `schreiben()` ueber .tmp + os.replace (volle Karte: alte Datei bleibt,
  Meldung, Liste am Ende); `dat_vollstaendig()` - eine abgeschnittene DAT
  im Zwischenspeicher wird neu geholt statt ohne --refresh fuer immer
  benutzt. Vorher schrieb der Lauf meta/<System>.json und den Cache direkt:
  bei voller Karte blieben halbe Dateien.
- frontend.py: die Info-Zeile zeigt `FILTER.entwickler_von(meta)` (vorher
  nur "manufacturer").
- Kaltstart, gefunden in Build 411: der Sammlungs-Index fuer die
  gemeinsamen Wertungen (am PC 118 ms fuer 20000 Spiele, auf dem MiSTer
  grob 2-3 s) lief im Hintergrund mitten in den ersten Aufbau, und die
  erste Herzschlag-Runde holte gleich die Wertungen. Jetzt:
  `_town_schluessel()` merkt die Schluessel (zweiter Aufbau rechnet keinen
  neu), `_town_index_luft()` alle 256 Spiele (2 ms abgeben; solange
  bedient wird, warten, hoechstens 30 s), `START_RUHE_RUNDEN` in
  fe/town.py: Wertungen und Ticker erst ab der zweiten Runde. Die Builds
  412/413 tun beim Start nichts Schweres. Hauptverdacht fuer das Ruckeln
  bleibt die volle Karte (Miniaturen-Zwischenspeicher konnte nicht
  geschrieben werden, nach jedem Kaltstart wurde jedes Cover neu
  verkleinert).
- Nebenbei: tools/test_ticker.py (Build 413) enthielt eine Adresse in
  Webhook-Form - test_town.py ("kein echter Webhook im Repo") wurde
  dadurch rot, sobald die Datei im Repo lag. Jetzt zusammengesetzt.
- PRUEFUNG: `test_gameinfo_entwickler.py`, `test_kaltstart_ruhe.py`.
- Volle Testreihe: 269 Tests, 268 gruen; rot war test_town.py (die
  Webhook-Form in test_ticker.py, s. o.) - behoben, danach gruen.
  Mutationen: mut414 10/10 rot.

## Nachtrag Build 415: Downloads mit Zertifikat, IPv4 und echtem Grund

- NUTZER: "Warum immer noch SSL Fehler, was hat das zu bedeuten, ist ja
  schon ewig so" (Foto vom Installer) und "[Errno 97] Address family not
  supported by protocol" bei *Spieledaten nachladen* - "Machen".
- Installer: `dragend_laden()` steht wortgleich in Frontend_Install.sh und
  Frontend_Install_Remote.sh (zwischen `# >>> dragend_laden` und
  `# <<< dragend_laden`). curl -4 mit `--cacert` (cacert.pem,
  ca-certificates.crt, cert.pem, ca-bundle.crt) bzw. `--capath
  /etc/ssl/certs`; Grund je Rueckgabe (6 DNS, 7 Verbindung, 22 HTTP, 28
  Zeit, SSL-Codes); bei SSL: fehlende Zertifikate und eine Uhr vor 2025
  genannt, dann -k; sonst zweiter Versuch MIT Pruefung. wget wie bisher.
  Bisher: der erste Versuch ohne --cacert scheiterte immer, -k kam durch.
- `fe/netzabruf.py` (neu): `nur_ipv4()` (getaddrinfo bei AF_UNSPEC nur
  AF_INET, falls vorhanden), `grund()` (HTTP, DNS, Blocker 0.0.0.0/127.x
  ausser bei IP-Adressen, abgewiesen, Zeit, Zertifikat), `holen()`:
  Python mit den Zertifikatsdateien; Zertifikatsfehler -> einmal gesagt,
  danach ungeprueft; Verbindung weg -> curl -4 (gemerkt: curl zuerst bzw.
  curl hilft nicht); 404 sofort `NetzFehler(http=404)`. Errno 97 war der
  IPv6-Versuch (der MiSTer-Kernel hat kein IPv6) - als letzter Fehler
  verdeckte er den echten beim IPv4-Versuch.
- `mister_gameinfo.py` v1.3: ueber netzabruf; GitHub weg -> einmal "GitHub
  nicht erreichbar: <Grund>", danach nur Zwischenspeicher (`NETZ_WEG`),
  Hinweis am Ende; 404 still. Nebenbei: der alte SSL-Rueckfall fing nur
  `ssl.SSLError`, urlopen wirft aber `URLError` - er griff nie.
  `mister_boxart.py`: http_get ueber netzabruf, nur_ipv4() in main().
- PRUEFUNG: `test_installer_laden.py` (curl-/wget-/date-Attrappen, lokaler
  HTTP-Dienst).
- Volle Testreihe: 270 Tests, 269 gruen; rot war test_funktionsliste.py
  (Liste nicht neu erzeugt) - erzeugt, danach gruen. Mutationen: mut415
  11/11 rot (zwei zuerst ueberlebende - "curl nicht gemerkt" wurde mit
  einem Zaehler der Python-Versuche geschaerft, "Zertifikat jedes Mal
  gesagt" war gleichwertig und wurde durch "ohne Pruefung nicht gemerkt"
  ersetzt).

## Nachtrag Build 416: Dragend PC 1.3 - Cover laden und Miniaturen in einem Durchgang

- NUTZER: "das mit dem Covern find ich immer noch etwas langsam" - Punkt 2
  (Komplettlauf in Dragend PC): "machen, aber wer das nicht nutzt, dann
  soll es auch weiterhin am MiSTer selbst gehen. Fehlerfrei".
- `pc_tools/dragend_pc_cover.py` (neu): IGNORE_ROM_BASENAMES ... dedupe_key
  WORTGLEICH aus mister_boxart.py (test_dragend_pc_cover.py vergleicht den
  Quelltext je Funktion und die Konstanten); `auswahl()` wie
  collect_roms() (ohne Boot/Junk/rein japanisch, je (Datenbank,
  dedupe_key) die beste Region); `list_covers()`/`download_cover()`
  libretro mit Rueckfall GitHub, nur echte Bilder; `als_jpeg()`: deckendes
  PNG -> JPEG 90, wenn kleiner; durchsichtig bleibt PNG.
- `dragend_pc_arbeit.KomplettLauf`: suchen (cover_stand aller Systeme mit
  Boxart) -> laden (8 Faeden, hochladen mit nur=<Profil>, Bilder bis
  400 MB im Speicher) -> auftrag (anstossen, auf "angefordert" warten,
  hoechstens 15 min) -> miniaturen (MiniaturLauf mit `lokal`, holt die
  Pfade ueber teil(pfade=True)). Stand je Abschnitt; Oberflaeche: Karte
  "Alles in einem Durchgang" auf der Miniaturen-Seite, derselbe Balken.
  Dragend PC 1.3; Workflow und bauen_pc.bat mit `--hidden-import
  dragend_pc_cover`; alle Download-Links auf pc-v1.3.
- Verwaltung: /api/info "profil"; cover_stand je fehlendem Spiel "db"
  (`_cover_datenbanken`, Arcade MAME); `cover_setzen(..., nur="hd"|"sd")`
  und POST /api/cover `nur=` (Unsinn 400; die Vorpruefung jetzt mit
  nur_cover, damit auch Arcade geht - cover_setzen prueft ohnehin so);
  `teil(..., pfade=True)` nur auf ausdruecklichen Wunsch mit "p" (ohne
  bleibt es beim Dateinamen, test_miniaturen_browser.py).
- Am MiSTer unveraendert: Boxarts nachladen (mister_boxart.py legt PNG +
  JPEG-Arbeitskopie ab), Miniaturen vorbereiten, Browser-Weg.
- PRUEFUNG: `test_dragend_pc_cover.py` (echter Server, nachgestelltes
  libretro, echter MiniaturLauf); angepasst: test_dragend_pc.py (info mit
  Profil).
- Volle Testreihe: 271 Tests, 270 gruen; rot war test_miniaturen_browser.py
  ("nur der Dateiname" im Teil) - "p" gibt es seitdem nur auf Wunsch,
  danach gruen (dazu test_dragend_pc, test_verwaltung,
  test_miniaturen_paket noch einmal gruen). Mutationen: mut416 13/13 rot
  (zwei zuerst ueberlebende bei als_jpeg - Testbilder geschaerft).

## Nachtrag Build 417: Komplettlauf ohne Haenger (Dragend PC 1.4)

- NUTZER (Foto: "Fehler: 192.168.178.160 nicht erreichbar: timed out"):
  "Wenn ich das starte kommt der Fehler und der MiSTer friert quasi bis
  zu diesem Fehler ein".
- Ursache: der Komplettlauf (Build 416) fragte je System cover_stand() ab.
  Bei einem grossen System rechnete der Server-Faden laenger als die 30 s
  des Programms, und so lange bekam der Hauptfaden des Frontends die GIL
  kaum (nach jedem Systemaufruf wieder anstellen). Gemessen im Container
  (6000 Spiele, Hauptfaden mit Systemaufrufen): ohne Pause 792 Runden,
  laengste 36,7 ms; mit time.sleep(0.004) alle 20 Spiele 35411 Runden,
  laengste 15,1 ms.
- Verwaltung: `_fehlend()` (Atempause alle COVER_HAPPEN=20 Spiele, auch in
  cover_stand), `cover_fehlend(sk, von, anzahl)` + GET /api/cover_fehlend
  (hoechstens 2000 je Teil, Spieleliste 120 s gemerkt, ohne Boxart gar
  nicht gesucht).
- Dragend PC 1.4: `KomplettLauf._fehlend()` in Teilen zu SUCH_TEIL=400 mit
  SUCH_PAUSE=0,15 s, "geprueft" im Fortschritt; ohne den Endpunkt "ab
  Build 417". Download-Links auf pc-v1.4.
- PRUEFUNG: `test_cover_fehlend.py`; angepasst: test_dragend_pc_cover.py
  (Version 1.4).
- Volle Testreihe: 272 Tests, alle gruen. Mutationen: mut417 8/8 rot.

## Nachtrag Build 418: Zufalls-Zock und Musik-Schalter schneller

- NUTZER: "Warum veraendert sich beim Zufalls-Zock beim Ziehen die
  Schriftgroesse? ... dauert das Umschalten bei den Musikquellen laenger?
  Und wenn ich die Lautstaerke veraendere dauert das auch ewig ... auch
  wenn ich beim Zufalls-Zock Spiel ziehen klicke dauert das laenger".
- Schrift: die Zeilengroesse richtete sich nach dem laengsten gezogenen
  Titel. Jetzt fest je Aufloesung: `_fit_scale("X" * ZOCK_ZEILE_ZEICHEN)`
  mit ZOCK_ZEILE_ZEICHEN=44; laengere Titel werden gekuerzt (maxchars
  zieht das Praefix "> " ab).
- Musik/Quelle/Lautstaerke: statt build_categories() (alle Kategorien
  neu, auf dem MiSTer Sekunden) nur `_refresh_system_category()`.
- Zufalls-Zock oeffnen: nicht mehr alle Titel vorab normalisieren und
  gegen die Gespielt-Liste pruefen. `_next_three()` geht den gemischten
  Bestand faul durch (normalisiert nur, wenn es eine Gespielt-Liste
  gibt), endet nach einer ganzen frischen Runde, keine Doppelten; der
  Wirbel nimmt hoechstens 400 zufaellige Titel. Die Spannungsphase
  (Standard 2 s) bleibt, einstellbar unter "Ziehung Spannung".
- PRUEFUNG: `test_zock_und_musik.py` (eine Groesse ueber 12 Ziehungen bei
  1920/1280/320, nichts ueber den Rand, ohne Gespielt-Liste 0
  Normalisierungen, mit Liste nur ein Teil, Gespieltes nie gezogen, 2
  spielbare -> 2 ohne Doppel, Musikzweig im Quelltext).
- Volle Testreihe: 273 Tests, alle gruen. Mutationen: mut418 6/6 rot.

## Nachtrag Build 419: Attract-Modus mit Gameplay

- NUTZER: "dass man aussuchen kann, ob nur Covers angezeigt werden oder
  dass der Attract-Modus auch zwischen Spielen hin und her wechseln kann,
  sodass man Gameplay sieht? Mit einstellbarer Zeit" - "Attract Modus
  machen".
- Neu `fe/attract_spiel.py`: Art cover/wechsel/gameplay
  (/media/fat/frontend/attract_art, Vorgabe cover), Zeit je Spiel 30, 45,
  60, 90, 120, 180 s (attract_spielzeit, Vorgabe 60), beide ueber .tmp +
  os.replace. ERLAUBT: Arcade (.mra, vorher fe/arcade.Pruefung: kein
  FEHLER) und Modul-Konsolen ohne BIOS-Pflicht; keine .mgl.
  SpielstandSchutz: /media/fat/saves vorher vermerkt (Groesse, mtime_ns),
  die Dateien mit dem Namen des Spiels gesichert (je hoechstens 2 MB,
  zusammen 8 MB); nachher Neues entfernt, Gesichertes zurueck (Inhalt und
  Zeit), neue leere Ordner weg, Fremdes nur gemeldet. TastenWache: neue
  Taste (EVIOCGKEY) oder Richtung (ABS_X/Y, HAT0X/Y ueber
  _richtung_aus_wert) gegen den Ausgangsstand.
- input.wait_game_exit(bis, jede_taste=False): mit jede_taste alle 0,05 s
  die Wache -> "taste". run_core(attract=True): reicht jede_taste weiter,
  "taste" geht den Weg der Kombinationen (Menue-Core), danach
  attract_mode aus; self._attract_ausstieg sagt, wie es endete.
- Frontend: _attract_spiel_planen() (wechsel 30 s Cover, gameplay 4 s
  Pause bzw. 2 s beim ersten), next_action() liefert "attract_spiel",
  die Hauptschleife ruft _attract_gameplay() (gezeigtes Spiel bevorzugt,
  Standard-Core, Schutz in try/finally, drei Fehlstarts -> nur Cover).
  Menue: "Attract-Modus zeigt" und - nur mit Gameplay - "Attract-Gameplay
  je Spiel"; Texte, Systemmenue-Erklaerung (PDF neu), Vorfuehrungs-Gruppe,
  Funktionsliste neu.
- PRUEFUNG: `test_attract_gameplay.py` (Einstellungen, Pool, Wahl,
  Spielstaende, Wache und wait_game_exit mit nachgebautem Geraet,
  run_core, _attract_gameplay in allen Arten, Menue, Texte). Angepasst:
  test_vorfuehrung_spiel.py (neue Signatur von wait_game_exit).
- Volle Testreihe: 274 Tests, alle gruen (zwei zuerst rote -
  test_pad_ausstieg/test_reset_sofort pruefen das woertliche
  `res in ("combo", "hid_combo", "pad_combo")`; "taste" steht jetzt davor).
  Mutationen: mut419 15/15 rot.

## Nachtrag Build 420: Lautstaerke ohne Haenger, Vorfuehrung mit Town

- NUTZER: "wenn ich unter System auf Anzeige und Sound gehe und dort die
  Lautstaerke von 0 % bis 100 % durchklicke, haengt das Frontend immer
  kurz" - und: in der Vorfuehrung SNES oder Mega Drive statt Arcade/C64,
  Dragend Town zeigen, irgendein SNES-Spiel statt Super Mario World mit
  Anleitung und Kultboy-Test, die eigenen Testseiten mit Bewertung.
- Lautstaerke: `_regenerate_sfx()` loeschte alle WAVs und rechnete sie in
  Python neu (PC 125 ms, MiSTer Sekunden mit der GIL). Jetzt
  `_sfx_basis()` (Grundklaenge bei 100 %, einmal je Lauf, Synthese mit
  time.sleep(0) alle SFX_HAPPEN=512 Werte), `_skalieren()` ueber audioop
  (Ersatzschleife rundet genauso ab, mit Atempausen), `_wav_atomar()`
  (.tmp + os.replace), kein Loeschen. Gemessen am PC: erstes Mal 65 ms,
  danach 5-10 ms. `_lade_wav_schreiben` skaliert ebenfalls ueber
  `_skalieren`.
- Vorfuehrung: `liste_kategorie()` (SNES/Genesis zufaellig, Spiele +
  Ordner >= LISTE_MIN_EINTRAEGE, sonst die laengste) fuer die Listen-
  Stationen und die Messung (tempo_messen/kategorie_oeffnen_ms mit kat=;
  --show misst weiter die laengste). `spiele_im_baum()`,
  `spiel_waehlen()` (Punkte Anleitung 2, Kultboy 2, Wertung 1; geprueft
  alle mit Kultboy-Zuordnung oder Wertung und 150 zufaellige),
  `_spiel_wahl()` vorab in lauf() - die Ansagen nennen Liste und Spiel.
  Neu `_eigener_test_live()` (Wertungskasten des Spiels, sonst der besten
  Wertung; Hand nur hoch/runter, dann B) in Kapitel 3; Kapitel 6 endet
  mit town_menue (Systemgruppe), town_tafel, town_fenster (nur mit
  Town-Bot, Hand nur hoch/runter - nie senden).
- PRUEFUNG: `test_lautstaerke_schnell.py`, `test_vorfuehrung_town_test.py`
  (u. a. der echte Wertungskasten unter der Hand: Datei Byte fuer Byte
  gleich). Angepasst: test_vorfuehrung_spiel.py (Kultboy-Zuordnung macht
  Super Mario World zum gewaehlten Spiel; Kapitel 3 mit eigenem Test),
  test_ladebild.py (abgerundet wie audioop).
- Volle Testreihe: 276 Tests, alle gruen. Mutationen: mut420 15/15 rot.

## Nachtrag Build 421: Attract-Modus - Systeme waehlen

- NUTZER: "dass man sich beim neuen Attract-Modus die Kategorien
  aussuchen kann, die angezeigt werden sollen - wenn ich zum Beispiel nur
  SNES und NES sehen will" - "an- und ausschaltbar fuer jede Kategorie".
- `fe/zufallsauswahl.SystemAuswahl(datei)` (dasselbe Format und dieselben
  Regeln wie die Auswahl des Zufalls-Zocks, die Modulfunktionen bleiben
  unveraendert); `fe/attract_spiel.AUSWAHL` mit
  /media/fat/frontend/attract_systeme.json (der Pruefstand leitet sie um).
- Frontend: `_attract_cover_pool()` (gefiltert, gemerkt je Pool und
  Auswahl) fuer _attract_waehlen und _attract_systeme;
  `_attract_spielpool()` gefiltert; `_attract_nur_gameplay_moeglich()` -
  ohne Cover in der Auswahl (nur Arcade) beginnt der Attract-Modus mit
  Gameplay gleich mit einem Spiel. `attract_systeme_bildschirm()` ueber
  den gemeinsamen `_systeme_waehlen()` (auch zufall_systeme_bildschirm),
  Arcade mit seinen .mra gezaehlt. Das Cover vor einem Attract-Spiel
  steht jetzt immer (ohne Cover: Name und System).
- Menue "Attract-Modus: Systeme" nach Art/Zeit; Texte, Erklaerung (PDF
  neu), Vorfuehrungs-Gruppe, Funktionsliste neu.
- PRUEFUNG: `test_attract_systeme.py`.
- Volle Testreihe: 277 Tests, 276 gruen; test_weihnachten.py einmal rot
  ("zeichnet die Flocken dabei nur einmal", 55 gegen 54 - eine Flocke
  am Zeitrand), danach dreimal einzeln gruen: ein Zeitwackler, keine
  Folge dieses Builds. Mutationen: mut421 10/10 rot.

## Nachtrag Build 422: Town-Bot fuer Linux (Bot 1.9)

- NUTZER: "Braeuchte den Dragend Town Bot, um ihn auf einem Linux-Server
  zu testen, die EXE bringt mir da nichts - kannst du mir einmal eine
  Linux-Variante erstellen?" (Raspberry Pi 2B).
- Neu `town_bot/linux/`: `installieren.sh` (als normaler Benutzer, nie
  root; Zielordner ohne Leerzeichen, Vorgabe ~/dragend-town; eigene .venv
  mit discord.py==2.7.1 wie im Windows-Bau; kopiert nur das Programm -
  town_bot.json und town.db bleiben und werden 0600; legt start.sh mit
  umask 077 an; prueft den Import), `dienst_einrichten.sh` (sudo; Dienst
  dragend-town-bot als Besitzer des Ordners, UMask 0077,
  Restart=on-failure mit StartLimitBurst 5, NoNewPrivileges; nur mit
  Token; --entfernen), `requirements.txt`, `LIESMICH.md`.
- `tools/town_bot_linux_paket.py` baut Dragend_Town_Bot_Linux.tar.gz
  (Ordner dragend_town_bot_linux/, Rechte im Paket gesetzt - auch wenn
  das Repo von Windows aus kein Ausfuehrrecht hat).
- Bot 1.9: `config_speichern()` setzt auf POSIX 0600; die Start-Hinweise
  nennen unter Linux eine Firewall (ufw) und dienst_einrichten.sh statt
  der Windows-Firewall.
- Von Hand geprueft (Container, Benutzer ohne root): echter Lauf von
  installieren.sh mit pip (discord.py 2.7.1), start.sh ohne Token (rc 2,
  Hinweis), Ersteinrichtung im Terminal (pty) -> town_bot.json 0600,
  Server startet auf dem Port, Discord dort nicht erreichbar (erwartet);
  dienst_einrichten.sh mit Ersatz-systemctl: Dienstdatei, ohne Token
  abgelehnt, ohne sudo abgelehnt, --entfernen; zweiter Installer-Lauf
  laesst town_bot.json byte-gleich.
- PRUEFUNG: `test_town_bot_linux.py` (Paket, Installer echt mit
  Ersatz-pip als 'nobody', Dienstskript, Bot). Angepasst: test_quiz.py
  (Version ab 1.8 statt genau 1.8).
- Volle Testreihe: 278 Tests, 277 gruen, dazu test_quiz nach der
  Anpassung gruen. Mutationen: mut422 10/10 rot.

## Nachtrag Build 423: Durchsicht - ganz oder gar nicht schreiben

- NUTZER: "Das ganze Frontend nochmal nach Fehlern oder Verbesserungen
  abgehen."
- Durchsicht: pyflakes ueber frontend, pc_tools, town_bot, tools (nur
  ungenutzte Variablen, kein echter Fehler); Suche nach Schreibstellen,
  verbotenen Zielen (/media/fat/docs, zaparoo, wpa_supplicant: keine) und
  Faeden ohne Atempause.
- BEFUND 1 (der wichtigste): 45 Stellen schrieben Nutzerdaten und
  Einstellungen mit open(pfad, "w") - das leert die Datei sofort; bei
  voller Karte blieb eine leere Datei (so stand "Ziehung Spannung" beim
  Nutzer wieder auf 2 s). Betroffen waeren auch Spielzeit, Tagebuch,
  Favoriten, Zuletzt gespielt, Erfolge, Geheimnisse gewesen. Neu
  `fe/atomar.py` (datei()/text(): .tmp, flush, fsync, os.replace; bei
  Fehler .tmp weg, alter Stand bleibt, Fehler geht weiter) - eingesetzt in
  settings (13 Wertdateien), achievements, audio, game_state, masken,
  playtime, retroachievements, scan, timekeeping, translations,
  update_check, wertungen, frontend (Theme, Tastenbelegung).
- BEFUND 2: die Sicherungen von MiSTer.ini (.dragend_backup) und
  user-startup.sh wurden nur angelegt, wenn es noch keine gab - eine bei
  voller Karte LEER angelegte galt danach fuer immer als vorhanden. Jetzt
  ueber ATOMAR (die Schreibstelle von MiSTer.ini selbst bleibt die eine).
  Arcade-Baum-Cache und RA-Bild ueber ATOMAR ohne fsync; mister_boxart
  legt Cover ueber .tmp ab und raeumt die .tmp bei Fehlern weg (auch die
  JPEG-Arbeitskopie).
- BEFUND 3: versionen.titel_zaehlen() lief im Faden "titelzahl" ueber
  42.000 Eintraege ohne Pause (nach jedem Start mit geaenderter
  Kategorie) - jetzt luft() alle 256 Eintraege (_town_index_luft: 2 ms,
  wartet, solange bedient wird). Verwaltung.Bestand.spiele() und
  _arcade_spiele() (Browser, Dragend PC) geben alle LISTE_HAPPEN=64 Spiele
  LISTE_PAUSE=0,002 s ab.
- BEFUND 4: der Attract-Modus schuetzte nur /media/fat/saves; mit "Speicher:
  USB" im OSD liegen die Spielstaende auf /media/usbN/saves -
  `SpielstaendeSchuetzen` (saves_wurzeln(): Karte und jedes USB-saves).
- PRUEFUNG: `test_robust_423.py`. Angepasst: test_titel_zaehlen.py
  (Ersatzfunktion nimmt luft=), test_cover_fehlend.py (zaehlt nur die
  Cover-Pausen).
- Volle Testreihe: 279 Tests, 278 gruen, test_cover_fehlend nach der
  Anpassung gruen. Mutationen: mut423 11/11 rot.

## Nachtrag Build 424: Netplay mit misternetplay (Town-Bot 2.0)

- NUTZER: misternetplay "mit einbauen in Dragend Town ... dass es ueber
  unseren eigenen Server / Bot laeuft" - "ich werde wohl die
  Windows-Variante nehmen und erstmal testen, spaeter eventuell Linux -
  bitte bauen und fehlerfrei!"
- Der Netplay-Server bleibt sein eigenes Programm (misternetplay v0.8,
  netplay-server.exe); Dragend/Town fuehren ihn nicht aus und nutzen nie
  seine Spieleverteilung (/roms, /rom, _Host) - Empfehlung games=off.
- NEU `town_bot/town_netplay.py`: netplay-server.ini lesen (port=, key=,
  Kommentare nach ; oder #, BOM; gesucht neben dem Bot, in Server/,
  server/, netplay-server/, /opt/netplay-server, oder "netplay_ini");
  einstellungen() mit Gruenden (aus, adresse_ungueltig, keine_ini,
  ini_gesperrt, kein_schluessel); GET /rooms?key= (Tabulator-Zeilen wie
  relay.go roomInfo.line()) und /version; Beobachter (erste Liste still,
  "wartet"/"spielt", 3 Meldungen je Gastgeber in 10 Min.); Anbindung
  (403/429 -> 10 Min. Pause, Netzfehler einmal, Version hoechstens alle
  10 Min.). Der Schluessel steht nie in Ausgabe oder Protokoll.
- Bot 2.0: `_netplay_takt` im 15-s-Takt (run_in_executor), Meldungen in
  den Ausgang, Verlauf art "netplay" (Town-Fenster, Ticker), Tafel-
  Abschnitt (tafel_text(netplay=)), `/netplay`, `netplay_einrichten()`.
  EXE-Bau: --hidden-import town_netplay; Linux-Installer und -Paket mit
  town_netplay.py.
- NEU `frontend/fe/netplay_raeume.py`: Zustand (kein_netplay, aus,
  kein_server, nicht_bereit, bereit) aus _Netplay/_Cores, dem
  MiSTer-Programm (enthaelt "netplay.ini", wie netplay_on.sh prueft;
  gemerkt je Groesse/Zeit), netplay.ini (nur server=, nie key=) und dem
  RAM-Ordner _Netplay/_Join (eingehaengter zuerst, Karte und USB); die
  Raum-MGL (<netplay kind="room" id=...>) mit Gastgeber, Spiel, System
  aus dem Dateinamen; "+ Notices" und fremde MGL fallen weg.
- Dragend: System -> Dragend Town -> "Netplay-Raeume: N offen"
  (`netplay_raeume`, nur mit Netplay-Cores, auch ohne Town); Bildschirm
  alle 2 s neu, A startet die Raum-MGL ueber run_core (wie Netplay ->
  Join im MiSTer-Menue - auf echter Hardware zu pruefen), B zurueck;
  Hinweis je Zustand. Erklaerung, Vorfuehrung, Texte de/en, Handbuch und
  Manual 8l-6 und Menuetabellen, LIESMICH (Linux).
- PRUEFUNG: `test_netplay_424.py` (eigener kleiner Netplay-Server ueber
  HTTP, Bot-Takt mit Attrappe, Dragend mit Zeitordnern, Bildschirm,
  Menue). Angepasst: test_town_bot.py (Befehl netplay),
  test_town_bot_linux.py (Version aus town_kern, Paket mit
  town_netplay.py).
- Volle Testreihe: 280 Tests, 277 gruen; rot waren test_funktionsliste
  und test_system_erklaert (Liste/PDF neu erzeugt) und test_town_bot
  (neuer Befehl) - danach gruen. Mutationen: mut424 20/20 rot.

## Nachtrag Build 425: Netplay in einem Rutsch einrichten

- NUTZER: "eine Anleitung fuer die Benutzer vom Dragend ... so dass auch
  Laien das hinbekommen! Koennen wir ein Script mit reinnehmen, so dass man
  eventuell nur das Script starten muss und die Netplay-Sachen installieren
  sich dann darueber?" - Entscheidung des Nutzers: die Server-Adresse NUR
  in der (privat weitergegebenen) PDF, nicht im oeffentlichen Repo; der
  Schluessel ueber die Tastatur am MiSTer.
- NEU `frontend/fe/netplay_einrichten.py` (Starter
  `frontend/mister_netplay_einrichten.py`, Script
  `Scripts/Frontend_Netplay_Einrichten.sh`): fragt Adresse (Port 7845 als
  Vorgabe), Schluessel (kein ; # = und keine Leerzeichen - misternetplay
  liest ab ; oder # als Kommentar) und Namen (hoechstens 12 Zeichen;
  Vorschlag aus netplay.ini); prueft /version des Servers (ohne Schluessel);
  nimmt mister-netplay-v0.8.zip von der Karte oder laedt sie
  (fe/netzabruf.holen) von den GitHub-Releases; schreibt NUR die 20 Dateien
  aus "SD card", jede gegen Groesse und SHA-256 (DATEIEN) geprueft - passt
  eine nicht, wird nichts geschrieben; je Datei ueber fe/atomar, .sh und
  MiSTer_online ausfuehrbar, gleiche werden uebersprungen, Platz geprueft.
  netplay.ini: nur server=, key=, name= (Latin-1, Rest Byte fuer Byte, CRLF
  bleibt; aus netplay.ini.example, wenn keine da ist). Danach auf Wunsch
  das Original-Script netplay_on.sh. Schon installiert: Wahl "nur
  Zugangsdaten" oder "neu aufspielen". Der Schluessel wird nie ausgegeben.
- town_netplay.ini_lesen: ab dem ersten ; oder # ist Kommentar, wie
  server/main.go (vorher nur mit Leerzeichen davor - ein key=ab;cd waere
  "ab;cd" statt "ab" gewesen).
- Dragend: Hinweis "Keine Netplay-Cores" nennt das Script; Deinstallation
  entfernt es; Handbuch/Manual 8l-6.
- PRUEFUNG: `test_netplay_einrichten_425.py` (Eingaben, eigener
  /version-Server, Paket mit Pruefsummen und boesen Eintraegen, Aufspielen,
  Ini Byte fuer Byte, Ablauf mit Tastatur-Eingaben, keine echte
  MyFRITZ-Adresse im Repo). Angepasst: test_netplay_424.py (Kommentar wie
  der Server). Probelauf mit dem echten Paket: 20 Dateien, netplay.ini
  richtig.

## Nachtrag Build 426: Netplay-Zugang von der Town (Town-Bot 2.1)

- NUTZER: "koennen wir das noch einfacher zum Einrichten machen? Key schon
  hinterlegt? Adresse auch?" - nach der Einschaetzung (nicht ins
  oeffentliche Repo): "so machen wir das, andere Option bleibt auch, fuer
  diejenigen die die Town nicht nutzen" und "PDF aktualisieren".
- Bot 2.1: `town_netplay.adresse_extern_saeubern`, `town_netplay.Zugang`
  (Adresse aus town_bot.json "netplay_adresse_extern", Schluessel bei JEDER
  Anfrage frisch aus netplay-server.ini, Anbindung bekommt ihn mit;
  netplay_melden false stoppt nur Meldungen). Api: POST
  /api/netplay_zugang (nur angemeldet, Bremse je Schluessel wie ueberall,
  nur mit sicher=True: town_server.sicherer_weg - Loopback (Funnel/Caddy
  mit HTTPS), privat, Tailscale 100.64/10, link-local; nie bei einer
  Portfreigabe aus dem Internet). Fenster: wer den Zugang holt (je Spieler
  hoechstens einmal je Minute), nie der Schluessel. Discord
  `/netplay-adresse` (nur Admins; leer = anzeigen, aus = abschalten).
- Dragend: `fe/netplay_einrichten.town_zugang` (404 bot_zu_alt, 401, 429,
  Netz, Gruende des Bots, Antwort geprueft wie Eingaben), `name_vorschlag`
  (Umlaute umgeschrieben, hoechstens 12), `town_name`; Script fragt bei
  Bot-Town zuerst "von der Town holen?". Neuer Bildschirm
  `netplay_einrichten` (System -> Dragend Town, nur mit Bot): Zugang holen,
  Server und Namen zeigen (Name aus netplay.ini bleibt), A spielt im Faden
  auf (Fortschritt, Tasten waehrenddessen verworfen), B zurueck; danach A
  = netplay_on ueber run_script. Schluessel nie gezeichnet, nie im
  Protokoll.
- PRUEFUNG: `test_netplay_town_426.py` (Zugang, Schnittstelle auch echt
  ueber HTTP, sicherer Weg, Bot-Befehl, jede Bot-Antwort in Dragend,
  Script mit und ohne Town, Bildschirm, Menue). Angepasst:
  test_town_bot.py (Befehl netplay-adresse), test_netplay_424.py (Version
  ab 2.0).
- Erster Suite-Lauf: test_faul_laden rot (fe/netplay_einrichten lud
  urllib.request beim Start - jetzt erst in server_antwortet) und test_town
  (Menuepunkt verschob die Reihenfolge - steht jetzt mit Bot ganz unten,
  Test angepasst). Danach volle Testreihe: 282 Tests, alle gruen.
  Mutationen: mut426 20/20 rot (zwei erst nach Schaerfen des Tests: Name
  aus netplay.ini bleibt, schon installiert laedt nichts).

## Nachtrag Build 427: Die Vorfuehrung zeigt alles (neun Kapitel)

- NUTZER: "ich haette gerne das Netplay und alles mit in die Vorfuehrung
  eingebaut - es soll alles gezeigt werden, damit jeder sieht, was Dragend
  mittlerweile alles kann: Funktionen, Menues, einfach alles - fehlerfrei!"
- fe/vorfuehrung.py: KAPITEL 7 "Zusammen spielen: Town und Netplay" und 8
  "Alles, was Dragend kann", das Ergebnis ist jetzt Kapitel 9. Neue Seiten
  `seite_zusammen` (Town-Stand ueber fe.town, Netplay-Zustand und offene
  Raeume ueber fe.netplay_raeume - nur gelesen -, wie man einrichtet) und
  `seite_alles` (sieben Bereiche mit den echten Beschriftungen aus dem
  Systemmenue ueber `_werte`, Verwaltungsadresse). Town-Stationen von
  Kapitel 6 nach 7, neu die Netplay-Raeume live. Kapitel 8: Rundgang durch
  MENUE_RUNDGANG (RA, Statistiken, Optionen, Eingabe & Sprache, Info,
  Wartung - mit Anzeige & Sound aus Kapitel 4 und Town aus Kapitel 7 jede
  Gruppe), Erste Hilfe, Speicherplatz, Netzwerk & Bluetooth, Geheimnisse,
  CRT-Testbild. `_schirm_live` (echter Bildschirm, Ablauf-Hand) mit
  NETPLAY_TASTEN/BLAETTERN_TASTEN - nur hoch/runter, am Ende B. "Netplay
  einrichten" laeuft bewusst nicht live (holte den Schluessel beim Bot).
  Dauer etwa 8 statt 6 Minuten (Messung nicht mitgerechnet).
- Texte: Menuepunkt "Vorfuehrung: Dragend in neun Kapiteln", Erklaerung,
  Willkommensseite, Handbuch/Manual, README.
- PRUEFUNG: `test_vorfuehrung_alles_427.py` (Kapitel, Schritte, jede
  Gruppe des Rundgangs wird wirklich geoeffnet und zusammen ist es jede
  Gruppe des Systemmenues, alle Seiten in jedem Town-/Netplay-Zustand
  de/en in drei Aufloesungen, Netplay-Station mit echtem Raum ohne
  Beitritt und ohne Schreiben, die vier Bildschirme ohne Script-Start, die
  Hand drueckt nie A). Angepasst: test_vorfuehrung.py (neue Seiten in vier
  Aufloesungen), test_vorfuehrung_spiel.py und
  test_vorfuehrung_town_test.py (neun Kapitel, Town in Kapitel 7).
- Volle Testreihe: 283 Tests, alle gruen. Mutationen: mut427 16/16 rot
  (eine erst nach Schaerfen des Tests: fehlender Bildschirm wird
  uebersprungen und gesagt).

## Nachtrag Build 428: GitHub auf Englisch, Installer als eine Datei

- NUTZER: "auf GitHub alles in English und man kann auf Deutsch wechseln -
  viele, die kein Deutsch koennen, schreckt das ab" und "das
  Frontend-Install einzeln auf GitHub ziehen, so dass die Leute nur das
  Script haben ... und sich das Frontend alles selbst herunterlaedt".
- README getauscht: `README.md` = englisch (vorher README_EN.md),
  `README_DE.md` = deutsch (vorher README.md); oben je "Deutsche Fassung"
  bzw. "English version". Ganz oben "Install in three steps" / "In drei
  Schritten installiert" mit dem festen Link
  `releases/download/installer/Frontend_Install.sh` und Sprung zum
  Installationsabschnitt; dort zusaetzlich der Raw-Link als Ausweg.
- NEU `.github/workflows/installer.yml`: bei Aenderung von
  Scripts/Frontend_Install.sh (oder des Workflows) auf main und von Hand -
  `bash -n`, keine CR, dann Release "installer" anlegen (`--latest=false`,
  Latest bleibt Dragend PC) bzw. die Datei mit `--clobber` ersetzen.
  Frontend_Install.sh war schon eigenstaendig (laedt main.zip selbst).
- Installer: Titel, Download, Fehler, Abschluss und Neustart auch
  englisch; Verweise "README.md, Abschnitt 3" -> README_DE.md
  (Installieren) bzw. README.md (Install). Der Block dragend_laden bleibt
  wortgleich (test_installer_laden).
- Verweise angepasst: VORSCHAU.md, HANDBUCH (-> README_DE.md), MANUAL_EN
  (-> README.md), MESSUNG/MEASUREMENTS, Handbuch/Manual-Download-Schritt,
  Installations-PDFs (Quelle + neu erzeugt, je 4 Seiten).
- Tests auf die neuen Namen: test_konsole_mechanik_kernel,
  test_release_links, test_version_einheitlich, test_update_all_empfehlung,
  test_doku_menue, test_lizenz, test_system_erklaert (beide READMEs).
  NEU `test_github_englisch_428.py`.
- Volle Testreihe: 284 Tests, alle gruen. Mutationen: mut428 8/8 rot.

## Nachtrag Build 429: Ruckel-Protokoll

- NUTZER: "einige Sachen, die im Hintergrund laufen oder nachgerechnet
  werden, fallen ab und zu durch ein wenig Lag oder Stocken auf" - erst
  messen, dann gezielt beheben (Schritt 2 des Plans).
- NEU `frontend/fe/ruckel.py`: `faden_cpu()` (/proc/self/task/*/stat,
  utime+stime, Name bis zur letzten ")"), `system_cpu()` (/proc/stat:
  belegt, iowait, gesamt, Kerne), `faden_namen()` (native_id -> gesetzter
  Name oder Funktion des Fadens, Haupt), `Protokoll` mit Schalterdatei
  /media/fat/frontend/ruckel_protokoll (alle 5 s geprueft): merken() bei
  Beginn der Verarbeitung, schluss() vor dem Warten auf die naechste Taste
  (der Leerlauf zaehlt nicht), zeile(busy) -> "RUCKEL: ... | System 2
  Kerne ... (Warten auf Karte/USB ...) | Dragend ... je Faden (gleiche
  Namen zusammengefasst) | andere Programme ~... | Faeden: ... | gemessen
  ... ms".
- frontend.py: self.ruckel; in run() schluss() nach _rt1, merken() nach
  _rt_prev, die Zeile direkt nach der RUCKLER-Zeile (nur ueber der
  Schwelle 80 ms, wie bisher).
- Handbuch/Manual 13: so sammelt man die Daten (Datei anlegen, bedienen,
  Fehler melden - der Bericht enthaelt /tmp/frontend.log). PRUEFUNG:
  `test_ruckel_429.py` (nachgebautes /proc, echter rechnender Faden
  "titelzahl", Einhaengen in die Schleife).
- Volle Testreihe: 285 Tests, alle gruen. Mutationen: mut429 10/10 rot
  (drei erst nach Schaerfen des Tests: Name mit Klammern und stime,
  "andere" nie negativ, die Zeile wird wirklich geschrieben).

## Nachtrag Build 430: Ruckel-Protokoll - wo genau

- AUSWERTUNG der Nutzer-Messung (Build 429, 1080p, 41.410 Spiele, zwei
  Berichte, je ~470 Ruckler): Liste 80-120 ms je Schritt, Raster und
  Galerie 240-280 ms (zeichnen= fast alles, Unterposten dort nicht
  aufgeschluesselt), Coverflow bis 180 ms, Rueckkehr zur Hauptseite
  170-190 ms (rows=); fast immer rechnet der Hauptfaden selbst. Der
  Miniaturen-Lader rechnet mit, gibt aber beim Auspacken die GIL frei
  (zweiter Kern, "System" bis 155 %) - kein Verursacher. In der
  Startphase EINGABE-STAU bis 1,8 s ohne RUCKLER-Zeile (Warten, nicht
  Arbeit) - Ursache aus den Daten nicht ablesbar. Zeitmaschine 9,5 s =
  Effekt, kein Fehler.
- DESHALB fe/ruckel.py: `stelle()` (innerste drei Aufrufe),
  `Probenehmer` (eigener Faden "ruckel-proben", alle 10 ms; nur mit
  Schalterdatei, endet ohne sie): im offenen Arbeitsfenster (merken() ..
  schluss()) zaehlt er, wo der Hauptfaden steht -> RUCKEL-Zeile
  "Haupt bei: ... (n x 10 ms)" (drei haeufigste); wacht er > 150 ms zu
  spaet auf, LOG "GIL-STAU: ... ms blockiert | rechnend: <Faden> bei
  <Stelle>" (wartende Faeden ausgelassen). Frontend: self.ruckel.log =
  LOG.
- PRUEFUNG: `test_ruckel_430.py` (stelle, nur mit Schalter, heisse
  Funktion im Hauptfaden gefunden, echter GIL-Stau durch sum(range())
  in einem Faden, Ende ohne Schalter).
- Volle Testreihe: 286 Tests, alle gruen. Mutationen: mut430 9/9 rot.

## Nachtrag Build 431

- BEFUND (Messung mit Build 430 beim Nutzer): Die Uhr sprang kurz nach
  dem Start eine Stunde zurueck (13:04:17 -> 12:04:18): Dragend stellte
  UTC+2, der MiSTer mit eigener Zeitzone danach die Winterzeit. Ab dieser
  Sekunde fehlten die Proben ("Haupt bei:"), denn Python 3.9 wartet in
  Event.wait(t), Condition.wait(t) und Queue.get(timeout=t) bis zu einem
  Zeitpunkt der WANDUHR.
- NEU `frontend/fe/uhrfest.py`: ruhen(ereignis, sekunden) wartet in
  time.sleep-Schritten (zaehlt Schritte, nicht die monotone Uhr - der
  Pruefstand friert sie ein); SprungMelder; sprung_text().
- Umgestellt: Probenehmer (fe/ruckel.py), Eingabe-Waechter (fe/input.py,
  dazu die Zeile `UHR-SPRUNG:`), RA-Abfrage im Spiel (frontend.py).
  Stellen, die normalerweise durch ihr Ereignis aufwachen, bleiben.
- fe/timekeeping.py: system_zeitzone() (time.timezone/time.daylight);
  mit Zone `date -u -s` UTC ohne eigenen Versatz, ohne Zone wie bisher.
  zeitzone_text() in Systemmenue und Einrichtung ("UTC+1 (MiSTer)").
- PRUEFUNG: `test_uhrfest_431.py` (ruhen gegen ein Event.wait, das
  "eine Stunde" haengt, und gegen eine stehende Uhr; Probenehmer und
  Waechter laufen weiter; SprungMelder; date -u mit Zone, date -s ohne).
- Volle Testreihe: 287 Tests, alle gruen. Mutationen: mut431 12/12 rot.

## Nachtrag Build 432

- MESSUNG (Build 431 beim Nutzer, 1080p): Wechsel ins Raster 971 ms,
  danach Nachzeichnen im Leerlauf `PERF draw_page_cats: 1911 ms`
  (Kategoriebilder in neuer Groesse von der Karte: decode_jpeg <
  _thumb_cache_get), `EINGABE-STAU: right lag 3433 ms`; parallel
  rechnete der Faden vorarbeit 730 ms (Namensverzeichnis PSX 8,9 s).
  Im Normalbetrieb je Schritt 70-130 ms reines Zeichnen im Hauptfaden
  (restore_row_bg, karte_mit_schatten, rect_rounded, vsync 2-17 ms).
- NEU: `ArtCache.abbruch_setzen(frage)`: solange gesetzt, fragt
  get_scaled() vor jedem Laden ausserhalb des Speichers; einmal ja -
  None fuer den Rest des Aufbaus, _deferred_something (Nachzeichnen).
- Frontend: `_zeichnen_beginnen/_zeichnen_enden` in draw_page_cats und
  draw_page_items (auch verschachtelt, auch bei Ausnahme) setzen die
  Frage `_eingabe_wartet` (InputManager.eingabe_anstehend, nur auf dem
  Hauptfaden) und zaehlen `_haupt_zeichnet`; `_vorarbeit_innehalten`
  wartet, solange gezeichnet wird.
- PRUEFUNG: `test_abbruch_432.py`.
- Volle Testreihe: 288 Tests, alle gruen. Mutationen: mut432 10/10 rot.

## Nachtrag Build 433

- MESSUNG (Build 432 beim Nutzer, 1080p, 29 Kategorien): Galerie in einer
  Leiste 29-49 ms je Schritt, jeder Seitenwechsel der Leiste 110-130 ms
  (fb.clear, Kopf mit Weihnachtsdeko, Vollbild); im Karussell beim ersten
  Umlauf jedes Foto von der Karte (_thumb_cache_get im Hauptfaden).
- Galerie: `fast_key` ohne cat_scroll; bei `seitenwechsel` wird das ganze
  Leistenband per _restore_row_bg geraeumt und neu belegt.
- `fe/weihnachten.py`: `kopf_deko` merkt je Lage den Streifen vorher und
  nachher (bytes-Vergleich) samt dem dabei entstandenen `_STAND`;
  `_kopf_malen` ist der alte Rumpf, `_kopf_unten` die Unterkante.
- `fe/nachladen.py`: MiniaturLader(name=, max_offen=), Zaehler `beendet`.
  Frontend: `self.logo_lader` ("logo-lader", LOGO_LADER_MAX=256), beim
  Start gefuettert, im Leerlauf der Hauptseite je Stand (Ansicht,
  Kategorien, Groesse, beendet) einmal `_logo_vorladen()`, eingesammelt
  in `_lader_einsammeln`, beim Spielstart/Ende beendet - aber NIE bei
  einer Taste abgebrochen.
- PRUEFUNG: `test_galerie_seite_433.py` (Bildpunktvergleich und
  Flip-Deckung bei 1280x720 und 1920x1080, mit und ohne Deko).
- Volle Testreihe: 289 Tests; 288 gruen, test_bench.py im Lauf einmal
  zeitabhaengig rot ("klares Urteil" der Flip-Messung), einzeln gruen.
  Mutationen: mut433 14/14 rot.

## Nachtrag Build 434

- WUNSCH: "Tastenbelegung genauso wie im OSD". Datei des Nutzers
  input_2dc8_3106_v4.map: A=305 (rechts), B=304 (unten), X=308, Y=307,
  Hat 0x320-0x323, L2/R2 = 0x305/0x30b (ABS_Z/ABS_RZ Maximum), OSD 0x13c.
- `fe/osd_belegung.py`: `_achse()` (KEY_EMU + (Achse<<1) + Seite, ohne
  Merker), auswerten() liefert dazu richtung_tasten/richtung_achsen/
  trigger_achsen; `umbelegung(..., voll)`; `achsen()`.
- `fe/input.py`: `pad_wie_osd_art/_setzen/_weiter/_aktiv`,
  `eigene_pad_belegung()`, `_osd_achsen_oeffnen()` (absinfo + Maske);
  `_translate`/`_richtung_aus_wert` mit richtungs_achsen (waagerecht,
  umgekehrt) und trigger_achsen (Pseudo-Code, Seite).
- Menue "Pad-Tasten wie im OSD" (sys_pad_wie_osd*), Systemtext, Vorfuehrung,
  Handbuch/Manual; Assistent schreibt den Stand fest; "Auf
  Standardbelegung zuruecksetzen" -> automatisch; "vertauschen" stellt
  jedes Pad neu ein.
- PRUEFUNG: `test_pad_wie_osd_434.py` (seine Datei, Arcade-Encoder mit
  Richtungstasten, Pad mit HAT1 umgekehrt und L2 auf ABS_BRAKE).
- Volle Testreihe: 290 Tests, alle gruen. Mutationen: mut434 18/18 rot.

## Nachtrag Build 435

- MESSUNG Nutzer: Installation `time sh Frontend_Install.sh` 45,5 s;
  voller Scan ohne games_cache.pkl 34,7 s (41.410 Spiele), Menue nach
  39,4 s. Was abschreckt (Nutzer): Boxarts herunterladen, Miniaturen
  vorbereiten, ROMs in falscher Kategorie.
- NEU `frontend/fe/cover_laden.py`: CoverLaden startet mister_boxart.py
  (ionice -c3, nice 19, python -u, start_new_session, stdin=DEVNULL),
  Ausgabe /tmp/dragend_cover_laden.log, PID /tmp/dragend_cover_laden.pid
  (kein zweiter Download neben einem aus frueherer Sitzung). pruefen()
  liest stueckweise: "== SYS:", "[n/m]", "Fertig: ...". anhalten()/
  weiter() = SIGSTOP/SIGCONT, abbrechen() = SIGINT (Programm schreibt zu
  Ende), nach ABBRUCH_FRIST SIGTERM.
- `fe/art.py`: cover_ordner_neu(syskey) - Index dieses Systems und das
  gemerkte Nein vergessen.
- Frontend: boxart_nachladen() und Einrichtung Schritt 4 mit "Im
  Hintergrund laden" zuerst; _cover_laden_tick() im Leerlauf (1 s);
  run_core haelt an (vor PREWARMER.beenden), back_to_frontend laesst
  weiterlaufen, Beenden bricht sauber ab.
- PRUEFUNG: `test_cover_laden_435.py` (echter Prozess als Attrappe von
  mister_boxart.py: Fortschritt, Pause Zustand T, Abbruch, Doppelstart).
  test_erste_hilfe.py an die neue Reihenfolge angepasst.
- Volle Testreihe: 291 Tests, alle gruen. Mutationen: mut435 16/16 rot.

## Nachtrag Build 436

- `frontend/fe/miniaturen_hg.py`: MiniaturenHintergrund. Sammeln in
  Happen (SAMMELN_JE_TAKT=400 Eintraege bzw. 20 ms je Leerlauf-Aufruf),
  Kategoriebilder vorn, Kaesten je Cover gebuendelt; Rechnen ueber
  fe/prewarm_worker.py (Zeile "M <ordner> <bxh,...> <pfad>"), mit
  ionice -c3/nice 19, bis IM_ROHR=3 Auftraege in der Leitung, Antworten
  per select ohne Warten; SIGSTOP/SIGCONT; gestorbener Arbeitsprozess
  wird ersetzt (seine offenen Auftraege zaehlen als uebersprungen).
- Frontend: miniaturen_vorbereiten_wahl() vor run_thumb_prewarm_all(),
  miniaturen_hg_starten() (vorbereitungs_kaesten/cover_pfad_und_kasten
  wie der Vordergrund-Lauf), _miniaturen_hg_tick() im Leerlauf
  (thumb_cache_bedarf_setzen einmal), Start nach erfolgreichem
  Cover-Download (cl_fertig_mh), anhalten/weiter/abbrechen wie 435.
- PRUEFUNG: `test_miniaturen_hg_436.py` mit dem echten Arbeitsprozess und
  echten .art-Bildern (Zwischenspeicher-Schluessel wie im Zeichenweg).
  test_cover_laden_435.py um die Kette ergaenzt.
- Volle Testreihe: 292 Tests, alle gruen. Mutationen: mut436 14/14 rot.

## Nachtrag Build 437

- WUNSCH: ROMs, deren Ordner anders heissen oder woanders liegen, selbst
  finden und richtig zuordnen. Daten Nutzer: Standardordner auf
  /media/fat/games und /media/usb0/games.
- NEU `frontend/fe/rom_orte.py`: suchen(wurzeln, systeme, bekannt,
  extra=("/media/fat",)) - bis TIEFE=3, hoechstens ORDNER_HOECHSTENS=600
  Ordner und 3000 Eintraege je Ordner; erkannt am Namen (ALIASE je
  Standardordner, norm = klein + alnum; Hersteller wie "Nintendo" bewusst
  nicht; Sammelordner mit anderen Systemen darin -> tiefer) oder an den
  Dateien (>= 3 mit eindeutiger Endung und Mehrheit, ohne
  ENDUNGEN_UNSICHER). Was der Scan schon liest (wurzel/STANDARDNAME,
  bei FAT auch andere Schreibweise per samefile), Ausschluesse, "_..."
  und "MiSTer..." fallen weg. laden/speichern (rom_orte.json, .tmp),
  anwenden() haengt absolute Pfade an die Ordnerlisten (auch an Systeme
  mit demselben Standardordner), wirklicher_pfad() fuer wechselnde usbN,
  vergessen().
- fe/systems.py: _rom_orte_anwenden() beim Import.
- Frontend: rom_ordner_suchen() (Einzelbestaetigung, gespeicherte
  vergessen, neu einlesen), Menuepunkt `rom_suche` (Wartung), Ende der
  Einrichtung; Vorfuehrung, Systemtext, Handbuch 8f-1.
- Probelauf mit den Ordnernamen des Nutzers: ein Fund, `usb0/games/GBC`
  (liest der Scan bisher nicht - Game Boy Color liegt sonst in GAMEBOY).
- PRUEFUNG: `test_rom_orte_437.py` (echter Verzeichnisbaum).
- Volle Testreihe: 293 Tests, alle gruen. Mutationen: mut437 18/18 rot.

## Nachtrag Build 438

- BEFUND (Protokoll des Nutzers nach dem Komplettlauf): "START davon
  scan_games() 770 ms (gesamt 44.54 s)" etwa 5 s nachdem das Menue
  stand - ein zweiter build_categories() im selben Prozess, die
  Spieleliste noch einmal aus games_cache.pkl. Wahrscheinlichster
  Ausloeser: _maybe_rebuild_ra_categories() (RA-Daten aus dem
  Hintergrund); dieselben Kosten hatte jeder Neuaufbau ohne Neu-Einlesen.
- `frontend/fe/scan.py`: scan_games() ist jetzt ein Speicher vor
  _scan_games_innen(). Treffer nur ohne force, ohne erzwingen, ohne
  laufenden Vorlauf, bei gleichem Fingerabdruck UND gleichem Stand der
  Cache-Datei (st_ino, st_size, st_mtime_ns). Gemerkt wird nur, was die
  Datei geliefert haette: _gilt_wie_cache(sig) an Vorlauf-, Cache- und
  NAS/USB-Cache-Weg und nach erfolgreichem _cache_schreiben(); USB
  nicht sicher bereit oder Schreibfehler -> Speicher leer.
- Frische Knoten je Aufruf (_frisch, iterativ): neue dicts ohne
  "_"-Schluessel, neue folders-dicts und items-Listen, Eintraege
  (Tupel) geteilt. Grund: _display_items_cache/_ordner_zahlen_cache
  haengen am Knoten und verlassen sich auf "Neuaufbau = neuer Baum".
  Gemessen hier: 42.000 Eintraege 1,7 ms gegen 16 ms Entpacken.
- Frontend: _rebuild_categories_preserving_selection() protokolliert
  "Kategorien neu aufgebaut (Anlass: <Aufrufer>, ... ms)".
- test_nachscan.py liest den Quelltext jetzt aus _scan_games_innen().
- PRUEFUNG: `test_spieleliste_speicher_438.py`.
- Volle Testreihe: 294 Tests, alle gruen. Mutationen: mut438 14/14 rot.

## Nachtrag Build 439

- BEFUND (Ruckel-Protokoll des Nutzers, volle Aufloesung, Build 438):
  Liste 80-114 ms je Schritt (flip/vsync/rechtecke_kopieren - schon C),
  Raster/Galerie/Coverflow 80-260 ms. Dort stand der Hauptfaden fast
  immer in _thumb_cache_get() (art.py 2472/2473 open/read, 2509
  zlib.decompress - also ALTE ART1-Miniaturen; decode_jpeg nur 2x) und
  in thumb_cache_has() aus _vorauslesen_kacheln()/_vorauslesen()
  (_quelldaten -> os.stat, os.path.exists). Folgerung: die Bildpunkt-
  arbeit laeuft schon in C (libdragend/TurboJPEG); was bremst, sind
  Kartenzugriffe und das alte Format. "Halbe Aufloesung" wollte der
  Nutzer nicht messen.
- `frontend.py`: _vorauslesen() und _vorauslesen_kacheln() fragen die
  Karte nicht mehr; der MiniaturLader liest mit _thumb_cache_get(), das
  ein Nein selbst merkt (_thumb_fehlt).
- NEU `frontend/fe/miniaturen_jpg.py`: umwandeln() (j/s/k/b/f, Regel wie
  _thumb_cache_put: JPG nur ab THUMB_JPEG_AB_BYTES und hoechstens halb so
  gross; .tmpjpg<pid> + os.replace nur bei unveraenderter Groesse und
  mtime_ns; atime/mtime bleiben), lauf() ueber hd/ und sd/, haupt()
  (Schlusszeile FERTIG/KEIN_JPEG, Marke .jpg_umgestellt mit Fassung),
  Umstellung (ionice -c3, nice 19; anhalten/weiter/abbrechen/pruefen).
- Frontend: _jpg_umstellung_tick() im Leerlauf - fruehestens
  JPG_UMSTELLUNG_NACH = 120 s nach dem Start, nicht neben Cover-Download
  oder Miniaturen im Hintergrund (60 s spaeter erneut), hoechstens ein
  Lauf je Sitzung; run_core haelt an, back_to_frontend setzt fort,
  Beenden bricht ab. tools/_harness.py schaltet den Start ab.
- test_vorauslesen.py: "nicht auf der Karte" geht jetzt an den Faden.
- PRUEFUNG: `test_jpg_umstellung_439.py` (mit echtem TurboJPEG, wenn
  vorhanden - hier: 355 KB ART1 -> 67 KB JPG, groesste Abweichung 15).
- Volle Testreihe: 295 Tests, alle gruen. Mutationen: mut439 16/16 rot.

## Nachtrag Build 440

- NUTZER: "wenn ich die ansicht per tastenkombination wechsel sehe ich
  eins die anderen ploppen erst auf wenn ich das scrollen anfange" - "das
  war vorher nicht". Durchsicht der Builds 429-439: Build 432 setzte den
  Abbruch (ART.abbruch_setzen) bei JEDEM Seitenaufbau; das Loslassen der
  Kombination ist eine wartende Eingabe. Danach blieb das Nachzeichnen als
  erledigt stehen (_settled_redrawn) - die Bilder kamen erst mit der
  naechsten Taste. Dazu Build 433: der Logo-Lader laedt nach jedem
  Ansichtswechsel alle Kategoriebilder der neuen Ansicht, und alle
  Kategoriebilder waren seit Build 141 vor dem Verdraengen geschuetzt -
  sie sammelten sich an ("_ist_kategorie_logo < _scaled_cache_put" im
  Ruckel-Protokoll).
- `frontend.py`: _zeichnen_beginnen() fragt nur noch bei
  _im_nachzeichnen (und solange _nachzeichnen_abgebrochen <
  NACHZEICHNEN_ABBRUECHE_MAX = 3). Neu _nachzeichnen_lauf() (der Aufbau
  des Nachzeichnens im Leerlauf, aus next_action() gerufen): nach einem
  Abbruch ART._deferred_something = True und _settled_redrawn = False.
  Neu _logo_schutz_setzen() (beim Start und in _logo_vorladen_pruefen).
- `fe/art.py`: ArtCache.logo_schutz (frozenset der Kastengroessen, None =
  wie bisher alle) und LOGO_SCHUTZ_MAX = SCALED_BUDGET // 2;
  _logo_geschuetzt(); _scaled_cache_put verdraengt geschuetzte Bilder
  zuerst, solange sie mehr als den Deckel belegen.
- Angepasst: test_abbruch_432.py (normaler Aufbau fragt nicht mehr),
  test_logo_schutz.py Test 4 (nur Logos: bis zum Mindestbestand).
- PRUEFUNG: `test_ansicht_wechsel_440.py`.
- Volle Testreihe: 296 Tests, alle gruen. Mutationen: mut440 11/11 rot.

## Nachtrag Build 441

- NUTZER: "alles nochmal kontrollieren und fehler beheben falls du welche
  findest" - "latenzfreier und schneller es laeuft umso besser".
  Durchsicht mit einem Zufallslauf ueber die ganze Oberflaeche (nach jeder
  Aktion: Schirm gegen Puffer gegen vollen Neuaufbau, sechs Groessen,
  beide Sprachen) und einem Zaehler fuer Zeit und Kartenzugriffe je
  Schritt durch das echte run().
- TEMPO `fe/audio.py`: ohne Musik startet jeder Schritt ein aplay;
  Popen() war auf Python 3.9 ein fork() des ganzen Frontends. Voller Pfad
  (_programm()) und close_fds=False = posix_spawn(). _sfx_mp3_da() fragt
  nach der eigenen .mp3 hoechstens alle 5 s.
- `fe/zwischenspeicher.py`: nach GUELTIG_MS ein stat() auf den Ordner
  statt eines Zugriffs je Datei; SPAETESTENS = 3 s als Hoechstfrist.
- `frontend.py`: _vorauslesen() ohne "Cover sofort" nur noch beim Halten
  aus; Seitenwechsel der Spielegalerie im schnellen Weg (nur das Band der
  Leiste); _hintergrund_halten()/_hintergrund_abwarten() halten die drei
  Hintergrund-Prozesse beim Blaettern an (HINTERGRUND_RUHE = 2 s,
  _hg_spiel verhindert das Wecken im Spiel); die Artbox-Spalte der
  Hauptseite wird nicht mehr bei jedem Schritt freigeraeumt.
- ANZEIGE: _textspur_unten() (Galerie, Coverflow: Text unterhalb des
  Freigeraeumten kam nicht auf den Schirm), _artbox_raeumen() mit
  _artbox_flaeche/_artbox_gen (Rand und Schatten der alten Karte),
  Karussell-Unterlaengen bei 720p, Dashboard im Hochformat,
  _meldung_passend() und select_hint_kurz fuer die Roehre.
- `mister_boxart.py`: SIGINT wieder auf den Python-Handler - ueber
  "frontend_boot.sh &" war es ignoriert geerbt, Abbrechen und Beenden
  liefen ins Leere. `fe/input.py`: L2/R2 als Achse ab 60 % (negativ unter
  40 %) statt genau in der Mitte. `fe/miniaturen_jpg.py`: Reste toter
  Laeufe weg, Pause auch beim Ueberspringen.
- Angepasst: test_abbruch_432.py und test_messwerte.py (nur der
  Hauptfaden zaehlt), test_kacheln_vorlesen.py,
  test_artbox_auslassen.py, test_hauptseite_spuren.py,
  test_eingabe_ueberlauf.py, test_vorauslesen.py.
- PRUEFUNG: `test_schirm_441.py`, `test_tempo_441.py`.
- Volle Testreihe: 298 Tests, alle gruen. Mutationen: mut441 32/32 rot.

## Nachtrag Build 442

- NUTZER: "wenn man spiele loescht brauchen alte covers ja nicht im cache
  oder auf der sd karte bleiben sonst muellt die sich irgendwann zu".
- NEU `frontend/fe/aufraeumen.py` (zeichnet nichts): cover_suchen() fragt
  je System erst die Spieleliste, dann die ROM-Ordner selbst (auch
  Gefiltertes, Unterordner, Zips) und vergleicht wie _art_index();
  nicht lesbar = gesperrt. merken()/fehlende()/sperren(): Systemordner,
  die je auf USB/NAS lagen (aufraeumen.json); fehlt einer, bleibt das
  System liegen. in_den_papierkorb()/korb_zurueck()/korb_leeren():
  os.replace nach frontend/papierkorb/<art|art_hd>/<System>/.
  miniaturen_suchen(): nicht im Bedarf UND (Cover ohne Spiel ODER 30 Tage
  nicht benutzt). spiele_vergleichen(): Grundlage des Hinweises.
- Frontend: aufraeumen_bildschirm(), aufraeumen_suchen(), _aufr_liste(),
  _aufr_behalten() (dieselben Kaesten wie "Miniaturen vorbereiten"),
  _aufraeum_tick() (Leerlauf, einmal je Einlesen, ohne Laufwerke zu
  fragen, ohne Arcade). Nicht neben dem Cover-Download.
- `fe/scan.py`: ordner_jetzt(), ordner_zuletzt(). `fe/art.py`:
  cover_basis_alle(), thumb_cache_ordner(), thumb_cache_neu_zaehlen(),
  geschuetzte_miniaturen(). aufraeumen.json kommt nicht in die Sicherung.
- tools/_harness.py: Stand und Papierkorb in einen eigenen Ordner.
- PRUEFUNG: `test_aufraeumen_442.py` (mit Gegenprobe gegen
  _art_path_in() an Zufallsnamen und dem echten Bildschirm in 1080p und
  320x240).
- Volle Testreihe: 299 Tests, alle gruen. Mutationen: mut442 28/28 rot.

## Nachtrag Build 443

- NUTZER: "sollten wir mal schauen ob es noch alte code reste gibt die
  ueber sind und nicht mehr genutzt werden".
- GEFUNDEN ueber die Erreichbarkeit: verfolgt wird von dem, was beim Laden
  laeuft, von Aufruf zu Aufruf. Blosses Zaehlen haette zweierlei
  uebersehen: Gruppen, die sich nur gegenseitig rufen (der Katalog des
  Zufalls-Zock), und umgekehrt "import x as y" fuer tot gehalten
  (OBS-Szenenwechsel, schrift_laden, zeiger_leeren).
- ENTFERNT: mister_zufallszock.py ohne Katalog, CSV, Alias-Tabelle und
  Ziehung (configure() nimmt nur noch LOG; der Katalog-Cache auf der Karte
  wird beim Start geloescht); die Schalter galerie_stil/haupt_stil
  (die *_uebernehmen() bleiben); show.auf_schirm();
  vorfuehrung.spiel_pfad_finden(); die Namenslisten von AmigaVision; der
  Hinweis zu Pads im Xbox-Modus; blend_rect()/blend_border();
  jump_to_substring(); kleinere Helfer und Konstanten; 34 Texte; 49
  Importe. Tests dazu angepasst oder entfallen.
- BLEIBT mit Grund: NUR_TESTS in test_keine_reste_443.py (Haltepunkte,
  Massstaebe).
- DATEIEN: pc_tools/build (jetzt in .gitignore), sechs Notizen, die schon
  in docs/notizen lagen, RELEASE_REVIEW_v1.26.md dorthin verschoben,
  zufallszock_aliases_sample.json. pc_tools/dist/Dragend-Miniaturen.exe
  bleibt.
- Aufraeumen (Build 442) wartet jetzt auch auf einen Cover-Download aus
  einer frueheren Sitzung (fremd_laeuft()).
- PRUEFUNG: `test_keine_reste_443.py`.
- Volle Testreihe: 300 Tests, alle gruen. Mutationen: mut443 8/8 rot.

## Nachtrag Build 444

- NUTZER: Bild einer Spieleschachtel, dazu "koennte man dort dann nicht
  quasi ein selbstgemachtes Cover anzeigen lassen? ... das gleiche fuer
  Ordner?" und "Zuerst Punkt 1" (Arcade oeffnen: 1,8 s im Bench 32).
- ARCADE: buendeln() rechnete bei jedem Aufbau der Liste fuer tausende
  Fassungen aus _alternatives Name und Rang neu, auch nach jedem
  Favoriten. Jetzt gemerkt (_schl_arcade, _rang_merk, _gruppen()); die
  Fassungen selbst am Knoten (_alternativen_von()). _arcade_warm_tick()
  rechnet im Leerlauf vor (gruppen_schritte()), rund 8 ms je Durchgang.
  PC mit Python 3.9, 1291 + 4805 Eintraege: erstes Mal 49 -> 26 ms
  (vorgerechnet: 1-4), danach 42 -> 1-4.
- BILDER: das Schachtelbild ist vom Nutzer (Text und Rand entfernt), der
  Ordner im gleichen Stil gezeichnet. EIN Bild je Groesse im Speicher.
  Den Text schreibt das Frontend (fe/ersatzbild.py, layout()).
- sicher_ohne_cover(): der Index weiss schon, dass es die Datei nicht
  gibt - get_scaled() wird gar nicht mehr gefragt. Vorher blieb der
  Kasten beim Halten leer und "kein Artwork" kam erst nach dem Loslassen.
- LISTE: der kurze Weg (Build 244) gilt auch fuer das Ersatzbild. FALLE:
  aussparen= wirkt nur in den geraden Mittelzeilen der Karte, die obersten
  drei Bildzeilen des Bildes wurden uebermalt - gefunden von der
  Zufallsbedienung, daher karte_band().
- PRUEFUNG: `test_ersatz_444.py` (alte Fassung von buendeln() als
  Massstab, jeder schnelle Schritt gegen den vollen Aufbau).
- TESTS MIT ERFUNDENEN COVERN (get_scaled() ersetzt, keine Dateien) setzen
  jetzt `H.fm.sicher_ohne_cover = lambda pfad: False`, sonst fragt der
  Zeichenweg gar nicht mehr nach. Der Bench macht in Abschnitt K dasselbe.
- Volle Testreihe: 301 Tests, alle gruen. Mutationen: mut444 41/41 rot.

## Nachtrag Build 445

- NUTZER: "Bei Python plus C bleiben. Zuerst Punkt 1, dann 3 und 4." Das
  hier ist Punkt 3. Bench 32 mit Build 444: Arcade oeffnen 1809 -> 268 ms
  beim ersten Mal, 1801 -> 140 ms danach (Punkt 1).
- BEFUND: ein Schritt in der Galerie kostet auf dem Geraet rund 43 ms, die
  bewegten Bytes erklaeren 13. Der Rest: rund zwanzig Spruenge nach C, und
  dieselben Bildpunkte mehrfach (Hintergrund, Karte, Cover, Text, Schirm).
- LOESUNG: der Framebuffer SAMMELT, auftraege_ausfuehren() (libdragend 10)
  zeichnet beim Flip alles in einem Zug: je Zeilenband steht fest, wer wo
  oben liegt, jeder Bildpunkt wird einmal geschrieben, die Zeile geht
  sofort auf den Schirm. Alle Auftraege sind deckend, das Ergebnis ist
  deshalb Byte fuer Byte dasselbe.
- DIE REGEL: `buf` ist eine Eigenschaft und loest Ausstehendes aus. Wer
  sammelt, benutzt `_buf`. Ein anderer Faden (Spiegel) loest nichts aus.
- FALLE: die Titelzeile steht auf 1080p in Schriftstufe 9,
  texte_zeichnen() kann hoechstens 8 und ueberliess sie bisher Python. Im
  ersten Entwurf fehlte sie; gefunden vom Vergleich aller Ansichten.
- MIT VSYNC-WARTEN wird zuerst gezeichnet, dann gewartet, dann kopiert.
  Nur ohne Warten laufen Zeichnen und Kopie zusammen.
- PC, einzeln gegen gesammelt: 1,1- bis 1,5-mal so schnell. Dort kostet
  ein Sprung nach C fast nichts; was es auf dem Geraet bringt, sagt
  Abschnitt X des Bench (neu, Fassung 33). J und K messen weiter einzeln.
- PRUEFUNG: `test_auftrag_445.py`. Dazu einmalig: C-Teil unter
  AddressSanitizer/UBSan, beide ARM-Fassungen unter qemu-arm mit je 4000
  Zufallsfaellen.
- Zehn aeltere Tests zaehlen die einzelnen Aufrufe und schalten das
  Sammeln dafuer ab.
- Volle Testreihe: 302 Tests, alle gruen. Mutationen: mut445 32/32 rot.

## Nachtrag Build 446

- NUTZER: "dann mit punkt 4 weiter [...] denn schnee auch ?". Punkt 4: die
  Vorarbeit nach dem Start in einen eigenen Prozess.
- BEFUND (Bench 33, Abschnitt P): 9561 ms Python im Hauptprozess nach
  JEDEM Start, ARCADE allein 3488 ms fuer 17000 Eintraege, laengster
  Happen 125 ms. Ein Faden haelt dabei die GIL.
- LOESUNG: fe/namensindex.py (bauen, merken, laden), fe/index_worker.py
  (eigener Prozess, nice 10, geht nach 30 s Ruhe), fe/index_helfer.py
  (fragt ihn, nur aus den Faeden der Vorarbeit). Einheit ist EIN Ordner.
- GILT DAS GEMERKTE NOCH? Pruefsumme ueber die Namen im Ordner, dazu die
  Pruefsumme von namensindex.py selbst. Keine Ordnerzeit: Windows stellt
  sie auf exFAT nicht nach.
- DER ZEICHENWEG WARTET NIE auf den Helfer. Er liest den Ordner und nimmt
  das Gemerkte, wenn es passt, sonst baut er wie bisher.
- WAEHREND EINES SPIELS ruht er wirklich: anhalten() beendet ihn, und eine
  Frage aus einem Faden wartet bis weiter(). Der erste Entwurf haette ihn
  wieder gestartet - gefunden von test_vorauslader_prozess.py.
- PC, 17000 Eintraege: im Hauptprozess 34-45 -> 6-10 ms, laengstes Stueck
  4-7 -> 0,3-1,2 ms. Beim ersten Mal dauert es insgesamt laenger (rund
  100 ms, mit Prozessstart), danach rund 12 ms.
- SCHNEE: rund 110 Rechtecke je Bild, und der Bildwaechter ging fuer jedes
  alle 20 Probenzeilen durch - zwei Drittel des Flips. Jetzt ein Gang
  (_waechter_merken_viele()): PC 180 -> 81 us je Flip.
- PRUEFUNG: `test_index_446.py`.
- Volle Testreihe: 303 Tests, alle gruen. Mutationen: mut446 43/43 rot.

## Nachtrag Server-Paket fuer Linux (kein eigener Build)

- NUTZER: ein Fujitsu FUTRO S740 (Intel J4105, 4 GB, 8 GB SSD) mit Ubuntu
  Server LTS, "darauf sollen jetzt der bot und netplay server laufen",
  "alles per powershell ueber win 11 einrichten". Dragend selbst aendert
  sich nicht, deshalb keine neue Build-Nummer.
- `tools/server_linux_paket.py mister-netplay-v0.8.zip` baut
  Dragend_Server_Linux.tar.gz aus town_bot/ und town_bot/linux/server/.
  misternetplay liegt nicht im Repo; jede Datei wird gegen ihre SHA-256
  geprueft. Weitergeben zusammen mit Server-Einrichten.ps1 und der PDF.
- DAS ZERTIFIKAT MUSS MIT UMZIEHEN (data/tls-cert.pem, tls-key.pem): die
  MiSTer merken sich seinen Fingerabdruck (netplay/servers.txt) und nehmen
  danach kein anderes. Fehlt es, fragt einrichten.sh nach.
- DER BOT-DIENST gab nach fuenf Fehlversuchen auf. Nach einem Stromausfall
  ist die Fritzbox spaeter da als der Rechner - jetzt ohne Grenze alle 90 s;
  nur "kein/falscher Token" (Ende 2) haelt ihn an.
- PRUEFUNG: `test_server_linux.py`, `test_town_bot_linux.py`. Einmalig von
  Hand: PowerShell 7.6 -> ssh/scp -> einrichten.sh als eigener Benutzer
  (Umzug, Update, ganz neu, ohne Zertifikat, fremder Schluessel, Sicherung
  zurueckspielen). systemd und der Netplay-Server waren dabei nachgestellt.

## Nachtrag Build 447

- KULTBOY hat am 23.12.2026 zugestimmt: Scans unter /gfx/ in Ordnung, die
  robots.txt gelte den Crawlern. Er fragte nach dem User-Agent, um ihn in
  Cloudflare freizugeben. Bis dahin meldete sich Dragend als Browser (UA
  "Mozilla/5.0 ...") und bekam 403.
- UA ist jetzt "Dragend/5 (+https://github.com/dragrem2k-coder/
  mister-frontend)". GENAU SO steht er in der Mail an den Betreiber - nur
  nach Absprache aendern, auch nicht bei einer neuen Version.
- GEFUNDEN: jede HTTP-Absage hiess "seite", und "seite" loescht die gemerkte
  Zuordnung. Die Sperre hat also bei jedem Versuch eine vergessen. Jetzt nur
  noch, wenn es die Seite wirklich nicht gibt.
- Die Cloudflare-Ray-ID steht im Protokoll (Zeile "Kultboy: gesperrt"):
  damit findet der Betreiber den Vorgang unter Security Events.
- PRUEFUNG: `test_kultboy_447.py` (eigener HTTP-Server). Zwei aeltere Tests
  verlangten den Browser-Namen, das gilt nicht mehr.
- Volle Testreihe: 305 Tests, alle gruen. Mutationen: mut447 9/9 rot.

## Nachtrag Build 448

- NUTZER: "eigene daten werte zeigen !" und "dein vorschlag" (Messwerte auf
  GitHub, dazu die langsamste Stelle beim Blaettern).
- ERST GEMESSEN, DANN GEBAUT: Bench 34, Abschnitt U nannte 153 ms je Schritt
  am Listenrand. Das war der BENCH: er setzte keine Eingabe-Zeitmarken, das
  Frontend sah lauter einzelne Schritte und las jedes Mal das grosse Cover.
  Beim echten Halten ist die Liste die billigste Ansicht. Seit Bench 35
  haelt U die Taste (taste_halten()), die alte Messung heisst "einzeln".
- DER ECHTE BEFUND: Abschnitt V, Coverflow 51,0 ms ohne Vorlesen, 49,6 mit -
  das Vorlesen half nicht. Vier Gruende:
  1. jede Tastenwiederholung rief lader.abbrechen(),
  2. die Liste begann mit den Covern des naechsten Schritts, die der
     Zeichenweg im selben Augenblick selbst las,
  3. 10 ms Pause je Cover, im Coverflow drei Cover je Schritt,
  4. was fertig in der Warteschlange lag, wurde noch einmal bestellt.
- LOESUNG: Liste bleibt beim Halten; _kachel_reihenfolge() nimmt vom
  naechsten Schritt nur, was in die Luft dazwischen passt; PAUSE_EILIG 2 ms;
  schon_da; ART.lader_frage -> _lader_fragen() wartet auf das Cover, das der
  Faden gerade liest.
- NACHGESTELLT (PC, Lesezeiten wie auf dem Geraet, 22 ms Zeichnen):
  Coverflow 36,9 -> 25,1 ms, Galerie 27,0 -> 24,3 (laengster 52,9 -> 25,4),
  Raster unveraendert. Vom Geraet steht die Messung aus (Abschnitt V).
- TESTFALLE: der Pruefstand friert time.monotonic() ein; ohne Uhr gilt
  "erster Schritt", und die Reihenfolge ist die alte.
- Zwei ZIP-Dateien waren mit Build 447 ins Repo geraten (ohne Geheimnisse):
  entfernt, /Dragend_*.zip steht in .gitignore.
- PRUEFUNG: `test_vorlesen_448.py`.
- Volle Testreihe: 306 Tests, alle gruen. Mutationen: mut448 23/23 rot.

## Nachtrag Build 449

- NUTZER: "eine Versions Nummer Anzeige mit aktuellen build waere noch nett.
  Dann private Nachrichten ueber town sollten einen kleinen Hinweis sehen auf
  der Hauptseite, wenn man eine bekommt. Netplay hat obwohl ein Raum offen
  war 0 angezeigt."
- VERSION: update_check.version_text(), einmal gelesen (LATEST_BUILD.json
  aendert sich nur mit einem Update). Hauptseite neben der Zahl der
  Kategorien (nicht auf der Roehre), Menuepunkt `version` unter Info.
- POST: der Herzschlag-Faden merkt, wann post_neu steigt, holt die Absender
  und legt post_meldung hin; das Frontend zeigt sie in Ruhe auf der
  Hauptseite. Mit Freundesnachrichten AN fragt er alle 20 s (vorher 60).
- NETPLAY, DIE URSACHE: die Beschriftung entstand nur mit dem Menue. Jetzt
  frischt _netplay_zahl_takt() sie alle 2 s auf, solange der Punkt zu sehen
  ist. Dazu die Raeume vom Bot (2.2, Feld "netplay" in /api/tafel):
  misternetplay legt nur fuer NES, SNES und Game Boy 2P Startdateien an.
- FALLE: _anzeige_cache und _filter_cache erkennen ihre Liste an id(). Wer
  _display_items_cache verwirft, muss beide mit verwerfen.
- NEBENBEI GEFUNDEN: der schnelle Aufbau der Hauptseite raeumte unten nur so
  breit frei, wie die Legende ohne "2 online" ist - verschwand die Anzeige,
  blieben links Reste. _status_links merkt jetzt den linken Rand.
- PRUEFUNG: `test_anzeigen_449.py`.
- Volle Testreihe: 307 Tests, alle gruen. Mutationen: mut449 39/39 rot.

## Nachtrag Build 450

- ANLASS: Bench 34 - 9,0 s von "Menue bereit" bis zum ersten eigenen Bild,
  das OSD war aber schon nach 2,1 s weg. Dazwischen schwarz.
- WAS NICHT ZU SAGEN WAR: wo die 6,9 s bleiben. Der Bench zeigte nur die
  Aufteilung SEINES Starts (warm, 3,0 s). Seit Bench 36 steht in Abschnitt A
  die Aufteilung vom Einschalten (startweg.ergaenzen(), in /tmp).
- STARTBILD (fe/startbild.py): das Logo liegt fertig gerechnet als Rechteck
  auf der Karte (0,45 MB), der Faden des fruehen F9 malt es VOR dem F9 (dann
  ist es beim Umschalten schon da) und noch einmal danach. Der Konstruktor
  legt dasselbe Bild in den Puffer - geprueft Bildpunkt fuer Bildpunkt gegen
  das volle Bild des Intros. Das Intro entfaellt dann.
- Gilt nur, wenn Aufloesung und Logo-Wahl passen; sonst Start wie bisher.
  Vorbereitet wird es im Leerlauf (_startbild_pruefen()), "zufall" waehlt
  dabei schon das Logo fuers naechste Mal.
- PAUSE: die 0,5 s in frontend_boot.sh standen vor dem LADEN, gebraucht
  werden sie nur vor dem F9. ruhe_rest(): F9 nicht vor 1,0 s nach "Menue
  bereit" - genau so frueh wie bisher auf dem Geraet.
- VORAUSLESEN: frontend_boot.sh liest die .pyc-Dateien im Hintergrund,
  waehrend es auf MiSTer wartet.
- TESTFALLE: play_boot_animation() wartet auf MiSTers CPU-Last; mit der
  stehenden Uhr des Pruefstands endet das nie.
- PRUEFUNG: `test_startbild_450.py`.
- Volle Testreihe: 308 Tests, alle gruen. Mutationen: mut450 39/39 rot.

## Nachtrag Build 451

- NUTZER: "ausserdem waere es ganz nett Roms die man nicht braucht am Mister
  selbst loeschen zu koennen" - "Arcade auch mit loeschen Funktion".
- fe/rom_loeschen.py ist die EINZIGE Stelle, die ROM-Dateien anfasst (bis
  Build 450 galt: gar keine). Vorgabe AUS.
- VERSCHOBEN wird nur per os.replace() auf demselben Laufwerk, nach
  <Laufwerk>/dragend_papierkorb/<Kennung>/<Nr>/<Name>. Die Liste
  (rom_papierkorb.json) wird VORHER geschrieben: nach einem Stromausfall
  mittendrin macht "Zurueckholen" das Spiel wieder ganz (geprueft).
- GELOESCHT wird nur, was nach _im_korb() wirklich in diesem Ordner liegt -
  egal, was in der Liste steht.
- ARCADE: eine ZIP geht nur mit, wenn keine andere .mra auf der Karte sie
  nennt. Gelesen wird der rohe Text (auch Kommentare zaehlen); laesst sich
  EINE .mra nicht lesen, bleibt jede ZIP.
- .cue: Spuren, die eine andere .cue im Ordner auch nennt, bleiben.
- FALLE: der gemerkte Arcade-Baum haengt an der Aenderungszeit von _Arcade
  selbst; was in _alternatives fehlt, saehe man nicht. Deshalb
  SCAN.arcade_baum_ohne().
- FALLE: /media/usb0 gibt es auch ohne Stick. "Ist das Laufwerk da?" fragt
  os.path.ismount(), nicht isdir().
- PRUEFUNG: `test_rom_loeschen_451.py` auf einem nachgebauten /media, Datei
  fuer Datei verglichen.
- Volle Testreihe: 309 Tests, alle gruen. Mutationen: mut451 47/47 rot.

## Nachtrag Build 452

- BENCH 36 VOM GERAET (Build 451): erstes eigenes Bild 1,9 s nach "Menue
  bereit" (Bench 34: 9,0 s), bedienbar nach 10,5 s. Darin "Rest des Aufbaus"
  2550 ms (warm 514) und "Intro und erstes Menuebild" 2825 ms.
- URSACHE, soweit zu lesen: genau in diesen Sekunden starteten RA-Abruf,
  Town-Lebenszeichen, Verwaltung, Stream-Server und das Vorwaermen der
  Cover-Ordner. Jeder laedt http.server/urllib/ssl kalt von der Karte, und
  alle teilen sich die GIL mit dem Hauptfaden. Bewiesen ist der Anteil erst
  mit dem naechsten Bench.
- _nachzug_starten(): alles davon nach dem ersten Menuebild, nacheinander,
  in Bedienpausen (hoechstens 5 s Vortritt je Schritt). --show und --demo
  stossen ihn selbst an, --bench nicht.
- SPEICHERBEREINIGUNG: im Start aus (nur ohne Optionen, dragend_frontend.py),
  _start_fertig() friert ein und schaltet sie ein. PC, 40186 Spiele, Python
  3.9: Spieleliste entpacken 10,4 -> 7,3 ms.
- ROM-WAECHTER: merken(stand=...) nimmt beim Start den Fingerabdruck, den das
  Einlesen gerade gebildet hat (SCAN.letzter_abdruck()).
- NETPLAY-BEITRETEN: das Verzeichnis index-SNES.txt ist auf dem Geraet fertig
  (305 KB). Die Vermutung aus Build 449 (30 s reichen nicht) ist damit nicht
  belegt. Beigetreten wurde, als Dragend noch 0 Raeume zeigte - also
  vermutlich ueber das OSD, und dort waehlt man das Spiel selbst.
- PRUEFUNG: `test_start_452.py`.
- Volle Testreihe: 310 Tests, alle gruen. Mutationen: mut452 23/23 rot.

## Nachtrag Build 453

- BENCH 36 VOM GERAET (Build 452): bedienbar erst nach 15,3 s (451: 10,5).
  Der Ausreisser ist EINE Zeile: "Module geladen" 7481 statt 1106 ms. Alles
  danach ist 2,1 s schneller (7880 -> 5754 ms).
- URSACHE, erschlossen und nicht gemessen: es war der erste Start nach dem
  Update. Die Installer uebersetzten nur frontend.py vor; `cp -f` gibt aber
  auch jedem fe/*.py eine neue Zeit, damit ist jeder .pyc dort ungueltig.
- INSTALLER (alle drei): `compileall` ueber fe/, nach dem Kopieren, bricht
  nie ab. Dasselbe in Frontend_Update.sh, weil beim Update auf 453 noch der
  alte Installer laeuft; ist alles uebersetzt, ist es sofort fertig.
- LOGOS: kategorie_logo_auftraege() fragte im Aufbau fuer alle Ansichten der
  Hauptseite, ob ihre Miniaturen auf der Karte liegen (kalt 1875 ms, warm
  114). Jetzt schuetzt der Aufbau nur die der sichtbaren Ansicht, der
  Nachzug ("Kategorie-Logos") alle. Fehlende vergibt die erste Bedienpause
  (_prewarm_hauptseite()) - NICHT der Nachzug: aus zwei Faeden koennten zwei
  Arbeiter entstehen.
- STARTLISTE: der Nachzug schreibt startliste.txt (Miniaturen der ersten
  Seite, nur bei Aenderung), frontend_boot.sh liest sie voraus - dazu die
  kleinen Dateien im Frontend-Ordner und den Arcade-Baum.
- FALLE: ATOMAR.datei legt fehlende Ordner an. Wer "nicht schreibbar" testen
  will, nimmt als Ordner eine Datei.
- PRUEFUNG: `test_start_453.py`.
- Volle Testreihe: 311 Tests, alle gruen. Mutationen: mut453 21/21 rot.

## Nachtrag Build 454

- BENCH 36 VOM GERAET (Build 453): bedienbar nach 7,2 s (452: 15,3; 451:
  10,5). "Module geladen" 1021 ms - das uebersetzt jetzt das Update.
  "Logo-Miniaturen beauftragt" 1875 -> 55 ms, dafuer "Logos zum Laden
  vorgemerkt" 404 ms (die Karte ist an der Stelle zum ersten Mal kalt).
  Groesste Reste: erstes Menuebild 1098 ms, scan_games() 948 ms.
- LOESCHEN, NUTZER: "das loeschen der spiele dauert immer etwas". Vier
  Ursachen, alle nach dem Verschieben: feste Wartezeit auf die
  USB-Laufwerke (~1 s), das ganze System neu von der Platte und die
  Cache-Datei mit allen Systemen neu, jede Kategorie neu gebaut - und zwei
  Sekunden spaeter dasselbe noch einmal, weil der ROM-Waechter unser eigenes
  Loeschen ueber inotify gemeldet bekam. Arcade: nach jedem Loeschen wurden
  alle .mra der Karte neu gelesen (bei ihm ueber 22000).
- JETZT: SCAN.weg_vorbereiten() prueft VOR dem Verschieben, ob der bekannte
  Stand stimmt, weg_nachtragen() zieht danach nur den betroffenen Ordner im
  Fingerabdruck nach (alles andere behaelt seine alte Zeit, eine fremde
  Aenderung faellt also weiter auf) und ersetzt in der Cache-Datei nur das
  eine System. _rl_aus_der_liste() nimmt den Eintrag aus den Kategorien.
- NEU GELESEN wird weiterhin, wenn sich die Form aendert (_form_bleibt():
  ein Ordner mit nur noch einem Spiel verschwindet beim Einlesen, und zwar
  je Laufwerk), bei AMIGA/AO486 und wenn etwas nicht passt.
- ZipNutzung: je Ordner Zeit + je .mra (Groesse, Zeit, ZIPs), auf der Karte
  in mra_zips.pkl. Ein ueberschriebenes .mra aendert die Zeit des Ordners
  nicht - hat der Downloader seit dem letzten Mal gearbeitet, wird deshalb
  jede Datei verglichen. GRENZE: von Hand am PC ueberschrieben (gleicher
  Name) faellt erst nach dem naechsten Update All auf; schlimmstenfalls
  liegt eine noch gebrauchte ZIP im Papierkorb.
- PC, 12000 Spiele + 22859 .mra (scratch/zeit454.py): SNES 1060 -> 15 ms,
  Arcade 730 -> 48 ms, je Loeschen samt Dialog. Am Geraet steht die Zeit
  jetzt im Log ("ROM loeschen: ... ms").
- PRUEFUNG: `test_loeschen_flott_454.py` - Massstab ist ueberall ein
  vollstaendiges Neu-Einlesen.
- test_ansichten: verglich die Fehlliste ALLER Ansichten mit einer. Gruen
  war das nur, solange der Aufbau die Miniaturen selbst rechnen liess (bis
  Build 452) - jetzt zaehlen nur die Kaesten der Ansicht.
- Volle Testreihe: 312 Tests, alle gruen. Mutationen: mut454 37/37 rot.

## Nachtrag Build 455: Version 5.4

- NUTZER: "wir gehen dann auf Dragend 5.4 hoch !! alles fuer github
  machen". Damit ist die alte Absprache (erst nach der Freischaltung durch
  Kultboy) aufgehoben. Ob die Heftseiten schon durchkommen, ist noch nicht
  bestaetigt - Release-Text und README sagen deshalb nur, dass der
  Betreiber einverstanden ist.
- Version ueberall 5.4 (dieselben Stellen wie bei Build 410). Changelog:
  "Nach v5.4" (leer), darunter der Block "v5.4" mit den Builds 411-455.
  README: v5.2 bis v5.0 stehen jetzt in einem aufklappbaren Block.
- BERICHTIGT, weil es seit Laengerem nicht mehr stimmte: Start+Select+L+R
  geht mit jedem Pad (seit 380), Select allein ist kein "Zurueck" (seit 90),
  R2 wechselt das Bild (seit 294), vier und sechs Ansichten statt drei, der
  ROM-Waechter liest selbst nach (seit 296), "Miniaturen vorbereiten" steht
  unter Optionen, die Einrichtung fragt nicht nach HDMI/CRT.
- EINSTEIGER-ANLEITUNG (DE/EN): zwei neue Seiten mit den Menuepunkten seit
  v5.1, jetzt 13 Seiten. Ueberlauf der festen Seiten mit Playwright
  nachgemessen (scrollHeight gegen clientHeight je .content): keiner.
- MESSWERTE: Start aus Bench 36 (Build 453), Coverflow beim Halten aus
  Bench 36 (Build 451), der Rest bleibt Bench 34 - steht so dabei.
- FEHLER GEFUNDEN beim Erzeugen der Bilder am 24.12.: der Festtagsgruss lief
  auf 320x240 (und hochkant) durch das Wort "MiSTer". Jetzt eine Zeile
  tiefer. `screenshots_bauen.py` schaltet den Gruss ab, damit die Bilder
  nicht vom Tag abhaengen.
- DRAGEND PC: pc_tools/ ist seit pc-v1.4 unveraendert, die Links bleiben.
- PRUEFUNG: `test_festgruss_455.py`; `test_release_links.py` und
  `test_version_einheitlich.py` halten die Versionsstellen zusammen.
- Volle Testreihe: 313 Tests, alle gruen. Mutationen: mut455 6/6 rot.

## Nachtrag Build 456: der Installer zerstoerte fremde Programme

- GEMELDET: GitHub Issue 2 (dgoosse), mit Dateigroessen und Zeilennummern.
  Die drei Installer schickten jede .sh in Scripts/ durch tr -d '\r'.
  gamesmenu.sh, remote.sh, zaparoo.sh sind uebersetzte Programme (ELF) und
  ohne ihre 0x0D-Bytes hin. Die Schleife gibt es seit dem modularen Umbau.
- JETZT: nur Dateien aus dem Paket, und nur mit "#!" am Anfang. Dasselbe
  fuer chmod +x.
- DAS LETZTE UPDATE MIT DEM ALTEN INSTALLER: er liegt schon auf der Karte und
  laeuft beim Update auf 456 noch einmal. Er ruft aber vor dem Kopieren
  "rueckfall.py vor-update" aus dem NEUEN Paket (seit Build 357). Dort legt
  skript_schutz.schuetzen() je fremder .sh einen leeren ORDNER "X.sh.__nl__"
  an - daran scheitert seine Umleitung, X.sh bleibt, wie es ist. Weg damit in
  Frontend_Update.sh und nach jedem Start. Installer vor Build 357 rufen
  vor-update nicht: dort hilft das nicht.
- ERKENNEN: ELF ab 64 KB ohne ein einziges 0x0D in den ersten 4 MB. Eine
  Meldung nach dem Start (skripte_gemeldet.json), dazu Erste Hilfe.
  Reparieren geht nicht, die Bytes sind weg.
- LEHRE: in Scripts/ liegt nicht nur Unseres. Kein Platzhalter (*.sh) auf
  einen Ordner, den wir nicht allein benutzen.
- PRUEFUNG: `test_fremde_programme_456.py` fuehrt den Offline-Installer
  wirklich aus, neu und mit der alten Schleife.
- Volle Testreihe: 314 Tests, alle gruen. Mutationen: mut456 18/18 rot.

## Nachtrag Build 457: Zufalls-Zock auf der Roehre

- GEFUNDEN beim Pruefen des Roehrenbildes fuer das OSD-Testprojekt: bei
  320x240 bricht der Hinweis unten auf zwei Zeilen um, gerechnet wurde mit
  einer. Die obere lag auf "Zurueck".
- JETZT: _zock_unten() nimmt die echte Zeilenzahl beider Hinweise. Bei einer
  Zeile kommt der alte Wert heraus, HDMI ist Punkt fuer Punkt gleich.
- DER TEST FAND MEHR: auf der Startseite lag bei grossem Rand dasselbe vor,
  das Cover reichte in den Hinweis, und ein langer Titel lief unter dem Cover
  durch. Behoben: Abstaende ruecken zusammen, Cover begrenzt, Titel umbrochen.
- PRUEFUNG: `test_zock_hinweis_457.py` nimmt die echten Zeichenaufrufe und
  sucht Ueberlappungen, bei 13 Raendern, 4 Aufloesungen, zwei Sprachen.
- Volle Testreihe: 315 Tests, alle gruen. Mutationen: mut457 7/7 rot.

## Nachtrag Build 458: Aussetzer kurz nach dem Start

- NUTZER: "passiert nichts erst ein paar sekunden danach dann kam die joypad
  eingabe hinterher". Sein Protokoll: EINGABE-STAU 8674 ms, davor scan_games()
  3841 ms und RA-Abgleich 500 ms, 72 s nach dem Start.
- GEFUNDEN: treffen die RA-Daten ein, wurde alles neu gebaut
  (_ra_categories_dirty): Laufwerke gefragt, Spieleliste geholt, jede
  Kategorie neu, alles auf dem Hauptfaden. Aendern kann sich dadurch nur die
  eine Kategorie Erfolgsjaeger.
- JETZT: _maybe_ra_kategorie(). Ein Faden rechnet sie aus self._ra_quelle
  (beim Aufbau gemerkt, VOR Ausblenden und "nur katalogisierte") und haelt
  alle RA_HAPPEN Spiele inne, solange bedient wird. Eingesetzt wird bei Ruhe
  auf der Hauptseite, an der Stelle, die ein voller Aufbau nimmt.
- _ra_categories_dirty bleibt fuer das Loeschen von Spielen (Sammlungen und
  gemerkte Filter zaehlen mit) und als Rueckfall, wenn der Faden scheitert.
- PRUEFUNG: `test_ra_kategorie_458.py` vergleicht 60 zufaellige Lagen
  (Reihenfolge, ausgeblendet, katalogisiert, Testarchiv) mit dem vollen
  Neuaufbau und zaehlt Ordnerzugriffe: keiner.
- Volle Testreihe: 316 Tests, alle gruen. Mutationen: mut458 21/21 rot.

## Nachtrag Build 459: Lesbarer Hinweis am Ende eines Skripts

- NUTZER: "aus dragend raus bleibe ich wieder im schwarzen bildschirm haengen
  dann hab ich oben in der linken ecke ganz schwach gesehen bitte taste
  druecken dann geht es wieder in dragend". Es hing nichts, man sah es nur
  nicht: das WLAN-Skript leert den Schirm und laesst die Farbe dunkel stehen.
- JETZT: run_script() setzt am Ende die Farbe zurueck und schreibt den Code
  nach /tmp/dragend_skript_fertig. Sieht Dragend das (`wache` in
  _auf_konsole(), wie ein Puls, aber ohne das Pad zu greifen), zeichnet es
  unten eine Tafel. Nur sie geht auf den Schirm, zweimal je Sekunde: die
  Konsole kann sich neu aufbauen (das WLAN-Skript laedt MiSTers Menue neu).
- DAZU GEFUNDEN beim OSD-Testprojekt: Dragend haelt tty1 im Grafikmodus, der
  Kernel laesst von dort keinen Konsolenwechsel zu. Startet man in MiSTers
  Menue ein Skript, wartet MiSTer in VT_WAITACTIVE ohne Ende. open_osd()
  stellt deshalb auf Textmodus, solange das Menue offen ist (wie beim Beenden
  seit Build 279) - erst, wenn das Menue da ist, sonst blitzt die Konsole auf.
- PRUEFUNG: `test_skript_ende_459.py` laesst echte Skripte durch den echten
  Aufruf laufen und sieht im Bildspeicher nach, was sich aendert.
- Volle Testreihe: 317 Tests, alle gruen. Mutationen: mut459 15/15 rot.

## Nachtrag Build 460: Schneller beim ersten Menuebild, kein Start beim Ausschalten

- GEFUNDEN im Protokoll des Nutzers: "START Logos zum Laden vorgemerkt 2726
  ms". Der Aufbau fragte je Kategoriebild ART.nur_im_ram_fehlt() - und das
  sieht auf der Karte nach, direkt nach dem Einschalten in lauter kalten
  Ordnern. Build 453 hatte dasselbe schon fuer die uebrigen Ansichten
  herausgenommen, diese Stelle blieb.
- JETZT bekommt der Logo-Lader alle, die im Speicher fehlen (im_ram()). Was
  es auf der Karte nicht gibt, merkt der Faden beim Lesen. _lader_fragen()
  wartet auch auf ihn, statt dasselbe Bild ein zweites Mal zu lesen.
- /etc/init.d/S99user ruft user-startup.sh auch mit "stop" und "restart" auf
  (Ausgabe des Nutzers). Die Autostart-Zeile kennt den Unterschied nicht,
  frontend_boot.sh jetzt schon: am Aufrufer oder am laufenden rcK.
- PRUEFUNG: `test_start_460.py`, mit einer echten user-startup.sh.
- Volle Testreihe: 318 Tests, alle gruen (test_netplay_town_426 und
  test_tempo_441 erst beim Wiederholen: beide haengen an der Uhr, und der
  Rechner war nebenher ausgelastet). Mutationen: mut460 10/10 rot.

## Nachtrag Build 461: Erst die gemerkte Spieleliste, dann die Pruefung

- GEMESSEN beim Nutzer nach dem Einschalten: "davon scan_games() 1564 ms",
  trotz Vorlauf. Der Fingerabdruck fragt jeden moeglichen Systemordner nach
  seiner Zeit, und davon steht dann noch nichts im Speicher.
- JETZT gibt der Vorlauf (scan_games_vorladen()) die gemerkte Liste heraus,
  BEVOR er den Fingerabdruck bildet. Der laeuft im selben Faden zu Ende.
  Stimmt er nicht, liest _vorlauf_nachher() auf der Hauptseite in Ruhe nach.
  Den ROM-Waechter meldet es erst danach an.
- NICHT bei fehlendem Laufwerk, neuer SCAN_LOGIC_VERSION, umgelegtem Schalter
  oder "neu einlesen": dann wie bisher (_gemerktes_brauchbar()). Wer sonst
  einliest oder loescht, wartet auf die Pruefung (pruefung_abwarten()).
- DASHBOARD: wandert das Fenster, zeichnet _dash_zeilen_zeichnen() alle Zeilen
  in einem Zug, und die Eintragszahlen werden je Schritt einmal geholt. Auf
  dem PC 1,2 statt 1,5 ms je solchem Schritt; auf dem MiSTer nicht gemessen.
- PRUEFUNG: `test_gemerkte_liste_461.py` (echte Ordner, der Fingerabdruck an
  einer Schranke), `test_dashboard_461.py` (84 Faelle Bildpunkt fuer
  Bildpunkt gegen den alten Weg).
- Volle Testreihe: 320 Tests, alle gruen (test_netplay_town_426 und
  test_tempo_441 wieder erst allein, dort dreimal hintereinander: beide
  haengen an der Uhr). Mutationen: mut461 17/17 rot.

## Nachtrag: Alle PDF-Anleitungen auf Englisch (ohne Build)

- NEU: sieben englische PDFs. Texte in `system_erklaert_en.py`,
  `liste_erzeugen_en.py` und `docs/*_source_en.html`, Bilder aus
  `bilder_en.py` (Dragend, Town-Bot und Verwaltung wirklich auf Englisch),
  PDFs aus `pdf_en_erzeugen.py`. Ablauf: `docs/PDF_ERZEUGEN.md`.
- `system_pdf_erzeugen.py` baut beide Sprachen, die deutsche Seite ist Zeichen
  fuer Zeichen gleich geblieben.
- BERICHTIGT in der Funktionsliste: das Kontextmenue oeffnet sich mit X am Pad
  oder F1, dort stand Y.
- PRUEFUNG: `test_doku_englisch.py`. Am Frontend selbst ist nichts geaendert.

## Nachtrag Build 462: „Was macht das?“ auf Englisch

- NEU `fe/system_texte_en.py`: die englischen Texte aus
  `tools/system_erklaert_en.py`, das sie jetzt nur noch durchreicht (wie
  `system_erklaert.py` seit Build 369). `fe/system_texte.py` waehlt mit
  `in_sprache()`, geladen werden sie erst beim ersten Aufruf.
- FEHLT eine Uebersetzung oder das Modul, erscheint der deutsche Text mit dem
  Hinweis `erkl_nur_de`. Wer einen Menuepunkt anlegt, traegt ihn in beide
  Dateien ein, sonst werden `test_doku_englisch.py` und der neue Test rot.
- `_textseite()`: passt der Text nicht, ruecken die Zeilen von 11 auf 10 oder
  9 Punkte zusammen. Auf 320x240 fehlte bei `town_wertungen_an` (beide
  Sprachen) und `netplay_raeume` (Deutsch) der Schluss.
- `test_speicherplatz.py` stellt fuer Test 5 auf Deutsch, denn die Vorgabe
  ohne Sprachdatei ist Englisch.

## Nachtrag Build 463: Blaettern haelt am Rand

- `nav_anwenden()`: weiter als ein Eintrag (Seite, Reihe) wird am Anfang und
  Ende begrenzt. Vorher `% laenge`: bei 20 Kategorien und 15 je Seite ging
  "rechts" 0, 15, 10, 5, 0 und nie zu "System".
- NEU der Schalter `reihe`: hoch/runter im Raster und in der Kachelwand halten
  in der ersten und letzten Reihe, die Spalte bleibt. `NAV_FLAECHE` nennt die
  beiden Ansichten an einer Stelle.
- GEAENDERT in `test_scrolltempo_sprung.py`: die Gegenprobe "laeuft es herum"
  mit fuenf Spalten erwartet jetzt den letzten Eintrag. Ebenso Test 5 in
  `test_bench_tastendruck.py` fuer Weiten ueber eins.
- PRUEFUNG: `test_blaettern_ende_463.py`, auch durch die echte Hauptschleife.

## Nachtrag Build 464: Raster ohne Vollbild, naechste Seite in den Pausen

- `_raster_seite_neu()`: beim Seitenwechsel im Raster geht nur der Block der
  Kacheln auf den Schirm. Bei anderer Liste, Sprache, Farbe oder Groesse, bei
  Suche und Hinweisbox bleibt der volle Aufbau.
- NEU `_raster_vorbauen()`: malt in den Pausen die naechste Seite Kachel fuer
  Kachel in einen eigenen Puffer (8 MB auf HDMI, erst im Raster angelegt) und
  laedt dabei nichts. Vor der naechsten Wiederholung und bei jeder Taste ist
  Schluss. Schalter: `raster_vorbau_aus`.
- `skript_wache.py` liest nur neue Prozesse, jeden 30. Blick alles. Beim Halten
  wartet der Blick hoechstens fuenf Sekunden (`_skript_faellig()`).
- BERICHTIGT `_warmlauf_systeme()`: nahm bei Arcade den dritten Buchstaben des
  Pfads als System.
- `_cores_fuers_systemmenue()`: liest die Core-Ordner nur neu, wenn sich Name
  oder Zeit eines `_*`-Ordners aendert (`core_ordner_stand()` in `fe/scan.py`).
- Kleiner: laufende Summe der geschuetzten Bilder in `fe/art.py`, `LOG()`
  schreibt Bytes, zwei Schalter ueber den Zwischenspeicher.
- PRUEFSTAND `_rasterseite.py`, PRUEFUNGEN `test_rasterseite_464.py`,
  `test_rastervorbau_464.py`, `test_python_tempo_464.py`.
- WER AM GERAET MISST: `frontend.py` kommt nicht ueber `import`, sondern ueber
  `dragend_frontend.code_holen()`. Ein Ersatzmodul im Suchpfad wirkt nicht.

## Nachtrag Build 465: das Systemmenue nach dem ersten Bild

- GEMESSEN am Geraet, vier Starts nach dem Einschalten: das Systemmenue zu
  bauen hielt das erste Menuebild um 0,22 bis 0,35 s auf, seine Core-Ordner
  um rund 0,1 s, die Levelrechnung um 0,14 bis 0,27 s.
- NEU `SpaeterKnoten` in `fe/scan.py`: ein Baumknoten, den erst der erste
  Zugriff baut. Beim Start steht er fuer "System" in `self.cats`,
  `_system_nachziehen()` baut ihn gleich nach dem ersten Bild. Schalter:
  `systemmenue_spaeter_aus`.
- NICHT IM NACHZUG: dort brauchte derselbe Aufbau 1,7 s, weil sich die Faeden
  um den Rechner streiten.
- Ohne Sperre, mit Absicht: das Roehrenbild des Dragend-OSD ist ein
  abgespaltener Prozess, eine gehaltene Sperre ginge dort nie wieder auf.
- `_kat_zaehlwerk()` baut ihn zum Zaehlen nicht, `_kat_eintraege()` erst, wenn
  die Zahl gezeigt wird.
- `scan_cores()` kann Ordner auslassen (`nur`, `ohne`). Das Systemmenue liest
  den Arcade-Baum nicht mehr mit.
- `hoechstes_level()` beantwortet beim Start nur die eine Frage, um die es geht.
- `_folder_items()` liest den Ordner einmal statt dreimal, `_frisch()` kopiert
  die Spieleliste in etwa der halben Zeit.
- Bench, `--show` und `--demo` rufen `run()` nicht auf: `main()` baut es dort
  vor der Messung. Sonst fiele es mitten in einen Abschnitt.
- ANGEPASST: `test_nachscan.py` (es gibt nur noch einen Aufruf von
  `system_items()`), `test_hauptseite_stil.py` (gezaehlt wird in
  `_knoten_zahl()`) und `test_gc_messung.py` (wie `main()` vor dem Bench).
- PRUEFUNG: `test_start_465.py`.

## Nachtrag Build 466: die Vorfuehrung ohne Tastatur

- GEFUNDEN am Geraet, MiSTer ohne Tastatur: Kapitel 3 oeffnete die Anleitung
  und blieb darin, bis `ANLEITUNG_MAX_SEK` (15 Minuten) um war.
- URSACHE: `_auf_konsole()` laesst ohne Tastatur den Puls weg, denn in ein Pad
  kann es keine Blaettertasten einspeisen. Fuer einen Menschen ist das richtig,
  dessen Pad uebersetzt MiSTer. Die Vorfuehrung drueckt aber nichts am Pad, und
  nur der Puls fragt ihr Drehbuch.
- NEU `_drehbuch_puls()`: legt die Tasten mit TIOCSTI in die Konsole des
  Betrachters und beendet ihn am Ende der Station. Gilt nur, wenn `fe.inp` ein
  Drehbuch ist (`drehbuch = True` an `DEMO._Hand`) und keine Tastatur da ist.
- ZWEITER FUND: `Ablauf.read_action(timeout=0)` sah nie nach dem echten Pad,
  eine Taste brach in der Anleitung also nicht ab. Mit `mitlesen` geht es.
- NUR OHNE TASTATUR: `_anleitung_pult()` speist in die Tastatur ein, und die
  eigenen Tasten kaemen dort als echte zurueck. Mit Tastatur bleibt es deshalb,
  wie es war.
- Unter dem Dragend-OSD macht `vorfuehr.py` seit Test 23 dasselbe. Beides
  zusammen vertraegt sich.
- DRITTER FUND, im selben Lauf: alle acht Gruppen des Systemmenues wurden
  uebersprungen. Rund 70 s nach dem Start kommt der RA-Erfolgsjaeger dazu,
  "System" rueckt eine Stelle weiter, und `_kat` kannte nur den alten Platz.
  `_nachruecken()` nimmt vor jedem Schritt und am Ende alle gemerkten Plaetze
  mit: erst am Knoten selbst, sonst an `_category_match_key()`.
- PRUEFUNG: `test_vorfuehrung_anleitung_466.py`,
  `test_vorfuehrung_plaetze_466.py`.

## Nachtrag Build 467: das Dragend-OSD als Beta

- NEU im Repo `dragend_osd/`: das Paket, wie es auf der Karte liegt, dazu
  `Scripts/` mit seinen sechs Skripten. Sie liegen NICHT unter `Scripts/` im
  Repo: von dort kopiert jeder Installer alles, auch der alte, der beim ersten
  Update noch laeuft.
- NEU `fe/osd_paket.py`: `frage`, `anwenden`, `verwalten`, `entfernen`. Die
  Installer rufen es aus dem NEUEN Paket, je Aufruf mit `|| true`.
- `osd_wahl` im Frontend-Ordner: "skript" heisst nicht wieder fragen, "osd" ist
  ein Auftrag und nach dem Einrichten weg. Ob das OSD da ist, sagt nur der
  Ordner. Wer ihn von Hand loescht, bekommt es nicht ungefragt zurueck.
- KOPIEREN: erst alles nach `dragend_osd/neu`, vergleichen, `starter --probe`
  und `ld-linux --list` fuer das Hauptprogramm, dann umbenennen. Schalter und
  Messwerte im Ordner bleiben.
- FASSUNG: `version.txt` nennt Beta und Basis (`$VER` im Hauptprogramm). Bei
  einer neuen Fassung auch die Fusszeile in Hauptprogramm und Patch, die
  Kopfzeile von `LIESMICH.txt` und `README.txt`. Der Test vergleicht alles.
- `.gitattributes`: `*.rbf`, `*.so`, `MiSTer` und `starter` sind binaer,
  `*.patch` bleibt Byte fuer Byte.
- PRUEFUNG: `test_osd_beta_467.py`, mit `kurz` ohne den Offline-Installer.

## Nachtrag Build 468: das Systemmenue neu geordnet

- NEU `fe/menue_ordnung.py`, die einzige Stelle, an der steht, wohin ein Punkt
  gehoert: `GRUPPEN` mit je (Schluessel, Punkte, Punkte unter "Erweitert"),
  dazu `DIREKT` fuer die drei Zeilen ohne Ordner. `fe/menu.py` baut nur noch
  eine flache Liste `eintraege`. Wer einen neuen Punkt dort eintraegt und die
  Ordnung vergisst, findet ihn in "Sicherung & Hilfe" (`AUFFANG`), und
  `test_menue_468.py` wird rot.
- HOECHSTENS ZWOELF ZEILEN je Gruppe und Unterordner. Der Test zaehlt alle
  zugeordneten Punkte, auch die, die nur manchmal erscheinen.
- "EINSTELLUNG SUCHEN" ist ein Ordner mit `{"suche": True}`, in dem jeder Punkt
  noch einmal steht, mit der Gruppe dahinter. Wer den Baum durchlaeuft und
  zaehlt oder auflistet, muss ihn auslassen (`fe/show.py`, `fe/scan.py`,
  `fe/vorfuehrung.py`, `tools/liste_erzeugen.py`).
- Der Suchtext liegt in `such_text`, wie bei den Spielen. Das Ergebnis merkt
  sich `_einst_merk` als LISTE: Ein Tupel wuerde das Dragend-OSD bei jeder
  Aenderung an den Roehrenprozess schicken.
- `ordnung.einordnen()` benutzt auch das Dragend-OSD fuer seine Zeilen.
- MENUEWEGE stehen an sehr vielen Stellen in Texten, Handbuechern und
  PDF-Quellen. `test_menue_468.py` sucht nach den alten Gruppennamen.
- PRUEFUNG: `test_menue_468.py`.

## Nachtrag Build 469: eigene Tasten und Einstellungen je Spiel

- NEU `fe/eigen.py`. Der Trick steht im Kopf: `<setname same_dir="1">` in der
  Startdatei. MiSTer fuehrt Einstellungen und Tasten unter diesem Namen,
  Spieleordner und Spielstaende bleiben beim Core.
- EINGEHAENGT nur in `write_mgl()`, nach der RA-Umgehung und nach den
  Sonderfaellen der Computer. Wer eine Startdatei anders schreibt, muss
  `setname_fuer()` selbst rufen.
- `merken=False` fuer Vorfuehrung und Attract-Modus: Sie legen nichts an.
- DER NAME hoechstens 31 Zeichen (`core_name[32]`), nur Buchstaben, Ziffern,
  `_` und `-`. Beim RA-Core muss er mit `RA_` beginnen, sonst greift
  `[RA_*]` in der `MiSTer.ini` nicht.
- `config/inputs/*.map` wird nie geschrieben, Tasten beginnen deshalb mit der
  Grundbelegung.
- `test_kontextmenue.py`: Eine neue Attrappe braucht `_eigen_moeglich()`.
- PRUEFUNG: `test_eigen_469.py`.

## Nachtrag Build 470: sofort weiterspielen

- NEU `fe/stelle.py`. `write_mgl()` meldet Spiel und Core
  (`start_holen()`), `run_core()` haelt daraus eine `Sitzung`: vor dem Start
  anlegen, nach dem Start laden, VOR `launch_core(MENU_RBF)` merken, im Menue
  den Spielstand vergleichen.
- TASTEN ueber die virtuelle Tastatur (`akkord()`): Alt+F4 speichert Platz 4,
  F4 laedt ihn. Sie entsteht vor dem Start des Spiels.
- PLATZ 4 nur, wenn er leer oder von uns ist. Erkannt am Inhalt
  (`abdruck()`), nicht an der Uhrzeit.
- DAS BILD aus dem Speicher des Scalers (0x20000000, nur lesen). Dieselbe
  Quelle sagt nach F4, ob das Laden geklappt hat (`signatur()`).
- SCHWARZES BILD nach der Pad-Kombination heisst "das Spiel hat sich neu
  gestartet": nichts merken, die alte Stelle behalten, einmal erklaeren.
- `cover_quelle()` liefert unter "Weiterspielen" das Bild der Stelle. Der
  Roehrenprozess des OSD liest dafuer dieselbe Datei.
- NEUER CORE: `KERNE` ergaenzen, vorher am Geraet pruefen, dass das Bild nach
  dem Laden wirklich weiterlaeuft (Virtual Boy bleibt schwarz).
- `_harness.py` haelt `time.monotonic()` an; `test_stelle_470.py` braucht eine
  laufende Uhr und stellt sie zurueck.
- PRUEFUNG: `test_stelle_470.py`.

## Nachtrag Build 471: Dragend-Town am PC

- NEU `pc_tools/dragend_town_pc.py`, dazu `starten_town.bat` und
  `bauen_town.bat`. Am MiSTer und am Bot aendert sich nichts.
- ES LIEST NUR `/api/tafel` und `/api/verlauf`. Nie `/api/hallo` rufen: Das
  schreibt in den Discord-Kanal.
- NACH EINEM ABGELEHNTEN SCHLUESSEL fragt es nicht weiter. Der Bot sperrt
  nach zehn Fehlversuchen die Adresse, und zu Hause teilt der PC sie mit dem
  MiSTer.
- UMLEITUNGEN folgt es nicht, sonst ginge der Schluessel mit.
- PRUEFUNG: `test_town_pc.py`.

## Nachtrag Build 471: Version 5.5

- Am Programm aendert sich nur die Nummer. Stellen: `VERSION`,
  `frontend/VERSION`, `fe/update_check.py`, Kopf von `frontend.py`,
  `tools/bilder_en.py`, beide READMEs, beide Changelogs, die Quellen der
  Anleitungen und `docs/RELEASE_v5.5.md`.
- DAS CHANGELOG bekommt oben wieder einen leeren Abschnitt "Nach v5.5";
  `test_release_links.py` prueft das und zeigt auf den neuen Release-Text.
- `screenshots_bauen.py` erzeugt jetzt auch das Systemmenue
  (`preview_20_systemmenue.png`).

## Nachtrag Build 472: Spiegel weg, Miniaturen in einem Durchgang

- DER BILDSCHIRMSPIEGEL IST WEG: `stream_mirror.html`, `/mirror`,
  `/screen.png`, der Menuepunkt `screen_mirror` und `flip_event`.
  `dragend_osd/zweitbild.py` legt `flip_event` weiter an, damit das Paket auch
  mit einem aelteren Dragend laeuft. Stream-Overlay und OBS-Szenenwechsel
  bleiben. Beim Hochladen: `git rm frontend/stream_mirror.html`.
- MINIATUREN UNTER DEM OSD (`dragend_osd/miniaturen_zwei.py`): Dragends
  Prozess rechnet die Liste von vorn, der des OSD dieselbe von hinten, je Cover
  erst HDMI und daraus die Roehre. Abgesprochen wird nichts: Was der andere
  hat, liegt im Zwischenspeicher und gilt als "treffer".
- FUER HDMI IMMER AUS DEM ORIGINAL (`wie_hdmi()`), sonst saehe eine Kachel
  anders aus als sonst. Der Test vergleicht Byte fuer Byte.
- `grosser_schirm()` ist nur ein Stellvertreter ohne Bildpuffer. Er entsteht in
  der Abspaltung, bevor `einrichten()` auf den kleinen Bildschirm umstellt.
- ANHALTEN: haengt sich an `miniaturen_hg.anhalten()` und `weiter()`. Wer dort
  etwas umbaut, prueft `test_miniaturen_zusammen_472.py`, Test 5.
- SCHALTER: `dragend_osd/miniaturen_getrennt` stellt das alte Verhalten her.
- PRUEFUNG: `test_miniaturen_zusammen_472.py`, `test_spiegel_weg_472.py`.
- TEXTSEITEN FEHLTEN AUF DER ROEHRE: Das OSD liest die Angaben einer Seite ab,
  wenn sie fertig gemalt ist (`BLATT` in `zweitbild.py`). `_textseite()` hatte
  `zeilen` da schon durch die umbrochenen ersetzt, und der Roehrenprozess brach
  ab ("list" hat kein split). Eine Methode aus `BLATT` darf ihre Angaben nicht
  ueberschreiben: `test_blatt_roehre_472.py`.
- COVER SUCHEN: `cover_ziele()` fragt je Spiel einmal nach dem Cover statt je
  Groesse. `miniaturen_hg_starten()` und `miniaturen_zwei.sammeln()` nutzen es.
- NUR_DA: Einen Pfad nennt Dragend auch fuer Spiele, deren Cover es nicht gibt.
  Mit `cover_ziele(..., True)` fallen sie schon beim Sammeln weg, statt je
  Groesse gemessen, gezaehlt und geprueft zu werden.
- NIE NACH EINER FEHLENDEN DATEI FRAGEN, WENN DER INDEX REICHT: Unter exFAT
  durchsucht das den ganzen Ordner. `cover_da()` und `cover_quelle()` fragen
  deshalb zuerst `sicher_ohne_cover()`. Am Geraet des Nutzers dauert das
  Sammeln fuer HDMI und Roehre damit 1:55 statt ueber 5:30 Minuten.
- `_cover_eintraege()`: update_all legt jede Arcade-Datei unter `_Organized`
  noch einmal nach Jahr, Hersteller und Genre ab. Gleicher Dateiname heisst
  gleiches Cover, also zaehlt jeder nur einmal.

## Nachtrag Build 472: Ladebildschirme im Stil des Systems

- `fe/ladeszene.py` spielt, `frontend/ladeszenen/<szene>_<b|r>.bin` sind die
  Bilder (b: 320x180, r: 320x240), 34 je Szene. Gezeichnet wird am PC in
  `tools/ladeszenen/szenen.js`, gepackt mit `tools/ladeszenen_bauen.py` (braucht
  Chrome). Der Aufbau der Dateien steht dort im Kopf.
- AM GERAET WIRD NUR EINGESETZT: Farbnummern XOR Bild davor, Laeufe fuer das
  Cover, `hochskalieren` aus libdragend. Die Farbtabellen fuer das Cover (C64,
  CPC, NES, Game Boy) liegen fertig im Kopf der Datei.
- Die Breite eines Covers muss durch 4 teilbar sein.
- Immer Dragends 8x8-Schrift (`schrift_aus()`), auch wenn eine andere
  eingestellt ist: Die Bilder sind dafuer gezeichnet.
- ZURUECK ZUM ALTEN BILD (`fe/ladebild.py`): Datei `ladebild_alt`, fehlende
  Bibliothek oder Bilddatei, ein Fehler, oder zweimal hintereinander unter
  8 Bildern je Sekunde.
- GEMESSEN AM MISTER, je 1,7 s, 34 Bilder sind alle: ohne OSD 31 bis 34, Vorlauf
  23 bis 82 ms. Mit OSD ohne Roehre 30 bis 34, mit Roehre 22 bis 33. Der Vorlauf
  geht vom stehenden Schlussbild ab. `zx` und `amiga` sind nur einzeln
  gemessen, nicht in Dragend: Dort gab es kein Cover dazu.
- Klang fuer DOS: `dos()` in `tools/ladebild_klaenge.py`.
- PRUEFUNG: `test_ladeszene_472.py`, `test_ladebild.py` (alte Bilder).

## Nachtrag Build 472: Town-Verlauf mit Chat und Geschehen getrennt

- `reiter` 0 Chat, 1 was passiert, 2 nur Erfolge. Breit
  `_town_fenster_zeichnen()`, unter 640x400 `_town_reiter_zeichnen()` mit
  denselben Angaben. Unter dem OSD leitet `blatt_klein` in `zweitbild.py` das
  erste auf das zweite um.
- `_town_geschehen()` buendelt Erfolge: gleiche Person, gleiches Spiel, nichts
  anderes von ihr dazwischen. Der Verlauf selbst bleibt unveraendert.
- Im Chat steht das Neueste unten, im Geschehen oben.
- PRUEFUNG: `test_town_bild.py`, Test 7b, `test_blatt_roehre_472.py`.

## Nachtrag Build 473: Tasten-Anzeige, Timer, Todeszaehler, Chat-Abstimmung

- `fe/streamer.py` haengt am Stream-Overlay und tut ohne es nichts. Alles ab
  Werk aus. `run_core()` meldet Beginn und Ende eines Spiels, die Vorfuehrung nie.
- TASTEN LESEN TROTZ EVIOCGRAB: MiSTer nimmt die Pads fuer sich, Ereignisse
  kommen dann nicht mehr an. Den Stand gibt der Kernel trotzdem heraus
  (EVIOCGKEY, EVIOCGABS). 60-mal je Sekunde, eigener Faden, eigene Dateigriffe.
  Gemessen: 3,2 % eines Kerns, 1 bis 18 ms bis zur Meldung.
- `config/inputs/*.map` NUR LESEN. v4: 38 Werte zu 32 Bit, v3: 32. Stellen 0 bis 3
  rechts, links, runter, hoch, ab 4 die Tasten in der Reihenfolge von „J1“ des
  Cores. Je Wert zwei Codes zu 16 Bit, ab 0x300 eine Achse.
- `_zock_wahl` ist ein Tupel aus Paaren, kein dict: Nur das bekommt die Roehre.
  Die Kopie dort zeichnet nur, entscheidet nie (`lauf.pid`).
- `StreamServer.senden()` merkt sich den letzten Stand fuer neue Browser. Was
  weiterlaeuft (Timer), steht in `frisch` und wird neu gefragt.
- `/steuern` nimmt Knoepfe nur mit JSON-Kopf an, damit keine fremde Webseite sie
  druecken kann.
- PRUEFUNG: `test_streamer_473.py`.

## Nachtrag Build 473: leiser, Dialogtext, Beenden

- `LEISER` in `fe/audio.py`: Faktor je Klang, gilt fuer MP3 und Ersatzklang.
- `_wizard_choice()` rueckt Text und Auswahl zusammen, wenn die Erklaerung sonst
  nicht passt. Mit Platz sieht der Dialog aus wie bisher.
- `_abschied_nebenher()`: Der Town-Bot wird in einem Faden verabschiedet, gewartet
  wird erst ganz am Ende und hoechstens 2 s.
- PRUEFUNG: `test_kleinigkeiten_473.py`, `test_beenden.py`, `test_town.py`.

## Nachtrag Dragend PC 1.6: SD-Karte und neue Fassungen

- `pc_tools/dragend_pc_karte.py` macht eine NEUinstallation auf der Karte: nur
  Kopieren und eine Zeile in `linux/user-startup.sh`. Am MiSTer laeuft nichts.
- `REGELN` und `EINZELN` sind die Kopierregeln von
  `Scripts/Frontend_Install_Offline.sh`. AENDERT SICH DORT ETWAS, HIER AUCH: Der
  Test laesst den echten Installer laufen und vergleicht Datei fuer Datei.
- Ein vorhandenes Dragend wird nie angefasst. Solange
  `frontend/pc_einrichtung_laeuft` liegt, ist die Karte unfertig. Die Startzeile
  kommt zuletzt.
- HDMI oder Roehre fragt die Seite bewusst nicht, wie die Einrichtung am MiSTer.
- `dragend_pc_update.py` nennt nur Releases mit fertiger EXE.
- PRUEFUNG: `test_dragend_pc_karte.py`, einzelne Teile mit `... 2 8`. Die
  Oberflaeche braucht customtkinter, der Pfad zu so einem Python steht in
  `DRAGEND_PY_TK`.

## Nachtrag Dragend PC 1.7: Miniaturen auf der Karte, Sicherung

1.6 wurde nie veroeffentlicht, 1.7 enthaelt alles daraus.

- `pc_tools/dragend_pc_mister.py` laesst DRAGENDS EIGENEN CODE am PC laufen, in
  einem eigenen Prozess: `/media/fat` ist die Karte, geschrieben wird in einen
  Ordner am PC, der Bildschirm ist ein bytearray. Nichts von der Listen- oder
  Kastenrechnung ist nachgebaut. Aendert Dragend daran etwas, stimmt es hier
  von selbst. Neue Felder in `Framebuffer.__init__` muessen aber auch in
  `bildschirm()`.
- Der Code kommt aus dem Paket von GitHub, nie von der Karte. Auch Dragends
  Pickle-Dateien der Karte bleiben verdeckt (`verdeckt()`), eine praeparierte
  wuerde beim Lesen Code ausfuehren. Paket und Karte muessen denselben Build
  haben.
- Gerechnet wird nur fuer 1080p, die Auswahl flog auf Wunsch des Nutzers raus.
- In der EXE gibt es nur Module, die jemand nennt: `module_vorladen()`. Braucht
  Dragend ein neues, wird der Test rot.
- ZEITEN: Die Aenderungszeit des Covers steckt im Namen der Miniatur. Auf exFAT
  schrieb das aeltere Linux des MiSTer keine Zeitzone dazu, Linux liest solche
  Zeiten als UTC, Windows als Ortszeit. Erkannt an glatten geraden Sekunden in
  Aenderungs- UND Anlegezeit (`ohne_zone()`, gemessen an 88.800 Dateien einer
  Karte). Liegen schon Miniaturen vom MiSTer da, prueft `eichen()` daran, welcher
  Versatz stimmt. DASS WINDOWS SO RECHNET, IST AM ECHTEN KARTENLESER NOCH NICHT
  NACHGEMESSEN. Stimmt es nicht, rechnet der MiSTer diese Miniaturen neu, kaputt
  geht nichts.
- Sicherung: `dragend_pc_sicherung.py` benutzt `frontend/fe/sicherung.py` und
  liest zusaetzlich `DRAUSSEN` aus dem Dragend der Karte. Neue Dateien mit
  Zugangsdaten gehoeren dort hinein. Zurueck kommen nur fehlende Spielstaende.
- PRUEFUNG: `test_dragend_pc_kartenmini.py`, einzelne Teile mit `... 2 8`.
  Braucht Pillow, die Oberflaeche dazu `DRAGEND_PY_TK`.

## Nachtrag Build 474: nur noch volle Aufloesung

- "Menue-Aufloesung: voll / halb / viertel" ist raus (Wunsch des Nutzers).
  `cycle_fb_size()` und `fb_size_label_key()` gibt es nicht mehr.
- `fb_size` bleibt als Aktion: Steht 2 oder 4 in der MiSTer.ini, zeigt das Menue
  auf HDMI genau einen Punkt, der den Wert herausnimmt (`FB_SIZE_KLEINER` in
  `fe/settings.py`). Von selbst aendert Dragend die Datei nicht.
- PRUEFUNG: `test_fb_size.py`.

## Nachtrag Build 475: Update-Hinweis nur noch fuer neuere Builds

- `build_ist_neu()` in `fe/update_check.py` vergleicht die Nummer am Ende der
  `build_id` mit der eigenen. Vorher zaehlte nur `notified_build_id`: Lag auf dem
  Geraet schon 474 und auf GitHub noch 473, bot Dragend 473 an, und „Jetzt“ haette
  den aelteren Build eingespielt. Wer frisch installiert hatte, bekam den eigenen
  angeboten.
- Fehlt auf einer Seite die Nummer, gilt jede andere Kennung als neu, wie frueher.
- Das Protokoll nennt jetzt auch den eigenen Build.
- PRUEFUNG: `test_update_check.py`, Test 4 und 5.

## Nachtrag Dragend PC 1.8: kleinere Miniaturen, beschaedigte Farbprofile

- Auf der SD-Karte schreibt das PC-Programm grosse Miniaturen als `JPG1`, nach
  derselben Regel wie `_thumb_cache_put()` (ab 64 KB, Guete 97, 4:4:4, nur wenn
  es die Haelfte spart): `miniatur_packen()` in `dragend_kern.py`. Gemessen am
  MiSTer, 60 echte Miniaturen, kalt von der Karte, viermal im Wechsel: 139 statt
  344 KB, lesen und auspacken 28,8 bis 32,6 statt 41,4 bis 43,2 ms.
- Ob die Gegenstelle JPEG annimmt, sagt ihr Stand (`miniaturen()`, Feld
  `jpeg`): die Karte immer, der MiSTer uebers Netz ab Build 476. Fehlt die
  Angabe, kommt `ART1` wie frueher.
- Das vierte Byte einer verkleinerten Miniatur ist immer 0. Es sagt nichts ueber
  Durchsichtigkeit.

- Am ersten echten Kartenlauf gefunden: 2 von 900 Covern aus der Quelle tragen
  ein Farbprofil (`iCCP`) mit falscher Pruefsumme. Pillow lehnt dann das ganze
  Bild ab. `bild_oeffnen()` in `dragend_kern.py` versucht es bei einem PNG ein
  zweites Mal ohne Beiwerk (`png_ohne_beiwerk()`). Beschaedigte Bilddaten
  bleiben ein Fehler. Bewusst NICHT `ImageFile.LOAD_TRUNCATED_IMAGES`: Damit
  wuerden auch halb geladene Cover angenommen.
- Bilder im PC-Programm immer mit `bild_oeffnen()` oeffnen.
- PRUEFUNG: `test_pc_kern.py`, Test 3c, und `test_dragend_pc_cover.py`.

## Nachtrag Build 476: Miniaturen als JPEG auch uebers Netz

- `MiniaturAuftrag` in `fe/verwaltung.py` nimmt `JPG1` an und sagt es in
  `stand()` (`jpeg`, nur mit libturbojpeg). `_jpeg_pruefen()` liest erst die
  Masse aus dem Kopf (`_masse_lesen()`, der Kern von `bild_masse()`) und packt
  dann einmal ganz aus, mit derselben Bibliothek wie spaeter `fe/art.py`.
- Am MiSTer gemessen: annehmen, pruefen und ablegen 24 bis 33 ms je Miniatur,
  mit `ART1` 28 bis 35 ms.
- Der Browser rechnet weiter `ART1`, das alte Programm `dragend_miniaturen.py`
  auch. Der MiSTer stellt solche Dateien wie bisher selbst um.
- PRUEFUNG: `test_miniaturen_jpeg_476.py` (am PC liest Pillow statt der
  Bibliothek), `test_miniaturen_browser.py`.

## Nachtrag Build 477: Town ohne Discord und auf der Hauptseite

- `fe/town_anmelden.py`: `suchen()` prueft, ob unter der Adresse eine Town ab Bot
  2.4 antwortet, `anmelden()` legt den Schluessel selbst an. Bricht es dazwischen
  ab, nimmt der naechste Versuch denselben Schluessel (`_offen`).
- Die Kategorie `TOWN` haengt `_sync_town_category()` ein, sobald ein Zugang da
  ist. Sie verschiebt alles dahinter: Plaetze in `self.cats` nie merken.
- Die Bildschirmtastatur ist `name_abfragen(..., art_=)`.
- Bot 2.4: `town_sicherung.py`, `town_verwalten.py`, `linux/usb_platte.sh`,
  `linux/verwalten.sh`. Wer sich ohne Discord anmeldet, bekommt den
  Netplay-Zugang erst nach Freigabe.
- `fe/pc_zugriff.py`: Laufwerke, Bestand, Sicherung und Fehlerbericht fuer Dragend
  PC. `geheim()` muss wortgleich mit `pc_tools/dragend_pc_sicherung.py` bleiben,
  der Test vergleicht beide.
- PRUEFUNG: `test_town_ohne_discord_477.py`, `test_town_usb_477.py` (braucht
  bash), `test_town_hauptseite_477.py [Bilderordner]`, `test_pc_zugriff_477.py`.

## Nachtrag Dragend PC 1.9

- Die neuen Seiten stehen in `dragend_pc_seiten.py`, `App` erbt davon.
- `dragend_pc_town.py` laedt `fe/town.py` und `fe/town_anmelden.py` (in der EXE
  aus `fe_town`), ohne dass `fe` in `sys.modules` bleibt.
- Das Town-Fenster ist dieselbe EXE mit `--dragend-town`. Ohne
  `PYINSTALLER_RESET_ENVIRONMENT` benutzt sie den Ordner der ersten mit und
  verliert ihn, wenn die sich beendet.
- Vor dem Einrichten zaehlt `ka_vorher()` die Spielstaende. Eingerichtet wird nach
  „Sichern“ nur, wenn die Sicherung fertig und geprueft ist.
- PRUEFUNG: `test_dragend_pc_19.py`, `--teil=1` die Module, `--teil=2` die
  Oberflaeche. Gegenstellen sind die echte Verwaltung und ein echter Town-Bot
  (`_dragend_pc_19_server.py`). Unter Windows: `DRAGEND_WINSTUB`.

## Nachtrag Dragend-Server 1.1

- `dragend_server_fern.py` laeuft auf dem Server, nur Standardbibliothek. Es
  kommt bei jeder Anfrage ueber stdin mit. Neue Anfrage: eine Funktion
  `m_<name>`. Neuer Fehlergrund: auch ein Satz in `GRUND` (der Test meldet es).
- Update und Zurueckspielen setzen `leitung.zu_ende`: Reisst die Verbindung ab,
  macht der Server trotzdem fertig.
- Wo Linux ein Passwort will, geht ein Konsolenfenster auf (`KONSOLE`). Das
  Programm nimmt nie eins entgegen.
- PRUEFUNG: `test_dragend_server.py`, einzelne Teile mit `--nur=update,platte`,
  die Oberflaeche mit `--fenster[=Bilderordner]`. `_dragend_server_ssh.py` steht
  dabei an der Stelle von ssh.
- Seit 1.1 verdeckt `verdecken()` im Protokoll den Netplay-Schluessel und alles
  aus `geheimnisse()`.

## Nachtrag Build 478: Dateien, update_all und der Schalter fuer das OSD

- `fe/pc_dateien.py`: Was gesperrt ist, entscheidet nur `schloss()`, einmal fuer den
  Weg, der dasteht, und einmal fuer den Ort, zu dem er wirklich fuehrt. Geloescht
  wird nur ueber den Papierkorb von `fe/rom_loeschen.py`. Aus mit
  `frontend/pc_dateien_aus`.
- `fe/fern_update.py`: Der PC legt nur einen Auftrag hin, `next_action()` holt ihn
  ab, `update_all_lauf()` ist derselbe Weg wie im Menue. Nach 30 s verfaellt er.
  Den Text liefert `/dev/vcsu<n>`, Tasten gehen mit TIOCSTI in die sichtbare
  Konsole.
- `osd_beta` im Menue: `menue_stand()` und `umschalten()` in `fe/osd_paket.py`. Die
  Zeile `dosd_osd` des Dragend-OSD laesst `menue_ordnung.einordnen()` dafuer weg
  (`UEBERHOLT`).
- PRUEFUNG: `test_dateien_478.py` (der Teil mit den Dateien nur unter Linux, auch auf
  dem MiSTer), `test_osd_schalter_478.py`.
- Am Gerät aufgefallen: Nach Aus und wieder An fehlte der Sofortstart, weil
  `Dragend_OSD_Autostart.sh` ihn beim Ausschalten mitnimmt. `umschalten()` merkt
  ihn sich jetzt in `dragend_osd/sofort_merker`.

## Nachtrag Dragend PC 2.0

- `dragend_pc_fusion.py`: Adresse und Pruefsummen von Mr. Fusion stehen fest darin.
  Nie an einem echten Laufwerk testen: `schreiben()` nimmt jedes Ding mit
  `schreibe()` und `lies()`.
- Geschrieben wird in einem eigenen Prozess mit Administrator-Rechten
  (`--mrfusion-schreiben`), er meldet sich ueber 127.0.0.1.
- Eingaben im Datei-Fenster stehen in einer Zeile darin. Ein eigenes Fenster
  darueber brachte Tk zum Absturz.
- PRUEFUNG: `test_dragend_pc_20.py`, `test_dragend_pc_dateien.py [Bilderordner]
  [de|en]`.

## Nachtrag Build 479

- Tasten fuer update_all (`fe/fern_update.py`) kommen von der virtuellen Tastatur
  (`fe/virtuelle_tastatur.py`), nicht mehr einzeln mit TIOCSTI. Der Countdown von
  update_all liest ein Zeichen und verwirft dann den Rest (`tty.setraw` leert den
  Eingang). TIOCSTI bleibt der Notweg ohne `/dev/uinput`.
- PRUEFUNG: `test_dateien_478.py`, Teil 2.

## Nachtrag Dragend PC 2.1

- `dragend_pc_stream.py` spricht mit dem Stream-Overlay selbst (Port 8080), wie
  dessen Webseiten. Zuhoeren ueber `/events`, nur solange die Seite offen ist.
  Geschickt wird immer nur der eine geaenderte Wert. Die `obs_*`-Felder fallen
  gleich beim Lesen weg, darunter das Passwort.
- Neuer Schalter: `SCHALTER`/`WERTE` dort ergaenzen, dazu den Text `st_<name>`.
- Die Seitenleiste ist im kleinsten Fenster voll. Eine weitere Seite passt nur,
  wenn der Hinweis auf eine neue Fassung woanders hinkommt (der Test misst es).
- PRUEFUNG: `test_dragend_pc_stream.py [Bilderordner] [de|en]`, gegen den echten
  Overlay-Server.

## Nachtrag Build 480

- `fe/pc_erfolge.py`: die Listen fuer die Seite "Erfolge" in Dragend PC. Der
  Zugang zu RetroAchievements verlaesst den MiSTer nie.
- `fe/pc_lesen.py`: Spiele und ihre Anleitungen fuer Dragend PC. Es findet
  dieselben wie der Fernseher.
- `stream_server.py` gibt `obs_password` nicht mehr heraus, nur
  `obs_password_da`. Ein leeres Feld beim Speichern laesst das alte stehen.
- PDFs: "Dragend mit dem PC einrichten" ersetzt Kurzanleitung,
  Einsteiger-Anleitung und "Installation & Update". Sie und die Anleitung fuer
  OBS kommen aus `pc_anleitung_erzeugen.py` (`--pruefen` vergleicht nur). Nach
  einer neuen Version dort einmal aufrufen und die PDFs neu bauen, siehe
  docs/PDF_ERZEUGEN.md.
- `bilder_pc.py` macht die Bilder von Dragend PC mit erfundenen Daten.
- PRUEFUNG: `test_erfolge_480.py` (Nachbau der Gegenstelle in
  `_ra_nachbau.py`), `test_doku_englisch.py`.

## Nachtrag Dragend PC 2.2

- `dragend_pc_erfolge.py`: Seite "Erfolge". Icons kommen vom MiSTer, fehlende
  von RetroAchievements, gemerkt am PC.
- `dragend_pc_lesen.py`: Seite "Anleitungen & Tests". Kultboy geht nur im
  Browser auf: Die Seite weist Programme ab, und das wird nicht umgangen.
- PRUEFUNG: `test_dragend_pc_erfolge.py`, `test_dragend_pc_lesen.py`, je mit
  `[Bilderordner] [de|en]`.

## Nachtrag Dragend PC 2.3

- `dragend_pc_merken.py`: Listen je MiSTer (Adresse), Art und System als JSON neben
  den Einstellungen (`listen/`). Gueltig nur fuer denselben Build und dieselben
  Ordner. Eigene Aenderungen traegt `spiel_weg()` / `cover_da()` nach, alles andere
  vergisst die Liste (`_me_lauf()`, `me_datei()`), auch schon vor dem Lauf.
- Der MiSTer merkt sich die Spiele fuer `/api/lesen` 120 s. Wer eben erst gefragt
  hat, bekaeme alte Namen und wuerde sie behalten, deshalb gleicht `_lesen()` ab.
- PRUEFUNG: `test_dragend_pc_merken.py [Bilderordner] [de|en]`.

## Nachtrag Build 481

- `fe/snac.py` (Beta, Einstellung `snac_pad` im Stream-Overlay): Tasten eines
  SNAC-Pads aus dem Speicher des Spiels. Drei Zugaenge: Wunschliste der RA-Cores,
  direkt (N64, Saturn), Kopie (Atari 7800). Welcher Core wie, steht in `KERNE`.
- Die Wunschliste gehoert dem RA-Programm. Ist sie belegt, haengt Dragend seine
  Adressen mit Abstand dahinter und stellt nur die Anzahl hoeher. Mit Hardcore und
  Erfolgen wird nichts eingetragen: nicht lockern.
- Der NES-Core uebernimmt eine Liste nur mit neuer Nummer, dort geht es deshalb
  nicht neben RA (`NUR_LEER`).
- PRUEFUNG: `test_snac_481.py [Abschnitt ...]` mit nachgebautem Core und einem
  RA-Programm, das an jeder Zugriffsstelle dazwischenfunkt.

## Nachtrag Build 482 und Dragend PC 2.4

- `pad_eins` im Stream-Overlay: `Leser.nur_eins()` nimmt das Pad, auf dem zuletzt
  etwas Neues gedrueckt wurde. Nur der Wechsel zaehlt, nicht das Halten.
- `Herkunft` (`fe/snac.py`): Steht das SNAC-Pad einmal fest (`FEST`), bleibt es dabei.
  Ein Stick am anderen Pad zaehlt nur, solange er sich bewegt.
- Dragend PC: Neue Schalter der Seite "Streamer" gehoeren in `SCHALTER`, kamen sie
  nach Build 473 dazu, auch in `AB`. Ein aelteres Dragend sperrt sie mit Grund.
- PRUEFUNG: `test_snac_481.py 8`, `test_dragend_pc_stream.py`.

## Nachtrag Build 483

- `fe/hybride.py`: Kategorie "Hybrid & Ports" aus `_Custom Cores`,
  `_Pinedra Collection` und den Hybriden aus `_Other`. Neuer Hybrid: Dateiname ohne
  Datum in `HYBRIDE` eintragen. Gespeichert wird die Kategorie weiter als
  "Custom Cores" (`ALTER_NAME`), sonst gingen Einstellungen verloren.
- Das Abzeichen heisst weiter `CUSTOM_CORES.art`, neu ist nur das Schild:
  `PC-Tools/sysart_eigene_abzeichen.py --schild DATEI "HYBRID & PORTS"`.
- Wer Cover zaehlt oder vorbereitet, nimmt `cover_ziele(..., True)`: Einen Pfad
  bekommen auch Spiele ohne Cover.
- Overlay: `/art` nur ueber `wennRuhig()` holen, nie bei jedem Schritt.
- PRUEFUNG: `test_hybrid_483.py`. Der Teil zum Overlay braucht Chrome.

## Nachtrag Build 484 und Dragend PC 2.5

- Cover aus dem Netz holt nur `CoverQuellen`: Libretro, Webhost, GitHub. Der Block
  steht wortgleich in `frontend/mister_boxart.py` und `pc_tools/dragend_pc_cover.py`,
  Aenderungen immer in beiden.
- Die Adresse des Webhosts steht nur dort, je einmal (`COVER_HOST`).
  `test_namen_entfernt.py` laesst genau diese Zeile durch.
- Neues System auf dem Webhost: Ordner in `COVER_HOST_ORDNER` eintragen. Gelesen wird
  nur `png/`, nicht `art/` und `art_hd/`.
- Libretro steht vorn, damit der Webhost nur rund ein Viertel der Last hat.
- PRUEFUNG: `test_cover_quellen_484.py`, ohne Netz.

## Nachtrag Build 485

- Ein geaendertes Abzeichen unter altem Namen kommt bei keinem Update an: Alle
  Installer lassen vorhandene liegen. Der Weg dafuer: dasselbe Bild zusaetzlich unter
  neuem Namen mitliefern (das kopiert auch der alte Installer) und beim Start gegen
  das alte Original tauschen, erkannt an Groesse und Pruefsumme. Siehe
  `abzeichen_erneuern()` in `fe/hybride.py`.
- `CUSTOM_CORES.art` und `HYBRID_PORTS.art` muessen gleich bleiben.
- PRUEFUNG: `test_abzeichen_485.py`.

## Nachtrag Build 486

- F12 waehrend eines Skripts von Dragend oeffnet unter dem Dragend-OSD das Menue
  darueber (`dosd_taste()` im Hauptprogramm). Ein Skript, das dann auf eine Taste
  wartet, sieht aus wie ein Haenger. Fuer die Namen in `BLEIBT_VORN`
  (`fe/osd_paket.py`) fragt der Puls von `run_script()` alle halbe Sekunde "stand" und
  schickt bei "ueber" ein "zu", bei "menue" ein "bild". Ein neues Skript, das am Ende
  neu startet, dort eintragen.
- Eine Aenderung am Installer wirkt immer erst beim Update danach: Es laeuft der,
  der schon auf der Karte liegt.
- `pause_before_exit "Text" 20` geht nach 20 s von selbst weiter. Nur dort, wo nichts
  mehr zu entscheiden ist, nie nach einem Fehler.
- PRUEFUNG: `test_update_vorn_486.py`. Teil 5 (echte Leitung) laeuft nur unter Linux.

## Nachtrag Build 487

- ROM-Waechter: Systeme, deren Ordner in einem anderen Systemordner liegt (ein `/` im
  Ordnernamen in `fe/systems.py`, heute `SNES/ZELDA_MSU` und `SNES/SMW_HACKS`), gehen
  mit allen Unterordnern in den Fingerabdruck ein (`tief_lesen()` in `fe/scan.py`).
  Verglichen werden Namen, keine Zeiten. Wer so ein System mit einer grossen Sammlung
  dazunimmt, misst vorher den Start.
- Der Eintrag heisst `tief:...`, nie `__...`: Mit `__` beginnen die Schalter, und die
  prueft `_gemerktes_brauchbar()` beim Start.
- `Melder._neuer_ordner()` beobachtet jeden neu entstandenen Ordner sofort.
- `decode_png()` liefert BGRA, fertig fuer den Bildspeicher. Nie noch einmal tauschen.
- `quelle_zuletzt()` in `mister_boxart.py` steht bewusst ausserhalb von `CoverQuellen`:
  Der Block muss wortgleich zu Dragend PC bleiben.
- PRUEFUNG: `test_romwacht_487.py` (echtes inotify nur unter Linux),
  `test_cover_quellen_484.py`.

## Nachtrag Build 488

- Ein Arcade-Favorit steht in `favorites.json` als `{"label", "mra"}`, ohne `arg`. Builds
  vor 488 ueberspringen ihn und lassen ihn stehen. Wer Favoriten liest, geht ueber
  `load_favorites()` und fragt nach der Art: `"core"` mit .mra ist Arcade.
- `_favorites_set` enthaelt Kennungen, nicht nur Namen: bei Arcade den Dateinamen samt
  Endung (`kennung()` in `fe/game_state.py`). Neue Abfragen ueber `_ist_favorit(item)`.
- Die Fusszeile der Liste hat einen einzigen Schreiber, `_fusszeile_zeichnen()`. Von dort
  kommt auch die Legende (`_listenlegende_zeichnen()`). Nichts daneben schreiben.
- Was in der Legende wegfaellt, darf nicht vom markierten Eintrag abhaengen, sonst
  springen B, X und Y beim Blaettern.
- PRUEFUNG: `test_favorit_arcade_488.py`, angepasst `test_tastenlegende.py`.

## Nachtrag Build 489

- `HS.neu_einrichten()` legt auf einer neuen Karte eine `hauptseite.json` hin. Neu heisst:
  weder Einrichtung noch gespielt, Favoriten oder Spielzeit. Neue Kategorien, die vorn
  stehen sollen, gehoeren in `NEUE_REIHENFOLGE`.
- Y und L2 tauscht `_y_tausch()` in `next_action()`, nicht die Tastentabelle: Andere
  Bildschirme brauchen Y fuer sich (Town: Post), und Select + Y haengt an der Grundaktion.
  Ob die Taste vom Pad kam, sagt `InputManager.taste_am_pad`.
- Auf Englisch heisst der Zufalls-Zock "Random Pick". Wiedererkannt werden alle Namen
  ueber `alle_fassungen()`.
- PRUEFUNG: `test_wunschliste_489.py`.

## Nachtrag Build 490

- Die Handy-Seite (`fe/handy.py`, `handy.html`) ist ein Teil der Verwaltung: PIN, Heimnetz
  und Kopf prueft `Verwaltung.anfrage()` vorher. Der Browser schickt nie einen Pfad, nur
  die Kennung eines Treffers (`_merken()`).
- Gesucht wird in `self.cats`, nicht auf der Karte. Der Suchtext je System entsteht beim
  ersten Zugriff und neu, wenn das Frontend einen anderen Knoten hat.
- Gestartet wird in der Hauptschleife (`_handy_starten()`), dort steht dieselbe Reihenfolge
  wie beim Druck auf A. Kommt am Fernseher eine neue Frage vor dem Start dazu, gehoert sie
  auch in `_handy_info()` und `handy.html`.
- Beendet wird ueber `InputManager.fern_ende` (ein Zeitpunkt, gilt 40 s).
- `fe/qr.py` kann Bytes, Stufe L, bis 106 Zeichen.
- PRUEFUNG: `test_handy_490.py`, mit eigenem QR-Leser. `HANDY_BILD=<Ordner>` legt die
  Bildschirmbilder ab.

## Nachtrag Build 491

- Ein Layout-Paket ist eine Zeile in `PAKETE` (`fe/pakete.py`), dazu `paket_<Name>` in
  `fe/translations.py` und die Tabellen im Handbuch (8g-3). Es setzt nur, was es auch
  einzeln im Menue gibt.
- Beim Anprobieren wird nichts geschrieben (`_aussehen_zeigen()`), sonst kosteten
  ausprobierte HD-Ansichten spaeter Miniaturen (`ansicht_benutzt_merken()`).
- Neue Farbschemata stehen an drei Stellen: `THEMES` und die Namen in `frontend.py`, dazu
  `_VALID_THEME_NAMES` und die Namen in `fe/menu.py`.
- Auf hellem Grund zeichnet `Framebuffer.clear()` keine Randabdunkelung mehr.
- Die hervorgehobene Meldung kann seit 491 unten stehen (`_prominent_unten`) und feste
  Zeilen haben (`\n`).
- PRUEFUNG: `test_pakete_491.py`. `PAKETE_BILD=<Ordner>` legt die Bildschirmbilder ab.

## Nachtrag Build 492

- Die einfache Ansicht steht in `EINFACH` (`fe/menue_ordnung.py`), ihre Ordner mit
  Erklaerung in `EINFACH` (`fe/system_texte.py`) und in `GRUPPEN` (`fe/system_texte_en.py`).
  Die Punkte hat Dragrem abgenickt. Ein neuer Menuepunkt kommt nur in `GRUPPEN`.
- Der volle Baum steckt unter `"voll"` im Knoten. `einordnen()` fuellt erst ihn und daraus
  die einfache Ansicht, deshalb geht es auch mit den Zeilen des Dragend-OSD.
- Nennt ein neuer Text in `fe/translations.py` einen Weg (`System -> ...`), gehoert er in
  `WEGE`. Umgestellt werden die Texte einmal beim Umschalten, `t()` bleibt gleich schnell.
- Die Vorfuehrung zeigt immer die volle Ansicht (`_menue_voll`).
- PRUEFUNG: `test_einfach_492.py`. `EINFACH_BILD=<Ordner>` legt die Bildschirmbilder ab.

## Nachtrag Build 493

- `fe/skripte.py` raeumt acht selten gebrauchte Skripte beim Start von `Scripts/` nach
  `frontend/skripte/`. Im Repo bleiben sie unter `Scripts/`: Alte Installer, der Befehl mit
  `curl` und Dragend PC brauchen sie dort. Jedes Update kopiert sie wieder hin, der naechste
  Start raeumt sie wieder weg.
- Ein neues Skript, das niemand im MiSTer-Menue braucht, gehoert in `WEG`, mit einem Stueck
  Text, an dem Dragend es als eigenes erkennt. Aufrufe immer ueber `run_script()`.
- Die Sicherung vor dem Update (`fe/rueckfall.py`) nimmt sie als `Scripts/...` mit, damit
  auch eine aeltere Fassung sie nach dem Zurueckholen findet.
- Abschalten: die Datei `frontend/skripte_alle`.
- Dragend PC 2.6: "Karte pruefen" sucht die Skripte an beiden Orten. 2.5 meldet sie als
  fehlend.
- Die Kurzanleitung steht in `KURZ` (`tools/pc_anleitung_erzeugen.py`). Sie hat
  genau zwei Seiten. Was zu lang wird, ist unten abgeschnitten: nach jeder Aenderung ansehen.
  `@T:name@` setzt einen Menuepunkt ein, wie Dragend ihn nennt.
- PRUEFUNG: `test_skripte_493.py`.

## Nachtrag Build 494

- "Erfolge" im Kontextmenue gibt nur die vorhandene Aktion `ra_showcase` zurueck. Menue, F6
  und Select + X landen alle in `erfolge_zeigen()`.
- Die GameID kommt aus der Fortschrittsliste, dann aus dem Katalog der Konsole auf der Karte,
  und erst dann aus dem Netz. `ra_im_katalog()` fragt nie im Netz: True, False oder None
  (das kann erst ein neuer Katalog sagen).
- Titel vergleicht `_ra_suchen()`: erst genau wie bisher, dann ohne Artikel, "and" und
  Wortgrenzen. Untertitel werden weiter nicht geraten.
- Neo Geo steht bei RA unter Arcade (`_katalog_von()`). Der alte Eintrag `NEOGEO` in
  `ra_spielnummern.json` stammt vom Neo Geo Pocket und wird nicht mehr gelesen.
- Icons laedt `BADGES.holen()` ueber eine stehende Verbindung in drei Faeden. Am MiSTer
  gemessen: 33 statt 250 ms je Icon.
- PRUEFUNG: `test_erfolge_494.py`.

## Nachtrag Build 495

- `/tmp/frontend.lock` ist Dragends Lebenszeichen. Das Hauptprogramm des Dragend-OSD liest
  daran ab, ob Dragend laeuft. Fehlt die Datei, holt es in der ersten Minute nach dem Start
  sein Menue nach vorn und schaltet auf tty1, dort steht die Anmeldung. Also nie loeschen,
  solange Dragend laeuft.
- Die vier Skripte `Frontend_Install*.sh` und `Frontend_Update.sh` merken sich dafuer in
  `AUS_DRAGEND`, ob Dragend sie gestartet hat.
- `skript_vorn()` (`fe/osd_paket.py`) holt nach dem Bild auch die Konsole des Skripts nach
  vorn, `lebenszeichen()` legt eine fehlende Sperrdatei wieder an.
- Beim ersten Update laeuft noch der alte Installer. Deshalb ruft das neue `osd_paket.py`
  zuerst `aufrufer_retten()`.
- Neue Anleitung "Netplay fuer Mitspieler", zwei Quellen mit gleichem Aufbau.
  `test_doku_englisch.py` vergleicht sie.
- PRUEFUNG: `test_update_login_495.py`. Er baut das Hauptprogramm nach und zeigt zuerst den
  alten Fehler.

## Nachtrag Build 496

- Nintendo DS steht in `OPTIONAL_GAME_SYSTEMS`, also nur mit Core. Die alte Fassung
  (NDS4MiSTer) und die offizielle (MiSTer-devel/NDS_MiSTer) laden gleich: `FS1,NDS`, Typ f,
  Index 1.
- Das Spiel liegt ab 0x22E00000 im Speicher, also ueber dem Roehrenbild des Dragend-OSD
  (0x23800000). Waehrend eines Spiels darf deshalb nichts in den Bildspeicher.
- Ein neues System braucht Eintraege in: `fe/systems.py` (zweimal), `fe/ladebild.py`,
  `fe/ladeszene.py`, `fe/rom_orte.py`, `fe/problemloeser.py`, `fe/streamer.py`, `fe/snac.py`,
  `SYSTEM_ACCENT` in `frontend.py`, `PC-Tools/boxart_fetch.py`, dazu zwei Bilder. Dragend PC
  liest die Systeme vom MiSTer.
- `PC-Tools/sysart_geraet.py` (neu) macht aus einem freigestellten PNG beide Bilder: das Foto
  und das runde Abzeichen in Pixeln. Das Foto des DS kam vom Nutzer.
- Auf dem Webhost gibt es noch keinen Ordner fuer DS-Cover. Kommt einer dazu, gehoert er in
  `COVER_HOST_ORDNER` (zwei Dateien).
- Nicht dabei: Erfolge (kein RA-Core), Sofort weiterspielen (am Geraet noch nicht geprueft),
  Anspielen im Attract-Modus.
- F10 auf der Hauptseite schreibt die Ansicht in `ansicht_haupt`, `_ansicht_haupt` bleibt
  daneben stehen (so erfaehrt es der Roehrenprozess). Das Systemmenue wird erst beim
  Hineingehen neu gebaut (`_system_alt`). Schreiben kostet am Geraet rund 19 ms.
- PRUEFUNG: `test_nds_496.py`, `test_ansicht_merken_496.py`.

## Nachtrag Build 497

- Sofort weiterspielen fuer den Nintendo DS (`fe/stelle.py`): nur der offizielle Core hat vier
  Plaetze (F1 bis F4), `AB_FASSUNG` schliesst aeltere am Datum im Dateinamen aus. NDS4MiSTer
  speicherte am Geraet auf Alt+F4 nichts, es kennt nur F1. Der Kopf des Savestates ist der
  uebliche (Zaehler, Worte), `heil()` passt unveraendert.
- Der Core nimmt eine Taste erst an, wenn das ROM ganz im Speicher ist: `fruehestens()` rechnet
  die Groesse ein (`LADEN_MB`). Zum Speichern gilt `frist()`. Am Geraet gemessen mit 32 MB ROM:
  Speichern 3,1 s, Laden rund 1 s, nach dem Neustart angenommen ab 4,7 bis 6,0 s.
- Tastenlegende: `_listenlegende()` liefert (Text, Breite des Blocks, mittig?). Der Block rechnet
  mit dem laengsten Text der Liste, sonst wanderte er beim Blaettern. Ob es in der Liste
  Favoriten geben kann, steht in `_legende_merk`.
- Der Songtitel laeuft so breit, wie er zu sehen ist (`_titel_zeichen()`), nicht mehr fest mit 24
  Zeichen. Wird das Fenster breiter, steht der Versatz schon am Ende: `_track_marquee_tick()`
  faengt dann neu an.
- Aus "Einfache Ansicht" wurde "Weniger Einstellungen zeigen" (englisch "Show fewer settings").
  Der alte Name steht in `STICHWORTE`, die Suche findet ihn weiter.
- PRUEFUNG: `test_ds_leiste_497.py`.

## Nachtrag Build 499

- Menue auf X: Die Kacheln bekommen ihr Bild aus `fe/symbole.py` (12 x 12 Punkte) und ihren
  kurzen Namen aus `kachel_<aktion>` in `fe/translations.py`. Eine neue Aktion braucht beides,
  der Test meldet sie sonst. `menue_liste` bringt die alten Listen zurueck.
- `_menue_kacheln_zeichnen()` und `_erfolge_raster_zeichnen()` stehen in `BLATT`
  (`dragend_osd/zweitbild.py`): Sie malen nur nach ihren Angaben und aendern sie nicht.
- `fe/glas.py`: Mit eigenem Hintergrundbild sind Flaechen in `C_PANEL` durchsichtig und Schrift
  auf `C_BG` oder `C_PANEL` hat keinen Kasten. Wer eine andere Farbe nimmt, zeichnet deckend.
  Eine Karte mit `aussparen` laesst das Rechteck stehen, `draw_art_panel()` verlaesst sich darauf.
- Text aus vielen kleinen Rechtecken geht an `auftraege_ausfuehren()` mit `breit + 1`: Dann
  plant C nicht, sondern zeichnet der Reihe nach, 0,33 statt 1,1 ms je Zeile.
- `sysart/eckig/` macht `PC-Tools/sysart_quadrat.py`. Nach jedem neuen oder geaenderten Abzeichen
  oder Geraetefoto aufrufen: `groessen.json` erkennt daran die eigenen Bilder der Nutzer, und
  `umrisse.bin` haelt fest, wo im Foto das Geraet ist. Der Ordner liegt in `sysart/`, weil der
  alte Installer, der beim Update noch laeuft, nur vorhandene Ordner kopiert, aber samt Inhalt.
- `fe/mini_neu.py`: Miniaturen fuer ein paar Spiele auf Wunsch von Dragend PC, in den Pausen der
  Hauptschleife. Der grosse Auftrag bleibt davon unberuehrt.
- PC: Der Text des Release steht in `pc_tools/RELEASE.md`. Auswahllisten immer mit
  `dragend_pc_auswahl.py`, die von CustomTkinter kennen kein Mausrad.
- PRUEFUNG: `test_oberflaeche_499.py`, `test_mini_neu_499.py`. Den ersten auch am MiSTer laufen
  lassen (`breite=320` und so weiter): Nur dort ist die C-Bibliothek dabei. Der Fehler mit der
  Aussparung war am PC nicht zu sehen.

## Nachtrag Build 498

- `fe/pc_docs.py` legt Cover, Screenshots, Titelbilder und Anleitungen nach `/media/fat/docs`,
  die einzige Stelle, die dort schreibt. Der Nutzer hat genau das erlaubt: nur Fehlendes.
  Nie ueberschreiben, loeschen oder umbenennen, und nur diese vier Arten.
- Geladen wird am PC (`pc_tools/dragend_pc_laden.py`). Die Tabelle `QUELLEN` nennt je System die
  Sammlungen. Die Listen liegen im Zweig `db`, die Bilder in `media-box2d`, `media-snap` und
  `media-title`, die PDFs bei archive.org.
- Zuordnung: Name des ROM-Satzes, genauer Name, Vergleichsname, zuletzt `index.tsv` der
  Sammlung. `vergleichsname()` muss dasselbe liefern wie `fe/namensindex.py`. Findet Dragend
  das Bild unter dem Namen der Sammlung nicht, heisst die Datei wie das Spiel.
- Am Ende eines Laufs kommt einmal `/api/docs_ende`, erst dann liest Dragend neu.
- `ZUSATZ` in `fe/anleitung.py`: Die Anleitungen der CD-Systeme liegen beim Nachbarn.
- PRUEFUNG: `test_dragend_pc_laden.py` mit nachgebauten Sammlungen, ohne Netz.

## Nachtrag Build 500

- Cover-Quellen: `CoverQuellen.cover()` fragt Webhost, Libretro, GitHub, in dieser Folge. Der
  Block zwischen den Marken "Webhost" steht wortgleich in `frontend/mister_boxart.py` und
  `pc_tools/dragend_pc_cover.py`. Arcade, DOS und Nintendo DS hat der Webhost nicht.
- Nach einem Skript, das Cover bringt: `_cover_nach_skript()` am Ende von `run_script()`. Der
  Index merkt sich auch fehlende Ordner, ohne das Vergessen blieb ein neuer Ordner (NDS) bis zum
  Neustart unsichtbar.
- Markierung: Farben nur ueber `_markier_farben(akzent)`. Bei Schimmer AUS zeichnet der Aufrufer
  den Strich in der Systemfarbe dazu. Der leichte Zeichenweg (`_draw_dynamic_*`) und der volle
  muessen dasselbe Bild liefern.
- Dragend PC: `CoverHolen` in `dragend_pc_arbeit.py` ist der Komplettlauf fuer ein System oder
  alle, danach `NeuMiniLauf` nur fuer das Neue. Einen grossen Auftrag schreibt er nicht.
- Linux: `dragend_pc_linux.py` (fremde Programme nur mit `umgebung()` starten), `bauen_linux.sh` und der zweite Auftrag in
  `.github/workflows/dragend_pc.yml`. Ein neues Modul gehoert in `bauen_pc.bat`, `bauen_linux.sh`
  und den Workflow, der Test vergleicht alle drei. Auf Dragrems PC gibt es kein Linux: Geprueft
  ist dort nur, was sich nachspielen laesst, den Rest macht der Auftrag auf GitHub.
- PRUEFUNG: `test_cover_nach_skript_500.py`, `test_markierung_500.py`,
  `test_dragend_pc_holen.py`, `test_dragend_pc_linux.py`, `test_mini_neu_499.py` (Test 5b).
