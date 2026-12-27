# Dragend - everything the frontend can do

Complete list of all features and settings.

**This file is generated, not written.** The system menu below
comes from `fe.menu.system_items()` - the very code that builds
the entries in use. Buttons, switch files and command line options
are read from the source code.

Create it again: `python3 tools/liste_erzeugen.py`

---

## 1. The views

The game list has four views, the main page six; switch with
**F10** (Select+Y on the pad) or from the context menu
(*Switch view*).

| View | What you see |
|---|---|
| **List** | one row per entry, the box art of the highlighted game on the right |
| **Grid** | tiles with covers, several columns |
| **Gallery** | large covers, one in the centre |
| **Coverflow** | game list only, HDMI: the cover in the middle, its neighbours smaller next to it |
| **Tile wall**, **Dashboard**, **Carousel** | main page only, HDMI |

Plus two pages: the **main page** with the categories and the
**game list** inside a category. Each has its own view setting.

---

## 2. The system menu, group by group

The entries are in the order in which they appear in the menu.
Texts with `->` say what pressing them does; texts with numbers or
names show the current state and move on to the next.

### RetroAchievements (2 entries)

- `RetroAchievements: not set up`
- `Popups & display: RA not set up in MiSTer itself`

If RetroAchievements is set up, these are added:

- `RetroAchievements: <user name> (reload)`
- `RetroAchievements: ON -> turn off (progress/badges/lists pause, RA-capable cores still launch normally)`
- `RA profile (points, rank, recent)`
- `Popups & display (MiSTer RA settings)`

And in **MiSTer itself** (not in the frontend) user name
and password must be in
`/media/fat/retroachievements.cfg`. The frontend reads this
file but never creates it, and at most changes the one line
in question.

### Dragend Town (Discord) (2 entries)

- `Not set up - set up in the browser (Town tab)`
- `Retro quiz of the day`

### Statistics & achievements (10 entries)

- `Top 10: most played`
- `Top 10: most launched`
- `My achievements`
- `My trophy room`
- `Year in review`
- `Game diary`
- `Ratings: OFF`
- `Magazine reviews from kultboy.com: OFF`
- `Time machine on the main page: ON`
- `Time travel effect (flash, vortex, sound): ON`

### Display & sound (37 entries)

- `Menu video: HDMI -> switch to CRT (reboot)`
- `Color theme: Dark (default) -> next`
- `Save current colours as your own scheme`
- `Edit your own colour scheme`
- `Navigation sounds: ON -> turn off`
- `Boot logo: Dragend -> next`
- `MiSTer background: MiSTer's own`
- `Fast scroll: OFF -> turn on (trades a small tearing risk for less scroll delay)`
- `Cover while scrolling: OFF -> turn on (list shows the cover right away, like the gallery)`
- `Shrink covers: soft (averaged) -> sharp (pixel look, often better on a CRT)`
- `Font: Dragend's own`
- `Fine details: ON -> switch off (scrollbar, accent bars, divider)`
- `Background: none chosen`
- `Shadow mask: none chosen`
- `Game list view: list -> next (F10, or Select+Y on the pad, switches live)`
- `Main page view: list -> next (F10 on the main page)`
- `Scroll speed: 1x -> next`
- `Folders: first`
- `Favourites first: OFF`
- `Game count on folders: ON`
- `Button legend: ON`
- `Hidden entries (0) -> show`
- `Side margin: 7 % -> next (for CRTs that cut off left/right)`
- `Top/bottom margin: 5 % -> next (for CRTs that cut off top/bottom)`
- `Foreign artwork/data: ON -> turn off (fills gaps from the MiSTer docs database, never replaces your own)`
- `Inherit cover from the base game: ON -> turn off (hacks without their own cover show the original's)`
- `Menu resolution: full -> switch to half (faster HDMI, softer picture, needs restart)`
- `Selection glow: ON -> turn off (static highlight instead of animation)`
- `Christmas decoration: automatic (Dec 1 - Jan 6) -> next`
- `Loading screen: ON`
- `Equalizer bars: ON -> turn off (test if this helps HDMI scrolling)`
- `Music title scroll: ON -> turn off (static instead of scrolling)`
- `Stream overlay: OFF -> turn on (takes effect after restart)`
- `Screen mirror: OFF -> turn on (needs stream overlay, takes effect after restart)`
- `Music: On -> turn off`
- `Music source: MP3`
- `Volume: 100%`

