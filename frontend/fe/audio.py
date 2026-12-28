#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Audio: Lautstaerke-Verwaltung, Navigations-Soundeffekte (selbst
erzeugte WAVs), MusicPlayer (MP3 + Rainwave-Internetradio). Ausgelagert
aus frontend.py (Modularisierung, Git-Branch 'modular-refactor').

Zwei ehemals WEIT AUSEINANDERLIEGENDE Bloecke aus dem Original hier
zusammengefuehrt (Lautstaerke-Grundlagen lagen frueher im Code, SFX/
MusicPlayer deutlich spaeter) - gehoeren inhaltlich klar zusammen,
kein Grund, sie getrennt zu halten.

VOLUME (siehe cycle_volume() in MusicPlayer) wird von frontend.py aus
an EINER Stelle direkt gelesen (system_items(), fuer die Menue-
Beschriftung) - dieselbe Einfrier-Falle wie bei CURRENT_LANG waere
hier bei einem einfachen Import aufgetreten. Wie bei current_lang()
geloest: get_volume() als Funktion, die IMMER den aktuellen Wert
liefert (hier unproblematisch, da system_items() nur bei Menue-
Aufbau aufgerufen wird, keine heisse Stelle wie Framebuffer.text()).
"""
import os, sys, glob, shutil, subprocess, threading, time, wave, struct, math, random, signal
import fe.atomar as ATOMAR  # Build 423: ganz oder gar nicht
from fe.log import LOG

try:
    import rainwave
except Exception:
    rainwave = None

MPG123_BIN  = "/usr/bin/mpg123"

MUSIC_DIR   = "/media/fat/music"
MUSIC_ENABLED_FILE = "/media/fat/frontend/music_enabled"
MUSIC_SOURCE_FILE  = "/media/fat/frontend/music_source"   # "mp3"/"radio" + Stations-sid
VOLUME_FILE = "/media/fat/frontend/volume"   # Lautstaerke 0-100 (Musik + Menue-Sounds)

# NEUES FEATURE (Nutzerwunsch: Lautstaerke-Regler fuer Musik UND
# Menue-Sounds, uebernommen aus einem separat vorbereiteten, auf
# echter MiSTer-Hardware getesteten Vorschlag - siehe
# docs/notizen/CHANGES_VOLUME.md). Zwei unterschiedliche Mechanismen, weil Musik
# und Menue-Sounds technisch verschieden abgespielt werden: Musik
# laeuft ueber mpg123, das einen eingebauten Skalierungsfaktor
# (-f 0..32768) hat. Menue-Sounds sind selbst erzeugte WAVs, abgespielt
# ueber aplay - aplay hat KEINEN Lautstaerke-Schalter, deshalb steckt
# die Lautstaerke dort in der AMPLITUDE der erzeugten WAV-Datei selbst
# (werden bei einer Aenderung neu erzeugt statt nur neu abgespielt).
def _load_volume():
    try:
        return max(0, min(100, int(open(VOLUME_FILE).read().strip())))
    except (OSError, ValueError):
        return 100

def _save_volume(v):
    try:
        os.makedirs(os.path.dirname(VOLUME_FILE), exist_ok=True)
        with ATOMAR.datei(VOLUME_FILE) as f:
            f.write(str(int(v)))
    except OSError:
        pass

VOLUME = _load_volume()   # 0-100; global, von Musik (mpg123 -f) UND SFX genutzt

# Build 473 (Nutzer: "zeitmaschine und zufallszock ... der sound sehr laut").
# Gemessen am Geraet: zeitreise.mp3 liegt im Mittel bei 8.000 bis 10.000,
# die Ladeklaenge bei 1.300 bis 4.000. zufall_ziehung.mp3 ist von sich aus
# leise und wird deshalb nur wenig gesenkt.
LEISER = {"zeitreise": 0.3, "zufall_ziehung": 0.7}

def _mpg_scale(name=None):
    """mpg123 -f Skalierungsfaktor (0..32768) fuer die aktuelle Lautstaerke.
    name: ein Klang aus LEISER wird entsprechend leiser."""
    return str(int(32768 * VOLUME * LEISER.get(name, 1.0) / 100))

def _regenerate_sfx():
    """Menue-Sound-WAVs bei geaenderter Lautstaerke neu erzeugen - aplay hat
    keinen Volume-Schalter, also steckt die Lautstaerke in der Amplitude.

    BUILD 420 (Nutzer: "wenn ich unter System auf Anzeige & Sound gehe und
    dort die Lautstaerke von 0 % bis 100 % durchklicke, haengt das
    Frontend immer kurz"). Bis hier wurden bei JEDEM Druck alle Dateien
    geloescht und jeder Klang Abtastwert fuer Abtastwert in Python neu
    gerechnet - gut 20 Sinus-Klaenge und acht Ladeklaenge zu je 37.000
    Werten. Auf dem PC 125 ms, auf dem MiSTer Sekunden, und so lange hielt
    der Faden die GIL: das Frontend kam kaum noch dran. Jetzt werden die
    Klaenge EINMAL je Programmlauf bei 100 % gerechnet (_sfx_basis(), mit
    Atempausen) und je Druck nur noch skaliert (_skalieren(), in C ueber
    audioop) und ueber .tmp/os.replace() geschrieben - kein Loeschen
    vorher, also auch keine Luecke, in der ein Klang fehlt."""
    try:
        os.makedirs(SFX_DIR, exist_ok=True)
    except OSError:
        return
    faktor = VOLUME / 100.0
    for name, (roh, rate, kanaele) in sorted(_sfx_basis().items()):
        _wav_atomar(os.path.join(SFX_DIR, name + ".wav"),
                    _skalieren(roh, faktor), rate, kanaele)
        time.sleep(0)

# Build 420: audioop rechnet das Skalieren in C (Python bis 3.12; auf dem
# MiSTer 3.9). Fehlt es, faellt _skalieren() auf eine Schleife mit
# Atempausen zurueck.
try:
    import warnings as _warnings
    with _warnings.catch_warnings():
        _warnings.simplefilter("ignore")
        import audioop as _AUDIOOP
except ImportError:                                      # pragma: no cover
    _AUDIOOP = None

# Wie viele Abtastwerte eine Python-Schleife rechnet, bevor sie die GIL
# kurz abgibt (time.sleep(0)) - Build 420, siehe _regenerate_sfx().
SFX_HAPPEN = 512


def _skalieren(roh, faktor):
    """16-Bit-Abtastwerte (little endian) mit faktor skalieren, auf den
    Wertebereich begrenzt - genau wie audioop.mul() (abgerundet)."""
    roh = bytes(roh[:len(roh) // 2 * 2])
    if faktor == 1.0:
        return roh
    if _AUDIOOP is not None and sys.byteorder == "little":
        return _AUDIOOP.mul(roh, 2, faktor)
    import array
    werte = array.array("h")
    werte.frombytes(roh)
    if sys.byteorder != "little":
        werte.byteswap()
    for i in range(len(werte)):
        v = werte[i] * faktor
        werte[i] = (-32768 if v < -32767 else
                    (32767 if v > 32767 else int(math.floor(v))))
        if not i % SFX_HAPPEN:
            time.sleep(0)
    if sys.byteorder != "little":
        werte.byteswap()
    return werte.tobytes()


def _wav_lesen(pfad, nur_mono=False):
    """(Abtastwerte, Rate, Kanaele) einer 16-Bit-WAV - oder None."""
    try:
        with wave.open(pfad, "rb") as wf:
            if wf.getsampwidth() != 2:
                return None
            if nur_mono and wf.getnchannels() != 1:
                return None
            return (wf.readframes(wf.getnframes()), wf.getframerate(),
                    wf.getnchannels())
    except (wave.Error, OSError, EOFError):
        return None


def _wav_atomar(ziel, daten, rate, kanaele=1):
    """WAV schreiben ueber .tmp und os.replace() - aplay liest nie eine
    halbe Datei, und eine volle Karte laesst die alte stehen."""
    tmp = ziel + ".tmp"
    try:
        with wave.open(tmp, "wb") as wf:
            wf.setnchannels(kanaele)
            wf.setsampwidth(2)
            wf.setframerate(rate)
            wf.writeframes(daten)
        os.replace(tmp, ziel)
        return True
    except (wave.Error, OSError):
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


_SFX_BASIS = {}


def _sfx_basis():
    """Alle Menue-Klaenge bei 100 % Lautstaerke, einmal je Programmlauf:
    {name: (Abtastwerte, Rate, Kanaele)} - dieselben Klaenge wie in
    _ensure_sfx_files(), nur ohne die Lautstaerke."""
    if _SFX_BASIS:
        return _SFX_BASIS
    basis = {}
    for name, (f0, f1, dur) in SFX_DEFS.items():
        basis[name] = (bytes(_synth_tone_samples(f0, f1, dur, 0.35, 22050)),
                       22050, 1)
    for name, segments in SFX_CHIME_DEFS.items():
        if name == "achievement":
            quelle = _wav_lesen(ACHIEVEMENT_SFX_SOURCE)
            if quelle is not None:
                basis[name] = quelle
                continue
        roh = bytearray()
        for f0, f1, dur in segments:
            roh += _synth_tone_samples(f0, f1, dur, 0.35 * LEISER.get(name, 1.0),
                                       22050)
        basis[name] = (bytes(roh), 22050, 1)
    for name in LADE_KLAENGE:
        quelle = _wav_lesen(os.path.join(LADE_QUELLE, "lade_%s.wav" % name),
                            nur_mono=True)
        if quelle is not None:
            basis["lade_" + name] = (_skalieren(quelle[0], LADE_PEGEL),
                                     quelle[1], 1)
    _SFX_BASIS.update(basis)
    return _SFX_BASIS

_volume_apply_lock = None

def _apply_volume_async(player):
    """SFX-Neuerzeugung + Musik-Neustart im Hintergrund - beides ist auf dem
    MiSTer traege bzw. blockierend (Popen.wait bis 2s), also NICHT im
    Menue-Thread. Ein Lock serialisiert schnelle Mehrfach-Druecke; jeder
    Lauf nutzt das dann aktuelle VOLUME (letzter gewinnt).

    BUGFIX (uebernommen aus separat vorbereitetem Vorschlag, siehe
    CHANGES_v4.2_FIXES.md): rief bisher player._stop_current() und
    player._start_current() als ZWEI getrennte Aufrufe auf - dazwischen
    konnte tick() (aus dem Menue-Thread) ebenfalls einen Start ausloesen,
    zwei mpg123-Prozesse liefen dann gleichzeitig (doppelter/verzerrter
    Radio-Stream). _start_current() beendet jetzt selbst, unter
    _proc_lock, zuerst den alten Prozess, bevor der neue startet - ein
    einziger, atomarer Aufruf reicht."""
    global _volume_apply_lock
    if _volume_apply_lock is None:
        _volume_apply_lock = threading.Lock()
    def _worker():
        with _volume_apply_lock:
            _regenerate_sfx()
            if player.enabled and not player.paused_for_core:
                player._start_current()
    threading.Thread(target=_worker, daemon=True).start()

# ----------------------------------------------------------------------------
# NAVIGATIONS-SOUNDEFFEKTE (selbst erzeugte Sinuston-WAVs, aplay)
#
# Kein Download noetig - die kurzen Toene werden beim ersten Start
# einmalig selbst synthetisiert (reines math/struct) und unter
# SFX_DIR abgelegt. Abgespielt wird "fire and forget" ueber `aplay`
# (Teil von alsa-utils, auf MiSTer bereits vorhanden) - laeuft parallel
# zur Hintergrundmusik; ist die Soundkarte gerade belegt ("device
# busy"), wird der Effekt einfach uebersprungen statt etwas zu stoeren.
# Eine Drossel verhindert, dass beim Halten einer Richtungstaste (mit
# Turbo-Beschleunigung) zu viele Prozesse pro Sekunde losgehen.
SFX_DIR = "/media/fat/frontend/sfx"
SFX_ENABLED_FLAG_FILE = "/media/fat/frontend/sfx_disabled"
SFX_MIN_GAP = 0.07   # Sekunden zwischen zwei Soundeffekten (Drossel)

def sfx_enabled_flag():
    return not os.path.exists(SFX_ENABLED_FLAG_FILE)

def toggle_sfx():
    if os.path.exists(SFX_ENABLED_FLAG_FILE):
        try:
            os.remove(SFX_ENABLED_FLAG_FILE)
        except OSError:
            pass
    else:
        try:
            dirname = os.path.dirname(SFX_ENABLED_FLAG_FILE)
            if dirname:
                os.makedirs(dirname, exist_ok=True)
            open(SFX_ENABLED_FLAG_FILE, "w").close()
        except OSError:
            pass

def _synth_tone_samples(freq_start, freq_end, duration_ms, volume, sample_rate):
    """Erzeugt die rohen 16-Bit-Samples fuer EINEN Frequenz-Sweep
    (kumulative Phase statt sin(2*pi*freq*t) mit wechselndem freq -
    sonst wuerden bei einem Sweep hoerbare Spruenge entstehen). Kern
    von _write_wav_tone()/_write_wav_chime()."""
    n = max(1, int(sample_rate * duration_ms / 1000))
    fade = max(1, n // 8)
    samples = bytearray(n * 2)
    phase = 0.0
    for i in range(n):
        freq = freq_start + (freq_end - freq_start) * (i / max(1, n - 1))
        phase += 2 * math.pi * freq / sample_rate
        env = 1.0
        if i < fade:
            env = i / fade
        elif i > n - fade:
            env = (n - i) / fade
        val = int(math.sin(phase) * volume * env * 32767)
        val = max(-32768, min(32767, val))
        struct.pack_into("<h", samples, i * 2, val)
        # Build 420: die GIL kurz abgeben - das Frontend zeichnet weiter.
        if not i % SFX_HAPPEN:
            time.sleep(0)
    return samples

def _write_wav(path, data, sample_rate=22050):
    """Schreibt fertige 16-Bit-Mono-Samples als WAV-Datei."""
    byte_rate = sample_rate * 2
    header = (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVE"
             + b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, sample_rate,
                                     byte_rate, 2, 16)
             + b"data" + struct.pack("<I", len(data)))
    with open(path, "wb") as f:
        f.write(header + data)

def _write_wav_tone(path, freq_start, freq_end, duration_ms,
                    volume=0.35, sample_rate=22050):
    """Erzeugt eine kurze Mono-WAV-Datei mit einem einzelnen Sinuston
    (linearer Frequenz-Sweep von freq_start zu freq_end)."""
    samples = _synth_tone_samples(freq_start, freq_end, duration_ms,
                                  volume, sample_rate)
    _write_wav(path, bytes(samples), sample_rate)

def _write_wav_chime(path, segments, volume=0.35, sample_rate=22050):
    """Wie _write_wav_tone(), aber fuer mehrere Toene HINTEREINANDER -
    segments: Liste von (freq_start, freq_end, duration_ms)-Tupeln.
    Fuer den Erfolgs-Sound (kurzer aufsteigender Doppelklang), der mit
    einem einzelnen Sweep nicht "erfolgreich" genug klingt."""
    all_samples = bytearray()
    for freq_start, freq_end, duration_ms in segments:
        all_samples += _synth_tone_samples(freq_start, freq_end, duration_ms,
                                           volume, sample_rate)
    _write_wav(path, bytes(all_samples), sample_rate)

# NEUES FEATURE (Nutzerwunsch: einen echten, selbst aufgenommenen/
# gewaehlten Sound statt des prozedural erzeugten Doppelklangs fuer
# Erfolge UND Popup-Benachrichtigungen verwenden - beide nutzen
# denselben SFX-Schluessel "achievement", siehe SFX_CHIME_DEFS unten
# und die play_sfx()-Aufrufe an mehreren Stellen). Die eigentliche
# Ton-QUELLE liegt als WAV-Datei bei (22050Hz/Mono/16-Bit, damit sie
# zum Rest des SFX-Systems passt - vom urspruenglich hochgeladenen
# FLAC per ffmpeg konvertiert), wird aber bei JEDER Erzeugung/
# Lautstaerke-Aenderung frisch mit der aktuellen VOLUME-Einstellung
# skaliert eingelesen - genau wie bei den prozedural erzeugten Toenen,
# nur dass hier eine echte Aufnahme statt eines Sinuston-Sweeps als
# Ausgangsmaterial dient.
ACHIEVEMENT_SFX_SOURCE = "/media/fat/frontend/sfx_source/achievement.wav"

def _write_wav_from_source(source_path, dest_path, volume=1.0):
    """Liest eine vorhandene WAV-Datei ein, skaliert die Amplitude mit
    volume (0.0-1.0+) und schreibt sie unter dest_path neu heraus -
    gleiches Prinzip wie bei den prozedural erzeugten Toenen
    (_write_wav_tone()/_write_wav_chime()), nur mit echtem
    Audiomaterial als Quelle statt eines berechneten Sinuston-Sweeps.
    Faengt JEDEN Fehler ab und liefert False statt einer Ausnahme -
    Aufrufer soll bei Fehlschlag auf die prozedurale Erzeugung
    zurueckfallen (siehe _ensure_sfx_files())."""
    try:
        with wave.open(source_path, "rb") as wf:
            n_channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            framerate = wf.getframerate()
            raw = wf.readframes(wf.getnframes())
    except (wave.Error, OSError):
        return False
    if sampwidth != 2:
        return False   # nur 16-Bit-PCM unterstuetzt, Quelle wurde so konvertiert
    n_samples = len(raw) // 2
    scaled = bytearray(len(raw))
    for i in range(n_samples):
        val = struct.unpack_from("<h", raw, i * 2)[0]
        val = int(val * volume)
        val = max(-32768, min(32767, val))
        struct.pack_into("<h", scaled, i * 2, val)
    try:
        with wave.open(dest_path, "wb") as wf_out:
            wf_out.setnchannels(n_channels)
            wf_out.setsampwidth(2)
            wf_out.setframerate(framerate)
            wf_out.writeframes(bytes(scaled))
    except (wave.Error, OSError):
        return False
    return True

# ----------------------------------------------------------------------
# LADEBILDSCHIRME (Build 383)
#
# Die Klaenge der Ladebildschirme (fe/ladebild.py) sind laenger und
# aufwendiger als ein Piepton - am MiSTer gibt es kein numpy, also liegen
# sie fertig als Quelle in sfx_source/lade_*.wav (erzeugt am PC mit
# tools/ladebild_klaenge.py, alles selbst berechnet). Hier wird daraus,
# wie bei allen Menue-Sounds, die abspielbereite Fassung mit der
# eingestellten Lautstaerke - aplay hat keinen Lautstaerke-Schalter.
LADE_KLAENGE = ("c64", "amiga", "band", "modul", "cd", "gameboy", "arcade",
                "mega", "dos")
LADE_QUELLE = "/media/fat/frontend/sfx_source"
LADE_PEGEL = 0.6       # die Quellen sind auf 80 % normiert


def _lade_wav_schreiben(quelle, ziel, faktor):
    """quelle (16 Bit, mono) mit faktor skaliert nach ziel - ueber .tmp
    und os.replace(), damit aplay nie eine halbe Datei liest. Mit
    array statt struct je Abtastwert: 37.000 Werte je Klang, auf dem
    MiSTer sonst spuerbar. False bei jedem Fehler."""
    import array
    try:
        with wave.open(quelle, "rb") as wf:
            if wf.getsampwidth() != 2 or wf.getnchannels() != 1:
                return False
            rate = wf.getframerate()
            werte = array.array("h")
            werte.frombytes(wf.readframes(wf.getnframes()))
    except (wave.Error, OSError, EOFError):
        return False
    # Build 420: in C (audioop) statt einer Liste je Abtastwert. Die
    # Bytes kommen so, wie sie in der Datei stehen (little endian), und
    # gehen so wieder hinaus.
    daten = _skalieren(werte.tobytes(), faktor)
    tmp = ziel + ".tmp"
    try:
        with wave.open(tmp, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(rate)
            wf.writeframes(daten)
        os.replace(tmp, ziel)
        return True
    except (wave.Error, OSError):
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def lade_klaenge_sicherstellen(quelle=None, ziel=None, lautstaerke=None):
    """Fehlende lade_*.wav in SFX_DIR aus den Quellen erzeugen. Liefert
    die Namen, die jetzt da sind."""
    quelle = quelle or LADE_QUELLE
    ziel = ziel or SFX_DIR
    vol = VOLUME if lautstaerke is None else lautstaerke
    da = []
    for name in LADE_KLAENGE:
        p = os.path.join(ziel, "lade_%s.wav" % name)
        if os.path.exists(p) or _lade_wav_schreiben(
                os.path.join(quelle, "lade_%s.wav" % name), p,
                LADE_PEGEL * vol / 100.0):
            da.append(name)
    return da


SFX_DEFS = {
    "move":    (760, 900, 30),
    "confirm": (600, 1100, 70),
    "back":    (700, 420, 55),
}
SFX_CHIME_DEFS = {
    # Kurzer aufsteigender Doppelklang - deutlich von den einfachen
    # Sweeps oben abgesetzt, fuer den Erfolgs-Sound.
    "achievement": [(600, 900, 60), (950, 1400, 90)],
    # Geheimer Sound (Nutzerwunsch: "Easter Egg System") -
    # verspielter, mehrstufiger Klang, bewusst deutlich anders
    # als die anderen Sounds (auffaelliger "Fund"-Charakter).
    "secret_found": [(300, 600, 50), (600, 450, 40), (450, 900, 70), (900, 700, 90)],
    # Chiptune-Easter-Egg (Nutzerwunsch): kurze, FLACHE Toene (Start-
    # und Zielfrequenz gleich, kein Sweep/Gleiten) statt der weichen
    # Sweeps oben - klingt dadurch "blippiger", naeher an einem
    # klassischen 8-Bit-Arpeggio (A-C#-E-A).
    "chiptune": [(440, 440, 45), (554, 554, 45), (659, 659, 45), (880, 880, 70)],

    # NEU (Nutzerwunsch: eigene MP3-Sounds fuer Geheimes Gold-Theme,
    # Entwicklerraum und den EGG-Bonus-Code, siehe SFX_DIR/*.mp3 bzw.
    # _on_secret_triggered()/draw_dev_room_screen() in frontend.py) -
    # bisher hatten diese drei ueberhaupt keinen Eintrag hier, das
    # Reingehen/Freischalten blieb bis dahin stumm (bzw. nutzte nur den
    # generischen "achievement"-Ton). Synthetische Ersatzklaenge nach
    # demselben Prinzip wie bei den anderen Eintraegen - greifen nur,
    # falls die echte MP3-Datei mal fehlen sollte (siehe play_sfx()/
    # _play_ducked_sfx(): MP3 wird immer bevorzugt).
    "secret_theme_1": [(500, 900, 50), (900, 1300, 60), (1300, 1700, 90)],
    "entwicklerraum": [(200, 500, 60), (500, 350, 40), (350, 650, 70)],
    "dev_room_bonus": [(700, 700, 35), (700, 1000, 35), (1000, 1300, 35), (1300, 1600, 80)],

    # NEU (Nutzerwunsch: eigener Unlock-Sound pro Secret-Theme, siehe
    # SECRET_CODES/THEMES in frontend.py) - alle rein prozedural erzeugt
    # wie die Sounds oben, kein zusaetzliches Audio-Asset noetig.
    "theme_snes": [(300, 300, 40), (500, 500, 40), (750, 750, 40), (1000, 1200, 90)],
    "theme_gb": [(200, 200, 35), (200, 200, 35), (200, 200, 35), (400, 400, 60)],
    "theme_gbc": [(500, 700, 40), (700, 500, 40), (900, 1300, 80)],
    "theme_n64": [(1200, 400, 40), (400, 1400, 70)],
    "theme_ps1": [(150, 150, 60), (150, 600, 90), (600, 600, 50)],
    "theme_megadrive": [(1000, 1400, 35), (1400, 1800, 45)],
    "theme_sms": [(300, 300, 40), (450, 450, 40), (600, 600, 40), (900, 900, 60)],
    "theme_gamegear": [(800, 1100, 30), (1100, 900, 30), (1400, 1400, 50)],
    "theme_saturn": [(200, 200, 70), (200, 700, 90), (700, 300, 60)],

    # NEU (Nutzerwunsch: "kann man bei zufalls zock wenn man spiele
    # zieht noch ein ziehungssound einbauen?") - der ERSATZKLANG fuer
    # die Ziehung. Bevorzugt wird SFX_DIR/zufall_ziehung.mp3 (siehe
    # play_sfx()/_play_ducked_sfx(): MP3 geht immer vor); dieser Eintrag
    # greift, wenn die MP3 fehlt oder von Hand geloescht wurde - dann
    # bleibt die Ziehung nicht stumm.
    #
    # Bewusst anders gebaut als die Eintraege darueber: kein Jingle,
    # sondern ein BESCHLEUNIGENDER Wirbel - fuenfzehn flache, immer
    # kuerzer werdende Toene, die zum Schluss einen Ton hoeher gehen.
    # Das klingt nach einem Rad, das auslaeuft, und genau so sieht die
    # Spannungsphase auf dem Schirm aus (wechselnde Titel, die langsamer
    # werden). Gesamtlaenge rund 1,1 s - kurz genug, dass auch die
    # kleinste Stufe (1 s) nicht mitten im Klang abbricht.
    # Build 352: der ERSATZKLANG fuer die Zeitreise. Bevorzugt wird
    # SFX_DIR/zeitreise.mp3 (siehe frontend/sfx/QUELLEN.txt); dieser
    # Eintrag greift nur, wenn die MP3 fehlt - dann bleibt die Reise
    # nicht stumm. Zwei Sweeps hinauf, einer hinab, ein heller Schluss.
    "zeitreise": [(180, 900, 380), (900, 300, 260), (300, 1400, 520),
                  (1400, 1400, 180)],

    "zufall_ziehung": [(330, 330, 90), (392, 392, 85), (330, 330, 80),
                       (392, 392, 75), (330, 330, 70), (392, 392, 65),
                       (440, 440, 60), (392, 392, 55), (440, 440, 50),
                       (494, 494, 45), (440, 440, 40), (494, 494, 38),
                       (587, 587, 36), (523, 523, 34), (659, 784, 170)],
}

def _ensure_sfx_files():
    """Erzeugt die WAV-Dateien einmalig, falls sie noch fehlen (erster
    Start bzw. nach einem Update). Amplitude skaliert mit der
    eingestellten Lautstaerke (VOLUME) - aplay hat selbst keinen
    Lautstaerke-Schalter, siehe _regenerate_sfx()."""
    try:
        os.makedirs(SFX_DIR, exist_ok=True)
    except OSError:
        return
    for name, (f0, f1, dur) in SFX_DEFS.items():
        path = os.path.join(SFX_DIR, name + ".wav")
        if not os.path.exists(path):
            try:
                _write_wav_tone(path, f0, f1, dur, volume=0.35 * VOLUME / 100.0)
            except OSError:
                pass
    for name, segments in SFX_CHIME_DEFS.items():
        path = os.path.join(SFX_DIR, name + ".wav")
        laut = 0.35 * VOLUME * LEISER.get(name, 1.0) / 100.0
        if not os.path.exists(path):
            try:
                _write_wav_chime(path, segments, volume=laut)
                if name == "achievement" and os.path.exists(ACHIEVEMENT_SFX_SOURCE):
                    # NEUES FEATURE (Nutzerwunsch): echte Audiodatei statt
                    # prozedural erzeugtem Doppelklang - faellt bei jedem
                    # Fehler (Datei fehlt/kaputt/falsches Format) sauber
                    # auf den bisherigen, garantiert funktionierenden
                    # Klang zurueck, statt komplett stumm zu bleiben.
                    ok = _write_wav_from_source(ACHIEVEMENT_SFX_SOURCE, path,
                                                volume=VOLUME / 100.0)
                    if not ok:
                        _write_wav_chime(path, segments, volume=laut)
                else:
                    _write_wav_chime(path, segments, volume=laut)
            except OSError:
                pass
    # Build 383: die Klaenge der Ladebildschirme.
    try:
        lade_klaenge_sicherstellen()
    except Exception:                                    # noqa: BLE001
        pass

class SoundGriff(object):
    """Griff auf einen laufenden Sound, der sich VORZEITIG beenden
    laesst.

    NEU (Build 246, fuer den Ziehungssound in Zufalls-Zock). Die
    bestehenden Wege spielen einen Klang immer bis zum Ende ab:
    play_sfx() startet und vergisst, _play_ducked_sfx() wartet in
    seinem Thread auf proc.wait(). Fuer die Ziehung reicht das nicht -
    der Sound des Nutzers ist 7,9 Sekunden lang, die Spannungsphase
    dauert eine bis fuenf, und danach sollen die Spiele OHNE weiteren
    Klang dastehen.

    DIE FALLE, DIE ES HIER ZU VERMEIDEN GILT, und sie ist der ganze
    Grund fuer diese Klasse: der Sound wird in einem eigenen Thread
    gestartet, das Abbrechen kommt aus dem Hauptfaden. Wird abgebrochen,
    BEVOR der Thread seinen Prozess ueberhaupt gestartet hat, dann darf
    der Prozess gar nicht mehr anfangen - sonst spielt der Klang
    weiter, obwohl die Spiele schon auf dem Schirm stehen. Genau das
    passiert bei warmem Zwischenspeicher regelmaessig, weil das Laden
    der Cover schneller fertig ist als das Hochfahren von mpg123.

    Deshalb wird nicht der Prozess gemerkt, sondern der ZUSTAND: wer
    zuerst da ist, gewinnt. setzen() liefert False, wenn schon
    abgebrochen wurde, und beendet den gerade erzeugten Prozess
    gleich selbst."""

    def __init__(self):
        self._lock = threading.Lock()
        self._proc = None
        self._abgebrochen = False

    def abgebrochen(self):
        with self._lock:
            return self._abgebrochen

    def setzen(self, proc):
        """Den gestarteten Prozess eintragen. False heisst: war schon
        abgebrochen - der Prozess ist bereits beendet, nicht warten."""
        with self._lock:
            if not self._abgebrochen:
                self._proc = proc
                return True
        _still_beenden(proc)
        return False

    def stoppen(self):
        """Abbrechen. Darf mehrfach und aus jedem Faden kommen."""
        with self._lock:
            self._abgebrochen = True
            proc = self._proc
            self._proc = None
        _still_beenden(proc)


def _still_beenden(proc):
    """Einen Sound-Prozess beenden, ohne je eine Ausnahme nach aussen
    zu lassen - genau wie play_sfx() mit allen Audiofehlern umgeht.
    Ein nicht beendbarer mpg123 ist ein Schoenheitsfehler, kein Grund,
    einen Bildschirm abzubrechen."""
    if proc is None:
        return
    try:
        if proc.poll() is None:
            proc.terminate()
    except Exception:                                    # noqa: BLE001
        pass


_last_sfx_time = 0.0
_sfx_enabled_cache = True
_sfx_enabled_check_next = 0.0
_sfx_proc = None   # laufender aplay-Prozess (oder None) - siehe play_sfx()

# BUILD 441: EIN PROZESSSTART OHNE KOPIE DES FRONTENDS.
#
# GEFUNDEN beim Nachzaehlen, was ein Tastendruck im Hauptfaden wirklich
# tut: laeuft keine Musik, startet JEDER Schritt ein aplay fuer den
# Tastenton - und das war in Raster, Galerie und Coverflow die Haelfte
# der ganzen Rechenzeit. subprocess.Popen() ruft auf Python 3.9 fork():
# der Kernel kopiert dafuer die Seitentabellen des ganzen Prozesses
# (Spieleliste, Bilder), haelt solange die GIL, und danach kostet jede
# Seite, die das Frontend beschreibt, noch einmal eine Kopie. Gemessen
# mit Python 3.9 und einem Prozess dieser Groesse, am PC: 7,6 ms Start,
# danach laeuft dieselbe Schleife 17 statt 10 ms. (Python 3.10 kann
# vfork(); auf dem MiSTer ist 3.9.)
#
# Mit vollem Programmpfad und close_fds=False nimmt subprocess von sich
# aus posix_spawn(): kein Kopieren, 1,0 ms. close_fds=False ist hier
# unbedenklich - Python oeffnet jede Datei seit 3.4 "nicht vererbbar".
_PROGRAMM = {}


def _programm(name):
    """Der volle Pfad eines Programms (einmal gesucht), sonst der Name."""
    pfad = _PROGRAMM.get(name)
    if pfad is None:
        pfad = _PROGRAMM[name] = (shutil.which(name) or name)
    return pfad


# Liegt eine eigene <name>.mp3? Je Ton hoechstens alle 5 s gefragt - ein
# "nein" war bei jedem Tastendruck ein Zugriff auf die Karte.
_sfx_mp3 = {}


def _sfx_mp3_da(pfad):
    jetzt = time.monotonic()
    gemerkt = _sfx_mp3.get(pfad)
    if gemerkt is None or not 0.0 <= jetzt - gemerkt[0] < 5.0:
        gemerkt = _sfx_mp3[pfad] = (
            jetzt, os.path.exists(pfad) and os.path.exists(MPG123_BIN))
    return gemerkt[1]


def _sfx_enabled_cached():
    """Zwischengespeicherte sfx_enabled_flag()-Abfrage, alle 5 Sekunden
    neu geprueft - selbes Prinzip wie beim Netzwerkstatus/Attract-Modus
    (siehe _network_connected()/_attract_enabled_cached()). Wird von
    play_sfx() genutzt, damit nicht bei jedem einzelnen Aufruf eine
    Datei-Existenzpruefung noetig ist."""
    global _sfx_enabled_cache, _sfx_enabled_check_next
    now = time.monotonic()
    if now >= _sfx_enabled_check_next:
        _sfx_enabled_cache = sfx_enabled_flag()
        _sfx_enabled_check_next = now + 5.0
    return _sfx_enabled_cache

def play_sfx(name, music_playing=False):
    """Spielt einen Soundeffekt ab, falls aktiviert - "fire and forget",
    jeder Fehler (aplay fehlt, Soundkarte belegt, Datei fehlt) wird
    still ignoriert. Nie eine Ausnahme nach aussen. Gedrosselt
    (SFX_MIN_GAP) - sonst wuerden beim Halten einer Richtungstaste mit
    Turbo-Beschleunigung zu viele aplay-Prozesse pro Sekunde entstehen.

    BUGFIX (Nutzer-Rueckmeldung): die reine Zeit-Drossel allein hat
    NICHT verhindert, dass sich bei schneller Navigation mehrere
    aplay-Prozesse ueberlappen - jeder einzelne Aufruf brauchte
    laenger als die Drosselzeit, bis er tatsaechlich fertig war
    (vermutlich, weil aplay auf die Soundkarte warten musste, die
    gleichzeitig von mpg123 fuer die Hintergrundmusik belegt ist).
    Ergebnis: ein wachsender Rueckstau, der noch Toene abspielte, lange
    nachdem der Cursor schon wieder stillstand - UND dabei offenbar
    kurze Aussetzer in der Musik verursachte, weil beide Programme sich
    dieselbe Audioausgabe streitig machten. Zwei Absicherungen dagegen:
    (1) ein neuer Ton wird NICHT gestartet, solange der vorherige
    aplay-Prozess noch laeuft (kein Rueckstau moeglich, hoechstens
    EIN Ton gleichzeitig unterwegs). (2) Solange Musik TATSAECHLICH
    gerade spielt (music_playing=True, vom Aufrufer per
    self.music._proc_alive() ermittelt), wird gar nicht erst
    versucht - vermeidet die Geraete-Ueberschneidung von vornherein,
    statt nur ihre Folgen abzumildern.

    WICHTIG: die guenstige, rein im Speicher liegende Drossel-Pruefung
    muss VOR der (Datei-basierten) Ein/Aus-Pruefung passieren, nicht
    danach - sonst waere bei jedem einzelnen Navigations-Schritt
    waehrend eines Turbo-Sprungs eine Datei-Existenzpruefung noetig
    gewesen. Zusaetzlich per _sfx_enabled_cached() auf 5s
    zwischengespeichert.

    ERWEITERT (Nutzerwunsch: eigener, echter Sound statt des
    synthetischen Klangs fuer den geheimen Ikari-Warriors-Code):
    liegt eine <name>.mp3 in SFX_DIR, wird DIE bevorzugt abgespielt
    (per mpg123, das ohnehin schon fuer die Hintergrundmusik im
    Einsatz ist - aplay selbst kann keine MP3s dekodieren). Die
    <name>.wav bleibt als automatisch erzeugte Rueckfallebene
    bestehen (siehe _ensure_sfx_files()), falls keine eigene MP3
    hinterlegt ist - dadurch bricht nichts, wenn z.B. jemand die
    sfx-mp3-Datei versehentlich loescht."""
    global _last_sfx_time, _sfx_proc
    now = time.monotonic()
    if now - _last_sfx_time < SFX_MIN_GAP:
        return
    if music_playing:
        return
    if _sfx_proc is not None and _sfx_proc.poll() is None:
        return   # voriger Ton laeuft noch - lieber auslassen als stapeln
    if not _sfx_enabled_cached():
        return
    _last_sfx_time = now
    mp3_path = os.path.join(SFX_DIR, name + ".mp3")
    if _sfx_mp3_da(mp3_path):
        try:
            _sfx_proc = subprocess.Popen(
                [MPG123_BIN, "-q", "-f", _mpg_scale(), mp3_path],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                close_fds=False)
        except OSError:
            pass
        return
    path = os.path.join(SFX_DIR, name + ".wav")
    try:
        _sfx_proc = subprocess.Popen(
            [_programm("aplay"), "-q", path],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            close_fds=False)
    except OSError:
        pass

# ----------------------------------------------------------------------------
# BACKGROUND MUSIC (mpg123, extern - no own MP3 decoder needed)
# ----------------------------------------------------------------------------

def _proc_still_running(pid):
    """True nur, wenn 'pid' noch tatsaechlich LAEUFT (nicht bloss noch
    als Zombie in /proc sichtbar ist). Ein blosses os.path.exists()
    auf "/proc/<pid>" reicht dafuer NICHT: ein bereits beendeter, aber
    von seinem (neuen) Elternprozess noch nicht per wait() eingesammelter
    Prozess (Zombie, Status 'Z') hat weiterhin einen /proc-Eintrag,
    kann aber nie wieder etwas tun (insbesondere nicht mehr auf Audio
    zugreifen) - genau der Fall fuer einen bereits verwaisten
    mpg123-Prozess, dessen alte Frontend-Instanz nicht mehr existiert.
    Wuerde man Zombies hier faelschlich als 'laeuft noch' werten, warten
    wir unnoetig die volle Eskalationszeit ab, obwohl der Prozess
    laengst tot ist."""
    try:
        with open("/proc/%d/stat" % pid, "rb") as f:
            data = f.read()
    except OSError:
        return False
    # Format: "pid (comm) state ...". Der Programmname in Klammern kann
    # selbst Leerzeichen/Klammern enthalten, deshalb ab der LETZTEN
    # schliessenden Klammer weitersuchen statt naiv nach Leerzeichen zu
    # splitten.
    close = data.rfind(b")")
    if close == -1:
        return True   # unerwartetes Format - sicherheitshalber "laeuft noch" annehmen
    rest = data[close + 1:].split()
    if not rest:
        return True
    return rest[0] != b"Z"

def _kill_stray_mpg123():
    """BUGFIX (Nutzer-Rueckmeldung: "hab gerade das Frontend neu
    gestartet, ab und zu faengt die Musik dann an zu stottern, als ob
    da was nicht richtig laeuft oder doppelt"): alle bisherigen
    mpg123-Ueberlagerungs-Fixes (siehe die _proc_lock- und
    _jingle_depth-Kommentare in MusicPlayer.__init__ unten) decken nur
    Faelle INNERHALB EINER laufenden Instanz ab - zwei Threads
    DESSELBEN Prozesses, die sich gegenseitig ueberholen. Ueberlebt ein
    mpg123-KINDPROZESS aber einen Neustart des Frontends SELBST (z.B.
    weil die alte Instanz nicht sauber heruntergefahren wurde, oder
    weil /tmp - und damit die Lock-Datei - einen "Soft Reset" ueberlebt,
    der Kindprozess selbst aber in einem unklaren Zwischenzustand
    haengen bleibt - siehe der fast identische Kommentar zu
    ueberlebenden PIDs in single_instance.py._pid_alive()), startet die
    NEUE Instanz gleich noch einen ZWEITEN mpg123 dazu, ohne vom ersten
    zu wissen -> zwei Musikstreams gleichzeitig auf derselben
    Audioausgabe, genau das gemeldete Stottern/"laeuft doppelt".

    MiSTer hat kein pkill/pgrep (siehe single_instance.py), deshalb
    hier derselbe manuelle /proc-Scan wie dort: JEDE noch laufende
    mpg123-Instanz wird einmalig beim Start der eigenen MusicPlayer-
    Instanz beendet, bevor wir selbst einen neuen Prozess starten -
    mpg123 wird auf dem MiSTer ausschliesslich von diesem Frontend
    selbst genutzt (Musik + Radio + gedaempfte Soundeffekte, siehe
    Modul-Kopfkommentar), ein Abschuss kann also nichts fremdes
    treffen. Nicht-fatal: schlaegt der /proc-Zugriff aus irgendeinem
    Grund fehl, macht der Start ganz normal ohne diese Vorsichtsmass-
    nahme weiter (kein neues Absturzrisiko fuer ein reines
    Aufraeum-Extra).

    BUGFIX (Nutzer-Rueckmeldung: "eben nach einem normalen Neustart
    vom Frontend stotterte die Musik wieder"): diese Funktion hat
    bisher nur SIGTERM verschickt und ist SOFORT zurueckgekehrt, ohne
    abzuwarten, ob der getroffene Prozess das Signal ueberhaupt schon
    verarbeitet hat. __init__() startete direkt im Anschluss den
    EIGENEN mpg123 - kurzes Ueberlappungsfenster zwischen dem noch
    sterbenden Alt-Prozess und dem frisch gestarteten Neuen, beide
    gleichzeitig auf derselben Audioausgabe -> genau das gemeldete
    Stottern/"laeuft doppelt". Jetzt wird (gleiches Muster wie
    _kill_proc() unten: terminate, dann warten, dann kill als
    Rueckfall) bis zu ~1s auf das tatsaechliche Verschwinden aus /proc
    gewartet; wer danach immer noch da ist, bekommt SIGKILL. Da es
    sich um PIDs eines FREMDEN, bereits abgetrennten Prozesses
    handelt (kein eigener Popen-Handle vorhanden), geht das nur per
    /proc-Polling, nicht per Popen.wait().

    GEAENDERT (BUILD 291): DAS WARTEN FINDET NICHT MEHR HIER STATT.

    Diese Funktion lief als erste Anweisung in MusicPlayer.__init__(),
    und __init__() wird aus dem Konstruktor des Frontends aufgerufen -
    also im Startweg, vor dem ersten Bild. Lag ein verwaister Prozess
    herum, hielt dieses Warten den Start um bis zu 1,1 Sekunden auf
    (20 x 50 ms plus 100 ms Gnadenfrist), und der Bildschirm blieb so
    lange dunkel. Verwaiste Prozesse gibt es ausgerechnet dann, wenn
    das Frontend gerade NEU GESTARTET wurde - also im haeufigsten Fall.

    DER GRUND FUER DAS WARTEN BLEIBT GUELTIG und ist zweimal gemeldet
    worden ("eben nach einem normalen Neustart vom Frontend stotterte
    die Musik wieder"): zwei mpg123 gleichzeitig auf derselben
    Audioausgabe. Nur wird jetzt an der RICHTIGEN Stelle gewartet.

    Die Frist galt bisher ab hier bis zum eigenen mpg123-Start. Diese
    beiden Zeitpunkte sind aber nicht derselbe: __init__() startet
    keinen mpg123, das tut erst _start_current_impl(), und dazwischen
    liegt der gesamte restliche Aufbau des Frontends. Die Garantie
    lautet "nicht starten, solange ein Fremder lebt" - sie gehoert
    deshalb VOR DEN START, nicht hinter den Abschuss.

    Also: SIGTERM bleibt hier (ein /proc-Durchgang und ein Signal je
    Treffer, messbar nichts). Die Opfer werden gemerkt, und
    _fremde_weg() - aufgerufen von _start_current() - laesst den
    eigenen Start erst durch, wenn keiner mehr lebt. Das Pruefen ist
    NICHT-BLOCKIEREND: lebt noch einer, tut dieser Durchgang nichts
    und der naechste versucht es wieder. Genau das Muster, das tick()
    fuer die Sperre schon benutzt (siehe dort). Nach Ablauf der Frist
    gibt es SIGKILL wie vorher.

    UNTERM STRICH kommt die Gnadenfrist meistens gar nicht mehr zum
    Tragen: bis das Frontend fertig aufgebaut ist, ist der alte
    Prozess auf sein SIGTERM hin laengst von allein weg."""
    try:
        pids = [p for p in os.listdir("/proc") if p.isdigit()]
    except OSError:
        return []
    my_pid = os.getpid()
    victims = []
    for pid_s in pids:
        pid = int(pid_s)
        if pid == my_pid:
            continue
        try:
            with open("/proc/%s/cmdline" % pid_s, "rb") as f:
                cmdline = f.read()
        except OSError:
            continue   # Prozess ist zwischen listdir() und open() schon weg - ok
        if b"mpg123" not in cmdline:
            continue
        try:
            os.kill(pid, signal.SIGTERM)
            LOG("MusicPlayer: verwaisten mpg123-Prozess (PID %d) beim "
                "Start beendet" % pid)
            victims.append(pid)
        except OSError:
            pass
    # BUILD 291: hier endete die Funktion frueher nicht - hier begann
    # das Warten. Jetzt gibt sie die Opfer zurueck, und gewartet wird
    # in _fremde_weg(), unmittelbar vor dem eigenen mpg123-Start.
    return victims


# BUILD 291: die beiden Zeiten, die vorher als time.sleep() im
# Startweg standen. Unveraendert in der Dauer - nur nicht mehr
# blockierend abgesessen, sondern als Frist gegen time.monotonic()
# geprueft.
FREMD_FRIST = 1.0    # vorher 20 x 50 ms: so lange darf ein SIGTERM wirken
FREMD_GNADE = 0.1    # vorher time.sleep(0.1): ALSA das Geraet freigeben lassen

class MusicPlayer:
    """Plays MP3s from MUSIC_DIR in random order in the background.
    Uses the external mpg123 command-line player (present on MiSTer)
    instead of decoding audio ourselves. Non-blocking: the current
    track runs via subprocess.Popen, the switch to the next track
    happens whenever tick() is called from the main loop."""

    MAX_TRACK_SECONDS = 20 * 60   # Sicherheitsnetz, siehe tick()

    def __init__(self):
        # BUILD 291: der Abschuss bleibt hier (billig), das WARTEN
        # darauf nicht mehr - siehe den Kommentar in
        # _kill_stray_mpg123() und _fremde_weg() weiter unten. Die
        # Opfer merken wir uns; durchgelassen wird der eigene Start
        # erst, wenn keiner mehr lebt.
        self._fremde_mpg123 = _kill_stray_mpg123() or []
        self._fremde_frist = time.monotonic() + FREMD_FRIST \
            if self._fremde_mpg123 else 0.0
        self._fremde_frei_ab = 0.0
        self._fremde_gemeldet = False
        self.enabled = self._load_enabled()
        self.source, _radio_sid = self._load_source()   # "mp3" oder "radio" + sid
        self.radio = rainwave.RainwaveRadio(sid=_radio_sid, log=LOG) \
            if rainwave is not None else None
        self.playlist = []
        self.pos = 0
        self.proc = None
        self._track_started_at = None
        # BUGFIX (Nutzer-Rueckmeldung: "wenn ich das Frontend beende
        # spielt die Musik weiter waehrend ich im OSD bin"): mehrere
        # Stellen (cycle_volume()/_apply_volume_async(), next_track(),
        # cycle_source(), toggle()) stossen einen mpg123-Neustart
        # bewusst in einem HINTERGRUND-Thread an (siehe deren
        # Kommentare - noetig, damit ein haengender Netzwerk-Stream/
        # eine langsame SFX-Neuerzeugung nicht die Eingabe blockiert).
        # Wurde kurz vor dem Beenden noch Lautstaerke/Quelle/Titel
        # geaendert, konnte so ein Thread NACH shutdown() (siehe unten)
        # trotzdem noch einen frischen mpg123-Prozess starten - das
        # Frontend selbst war zu dem Zeitpunkt schon zurueck im
        # MiSTer-OSD und toetet diesen neuen, ihm unbekannten Prozess
        # nie wieder. self._shutdown wird von shutdown() gesetzt und
        # von _start_current() als aller-erstes (noch VOR dem
        # eigentlichen Start, unter demselben _proc_lock) geprueft -
        # einziger Ort, an dem tatsaechlich ein neuer mpg123-Prozess
        # entsteht (siehe _start_current()), also der richtige
        # Kontrollpunkt fuer ALLE der oben genannten Aufrufer auf
        # einmal, ohne jeden einzeln aendern zu muessen.
        self._shutdown = False
        # RLock (nicht Lock): tick() unten haelt die Sperre waehrend des
        # gesamten Durchlaufs (siehe dortiger Kommentar) und ruft dabei
        # selbst _start_current()/_stop_current() auf, die die Sperre
        # INTERN ebenfalls holen - mit einem normalen Lock waere das
        # ein Deadlock (derselbe Thread wartet auf sich selbst). RLock
        # erlaubt genau das (derselbe Thread darf mehrfach verschachtelt
        # zugreifen), verhindert aber weiterhin zuverlaessig, dass ZWEI
        # VERSCHIEDENE Threads (z.B. Haupt-Thread/tick() und ein
        # Hintergrund-Thread fuer Musikquellenwechsel/geheimen Sound)
        # gleichzeitig an mpg123 herumschrauben - der urspruengliche
        # Grund fuer dieses Schloss (siehe Kommentar direkt darunter).
        self._proc_lock = threading.RLock()   # BUGFIX (uebernommen aus separat
                                              # vorbereitetem Vorschlag, siehe
                                              # CHANGES_v4.2_FIXES.md): verhindert
                                              # doppelte mpg123-Prozesse - der
                                              # Lautstaerke-Hintergrund-Thread und
                                              # tick() konnten bisher gleichzeitig
                                              # einen Start ausloesen, zwei mpg123
                                              # gleichzeitig fuehrten zu doppeltem/
                                              # verzerrtem Radio-Stream.
        self.paused_for_core = False
        self.paused_for_jingle = False   # NEU (Nutzerwunsch: Erfolgs-Pop-ups sollen
                                          # jetzt GENAUSO einen Jingle bekommen wie
                                          # der geheime Sound - EIN Flag jetzt
                                          # fuer JEDEN gedaempften Soundeffekt
                                          # verwendet, nicht mehr nur fuer den einen
                                          # Spezialfall). Ohne dieses Flag wuerde
                                          # tick() (laeuft staendig im Haupt-Loop)
                                          # die Musik WAEHREND ein solcher Sound noch
                                          # laeuft automatisch neu starten, sobald es
                                          # merkt, dass "nichts mehr laeuft" -
                                          # GENAU dasselbe Prinzip wie paused_for_core,
                                          # nur ein eigenes Flag, um mit einem gerade
                                          # laufenden Core nicht zu kollidieren.
        # BUGFIX (Nutzer-Rueckmeldung: "Sound kommt beim Code, aber MP3/
        # Radio pausiert nicht dabei, es kommt zur Ueberlagerung und
        # faengt das Stottern an"): _play_ducked_sfx() in frontend.py
        # wird bei einer Erst-Freischaltung mehrfach HINTEREINANDER fuer
        # DENSELBEN Moment aufgerufen (allgemeiner "Erfolg"-Ton PLUS der
        # eigene Theme-/Raum-/Chiptune-Ton) - jeder Aufruf startete
        # bisher einen komplett eigenstaendigen Hintergrund-Thread, der
        # unabhaengig von den anderen die Musik anhielt/neu startete UND
        # seine eigene mpg123/aplay-Instanz startete. Zwei solche Threads
        # kurz hintereinander liefen dadurch TEILWEISE GLEICHZEITIG:
        # zwei Sound-Dateien gleichzeitig auf derselben Audioausgabe
        # (das eigentliche "Stottern"), UND der zuerst fertige Thread
        # setzte "paused_for_jingle" schon wieder auf False und startete
        # die Musik neu, WAEHREND der zweite Sound noch lief. Jetzt statt
        # eines einzelnen Bool-Flags ein Zaehler (_jingle_depth, per
        # _jingle_count_lock geschuetzt): nur der ERSTE gleichzeitig
        # aktive Aufruf haelt die Musik an (und merkt sich in
        # _jingle_was_playing, ob sie lief), nur der LETZTE (Zaehler
        # wieder auf 0) startet sie wieder. _jingle_play_lock sorgt
        # zusaetzlich dafuer, dass die eigentlichen Sound-Dateien trotz
        # gleichzeitig eintreffender Aufrufe strikt NACHEINANDER
        # abgespielt werden statt einander zu ueberlagern.
        self._jingle_depth = 0
        self._jingle_was_playing = False
        self._jingle_count_lock = threading.Lock()
        self._jingle_play_lock = threading.Lock()
        self._rescan()

    @staticmethod
    def _load_enabled():
        try:
            return open(MUSIC_ENABLED_FILE).read().strip() != "0"
        except OSError:
            return True    # default: on, until toggled once

    def _save_enabled(self):
        try:
            os.makedirs(os.path.dirname(MUSIC_ENABLED_FILE), exist_ok=True)
            with ATOMAR.datei(MUSIC_ENABLED_FILE) as f:
                f.write("1" if self.enabled else "0")
        except OSError:
            pass

    @staticmethod
    def _load_source():
        """(quelle, sid) aus MUSIC_SOURCE_FILE - Default ("mp3", 1).
        Faellt zusaetzlich auf "mp3" zurueck, falls das rainwave-Modul
        nicht geladen werden konnte (siehe Import-Absicherung oben) -
        eine gespeicherte "radio"-Quelle darf dann nicht blind
        uebernommen werden, sonst gaebe es keine Musik mehr."""
        if rainwave is None:
            return "mp3", 1
        try:
            parts = open(MUSIC_SOURCE_FILE).read().split()
            src = parts[0] if parts and parts[0] in ("mp3", "radio") else "mp3"
            sid = int(parts[1]) if len(parts) > 1 else 1
            if sid not in rainwave.RAINWAVE_STATIONS:
                sid = 1
            return src, sid
        except (OSError, ValueError):
            return "mp3", 1

    def _save_source(self):
        if self.radio is None:
            return
        try:
            os.makedirs(os.path.dirname(MUSIC_SOURCE_FILE), exist_ok=True)
            with ATOMAR.datei(MUSIC_SOURCE_FILE) as f:
                f.write("%s %d" % (self.source, self.radio.sid))
        except OSError:
            pass

    def _rescan(self):
        try:
            files = [os.path.join(MUSIC_DIR, f)
                    for f in os.listdir(MUSIC_DIR)
                    if f.lower().endswith(".mp3")]
        except OSError:
            files = []
        random.shuffle(files)
        self.playlist = files
        self.pos = 0

    def available(self):
        if self.source == "radio":
            return self.radio is not None and os.path.exists(MPG123_BIN)
        return bool(self.playlist) and os.path.exists(MPG123_BIN)

    def _proc_alive(self):
        return self.proc is not None and self.proc.poll() is None

    def _start_current(self):
        """Startet die aktuelle Quelle (MP3/Radio). Lock + 'vorher
        alten Prozess beenden' -> nie zwei mpg123 gleichzeitig (siehe
        _proc_lock-Kommentar im __init__).

        BUGFIX: siehe self._shutdown-Kommentar im __init__ - ohne
        diese Pruefung konnte ein zeitversetzt eintreffender
        Hintergrund-Thread hier noch einen neuen mpg123-Prozess
        starten, NACHDEM shutdown() den Player bereits als beendet
        markiert hat."""
        with self._proc_lock:
            if self._shutdown:
                return
            # BUILD 291: das Tor, hinter dem vorher ein time.sleep() im
            # Startweg stand. Siehe _fremde_weg().
            if not self._fremde_weg():
                return
            self._kill_proc()
            self._start_current_impl()

    def _fremde_weg(self):
        """Darf JETZT ein eigener mpg123 starten? (Build 291)

        Nicht-blockierend. Beantwortet die eine Frage, um die es beim
        Abschuss verwaister Prozesse ueberhaupt geht: lebt noch einer,
        der dieselbe Audioausgabe belegt?

        VORHER wurde diese Frage durch Warten beantwortet, und zwar in
        MusicPlayer.__init__() - also im Startweg des Frontends, bis zu
        1,1 Sekunden lang, mit dunklem Bildschirm. Die Frage gehoert
        aber nicht dorthin, sondern genau hierher: vor den eigenen
        Start. Zwischen Abschuss und erstem eigenen mpg123 liegt der
        gesamte restliche Aufbau des Frontends; in der Zeit ist ein
        Prozess, der ein SIGTERM bekommen hat, normalerweise von allein
        weg, und diese Funktion sagt beim ersten Aufruf schlicht ja.

        DREI AUSGAENGE:

        1. Es lebt noch einer und die Frist laeuft -> False. Der
           Aufrufer macht diesmal nichts. tick() kommt sehr bald
           wieder (es laeuft am Ende jedes Hauptlauf-Durchgangs),
           also kostet ein False nur diesen einen Durchgang. Dasselbe
           Muster benutzt tick() bereits fuer die Sperre - "ist sie
           gerade belegt, macht tick() diesmal einfach nichts und
           versucht es beim naechsten Durchlauf erneut".
        2. Es lebt noch einer und die Frist ist abgelaufen -> SIGKILL,
           wie vorher, danach die Gnadenfrist.
        3. Keiner lebt mehr -> die Gnadenfrist fuer ALSA laeuft noch
           einmal einen Durchgang (FREMD_GNADE), dann True.

        WARUM DIE GNADENFRIST NICHT WEGFAELLT: sie hat denselben Grund
        wie das Warten selbst (der Kernel muss das Audio-Geraet
        wirklich freigeben, bevor der naechste darauf zugreift). Nur
        wird sie jetzt abgewartet, indem ein Durchgang nichts tut,
        nicht indem der Hauptlauf schlaeft.

        DIE SPERRE HAELT DER AUFRUFER. Diese Funktion wird nur aus
        _start_current() heraus aufgerufen, dort unter self._proc_lock -
        die Felder werden also nicht von zwei Threads gleichzeitig
        verstellt."""
        jetzt = time.monotonic()
        if self._fremde_mpg123:
            noch = [pid for pid in self._fremde_mpg123
                    if _proc_still_running(pid)]
            if noch and jetzt >= self._fremde_frist:
                for pid in noch:
                    try:
                        os.kill(pid, signal.SIGKILL)
                        LOG("MusicPlayer: mpg123-Prozess (PID %d) reagierte "
                            "nicht auf SIGTERM - SIGKILL erzwungen" % pid)
                    except OSError:
                        pass
                noch = []
            self._fremde_mpg123 = noch
            if noch:
                if not self._fremde_gemeldet:
                    # EINMAL melden, nicht je Durchgang: tick() laeuft
                    # sehr haeufig, und eine Zeile je Durchgang waere
                    # genau die Art Protokoll, die man danach nicht
                    # mehr lesen kann.
                    self._fremde_gemeldet = True
                    LOG("MusicPlayer: eigener Start wartet noch auf %d "
                        "verwaiste(n) mpg123-Prozess(e) - laeuft von "
                        "selbst weiter, sobald sie weg sind"
                        % len(noch))
                return False
            # Eben verschwunden (oder gerade erlegt): jetzt noch die
            # Gnadenfrist, und zwar ab diesem Moment.
            self._fremde_frei_ab = jetzt + FREMD_GNADE
            return False
        if self._fremde_frei_ab:
            if jetzt < self._fremde_frei_ab:
                return False
            self._fremde_frei_ab = 0.0
        return True

    def _start_current_impl(self):
        if self.source == "radio":
            if self.radio is None:
                return
            url = self.radio.stream_url()
            if not url:
                return
            try:
                self.proc = subprocess.Popen(
                    [MPG123_BIN, "-q", "-f", _mpg_scale(), url],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL, close_fds=False)
                self._track_started_at = time.monotonic()
                LOG("Radio: %s -> %s" % (rainwave.station_name(self.radio.sid), url))
            except OSError as e:
                LOG("Radio: mpg123-Start fehlgeschlagen: %s" % e)
                self.proc = None
            return
        if not self.playlist:
            return
        path = self.playlist[self.pos]
        try:
            self.proc = subprocess.Popen(
                [MPG123_BIN, "-q", "-f", _mpg_scale(), path],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL, close_fds=False)
            self._track_started_at = time.monotonic()
            LOG("Music: playing %s" % os.path.basename(path))
        except OSError as e:
            LOG("Music: failed to start mpg123: %s" % e)
            self.proc = None

    def _kill_proc(self):
        """Beendet den laufenden mpg123-Prozess. Aufrufer haelt _proc_lock."""
        if self.proc is not None:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=2)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
            self.proc = None

    def _stop_current(self):
        with self._proc_lock:
            self._kill_proc()

    def _advance(self):
        if not self.playlist:
            return
        self.pos += 1
        if self.pos >= len(self.playlist):
            random.shuffle(self.playlist)   # new round, reshuffled
            self.pos = 0

    def current_track_name(self):
        """Anzeigename des aktuell (bzw. zuletzt gestarteten) Songs,
        ohne Pfad und Dateiendung - oder None, wenn gerade nichts
        gespielt wird/werden soll."""
        if not self.enabled or self.paused_for_core:
            return None
        if self.source == "radio":
            if self.radio is None:
                return None
            return self.radio.now_playing() or \
                ("Radio: %s" % rainwave.station_name(self.radio.sid))
        if not self.playlist:
            return None
        path = self.playlist[self.pos]
        return os.path.splitext(os.path.basename(path))[0]

    def tick(self):
        """Call regularly from the main loop. Starts playback if
        needed, automatically advances to the next track once the
        current one has ended.

        Sicherheitsnetz: manche MP3-Dateien (beschaedigte/unuebliche
        Tags) koennen mpg123 nach dem eigentlichen Ende haengen lassen,
        statt sauber zu beenden - poll() wuerde dann faelschlich
        weiterhin 'laeuft noch' melden. Nach MAX_TRACK_SECONDS wird
        deshalb trotzdem zum naechsten Song gewechselt.

        BUGFIX (Nutzer-Rueckmeldung: geheimer Sound ueberschnitt sich
        mit der Musik/"nur Gestotter", UND der Musikquellenwechsel
        blockierte trotz des vorherigen Hintergrund-Thread-Fixes immer
        noch kurz die Eingabe): zwei zusammenhaengende Ursachen.
        (1) tick() laeuft SEHR haeufig im Haupt-Loop und wusste bisher
        nichts von einer bewusst pausierten Musik fuer einen gedaempften
        Soundeffekt (geheimer Sound, Erfolgs-Jingle) - startete sie
        mitten drin automatisch neu, sobald es "nichts laeuft" sah
        (paused_for_jingle unten behebt das, gleiches Prinzip wie
        paused_for_core). (2) _start_current()/_stop_current() holen
        sich INTERN dieselbe Sperre wie ein Hintergrund-Thread
        (Musikquellenwechsel/gedaempfter Soundeffekt) - lief gerade so
        ein Hintergrund-Thread, wartete tick() im Haupt-Thread bisher
        BLOCKIEREND auf dieselbe Sperre, was trotz des Hintergrund-
        Threads selbst wieder die gesamte Eingabeverarbeitung anhielt.
        Jetzt versucht tick() die Sperre nur noch NICHT-BLOCKIEREND zu
        holen - ist sie gerade belegt, macht tick() diesmal einfach
        nichts und versucht es beim naechsten Durchlauf (kommt sehr
        bald wieder) erneut, statt zu warten."""
        if not self.enabled or self.paused_for_core or self.paused_for_jingle:
            return
        if not self._proc_lock.acquire(blocking=False):
            return   # gerade anderweitig beschaeftigt - naechstes Mal wieder versuchen
        try:
            if self.source == "radio":
                if self.radio is None:
                    return
                self.radio.tick()                 # Now-Playing aktuell halten (nur alle 15s)
                if not self._proc_alive():
                    # (neu) verbinden - kleiner Backoff gegen Haemmern bei Netzausfall
                    if self._track_started_at is None or \
                       time.monotonic() - self._track_started_at > 3:
                        self._start_current()
                return
            if not self.playlist:
                return
            alive = self._proc_alive()
            had_proc = self.proc is not None  # VOR _stop_current() merken -
                                              # das setzt self.proc selbst auf None
            if alive and self._track_started_at is not None and \
               time.monotonic() - self._track_started_at > self.MAX_TRACK_SECONDS:
                LOG("Music: Sicherheitsnetz ausgeloest (Song laeuft laenger "
                    "als %d Minuten) - erzwinge Wechsel"
                    % (self.MAX_TRACK_SECONDS // 60))
                self._stop_current()
                alive = False
            if not alive:
                if had_proc:
                    LOG("Music: Song beendet, wechsle weiter")
                    self._advance()
                self._start_current()
        finally:
            self._proc_lock.release()

    def next_track(self):
        """Manual track skip (Y button). Nicht-blockierend (gleicher
        Grund wie cycle_source(), siehe dortiger Kommentar) - laeuft
        direkt in der Hauptschleife, das Stoppen/Starten von mpg123
        darf sie deshalb nicht aufhalten."""
        if not self.playlist:
            return
        self._advance()

        def _worker():
            self._stop_current()
            if self.enabled and not self.paused_for_core:
                self._start_current()
        threading.Thread(target=_worker, daemon=True).start()

    def toggle(self):
        """Musik an/aus (gleicher Nicht-blockierend-Grund wie
        cycle_source()/next_track() oben)."""
        self.enabled = not self.enabled
        self._save_enabled()
        if self.enabled:
            if not self.paused_for_core:
                threading.Thread(target=self.tick, daemon=True).start()
        else:
            threading.Thread(target=self._stop_current, daemon=True).start()

    def cycle_source(self):
        """Musik-Quelle umschalten: MP3 -> Radio(Game..All) -> zurueck zu MP3.
        Laesst den An/Aus-Zustand (self.enabled) bewusst unberuehrt.
        Ohne geladenes rainwave-Modul (siehe Import-Absicherung oben)
        bleibt das ein no-op - es gaebe nichts, wohin man umschalten
        koennte.

        BUGFIX (Nutzer-Rueckmeldung: "wenn ich die Musikquelle
        wechsel nimmt das Frontend ein paar Sekunden lang KEINE
        Eingabe an, dann ziehen alle auf einmal nach"): rief bisher
        SYNCHRON in der Hauptschleife self._stop_current() auf, was
        intern terminate()+wait(timeout=2) auf den alten mpg123-
        Prozess macht - bei einem gerade haengenden Netzwerk-Stream
        (Radio reagiert nicht sofort auf SIGTERM) blockierte das
        spuerbar die GESAMTE Eingabeverarbeitung, da beides im selben
        Haupt-Thread lief. Jetzt wie bei cycle_volume()/
        _apply_volume_async() (siehe dortiger Kommentar, gleicher
        Grund) in einem Hintergrund-Thread erledigt: state (Quelle/
        Sender) wird weiterhin SOFORT synchron aktualisiert (billig,
        die Menue-Beschriftung stimmt sofort), nur das eigentliche
        Stoppen+Starten von mpg123 laeuft asynchron - weiterhin ueber
        denselben _proc_lock serialisiert wie tick()/die Lautstaerke-
        Anpassung, also weiterhin GARANTIERT kein doppelter mpg123
        gleichzeitig (der urspruengliche Grund fuer den bisherigen
        synchronen Ablauf bleibt gewahrt, nur eben nicht mehr
        blockierend fuer die Hauptschleife)."""
        if self.radio is None:
            return
        stations = sorted(rainwave.RAINWAVE_STATIONS)
        if self.source == "mp3":
            self.source = "radio"
            self.radio.set_station(stations[0])
        else:
            idx = stations.index(self.radio.sid) if self.radio.sid in stations else -1
            if idx + 1 < len(stations):
                self.radio.set_station(stations[idx + 1])
            else:
                self.source = "mp3"
        self._track_started_at = None
        self._save_source()
        if self.enabled and not self.paused_for_core:
            threading.Thread(target=self._start_current, daemon=True).start()
        else:
            threading.Thread(target=self._stop_current, daemon=True).start()

    def cycle_volume(self):
        """Lautstaerke 0->20->...->100->0 (Musik UND Menue-Sounds)."""
        global VOLUME
        levels = [0, 20, 40, 60, 80, 100]
        idx = levels.index(VOLUME) if VOLUME in levels else len(levels) - 1
        VOLUME = levels[(idx + 1) % len(levels)]
        _save_volume(VOLUME)
        _apply_volume_async(self)   # SFX-Regen + Musik-Neustart im Hintergrund

    def pause_for_core(self):
        """Before starting a core/game: stop music so it doesn't mix
        with the game's own audio."""
        self.paused_for_core = True
        self._stop_current()

    def resume_after_core(self):
        """After returning to the frontend: resume music automatically
        if it's enabled."""
        self.paused_for_core = False
        if self.enabled:
            self.tick()

    def shutdown(self):
        """BUGFIX (Nutzer-Rueckmeldung: "wenn ich das Frontend beende
        spielt die Musik weiter waehrend ich im OSD bin") - siehe der
        ausfuehrliche self._shutdown-Kommentar im __init__: die Sperre
        MUSS gesetzt werden, BEVOR der laufende Prozess gestoppt wird,
        sonst koennte ein zu diesem exakten Zeitpunkt bereits im Gange
        befindlicher Hintergrund-Thread (Lautstaerke/Quelle/Titel
        wurden gerade eben erst geaendert) den _proc_lock ausgerechnet
        zwischen diesen beiden Zeilen bekommen und ungehindert einen
        neuen Prozess starten."""
        self._shutdown = True
        self._stop_current()


def get_volume():
    """Liefert IMMER die aktuelle Lautstaerke - siehe Modul-Kommentar
    oben, warum ein direktes 'from fe.audio import VOLUME' an anderer
    Stelle gefaehrlich waere (eingefrorene Kopie)."""
    return VOLUME
