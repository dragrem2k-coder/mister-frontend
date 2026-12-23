/* ===========================================================================
 * libdragend - die beiden Bildrechnungen des Frontends in C
 *
 * WICHTIGSTE REGEL DIESER DATEI:
 *
 *     Die Ergebnisse muessen BITGENAU denen von
 *     fe/art.py::_verkleinern_flaechenmittel() und ::_hochskalieren()
 *     entsprechen. Nicht "sieht gleich aus" - Byte fuer Byte.
 *
 * Der Miniaturen-Zwischenspeicher verlangt, dass eine gespeicherte
 * Miniatur bit-identisch zu einer frisch berechneten ist. Laufen die
 * Fassungen auseinander, liegen zweierlei Bilder unter demselben
 * Schluessel und niemand merkt es - beide sehen fuer sich richtig aus.
 * tools/test_c_modul.py vergleicht deshalb ueber Zufallsbilder.
 *
 * Drei Fallstricke, an denen eine naive Uebersetzung scheitert:
 *
 *   1. Die Gruppengrenzen entstehen in Python ueber FLIESSKOMMA
 *      (int(x * w / tw)), nicht ueber Ganzzahldivision. x*w/tw ist
 *      NICHT dasselbe wie (x*w)/tw bei ganzen Zahlen. Hier wird
 *      deshalb genauso in double gerechnet und danach abgeschnitten.
 *
 *   2. Der schnelle Weg ("schmal", hoechstens zwei Quellspalten je
 *      Zielspalte) zaehlt bei einer Ein-Pixel-Gruppe denselben Wert
 *      DOPPELT und verdoppelt dafuer den Teiler. Das Ergebnis ist
 *      dasselbe wie beim allgemeinen Weg - aber nur, wenn man es
 *      genauso macht.
 *
 *   3. Beim Verkleinern wird der Alphakanal NICHT geschrieben. Python
 *      legt einen genullten Puffer an und fuellt nur die Kanaele 0..2,
 *      Alpha bleibt also 0. Beim Vergroessern dagegen werden alle vier
 *      Bytes kopiert.
 *
 * Keine Abhaengigkeiten ausser <string.h> (memset/memcpy) und - seit
 * Build 352, nur fuer den Wirbel der Zeitmaschine - malloc/free aus
 * <stdlib.h>. Beides steckt in der libc selbst. Die Mathebibliothek
 * (libm) wird bewusst NICHT gebraucht: Wurzel, Winkel und Sinus rechnet
 * der Wirbel unten selbst, so dass die .so auf jedem MiSTer-Linux
 * laedt, egal welche libm-Fassung dort liegt.
 * Uebersetzen: siehe bauen.sh
 * ===========================================================================
 */
#include <string.h>
#include <stdlib.h>

/* Rueckgabe: 0 = ok, -1 = unsinnige Masse (dann faellt Python zurueck) */
int skalieren_flaechenmittel(const unsigned char *pix, int w, int h,
                             int tw, int th, unsigned char *out)
{
    int x, y, ty, k;
    int rw, ro;
    int schmal = 1;
    int *a_von, *a_bis, *gewicht;
    unsigned int *acc;
    static int puffer_zu_klein = 0;

    /* Arbeitsspeicher auf dem Stapel waere bei 1920 Zielspalten
     * grenzwertig - stattdessen feste Obergrenzen. Groesser als das
     * wird im Frontend nie angefragt (groesster Kasten: Bildschirm-
     * breite). Passt es doch nicht, wird -1 gemeldet und Python
     * rechnet es selbst. */
    enum { MAXZIEL = 4096 };
    static int s_von[MAXZIEL], s_bis[MAXZIEL], s_gew[MAXZIEL];
    static unsigned int s_acc[3 * MAXZIEL];

    if (tw <= 0 || th <= 0 || w <= 0 || h <= 0) return -1;
    if (tw > MAXZIEL) { puffer_zu_klein++; return -1; }

    a_von = s_von; a_bis = s_bis; gewicht = s_gew; acc = s_acc;
    rw = w * 4;
    ro = tw * 4;

    /* Quell-Spaltenbereich je Zielspalte - genau wie in Python, ueber
     * Fliesskomma. */
    for (x = 0; x < tw; x++) {
        int av = (int)((double)(x * w) / (double)tw);
        int bv = (int)((double)((x + 1) * w) / (double)tw);
        if (bv < av + 1) bv = av + 1;
        if (bv > w) bv = w;          /* Sicherheitsnetz gegen Ueberlauf */
        a_von[x] = av;
        a_bis[x] = bv;
        if (bv - av > 2) schmal = 0;
    }
    for (x = 0; x < tw; x++) {
        int n = a_bis[x] - a_von[x];
        /* Beim schmalen Weg zaehlt eine Ein-Pixel-Gruppe doppelt. */
        gewicht[x] = (schmal && n == 1) ? 2 : n;
    }

    memset(out, 0, (size_t)tw * (size_t)th * 4);

    for (ty = 0; ty < th; ty++) {
        int y0 = (int)((double)(ty * h) / (double)th);
        int y1 = (int)((double)((ty + 1) * h) / (double)th);
        int n;
        unsigned char *zeile;

        if (y1 < y0 + 1) y1 = y0 + 1;
        if (y1 > h) y1 = h;
        n = y1 - y0;

        memset(acc, 0, sizeof(unsigned int) * 3 * (size_t)tw);

        for (y = y0; y < y1; y++) {
            const unsigned char *row = pix + (size_t)y * (size_t)rw;
            if (schmal) {
                for (x = 0; x < tw; x++) {
                    const unsigned char *p = row + (size_t)a_von[x] * 4;
                    const unsigned char *q = row + (size_t)(a_bis[x] - 1) * 4;
                    acc[x]          += (unsigned int)p[0] + q[0];
                    acc[tw + x]     += (unsigned int)p[1] + q[1];
                    acc[2 * tw + x] += (unsigned int)p[2] + q[2];
                }
            } else {
                for (x = 0; x < tw; x++) {
                    const unsigned char *p = row + (size_t)a_von[x] * 4;
                    int cnt = a_bis[x] - a_von[x];
                    unsigned int s0 = 0, s1 = 0, s2 = 0;
                    int i;
                    for (i = 0; i < cnt; i++, p += 4) {
                        s0 += p[0]; s1 += p[1]; s2 += p[2];
                    }
                    acc[x]          += s0;
                    acc[tw + x]     += s1;
                    acc[2 * tw + x] += s2;
                }
            }
        }

        zeile = out + (size_t)ty * (size_t)ro;
        for (k = 0; k < 3; k++) {
            unsigned int *sp = acc + (size_t)k * (size_t)tw;
            for (x = 0; x < tw; x++) {
                unsigned int teiler = (unsigned int)(gewicht[x] * n);
                zeile[x * 4 + k] = (unsigned char)(sp[x] / teiler);
            }
        }
    }
    (void)puffer_zu_klein;
    return 0;
}

/* Ganzzahliges Vergroessern (Nearest-Neighbor). Hier werden ALLE VIER
 * Bytes kopiert, Alpha eingeschlossen - anders als oben. */
int hochskalieren(const unsigned char *pix, int w, int h, int scale,
                  unsigned char *out)
{
    int x, y, rep;
    int sw, row_out;

    if (w <= 0 || h <= 0 || scale <= 0) return -1;
    sw = w * scale;
    row_out = sw * 4;

    for (y = 0; y < h; y++) {
        const unsigned char *src = pix + (size_t)y * (size_t)w * 4;
        unsigned char *erste = out + (size_t)y * (size_t)scale
                                   * (size_t)row_out;
        unsigned char *schreib = erste;
        for (x = 0; x < w; x++) {
            const unsigned char *p = src + (size_t)x * 4;
            for (rep = 0; rep < scale; rep++) {
                schreib[0] = p[0]; schreib[1] = p[1];
                schreib[2] = p[2]; schreib[3] = p[3];
                schreib += 4;
            }
        }
        /* Die fertige Zeile scale-mal untereinander. */
        for (rep = 1; rep < scale; rep++)
            memcpy(erste + (size_t)rep * (size_t)row_out, erste,
                   (size_t)row_out);
    }
    return 0;
}


/* Mehrere Rechtecke zeilenweise von einem Puffer in einen anderen
 * kopieren - die C-Fassung von _restore_spuren() in frontend.py.
 *
 * WARUM: im Profillauf auf dem Geraet war das mit 9-12 ms der groesste
 * verbliebene Python-Posten eines Seitenaufbaus (der selbst 43-66 ms
 * dauert). Es sind achtzehn schmale Rechtecke, jedes ueber mehrere
 * Zeilen, und jede einzelne Zeile war eine eigene Slice-Zuweisung mit
 * allem Python-Vorlauf drumherum. Die Arbeit selbst ist ein memcpy je
 * Zeile - hier bleibt davon genau das uebrig.
 *
 * ACHTUNG, die Begrenzungsrechnung muss WORTGLEICH zur Python-Fassung
 * sein, sonst wird an anderer Stelle abgeschnitten:
 *
 *     max_rows = (grenze - (x * 4) - need) // stride + 1
 *
 * Python teilt mit ABRUNDEN (Richtung minus unendlich), C schneidet zur
 * Null hin ab. Bei negativem Zaehler - genau der Notfall, den diese
 * Zeile abfangen soll - kaemen sonst unterschiedliche Ergebnisse heraus
 * und C wuerde eine Zeile kopieren, die Python verwirft. Deshalb wird
 * hier von Hand abgerundet.
 *
 * rechtecke ist eine flache Liste aus je vier Werten: x, y, w, h.
 */
