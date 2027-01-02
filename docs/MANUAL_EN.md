# Dragend — Manual (complete)

This is the full description of every feature. The short overview is
in the [README](../README.md) at the top level.
Deutsch: [`HANDBUCH.md`](HANDBUCH.md).

**By Dragrem2K**, with contributions from **TheRealSuTefan** and **Dfense**.

My self-built frontend for the MiSTer FPGA: a game browser with boxart
and game info, gamepad and keyboard control, background music,
switchable German/English, custom key mapping, CRT and HDMI support,
autostart - all in pure standard Python, without a single external
dependency required on the MiSTer itself.

**About the screenshots below:** rendered directly from the actual
program code, not a photo montage - boxart, game titles and play stats
are placeholders, the system logos are real. They are generated with
`tools/screenshots_bauen.py` so they cannot go stale again. A compact
overview is additionally available in `notizen/VORSCHAU.md`.

<p align="center">
  <img src="../screenshots/preview_1_kategorien.png" width="420" alt="Category menu with clock and network icon">
  &nbsp;&nbsp;
  <img src="../screenshots/preview_2_spieleliste.png" width="420" alt="Game list with boxart, accent color and glow effect">
</p>
<p align="center">
  <img src="../screenshots/preview_3_ordner.png" width="420" alt="Folder navigation for multi-CD games">
</p>
<p align="center"><sub>Left: main menu with clock, network icon, accent color and pulsing highlight &nbsp;|&nbsp; Center: game list with boxart, glow effect and drop shadow &nbsp;|&nbsp; Right: folder navigation - boxart also appears at the folder level for multi-CD games</sub></p>

**Not just a game list** - the actual heart of the idea are screens like
these, which make your own collection feel personal instead of merely
searchable:

<p align="center">
  <img src="../screenshots/preview_5_trophaeenraum.png" width="420" alt="Trophy Room - personal profile screen">
  &nbsp;&nbsp;
  <img src="../screenshots/preview_6_jahresrueckblick.png" width="420" alt="Year in Review - stats for the current calendar year">
</p>
<p align="center"><sub>Left: Trophy Room - cover of your most-played game, favorite system, achievement counter &nbsp;|&nbsp; Right: Year in Review - limited to the current calendar year, not "since records began"</sub></p>

**Views to choose from** - the game list has four (list, grid, gallery,
cover flow), the main page six (section 8r). Three of them:

<p align="center">
  <img src="../screenshots/preview_9_liste_raster.png" width="280" alt="Game list as a dense grid">
  &nbsp;
  <img src="../screenshots/preview_10_liste_galerie.png" width="280" alt="Game list as a gallery with a large cover and a neighbour strip">
  &nbsp;
  <img src="../screenshots/preview_8_hauptseite_galerie.png" width="280" alt="Main page as a gallery with category badges">
</p>
<p align="center"><sub>Left: grid - 21 games at a glance on HDMI &nbsp;|&nbsp; Center: gallery - large cover, data beside it, neighbours as a strip &nbsp;|&nbsp; Right: the same gallery on the main page, with the category badges</sub></p>

**And on a CRT?** That is the question a view lives or dies by, so here
are the same views at 320x240:

<p align="center">
  <img src="../screenshots/preview_crt_1_liste.png" width="240" alt="CRT: list">
  &nbsp;
  <img src="../screenshots/preview_crt_2_raster.png" width="240" alt="CRT: grid">
  &nbsp;
  <img src="../screenshots/preview_crt_3_galerie.png" width="240" alt="CRT: gallery">
</p>
<p align="center"><sub>CRT 320x240, original size - list, grid, gallery</sub></p>

## Installing: one file, one click

You only need **a single file** on the MiSTer, not the whole package:

1. **[Download `Frontend_Install.sh`](https://github.com/dragrem2k-coder/mister-frontend/releases/download/installer/Frontend_Install.sh)** (since build 428 a
   fixed download under *Releases → Dragend Installer*; or from the
   repository: [`Scripts/Frontend_Install.sh`](https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install.sh), right-click →
   *Save as*).
2. Copy that file to `/media/fat/Scripts/` — via WinSCP, or just put
   the SD card into your PC.
3. On the MiSTer, in the OSD: run **Scripts → "Frontend Install"**
   once.

That's it. The script downloads everything else itself, sets up
autostart and launches the frontend at the end. No SSH, no terminal,
no unpacking.

The same script is also the **update path**: just run it again. Your
own boxart, music and settings stay untouched, only the program files
are replaced.

