#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Baut die englischen PDFs aus ihren HTML-Quellen.

Die deutschen stehen in docs/PDF_ERZEUGEN.md. "Das Systemmenue erklaert"
baut tools/system_pdf_erzeugen.py, weil dort ein Skript die Karten auf die
Seiten verteilt.

Bricht ab, wenn auf einer Seite mit fester Groesse etwas uebersteht oder ein
Bild fehlt.

Aufruf:
    python3 tools/pdf_en_erzeugen.py [Name ...]
"""
import os
import sys

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(_REPO, "docs")

# PDF -> (Quelle, Text der Fusszeile oder None: Fuss steht in der Seite)
PDFS = {
    "Dragend_Quick_Guide_EN": ("quick_guide_source_en", None),
    "Dragend_with_the_PC_EN": ("dragend_with_the_pc_source_en", None),
    "Dragend_OBS_Setup_EN": ("obs_source_en", None),
    "Dragend_Town_Setup_EN": ("town_setup_source_en", "Dragend Town – Setup"),
    "Dragend_Town_Players_EN": ("town_players_source_en",
                                "Dragend Town – for players"),
    "Dragend_Netplay_Players_EN": ("netplay_players_source_en",
                                   "Dragend – Netplay for players"),
    "Dragend_Server_Linux_EN": ("server_linux_source_en",
                                "Your Dragend server"),
    "SNES_Tracker_SMW_Hacks_Setup_EN": ("snes_tracker_source_en", None),
    "Secret_Codes_Hints_EN": ("secret_codes_source_en", None),
    "Dragend_Feature_List_EN": ("FEATURE_LIST_EN", None),
}

FUSS = ('<div style="font-size:8px;color:#8a90a0;width:100%%;text-align:'
        'center">%s · Page <span class="pageNumber"></span> of '
        '<span class="totalPages"></span></div>')

PRUEFUNG = """() => {
  const f = [];
  for (const b of document.images) if (!b.naturalWidth) f.push('Bild ' + b.src);
  for (const r of document.querySelectorAll('.seite .rahmen')) {
    const fuss = r.querySelector('.fuss').getBoundingClientRect().top;
    for (const k of r.children)
      if (!k.classList.contains('fuss')
          && k.getBoundingClientRect().bottom > fuss) f.push('ueber den Fuss');
  }
  for (const p of document.querySelectorAll('pre, .karte, .marke, td, code'))
    if (p.scrollWidth > p.clientWidth + 1 && p.clientWidth) f.push(
      'zu breit: ' + p.textContent.slice(0, 40));
  return f;
}"""


def bauen(namen=None):
    from playwright.sync_api import sync_playwright
    fehler = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, (quelle, fuss) in PDFS.items():
            if namen and name not in namen:
                continue
            s = b.new_page()
            s.goto("file://%s/%s.html" % (DOCS, quelle))
            s.wait_for_load_state("networkidle")
            fehler += ["%s: %s" % (name, f) for f in s.evaluate(PRUEFUNG)]
            mehr = {}
            if fuss:
                mehr = dict(display_header_footer=True,
                            header_template="<div></div>",
                            footer_template=FUSS % fuss)
            s.pdf(path=os.path.join(DOCS, name + ".pdf"), format="A4",
                  print_background=True, prefer_css_page_size=True, **mehr)
            s.close()
            print("Geschrieben: docs/%s.pdf" % name)
        b.close()
    return fehler


if __name__ == "__main__":
    f = bauen(sys.argv[1:])
    if f:
        sys.exit("FEHLER:\n  " + "\n  ".join(f))
