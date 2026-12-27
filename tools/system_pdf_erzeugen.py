#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Baut "Das Systemmenue erklaert" (Build 357) - Variante C.

Aus tools/system_erklaert.py entsteht docs/Dragend_System_erklaert.html
und, mit --pdf, docs/Dragend_System_erklaert.pdf (Playwright/Chromium,
auf dem PC oder im Pruefstand - nicht auf dem MiSTer).

VARIANTE C (vom Nutzer gewaehlt): je Menuepunkt eine Karte - links ein
kleiner Bildschirm mit der markierten Menuezeile und ihren Nachbarn,
rechts Name, Erklaerung und Marken (Vorgabe, wirkt sofort / nach
Neustart, braucht Netzwerk, nur HDMI, erscheint nicht immer).

DIE SEITEN ENTSTEHEN IM BROWSER. Die Karten sind verschieden hoch; ein
kleines Skript in der Seite verteilt sie auf A4-Seiten, so dass keine
Karte zerschnitten wird, jede Gruppe auf einer neuen Seite beginnt und
unten "Seite n / N" steht. Ohne Skript (Pruefstand, Texteditor) ist die
HTML-Datei ein einfacher Fluss - derselbe Inhalt.

Die HTML-Datei haengt nur an den Texten, nicht an Datum oder Build:
tools/test_system_erklaert.py erzeugt sie neu und vergleicht.

ZWEI SPRACHEN: die englische Fassung (docs/Dragend_System_explained_EN)
entsteht im selben Lauf, ihre Texte stehen in tools/system_erklaert_en.py.

Aufruf:
    python3 tools/system_pdf_erzeugen.py          # nur HTML
    python3 tools/system_pdf_erzeugen.py --pdf    # HTML und PDF
