#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ein nachgebautes RetroAchievements fuer die Tests von Build 480 und Dragend
PC 2.2. Die Felder sind die, die der echte Server am 29.12.2026 geschickt hat,
Spiele und Erfolge sind erfunden."""
import io
import json
import os
import struct
import urllib.error
import urllib.parse
import zlib

NAME, SCHLUESSEL = "tester", "supergeheim"
SPIELE = [
    # Nummer, Titel, System, Softcore, Hardcore, alle, zuletzt, Art
    (228, "Kletterheld", "SNES", 4, 2, 6, "2026-12-27T22:43:46+00:00", None),
    (10, "Blitzigel", "Genesis/Mega Drive", 18, 18, 18,
     "2026-12-20T10:00:00+00:00", "mastered"),
    (724, "Steinregen", "Game Boy", 24, 8, 24, "2026-11-02T10:00:00+00:00",
     "completed"),
    (33, "Roboterland mit einem wirklich sehr langen Namen, der nie passt",
     "NES", 16, 8, 24, "2026-12-22T10:00:00+00:00", "beaten-softcore"),
]
OHNE = (900, "Neuland", "NES", 0, 0, 12, "2026-12-28 09:00:00", None)
ERFOLGE = [
    ("Erster Schritt", "Schaffe das erste Level", 5, "101", 1, 1),
    ("Höhenflug", "Fliege ein ganzes Level lang, ohne auch nur ein einziges "
     "Mal den Boden zu berühren, und erreiche das Ziel", 10, "102", 1, 0),
    ("Münzsammler", "Sammle 100 Münzen", 10, "103", 1, 0),
    ("Geheimgang", "Finde einen versteckten Ausgang", 20, "104", 1, 1),
    ("Ohne Kratzer", "Besiege den Endgegner ohne Treffer", 25, "105", 0, 0),
    ("Alles gesehen", "Finde alle Ausgänge", 25, "106", 0, 0)]


def png(farbe, kante=64):
    def teil(art, d):
        return struct.pack(">I", len(d)) + art + d + struct.pack(
            ">I", zlib.crc32(art + d))
    zeile = b"\0" + bytes(farbe) * kante
    return b"\x89PNG\r\n\x1a\n" + teil(b"IHDR", struct.pack(
        ">IIBBBBB", kante, kante, 8, 2, 0, 0, 0)) + teil(
            b"IDAT", zlib.compress(zeile * kante)) + teil(b"IEND", b"")


class Antwort(io.BytesIO):
    status = 200


class Nachbau(object):
    """Ersetzt urllib.request.urlopen in fe/retroachievements.py."""

    def __init__(self):
        self.weg, self.fragen, self.ganz_neu = False, [], False
        self.ohne_zuletzt = False

    def __call__(self, req, timeout=0):
        u = urllib.parse.urlparse(req.full_url)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        was = os.path.basename(u.path)
        self.fragen.append(was)
        if self.weg:
            raise urllib.error.URLError("kein Netz")
        assert (q["u"], q["y"]) == (NAME, SCHLUESSEL)
        return Antwort(json.dumps(getattr(self, was[:-4])(q)).encode())

    def API_GetUserCompletionProgress(self, q):
        liste = [{"GameID": a, "Title": b, "ConsoleID": 1, "ConsoleName": c,
                  "ImageIcon": "/Images/%06d.png" % a, "NumAwarded": d,
                  "NumAwardedHardcore": e, "MaxPossible": f,
                  "MostRecentAwardedDate": g, "HighestAwardKind": h}
                 for a, b, c, d, e, f, g, h in SPIELE]
        von = int(q["o"])
        return {"Count": len(liste), "Total": len(liste),
                "Results": liste[von:von + int(q["c"])]}

    def API_GetUserRecentlyPlayedGames(self, _q):
        if self.ohne_zuletzt:
            return {"message": "zu viele Anfragen"}
        raus = []
        for a, b, c, d, e, f, g, _h in (OHNE, SPIELE[2], (
                901, "Ohne Erfolge", "NES", 0, 0, 0, OHNE[6], None)):
            raus.append({"GameID": a, "Title": b, "ConsoleName": c,
                         "ImageIcon": "/Images/%06d.png" % a,
                         "LastPlayed": "2026-12-29 08:00:00"
                         if a == 724 else g, "NumAchieved": d,
                         "NumAchievedHardcore": e,
                         "NumPossibleAchievements": f})
        return raus

    def API_GetUserSummary(self, _q):
        return {"TotalPoints": 2717, "TotalSoftcorePoints": 3941,
                "TotalTruePoints": 6033, "Rank": 48937,
                "TotalRanked": 178207, "MemberSince": "2026-03-18 10:00:00",
                "Motto": "privat", "RecentAchievements": {}}

    def API_GetGameInfoAndUserProgress(self, q):
        nr = int(q["g"])
        liste = ERFOLGE
        if nr == OHNE[0]:
            liste = [e[:4] + (0, 0) for e in ERFOLGE] * 2
        elif nr == 10:
            liste = [e[:4] + (1, 1) for e in ERFOLGE] * 3
        elif nr == 724:
            liste = [e[:4] + (1, e[5]) for e in ERFOLGE] * 4
        elif nr != 228:
            liste = ERFOLGE * 4
        elif self.ganz_neu:
            liste = [e[:4] + (1, e[5]) for e in ERFOLGE]
        raus = {}
        for i, (a, b, c, d, sc, hc) in enumerate(liste):
            e = {"ID": i, "Title": a, "Description": b, "Points": c,
                 "BadgeName": d, "DisplayOrder": i}
            if sc:
                e["DateEarned"] = "2026-12-14 23:30:00"
            if hc:
                e["DateEarnedHardcore"] = "2026-12-14 23:30:00"
            raus[str(i)] = e
        return {"ID": nr, "Achievements": raus}


def einrichten(RA, PCE, ordner):
    """RA-Modul und fe/pc_erfolge.py auf den Wegwerf-Ordner stellen."""
    n = Nachbau()
    RA.RA_CONFIG_FILE = os.path.join(ordner, "ra.cfg")
    RA.RA_DISABLED_FLAG = os.path.join(ordner, "ra_aus")
    RA.RA_ACHIEVEMENTS_CACHE_FILE = os.path.join(ordner, "ra_cache.json")
    RA.RA_PROGRESS_SUMMARY_FILE = os.path.join(ordner, "ra_summe.json")
    RA._has_network = lambda: True
    RA.urllib.request.urlopen = n
    PCE.BADGE_DIR = os.path.join(ordner, "ra_badges")
    os.makedirs(PCE.BADGE_DIR)
    with open(RA.RA_CONFIG_FILE, "w") as f:
        f.write("%s\n%s\n" % (NAME, SCHLUESSEL))
    return n
