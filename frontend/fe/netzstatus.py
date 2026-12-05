#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Netzwerk & Bluetooth: der Stand auf einen Blick (Build 386).

NUTZER: Idee "WLAN und Bluetooth-Pad im Frontend einrichten". Nach einem
Blick auf sein Geraet (per SSH): kein WLAN- und kein Bluetooth-Stick
gesteckt, aber MiSTers eigenes /media/fat/Scripts/wifi.sh (Fassung 2.3.0
vom Juli 2026 - Netzsuche, Laendercode, Diagnose, die WLAN-Datei wird
transaktional geschrieben) und btpair/btctl fuer Bluetooth sind da. Mein
Rat, und sein "ok": KEINE eigene WLAN-Einrichtung - die schriebe die
Datei mit dem WLAN-Passwort, ungetestet. Stattdessen:

  * der Stand: LAN/WLAN je Schnittstelle (verbunden?, IP, beim WLAN Netz
    und Signal), ob ein Bluetooth-Stick erkannt ist;
  * "WLAN einrichten" startet MiSTers wifi.sh;
  * "Bluetooth-Pad koppeln" startet MiSTers btpair - nur mit Stick.

Dieses Modul LIEST nur (/sys/class/net, /sys/class/bluetooth, die IP per
ioctl, Netz und Signal per "iw dev <wlan> link"). Es schreibt nichts und
liest die WLAN-Datei nicht (sie enthaelt das Passwort).

Nur Standardbibliothek; Python 3.9.
"""
import os
import shutil
import socket
import struct
import subprocess

SYS_NET = "/sys/class/net"
SYS_BT = "/sys/class/bluetooth"
WIFI_SH = "/media/fat/Scripts/wifi.sh"
BTPAIR_ORTE = ("/usr/bin/btpair", "/usr/sbin/btpair", "/bin/btpair",
               "/sbin/btpair")
SIOCGIFADDR = 0x8915


def _lesen(pfad):
    try:
        with open(pfad, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return ""


def ipv4(name):
    """Die IPv4-Adresse einer Schnittstelle - oder None."""
    s = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        import fcntl
        roh = fcntl.ioctl(s.fileno(), SIOCGIFADDR,
                          struct.pack("256s", name[:15].encode("ascii")))
        return socket.inet_ntoa(roh[20:24])
    except (OSError, UnicodeEncodeError, ImportError, ValueError):
        return None
    finally:
        if s is not None:
            s.close()


def wlan_link(name, ausfuehren=None):
    """(Netzname, Signal in dBm) aus "iw dev <name> link" - oder
    (None, None). Ohne Verbindung sagt iw "Not connected."."""
    ausfuehren = ausfuehren or _iw
    try:
        text = ausfuehren(name)
    except Exception:                                    # noqa: BLE001
        return None, None
    ssid = signal = None
    for zeile in (text or "").splitlines():
        z = zeile.strip()
        if z.startswith("SSID:"):
            ssid = z[5:].strip() or None
        elif z.startswith("signal:"):
            try:
                signal = int(float(z[7:].split()[0]))
            except (ValueError, IndexError):
                signal = None
    return ssid, signal


def _iw(name):
    iw = shutil.which("iw") or "/usr/sbin/iw"
    return subprocess.run([iw, "dev", name, "link"], capture_output=True,
                          text=True, timeout=2).stdout


def schnittstellen(sys_net=None, ip_fuer=None, link_fuer=None):
    """[{name, art ("lan"|"wlan"), verbunden, ip, ssid, signal}] - ohne
    lo und ohne virtuelle Schnittstellen (keine Geraetedatei)."""
    sys_net = sys_net or SYS_NET
    ip_fuer = ip_fuer or ipv4
    raus = []
    try:
        namen = sorted(os.listdir(sys_net))
    except OSError:
        return raus
    for name in namen:
        p = os.path.join(sys_net, name)
        if name == "lo" or not os.path.exists(os.path.join(p, "device")):
            continue
        wlan = (os.path.isdir(os.path.join(p, "wireless"))
                or os.path.isdir(os.path.join(p, "phy80211"))
                or name.startswith("wlan"))
        zustand = _lesen(os.path.join(p, "operstate"))
        traeger = _lesen(os.path.join(p, "carrier"))
        verbunden = zustand == "up" or (zustand in ("unknown", "")
                                        and traeger == "1")
        eintrag = {"name": name, "art": "wlan" if wlan else "lan",
                   "verbunden": verbunden,
                   "ip": ip_fuer(name) if verbunden else None,
                   "ssid": None, "signal": None}
        if wlan and verbunden:
            eintrag["ssid"], eintrag["signal"] = wlan_link(name, link_fuer)
        raus.append(eintrag)
    # LAN vor WLAN, sonst nach Namen
    raus.sort(key=lambda e: (e["art"] != "lan", e["name"]))
    return raus


def bt_adapter(sys_bt=None):
    """["hci0", ...] - die erkannten Bluetooth-Sticks."""
    try:
        return sorted(e for e in os.listdir(sys_bt or SYS_BT)
                      if e.startswith("hci") and ":" not in e)
    except OSError:
        return []


def wifi_skript(pfad=None):
    p = pfad or WIFI_SH
    return p if os.path.isfile(p) else None


def btpair(orte=None):
    for p in orte or BTPAIR_ORTE:
        if os.path.isfile(p):
            return p
    w = shutil.which("btpair")
    return w if (orte is None and w) else None


def zeilen(t, netz=None, bt=None):
    """Der Stand als Textzeilen (uebersetzt mit t)."""
    netz = schnittstellen() if netz is None else netz
    bt = bt_adapter() if bt is None else bt
    raus = []
    for e in netz:
        if e["art"] == "lan":
            raus.append(t("nw_lan_an", e["name"], e["ip"] or "-")
                        if e["verbunden"] else t("nw_lan_aus", e["name"]))
        elif e["verbunden"]:
            sig = ("%d dBm" % e["signal"]) if e["signal"] is not None \
                else "-"
            raus.append(t("nw_wlan_an", e["name"], e["ssid"] or "?",
                          e["ip"] or "-", sig))
        else:
            raus.append(t("nw_wlan_aus", e["name"]))
    if not any(e["art"] == "wlan" for e in netz):
        raus.append(t("nw_kein_wlan"))
    raus.append(t("nw_bt", ", ".join(bt)) if bt else t("nw_kein_bt"))
    return raus
