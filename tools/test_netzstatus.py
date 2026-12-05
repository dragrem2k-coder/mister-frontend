#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Netzwerk & Bluetooth (Build 386).

NUTZER: WLAN und Bluetooth im Frontend. Sein MiSTer (per SSH
nachgesehen): nur eth0, kein WLAN- und kein Bluetooth-Stick, aber
MiSTers wifi.sh 2.3.0 und btpair. Beschlossen: den Stand zeigen und
MiSTers eigene Werkzeuge starten - keine eigene WLAN-Einrichtung.

GEPRUEFT WIRD (mit nachgebautem /sys):
  1. schnittstellen(): LAN vor WLAN, lo und virtuelle (ohne device)
     nicht; verbunden ueber operstate (bzw. carrier bei "unknown"); IP
     nur fuer verbundene; beim WLAN Netz und Signal aus "iw ... link".
  2. wlan_link(): "SSID:" und "signal:" gelesen, "Not connected." und
     Fehler -> (None, None). ipv4(): lo hat 127.0.0.1, Unsinn -> None.
  3. bt_adapter(), wifi_skript(), btpair(); zeilen() in beiden Sprachen.
  4. Das Modul liest die WLAN-Datei nie und schreibt nichts.
  5. Im Frontend: Stand als Zeilen, "WLAN einrichten" startet wifi.sh
     ueber run_script(); ohne wifi.sh passiert nichts; "Bluetooth-Pad
     koppeln" nur mit Stick, ueber eine Huelle in /tmp; B zurueck.
  6. Menue (Wartung, nach Erste Hilfe), Systemtext, Vorfuehrung.

Ausfuehren:
    python3 tools/test_netzstatus.py
