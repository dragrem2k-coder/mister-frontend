#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Die Texte fuer "Das Systemmenue erklaert" - seit Build 369 in
frontend/fe/system_texte.py, weil das Frontend sie selbst zeigt
(Kontextmenue -> "Was macht das?"). Diese Datei reicht sie fuer
tools/system_pdf_erzeugen.py und die Pruefungen nur durch.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "frontend"))

from fe.system_texte import (GRUPPEN, VOM_GERAET, MARKEN,  # noqa: E402,F401
                             alle_eintraege, erklaerung_zu, gruppe_zu)