### Options (22 entries)

- `CRT test pattern`
- `Prepare cover thumbnails (one-off, takes a few minutes)`
- `Check thumbnails (per category)`
- `Write thumbnail job for PC`
- `Curated list (DB-matched only): OFF -> turn on`
- `Hide beta/proto/demo and Japan-only: OFF -> turn on (tidier list, but files disappear)`
- `Folders with a single game: shown as the game -> keep them as folders`
- `Home page: order and hide categories`
- `Zaparoo (NFC tags) is not installed`
- `Cores: choose a version per system`
- `Core overview (what is installed, how old)`
- `NES/SNES via RA core (stopgap): OFF`
- `update_all is not installed - get it from the MiSTer project and put it in Scripts/`
- `Attract mode (screensaver): ON -> turn off`
- `Attract mode delay: 1.5min -> next`
- `Attract mode shows: covers only -> next`
- `Attract mode: systems: all`
- `Draw suspense: 2.0s -> next`
- `Zufalls-Zock: systems: all`
- `Timezone: UTC -> next`
- `Wait for NAS/network at boot: OFF -> turn on (auto-detected)`
- `Autostart: OFF -> turn on (frontend starts with the MiSTer)`

### Input & language (7 entries)

- `Language: English -> switch to German`
- `Configure buttons`
- `Reset to default buttons`
- `Pad buttons as in the OSD: automatic (on) -> next`
- `Swap Confirm/Cancel: OFF -> turn on`
- `Back to frontend on the pad: automatic -> next`
- `Controller test`

### Info (7 entries)

- `Presentation: Dragend in nine chapters`
- `Help / Overview`
- `Dragend v5.4 - Build 467`
- `Run setup wizard again`
- `Secrets`
- `Credits`
- `Check for updates: ON -> turn off`

### Maintenance (27 entries)

- `Open MiSTer OSD (Settings/Buttons)`
- `First aid: is everything in the right place?`
- `Network & Bluetooth`
- `Browser management: OFF`
- `Browser PIN: OFF (select: new PIN)`
- `Watch for ROM changes: ON`
- `Re-read ROM changes automatically: ON`
- `Bundle multi-disc games: ON`
- `One entry per title (regions, versions): ON`
- `Rescan game list`
- `Clear thumbnail cache (CRT / HDMI)`
- `JPEG working copies: OFF -> turn on (writes a .jpg next to each PNG cover while preparing thumbnails)`
- `Find ROM folders (other names or places)`
- `Download box art (needs network, takes a while)`
- `Download game info (needs network, takes a while)`
- `Redraw display`
- `Computer check (C64, Amiga, CPC, DOS)`
- `Arcade check (core, ROMs, checksums)`
- `Backup & move to a new card`
- `Back up game saves`
- `Storage overview`
- `Clean up (covers without a game)`
- `Delete games: OFF -> allow`
- `Bring back the previous version`
- `Report a bug (create error report)`
- `Restart MiSTer`
- `Quit frontend`

### Plus three groups that depend on the device

They are not listed above because their content comes from the SD
card and not from the frontend:

- **Cores** - all FPGA cores found, grouped by type
- **Standalone** - independent programs, by folder
- **Scripts** - everything from `/media/fat/Scripts`

---

## 3. The context menu

Opens with **X** on the pad or **F1** on an entry. What is in it
depends on where you are - a game, a folder or a category.

- What does this do?
- Game info
- Show manual
- Choose version...
- Core build for this game...
- Remove from favourites
- Mark as favourite
- No longer completed
- Mark as completed
- Rate...
- Town opinions
- Magazine reviews (Kultboy)
- Similar games
- Look for netplay partner (Discord)
- Check arcade game
- Hide this entry
- Delete game ...
- Search
- Filter
- Jump to letter
- Dragend Town (history & messages)
- Switch view
- Random game
- Random favourite
- Hide this category

---

## 4. The buttons

This is the assignment as it is in the source code. Each of them
can be changed in the menu under *Input & language* ->
*Configure buttons*.

