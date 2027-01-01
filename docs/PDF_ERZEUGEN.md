# Die PDFs neu erzeugen

Zwanzig PDFs, zehn Anleitungen in zwei Sprachen. Jede hat eine HTML-Quelle im
selben Ordner. **Änderungen gehören in die Quelle, nicht in die PDF.**

## Die Anleitung für den Anfang und OBS (seit Build 480)

| PDF | Quelle, erzeugt | Inhalt |
|---|---|---|
| `Dragend_Kurzanleitung.pdf` | `kurzanleitung_source.html` | das Nötigste auf genau zwei Seiten (seit Build 493) |
| `Dragend_Quick_Guide_EN.pdf` | `quick_guide_source_en.html` | dasselbe auf Englisch |
| `Dragend_mit_dem_PC.pdf` | `dragend_mit_dem_pc_source.html` | von der leeren SD-Karte bis zum fertigen MiSTer |
| `Dragend_with_the_PC_EN.pdf` | `dragend_with_the_pc_source_en.html` | dasselbe auf Englisch |
| `Dragend_OBS_Einrichtung_DE.pdf` | `obs_source.html` | Stream-Overlay und Szenenwechsel |
| `Dragend_OBS_Setup_EN.pdf` | `obs_source_en.html` | dasselbe auf Englisch |

Alle sechs kommen aus `tools/pc_anleitung_erzeugen.py`. Dort steht jeder Satz
deutsch und englisch nebeneinander, die Versionen holt es sich selbst.
`tools/test_doku_englisch.py` merkt, wenn die HTML-Dateien nicht dazu passen.

```bash
python3 tools/pc_anleitung_erzeugen.py       # -> sechs HTML-Dateien

CHROME=chromium   # oder der Pfad zu deinem Chromium/Chrome
for p in kurzanleitung_source:Dragend_Kurzanleitung \
         quick_guide_source_en:Dragend_Quick_Guide_EN \
         dragend_mit_dem_pc_source:Dragend_mit_dem_PC \
         dragend_with_the_pc_source_en:Dragend_with_the_PC_EN \
         obs_source:Dragend_OBS_Einrichtung_DE \
         obs_source_en:Dragend_OBS_Setup_EN \
         snes_tracker_source:Einrichtung_SNES_Tracker_SMW_Hacks \
         secret_codes_source:Geheimcodes_Hinweise; do
  "$CHROME" --headless --disable-gpu --no-sandbox --no-pdf-header-footer \
      --print-to-pdf="docs/${p##*:}.pdf" "file://$PWD/docs/${p%%:*}.html"
done
```

Die Bilder darin sind echt, die Daten darauf erfunden: `pc_*.png` macht
`tools/bilder_pc.py` (Dragend PC, braucht Windows), `menue_*.png` macht
`tools/bilder_en.py`.

## Dragend Town: Einrichtung und Mitspieler (seit Build 407)

Eigene Anleitungen mit eigener Fußzeile (Seitenzahl)
– deshalb über Playwright statt `--print-to-pdf`:

| PDF | Quelle | Inhalt |
|---|---|---|
| `Dragend_Town_Einrichtung.pdf` | `town_einrichtung_source.html` | für den Betreiber: Webhook, Bot anlegen und starten, Tailscale Funnel, Sicherheit, Fehler |
| `Dragend_Town_Mitspieler.pdf` | `town_mitspieler_source.html` | für Mitspieler: beitreten, `/anmelden`, Verwaltung, Fernseher, Discord, Datenschutz |
| `Dragend_Netplay_Mitspieler.pdf` | `netplay_mitspieler_source.html` | für Mitspieler (seit Build 495): Netplay einrichten, Raum öffnen, beitreten, Meldungen |
| `Dragend_Server_Linux.pdf` | `server_linux_source.html` | für den Betreiber: Town-Bot und Netplay-Server auf einem Linux-Rechner, von Windows 11 per PowerShell |

Die Bilder `_anleitung_assets/town_*.png` sind echte Dragend-Bilder (Town-Fenster,
Post, Tafel, Hauptseite) und die echte Verwaltung im Browser, mit erfundenen
Beispieldaten.

```bash
cat > /tmp/town_pdf.js <<'JS'
const { chromium } = require('playwright');
(async () => {
  const [src, out, titel] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + src); await p.waitForLoadState('networkidle');
  await p.pdf({path: out, format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<div></div>',
    footerTemplate: '<div style="font-size:8px;color:#8a90a0;width:100%;text-align:center">'
      + titel + ' · Seite <span class="pageNumber"></span> von <span class="totalPages"></span></div>'});
  await b.close();
})();
JS
node /tmp/town_pdf.js "$PWD/docs/town_einrichtung_source.html" docs/Dragend_Town_Einrichtung.pdf "Dragend Town – Einrichtung"
node /tmp/town_pdf.js "$PWD/docs/town_mitspieler_source.html" docs/Dragend_Town_Mitspieler.pdf "Dragend Town – für Mitspieler"
node /tmp/town_pdf.js "$PWD/docs/netplay_mitspieler_source.html" docs/Dragend_Netplay_Mitspieler.pdf "Dragend – Netplay für Mitspieler"
node /tmp/town_pdf.js "$PWD/docs/server_linux_source.html" docs/Dragend_Server_Linux.pdf "Dein Dragend-Server"
```

## Die übrigen englischen PDFs

