#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend Town verwalten - ein kleines Menue fuer den Betreiber (Bot 2.4).
Nur Standardbibliothek, braucht kein Discord.

    ./verwalten.sh                          Menue (Linux)
    Dragend-Town-Bot.exe --verwalten        dasselbe unter Windows

Der Bot darf dabei weiterlaufen: Beide benutzen dieselbe Datenbank, was hier
geaendert wird, gilt sofort."""
import os
import sys
import time

import town_kern as K
import town_sicherung as TS

MENUE = """
Dragend Town verwalten (Bot %s)

  1  Spieler anzeigen
  2  Spieler sperren
  3  Spieler entsperren
  4  Spieler mit allen Daten loeschen
  5  Neuer Schluessel fuer einen Spieler
  6  Netplay-Zugang erlauben oder wegnehmen
  7  Letzte Chat-Nachrichten anzeigen
  8  Eine Chat-Nachricht loeschen
  9  Alle Chat-Nachrichten eines Spielers loeschen
 10  Anmelden ohne Discord: %s - umschalten
 11  Letzte Sicherungen
  0  Ende
"""


def _zeit(z):
    return time.strftime("%d.%m.%Y %H:%M", time.localtime(z)) if z else "-"


def spieler_zeilen(liste):
    raus = ["%5s  %-32s %-8s %-8s %s" % ("Nr.", "Name", "Discord",
                                         "Netplay", "zuletzt da")]
    for e in liste:
        raus.append("%5s  %-32s %-8s %-8s %s%s" % (
            "#%d" % e["id"], e["name"], "ja" if e["discord"] else "nein",
            "ja" if e["netplay"] else "nein", _zeit(e["zuletzt"]),
            "  GESPERRT" if e["gesperrt"] else ""))
    return raus


class Verwalten(object):
    def __init__(self, daten, ordner, config, frage=input, zeige=print):
        self.daten = daten
        self.ordner = ordner
        self.config = config
        self.frage = frage
        self.zeige = zeige

    def _spieler(self, was):
        """Nach einem Spieler fragen -> Eintrag oder None."""
        text = self.frage("%s - Name oder #Nummer (Enter = zurueck): "
                          % was).strip()
        if not text:
            return None
        treffer = self.daten.spieler_finden(text)
        if len(treffer) == 1:
            return treffer[0]
        if not treffer:
            self.zeige("Niemand heisst \"%s\"." % text)
        else:
            self.zeige("Den Namen gibt es mehrfach - bitte die Nummer:")
            for z in spieler_zeilen(treffer):
                self.zeige(z)
        return None

    def _ja(self, text):
        return self.frage(text + " [j/N] ").strip().lower() == "j"

    def schritt(self, wahl):
        """Einen Menuepunkt ausfuehren. False = Ende."""
        d = self.daten
        if wahl in ("0", ""):
            return False
        if wahl == "1":
            for z in spieler_zeilen(d.spieler_liste()):
                self.zeige(z)
        elif wahl in ("2", "3"):
            e = self._spieler("Sperren" if wahl == "2" else "Entsperren")
            if e:
                d.sperren(e["id"], wahl == "2")
                self.zeige("%s ist jetzt %s." % (
                    e["name"], "gesperrt" if wahl == "2" else "wieder frei"))
        elif wahl == "4":
            e = self._spieler("Loeschen")
            if e and e["gesperrt"]:
                self.zeige("%s ist gesperrt - erst entsperren, sonst bliebe "
                           "der Name stehen." % e["name"])
            elif e and self._ja("%s mit Bestenlisten, Wertungen und Chat "
                                "endgueltig loeschen?" % e["name"]):
                d.spieler_loeschen(e["id"])
                self.zeige("Geloescht.")
        elif wahl == "5":
            e = self._spieler("Neuer Schluessel")
            if e and self._ja("Der alte Schluessel von %s gilt dann nicht "
                              "mehr. Weiter?" % e["name"]):
                self.zeige("Neuer Schluessel (nur jetzt zu sehen): %s"
                           % d.neuer_schluessel_fuer(e["id"]))
        elif wahl == "6":
            e = self._spieler("Netplay-Zugang")
            if e and e["discord"]:
                self.zeige("%s kommt aus Discord und hat ihn ohnehin."
                           % e["name"])
            elif e:
                d.netplay_erlauben(e["id"], not e["netplay"])
                self.zeige("%s bekommt den Netplay-Zugang jetzt%s." % (
                    e["name"], " nicht mehr" if e["netplay"] else ""))
                if e["netplay"]:
                    self.zeige("Wer den Schluessel schon geholt hat, behaelt "
                               "ihn - dagegen hilft nur ein neuer key= im "
                               "Netplay-Server.")
        elif wahl == "7":
            for e in [x for x in d.verlauf(K.VERLAUF_MAX)
                      if x["art"] in ("nachricht", "discord")][-30:]:
                self.zeige("%6d  %s  %s: %s" % (
                    e["id"], _zeit(e["zeit"]), e["name"], e["text"]))
        elif wahl == "8":
            n = self.frage("Nummer der Nachricht (steht bei 7): ").strip()
            weg = d.chat_loeschen(eid=int(n)) if n.isdigit() else 0
            self.zeige("Geloescht. Die Kopie in Discord bleibt." if weg
                       else "Diese Nummer gibt es nicht.")
        elif wahl == "9":
            e = self._spieler("Chat loeschen")
            if e:
                self.zeige("%d Nachricht(en) geloescht. Kopien in Discord "
                           "bleiben." % d.chat_loeschen(sid=e["id"]))
        elif wahl == "10":
            d.anmelden_offen_setzen(not d.anmelden_offen())
        elif wahl == "11":
            usb = self.config().get("sicherung_usb") or ""
            for was, o in (("Bot-Ordner", os.path.join(self.ordner,
                                                       "sicherung")),
                           ("USB-Platte", usb)):
                da = TS.vorhandene(o) if o else []
                self.zeige("%s: %s" % (was, ", ".join(
                    n[5:15] for n in da[-5:]) or (
                        "nicht eingerichtet" if not o else "noch keine")))
        else:
            self.zeige("Bitte eine Zahl aus dem Menue.")
        return True

    def lauf(self):
        while True:
            self.zeige(MENUE % (K.VERSION, "AN" if
                                self.daten.anmelden_offen() else "AUS"))
            try:
                if not self.schritt(self.frage("Wahl: ").strip()):
                    return 0
            except (EOFError, KeyboardInterrupt):
                return 0


def main(ordner, config):
    pfad = os.path.join(ordner, "town.db")
    if not os.path.isfile(pfad):
        print("Hier gibt es noch keine Town: %s" % pfad)
        return 1
    return Verwalten(K.Daten(pfad), ordner, config).lauf()


if __name__ == "__main__":
    import json

    HIER = sys.argv[1] if len(sys.argv) > 1 else \
        os.path.dirname(os.path.abspath(__file__))

    def _config():
        try:
            with open(os.path.join(HIER, "town_bot.json"),
                      encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}
    sys.exit(main(HIER, _config))