"""
import html
import os
import sys

_HIER = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HIER)
sys.path.insert(0, _HIER)
import system_erklaert as SE                             # noqa: E402
import system_erklaert_en as SE_EN                       # noqa: E402
import fe.menue_ordnung as ORDNUNG                       # noqa: E402
from fe.translations import TRANSLATIONS                 # noqa: E402

HTML_DATEI = os.path.join(_REPO, "docs", "Dragend_System_erklaert.html")
PDF_DATEI = os.path.join(_REPO, "docs", "Dragend_System_erklaert.pdf")
TITEL = "Das Systemmenü erklärt"
HTML_DATEI_EN = os.path.join(_REPO, "docs", "Dragend_System_explained_EN.html")
PDF_DATEI_EN = os.path.join(_REPO, "docs", "Dragend_System_explained_EN.pdf")


class De(object):
    """Alles, was auf der Seite steht und nicht zu einem Eintrag gehoert"""
    lang, titel = "de", TITEL
    marken, vom_geraet = SE.MARKEN, SE.VOM_GERAET
    aktion, vorgabe = "Aktion", "Vorgabe: %s"
    erscheint = "Erscheint nur, %s."
    seite, fortsetzung = "Seite ", " · Fortsetzung"
    je_karte = "je nach Karte"
    beispiel = "Vorgabe: AN"
    nach_installation = "so steht es nach der Installation"
    ist_aktion = "ein Punkt, der etwas tut oder öffnet – kein Schalter"
    marken_erklaert = {
        "sofort": "die Änderung gilt gleich",
        "neustart": "gilt erst nach dem nächsten Neustart",
        "netz": "braucht eine Internet- bzw. Netzwerkverbindung",
        "hdmi": "erscheint nur im HDMI-Betrieb",
        "bedingt": "steht nur unter einer Bedingung im Menü – sie "
                   "steht auf der Karte"}
    unter = ('Jeder Punkt unter '
             '<b>System</b> auf einer Karte: links, wo er im Menü steht, '
             'rechts, was er tut. Die Gruppen kommen in der Reihenfolge des '
             'Menüs. Was hinter einem Punkt steht („AN“, „1x“, „Liste“), '
             'zeigt im Menü den jetzigen Stand; ein Druck darauf schaltet '
             'weiter.')
    die_marken, die_gruppen = "Die Marken", "Die Gruppen"
    geraet_intro = ('Drei Gruppen hängen von deiner Karte '
                    'ab – was dort liegt, steht dort.')
    geraet_name = "Vom Gerät"

    @staticmethod
    def gruppen():
        return SE.GRUPPEN


class En(De):
    lang, titel = "en", SE_EN.TITEL
    marken, vom_geraet = SE_EN.MARKEN, SE_EN.VOM_GERAET
    aktion, vorgabe = "Action", "Default: %s"
    erscheint = "Only shown %s."
    seite, fortsetzung = "Page ", " · continued"
    je_karte = "depends on the card"
    beispiel = "Default: ON"
    nach_installation = "how it is set after installation"
    ist_aktion = "an entry that does or opens something – not a switch"
    marken_erklaert = {
        "sofort": "the change applies right away",
        "neustart": "only applies after the next restart",
        "netz": "needs an internet or network connection",
        "hdmi": "only appears when running on HDMI",
        "bedingt": "is only in the menu under a condition – the card "
                   "says which"}
    unter = ('Every entry under <b>System</b> on a card: on the left where '
             'it is in the menu, on the right what it does. The groups come '
             'in the order of the menu. What follows an entry (“ON”, “1x”, '
             '“list”) shows the current state in the menu; pressing it '
             'moves on to the next one.')
    die_marken, die_gruppen = "The tags", "The groups"
    geraet_intro = ('Three groups depend on your card – they show what is '
                    'on it.')
    geraet_name = "From the device"

    @staticmethod
    def gruppen():
        return SE_EN.gruppen()

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #12141b; }
body { color: #dfe3ec; font-family: "DejaVu Sans", sans-serif; font-size: 10pt; }
.seite { width: 210mm; height: 297mm; padding: 14mm 15mm 16mm; position: relative;
         overflow: hidden; page-break-after: always; break-after: page; }
.seite:last-child { page-break-after: auto; break-after: auto; }
.rahmen { position: absolute; left: 6mm; right: 6mm; top: 6mm; bottom: 6mm;
          border: 1.4pt solid #3f7be8; border-radius: 2mm; pointer-events: none; }
.kopf { display: flex; justify-content: space-between; align-items: baseline;
        border-bottom: 1pt solid #3f7be8; padding-bottom: 2mm; margin-bottom: 4mm; }
.kopf h1 { font-family: "DejaVu Sans Mono", monospace; color: #5b93ff; font-size: 16pt;
           margin: 0; letter-spacing: .5pt; text-transform: uppercase; }
.kopf .rechts { font-family: "DejaVu Sans Mono", monospace; color: #9aa3b5; font-size: 8.5pt; }
.fuss { position: absolute; left: 15mm; right: 15mm; bottom: 9mm; display: flex;
        justify-content: space-between; font-family: "DejaVu Sans Mono", monospace;
        font-size: 7.5pt; color: #7d8597; border-top: .6pt solid #2b3040; padding-top: 1.5mm; }
.inhalt { position: absolute; left: 15mm; right: 15mm; top: 30mm; bottom: 20mm; }
.gruppe-intro { color: #9aa3b5; font-size: 9.5pt; margin: 0 0 4mm; line-height: 1.4; }
.karte { display: grid; grid-template-columns: 62mm 1fr; gap: 5mm; background: #1b1f2b;
         border: .8pt solid #2e3547; border-radius: 2mm; padding: 3.5mm 4mm; margin-bottom: 4mm;
         break-inside: avoid; page-break-inside: avoid; }
.tv { background: #0b0d12; border: 2mm solid #2a2d36; border-radius: 3mm; padding: 2mm 2mm;
      font-family: "DejaVu Sans Mono", monospace; font-size: 6.3pt; color: #8d96a8;
      line-height: 1.85; align-self: start; min-height: 25mm; }
.tv .ti { color: #fff; font-weight: bold; font-size: 7pt; margin-bottom: .6mm;
          text-transform: uppercase; }
.tv .z { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tv .an { background: #7a6ad6; color: #fff; padding: 0 1mm; border-radius: .6mm; }
.karte h2 { margin: 0 0 1.4mm; font-size: 11.5pt; color: #fff; }
.karte p { margin: 0 0 1.8mm; line-height: 1.42; }
.karte .bed { font-style: italic; color: #b9a46a; font-size: 9pt; }
.marken { display: flex; flex-wrap: wrap; gap: 1.5mm; }
.marke { font-size: 7.4pt; padding: .5mm 1.8mm; border-radius: 1mm; border: .6pt solid;
         font-family: "DejaVu Sans Mono", monospace; }
.m-vg { color: #8fd18f; border-color: #3d7a3d; }
.m-akt { color: #b8c0d0; border-color: #4a5266; }
.m-sofort { color: #8fb3ff; border-color: #34508a; }
.m-neustart { color: #f08080; border-color: #8a3c3c; }
.m-netz { color: #f0a868; border-color: #8a5a2c; }
.m-hdmi { color: #d8a0f0; border-color: #6a3c8a; }
.m-bedingt { color: #e8c46a; border-color: #7a6a2c; }
.titelseite h1 { font-family: "DejaVu Sans Mono", monospace; color: #5b93ff; font-size: 26pt;
                 margin: 30mm 0 4mm; }
.titelseite .unter { color: #9aa3b5; font-size: 11pt; margin-bottom: 10mm; line-height: 1.5; }
.titelseite h3 { color: #fff; font-size: 11pt; margin: 8mm 0 3mm; }
.legende { display: grid; grid-template-columns: 45mm 1fr; gap: 2.2mm 4mm; align-items: center;
           font-size: 9.5pt; }
.uebersicht { width: 100%; border-collapse: collapse; font-size: 10pt; }
.uebersicht td { padding: 1.6mm 2mm; border-bottom: .5pt solid #2b3040; }
.uebersicht td.n { text-align: right; color: #9aa3b5; font-family: "DejaVu Sans Mono", monospace; }
.geraet { background: #1b1f2b; border: .8pt solid #2e3547; border-radius: 2mm; padding: 3.5mm 4mm;
          margin-bottom: 4mm; break-inside: avoid; }
.geraet h2 { margin: 0 0 1.4mm; font-size: 11.5pt; color: #fff; }
"""

