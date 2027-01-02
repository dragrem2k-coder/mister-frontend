# Dragend — MiSTer Custom Frontend v5.5

**By Dragrem2K**, with contributions from **TheRealSuTefan** and **Dfense**.

🇩🇪 **[Deutsche Fassung](README_DE.md)** · 📖 [Manual](docs/MANUAL_EN.md) ·
⚡ **[Quick guide, two pages (PDF)](docs/Dragend_Quick_Guide_EN.pdf)** ·
🔰 **[Setting up Dragend with the PC (PDF)](docs/Dragend_with_the_PC_EN.pdf)** ·
🧭 [The system menu explained (PDF)](docs/Dragend_System_explained_EN.pdf) ·
📝 [Changelog](CHANGELOG_EN.md)

A game browser for the MiSTer FPGA: cover art, game info, gamepad and
keyboard control, background music, CRT and HDMI treated as equals.
Plain standard Python — not a single extra dependency on the MiSTer.

**⬇ The easiest way is with the PC:** get [Dragend PC](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v2.9),
insert the SD card, press *Put Dragend on the card*. The
[guide](docs/Dragend_with_the_PC_EN.pdf) shows every step, also for an empty card.

**Or in three steps on the MiSTer:** [download `Frontend_Install.sh`](https://github.com/dragrem2k-coder/mister-frontend/releases/download/installer/Frontend_Install.sh),
copy it to `/media/fat/Scripts/`, run *Scripts → Frontend Install* on the
MiSTer – it downloads and installs everything else by itself
([details](#install-one-file-one-click)).

<p align="center">
  <img src="screenshots/preview_13_haupt_kachelwand.png" width="420" alt="Main page as a tile wall">
  &nbsp;&nbsp;
  <img src="screenshots/preview_2_spieleliste.png" width="420" alt="Game list with covers">
</p>
<p align="center">
  <img src="screenshots/preview_9_liste_raster.png" width="280" alt="Grid view">
  &nbsp;
  <img src="screenshots/preview_12_galerie_flow.png" width="280" alt="Cover flow">
  &nbsp;
  <img src="screenshots/preview_11_spiel_info.png" width="280" alt="Game info page">
</p>
<p align="center">
  <img src="screenshots/preview_16_town_tafel.png" width="280" alt="Dragend Town: the board">
  &nbsp;
  <img src="screenshots/preview_17_town_fenster.png" width="280" alt="Dragend Town: the Town window">
  &nbsp;
  <img src="screenshots/preview_18_weihnachten.png" width="280" alt="Christmas decoration with snow">
</p>
<p align="center">
  <img src="screenshots/preview_22_menue_kacheln.png" width="280" alt="The menu on X as tiles">
  &nbsp;
  <img src="screenshots/preview_23_erfolge.png" width="280" alt="Achievements of a game as badges">
  &nbsp;
  <img src="screenshots/preview_24_hintergrund.png" width="280" alt="Main page with your own background image">
</p>
<p align="center">
  <img src="screenshots/preview_20_systemmenue.png" width="420" alt="The system menu in its new order">
</p>
<p align="center">
  <img src="screenshots/preview_21_ladebilder.png" width="860" alt="Ten loading screens in the style of the systems">
</p>
<p align="center"><sub>Main page as a tile wall, game list, grid, cover flow, info page, Dragend Town (board and Town window), the Christmas decoration, the menu on X, achievements, your own background image, the system menu and the ten loading screens (they show the cover of the game, here a made-up one). Every image rendered straight from the program code (<code>tools/screenshots_bauen.py</code>); covers, names, messages and save data are placeholders.</sub></p>

---

## New in v5.5

Seventeen builds since v5.4 (456–472). The highlights —
everything else is in the [changelog](CHANGELOG_EN.md):

- **Continue right where you stopped:** when you leave a game, Dragend
  remembers the spot and a picture. The next start continues exactly there,
  even if the MiSTer was switched off in between. For NES, SNES, PlayStation,
  Game Boy, Game Boy Advance and Master System.
- **Own buttons and settings for a single game**, switched on in the context
  menu. Save games and achievements stay the same.
- **New loading screens:** ten small scenes in the style of the system, with the
  cover of the game.
- **New system menu:** 15 groups with clear names, none longer than twelve
  lines, plus **“Find a setting”**. “What does this do?” is now available in
  English too.
- **Dragend OSD (beta):** if you like, Dragend replaces the MiSTer menu, is
  there right after power-on and shows HDMI and CRT at the same time. The
  installer asks, the default stays the normal variant.
- **Faster:** the menu appears sooner after power-on, and the grid scrolls more
  smoothly while you hold a button.
- **Dragend Town easier to read:** chat and what is happening are separate.
- **Dragend Town on the PC:** a small window shows who is online and what they
  are doing ([`pc_tools/`](pc_tools/README.md)).
- **Fixed:** the installer no longer damages other programs in the `Scripts`
  folder, and a script started from the MiSTer menu can no longer block the
  MiSTer.

## New in v5.4

Forty-five builds since v5.3 (411–455). The highlights —
everything else is in the [changelog](CHANGELOG_EN.md):

- **Ready sooner:** at power-on the boot logo appears after a good two seconds
  instead of a black screen, and the menu comes first; everything else starts
  after it. Scrolling in grid, gallery and cover flow is smoother, and arcade
  opens faster.
- **Tidying up on the MiSTer:** **delete games** (arcade too, with a bin, off by
  default), find **covers without a game**, and **find ROM folders** that have
  another name or place.
- **Setup without waiting:** box art and thumbnails load in the background while
  you already browse. Pads are mapped the way they are in the MiSTer OSD.
- **Playing together:** **netplay** with misternetplay, set up with the pad, with
  a list of open rooms. The town adds **shared ratings**, the **ticker** and the
  **retro quiz of the day**.
- **Attract mode with real gameplay**, from selected systems if you like. The
  **presentation** now shows everything, in nine chapters.
- **A picture for games without a cover**, **similar games** in the context menu
  and the “never played” filter. The magazine reviews from **kultboy.com** now
  run with the owner's consent.

<details>
<summary><b>Older versions: v5.3, v5.2, v5.1 and v5.0</b></summary>

### New in v5.3

Forty builds since v5.2 (371–410). The highlights in six points —
everything else is in the [changelog](CHANGELOG_EN.md):

- **Dragend Town:** your MiSTer in Discord — who is playing what, RA
  achievements, netplay search. With the own **Town bot** you also get a
  live **board**, leaderboards, “2 online” on the main page, the **Town
  window** to read and write on the TV and **mail** from player to player;
  reachable from anywhere through Tailscale Funnel. PDF guides for the
  [host](docs/Dragend_Town_Setup_EN.pdf) and for
  [fellow players](docs/Dragend_Town_Players_EN.pdf).
- **Management in the browser:** rename, move, delete and upload games,
  assign covers, statistics, thumbnails — from phone or PC.
  The **phone page** searches all games and starts them on the TV (QR code
  in the system menu). Plus
  **Dragend PC** for Windows (separate release, see below).
- **Pads and OSD:** pads follow the OSD mapping, L+R+Start+Select returns
  with every pad (optionally L+R+L2+R2), no more getting stuck in the OSD
  without a keyboard, **Update All from the OSD** (Dragend waits), Network
  & Bluetooth under System → Network & stream.
- **RetroAchievements:** sound and hardcore mode, NES and SNES through the
  RA core; **arcade** with one line per game, a **loading screen per
  system**, the main page counts games instead of files.
- **Faster:** the game list while holding a button, and the first own
  picture appears about half a second earlier at power-on; the Christmas
  snow runs in C and pauses while scrolling.
- **First aid** knows SMW hacks, Zelda randomizers and pads in Xbox mode;
  the **Kultboy** reviews span several magazine pages.

### New in v5.2

Thirty-two builds since v5.1 (339-370). The essentials in six lines -
everything else is in the [changelog](CHANGELOG_EN.md):

- **Your data kept safe:** **back up game saves** to USB or NAS
  (optionally every week, restore one at a time with a question),
  **backup & move** for all settings, **bring back the previous
  version** and **report a bug** - under System -> Backup & help and Start & updates.
- **Faster into the frontend:** at power-on the MiSTer menu now shows
  for only about **2 seconds** (was 3.7), the way back from a game is
  shorter, and getting stuck in the OSD afterwards is fixed.
- **The time machine:** a category by release year, with a travel
  effect. Plus **your own magazine-style ratings** ("Old but Gold") and
  the **magazine reviews from kultboy.com** in the context menu.
- **One entry per title** with a version choice, a **ROM watcher** that
  shows new games after 2-3 seconds, and an **arcade check** that tells
  you why a game won't start.
- **The presentation** in nine chapters now starts a game itself,
  pages through the manual and travels with the time machine. Plus a
  **MiSTer background in Dragend style** and **Christmas decorations**.
- **Explained:** every system-menu item explained - as a PDF and right
  in the menu ("What does this do?") - plus the **storage** overview.
  New licence: **GPL-3.0-or-later**.

### New in v5.1

Twenty builds since v5.0 (319-338). The essentials in six lines -
everything else is in the [changelog](CHANGELOG_EN.md):

- **Computers with games:** C64 (One-Load), Amiga (AmigaVision and ADF
  disks), Amstrad CPC and DOS (0MHz) as categories of their own with a
  console photo and badge - plus a **computer check** that tells you
  what is missing.
- **Back from a game by pad:** Start+Select+L+R on a Nintendo pad, even
  while MiSTer locks the controller. Plus a **controller test** that
  shows every button you press.
- **Fast and calm:** start in **1.9 seconds** with 41,397 games (bench
  24), page turns without a full-screen redraw, no pad stall in the
  first seconds, and a first start on a fresh card that you can see.
- **Scroll speed up to 4x** - at 3x and 4x a held step jumps several
  rows.
- **An attract mode you can use:** only games with a cover, OK starts
  the game shown, left/right switches the system. Plus a **boot logo to
  choose** and **RetroAchievements awards** right in the list.
- **Box art download without a third-party mirror:** whatever Update
  All has already delivered is detected and not downloaded again. New:
  a **beginner's guide** as a PDF.

### New in v5.0

Forty-four builds since v4.9 (275-318). The essentials in six lines -
everything else is in the [changelog](CHANGELOG_EN.md):

- **The main page has six views** instead of three: list, grid and
  gallery are joined by **tile wall**, **dashboard** and **carousel**
  (HDMI only). Plus **20 cut-out console photos** as the category
  picture - categories without a photo keep their badge.
- **The game list has four:** the **coverflow** now sits alongside the
  classic gallery as an equal - the selected cover large in the
  centre, its neighbours smaller beside it.
- **A game's info page** (context menu -> *Info*): cover, data,
  playtime and description on one screen.
- **Core management:** an overview of every installed core with its
  age, a core version **per game**, and a choice between the standard,
  the RetroAchievements and the **netplay** core at launch.
- **Held keys no longer pile up:** ten presses become one jump. A
  change of direction used to take up to 424 ms, now 81 ms - measured
  on the device (bench, section M).
- **The bench presses the keys itself.** Section M feeds real key
  presses through the real input path instead of setting the index and
  drawing - so what it measures is what happens when you press.

</details>

## Install: one file, one click

1. **[Download `Frontend_Install.sh`](https://github.com/dragrem2k-coder/mister-frontend/releases/download/installer/Frontend_Install.sh)** – a single small
   file. (Alternatively from the repository:
   [`Scripts/Frontend_Install.sh`](https://raw.githubusercontent.com/dragrem2k-coder/mister-frontend/main/Scripts/Frontend_Install.sh), right-click → *Save
   link as*.)
2. Copy it to `/media/fat/Scripts/` — over WinSCP, or with the SD card in
   your PC.
3. On the MiSTer: run **Scripts → "Frontend Install"**.

The script fetches everything else itself, sets up autostart and
launches the frontend when it is done. No SSH, no unpacking.

**Updating:** run the same script again. Your cover art, music and
settings are left untouched.

**Uninstalling:** `Frontend_Uninstall.sh` — your MiSTer is exactly as it
was. Nothing in the system is modified, no kernel, no image.

No internet on the MiSTer, or prefer SSH or a manual install? See
[Setting up Dragend with the PC (PDF)](docs/Dragend_with_the_PC_EN.pdf), page 14.

### Dragend OSD (beta): Dragend instead of the MiSTer menu

The first time, the installer asks how Dragend should run:

- **Normal** (default): Dragend starts on top of the MiSTer menu, as before.
- **Dragend OSD (beta):** Dragend replaces the menu. After power-on you are in
  Dragend right away, the MiSTer menu looks like Dragend, and **HDMI and a CRT
  can run at the same time**, each in its own resolution.

Already installed? Choose **System → Start & updates → Dragend OSD (beta)**, you
also switch it off there. To remove it completely, run **Scripts →
Frontend_OSD_Beta**, then everything is as it was.

> **This is a beta:** new and tested on few devices. `MiSTer` and `menu.rbf`
> stay on the card unchanged. If the Dragend OSD fails to start once, the
> original starts by itself the next time. Emergency exit on a PC: delete the
> folder `dragend_osd` on the SD card.

More in the [manual, section 3b](docs/MANUAL_EN.md#3b-dragend-osd-beta-build-467).

### Add-on program for the PC: Dragend PC

**[Download Dragend-PC.exe](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v2.9)** – Dragend PC has its **own release**
(*Dragend PC pc-v2.9*), separate from Dragend itself: under *Releases*
the one with “pc-v” in its name. A single file, no installation. For Linux the same
release has `Dragend-PC-Linux.tar.gz` (beta).

<p align="center">
  <img src="docs/_anleitung_assets/pc_erfolge_en.png" width="49%" alt="Dragend PC: achievements">
  <img src="docs/_anleitung_assets/pc_karte_en.png" width="49%" alt="Dragend PC: set up">
</p>

- **With the SD card in the PC:** prepare an empty card, put Dragend on it, fetch
  covers and compute thumbnails, back up saves.
- **Over the network:** upload and patch games, fetch and swap covers, manage files, back up,
  start update_all.
- **New in 2.2:** all your RetroAchievements with icons, read game manuals from the
  MiSTer, open magazine reviews at Kultboy.
- **Also:** use the stream overlay, Dragend Town, statistics and your own ratings.

It finds the MiSTer in the home network by itself; switch on *System → Network & stream → Browser
management* at the MiSTer. No SSH, no password. Guide:
[as a PDF](docs/Dragend_with_the_PC_EN.pdf), in detail in manual 13k.

### Recommended: box art, screenshots and manuals via Update All

The pictures and manuals that **Update All** brings along suit the
frontend best. In Update All go to *Settings → Extra Content* and select
the **Game Artwork DBs** (covers, screenshots, title screens) and the
**manuals** – the entries may be labelled slightly differently depending
on your Update All version. Everything lands under
`/media/fat/docs/<system>/`, exactly where Dragend finds it by itself:

- **Covers** show up in every view, without copying or renaming.
- **Screenshots and title screens** are cycled with R2 on the marked game.
- **Manuals** open from the context menu (X on the pad, F1) with *Show
  manual*.
- The same folders supply **year, genre, player count** and the
  **descriptions**.

The file names match the MiSTer collections, and Update All keeps them
up to date. Whatever is still missing, *System → Covers & game data → Download covers* fetches from the internet – anything already found is not
downloaded again. Update All is not required: your own covers always
win.

---

## Features

### Your collection

| | |
|---|---|
| **Views** | Game list: list, grid, gallery, cover flow. Main page: the first three plus tile wall, dashboard and carousel — set separately, switched with F10 / Select+Y. On a CRT: list, grid, gallery |
| **List polish** | Scroll speed as a number (0.5x to 4x, never faster than your device can draw), folders before or after the games, favourites first, game count on folders (“Hacks [412]”) |
| **Large grid tiles** | Ten tiles of 270×361 instead of twenty-one of 176×235. Back to the small grid with `touch /media/fat/frontend/raster_klein` |
| **Cover art & game info** | Your own set under `art/`, plus the database under `/media/fat/docs` if you have it. A download script is included |
| **Game descriptions** | Shown next to the cover in gallery view |
| **Filters** | By genre, year, player count and developer (Tab / Select+L2+R2), remembered per category — under an automatic or **your own name** |
| **Arrange the home page** | Decide the order and visibility of the categories yourself. “System” always stays, last |
| **Search** | Type to narrow the list instantly |
| **Context menu** | **F1**, or **X** on the pad, shows what is possible right here — favourite, completed, hide, search, filter, jump to letter, view, random. All of it existed already, just spread over seven different keys |
| **Button legend** | Bottom right, next to the clock and network symbol: “A:Open  B:Back  X:Menu  Y:Music”, in the lists next to the number and with “L2:Favorite”. On HDMI, and it yields to any message |
| **Hide entries** | Take single games, whole folders or a category out of the display. Nothing on the card is touched, and an overview brings it all back |
| **List cleanup** | Boot files, beta/proto/hack tags and duplicate regions drop out during the scan — the best region wins. Plus an optional “only games with a database match” |
| **`gamelist.xml`** | If you curated your ROM folder with Skraper, the file is read: year, genre, players, publisher, description, cover. No setting needed, and your own data always wins |
| **Favourites & collections** | Your own lists across all systems — **including the favourites you marked in the MiSTer OSD** (one list, two sources; nothing is written to your favourites file) |
| **Recently played** | Its own category, sorted by last launch |
| **ZIP archives** | ROMs inside archives are found and launched without ever extracting anything |
| **Single-game folders** | Dissolved automatically — matters for PSX, Mega CD and Saturn, where each game sits in its own folder |
| **Multi-disc games** | “Game (Disc 1/2/3)” becomes **one** entry; on launch the frontend asks which disc. Only with at least two parts in the same folder under the same remaining name — two versions stay two entries |
| **Game manuals** | If a manual (PDF, text, Markdown) sits under `/media/fat/docs/<core>/`, the context menu offers **Show manual** — displayed with MiSTer's own viewer. The entry only appears when there really is one |
| **ROMs on NAS/USB** | Network shares and USB numbers above 5 are discovered dynamically |
| **NFC tags** | Zaparoo is detected and launched; the frontend tells you the command for the tag. Nothing is written into Zaparoo's folder |
| **Storage watch** | Plugged a stick in? The frontend says so — and on request reads back **only what changed** instead of everything |
| **ROM watch** | Add or remove a ROM while it runs — over WinSCP or MiSTer Companion — and Dragend re-reads **only the affected system** once copying has finished. Can be switched off |
| **Delete games** | Arcade too: X on the game, into a bin first, can be brought back at any time. Save games stay, and so do ZIPs another game needs. Off by default |
| **Clean up** | Finds covers and thumbnails of games that are gone, with number and size per system. Nothing is deleted on its own |
| **Find ROM folders** | Finds game folders with another name (“Super Nintendo”) or place and asks about each one. Nothing is moved |

### Personal

| | |
|---|---|
| **Trophy room** | A profile screen: most-played game, favourite system, achievement count |
| **Year in review** | Statistics for the current calendar year |
| **Playtime tracker** | How long, how often, when last — per game and per system |
| **Top 10 lists** | By playtime, launch count, systems |
| **Time machine** | Pick a year on the wheel and Dragend shows the games from exactly that year – all together, per system and your ratings from back then. The years are read only once and remembered. "Back to the present" with one press. Flash, vortex and time travel sound on the way (can be switched off, any button skips). Costs nothing unless you travel |
| **Magazine reviews from kultboy.com** | The reviews of each game from old German games magazines: list with magazine, issue and rating, plus the **scanned magazine page** with zoom – online on demand, nothing is stored. A switch, OFF by default |
| **Your own ratings** | Like an old games magazine: fun in percent, plus graphics, sound/music and controls depending on the device if you like, a "Dragend hit" stamp from 85%. A short question after playing (A saves, B later), verdict, second opinion, "then and now", a test archive per system, a **monthly issue** and CSV export. **Can be switched off — and starts off after an update** |
| **RetroAchievements** | Progress, achievements of every game (menu on X), popup when you earn one |
| **Completed & custom achievements** | Also for games RA does not support |
| **Easter eggs & frontend level** | Hidden achievements, anniversary notes, seasonal decorations |
| **Random Pick** | Draws random games you have not played yet – if you like, only from the systems you choose |
| **The draw, with sound** | Titles spin like a wheel while a draw sound plays — duration 1–5 s, adjustable or off |

### Display & sound

| | |
|---|---|
| **CRT (15 kHz) and HDMI** | Each with its own look and layout, not one as a side effect of the other |
| **Portrait (TATE)** | Its own layout for rotated screens — the tile size is computed, not hard-coded |
| **Theme editor** | Change and save colours while running, no hand-edited file |
| **Themes** | Colour schemes, accent colour, adjustable screen margin |
| **System art box** | The category menu shows the highlighted system's logo on the right — the logos are included |
| **Attract mode** | Screensaver showing cover art, with real gameplay and only chosen systems if you like; delay from 30 s to 15 min |
| **Boot animation** | Your own video, or the built-in D-pad animation |
| **Music** | Your MP3s or Rainwave internet radio (five stations), one shared volume control |
| **Navigation sounds** | Generated tones, can be switched off |
| **MiSTer's own fonts** | The `.pf` character sets in `/media/fat/font` are read and used — the same typeface as the OSD |
| **Shadow masks** | MiSTer's own `.png` masks as a grid over the picture, four strengths |
| **Background images** | Your own images behind the list, dimmed and cropped; several are cycled |
| **Fine details** | Scrollbar on the right, accent bar per row, hairline to the cover column, accent rule above the list — one switch for all of it, cost measured (+0.04 ms per scroll step) |
| **CRT test pattern** | For setting geometry and sharpness |

### Technical & control

| | |
|---|---|
| **Language** | German / English, switchable at any time |
| **Custom key mapping** | Keyboard and gamepad freely assignable |
| **Autostart** | On/off from the menu |
| **Stream overlay for OBS** | Shows game, cover and music track in a browser source; every row can be switched off individually, the game title included. The **achievement popup** shows new RA achievements at once — with a queue, counting points and a corner of its own. Plus the **achievement wall**: every achievement of the running game as a grid, the tile you just unlocked flashes, and it can scroll through a fixed window. Next to it you can place the **running game's cover** — top, bottom, left or right |
| **For streamers** | **Input display** with a pad in the style of the system, **timer** and per-game **death counter**, used from your phone or on the pad, and your **Twitch chat** decides in Random Pick which game to play |
| **Clock** | MiSTer has no battery clock; the frontend fetches the time over SNTP, and you set the time zone once in half-hour steps |
| **Prepare thumbnails** | Pre-compute covers once so nothing loads in later |
| **Dragend PC** | Add-on program for Windows, as a beta also for Linux: put Dragend on the SD card, prepare a new card, check the card, compute thumbnails on the PC, back up saves (also over the network), swap covers, upload cover and ROM folders, manage the files on the MiSTer, start update_all, patch ROMs, view your RetroAchievements, get covers, screenshots, title screens and game manuals for a system or a single game, read game manuals, use the stream overlay, Dragend Town, statistics — [download: own release pc-v2.9](https://github.com/dragrem2k-coder/mister-frontend/releases/tag/pc-v2.9) (`pc_tools/`) |
| **Dragend Town** | Chat and post on the TV, since build 477 also without Discord. On request post to Discord what you play, RA achievements and netplay searches; with the Town bot also a live board, leaderboards, the board on the TV, Town window, mail and shared ratings (town rating, opinion box, taste comparison) (`town_bot/`). On the PC a small window shows who is online and lets you write ([`pc_tools/`](pc_tools/README.md)) |
| **Netplay** | Play together over the internet with misternetplay (NES, SNES, Game Boy): set up with the pad through the town or with a script, see open rooms and join. Dragend does not distribute games. [Guide for players](docs/Dragend_Netplay_Players_EN.pdf). |
| **C module** | `libdragend.so` scales images about 100× faster. Optional; without it Python does the work |
| **Picture guard** | Brings the picture back when MiSTer re-initialises the framebuffer and the Linux console shows through (kernel 6.18) |
| **JPEG thumbnails** | Large thumbnails are stored compactly — folders open noticeably faster |
| **Scan protection** | Symlink loops and excessive nesting are detected instead of followed forever |
| **`update_all` from the menu** | Launches the existing script; the label names the last run (“23 days ago”) |
| **Continue where you stopped** | Dragend remembers the spot and a picture when you leave a game and continues there, even after switching off. NES, SNES, PSX, Game Boy, GBA, Master System |
| **Own settings per game** | Buttons, filters and core options for one single game, switched on in the context menu. Save games and achievements stay |
| **Core browser** | Pick the core build per system, with a warning when `update_all` has deleted the chosen file |
| **Core updates: what’s new** | After an `update_all` run: which cores are new, changed or gone. Its log is **not** parsed — what is compared is the state of the core folders before and after, which is correct whatever version of `update_all` you have |
| **Report on itself** | `--show` writes down what is installed, how it is configured and how fast it runs — as a file in `/tmp` — and then runs the presentation |
| **Presentation** | System → Info → Presentation (or `--demo`): Dragend in nine chapters — presentation pages and the **real screens**: collection, every colour scheme as a mini interface, settings in six groups, the speed of each view **measured on the device**, your numbers. Right/A next, left/B back, hold B to end |
| **Package check** | A half-applied update ends in an instruction, not a crash |

All of it in detail: **[Manual](docs/MANUAL_EN.md)**.

---

## Controls, briefly

| Key | Pad | |
|---|---|---|
| Arrow keys | D-pad | Navigate |
| **F1** | **X** | **Context menu** — what is possible right here |
| Enter | A / Start | Select, enter folder |
| Esc | B / Select | Back |
| F2 or `/` | Select + A | Search |
| Tab | Select + L2/R2 | Filter |
| F6 | Select + X | Achievements of the game (also in the menu on X) |
| F7 | — | Mark completed |
| F8 | L2 | Favourite, in Arcade too |
| — | R2 | Switch picture |
| F10 | Select + Y | Switch view |
| F11 | — | Launch a random game |
| F12 | Guide / Mode | Open the MiSTer OSD |
| **F1** *(in a game)* | **X** | Back to the frontend. Esc does the same but must be held for ~0.6 s |

**F9 is deliberately left free.** MiSTer uses it itself to switch
between console and graphics mode — the frontend even injects it. The
key-mapping wizard rejects it for that reason.

The full mapping is in the
[PDF guide](docs/Dragend_with_the_PC_EN.pdf), page 8.

---

## All PDF guides

| Guide | | |
|---|---|---|
| **Quick guide** – the essentials on two pages | [English](docs/Dragend_Quick_Guide_EN.pdf) | [Deutsch](docs/Dragend_Kurzanleitung.pdf) |
| **Setting up Dragend with the PC** – every step with pictures | [English](docs/Dragend_with_the_PC_EN.pdf) | [Deutsch](docs/Dragend_mit_dem_PC.pdf) |
| The system menu explained | [English](docs/Dragend_System_explained_EN.pdf) | [Deutsch](docs/Dragend_System_erklaert.pdf) |
| Feature list | [English](docs/Dragend_Feature_List_EN.pdf) | [Deutsch](docs/Dragend_Funktionsliste.pdf) |
| Dragend Town: for players | [English](docs/Dragend_Town_Players_EN.pdf) | [Deutsch](docs/Dragend_Town_Mitspieler.pdf) |
| **Netplay: for players** – set up, open a room, join | [English](docs/Dragend_Netplay_Players_EN.pdf) | [Deutsch](docs/Dragend_Netplay_Mitspieler.pdf) |
| Dragend Town: setup for the host | [English](docs/Dragend_Town_Setup_EN.pdf) | [Deutsch](docs/Dragend_Town_Einrichtung.pdf) |
| Town bot and netplay server on Linux | [English](docs/Dragend_Server_Linux_EN.pdf) | [Deutsch](docs/Dragend_Server_Linux.pdf) |
| Setting up OBS | [English](docs/Dragend_OBS_Setup_EN.pdf) | [Deutsch](docs/Dragend_OBS_Einrichtung_DE.pdf) |
| SNES ALTTP Tracker & SMW Hacks | [English](docs/SNES_Tracker_SMW_Hacks_Setup_EN.pdf) | [Deutsch](docs/Einrichtung_SNES_Tracker_SMW_Hacks.pdf) |
| Secret codes: hints | [English](docs/Secret_Codes_Hints_EN.pdf) | [Deutsch](docs/Geheimcodes_Hinweise.pdf) |

---

## MiSTer Linux from 2026-09-07 (kernel 6.18) — works as of build 169

The MiSTer Linux update of **7 September 2026** moves the kernel from
5.15.1 to 6.18.x and changed framebuffer access along the way. The
MiSTer forum puts it plainly: *"Front Ends have to be patched due to
framebuffer changes"* — **Degauss**, the **Zaparoo Frontend** and
**Console Mode** all had to follow.

You can recognise it by this line in `dmesg`:

```
fb0: sys_fillrect: framebuffer is not in virtual address space.
```

**What is different on this kernel — measured, not guessed:**

On quit the frontend injects F12 so MiSTer brings its OSD back. On the
new kernel **that first F12 does not land.** From the log of a device
running 6.18.38:

```
Exit: injiziere F12 (1/3)
Exit: MiSTer bei   1% - das OSD ist NICHT gekommen, fasse nach
Exit: injiziere F12 (2/3)
Exit: MiSTer bei 100% - das OSD ist da
```

So since build 169 the frontend checks MiSTer's CPU load after the F12
to see whether the OSD actually appeared, and retries up to three
times. Without that you are left with a black screen and a blinking
cursor, followed by the login greeting — exactly the reported symptom.

On top of that there is a `/dev/mem` fallback in case `/dev/fb0` cannot
be mapped at all on a given device (the same route Degauss took). Where
normal mapping still works, it is never used.

**And since build 184 the startup is covered on 6.18 too.** After the
update a user reported *"I'm stuck in the OSD and hear the frontend's
music"*, plus a login greeting that came back after 20-30 seconds of
idling and stayed until the next key press. The cause is the same as
with the F12: **a single F9 no longer lands reliably on this kernel.**
MiSTer re-initialises the framebuffer several times — in one device's
`dmesg` at second 3, 41, 48 and 51 — and knocking before that is
knocking at a door that does not exist yet.

So on **kernel 6 and newer the frontend now switches on the console
machinery from builds 146-166 by itself**: the F9 is repeated, a watch
wipes foreign output out of the picture, and console blanking stays
off. On 5.15.1 **nothing changes** — the build-145 behaviour that has
been running there for weeks stays.

Either side can be forced without waiting for a build:

```
touch /media/fat/frontend/konsole_mechanik_an     # always on
touch /media/fat/frontend/konsole_mechanik_aus    # always off
```

Which way it went is in `/tmp/frontend.log`:
`Konsole: Mechanik AN (Kernel 6.18.38-MiSTer)`.

**Something broken?** Run the probe — two minutes, changes nothing, and
it states in plain words where the problem is:

```
python3 /media/fat/frontend/kernel_probe.py
```

**Prefer to stay on the old kernel?** Set `update_linux = false` in
`/media/fat/downloader.ini` and restore `linux.img` and `zImage_dtb` to
release 20250402 (kernel 5.15.1). `update_all` now switches by itself
to a distribution that holds Linux on a stable release — pick
*MiSTer-devel (Edge Linux)* in the settings screen if you want the
newest.

---

## Requirements

- A MiSTer FPGA with a current Main and Linux image
- Free space on the SD card: around 20 MB for the frontend, plus your
  cover art
- Network for downloads and radio. Everything else works offline

Not needed: SSH, any extra package, any change to the system.

---

## Why another frontend?

The usual worry about a frontend on the MiSTer is performance — there is
no GPU, and the ARM CPU is busy already. That is exactly where the work
went: more of it into measuring and fixing than into features. You
should not feel the menu in day-to-day use.

There are alternatives, and they are good: **Zaparoo Frontend** (bigger,
maintained by several people, with NFC tags) and **Taki Udon's Console
Mode** (fully controller-driven, very approachable). What is different
here:

- **No system changes.** A Python program on an untouched MiSTer.
  Uninstalling leaves nothing behind.
- **No dependencies.** Standard library only.
- **CRT on equal footing with HDMI**, not as an afterthought.
- **The collection should feel alive**, not merely browsable — the
  trophy room, the year in review and the play diary are the point, not
  decoration.

To be straight about it: this is a hobby project, not a team product.
Fewer setups tested than a large community project would manage, but
tuned very closely to one machine that gets used every day.

---

## Measured on the MiSTer

Our own numbers instead of "fast" and "lightweight": measured with the
built-in bench (below) on a DE10-Nano at 1920×1080, with **40,183 games
in 29 categories** (start: bench 36, build 453, 2026-12-24; the rest:
bench 34, build 447).

| What | Time |
|---|---|
| Power-on: from the finished MiSTer menu to **Dragend's boot logo** | **2.4 s** |
| … until Dragend is **ready to use** | **7.2 s** — 1.0 s of it loading the program, 0.9 s the game list, 1.1 s the first menu picture |
| Start from the running system until the **categories are ready** | **2.1 s** — 0.052 ms per game |
| Scroll step, **main page** (median) | list 9.0 ms · grid 11.2 ms · gallery 19.6 ms · tile wall 15.6 ms · dashboard 19.0 ms · carousel 30.4 ms |
| Scroll step, **game list**, covers in memory (median) | list 28.3 ms · grid 13.2 ms · gallery 24.2 ms · coverflow 23.5 ms |
| Key held, **covers from the card** (mean) ¹ | grid 19 ms · gallery 33 ms · coverflow 40 ms |
| **Opening a category** with 1,259 entries | 0.23 s the first time, 0.12 s after that |
| **Returning from a game** (median of 20 games) | 1.6 s from the menu to the first picture, 2.5 s from the exit button |
| **Memory** | 91 MB after start-up, 136 MB while a game runs — Linux has 491 MB on the MiSTer |

¹ Cover flow: bench 36, build 451 (50 ms before). The times depend on the
collection. The frontend measures every real return itself.

To be honest about it: Dragend runs in Python, without a single extra
dependency. A compiled program starts faster and needs less memory. In
return Dragend changes nothing on the MiSTer — no main program of its
own, no kernel, no image — and still comes back by itself after a game.

## Measure it yourself: `--bench`

From build 177 the frontend can measure itself — one fixed,
repeatable run instead of hand work with a profile switch and a log
file:

```
killall -q python3                         # stop a running frontend
python3 /media/fat/frontend/frontend.py --bench
```

The report goes to the console and to `/tmp/dragend_bench.txt`. It
takes two to four minutes depending on the device and now has twenty-four
sections (A to X) — each one exists because a number was missing that
a decision needed. The most important ones:

| | |
|---|---|
| **A Startup** | How long starting takes — also **per game**, so 2,000 and 97,000 games stay comparable |
| **B Drawing** | Full page build and time per scroll step, for every view on both pages. Split into **cold / from the card / warm**, with the cold case broken down into decoding, scaling and rest |
| **C Image chain** | Downscaling in C versus Python, packing, writing and reading a thumbnail, decoding a PNG — on a **generated** image of fixed size, and therefore directly comparable between devices |
| **D Real file** | The same on a cover from the card. It depends on that one file and is explicitly **not** comparable — the gap to C is itself the finding |
| **E Scroll blitting** | Whether shifting the list block beats redrawing it. Measures alternately over three rounds and says **“too close to call”** when the difference is inside the spread |
| **F Reading the framebuffer** | What one look by the frame watchdog costs — the item that cost 2 ms per frame in Build 209 |
| **G Filesystem** | `os.stat` and `os.utime` in the draw path, with and without the cache |
| **H Transfer matrix** | Price per megabyte and per call, in eight sizes — the basis for every decision about partial copies |
| **I Short rows versus long** | Why the rectangle flip pays off, and from what area filling belongs in C |
| **J What a scroll step is made of** | Every item separately: restore, copy, flip, text, cards, cover — and the **rest**. If that stays large, an item is still missing |
| **K Which fill calls** | Every outermost fill call with size, count and time, twice per view: with a cover and with the cover skipped (the way fast scrolling behaves). The largest item stands next to what its area explains under the cost model |
| **R Opening a category** | Opening the largest list: preparing it and the first picture — first time, prepared anew, fully warm (build 343) |
| **S Returning from a core** | From the measurements of real games: from the detected menu to the first picture, broken down, and from the exit button (build 343) |
| **T Memory** | What the frontend occupies — after start-up, after the bench, peak, and while a game is running (build 343) |

Sections J and K are the reason anything here got faster at all: they
name the **largest single item, with a name and a number**, instead of
showing a total. And more than once they have convicted the measuring
tool itself — most recently in Build 245, when it turned out that
section K never produced the case in which Build 244's improvement
applies at all.

The run **writes nothing to the SD card**. No thumbnail, no setting,
no cache file; what it has to write in order to measure goes to a
temporary folder that is removed afterwards.

If something is wrong and you are sending feedback, `--bench` is the
most useful thing to include. It states in one file which device,
which resolution, and with or without the C module the numbers were
taken on — exactly what otherwise has to be asked for every time.

**Results on the DE10-Nano:** [docs/MEASUREMENTS.md](docs/MEASUREMENTS.md) — among them C versus Python for downscaling: factor 121–124, within 2 % across three runs.

---

## Where things live

| | |
|---|---|
| `frontend/` | The program. `frontend.py` plus the `fe/` package |
| `frontend/c/` | The optional C module and how to build it |
| `Scripts/` | Installer, uninstaller, cover art download |
| `dragend_osd/` | The Dragend OSD (beta): main program, `menu.rbf`, scripts and all source changes |
| `pc_tools/` | Dragend PC, the add-on program for Windows (ready-made under *Releases*) |
| `town_bot/` | The Discord bot for Dragend Town (for the server admin only; built by hand as `Dragend-Town-Bot.exe` under *Actions*) |
| `tools/` | Tests and diagnostics |
| `docs/` | Manual, PDFs, changelog archive |

---

## Help

If something does not work, troubleshooting is in the
[manual](docs/MANUAL_EN.md). The frontend logs to `/tmp/frontend.log` —
that file is the single most useful thing to attach to a report.

Licence: [GPL-3.0-or-later](LICENSE) (from Build 351) — anyone may use,
modify and share Dragend; whoever shares a modified version or builds on
it must do so under the GPL as well, with source code. Versions up to
Build 350 were MIT-licensed and stay that way
([LICENSE_MIT_bis_Build_350.txt](LICENSE_MIT_bis_Build_350.txt)).
`Scripts/MiSTer_RA.sh` is by sage2050 and keeps its MIT licence.
The time travel sound `frontend/sfx/zeitreise.mp3` (AudioPapkin,
pixabay.com) is under the Pixabay Content License, not the GPL
([QUELLEN.txt](frontend/sfx/QUELLEN.txt)).