static int abrunden_div(int zaehler, int nenner)
{
    int q = zaehler / nenner;
    if ((zaehler % nenner != 0) && ((zaehler < 0) != (nenner < 0))) q--;
    return q;
}

int rechtecke_kopieren(const unsigned char *src, unsigned char *dst,
                       int stride, int hoehe, int grenze,
                       const int *rechtecke, int anzahl)
{
    int i;
    if (!src || !dst || stride <= 0 || anzahl < 0) return -1;
    for (i = 0; i < anzahl; i++) {
        int x = rechtecke[i * 4 + 0];
        int y = rechtecke[i * 4 + 1];
        int w = rechtecke[i * 4 + 2];
        int h = rechtecke[i * 4 + 3];
        int need = w * 4;
        int y0, y1, max_rows, off, r;

        if (x < 0 || need <= 0) continue;
        y0 = y > 0 ? y : 0;
        y1 = (y + h) < hoehe ? (y + h) : hoehe;
        if (y1 <= y0) continue;
        max_rows = abrunden_div(grenze - (x * 4) - need, stride) + 1;
        if (max_rows < y1) y1 = (max_rows > y0) ? max_rows : y0;
        if (y1 <= y0) continue;
        off = y0 * stride + x * 4;
        for (r = 0; r < y1 - y0; r++) {
            memcpy(dst + off, src + off, (size_t)need);
            off += stride;
        }
    }
    return 0;
}

/* ------------------------------------------------------------------
 * SHADOW MASK (Build 226)
 * ------------------------------------------------------------------
 * MiSTers eigene Lochmasken, angewandt auf UNSER Bild. Die Muster
 * liegen als Textdateien auf der Karte des Nutzers (siehe
 * fe/masken.py); hier kommt nur noch die fertige Faktorentabelle an:
 * je Zelle drei Zahlen in SECHZEHNTELN, also 16 = unveraendert,
 * 32 = doppelt so hell, 0 = aus.
 *
 * WARUM DAS BEIM KOPIEREN PASSIERT UND NICHT DANACH: der Puffer muss
 * sauber bleiben. Wuerde die Maske dort hineingerechnet, legte der
 * naechste Teilaufbau sie ein zweites Mal darueber, und das Bild
 * wuerde mit jedem Scrollschritt dunkler. Auf dem Weg zum Bildspeicher
 * angewandt stimmt es immer: der Schirm ist Puffer mal Maske, egal wie
 * oft und in welchen Stuecken kopiert wird.
 *
 * UND DESHALB ZAEHLT DIE ABSOLUTE POSITION. Das Muster wird an der
 * Bildschirmkoordinate ausgerichtet (x % breite, y % hoehe), nicht am
 * Rechteck - sonst saesse es in jedem Teilstueck woanders und das Bild
 * zerfiele in sichtbare Kacheln.
 *
 * Die Reihenfolge im Speicher ist BGRA (siehe fb.px), die Tabelle
 * steht als R,G,B - das wird hier umgedreht und nicht dort, damit die
 * Tabelle so aussieht wie die Datei.
 */
/* EINE TABELLE STATT EINER MULTIPLIKATION JE KANAL (Build 226).
 *
 * Der erste Entwurf hat je Bildpunkt dreimal multipliziert, geschoben
 * und geklemmt. Gemessen kostete das auf dem Entwicklungsrechner das
 * NEUNFACHE einer blossen Kopie (7,9 MB: 0,68 -> 5,88 ms), und auf dem
 * DE10-Nano waere es ein Vielfaches davon - mehr, als die ganze
 * Scroll-Arbeit der letzten zehn Builds eingespart hat.
 *
 * Es gibt nur 32 moegliche Faktoren (0/16 bis 31/16) und 256 moegliche
 * Werte. Die ganze Rechnung passt also in 8 kB, die einmal je Aufruf
 * gefuellt werden - 8192 Schritte gegen Millionen Bildpunkte. Danach
 * ist der innere Rumpf ein Tabellenzugriff, und das Klemmen steckt
 * schon darin.
 */
#define MASKE_FAKTOREN 32

static void _maskentabelle(unsigned char tab[MASKE_FAKTOREN][256])
{
    int f, v;
    for (f = 0; f < MASKE_FAKTOREN; f++) {
        for (v = 0; v < 256; v++) {
            int w = (v * f) >> 4;
            tab[f][v] = (unsigned char)(w > 255 ? 255 : w);
        }
    }
}

int rechtecke_maske(const unsigned char *src, unsigned char *dst,
                    int stride, int hoehe, int grenze,
                    const int *rechtecke, int anzahl,
                    const int *maske, int mb, int mh)
{
    int i;
    static unsigned char tab[MASKE_FAKTOREN][256];
    static int tab_fertig = 0;
    if (!src || !dst || !maske || stride <= 0 || anzahl < 0) return -1;
    if (mb <= 0 || mh <= 0 || mb > 64 || mh > 64) return -1;
    /* Die Tabelle haengt an nichts ausser den Zahlen 0..31 und 0..255 -
     * sie wird deshalb genau einmal gefuellt und nicht je Aufruf. */
    if (!tab_fertig) {
        _maskentabelle(tab);
        tab_fertig = 1;
    }
    /* Ein Faktor ausserhalb 0..31 waere ein Lesefehler in fe/masken.py -
     * hier wird er abgewiesen, nicht stillschweigend verbogen. */
    for (i = 0; i < mb * mh * 3; i++) {
        if (maske[i] < 0 || maske[i] >= MASKE_FAKTOREN) return -1;
    }
    for (i = 0; i < anzahl; i++) {
        int x = rechtecke[i * 4 + 0];
        int y = rechtecke[i * 4 + 1];
        int w = rechtecke[i * 4 + 2];
        int h = rechtecke[i * 4 + 3];
        int need = w * 4;
        int y0, y1, max_rows, r;

        if (x < 0 || need <= 0) continue;
        y0 = y > 0 ? y : 0;
        y1 = (y + h) < hoehe ? (y + h) : hoehe;
        if (y1 <= y0) continue;
        max_rows = abrunden_div(grenze - (x * 4) - need, stride) + 1;
        if (max_rows < y1) y1 = (max_rows > y0) ? max_rows : y0;
        if (y1 <= y0) continue;

        for (r = y0; r < y1; r++) {
            int off = r * stride + x * 4;
            const int *zeile = maske + ((r % mh) * mb) * 3;
            int sp = x % mb;
            int c;
            /* EINE ZEILE, EIN FAKTOR - der haeufigste Fall.
             *
             * Scanline-Masken sind eine Spalte breit, und auch sonst
             * sind in vielen Mustern alle Zellen einer Zeile gleich.
             * Dann faellt das Weiterzaehlen der Musterspalte weg und
             * der Rumpf wird zu drei Tabellenzugriffen in einer
             * Schleife, die der Uebersetzer ausrollen kann. */
            int gleich = 1;
            {
                int k;
                for (k = 1; k < mb; k++) {
                    if (zeile[k * 3 + 0] != zeile[0]
                            || zeile[k * 3 + 1] != zeile[1]
                            || zeile[k * 3 + 2] != zeile[2]) {
                        gleich = 0;
                        break;
                    }
                }
            }
            if (gleich && zeile[0] == 16 && zeile[1] == 16
                    && zeile[2] == 16) {
                /* Diese Bildzeile laesst die Maske in Ruhe - dann ist
                 * es eine gewoehnliche Kopie. Bei Scanline-Masken ist
                 * das jede zweite Zeile, also die halbe Arbeit. */
                memcpy(dst + off, src + off, (size_t)need);
                continue;
            }
            if (gleich) {
                const unsigned char *tb = tab[zeile[2]];
                const unsigned char *tg = tab[zeile[1]];
                const unsigned char *tr = tab[zeile[0]];
                for (c = 0; c < w; c++) {
                    dst[off + 0] = tb[src[off + 0]];
                    dst[off + 1] = tg[src[off + 1]];
                    dst[off + 2] = tr[src[off + 2]];
                    dst[off + 3] = src[off + 3];
                    off += 4;
                }
                continue;
            }
            for (c = 0; c < w; c++) {
                const int *f = zeile + sp * 3;
                /* BGRA im Speicher, die Tabelle ist R,G,B */
                const unsigned char *tb = tab[f[2]];
                const unsigned char *tg = tab[f[1]];
                const unsigned char *tr = tab[f[0]];
                dst[off + 0] = tb[src[off + 0]];
                dst[off + 1] = tg[src[off + 1]];
                dst[off + 2] = tr[src[off + 2]];
                dst[off + 3] = src[off + 3];
                off += 4;
                if (++sp >= mb) sp = 0;
            }
        }
    }
    return 0;
}