| Button | Action | What it does |
|---|---|---|
| `KEY_F10` | ansicht | switch view (list / grid / gallery) |
| `BTN_B` | back | back |
| `KEY_F1` | back_fe | context menu; while a game is running: back to the frontend |
| `BTN_X` | back_fe | context menu; while a game is running: back to the frontend |
| `BTN_TR2` | bildart | change picture: cover, screenshot, title screen (only those available) |
| `AXIS_R2` | bildart | change picture: cover, screenshot, title screen (only those available) |
| `KEY_F7` | completed | mark as completed |
| `KEY_DOWN` | down | one row down |
| `BTN_DPAD_DOWN` | down | one row down |
| `KEY_ESC` | exit | back (Esc) |
| `KEY_F8` | favorite | mark as favourite |
| `BTN_TL2` | favorite | mark as favourite |
| `AXIS_L2` | favorite | mark as favourite |
| `KEY_TAB` | filter | filter |
| `KEY_LEFT` | left | one page back (main menu: previous category) |
| `BTN_TL` | left | one page back (main menu: previous category) |
| `BTN_DPAD_LEFT` | left | one page back (main menu: previous category) |
| `KEY_F4` | list_end | to the end of the list |
| `KEY_F3` | list_start | to the start of the list |
| `BTN_Y` | music_next | next song |
| `KEY_F5` | music_next | next song |
| `KEY_NEXTSONG` | music_next | next song |
| `KEY_ENTER` | ok | open / start / confirm |
| `BTN_A` | ok | open / start / confirm |
| `BTN_START` | ok | open / start / confirm |
| `KEY_F12` | osd | open MiSTer's own OSD |
| `BTN_MODE` | osd | open MiSTer's own OSD |
| `KEY_F6` | ra_showcase | show the achievements of the game |
| `KEY_F11` | random | random game |
| `KEY_RIGHT` | right | one page forward (main menu: next category) |
| `BTN_TR` | right | one page forward (main menu: next category) |
| `BTN_DPAD_RIGHT` | right | one page forward (main menu: next category) |
| `KEY_SLASH` | search | search |
| `KEY_F2` | search | search |
| `KEY_BACKSPACE` | search_backspace | delete one character in the search |
| `BTN_SELECT` | select | Select (alone: back; held: combinations) |
| `KEY_UP` | up | one row up |
| `BTN_DPAD_UP` | up | one row up |
| `A - Z, Space` | letter:... | jumps to the letter; in the search it types (27 keys) |

### Select held

| Combination | Action |
|---|---|
| Select + back_fe | ra_showcase |
| Select + bildart | filter |
| Select + favorite | filter |
| Select + Left | list_start |
| Select + music_next | ansicht |
| Select + ok | search_pad |
| Select + Right | list_end |

---

## 5. Switch files

You create or delete these switches by hand - they are in no menu.
That is what they are for: when you need them, you usually can't
get into the menu.

```
touch   /media/fat/frontend/<name>     # create = switch on
rm      /media/fat/frontend/<name>     # delete = switch off
```

- `anleitung_textmodus`
- `anleitung_tty1`
- `arbeitskopien_enabled`
- `artbox_aufschub_aus`
- `attract_disabled`
- `cover_basis_aus`
- `cover_sofort_enabled`
- `crt_menu_by_frontend`
- `crt_menu_pending_confirm`
- `curated_only`
- `dragend_logo_disabled`
- `einzelordner_aus`
- `eq_effect_disabled`
- `fast_scroll_enabled`
- `favoriten_zuerst`
- `feinheiten_aus`
- `flaechen_c_aus`
- `fremdquellen_aus`
- `hintergrund_aus`
- `konsole_mechanik_an`
- `konsole_mechanik_aus`
- `maske_aus`
- `multidisc_aus`
- `ordner_hinten`
- `ordner_zahlen_aus`
- `profile`
- `pulse_effect_disabled`
- `raster_klein`
- `raster_vorbau_aus`
- `rechteck_flip_aus`
- `rom_filter`
- `romwacht_aus`
- `romwacht_auto_aus`
- `screen_mirror_enabled`
- `setup_wizard_done`
- `stream_enabled`
- `systemmenue_spaeter_aus`
- `tastenlegende_aus`
- `textkonsole_grafik_aus`
- `track_marquee_disabled`
- `verkleinern_scharf`
- `versionen_aus`

Names ending in `_aus` (off) switch something OFF when the file exists.

### And these files hold a value or content

They are written by the menu and are only here for completeness.
Creating them by hand is no use - an empty file is a state the menu
never produces. Deleting one safely resets the setting to its
default.