"""
import os
import re
import shutil
import sys
import tempfile

_HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HIER)

import _harness as H                                     # noqa: E402

fm = H.fm
sys.path.insert(0, os.path.dirname(H.FRONTEND_PY))
import fe.netzstatus as N                                # noqa: E402
import fe.translations as TR                             # noqa: E402

fails = []


def check(label, cond, extra=""):
    print(("  OK   " if cond else "  FEHL ") + label
          + (("  " + str(extra)) if extra else ""))
    if not cond:
        fails.append(label)


TMP = tempfile.mkdtemp(prefix="netzstatus_")


def schnitt(name, zustand, traeger="1", wlan=False, geraet=True):
    p = os.path.join(TMP, "net", name)
    os.makedirs(p)
    if geraet:
        os.makedirs(os.path.join(p, "device"))
    if wlan:
        os.makedirs(os.path.join(p, "wireless"))
    open(os.path.join(p, "operstate"), "w").write(zustand + "\n")
    open(os.path.join(p, "carrier"), "w").write(traeger + "\n")


IW = """Connected to 3c:a6:2f:00:11:22 (on wlan0)
\tSSID: FRITZ!Box 7590 XY
\tfreq: 5180
\tsignal: -57 dBm
\ttx bitrate: 433.3 MBit/s
"""

try:
    # -----------------------------------------------------------------
    print("Test 1: die Schnittstellen")
    # -----------------------------------------------------------------
    schnitt("lo", "unknown", geraet=False)
    # "ath0": ein WLAN, das nach dem Alphabet VOR eth0 kaeme
    schnitt("ath0", "up", wlan=True)
    schnitt("eth0", "up")
    schnitt("eth1", "down", traeger="0")
    schnitt("usb0", "unknown", traeger="1")
    schnitt("docker0", "up", geraet=False)
    ips = {"eth0": "192.168.178.160", "ath0": "192.168.178.161",
           "usb0": "10.0.0.2", "eth1": "169.254.1.1"}
    s = N.schnittstellen(os.path.join(TMP, "net"), ip_fuer=ips.get,
                         link_fuer=lambda n: IW)
    kurz = [(e["name"], e["art"], e["verbunden"], e["ip"], e["ssid"],
             e["signal"]) for e in s]
    check("LAN vor WLAN, ohne lo und virtuelle; IP nur verbunden; WLAN mit "
          "Netz und Signal", kurz == [
              ("eth0", "lan", True, "192.168.178.160", None, None),
              ("eth1", "lan", False, None, None, None),
              ("usb0", "lan", True, "10.0.0.2", None, None),
              ("ath0", "wlan", True, "192.168.178.161",
               "FRITZ!Box 7590 XY", -57)], kurz)
    check("ohne /sys/class/net: leer, kein Fehler",
          N.schnittstellen(os.path.join(TMP, "fehlt")) == [])

    # -----------------------------------------------------------------
    print()
    print("Test 2: iw und die IP")
    # -----------------------------------------------------------------
    check("Not connected.", N.wlan_link("wlan0", lambda n: "Not connected.\n")
          == (None, None))

    def _kaputt(n):
        raise OSError("iw fehlt")
    check("iw fehlt: (None, None)", N.wlan_link("wlan0", _kaputt)
          == (None, None))
    check("lo hat 127.0.0.1", N.ipv4("lo") == "127.0.0.1", N.ipv4("lo"))
    check("unbekannte Schnittstelle: None", N.ipv4("gibtsnicht0") is None)

    # -----------------------------------------------------------------
    print()
    print("Test 3: Bluetooth, Werkzeuge, Zeilen")
    # -----------------------------------------------------------------
    bt = os.path.join(TMP, "bt")
    os.makedirs(os.path.join(bt, "hci0"))
    os.makedirs(os.path.join(bt, "hci0:256"))
    check("Stick hci0 (ohne die Verbindungseintraege)",
          N.bt_adapter(bt) == ["hci0"], N.bt_adapter(bt))
    check("ohne Ordner: keiner", N.bt_adapter(os.path.join(TMP, "x")) == [])
    w = os.path.join(TMP, "wifi.sh")
    check("wifi.sh: fehlt", N.wifi_skript(w) is None)
    open(w, "w").write("#!/bin/bash\n")
    check("wifi.sh: da", N.wifi_skript(w) == w)
    bp = os.path.join(TMP, "btpair")
    check("btpair: fehlt", N.btpair((bp,)) is None)
    open(bp, "w").write("x")
    check("btpair: da", N.btpair((bp,)) == bp)
    _alt = TR.get_language() if hasattr(TR, "get_language") else None
    z = N.zeilen(TR.t, s, ["hci0"])
    check("Zeilen: je Schnittstelle eine, dann Bluetooth",
          len(z) == 5 and "192.168.178.160" in z[0]
          and "FRITZ!Box 7590 XY" in z[3] and "-57 dBm" in z[3]
          and "hci0" in z[4], z)
    z = N.zeilen(TR.t, [s[0]], [])
    check("ohne WLAN-Stick und ohne Bluetooth: beides gesagt",
          z[1] == TR.t("nw_kein_wlan") and z[2] == TR.t("nw_kein_bt"), z)
    fehlt = [k for k in TR.TRANSLATIONS if k.startswith("nw_")
             and not (TR.TRANSLATIONS[k].get("de")
                      and TR.TRANSLATIONS[k].get("en")
                      and re.findall(r"%[ds]", TR.TRANSLATIONS[k]["de"])
                      == re.findall(r"%[ds]", TR.TRANSLATIONS[k]["en"]))]
    check("alle nw_-Texte: de und en, gleiche Platzhalter", not fehlt,
          fehlt)

    # -----------------------------------------------------------------
    print()
    print("Test 4: liest die WLAN-Datei nie, schreibt nichts")
    # -----------------------------------------------------------------
    q = open(N.__file__, encoding="utf-8").read()
    code = "\n".join(z_ for z_ in q.split('"""', 2)[2].split("\n")
                     if not z_.strip().startswith("#"))
    check("kein wpa_supplicant, kein Schreiben/Loeschen",
          "wpa_supplicant" not in code and not re.search(
              r"open\([^)]*['\"][wa]|os\.(remove|unlink|replace|rename|"
              r"makedirs)|shutil\.(rm|move|copy)", code))

    # -----------------------------------------------------------------
    print()
    print("Test 5: im Frontend")
    # -----------------------------------------------------------------
    H.set_screen(1920, 1080)
    fe = H.make_frontend(page=0)
    gestartet = []
    fe.run_script = lambda path, args=None: gestartet.append(
        (path, open(path).read() if path.startswith(TMP) else ""))
    fe.BTPAIR_HUELLE = os.path.join(TMP, "huelle.sh")
    antworten = []
    gezeigt = []

    def waehle(titel, opts, initial=0, hint_key=None, lines=None):
        gezeigt.append((titel, list(opts), list(lines or [])))
        return antworten.pop(0) if antworten else None
    fe._wizard_choice = waehle
    _n = (N.schnittstellen, N.bt_adapter, N.wifi_skript, N.btpair)
    try:
        N.schnittstellen = lambda: [s[0]]
        N.bt_adapter = lambda: []
        N.wifi_skript = lambda: w
        N.btpair = lambda: bp
        antworten[:] = [0, 1, 2, None]
        erg = fe.netzwerk_bildschirm()
        check("Stand als Zeilen, mit Hinweis zu Bluetooth",
              gezeigt and gezeigt[0][0] == TR.t("nw_titel")
              and TR.t("nw_kein_bt") in gezeigt[0][2]
              and TR.t("nw_hinweis_bt") in gezeigt[0][2], gezeigt[:1])
        check("WLAN einrichten: wifi.sh ueber run_script; ohne Stick kein "
              "btpair; Neu pruefen fragt neu; B zurueck",
              [g[0] for g in gestartet] == [w] and erg == "wifi"
              and len(gezeigt) == 4
              and gezeigt[0][1][1] == TR.t("nw_bt_fehlt"), (gestartet, erg))
        del gestartet[:], gezeigt[:]
        N.bt_adapter = lambda: ["hci0"]
        N.wifi_skript = lambda: None
        antworten[:] = [0, 1, None]
        erg = fe.netzwerk_bildschirm()
        check("ohne wifi.sh: nichts gestartet, Hinweis Update All",
              gezeigt[0][1][0] == TR.t("nw_wifi_fehlt")
              and TR.t("nw_hinweis_wifi") in gezeigt[0][2])
        check("mit Stick: btpair ueber die Huelle in /tmp",
              len(gestartet) == 1 and gestartet[0][0] == fe.BTPAIR_HUELLE
              and gestartet[0][1] == "#!/bin/bash\n'%s'\n" % bp
              and erg == "btpair", gestartet)
    finally:
        (N.schnittstellen, N.bt_adapter, N.wifi_skript, N.btpair) = _n
    check("die Huelle liegt in /tmp",
          fm.Frontend.BTPAIR_HUELLE == "/tmp/dragend_btpair.sh")

    # -----------------------------------------------------------------
    print()
    print("Test 6: Menue, Systemtext, Vorfuehrung")
    # -----------------------------------------------------------------
    base = os.path.dirname(H.FRONTEND_PY)
    mq = open(os.path.join(base, "fe", "menu.py"), encoding="utf-8").read()
    teil = mq.split('(t("sys_erste_hilfe"), "erste_hilfe", None),')[1]
    naechste = [z_.strip() for z_ in teil.split("\n")
                if z_.strip() and not z_.strip().startswith("#")][0]
    check("Wartung: direkt nach Erste Hilfe",
          naechste == '(t("sys_netzwerk"), "netzwerk", None),', naechste)
    fq = open(H.FRONTEND_PY, encoding="utf-8").read()
    check("angebunden", 'elif kind == "netzwerk":' in fq
          and "self.netzwerk_bildschirm()" in fq)
    import fe.system_texte as ST
    e = ST.erklaerung_zu("netzwerk")
    check("Systemtext 40-420 Zeichen", e and 40 <= len(e[1]["text"]) <= 420)
    import fe.vorfuehrung as VF
    check("in einer Gruppe der Vorfuehrung",
          sum("netzwerk" in g[3] for g in VF.GRUPPEN) == 1)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print()
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    for f_ in fails:
        print("  - " + f_)
    sys.exit(1)
print("Alle Pruefungen bestanden.")