# Verteilt die Bloecke auf A4-Seiten (siehe Kopfkommentar).
JS = """
(function () {
  var quelle = document.getElementById('fluss');
  if (!quelle) return;
  var ziel = document.getElementById('seiten');
  var gruppen = quelle.querySelectorAll('section.gruppe');
  var seiten = [];
  function neueSeite(name, rechts) {
    var s = document.createElement('div');
    s.className = 'seite';
    s.innerHTML = '<div class="rahmen"></div><div class="kopf"><h1></h1>' +
      '<span class="rechts"></span></div><div class="inhalt"></div>' +
      '<div class="fuss"><span>Dragend · @TITEL@</span><span class="nr"></span></div>';
    s.querySelector('h1').textContent = name;
    s.querySelector('.rechts').textContent = rechts;
    ziel.appendChild(s);
    seiten.push(s);
    return s.querySelector('.inhalt');
  }
  var titel = document.querySelector('#titel .seite');
  if (titel) { ziel.appendChild(titel); seiten.push(titel); }
  for (var g = 0; g < gruppen.length; g++) {
    var sec = gruppen[g];
    var name = sec.getAttribute('data-name');
    var pfad = sec.getAttribute('data-pfad');
    var bloecke = Array.prototype.slice.call(sec.children);
    var inhalt = neueSeite(name, pfad);
    for (var b = 0; b < bloecke.length; b++) {
      var bl = bloecke[b];
      inhalt.appendChild(bl);
      if (inhalt.scrollHeight > inhalt.clientHeight + 1 && inhalt.children.length > 1) {
        inhalt.removeChild(bl);
        inhalt = neueSeite(name, pfad + '@FORTSETZUNG@');
        inhalt.appendChild(bl);
      }
    }
  }
  quelle.parentNode.removeChild(quelle);
  for (var i = 0; i < seiten.length; i++) {
    var nr = seiten[i].querySelector('.nr');
    if (nr) nr.textContent = '@SEITE@' + (i + 1) + ' / ' + seiten.length;
  }
  document.body.setAttribute('data-seiten', String(seiten.length));
})();
"""


def e(text):
    return html.escape(str(text), quote=True)


def _tv(gruppe, eintraege, i):
    """Der kleine Bildschirm: bis zu zwei Zeilen davor, die markierte,
    eine danach - wie im Menue."""
    von = max(0, i - 2)
    bis = min(len(eintraege), von + 4)
    von = max(0, bis - 4)
    zeilen = []
    for k in range(von, bis):
        t = e(eintraege[k]["titel"])
        if k == i:
            zeilen.append('<div class="z"><span class="an">%s</span></div>' % t)
        else:
            zeilen.append('<div class="z">%s</div>' % t)
    return ('<div class="tv"><div class="ti">%s</div>%s</div>'
            % (e(gruppe), "".join(zeilen)))


def _marken(eintrag, S=De):
    m = []
    if eintrag.get("vorgabe") is None:
        m.append('<span class="marke m-akt">%s</span>' % S.aktion)
    else:
        m.append('<span class="marke m-vg">%s</span>'
                 % (S.vorgabe % e(eintrag["vorgabe"])))
    for k in eintrag.get("marken", ()):
        text, klasse = S.marken[k]
        m.append('<span class="marke m-%s">%s</span>' % (klasse, e(text)))
    return '<div class="marken">%s</div>' % "".join(m)


def karte(gruppe, eintraege, i, S=De):
    x = eintraege[i]
    # Build 468: was im Unterordner steht, zeigt auch der kleine Bildschirm dort
    schluessel, tief = ORDNUNG.platz(x["kinds"][0])
    if schluessel:
        eintraege = [y for y in eintraege
                     if ORDNUNG.platz(y["kinds"][0])[1] == tief]
        i = eintraege.index(x)
    if tief:
        gruppe = "%s → %s" % (gruppe, TRANSLATIONS[
            ORDNUNG.MEHR.get(schluessel, "sys_mehr")][S.lang])
    bed = ""
    if "bedingt" in x.get("marken", ()):
        bed = '<p class="bed">%s</p>' % (S.erscheint % e(x["bedingt"]))
    return ('<div class="karte" data-kinds="%s">%s<div><h2>%s</h2><p>%s</p>%s%s'
            '</div></div>' % (e(" ".join(x["kinds"])), _tv(gruppe, eintraege, i),
                              e(x["titel"]), e(x["text"]), bed, _marken(x, S)))


