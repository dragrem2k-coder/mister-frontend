#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Netplay (misternetplay) auf dem MiSTer einrichten - Build 425.

Gestartet von Scripts/Frontend_Netplay_Einrichten.sh. Die Arbeit macht
fe/netplay_einrichten.py (dort steht, was es tut und was nie).
"""
import os
import sys

_hier = os.path.dirname(os.path.abspath(__file__))
if _hier not in sys.path:
    sys.path.insert(0, _hier)

import fe.netplay_einrichten as NE                       # noqa: E402

if __name__ == "__main__":
    try:
        sys.exit(NE.main())
    except KeyboardInterrupt:
        print()
        print(NE.t("abbruch"))
        sys.exit(1)
