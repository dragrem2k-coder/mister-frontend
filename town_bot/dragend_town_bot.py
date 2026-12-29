#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dragend Town Bot - der Discord-Teil (Build 400).

Startet den Town-Server (town_server.py) fuer Dragend und verbindet sich
als Bot mit Discord:
  - schreibt die Meldungen von Dragend in den Town-Kanal,
  - haelt dort eine angepinnte Tafel aktuell (wer ist am MiSTer, die
    Wochen-Bestenlisten),
  - beantwortet /anmelden, /abmelden, /wer, /bestenliste, /spiel,
    (Build 411, Bot 1.7) /wertung und /town-hits, (Build 413, Bot 1.8)
    /quiz und (nur fuer Admins)
    /town-einrichten und /town-adresse.

Gedacht zum Testen als Dragend-Town-Bot.exe auf dem Windows-PC (gebaut
von .github/workflows/town_bot.yml), spaeter genauso auf einem Server:
    python3 dragend_town_bot.py --ordner /pfad/zu/daten
Der Token kann dort auch aus DRAGEND_TOWN_TOKEN kommen.

NETPLAY (Build 424, Bot 2.0): laeuft daneben der Netplay-Server von
misternetplay (netplay-server.exe), meldet der Bot dessen offene Raeume im
Town-Kanal, im Town-Fenster und auf der Tafel und kennt /netplay - siehe
town_netplay.py. Am einfachsten: die EXE in den Ordner "Server" des
Netplay-Pakets legen (dort liegt netplay-server.ini).

LINUX (Build 422, Bot 1.9 - Nutzer: "Bräuchte den Dragend Town Bot, um
ihn auf einem Linux-Server zu testen, die EXE bringt mir da nichts" - ein
Raspberry Pi 2B): town_bot/linux/installieren.sh legt einen Ordner mit
eigener Python-Umgebung an, start.sh startet von Hand (erster Start: Token
eingeben), dienst_einrichten.sh macht daraus einen systemd-Dienst. Unter
Linux/macOS ist town_bot.json nur fuer den eigenen Benutzer lesbar (600).