def titelseite(S=De):
    zeilen = []
    for _s, name, _intro, eintraege in S.gruppen():
        zeilen.append('<tr><td>%s</td><td class="n">%d</td></tr>'
                      % (e(name), len(eintraege)))
    zeilen.append('<tr><td>Cores, Standalone, Scripts</td>'
                  '<td class="n">%s</td></tr>' % S.je_karte)
    legende = [
        ('<span class="marke m-vg">%s</span>' % S.beispiel,
         S.nach_installation),
        ('<span class="marke m-akt">%s</span>' % S.aktion, S.ist_aktion),
    ]
    for k in ("sofort", "neustart", "netz", "hdmi", "bedingt"):
        text, klasse = S.marken[k]
        legende.append(('<span class="marke m-%s">%s</span>' % (klasse, e(text)),
                        S.marken_erklaert[k]))
    return ('<div id="titel"><div class="seite titelseite"><div class="rahmen">'
            '</div><h1>%s</h1><div class="unter">%s</div>'
            '<h3>%s</h3><div class="legende">%s</div>'
            '<h3>%s</h3><table class="uebersicht">%s</table>'
            '<div class="fuss"><span>Dragend · %s</span><span class="nr">'
            '</span></div></div></div>'
            % (e(S.titel), S.unter, S.die_marken,
               "".join('<span>%s</span><span>%s</span>' % (m, e(t))
                       for m, t in legende),
               S.die_gruppen, "".join(zeilen), e(S.titel)))


def html_bauen(S=De):
    teile = []
    for schluessel, name, intro, eintraege in S.gruppen():
        bl = ['<p class="gruppe-intro">%s</p>' % e(intro)]
        bl += [karte(name, eintraege, i, S) for i in range(len(eintraege))]
        teile.append('<section class="gruppe" data-name="%s" data-pfad="%s" '
                     'data-schluessel="%s">%s</section>'
                     % (e(name), e("System → " + name if schluessel != "sys_direkt"
                                  else "System"), e(schluessel),
                        "".join(bl)))
    geraet = ['<p class="gruppe-intro">%s</p>' % S.geraet_intro]
    for name, text in S.vom_geraet:
        geraet.append('<div class="geraet"><h2>%s</h2><p>%s</p></div>'
                      % (e(name), e(text)))
    teile.append('<section class="gruppe" data-name="%s" '
                 'data-pfad="System → Cores · Standalone · Scripts">%s</section>'
                 % (S.geraet_name, "".join(geraet)))
    js = JS.replace("@TITEL@", S.titel).replace(
        "@FORTSETZUNG@", S.fortsetzung).replace("@SEITE@", S.seite)
    return ('<!doctype html>\n<html lang="%s"><head><meta charset="utf-8">'
            '<title>Dragend – %s</title><style>%s</style></head><body>\n'
            '%s\n<div id="fluss">%s</div>\n<div id="seiten"></div>\n'
            '<script>%s</script>\n</body></html>\n'
            % (S.lang, e(S.titel), CSS, titelseite(S), "\n".join(teile), js))


def pdf_bauen(html_pfad=HTML_DATEI, pdf_pfad=PDF_DATEI):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        seite = b.new_page()
        seite.goto("file://" + os.path.abspath(html_pfad))
        seite.wait_for_function("document.body.hasAttribute('data-seiten')")
        n = int(seite.evaluate("document.body.getAttribute('data-seiten')"))
        ueber = seite.evaluate(
            "Array.prototype.filter.call(document.querySelectorAll('.inhalt'),"
            " function (x) { return x.scrollHeight > x.clientHeight + 1; }).length")
        seite.pdf(path=pdf_pfad, print_background=True,
                  prefer_css_page_size=True)
        b.close()
    return n, ueber


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    for S, ziel, pdf in ((De, HTML_DATEI, PDF_DATEI),
                         (En, HTML_DATEI_EN, PDF_DATEI_EN)):
        with open(ziel, "w", encoding="utf-8") as f:
            f.write(html_bauen(S))
        print("Geschrieben: %s" % ziel)
        if "--pdf" not in argv:
            continue
        n, ueber = pdf_bauen(ziel, pdf)
        print("Geschrieben: %s (%d Seiten, %d ueberlaufend)" % (pdf, n, ueber))
        if ueber:
            sys.exit("FEHLER: %d Seite(n) laufen ueber" % ueber)


if __name__ == "__main__":
    main()