- `ansicht`
- `ansicht_haupt`
- `ansichten_benutzt`
- `attract_delay`
- `boot_logo_wahl`
- `bootanim`
- `flip_haeppchen`
- `flip_rueckleser`
- `hintergrund`
- `hintergrund_dim`
- `maske`
- `overscan`
- `schrift`
- `scroll_tempo`
- `theme`
- `weihnachten`
- `ziehung_spannung`

---

## 6. Command line options

```
python3 /media/fat/frontend/frontend.py <option>
```

- `--bench`
- `--demo`
- `--help`
- `--show`

---

## 7. The built-in overview

The frontend brings its own help, under *System -> Info -> Help /
Overview*. This is what it says:

- **/ or F2 (keyboard), Select+A (pad)** - Search the game list, jumps to the first match. Up/down step through the matches, the bar counts them (3/17). Started from the pad an on-screen letter grid opens (A picks, B goes back, the OK field finishes)
- **Arrow keys** - Move around
- **Back / B** - One level back, at the top: exit dialog
- **Collections** - Automatic groupings
- **Continue playing** - Your last unfinished game
- **Credits** - Who made this
- **Esc (keyboard, hold ~0.6s)** - Also back to the menu - Esc keeps the hold time because many games use Esc themselves for their own pause menu
- **F1 (keyboard)** - Back to the menu immediately
- **F10 / Select+Y (pad)** - Switch view: list, grid, gallery, coverflow (main page: six views)
- **F11 (keyboard only)** - Start a random game across all systems
- **F12 / Mode (pad)** - Open the MiSTer OSD (joystick setup, settings)
- **F3 / F4 (keyboard), Select+L / Select+R (pad)** - Jump to the start / the end of the list
- **F5 (keyboard)** - Reset the running core, without reloading it (experimental, RA progress is kept)
- **F6 (keyboard), Select+X (pad)** - RA achievement showcase for the selected game
- **F7 (keyboard only)** - Toggle completed status
- **F8 / L2** - Toggle favorite
- **Letter key (keyboard)** - Jump to next entry with that letter
- **Maintenance** - Download box art and game info later on, rescan the game list, open the MiSTer OSD
- **OK / A** - Select, enter category/folder
- **R2 (pad)** - Switch picture: cover, screenshot, title screen (only what exists)
- **RA Achievement Hunter** - Open achievements in your library
- **Secrets** - Hidden things to discover for yourself
- **Select (pad)** - Shows the combos; held down it is the modifier for Select+A, Select+X and Select+L/R (B goes back)
- **Start+Select+L+R (pad, hold briefly)** - L+R+Start+Select works with every pad, even while MiSTer locks it. Pads in PlayStation Classic mode use L+R+L2+R2 - set under System > Input & language > Back to frontend on the pad.
- **Statistics & achievements** - Top-10 lists, trophy room, year in review, diary
- **Y (pad) / F5 (keyboard)** - Next music track (menu only)

---

## 8. The big features, one by one

The system menu above shows the SWITCHES. What is behind them is
listed here, by the name of the module in the source code.