| PDF | Quelle | deutsches Gegenstück |
|---|---|---|
| `Dragend_Town_Setup_EN.pdf` | `town_setup_source_en.html` | `Dragend_Town_Einrichtung.pdf` |
| `Dragend_Town_Players_EN.pdf` | `town_players_source_en.html` | `Dragend_Town_Mitspieler.pdf` |
| `Dragend_Netplay_Players_EN.pdf` | `netplay_players_source_en.html` | `Dragend_Netplay_Mitspieler.pdf` |
| `Dragend_Server_Linux_EN.pdf` | `server_linux_source_en.html` | `Dragend_Server_Linux.pdf` |
| `SNES_Tracker_SMW_Hacks_Setup_EN.pdf` | `snes_tracker_source_en.html` | `Einrichtung_SNES_Tracker_SMW_Hacks.pdf` |
| `Secret_Codes_Hints_EN.pdf` | `secret_codes_source_en.html` | `Geheimcodes_Hinweise.pdf` |
| `Dragend_Feature_List_EN.pdf` | `FEATURE_LIST_EN.html`, erzeugt | `Dragend_Funktionsliste.pdf` |
| `Dragend_System_explained_EN.pdf` | `Dragend_System_explained_EN.html`, erzeugt | `Dragend_System_erklaert.pdf` |

```bash
python3 tools/liste_erzeugen.py              # beide Funktionslisten (md, html)
python3 tools/system_pdf_erzeugen.py --pdf   # das Systemmenü, beide Sprachen
python3 tools/pdf_en_erzeugen.py             # die übrigen englischen
```

Die Übersetzungen stehen in `frontend/fe/system_texte_en.py` (Systemmenü, seit
Build 462 auch im Menü selbst zu sehen) und
`tools/liste_erzeugen_en.py` (Module, Aktionen). Ein neuer Menüpunkt oder ein
neues Modul ohne englischen Text macht `tools/test_doku_englisch.py` rot. Der
Test vergleicht auch den Aufbau und die Befehle der Town- und
Server-Anleitungen: wer die deutsche ändert, muss die englische mitziehen.

Die Bilder `_anleitung_assets/*_en.png` zeigen Dragend auf Englisch und kommen
aus `tools/bilder_en.py`. SNES-Tracker und Geheimcodes haben seit Build 480 auch auf
Deutsch eine Quelle: `snes_tracker_source.html` und `secret_codes_source.html`.

## Die Funktionsliste läuft anders

`Dragend_Funktionsliste.pdf` hat **keine** handgeschriebene HTML-Quelle.
Sie wird aus dem Quelltext erzeugt, in zwei Schritten:

```bash
python3 tools/liste_erzeugen.py     # -> docs/FUNKTIONSLISTE.md + .html

chromium --headless --disable-gpu --no-sandbox --no-pdf-header-footer \
    --print-to-pdf="docs/Dragend_Funktionsliste.pdf" \
    "file://$PWD/docs/FUNKTIONSLISTE.html"
```

**Beide Fassungen kommen aus derselben Quelle**, damit Markdown und PDF
nicht auseinanderlaufen können. Änderungen gehören in
`tools/liste_erzeugen.py` — eine Änderung in der `.md` oder `.html` ist
beim nächsten Lauf weg, und `tools/test_funktionsliste.py` merkt es.

## Drei Fallen, die schon zugeschnappt sind

**Nicht wkhtmltopdf.** Die Vorlage arbeitet mit
`@page { size: A4; margin: 0 }` und einer festen Breite von `210mm` pro
Seite. wkhtmltopdf setzt das nicht um — es rendert mit eigener
Ansichtsbreite und schrumpft den Inhalt auf etwa drei Viertel der
Seite, mit einer grossen leeren Fläche darunter. Die Erzeugung meldet
dabei **keinen Fehler**; man sieht es erst in der fertigen Datei.
Chromium hält sich an beides.

**`&shy;` ist unsichtbar, wenn nicht umbrochen wird.** In den
Tastenbeschriftungen steht bei deutschen Komposita `Listen&shy;anfang`
— das ergibt umbrochen „Listen-anfang", sonst „Listenanfang", beides
richtig. Bei englischen Wortpaaren geht das schief: `Top of&shy;list`
wurde zu „Top oflist". Dort gehört ein `<br>` hin, kein `&shy;`.

**Anführungszeichen.** Die deutsche Vorlage benutzt `&bdquo;…&ldquo;`
und `&raquo;…&laquo;`. In der englischen Fassung müssen daraus
`&ldquo;…&rdquo;` werden, sonst stehen dort deutsche Zeichen.

## Bilder

`town_verwaltung.png` ist die echte Verwaltung (`frontend/verwaltung.html`) im
Browser, Reiter „Town“, mit erfundenen Eingaben – seit Build 411 mit dem
Häkchen „Wertungen mit der Town teilen“ (Playwright, 900 Punkte breit,
deviceScaleFactor 2, `/api/*` mit festen Antworten).

Die Town-Bilder für die Mitspieler-Anleitung sind seit Build 410 die
verkleinerten README-Bilder (Tafel und Town-Fenster, 1220×686):

```bash
python3 -c "
from PIL import Image
for a, b in [('preview_16_town_tafel', 'town_tafel'), ('preview_17_town_fenster', 'town_fenster'),
             ('preview_19_town_meinungen', 'town_meinungen')]:      # Build 411
    Image.open('screenshots/%s.png' % a).convert('RGB').resize((1220, 686), Image.LANCZOS) \
        .save('docs/_anleitung_assets/%s.png' % b, optimize=True)"
```

## Danach anschauen

Nicht nur erzeugen — **hinsehen**. Am schnellsten geht das so:

```bash
pdftoppm -r 70 -png docs/Dragend_mit_dem_PC.pdf /tmp/pruef
```

Lohnende Seiten: **8** mit der Tastenbelegung und **14** mit den Skriptnamen.
Beides hat sich schon geändert, ohne dass eine PDF davon etwas mitbekam.