/* ------------------------------------------------------------------
 * ZEILEN MIT ZWEI SCHRITTWEITEN (Build 225)
 * ------------------------------------------------------------------
 * rechtecke_kopieren() oben kann nur Puffer mit DERSELBEN Schrittweite
 * - Hintergrundkopie und Bildspeicher sind gleich gerastert, dort
 * stimmt das. Zwei Stellen im Zeichenweg sind es nicht:
 *
 *   blit()  - ein dekodiertes Cover liegt dicht gepackt (Breite * 4),
 *             das Ziel hat die Schrittweite des Bildschirms.
 *   text()  - ein fertiger Textstreifen ist genauso dicht gepackt.
 *
 * Beide haben deshalb bis hierher eine Python-Schleife ueber die
 * Bildzeilen gehabt, und beide stehen im Bericht vom 02.10. weit oben:
 * "text 15,56 ms" in der Galerie (8 Aufrufe, 191 Zeichen - also sehr
 * BREITE Zeilen) und "blit 6 bis 12 ms" in jeder Ansicht.
 *
 * Die Pruefungen sind dieselben wie oben, und sie sind der Grund,
 * warum hier ueberhaupt C steht statt eines Einzeilers: eine zu kurze
 * Quelle oder ein zu weit rechts liegendes Ziel darf NICHT ueber das
 * Ende schreiben. Beide Grenzen werden mitgegeben und beide werden
 * geprueft; im Zweifel werden weniger Zeilen kopiert, nie mehr.
 */
int zeilen_kopieren(unsigned char *dst, int dst_stride, int dst_grenze,
                    const unsigned char *src, int src_stride, int src_grenze,
                    int x, int y, int breite, int hoehe)
{
    int r, dst_off, src_off, max_rows;
    if (!dst || !src) return -1;
    if (dst_stride <= 0 || src_stride <= 0) return -1;
    if (breite <= 0 || hoehe <= 0 || x < 0 || y < 0) return -1;

    /* Wie viele Zeilen passen in die Quelle? */
    max_rows = abrunden_div(src_grenze - breite, src_stride) + 1;
    if (max_rows < hoehe) hoehe = max_rows;
    if (hoehe <= 0) return -1;

    /* Und wie viele ins Ziel? */
    dst_off = y * dst_stride + x * 4;
    if (dst_off < 0) return -1;
    max_rows = abrunden_div(dst_grenze - (x * 4) - breite, dst_stride) + 1 - y;
    if (max_rows < hoehe) hoehe = max_rows;
    if (hoehe <= 0) return -1;

    src_off = 0;
    for (r = 0; r < hoehe; r++) {
        memcpy(dst + dst_off, src + src_off, (size_t)breite);
        dst_off += dst_stride;
        src_off += src_stride;
    }
    return 0;
}

/* ------------------------------------------------------------------
 * TEXT ZEICHNEN (Build 227)
 * ------------------------------------------------------------------
 * DER GROESSTE VERBLIEBENE POSTEN. Im Bericht vom 02.10. steht `text`
 * mit 15,57 ms je Scrollschritt in der Spieleliste/Galerie - acht
 * Aufrufe, 191 Zeichen. Gemessen wurde vorher, WOFUER die Zeit draufgeht
 * (tools/diag_textkosten.py), und es sind zwei verschiedene Dinge:
 *
 *   STREIFEN BAUEN  ein Fehltreffer im Textcache. Acht b"".join() ueber
 *                   alle Zeichen, dazu je Zeichen und Glyphenzeile ein
 *                   Griff in den Glyphencache. Teuer.
 *   BLITTEN         die Schleife am Ende von text(): 8*scale
 *                   Schnittzuweisungen. Billig, faellt aber immer an.
 *
 * Auf dem Geraet ueberwiegt der erste Posten deutlich - der Textcache
 * kann beim Scrollen prinzipiell kaum greifen, weil jeder Schritt einen
 * anderen Titel und andere Datenzeilen zeigt. Build 141 hat dafuer
 * einmal 11 ms JE ZEILE gemessen.
 *
 * Diese Funktion ueberspringt den Streifen ganz: sie bekommt die acht
 * Schriftbytes je Zeichen und schreibt die Bildpunkte direkt in den
 * Puffer. Kein Zwischenbild, kein Cache-Eintrag, keine Python-Schleife.
 *
 * SIE NIMMT EINE LISTE VON AUFTRAEGEN und nicht einen einzigen Text,
 * und das ist nach Build 221 der eigentliche Punkt: ein Sprung nach C
 * kostet auf dem DE10-Nano rund EINE Millisekunde. Acht Textzeilen
 * einzeln waeren acht Millisekunden allein an Aufrufen - gebuendelt ist
 * es eine. Die Datenzeilen unter dem Cover und die Beschreibung in der
 * Galerie kommen deshalb als Bund hier an.
 *
 * auftraege ist eine flache Liste aus je SIEBEN Werten:
 *     x, y, glyph_off (in ZEICHEN), zeichen, scale, fg, bg
 * fg/bg sind die vier Bytes eines Bildpunktes als 32-Bit-Wert, genau
 * wie bei rechtecke_farben().
 *
 * ERST PRUEFEN, DANN ZEICHNEN: ist auch nur ein Auftrag unsinnig, wird
 * NICHTS gezeichnet und -1 gemeldet. Sonst haette Python einen halb
 * gefuellten Puffer und muesste raten, wo es aufgehoert hat.
 *
 * Das ABSCHNEIDEN am rechten Rand ist kein Fehler, sondern genau das,
 * was fb.text() auch tut: maxch = (breite - x) / cw. Dieselbe Regel,
 * dieselbe Stelle - sonst stuende mit C ein Zeichen mehr oder weniger
 * da als ohne, und tools/test_text_in_c.py vergleicht Byte fuer Byte.
 */
#define TEXT_FELDER 7
#define TEXT_MAXSCALE 8

int texte_zeichnen(unsigned char *dst, int stride, int grenze,
                   int breite, int hoehe,
                   const unsigned char *glyphen, int glyphen_len,
                   const int *auftraege, int anzahl)
{
    /* Eine fertige Glyphenzeile je Bytewert - dieselbe Ueberlegung wie
     * bei _glyph_row() in Python: in einem Text kommen dieselben
     * Zeichen und damit dieselben Bitmuster staendig wieder, und ein
     * memcpy von 8*scale Punkten ist billiger als 8*scale einzelne
     * Vier-Byte-Schreibvorgaenge. Gueltig ist der Vorrat immer nur fuer
     * EINE Kombination aus scale, fg und bg; wechselt sie innerhalb des
     * Bundes, wird er verworfen (ein memset ueber 256 Byte). */
    static unsigned char stueck[256][8 * TEXT_MAXSCALE * 4];
    unsigned char gueltig[256];
    int i, akt_scale = -1;
    unsigned int akt_fg = 0, akt_bg = 0;

    if (!dst || !glyphen || !auftraege) return -1;
    if (stride <= 0 || breite <= 0 || hoehe <= 0 || anzahl < 0) return -1;
    if (glyphen_len < 0) return -1;

    /* ---- erster Durchgang: nur pruefen ---- */
    for (i = 0; i < anzahl; i++) {
        const int *a = auftraege + i * TEXT_FELDER;
        int glyph_off = a[2], zeichen = a[3], scale = a[4];
        if (scale < 1 || scale > TEXT_MAXSCALE) return -1;
        if (zeichen < 0 || glyph_off < 0) return -1;
        if (zeichen > 0 &&
            ((long)glyph_off + zeichen) * 8 > (long)glyphen_len) return -1;
    }

    memset(gueltig, 0, sizeof(gueltig));

    /* ---- zweiter Durchgang: zeichnen ---- */
    for (i = 0; i < anzahl; i++) {
        const int *a = auftraege + i * TEXT_FELDER;
        int x = a[0], y = a[1], glyph_off = a[2], zeichen = a[3];
        int scale = a[4];
        unsigned int fg = (unsigned int)a[5];
        unsigned int bg = (unsigned int)a[6];
        int cw = 8 * scale;              /* Zeichenbreite in Punkten */
        int zeilen = 8 * scale;          /* Zeilen des fertigen Textes */
        int maxch, need, off, gy, c, r;
        unsigned char *erste;

        if (zeichen <= 0) continue;
        /* GENAU DIE PRUEFUNGEN AUS fb.text(), in genau dieser
         * Reihenfolge - siehe den Kopfkommentar. */
        if (x < 0 || y < 0 || y + zeilen > hoehe) continue;
        maxch = (breite - x) / cw;
        if (maxch <= 0) continue;
        if (zeichen > maxch) zeichen = maxch;
        need = zeichen * cw * 4;
        off = y * stride + x * 4;
        if (off < 0) continue;
        /* Die LETZTE Zeile muss noch vollstaendig hineinpassen. */
        if ((long)off + (long)(zeilen - 1) * stride + need > (long)grenze)
            continue;

        if (scale != akt_scale || fg != akt_fg || bg != akt_bg) {
            memset(gueltig, 0, sizeof(gueltig));
            akt_scale = scale; akt_fg = fg; akt_bg = bg;
        }

        for (gy = 0; gy < 8; gy++) {
            erste = dst + off;
            for (c = 0; c < zeichen; c++) {
                unsigned int bits = glyphen[(glyph_off + c) * 8 + gy];
                unsigned char *vorrat = stueck[bits];
                if (!gueltig[bits]) {
                    /* Acht Bits, jedes scale Punkte breit. Ueber memcpy
                     * und nicht ueber einen uint32-Zeiger, weil ein
                     * unausgerichteter Zugriff auf ARM nicht ueberall
                     * harmlos ist - dieselbe Ueberlegung wie bei
                     * rechtecke_farben(). */
                    int b, k;
                    unsigned char *p = vorrat;
                    for (b = 0; b < 8; b++) {
                        unsigned int farbe = (bits >> b & 1u) ? fg : bg;
                        for (k = 0; k < scale; k++) {
                            memcpy(p, &farbe, 4);
                            p += 4;
                        }
                    }
                    gueltig[bits] = 1;
                }
                memcpy(erste + c * cw * 4, vorrat, (size_t)cw * 4);
            }
            /* Dieselbe Zeile scale-mal: im Streifen stehen die
             * Wiederholungen ebenfalls als dasselbe Bytemuster. */
            for (r = 1; r < scale; r++)
                memcpy(erste + (size_t)r * stride, erste, (size_t)need);
            off += (size_t)scale * stride;
        }
    }
    return 0;
}