- **achievements** - Dragend's own achievements: hidden ones triggered by events (night owl, marathon, weekend warrior, comeback, all-rounder), profile statistics, frontend level, secret codes
- **aehnlich** - Similar games - without a network (build 412)
- **anleitung** - The game manual for the highlighted entry (build 263)
- **arcade** - The arcade check (build 359): does this arcade game start, and if not, why not?
- **atomar** - Write a file completely or not at all (build 423)
- **attract_spiel** - Attract mode with gameplay (build 419)
- **audio** - Audio: volume, navigation sounds (generated WAVs), music player (MP3 and Rainwave internet radio)
- **aufraeumen** - Clean up: covers and thumbnails without a game (build 442)
- **computer** - The computer systems with games (build 330): Commodore 64, Amiga, Amstrad CPC and DOS (ao486)
- **cores** - Core management: which core starts a system? (build 174)
- **corestand** - What did update_all change? (build 250)
- **cover_laden** - Download covers in the background (build 435)
- **ersatzbild** - A picture for everything that has no cover (build 444)
- **faul** - Load modules only when they are needed (build 408)
- **fehlerbericht** - Report a bug (build 356)
- **filter** - List filter by genre, year, number of players and developer (build 142)
- **game_state** - Stored state of your games: completed, recently played, favourites, the core last used for each game
- **gimmick** - The gimmick under System -> Maintenance: Invade-a-Load on the C64 core (build 329)
- **hauptseite** - Arrange the main page yourself - order and visibility of the categories (build 250)
- **hintergrund** - Your own background picture instead of a plain colour (build 235)
- **index_helfer** - Name indexes on the second CPU core - the frontend side (build 446)
- **index_worker** - The second CPU core for the name indexes (build 446)
- **kultboy** - Magazine reviews from kultboy.com (build 350)
- **ladebild** - Loading screens for each system (build 383)
- **masken** - MiSTer's own shadow masks - read, not supplied (build 226)
- **menu_bild** - MiSTer's background picture in the Dragend look (build 362)
- **messwerte** - Measurements from real use (build 343)
- **miniaturen_hg** - Prepare thumbnails in the background (build 436)
- **miniaturen_jpg** - Convert old thumbnails to JPG once (build 439)
- **mister_favs** - Read MiSTer's own favourites (build 213)
- **namensindex** - Name indexes of the cover folders: build, keep, load (build 446)
- **netplay_einrichten** - Set up netplay on the MiSTer - in one go (build 425)
- **netplay_raeume** - Netplay rooms on the TV (build 424)
- **netzabruf** - Downloads by the scripts on the MiSTer - robust, with clear messages (build 415)
- **netzstatus** - Network & Bluetooth: the state at a glance (build 386)
- **obs_websocket** - Small OBS WebSocket v5 client, built for exactly one purpose: switching a scene
- **osd_belegung** - Read the pad layout from MiSTer's OSD ("Define joypad buttons") (build 395)
- **padtest** - The controller test under System -> Input & language (build 335)
- **playtime** - Play time tracking, diary, year in review, milestones
- **prewarm** - Compute cover thumbnails in advance while idle
- **problemloeser** - First aid: the troubleshooter (build 377)
- **quiz** - The retro quiz of the day (build 413)
- **ra_settings** - Read and write the RetroAchievements settings of the MiSTer main program (build 95)
- **ra_umgehung** - NES and SNES via the RA core - a workaround (build 378)
- **reiseeffekt** - The travel effect of the time machine (build 352)
- **reset_trigger** - Reset in the running core with F5, for all cores, without loading the core again
- **retroachievements** - RetroAchievements (optional - invisible until it is set up): settings, progress and achievements from the RA web API, matching of game names
- **rom_loeschen** - Delete games on the MiSTer (build 451)
- **rom_orte** - Find ROM folders with other names or in other places (build 437)
- **romwacht** - The ROM watcher (build 258)
- **ruckel** - The stutter log: what was computing during a stutter? (build 429)
- **rueckfall** - Update with a way back: bring back the previous version (build 357)
- **rueckkehr_wache** - The guard after returning to the frontend (build 363)
- **schriften** - MiSTer's own OSD fonts, browsed by folder (build 228)
- **seasonal** - Seasonal decoration (Easter egg) on 24 and 31 December
- **sicherung** - Backup & move to a new card (build 356)
- **skript_schutz** - Leave other programs in /media/fat/Scripts alone (build 456)
- **skript_wache** - Is a script started by MiSTer running right now? (build 398)
- **speicherplatz** - Storage overview (build 369)
- **spielstaende** - Back up game saves (build 369)
- **startbild** - The boot logo, right away (build 450)
- **startweg** - The way from power-on to Dragend: how long was MiSTer's OSD visible? (build 362)
- **system_texte** - The texts for "The system menu explained" (build 357)
- **system_texte_en** - The English texts for "What does this do?" in the system menu (build 462)
- **town** - Dragend Town - Dragend writes to a Discord channel (build 399)
- **town_wertung** - Shared ratings through Dragend Town (build 411)
- **uhrfest** - Waiting that survives a jump of the clock (build 431)
- **versionen** - Regions and versions under one title (build 360)
- **versteckt** - Hidden entries (build 256)
- **verwaltung** - The browser management (build 387)
- **virtuelle_tastatur** - A virtual keyboard of its own for F9 (build 395)
- **vorfuehrung** - The presentation: Dragend in nine chapters (build 345)
- **weihnacht_bilder** - Pictures of the Christmas decoration (build 342) - generated, not to be edited by hand
- **weihnachten** - The Christmas decoration (build 342)
- **wertungen** - Your own ratings in magazine style (build 346)
- **zaparoo** - Zaparoo (NFC tags) - detect it, start it and show the ZapScript command (build 251)
- **zeitmaschine** - The time machine (build 351)
- **zufallsauswahl** - Which systems does Zufalls-Zock (the random game draw) pick from? (build 354)
- **stream_server** - Web overlay and settings page for OBS

