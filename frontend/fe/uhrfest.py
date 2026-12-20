# -*- coding: utf-8 -*-
"""Warten, das einen Uhrsprung uebersteht (Build 431).

GEFUNDEN MIT DEM RUCKEL-PROTOKOLL (Build 430). Beim Nutzer stand im Log:

  13:04:17  aktion: down ...
  12:04:18  aktion: down ...

Die Uhr ist beim Start um eine Stunde ZURUECK gesprungen (Dragend hatte
sie auf UTC+2 gestellt, der MiSTer hat sie danach selbst auf die
richtige Winterzeit gestellt). Genau ab dieser Sekunde fehlten im
Protokoll die Proben ("Haupt bei: ...") - der Probenehmer stand still.

WARUM: Python 3.9 (das auf dem MiSTer) wartet in threading.Event.wait(t),
Condition.wait(t), Queue.get(timeout=t) und Lock.acquire(timeout=t)
bis zu einem Zeitpunkt auf der WANDUHR (sem_timedwait). Springt die
Wanduhr eine Stunde zurueck, liegt dieser Zeitpunkt ploetzlich eine
Stunde in der Zukunft - ein Warten von 10 ms dauert dann eine Stunde.
Erst Python 3.11 wartet auf der monotonen Uhr.

time.sleep() ist davon nicht betroffen: es wartet eine DAUER, keinen
Zeitpunkt. Deshalb wartet ruhen() in kleinen Schlaf-Schritten und
schaut dazwischen nach dem Ereignis. Gezaehlt wird in Schritten, nicht
ueber time.monotonic(): der Pruefstand friert diese Uhr ein
(tools/_harness.py), und eine Frist an einer stehenden Uhr liefe nie ab.

Nur fuer Faeden, deren NORMALER Weg das Ablaufen der Frist ist
(Probenehmer, Eingabe-Waechter, RA-Abfrage im Spiel). Wer auf ein
Ereignis wartet, das normalerweise kommt, wacht durch dieses Ereignis
auf - dem schadet ein Sprung nicht.
"""
import time

SCHRITT = 0.1
# Ab so viel Unterschied zwischen Wanduhr und monotoner Uhr gilt es als
# Sprung (Sekunden). NTP stellt sonst in Millisekunden nach.
SPRUNG_SCHWELLE = 2.0


def ruhen(ereignis, sekunden, schritt=SCHRITT):
    """Wie ereignis.wait(sekunden): True, sobald das Ereignis gesetzt
    ist, False nach Ablauf - aber ohne Wanduhr (siehe oben). Das
    Ereignis wird hoechstens `schritt` Sekunden spaeter bemerkt."""
    rest = float(sekunden)
    while not ereignis.is_set():
        if rest <= 0.0:
            return False
        s = schritt if rest > schritt else rest
        time.sleep(s)
        rest -= s
    return True


class SprungMelder(object):
    """Merkt, wenn die Wanduhr springt: der Abstand zwischen time.time()
    und time.monotonic() bleibt sonst gleich. pruefen() liefert den
    Sprung in Sekunden (oder None) - einmal je Sprung."""

    def __init__(self, wand=time.time, mono=time.monotonic):
        self.wand = wand
        self.mono = mono
        self._abstand = wand() - mono()

    def pruefen(self):
        abstand = self.wand() - self.mono()
        sprung = abstand - self._abstand
        if abs(sprung) < SPRUNG_SCHWELLE:
            return None
        self._abstand = abstand
        return sprung


def sprung_text(sekunden):
    """'-1:00:00' / '+12:04:03' - fuer die Logzeile."""
    vz = "-" if sekunden < 0 else "+"
    s = int(round(abs(sekunden)))
    return "%s%d:%02d:%02d" % (vz, s // 3600, s // 60 % 60, s % 60)