/* ------------------------------------------------------------------
 * SCHARF VERKLEINERN (Build 175)
 * ------------------------------------------------------------------
 * Nearest-Neighbor: je Zielpunkt genau EIN Quellpunkt, ohne zu
 * mitteln. Das Ergebnis ist haerter und koerniger als das
 * Flaechenmittel darueber - und genau das ist auf einer Roehre oft
 * das bessere Bild. Pixelkunst bleibt Pixelkunst, statt zu einem
 * weichen Brei zu werden; die Maske der Roehre uebernimmt das
 * Weichzeichnen ohnehin selbst.
 *
 * Es ist ausserdem deutlich billiger: keine Summen, keine Division,
 * nur ein Zugriff je Zielpunkt.
 *
 * Die Quellindizes werden GENAUSO gerechnet wie beim Flaechenmittel
 * (ganzzahlig aus dem Verhaeltnis) - so liegen beide Verfahren auf
 * demselben Raster, und der Umschalter aendert die Bildschaerfe,
 * nicht den Bildausschnitt.
 */
int skalieren_nearest(const unsigned char *pix, int w, int h,
                      int tw, int th, unsigned char *out)
{
    int x, ty;
    int rw, ro;
    enum { MAXZIEL = 4096 };
    static int s_sx[MAXZIEL];

    if (tw <= 0 || th <= 0 || w <= 0 || h <= 0) return -1;
    if (tw > MAXZIEL) return -1;

    rw = w * 4;
    ro = tw * 4;

    /* Quellspalte je Zielspalte einmal vorrechnen - sonst steht
     * dieselbe Division in der inneren Schleife. */
    for (x = 0; x < tw; x++) {
        int sx = (int)((double)(x * w) / (double)tw);
        if (sx >= w) sx = w - 1;
        s_sx[x] = sx * 4;
    }

    for (ty = 0; ty < th; ty++) {
        int sy = (int)((double)(ty * h) / (double)th);
        const unsigned char *zeile;
        unsigned char *ziel;
        if (sy >= h) sy = h - 1;
        zeile = pix + (size_t)sy * (size_t)rw;
        ziel = out + (size_t)ty * (size_t)ro;
        for (x = 0; x < tw; x++) {
            const unsigned char *q = zeile + s_sx[x];
            unsigned char *z = ziel + x * 4;
            z[0] = q[0];
            z[1] = q[1];
            z[2] = q[2];
            z[3] = q[3];
        }
    }
    return 0;
}

/* Damit die Python-Seite pruefen kann, ob sie die passende Fassung
 * gefunden hat. Wird bei jeder inhaltlichen Aenderung hochgezaehlt.
 * 3 = skalieren_nearest() dazugekommen (Build 175).
 * 4 = fremd_zaehlen() dazugekommen (Build 209).
 * 5 = rechtecke_farben() dazugekommen (Build 219).
 * 6 = zeilen_kopieren() dazugekommen (Build 225).
 * 7 = rechtecke_maske() dazugekommen (Build 226).
 * 8 = texte_zeichnen() dazugekommen (Build 227).
 * 9 = wirbel_zeichnen() und wirbel_freigeben() dazugekommen (Build 352).
 *
 * WICHTIG BEI EINEM TEIL-UPDATE, und das ist seit Build 219 anders
 * geloest: bisher verwarf die Python-Seite jede Fassung, deren Nummer
 * nicht GENAU passte - eine alte .so neben einer neuen frontend.py
 * bedeutete also KEIN C mehr, auch nicht fuer das Verkleinern, und das
 * ist auf dem Geraet der Faktor 124. Jetzt gilt eine SPANNE (siehe
 * DRAGEND_LIB_VERSION_MIN in fe/art.py): eine 4er-Fassung wird weiter
 * voll genutzt, nur rechtecke_farben() fehlt dann und die betroffenen
 * Zeichenwege rechnen in Python. Das ist der Unterschied zwischen
 * "etwas langsamer" und "alles langsam". */
int dragend_version(void) { return 10; }

/* ------------------------------------------------------------------
 * FLAECHEN FUELLEN (Build 219)
 * ------------------------------------------------------------------
 * Der Rumpf von fb.rect(), fb.rect_rounded(), rect_rounded_schatten()
 * und karte_mit_schatten() in C. Alle vier tun am Ende dasselbe: sie
 * schreiben ZEILEN EINER FARBE in den Puffer, eine Python-Zuweisung je
 * Bildzeile.
 *
 * WARUM DAS DER NAECHSTE SCHRITT WAR: Abschnitt J des Benchs weist
 * diese vier seit Build 216 gemeinsam als "karten" aus, und auf dem
 * DE10-Nano war das der groesste benannte Posten eines Scrollschritts -
 * 47,0 ms in der Spieleliste (37 % des Schritts), 35,2 in der Galerie,
 * 28,7 auf der Hauptseite. Rund 4,7 ms je Aufruf.
 *
 * DIE SCHNITTSTELLE IST BEWUSST EINE LISTE MIT FARBE JE RECHTECK und
 * nicht "ein Rechteck, eine Farbe": eine abgerundete Ecke besteht aus
 * zwei mal radius Zeilen unterschiedlicher Breite, und eine Karte mit
 * Schatten aus Kartenflaeche UND Schattenstreifen. So wird aus jedem
 * der vier Aufrufe GENAU EIN Sprung nach C, statt eines je Zeile.
 *
 * rechtecke ist eine flache Liste aus je fuenf Werten:
 *     x, y, w, h, farbe
 * farbe sind die vier Bytes eines Bildpunktes in der Reihenfolge des
 * Bildspeichers, als 32-Bit-Wert gelesen (beide Ziele sind
 * little-endian; die Python-Seite baut ihn mit struct aus genau den
 * Bytes, die px() liefert - siehe rechtecke_farben() in fe/art.py).
 *
 * Erst wird die oberste Zeile Punkt fuer Punkt gesetzt, danach werden
 * die restlichen daraus kopiert: memcpy ist schneller als eine
 * Schleife, und es ist genau das, was die Python-Fassung mit ihrem
 * gecachten "row" tut.
 */