### The overlay for OBS and the browser

With *Stream overlay* switched on, a small web server runs in the
frontend. From the same network it can be reached at
`http://<IP of the MiSTer>:8080` - in OBS add it as a **browser
source**, not as a window capture.

| Path | What for |
|---|---|
| `/` | the same as /overlay |
| `/overlay` | the overlay for OBS (cover, title, achievements) |
| `/admin` | the control page - this is where you set which fields appear |
| `/state` | the current state as JSON (for your own projects) |
| `/config` | read and write the settings of the overlay |
| `/art` | the cover of the highlighted or running game |
| `/badge` | an achievement badge as an image |
| `/events` | running messages, so that the page updates without reloading |
| `/screen.png` | a picture of the frontend screen |
| `/mirror` | the mirror page - watch the frontend in the browser |

There is also **OBS scene switching** (`obs_websocket`): through
WebSocket the frontend can tell OBS when to switch from the
frontend scene to the capture card scene - when a game starts and
when you come back. Only the frontend knows this reliably.

### And the inner workings

These modules have no setting of their own - they are here so that
the list is complete and nobody looks for them in the menu in
vain.

- `art` - Box art: PNG decoder (for RA achievement icons), cache for covers and logos, metadata cache
- `bench` - Benchmark (build 177): a fixed, repeatable measurement. python3 /media/fat/frontend/frontend.py --bench
- `bildlib` - Decode images with the system libraries of the MiSTer
- `dateibaum` - Browse a folder level by level (build 228)
- `demo` - --demo: three minutes that show everything once (build 233)
- `framebuffer` - Framebuffer - the basic drawing functions
- `hidraw` - Emergency exit while a core is running (F1 at once or Esc held for longer) through the raw HID layer, because MiSTer locks the normal input devices
- `input` - Input: keyboard and gamepads in parallel, with hotplug and exclusive access
- `launch` - Starting cores: write the MGL start file, list the scripts folder, query and change the running core
- `log` - Logging
- `menu` - Builds the 'System' category with its subfolders
- `mister_system` - Close to MiSTer: update_all and the storage watcher (build 213)
- `nachladen` - Fetch finished thumbnails from the card into memory
- `naming` - Names for the scan: remove bracket tags, region and duplicate keys, detection of junk, Japan-only and boot files, friendly folder names
- `paths` - The folders where games are looked for
- `prewarm_worker` - Worker process that prepares covers (build 102)
- `ra_core` - Detection of RA cores (sage2050's "MiSTer_RetroAchievements" tool puts RA-capable cores in a separate folder)
- `scan` - The heart of the ROM scan: search cores, build folder trees, manage the cache, wait for USB and network
- `search` - Search in lists: jump to a first letter and real full-text search anywhere in the name
- `settings` - Small on/off settings: boot logo, setup wizard done, CRT menu mode (MiSTer.ini), curated list, attract mode
- `show` - --show: what is inside, how it is set, how fast it runs
- `single_instance` - Prevents two instances from drawing to the screen and grabbing the input devices at the same time
- `systems` - Definitions of the game systems: display name, key, ROM folder, core, file extensions
- `timekeeping` - NTP time sync at start (MiSTer's own clock is near zero when booting) and timezone for the display
- `translations` - Translations (German/English)
- `update_check` - Update notice: checks the VERSION file on GitHub
- `zwischenspeicher` - Short-lived cache for settings (build 135)

---

## What is NOT in this list

- **What is on the card** - cores, scripts, standalone programs, games,
  covers. The frontend shows what it finds.
- **The settings of MiSTer itself** (`MiSTer.ini`, button definitions of
  the cores, video). The frontend touches exactly one place there: the
  `[Menu]` block for the CRT mode, and only if you ask for it in the
  menu.
- **What runs in the background** and has no setting - thumbnails,
  preloading, the ROM watcher.
