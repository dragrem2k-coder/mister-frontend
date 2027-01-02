#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Miniaturen nur fuer ein paar Spiele, fuer Dragend PC (Build 499).

NUTZER: "wenn ich was nachlade oder aendere, sollten gleich die Miniaturen
mit erstellt werden."

Der Miniaturen-Auftrag von Build 390 geht durch die ganze Sammlung, zeigt
dabei ein Fortschrittsbild und fragt unter dem Dragend-OSD erst "HDMI oder
Roehre?". Fuer ein eben getauschtes Cover ist das zu viel. Hier nennt der PC
ein System und die Namen der Spiele, und Dragend stellt nur fuer die den
Auftrag zusammen: in der Hauptschleife, in kurzen Schritten und ohne etwas
zu zeichnen. Der grosse Auftrag und seine Datei bleiben unberuehrt.

  wuenschen()   aus dem Faden des Webservers: nur merken
  schritt()     aus der Hauptschleife, hoechstens SCHRITT Sekunden
  laden()       der fertige Auftrag, in derselben Form wie der grosse.
                Liefern, pruefen und ablegen erbt von MiniaturAuftrag
"""
import os
import threading
import time

import fe.art as ART
from fe.verwaltung import MINI_ALGO, MiniaturAuftrag, _jpeg_lesbar

NAMEN_MAX = 2000                     # je Anfrage
SCHRITT = 0.03                       # Sekunden am Stueck in der Hauptschleife


class NeueMiniaturen(MiniaturAuftrag):
    def __init__(self, cache_basis=None):
        MiniaturAuftrag.__init__(self, datei="", cache_basis=cache_basis)
        self._sperre = threading.Lock()
        self._wunsch = None          # (Nummer, System, Namen)
        self._nr = 0
        self._arbeit = None          # laeuft in der Hauptschleife
        self._fertig = None          # der Auftrag

    # ------------------------------------------- Faden des Webservers
    def wuenschen(self, sk, namen):
        """Ein neuer Wunsch loest den vorigen ab."""
        if not isinstance(sk, str) or not sk or not isinstance(namen, list) \
                or not 0 < len(namen) <= NAMEN_MAX \
                or not all(isinstance(n, str) and n for n in namen):
            raise ValueError("Angaben ungueltig")
        with self._sperre:
            self._nr += 1
            self._wunsch = (self._nr, sk, frozenset(namen))
            self._fertig = None
            return self._nr

    def vergessen(self):
        with self._sperre:
            self._fertig = None

    def laden(self):
        return self._fertig

    def stand(self):
        with self._sperre:
            offen, d, nr = self._wunsch is not None, self._fertig, self._nr
        raus = {"da": False}
        if d:
            raus = {"da": True, "zeit": d["zeit"], "cover": len(d["cover"]),
                    "miniaturen": sum(len(e["k"]) for e in d["cover"]),
                    "hd": d["hd"], "scharf": d["scharf"], "algo": d["algo"],
                    "passt": d["algo"] == MINI_ALGO,
                    "jpeg": _jpeg_lesbar()}
        raus.update(angefordert=offen, nr=nr)
        return raus

    # ------------------------------------------------- Hauptschleife
    def faellig(self):
        return self._wunsch is not None

    def schritt(self, fe, uhr=time.monotonic):
        """Ein Stueck weiter. Nach hoechstens SCHRITT Sekunden geht es an
        die Hauptschleife zurueck, damit Tasten nicht warten."""
        w = self._wunsch
        if w is None:
            return
        if self._arbeit is None or self._arbeit[0] != w[0]:
            self._arbeit = (w[0], self._zusammenstellen(fe, w[1], w[2]))
        ende = uhr() + SCHRITT
        auftrag = None
        try:
            while auftrag is None and uhr() < ende:
                auftrag = next(self._arbeit[1])
        except Exception:                                # noqa: BLE001
            # Lieber keine Miniaturen vom PC als ein haengender Auftrag:
            # Was fehlt, rechnet der MiSTer beim Ansehen selbst
            self._arbeit = None
            with self._sperre:
                if self._wunsch is w:
                    self._wunsch = None
            raise
        if auftrag is not None:
            self._arbeit = None
            with self._sperre:
                if self._wunsch is w:        # sonst kam ein neuer dazu
                    self._fertig, self._wunsch = auftrag, None

    def _zusammenstellen(self, fe, sk, namen):
        """Erzeuger: None heisst "noch nicht fertig", am Ende kommt der
        Auftrag."""
        ART.quelldaten_vergessen()           # das Cover ist ja gerade neu
        geo = fe._vorbereitung_geo()
        cover, da = [], set()
        if geo is not None:
            geos = fe.vorbereitungs_kaesten(geo)
            for _name, node, cat_sk in list(fe.cats):
                if cat_sk == "SYSTEM":
                    continue                 # keine Spiele, baut sich spaet
                treffer = []
                for it in fe._knoten_eintraege(node):
                    if it[0] in namen and it[1] != "folder" \
                            and fe._item_syskey(it, cat_sk) == sk:
                        treffer.append(it)
                yield None
                for it in treffer:
                    offen = {}
                    for pfad, bw, bh in fe.cover_ziele(it, cat_sk, geos,
                                                       True):
                        if bw <= 0 or bh <= 0 or (pfad, bw, bh) in da:
                            continue
                        da.add((pfad, bw, bh))
                        if ART._quelldaten(pfad) is None:
                            continue
                        k = ART._thumb_cache_key(pfad, bw, bh)
                        if not os.path.exists(ART._thumb_cache_path(k)):
                            offen.setdefault(pfad, []).append(
                                {"b": bw, "h": bh, "k": k})
                    cover += [{"p": p, "k": x} for p, x in offen.items()]
                    yield None
        yield {"version": 1, "algo": ART.THUMB_ALGO_VERSION,
               "scharf": bool(ART.scharf_verkleinern_an()),
               "hd": fe.fb.height >= 720, "cover": cover,
               "zeit": int(time.time())}