int rechtecke_farben(unsigned char *dst, int stride, int hoehe, int grenze,
                     const int *rechtecke, int anzahl)
{
    int i;
    if (!dst || stride <= 0 || anzahl < 0 || !rechtecke) return -1;
    for (i = 0; i < anzahl; i++) {
        int x = rechtecke[i * 5 + 0];
        int y = rechtecke[i * 5 + 1];
        int w = rechtecke[i * 5 + 2];
        int h = rechtecke[i * 5 + 3];
        unsigned int farbe = (unsigned int)rechtecke[i * 5 + 4];
        int need = w * 4;
        int y0, y1, max_rows, off, r, j;
        unsigned char *erste;

        if (x < 0 || y < 0 || need <= 0 || h <= 0) continue;
        y0 = y;
        y1 = (y + h) < hoehe ? (y + h) : hoehe;
        if (y1 <= y0) continue;
        /* Dieselbe Schranke wie in rechtecke_kopieren(): die letzte
         * Zeile, die noch VOLLSTAENDIG in den Puffer passt. */
        max_rows = abrunden_div(grenze - (x * 4) - need, stride) + 1;
        if (max_rows < y1) y1 = (max_rows > y0) ? max_rows : y0;
        if (y1 <= y0) continue;
        off = y0 * stride + x * 4;
        erste = dst + off;
        /* DIE OBERSTE ZEILE, UND DIE IST DER HEIKLE TEIL (Build 220).
         *
         * Hier stand zuerst eine Schleife, die den Farbwert Punkt fuer
         * Punkt schrieb - bei 700 Punkten also 700 Aufrufe von memcpy
         * mit vier Byte. Das ist fuer ein hohes Rechteck gleichgueltig
         * (danach folgen 899 grosse Kopien), aber seit Build 220 kommen
         * die ECKENZEILEN der abgerundeten Kaesten gebuendelt hier an -
         * und das sind rund 200 Rechtecke von je EINER Zeile. Dann
         * besteht die ganze Arbeit aus diesen Vier-Byte-Schreibvorgaengen,
         * und die Python-Fassung war mit ihrer fertig gecachten Zeile
         * schneller.
         *
         * Jetzt wird verdoppelt: vier Byte setzen, dann das Gesetzte
         * hinter sich selbst kopieren, und das immer weiter. Aus 700
         * Aufrufen werden zehn, und der letzte kopiert nur den Rest.
         * Ueber memcpy und nicht ueber einen uint32-Zeiger, weil die
         * Ausrichtung an stride und x haengt und ein unausgerichteter
         * Zugriff auf ARM nicht ueberall harmlos ist. */
        memcpy(erste, &farbe, 4);
        {
            int gesetzt = 1;                 /* in Punkten */
            while (gesetzt < w) {
                int n = (gesetzt <= w - gesetzt) ? gesetzt : (w - gesetzt);
                memcpy(erste + gesetzt * 4, erste, (size_t)n * 4);
                gesetzt += n;
            }
        }
        (void)j;
        /* Und der Rest als Kopie davon. */
        off += stride;
        for (r = y0 + 1; r < y1; r++) {
            memcpy(dst + off, erste, (size_t)need);
            off += stride;
        }
    }
    return 0;
}

/* ------------------------------------------------------------------
 * WAS HIER BEWUSST NICHT STEHT: DER BILDWAECHTER (Build 209)
 * ------------------------------------------------------------------
 * Der Waechter vergleicht seit Build 209 ganze ZEILEN statt acht
 * einzelner Bildpunkte (siehe _waechter_pruefen() in
 * fe/framebuffer.py). Ich hatte ihn zuerst hierher geholt, in der
 * Annahme, 20 Proben mal 7680 Byte seien in Python zu teuer.
 *
 * Die Messung sagt etwas anderes, und sie hat gewonnen:
 *
 *     gleich         C 0.0158 ms   Python 0.0126 ms
 *     spaeter Fund   C 0.0110 ms   Python 0.0110 ms
 *
 * Python ist sogar minimal SCHNELLER. Der Grund ist einfach und ich
 * hatte ihn uebersehen: ein Schnittvergleich auf einem bytearray
 * (mm[a:b] != soll[c:d]) IST bereits ein memcmp, und eine Zuweisung
 * ist ein memcpy - der Python-Rahmen faellt genau einmal je Probe an,
 * nicht je Byte. Zu holen war hier also nie etwas, und die
 * ctypes-Aufrufkosten fressen den Rest.
 *
 * Deshalb steht der Waechter in Python, in EINER Fassung, ohne
 * Rueckfall und ohne zwei Wege, die auseinanderlaufen koennen.
 *
 * Teuer war nur, was Python WIRKLICH je Bildpunkt anfassen muss -
 * und das ist der Zaehler gleich darunter.
 */

/* ------------------------------------------------------------------
 * FREMDE AUSGABE ZAEHLEN (Build 209)
 * ------------------------------------------------------------------
 * Der Rumpf von frontend.py::_fremdausgabe_zaehlen_py(): Bildpunkte,
 * die auf dem SCHIRM hell sind, im gezeichneten Bild aber dunkel.
 *
 * Die Richtung ist wichtig und keine Bequemlichkeit: ein blosser
 * Unterschied zwischen mm und buf entsteht auch mitten in einem
 * eigenen Bildaufbau, dann ist das Helle aber in buf. Wer nur auf
 * "ungleich" prueft, baut sich daraus ein Flackern - siehe Build 151.
 *
 * Nur der Gruenkanal (Byte 1 von 4) wird angesehen: der Prompt ist
 * weisser Text, und ein Kanal spart zwei Drittel der Arbeit. Genau
 * so macht es die Python-Fassung auch, und tools/test_c_modul.py
 * vergleicht beide.
 *
 * Rueckgabe: Zahl der Treffer, -1 bei unsinnigen Argumenten.
 */
int fremd_zaehlen(const unsigned char *mm, const unsigned char *buf,
                  int stride, int zeilen, int breite4, int hell, int dunkel)
{
    int y, x, treffer = 0;
    if (!mm || !buf || stride <= 0 || zeilen < 0 || breite4 < 0) return -1;
    for (y = 0; y < zeilen; y++) {
        const unsigned char *s = mm + (size_t)y * stride;
        const unsigned char *g = buf + (size_t)y * stride;
        if (memcmp(s, g, (size_t)breite4) == 0) continue;
        for (x = 1; x < breite4; x += 4) {
            if (s[x] > hell && g[x] <= dunkel) treffer++;
        }
    }
    return treffer;
}

/* ------------------------------------------------------------------
 * DER WIRBEL DER ZEITMASCHINE (Build 352)
 * ------------------------------------------------------------------
 * Nutzerwunsch: beim Start einer Zeitreise ein Wirbel "wie bei einer
 * Zeitreise im Rollenspiel" - weich, drehend, mit Licht in der Mitte.
 * Das braucht JEDEN Bildpunkt in jedem Bild; in Python waere das auf
 * dem DE10-Nano eine Diashow. Hier in C, in HALBER Aufloesung (je
 * Rasterzelle 2x2 Bildpunkte) - ein Viertel der Arbeit, und auf dem
 * Fernseher sieht man den Unterschied bei einem bewegten Wirbel kaum.
 *
 * ZWEI SCHRITTE:
 *   1. Einmal je Bildgroesse eine Tabelle je Rasterzelle: zwei Phasen
 *      (Abstand und Winkel zur Mitte, schon zum Muster verrechnet),
 *      Helligkeit nach aussen, Glut in der Mitte. Das ist der teure
 *      Teil (Wurzel, Winkel) und passiert nur beim ersten Bild.
 *   2. Je Bild: zwei Nachschlagungen im Sinus, eine in der Farbtafel,
 *      ein paar Multiplikationen. Keine Fliesskommarechnung.
 *
 * Die Tabelle liegt im Heap (malloc) und wird mit wirbel_freigeben()
 * zurueckgegeben, sobald der Effekt vorbei ist - 1280x720 sind rund
 * 1,4 MB, die zwischen zwei Reisen niemand braucht.
 *
 * KEINE libm: die Wurzel kommt aus einem Startwert ueber die Bits der
 * Gleitkommazahl plus Newton-Schritten, der Winkel aus einem Polynom,
 * der Sinus fuer die Tafel aus einer Reihe. Fuer ein Muster reicht das
 * mehr als aus, und die .so bleibt frei von libm-Versionen.
 *
 * t_ms  : Zeit seit Beginn in Millisekunden - die Bewegung haengt an
 *         der Zeit, nicht an der Bildnummer. Ein langsames Geraet
 *         zeigt weniger Bilder, aber denselben Wirbel zur selben Zeit.
 * blitz : 0..256, wie weit das Bild zu Weiss aufgehellt wird (256 =
 *         ganz weiss). Damit entstehen die Blitze am Anfang und Ende.
 *
 * Rueckgabe 0 = gezeichnet, -1 = unsinnige Masse, Puffer zu klein
 * oder kein Speicher (dann nimmt Python den Ringtunnel).
 */
#define WIRBEL_MAX 4096

typedef struct {
    unsigned short p1;        /* Phase der Ringe (256 = eine Welle) */
    unsigned short p2;        /* Phase der Spiralarme */
    unsigned char hell;       /* 0..255, aussen hell, innen dunkler */
    unsigned char glut;       /* 0..255, Licht in der Mitte */
} wirbel_zelle;

static wirbel_zelle *w_tab = 0;
static int w_breite = 0, w_hoehe = 0;
static unsigned char w_sinus[256];
static unsigned char w_farbe[256][3];
static int w_tafeln = 0;