No internet on the MiSTer → [Option C](#option-c-without-internet-offline-from-the-package).
All the ways in detail are in [section 3](#3-installation-step-by-step).

## Why a custom frontend?

The MiSTer community keeps debating whether a graphical frontend even
makes sense - the concern is usually performance: MiSTer has no GPU, and
a heavyweight menu on the Linux side could put additional load on the
already-busy ARM CPU. A legitimate concern, and that's exactly where my
focus was while building: most of the time went not into new features
but into targeted performance work (among other things a boxart drop
shadow that alone ate up 60% of the drawing time on HDMI - found and
reduced to a fraction). The goal was for the menu to be imperceptible in
everyday use when you're not actively using it.

With **Zaparoo Frontend** there is now also an actively developed
community project with a similar goal for MiSTer (browse your library,
boxart, recently played, plus NFC tags) - anyone looking for a larger
solution maintained by multiple people, or who wants NFC cards to launch
games, should take a look. Likewise, **Taki Udon's Console Mode** is now
a very approachable solution that is fully controllable by gamepad
(paired with the SuperStation One, but works on any MiSTer).

What's different here:
- **No system modification, reversible at any time** - this is a
  Python program that runs on a completely unmodified MiSTer. No swapping
  of the kernel/Linux image, no additional hardware needed. Try it out
  without risk: one command uninstalls it cleanly (see `Scripts/Frontend_Uninstall.sh`),
  and your MiSTer is exactly as it was before.
- **No external dependency** - pure Python from the standard library,
  runs without a single additional package.
- **CRT and HDMI treated equally** - both with specially tuned looks and
  speed, not just "HDMI with CRT compatibility as a side effect".
- **Small and comprehensible** - `frontend/frontend.py` plus the
  `frontend/fe/` package of cleanly separated modules, no abstraction layers, easy to read for anyone who wants to
  tweak something themselves.
- **Your collection should feel alive, not just be quick to navigate** -
  Trophy Room, Year in Review, Game Diary, Collections and a small
  easter-egg system are not add-ons here, but the actual heart of the
  idea.

To be honest: this is a hobby project, not a team product. Fewer tested
setups than a large community project, but very precisely tuned to my
own, daily-used hardware - including a fairly detailed development
history to read up on (`CHANGELOG.md`).

## Table of contents

1. Package contents
2. Requirements
3. Installation step by step
   - 3b. Dragend OSD (beta, Build 467)
4. Usage
5. Setting up background music
   - 5b. Internet radio (Rainwave)
6. Loading boxart and game info
   - 6b. Automatic list cleanup + curated list
7. System background images — removed in Build 87
   - 7b. System art box in the category menu
8. Setting up CRT screens (15 kHz)
   - 8b. Visual refinements
   - 8c. Recently played, loading progress
   - 8d. Attract mode / screensaver
   - 8e. Favorites
   - 8e-2. Three picture kinds: cover, screenshot, title screen
   - 8f. Clock synchronization
   - 8f-2. ROMs on a NAS/network drive
   - 8g. Themes/color schemes
   - 8h. Navigation sound effects
   - 8h-2. Random Pick: the draw with sound
   - 8h-3. Arranging the main page yourself
   - 8h-3b. The category "Hybrid & Ports"
   - 8h-3c. Nintendo DS
   - 8h-4. Remembered filters with a name of your own
   - 8h-5. Core updates: what's new
   - 8h-6. NFC tags via Zaparoo
   - 8h-7. Re-reading only what changed
   - 8h-8. Metadata from a `gamelist.xml`
   - 8h-9. The ROM watch
   - 8b-2. Portrait mode (TATE)
   - 8g-2. Your own colour scheme: save and edit
   - 8g-3. Layout packages (since build 491)
   - 8v. MiSTer's own fonts
   - 8w. Shadow masks
   - 8x. Your own background images
   - 8y. MiSTer's own favourites
   - 8z. Cores: choosing a build and updating
   - 8q. Autostart on/off
   - 8i. Playtime tracker
   - 8j. Top 10 lists
   - 8j-2. Your own ratings, magazine style
   - 8j-3. Magazine reviews from kultboy.com
   - 8j-4. The time machine
   - 8k. RetroAchievements progress
   - 8l. Choosing a standard or RA core
   - 8l-2. Dragend Town: Discord (build 399)
   - 8l-3. Dragend Town with the Town bot (build 400)
   - 8l-4. Shared ratings with the town (build 411)
   - 8l-5. Town ticker and retro quiz of the day (build 413)
   - 8l-6. Netplay with misternetplay and the town (build 424)
   - 8m. Completed status + your own achievements
   - 8n. Easter-egg system (secrets) + frontend levels
   - 8o. CRT test pattern
   - 8p. Contributors
   - 8r. Views: list, grid, gallery
   - 8r-2. The context menu
   - 8r-3. Four small things about the list
   - 8r-4. Hiding entries
   - 8r-5. The button legend
   - 8r-6. The Christmas decoration
   - 8r-7. The loading screen
   - 8s. ROMs inside ZIP archives
   - 8s-2. Multi-disc games
   - 8s-3. The game's manual
   - 8t. Game descriptions
   - 8u. Covers while scrolling
9. Switching language
10. Custom key mapping
11. Boot animation (startup video)
12. Stream overlay for OBS (optional)
13. Troubleshooting
   - 13b. MiSTer Linux from 2026-09-07 (kernel 6.18)
   - 13c. Backup & move (since build 356)
   - 13d. Bring back the previous version (since build 357)
   - 13e. Back up game saves (since build 369)
   - 13f. Storage (since build 369)
   - 13g. First aid (since build 377)
   - 13h. After the MiSTer update of 3 Dec 2026
   - 13i. Network & Bluetooth
   - 13j. Browser management
   - 13j-2. Phone page: search and start (since build 490)
   - 13k. Dragend PC – the add-on program for Windows
14. Known limitations
15. Start options (`--show`, `--bench`, `--demo`, `--help`)
16. The system menu from A to Z — everything in one place

---

## 1. Package contents

| File                            | Destination on the MiSTer        | Purpose |
|----------------------------------|----------------------------------|-------|
| frontend/frontend.py            | /media/fat/frontend/             | The frontend itself (v4.8) |
| frontend/frontend_boot.sh       | /media/fat/frontend/             | Autostart wrapper (on every boot) |
| frontend/mister_boxart.py       | /media/fat/frontend/             | Boxart downloader (runs on the MiSTer) |
| frontend/mister_gameinfo.py     | /media/fat/frontend/             | Game-info downloader (runs on the MiSTer) |
| frontend/stream_server.py       | /media/fat/frontend/             | Web server for the stream overlay (optional) |
| frontend/stream_overlay.html    | /media/fat/frontend/             | OBS browser source (optional) |
| frontend/stream_admin.html      | /media/fat/frontend/             | Stream overlay configuration (optional) |
| Scripts/Frontend_Install_Remote.sh | /media/fat/frontend/skripte/ | Installation with internet access (downloads from GitHub) |
| Scripts/Frontend_Install_Offline.sh | /media/fat/frontend/skripte/ | Installation without internet access (from this package) |
| Scripts/Frontend_Uninstall.sh   | /media/fat/Scripts/              | Remove everything cleanly, optionally keep your own data |
| Scripts/Frontend_Install.sh     | /media/fat/Scripts/              | Install/update directly from the MiSTer menu (Option A) |
| Scripts/Frontend_OSD_Beta.sh    | /media/fat/Scripts/              | Set up or remove the Dragend OSD (beta), see section 3b |
| dragend_osd/                    | /media/fat/dragend_osd/          | The Dragend OSD (beta), only if you choose it |
| Scripts/Frontend_Start.sh       | /media/fat/Scripts/              | Start the frontend manually from the MiSTer OSD |
| Scripts/Frontend_Update.sh      | /media/fat/frontend/skripte/ | Restart cleanly after a file update (1 command instead of several) |
| Scripts/Frontend_Boxart_Download.sh | /media/fat/frontend/skripte/ | Start the boxart download from the OSD/frontend |
| Scripts/Frontend_Gameinfo_Download.sh | /media/fat/frontend/skripte/ | Start the game-info download from the OSD/frontend |
| Scripts/Frontend_Stream_Toggle.sh | /media/fat/frontend/skripte/ | Toggle the stream overlay on/off (optional) |
| PC-Tools/art_convert.py         | stays on the PC (Python+Pillow)  | Images -> .art format, including background images |
| PC-Tools/boxart_fetch.py        | stays on the PC (optional)       | Alternative: download boxart on the PC instead of the MiSTer |
| PC-Tools/video_to_bootanim.py   | stays on the PC (Python+Pillow)  | Video/image sequence -> boot animation |
| PC-Tools/obs_setup.py           | stays on the PC (optional)       | Create a local OBS overlay file with a hard-coded MiSTer IP |
| PC-Tools/OBS_Setup_starten.bat  | stays on the PC (optional)       | Windows double-click launcher for obs_setup.py |
| music/                          | (for reference only, contents irrelevant) | Target folder for your own MP3s |

**Fewer scripts in the MiSTer menu (since build 493):** under *Scripts* only
seven are left from Dragend: `Frontend_Install`, `Frontend_Start`,
`Frontend_Rueckfall`, `Frontend_Uninstall`, `Frontend_OSD_Beta`,
`Frontend_Netplay_Einrichten` and `MiSTer_RA`. Dragend moves the others to
`/media/fat/frontend/skripte/` on every start. What they do has an entry of its
own in the system menu, or is only needed over SSH. Dragend does not touch
scripts of other projects. If you want all of them back under *Scripts*, create
the empty file `/media/fat/frontend/skripte_alle` and restart Dragend.

All scripts that show up in the MiSTer OSD (`Scripts/`) deliberately
share a `Frontend_` prefix, so they sort together in the OSD menu and are
recognisable at a glance (instead of disappearing among other people's
scripts under mixed names like `install_frontend.sh` or
`stream_toggle.sh`, as they did before). If you still have an older
version installed: the rename happens automatically with the next update,
no manual cleanup needed.

## 2. Requirements

- A MiSTer FPGA with current firmware (Python 3 is always already
  installed)
- Network access via SSH (`ssh root@<MiSTer-IP>`) and WinSCP (or another
  SFTP client) for copying the files
- For background music: `mpg123` must be present on the MiSTer. Check via
  SSH: `which mpg123` - if a path comes back (e.g. `/usr/bin/mpg123`),
  everything is fine. **If it's missing:** `mpg123` actually belongs to
  the MiSTer firmware itself, so it is not a separately installable
  package - a one-time "Update All" in the MiSTer OSD (bringing the whole
  firmware up to date) usually helps, then check again. If it still comes
  back empty: the frontend keeps running normally, just without music.
- For the PC tools (optional): Python 3 and `pip install Pillow`

## 3. Installation step by step

### Option A: One file, directly from the MiSTer menu (easiest)

No SSH/terminal needed - just copy a single, small file once via WinSCP:

1. Download
   [`Scripts/Frontend_Install.sh`](https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install.sh)
   (right-click -> Save as, or browser download).
2. Copy the file to `/media/fat/Scripts/` via WinSCP.
3. In the MiSTer OSD: tap **Scripts -> "Frontend Install"**.

The rest runs by itself - download, set up, autostart. At the end, press
a key briefly to get back to the menu. Then reboot once, done.

Can be run again at any time (e.g. for an update) - your own data (music,
boxart, settings) stays untouched, only the program files are replaced.
Requires internet access on the MiSTer (usually available automatically
on a home network).

**Since build 415** the script first downloads **with** certificate
checking – using the root certificates that MiSTer or Update All bring
along – and over IPv4 only (the MiSTer has no IPv6). The old message
"first attempt failed, trying again WITHOUT SSL certificate check" came
with every update because curl did not find those certificates on its
own. If it fails now, the reason is shown: name not resolvable (DNS), no
connection, timeout or certificate – for a certificate error also whether
the MiSTer lacks certificates or its clock is wrong. Downloading without
the check only happens when the certificate was the problem.

### Option B: Via SSH, one command

If you already have an SSH session open anyway:
```bash
curl -Ls https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install_Remote.sh | bash
```
(If `curl` is missing, `wget -qO- ... | bash` also works - the script
tells you if both are missing.)

Does exactly the same thing as Option A, just via the terminal instead of
the MiSTer menu. Can likewise be run again at any time, your own data
stays untouched.

### Option C: Without internet (offline from the package)

If the MiSTer has no internet access, a specific version is desired, or
Option A/B fail due to outdated SSL certificates: copy the complete
package to the MiSTer via WinSCP, then via SSH or from the OSD under
Scripts:
```bash
cd /media/fat/MiSTer_Frontend   # folder you copied the package into
./Scripts/Frontend_Install_Offline.sh
```
Since Build 140 it no longer matters where you start the script from:
the package folder, its `Scripts/` subfolder directly, or a copy in
`/media/fat/Scripts/` for the OSD. Before that it only found its own
package when it sat one level higher (thanks to **SuTe** for the
report).
Asks interactively about autostart and stream overlay. Without prompts:
```bash
./Scripts/Frontend_Install_Offline.sh --yes                # autostart on, overlay off
./Scripts/Frontend_Install_Offline.sh --yes --stream        # additionally overlay on
./Scripts/Frontend_Install_Offline.sh --yes --no-autostart  # without autostart
```
Running it again is safe: your own boxart, metadata, music, self-replaced
system logos and settings stay untouched, and the previous program files
are automatically backed up beforehand (`frontend/backup_<date>/`).

### Option D: Manually via WinSCP

1. On the MiSTer, create via WinSCP: `/media/fat/frontend/`
2. Copy all files from the `frontend/` folder there.
3. Copy all files from the `Scripts/` folder to `/media/fat/Scripts/`.
4. Set up autostart once via SSH so the frontend appears automatically on
   every power-on:
   ```bash
   chmod +x /media/fat/frontend/frontend_boot.sh
   echo '/media/fat/frontend/frontend_boot.sh &' >> /media/fat/linux/user-startup.sh
   ```
5. Reboot the MiSTer once - the frontend should appear automatically.

### After installation (all three ways)

Manual start (e.g. for testing, without rebooting), via SSH:
```bash
python3 /media/fat/frontend/frontend.py
```

Or from the actual MiSTer OSD: main menu -> Scripts -> `Frontend_Start`
(MiSTer automatically lists every `.sh` script in `/media/fat/Scripts/`
in the OSD).

**Removing it again:** `./Scripts/Frontend_Uninstall.sh` (in the package folder)
reverts everything - autostart, Scripts, optionally the program files
themselves. Asks whether your own boxart/music/settings should be kept
(`./Scripts/Frontend_Uninstall.sh --yes` for "remove everything" without
prompts, `./Scripts/Frontend_Uninstall.sh --keep-data` for "remove only
program files" without prompts).

## 3b. Dragend OSD (beta, Build 467)

Dragend comes in two variants. **Normal** starts it on top of the MiSTer menu,
as before. With the **Dragend OSD** it replaces that menu:

- After power-on you are in Dragend right away.
- The MiSTer menu (F12 or the menu button) looks like Dragend and has the same
  entries as the original. During a game the picture behind it keeps running.
- **HDMI and a CRT at the same time:** each in its own resolution and with its
  own layout. Off by default, see below.

**This is a beta.** It is new and tested on few devices. The original stays on
the card: `/media/fat/MiSTer` and `/media/fat/menu.rbf` are not changed.

### Setting it up

- **New installation:** the installer script asks you. Up/down and Enter, or the
  number. If no button is pressed for a minute, "Normal" is used.
- **Dragend is already there:** *System → Start & updates → Dragend OSD (beta)*
  (since build 478) or *Scripts → Frontend_OSD_Beta*. The installer runs once for
  this and needs the internet. Then the MiSTer restarts.
- **Without internet:** `Frontend_Install_Offline.sh` asks as well, with `--yes`
  use `--osd`.

Before setting it up, the script checks that the program runs on your device and
that there is enough space. Otherwise the normal variant stays. Updates come with
every Dragend update, your switches are kept.

### Switches

| Where | What |
|---|---|
| *System → Start & updates* | "Dragend OSD (beta)" switches it on and off, "Dragend OSD at power-on" only the start with it, "Skip the original menu" |
| *System → Picture & CRT → Menu video* | HDMI, HDMI + CRT or CRT only |
| *below that* | "Sharper CRT (640)", "Soft fades on the CRT", "CRT: selection glides", "Fade in covers" |

"Skip the original menu" is off by default. It adds a block to `MiSTer.ini` (with
a backup), then Dragend's logo appears right away at power-on. "What does this
do?" in the context menu explains every entry. Everything else is on the card in
`dragend_osd/README.txt`.

### Back to the original

| What you want | How |
|---|---|
| Just for now | *System → Start & updates → Dragend OSD (beta) → Off until the next power-on* |
| Switch it off | *System → Start & updates → Dragend OSD (beta) → Switch off*. It stays on the card and can be switched on again there |
| Remove it completely | *Scripts → Frontend_OSD_Beta* |
| Emergency | Delete the folder `dragend_osd` on the SD card, on a PC |

If the Dragend OSD fails to start once, the original starts by itself the next
time. After the third failure in a row it switches itself off.
`Frontend_Uninstall.sh` removes it as well.

### If your MiSTer is newer

Update All renews the main program of the MiSTer, but not the one in the Dragend
OSD. If yours is newer, Dragend tells you once, and the line "Dragend OSD (beta)" says
"MiSTer is newer". It keeps working, only new MiSTer features are missing until a
new Dragend OSD is released.

### Known

- Netplay rooms open, but the room list in Dragend stays empty. Join inside the
  core: *OSD → Netplay → Join*.
- With Direct Video, a rotated OSD and in "Video processing" the normal OSD
  appears.

## 4. Usage

Two pages: page 1 (main menu) shows only the categories (Systems,
Arcade, Scripts, System) as a large list; Enter/A opens a category on
page 2, where the game list is on the left and, for game systems, a wide
boxart+info column is on the right.

**Since build 468 the "System" category is divided into 15 groups**, each
with at most twelve lines - just like with your own ROM subfolders, click
in once, then select the desired setting. What you rarely need is in the
group under **Advanced** (at the bottom). Directly under *System*, without
a folder, are **Open MiSTer OSD**, **Restart MiSTer** and **Quit
Dragend**.

| Group | Contains, among other things |
|---|---|
| Appearance | Layout packages, colour scheme, background, font, fine details, glow, time machine, Christmas decoration, loading screen, boot logo |
| Lists & main page | Views, order and hide categories, folders and favourites first, one entry per title, scroll speed, button legend; the filters in *Advanced* |
| Picture & CRT | Menu video (HDMI/CRT), margins, CRT test pattern |
| Music & sound | Music, music source, volume, navigation sounds, scrolling title, equalizer |
| Covers & game data | Download covers and game info, prepare and check thumbnails, foreign artwork, magazine reviews; clear thumbnails and the PC job in *Advanced* |
| Games & cores | Rescan the game list, find ROM folders, ROM watch, choose the core per system, core overview, arcade check, computer check, delete games; Zaparoo in *Advanced* |
| Attract & random | Attract mode with delay, content and systems, Random Pick systems, draw suspense |
| Input & language | Language, button assistant, swap confirm/cancel, controller test, exit on the pad |
| Network & stream | Network & Bluetooth, browser management, browser PIN, phone page, stream overlay |
| Start & updates | Autostart, wait for NAS, timezone, updates, bring back the previous version, setup wizard, Dragend OSD (beta) on and off |
| Backup & help | First aid, backup & move, game saves, storage overview, clean up, report a bug, redraw display |
| RetroAchievements | RA on/off, account, popups & display |
| Dragend Town | Board, post, quiz, netplay rooms, what gets posted |
| Statistics & achievements | Trophy room, year in review, game diary, top 10 lists, milestones, ratings |
| Info | Help/overview, presentation, version and build, credits, secrets, Invade-a-Load |

**Find a setting (since build 468):** the topmost folder in the system
menu. It asks for a few letters - on the pad with the letter picker, on
the keyboard just type - and shows every setting that matches, with its
group in brackets. It also finds what is only mentioned in the
explanation. The hits can be changed right there.

**Show fewer settings (since build 492, "Simple view" until build 496):** shows only the entries of the system
menu you really need, in six folders. The switch is at the very bottom,
directly under *System*: **Show fewer settings** hides the rest, **Show
all settings** brings it back. It is on with a new card. If you already use
Dragend, you still see everything.

| Folder | Contains |
|---|---|
| Appearance | Layout packages, colour scheme, background, both views, order and hide categories |
| Picture, sound & buttons | Menu video, music, volume, button assistant, controller test, language, picture margins |
| Games & covers | Download covers and game info, rescan the game list, choose the core per system, attract mode |
| Network & phone | Network & Bluetooth, phone page, browser management |
| Town & achievements | Sign up, history & messages, who is on the MiSTer, netplay rooms, RetroAchievements account, most played, my achievements |
| System & help | Autostart, update_all, setup wizard, first aid, backup & move, storage overview, help, version |

Hidden settings keep working as set. *Find a setting* finds every entry
here too; if "All:" is in front of the group, it is only in the full
view. The folders **Cores** and **Scripts** are only there as well. Paths
in this manual refer to the full view. Hints shown by Dragend itself name
the right one.

**"Continue Playing" at the very top of the main menu** (if present):
specifically suggests the game you last started but haven't yet marked as
completed (F7, see section 8m). Disappears by itself once nothing is left
open.

**"Collections"** (if present): automatic, curated groupings from your
library - currently "Discovered this year" (games you started for the
first time in the current calendar year) and "Bite-sized games" (games
with a short average session length, at least 2 launches required).
Appears only if something actually fits.

**"Random Pick"** (until build 488 "Zufalls-Zock", in the main menu under
System or as its own menu item depending on configuration): pulls
three random, not-yet-rated games at once for you to choose from -
without repeats, until all of them have had a turn. Handy when "don't
know what to play" should become an actual decision, rather than just
suggesting a single random game (see F11 in the table below).

**Your own folder structure is adopted 1:1.** If you have organized your
ROMs in subfolders (e.g. "1 US-A-E", "2 Popular"), the frontend shows
these folders as their own clickable entries - nested arbitrarily deep,
exactly as stored on the media. Enter/A on a folder enters it, ESC/B goes
up one level (only at the very top does it return to the categories).
Folders always appear first in the list, then the games - both
alphabetically. Systems without subfolders still show the normal list
immediately.

**Clock + network icon at the bottom right of the main menu.** The clock
(HH:MM) is always there; the small bar icon next to it appears only when
a network is connected. Pure status indication ("network present"), not
actual signal strength. Rechecked every 5 seconds, without generating any
real network traffic.

| Input                            | Function |
|-------------------------------------|----------|
| Up/Down                            | Navigate one position (accelerates when held: 1->2->4->10) |
| Left/Right                         | Page through, stops at the start and end of the list (when held, two pages per step after a moment) |
| Enter/A                            | Open category/folder or launch game/script |
| ESC/B                              | Back one folder/menu level; in the main menu: quit confirmation |
| A single letter (keyboard, A-Z)    | Jump directly to the next entry with that initial letter |
| F12 / Guide button                 | Open the actual MiSTer OSD (joystick mapping, ini settings) |
| X button (pad)                     | From the OSD back to the frontend |
| Y button (pad) / F5 or media "next track" key (keyboard) | Next song (manual music change) |
| F11                                 | Random game/category ("don't know what to play") |
| F8 / L2 button                      | Toggle favorite (on games, since build 488 in Arcade too) |
| R2 button (pad)                     | Switch picture: cover -> screenshot -> title screen, only what exists (section 8e-2, since build 294) |
| F7                                  | Toggle completed status (game entries only) |
| **F10** (keyboard) / **hold Select + Y** (pad) | Switch the view (section 8r). On the main page Dragend remembers your choice (since build 496), in the game list it only applies to the open category |
| **F3 / F4** (keyboard) / **hold Select + L / R** (pad) | Jump to the start or end of the list |
| **F6** (keyboard) / **hold Select + X** (pad) | Achievements of the highlighted game, since build 494 also in the context menu on X |
| **Hold Select + A** (pad) | Full-text search with a letter grid on screen |
| Select alone (pad) | Briefly shows these combinations |
| In a running game: **F1** on the keyboard | Straight back to the frontend, no hold time and no detour through the MiSTer OSD |
| **X** (pad) / **F1** (keyboard) in the list | Context menu (game info, manual, favourite, search, filter, letter, view, random) - since build 327 it scrolls when not all entries fit on screen (^ and v at the edge) |
| In a running game: Esc on the keyboard, hold ~0.6 s | Same as F1, but with a hold time - needed because many games use Esc for their own pause menu |
| In a running game: **Start + Select + L + R** on the pad, hold together briefly (since build 326) | Same as F1. Since build 380 it works with every pad except on SNAC; on the Pro Controller Start is "+", Select is "−" |
| In a running game: **F5** on the keyboard | Reset the running core, no hold time (all cores, including RA - does NOT reload the core, RA progress is kept) |
| / or F2 (keyboard) | Start full-text search - matches anywhere in the name, not just the start (both keys trigger the exact same function) |
| In a running game: F12 -> "Exit to Menu Core" | Alternative via MiSTer's own menu |

**Returning from a running game:** As soon as a core is running, MiSTer
completely locks the normal keyboard/pad layer (verified: `cat
/dev/input/eventX` returns 0 bytes during a game, no matter what you
press) - no button press arrives the normal way; that is a platform
limitation, not a frontend bug. But there are
ways around it: the *raw* HID layer of a connected keyboard remains
readable even during a running game. **Since build 326 this also applies
to pads running on the Nintendo driver** (Pro Controller, Joy-Con, pads in
Switch mode): holding **Start + Select + L + R** together briefly (a
quarter of a second) takes you back to the frontend. Other pads (e.g. a
receiver in XInput mode) deliver nothing there or a different format.
**Since build 380 the combination works with every pad** Linux knows –
Xbox mode, D-input, Switch mode, wired, receiver or Bluetooth: during a
game MiSTer locks only the *events* of the devices, not their *state*,
and the frontend now polls that state every 0.2 seconds (EVIOCGKEY).
Only pads on **SNAC** are never seen by Linux – there F1/Esc or MiSTer's
menu remain. **F1 takes you straight back to
the frontend, immediately** - no hold time, because cores practically
never use that key. Esc does the same but needs to be held for about
0.6 s: many games use Esc for their own pause menu, so a short press
must not throw you out by accident. If that doesn't work for some reason (e.g.
no keyboard connected), the route via MiSTer's own menu remains: F12/menu
button on the pad opens MiSTer's on-screen menu over the running game,
choose "Exit to Menu Core" there - as soon as MiSTer really switches to
the menu, the frontend takes over again automatically.

## 5. Setting up background music

1. Copy your own MP3 files to `/media/fat/music/` (create the folder if
   needed).
2. Restart the frontend - playback starts automatically, randomly
   shuffled.
3. Control:
   - Y button on the pad, F5, or the "next track" media key on the
     keyboard (whichever's handy): next song
   - System -> "Music: On/Off": turn music completely on/off (state
     persists across restarts)
   - Music pauses automatically as soon as a game or script starts, and
     resumes automatically once you're back in the frontend
4. The currently playing track scrolls at the top next to the "MiSTer"
   logo (main menu) and below the game info in the boxart block (category
   view).

Without MP3s in the folder or without `mpg123`, the frontend simply stays
silent - no error message, it just keeps running without music.

## 5b. Internet radio (Rainwave)

Besides your own MP3s, an internet radio can play as background music:
**Rainwave** (rainwave.cc), a free station for video-game music - with
five channels (Game, OCReMix, Covers, Chiptune, All). It runs via the
same `mpg123` as MP3 playback, so it needs no additional software - just
an internet connection.

**Switching:** In the System menu under **Music & sound -> "Music source"**.
The entry cycles in turn: MP3 (local files) -> Radio: Game -> OCReMix ->
Covers -> Chiptune -> All -> back to MP3. The chosen setting persists
across restarts.

The on/off switch ("Music: On/Off") is unaffected by this - it only
controls *whether* music plays; you choose the source separately.

**Now playing:** In radio mode, the scrolling text shows the station's
real currently-playing track (artist - title) instead of a filename -
the same display as for MP3s, at the top next to the "MiSTer" logo and in
the boxart block. Especially handy for streamers: the title also flows
into the OBS overlay automatically (section 12), without any extra setup.

Without an internet connection, or if the stream briefly drops, the
frontend automatically tries to reconnect. Rainwave is a free service -
we only listen in passively here (anonymously, no login needed).

## 6. Loading boxart and game info

Directly on the MiSTer, no PC needed (can also be started from the
Scripts category in the frontend itself):
```bash
python3 /media/fat/frontend/mister_boxart.py            # covers, CRT size
python3 /media/fat/frontend/mister_boxart.py hd          # additionally sharp covers for HDMI
python3 /media/fat/frontend/mister_gameinfo.py           # year/genre/players/developer
```

**Where the covers come from - two stages, first hit wins (since Build 336):**

1. **From the MiSTer itself.** Before anything is downloaded, the
   download checks whether **Update All** (Extra Content → Game Artwork
   DBs) or an artpack has already put the covers under `/media/fat/docs`
   or next to it, and says so right at the start ("Found: … covers in …
   systems"). Those games are not downloaded, not even in `neu` mode -
   the frontend shows them anyway.
2. **From the internet**, for whatever is still missing. For each cover
   in this order, until a picture arrives (this order since build 500):
   **Dragend's own web host**, then **thumbnails.libretro.com**, then
   **GitHub**.

The web host is needed because Libretro lists many covers but does not
deliver them (on 30 December 2026 one in four of a sample). It has 32
systems. Arcade, DOS and Nintendo DS are not among them, those covers still
come from Libretro. If it does not answer, the
download carries on without it. If you do not want to use it, create an
empty file `/media/fat/frontend/cover_host_aus`. The
source is shown behind every cover (since build 487), and the totals at the
end. New covers show up at once, without a restart (since build 500). The
list of names at the start almost always comes from Libretro, which
says nothing about the covers themselves.

**Where the game info comes from:** the libretro database (GitHub) –
genre, year, player count and since build 414 also **developer,
publisher and series**. The developer then shows in the info line (when
no gamelist.xml names a manufacturer) and helps the filter, "Similar
games" and the retro quiz. If you have downloaded before, just run
*Download game info* again: the old databases are cached, only the three
new ones are fetched. If the SD card is full, the old file stays intact
and the run says which systems were not saved; a database cut off that
way is fetched again next time. For computer systems, Neo Geo, Saturn,
PlayStation and Mega-CD libretro has no such data – only a
`gamelist.xml` (e.g. from Skraper) helps there.

**When downloading fails (since build 415):** game info and box art load
over IPv4 only – before, "Errno 97 Address family not supported" often
hid the actual error. Now the reason is shown (in German), e.g. that
raw.githubusercontent.com is blocked by a DNS or ad blocker (allow it
there) or cannot be resolved (DNS). If GitHub cannot be reached, the
run says so once and uses only the cache for the rest. If Python cannot
get through but curl can, it carries on via curl.

The file extension is determined from the **content**, not from the
name on the server - some servers report the wrong file type for
images. Anything that is not an image is not written but passed on to
the next stage.

**Foreign artwork and game data from the device** can be turned off
under *System -> Covers & game data -> "Foreign artwork"*. The default
is **on**: the source only fills gaps and never replaces your own
artwork.

### Recommended: box art, screenshots and manuals via Update All (Build 375)

**The box art, screenshots and manuals that Update All brings along
suit the frontend best.** In Update All go to *Settings → Extra
Content* and select the **Game Artwork DBs** (covers, screenshots,
title screens) and the **manuals** – depending on your Update All
version the entries may be labelled slightly differently. Why these:

- They land under `/media/fat/docs/<system>/` – **exactly where Dragend
  looks by itself**: covers in `Artwork/`, screenshots in
  `Screenshots/`, title screens in `Titles/`, manuals in the manual
  folders next to them. Nothing to copy, nothing to rename.
- The **file names match the MiSTer collections**, so matching them to
  the game almost always works.
- Everything is used: the **cover** in every view, **screenshot and
  title screen** with R2 (section 8e-2), the **manual** via the context
  menu (section 8s-3), plus **year, genre, player count and
  description** (`gameinfo.tsv`).
- **Update All keeps them up to date** – every run adds what is new.

Whatever is still missing afterwards, *System → Covers & game data →
"Download covers"* fetches; anything Update All already delivered is
recognised and not downloaded again.

**In the background (since build 435).** *Download covers* and the box
art step of the setup assistant first offer **"Load in the background"**.
The download then runs at the lowest priority next to the frontend; you
can keep scrolling and playing. Covers appear bit by bit, and a message
comes at the end ("Covers loaded: … new, … without a cover"). While a game
runs the download pauses and continues afterwards. Opening the item again
during the download shows its progress (e.g. "SNES 120/845") and offers
to stop it. Next time it continues where it was, because existing covers
are skipped. "Load here now" is the previous way through the console.

### Getting covers through Update All — possible, but not required

Many people already have the covers on their card without knowing it.
**Update All** (the well-known MiSTer maintenance script) can install
the *MiSTer Game Artwork Database*, which then lands under
`/media/fat/docs/<system>/Artwork/`. On the device of the user who
reported this, **21,198 covers** were sitting there unused.

The frontend has been reading that folder since Build 115. Nothing has
to be copied, renamed or converted: if the cover is there, it is shown
(stage 1 of the list above).

**This is an option, not a requirement.** If you don't use Update All,
simply download the covers as described above via *System →
Covers & game data → "Download covers"* — the result is the same. And if you
have both, there is no conflict: your own artwork always wins, the
database only fills gaps.

The same folders also provide **year, genre, developer and player
count** (`gameinfo.tsv`) and, since Build 139, the **game
descriptions** (see section 8t).

### Adding artwork while the frontend runs (build 298)

The frontend remembers which covers do **not** exist — otherwise every
scroll step would search for the same missing files again, and that is
exactly what was reported as stuttering at games without a cover. So
that a cover added later still shows up, the frontend checks at a
standstill whether anything changed in the artwork folders, and only
then re-reads. At most every 30 seconds, never while you hold a button.

In practice: **copy the cover in, hands off the pad, a few seconds
later it is there.**

**One limit belongs with that:** what gets detected is a file being
*added, removed or renamed*. If an existing file is replaced in place
by a better one with the **same name**, the folder's modification time
does not change — then use *System → Games & cores → "Rescan game
list"* or restart.

### "Prepare thumbnails" — what it does and when it is worth it

Found under *System → Covers & game data → "Prepare thumbnails"*.

**In the background (since build 436).** The item first offers **"In
the background"**: the frontend stays usable, thumbnails are made at the
lowest priority on the second core, and while a game runs it pauses. At
the end the same message as before appears. Opening the item during the
run shows its progress and offers to stop; whatever is done stays.
**"Now, here"** is the previous way with a progress bar on both cores:
faster, but you wait. Loading covers in the background (section 6) is
followed by the thumbnails automatically.

**The problem it solves.** Covers are stored at original size, often
900×1200 pixels. On screen they appear in three much smaller boxes —
on HDMI 733×909 for the list, 342×456 for the gallery and 176×235 for
the grid. So every cover has to be scaled into *each* of those boxes
the first time you look at it, and that takes one to two seconds on the
MiSTer. That single moment is the brief stutter you notice when
browsing a new collection for the first time.

**What the menu item does.** It computes those thumbnails in advance
and stores them in a cache on the SD card. From then on they are
instant — including after a reboot, because the cache survives power
off.

**What it costs.** Time, once, and space on the card. With a large
collection it runs for a while; you can stop it with a key press at any
time and continue later, and whatever was already computed is kept. CRT
and HDMI have separate caches — if you use both, run it once per mode.

**HDMI and CRT in one go (since build 472).** With the Dragend OSD set to
"HDMI + CRT", both sizes are made together. Two processes share the
collection: one starts at the front, the other at the back. For each cover the
second one makes HDMI first and the CRT size from that, so the large original
is read only once. Any button and any running game pauses both.

**Do you have to?** No. Everything works without it; the frontend just
computes each thumbnail the moment you first look at that game. With a
small collection you will barely notice. With several thousand games
and a wish for smooth browsing, let it run once overnight.

**And the coverflow?** It needs every cover in **three** sizes
(centre, near and far neighbour). Together with the other four that
would be seven thumbnails per cover — with a large collection the run
would sit at the cache limit (150,000 files) and end up evicting what
it computed at the start. So the run includes the coverflow **only if
it is the configured view** (*System → Lists & main page → "Game list view"*)
**or has been used in a category since the last start** (since build
322 — before, only the default counted). If you never use it, it costs
no space. Independently of that, since build 319 the frontend prepares
the next twenty in all three sizes during every idle pause.

**Switching between CRT and HDMI – is everything kept? (since build
376)** Yes. Each mode has its own folder on the SD card
(`thumb_cache/sd` and `thumb_cache/hd`), and switching deletes nothing.
Two things could still make covers look as if they were redone, and
both are fixed:

- **The number of the USB drive.** If your covers are on a stick or a
  disk, MiSTer mounts them in order as `usb0`, `usb1` … – after a
  reboot the number can differ. The number no longer counts; what was
  already prepared is just renamed on first display, not recomputed.
- **The cache limit.** With the coverflow, each cover needs up to seven
  thumbnails; for a large collection that was more than the fixed
  150,000 files, and the oldest were deleted again. Now "Prepare
  thumbnails" counts beforehand how many your collection needs, and the
  limit grows with it (plus 15 % headroom, at most 600,000).

**Check thumbnails (since build 376).** *System → Covers & game data → "Check
thumbnails (per category)"* shows, for the current mode, how many
covers each category has and whether their thumbnails are already on
the card – green "all ready", red "… missing", grey "no covers". The
top lines show the number of stored files and the limit. **A** prepares
exactly what is missing, **B** goes back. It counts with the same boxes
as the preparation run; the result is also written to the log
(`MINIATUREN PRUEFEN`). Since build 483 games without a cover no longer
count here, nor when preparing, nor in the job for the PC.

**The job for PC/browser (since build 393):** after collecting the
covers, the frontend checks what is already in the cache – with its own
display ("Job: checking what is there already") and much faster than
before (the folder is read once instead of asking for every thumbnail).
Before, the picture seemed to stand still in this phase.

**Faster: let the browser compute them (since build 390).** The
*browser management* (section 13j) has a **Thumbnails** tab: *Create job
on the MiSTer*, then *Start* – a PC, tablet or phone computes the
missing thumbnails and stores them on the MiSTer. See 13j.

The cache can be cleared under *System → Covers & game data → Advanced → "Clear thumbnails"* — separately for CRT and HDMI.
**If you use both CRT and HDMI, run both lines** - without the `hd` run,
the frontend on HDMI simply upscales the small covers intended for the
tube (looks pixelated). With `hd`, both sizes exist side by side (`art/`
for CRT, `art_hd/` for HDMI), and the frontend automatically picks the
matching one - nothing has to be deleted/replaced.

**Also for Arcade** - runs along automatically, no separate option
needed. Finds all `_Arcade` folders, collects the MRA filenames (which
for MiSTer collections is usually already the game title) and loads
matching covers from `libretro-thumbnails/MAME`. Games without a database
match remain without a cover, as with the consoles, but end up in
`fehlend_ARCADE.txt`.

- Both scripts search your ROM folders (SD card and connected USB drives)
  and fetch matching data automatically from thumbnails.libretro.com or
  the libretro-database (each with a GitHub mirror as fallback)
- Runs with several parallel downloads instead of one after another -
  makes a noticeable difference with large collections
- Name matching: exact -> without region tags -> similarity search,
  preferred in this order: USA > World > Europe > Japan > Germany
- Can be aborted at any time with Ctrl+C, resumes exactly where it left
  off on the next start
- ROMs without a found cover end up in `fehlend_<System>.txt` in the
  respective `art` folder under `/media/fat/frontend/`

Alternative for the PC (`PC-Tools/boxart_fetch.py`, needs `pip install
Pillow`, also with parallel downloads): query the same source from your
computer and upload the finished `.art` files via WinSCP. Useful for your
own image sources (e.g. emumovies.com) - for that, `PC-Tools/art_convert.py`
converts any PNG/JPG into the `.art` format:
```
python art_convert.py --images "my_images/SNES" --roms "D:\roms\SNES" --out "art_out\SNES" --profile sd
```

## 6b. Automatic list cleanup + curated list

The game scan cleans up automatically, without touching your own folder
structure:
- Goes arbitrarily deep - your own sorting like "1 TOP 100/subfolder/
  game.chd" is found completely.
- Known boot/test files (`boot.rom`, `mister-boot.*` etc.) are hidden.
- Beta/proto/demo/hack/bad-dump tags are filtered out.
- Multiple regions of the same game ("Game (USA)", "Game (Europe)") are
  merged into one entry - best region wins (USA > World > Europe >
  Japan > Germany). With complete No-Intro sets this can noticeably reduce the
  list size.
- **Japan-only ROMs are hidden entirely** (not just merged, but filtered
  out in general) - detects "(Japan)"/"[Japan]" and "(J)". Multi-region
  tags like "(Japan, USA)" are kept, since that version also covers
  USA/Europe. Applies uniformly to the frontend scan AND all three
  boxart/info tools.

Additionally optional in the System menu: **"Known games only (DB-matched
only)"** shows only games with a match in the libretro database - like
the XML database per system used to be in Hyperspin. If a system has no
metadata loaded at all, it is NOT filtered (no risk of an empty list).
Takes effect immediately, without a restart.

## 7. System background images — removed in Build 87

Up to Build 86 a dimmed console photo could be placed in
`/media/fat/frontend/bg/` per system. It showed up in two places: full
screen behind the game list, and small in the box art column as a
stand-in when a game had no cover of its own.

**Both were removed in Build 87**, for measured performance reasons:

- The full-screen background had to be recomposed on every category
  change - 8.3 MB at 1920x1080, row by row in Python - and up to four of
  those full-screen buffers were kept in memory, about 33 MB at 1080p.
- The small stand-in in the box art column was the single most expensive
  operation in the whole frontend at 200-700 ms per scaling, and no
  prewarmer covered it. Anyone with many games without their own cover -
  and every folder counts as one - paid that repeatedly while browsing.

Since build 444 a missing cover shows the picture of an old game box
with the name of the game, and folders show a folder in the same style
(see section 7a). The
`/media/fat/frontend/bg/` folder is no longer read and can be deleted;
the "System backgrounds" menu entry is gone accordingly.

## 7a. The picture for games without a cover and for folders

If a game has no cover, list, grid, gallery and coverflow show an old
game box with the name in the light field (in the list "no box art
available", as the name is right below it). Folders get a folder in the
same style. If a folder has a cover of its own, that one wins.

- There are two files for all games: `ERSATZ_BOX.jpg` and
  `ERSATZ_ORDNER.jpg` in `/media/fat/frontend/sysart/`. If you want your
  own pictures, replace them (same name, same proportions: 800×1127 and
  800×932) – an update does not overwrite them. The light field has to
  be in the same place, that is where Dragend writes.
- For everything else the game still counts as "without a cover": the
  cover download looks for it, and the attract mode can leave it out.
- If the files are missing, "no artwork" appears as before.

## 7b. System art box in the category menu

In the main category menu (page 1), an art box appears to the right of
the list with the logo/cover of the currently highlighted system -
changes live as you page up/down through the categories.

**Already included in the build** (located in `frontend/sysart/`, no
longer needs to be created yourself): **all 48 systems** have a
real logo. Build 79 moved the logos that had been sitting in
`frontend/sysart/_weitere_systeme_noch_nicht_unterstuetzt/` into place
(Atari 5200/7800, Jaguar, ColecoVision, CD-i, Sega 32X, Super Game Boy,
TurboGrafx-CD), and Build 80 added 3DO, Atari 2600, Atari Lynx, Famicom
Disk System, Gamate, Intellivision, Neo Geo CD, Vectrex and WonderSwan.

The remaining 15 show the subtle placeholder; which ones they are and
what format new artwork needs is documented in
`docs/LOGOS_NACHLIEFERN.md` (German).

Create your own/additional images - since Build 80 there is a dedicated
tool for this (`art_convert.py` is for boxart and scales to the small
target boxes, which does not fit here):
```
python PC-Tools/sysart_convert.py console_logo.png frontend/sysart/SMS.art
```
Add `--fluten` if the logo sits on a solid black or white background,
and `--aufhellen` on top of that for black lettering (it would be
invisible on the dark card otherwise).
Copy the file to `/media/fat/frontend/sysart/<systemkey>.art` (e.g.
`sysart/SMS.art`, `sysart/NES.art`). Without a matching file, a subtle
placeholder appears instead of an error - so it can be filled in over
time.

## 8. Setting up CRT screens (15 kHz)

For the menu/frontend on a 15 kHz tube display, this block at the end of
`/media/fat/MiSTer.ini` does the job (it is managed automatically via
System -> "Menu video: HDMI -> switch to CRT" in the frontend, so it
normally does not have to be entered by hand):
```ini
[Menu]
vga_scaler=1
fb_terminal=1
video_mode=320,8,32,24,240,4,3,16,6048
```
The scaler can only do one mode at a time - the menu is therefore visible
either on the CRT or on HDMI (games themselves still run on both outputs
simultaneously, independent of the menu).

**Safety net against "no signal":** If you switch from HDMI to CRT via
System -> Picture & CRT while no CRT is actually connected, the
TV/monitor stays black after the automatic reboot - and since real CRT
detection isn't technically possible on the MiSTer, you'd be locked out
without physical access to the hardware. That's why the frontend shows a
clear notice with a countdown right after switching. If not a single
real input (key/pad) arrives within 20 seconds - e.g. because no CRT is
actually connected and the screen simply stays blank - the frontend
automatically switches back to HDMI and reboots on its own. A single
input within those 20 seconds permanently confirms CRT mode instead; the
notice disappears and nothing gets reset.

## 8c. Recently played, loading progress

Active automatically, no setup needed:
- **"Recently played"**: a new category at the very top of the main menu
  as soon as you've launched your first game - up to 100 entries, newest
  first. Appears only after the first game launch.
- **Loading progress**: shows a progress bar if the game list actually
  has to be re-read from disk. On a normal, fast cache hit, none of this
  appears.
- Before an actual scan, the frontend waits briefly (up to 4 seconds) in
  case USB drives are only just mounting after a cold start - prevents a
  scan started too early from mistakenly finding fewer games.
- **Startup now reads the list during a wait (build 303).** Right
  after starting, the frontend switches to its own screen via F9 and
  then has to give the MiSTer a short deadline. Measured, that was
  465 ms in which simply nothing happened — while right afterwards
  reading the game list was the single largest item of the whole
  startup at 538 ms. Reading now runs during that deadline. **Only the
  fast case**: if the list is unchanged, it comes from the cache. If a
  real rescan is needed, or a USB drive is not mounted yet, the
  frontend does everything as before, with progress bar and waiting —
  that belongs on screen, not in a background thread.

## 8b. Visual refinements

Active automatically, no setup needed:
- **Per-system accent color**: highlight, boxart frame and art-box frame
  take on a color matching the current system (NES red, Sega blue, SNES
  purple, etc.).
- **Pulsing highlight**: a subtle, deliberately slow brightening/dimming
  of the selection. With *System → Appearance → Selection glow* set to
  OFF you get a calm, dark bar with a line in the system colour, in the
  game lists too (since build 500).
- **Glow effect** around the highlight, **drop shadow** under the boxart
  cover — since build 299 a **soft gradient** instead of a flat area
  with a hard edge (see below).
- **Equalizer bars** next to the now-playing display while music is
  playing (purely animated, not a real volume measurement).

### The soft shadow (build 299)

It arrived together with a speed change, and that is no coincidence: the
card under the cover was rebuilt from 47 rectangles on **every** scroll
step, even though it always looks the same. It is now **pre-computed
once per size** and only copied afterwards.

And *because* it is built only once, the shadow can be a real gradient:
a gradient costs nothing more than a flat area in the scroll path.
Before, it would have been unthinkable — it would have multiplied those
47 rectangles. **Design and speed were the same work here.**

Nothing to configure, nothing to switch off. Without `libdragend` (or
with the C part disabled) the old path with the hard edge takes over
automatically — the image is then the one from build 298.

If that's too busy for you: the pulsing highlight and the equalizer bars
can each be turned off individually via System -> Appearance and Music & sound (handy
e.g. for testing whether that helps HDMI scrolling). The glow effect and
drop shadow stay code-only for now - let me know if you'd like a menu
switch for those too.

## 8d. Attract mode / screensaver

After 90 seconds without input (adjustable under *System -> Attract & random
-> "Attract starts after"*, from 30 seconds to 15 minutes), a random game automatically appears
full-screen with cover, title and system name - then changes every 6
seconds (avoiding repeats as long as more than one game is present). Any
key exits attract mode immediately and takes you back exactly to where
you were before - the key itself doesn't trigger anything additional.

Handy for demos/streams: if the menu runs in the background for a while,
it shows a kind of slideshow of your own collection by itself.

Can be turned on/off via the System menu (default: on). Only actual game
systems are affected (Recently played/Scripts/System are left out).

**Since build 334 only games with a cover.** The attract mode only shows
games that have a cover — by the same rule as the picture itself: on
HDMI (720 lines and up) only a cover in `art_hd/` counts, on a CRT one in
`art/` or `art_hd/`. If none is found, the attract mode does not start.
Only the games it draws are checked, not the whole collection (since
build 335 — in build 334 that cost 15 seconds at every start).

**Since build 335 you can use it:** in attract mode **OK** starts the
game shown (with the same core question as the random start),
**Left/Right** switches the system (systems without a single cover are
skipped). Any other button just wakes it up as before.

**Since build 419 with gameplay too.** Under *System → Attract & random →
"Attract shows"* you choose:

| Setting | What happens |
|---|---|
| **covers only** (default) | as before: a different cover every 6 seconds |
| **covers + gameplay** | 30 seconds of covers, then the game shown runs (or another one if this one can't), then covers again … |
| **gameplay only** | one game after the other, with the cover briefly in between |

How long a game runs is set right below: *"Gameplay per game"*,
30 seconds to 3 minutes (default: 1 minute; the item only appears when
gameplay is chosen). Good to know:

- **Gameplay mostly means the game's own demo.** Without input a game
  first shows its title screen and often its own demo after 20–60
  seconds. Arcade does this quickly, console games vary a lot. Below 45
  seconds you often only see title screens.
- **Only what starts without questions is played:** arcade (an `.mra`
  whose core and ZIP files are present) and cartridge consoles – NES, SNES
  (SMW hacks too), Mega Drive, Master System, Game Gear, SG-1000, 32X,
  PC Engine, Game Boy, Game Boy Color, GBA, Atari 2600/7800, WonderSwan.
  CD systems, computers and systems that need a BIOS stay with the covers.
- **Any button ends** the attract mode – also while a game runs (through
  the button state, which works while MiSTer has the pads). The button
  briefly reaches the game too; afterwards you are back in the frontend
  where you were.
- **Every switch costs a few seconds of black screen** while the core
  loads; some TVs briefly show "no signal". Sound comes from the game
  meanwhile.
- **Nothing is recorded:** no play time, no diary, no achievements, no
  Town, no "How was it?", nothing under "Recently played".
- **Save games stay as they were.** Before the start Dragend notes the
  folder `/media/fat/saves` and backs up the game's save (in memory).
  Afterwards whatever is new is removed again and a changed save is
  written back. Since build 423 the same applies to `/media/usbN/saves`
  if "Storage: USB" is chosen in the OSD.
- If a game fails to start three times in a row, the attract mode stays
  with the covers for this round.

**Since build 421: which systems.** Under *System → Attract & random → "Attract systems"* you turn each system on or off – for example only SNES
and NES. This applies to covers and gameplay alike; arcade is in the list
too (arcade games only run as gameplay). Controls as with Random Pick:
up/down selects, A or left/right toggles, at the top "All systems
on/off", B saves. If none is chosen, the attract mode shows all again –
including systems added later. If none of the chosen systems has a cover
(e.g. arcade only) and gameplay is set, the attract mode starts right
away with a game.

**Controller test (since build 335).** Under *System → Input & language
→ "Controller test"* the frontend shows, per device, the buttons pressed
right now — several at once too, e.g. Start+Select+L+R — with what the
frontend makes of them (e.g. "A (ok)"), and the direction of D-pad and
stick. Back: hold a button for two seconds or press Esc.

## 8e. Favorites

Your own, deliberately curated selection - independent of "Recently
played" (which fills up automatically; favorites only through you). F8
(keyboard) or **L2** (gamepad) toggles the favorite status of the
currently highlighted game - works only on actual game entries, not on
folders, scripts or cores. Favorited games show a small "*" before the
name.

**Since build 488 in Arcade too**, with L2, F8 and in the context menu on
X. An arcade game is recognised by its file: the star also applies to its
copies in other folders, but not to a console game of the same name. If a
game has several versions, the marked one is then shown in the list. Older
builds do not show these favorites, but they do not lose them either.

**Since build 294, R2 is no longer the same switch.** Before, L2 and R2
did exactly the same thing; R2 now switches the picture kind (section
8e-2). The favorite stays on L2 and on F8.

L2 works regardless of whether your pad sends it as a dedicated
button or as an analog trigger (common on many Xbox-style controllers) -
both are recognized. L1/R1 remain responsible for paging, but can be
remapped just like any other button via the assistant (section 10).

## 8e-2. Three picture kinds: cover, screenshot, title screen

MiSTer's `update_all` offers not only covers under *Settings → Extra
Content → Game Artwork DBs*, but **Screenshots** and **Title Screens**
too. If you have downloaded them, they live under
`/media/fat/docs/<system>/Screenshots` and `.../Titles`. Since build 498 Dragend PC can
get them too, for a system or a single game (section 13k).

For the highlighted game, **R2** cycles through those pictures - and
only through the ones that actually exist for that game. If there is
only one, the frontend says so and changes nothing.

A small note then appears in the bottom left of the cover, such as
`R2 1/3` - the first number is the picture currently shown, the second
how many there are. **The note only appears when there is really
something to switch**; for games with a single picture the corner
stays empty.

Two things about this are deliberate:

- **A screenshot never ends up in place of a cover on its own.** The
  default is always the cover; the other pictures appear only when you
  press R2.
- **The switch does not survive a restart.** It is a way of looking,
  not a setting - what you press by accident should not permanently
  replace the packaging.

Your own artwork keeps priority everywhere: the order remains your own
`art/` folder → `gamelist.xml` → external database. The two new
picture kinds come exclusively from the external database - that is
where they live.

Appears as its own "Favorites" category directly after "Recently played"
and disappears again automatically once no favorites remain.

## 8f. Clock synchronization

MiSTer has no battery-backed real-time clock - the system clock starts
near zero on every reboot. The frontend therefore fetches the current
time itself via the internet (SNTP), right at the start - provided a
network is present. Without a network, nothing is attempted; with a
network but no answer from the time server, the attempt aborts by itself
after a short time.

**Time zone:** The time server always delivers UTC - since MiSTer has no
time-zone database of its own, the offset to your local time has to be
set manually once. In the System menu: "Time zone: UTC±X -> next" cycles
in 0.5-hour steps (e.g. UTC+2 for German summer time, UTC+1 for winter
time). After switching, the clock is re-synchronized immediately, no
restart needed (provided a network is present at that moment). Without a
setting: UTC.

**Since build 431:** if you gave your MiSTer a time zone of its own (file
`/media/fat/linux/timezone`), that one applies. Dragend then sets the
clock in UTC and Linux works out local time, summer and winter time
included. The menu then shows e.g. "Time zone: UTC+1 (MiSTer)", and
Dragend's own offset plays no part. Before, both were added up and the
clock jumped back an hour shortly after start. Dragend now also copes
with such jumps itself: background tasks no longer wait on the wall
clock, and the log notes a jump as `UHR-SPRUNG:`.

## 8f-1. ROM folders with another name or in another place (since build 437)

The frontend looks for ROMs in the usual folders per system –
`games/SNES`, `games/MegaDrive`, `games/PSX` and so on – on the card,
the USB drives and the network drive. If a folder has another name
("Super Nintendo", "SFC", "Sega Genesis") or sits elsewhere (e.g.
`/media/usb0/ROMs/snes` or `/media/fat/Retro/Nintendo/SNES`),
**System → Games & cores → "Find ROM folders"** finds it:

- recognised **by its name** (case, spaces and dashes do not matter) or
  **by the files** in it (at least three with an extension only one
  system has, such as `.sfc` or `.gba`);
- up to three levels deep, on all drives and on the card;
- **each find is confirmed one by one** ("Use it", "Use this and all
  others", "Skip", "Stop asking");
- folders you accept are remembered in
  `/media/fat/frontend/rom_orte.json`, then the list is read again. The
  games appear in the right category and start like all others.
  **Nothing is moved or renamed.**
- If a USB drive gets another number after a restart (`usb0` → `usb1`),
  the same folder is found there.
- Opening the item again lets you search again or forget all saved
  folders.

The search also runs at the end of the setup assistant (it only asks if
it finds something).

## 8f-2. ROMs on a NAS/network drive

If your ROMs are on a network drive via CIFS/SMB or NFS instead of on an
SD card/USB, it can happen at boot that our scan starts before the
connection is really up - the then-empty or incomplete game list would
even be cached permanently.

For that there is the System-menu option **"Wait for NAS/network at
startup"** (default OFF). When enabled, the frontend first waits at
startup for a network connection and for the contents of the ROM folders
to stop changing before it scans. For SD card/USB (most users) just leave
the option off - there it would only cause unnecessary delay.

**The first scan over the NAS (since build 341).** Over the network every
access costs a round trip to the NAS. The frontend therefore scans several
systems at once (six once a network share is mounted, otherwise two) and
remembers the table of contents of every zip: a zip is opened only once
and then only again when it has changed. The log (`/tmp/frontend.log`) has
one line per system, `Einlesen: <system> - N Eintraege, X ms`, which shows
where the time goes.

**Empty image folders are remembered (Build 347).** For the third-party
cover database Dragend also looks next to the ROMs – on a USB disk,
asking for an `Artwork` folder that does not exist there cost up to 0.4
seconds (Bench 26), because the whole ROM folder has to be read for it.
Dragend now remembers missing or image-less folders in
`/media/fat/frontend/art_leer.json` and does not ask again at the next
start. If the folder above changes, it asks again. Because Windows does
not record that change on FAT drives, Dragend checks once more in the
background about 20 seconds after start; new images then show up by
themselves. `Rescan game list` forgets all of these notes.

## 8g. Themes/color schemes

In the System menu: "Color scheme" cycles through the color schemes - Dark
(default), Light, Retro Green and since build 491 Midnight Blue, Cinema,
Neon, Paper and Amber. The per-system accent
colors are deliberately left unchanged; only background/text/panel
change.

## 8h. Navigation sound effects

In the System menu: "Navigation sound effects" turns short click tones on
or off when moving/confirming/going back (default: ON). The tones are
generated on the first start (no downloads needed) and run alongside the
background music.

**Volume without stutter (since build 420).** The volume is baked into
the tones themselves (the player has no volume control). Up to build 419
every press on *Music & sound → Volume* deleted all tones and
recalculated them sample by sample – seconds on the MiSTer, during which
the frontend briefly hung. Now they are calculated once per start and
afterwards only rescaled; from the second press on that takes a few
milliseconds, and no tone is ever missing meanwhile.

## 8h-2. Random Pick: the draw with sound (Build 246)

*Random Pick — draw a game* can take its time instead of answering at
once. Under *Attract & random*: **Draw suspense** — off, or 1 to 5 seconds.

While it draws, the titles run past like a wheel and a sound plays with
them; the covers of the candidates are shown. Any key cancels, and
cancelling **before** the draw has finished does not pick anything.

**Since build 418** the three game lines have the same font size in every
draw (large enough for 44 characters – one step larger than the other
text on HDMI, normal on a CRT); a longer title is shortened with "~", the
system stays. Before, the size followed the longest of the three lines
and jumped from draw to draw. The screen also opens faster: only the
drawn games are checked against the played list, no longer the whole
collection before the first picture.

Set to *off*, nothing happens and no sound plays. If you hear nothing,
this probe says in plain words where the chain breaks (folder, file,
player, settings, sound card in use) and plays once at the end:

```
python3 /media/fat/frontend/sound_probe.py
```

---

### Which systems it draws from (Build 354)

In the System menu under *Attract & random*, right above the draw suspense:
**"Random Pick systems: all"**. It lists every system that has games,
with their number – **A** or **Left/Right** switches one on or off, at
the top there are "All systems on" and "All systems off", **B** saves.
At the bottom you see how many games are then in the pot.

If you only want SNES, Mega Drive, NES and Game Boy, switch everything
off first and then those four on. What is **on** is remembered – a
system added later is not automatically included. "All systems on", on
the other hand, really means all, including future ones. If none is on
when saving, Random Pick draws from all systems again; an empty pot
would be a dead end. Saved in `/media/fat/frontend/zufallszock_systeme.json`.

Only Random Pick follows this – attract mode, random start (F11) and
collections still draw from everything.

**Since build 457** nothing is covered at the bottom on a CRT: the two-line
hint no longer hides "Back". On the start page of the chosen game a long
title wraps, and the cover ends above the hint.

## 8h-3. Arranging the main page yourself (Build 250)

System menu, under *Lists & main page*: **"Order and hide categories"**.

You get a list of all categories in their current order:

| Key | What it does |
|---|---|
| Up/Down | move the selection |
| Left/Right | **show or hide** a category |
| Enter | **pick up** an entry — Up/Down then moves it, Enter puts it down |
| Back / ESC | save and return |

The picked-up entry reads `= Name =` in its row, so you can watch it
travel. The number on the left says how far you have come without
counting.

**"System" is not in the list, and that is deliberate.** It always stays
visible and always last. Anyone who could hide it or move it up would
lose access to the settings — and deleting the file by hand needs SSH.
A hand-edited `/media/fat/frontend/hauptseite.json` cannot hide it
either.

**On a new card**, Arcade and Collections come before the consoles since
build 489. If you have used Dragend before, your order does not change.

**A newly added category stays visible.** Add a system or remember a
filter and it appears at the end (before "System"), ready to be moved —
it does not vanish just because the saved order does not know it yet.

Hidden is not deleted: the category stays in the editor's list, only in
grey, and one press of Left/Right brings it back.

---

## 8h-3b. The category "Hybrid & Ports" (Build 483)

With a hybrid the game runs on the MiSTer's ARM processor, while a core in the FPGA
puts out picture and sound. Since build 483 these games are together in *Hybrid &
Ports*. The category used to be called *Custom Cores*. What you had set for it
(position, hidden, remembered filters) still applies.

| Folder on the card | What shows up |
|---|---|
| `_Custom Cores` | everything, as before |
| `_Pinedra Collection` | everything, one shortcut per game |
| `_Other` | only known hybrids: Quake, Duke Nukem 3D, Blood, Diablo, Sonic Mania, Maldita Castilla, Solarus, Street Fighter III (3S-ARM), PICO-8, OpenBOR |

Dragend only shows what is on the card. Installing and updating stays with update_all,
and you need the game data yourself. If a game is there both on its own and from
Pinedra, you see both, the second one with "- Pinedra" added. There are no covers of
their own here yet.

Did the badge still say "Custom Cores" after the update? Since build 485 Dragend replaces
it on the first start. Your own picture under `sysart/CUSTOM_CORES.art` stays.

## 8h-3c. Nintendo DS (Build 496)

The category appears as soon as the core and games are there:

| What | Where it goes |
|---|---|
| the core `NDS_<date>.rbf` ([MiSTer-devel/NDS_MiSTer](https://github.com/MiSTer-devel/NDS_MiSTer)) | `_Console` |
| the games, file type `.nds` | `games/NDS`, on the card or on USB |
| `boot2.rom` (a font for some DSi games) and `boot1.vhd` (the DS's own settings), both optional | `games/NDS` |

You do not need a BIOS, the core brings a free one. It needs a 32 MB SDRAM module, 64 MB
for DSi games. Games up to 466 MB load directly, full 512 MB files take about five minutes
according to the core's own guide.

- **Two screens:** you choose their layout in the core's OSD under *Display Options*.
  *Single* is meant for a CRT, *HDMI+Analog* shows one on each output
  (with Direct Video off).
- **Touching:** the right stick or a mouse moves the pointer, the *Touch* button or a mouse
  button touches.
- **Covers and game info** come with *Download covers* and *Download game info*.
- **Achievements** are not available yet, as there is no core with RetroAchievements.
- ***Continue where you left off*** works since build 497 (section 8r-2), with the official
  core from `NDS_20270101.rbf` on. The older NDS4MiSTer has only one slot, so nothing is
  remembered there.

## 8h-4. Remembered filters with a name of your own (Build 250)

Since Build 143 a filter condition can be remembered as a category of
its own — the name was built from the condition automatically ("SNES /
Platform / 1990-1994"). **That stays exactly as it was**, one keypress.

New is a second line below it: **"…or remember with your own name"**,
and for a category you already have, **"Rename this category"**. You get
the letter picker from the search — the same one that works on a CRT and
on HDMI. The automatic name is pre-filled, so renaming means correcting
rather than typing from scratch.

**Played / never played (build 412).** The filter has a fifth line:
**Played** with *played* or *never played*. It means: started at least
once – Dragend knows that from its own play time. Only what occurs in the
list is offered. Remembered as a category ("SNES / never played") it is
**rebuilt after every game**: the game you just played drops out, a
category that became empty disappears and comes back once there is
something in it again. Arcade games (.mra) are not filtered, as before.

---

## 8h-5. Core updates: what's new (Build 250)

`update_all` can be started from the system menu (since Build 213).
Afterwards there used to be nothing to see — the script writes hundreds
of lines to the console, and if you were not watching you had no idea
whether anything had happened.

Now the frontend looks at which `.rbf` files are in `_Console`,
`_Computer`, `_Other`, `_Utility` and `_Arcade` **before** the run, and
again **afterwards**. The difference appears at once, in three groups:

- **New** — this core was not there before
- **Updated** — the core was there, with a different build
- **Gone** — `update_all` removed it

The third case is not theoretical: `update_all` clears old cores away,
and a core that disappeared is exactly what you want to know when a game
stops starting. If nothing changed, the frontend says that too. The
report stays reachable as **"Core updates: what's new (N)"**; if there is
no report, the entry does not appear at all.

**No log of `update_all` is parsed.** What is compared is the card with
itself — an observation of our own filesystem, which stays correct
whatever version of `update_all` you have and whatever it does
internally. A network query "are there updates?" is still deliberately
**absent**: that would mean rebuilding the MiSTer downloader's databases,
a second source of truth for the most important files on the card.

---

## 8h-6. NFC tags via Zaparoo (Build 251)

[Zaparoo](https://zaparoo.org) (formerly TapTo) is a **separate
project**, not part of Dragend: it reads NFC tags on the MiSTer and
starts whatever game is written on them. Put the card down, the game
runs.

The system menu entry under *Games & cores → Advanced* names the state — **not
installed**, **service not registered**, **not running** or **running** —
so you do not have to go in to find out whether it is ready.

Inside:

- **Enter launches the Zaparoo script.** On first start it registers
  itself as a service. It is launched the same way as `update_all` — no
  separate launch path is built.
- **Your recently played games** are listed, and for the selected one
  the frontend shows the single line you write onto a tag with the
  Zaparoo app:

  ```
  **launch:/media/fat/games/SNES/Super Mario World.sfc
  ```

  It is wrapped, not truncated — half a path would be worthless.

**Why "recently played" and not a game browser:** you make a tag for a
game you have just played. A second path through the whole game list
would be redundant, and an extra key in the list would be one more thing
to remember.

**Nothing is written into Zaparoo's own folder.** `/media/fat/zaparoo`
holds another program's configuration and mappings — the same stance as
with the foreign artwork database under `/media/fat/docs` and MiSTer's
favourites file: we read, we do not write. On top of that, Zaparoo has to
be restarted for a change to those files to take effect, so we could
write something that only applies later, and you would be left unsure
whether it arrived. Tags are written with the phone app; all that was
missing there was the one line, and now it is here.

If you still have the old **TapTo** installed, it is recognised too.

---

## 8h-7. Re-reading only what changed (Build 251)

Plug in a USB stick while the frontend runs and it tells you. That
message is **no longer fleeting**: an extra entry appears in the system
menu, right above *"Rescan game list"* —

> **Re-read only what changed (USB: +usb0)**

The difference is large. *"Rescan game list"* reads **all** systems from
the card; with 30,000 games that is minutes. The new entry compares each
system's signature and takes everything unchanged from the cache — for
one plugged-in stick, seconds.

Both ways stay: one fast, one thorough. If something looks wrong and you
are unsure, keep using the full rescan.

The message also says **what** appeared: USB, network drive, card, or
storage in general.

**On physical CDs/DVDs:** the MiSTer has no optical drives. A USB drive
with a CD in it appears like any other USB volume, and a game CD for PSX
or Mega CD is an image (`.cue`/`.chd`) on the card anyway. So there is
nothing of its own to detect — what there is, is an honest statement of
what was added.

---

## 8h-8. Metadata from a `gamelist.xml` (since Build 188)

Not new, but it was only ever in the changelog. If you curate your ROM
folders with **Skraper** or a similar tool, there is a `gamelist.xml` in
EmulationStation format sitting there — with year, genre, player count,
manufacturer, description and often the cover as well. If it is there,
it is read. No tool, no download, no setting.

**The order of precedence, and it is deliberate:**

1. your own data (`/media/fat/frontend/meta/<SYSTEM>.json`)
2. the `gamelist.xml`
3. the foreign database under `/media/fat/docs`
4. **the base game's cover** (build 298, covers only — see the next
   section)

Filling happens **field by field**: a source only adds what the previous
one did not have, and never replaces. Same for covers — your own artwork
always comes first.

### Inheriting the base game's cover (build 298)

No artwork database has box art for "Brutal Mario". For *Super Mario
World* it does — and an SMW hack is Super Mario World, after all. A
system may therefore name a **base game**: if an entry finds no cover
on any of the three routes above, it gets the base game's.

Two systems ship with this:

| System | Base game |
|---|---|
| SMW Hacks | Super Mario World |
| SNES ALTTP Tracker | The Legend of Zelda – A Link to the Past |

**Your own mappings** go into `/media/fat/frontend/cover_basis.txt`,
one per line. The file is only ever read and **never created** — if you
do not have it, none of this happens:

```
# system key = game name
SONIC_HACKS = Sonic the Hedgehog
# Several candidates with "|", first hit wins. Useful because
# databases put the article sometimes first, sometimes last:
ZELDA_HACKS = Legend of Zelda, The | The Legend of Zelda
```

**What explicitly does not happen:** the original is not *guessed* from
the hack's name. Inheriting only happens in systems that have an entry,
so a normal SNES game without a cover **never** gets another game's
picture. An own cover always wins: drop in
`art_hd/SMW_HACKS/Brutal Mario.png` and the hack shows its own.

**As a side effect, scrolling there gets faster.** All hacks point at
the same cover path, and the thumbnail is computed per path — so once
for the whole folder instead of not at all. Before, every entry cost
three futile file accesses.

**To switch off:** *System → Covers & game data → "Cover from the base game"*, right below the foreign sources. Off means placeholders,
as before.

To switch it off: `touch /media/fat/frontend/gamelist_aus` — no update
needed.

---

## 8h-9. The ROM watch (Build 258)

**The problem:** you add or remove a ROM while the frontend is running
— over WinSCP or MiSTer Companion — and the frontend notices nothing
until you re-read the game list.

**Now it says so.** Since build 361 **Linux itself reports** (inotify)
as soon as a file in a ROM folder is added, finished, renamed or
deleted – right away, and at no cost while idle. On top of that the
frontend checks in its idle moment, whenever you are not pressing
anything, **every 4 seconds** (every 20 until build 360) – that is
needed for network shares: Linux does not report what a PC copies
onto the NAS. If something did, a message
appears, and the system menu under *Games & cores* then offers **"Rescan
only what changed (SNES)"** — the same entry the storage watch uses.

**And since build 296 it re-reads by itself.** Until then you had to
trigger the menu entry yourself. The reason it did not is below under
"Why it used not to be automatic"; half of it was over-cautious.

Re-reading only happens when it is safe — four conditions, each with
its own reason:

1. **Only once nothing is changing any more.** This is the important
   one and not the obvious one: copying over WinSCP or the network
   keeps changing the folder *while* it copies. Re-reading at once
   would mean reading a half-finished folder. Since build 361: **2
   seconds after the last change**, with no file left created but
   still open (WinSCP's `.filepart` files do not count, only the
   rename at the end). If only the periodic check saw the change
   (network share), one more check must confirm nothing else comes.
2. **Only with input quiet.** Hold a key or scroll, and nothing
   happens.
3. **On the main page and in the list** (since build 361; before only
   on the main page). Standing in the SNES list, the new ROM shows up
   there – and you stay **on the same game**, even if one was added
   before it. The same in an opened subfolder.
4. **Without losing your position.** The menu entry deliberately
   jumps back to the start — the automatic re-read remembers category,
   folder and game and finds them again. It shows no progress screen,
   only "… re-read" at the bottom.

**How fast:** new ROMs are in the list about **2–3 seconds** after the
copy ends (card, USB), on a network share about **6–10 seconds**. Only
the changed system is re-read.

**Switchable** in the system menu under *Games & cores → Advanced*:
**"Re-read changes automatically: ON/OFF"**. The entry only
appears while the watch itself is on.

### Why it used not to be automatic

The source said: *"With a large collection that takes seconds to
minutes, and in the middle of scrolling it would be a visible stall. It
is also a decision of the user and not of the program."*

The first part was over-cautious: it is **not** the whole collection
that gets re-read. Since build 248 the read compares a fingerprint per
system and takes everything unchanged from the cache — so it costs
exactly the one changed system, the same as the menu entry. The
"seconds to minutes" describe a full rescan, which is not what happens
here.

The second part stands — hence the switch.

**What it sees and what it does not.** The watch looks at

- **the top level of every system folder** — a ROM landing directly in
  `games/SNES/` is noticed;
- **the folder you are currently looking at** — even deep inside a
  collection;
- **everything below `games/SNES/ZELDA_MSU` and `games/SNES/SMW_HACKS`**
  (since build 487), however deep: new MSU games, randomizer seeds and
  hacks. At most 600 folders per system;
- **every folder that is newly created** (since build 487), on all systems.
  If you copy a game together with its folder, that folder is watched until
  everything is in it. On a network drive Linux does not report this, there
  it only applies to `ZELDA_MSU` and `SMW_HACKS`.

It does **not** look at every other subfolder. That is not an oversight: a
recursive check was built in v1.32 and removed again, because with a
large collection over USB every *start* took minutes before a picture
appeared at all. So a ROM landing in `games/SNES/Hacks/` while you are
elsewhere is noticed when you open that folder — or at the next full
read.

And what can never work: card out, edited on a PC, card back in. The
frontend is not running then. Exception since build 487: `ZELDA_MSU` and
`SMW_HACKS` are checked at the next start.

**What it costs:** inotify nothing. The periodic check one `getmtime()`
per system, so 34 calls with 34 systems — every 4 seconds, and only
while you are doing nothing (since build 363 for real: only after one
second without input, never while scrolling - before, it also ran
between two steps of a held key). Since build 373 it measures in a
background thread of its own: over USB or a NAS one check can take half
a second, and everything else stood still that long before - visible as
the Christmas snow pausing every few seconds. If
you want to avoid even that (a very slow USB drive, a network share
that spins down), switch it off under *Games & cores → Watch for ROM
changes*.

**Update All from the MiSTer OSD (since build 398).** If you start a
script from the MiSTer menu (*Scripts*, e.g. Update All), Dragend stays
out of the way until it is done: no picture, no folder scan, music off,
and the buttons belong to the script – even B or Esc don't bring Dragend
back meanwhile. Afterwards Dragend returns like after a game, and the ROM
watch reads in what the script brought. Before, Dragend could cut into
Update All (folder scan drawn over the Update All output, dialogs that
could not be dismissed). Services that keep running from *Scripts*
(e.g. Zaparoo) do not count.

## 8b-2. Portrait mode (TATE) — without a switch

Turn the screen (TATE, 90 degrees) and the **width** suddenly becomes the
tight side. The frontend notices this from the framebuffer's dimensions
and computes differently — there is no switch for it, because there is
no decision for you to make.

What changes:

- **Text width is measured against the width, not the height.** Without
  that rule only 23 characters per line would be left at 1080×1920 — a
  game title cut to a third. With it there are 38, and that is readable.
- **Grid tile size is computed, not hard-coded.** In portrait the tiles
  stand 1×2 instead of side by side.

Verified at 1080×1920, 720×1280, 480×640 and 240×320. That **landscape**
stays unchanged is not a claim: `regression_test.py` compares 18
combinations bit for bit, `diag_lightpath.py` another 34.

---

## 8g-2. Your own colour scheme: save and edit

**In the browser (build 412):** management (see 13j), **Colours** tab:
a colour picker and a `#rrggbb` field for each of the six colours, plus
*Monochrome*. *Start from* takes a scheme as the base (the built-in
ones, unlocked secret ones, your own). The **preview** follows every
change, and with too little contrast (under 3:1, e.g. text on
background) a warning shows below. *Save and switch on* shows it on the
TV right away, *Save only* stores it as "Custom". **Export** downloads
the scheme as `dragend_farbschema.json`, **Import** loads such a file
back into the form – to swap with friends. It is stored in the same file
as on the TV, `/media/fat/frontend/theme_eigen.json`.

Under *Appearance → Advanced* there are two more entries for the colour
scheme:

| Entry | Action | What it does |
|---|---|---|
| Save colours as your own scheme | `theme_eigen_speichern` | Takes the active scheme as a basis and makes one of your own from it |
| Edit your own colour scheme | `theme_eigen_bearbeiten` | Opens the editor |

In the editor you change the colours **while the frontend runs** and see
the effect immediately on a preview row — no editing files, no restart.
You can also choose whether the system colours are **blended towards the
accent** (a calmer overall picture) or whether every system keeps its own
colour. *Save and activate* stores it.

---

## 8g-3. Layout packages (since build 491)

*System → Appearance → Layout packages* sets the color scheme, the view of
the main page, the view of the game lists and the fine details in one go.
You try them on your real main page: **Left/Right** switches, **A** takes
the package, **B** puts everything back. Nothing is saved before that.

| Package | Colors | Main page | Game lists |
|---|---|---|---|
| Dragend Classic | Dark | list | list |
| Tile Wall | Midnight Blue | tile wall | grid |
| Cinema | Cinema | carousel | coverflow |
| Arcade Hall | Neon | tile wall | gallery |
| Magazine | Paper | dashboard | gallery |
| Handheld | Retro Green | grid | grid |
| Terminal | Amber | list | list, without fine details |

Tile wall, dashboard, carousel and coverflow exist on HDMI only. On a CRT
you get grid or gallery instead.

If you had set up your own look before, Dragend remembers it. It is then
first in the selection as **My own look**. A package never changes the
background picture, font, order or music. You can still change every part
on its own afterwards.

---

## 8v. MiSTer's own fonts

The frontend reads the `.pf` character sets from **`/media/fat/font`** —
the same ones MiSTer's OSD uses — and can draw in one of them.

- Entry *Font* (action `schrift`) under *Appearance*.
- Three choices: **own** (the frontend's built-in font), **like the
  MiSTer OSD** (whichever MiSTer is using) or a specific file.
- The picker shows a **sample line** (`0O 1lI 8B 5S Gg Qq 123 ABC abc`) —
  with pixel fonts those exact characters decide whether a font is usable.
- If the fonts sit in **subfolders**, you navigate into them; "all
  folders" shows them together.
- **Read, not modified.** Nothing is written into `/media/fat/font`; the
  choice is remembered in `/media/fat/frontend/schrift`.

---

## 8w. Shadow masks

MiSTer's own `.png` masks can be laid over the frontend's picture as a
grid — the same look the cores reproduce on a tube.

- Entry *Shadow mask* (action `masken`) under *Appearance → Advanced*.
- Read from **`/media/fat/Shadow_Masks`**, plus the **MiSTer presets**
  from `/media/fat/Presets` as an entry of their own ("MiSTer presets
  (recommendations)") — exactly the selection MiSTer itself recommends.
- **Four modes**: `1x`, `1x rotated`, `2x`, `2x rotated`. Rotated is for
  masks meant for portrait use, `2x` for high resolutions.
- *Effect: ON/OFF* disables the chosen mask without losing the choice.
- **Read, not modified.** Nothing is written into `Shadow_Masks` or
  `Presets`, and `MiSTer.ini` is only **read** for this.

---

## 8x. Your own background images

Your own images behind the list — not to be confused with the system
backgrounds from section 7, which have been gone since Build 87.

- Put images into **`/media/fat/frontend/backgrounds`** (PNG or JPEG).
- Entry *Background image* (action `hintergrund`) under
  *Appearance*: pick one, cycle through all of them, or *off*.
- The image is **dimmed and cropped** so the text on top stays readable;
  with several present they are cycled.
- **It costs nothing while drawing.** The background lives in the shadow
  buffer and is not recomputed while scrolling — measured, not assumed.
- **The selection bar** only reaches as far as the text when a
  background image is set (since build 374) – before, it spanned the
  whole list and covered much of the picture. Without an image it stays
  wide.
- **The picture shows through (since build 499).** There is no black box behind
  the text any more, it has a dark outline instead. Cards and panels are
  transparent and only dim the picture. Without a background image everything
  looks as before. To get the solid areas back, create the empty file
  `/media/fat/frontend/glas_aus` and restart Dragend.

---

## 8y. MiSTer's own favourites

Whatever you marked as a favourite in the **MiSTer OSD** sits inside your
favourites category: **one list, two sources.** Yours first, MiSTer's
after, duplicates only once.

The entries behave like any other game — box art, description, play
time, RetroAchievements, all of it works.

**Nothing is written into MiSTer's favourites file.** Remove a favourite
in the OSD and it is gone here too. Your own favourites (F8 / L2 / R2)
stay in the frontend's own file.

---

## 8z. Cores: choosing a build and updating

These entries are under *Games & cores* (`update_all` under *Start &
updates*, the RA core under *Advanced*):

| Entry | Action | What it does |
|---|---|---|
| Core overview | `core_uebersicht` | A **read-only page listing every** installed core: folder, name, build and age in days. **OK** switches the sorting (age / name / folder), left/right pages. Anything older than a year is highlighted. The date comes from the file name on **your** card — the page deliberately says **nothing** about what is available online |
| Choose the core per system | `cores` | If several builds of a core are on the card, you pick per system which one is launched — with left/right. "automatic" takes the newest. If the chosen file is missing because `update_all` cleared it away, the line says so and the choice falls back to automatic. **Since build 312 the page lists every system**, and the **filter button** (F6 / Select+L2) cycles *all*, *several builds* and *without core*. A gap reads "no core on the card"; systems with a RetroAchievements build are marked **[RA]** |
| Remember where you stopped: ON/OFF | `stelle_an` | **Since build 470**, under *Advanced*, ON by default. Remember the spot and a picture when you leave a game and continue there at the next start. See section 8r-2. |
| Games with own settings (N) | `eigen_liste` | **Since build 469**, under *Advanced*. The games you switched to own settings in the context menu. **OK** switches them off again. See section 8r-2. |
| NES/SNES via RA core: AUTO/OFF | `ra_umgehung` | **Since build 378, default OFF from build 385.** Starts the NES/SNES standard and netplay core via the RA core. Not needed since build 385 – the cause was the index in the launch file (section 13h) |
| Run update_all (cores and firmware) | `update_all` | Launches the **existing** script — nothing is reimplemented. The label names the last run ("23 days ago") so that "do I need this now?" can be answered without looking. If `update_all` is not installed, the line says that |

**A network query "are there core updates?" is deliberately absent.**
That would mean rebuilding the MiSTer downloader's databases, a second
source of truth for the most important files on the card.

What a run changed is then under *Core updates: what's new* — see
**section 8h-5**.

### The storage watch

Plug in a USB stick while the frontend runs, or add a network drive, and
the frontend says so and names the kind (USB / network drive / card).
**Nothing is re-read on its own** — with large collections that takes
minutes and stays your decision. Afterwards the entry *Re-read only what
changed* sits in the system menu until you use it; what it does exactly
is in **section 8h-7**.

---

## 8q. Autostart on/off

System menu, under *Start & updates*: **Autostart: ON/OFF**. On means the
frontend starts together with the MiSTer; off means it does not, and you
start it from the OSD under *Scripts*.

The switch takes effect from the next reboot, and it writes to
`/media/fat/linux/user-startup.sh`. If that file is not writable, the
frontend says so and leaves autostart unchanged rather than claiming
success.

---

**During shutdown** the MiSTer runs the same autostart file once more. Since
build 460 Dragend recognises this and does not start then.

## 8q-2. Start-up: away from the OSD sooner (Build 362)

When you switch on, MiSTer's own menu with the OSD comes first, then
Dragend takes over. **It cannot be skipped entirely:** MiSTer's main
program loads its menu and shows the OSD before Linux even reaches our
start script. In the menu the OSD only goes away after `osd_timeout`
(at least 5 seconds) or with F9 - and Dragend sends F9 itself as soon as
it runs. A custom `menu.rbf` could suppress the OSD, but every MiSTer
update would overwrite it and a crash would leave an empty screen; so no.

What Dragend does to keep that time short and make it look like Dragend
already:

- **The fast start.** `frontend.py` is more than 1.6 MB of source code.
  Until now Python compiled it again at every power-on - Python keeps no
  cache for a program started directly. Now `frontend_boot.sh` starts
  through `dragend_frontend.py`, which loads the compiled code from
  `__pycache__`. After an update it is compiled once (the installers do
  that in advance), after that it comes from the cache. A broken cache
  is rebuilt; if the fast start is missing, `frontend.py` starts
  directly as before.
- **The early F9 (Build 364).** Measured on the user's MiSTer after
  build 362: OSD 3.7 s - the F9 only came once the program was loaded
  and the constructor half done. Now the fast start sends it at once,
  before it loads `frontend.py`, and the start script waits only 0.5
  instead of 1 second after "menu ready". Until the first picture the
  cleared, black console is shown. Because F9 toggles, the constructor
  measures MiSTer's CPU load since the early F9: if MiSTer sleeps, it
  worked and there is no second one; if it still draws its OSD, F9 is
  pressed as before. At worst it is as before. Only at power-on
  (`frontend_boot.sh`), not when started from the scripts menu.
  **Build 365:** in build 364 the F9 came too early - the user's log
  said "sitzt nicht (MiSTer bei 103%)". MiSTer reports "menu ready"
  before it opens its input devices; an F9 before that presses a
  keyboard nobody reads yet. Now the fast start waits in its own thread
  until MiSTer has really opened the keyboard (visible in
  `/proc/<pid>/fd`) and only then presses - loading the program
  meanwhile. The log says after how many seconds MiSTer was ready
  ("fruehes F9 auf /dev/input/eventN ...") or why there was none.
  **Build 366:** that was still not enough - MiSTer had the keyboard open
  long before, the F9 arrived and still did not take (106 %). Now the
  fast start follows up itself: after every F9 it measures MiSTer's load
  in windows of 0.4 s; if two in a row are flat out, it presses again
  (at most four times). It presses on exactly the device the frontend
  uses too. The log lists every press and every measurement - showing
  from when on MiSTer accepts the F9.
  **Build 367:** measured on the user's MiSTer - first F9 0.23 s after
  the keyboard was opened not accepted, the second at 1.18 s was; OSD
  2.4 instead of 3.3 s. Now it measures in windows of 0.2 s (up to six
  presses) so the moment MiSTer starts accepting is hit sooner.
- **Measured, not guessed.** The start script notes when MiSTer's menu
  was ready; the frontend works out how long the OSD was visible. It is
  in the log (`STARTWEG: ...`) and in the bench under section A
  ("Startweg beim letzten Einschalten"). Only in `/tmp`, nothing on the
  card. Only the first start through the fast start after power-on is
  kept - since build 363 a bench (started directly) no longer overwrites
  it; in build 362 it did when it ran within the first two minutes.
- **MiSTer background: Dragend** (System -> Appearance -> Advanced). The
  picture behind MiSTer's OSD in Dragend style - almost black, the logo
  at the bottom right, where neither the OSD nor MiSTer's own logo sit.
  It writes `/media/fat/menu.png`, **but only if there is no
  `menu.png` or `menu.jpg` of your own.** Pictures in
  `/media/fat/wallpapers/` stay (a `menu.png` only takes precedence) and
  are back once you switch it off. Switching off deletes `menu.png` only
  if it is still exactly Dragend's picture (checksum). MiSTer loads its
  background at start-up - so you see it from the next power-on.
- **The boot logo at power-on** (since build 450): it is already there
  while Dragend loads, instead of a black screen. The intro after it is
  skipped, you go straight to the menu. Dragend creates the picture for it
  itself (`/media/fat/frontend/startbild.bin`) after a few quiet seconds in
  the menu – so it works from the **second** power-on. The same applies
  after changing the logo or the resolution. An animation of your own
  (`bootanim`) runs as before.
- **Less waiting for the menu** (since build 453): the update now compiles
  all parts of the program itself (up to half a minute) instead of leaving it
  to the first start after it. And Dragend notes in
  `/media/fat/frontend/startliste.txt` which logos the main page needs; at
  the next power-on they are read while MiSTer is still starting. You can
  delete the file at any time, it is created again.
- **Show first, check later** (since build 461): when starting, Dragend shows
  the remembered game list right away and asks the game folders in the
  background whether anything has changed. New games then turn up a moment
  later, once you pause briefly on the main page. This only applies when all
  drives are already there; if a USB drive or the NAS is still missing,
  Dragend waits for it as before.
- **The system menu comes after the first picture** (since build 465): when
  starting, Dragend shows the main page first. It puts together the contents
  of "System", including scripts and core folders, right after that. If it
  causes trouble, this empty file turns it off:
  `touch /media/fat/frontend/systemmenue_spaeter_aus`
- **MiSTer background: boot logo** (since build 372, third setting of
  the same item: MiSTer's own → Dragend → boot logo). At power-on MiSTer
  already shows **the selected boot logo** instead of a background:
  black, the logo large and centred – exactly the first full frame of
  our intro, in the frontend's resolution. When Dragend takes over after
  about two seconds the change is invisible; the intro no longer flickers
  in from black (the logo is already there), only the title appears.
  Change the boot logo or switch between CRT and HDMI and Dragend
  rebuilds the picture by itself. With **random** and **neutral** the
  picture stays black – which logo comes is only decided at start-up.
  It is only visible when MiSTer's background type is **"picture"**
  (cycle with **F1** in the MiSTer menu); if the OSD menu is open during
  that time it lies on top of the logo. An own `menu.png` stays, as
  above.

## 8q-3. Back from a game: the watch (Build 363)

Dragend returns with one injected F9. When you quit a game, MiSTer's main
program restarts and sets up its menu - if the F9 lands in the middle of
that, it is lost and you were stuck in the OSD. There was no way out on
your own: the frontend holds pad and keyboard, MiSTer does not see them.

Since build 363 a watch checks after every return (from a game, a script
or the OSD) whether the frontend's picture is really on top. The signal
is the same as at start-up and on exit: while MiSTer draws its OSD it runs
flat out, while our picture is on top it sleeps. If the OSD stays for two
seconds, it sends another F9 - at most three times, for 15 seconds at
most. A single load spike is not enough, because F9 toggles and would take
a visible picture away again. If you open the OSD yourself (F12), start a
game or a script, the watch stops at once. Every extra key is in the log
as `Rueckkehr-Wache: ...`.

## 8i. Playtime tracker

Fully automatic, without setting anything up: the frontend remembers per
game how long it was actually played (loading times and a failed launch
don't count). Visible in the info area next to boxart/player count/year/
genre, e.g. "Played: 2h 15min". Stored in `playtime.json` in the
`frontend` folder.

## 8j. Top 10 lists

In the System menu: "Top 10: most played" and "Top 10: most launched"
show a full-screen overview of the 10 games with the longest total
playtime or the most launches. Purely informational - any key returns to
the menu.

## 8j-2. Your own ratings, magazine style (Build 346)

Rate games like an old games magazine: **fun in percent** as the main
number, plus graphics, sound and so on if you like. Everything can be
**switched off** – and after an update it starts **off**.

**Switching it on:** System → Statistics & achievements → press
`Ratings: OFF` (everything else about ratings is in the *Rating settings*
folder there). A new installation asks once in the setup assistant.
While it is OFF, nothing of this shows: no question after playing, no
percentages in the list, no test archive, no "Rate..." menu entry, and
the ratings file is not even read. Ratings you gave are kept.

**After playing:** if you played for at least 5 minutes (adjustable: 5,
10 or 20) and the game has no rating yet, a slim bar appears at the
bottom: *How was it? Fun < 75% >*. Left/Right change it in steps of 5,
**A** saves, **B** means "later", **Select** opens the full rating box.
The bar goes away after 6 seconds without a key; any other key closes
it and then works as usual. The value is pre-filled from your play time
(85% from 10 hours, 80% from 3 hours or 10 starts, 75% from 1 hour or 5
starts, otherwise 70%) – one press of A confirms it.

**The rating box:** context menu (X on the pad, F1) → `Rate...`.
Up/Down picks the row, Left/Right changes it, Select empties a row, A
saves, B cancels. The categories depend on the device:

| Device | Categories |
|---|---|
| Console | Graphics, Sound, Controls |
| Computer (C64, Amiga, CPC, PC) | Graphics, Music, Sound effects |
| Arcade | Graphics, Sound, One more credit |

What the box looks like (Build 348): like a review box in a magazine –
a frame with a header band in the system's colour, the cover on the left
with the fun rating large in a coloured field below it, the values on
the right as **level meters made of segments** (red up to 49, yellow up
to 79, green from 80), and the stamp as a red stamp frame at the bottom
right. The selected row carries a band in the accent colour. On a CRT
(below 640 pixels wide) it stays compact: header band, rows with
segments, the stamp as text.

Plus difficulty (easy/medium/tough/unfair) and players (1, 1-2, 2 at
once). **Fun is not an average** but your overall verdict. To rate fun
only, set `Rating categories: fun only`. A game that already has a
rating shows `Delete rating` at the bottom.

**Stamps:** from 85% **DRAGEND HIT**, from 90% and more than 10 hours
of play **DRAGEND CLASSIC**, below 30% **LEMON**. Shown in the box, on
the game info page and in the message after saving; switch them off
with `Rating stamps`.

**Where the rating shows:** before the name in the list ("91% Turrican
II", switch off with `Rating in lists`) and on the game info page
(rating, single values, stamp).

**The test archive:** its own category on the main page as soon as there
is a rating – a folder "All hits" (85% and up, across all systems) and
one folder per system, each sorted by fun. Games start from there like from any list.

**Verdict (Build 347):** a row in the box with a sentence from a fixed
list – A must!, For fans, Best with two, Old but Gold, Pure nostalgia, Too
hard, Hands off. Shown on the game info page.

**Second opinion (Build 347):** like the second reviewer in a magazine.
With `Second opinion: ON` the box gets two rows: a second fun rating and
its verdict. The game info page shows both and the average. Default:
OFF.

**Then and now (Build 347):** every change of the fun rating is stored
with its date. If the value changed, the box shows "80% (22.11.2026) ->
92% (03.03.2027)" next to the system, the game info page shows "80% ->
92%".

**The monthly issue (Build 347):** System → Statistics & achievements →
`Read the monthly issue`. One page per month: game of the month, newly
tested, re-tested, hits, the lemon and your charts (the five best up to
the end of that month). Left/Right moves between issues, B goes back.
Switch it off with `Monthly issue: ON/OFF`.

**CSV export (Build 347):** `Save test archive (CSV)` writes
`/media/fat/frontend/bewertungen.csv` – semicolon separated, UTF-8 with
BOM so Excel shows accented characters correctly. One row per game:
system, game, all percentages, difficulty, players, verdict, second
opinion, stamp, date, first rating, play time in hours.

**The file:** `/media/fat/frontend/bewertungen.json`, one entry per game
(system and name), with date and earlier values. It is written via a
temporary file; a damaged file is moved aside as
`bewertungen.json.kaputt` instead of being overwritten.

## 8j-3. Magazine reviews from kultboy.com (Build 350)

View the reviews of a game from old German games magazines – magazine,
issue, rating and the **scanned magazine page** – straight from
[kultboy.com](https://www.kultboy.com).

**Switching it on:** System → Covers & game data → press
`Magazine reviews (Kultboy): OFF`. Default is OFF. The MiSTer
needs an internet connection.

**How it works:** open the context menu in the game list (X on the pad,
F1) → `Magazine reviews (Kultboy)`.

1. Dragend searches Kultboy for the game (name without bracketed
   extras, first with the system). If the match is not unique you pick
   once from a list – after that Dragend remembers the number of the
   Kultboy page and does not search for this game again.
2. The list of reviews appears, those for your system first:
   `Amiga Joker 3/91  89%  Amiga`. If one review covers several systems,
   the rating of yours is shown.
3. A review opens the magazine page. **A** zooms (fitted, 1:1, double),
   the **D-pad** moves, **L/R** on the pad or **Select** turn pages,
   **B** goes back. L/R turn pages even when zoomed in; on the keyboard
   the arrow keys move, like the D-pad.

**Reviews over several magazine pages (since build 376).** Some reviews
span two or more pages – Mario Kart 64 in Man!ac 7/97, for example.
Kultboy shows each page at its own address ("Seiten: 1 2"); the
frontend now fetches all of them and shows them one after the other
("Page 1/2"). If a further page fails, the others stay visible.

While something loads, a screen of its own is shown; **B** cancels. No
network, no answer (after 8 seconds) or no review found: a message, the
frontend never hangs.

**Nothing is stored** except the link game → Kultboy page
(`/media/fat/frontend/kultboy_zuordnung.json`, numbers only). Lists and
pages are kept in memory only and are gone when you leave.

**Note:** the owner of kultboy.com agrees to Dragend showing the reviews.
Since build 447 Dragend identifies itself there by its own name and only
fetches at the press of a button. The switch is OFF by default. If it says
"Kultboy refuses the request", the site's protection does not let Dragend
through (yet); the reason is in the log.


## 8j-4. The time machine (Build 351, reworked in Build 353)

Pick a year – and Dragend shows the games of your collection that came
out in exactly that year, plus your ratings from back then.

**How it works:** on the main page open the `Time machine` category →
`Start a time trip ...`. The year wheel appears:

| Button | Effect |
|---|---|
| Left / Right | previous / next year with games |
| Up / Down | ten years forward / back (then the nearest year with games) |
| A | travel |
| B | cancel |

The wheel skips years without a single game. Below the number you see
how many games from that year there are, plus the range of your
collection. The wheel starts at the year with the most games, from the
second trip on at the last destination.

**While travelling** the category is called `Time machine · 1991` and
shows **only games from 1991**:

- `Back to the present` and `Another year ...` at the very top,
- `All games from 1991` – all systems together, by name,
- `Your ratings` – your rated games from that year, best first (only
  with ratings switched on, see 8j-2),
- one folder per system with its games from that year.

The games in there are the real entries – launching, context menu,
favourites all work as usual.

**The travel effect (Build 352, since Build 353 as long as the sound):**
when you press A there is a flash, a vortex spins, the year counts down
to the destination, another flash – with a time travel sound, and the
music is turned down meanwhile. It takes a good six seconds; **any
button skips** the rest and stops the sound. The smooth vortex is
computed by the C module (`libdragend.so` version 9 or later); without
the C module Dragend shows a tunnel of coloured rings instead. Switch it
off: System → Appearance → `Time travel effect: ON` (default ON; marker file when off:
`/media/fat/frontend/zeitreise_effekt_aus`). The trip then goes straight
to the year.

**Back to the present:** via the item at the top or with **B** on the
top level of the time machine. Inside a folder B goes up one level as
always. Switching it off and rescanning the games (System → rescan game
list) also end the trip.

**Where the years come from:** the game info Dragend already has (System
→ `Download game info`, your own `gamelist.xml`, the `.mra` file for
arcade). Games without a known year stay at home – the count is shown
below the wheel. If no game has a year yet, the time machine says so
instead of showing an empty wheel.

**Read only once (Build 353).** The first trip reads the years of all
games (with a progress screen, **B** cancels – what was read so far is
kept) and remembers them in `/media/fat/frontend/zeitmaschine_jahre.json`.
From then on – also after a restart – Dragend only reads what is new, and
re-reads a system whose game info has changed (downloaded again, your own
`gamelist.xml` edited). The file may be deleted at any time; the next
trip then simply reads everything again.

**Costs nothing unless you travel.** At startup there is just the
category with a single entry – no reading, no computing, and the memory
file is only loaded on the first trip. Nothing goes to the network.

**Hiding it:** like any category (System → Lists & main page → "Order and
hide categories"), or switch it off completely: System → Appearance →
`Time machine: ON` (default ON; marker
file when off: `/media/fat/frontend/zeitmaschine_aus`).

**Badges (Build 353):** the time machine and the test archive have their
own badge next to the category list, like every other category.

## 8k. RetroAchievements progress

Shows in the info area how many achievements you've already earned in a
game ("RA: 20/50") - completely invisible while not set up, without any
delay at startup.

**Setup:** Create the file `/media/fat/frontend/retroachievements.cfg`
via SSH/text editor, two lines:
```
YourRAUsername
YourRAWebApiKey
```
You'll find the Web API key in your RA control panel under "Keys". Then
tap "RetroAchievements: YourName (reload)" in the System menu to trigger
the sync.

This only shows something if you've actually already earned achievements
in a game - either via a RA-capable MiSTer special version (odelot's
fork, to be installed separately), or because you've already played the
same game RA-tracked somewhere else. On a completely normal MiSTer
without the add-on version, it shows nothing for most games. The matching
runs via the game title (RA provides no file paths) - deliberately
cautious: if the name or system doesn't match unambiguously, it prefers
to show nothing rather than a possibly wrong match.

**Achievements of a game:** context menu (**X** on the pad, F1) →
**Achievements (RetroAchievements)**, or directly with Select + X or F6.

- **Since build 499 as badges.** All achievements are icons on one page: a golden
  frame means earned in hardcore, a blue one in softcore, locked ones are dimmed.
  At the bottom you read what to do for the selected one, how many points it gives
  and when you earned it. **OK** switches between all, earned and locked.
- The former list is still there, see section 8r-2 (`menue_liste`).
- **Since build 494 also without an achievement of your own.** Dragend looks
  the game up in the list of RetroAchievements. It fetches that list once per
  system and keeps it on the card, so this lookup needs no network afterwards.
- The entry only appears if RetroAchievements is set up and knows the game.
  Arcade games are not included.
- Missing icons appear one after the other, the list is there at once.
- **A game is missing?** The file name has to match the title at
  RetroAchievements. Articles at the end ("Simpsons, The"), "&", apostrophes
  and files with two titles ("… ~ Streets of Rage") are fine, a completely
  different title is not.

**Awards (since build 327):** RetroAchievements gives every game a
highest award, and the frontend shows it in three places:

- **In the list** the name is prefixed with **"M "** for *mastered* (all
  achievements; "completed" = all in softcore counts too) and **"B "**
  for *beaten* (RA: finished, but not all achievements yet) — just like
  "* " for favourites and "V " for your own completed mark.
- **On the cover** a badge sits top right: **MASTERED** (gold, all in
  hardcore), **100%** (gold, all) or **BEATEN** (silver).
- **In the info line** after the progress, e.g. "RA: 40/40 - mastered".

The sync now also fetches **all** your games — before, only the first
100 arrived.

**Session summary (since build 327):** If you start a game with the
**RA core** (see 8l) and unlock achievements, the frontend briefly shows
a summary when you come back: how many achievements and points you
gained, the new progress with a bar and the names of the new
achievements. Any button continues (after 20 seconds it moves on by
itself). Without new achievements there is no screen — the progress in
the list is updated anyway. With the normal core nothing is fetched.

**RA profile (since build 327):** System → RetroAchievements → "RA
profile" shows your points (hardcore, softcore, true points), your rank,
member since, your motto, how many games of your collection are
mastered/completed/beaten/started, and your most recent achievements
(hardcore bright, softcore dimmed). Without internet it at least shows
the numbers of your collection.

### Gimmick: Invade-a-Load (since build 329)

Under System → Info the frontend can start **Invade-a-Load** —
the C64 tape loader from 1987 in which you play Space Invaders while the
actual game loads (program Richard Aplin, music Rob Hubbard).

The game is **not included** — it is someone else's program, and the
frontend is distributed publicly. Put your file (`.T64` or `.PRG`, the
name starts with "Invade-a-Load") into one of these folders:

```
/media/fat/frontend/gimmick/
/media/fat/games/C64/
```

The C64 core must be in `/media/fat/_Computer/` as well. If either is
missing, the menu entry doesn't appear. From a `.T64` the frontend
extracts the program on first start and stores it as `.PRG` in
`/media/fat/frontend/gimmick/` — your file is left untouched.

Whether the program starts right away depends on a setting of the C64
core: turn on **"Reset & Run PRG"** in the core's menu (F12). Otherwise
the C64 stops at READY. after loading — then type `RUN`. Back to the
frontend as with any game: F1, hold Esc or Start+Select+L+R on
the pad.

### Computers: C64, Amiga, Amstrad CPC and DOS (since build 330)

The four computers appear as their own categories, just like the
consoles — as soon as their core is in `/media/fat/_Computer/`. Games
are found as everywhere else: in `/media/fat/games`, on USB drives and
on the NAS.

| Computer | Folder | What is read | What happens on start |
|---|---|---|---|
| Commodore 64 | `games/C64/` | `.crt` `.prg` `.t64` `.tap` `.d64` `.g64` `.d81` | Cartridges (e.g. the **OneLoad64** collection) and PRGs run by themselves; from a `.t64` the program is extracted. Disks are inserted into drive 8 — before that the frontend shows what to type: `LOAD"*",8,1` and `RUN` |
| Amiga 500 | `games/Amiga/` | `.adf` | On the main page the category is called **"Amiga 500"**. If AmigaVision is installed, entering it asks: **"Start AmigaVision"** or **"ADF disks (game list)"**. Without a single ADF, AmigaVision starts right away; without AmigaVision, the ADF list opens like for any system |
| Amstrad CPC | `games/Amstrad/` | `.dsk` `.cdt` `.sna` | Snapshots run at once. For a disk the frontend reads the directory and shows e.g. `RUN"DISC`; for a tape `\|TAPE` and `RUN"` |
| DOS (ao486) | `games/AO486/` and `/media/fat/_DOS Games/` | the **0MHz** MGLs, plus `.vhd` `.img` `.ima` `.vfd` | A 0MHz MGL is started unchanged; its images do not appear a second time. Your own VHD is started with the CD image from the same folder and a reset |

**AmigaVision (since build 334).** "Start AmigaVision" starts
AmigaVision as a whole — with AmigaVision's own MGL from `_Computer`
(normally `Amiga.mgl`), exactly like the MiSTer menu under Computer.
You then pick the game in AmigaVision's own menu.

Up to build 333 every AmigaVision game was listed on its own and was
meant to start directly via the `ags_boot` file. With the 2026.04.26
release that does not work: its `games.txt` only has display names,
while AmigaVision needs the full start names. Hence the route through
AmigaVision's own menu.

**The hint before the start** only appears for disks and tapes that do
not start by themselves. OK starts, ESC does not. Typing needs a
keyboard on the MiSTer.

**Computer check** under System → Games & cores shows, per computer, what
is there and what is missing: the core, the games folder, the
AmigaVision installation with its list and `shared/`, the ao486 boot
ROMs (`boot0.rom`, `boot1.rom` in `games/AO486/`) and how many 0MHz
games were found.

**Arcade check (since build 359).** An arcade game that does not start
says nothing about it on the MiSTer – a black screen, or back to the
menu. The **arcade check** says why. It reads the `.mra` file and
checks the **core** (`<name>.rbf` or `<name>_<date>.rbf` next to the
`.mra`, in `cores/` next to it and in every `cores/` above – so a game
from `_alternatives` finds `_Arcade/cores`), the **ROM file** (one of
the listed ZIPs is enough, in `games/mame` or `games/hbmame` on the
card, USB or network, or the old `_Arcade/mame`) and **every part with
its checksum (CRC)** – only the ZIP's table of contents is read,
nothing is unpacked. Result per game: **Should start**, **May start**
(a part is there but with another checksum – another version of the ROM
set) or **Will not start like this**, with the reason. **Not checked:**
the md5 of the assembled ROM. One game: context menu (X on the pad, F1)
→ **Check arcade game**. All games: System → Games & cores → **Arcade
check**, with progress (Back cancels); the details go to
`/media/fat/frontend/arcade_pruefung.txt`. The check **changes
nothing** on the card apart from that report.

**Which settings the Amiga starts with (since build 331).** The
Minimig core reads its settings from `config/<setname>.cfg` — that is
where the Kickstart and the hard disk are set. If the file or the
Kickstart in it is missing, it stops at the Kickstart screen. So the
frontend no longer hard-codes the setname but looks it up:

- **AmigaVision** starts with AmigaVision's own MGL in `_Computer`
  (normally `Amiga.mgl` with the settings `config/Amiga.cfg`). If it is
  missing, the frontend writes one with the setname of the settings that
  mount `AmigaVision.hdf`.
- **ADF disks** start with your own `config/Minimig.cfg` if its
  Kickstart exists. Otherwise with the "Amiga500" settings from the
  AmigaVision package (Kickstart `games/Amiga500/1.3.rom`), and if
  those are missing, with the AmigaVision settings — an Amiga boots
  from the floppy before it looks at the hard disk.

**0MHz games must be unpacked.** The collection comes as one zip per
game, containing `_DOS Games/<game>.mgl` and
`games/ao486/media/<game>/`. MiSTer cannot mount a hard disk from
inside a zip. If an MGL's images are missing, the frontend shows "game
files missing" with the missing path before the start (OK starts
anyway, ESC does not).

Since build 331 the **computer check** also shows the settings file,
the Kickstart and the hard disks the Minimig really reads, which
settings an ADF starts with, and how many 0MHz games have no game
files.

Covers come from the libretro databases "Commodore - 64", "Commodore -
Amiga", "Amstrad - CPC" and "DOS". **Since build 331** the four have
their own category badge (pixel art) and a device photo for tile wall,
dashboard and carousel.

## 8l. Choosing a standard or RA core

If you use **sage2050's "MiSTer_RetroAchievements" tool** (separate
`_RA_Cores` folder, where the RA core sits next to the normal core
instead of replacing it): when entering a system for which a RA-core
variant is found, the frontend briefly asks whether the normal or the RA
core should be loaded. Up/Down chooses, OK confirms, ESC cancels and you
stay on the system list (does NOT enter the category then). The choice
applies for the current session, until you enter the category again.

If no matching RA-core file is found for a system (or you don't have the
tool installed), the question doesn't even appear there - no interruption
for all other systems/users.

**Honestly:** I couldn't verify the exact file naming of this third-party
tool against a real installation - the frontend therefore tries several
plausible names per system. If the choice doesn't appear for a system
even though you have a RA core installed for it, let me know, and we'll
add the matching name variant.

### The netplay core as a third choice (build 315)

If a **netplay version** of a core is on the card, it appears as a
third line in the same prompt. The screen also appears when there is
*only* a netplay version and no RA core at all. Recognised:

```
_Console/SNES_netplay.rbf
_Console/SNES_Netplay_20260220.rbf
_Console/SNES_20260110_netplay.rbf
_Netplay/Cores/SNES_netplay_20260401.rbf
```

So: the core name, an underscore, and "netplay" somewhere after it -
or the core name alone inside a folder whose name contains "netplay".
`SNESNetplay.rbf` without a separator is **not** recognised: without
the underscore that could be an entirely different core, and the same
caution keeps the `SNES_Tracker` core out of the SNES choice.

**Honestly:** unlike the RA core there is **no** `setname` in the
.mgl here. For the RA core it is verified against a real
installation; for the netplay version it is not, and inventing one
would mean guessing at exactly the point where a game either starts
or does not. Without `setname` it runs like any other core. If your
netplay cores need their own configuration, let me know.

**The exact core name in the launch file (since build 377).** After an
Update All run, one card had `SNES_20260823.rbf` and
`SNES_netplay_20261105.rbf` side by side (the same for NES). Until then
the frontend only wrote `_Console/SNES` into the launch file – MiSTer
then picks a file starting with that name itself, and both match. Now the
exact name of the newest normal version is written
(`_Console/SNES_20260823`); a netplay version only starts when you choose
it explicitly.

**NES/SNES load no game since the MiSTer update of 3 Dec (as of 4 Dec
2026).** With the MiSTer main program of 3 Dec, a launch file loads the
NES or SNES core but not the game – with a program like Dragend running
alongside, the MiSTer sometimes reboots. The OSD and the RA core (its own
main program `MiSTer_RA`) are not affected, nor are other systems. Since
build 378 the frontend then starts NES and SNES via the RA core
automatically (see 13h). The log shows `write_mgl: Core _Console/SNES -> _Console/SNES_20260823`.

**RA achievement hunter:** Its own category in the main menu (directly
before "Scripts") - shows all games in your collection that have RA
achievements but where you haven't unlocked anything yet. Sorted by
system like your own ROM subfolders, per system by the number of
available achievements (the biggest opportunities first). Appears only
when RetroAchievements is set up and something is actually found.
After power-on it appears as soon as your achievements have arrived from
the network. Since build 458 Dragend works it out in the background, so
the menu stays responsive.

## 8l-2. Dragend Town: Discord (build 399)

Dragend can post into a channel on the **Dragend Discord server** – so
everyone taking part sees who is playing what, who earned which
RetroAchievements achievement, and who is looking for a netplay partner.
**Everything is off until you switch it on.**

**What gets posted** (each switchable on its own):

- **Now playing:** on game start "🎮 *nickname* is playing *game*
  (*system*)". The same game at most every 15 minutes.
- **RA achievements:** "🏆 *nickname*: *achievement* (+points) – *game*".
  Needs an RA account set up in Dragend (8k).
- **Netplay search:** adds **"Look for netplay partner (Discord)"** to a
  game's context menu. You then arrange the match in the channel.

The demo never posts anything.

**Setup (once):**

1. The server admin creates a webhook in the channel (Edit channel →
   Integrations → Webhooks → New webhook → Copy webhook URL) and shares
   the address privately.
2. Open the management page in the browser (`http://<MiSTer>:8090`, see
   System → Management), tab **"Town"**: paste the address, choose a
   nickname, tick the boxes, **Save**. **Test message** checks the
   connection.
3. On the TV you can flip the switches any time under **System → Dragend
   Town (Discord)**.

**The address is a secret:** whoever knows it can post into this one
channel (not read, nothing else). It lives only in
`/media/fat/frontend/town.json`, never in the repo, shortened in the log
and the browser (`discord.com/api/webhooks/1234…/****`), excluded from
backups and redacted in the error report. If it leaks anyway: the admin
deletes the webhook and creates a new one.

**No mentions:** messages go out with @-mentions disabled – a game name
like "@everyone" pings nobody. Sending happens in its own thread; with no
network or on an error the game starts normally, the log only shows the
reason.

ROMs are **not** traded via Town.

## 8l-3. Dragend Town with the Town bot (build 400)

**The easiest way to sign up (since build 477, bot 2.4), without Discord:** *System
→ Dragend Town → Sign up for the town*. You need the address of the Town (from
whoever runs it) and a nickname. Enter them with the pad or a keyboard; it works
the same way in the browser management (tab *Town*) and with Dragend PC. Then
choose what others see: online and your game, only that you are online, or
nothing. You can chat either way.

Once signed up you have **Dragend Town on the main page**, with chat, post and
board. Write with a keyboard or with *Write with the pad ...*. Under *My access*
you sign off, which deletes your data in the Town. For players without Discord,
whoever runs the Town has to allow netplay first.

The webhook from 8l-2 can only post. The **Town bot** also remembers who
is on the MiSTer right now and keeps count. That gives you:

- **the board in Discord:** a pinned message in the Town channel that the
  bot keeps updating – who is on the MiSTer and what they play, plus play
  time and RA achievements of the week;
- **commands in Discord:** `/wer` (who), `/bestenliste` (leaderboard: play
  time or RA achievements, week or all time), `/spiel <name>` (who played
  it?), for admins `/town-einrichten` and since build 407 `/town-adresse`;
- **the board on the TV:** *System → Dragend Town (Discord) → Board: who is
  on the MiSTer* – refreshes every 30 seconds, any button goes back. Since
  build 409 as a scoreboard: on the left "On the MiSTer now" as stripes in
  the system's colour (green dot = playing, yellow = in the menu) with game,
  system and minutes, on the right the play time of the week with plaques
  (gold/silver/bronze) and meters like the rating box, below that the RA
  achievements, at the bottom the "player of the week" stamp. On a CRT it
  stays a text list;
- **"2 online" on the main page** (since build 403, bot 1.3 or newer): bottom
  right next to the clock and network icon, how many **others** are on the
  board right now. Dragend fetches the number once a minute in the
  background; if nobody else is there or the bot does not answer, nothing
  is shown.

<p align="center">
  <img src="../screenshots/preview_16_town_tafel.png" width="420" alt="The board on the TV">
  &nbsp;&nbsp;
  <img src="../screenshots/preview_17_town_fenster.png" width="420" alt="The Town window on the TV">
</p>
<p align="center"><sub>Left the board, right the Town window (build 472) – with made-up sample data.</sub></p>

The bot is a small program of its own: **`Dragend-Town-Bot.exe`** for
Windows (built by hand on GitHub: *Actions* → "Dragend Town Bot" → *Run workflow*,
then under *Artifacts* at the bottom of the run) or `town_bot/dragend_town_bot.py` with
Python and `discord.py`, e.g. later on a server.

**On Linux (since build 422, bot 1.9)** – e.g. a Raspberry Pi 2B or newer,
an old PC or a server: `python3 tools/town_bot_linux_paket.py` builds
`Dragend_Town_Bot_Linux.tar.gz` (program, `installieren.sh`,
`dienst_einrichten.sh`, instructions). Unpack it on the Linux machine, run
`./installieren.sh` (as a normal user, creates `~/dragend-town` with its own
Python environment), start `~/dragend-town/start.sh` once for the token,
then `sudo ~/dragend-town/dienst_einrichten.sh` – from then on the bot
starts by itself as a systemd service. Log: `journalctl -u dragend-town-bot
-f`. `town_bot.json` and `town.db` are readable only by your user there.
Everything else (fixed IP in the router, firewall, updating) is in
`town_bot/linux/LIESMICH.md` (German).

**Bot 2.4 (since build 477):** if Discord cannot be reached, the Town keeps
running. If you enter no token at the first start, it runs without Discord
altogether. Once a day the bot backs up `town.db` to `sicherung/` (seven days).
`~/dragend-town/usb_platte.sh` adds a USB drive (30 days): the script formats
nothing and only creates the folder `dragend-town`. `~/dragend-town/verwalten.sh`
(German) lists and blocks players, deletes messages, allows netplay and switches
signing up without Discord on or off. In Discord there are `/town-spieler`,
`/town-sperren`, `/town-entsperren`, `/town-netplay`, `/town-anmeldung` and
`/town-chat-loeschen` for this (admins only).

**Bot and netplay server together on a small Linux computer** (Ubuntu
Server, Intel/AMD), set up from Windows 11 with PowerShell only:
`python3 tools/server_linux_paket.py mister-netplay-v0.8.zip` builds the
package, `docs/Dragend_Server_Linux_EN.pdf` explains every step.
Token, players, netplay key and certificate come along from the old PC.

### Setting up the bot (once, the admin)

1. On <https://discord.com/developers/applications> **New Application**,
   name e.g. "Dragend Town".
2. On the left **Bot** → **Reset Token** → copy the token. The token is a
   password: give it to nobody, post it nowhere. On the same page under
   *Privileged Gateway Intents* switch on **Message Content Intent** (since
   build 405: then the Town window on the MiSTer also shows what is written
   directly in Discord; the bot still runs without it).
3. On the left **OAuth2** → **URL Generator**: tick `bot` and
   `applications.commands`; permissions *View Channels*, *Send Messages*,
   *Embed Links*, *Read Message History*, *Manage Messages*. Open the
   generated address and add the bot to your server.
4. Put `Dragend-Town-Bot.exe` into a **folder of its own** and start it. On
   the first start the window asks for the token (paste with a right
   click; not shown), the port
   (Enter = 8091) and the address (Enter = this PC on the home network).
   This is stored in `town_bot.json` next to it, the data in `town.db`.
5. If Windows asks about the firewall: allow **Private networks**.
6. In Discord type `/town-einrichten` in the channel you want. The board
   appears there and is pinned.

The window must stay open – closing it stops the bot. The board is only
current while it runs.

### Connecting players

1. In Discord `/anmelden` (optionally with a nickname). Only you see the
   reply: **Town server** and **key**.
2. Open the management page in the browser (`http://<MiSTer>:8090`), tab
   **Town**, enter both under "Town bot", tick the boxes, **Save**, **Test
   message** – "Connected to the Town bot as …". Since build 404 (bot 1.4)
   the Town channel also shows "👋 *nickname* is connected to Dragend Town."
   and the bot window "Verbunden: *nickname*".
3. Switch on **"Show me on the board"** to appear on the board (a sign of
   life every minute; the game only if "now playing" is on too). Switching
   it off removes you immediately.

With the bot entered, everything goes through it; the webhook rests. Play
time for the leaderboard counts with the "now playing" switch (rounds of a
minute or more). `/anmelden` again gives a new key, the old one stops
working. `/abmelden` deletes you and all your data at the bot.

**Home network only or from anywhere?** With the bot on your PC, at first
only MiSTers on the same network reach it. Since build 407 (bot 1.6) it works
from anywhere with **Tailscale Funnel** – free, with `https`, no router port
forward; the players' MiSTers need nothing for it:

1. Install Tailscale on the bot PC (tailscale.com/download) and sign in.
2. In a command prompt: `tailscale funnel --bg 8091`. The first time, open
   the link shown, allow Funnel, run the command again. Tailscale shows the
   address, e.g. `https://your-pc.tail1234.ts.net`.
3. Check the address in a browser: it shows "Dragend Town Bot".
4. In Discord **`/town-adresse https://your-pc.tail1234.ts.net`** (admins
   only). From now on `/anmelden` sends this address; `/town-adresse` without
   an address shows it, `/town-adresse auto` goes back to the home network.
5. Anyone already connected only enters the new Town server in the browser –
   the key stays the same.

The PC has to be running. Behind Funnel every request seems to come from the
PC itself, so for the lock after failed attempts the bot uses the real
sender's address that Funnel passes on – whoever knocks wrong only locks
themselves out. A port forward with DynDNS would also work, but unencrypted
(`http`). In full detail: **`docs/Dragend_Town_Setup_EN.pdf`** (for you as
the operator) and **`docs/Dragend_Town_Players_EN.pdf`** (to pass on to the
players, with pictures).

### Town window and friend messages (since build 405, bot 1.5)

**The Town window** – *System → Dragend Town → History & messages* or in the context
menu (X on the pad, F1) on the main page and in every list: the history like
the Discord channel, refreshed every 15 seconds. Since build 472 conversation
and events are separate:

- **At the top** you see who is online and what they are playing, plus your
  post.
- **On the left the chat:** messages only, also those straight from Discord,
  your own on the right, newest at the bottom.
- **On the right what is happening:** who plays what, achievements, netplay
  searches, quiz and ratings, newest at the top. Several achievements of one
  person in the same game share a line, such as "6 achievements (+35) –
  Donkey Kong".
- **Left/Right** switches between the chat, what is happening and a list with
  only the achievements and their names. **Up/Down** scrolls there.

On a CRT you always see one of them, as the tabs *Chat*, *Playing* and
*Achievements*.

- **Writing with a keyboard:** just start typing (or A → *Type with
  keyboard*), Enter sends, Esc cancels. Upper/lower case, digits, umlauts and
  punctuation work (German layout, AltGr+Q = @). At most 200 characters.
- **With the pad:** A → a **quick message** ("I'm in!", "Netplay, anyone?",
  "Back in a minute", "Good game!", "Who's playing along?", "Good night!").
- The message appears in the Discord channel as "💬 *nickname*: …". Against
  spam: at most one every 3 seconds and 10 per minute.

**Post: friend messages** – messages from player to player.

1. *System → Dragend Town → Advanced →* switch on **Receive messages** (or in
   the browser, Town tab). Only then can others write to you and you to them.
2. Open *Post* (or **Y** in the Town window): **Write a new message** → pick
   the recipient (a * means: online right now) → keyboard or quick message.
3. When a message arrives, the main page shows **"New message from …"**
   once in large type; after that an **envelope with the number** stays at
   the bottom right until you have read it (since build 449, before that
   "Post: 1"). It takes about 20 seconds at most. Opening
   the post marks everything as read. Pick a message: **Reply**, **Delete**
   or **block** the sender. Under *Blocked players* you unblock someone.
4. **Also as Discord message** (switch, only with friend messages
   ON): every new friend message also arrives as a direct message from the
   bot – handy when you are not at the MiSTer.

A blocked player does not notice – their messages simply do not arrive. The
bot deletes read messages after 14 days, unread ones after 30. At most 10
friend messages per minute.

**To be honest:** the messages run through the Town bot and are stored in
its database. Whoever runs the bot could read them – this is not an
encrypted messenger. Your Discord server's rules apply to what is written
through the bot.

### When Dragend cannot reach the bot

If the test message says "Town bot not reachable" and the bot window shows
no line "Verbunden: …", Dragend never reaches the bot. It is almost always
the **Windows firewall**:

1. **Check with your phone** (same Wi-Fi): open `http://<PC>:8091/` in the
   browser, i.e. the address the bot window shows as Town server. If
   `{"dienst": "Dragend Town Bot", …}` appears, the way is open. If the page
   loads forever, the firewall blocks it.
2. **Network to "Private":** Windows Settings → *Network & internet* → your
   Wi-Fi/LAN → *Network profile type* **Private**.
3. **Allow the bot:** *Windows Security* → *Firewall & network protection* →
   *Allow an app through firewall* → *Change settings* → find
   **Dragend-Town-Bot** and tick **Private**. Not in the list: *Allow another
   app…* → pick the EXE. If the EXE moved, an old permission no longer
   applies.
4. Or with one command (command prompt **as administrator**):
   `netsh advfirewall firewall add rule name="Dragend Town Bot" dir=in action=allow protocol=TCP localport=8091 profile=private`

If the bot window shows "Abgewiesen: Schluessel ungueltig", Dragend arrives
but with an old key: type `/anmelden` in Discord and enter the new key. If
the PC got a new address on the home network, the bot window shows it –
then update the Town server in the browser (or give the PC a fixed address
in the router).

**Security:** The bot stores only a checksum of each key. Without a valid
key it does not answer, after ten failed attempts it blocks the address for
a minute, and each key may make at most 60 requests a minute. In Dragend
the key is secret like the webhook: shortened in the browser, excluded from
backups, redacted in the error report.

### Seeing the town on the PC (since build 471)

`pc_tools/` contains a small Windows program, **Dragend Town on the PC**. Its
window shows who is online, what they are playing and since when, plus open
netplay rooms and the latest messages. It only reads: it writes nothing to
Discord and does not sign you in.

- Start it with `starten_town.bat` (needs Python on the PC). `bauen_town.bat`
  turns it into an EXE that runs without Python.
- At the first start enter the Town server and key, the same as in Dragend.
  **Do not run `/anmelden` again**, or the key on the MiSTer stops working.
- It only shows people who have switched on the board in Dragend.

More in `pc_tools/README.md` (German).

## 8l-4. Shared ratings with the town (build 411)

If you share your own ratings (8j-2) with the town, you also see
everyone else's – and together they make a **town rating**. Needs the
Town bot **1.7** or newer and ratings switched on.

**Switching on:** *System → Dragend Town (Discord) → Share my ratings
with the town* (`town_wertungen_an`) or in the browser (management,
"Town" tab). Default is **OFF**. Dragend then sends all your ratings to
the bot and syncs them every five minutes; new and changed ones go out
right away. **If you don't share, you don't see other people's ratings
either.** Switching off deletes your ratings on the bot.

**What is sent:** game name, system, fun score and the single scores
(graphics, sound …) plus the verdict – no file names, no paths, no play
time.

**The same game for two players** is recognised by system and cleaned-up
name: region, version and brackets are dropped, "II" counts as "2", a
leading or trailing "The" doesn't matter. "Turrican II (Europe)" and
"Turrican 2" are one game. Hacks, translations and randomizers stay
games of their own.

**The town rating** is the average of all ratings (yours included), but
only **from 2 ratings** on. From 3 ratings there is the stamp **TOWN
HIT** (85 % or more) or **TOWN DUD** (under 30 %).

Where it shows up:

- **Game info page:** "Town rating 87% (4 ratings)" and the others with
  their score ("Sute 96%, Cirdan 88%, Bobo 84% +1").
- **Opinion box:** context menu → **Town opinions** (only when someone
  else rated the game). Left the town rating in big with the stamp,
  right every tester with score, meter, verdict and single scores – you
  in the accent colour. On a CRT as a text page.
- **Compare tastes:** *System → Dragend Town → Compare
  tastes* (`town_vergleich`). Pick a player: how many games you both
  rated, how similar your taste is (100 % = always the same score), the
  three biggest disagreements and what they like that is in your
  collection and you have not rated yet.
- **Review archive:** a folder **Dragend Town** with **Town hits**
  (85 % or more), **Disputed** (ratings 30 or more apart), **Only you
  love it** (you 80 % or more, the others at least 25 lower) and
  **Recommended by the town** (the others 80 % or more, you have not
  rated it). Only games in your collection – startable like any other
  entry.
- **Channel and Town window:** "⭐ Dragrem rated Turrican 2 (Amiga):
  91 % – Town rating now 87 % (4 ratings)". Only a new rating or a
  changed fun score is posted, at most four per minute.
- **Board:** bottom right the **game of the week** – the best-rated
  game (2 ratings or more) that someone rated this week. In Discord it
  is on the pinned board too.
- **Discord commands:** `/wertung <game>` (town rating and who rated
  how) and `/town-hits` (the ten best-rated games).

<p align="center">
  <img src="../screenshots/preview_19_town_meinungen.png" width="560" alt="The opinion box">
</p>
<p align="center"><sub>The opinion box – with made-up sample data.</sub></p>

Without network Dragend shows the ratings from the last fetch (a copy is
kept in `/media/fat/frontend/town_wertungen.json`, without the key; it
is removed when you switch off). An older bot (before 1.7) knows no
ratings – then everything stays empty and Dragend asks only every five
minutes.

## 8l-5. Town ticker and retro quiz of the day (build 413)

**The town ticker** shows at the bottom of the main page what is going
on in the town – who is playing what, achievements, netplay searches,
ratings, quiz results and messages in the channel. Every 8 seconds the
next message appears; it shows those of the last 12 hours (at most ten),
not your own. It sits in the bottom margin below the status line, only
from 640 pixels width (HDMI) – on a CRT there is no room. It is fetched
once a minute in the background and only changes while nobody is
pressing a button.

**Turn it on:** *System → Dragend Town (Discord) → Town ticker on the
main page* (`town_ticker_an`) or in the browser (admin page, tab
"Town"). Default is **OFF**. Needs the Town bot.

**The retro quiz of the day:** *System → Dragend Town (Discord) → Retro
quiz of the day* (`town_quiz`) – ten questions from the data of your own
games:

- Who developed *game*?
- In which year was *game* released?
- What kind of game is *game*?
- Which game came out in *year* from *studio*?

Four answers, pick with the d-pad, A answers. Right gives **100
points**, plus up to **50 speed bonus** (50 right away, nothing after 10
seconds – the bar shows how much is left). At most 1500 points. B asks
whether you want to stop; the points so far count.

**New questions every day, and the first try counts.** Playing again on
the same day gives the same questions as a practice round – it is not
reported. This is remembered in `/media/fat/frontend/quiz.json`.

**With the town** the result of the first try goes to the channel and
the town window ("Anna: 1230 points in the retro quiz (8/10)"); with the
Town bot (**1.8** or newer) the end screen shows the list of the day,
and `/quiz` shows it in Discord. Without the town you play just for
yourself.

The questions need game info (*System → Download game info* or a
gamelist.xml); if it is missing, the quiz says so. Arcade games are not
included. On a CRT the quiz is a plain list.

## 8l-6. Netplay with misternetplay and the town (build 424)

[misternetplay](https://github.com/vivitheblackmage/misternetplay) (v0.8
or newer) lets two MiSTers play together over the internet (NES, SNES,
Game Boy 2P). It needs a **netplay server** – you run it yourself,
ideally on the same computer as the Town bot. Dragend and the Town bot
(2.0 or newer) then read which rooms are open. They do not hand out
games: everybody plays with their own games.

**1. The server (Windows).** Copy the `Server` folder of the
misternetplay package to the computer and edit `netplay-server.ini`:

- `key=` – a long password of your own. Every player needs it; treat it
  like the town key.
- `games=off` – the server should not hand out games (Dragend and the
  bot do not use that).
- `public_page=no` – no public status page.
- Who may play is set under `members` (see the misternetplay guide).

Then start `netplay-server.exe`. **On your router** forward port
**7845** for **UDP and TCP** to this computer and give it a fixed
address. Players from outside need your internet address (or a DynDNS
name).

**2. The Town bot reports the rooms.** Put `Dragend-Town-Bot.exe` (2.0
or newer) into the same `Server` folder, next to `netplay-server.ini`,
and start the netplay server first, then the bot. The bot finds the ini
by itself and prints “Netplay: …” at start (never the key). Then:

- When someone opens a room, the town channel says “**Anna** opened a
  netplay room: *game* (*system*)”, when someone joins, “**Anna** and
  **Bert** play …”. At most three messages per player in ten minutes.
- The town window and the ticker show “Anna is looking for players: …”.
- The board gets a “Netplay” section with the open rooms.
- In Discord, `/netplay` lists the rooms.

If the EXE lives elsewhere, put `"netplay_ini": "<path to
netplay-server.ini>"` into `town_bot.json`; if the server runs on
another computer, `"netplay_adresse": "<address>:7845"` and
`"netplay_schluessel": "<key>"`. `"netplay_melden": false` turns the
messages off.

**Access for players (bot 2.1, since build 426).** In Discord, enter
`/netplay-adresse <your address>:7845` once (e.g. your MyFRITZ!
address; admins only; empty = show, `aus` = off). It is then stored as
`"netplay_adresse_extern"` in `town_bot.json`. From then on Dragend
fetches address and key from the bot for signed-in players – nobody has
to type them, and nothing of it is in the public repo. The bot reads the
key from `netplay-server.ini` on every request: change it there and
everybody gets the new one the next time they set up. It is only handed
out over an encrypted way – from the home network, over Tailscale or
Tailscale Funnel (https); over a plain port forward (http from the
internet) the bot refuses. The bot window shows who fetched the access
(without the key).

**3. The MiSTer – easiest with the town (since build 426).** When the
town is set up with the bot: *System → Dragend Town (Discord) → Set up
netplay (from the town)* (`netplay_einrichten`) – with the pad, no
keyboard. Dragend fetches address and key from the bot, suggests the
town name as your name (umlauts written out, at most 12 characters; a
name already in netplay.ini stays), downloads misternetplay v0.8,
checks every file and writes it all. Then A runs *netplay_on*
(restart). The key shows neither on screen nor in the log.

Since build 495 there is a separate guide to pass on to players:
[Netplay for players (PDF)](Dragend_Netplay_Players_EN.pdf), also in
[German](Dragend_Netplay_Mitspieler.pdf).

**Without the town – with the script (since build 425).** With a
keyboard on the MiSTer: *Scripts → Frontend Netplay Einrichten* (in the
MiSTer menu or in Dragend under *System → Scripts*). When the town is
set up with the bot, it first asks whether to fetch address and key
from the town. The script asks for
the address, the key and your name, checks that the server answers,
downloads misternetplay v0.8 from GitHub (or uses
`mister-netplay-v0.8.zip` when it is in the root of the card already),
checks every file against its built-in checksum, installs them, puts
`server=`, `key=` and `name=` into `netplay.ini` (everything else stays)
and runs *netplay_on* if you want. Started again, it only changes the
access data. It never shows the key. The server address is not in the
script – it comes from whoever runs the server.

**By hand:** copy the `SD card` folder of misternetplay to the
card (or use update_all with `downloader_misternetplay.ini`), then
*Scripts → netplay_on* (the MiSTer restarts; the normal program is kept
as `MiSTer_offline`). In `/media/fat/netplay.ini`:

```
server=<your address>:7845
key=<the key from netplay-server.ini>
name=<your nickname>
```

**4. In Dragend:** *System → Dragend Town (Discord) → Netplay rooms*
(`netplay_raeume`). The entry only appears when netplay cores are on the
card and shows the number of open rooms. The list comes from the
MiSTer's own netplay program (its `_Netplay/_Join` folder) and is
re-read every two seconds; **A joins**, B goes back. To open a room
yourself: start a game with the netplay core (core choice: Netplay),
then *Netplay → Host* in the OSD. If something is missing, the screen
says what: no netplay cores, netplay off (netplay_on), no `server=` in
netplay.ini, or the MiSTer has not fetched the rooms yet. Dragend only
reads the `server=` line of `netplay.ini`, never the key, and never
writes the file (only the script *Frontend Netplay Einrichten* does, when
you start it).

Since build 449 the number in the menu stays current while you look at it
(before, it was fixed when the menu was built). With **Town bot 2.2 or
newer** it also counts rooms for systems without a start file from
misternetplay (GBA, Neo Geo, arcade, PC). The list shows them under "Also
open"; you join those from the netplay core itself.

Notices on the MiSTer itself (in the OSD) come from misternetplay, not
from Dragend (`notify=` in netplay.ini).

**Linux server:** the misternetplay installer puts the ini into
`/opt/netplay-server`, readable only by the `netplay` user. The Town
bot cannot read it then – put `"netplay_schluessel": "<key>"` into its
`town_bot.json` (that file is readable only by you).

## 8m. Completed status + your own achievements

**Completed status:** F7 marks the current game as completed (press again
to turn it off again) - your own, combinable marker next to the favorite
star in the list ("V " or "* V " for both), additionally visible in the
info area.

**Your own, local achievements:** Completely independent of
RetroAchievements - based only on our own data (playtime, launches,
systems tried, completed games). In the System menu, "My achievements"
shows an overview of all 15 milestones (playtime, launch, explorer and
completed tiers), earned ones highlighted, open ones with a progress
figure. Runs completely automatically, no setup needed.

Plus **five hidden achievements** - appear as "???" until earned, after
which what they were about is revealed. No spoiler here, just try it out.

When an achievement is newly earned (whether a normal milestone or a
hidden one), there's a brief on-screen notification with its own
achievement sound - when returning from a game, when favoriting, or when
marking as completed.

**Trophy Room:** In the System menu, "My Trophy Room" - a personal
profile screen instead of dry numbers: a large cover of your most-played
game, your favorite system (based on the total playtime spent there, not
just the single top game), an achievement counter and a short summary.

**Year in Review:** In the System menu, "Year in Review" - like the
Trophy Room, but limited to the current calendar year instead of "since
records began": playtime this year, most-played game this year, favorite
system this year, and how many games you discovered for the first time
this year. Shows a friendly message if nothing has been recorded yet for
the current year.

**Game Diary:** In the System menu, "Game Diary" - a rolling log of the
last 30 days, "Today"/"Yesterday" and then the date, below it each
individual session with system and duration. Cleans itself up
automatically, so it never grows without bound. (Currently deliberately a
small version - a permanent variant with archiving is conceivable for
later.)

## 8n. Easter-egg system (secrets) + frontend levels

The frontend itself collects "experience" - derived from playtime,
launches and achievements, no additional setup needed. In the System menu
under "Secrets" you can see your progress: level 1 to 5; higher tiers are
reached via several paths (playtime OR launches OR hidden achievements -
no narrow forced path).

In addition there are a few **secret cheat codes** - deliberately
enterable **only via keyboard** (not via gamepad, see below for why),
entered in the **main menu** (not in a game list). Which codes exactly
they are and what they unlock is deliberately not revealed here - that's
for you to find out yourself. A code can be entered again any number of
times, just like a real cheat code - not just once.

**Why keyboard only, not gamepad:** In the main menu, "OK" and "Back" on
a gamepad always have a real effect (entering a category or the quit
dialog) - a code could therefore never be entered fully. Certain other
keys, by contrast, only trigger a harmless jump in the list, completely
safe in the middle of entering a code. Without a connected keyboard the
codes unfortunately remain out of reach - but the level system itself
needs no keyboard, that runs automatically.

The secrets overview shows "???" for what hasn't been found yet; after
discovery what it was about is revealed - no spoiler here, just try it
out.

## 8o. CRT test pattern

System menu -> "CRT test pattern" - a classic service-menu test pattern
like on real tube monitors: geometry frame at the edge of the picture, a
grid for checking linearity, a centering cross and color bars for color
calibration. Useful when setting up a 15 kHz CRT setup (see section 8).
Any key returns to the menu.

## 8p. Contributors

System menu -> "Contributors" - who built the frontend and who helped. A
small thank-you, not a secret like the developer room from section 8n.

## 8r. Views

The **game list** has four views, the **main page** six. Each on its
own switch (*System -> Lists & main page*), and both also on **F10**
(**Select+Y** on the pad).

### The game list

| | shows | good when |
|---|---|---|
| **List** | a text list plus one large image beside it | you want to read long titles in full - and the only view that still shows something with no covers at all |
| **Grid** | images only, densely packed; the name of the selected entry is shown below | you want to see a lot at a glance: 28 games on HDMI without a single page turn |
| **Gallery** | one large image on the left, data on the right, the neighbours as a strip below | you want detail without losing sight of what is next to it |
| **Coverflow** *(HDMI)* | the selected cover large in the centre, its two neighbours smaller left and right, with title, data and description centred below | you would rather browse than read |

**There is no coverflow on a CRT** - five covers side by side would be
five smudges at 320x240. The key skips it there, and anyone who has it
set sees the classic gallery instead.

**It costs more than the classic gallery, and that is why it is not
the default:** the classic one pages its neighbour strip, so the strip
mostly stands still and one step redraws **one** image. The coverflow
moves *every* cover one slot per step - **five** images instead of
one. The repeat rate has adapted by itself since build 302: it gets
slower, not jerky.

> Until build 317 the coverflow hung on a second switch ("gallery
> style"). Since build 318 it is a view like any other; an old setting
> is carried over once at the next start.

### The main page has six views

Since build 316 all six sit on **one** switch — *System -> Lists &
main page -> "Main page view"*, or **F10** (**Select+Y** on the pad):

| View | Look |
|---|---|
| **List** | as before: a text list with the selected category's badge on the right. The default |
| **Grid** | every category as a square tile of the same size, with room in between for your background image |
| **Gallery** | large badge on the left, counts on the right, the neighbours as a strip below |
| **Tile wall** *(HDMI)* | every category as a labelled card (6x3 at 1080p): console photo, name, entry count and a bar showing how large the category is relative to the largest one |
| **Dashboard** *(HDMI)* | the category list with counts on the left, a panel for the selected category on the right: the console large, the name, three number boxes (entries, folders, favourites) and the same bar |
| **Carousel** *(HDMI)* | the selected category large in the centre, its neighbours smaller left and right, name and counts centred below. It wraps around - after the last category comes the first again, exactly as the buttons behave |

**The three marked *(HDMI)* do not exist on a CRT.** Six labelled
tiles would be six smudges with three characters underneath at
320x240. The key simply skips them there - a key that does nothing
three times in a row feels broken.

**Why this is one switch and not two:** in build 314 the three new
views sat on their own entry, "Main page style", above the view, and
silently overruled it. That produced two bugs, both reported - "both
views overlap" and "it stays in list view but the controls behave
like the grid". One question, one answer, one place where it is
answered. Anyone who already set a style in build 314/315 has it
carried over once at the next start.

**Square tiles (since build 499):** in list, grid and gallery the badges are now
square tiles of the same size with the same background. With your own background
image, tile wall, dashboard and carousel show the console photos cut out, without
the box behind them. If you put your own badge into `sysart`, that one stays. The
empty file `/media/fat/frontend/abzeichen_rund` and a restart bring the round badges back.
`PC-Tools/sysart_quadrat.py` makes a new tile from a badge on the PC.

**The console photos:** the three new views take the category picture
from `/media/fat/frontend/sysart_foto` first and only then from
`sysart`. 20 photos ship with it (NES, SNES, Super Game Boy, Game
Boy, GBC, GBA, N64, Virtual Boy, Mega Drive, Mega CD, 32X, Master
System, PlayStation, Saturn, TurboGrafx-16, Neo Geo, Atari 2600,
arcade, computer, external drive, since Build 353 the Famicom Disk
System and since build 496 the Nintendo DS). Since Build 355 the special categories have a picture in the
same look too – continue (cartridge with play button), recently played
(game cases with a clock), custom cores (FPGA chip), collections (shelf
with game boxes), test archive (magazine stack with rating), time
machine (pocket watch in front of the vortex), Random Pick (dice) and
System (gears); drawn with `PC-Tools/sysart_foto_eigene.py`. Categories
without a photo - favourites, Game Gear ... - keep their badge, and list,
grid and gallery stay on the badges entirely.
`PC-Tools/sysart_foto_convert.py` converts your own photos; see
`docs/LOGOS_NACHLIEFERN.md`.

**There are two ways to switch, and they deliberately do different
things:**

- The **menu** under *System -> Lists & main page* -> "Game list view" and
  "Main page view" sets the **default** - it applies everywhere and
  after the next start.
- **F10** (or **Select+Y** on the pad) switches what you are looking
  at. On the **main page** your choice stays after a restart (since build
  496). In the **game list** it applies to the open category only and
  until you quit, so you can browse in grid view and still keep the list
  for SNES.

**The direction keys follow the layout, not habit:**

| View | up / down | left / right |
|---|---|---|
| List | one entry | one page |
| Grid | a whole **row** | one neighbour |
| Gallery | one **page** | one neighbour |
| Tile wall *(main page)* | a whole **row** | one neighbour |
| Dashboard *(main page)* | one entry | one page |
| Carousel *(main page)* | one **page** | one neighbour |

In the gallery and the carousel the neighbours sit side by side, so
left/right is what moves you one along. Up/down are not dead there:
they page one further, which is exactly what left/right do in the
list. The tile wall is a surface like the grid, the dashboard a list
like the list.

**At the edge of the list** (since build 463): a step of one entry wraps
around, from the last to the first and the other way round. A whole page
stops at the first and the last entry instead. In the grid and the tile
wall, up/down stay in the first and the last row, in the same column.

**Grid: the next page is prepared** (since build 464). In the pauses
between two steps Dragend already paints the next page in memory, but only
with covers that are loaded. A key press always comes first. If it causes
trouble, this empty file turns it off:
`touch /media/fat/frontend/raster_vorbau_aus`

**Levels made of folders only** follow the chosen view for a system since
build 444 – every folder now has a picture with its name. In the list
view there is still just the list, with no picture beside it. Scripts and
the system menu always stay a list.

> **Tip:** After switching, run *System -> Covers & game data -> "Prepare
> thumbnails"* - each view needs the images in a different size. The
> menu item prepares list, grid and gallery in one go (and the
> coverflow if it is the configured view or has been used since the
> start), so you only need to run it
> once (but once per video mode: CRT and HDMI have their own sizes).
>
> **How long it takes, and what drives it.** Three box sizes are
> computed per cover, and the cost depends on the size of the *source
> file*, not of the tile. Rough figures on the MiSTer, using both
> cores: about half a second to a second per cover. With 5000 covers
> that is roughly an hour; with 30 000, correspondingly more. The run
> can be aborted with any key at any time and loses nothing - next time
> it carries on where it stopped.
>
> **Faster since Build 129:** TurboJPEG can decode a JPEG straight to a
> smaller size (1/2, 1/4, 1/8), libpng cannot. The same work from a JPEG
> therefore costs 416 ms instead of 689 ms for a 900x1200 cover. The
> downloader now writes a **JPEG working copy** next to every PNG it
> fetches; the original is left untouched. For covers already on the
> card there is `PC-Tools/arbeitskopien.py` - minutes on a PC, hours on
> the MiSTer. It costs about 0.2-0.4 MB per cover on top of the
> original; delete the `.jpg` files and the frontend goes back to the
> PNGs.
>
> **Card space:** budget about 0.3-0.8 MB per cover. If that gets too
> much, *System -> Covers & game data -> Advanced -> "Clear thumbnails"* removes all of it
> again; the only thing lost is computing time.

---

## 8r-2. The context menu (Build 256)

**X on the pad, F1 on the keyboard** shows what is possible right here. **Since
build 499 as tiles:** the game at the top with cover, year, play time and
achievements, below it one tile per entry. The d-pad selects, OK starts it, and the
full sentence for the selected tile is at the bottom. A golden dot means it is
already on, for example a favourite. If you prefer the former list, create the empty
file `/media/fat/frontend/menue_liste`, it also applies to the achievements.

These are the entries:

- **Game info** — the info page (see below)
- Manual for this game (when there is one)
- **Achievements (RetroAchievements)** (since build 494, if the game has
  any – see section 8k)
- **Core build for this game…** (when there is more than one)
- **Delete remembered spot…** (since build 470, only if there is one – see
  below)
- **Own settings…** (since build 469 – see below)
- Mark as favourite / remove from favourites
- Mark as completed
- **Check arcade game** (arcade games only, since build 359 – see the
  arcade check in section 8k)
- **Choose version… (n)** (when a game exists in several versions,
  since build 360 – see below)
- Hide this entry
- Search, filter, jump to letter
- Switch view
- Random game, random favourite
- **Similar games** (since build 412, only for a game with genre or
  developer – see below)
- **What does this do?** (in the system menu, since build 369 – at the
  top): shows the explanation of the marked item from
  `docs/Dragend_System_explained_EN.pdf`, with its default and notes; on
  a group folder (e.g. *Appearance*) the group's introduction. Since
  build 462 in English when Dragend is set to English, otherwise in
  German.

**Continue right where you stopped (build 470).** When you leave a game,
Dragend remembers the spot and the last picture. There is nothing to switch
on.

1. Start a game from Dragend and play.
2. Go back to Dragend with the **pad combination** or **Esc**. Remembering
   takes half a second to two seconds depending on the system; the game runs
   on for that moment.
3. At the next start Dragend asks: **Continue** or **Start over**.

- **Continue Playing on the main page** shows all games with a remembered spot
  (twelve at most, newest first) with their last picture.
- **It works with** NES, SNES, PlayStation, Game Boy, Game Boy Color, Game Boy
  Advance, Master System and, since build 497, Nintendo DS. **Not** with Mega Drive, PC Engine, N64, Super
  Game Boy, Virtual Boy, arcade, computers and netplay cores.
- **Nothing is remembered** if you leave through the MiSTer menu (F12) or
  simply switch off.
- **Savestate slot 4** holds the spot. If you have a savestate of your own in
  slot 4, Dragend leaves it alone and remembers nothing for that game.
  Dragend never uses slots 1 to 3.
- **"Spot not remembered – the picture was blank":** many games restart
  themselves on L+R+Select+Start or skip an intro. If the picture is blank at
  that moment, Dragend remembers nothing and keeps the old spot. Remedy: set
  *System → Input & language → Exit on the pad* to **L+R+L2+R2**.
- **Started over and left again within a minute:** the old spot stays.
- **Your normal save game is newer?** Dragend warns you before you continue
  from an older spot.
- **RetroAchievements:** in hardcore mode the RA core does not load
  savestates. You can then **continue without achievements** on the normal
  core; the preselection is *Start over*. The Master System RA core writes no
  savestates at all, so nothing is remembered there.
- **Delete:** context menu (X or F1) → *Delete remembered spot…*. Your save
  games stay.
- **Switch off:** *System → Games & cores → Advanced → Remember where you
  stopped*. Remembered spots are kept.

The spot itself is in `/media/fat/savestates/<core>/`, the picture and the
list in `/media/fat/frontend/stellen/`.

**Own buttons and settings for one game (build 469).** MiSTer keeps buttons,
filters and options per core. If you want to swap jump and shoot in one game,
you would normally change it for every game of that core. To change just one:

1. Select the game, context menu, **Own settings…**, *Switch on*.
2. Start the game and open the MiSTer menu with **F12** or the OSD button.
3. Change options and save them under *System* with **Save settings**. Define
   buttons with *Define … buttons*, filters under *Video processing*; MiSTer
   saves both by itself.

- **The starting point** is whatever the core is set to at the first start.
  Dragend copies it and changes nothing in the core's own settings.
- **Buttons start with the default layout.** The button files belong to
  MiSTer and Dragend never writes them. If you have your own layout for the
  core, define it once more for this game.
- **Save games, savestates, cheats and RetroAchievements** stay the same. The
  standard core and the RA core keep separate settings here as well.
- It only applies when you start the game **from Dragend**, not from the
  MiSTer menu.
- **Moving** from the card to USB or the network does no harm as long as the
  folder below `games/` stays the same. Several discs count as one game.
- **Switching off** works in the same place or under *System → Games & cores →
  Advanced → Games with own settings*. Nothing is deleted: switch it on again
  and everything is still there.
- **Not possible** for arcade (MiSTer already separates those games), Amiga,
  Atari ST, DOS, C64 tapes (`.t64`) and the netplay core.

The selection is kept in `/media/fat/frontend/eigene_einstellungen.json` and
is part of the backup. The settings themselves are in `/media/fat/config/`,
for example `SNES_SuperMarioWorldUSA_889c.CFG`.

**Similar games (build 412).** Without network, from the same game data
as the filter: Dragend looks for up to **20** games in the same system
that resemble the marked one and opens them as a list of its own
**"Similar to <game>"** – with covers, info page and start as in any
list. **B goes back** exactly to the game you came from; the list
disappears again (a new search replaces it). The scoring:

| In common | Points |
|---|---|
| the same kind (e.g. *Platform*) | 3, the same full genre +1 |
| the same developer | 2 |
| at most 2 years apart | 2 (at most 5 years: 1) |
| both for several players | 0.5 |

Shown from 3 points, the most similar first; on a tie what you rated
well yourself comes first. Other versions of the game do not count as
"similar", and a hit in several regions is listed once.

**Choose version (build 360).** If a game is on the card in several
versions – "Soul Blade (USA)" and "Soul Blade (Europe)", a "(Rev 1)", a
translation –, it is listed **once**. In front stands the version
chosen last, otherwise a favourite, otherwise by region (USA, World,
Europe, Japan, Germany – the same order as for the cover download).
**Choose version** shows every version with its full name (the current
one marked `*`); the chosen one **starts right away** and is in front
next time (kept in `/media/fat/frontend/versionen.json`). Entries
belong together when their name without bracket tags is the same **in
the same system**. **Hacks and randomizers** stay separate entries, and
so do the single **discs** (those are bundled by "Bundle multi-disc
games"). Every version is still read in – random pick, play time and
favourites see all of them. To see every version separately: System →
**One entry per title: OFF** – takes effect immediately. The info page
shows how many versions there are.

**Arcade: one row per game, the version at start (since build 379).**
The same now applies to arcade games (`.mra`): "Street Fighter II (World
910522)" and "(USA 910522)" are **one** row. On the top level of the
arcade category the versions from `_Arcade/_alternatives/` (all
sub-folders) are added – the `_alternatives` folder stays visible, but
inside it also shows one row per game. In front stands the remembered
version, otherwise the main version without brackets, then World, USA,
Europe, Japan. **Since build 381 the number on the main page counts
titles instead of files** – for arcade, C64 and every other system
category, across all folders (`_alternatives`, `_Organized`, letter
folders): every title once. It is counted in the background; during the
first seconds after start the old number is still shown. Since build 385
the title counts are remembered per category (name, system, number of
files; `/media/fat/frontend/titelzahl.json`): after a game and after a
restart they show at once, and only a category whose file count changed
is counted again. **On start the frontend asks which version** – the current
one is preselected (marked `*`), A starts it right away, another choice
is remembered, B starts nothing. A game with only one version is not
asked about; after *Choose version* in the context menu not a second
time either. A hack stays a row of its own, and so does an `.rbf`. The
*One entry per title* option applies here too.

**Game info — the info page (build 311).** A page of its own for every
game: the cover large on the left, title, system, year, genre and
player count in the system colour on the right, with the description
below. Underneath: developer, play time, launches, the system, **the
core build that starts this game**, the file name and the markers
(favourite, completed, manual available). Any button goes back.

All of it was already there and simply never stood together on one
page: the game data comes from the same source as the filter, the
description from the same one as the gallery. **Anything a game has no
data for gets no line at all** — "Developer: unknown" is worse than
nothing. The page loads nothing and changes nothing.

**Core build for this game (build 310).** When several builds of a core are on the card — the NeXT core ships four, with names like `scsi_dma_csr_fix` — this launches **one single game** with a different build, without switching the whole system over. The first line is always *automatic* and names what would apply instead; a `*` marks what applies now. It is remembered by the game's file path, not its name. If `update_all` clears the chosen build away, the game launches with the system choice again — the choice stays remembered and applies again once the file is back. The entry only appears when there is something to choose.

**Why it exists:** the frontend has been able to do all of this for a
long time — just spread across F6, F7, F8, F10, F11, Tab and four
Select combinations. With a pad in your hand and no manual read, you
find almost none of it. The menu is not a new ability, just a list.

**Why X and F1 of all keys:** in a game both already do the same
thing — *back to the frontend*. **Inside the frontend** both did
nothing at all. So the rule is the same on pad and keyboard, and fits
in one sentence: **in a game, back to the frontend; in the frontend,
the menu.** Your way out of a running game is unchanged.

What the menu shows depends on what is highlighted: a folder gets no
"Mark as favourite", the main page gets no filter.

**Jump to letter** only offers the letters that actually occur in this
list — anything else (digits, brackets) sits under "#". On a keyboard
you do not need it, you just press the letter; the entry is there for
the pad.

## 8r-3. Four small things about the list (Build 256)

All four live in the system menu under *Lists & main page*; the margins are
under *Picture & CRT*.

**Scroll speed** — 0.5x to 4x. The value is a **factor**, not a fixed
number of steps: since Build 93 the frontend measures how long a frame
actually takes and sets the repeat rate from that. So slower always
works. **Faster only works up to what your device can really draw** —
and that is deliberate. Asking for more repeats than the picture can
deliver does not make the list faster; the surplus piles up and the
list keeps running after you let go. That is exactly the bug Build 93
fixed.

**3x and 4x (since build 337).** At 2x the frontend usually already
polls as often as your device can draw — there are no more repeats to
be had. The two new levels therefore get faster through **distance**:
while you hold up/down, after the short run-up each step jumps several
rows (up to four), and still only one frame is drawn. The first press
and the run-up stay one row, left/right and page jumps never jump, and
at the end of the list the jump stops on the last entry before it
wraps around as usual.

**Since build 302 the setting actually does something (it did not
always).** Underneath the measurement sat a rigid 40 ms lower bound,
and it cancelled every step above 1.0 wherever a step is **cheaper
than 40 ms**. On one measured device that was the case in three of six
views: a grid step costs 20 ms there, yet input was polled only every
40 — **25 steps per second where 43 were deliverable**. The faster the
drawing got across builds, the more of it vanished behind that bound.
Now the measured time is the lower bound, not a cautious value beside
it; on the same device that is **+71 % steps per second** in the grid
at 2x. The only remaining limit downwards is the frame rate: more than
one step per displayed frame could not be seen anyway.

**At 1x nothing changes.** If you set nothing, you notice nothing —
the change applies only to 1.5x and 2x, that is, to the case where you
explicitly asked for faster.

**Left/right in the list stays at 250 ms, even at 2x.** There a whole
page jumps, and the limit is not the device but you: anyone paging
more than four times a second can no longer read where they landed.
Faster hardware changes nothing about that.

**Since build 307 fast tapping is collapsed.** If you tap up ten times
in quick succession, those ten taps arrive faster than a row can be
drawn (measured at about 47 ms per step). Until now they were worked off
**one at a time** — the list kept drifting for about half a second, and
if you pressed the other direction in the meantime, that one sat
*behind* them. Now the frontend jumps those ten entries in **one** step.
You end up exactly where you would have ended up before — only straight
away, and the other direction takes effect immediately.

**Nothing is swallowed in the process.** If something else sits behind
the identical steps — the other direction, an OK, a back —, that comes
next, ahead of any repeat. And two OKs in a row stay **two** decisions;
only the four directions are ever collapsed.

**Since build 305 the gallery leaves out the cover's area.** Behind
every cover sits a card with a shadow, and until now it was filled
completely — including where the cover covers it again a moment later.
That was not a mistake in the arithmetic but an order: the card was
drawn *before* it was known where the cover goes. For the large boxart
column that swap had been made back in build 234; in the gallery it
never was — and because the saving never applied there, nobody ever
noticed it was missing. Measured, that is **0.5 MB less per card**, or
about 1.3 ms per step on one measured device. The image is byte-for-byte
identical; that is not established by reasoning but by a comparison
across 8,294,400 pixels.

**And the rhythm got steadier (build 302).** What mattered so far was
a rolling average. An average is the wrong quantity for this question:
what is wanted is not the mean but the deadline by which a step is
*almost always* done — a mean is by definition too tight half the
time. Worse, a **single** expensive step dragged the average halfway
with it: measured, that doubled the polling interval (23 → 46 ms) and
took 30 cheap steps to recover. That is exactly what feels uneven. Now
the **second largest of the last eight measurements** counts: a single
outlier moves nothing at all, two do, and a real, lasting slowdown is
picked up after **two** steps — faster than before.

**Measured per direction since build 297.** Up and down cost
systematically different amounts: upwards goes into rows you have just
seen (covers are in memory), downwards into new territory (covers have
to be computed first). Measured on the device: about 69 ms against
284 ms — a factor of 4. Until build 296 both directions shared **one**
measurement; scrolling quickly up and then quickly down asked for four
times more than could be delivered — input stuttered and caught up
late. Each direction now has its own value.

On top of that the frontend notices a **slowdown faster** than a
speed-up: when a step becomes more expensive, the new value counts four
times as strongly. The reason is simple — asking too slowly goes
largely unnoticed, you just press again; asking too fast is the pile-up
above. A single outlier still does not nail the rate down: it moves it
halfway, and the following steps pull it back.

**Folders: first or after the games.** Default is "first", as before.
If a system is mostly games, you otherwise scroll past the folders
every single time.

**Favourites first** gathers a folder's favourites at its top. Off by
default — if you know your list alphabetically, it should not be
reordered on you.

**Game count on folders** — "Hacks [412]", counted through every
subfolder. On by default. It answers "is it worth going in?" without
going in. List view only: in grid and gallery there is only *one* name
under the picture, where it would not be an overview.

## 8r-4. Hiding entries (Build 256)

From the context menu: **Hide this entry**. Works for single games and
for whole folders; on the main page the same entry hides the whole
category (and writes into the same setting as *Arrange the home page*
— not into a second one).

**Nothing on the card is touched.** Hiding is a display matter, not a
deletion. Exactly one file appears,
`/media/fat/frontend/versteckt.json`; delete it and everything is
back.

The overview is in the system menu under *Hidden entries* — there you
see what is gone, bring back single ones or all of them at once.
Without that screen hiding would be a trap: pick the wrong entry and
you would have to know the file exists.

## 8r-5. The button legend (Build 257)

At the bottom centre you get (until build 496 on the right, next to the
network symbol and the clock):

```
A:Open  B:Back  X:Menu  Y:Music
```

**Since build 488 in the lists too**, in every view and in the system
menu, centred as well since build 497:

```
L2:Favorite  A:Start  B:Back  X:Menu  Y:Music      12/300
```

A tells you what happens next: *Start* on a game, *Open* on a folder,
*Select* on a setting. L2 is only shown where it can set a favorite. The
song title runs at the left of the same line. It keeps at least 16
characters next to the legend and scrolls. If there is no room in the
centre, the legend sits on the right next to the number. If that gets tight
too, "Y:Music" goes first, then "L2:Favorite".

**Y instead of L2 for the favorite** (since build 489): the switch *Y button
in lists* under *Input & language* swaps the two in the lists. Y then sets
the favorite, L2 changes the music track, and the legend shows it. On the
main page Y stays on music. Select + Y (view), Select + L2 (filter) and the
keyboard do not change.

**HDMI only.** On a CRT the line is 320 pixels wide, and the clock and
symbol take their share — what is left fits "A:Op". What is checked is
not the display mode but the space actually free: it disappears by
itself when things get tight.

**It yields to a message.** When a status message appears at the
bottom, the legend goes away for as long as the message is there — and
comes back on its own afterwards.

Switch it off in the system menu under *Lists & main page → Button
legend*. On by default: it is there for the people who do not yet know
which button does what.

## 8r-6. The Christmas decoration (Build 342)

From **December 1 to January 6** the frontend decorates itself:

- **Falling snow** on the main page and in the lists, at 30 frames per
  second in even steps (since build 371). **While you scroll, no snow
  falls** (since build 406): the first button press clears it, and only
  after about **one second of rest** does it start again – at the same
  spots it was. That way it costs no time while you scroll (measured on
  the device, lying snow made every press about 19 ms slower). There is none in windows; since build 372 it also snows in attract
  mode. Round flakes in
  three depths on HDMI, deliberately pixel snow with fewer flakes on a
  CRT. Since build 374 libdragend draws the snow (one snow frame used to
  cost 34 ms on the device – the whole tick), and if a frame still costs
  more than a good third of the tick, the frontend drops flakes rather
  than taking time from your input. Holding a button no longer makes it
  flicker (until build 373 it briefly came back between two repeats).
- A **warm-white string of lights** in the margin above the title. If
  you have set the top margin to 0 you get none — it would hang into
  the title.
- A **Santa hat** hanging from the top left of the "M" in "MiSTer" — in
  all six main page views.
- **Random Pick** becomes **Santa's Pick**. If you hid or moved the
  category, it stays where you put it.

<p align="center">
  <img src="../screenshots/preview_18_weihnachten.png" width="560" alt="Main page with the Christmas decoration">
</p>

Set it in the system menu under *Appearance → Christmas
decoration*: **automatic (Dec 1 - Jan 6)** (default), **always on** or
**off**. The setting is stored in `/media/fat/frontend/weihnachten`.

**Does it cost speed?** Hardly. Hat and lights are calculated once and
then just put in place; scrolling the main page costs nothing
measurable for the hat. The snow only moves the small rectangles
around the flakes, never the whole picture, and it does not wait for
the vertical blank — so a button press is not read any later. To keep
it in place while you press, the frontend removes it only in memory
before redrawing and puts it back in the same spot before the output —
on screen it is never gone. The bench always measures without the
decoration; only section W switches it on for itself and measures what
a snow frame and a button press with snow lying cost (since build
371).

## 8r-7. The loading screen (Build 383, new pictures since build 472)

Before a game starts, a small animation with sound plays for about one
and a half seconds – in the style of the system and with the **cover of the
game**, converted to that system's colours:

| System | Picture | Sound |
|---|---|---|
| NES, Master System, Atari and other 8-bit consoles | a tile landscape, the cartridge with the cover drops into the console | slide, clack, power-on plop |
| SNES, N64, Jaguar, PC Engine, Virtual Boy | the cartridge spins in above a plain at sunset, the title bounces | as above |
| Mega Drive, 32X | blue stripes race past, the cover comes in from the side | FM-style sound |
| Handhelds | the cover slides onto the display, in four shades of green on the Game Boy | a ping of its own |
| CD systems (PlayStation, Saturn, Mega-CD …) | CD case with the cover, the CD spinning next to it, a display with track and time | CD spins up, the laser seeks |
| C64 | "LOAD", colourful stripes in the border, the cover builds up in the 16 colours | SID-style loader music |
| Amstrad CPC | tape stripes, the cover appears line by line, black and white first, then in colour | lead tone and data screech |
| Amiga | colour bars and a scroller, the disk with the cover slides into the drive | clack, motor, track by track |
| DOS (ao486) | command line, progress bar, then the cover out of coarse blocks | keys, hard disk, a sound card chord |
| Arcade (`.mra`) and Neo Geo | star field, "INSERT COIN", "CREDIT 01", then the cover | coin drops, counter, short fanfare |

Without a cover, the title of the game takes its place.

<p align="center">
  <img src="../screenshots/preview_21_ladebilder.png" width="860" alt="The ten loading screens, with a made-up cover">
</p>

**Any button skips** and starts at once. Game & Watch has none; the demo
never shows one.

Everything is drawn and generated by Dragend itself – no logo or sound of a
real console. The cover comes from your own collection.

**Setting:** *System → Appearance → Loading screen*: **ON** (default) –
picture and sound; **PICTURE ONLY** – no sound; **OFF** – starts as before.
Stored in `/media/fat/frontend/ladebild`.

**Getting the old pictures back:** create an empty file
`/media/fat/frontend/ladebild_alt`. If the new ones do not run smoothly
twice in a row, Dragend uses the old ones by itself until the next start.

**What it costs:** nothing while scrolling or in games; nothing runs in the
background. Starting a game takes as long as with the old pictures. As soon
as MiSTer loads the core, it no longer shows the frontend's picture – so the
loading screen has to finish first. The log names the kind, duration and
frames drawn per start (`Ladebild: c64 (C64, an) fertig nach 1.71 s, 33
Bilder, …` – 34 is all of them, 20 per second).

**The sounds** are kept as sources in `frontend/sfx_source/lade_*.wav`
(made with `tools/ladebild_klaenge.py`); at start the frontend writes the
ready-to-play files to `frontend/sfx/` – at the set volume. The pictures are
in `frontend/ladeszenen/` (made with `tools/ladeszenen_bauen.py`).

## 8s. ROMs inside ZIP archives

If your ROMs live inside ZIP archives, they are listed normally. An
archive is **a folder like any other** to the frontend: folders inside
the archive become folders, the games sit inside them and start as
usual.

**Nothing is ever extracted**, not even partially - only the table of
contents at the end of the file is read. This works because MiSTer
itself treats an archive in the launch path like a folder
(`path="some/other.zip/path/dummy.gg"` is written exactly like that in
the official MiSTer documentation).

Three deliberate decisions:

- A **broken or half-copied archive** does not break the scan - it is
  skipped silently, just like an unreadable file.
- An **archive without matching ROMs** does not show up at all. Many
  collections keep manuals next to the ROMs as an archive; an empty
  folder for those would only be in the way.
- **Romsets stay romsets.** Neo Geo only counts `.neo` as a ROM
  extension, arcade only `.mra` - the parts inside a romset archive
  match neither, so the archive stays exactly what it was.

---

## 8s-2. Multi-disc games (Build 259)

On PSX, Sega CD and Saturn some games span several discs. With all of
them in one folder, they used to take three lines in the list.

**Now they take one.** "Final Fantasy VII (Disc 1/2/3)" becomes
**"Final Fantasy VII"**, and on launch the frontend asks **"Which
disc?"**.

Only what really belongs together is bundled:

- **at least two parts** — a lone "Game (Disc 1)" keeps its name,
  because the label decides which cover is found;
- **the same folder** — identical names in different places are two
  different collections;
- **the same remaining name** — "Game (USA) (Disc 1)" and "Game
  (Europe) (Disc 1)" are two *versions* and stay two entries.

The order is right beyond nine parts too: **Disc 2 comes before Disc
10**.

**Why no `.m3u` playlists?** Because MiSTer does not support them. An
MGL always points at exactly one file; in the MiSTer forum a core
developer says an m3u implementation would be "fairly awkward given
how things work now", and users report that m3u files cannot even be
selected when loading a CD. Bundling and asking at launch is therefore
not the second-best way but the only one.

**Swapping a disc mid-game** is not something the frontend can do —
the core handles that through MiSTer's own OSD. One tip from the
forum that helps: with the parts in the same folder, the MegaCD core
does not have to reload the BIOS when switching.

Switch it off under *Lists & main page → Bundle multi-disc games*. The
setting is part of the game list's fingerprint, so it takes effect at
the next read.

## 8s-3. The game's manual (Build 263)

When the selected game has a manual on the card, the **context menu**
(X on the pad, F1 on the keyboard) offers **Show manual** at the very
top. The entry appears **only then** — one that says „no manual" for
nine games out of ten would be worse than none.

**The music keeps playing** (since Build 354): the viewer makes no
sound itself, so the frontend no longer stops the music, and when a
track ends the next one starts. Scripts still get the sound card to
themselves – they might make sound of their own.

**We do not ship a viewer of our own.** It is displayed with the
program MiSTer's own Help function uses:

```
/media/fat/linux/pdfviewer   (PDF, a jfbview)
/media/fat/linux/glow        (Markdown and text)
```

Both come with `update_all` (the "linux" filter). Without the viewer
the entry does not appear at all.

**Best via Update All** (build 375): select the manuals under
*Settings → Extra Content* – then they sit exactly where the frontend
looks, with names that match the games. See also "Recommended: box art,
screenshots and manuals via Update All" in section 6.

**Where the files live:** `/media/fat/docs/<core>/…`, a subfolder is
fine, the way the MiSTer collections do it:

```
/media/fat/docs/SMS/SMS Manuals/Ace of Aces.pdf
```

The search covers the core folder and up to three levels below it, and
**skips the Artwork folder** (thousands of images, no manuals). The
name need not match exactly — „Ace of Aces.pdf" is found for „Ace of
Aces (Europe).sms", with the same fuzzy comparison as the covers.

**Nothing is written into `/media/fat/docs`.** That folder is not ours.

**While reading, the frontend hands over the screen** and takes it back
afterwards — the same path a script takes.

**The keys in the viewer (build 268):**

| Pad | Keyboard | Effect |
|---|---|---|
| **L / R** or left/right | Page Up / Page Down | one page |
| up / down | ↑ / ↓ | scroll within the page |
| **A** | Enter | one page forward |
| Tab button (filter) | Tab | table of contents |
| **B** | Esc or `q` | close |

The pad is read **by the frontend itself** and translated into those
keys — since build 269 with a **4 ms** hold instead of 50, i.e. 92 ms
faster per page (before that, paging with the pad felt noticeably more
sluggish than with the keyboard, and that was exactly why). Before, it depended on MiSTer's own pad translation, which did
not always kick in — one user could only page after pressing the space
bar once. The keyboard stays free and works directly, as always.

**If the viewer stops responding, you still get out:** **B** sends it
Escape, and if it does not react the frontend ends it itself after
three seconds. A second press does it immediately.

**Two precautions (Build 267):** the viewer is given `--cache_size=1`,
so it keeps only **one** page in memory — on a device with 1 GB and
scanned manuals that is the difference between "pages turn" and "it
stops". And the frontend waits at most **15 minutes** for it; after
that the viewer is terminated and the page rebuilt, so that a hanging
foreign program never becomes a hanging frontend. Afterwards the text console is wiped **in any
case** and the page rebuilt (Build 264): a console program has
certainly written there, and the login greeting does not necessarily
land at the top where the usual check looks.

**And while you read, the text console stays silent (Build 266).** For
one user the login greeting appeared *in the middle of reading*, on top
of the PDF — no amount of wiping helps there, you would wipe the PDF
with it. The console is therefore put into **graphics mode** for the
duration (the same mechanism X11 uses): the kernel then paints no text
into the framebuffer. Afterwards it returns to text mode, even if the
viewer crashes. Anyone who does not want this creates
`/media/fat/frontend/anleitung_textmodus`.

**And the manual gets its own console (build 268).** A login process
sits on `tty1`. Build 266 made it invisible, but not silent: it **keeps
reading from the same console as the viewer**. Two readers share the
keystrokes — for one user no keys reached the viewer after a few
seconds (the picture stood still), for another the arrow keys appeared
as `^[[A ^[[B` *on top of* the PDF, because the other reader echoed
them. The manual therefore runs on **`tty3`**, where no login process
sits — the same solution every window server uses. It switches back in
every case; if the switch fails, everything runs on `tty1` as before.
Anyone who does not want this creates
`/media/fat/frontend/anleitung_tty1`.

**If the context menu does not open on your pad:** its key is called
*Back to frontend* internally and can be assigned freely under *Input &
language → Configure buttons*. Not all pads report the X button under
the same code.

**What is not possible:** showing the manual *over* the running game.
While a core runs the picture comes from the FPGA, and the Linux
framebuffer we draw into is not on screen at all. For that, **F12 →
Help** remains the way MiSTer provides.

## 8t. Game descriptions (since Build 139)

In the **gallery**, a short description of the game now sits to the
right of the cover — in German when the interface is set to German,
otherwise in English.

It comes from the same artwork database as the covers: next to
`gameinfo.tsv` there is a `synopsis_<xx>.tsv` per language. Only
**German and English** are read; if a German text is missing for a
game, the English one steps in. Measured against the SNES table:
**1,785 of 1,802** games have a description.

### Writing rests while you scroll, too (build 301)

The same goes for the worker thread that packs cover thumbnails and
writes them to the card: **while you hold a key, it pauses.**

That was the single biggest contributor to the *uneven* feel of
scrolling. Packing and writing one thumbnail costs up to **709 ms** on
the device, and the MiSTer has two cores sharing one memory bandwidth.
Measured (bench section L): a sideways step in the grid takes 22.67 ms
on average — but **68.08 ms** at worst. Not slow, but irregular. That
is exactly what comes across as "it keeps recomputing".

Nothing is lost: covers not yet computed are skipped while scrolling
anyway, so the thread is working for **later** — and later is fine. It
resumes the moment you let go. If you hold a key for minutes it starts
after three seconds regardless; it should not be held up forever.

### It stays away while scrolling (build 300)

As soon as you move through the gallery, the description is **skipped**
— it appears the moment you let go (after about a sixth of a second,
the same moment deferred covers show up).

This is not cutting the wrong corner, it is the single biggest item of a
scroll step: the description reaches far down the column, which is why
the whole text column had to be cleared on **every** step — about 650
of the 1201 screen rows. Measured, that is **1.96 MB of copying per
step**, roughly 5 ms on the device, plus 3 ms for drawing the text
itself.

Same approach as the covers since build 134: whatever is too expensive
while moving happens afterwards.

Nothing has to be prepared. It is text, not an image — no decoding, no
thumbnail, no cache. A system's table is read once the first time you
look at it and stays in memory afterwards.

Three deliberate decisions:

- **Gallery only.** The height of the list's boxart column determines
  the size of the pre-computed thumbnails — one extra line of text
  would invalidate the whole cache there.
- **One font step smaller.** Otherwise it would be two or three lines
  at 1080p, i.e. half a sentence. If the text still does not fit
  completely, it visibly ends with `~`.
- **Not read from the card while scrolling.** Same rule as for covers:
  the text appears once you stop.

It can be switched off with the same toggle as the foreign artwork:
*System → Covers & game data → "Foreign artwork"*.

## 8u. Covers while scrolling (since Build 138)

*System → Lists & main page → Advanced → "Cover while scrolling"*, default **off**.

In list view the cover column is skipped while you scroll and only
drawn once you stop — that dates back to a time when a cover could cost
up to 1.2 seconds in the drawing path. The gallery does it more
finely: it always draws and only skips the single image that is not
ready yet.

Turned on, the list behaves like the gallery: a cover that is already
in memory appears immediately. The switch takes effect without a
restart — just flip it and scroll through a large list.

**Since build 320 covers are read ahead.** The list cover is large
(2.7 MB at 1080p), and fetching it from the card takes just under a
tenth of a second on the MiSTer. Up to build 319 that happened inside
the drawing path on every step — which is why the list ran noticeably
slower with the switch on. Now the second CPU core fetches the covers
of the *next* entries in scroll direction while the first one draws:

- **When tapping**, every cover is there when the cursor arrives.
- **With the key fully held**, the list scrolls faster than the
  second core can read. The column then stays empty for some entries;
  as soon as you slow down or let go, the cover is there.

What the ratio is on your device is measured by `--bench` in section
O ("ohne Cover x von y" = without cover x of y).

## 9. Switching language

System -> "Language: English -> switch to German" (or the other way
around to German) switches all visible texts in the frontend - headers/
footers, System menu, quit dialog, boxart info, now-playing. The chosen
state persists across restarts.

## 10. Custom key mapping

System -> "Configure buttons" starts an assistant: it asks in turn for
Up, Down, Left, Right, OK/Start, Back, Open MiSTer menu - just press the
desired button (keyboard or gamepad, any device). If your pad reports the
D-pad as an analog axis (most do), that is detected automatically and
skipped, since that direction then already works natively. ESC cancels at
any time without changing the existing mapping. System -> "Reset to
default buttons" resets everything to the factory setting.

**Motion sensors are ignored (since build 320).** Many pads show up
on the MiSTer as two devices — the pad and its motion sensor (usually
"IMU" or "Motion Sensors" in the name). The sensor has no buttons but
sends thousands of events per second. The frontend no longer opens
it; nothing changes in how you control things, it just is no longer
slowed down. Which devices were skipped is written to
`/tmp/frontend.log` ("Geraet uebersprungen") and listed in the bench,
section L. If a pad stops responding altogether after the update, it
will be listed there — please report exactly that line.

**No more swallowed key presses after startup (since build 321).** In
the first seconds after startup the frontend prepares the cover
directories of every system in the background. Up to build 320 a piece
of that work, once started, ran to completion — a key press that fell
into it had to wait, and nobody read the pad in the meantime. If a
pad's queue in the kernel overflows during that time, the kernel throws
away everything unread, presses and releases alike. That was "the
first seconds feel frozen, inputs get skipped". Now the preparation
pauses every few milliseconds and stops as soon as you press; the pad
keeps being read meanwhile; and should the kernel still drop something,
the frontend re-reads the real state of buttons and d-pad instead of
getting stuck. Every such case is written to `/tmp/frontend.log`
("SYN_DROPPED"), and so is every press that had to wait noticeably
("EINGABE-STAU", with seconds since startup).

**A watcher for the pad (since build 322).** The log showed that the
main loop can be busy at other places too — while drawing, while
entering a category. So that nothing gets lost meanwhile, a dedicated
watcher looks every 0.1 s and reads the pad whenever the main loop is
not doing so. A press may still wait briefly, but it is no longer lost.
In addition the frontend only subscribes to the axes it evaluates —
the right stick's noise no longer arrives at all.

**The preparation after startup runs in the background (since build
323).** Preparing the cover directories reads from the SD card, and
right after power-on that is slow — once it took 2.6 seconds in one go,
during which nothing responded. That work now runs in its own thread;
the controls no longer wait for it.

Since build 446 the **second processor core** does this work, and the
result stays in `/media/fat/frontend/index_cache`. At the next start
Dragend only compares the file names: folders where nothing has changed
are not built again. You can delete that folder at any time; it is
created again by itself.

## 11. Boot animation (startup video)

A small image sequence that is played once per MiSTer boot before the
normal menu appears - not a real video format (the MiSTer has no video
player), but a flip-book of individual images in the same `.art` format
as boxart and background images.

At startup, the frontend detects by itself whether CRT or HDMI menu mode
is currently active, and plays the matching animation - so you can store
different videos/images for the two modes.

1. On the PC (`pip install Pillow`, additionally ffmpeg in PATH for video
   sources), once per mode:
   ```
   # CRT variant:
   python video_to_bootanim.py --video intro.mp4 --out bootanim_crt ^
       --fps 10 --duration 3 --size 320x240

   # HDMI variant (can be a different video/section):
   python video_to_bootanim.py --video intro.mp4 --out bootanim_hdmi ^
       --fps 10 --duration 3 --size 960x540
   ```
   **For HDMI, better not use the full 1920x1080:** the frontend shows
   each image at its actually stored size (centered, with a border)
   instead of forcibly upscaling it to full screen - noticeably faster on
   the rather weak MiSTer processor. `960x540` instead of full
   `1920x1080` plays the animation about 7x more smoothly and still looks
   sharp on a 1080p TV. If a source is larger than the screen after all,
   it is scaled down automatically (but more slowly).
2. Copy the two folders via WinSCP to
   `/media/fat/frontend/bootanim_crt/` or
   `/media/fat/frontend/bootanim_hdmi/` (folder names exactly like this,
   with the underscore suffix).
3. Done - on the next boot, the animation matching the current mode
   appears automatically.

**Set up only one mode?** That works too - if the mode-specific folder is
missing, `bootanim/` (without a suffix, the old structure) is used
instead, if present.

Any key press during playback skips the rest immediately. If no matching
folder exists or it is empty, simply nothing happens.

**Deliberately keep it short:** Each image is decoded on the MiSTer in
pure Python - fast enough without issue for a few seconds of animation,
but not real video playback. Recommendation: 2-4 seconds, 8-12 frames per
second. Longer is possible, but then also lengthens the boot process.

## 12. Stream overlay for OBS (optional)

A web overlay shows in the stream in real time what is currently selected
in the frontend (cover, title, system, now-playing, genre/year, playtime,
RetroAchievements progress, favorite star) - independent of the MiSTer's
video output, so without the CRT/HDMI scaler limit from section 8. The
"menu view" for the stream does not come from the video output, but is
rendered directly in the browser and put on screen by OBS. Each
individual display can be turned on/off separately via the backend
interface.

**Covers in the overlay (fixed in Build 260):** The overlay shows the
same covers as the frontend — in **every** format the frontend itself
reads: our `.art`, **JPEG** and **PNG**, plus the images from a
`gamelist.xml` and from the external artwork database.

Up to Build 259 the stream server had its **own, re-built lookup**, and
that one only knew `.art`. Anyone who had moved their covers to
JPEG/PNG got no image at all in the overlay — neither the large card
nor (since Build 259) the cover beside the achievement wall. It now
asks the same place the frontend asks; there is no second lookup any
more. JPEG and PNG go to the browser **unchanged**, only our `.art` is
converted to PNG.

**While you scroll, the cover waits (since build 483).** It is only fetched once you
stay on a game for about 0.3 seconds. That way the MiSTer has nothing to do for OBS
while you scroll. Until then the space stays empty.

**And since Build 261 from the mixed categories too.** *Recently
played*, *Continue playing*, *Random pick*, *RA hunter* and
*Collections* hold games from several systems; the overlay used to
report the *category's* system key — and there it is empty. It now
comes from the **entry itself**, which brings back not only the cover
but genre, year and RA progress as well.

**Every element switchable individually — and an empty card
disappears (Build 265).** Cover, heading, system, game title, genre,
year, playtime, RetroAchievements, the neighbour list and the music
track each have their own switch. If **nothing** is left to show, the
card itself is no longer drawn — no border, no shadow, no smudge. The
decision is made on what is *really* visible: a field can be empty
because the game has no such data.

**RA achievements in real time:** If a RetroAchievements achievement is
unlocked while playing, the overlay shows it directly - icon, title,
description, points, faded in after 7 seconds and gone again
automatically. No need to wait until returning to the menu. Its own
admin switch, if not desired.

**Reworked in Build 252**, so that it lands as a moment in the stream
and not just as a notice:

- **Several achievements in a row** no longer get lost. The second one
  used to overwrite the first; now they appear one after another, with a
  note of how many are still waiting ("+3 more").
- **The points count up**, from 0 to the value.
- The card **springs back as it enters**, the icon rotates in out of
  depth, and a sheen sweeps across it once.

Anyone with *"reduce motion"* set in their system automatically gets the
plain version from before — the overlay asks the setting.

**Its corner is yours (Build 255):** in the backend under *Popup:
corner*, directly below its switch. Default stays top right, so anyone
who never touches it notices nothing. Placed on the **left** it enters
from the left and carries the accent bar on its left edge. It has a
corner of its own, independent of the info card and of the achievement
wall; put it deliberately on top of the card and that is your call. One
exception: in the same corner as the **wall** it steps aside, because the
wall is tall and the popup in the middle of it would be unreadable.

**The achievement wall (Build 253):** a wall of *all* achievements of the
running game can be shown as well — the unlocked ones in colour, the rest
greyed out, with "74 / 98", the points and a progress bar above.

In the backend under *Achievement wall*: **off by default**, because it
takes up space. Plus a corner of its own (independent of the info card)
and the number of tiles per row, 4 to 24.

Unlock an achievement and **exactly that one tile flashes** and flips
from grey to colour. That is the point of it — otherwise the wall would
just be a table.

Two things worth knowing:

- **The very first time**, the frontend fetches the achievement icons
  from RetroAchievements in the background — for a game with 98
  achievements that takes about half a minute, and the wall fills up as
  it goes. After that the icons stay on the card and it is there at once.
- The wall only appears **while a game with RetroAchievements is
  running**. It disappears when you return to the menu.

**It is there right at game start (Build 254):** previously the wall did
not appear at all for a game where you had **no achievement yet** — and
then did on the next start. The reason: the RA game number came from the
list of games you had already interacted with, and a brand-new game is
not in it. The frontend now finds the number itself in the RA catalogue
of the system and remembers it permanently in
`/media/fat/frontend/ra_spielnummern.json`. The first time per system
that costs one catalogue fetch (a few seconds in the background); after
that the wall is there immediately — at 0 / 98, fully grey, and you
unlock it yourself.

**Visible rows, the rest scrolls (Build 254):** with 98 achievements and
12 tiles per row that is 9 rows — half the screen height on a 1080p
canvas. So next to the tiles-per-row there is a second slider,
**Visible rows**:

- at **0 (default)** the wall is shown in full, as before.
- at **2 to 20** only that window is visible and the wall **scrolls
  slowly from top to bottom** — pausing briefly at each end so you see
  the edges too, then back.
- Unlock an achievement while it scrolls and **the wall drives to that
  tile and holds there for three seconds**. Otherwise it might flash in
  a region outside the window — and then you would not see the flash,
  which is the whole point of the wall.

The setting **survives a change of game** (from Build 255). In Build 254
it was lost as soon as you switched games in the running frontend, and
the wall stood at full height again. It was always saved, it just was
not applied; if you ran into that, the new `stream_overlay.html` is
enough.

**The game title can be switched off (Build 254):** in the backend,
*Show game title*. Off means the whole title row disappears, star and
play time included — useful when the title is already elsewhere in the
stream or the game itself shows it. Cover, category and system are
unaffected and keep their own switches.

**Setup:**
1. Turn on - two equivalent ways:
   - **Directly in the frontend menu** (new, no SSH needed): System ->
     Network & stream -> "Stream overlay: OFF -> turn on". Takes effect
     after a frontend restart, same as the SSH way (the web server is
     only set up at startup) - the menu label says so explicitly.
   - Via SSH:
     ```bash
     /media/fat/frontend/skripte/Frontend_Stream_Toggle.sh on
     ```
   Both ways create the same enable file - without it the web server
   doesn't even start, so existing users notice nothing of it.
2. Restart the frontend (see section 13 for the clean restart procedure).
3. In OBS, add a **browser source** with the address
   `http://<MiSTer-IP>:8080/` (set width/height to your stream canvas,
   e.g. 1920x1080 - the rest stays transparent).

   **Convenience alternative:** `PC-Tools/obs_setup.py` (on Windows via
   double-click on `OBS_Setup_starten.bat`) asks for the MiSTer IP,
   checks the connection and creates a local overlay file with the
   address hard-coded - then in OBS simply select this file as a "Local
   file" instead of the URL. Handy if you want to customize the look with
   your own CSS. Completely optional, the normal URL works just as well.
4. Customize the appearance (position, colors, what is shown) at
   `http://<MiSTer-IP>:8080/admin` in the browser - takes effect
   immediately, without a restart.
5. Turn off again: either the same menu item (now "ON -> turn off") or
   the same script with `off` - then restart the frontend.

Runs entirely on standard Python (`http.server` + server-sent events), no
external packages, as its own background thread next to the normal
frontend loop - binds to port 8080 on the local network. Do **not**
forward it to the internet, there is no authentication. Technical
details: `notizen/STREAM_fuer_Dragrem.md`.

**Showing the frontend in your stream:** use a capture card on the HDMI output.
With the Dragend OSD (section 3b) this also works while you play on a CRT: set
*Menu video* to "HDMI + CRT", then both outputs show Dragend. The former screen
mirror is gone since build 472.

### 12.1 Automatic OBS scene switching (optional)

For anyone with a capture card on the HDMI output: OBS can
automatically switch between two scenes - to the capture card scene
as soon as a game starts, and back to the frontend scene (e.g. with
a camera or other overlays) as soon as you're back in the menu. The
frontend is the only thing that reliably knows exactly when that
happens.

**Prerequisites:**
- OBS' WebSocket server enabled (Tools -> WebSocket Server Settings) -
  port and password are also visible/configurable there.
- Two OBS scenes already created (names are up to you, e.g.
  "Frontend" and "Live Game").

**Setup:** at `http://<MiSTer-IP>:8080/admin` in the "Automatic scene
switching" section - copy the OBS machine's IP address, port and
password from OBS' WebSocket settings, enter both scene names exactly
as in OBS, turn on "Enabled". Takes effect immediately, no restart
needed.

Runs completely fault-tolerant: if OBS is unreachable, misconfigured,
or the feature is simply disabled, the scene-switch attempt is just
skipped - the actual game launch or return to the menu is never
affected or delayed by it.

**The password (since build 480)** stays on the MiSTer. The overlay tells the settings
page that one is saved but no longer names it. If you leave the field empty, it stays.
Before that, any device on the home network could ask for it.

### 12.2 Input display (since build 473)

Shows a pad in your stream and what you are pressing on it. Switch it on at
`/admin` under *Tasten-Anzeige* (the page is in German), where you also set
corner (*Ecke*) and size (*Größe*).

- The pad looks like the one of the system: NES, SNES, Mega Drive, Master
  System, Game Boy, GBA, PlayStation, TurboGrafx-16, Neo Geo, N64, Saturn.
  Arcade games show the button names, everything else a generic pad.
- Dragend reads which button is which from the MiSTer's own mapping files. If
  you remapped the buttons in the core, the display still matches.
- The pad appears with the first button press in the game, up to two at a time.
- **Nur ein Pad zeigen** (show only one pad, since build 482, off by default): only
  the pad that was pressed last is shown. Useful if you use a different pad for
  Dragend than for the game. Switch it off for two players.
- **Pads on SNAC adapters** are wired straight to the FPGA, Linux never sees them.
  Since build 481 there is a beta for them, see below.
- A keyboard is only shown if it is mapped as a pad on the MiSTer, and then
  only the mapped keys.
- It only costs computing time while a game runs and the overlay is open.

**SNAC pads (beta, since build 481).** Switch it on at `/admin` under *SNAC-Pads
anzeigen (Beta)*, it is off by default. Dragend reads the buttons from the memory
of the running game, so it shows what the game itself has read.

| System | Core | Finding the pad |
|---|---|---|
| PlayStation | RA core | automatic |
| N64 | RA core or normal core | automatic if the game uses the usual pad routine |
| Saturn | RA core or normal core | teach it |
| SNES, Mega Drive, Mega-CD, 32X, Master System, TurboGrafx-16, Atari 7800 | RA core | teach it |
| NES | RA core, only without achievements loaded | teach it |
| Neo Geo and handhelds | – | no SNAC port |

- **Teaching** is done once per game: start the game with the SNAC pad, open
  `http://<MiSTer-IP>:8080/steuern` on your phone, go to a spot where you can play
  and press *Learn*. The page then names one button after the other. Hold each one
  until the next one comes. Skip what your pad does not have. Dragend remembers the
  result (`stream_snac.json`).
- **If it finds nothing,** the next try searches the whole memory. The game must not
  be paused.
- **Hardcore:** in RA games with achievements the display stays off while hardcore
  is on, because RetroAchievements does not want a program reading along there. It
  works in softcore. On N64, Saturn and Atari 7800 it always stays off in the RA
  core with hardcore.
- **After the start** Dragend waits up to 45 seconds so that the game can load its
  achievements first. On the PlayStation the search then takes another 5 to 30
  seconds.
- Dragend shows the first pad. So far the PlayStation has been checked, the other
  systems have not been tried on the device yet.

### 12.3 Timer and death counter (since build 473)

Switch on either one at `/admin` under *Timer und Todeszähler*.

- **Use them** at `http://<MiSTer-IP>:8080/steuern` on your phone or in the
  browser, with large buttons. Or in Dragend PC on the page *Streamer* (from 2.1).
- **On the pad,** if *Auch am Pad bedienen* is on: hold Select and add a direction for
  a good half second. Up: one more death. Down: one less. Right: timer on or
  off. Left: timer to zero. The game receives the buttons as well.
- **The timer** runs by hand or along with the game. With the game it pauses in
  the menu and starts over for a different game.
- **The death counter** keeps its count per game, across restarts too
  (`stream_zaehler.json`).

### 12.4 Chat decides (since build 473)

Enter the name of your Twitch channel at `/admin` under *Chat-Abstimmung*. Random Pick
then has the line *Chat decides*. Your viewers vote in chat with **1**, **2** or
**3** for which of the drawn games starts.

- The count is shown on the TV, on the CRT and in the overlay.
- Everyone has one vote, the last one counts. A tie is decided by lot. If nobody
  votes, nothing starts.
- Duration: 15 to 180 seconds, 60 by default. Esc cancels.
- Dragend only reads along, without a login and only during the vote. It writes
  nothing to the chat and does not store who voted for what.

**Single parts as their own browser source:**
`http://<MiSTer-IP>:8080/?nur=pad`, likewise `karte` (card), `zaehler`
(counters), `wahl` (vote) and `erfolge` (achievements). That way each part sits
where you want it in OBS.

## 13. Troubleshooting

**Report a bug (since build 356).** **System → Backup & help → Report a
bug** packs everything needed to track a problem down into one file:
`/media/fat/frontend/fehlerbericht/Dragend_Fehlerbericht_<date>.zip`.
It holds `info.txt` (build, Python, kernel, memory, free space, drives,
resolution, number of games and categories, the names of your settings
files – not their content), the log of this session
(`/tmp/frontend.log`), the end of the crash log
(`/media/fat/frontend_crash.log`) and, if there is one, the last bench.
**Blacked out before packing:** the RetroAchievements name and key, the
OBS password and anything that looks like `password=…`, `token: …` or
`?y=…`. Fetch the file from the SD card on your PC or over the network;
the last five reports are kept. No SSH needed. Tip: create it right
after the problem – the log in `/tmp` is gone after a restart.

**Stutter log (since build 429).** If Dragend stutters now and then, it
measures that itself: when handling a button takes longer than 80 ms,
the log gets a `RUCKLER:` line (where the drawing time went). Create the
empty file `/media/fat/frontend/ruckel_protokoll` and a `RUCKEL:` line
follows – **who** was computing at that moment: Dragend per background
task (e.g. `titelzahl 80`), the whole system on both cores, waiting for
card or USB, and other programs. **Since build 430** it also says
**where** Dragend was computing (`Haupt bei: …` – function, file and
line, from samples every 10 ms), and when something holds Python for
more than 150 ms (one long call that stops everything else), a
`GIL-STAU:` line names the culprit at once. Without the file it costs
nothing; with it a few reads from `/proc` per button (in memory, not on
the card) and a small sampler in the background (**since build 431**
it keeps running after a clock jump, too). **Since build 432** a page
build stops loading pictures from the card as soon as a button is
waiting – the button is handled at once, and the missing pictures come
with the next redraw when things are quiet. Preparing the picture
indexes in the background also pauses while a page is being drawn.
**Since build 433** the main page gallery no longer rebuilds the whole
picture when the strip moves to its next page, the Christmas decoration
is only painted when something beneath it changed, and a background
loader of its own preloads the category pictures of the chosen view,
without stopping when you scroll. **Since build 438** Dragend rebuilds
its categories (for instance when the RetroAchievements data arrives
shortly after startup) without reading the game list from the file
again, as long as the folders have not changed; the log then shows
`Spieleliste aus dem Speicher` followed by `Kategorien neu aufgebaut
(Anlass: …, … ms)` – what triggered the rebuild and what it cost.
**Since build 439** Dragend no longer asks the card itself whether the
thumbnails of the next entries exist while you scroll – the loader
thread does that on the side. And thumbnails from before build 201
(zlib-packed, about a megabyte for a large cover) are converted once to
the much smaller JPG: two minutes after startup, in the background, at
the lowest priority, paused while a game runs. The log shows
`JPG-Umstellung der Miniaturen: FERTIG j=… s=…` (`j` converted, `s`
already JPG, `k`/`b` stay because JPG does not pay off there).
Afterwards the marker `.jpg_umgestellt` sits in the thumbnail folder and
the run does not come back. **Since build 440** only the redraw in idle
time stops when a button is waiting – a build you trigger yourself
(switching views, scrolling) loads all pictures again, as up to build
431. A redraw that was stopped comes back in the next quiet moment. And
only the category pictures of the view the main page is in stay
protected in memory (at most half of the picture memory when covers
need room); those of an earlier view make room for game covers again.
**Since build 441** the key sound costs next to no time (before, without
music, every button press started a program and held Dragend up), and
cover download, thumbnails and the JPG conversion stand still while you
browse: they continue two seconds after the last button. If you keep
browsing while watching, "FERTIG" therefore takes longer.
How:
create the file (e.g. over the network share or `touch
/media/fat/frontend/ruckel_protokoll`), restart Dragend, use it normally
for a while – where it stutters –, then *System → Backup & help → Report a
bug* and send the report. Delete the file again afterwards.

- **The key-mapping assistant freezes while configuring "Open OSD" / the
  screen goes black with a login prompt**: F9 is reserved on MiSTer for
  switching between console and graphics mode - if your pad sends a real
  F9 (e.g. via a Home/Guide key), the kernel probably intercepts it
  before our process sees it. The assistant therefore has a time limit
  (20s, skips the query instead of waiting forever) and generally rejects
  a captured F9 as a mapping. If it still occurs: share
  `tail -60 /tmp/frontend.log` right afterwards.
  **For the same reason the frontend does not use F9 itself** - the view
  switch is on **F10** (section 8r).
- **After a file update** (new version installed): simply run
  `/media/fat/frontend/skripte/Frontend_Update.sh` via SSH, or restart the
  MiSTer. The script ends the old instance cleanly and restarts
  automatically.
- Frontend doesn't start / doesn't respond: check whether an instance is
  already running: `cat /tmp/frontend.lock`. End it with
  `kill $(cat /tmp/frontend.lock)`, then `rm -f /tmp/frontend.lock`. (On
  the MiSTer there is no `pkill`/`pgrep` - always use the
  `kill $(cat ...)` route.)
- Screen stays stuck in the MiSTer OSD at boot, but music is already
  playing: should be fixed (the screen switch used to happen after a
  possibly slow scan instead of before it). If it still occurs,
  `/tmp/frontend.log` helps with the search.
- Emergency stop for autostart problems: `touch /media/fat/frontend/disable`
  and restart (to reactivate: delete the file again).
- Diagnostics: `/tmp/frontend.log` logs devices, actions and errors
  (limits itself automatically to about ~512 KB so the mostly RAM-based
  `/tmp` storage doesn't fill up):
  ```bash
  tail -50 /tmp/frontend.log
  ```
- Never start long programs via the WinSCP command line (the console
  reports "no more data" after 15s and the cancel button kills the
  process) - always use a real SSH session (`ssh root@<MiSTer-IP>`).

## 13b. MiSTer Linux from 2026-09-07 (kernel 6.18)

The MiSTer Linux update of **7 September 2026** raises the kernel from
5.15.1 to 6.18.x and changed how the framebuffer is accessed. This is
not specific to this frontend: **Degauss**, the **Zaparoo Frontend** and
**Console Mode** all had to follow. Dragend runs on both kernels - there
is nothing to set. This section is here for the case where something
does go wrong.

The new kernel shows itself with this line in `dmesg`:

```
fb0: sys_fillrect: framebuffer is not in virtual address space.
```

**On exit: the first F12 does not arrive.** When leaving, the frontend
sends an F12 so MiSTer brings its OSD back. On 6.18 that first F12 does
not get through - without a countermeasure you are left with a black
screen and a blinking cursor, followed by the login greeting. The
frontend therefore checks **MiSTer's CPU load** to see whether the OSD
really is there, and retries up to three times:

```
Exit: injiziere F12 (1/3)
Exit: MiSTer bei   1% - das OSD ist NICHT gekommen, fasse nach
Exit: injiziere F12 (2/3)
Exit: MiSTer bei 100% - das OSD ist da
```

**The same on startup, with F9.** After booting, MiSTer sets up the
framebuffer **several times** (in one device's `dmesg` at seconds 3, 41,
48 and 51). Knocking once, early, means knocking at a door that does not
exist yet - the symptom was *"I am stuck in the OSD and can hear the
frontend's music"*. On **kernel 6 and newer** the frontend therefore
switches the console mechanics on automatically: the F9 is repeated, a
guard clears foreign output from the picture, and console blanking stays
off. On 5.15.1 **nothing changes**.

Both can be forced without waiting for a build:

```bash
touch /media/fat/frontend/konsole_mechanik_an     # always on
touch /media/fat/frontend/konsole_mechanik_aus    # always off
```

Which way was taken is in the log:

```bash
grep Konsole /tmp/frontend.log
# Konsole: Mechanik AN (Kernel 6.18.38-MiSTer)
```

**If the screen stays black anyway**, run the framebuffer probe - it
takes two minutes, changes nothing and says in plain words what the
cause is:

```bash
/media/fat/frontend/skripte/Frontend_FB_Probe.sh
```

## 13c. Backup & move (since build 356)

**System → Backup & help → Backup & move to a new card** → **Back up now**
saves everything Dragend remembers about you – ratings, favorites,
collections, play times, bookmarks, saved filters, hidden entries and all
settings – into one ZIP file:
`/media/fat/frontend/sicherung/Dragend_Sicherung_<date>.zip`.

**What is left out, and why:**

- **Credentials** (`retroachievements.cfg` in the frontend folder with
  the RA name and key, `stream_config.json` with the OBS password). A
  backup is meant to be carried around; after a move you enter the key
  once more. MiSTer's own `/media/fat/retroachievements.cfg` is never
  touched.
- `cover_basis.txt` (read only), whatever belongs to **this** card (CRT
  marker, seen cores, "first setup done" – on a new card the setup
  should run) and caches Dragend rebuilds itself.
- Subfolders (covers, thumbnails, backgrounds) – large and reloadable.

**Restore:** pick a backup in the same list, press **A**, then **A**
again to confirm (B cancels). Afterwards everything is **as it was** –
a switch that is on today but was off back then is off again. Dragend
first backs up the current state itself ("before restore", the last
five are kept), so any mistake can be undone. A broken or foreign file
stops **before** anything is changed. Then the MiSTer restarts so that
everything takes effect.

**Moving to a new card or a second MiSTer:** install Dragend there, copy
the ZIP from the old card into the same folder `frontend/sicherung/` on
the new one, then **Backup & move** → pick the backup → A twice.

**Automatic (since build 357).** The second line on the screen,
*"Automatic (every week and before each update): ON"*, means you do not
have to remember it:

- **Every week** Dragend backs up the settings by itself – about a
  minute and a half after startup, and only when things are quiet: the
  MiSTer menu is in front (no game loading from the card) and you have
  not pressed anything for a few seconds. Until the clock has been set
  from the network it rather waits a week than create a backup with a
  wrong date on every start.
- **Before every update** the installer backs up the settings
  (`Dragend_vor_Update_…`).
- The last **four** weekly and the last **three** update backups are
  kept; in the list they are dimmed and marked "automatic" or "before
  update". Backups you made **by hand** are never deleted.
- **A** on that line switches the automatic backup off and on again.

## 13d. Bring back the previous version (since build 357)

If a new build does not run well, **System → Start & updates → "Bring back
the previous version"** restores the previous one: the top line shows
the installed build, below it every saved version. Pick one, press
**A**, then **A** again to confirm (B cancels). The MiSTer restarts
afterwards. **Ratings, favorites and settings stay as they are** – only
the program files come back.

**When versions are saved:**

- **Before every update** – the installer saves the running version
  before it overwrites anything (`Frontend_Install.sh`,
  `Frontend_Install_Remote.sh`, `Frontend_Install_Offline.sh`). It uses
  the code of the **new** package, so it works from the first update
  on. If saving fails, the installation still goes on.
- **Once per version by Dragend itself**, shortly after startup when
  things are quiet – for every other way onto the device (WinSCP, an
  older installer).

One ZIP per build in `/media/fat/frontend/rueckfall/`; the last
**three** are kept. They hold `frontend.py`, `fe/`, the scripts and
`libdragend` – no pictures, no data.

**If Dragend does not start at all:** MiSTer menu → **Scripts →
Frontend_Rueckfall**. The script shows the installed and the previous
version and asks once (J or Enter: bring back, any other key: cancel);
then the MiSTer restarts. It only needs Python, not the frontend.

**And forward again:** before restoring, Dragend saves the version you
come from. Afterwards it is "the previous one" in the list – restoring
once more takes you back to the new state.

## 13e. Back up game saves (since build 369)

*Backup & move* (13c) backs up what Dragend remembers – your **game
saves**, however, belong to MiSTer itself, in `/media/fat/saves/` and
`/media/fat/savestates/`. They are the one thing you cannot download
again. **System → Backup & help → Back up game saves** copies them to a USB
stick, a USB drive or your NAS:

- **Back up now** – the first time, Dragend asks **where to** (every
  plugged-in USB drive and mounted network share is offered; never the
  card itself). Only what changed since last time is copied.
- **Target** – choose another drive.
- **Automatically every week: ON/OFF** (default OFF) – once a week, when
  idle (nothing pressed for a minute) and only if the target is plugged
  in. It runs in the background, a short message says what was added.
  Starting a game stops a running backup between two files – the rest
  follows next time.
- **Restore one save…** – pick the system, then the save; next to it
  stands how it compares to the card (*same*, *card older*, *CARD
  NEWER*, *not on card*).

**On the target** everything is in `Dragend_Spielstaende/`: `aktuell/`
mirrors your card, `alt/<time>/` keeps the versions that were replaced
(the last ten runs).

**So that nothing gets lost:**

- Nothing is **ever deleted** on the target. Delete a save on the card
  and it stays in the backup.
- When a save in the backup is replaced, the old one moves to `alt/`
  first – a broken save never overwrites the last good one.
- Restoring works **one save at a time** with a question, where **"No"
  comes first**. If the save on the card is **newer** than the backup,
  Dragend asks a second time. The card's version is put on the target
  under `alt/…_vor_zurueckspielen/` first – even a mistake can be undone.
- If the target has too little space, nothing is copied and Dragend
  says so.

The setting is stored in `/media/fat/frontend/spielstaende.json`.

## 13f. Storage (since build 369)

**System → Backup & help → Storage overview** shows every drive at the top – the
card (SD), USB drives and mounted NAS shares – with free and total space
and a bar. With less than a tenth free it is shown in red: **almost
full!**

Below, how much **each system** takes (largest first), with the number
of files and the drive it is on – even when a system is spread across
card **and** USB. `saves` and `savestates` have rows of their own.
Counting runs in the background; with a large collection or over the
network it takes a while, the list fills up as it goes. Up/Down scrolls,
**B** goes back and stops the counting. Nothing is written.

**When the card is full (since build 423).** Dragend writes its files –
play time, diary, favourites, recently played, achievements and all
settings – all or nothing: first into a `.tmp` file, then it is swapped
in. If there is no space left, the old state stays instead of an empty
file being left behind and a setting suddenly being back on its default.
Of course nothing new reaches the card at such a moment – making space
helps.

**Clean up (since build 442).** When you deleted games, their covers and
thumbnails used to stay. **System → Backup & help → Clean up** finds them
and shows number and size per system. **OK** sets or clears the tick,
**Right** shows the names, the top row cleans up after asking.

- **Covers** go to a bin (`/media/fat/frontend/papierkorb`). In the same
  menu you bring everything back or empty it for good – only emptying it
  frees the space.
- **Thumbnails** are deleted right away: those of the covers removed, and
  old ones that match no current cover and have not been used for 30
  days. If one is needed after all, Dragend makes it again. Only the
  store of the mode you are in (HDMI or CRT) is looked at.
- **If a drive is missing** (USB, NAS) that had games on it before,
  everything belonging to it stays – and so do all thumbnails. If the
  folder is really gone, say so with **OK** on the grey row.
- If more than half of a system's covers have no game, the row is orange
  and **not** ticked: it may be a whole cover pack, or a drive Dragend
  has never seen.
- Games, `/media/fat/docs` and pictures next to the ROMs are never
  touched.

Nothing is deleted by itself. When games have gone, Dragend says so once
in the status line.

**Delete games (since build 451).** Off by default. Allow it once under
**System → Games & cores → Delete games**, then **X** on a game offers
**Delete game …** – for consoles, computers and arcade.

- You first see which files it is and how big they are. If there are
  several versions, you choose: only this one or all of them.
- **It goes to a bin first**, on the same drive (`dragend_papierkorb`).
  Under **System → Games & cores → Game bin** you bring it back or delete it
  for good. Only emptying the bin frees the space.
- **Save games always stay.** All discs, the tracks of a `.cue` and the
  music of MSU-1 games belong to the game.
- **Arcade:** many games share ZIP files. Dragend reads all `.mra` files
  first and leaves every ZIP that another game names. Since build 454 it
  remembers this (`mra_zips.pkl` in the frontend folder) and next time only
  reads what is new; the first reading happens while you are not pressing
  anything. Update All may download deleted arcade games again.
- **Not possible** for an archive with several games, for DOS hard disk
  images and for links. Dragend then says why.
- The covers stay until you use **Clean up**.
- **Since build 454 it is almost instant:** Dragend takes the game out of the
  list instead of reading the system again. It only reads again when the
  folders change because of it (such as a folder with just one game left) or
  when games have been added in the meantime.

## 13g. First aid (since build 377)

**System → Backup & help → First aid** is for anyone who doesn't know what
is wrong. The frontend checks and shows a list, worst first: red
**[PROBLEM]**, yellow **[TIP]**, green **[OK]**. **A** shows for each
point what to do, **B** goes back. **Nothing is changed** – no file is
moved, renamed or deleted; the text says what to change (usually on your
PC or via Update All).

Checked are: no games (where MiSTer looks: `games/<system>` on card, USB,
network); games in the wrong place (folders like `roms`, `Spiele`,
`Emulation`, or `Games` instead of `games` on a case-sensitive USB drive);
wrongly named system folders (`games/Super Nintendo` instead of
`games/SNES`); since build 382 `SMW_HACKS` and `ZELDA_MSU`, which belong
**inside** `games/SNES` – next to it (`games/SMW_HACKS`, or at the top of a
USB stick) is a problem because nobody looks there; inside `SNES` but
named differently (`SMW Hacks`, `Zelda Randomizer`, `ALTTPR` …) is a tip
because the games then show up in the normal SNES list; with the
SNES_Tracker core on the card also Zelda randomizer ROMs lying loose in
`games/SNES` (names like `ALttPR - …`, `ALttP - VT_…`, `z3r…`) – the SNES
ALTTP Tracker category only shows `ZELDA_MSU`; arcade `.mra` without `games/mame`; covers (a sample of 20
games per system – none or few → best via Update All); a drive with less
than 5 % free; internet; since build 456 damaged programs in `Scripts` –
until build 455 our installer damaged other people's programs there whose
names end in `.sh` (such as `gamesmenu.sh`, `remote.sh`, `zaparoo.sh`); they no
longer start ("Bus error") and have to be downloaded again, e.g. from mrext or
Zaparoo. It reads shallowly
and with a cap (two folder levels, at most 500 files per folder); the
result is also written to the log (`ERSTE HILFE:`).

**Update All in the frontend (since build 377):** *Load box art* and
step 4 of the setup show the tip to take box art, screenshots and manuals
from Update All (Settings → Extra Content); *Check thumbnails* does so
when a category has no covers at all.

## 13h. After the MiSTer update of 3 Dec 2026

That update brought a new MiSTer main program and a new Linux. Two things
you may notice:

**Since build 385: the cause found – the index in the launch file.** The
new main program wants the launch file's `<file … index="N">` to be
exactly the number of the load entry the core itself assigns (its
`CONF_STR`: `FS1,…` → 1, `FS,…` without a digit → 0, `S0,…` → 0). If it
does not match, nothing is loaded; before, it simply took the first
entry. Dragend wrote – like the MiSTer documentation – NES 1, SNES 0,
GBA 1, 32X 1. Correct are NES 0, SNES 1, GBA 0, 32X 0; also checked and
corrected: Lynx, ColecoVision, Game & Watch, Astrocade (0), Jaguar (`f`,
1), 3DO and CD-i (`s`, 0). Remembered entries (recently played, random
pick) get the right number on start (log `write_mgl: type/index …`). The
stopgap via the RA core (below) is therefore **OFF** from build 385. Super
Game Boy already used the right number (1) – if it still does not load,
the index is not the reason.

**NES and SNES load no game from the frontend.** With the main program of
3 Dec, a launch file (MGL) loads the NES or SNES core but not the game;
with a program like Dragend running alongside, the MiSTer sometimes
reboots. The OSD and the **RA core** (its own main program `MiSTer_RA`)
are not affected, nor are other systems. **Since build 378 the frontend works around it
itself:** if you choose the standard or netplay core for NES or SNES, it
starts the game via the RA core (log `write_mgl: UMGEHUNG ...`). This
applies while *System → Games & cores → Advanced → NES/SNES via RA core* is
**AUTO** (the default up to build 384, OFF since build 385), an RA core is on the card and the main program
carries a version from 261202 (`$VER:` in the program; if it cannot be
read, it counts as affected). Once MiSTer has fixed it, switch the option
**OFF**. Netplay cannot work via the RA core, of course. Since
build 377 the launch file also always names the exact core
(`_Console/SNES_20260823` instead of `_Console/SNES`).

**L+R+Start+Select no longer works on any system.** The new Linux runs
some pads (e.g. 8BitDo in Xbox mode, named "8BitDo Ultimate Wireless /
Pro 2 Wired Controller") through the Xbox driver. It creates no hidraw
node, and usbmon is not built in – while a game runs, no program except
MiSTer sees the buttons via hidraw. D-input and Switch mode didn't help
either. **Since build 380 the frontend reads the combination
differently:** through the key state of every device (EVIOCGKEY), which
MiSTer's lock does not affect – so it works with every pad, also in Xbox
mode, wired, via receiver or Bluetooth. Recognised are the gamepad layout
(L, R, Select, Start – Xbox, Nintendo, most pads) and the "joystick"
class layout (buttons 7, 8, 11, 12 – some D-input pads). The log then
shows `Start+Select+L+R am Pad (Tastenzustand, Gamepad)`. A pad on
**SNAC** stays out of reach; there use F1 on the keyboard or Home → OSD →
exit the core. The hint after the game from build 377 is therefore gone
again.

**Pads by their OSD mapping (since build 395).** If you mapped a pad in
the MiSTer OSD under *Define joypad buttons*, the frontend reads that
mapping too (`/media/fat/config/inputs/input_<vendor>_<product>_v4.map`,
read only). This helps pads that do not report Select and Start under the
usual numbers – e.g. a receiver in PlayStation Classic mode ("Sony
Interactive Entertainment Controller", 054c:0cda): Select, Start, L, R,
L2, R2 and the four face buttons then act in the frontend as you set them
in the OSD. Pads with the usual numbers (Xbox, Switch, 8BitDo …) stay
exactly as before in the menus. For leaving a game the frontend takes L,
R, Select and Start from the mapping. **If your OSD itself sits on
buttons of the combination** (e.g. Select+Start), L+R+Select+Start would
open the OSD as well – then this pad uses **L + R + Select, held for one
second**. *First aid* names it per pad. If you prefer all four buttons,
set the OSD to "hold a button" in the OSD. Without an OSD mapping the
frontend recognises a PlayStation Classic pad by itself (L, R, Select,
Start = buttons 7–10).

**Pad buttons as in the OSD (since build 434).** Since this build
**every** pad with an OSD mapping follows it in the menus too, not only
pads without Select/Start. If A sits on the right button in the OSD
(Nintendo style, e.g. on an 8BitDo), the right button confirms in the
frontend and B (bottom) goes back. X and Y, L2/R2 (also as analog
triggers) and the d-pad come from the mapping as well, even when they sit
on buttons or an unusual axis there. The switch is under *System → Input
& language*: **"Pad buttons as in the OSD"**:

- **automatic** (default): on, unless you already changed things in the
  frontend yourself, i.e. turned on "Swap confirm/cancel" or saved pad
  buttons of your own with *Configure buttons*. Then everything stays as
  before, so your setup is not mixed up. The line shows what applies
  right now: "automatic (on)" or "automatic (off)".
- **ON**: always as in the OSD.
- **OFF**: as up to build 433.

The mapping file is only read, never written. *Reset to default
mapping* sets the switch back to automatic.

**Leaving a game on the pad: L+R+L2+R2 (since build 396).** Some
receivers catch Select combinations themselves: an 8BitDo receiver in
PlayStation Classic mode disconnects and reconnects on L + R + Select
(with or without Start) – at that moment the pad does not exist for the
MiSTer, no combination with Select can arrive. So *System → Input &
language* has the item **"Exit on the pad"**:

- **automatic** (default): pads in PlayStation Classic mode use **L + R +
  L2 + R2** (all four shoulder buttons, hold briefly), all other pads
  L + R + Select + Start as before.
- **L+R+Select+Start**: for all pads.
- **L+R+L2+R2**: for all pads; on pads with analog triggers (Xbox style)
  L2/R2 count as pressed from halfway.

If your OSD sits on one of the buttons of the combination, that button is
left out and the combination is held for one second. *First aid* names
the combination for every pad that does not use L+R+Select+Start.

**Stuck in the OSD without a keyboard (fixed since build 395).** The
frontend switches the picture with an F9. Without a keyboard that F9 used
to go to the pad's "Consumer Control" interface – which cannot send F9 at
all, so you stayed in the OSD while the music already played. Now the
frontend only takes a device that can really send F9; if there is none,
it creates its own virtual keyboard ("Dragend virtuelle Tastatur").
Also, after returning from a game the F9 is repeated like at start-up
while MiSTer still shows its menu (log `F9 zur Absicherung nach der
Rueckkehr`).

**German quotation marks, dashes and arrows** are drawn as `"`, `-` and
`>` since build 377 – some explanations showed question marks before.

## 13i. Network & Bluetooth (since build 386)

**System → Network & stream → Network & Bluetooth** shows the state at a
glance:

- per LAN port: connected or not, with IP address,
- per WiFi stick: network name, IP address and signal (in dBm – closer to
  0 is better) – or "no WiFi stick detected",
- whether a Bluetooth adapter is detected.

Below are two entries that start **MiSTer's own tools** – on the console
like any script, then back to the frontend:

- **Set up WiFi** starts `/media/fat/Scripts/wifi.sh` (scan, country
  code, password, diagnostics). If it is missing, Update All brings it
  back.
- **Pair Bluetooth pad** starts `btpair` – only when an adapter is
  detected. Pairing also works in the MiSTer menu with F11 or by holding
  the OSD button.

**Check again** reads the state once more (e.g. after plugging in a
stick). The frontend itself neither reads nor writes the WiFi file – only
MiSTer's script does.

**When a script has finished** (since build 459), a panel appears at the
bottom: "Script finished - press any key"; after an error it has a red border
and shows the code. The script's output stays visible above it until you press
a key or a pad button. This applies to every script you start from Dragend.

**Menu button while a script is running:** Under the Dragend OSD the menu then opens on
top, and the script keeps running behind it. The same button closes it again. For
installation, update and rollback, Dragend has brought the script back to the front by
itself since build 486, so that no question stays hidden. To switch this off, create the
empty file `/media/fat/frontend/skript_vorn_aus`. At the end of an installation it
continues by itself after 20 seconds, even without a key press.

**Login screen instead of the update:** Up to build 494, `login:` could appear after a few
seconds when updating under the Dragend OSD. The update carried on behind it and restarted
at the end. Since build 495 it stays on the screen.

## 13j. Browser management (since build 387)

A page for PC, tablet or phone in your home network – nothing to install.
Switch it on under **System → Network & stream → Browser management** (default
OFF); the line then shows the address, e.g. `http://192.168.178.160:8090`.
It is also shown under *Network & Bluetooth*.

**What the page can do (first stage):**

- **Games per system** – read directly from the card, the way MiSTer looks
  for them (`games/<system>`, on USB/network also `<system>` at the top),
  with sub-folder and size; search field.
- **▶ On the TV** starts the game on the MiSTer – the normal way (the
  system's core choice, recently played, loading screen). A request that
  arrives during a game expires after 30 seconds. ZIP files are started on
  the TV from the list.
- **Add ROMs** – drop files on the field or click; the target is the
  system folder (if missing, `games/<system>` is created on the card) or a
  sub-folder. Only the system's extensions and `.zip`. If the file already
  exists, the page asks; it is only replaced on request, and the old file
  goes to the trash.
- **Delete** moves a ROM (after asking) to the **trash** of its drive:
  `<drive>/dragend_papierkorb/`. In the *Trash* tab: restore, delete
  permanently one by one, or empty the trash – both after asking.

The ROM watcher updates the lists on the TV by itself.

**Since build 388 – per game (click the name):**

- **Cover:** view the current one and upload your own (JPG or PNG, up to
  10 MB). It goes into both cover folders (`art_hd` and `art`) so it wins
  at any resolution; an existing cover of the same name is not deleted
  but kept aside (`<name>.<ext>.dragend_alt` – renaming brings it back).
- **Display name:** correct it, e.g. "Legend of Zelda, The" → "The Legend
  of Zelda". The file on the card stays as it is; the name is stored in
  `/media/fat/frontend/eigene_namen.json`. *Use file name* takes it back.
- **Favourite:** the star (also right in the list) – just like the
  favourite button on the TV.

The frontend takes the changes over at once and redraws.

**Since build 389 – *Covers* tab:**

- **Covers per system:** how many games, how many with a cover, how many
  without – with a bar. It counts what the frontend would find too (own
  cover folders, gamelist, external databases, base game).
- Clicking a system shows the **games without a cover**; each row has
  *Choose image* for a single cover.
- **Many covers at once:** drop images (JPG/PNG) onto the field. The page
  matches them by file name – *exact* (same name as the ROM) or *similar*
  (same name without brackets and punctuation, e.g. "Super Mario World
  (Europe).png" to "Super Mario World (USA).sfc"; a game without a cover
  is preferred). You see the proposal, can untick single ones and then
  upload them all – stored like a single cover.
- **Fetch missing on the MiSTer** starts the box art download
  (`mister_boxart.py`) for this one system in the background – with the
  cover size of the current resolution (CRT or HDMI), fetching only what
  is missing. The page shows the progress; afterwards the frontend picks
  up the new covers by itself. Only one download runs at a time. Systems
  without a database (e.g. SMW hacks, tracker, Game & Watch) have no such
  button – upload covers there.

**Since build 390 – *Thumbnails* tab:** what *Prepare thumbnails*
computes for hours on the MiSTer, the browser does – on a PC usually in
minutes.

1. **Create job on the MiSTer** – the frontend collects which
   thumbnails are missing (the same as the menu item *Write a thumbnail
   job for the PC*; visible on the TV, after the game if one is
   running). It applies to the current mode (CRT or HDMI) and setting
   (smooth or sharp scaling).
2. **Start** – the page fetches the covers, computes in several
   background workers and uploads the finished thumbnails. Progress,
   speed and time left are shown below; **Stop** loses nothing, a new
   *Start* carries on with the rest.
   Since build 413 the finished thumbnails go to the MiSTer **in
   packets** (up to 48 or 4 MB per request, two packets on the way at
   once, over a connection that is kept open) – instead of one request
   per thumbnail. The MiSTer then reads the job once per packet instead
   of for every picture; every thumbnail is still checked on its own.

Keep the page open meanwhile. For PNG and `.art` covers the result is
bit for bit what the MiSTer would compute; JPEG covers are decoded by
the browser itself (like the PC tool, not bit-identical but the same
size – the MiSTer scales JPEG down while decoding). The MiSTer checks
every thumbnail before storing it: only under a key from the job, only
with exactly the size it would store itself, and only in the thumbnail
cache.

**Since build 393 – Arcade:** the *Covers* tab lists **Arcade** too –
with the games from the `_Arcade` folders (the `.mra`, name without date
stamp; links in `_Organized` do not count twice). Uploading covers and
*Fetch missing on the MiSTer* work the same; starting, renaming and
deleting do not – arcade games are started on the TV. A cover just set
now counts at once.

**Since build 389 – *Statistics* tab:** total play time, launches, games
played and systems; one bar per day for the last 30 days; longest played
and most launched (ten each); play time per system and the year in
review. The numbers are the same as on the TV – the page only reads them.

**Since build 412 – *Colours* tab:** your own colour scheme with colour
pickers, preview, contrast warning, export and import (see 8g-2).

**Security:**

- reachable only from the home network (private addresses), only via the
  IP address or a home-network name;
- other web pages cannot trigger anything through your browser (every
  change needs a header only the page itself sets);
- **Browser PIN** (below in the menu): selecting it draws four digits shown
  there; the browser asks for it once. Five wrong tries lock for one
  minute. Selecting again switches the PIN off;
- only files in the system folders with the system's extensions –
  credentials (RetroAchievements, ScreenScraper, WiFi) are not there and
  are never touched.

## 13j-2. Phone page: search and start (since build 490)

**System → Network & stream → Phone page** shows a QR code and the address. Scan it with
your phone's camera, that is all. Nothing to install. The page belongs to the browser
management: if that is off, Dragend asks whether to switch it on. The same PIN and the
same protection apply (home network only). The phone remembers the PIN.

- **Search:** one word or several, in any order. It finds what is in the lists on the TV,
  including **arcade**, *Hybrid & Ports* and **zipped ROMs**. Hidden entries are hidden
  here too. The selector below lets you browse one system.
- **Favorites**, **Recent** and **Random** as buttons.
- **Tap a game:** the window asks what the TV would ask: standard core or RA core, which
  disc, *Continue* at the saved spot or start over. Plus the star for favorites.
- **If a game is already running,** it is shown at the bottom. When you start another one,
  it is closed, as with Start + Select + L + R (the spot for *Continue* is saved where
  that works). *Quit* goes back to the menu. Anything you have not saved in the game is
  lost otherwise.

After Dragend starts, the first search takes a moment with large collections. If a window
is still open on the TV, the game starts once it is closed, and after 60 seconds not at
all. The page tells you. Arcade versions are listed one by one. You still pick the
Netplay core on the TV.

## 13k. Dragend PC – the add-on program for Windows (since build 391)

What the browser management can do, as a program of its own – plus a
few things a program does better. Step by step with pictures:
[Setting up Dragend with the PC (PDF)](Dragend_with_the_PC_EN.pdf).

**Download:** [Dragend-PC.exe in its own release pc-v2.9](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v2.9) (under *Releases* the one with “pc-v” in its name – not the release of Dragend itself) – a single file, no
installation. Windows may warn on the first start ("unknown publisher"):
*More info → Run anyway*. Without the EXE (also on a Mac): in the
`pc_tools` folder run `python3 dragend_pc.py` (plus `pip install pillow
tkinterdnd2 customtkinter==5.2.2`), on Windows `starten_pc.bat`.

**Linux (beta, since Dragend PC 2.9):** the same release contains
`Dragend-PC-Linux.tar.gz`. Unpack it and start `./Dragend-PC`; nothing is
installed. You need a 64-bit PC with a graphical desktop, about Ubuntu 22.04 or
newer. Mount an SD card first, for example by opening it in the file manager: the
program looks in `/media`, `/run/media` and `/mnt`. *Prepare a new card* with
Mr. Fusion is not available on Linux. Settings and remembered lists are kept in
`~/.config/dragend-pc`. This version is new and hardly tested yet, please report
problems on GitHub.

**Setting up – Dragend on the SD card (since Dragend PC 1.7):** page *Set up*;
Dragend does not have to be running yet.
1. Switch the MiSTer off and put its SD card into the PC. The MiSTer must have
   been set up before. *Prepare a new card* takes care of an empty card (see
   below). The program only takes
   cards on which it finds the main program, the menu core and the Linux of the
   MiSTer.
2. Choose the settings: language, time of this PC, autostart, *browser
   management* (with a PIN if you like), ratings, and whether to skip the setup
   on the TV.
3. **Put Dragend on the card.** It downloads the package from GitHub (about
   70 MB) and copies it. Offline: *Package from disk …* with the ZIP from
   GitHub (*Code → Download ZIP*).
4. Eject the card in Windows, put it into the MiSTer, switch on. The first
   start takes a little longer. After that, *Search* finds the MiSTer.

If there are saved games on the card, the program (since 1.9) offers a backup to
the PC before setting it up. **Back up, then set up** does both in a row. If the
backup is not finished, it does not set up anything.

Nothing is formatted here. Games, saves, `MiSTer.ini` and WiFi access stay as
they are. `linux/user-startup.sh` gets one more line, the old version is kept
next to it as `user-startup.sh.dragend_backup`. If it stops half way, the
MiSTer starts as before, and a new run carries on. If Dragend is already on the
card, the program changes nothing: Dragend updates itself on the MiSTer.

**Prepare a new card (since Dragend PC 2.0, Windows only):** page *Set up*, *No
MiSTer on the card yet?* The program downloads Mr. Fusion and writes it to the
card. **This erases the whole card.**
1. Put the card into the PC and choose it. You only see SD cards and USB sticks,
   never the hard drives of the PC, and what is on them now.
2. If the program finds saves, the tick for a backup to the PC is already set. If
   the backup is not finished, the card stays as it is. Games and covers are not
   part of the backup.
3. Type `ERASE` to confirm. Windows asks for permission. Then the program writes,
   reads everything back and compares it.
4. Put the card into the MiSTer, switch on and wait for the MiSTer menu. Then put
   the card back into the PC and put Dragend on it, as above.

**Covers and thumbnails on the SD card (since Dragend PC 1.7):** page *SD card*.
The PC does in minutes what takes the MiSTer hours, and the MiSTer does not have
to run.
1. Switch the MiSTer off, put the SD card into the PC. Dragend must already be
   on it, in the same version as on GitHub. Otherwise update on the MiSTer first.
2. If the games are on a USB drive, connect that too and choose it under *Games
   on a USB drive*. Nothing is written to the drive.
3. **Compute thumbnails onto the card.** With *Fetch missing covers first*
   ticked, the program gets the covers from the same source as the MiSTer.
4. Eject the card in Windows and put it back into the MiSTer.

Existing covers and thumbnails stay. You can *Stop* at any time, a new run
carries on. 300 MB are kept free on the card. The thumbnails are for HDMI at
1080p. The small pictures for a CRT are still computed by the MiSTer. Since 1.8
the thumbnails take less than half the space and load faster, over the network
from build 476 on.

**Backup to the PC (since Dragend PC 1.7):** also on the page *SD card*. **Back
up now** creates a ZIP in the folder *Documents → Dragend-Sicherung*; choose
another one with *Folder …*. It holds saves and savestates, the buttons and
settings of the MiSTer and Dragend's own backup (favourites, play times,
settings). Credentials stay out: RetroAchievements, WiFi, Netplay key, OBS and
Discord.

**Bring saves back …** copies from such a ZIP only what is missing on the card.
The program never overwrites an existing save. It puts the Dragend settings on
the card; you restore them on the MiSTer with the backup page under *System*. It
does not write back `MiSTer.ini` and buttons, they are in the ZIP for reference.

**The same over the network (since Dragend PC 1.9):** once the MiSTer is connected,
it is in the list on the page *SD card* too. *Back up now* and *Bring saves back …*
then work over the network and the card stays in the MiSTer. This needs build 477.

**Check card (since Dragend PC 1.9):** the button on the page *SD card*. The
program looks at the free space, whether Dragend starts by itself and is up to
date, whether a file is missing or damaged, and how many games have no cover yet.
Files and covers can only be compared if the card has the same build as GitHub.
Nothing is changed.

**My MiSTer (since Dragend PC 1.9, build 477):** a page with the drives of the
connected MiSTer and their free space. *Count games and covers* shows per system
how many games there are, how many lack a cover and on which drive they are. A
double click on a system opens its covers. *Get error report …* saves the error
report of the MiSTer as a ZIP on the PC, with passwords and keys blacked out.

**Files on the MiSTer (since Dragend PC 2.0, build 478):** *My MiSTer → Files …*
shows the SD card, USB drive and network drive. A double click opens a folder.
- *Copy to the PC …* copies files and whole folders. Nothing on the PC is
  replaced, a file with the same name gets a number.
- To send something, use *Send files …*, *Send folder …* or drag it into the
  window. If a file already exists there, the program asks. The old one goes to
  the trash.
- *Rename …* only changes this file. The cover and save of a game keep their name
  and no longer belong to it.
- *Move to trash* takes up to 500 files at once. You get them back under *Trash*,
  at the top left in the list.
- The MiSTer writes slowly to a USB drive with NTFS: 0.6 MB per second measured,
  10 MB on the SD card. A 600 MB CD takes about a quarter of an hour that way. For
  many large games, better connect the drive to the PC directly.

**Locked** are files with credentials and the folder `linux`. Dragend, cores,
`MiSTer.ini`, `config` and everything lying loose at the top of the card can be
copied but not changed. The folders `games`, `saves` and `savestates` themselves
stay, their contents are free. To switch it off completely, create the empty file
`/media/fat/frontend/pc_dateien_aus`.

**update_all from the PC (since Dragend PC 2.0, build 478):** *My MiSTer →
update_all …* starts it on the MiSTer. The text from the TV also appears in the
window, the buttons below it work like the keys there. The MiSTer has to show
Dragend's game list, not a game. update_all may restart the MiSTer afterwards. The
connection then drops for a moment; the window says so and reports back.

**Dragend Town (since Dragend PC 1.9):** enter the address of the Town and a
nickname, choose what others see, **Sign up**. The access goes to the connected
MiSTer or onto a card with Dragend. *Open the Town window* shows in a small window
of its own who is there and what happened last, and you write at the bottom. It
stays open when you close Dragend PC.

**New versions (since Dragend PC 1.7):** at start the program asks GitHub once
whether it or the Dragend on the MiSTer is outdated and says so at the bottom
left. It never downloads anything by itself. Switch it off with the tick at the
top right of the *Set up* page.

**Connecting:** switch on *System → Network & stream → Browser management* at
the MiSTer. In the program press **Search** – it finds the MiSTer in the
home network by itself (first under the name "MiSTer", then in this PC's
network) – or enter the address and **Connect**. If a browser PIN is set
at the MiSTer, the program asks for it once and remembers it. No SSH, no
root password: the program may do exactly what the web page may do.

**Thumbnails:** *Create job on the MiSTer*, then *Start*. Computed
on all cores of the PC, for PNG and `.art` covers bit for bit like the
MiSTer (JPEG like the browser: same size). Progress shows in the window,
in the window title and – on Windows – on the taskbar icon. **Stop**
loses nothing.

**Everything in one run (since build 416, Dragend PC 1.3):** on the
*Thumbnails* page the button **Fetch covers and compute thumbnails**. The
PC
1. looks for games without a cover in all systems – the same ones
   *Download covers* on the MiSTer would fetch (no betas, hacks or
   Japan-only versions, the best region per game),
2. fetches the covers itself, from the same sources (since 2.9 first
   Dragend's own web host, then Libretro, then GitHub) with the same matching as
   the MiSTer,
3. stores them as **JPEG**, only in the cover folder of the current mode
   (HDMI `art_hd`, CRT `art`) – the MiSTer's own download stores the PNG
   **and** a JPEG working copy, here only the JPEG lands; transparent
   PNGs stay PNG,
4. has the frontend create the thumbnail job (visible on the TV) and
5. computes the thumbnails right away – it still has the images it just
   fetched in memory.

The MiSTer computes nothing. At the end it shows how many covers were
fetched, how many libretro does not have, how much space JPEG saved and
how many thumbnails are new. A second run only fetches what is missing
by then. **On the MiSTer itself everything stays as before:** *Download
box art* and *Prepare thumbnails* remain, also for everyone without a
PC. Needs Dragend build 417 or newer on the MiSTer – the program says so
right away for an older one. The search runs in short parts (since build
417 and Dragend PC 1.4) so the frontend on the TV stays usable meanwhile.

**Look (since build 393):** dark, in the colours of the Dragend logo; on
the left the bar with the logo and the sections *Set up, SD card, My MiSTer,
Thumbnails, Covers, ROMs, Statistics, Ratings, Manuals & reviews, Achievements,
Streamer, Dragend Town*, at the bottom the connection. The program
carries the dragon emblem as its icon (EXE, window, taskbar).

**Covers:** choose a system (**Arcade** too); three tiles at the top –
games, with cover, missing. Below on the left the list **Without cover**
with every game still lacking one: click *Choose image …* or drop an
image right onto the row – it arrives at once and the numbers count
along. On the right for many at once: drop a folder of images
(sub-folders too) onto the field – or *Choose folder*. The images are matched by file name (*exact* /
*similar*, as in 13j); clicking a row removes or adds the tick, then
*Upload selected*. A file name that occurs in several sub-folders counts
once.

**Fetching missing covers (since Dragend PC 2.9):** at the top of the *Covers*
page. *Fetch missing* gets the missing covers of the chosen system on the PC and
computes the thumbnails for them right away, *All systems* does so for the whole
collection. On the TV the new pictures are there at once. The thumbnails need Dragend
build 499 or newer. If an older Dragend did not take them, the MiSTer computes them
itself, and the program says so. *On the MiSTer* starts the box art download on the
MiSTer as before, for example if the PC is to be switched off. *Images & PDFs …* also
gets screenshots, title screens and manuals (see below).

**Swapping existing covers (since Dragend PC 1.9):** switch the list to *All
games*, search if you like, then double-click the game. A window shows the current
cover on the left and the new one on the right as soon as you have chosen a
picture or dropped it there. *Apply* sets it, *Bring the old one back* undoes it.
The old picture stays on the MiSTer with the extension `.dragend_alt`.

**Copying names (since build 394):** select rows of the *Without cover*
list (Ctrl/Shift for several, Ctrl+A for all), then **Ctrl+C** – or
right-click: *Copy name*, *Copy file name*, *Copy all names*. The
clipboard holds one name per line, e.g. for searching covers. The ROM
list works the same way.

**Streamer (since Dragend PC 2.1):** the main switches of the stream overlay
(section 12), once the program is connected to the MiSTer. Switch the button
display, timer, death counter and pad control on and off, since 2.4 also *Show only
one pad* (build 482 or later) and *SNAC pads (beta)* (build 481 or later). Choose
whether the timer
runs by hand or with the game, enter the Twitch channel for the vote, and use timer
and deaths. Everything takes effect at once. *Reset* asks on the first press. *Copy
address for OBS* puts the address of the overlay on the clipboard. *Settings in the
browser* opens corners, sizes, colours and the scene change in OBS.
On the MiSTer, *System → Network & stream → Stream overlay* has to be on, and Dragend
has to be build 473 or later. Restart Dragend after switching it on.

**Achievements (since Dragend PC 2.2, build 480):** on the left all games you played
with RetroAchievements, with progress. Search and sort by last played, progress or
name. On the right the achievements of the chosen game with icon, points and date.
*All*, *Unlocked* and *Locked* filter them. At the top right you switch between
*Softcore* and *Hardcore*, percentages and filters follow. In softcore, achievements
you earned in hardcore have a golden frame. *Open in the browser* shows the game at
RetroAchievements.
The MiSTer gets the data with the access from section 8k. Name and key stay there,
the program only receives the lists. The icons come from the MiSTer; the PC fetches
missing ones from RetroAchievements and keeps them.

**Manuals & reviews (since Dragend PC 2.2, build 480):** choose a system, search for a
game, tick *Only with manual* if you like. *Open manual* (or a double click) gets the
manual from the MiSTer and shows it in the PDF program of the PC. They are the same
ones as on the TV (section 8s-3); the easiest way to get them is Update All. The
fetched files are in the temp folder and disappear after seven days.
*Magazine reviews in the browser* opens the game at kultboy.com. This happens in the
browser and not in the program because the site turns programs away (section 8j-3).

**Get images & manuals (since Dragend PC 2.7, build 498):** the button *Images & PDFs …*
on the pages *Covers*, *ROMs* and *Manuals & reviews*. Covers, screenshots, title screens
and game manuals come from the same collections as with Update All
([chipster6502](https://github.com/chipster6502) and
[ajgowans](https://github.com/ajgowans)), but here you choose yourself.
- **For a single game:** click the game on the left. On the right you see the suggestion
  with a preview. If it does not fit, look for another one under *Search another entry*.
  *Get only this* fetches the chosen kind, *Everything for this game* all four. If the
  game was already selected on the page, it is chosen right away.
- **For several systems (since 2.8, Dragend build 499 or later):** *All systems* shows
  each system in one row, much like *Extra Content* in Update All. You see how many games
  already have a cover, screenshot, title screen or manual, and in brackets how many can
  be added. Tick what you want. Click a name for the whole row, or a heading for all
  systems. Below it are *Before* and *After* with the free space on the card, then *Get
  what is ticked*.
- **For a system:** tick what you want at the bottom, then *Get what is missing*. *My
  games* only gets what fits your games, *Whole collection* gets everything. Beforehand
  you see how many files there are and how much space they take. On the card that is a
  good deal more than the files themselves, because each small image takes a whole block.

In the list ✓ means it is there, ↓ it can be added and – it is not available. The files go
to `/media/fat/docs`, to the same place as with Update All. Only what is missing is added:
existing files are never overwritten, deleted or renamed. You can *Stop* at any time, a new
run carries on. The manuals come from archive.org and often take 10 seconds or more each.
There is nothing for Nintendo DS, C64, Amiga, Amstrad CPC and DOS, and no manuals for
arcade either. To switch it off on the MiSTer, create the empty file
`/media/fat/frontend/pc_dateien_aus`; it also blocks *Files on the MiSTer*.

**Thumbnails right away (since Dragend PC 2.8, build 499):** when you fetch covers, swap
one or get it here, the PC computes the thumbnails for it at once. On the TV the new
picture is there without waiting. This covers the sizes Dragend currently uses on the TV.
The big run on the *Thumbnails* page stays for the whole collection.

**Lists with the mouse wheel (since Dragend PC 2.8):** scroll long lists such as the
systems with the mouse wheel. A letter jumps to the first entry that fits.

**Remembered lists (since Dragend PC 2.3):** *Covers*, *ROMs* and *Manuals &
reviews* read each system from the MiSTer only once. After that the list is there
at once, also the next time you start the program. Next to *Read again* you see how
old it is. The program takes over uploads, deletions, new covers and changes made
under *Files on the MiSTer* by itself. It reads again after an Update All run from
the program, after a new build and when a drive is added. If games get onto the
MiSTer another way, use *Read again*.

**Language:** on the first start the language of Windows applies. When connecting,
the program takes over the language set in Dragend; you see it from the next start.

**Patching ROMs (since Dragend PC 2.0):** the button *Patch a ROM …* on the page
*ROMs*. Choose your own game and the patch (IPS, UPS or BPS, also inside a ZIP),
then *Apply patch*. You get a new file, the original stays. With UPS and BPS the
program checks that game and patch belong together, with IPS it cannot. *Continue
to upload* sends the result to the MiSTer.

**ROMs:** on the left the ROMs of the chosen system (since build 394) –
with a search field; *▶ On the TV* (or a double click) starts the game
on the MiSTer, *Move to trash* puts it into the drive's trash after
asking (restore in the browser, *Trash* tab). ZIP files are started on
the TV from the list. On the right adding: choose system and target
folder, optionally a sub-folder.
Drop files or whole folders onto the field – sub-folders are kept
(`Collection/A-E/x.sfc` becomes `<target>/<sub-folder>/A-E/x.sfc`). Only
the system's extensions (with `.zip`, the list comes from the MiSTer); the rest is counted and left out.
What is already on the MiSTer is not sent at all – unless *Replace
existing* is ticked, then the old file goes to the trash.

**Statistics:** tiles (play time, launches, games, systems), one bar
per day for the last 30 days, played longest, launched most, play time
per system.

**Ratings:** your own ratings (see the ratings section) in magazine
style – a small cover thumbnail in front (since build 394; empty
without a cover), then the box with the fun score (red: hit, purple: classic, green:
lemon), plus system, play time, verdict and the individual scores. Sort
by rating, name, system or play time. View only – rating still happens
on the TV. If ratings are switched off at the MiSTer, it says so.

**Closing during a run:** the program asks – *Yes* keeps computing
minimised, at the end it flashes in the taskbar and says "Done"; *No*
stops and quits.

**Frontend too old?** The program asks the MiSTer for its build. If the
frontend there is older than the program, the bar says "Please update
the frontend on the MiSTer" at the bottom, and sections it does not
know yet say so – then run *Scripts → Frontend Install* on the MiSTer
once more (settings are kept).

Only the address, the language and (if set) the PIN are stored, in
`%APPDATA%\Dragend-PC\einstellungen.json` (Linux/Mac:
`~/.config/dragend-pc/`).

## 14. Known limitations

- The ROM search goes arbitrarily deep. For speed, however, Dragend only
  checks for changes in the topmost folder level per system and in folders
  you have opened. If you only changed something deep in a subfolder, run
  *System → Games & cores → Rescan game list* once.
- Arcade shows info from the MRA files; boxart also works (see section 6,
  mister_boxart.py loads it automatically).
- Menu visible on only one video output at a time (a technical limit of
  the MiSTer scaler, not a frontend restriction).
- Linux does not see pads on **SNAC**. There Start+Select+L+R does not bring
  you back to the frontend; F1 or Esc on the keyboard and MiSTer's own menu
  remain (section 4).
- The custom key mapping only captures discrete keys (keyboard keys and
  gamepad buttons); a D-pad that arrives as an analog axis already works
  natively and is skipped automatically by the assistant instead of being
  remapped.
- The three secret cheat codes (section 8n) deliberately only work with a
  connected keyboard, not via gamepad - in the main menu, "OK"/"Back" on
  a pad always have a real effect (entering a category or the quit
  dialog), so a code could never be entered fully.

---

## 15. Start options

The frontend is normally started without options (autostart, or
`Scripts -> Frontend`). For diagnosis and demonstration there are four:

| Option | What it does |
|---|---|
| `--show` | Says **what is installed, how it is configured and how fast it runs** — as a file in `/tmp/dragend_show.txt` and on the console; since build 345 the **presentation** (see `--demo`) then runs on screen, with the numbers just measured. The fastest way to report a state without hunting over SSH |
| `--bench` | A **fixed, repeatable measurement** across all drawing paths; report on screen and in `/tmp/dragend_bench.txt`. Since build 308 the bench **presses keys itself** (section M): 5 to 8 taps up/down, alternating, through the very same input path a real pad uses — so what happens during fast tapping is on record. Since build 319 it measures **every view** (six on the main page, four in the game list) and reports, next to the mean, the **median, the slowest step and the number of full-screen flips** per view — so a single hitch no longer vanishes in the average. Since build 320 section L lists every input device **by name** (including skipped motion sensors), section N measures **garbage collection** and section O the **list view with covers while the key is held** — before versus now. Since build 321 section P measures the **preparation work after startup** (how long a press falling into it waits at most), and section L counts how often the kernel **dropped** input. Since build 323 section Q measures **scrolling through the main page** when the window moves along. Since build 343: section R measures **opening the largest category**, section S **returning from a game** and section T **memory** (after startup, peak, while a game runs). The frontend measures every real return itself and keeps the last 20 in `/media/fat/frontend/rueckkehr_zeiten.json`; the log has one `RUECKKEHR:` line per return. Since build 344 the work after a game runs inside the pause, the first picture is drawn during the F9 delay, the frontend frees most of the cover memory when a game starts (log line `SPIEL:`), and section P breaks down its longest chunk (filesystem versus Python, the slowest calls). Since build 356 section P lists under 2c **every access outside the SD card** (USB, network) across all systems, with the five slowest. Since build 358 section U measures the **game list while the window moves along** (key held past the edge of the list) – with full-screen copies and MB per step. Since build 359 section V measures **grid, gallery and cover flow with and without reading ahead** (memory empty, key held), section B measures without it, and section S shows returns since build 359 separately – music and overlay now come after the first picture. Since build 360 section V prepares the thumbnails for the comparison itself and states how many are on the card. Since build 371 section W measures the **Christmas snow**: one snow frame and a button press with snow lying. Since build 408 section A separates remembering the drives and ROM folders, the game list and registering with the ROM watcher, and lists the Arcade tree and the other _ folders separately under **CORE-ORDNER**. Since build 445 section X compares the drawing step of every view done **piece by piece** (as before) and **in one go** (as now); sections J and K still measure piece by piece, to split it up. Since build 446 part 4 of section P measures the preparation work once more with the **second processor core** – built anew and from what was remembered. Since build 448 section U really holds the key down (the earlier measurement is in the column "einzeln"). Since build 450 section A also shows the **breakdown of the last start from power-on** (since build 452 including the parts up to the first menu picture) – the other start times come from the bench run itself, with a warm cache. The bench itself deliberately touches **nothing** on the SD card |
| `--demo` | **The presentation** (since build 345, before that four minutes of stations without explanation): Dragend in **nine chapters** (until build 426: seven) — welcome, your game collection, **a game from the list and back** (since build 367: through the SNES list down to Super Mario World – since build 368 also when it sits in a subfolder; the presentation then opens the folder just like with the pad –, the game for 25 seconds (until build 373: 12) – then back on its own, play time and achievements are not counted –, the manual with page turning, the magazine review if its Kultboy page is already known, and a trip with the time machine if it is prepared; if any of it is missing, that part is skipped and no other game is ever started), design and settings, how fast is Dragend?, your Dragend, the result. Every chapter has designed pages in the colours of your scheme (progress bar "5 / 9") plus the **real frontend** live: main page and game list in their views, search, context menu, Random Pick, the colour schemes one after another, the system menu, help, trophy room, milestones, top 10, year in review and diary. Chapter 5 **measures** every view visibly and shows as bars how many lines per second arrive while a button is held — measured, not rated. The settings are shown in six groups (appearance, navigation, game library, performance, controls, system) with their current values, the colour schemes as small sample screens. Controls: **right/A** next, **left/B** back, **up/down** scroll, **Select** restart, **hold B for a second** or **Esc** ends; without a key everything runs by itself, the first key switches to manual. Also without SSH: **System → Info → Presentation**. Afterwards everything is as before; colour scheme and views are only shown, never saved. **Since build 420:** the game list stations and the measurement run through **SNES or Mega Drive** (random, otherwise the longest list as before); chapter 3 starts a **random SNES game** instead of Super Mario World – preferring one with a manual, a known Kultboy review and your own rating –, then manual, magazine review and new **your own review** (the rating box of the game or of your best rating; the presentation only scrolls and closes with B, nothing is saved); chapter 6 ends with **Dragend Town**: the Town menu and – with the Town bot – board and Town window (view only, nothing is sent). **Since build 427: nine chapters.** New **chapter 7 – Playing together: Town and netplay**: a page with what Town and netplay can do and how things stand for you (Town set up? netplay installed, on, how many rooms open? how do you set it up?), then Town menu, board, Town window and the **netplay rooms** live (if something is missing, the screen says what). New **chapter 8 – Everything Dragend can do**: an overview with your real values (RetroAchievements, attract mode, library, magazines and ratings, streaming, backup and care, secrets, management in the browser and Dragend PC), then **every group of the system menu** live (all groups except Appearance and Dragend Town, which appear in chapters 4 and 7), **first aid, disk space, network & Bluetooth, secrets** and the **CRT test pattern**. View only there too: the presentation scrolls up and down and closes with B, it never presses A – nothing is joined, set up or saved; “Set up netplay” is only on the page. The result (chapter 9) also names Town and netplay. **Since build 466** it also runs through without a keyboard connected; before that it stayed in the manual in chapter 3. If a category appears halfway through, it still finds the groups of the system menu. |
| `--help` | This list. The check runs **before** everything else: a typo gets you three lines and nothing more — no half start, no lock left behind |

There is also a switch without an option: if the file
`/media/fat/frontend/profile` exists, the frontend writes `PERF` lines
into `/tmp/frontend.log`.

```bash
touch /media/fat/frontend/profile     # on
# ... use it normally, reproduce the problem ...
grep PERF /tmp/frontend.log           # look
rm /media/fat/frontend/profile        # off again
```

The switch lives in the short-lived cache: the very switch you use to
*measure* speed used to cost an SD-card access on every frame — even
when it was off.

---

## 16. The system menu from A to Z

**Every entry explained, ready to print:**
[The system menu explained (PDF)](Dragend_System_explained_EN.pdf) – one card
per menu entry with the screen excerpt, what it does, its default and
whether it takes effect at once or after a restart.

Everything the frontend can do, in one place — in the order of the groups
as they appear in the menu. The *Action* column names the internal
identifier; it is useful when reporting something ("with `masken` it
does …") and it does not change with the language.

### Appearance

| Entry | Action |
|---|---|
| Layout packages (since build 491, section 8g-3) | `pakete` |
| Colour scheme | `theme` |
| Edit your own colour scheme | `theme_eigen_bearbeiten` |
| Background image | `hintergrund` |
| Font | `schrift` |
| Fine details: ON/OFF (scrollbar, accent bars, divider) | `feinheiten` |
| Selection shimmer: ON/OFF | `pulse_effect` |
| Time machine: ON/OFF | `zeitmaschine_an` |
| Time travel effect: ON/OFF (flash, vortex, sound) | `zeitreise_effekt_an` |
| Christmas decoration: automatic / always on / off | `weihnachten` |
| Loading screen: ON / PICTURE ONLY / OFF (since build 383, section 8r-7) | `ladebild` |
| *Advanced →* Save colours as your own scheme | `theme_eigen_speichern` |
| *Advanced →* Boot logo: Dragend / Cirdan / random / plain (cycles since build 326) | `dragend_logo` |
| *Advanced →* MiSTer background: Dragend / boot logo / MiSTer's own / your picture (since build 362, boot logo since build 372, from the next start) | `menu_bild` |
| *Advanced →* Shadow mask | `masken` |

### Lists & main page

| Entry | Action |
|---|---|
| Game list view (list / grid / gallery / coverflow) | `ansicht` |
| Main page view | `ansicht_haupt` |
| Order and hide categories | `hauptseite` |
| Show hidden entries | `versteckt` |
| Folders: first / after the games | `ordner_zuerst` |
| Favourites first: ON/OFF | `favoriten_zuerst` |
| One entry per title: ON/OFF (regions and versions together, since build 360) | `versionen` |
| Bundle multi-disc games: ON/OFF | `multidisc` |
| Scroll speed (0.5x to 4x) | `scroll_tempo` |
| Button legend: ON/OFF | `tastenlegende` |
| *Advanced →* Game count on folders: ON/OFF | `ordner_zahlen` |
| *Advanced →* Folders with one game: as a game / as a folder | `einzelordner` |
| *Advanced →* Known games only (database): ON/OFF | `curated` |
| *Advanced →* Hide beta, demo, Japan-only: ON/OFF | `rom_filter` |
| *Advanced →* Covers while scrolling: ON/OFF | `cover_sofort` |
| *Advanced →* Fast scrolling: ON/OFF | `fast_scroll` |

### Picture & CRT

| Entry | Action |
|---|---|
| Menu video: CRT / HDMI (restart) | `crtmenu` |
| Side / top-bottom margin | `overscan_x`, `overscan_y` |
| CRT test pattern | `crt_test` |
| Menu resolution back to full (only if half or quarter was chosen earlier) | `fb_size` |

### Music & sound

| Entry | Action |
|---|---|
| Music: on/off, source, volume | `music`, `music_source`, `volume` |
| Navigation sounds: ON/OFF | `sfx` |
| Scrolling music title: ON/OFF | `track_marquee` |
| Equalizer bars: ON/OFF | `eq_effect` |

### Covers & game data

| Entry | Action |
|---|---|
| Download covers (needs network) | `boxart_download` |
| Download game info (needs network) | `gameinfo_download` |
| Prepare thumbnails (once) | `thumb_prewarm` |
| Check thumbnails (per category) | `thumb_pruefen` |
| Foreign artwork: ON/OFF | `fremdquellen` |
| Cover from the base game: ON/OFF | `cover_basis` |
| Magazine reviews (Kultboy): ON/OFF | `kultboy_an` |
| *Advanced →* Cover downscaling: sharp / smooth | `scharf_verkleinern` |
| *Advanced →* JPEG working copies: ON/OFF | `arbeitskopien` |
| *Advanced →* Thumbnail job for the PC | `thumb_auftrag` |
| *Advanced →* Clear thumbnails (CRT / HDMI) | `thumb_clear` |

### Games & cores

| Entry | Action |
|---|---|
| Rescan only what changed — only after a storage change | `nachscan` |
| Rescan game list | `rescan` |
| Find ROM folders (other names or places, since build 437) | `rom_suche` |
| Watch for ROM changes: ON/OFF | `romwacht` |
| Choose the core per system | `cores` |
| Core overview (what is installed, how old) | `core_uebersicht` |
| Core updates: what's new (N) — only when a report exists | `core_neu` |
| Arcade check: core, ROM files and checksums of all arcade games, report in `frontend/arcade_pruefung.txt` (since build 359) | `arcade_check` |
| Computer check (C64, Amiga, CPC, DOS): what is there and what is missing (since build 330) | `computer_check` |
| Delete games: OFF/ALLOWED (since build 451, section 13f) | `rom_loeschen_an` |
| Game bin: N games, size (since build 451, appears with the switch or when something is in it) | `rom_papierkorb` |
| *Advanced →* Remember where you stopped: ON/OFF (since build 470, section 8r-2) | `stelle_an` |
| *Advanced →* Games with own settings (N) (since build 469, section 8r-2) | `eigen_liste` |
| *Advanced →* Re-read changes automatically: ON/OFF | `romwacht_auto` |
| *Advanced →* NES/SNES via RA core: AUTO/OFF | `ra_umgehung` |
| *Advanced →* Zaparoo (NFC tags) | `zaparoo` |

### Attract & random

| Entry | Action |
|---|---|
| Attract mode: ON/OFF, attract starts after | `attract`, `attract_delay` |
| Attract shows: covers only / covers + gameplay / gameplay only; gameplay per game — only with gameplay | `attract_art`, `attract_spielzeit` |
| Attract systems (each on/off) | `attract_systeme` |
| Random Pick systems (each on/off) | `zufall_systeme` |
| Draw suspense (Random Pick with sound) | `ziehung_spannung` |

### Input & language

| Entry | Action |
|---|---|
| Language: German / English | `language` |
| Configure key mapping | `remap` |
| Restore default buttons | `remap_reset` |
| Controller test: shows every pressed button (since build 335) | `padtest` |
| Pad buttons as in the OSD: automatic / ON / OFF (since build 434) | `pad_wie_osd` |
| Swap confirm/cancel: ON/OFF | `swap_ok_back` |
| Y button in lists: music / favorite | `y_favorit` |
| Exit on the pad: automatic / L+R+Select+Start / L+R+L2+R2 (since build 396) | `pad_ausstieg` |

### Network & stream

| Entry | Action |
|---|---|
| Network & Bluetooth (since build 386, section 13i) | `netzwerk` |
| Browser management: ON – address / OFF (since build 387, section 13j) | `verwaltung` |
| Browser PIN: four digits / OFF (since build 387) | `verwaltung_pin` |
| Phone page: search and start games (since build 490, section 13j-2) | `handy` |
| Stream overlay: ON/OFF (restart) | `stream_overlay` |

### Start & updates

| Entry | Action |
|---|---|
| Autostart: ON/OFF | `autostart` |
| Wait for NAS: ON/OFF | `network_wait` |
| Time zone | `timezone` |
| Dragend OSD (beta): ON/OFF (since build 478, section 3b) | `osd_beta` |
| Check for updates: ON/OFF (only a newer build is offered, each one once) | `update_check` |
| update_all: last run (cores and firmware) | `update_all` |
| Bring back the previous version (since build 357, section 13d) | `rueckfall` |
| Run setup again | `setup_wizard` |

While the beta is running, two more switches of the Dragend OSD are at the top
here, its picture switches under *Picture & CRT*.

### Backup & help

| Entry | Action |
|---|---|
| First aid: is everything in the right place? (since build 377, section 13g) | `erste_hilfe` |
| Backup & move: back up and restore, automatically every week and before updates (since build 356/357, section 13c) | `sicherung` |
| Back up game saves: `saves/` and `savestates/` to USB or NAS, optionally every week, restore one at a time (since build 369, section 13e) | `spielstaende` |
| Storage: free space on card, USB and NAS, space per system (since build 369, section 13f) | `speicherplatz` |
| Clean up: covers and thumbnails without a game, with a bin (since build 442, section 13f) | `aufraeumen` |
| Report a bug: report as ZIP, blacked out (since build 356, section 13) | `fehlerbericht` |
| Redraw the display | `redraw` |

### RetroAchievements

| Entry | Action |
|---|---|
| RetroAchievements: configured as … (reload) / *not configured* | `ra_status`, `ra_setup` |
| Show achievements: ON/OFF | `ra_toggle` |
| RA profile (points, rank, recent) - since build 327 | `ra_profil` |
| Popups & display (MiSTer RA settings) | `ra_settings` |

The last line configures the popups **MiSTer itself** shows, so it hangs
on MiSTer's own file — not on our Web-API credentials. Anyone who has RA
set up in MiSTer but no key stored with us can still use it (and
conversely nobody ends up in a menu that cannot do anything).

**Sound & mode (since build 397):** If your RA program knows these
settings (e.g. Sute's RA build from v1.17), there are also **Achievement
sound** (built-in → OFF → your own sounds from
`/media/fat/achievement_sounds`, `.wav`) and **Hardcore mode** (ON/OFF).
Whether it knows them, the frontend looks up in the program itself
(`/media/fat/MiSTer` and every program `MiSTer.ini` names with `main=`,
e.g. `MiSTer_RA`). Older versions don't show the group – a switch that
does nothing would be worse than none. A switch that turns off MiSTer's
own achievement popup or start box does not exist in the RA program yet.

### Dragend Town (Discord) — since build 399

| Entry | Action |
|---|---|
| Sign up for the town / *My access (name)* (since build 477, with Town bot 2.4 or newer) | `town_anmelden` |
| Send test message (as …) / *Set up: in the browser* | `town_test` |
| History & messages (since build 405, with Town bot) | `town_fenster` |
| Post (since build 405, with Town bot) | `town_post` |
| Who is on the MiSTer (since build 400, with Town bot) | `town_tafel` |
| Retro quiz of the day (since build 413, also without the town) | `town_quiz` |
| Compare tastes (since build 411, only when sharing) | `town_vergleich` |
| Netplay rooms: N open (since build 424, only with netplay cores, also without the town) | `netplay_raeume` |
| Set up netplay (from the town) (since build 426, with Town bot 2.1 or newer) | `netplay_einrichten` |
| *Advanced →* Post "now playing": ON/OFF | `town_spielt` |
| *Advanced →* Post RA achievements: ON/OFF | `town_erfolge` |
| *Advanced →* Netplay search in context menu: ON/OFF | `town_netplay_an` |
| *Advanced →* Show me on the board: ON/OFF (since build 400, with Town bot) | `town_tafel_an` |
| *Advanced →* Ticker on the main page: ON/OFF (since build 413, with Town bot) | `town_ticker_an` |
| *Advanced →* Receive messages: ON/OFF (since build 405) | `town_post_an` |
| *Advanced →* Also as Discord message: ON/OFF (since build 405, only with friend messages ON) | `town_dm_an` |
| *Advanced →* Share my ratings: ON/OFF (since build 411, with Town bot 1.7 or newer) | `town_wertungen_an` |

The three switches only appear once Town is set up in the browser (see
8l-2), the two board entries only with the Town bot (8l-3).

### Statistics & achievements

| Entry | Action |
|---|---|
| Top 10: most played | `top10_time` |
| Top 10: most launched | `top10_launches` |
| My achievements | `milestones` |
| My trophy room | `trophy_room` |
| Year in review | `year_review` |
| Game diary | `diary` |
| Ratings: ON/OFF | `wertungen` |
| Read the monthly issue | `wertung_monatsheft` |
| *Rating settings →* Ask after playing: ON/OFF | `wertung_fragen` |
| *Rating settings →* Ask after: 5/10/20 minutes of play | `wertung_fragen_ab` |
| *Rating settings →* Rating in lists: ON/OFF | `wertung_liste` |
| *Rating settings →* Rating categories: all / fun only | `wertung_kategorien` |
| *Rating settings →* Rating stamps: ON/OFF | `wertung_stempel` |
| *Rating settings →* Second opinion: ON/OFF | `wertung_zweit` |
| *Rating settings →* Monthly issue: ON/OFF | `wertung_heft` |
| *Rating settings →* Save test archive (CSV) | `wertung_csv` |

### Info

| Entry | Action |
|---|---|
| Help / overview | `help` |
| Presentation: Dragend in nine chapters | `vorfuehrung` |
| Dragend v… - Build … (since build 449): what is on the card and what is new | `version` |
| Secrets | `secrets` |
| Contributors | `credits` |
| Invade-a-Load (C64) - only if the file and the C64 core are there (since build 329) | `invade_a_load` |

### Directly under System

| Entry | Action |
|---|---|
| Show fewer settings / Show all settings (since build 492) | `menue_einfach` |
| Open MiSTer OSD | `osd` |
| Reboot the MiSTer | `reboot` |
| Quit Dragend | `quit` |

Some entries appear **only under conditions**, and that is deliberate:
`fb_size` only on HDMI and only while a smaller resolution is set,
`core_neu` only when a report exists, `nachscan` only after a reported
storage change, and for Zaparoo the label names the state (not installed
/ service not registered / not running / running) instead of an entry
that leads nowhere.

---

## Technical summary

Python 3 (standard library only) draws directly into the framebuffer
`/dev/fb0` (mmap), reads input raw from `/dev/input/event*` (with an
exclusive grab and event injection for F9/F12), launches cores and games
via `/dev/MiSTer_cmd` or generated MGL files (parameters from the mrext
system database), and detects the return to the menu via `/tmp/CORENAME`.
Images are in a custom `.art` format (zlib-compressed BGRA raw pixels)
that can be blitted directly without an image library; for this, the
boxart downloader decodes PNGs with a custom decoder written in pure
Python. Background music runs via the external `mpg123` command-line
program in the background (subprocess), language switching via a central
translation dictionary, and custom key mapping via an editable
codes-to-actions mapping that is loaded at startup and merged with the
default mapping.

---

Created by **Dragrem2K**, with contributions from **TheRealSuTefan**
and **Dfense**. Licensed under the GNU General Public License,
version 3 or later (GPL-3.0-or-later, see `LICENSE`) - free to use,
modify and redistribute; whoever shares a modified version or builds on
it must do so under the GPL as well, with source code. Up to and
including Build 350 Dragend was MIT-licensed; those versions and the
contributions made up to then keep that licence (see
`LICENSE_MIT_bis_Build_350.txt`). `Scripts/MiSTer_RA.sh` is by sage2050
and keeps its MIT licence. The time travel sound
`frontend/sfx/zeitreise.mp3` is by AudioPapkin (pixabay.com) and is under
the Pixabay Content License, not the GPL (see
`frontend/sfx/QUELLEN.txt`). What has changed
between versions: see `CHANGELOG.md`.