OHNE DISCORD (Build 477, Bot 2.4 - Nutzer: "kann man denn so einrichten
das man auch ohne discord chatten kann ... das man nicht unbedingt einen
discord account haben muss"): Mitspieler koennen sich direkt aus Dragend
anmelden (town_kern.Api._anmelden). Und der Bot haengt nicht mehr an
Discord: Ist Discord nicht erreichbar oder der Token falsch, laeuft die
Town weiter und versucht es spaeter noch einmal; mit "ohne_discord": true
in town_bot.json laeuft sie ganz ohne. Der Betreiber verwaltet mit
--verwalten (town_verwalten.py) oder in Discord mit /town-spieler,
/town-sperren, /town-entsperren, /town-netplay, /town-anmeldung und
/town-chat-loeschen. Taeglich sichert town_sicherung.py.

DER TOKEN IST EIN GEHEIMNIS. Er steht nur in town_bot.json neben dem
Programm, wird nie ausgegeben und nie ins Repo gelegt.
"""
import argparse
import asyncio
import getpass
import json
import logging
import os
import queue
import re
import sys
import time

import discord
from discord import app_commands

import town_kern as K
import town_netplay as TN
import town_server as S
import town_sicherung as TS

CONFIG = "town_bot.json"
TAKT = 15.0                # Sekunden zwischen zwei Runden
DISCORD_PAUSE = 90.0       # danach wieder versuchen (hoechstens 1000 am Tag)
TAFEL_SPAETESTENS = 60.0   # so oft wird die Tafel mindestens neu gezeigt


def ordner_standard():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def config_laden(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def config_speichern(pfad, d):
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    # Build 422: der Token ist ein Geheimnis - auf Linux/macOS darf die
    # Datei nur ihr Besitzer lesen (auf einem Server mit mehreren
    # Benutzern sonst jeder). Windows kennt diese Rechte nicht.
    if os.name == "posix":
        os.chmod(tmp, 0o600)
    os.replace(tmp, pfad)


# Build 402: ein Discord-Bot-Token sind drei Teile mit Punkten dazwischen.
# NUTZER (Foto vom ersten Start): "ValueError: Forbidden control character
# detected in headers" - beim Einfuegen unter Windows war ein Steuerzeichen
# mit in den Token geraten (getpass liest Taste fuer Taste; Strg+V kommt
# dort als Zeichen \x16 an). Gespeichert wurde er trotzdem, und aiohttp
# lehnte die Kopfzeile ab.
_TOKEN = re.compile(r"^[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{4,}"
                    r"\.[A-Za-z0-9_\-]{20,}$")


def token_saeubern(roh):
    """Steuerzeichen, Leerraum und Anfuehrungszeichen raus."""
    roh = "".join(c for c in str(roh or "")
                  if c.isprintable() and not c.isspace())
    return roh.strip("\"'")


def token_gueltig(token):
    return isinstance(token, str) and bool(_TOKEN.match(token))


def ersteinrichtung(pfad, cfg):
    print(__doc__.split("\n\n")[0])
    print("""
ERSTER START - einmal den Bot-Token eintragen.
(Ganz ohne Discord: einfach nur Enter druecken.)

  1. https://discord.com/developers/applications -> New Application
     (Name z. B. "Dragend Town").
  2. Links "Bot" -> "Reset Token" -> Token kopieren. Auf derselben Seite
     "Message Content Intent" einschalten (dann zeigt Dragend auch, was
     im Discord-Kanal geschrieben wird).
  3. Links "OAuth2" -> "URL Generator": Haken bei "bot" und
     "applications.commands"; darunter bei den Rechten: View Channels,
     Send Messages, Embed Links, Read Message History, Manage Messages.
     Die Adresse unten oeffnen und den Bot auf deinen Server holen.

Der Token wird nur in %s gespeichert - gib ihn niemandem.
""" % pfad)
    while True:
        token = token_saeubern(getpass.getpass(
            "Bot-Token einfuegen (Rechtsklick; wird nicht angezeigt): "))
        if token_gueltig(token):
            break
        if not token and input("Ohne Discord betreiben? [j/N] ").strip()\
                .lower() == "j":
            break
        print("Das ist kein Bot-Token (drei Teile mit Punkten dazwischen). "
              "Im Entwicklerportal unter \"Bot\" kopieren und noch einmal "
              "einfuegen.")
    if token:
        cfg["token"] = token
        cfg.pop("ohne_discord", None)
    else:
        cfg["ohne_discord"] = True
    port = input("Port fuer Dragend [%d]: " % S.PORT).strip()
    cfg["port"] = int(port) if port.isdigit() else S.PORT
    print("Adresse, unter der Dragend den Bot erreicht. Enter = dieser PC "
          "im Heimnetz (%s).\nSpaeter aenderbar in Discord mit "
          "/town-adresse (z. B. fuer Tailscale Funnel)." % S.lan_adresse())
    cfg["adresse"] = input("Adresse [automatisch]: ").strip()
    config_speichern(pfad, cfg)
    print("Gespeichert.\n")
    return cfg


class TownBot(discord.Client):
    def __init__(self, daten, api, adresse, sprache="de", lesen=True,
                 adresse_speichern=None, adresse_auto=None, netplay=None,
                 zugang=None, zugang_speichern=None):
        intents = discord.Intents.none()
        intents.guilds = True
        # Build 405: was im Town-Kanal geschrieben wird, auch am MiSTer
        # zeigen - dafuer muss der Bot Nachrichten lesen duerfen
        # ("Message Content Intent" im Entwicklerportal). Fehlt die
        # Freigabe, startet main() ohne Lesen neu.
        self.lesen = lesen
        if lesen:
            intents.guild_messages = True
            intents.message_content = True
        super().__init__(intents=intents,
                         allowed_mentions=discord.AllowedMentions.none())
        self.daten = daten
        self.api = api
        self.adresse = adresse
        # Build 407: /town-adresse speichert ueber diesen Weg in
        # town_bot.json ("" = wieder automatisch); adresse_auto ist die
        # Heimnetz-Adresse, die dann gilt.
        self.adresse_speichern = adresse_speichern or (lambda neu: None)
        self.adresse_auto = adresse_auto or adresse
        self.sprache = sprache
        self.tree = app_commands.CommandTree(self)
        self._tafel_alt = None
        self._tafel_zeit = 0.0
        # Build 424 (Bot 2.0): der Netplay-Server (town_netplay.Anbindung)
        # oder None
        self.netplay = netplay
        # Build 426 (Bot 2.1): der Netplay-Zugang fuer Mitspieler
        # (town_netplay.Zugang) und wie /netplay-adresse speichert
        self.zugang = zugang
        self.zugang_speichern = zugang_speichern or (lambda neu: None)
        self._befehle()

    # ------------------------------------------------------------ Befehle
    def _befehle(self):
        bot = self

        @self.tree.command(name="town-einrichten",
                           description="Dieser Kanal wird der Town-Kanal "
                                       "(mit Tafel). Nur fuer Admins.")
        @app_commands.default_permissions(manage_guild=True)
        @app_commands.guild_only()
        async def einrichten(ia: discord.Interaction):
            bot.daten.einstellung_setzen("kanal", ia.channel_id)
            bot.daten.einstellung_setzen("tafel", "")
            bot._tafel_alt = None
            await ia.response.send_message(
                "✅ Town-Kanal eingerichtet. Die Tafel erscheint gleich hier "
                "und wird angepinnt. Mitspieler holen sich ihren Schlüssel "
                "mit /anmelden.", ephemeral=True)
            await bot._tafel_zeigen(sofort=True)

        @self.tree.command(name="town-adresse",
                           description="Adresse, die /anmelden verschickt "
                                       "(z. B. Tailscale Funnel). Nur fuer "
                                       "Admins.")
        @app_commands.default_permissions(manage_guild=True)
        @app_commands.guild_only()
        @app_commands.describe(adresse="z. B. https://mein-pc.xyz.ts.net - "
                                       "leer = anzeigen, auto = Heimnetz")
        async def town_adresse(ia: discord.Interaction, adresse: str = ""):
            # Build 407 (Bot 1.6). NUTZER: Mitspieler von aussen ueber
            # Tailscale Funnel (https). Bisher stand die Adresse nur in
            # town_bot.json - aendern hiess Datei von Hand bearbeiten.
            wunsch = (adresse or "").strip()
            if not wunsch:
                await ia.response.send_message(
                    "Town-Server für /anmelden: `%s`" % bot.adresse,
                    ephemeral=True)
                return
            if wunsch.lower() == "auto":
                neu, gespeichert = bot.adresse_auto, ""
            else:
                neu = gespeichert = K.adresse_saeubern(wunsch)
            if not neu:
                await ia.response.send_message(
                    "❌ Das ist keine gültige Adresse. Beispiel: "
                    "`https://mein-pc.xyz.ts.net` (ohne Pfad dahinter).",
                    ephemeral=True)
                return
            bot.adresse_speichern(gespeichert)
            bot.adresse = neu
            fenster_zeile("Neue Adresse fuer /anmelden: %s" % neu)
            await ia.response.send_message(
                "✅ /anmelden verschickt jetzt: `%s`\nWer schon verbunden "
                "ist, trägt in Dragend (Verwaltung, Reiter Town) nur den "
                "Town-Server neu ein – der Schlüssel bleibt gleich." % neu,
                ephemeral=True)

        @self.tree.command(name="anmelden",
                           description="Deinen Schluessel fuer Dragend holen "
                                       "(ein alter gilt danach nicht mehr).")
        @app_commands.describe(name="Dein Spitzname in der Town "
                                    "(leer = dein Discord-Name)")
        async def anmelden(ia: discord.Interaction, name: str = ""):
            schl = bot.daten.anmelden(
                ia.user.id, name or ia.user.display_name, time.time())
            await ia.response.send_message(
                "🔑 **Dein Dragend-Town-Zugang** (nur du siehst das):\n"
                "Town-Server: `%s`\nSchlüssel: `%s`\n\n"
                "Im Browser die Dragend-Verwaltung öffnen "
                "(`http://<MiSTer>:8090`), Reiter **Town**, beides bei "
                "„Town-Bot“ eintragen, Speichern, Testnachricht.\n"
                "Behalte den Schlüssel für dich. /anmelden noch einmal = "
                "neuer Schlüssel." % (bot.adresse, schl), ephemeral=True)

        @self.tree.command(name="abmelden",
                           description="Dich und deine Town-Daten loeschen.")
        async def abmelden(ia: discord.Interaction):
            ok = bot.daten.abmelden(ia.user.id)
            bot._tafel_alt = None
            await ia.response.send_message(
                "🗑️ Abgemeldet, deine Daten sind gelöscht." if ok
                else "Du warst nicht angemeldet.", ephemeral=True)

        @self.tree.command(name="wer", description="Wer ist gerade am MiSTer?")
        async def wer(ia: discord.Interaction):
            text = K.tafel_text(bot.daten, time.time(), bot.sprache)
            await ia.response.send_message(text.split("\n\n**")[0])

        @self.tree.command(name="bestenliste",
                           description="Spielzeit oder RA-Erfolge, Woche "
                                       "oder gesamt.")
        @app_commands.choices(
            art=[app_commands.Choice(name="Spielzeit", value="spielzeit"),
                 app_commands.Choice(name="RA-Erfolge", value="erfolge")],
            zeitraum=[app_commands.Choice(name="diese Woche", value="woche"),
                      app_commands.Choice(name="gesamt", value="gesamt")])
        async def bestenliste(ia: discord.Interaction,
                              art: app_commands.Choice[str],
                              zeitraum: app_commands.Choice[str] = None):
            await ia.response.send_message(K.bestenliste_text(
                bot.daten, art.value, zeitraum.value if zeitraum else "woche",
                time.time(), bot.sprache))

        @self.tree.command(name="spiel",
                           description="Wer hat ein Spiel gespielt?")
        @app_commands.describe(name="Teil des Spielnamens")
        async def spiel(ia: discord.Interaction, name: str):
            await ia.response.send_message(
                K.spiel_text(bot.daten, name, bot.sprache))

        # Build 411 (Bot 1.7): gemeinsame Wertungen
        @self.tree.command(name="wertung",
                           description="Wie hat die Town ein Spiel "
                                       "bewertet?")
        @app_commands.describe(spiel="Teil des Spielnamens")
        async def wertung(ia: discord.Interaction, spiel: str):
            await ia.response.send_message(
                K.wertung_text(bot.daten, spiel, bot.sprache))

        # Build 413 (Bot 1.8): Retro-Quiz des Tages
        @self.tree.command(name="quiz",
                           description="Die Rangliste des Retro-Quiz von "
                                       "heute.")
        async def quiz(ia: discord.Interaction):
            await ia.response.send_message(
                K.quiz_text(bot.daten, time.time(), bot.sprache))

        # Build 477 (Bot 2.4): fuer den Betreiber - die Spieler
        async def einer(ia, name):
            """Der Spieler zum Namen - oder None, dann ist schon
            geantwortet."""
            treffer = bot.daten.spieler_finden(name)
            if len(treffer) == 1:
                return treffer[0]
            await ia.response.send_message(
                "❌ Niemand heißt so - /town-spieler zeigt alle."
                if not treffer else
                "❌ Den Namen gibt es mehrfach, bitte die Nummer nehmen: "
                + ", ".join("`#%d`" % e["id"] for e in treffer),
                ephemeral=True)
            return None

        def admin(name, text):
            def rahmen(fn):
                fn = app_commands.default_permissions(manage_guild=True)(fn)
                fn = app_commands.guild_only()(fn)
                return self.tree.command(
                    name=name, description=text + " Nur fuer Admins.")(fn)
            return rahmen

        @admin("town-spieler", "Alle angemeldeten Spieler zeigen.")
        async def town_spieler(ia: discord.Interaction):
            zeilen = ["`#%d` %s%s%s" % (
                e["id"], K.entschaerfen(e["name"]),
                "" if e["discord"] else " – ohne Discord"
                + (", mit Netplay" if e["netplay"] else ""),
                " – **gesperrt**" if e["gesperrt"] else "")
                for e in bot.daten.spieler_liste()]
            text = "\n".join(["**%d Spieler**" % len(zeilen)] + zeilen)
            if len(text) > 1900:
                text = text[:1900].rsplit("\n", 1)[0] + "\n…"
            await ia.response.send_message(text, ephemeral=True)

        @admin("town-sperren", "Einen Spieler aussperren.")
        async def town_sperren(ia: discord.Interaction, name: str):
            e = await einer(ia, name)
            if e:
                bot.daten.sperren(e["id"], True)
                bot._tafel_alt = None
                await ia.response.send_message(
                    "🔒 %s ist gesperrt." % K.entschaerfen(e["name"]),
                    ephemeral=True)

        @admin("town-entsperren", "Einen Spieler wieder hereinlassen.")
        async def town_entsperren(ia: discord.Interaction, name: str):
            e = await einer(ia, name)
            if e:
                bot.daten.sperren(e["id"], False)
                await ia.response.send_message(
                    "🔓 %s ist wieder frei." % K.entschaerfen(e["name"]),
                    ephemeral=True)

        @admin("town-netplay", "Netplay-Zugang fuer einen Spieler ohne "
                               "Discord erlauben.")
        async def town_netplay(ia: discord.Interaction, name: str,
                               erlauben: bool = True):
            e = await einer(ia, name)
            if e:
                bot.daten.netplay_erlauben(e["id"], erlauben)
                await ia.response.send_message(
                    ("✅ %s kann jetzt in Dragend „Netplay einrichten“."
                     if erlauben else "✅ %s bekommt den Netplay-Zugang "
                     "nicht mehr. Wer ihn schon geholt hat, behält ihn.")
                    % K.entschaerfen(e["name"]), ephemeral=True)

        @admin("town-anmeldung", "Anmelden ohne Discord an- oder "
                                 "ausschalten.")
        async def town_anmeldung(ia: discord.Interaction, an: bool):
            bot.daten.anmelden_offen_setzen(an)
            await ia.response.send_message(
                "✅ Anmelden ohne Discord ist jetzt **%s**."
                % ("an" if an else "aus"), ephemeral=True)

        @admin("town-chat-loeschen", "Alle Chat-Nachrichten eines Spielers "
                                     "loeschen.")
        async def town_chat_loeschen(ia: discord.Interaction, name: str):
            e = await einer(ia, name)
            if e:
                n = bot.daten.chat_loeschen(sid=e["id"])
                await ia.response.send_message(
                    "🗑️ %d Nachricht(en) von %s sind im Town-Fenster "
                    "gelöscht. Was hier im Kanal steht, bitte von Hand "
                    "löschen." % (n, K.entschaerfen(e["name"])),
                    ephemeral=True)

        # Build 424 (Bot 2.0): die offenen Netplay-Raeume
        @self.tree.command(name="netplay",
                           description="Offene Netplay-Raeume auf dem "
                                       "Netplay-Server.")
        async def netplay(ia: discord.Interaction):
            if bot.netplay is None:
                await ia.response.send_message(
                    TN.t(bot.sprache, "nicht_da"), ephemeral=True)
                return
            await ia.response.send_message("\n".join(
                [TN.t(bot.sprache, "titel")] + TN.liste_zeilen(
                    bot.netplay.liste, bot.sprache, K.entschaerfen, 20))
                [:2000])

        # Build 426 (Bot 2.1): die Netplay-Adresse fuer Mitspieler
        @self.tree.command(name="netplay-adresse",
                           description="Adresse des Netplay-Servers, die "
                                       "Dragend beim Einrichten bekommt. Nur "
                                       "fuer Admins.")
        @app_commands.default_permissions(manage_guild=True)
        @app_commands.guild_only()
        @app_commands.describe(adresse="z. B. name.myfritz.net:7845 - leer "
                                       "= anzeigen, aus = keine")
        async def netplay_adresse(ia: discord.Interaction, adresse: str = ""):
            wunsch = (adresse or "").strip()
            if not wunsch:
                jetzt = bot.zugang.adresse_extern() if bot.zugang else ""
                await ia.response.send_message(
                    "Netplay-Adresse für Mitspieler: `%s`" % (
                        jetzt or "keine"), ephemeral=True)
                return
            if wunsch.lower() == "aus":
                neu = ""
            else:
                neu = TN.adresse_extern_saeubern(wunsch)
                if not neu:
                    await ia.response.send_message(
                        "❌ Das ist keine gültige Adresse. Beispiel: "
                        "`name.myfritz.net:7845`", ephemeral=True)
                    return
            bot.zugang_speichern(neu)
            fenster_zeile("Netplay-Adresse fuer Mitspieler: %s"
                          % (neu or "keine"))
            await ia.response.send_message(
                ("✅ Dragend bekommt beim Einrichten jetzt `%s` – den "
                 "Schlüssel liest der Bot aus netplay-server.ini." % neu)
                if neu else "✅ Netplay-Zugang für Mitspieler ist aus.",
                ephemeral=True)

        @self.tree.command(name="town-hits",
                           description="Die bestbewerteten Spiele der Town.")
        async def town_hits(ia: discord.Interaction):
            await ia.response.send_message(
                K.town_hits_text(bot.daten, bot.sprache))

    # ------------------------------------------------------------- Ablauf
    async def setup_hook(self):
        self.loop.create_task(self._takt())

    async def _befehle_anmelden(self, guild):
        try:
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        except discord.HTTPException as e:
            print("Befehle fuer %s nicht angemeldet: %s" % (guild.name, e))

    async def on_disconnect(self):
        self.api.discord = "getrennt"

    async def on_resumed(self):
        self.api.discord = "an"

    async def on_ready(self):
        self.api.discord = "an"
        print("In Discord als %s - auf %d Server(n)." % (self.user,
                                                          len(self.guilds)))
        for g in self.guilds:
            await self._befehle_anmelden(g)
        kanal = await self._kanal()
        if kanal is None:
            print("Noch kein Town-Kanal: in Discord im gewuenschten Kanal "
                  "/town-einrichten eingeben.")
        else:
            # Build 404: zeigen, WOHIN der Bot schreibt
            print("Town-Kanal: #%s" % getattr(kanal, "name", kanal))

    async def on_guild_join(self, guild):
        await self._befehle_anmelden(guild)

    async def _kanal(self):
        kid = self.daten.einstellung("kanal")
        if not kid:
            return None
        k = self.get_channel(int(kid))
        if k is None:
            try:
                k = await self.fetch_channel(int(kid))
            except discord.HTTPException:
                return None
        return k

    async def _takt(self):
        await self.wait_until_ready()
        while not self.is_closed():
            try:
                await self._netplay_takt()
                await self._ausgang_leeren()
                await self._tafel_zeigen()
            except Exception as e:                       # noqa: BLE001
                print("Fehler im Takt: %s" % type(e).__name__)
            await asyncio.sleep(TAKT)

    async def _netplay_takt(self):
        """Build 424: den Netplay-Server fragen (in einem Faden - die
        Abfrage wartet auf das Netz) und Neues melden."""
        if self.netplay is None:
            return
        await self.loop.run_in_executor(
            None, netplay_runde, self.netplay, self.api, self.daten,
            self.sprache)

    def _netplay_tafel(self):
        """Die Zeilen fuer die Tafel - oder None ohne Netplay-Server."""
        if self.netplay is None:
            return None
        return [TN.t(self.sprache, "titel")] + TN.liste_zeilen(
            self.netplay.liste, self.sprache, K.entschaerfen, 8)

    async def on_message(self, nachricht):
        """Build 405: Nachrichten im Town-Kanal ins Town-Fenster - nicht
        die eigenen (die stehen schon drin) und keine anderer Bots."""
        if not self.lesen or nachricht.author.bot or nachricht.webhook_id:
            return
        kid = self.daten.einstellung("kanal")
        if not kid or str(nachricht.channel.id) != str(kid):
            return
        text = nachricht.clean_content
        if nachricht.attachments and not text:
            text = "[Bild/Datei]"
        name = getattr(nachricht.author, "display_name", None) \
            or str(nachricht.author)
        self.api.discord_nachricht(name, text)

    async def _dm_senden(self, discord_id, text):
        """Build 405: eine Freundesnachricht als Discord-Direktnachricht."""
        try:
            nutzer = await self.fetch_user(int(discord_id))
            await nutzer.send(text)
        except discord.Forbidden:
            print("Direktnachricht nicht moeglich (Empfaenger hat "
                  "Direktnachrichten aus).")
        except (discord.HTTPException, ValueError) as e:
            print("Direktnachricht nicht gesendet: %s" % type(e).__name__)

    async def _ausgang_leeren(self):
        kanal = await self._kanal()
        while not self.api.ausgang.empty():
            auftrag = self.api.ausgang.get_nowait()
            if isinstance(auftrag, tuple) and auftrag[0] == "dm":
                await self._dm_senden(auftrag[1], auftrag[2])
            elif kanal is None:
                continue                  # ohne Kanal: verwerfen
            else:
                try:
                    await kanal.send(auftrag)
                except discord.HTTPException as e:
                    print("Meldung nicht gesendet: %s" % e.status)
            await asyncio.sleep(1.0)

    async def _tafel_zeigen(self, sofort=False):
        kanal = await self._kanal()
        if kanal is None:
            return
        jetzt = time.time()
        text = K.tafel_text(self.daten, jetzt, self.sprache,
                            netplay=self._netplay_tafel())
        kern = text.rsplit("\n", 1)[0]           # ohne "Stand"
        if not sofort and kern == self._tafel_alt \
                and jetzt - self._tafel_zeit < TAFEL_SPAETESTENS:
            return
        mid = self.daten.einstellung("tafel")
        nachricht = None
        if mid:
            try:
                nachricht = await kanal.fetch_message(int(mid))
                await nachricht.edit(content=text)
            except discord.HTTPException:
                nachricht = None
        if nachricht is None:
            nachricht = await kanal.send(text)
            self.daten.einstellung_setzen("tafel", nachricht.id)
            try:
                await nachricht.pin()
            except discord.HTTPException:
                print("Tafel nicht angepinnt (Recht 'Manage Messages' / "
                      "'Nachrichten verwalten' fehlt).")
        self._tafel_alt = kern
        self._tafel_zeit = jetzt


def fenster_zeile(text):
    """Build 404: eine Zeile mit Uhrzeit ins Bot-Fenster."""
    print("%s  %s" % (time.strftime("%H:%M:%S"), text), flush=True)


def netplay_runde(netplay, api, daten, sprache):
    """Eine Abfrage des Netplay-Servers: Neues in den Kanal, ins
    Town-Fenster und ins Protokoll (mit und ohne Discord dasselbe)."""
    for art, r in netplay.abfragen():
        try:
            api.ausgang.put_nowait(
                TN.meldung(art, r, sprache, K.entschaerfen))
        except queue.Full:
            pass
        if art == "wartet":
            # wie "sucht Mitspieler" aus Dragend: Town-Fenster, Ticker
            daten.verlauf_dazu(
                "netplay", r["host"], "%s (%s)" % (
                    TN.spiel_ohne_endung(r["spiel"]), r["system"]),
                time.time())
        fenster_zeile("Netplay: %s %s - %s (%s)" % (
            r["host"], "wartet" if art == "wartet" else "spielt",
            TN.spiel_ohne_endung(r["spiel"]), r["system"]))


def ohne_discord(netplay, api, daten, sprache, sekunden=None,
                 schlaf=time.sleep):
    """Die Town ohne Discord: Netplay-Raeume beobachten, Meldungen fuer den
    Kanal verwerfen (sonst kaemen sie Stunden spaeter alle auf einmal).
    sekunden: danach zurueck, um Discord wieder zu versuchen; None = bis zum
    Beenden. Chat, Post und Tafel laufen im HTTP-Teil, nicht hier."""
    rest = sekunden
    while rest is None or rest > 0:
        if netplay is not None:
            try:
                netplay_runde(netplay, api, daten, sprache)
            except Exception as e:                       # noqa: BLE001
                print("Fehler im Takt: %s" % type(e).__name__)
        while not api.ausgang.empty():
            api.ausgang.get_nowait()
        schritt = TAKT if rest is None else min(TAKT, rest)
        schlaf(schritt)
        if rest is not None:
            rest -= schritt


def netplay_einrichten(cfg, ordner):
    """Build 424 (Bot 2.0): der Netplay-Server, wenn einer da ist -
    town_netplay.Anbindung oder None. Sagt im Fenster, was gilt (nie den
    Schluessel)."""
    adresse, schluessel, quelle = TN.einstellungen(cfg, ordner)
    if adresse is None:
        if quelle == "adresse_ungueltig":
            print("Netplay: \"netplay_adresse\" in town_bot.json ist "
                  "ungueltig (Beispiel: http://192.168.178.50:7845).")
        elif quelle == "ini_gesperrt":
            print("Netplay: netplay-server.ini ist nicht lesbar (unter Linux "
                  "gehoert sie dem Netplay-Dienst) - den Wert von key= als "
                  "\"netplay_schluessel\" in town_bot.json eintragen.")
        elif quelle == "kein_schluessel":
            print("Netplay: netplay-server.ini gefunden, aber ohne key= - "
                  "den Netplay-Server einmal starten, dann den Bot neu.")
        elif quelle != "aus":
            print("Netplay: kein Netplay-Server gefunden (netplay-server.ini"
                  " neben dem Bot oder im Ordner \"Server\") - ohne.")
        return None
    np = TN.Anbindung(adresse, schluessel, protokoll=fenster_zeile)
    print("Netplay-Server: %s (Schluessel aus %s) - offene Raeume kommen in "
          "den Town-Kanal." % (adresse, os.path.basename(quelle) or quelle))
    return np


def ausgabe_sicher():
    """Build 401: Server- und Nutzernamen koennen Emoji enthalten. Laeuft
    die Ausgabe nicht in ein Konsolenfenster (Protokolldatei, Dienst in
    der Cloud), schreibt Windows mit cp1252 - dann wuerde schon ein
    print() den Bot beenden. Was nicht darstellbar ist, wird ersetzt."""
    for strom in (sys.stdout, sys.stderr):
        try:
            strom.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    ausgabe_sicher()
    ap = argparse.ArgumentParser(description="Dragend Town Bot")
    ap.add_argument("--ordner", default=ordner_standard(),
                    help="wo town_bot.json und town.db liegen")
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--adresse", default=None,
                    help="wie Dragend den Bot erreicht (fuer /anmelden)")
    ap.add_argument("--sprache", default=None, choices=("de", "en"))
    ap.add_argument("--verwalten", action="store_true",
                    help="Spieler sperren, Nachrichten loeschen ... "
                         "(der Bot darf weiterlaufen)")
    a = ap.parse_args(argv)
    os.makedirs(a.ordner, exist_ok=True)
    pfad = os.path.join(a.ordner, CONFIG)
    if a.verwalten:
        import town_verwalten
        return town_verwalten.main(a.ordner, lambda: config_laden(pfad))
    cfg = config_laden(pfad)
    aus_env = bool(os.environ.get("DRAGEND_TOWN_TOKEN"))
    roh = os.environ.get("DRAGEND_TOWN_TOKEN") or cfg.get("token") or ""
    token = token_saeubern(roh)
    if token and not token_gueltig(token):
        print("Der gespeicherte Token ist kein gueltiger Bot-Token - bitte "
              "neu eingeben.")
        token = ""
        cfg.pop("token", None)
    elif token and token != roh and not aus_env:
        # Build 402: mit Steuerzeichen gespeichert - gereinigt zurueck
        cfg["token"] = token
        config_speichern(pfad, cfg)
        print("Token bereinigt (es war ein unsichtbares Zeichen darin).")
    if not token and cfg.get("ohne_discord") is not True:
        if not sys.stdin or not sys.stdin.isatty():
            print("Kein Token: DRAGEND_TOWN_TOKEN setzen oder einmal von "
                  "Hand starten.")
            return 2
        cfg = ersteinrichtung(pfad, cfg)
        token = cfg.get("token") or ""
    port = a.port or int(cfg.get("port") or S.PORT)
    sprache = a.sprache or cfg.get("sprache") or "de"
    auto = "http://%s:%d" % (S.lan_adresse(), port)
    # Build 407: eine Adresse mit Tippfehler wuerde /anmelden an alle
    # verschicken - dann lieber die automatische, mit Hinweis.
    wunsch = a.adresse or cfg.get("adresse") or ""
    adresse = K.adresse_saeubern(wunsch) if wunsch else ""
    if wunsch and not adresse:
        print("Die Adresse \"%s\" ist ungueltig (Beispiel: "
              "https://mein-pc.xyz.ts.net) - es gilt die automatische."
              % wunsch[:80])
    adresse = adresse or auto

    def adresse_speichern(neu):
        stand = config_laden(pfad)
        if neu:
            stand["adresse"] = neu
        else:
            stand.pop("adresse", None)
        config_speichern(pfad, stand)
    daten = K.Daten(os.path.join(a.ordner, "town.db"))
    api = K.Api(daten, sprache, protokoll=fenster_zeile)
    server = S.TownServer(api, port)
    try:
        server.start()
    except OSError as e:
        print("Port %d ist belegt oder gesperrt (%s)." % (port, e))
        return 1
    print("Dragend Town Bot %s" % K.VERSION)
    print("Town-Server fuer Dragend: %s" % adresse)
    if adresse == auto:
        print("Diese Adresse erreichen nur MiSTer in deinem Heimnetz. Fuer "
              "Mitspieler von aussen:\nTailscale Funnel einrichten und in "
              "Discord /town-adresse eingeben (Einrichtung, Kapitel 10).")
    print("Angemeldete Spieler: %d" % daten.anzahl_spieler())
    print("Anmelden ohne Discord: %s" % (
        "an" if daten.anmelden_offen() else "aus"))
    if os.name == "nt":
        print("Fenster offen lassen - Schliessen beendet den Bot.")
        firewall = "die Windows-Firewall"
    else:
        # Build 422: unter Linux laeuft er spaeter meist als Dienst
        print("Fenster offen lassen - Schliessen beendet den Bot (als "
              "Dienst: dienst_einrichten.sh).")
        firewall = "eine Firewall (etwa ufw)"
    # Build 404: der haeufigste Grund, warum Dragend nicht ankommt
    print("Erscheint bei der Testnachricht aus Dragend hier keine Zeile "
          "\"Verbunden: ...\",\nblockt %s Port %d "
          "(Handbuch 8l-3, \"Wenn Dragend den Bot nicht erreicht\").\n"
          % (firewall, port))
    lesen = cfg.get("kanal_lesen") is not False
    netplay = netplay_einrichten(cfg, a.ordner)

    # Build 426 (Bot 2.1): Dragend holt Adresse und Schluessel beim Bot
    def zugang_speichern(neu):
        stand = config_laden(pfad)
        if neu:
            stand["netplay_adresse_extern"] = neu
        else:
            stand.pop("netplay_adresse_extern", None)
        config_speichern(pfad, stand)
    zugang = TN.Zugang(lambda: config_laden(pfad), a.ordner, netplay)
    api.netplay_zugang = zugang.holen
    # Build 449 (Bot 2.2): Dragend zeigt die offenen Raeume im Menue
    if netplay is not None:
        api.netplay_raeume = lambda: netplay.liste
    if zugang.adresse_extern():
        print("Netplay einrichten in Dragend: Mitspieler bekommen %s und den "
              "Schluessel aus netplay-server.ini.\n" % zugang.adresse_extern())
    elif netplay is not None:
        print("Fuer \"Netplay einrichten\" in Dragend: in Discord "
              "/netplay-adresse <deine Adresse>:7845 eingeben.\n")
    sicherung = TS.Sicherung(daten, a.ordner, lambda: config_laden(pfad),
                             protokoll=fenster_zeile)
    sicherung.starten()
    stand = {"lesen": lesen, "adresse": adresse}

    def discord_lauf():
        """Mit Discord verbinden; kehrt erst beim Beenden zurueck."""
        bot = TownBot(daten, api, stand["adresse"], sprache,
                      lesen=stand["lesen"],
                      adresse_speichern=adresse_speichern, adresse_auto=auto,
                      netplay=netplay, zugang=zugang,
                      zugang_speichern=zugang_speichern)
        try:
            bot.run(token, log_level=logging.WARNING)
        finally:
            stand["adresse"] = bot.adresse       # /town-adresse von eben

    try:
        if not token:
            print("Ohne Discord: Chat, Post, Tafel und Bestenlisten laufen "
                  "trotzdem.")
            ohne_discord(netplay, api, daten, sprache)
        while True:
            try:
                api.discord = "getrennt"
                discord_lauf()
                return 0
            except discord.PrivilegedIntentsRequired:
                if not stand["lesen"]:
                    raise
                # Build 405: "Message Content Intent" ist nicht freigegeben -
                # dann ohne Mitlesen des Kanals weiter.
                print("Hinweis: Was im Discord-Kanal geschrieben wird, sieht "
                      "man am MiSTer erst,\nwenn im Entwicklerportal unter "
                      "\"Bot\" der Schalter \"Message Content Intent\" an "
                      "ist.\nDer Bot laeuft jetzt ohne diese Funktion "
                      "weiter.\n")
                stand["lesen"] = False
            except discord.LoginFailure:
                # Bot 2.4: nicht mehr beenden - die Town haengt nicht an
                # Discord. Noch einmal versuchen hilft hier nicht.
                api.discord = "token"
                print("Discord lehnt den Token ab. In %s den Eintrag "
                      "\"token\" loeschen und neu starten.\nDie Town laeuft "
                      "so lange ohne Discord weiter." % pfad)
                ohne_discord(netplay, api, daten, sprache)
            except Exception as e:                       # noqa: BLE001
                # Build 402: verstaendlich statt PyInstaller-Absturz - und
                # ohne den Token, falls er in der Meldung steckt
                text = str(e).replace(token, "***")[:200]
                print("Fehler: %s: %s" % (type(e).__name__, text))
                if isinstance(e, (OSError, asyncio.TimeoutError)):
                    print("Hat dieser PC Internet? Discord ist nicht "
                          "erreichbar.")
                print("Die Town laeuft ohne Discord weiter, neuer Versuch in "
                      "%d Sekunden." % DISCORD_PAUSE)
                ohne_discord(netplay, api, daten, sprache, DISCORD_PAUSE)
    except KeyboardInterrupt:
        return 0
    finally:
        sicherung.stoppen()
        server.stop()


if __name__ == "__main__":
    rc = main()
    if getattr(sys, "frozen", False) and rc:
        input("Enter zum Beenden ...")
    sys.exit(rc)