static double w_wurzel(double x)
{
    float f;
    unsigned int i;
    double g;
    int k;
    if (x <= 0.0) return 0.0;
    f = (float)x;
    memcpy(&i, &f, 4);
    i = 0x1fbd1df5u + (i >> 1);          /* grober Startwert */
    memcpy(&f, &i, 4);
    g = (double)f;
    for (k = 0; k < 4; k++) g = 0.5 * (g + x / g);
    return g;
}

static double w_atan01(double z)          /* |z| <= 1 */
{
    double z2 = z * z;
    return z * (0.99997726 + z2 * (-0.33262347 + z2 * (0.19354346
           + z2 * (-0.11643287 + z2 * (0.05265332 + z2 * -0.01172120)))));
}

static double w_winkel(double y, double x)  /* wie atan2 */
{
    const double PI = 3.14159265358979323846;
    double ax = x < 0 ? -x : x, ay = y < 0 ? -y : y, a;
    if (ax == 0.0 && ay == 0.0) return 0.0;
    if (ax >= ay) a = w_atan01(ay / ax);
    else a = PI / 2.0 - w_atan01(ax / ay);
    if (x < 0) a = PI - a;
    if (y < 0) a = -a;
    return a;
}

static double w_sin(double x)             /* x in [-PI, PI] */
{
    double x2 = x * x, t = x, s = x;
    int n;
    for (n = 1; n < 9; n++) {
        t *= -x2 / (double)((2 * n) * (2 * n + 1));
        s += t;
    }
    return s;
}

static void w_tafeln_bauen(void)
{
    /* Fuenf Farben von dunkel nach hell: Nachtblau, Blau, Violett,
     * Tuerkis, fast Weiss. Dazwischen linear. */
    static const unsigned char stufen[5][3] = {
        {20, 20, 70}, {60, 40, 190}, {150, 60, 230},
        {70, 200, 240}, {220, 230, 255}};
    const double PI = 3.14159265358979323846;
    int i, k;
    for (i = 0; i < 256; i++) {
        double w = 2.0 * PI * (double)i / 256.0;
        double sv;
        int pos, ab;
        if (w > PI) w -= 2.0 * PI;
        sv = w_sin(w) * 0.5 + 0.5;
        if (sv < 0) sv = 0;
        if (sv > 1) sv = 1;
        w_sinus[i] = (unsigned char)(sv * 255.0 + 0.5);
        pos = i * 4;                       /* 0 .. 1020, 255 je Stufe */
        ab = pos / 255;
        if (ab > 3) ab = 3;
        for (k = 0; k < 3; k++) {
            int a = stufen[ab][k], b = stufen[ab + 1][k];
            int rest = pos - ab * 255;
            w_farbe[i][k] = (unsigned char)(a + (b - a) * rest / 255);
        }
    }
    w_tafeln = 1;
}

static int w_tabelle(int breite, int hoehe)
{
    const double PI2 = 6.28318530717958647692;
    int gb = (breite + 1) / 2, gh = (hoehe + 1) / 2;
    int x, y;
    double halb = breite / 2.0;
    if (w_tab && w_breite == breite && w_hoehe == hoehe) return 0;
    free(w_tab);
    w_tab = (wirbel_zelle *)malloc((size_t)gb * gh * sizeof(wirbel_zelle));
    w_breite = w_hoehe = 0;
    if (!w_tab) return -1;
    for (y = 0; y < gh; y++) {
        double dy = ((double)(2 * y + 1) - hoehe / 2.0) / halb;
        for (x = 0; x < gb; x++) {
            wirbel_zelle *z = w_tab + (size_t)y * gb + x;
            double dx = ((double)(2 * x + 1) - halb) / halb;
            double r = w_wurzel(dx * dx + dy * dy) + 1e-3;
            double a = w_winkel(dy, dx);
            double v = 0.35 / r;                        /* Wellen */
            double u = a / PI2 + 0.15 / r;              /* Spirale */
            double p2 = 6.0 * u + 4.0 * v / PI2;
            double h = r * 2.2, g = 1.0 - r * 6.0;
            if (h < 0.15) h = 0.15;
            if (h > 1.0) h = 1.0;
            if (g < 0.0) g = 0.0;
            z->p1 = (unsigned short)((unsigned long)(v * 256.0) & 0xFFFFu);
            z->p2 = (unsigned short)((unsigned long)(p2 * 256.0 + 65536.0)
                                     & 0xFFFFu);
            z->hell = (unsigned char)(h * 255.0);
            z->glut = (unsigned char)(g * 255.0);
        }
    }
    w_breite = breite;
    w_hoehe = hoehe;
    return 0;
}

void wirbel_freigeben(void)
{
    free(w_tab);
    w_tab = 0;
    w_breite = w_hoehe = 0;
}

int wirbel_zeichnen(unsigned char *dst, int stride, int grenze,
                    int breite, int hoehe, int t_ms, int blitz)
{
    int gb, gh, x, y;
    unsigned int tv, tu;
    if (!dst || breite <= 0 || hoehe <= 0) return -1;
    if (breite > WIRBEL_MAX || hoehe > WIRBEL_MAX) return -1;
    if (stride < breite * 4 || grenze < 0) return -1;
    if ((long)(hoehe - 1) * stride + (long)breite * 4 > (long)grenze)
        return -1;
    if (t_ms < 0) t_ms = 0;
    if (blitz < 0) blitz = 0;
    if (blitz > 256) blitz = 256;
    if (!w_tafeln) w_tafeln_bauen();
    if (w_tabelle(breite, hoehe) != 0) return -1;
    gb = (breite + 1) / 2;
    gh = (hoehe + 1) / 2;
    /* 2,25 Wellen und 3,68 Spiralumlaeufe je Sekunde, in 1/256 */
    tv = (unsigned int)(((unsigned long)t_ms * 576u) / 1000u);
    tu = (unsigned int)(((unsigned long)t_ms * 943u) / 1000u);
    for (y = 0; y < gh; y++) {
        int zeile = 2 * y;
        unsigned char *ziel = dst + (size_t)zeile * stride;
        const wirbel_zelle *z = w_tab + (size_t)y * gb;
        for (x = 0; x < gb; x++, z++) {
            unsigned int b = w_sinus[(z->p1 + tv) & 255u];
            unsigned int s = w_sinus[(z->p2 + tu) & 255u];
            unsigned int m = (b * 179u + s * 77u) >> 8;
            unsigned int k[3], farbe;
            int c, px = 2 * x;
            for (c = 0; c < 3; c++) {
                unsigned int v = (w_farbe[m][c] * (unsigned int)z->hell)
                                 / 255u + z->glut;
                if (v > 255u) v = 255u;
                v += ((255u - v) * (unsigned int)blitz) >> 8;
                k[c] = v;
            }
            /* Bildspeicher: B, G, R, 0 */
            farbe = k[2] | (k[1] << 8) | (k[0] << 16);
            memcpy(ziel + (size_t)px * 4, &farbe, 4);
            if (px + 1 < breite)
                memcpy(ziel + (size_t)(px + 1) * 4, &farbe, 4);
        }
        if (zeile + 1 < hoehe)
            memcpy(ziel + stride, ziel, (size_t)breite * 4);
    }
    return 0;
}

/* ------------------------------------------------------------------
 * EIN ZEICHENSCHRITT, EIN AUFTRAG (Build 445)
 * ------------------------------------------------------------------
 * WORUM ES GEHT. Ein Schritt in der Galerie kostet auf dem DE10-Nano
 * rund 43 ms (Bench 32, Abschnitt J). Die Bytes, die dabei bewegt
 * werden, erklaeren davon 13. Der Rest hat zwei Gruende:
 *
 *   1. rund zwanzig einzelne Spruenge nach C, jeder mit einem Grundpreis
 *      von etwa einer halben Millisekunde (Abschnitt I.3);
 *   2. dieselben Bildpunkte werden mehrfach geschrieben - erst der
 *      Hintergrund, dann die Karte, dann das Cover, dann der Text - und
 *      danach noch einmal gelesen und auf den Schirm kopiert. Dazwischen
 *      liegen Megabytes, sie sind also nie mehr im Zwischenspeicher der
 *      CPU (512 KB).
 *
 * JETZT sammelt Python den ganzen Schritt als Liste, und hier wird er in
 * einem Zug ausgefuehrt, Bildzeile fuer Bildzeile. Fuer jede Zeile steht
 * vorher fest, welcher Auftrag wo OBEN liegt: jeder Bildpunkt wird genau
 * einmal geschrieben, und zwar gleich der richtige. Danach geht die Zeile
 * sofort auf den Schirm - sie liegt dann noch im Zwischenspeicher.
 *
 * Alle Auftraege sind DECKEND. Das Ergebnis ist deshalb Byte fuer Byte
 * dasselbe, als haette man sie nacheinander ausgefuehrt; genau das prueft
 * tools/test_auftrag_445.py mit Zufallsauftraegen.
 *
 * Neun Werte je Auftrag (64 Bit, weil Adressen darin stehen):
 *     art, x, y, b, h, p1, p2, p3, p4
 *  1 KOPIE  b, h in Punkten;  p1 Quelle im selben Raster wie das Ziel,
 *           p2 ihre Laenge
 *  2 ZEILEN b in BYTE;        p1 Quelle (dicht gepackt), p2 ihre
 *           Schrittweite, p3 ihre Laenge
 *  3 FARBE  b, h in Punkten;  p1 Farbwert
 *  4 TEXT   b Zeichen, h Schriftstufe; p1 Schriftbytes (8 je Zeichen),
 *           p2 ihre Laenge, p3 Farbe, p4 Hintergrund
 *
 * Beschnitten wird wie in den einzelnen Funktionen weiter oben. Passt
 * etwas nicht in den Plan (ein Auftrag ueber den rechten Rand, kein
 * Speicher), wird die Liste mit eben diesen Funktionen der Reihe nach
 * ausgefuehrt - langsamer, aber richtig.
 */
