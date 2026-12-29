#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Helfer fuer einrichten.sh: die Dateien vom alten Rechner uebernehmen.

    umzug.py vorhanden UMZUG        0, wenn dort etwas zum Uebernehmen liegt
    umzug.py pruefen UMZUG          sind die Dateien lesbar und ganz?
    umzug.py ausweis UMZUG          0, wenn das Zertifikat dabei ist
    umzug.py gleich QUELLE          0, wenn die ini von der Eingabe
                                    denselben Schluessel hat
    umzug.py ini QUELLE ZIEL        netplay-server.ini uebernehmen oder neu
    umzug.py bot UMZUG ZIEL         town_bot.json und town.db uebernehmen
    umzug.py token ZIEL             0, wenn der Bot schon einen Token hat
                                    (oder ohne Discord laufen soll)
    umzug.py schluessel ZIEL        netplay-server.ini von der Eingabe:
                                    Schluessel und Port an den Bot
    umzug.py port | botport ZIEL    die Ports

Schluessel und Token werden nie ausgegeben. Vorhandenes am Ziel wird nie
ueberschrieben. Alles, was hier geschrieben wird, ist nur fuer den Besitzer
lesbar."""
import ipaddress
import json
import os
import re
import secrets
import shutil
import sqlite3
import sys
import urllib.parse

JSON = "town_bot.json"
DB = "town.db"
INI = "netplay-server.ini"
PORT = 7845
BOTPORT = 8091
# Ordner-Angaben in der ini, die unter Windows einen Laufwerkspfad haben
# koennen - hier gilt dann wieder der Ordner neben der ini.
INI_ORDNER = ("roms", "catalog", "data_dir", "bsx_dir")


def _schreiben(pfad, roh):
    tmp = pfad + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(roh)
    os.chmod(tmp, 0o600)
    os.replace(tmp, pfad)


def json_lesen(pfad):
    """dict - {} wenn die Datei fehlt, ValueError wenn sie kaputt ist."""
    try:
        with open(pfad, encoding="utf-8-sig") as f:
            d = json.load(f)
    except FileNotFoundError:
        return {}
    if not isinstance(d, dict):
        raise ValueError("kein Bot-Eintrag")
    return d


def json_schreiben(pfad, d):
    _schreiben(pfad, json.dumps(d, ensure_ascii=False, indent=1)
               .encode("utf-8"))


def ini_werte(text):
    """{name: wert} - ab ';' oder '#' ist es Kommentar, wie im Server."""
    raus = {}
    for z in text.lstrip("\ufeff").splitlines():
        z = re.split(r"[;#]", z, maxsplit=1)[0]
        if "=" in z:
            k, v = z.split("=", 1)
            raus[k.strip().lower()] = v.strip()
    return raus


def ini_port(werte):
    try:
        p = int(werte.get("port", PORT))
    except ValueError:
        return PORT
    return p if 0 < p < 65536 else PORT


def ini_uebernehmen(text):
    """Die alte ini, wie sie ist - nur ohne Windows-Pfade."""
    raus = []
    for z in text.lstrip("\ufeff").splitlines():
        ohne = re.split(r"[;#]", z, maxsplit=1)[0]
        name, _g, wert = ohne.partition("=")
        if name.strip().lower() in INI_ORDNER and (
                "\\" in wert or re.match(r"\s*[A-Za-z]:", wert)):
            continue
        raus.append(z)
    return "\n".join(raus) + "\n"


def ini_neu():
    return ("; netplay-server (Dragend). Der Schluessel gehoert in die\n"
            "; netplay.ini der Mitspieler - gib ihn nur an sie weiter.\n"
            "port=%d\nkey=%s\n"
            "public_page=no     ; Raumliste im Browser nur mit Schluessel\n"
            "games=off          ; der Server verteilt keine Spiele\n"
            % (PORT, secrets.token_hex(12)))


def _nur_hier(adresse):
    """Zeigt die Adresse auf einen Rechner im Heimnetz (oder auf den alten
    Rechner selbst)? Dann stimmt sie nach dem Umzug nicht mehr."""
    a = str(adresse or "").strip()
    if not a:
        return False
    try:
        host = urllib.parse.urlsplit(a if "://" in a else "http://" + a)\
            .hostname or ""
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    return ip.is_private or ip.is_loopback or ip.is_link_local


def bot_uebernehmen(d):
    """(neues dict, [Hinweise]) - was nur auf dem alten Rechner galt, faellt
    weg."""
    neu, hinweise = dict(d), []
    # Pfad und Schluessel kommen hier vom Netplay-Server dieses Rechners
    for k in ("netplay_ini", "netplay_schluessel"):
        neu.pop(k, None)
    if _nur_hier(neu.get("netplay_adresse")):
        neu.pop("netplay_adresse")
    if _nur_hier(neu.get("adresse")):
        neu.pop("adresse")
        hinweise.append("Die alte Heimnetz-Adresse des Bots gilt nicht mehr "
                        "- er nimmt jetzt die dieses Rechners.")
    elif neu.get("adresse"):
        hinweise.append("Mitspieler erreichen die Town unter %s - die muss "
                        "auf diesen Rechner zeigen (Anleitung: Tailscale)."
                        % neu["adresse"])
    if not neu.get("netplay_adresse_extern"):
        hinweise.append("Noch keine Netplay-Adresse fuer Mitspieler: in "
                        "Discord /netplay-adresse eingeben.")
    return neu, hinweise


def db_pruefen(pfad):
    """None oder der Grund, warum die Datenbank nicht taugt."""
    if os.path.exists(pfad + "-journal") or os.path.exists(pfad + "-wal"):
        return "der alte Bot lief beim Kopieren noch"
    try:
        db = sqlite3.connect("file:%s?mode=ro"
                             % urllib.parse.quote(os.path.abspath(pfad)),
                             uri=True)
        try:
            ok = db.execute("PRAGMA integrity_check").fetchone()[0]
            db.execute("SELECT COUNT(*) FROM spieler").fetchone()
        finally:
            db.close()
    except sqlite3.Error as e:
        return str(e)
    return None if ok == "ok" else "beschaedigt"


def _lies(pfad):
    with open(pfad, encoding="utf-8-sig", errors="replace") as f:
        return f.read()


# ---------------------------------------------------------------- Befehle
def vorhanden(umzug):
    da = [n for n in (JSON, DB, INI, "data", "bsx")
          if os.path.exists(os.path.join(umzug, n))]
    if da:
        print("Vom alten Rechner gefunden: " + ", ".join(da))
    return 0 if da else 1


def pruefen(umzug):
    schlecht = 0
    p = os.path.join(umzug, JSON)
    if os.path.exists(p):
        try:
            json_lesen(p)
        except (OSError, ValueError):
            print("%s ist nicht lesbar oder beschaedigt." % JSON)
            schlecht = 1
    p = os.path.join(umzug, DB)
    if os.path.exists(p):
        grund = db_pruefen(p)
        if grund:
            print("%s: %s." % (DB, grund))
            schlecht = 1
    p = os.path.join(umzug, INI)
    if os.path.exists(p) and not ini_werte(_lies(p)).get("key"):
        print("%s enthaelt keinen Schluessel (key=)." % INI)
        schlecht = 1
    return schlecht


def ausweis(umzug):
    """Die MiSTer merken sich beim ersten Mal das Zertifikat des
    Netplay-Servers (netplay/servers.txt) und nehmen danach kein anderes
    (misternetplay SPEC 7, Encryption). Es liegt in data/. Zieht nur die
    ini um, macht der Server ein neues - und kein Mitspieler kommt mehr
    hinein, bis er die Zeile bei sich loescht."""
    if not os.path.exists(os.path.join(umzug, INI)):
        return 0
    da = [os.path.isfile(os.path.join(umzug, "data", n))
          for n in ("tls-cert.pem", "tls-key.pem")]
    if all(da):
        return 0
    print("ACHTUNG: im Ordner umzug/data fehlt das Zertifikat des alten "
          "Netplay-Servers\n(tls-cert.pem und tls-key.pem). Jeder MiSTer, "
          "der schon einmal verbunden war,\nlehnt den neuen Server dann "
          "ab.")
    return 1


def gleich(quelle, text):
    return 0 if ini_werte(_lies(quelle)).get("key") \
        == ini_werte(text).get("key") else 1


def ini(quelle, ziel):
    if os.path.isfile(quelle):
        text = ini_uebernehmen(_lies(quelle))
        print("Schluessel und Einstellungen vom alten Rechner uebernommen.")
        if ini_werte(text).get("games", "on").lower() not in (
                "off", "no", "false", "0"):
            print("Hinweis: games=off in der Datei schaltet das Verteilen "
                  "von Spielen ab (empfohlen).")
    else:
        text = ini_neu()
        print("Neuer Schluessel erzeugt.")
    _schreiben(ziel, text.encode("utf-8"))
    return 0


def bot(umzug, ziel):
    quelle, pfad = os.path.join(umzug, JSON), os.path.join(ziel, JSON)
    if os.path.exists(quelle):
        if token(ziel) == 0:
            print("%s ist hier schon da - bleibt." % JSON)
        else:
            neu, hinweise = bot_uebernehmen(json_lesen(quelle))
            json_schreiben(pfad, neu)
            print("Bot-Token und Einstellungen uebernommen.")
            for h in hinweise:
                print("Hinweis: " + h)
    quelle, pfad = os.path.join(umzug, DB), os.path.join(ziel, DB)
    if os.path.exists(quelle):
        if os.path.exists(pfad):
            print("%s ist hier schon da - bleibt." % DB)
        else:
            tmp = pfad + ".tmp"
            shutil.copyfile(quelle, tmp)
            os.chmod(tmp, 0o600)
            os.replace(tmp, pfad)
            print("Spieler und Bestenlisten uebernommen.")
    return 0


def token(ziel):
    d = json_lesen(os.path.join(ziel, JSON))
    return 0 if d.get("token") or d.get("ohne_discord") is True else 1


def schluessel(ziel, text):
    werte = ini_werte(text)
    if not werte.get("key"):
        print("Der Netplay-Server hat keinen Schluessel (key=).")
        return 1
    pfad = os.path.join(ziel, JSON)
    d = json_lesen(pfad)
    d["netplay_schluessel"] = werte["key"]
    p = ini_port(werte)
    if p != PORT:
        d["netplay_adresse"] = "http://127.0.0.1:%d" % p
    elif _nur_hier(d.get("netplay_adresse")):
        d.pop("netplay_adresse")
    json_schreiben(pfad, d)
    print("Der Bot kennt jetzt den Netplay-Server.")
    return 0


def botport(ziel):
    try:
        p = int(json_lesen(os.path.join(ziel, JSON)).get("port") or BOTPORT)
    except (TypeError, ValueError):
        p = BOTPORT
    print(p)
    return 0


def main(a):
    if a[:1] == ["schluessel"]:
        return schluessel(a[1], sys.stdin.read())
    if a[:1] == ["gleich"]:
        return gleich(a[1], sys.stdin.read())
    if a[:1] == ["port"]:
        print(ini_port(ini_werte(sys.stdin.read())))
        return 0
    befehle = {"vorhanden": vorhanden, "pruefen": pruefen, "ausweis": ausweis,
               "ini": ini,
               "bot": bot, "token": token, "botport": botport}
    if not a or a[0] not in befehle:
        print(__doc__)
        return 2
    return befehle[a[0]](*a[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
