# Die PDFs neu erzeugen

Es sind sechs — drei Dokumente in zwei Sprachen: Kurzanleitung,
Installation und seit Build 338 die Einsteiger-Anleitung (englisch seit
Build 342). Jedes hat eine HTML-Quelle im selben
Ordner. Die Einsteiger-Anleitung (beide Sprachen) übernimmt den `<style>`-Block aus
`anleitung_source.html` Zeichen für Zeichen und hängt eigene Klassen an. **Änderungen gehören in die HTML-Datei,
nicht in die PDF.**

| PDF | Quelle | Inhalt |
|---|---|---|
| `Dragend_Anleitung.pdf` | `anleitung_source.html` | 5 Seiten: Titel, Tastatur, Joypad, Funktionen, Ansichten & Cover |
| `Dragend_Manual_EN.pdf` | `manual_source_en.html` | dasselbe auf Englisch |
| `Installation_und_Update.pdf` | `installation_source.html` | 4 Seiten: Übersicht, Installation, nach der Installation, Update & Hilfe |
| `Installation_and_Update_EN.pdf` | `installation_source_en.html` | dasselbe auf Englisch |
| `Dragend_Einsteiger.pdf` | `einsteiger_source.html` | 11 Seiten (Build 338): was das Frontend kann und jede Einstellung im Systemmenü erklärt |
| `Dragend_Beginners_EN.pdf` | `einsteiger_source_en.html` | dasselbe auf Englisch (Build 342) |

```bash
CHROME=chromium   # oder der Pfad zu deinem Chromium/Chrome

for p in anleitung_source:Dragend_Anleitung \
         installation_source:Installation_und_Update \
         manual_source_en:Dragend_Manual_EN \
         installation_source_en:Installation_and_Update_EN \
         einsteiger_source:Dragend_Einsteiger \
         einsteiger_source_en:Dragend_Beginners_EN; do
  "$CHROME" --headless --disable-gpu --no-sandbox --no-pdf-header-footer \
      --print-to-pdf="docs/${p##*:}.pdf" "file://$PWD/docs/${p%%:*}.html"
done
```

## Dragend Town: Einrichtung und Mitspieler (seit Build 407)

Zwei eigene Anleitungen, nur auf Deutsch, mit eigener Fußzeile (Seitenzahl)
– deshalb über Playwright statt `--print-to-pdf`:

| PDF | Quelle | Inhalt |
|---|---|---|
| `Dragend_Town_Einrichtung.pdf` | `town_einrichtung_source.html` | für den Betreiber: Webhook, Bot anlegen und starten, Tailscale Funnel, Sicherheit, Fehler |
| `Dragend_Town_Mitspieler.pdf` | `town_mitspieler_source.html` | für Mitspieler: beitreten, `/anmelden`, Verwaltung, Fernseher, Discord, Datenschutz |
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
node /tmp/town_pdf.js "$PWD/docs/server_linux_source.html" docs/Dragend_Server_Linux.pdf "Dein Dragend-Server"
```

## Die Funktionsliste ist der siebte Fall — und läuft anders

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

## Die vier Dateien hängen zusammen

`installation_source.html` bringt die Gestaltung **nicht** selbst mit —
sie ist eine Kopie des `<style>`-Blocks aus `anleitung_source.html` plus
ein paar eigene Klassen. Die beiden englischen Fassungen sind wiederum
Kopien der deutschen, bei denen **nur die Texte** ausgetauscht wurden:
Klassen, Maße und Bildpfade sind absichtlich Zeichen für Zeichen
gleich.

Wer also das Aussehen ändert, ändert es in **allen vier** Dateien —
sonst sehen die PDFs nicht mehr wie ein Satz aus. Wer einen Text
ändert, muss an die jeweils andere Sprache denken.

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

Die Bilder in `_anleitung_assets/` sind Kopien aus `screenshots/` —
`tools/screenshots_bauen.py` erzeugt sie, danach kopieren:

```bash
cp screenshots/preview_1_kategorien.png       docs/_anleitung_assets/shot_categories.png
cp screenshots/preview_5_trophaeenraum.png    docs/_anleitung_assets/shot_trophy.png
cp screenshots/preview_2_spieleliste.png      docs/_anleitung_assets/shot_liste.png
cp screenshots/preview_3_ordner.png           docs/_anleitung_assets/shot_ordner.png
cp screenshots/preview_9_liste_raster.png     docs/_anleitung_assets/shot_raster.png
cp screenshots/preview_10_liste_galerie.png   docs/_anleitung_assets/shot_galerie.png
cp screenshots/preview_7_hauptseite_raster.png docs/_anleitung_assets/shot_kacheln.png
```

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
pdftoppm -r 70 -png docs/Dragend_Manual_EN.pdf /tmp/pruef
```

Lohnende Seiten: **2 (Tastatur)** und **3 (Joypad)** — dort steht die
Tastenbelegung, und die ändert sich am häufigsten. Bei der
Installations-PDF **Seite 2**: dort stehen Skriptnamen, und die sind
schon einmal umbenannt worden (`install_frontend.sh` →
`Frontend_Install.sh`), ohne dass die PDF davon etwas mitbekommen hat.