#include <stdint.h>

#define A_WERTE 9
#define A_KOPIE 1
#define A_ZEILEN 2
#define A_FARBE 3
#define A_TEXT 4
#define AUF_MAXSTUFE 64

typedef uint32_t __attribute__((may_alias)) punkt_t;

typedef struct {
    int art, x0, x1, y0, y1;          /* Punkte, Ende ausschliesslich */
    const unsigned char *q;           /* KOPIE: Quelle; ZEILEN: ab Zeile y0 */
    int q_schritt;
    unsigned int farbe, grund;
    int stufe, gy;
    unsigned char *zeile;             /* TEXT: die fertige Bildzeile */
    int zeile_len;
} auftrag_t;

typedef struct { int a, b, wer; } stueck_t;

static struct {
    auftrag_t *auf;
    int *kanten, *aktiv, *folge;
    stueck_t *stuecke, *zu, *raus;
    unsigned char *text;
    int platz;
    long text_platz;
} plan;

static int plan_platz(int n, long text)
{
    if (n > plan.platz) {
        int neu = n + 256;
        void *p;
        /* Je Zeile hoechstens 2n+1 sichtbare Stuecke bei n Auftraegen. */
        if (!(p = realloc(plan.auf, sizeof(auftrag_t) * neu))) return -1;
        plan.auf = p;
        if (!(p = realloc(plan.kanten, sizeof(int) * 2 * neu))) return -1;
        plan.kanten = p;
        if (!(p = realloc(plan.aktiv, sizeof(int) * neu))) return -1;
        plan.aktiv = p;
        if (!(p = realloc(plan.folge, sizeof(int) * neu))) return -1;
        plan.folge = p;
        if (!(p = realloc(plan.stuecke, sizeof(stueck_t) * (2 * neu + 2))))
            return -1;
        plan.stuecke = p;
        if (!(p = realloc(plan.zu, sizeof(stueck_t) * (neu + 2)))) return -1;
        plan.zu = p;
        if (!(p = realloc(plan.raus, sizeof(stueck_t) * (neu + 2)))) return -1;
        plan.raus = p;
        plan.platz = neu;
    }
    if (text > plan.text_platz) {
        void *p = realloc(plan.text, (size_t)text + 16384);
        if (!p) return -1;
        plan.text = p;
        plan.text_platz = text + 16384;
    }
    return 0;
}

static int kante_cmp(const void *a, const void *b)
{
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}

static int folge_cmp(const void *a, const void *b)
{
    int i = *(const int *)a, j = *(const int *)b;
    int x = plan.auf[i].y0, y = plan.auf[j].y0;
    if (x != y) return (x > y) - (x < y);
    return (i > j) - (i < j);
}

static const unsigned char *adr(long long v)
{
    return (const unsigned char *)(uintptr_t)v;
}

/* Eine Schriftstufe ueber TEXT_MAXSCALE (die Titelzeile "DRAGEND" steht
 * auf 1080p in Stufe 9) kann texte_zeichnen() nicht - fuer den Rueckfall
 * hier Punkt fuer Punkt. */
static void grosser_text(unsigned char *dst, int stride, int grenze,
                         int breite, int hoehe, const long long *a)
{
    const unsigned char *g = adr(a[5]);
    int x = (int)a[1], y = (int)a[2], n = (int)a[3], s = (int)a[4];
    int zy, zx;
    if (s > AUF_MAXSTUFE || n <= 0 || (long long)n * 8 > a[6]) return;
    if (x < 0 || y < 0 || y + 8 * s > hoehe) return;
    if (n > (breite - x) / (8 * s)) n = (breite - x) / (8 * s);
    if (n <= 0 || (long)(y + 8 * s) * stride > (long)grenze) return;
    for (zy = 0; zy < 8 * s; zy++) {
        unsigned char *p = dst + (long)(y + zy) * stride + x * 4;
        for (zx = 0; zx < n * 8 * s; zx++, p += 4) {
            unsigned int bits = g[zx / (8 * s) * 8 + zy / s];
            unsigned int f = (unsigned int)
                ((bits >> (zx / s % 8) & 1u) ? a[7] : a[8]);
            memcpy(p, &f, 4);
        }
    }
}

/* Der Rueckfall: einer nach dem anderen, mit den Funktionen von oben. */
static int der_reihe_nach(unsigned char *dst, int stride, int hoehe,
                          int breite, int grenze, const long long *a,
                          int anzahl, unsigned char *schirm,
                          const int *flips, int nflips)
{
    int i;
    for (i = 0; i < anzahl; i++, a += A_WERTE) {
        int r[5];
        r[0] = (int)a[1]; r[1] = (int)a[2]; r[2] = (int)a[3];
        r[3] = (int)a[4]; r[4] = 0;
        if (a[0] == A_KOPIE) {
            int g = a[6] < grenze ? (int)a[6] : grenze;
            rechtecke_kopieren(adr(a[5]), dst, stride, hoehe, g, r, 1);
        } else if (a[0] == A_ZEILEN) {
            zeilen_kopieren(dst, stride, grenze, adr(a[5]), (int)a[6],
                            (int)a[7], r[0], r[1], r[2], r[3]);
        } else if (a[0] == A_FARBE) {
            r[4] = (int)(unsigned int)a[5];
            rechtecke_farben(dst, stride, hoehe, grenze, r, 1);
        } else if (a[0] == A_TEXT) {
            int t[7];
            t[0] = r[0]; t[1] = r[1]; t[2] = 0; t[3] = r[2]; t[4] = r[3];
            t[5] = (int)(unsigned int)a[7]; t[6] = (int)(unsigned int)a[8];
            if (t[4] <= TEXT_MAXSCALE)
                texte_zeichnen(dst, stride, grenze, breite, hoehe, adr(a[5]),
                               (int)a[6], t, 1);
            else
                grosser_text(dst, stride, grenze, breite, hoehe, a);
        }
    }
    if (schirm && nflips > 0)
        return rechtecke_kopieren(dst, schirm, stride, hoehe, grenze,
                                  flips, nflips);
    return 0;
}

/* Einen Auftrag pruefen und beschneiden. 1 = zeichnen, 0 = nichts zu
 * tun, -1 = passt nicht in den Plan. */
static int auftrag_lesen(const long long *a, auftrag_t *z, int spunkte,
                         int hoehe, int breite, int grenze)
{
    int x = (int)a[1], y = (int)a[2], b = (int)a[3], h = (int)a[4];
    int zeilen = grenze / (spunkte * 4);      /* volle Zeilen im Ziel */
    z->art = (int)a[0];
    z->zeile = 0;
    z->gy = -1;
    if (z->art == A_KOPIE) {
        int qz = (int)(a[6] / (spunkte * 4));
        if (x < 0 || b <= 0) return 0;
        if (qz < zeilen) zeilen = qz;
        z->q = adr(a[5]);
        z->q_schritt = spunkte * 4;
        z->x0 = x; z->x1 = x + b;
        z->y0 = y > 0 ? y : 0;
        z->y1 = y + h < hoehe ? y + h : hoehe;
    } else if (z->art == A_FARBE) {
        if (x < 0 || y < 0 || b <= 0 || h <= 0) return 0;
        z->farbe = (unsigned int)a[5];
        z->x0 = x; z->x1 = x + b;
        z->y0 = y;
        z->y1 = y + h < hoehe ? y + h : hoehe;
    } else if (z->art == A_ZEILEN) {
        int passt;
        if (x < 0 || y < 0 || b <= 0 || h <= 0 || a[6] <= 0) return 0;
        if (b % 4) return -1;
        passt = abrunden_div((int)a[7] - b, (int)a[6]) + 1;
        if (passt < h) h = passt;
        z->q = adr(a[5]);
        z->q_schritt = (int)a[6];
        z->x0 = x; z->x1 = x + b / 4;
        z->y0 = y; z->y1 = y + h;
    } else if (z->art == A_TEXT) {
        int maxch;
        if (h < 1 || h > AUF_MAXSTUFE || b < 0) return -1;
        if (b == 0) return 0;
        if ((long long)b * 8 > a[6]) return -1;
        if (x < 0 || y < 0 || y + 8 * h > hoehe) return 0;
        maxch = (breite - x) / (8 * h);
        if (maxch <= 0) return 0;
        if (b > maxch) b = maxch;
        if (y + 8 * h > zeilen) return -1;
        z->q = adr(a[5]);
        z->stufe = h;
        z->farbe = (unsigned int)a[7];
        z->grund = (unsigned int)a[8];
        z->x0 = x; z->x1 = x + b * 8 * h;
        z->y0 = y; z->y1 = y + 8 * h;
        z->zeile_len = b * 8 * h * 4;
    } else {
        return -1;
    }
    if (z->x1 > spunkte) return -1;      /* liefe in die naechste Zeile */
    if (z->y1 > zeilen) z->y1 = zeilen;
    if (z->y1 <= z->y0) return 0;
    return 1;
}

/* Die Schriftzeile gy eines Textes als fertige Bildpunkte. */
static void text_zeile(auftrag_t *z, int gy)
{
    punkt_t *p = (punkt_t *)z->zeile;
    int zeichen = (z->x1 - z->x0) / (8 * z->stufe);
    int c, b, k, s = z->stufe;
    for (c = 0; c < zeichen; c++) {
        unsigned int bits = z->q[c * 8 + gy];
        for (b = 0; b < 8; b++) {
            unsigned int f = (bits >> b & 1u) ? z->farbe : z->grund;
            for (k = 0; k < s; k++) *p++ = f;
        }
    }
    z->gy = gy;
}

int auftraege_ausfuehren(unsigned char *dst, int stride, int hoehe,
                         int breite, int grenze, const long long *auftraege,
                         int anzahl, unsigned char *schirm,
                         const int *flips, int nflips)
{
    int i, k, n = 0, nk = 0, naktiv = 0, naechster = 0, spunkte;
    long text = 0;
    if (!dst || stride <= 0 || hoehe <= 0 || anzahl < 0 || nflips < 0)
        return -1;
    if ((anzahl && !auftraege) || (nflips && !flips)) return -1;
    if (!schirm) nflips = 0;
    spunkte = stride / 4;
    if (stride % 4 || breite > spunkte || plan_platz(anzahl + nflips, 0))
        goto einzeln;

    for (i = 0; i < anzahl; i++) {
        int r = auftrag_lesen(auftraege + (long)i * A_WERTE, &plan.auf[n],
                              spunkte, hoehe, breite, grenze);
        if (r < 0) goto einzeln;
        if (!r) continue;
        if (plan.auf[n].art == A_TEXT) text += plan.auf[n].zeile_len;
        plan.kanten[nk++] = plan.auf[n].y0;
        plan.kanten[nk++] = plan.auf[n].y1;
        n++;
    }
    for (i = 0; i < nflips; i++) {
        const int *f = flips + i * 4;
        if (f[0] < 0 || f[1] < 0 || f[2] <= 0 || f[3] <= 0
            || f[0] + f[2] > spunkte || f[1] + f[3] > hoehe
            || (long)(f[1] + f[3]) * stride > (long)grenze) goto einzeln;
        plan.kanten[nk++] = f[1];
        plan.kanten[nk++] = f[1] + f[3];
    }
    if (!nk) return 0;
    if (plan_platz(0, text)) goto einzeln;
    text = 0;
    for (i = 0; i < n; i++) {
        plan.folge[i] = i;
        if (plan.auf[i].art == A_TEXT) {
            plan.auf[i].zeile = plan.text + text;
            text += plan.auf[i].zeile_len;
        }
    }
    qsort(plan.kanten, (size_t)nk, sizeof(int), kante_cmp);
    qsort(plan.folge, (size_t)n, sizeof(int), folge_cmp);

    for (k = 0; k + 1 < nk; k++) {
        int y0 = plan.kanten[k], y1 = plan.kanten[k + 1];
        int nst = 0, nzu = 0, nraus = 0, y;
        if (y1 <= y0) continue;
        /* Wer hier noch oder ab hier gilt, nach Auftragsnummer. */
        for (i = 0, y = 0; i < naktiv; i++)
            if (plan.auf[plan.aktiv[i]].y1 > y0)
                plan.aktiv[y++] = plan.aktiv[i];
        naktiv = y;
        while (naechster < n && plan.auf[plan.folge[naechster]].y0 <= y0) {
            int neu = plan.folge[naechster++];
            for (i = naktiv; i > 0 && plan.aktiv[i - 1] > neu; i--)
                plan.aktiv[i] = plan.aktiv[i - 1];
            plan.aktiv[i] = neu;
            naktiv++;
        }
        /* Vom letzten zum ersten: was schon zugedeckt ist, entfaellt.
         * plan.zu ist sortiert und ueberschneidungsfrei. */
        for (i = naktiv - 1; i >= 0; i--) {
            const auftrag_t *z = &plan.auf[plan.aktiv[i]];
            int a = z->x0, e = z->x1, von = 0, bis, j;
            while (von < nzu && plan.zu[von].b < a) von++;
            bis = von;
            j = a;
            while (bis < nzu && plan.zu[bis].a <= e) {
                if (plan.zu[bis].a > j) {
                    stueck_t *s = &plan.stuecke[nst++];
                    s->a = j; s->b = plan.zu[bis].a; s->wer = plan.aktiv[i];
                }
                if (plan.zu[bis].b > j) j = plan.zu[bis].b;
                if (plan.zu[bis].a < a) a = plan.zu[bis].a;
                bis++;
            }
            if (j < e) {
                stueck_t *s = &plan.stuecke[nst++];
                s->a = j; s->b = e; s->wer = plan.aktiv[i];
                j = e;
            }
            if (j > e) e = j;
            /* [von, bis) wird zu einem Eintrag [a, e) */
            if (bis == von) {
                memmove(plan.zu + von + 1, plan.zu + von,
                        sizeof(stueck_t) * (size_t)(nzu - von));
                nzu++;
            } else if (bis - von > 1) {
                memmove(plan.zu + von + 1, plan.zu + bis,
                        sizeof(stueck_t) * (size_t)(nzu - bis));
                nzu -= bis - von - 1;
            }
            plan.zu[von].a = a;
            plan.zu[von].b = e;
        }
        /* Was von diesen Zeilen auf den Schirm geht, zusammengefasst. */
        for (i = 0; i < nflips; i++) {
            const int *f = flips + i * 4;
            int a = f[0], e = f[0] + f[2], von = 0, bis;
            if (f[1] > y0 || f[1] + f[3] <= y0) continue;
            while (von < nraus && plan.raus[von].b < a) von++;
            bis = von;
            while (bis < nraus && plan.raus[bis].a <= e) {
                if (plan.raus[bis].a < a) a = plan.raus[bis].a;
                if (plan.raus[bis].b > e) e = plan.raus[bis].b;
                bis++;
            }
            if (bis == von) {
                memmove(plan.raus + von + 1, plan.raus + von,
                        sizeof(stueck_t) * (size_t)(nraus - von));
                nraus++;
            } else if (bis - von > 1) {
                memmove(plan.raus + von + 1, plan.raus + bis,
                        sizeof(stueck_t) * (size_t)(nraus - bis));
                nraus -= bis - von - 1;
            }
            plan.raus[von].a = a;
            plan.raus[von].b = e;
        }
        if (!nst && !nraus) continue;
        for (y = y0; y < y1; y++) {
            unsigned char *zl = dst + (long)y * stride;
            for (i = 0; i < nst; i++) {
                const stueck_t *s = &plan.stuecke[i];
                auftrag_t *z = &plan.auf[s->wer];
                unsigned char *ziel = zl + (long)s->a * 4;
                size_t len = (size_t)(s->b - s->a) * 4;
                if (z->art == A_KOPIE) {
                    memcpy(ziel, z->q + (long)y * stride + (long)s->a * 4,
                           len);
                } else if (z->art == A_ZEILEN) {
                    memcpy(ziel, z->q + (long)(y - z->y0) * z->q_schritt
                                 + (long)(s->a - z->x0) * 4, len);
                } else if (z->art == A_FARBE) {
                    punkt_t *p = (punkt_t *)ziel;
                    punkt_t f = z->farbe;
                    int m = s->b - s->a, j;
                    for (j = 0; j < m; j++) p[j] = f;
                } else {
                    int gy = (y - z->y0) / z->stufe;
                    if (gy != z->gy) text_zeile(z, gy);
                    memcpy(ziel, z->zeile + (long)(s->a - z->x0) * 4, len);
                }
            }
            for (i = 0; i < nraus; i++)
                memcpy(schirm + (long)y * stride + (long)plan.raus[i].a * 4,
                       zl + (long)plan.raus[i].a * 4,
                       (size_t)(plan.raus[i].b - plan.raus[i].a) * 4);
        }
    }
    return 0;
einzeln:
    return der_reihe_nach(dst, stride, hoehe, breite, grenze, auftraege,
                          anzahl, schirm, flips, nflips);
}
