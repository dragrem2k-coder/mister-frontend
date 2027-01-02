# Changelog

Kept short: one block per release, covering what you actually notice.

If you want the details — which measurement led where, which attempt
failed, what a test caught — they are in the
[full archive](docs/CHANGELOG_ARCHIV.md) (every build from v1.1 to v4.4,
in German) — and from v4.5 on, right here in the blocks below.

Deutsch: [`CHANGELOG.md`](CHANGELOG.md)

---

## After v5.5 — not released yet

- **Dragend PC 2.9: fetch missing covers on the PC.** On the *Covers* page, *Fetch missing*
  gets them for one system, *All systems* for the whole collection. The PC computes the
  thumbnails right away (build 500).
- **Dragend PC 2.9 is also available for Linux, as a beta.** The same release has
  `Dragend-PC-Linux.tar.gz`: unpack and start. *Prepare a new card* is missing there (build
  500, a user's wish).
- **Covers come from Dragend's own web host first**, then from Libretro, then from GitHub, on
  the MiSTer and on the PC (build 500).
- **Freshly downloaded covers show up at once.** Until now they were missing until a restart
  if a system had no cover folder before, for example Nintendo DS (build 500).
- **"Selection glow: OFF" now works in the game lists too.** You get a calm bar with a line in
  the system colour (build 500, reported by a user).
- **The menu on X now uses tiles.** The game at the top with cover, play time and
  achievements, below it a picture with a short name for each entry. Prefer the list? Create
  the empty file `/media/fat/frontend/menue_liste` (build 499).
- **Achievements as badges.** All achievements of a game are icons on one page, and at the
  bottom you read what to do for the selected one. OK shows all, only earned or only locked
  ones (build 499).
- **The main page has square tiles of the same size.** Your own badges stay. The empty file
  `/media/fat/frontend/abzeichen_rund` brings the round ones back (build 499, a user's wish).
- **You see more of your background image.** There is no black box behind the text any more,
  and the cards are transparent. Solid as before: empty file `/media/fat/frontend/glas_aus`
  (build 499, a user's wish).
- **Dragend PC 2.8: images and manuals for all systems at once.** An overview shows what each
  system has and what can be added. You tick what you want and see beforehand what it will
  look like. The window is larger (build 499).
- **Dragend PC 2.8: thumbnails right away.** For every cover you fetch or swap, the PC
  computes the thumbnails at once. Scroll long lists with the mouse wheel (build 499).
- **Get just the images and manuals you want, with Dragend PC 2.7.** Covers, screenshots,
  title screens and game manuals from the update_all collections: for a whole system or only
  for the one game you have just added, with a preview and your own choice. Only what is
  missing is added, existing files stay (build 498).
- **More manuals are found.** For TurboGrafx-CD and Neo Geo CD, update_all puts the manuals
  into the folder of the neighbouring system. Dragend now looks there too (build 498).
- **Continue where you left off now works with the Nintendo DS.** When you leave a game,
  Dragend remembers the spot and a picture, and you carry on there at the next start. It
  needs the official core from `NDS_20270101.rbf` on, which update_all brings. The older
  NDS4MiSTer has only one slot, so nothing is remembered there (build 497).
- **The button legend is centred.** On the main page and in the lists. A long song title to
  its left gets a little less room for that and keeps scrolling (build 497, a user's
  wish).
- **"Simple view" is now called "Show fewer settings"**, because that is what it does
  (build 497, suggested by a user).
- **Nintendo DS has joined.** If the core (`_Console/NDS_….rbf`) and games (`games/NDS`,
  file type `.nds`) are on your MiSTer, the category appears by itself: with covers, game
  info, its own badge and loading screen. The core needs a 32 MB SDRAM module, 64 MB for DSi
  games. There are no achievements for it yet (build 496).
- **F10 on the main page is remembered.** If you pick the dashboard there with F10 (Select+Y
  on the pad), it is still there after you quit and start again. In the game lists F10 still
  only applies to the open system (build 496, reported by a user).
- **An update under the Dragend OSD stays on the screen.** Until now the MiSTer's login
  screen (`login:`) appeared after a few seconds while the update carried on unseen behind
  it. When you update from an older build to this one, it may still show briefly at the
  beginning (build 495).
- **"Netplay for players" guide.** Four pages: setting up with and without the town, opening
  a room, joining, and what the messages mean, in
  [English](docs/Dragend_Netplay_Players_EN.pdf) and
  [German](docs/Dragend_Netplay_Mitspieler.pdf) (build 495).
- **The achievements of a game are now in the menu on X.** *Achievements
  (RetroAchievements)* shows the whole list, even if you have not earned one in that game
  yet. Before, it took Select + X and only worked for games you had already started. The
  entry appears if RetroAchievements knows the game (build 494).
- **More games are recognized.** "Simpsons, The" and "The Simpsons" now count as the same
  title, and so do files with two titles in their name. For Neo Geo, Dragend looks in the
  right list. This also applies to the progress next to the cover (build 494).
- **The list of achievements appears at once.** Missing icons follow. For a game with 105
  achievements, the first time used to show nothing but "Loading achievements" for about 26 seconds
  (build 494).
- **Quick guide on two pages.** Setting up, adding games, buttons, settings and what helps
  if something does not work: [Quick guide (PDF)](docs/Dragend_Quick_Guide_EN.pdf), also in
  [German](docs/Dragend_Kurzanleitung.pdf) (build 493).
- **The Scripts folder is tidied up.** The MiSTer menu now lists seven of Dragend's scripts
  instead of fifteen. The others are in `frontend/skripte` and keep working as before.
  Scripts of other projects stay where they are. The file `frontend/skripte_alle` brings all
  of them back (build 493).
- **The setup names the right places.** For covers, game info and ratings it named a place
  that does not exist in the simple view (build 493).
- **Dragend PC 2.6:** *Check the card* knows the new folder. From build 493 on, version 2.5
  reports the tidied scripts as missing, which is a false alarm.
- **The system menu has a simple view.** It shows only the 36 most important entries in
  six folders. *Show all settings* brings back the rest, *Simple view* at the bottom of
  *System* hides it again. Hidden settings keep working, and *Find a setting* always
  finds everything. It is on with new cards. If you already use Dragend, you still see
  everything (build 492).
- **Layout packages: seven ready-made combinations of colors and views.**
  *System → Appearance → Layout packages* shows them right on your main page: left and
  right switch, A takes it, B puts everything back. Your previous look is remembered and
  stays in the selection (build 491).
- **Five new color schemes:** Midnight Blue, Cinema, Neon, Paper and Amber. You can also
  pick them on their own (build 491).
- **Bright color schemes look cleaner.** Visible boxes stood behind the text, also with
  the "Light" scheme (build 491).
- **Search games on your phone and start them on the TV.** *System → Network & stream →
  Phone page* shows a QR code. The page behind it searches all games, including arcade
  and zipped ROMs, and shows favorites, recently played and covers. If a game is already
  running, it can close it for you. You pick core, disc and *Continue* on the phone. It
  belongs to the browser management: same switch, same PIN, home network only
  (build 490).
- **Y can set the favorite in the lists.** The new switch *Y button in lists* is under
  *Input & language*. L2 then changes the music track there. The button legend and the
  help show it. By default Y stays on music (build 489).
- **On a new card, Arcade and Collections come before the consoles.** If you already use
  Dragend, your order stays as it is (build 489).
- **"Zufalls-Zock" is now called "Random Pick" in English**, in the menus and the manual
  (build 489).
- **Favorites work in Arcade too.** L2 and the menu on X did nothing there. Arcade games
  now join the *Favorites* category, with star and cover, and the random favorite can
  pick them. A console game of the same name is not affected (build 488).
- **The button legend is in the lists too.** Bottom right next to the number, on HDMI:
  "L2:Favorite  A:Start  B:Back  X:Menu  Y:Music". On a folder A reads *Open*, in the
  system menu *Select*. While music plays, the title keeps its room. The *Button legend*
  switch covers both (build 488).
- **The ROM watcher sees all of `ZELDA_MSU` and `SMW_HACKS`.** New MSU games,
  randomizer seeds and hacks in subfolders went unnoticed until you re-read the whole
  game list. They now appear by themselves, even if they were copied while Dragend was
  not running (build 487).
- **A new folder is watched right away, on every system.** Copy programs create the
  empty folder first, and Dragend sometimes re-read the list before the game was in it
  (build 487).
- **RA achievement icons have the right colours.** In the list behind Select + X, red
  and blue were swapped (build 487).
- **The cover download names the source behind every cover:** Libretro, web host or
  GitHub. Until now it looked as if everything came from Libretro (build 487).
- **An update no longer gets stuck behind the Dragend OSD menu.** The menu button put
  the menu on top of the installer, which was waiting for a key behind it. Dragend now
  brings it back to the front, and before the restart it waits 20 seconds at most.
  Both take effect from the update after this one (build 486).
- **The *Hybrid & Ports* badge now arrives with an update too.** The old "Custom Cores"
  badge used to stay in place, only fresh installations had the right one. Dragend
  replaces it on the first start. Your own picture stays (build 485).
- **Download covers finds everything again.** Libretro lists many covers but then does
  not deliver them, including well-known games such as Super Mario World and
  EarthBound. In a sample it was one in four. These covers now come from Dragend's own
  web host, and only after that from GitHub. If you have downloaded before, just run it
  again: it only fetches what is missing (build 484).
- **Covers that are only a link on GitHub are loaded.** Instead of the picture you got
  the name of another cover, and the game stayed empty (build 484).
- **Dragend PC 2.5:** *Fetch covers and compute thumbnails* uses the same three
  sources.
- **New category *Hybrid & Ports*.** It grew out of *Custom Cores* and also shows the
  games that run half on the FPGA and half on the ARM: Quake, Duke Nukem 3D, Blood,
  Sonic Mania, Maldita Castilla and others from `_Other`, plus everything from
  `_Pinedra Collection`. Until now Dragend hid `_Other` completely. You only see what is
  on the card, installing it stays with update_all (build 483).
- **Thumbnails on the PC: no more file errors for games without a cover.** The job used
  to list covers that do not exist, and creating it could keep the MiSTer busy for
  minutes. *Check thumbnails* no longer counts such games as "missing" either
  (build 483).
- **Stream overlay: the cover only loads once you pause.** Before, OBS fetched the whole
  picture from the MiSTer at every step and slowed it down while scrolling. If you use
  the overlay as a local file, create that file again once (build 483).
- **Input display: *show only one pad*.** With several pads on the MiSTer the stream
  only shows the one that was pressed last. The switch *Nur ein Pad zeigen* is at
  `/admin`, off by default, so two players still see both (build 482).
- **SNAC pads (beta) next to a second pad.** If somebody pressed a wireless or USB pad
  at the same time, or its stick did not rest exactly in the middle, the SNAC pad
  could vanish from the display (build 482).
- **The settings page of the overlay (`/admin`) only sends what you change there.** If
  it was still open somewhere, it used to turn back what Dragend PC had changed in the
  meantime (build 482).
- **Dragend PC 2.4:** the *Streamer* page now also has the switches *Show only one
  pad* and *SNAC pads (beta)*.
- **Beta: the input display also shows SNAC pads.** Dragend reads the buttons from
  the memory of the running game. This works with the RA cores, on N64 and Saturn
  with the normal ones too. PlayStation and N64 are recognised automatically, the
  others you teach once per game at `/steuern`. It has its own switch at `/admin`
  and is off by default. In games with achievements in hardcore mode the display
  stays off. So far only the PlayStation has been checked on the device (build 481).
- **Dragend PC 2.3: it remembers the lists from the MiSTer.** ROMs, covers and
  manuals are there at once, even after restarting the program. *Read again* reads
  the chosen system afresh, with the time of the last reading next to it. What you
  change with the program is updated by itself.
- **Dragend PC 2.2: new page *Achievements*.** All games you played with
  RetroAchievements, and for each game all achievements with their icons. Switch
  between softcore and hardcore, between unlocked and locked. You can search and
  sort, too.
- **Dragend PC 2.2: new page *Manuals & reviews*.** Gets the manual of a game from the
  MiSTer and opens it on the PC. Reviews from old German magazines open at
  kultboy.com in the browser. Both pages need build 480 on the MiSTer.
- **Dragend PC 2.2: game lists shortly after switching on.** The program now waits
  until the MiSTer has read large folders. It used to give up after a minute.
- **The stream overlay no longer gives away the OBS password.** Until now any device
  on the home network could ask for it. It stays saved, the settings page only says
  that there is one. An empty field leaves it as it is.
- **New guide: [Setting up Dragend with the PC](docs/Dragend_with_the_PC_EN.pdf).**
  From an empty SD card to a finished MiSTer, with pictures, in English and German.
  It replaces the quick guide, the beginner's guide and "Installation & Update".
  The guide for OBS has been rewritten, too.
- **update_all from the PC: the arrow keys now also work during the countdown.** ↑
  opens the settings of update_all. The key press used to get lost.
- **Dragend PC 2.1: new page *Streamer*.** Set the button display, timer, death
  counter and the Twitch channel for the vote on the PC, use timer and deaths there,
  copy the address for OBS. The stream overlay has to be on at the MiSTer (*System →
  Network & stream*).
- **One switch for the Dragend OSD (beta).** *System → Start & updates → Dragend
  OSD (beta)* switches it on and off again. The first time Dragend sets it up,
  for which the MiSTer needs the internet.
- **Dragend PC 2.0:**
  - **Prepare a new card.** Turns an SD card into a MiSTer card, using Mr. Fusion.
    This erases the whole card. If there are saves on it, the program offers to
    back them up right before.
  - **Files on the MiSTer.** Look at the SD card, USB drive and network drive,
    copy files and folders in both directions, rename them and create folders.
    What you delete goes to the trash. System files and files with credentials
    are locked.
  - **update_all from the PC.** Start it, follow it on the PC and use its keys.
  - **Patch ROMs.** Apply translations and other patches (IPS, UPS, BPS) to a
    game of your own. The original stays.
  - Files and update_all need build 478 on the MiSTer.
- **Dragend Town without Discord.** All you need is the address of the Town and a
  nickname. Sign up on the MiSTer with the pad (*System → Dragend Town*), in the
  browser or with Dragend PC. The way through Discord stays. The server has to
  run Town bot 2.4.
- **Dragend Town on the main page.** Once you are signed up, chat, post and the
  board are a category of their own there. You can now also write with the pad,
  using an on-screen keyboard.
- **Town bot 2.4:**
  - The Town keeps running when Discord cannot be reached, or without Discord
    altogether if you like.
  - A backup every day, also onto a USB drive (`usb_platte.sh`).
  - Block players, delete messages and allow netplay: `verwalten.sh` or commands
    in Discord.
  - `usb_platte.sh` now also works with NTFS drives. Before, it reported that
    the drive could not be written to.
- **Dragend-Server 1.1**, only for people running a Town: bot update, restart,
  log, players, backups and the USB drive from Windows, over SSH. German only.
  Build it yourself with `pc_tools/bauen_server.bat`.
- **Dragend PC 1.9:**
  - *My MiSTer* shows over the network how much space is left on the SD card and
    the USB drive, and how many games and covers there are per system.
  - The backup to the PC now also works over the network.
  - Before setting up a card, the program offers to back up the saved games.
  - *Check card* finds missing or damaged files, too little space and missing
    covers.
  - View existing covers and swap them for another picture.
  - Sign up for Dragend Town and open the Town window. You can now write there
    too.
  - Get the error report from the MiSTer.
  - Backup over the network, drives and the error report need build 477 on the
    MiSTer.
- **New for streamers** (all off by default, switched on at the settings page
  of the stream overlay, `http://<MiSTer-IP>:8080/admin`):
  - **Input display.** Your stream shows a pad in the style of the system and
    what you are pressing, with the button names for arcade games. Dragend reads
    the mapping from the MiSTer's own settings. Pads on a SNAC adapter do not
    work: they are wired straight to the FPGA, so Dragend cannot see them.
  - **Timer and death counter.** The death counter keeps its count per game. Use
    both from your phone or browser at `/steuern`, or on the pad if you like:
    hold Select and add a direction.
  - **Chat decides.** In Random Pick your Twitch chat votes with 1, 2 or 3 for
    the game to start. The channel name is enough, Dragend needs no login.
- **Dragend OSD, beta 4:**
  - On the CRT the selection glides to the next entry instead of jumping. When
    you scroll fast it jumps as before. Switch it off under *System → Picture &
    CRT → CRT: selection glides*.
  - Dragend now closes in about a second and a half, before it took five to
    nine.
- **Gone: half and quarter menu resolution.** On HDMI, Dragend always shows its
  menu in full resolution. If you had chosen half or quarter, *System →
  Picture & CRT* shows *Menu resolution back to full* once.
- **Update notice:** Dragend only offers builds that are newer than your own.
  Before, it could also offer an older one or the very build you had installed.
- **Thumbnails from the PC:** Dragend now also accepts them over the network in
  the small form it uses itself. This needs Dragend PC 1.8.
- **Quieter:** time machine and Random Pick.
- **Closing is faster** when the Town bot cannot be reached.
- **CRT:** the "Preparing cover thumbnails" dialog now shows its explanation at 320x240
  too.
- **Dragend PC 1.8:**
  - Thumbnails now take 139 instead of 344 KB on average and load in 31 instead
    of 42 ms on the MiSTer (measured with 60 large thumbnails). The program now
    stores them the way the MiSTer does itself: always on the SD card, over the
    network from build 476 on.
  - Covers with a damaged colour profile no longer count as errors. The program
    computes their thumbnails like all the others.
- **Dragend PC 1.7: covers and thumbnails directly on the SD card.** New page *SD
  card*: with the card in the PC, the program fetches the missing covers and
  computes the thumbnails for all games on it. Games on a USB drive work too.
  Nothing that exists is ever replaced.
- **Dragend PC 1.7: backup to the PC.** Saves, savestates, buttons and settings
  in one ZIP, without credentials. Only saves that are missing go back onto a
  card.
- **Dragend PC 1.7: put Dragend on the SD card from your PC.** New page *Set
  up*: put the card of a working MiSTer into the PC, choose language, time and
  browser management, done. Dragend starts the next time you switch on. No
  WinSCP, no script. It never formats anything and never touches a Dragend
  that is already there.
- **Dragend PC tells you** when there is a newer version of itself or of
  Dragend. Switch it off on the same page.
- **Dragend PC 1.5 and Town bot 2.3** name the new menu paths. `bauen_pc.bat`
  and `starten_pc.bat` also run when the PC only knows `py`.

## v5.5 — Continue where you stopped, own buttons per game, a new system menu and Dragend OSD

- **Version 5.5.** Builds 456–472. README, manual, pictures and the PDFs
  concerned are up to date. The installation guide now explains the question
  about Dragend OSD. The text for the GitHub release is in
  `docs/RELEASE_v5.5.md`.
- **New: Dragend Town on the PC.** A small Windows window shows who is online
  in the town and what they are doing, plus the latest messages if you like. It
  only reads and writes nothing to Discord. It is in `pc_tools/`, start it with
  `starten_town.bat` (needs Python).
- **New: continue right where you stopped.** Leave a game with the pad
  combination or Esc and Dragend remembers that exact spot, with the last
  picture. At the next start you choose *Continue* or *Start over*, even if
  the MiSTer was switched off in between. On the main page *Continue
  Playing* shows all remembered games with their picture. Works with NES,
  SNES, PlayStation, Game Boy, Game Boy Advance and Master System. Dragend
  uses savestate slot 4 for this, and only if it is free: a savestate of
  your own there is left alone. With RetroAchievements in hardcore mode you
  can only continue without achievements, and the dialog says so. Switch it
  off under *System → Games & cores → Advanced → Remember where you
  stopped*.
- **New: own buttons and settings for a single game.** Switch on *Own
  settings* in the context menu (X on the pad, F1). Whatever you then change
  and save in the MiSTer menu while playing applies to that game only:
  buttons, filters, aspect ratio, core options. The core's current settings
  are the starting point, only buttons have to be defined once more. Save
  games, savestates and RetroAchievements stay the same. All games set up
  this way are listed under *System → Games & cores → Advanced*. Not for
  arcade, Amiga, DOS and netplay.
- **New loading screens.** When a game starts, a small scene in the style of
  the system now plays, with the cover of the game in that system's colours:
  the cartridge drops into the console, the CD spins next to its case, on the
  C64 the picture builds up from memory, at the arcade machine the coin drops.
  Ten scenes, DOS now has one too. Starting takes as long as before, and they
  cost nothing while scrolling. An empty file
  `/media/fat/frontend/ladebild_alt` brings the old pictures back.
- **Town: "History & messages" is easier to read.** The left side only has the
  chat, the right side what is happening, and the top who is online. Several
  achievements in the same game share one line. Left/Right switches, also to a
  list with only the achievements. On a CRT there are the tabs *Chat*,
  *Playing* and *Achievements* for this.
- **The system menu has a new order.** Instead of eight groups, three of them
  more than twenty lines long, there are now 15 with clear names, such as
  *Appearance*, *Picture & CRT*, *Covers & game data*, *Games & cores* and
  *Backup & help*. None is longer than twelve lines; rarely used entries are
  in it under *Advanced*. *Open MiSTer OSD*, *Restart MiSTer* and *Quit
  Dragend* are directly under *System*. Every setting keeps its value.
- **New: "Find a setting".** The topmost folder in the system menu asks for a
  few letters and shows the matching settings with their group. It also finds
  what is only mentioned in the explanation: "wifi" leads to *Network &
  Bluetooth*. The hits can be changed right there.
- **Shorter lines.** The lines only name the entry and its state, without
  "-> turn on" behind it. On a CRT more of them now fit the screen completely.
  If a change needs a restart, a message says so when you switch.
- **Changing the color theme:** on HDMI the background kept the old color
  until the next screen. Now everything changes at once.
- **Searching with the pad on a CRT:** the scrolling text of long lines no
  longer paints over the letter grid.
- **Dragend OSD, beta 3.** Its switches are now under *Start & updates*, the
  picture switches under *Picture & CRT*. With "HDMI + CRT", "Prepare
  thumbnails" makes both sizes in one go: two processes now share the whole
  collection. Until now the second one only made the small pictures for the CRT
  and then had nothing left to do.
- **Fixed: missing text pages on the CRT.** With Dragend-OSD the CRT did not show
  pages such as "Report a problem" or notes from the Town, only HDMI did.
- **Removed: the screen mirror** (`:8080/mirror`). For streaming use a capture
  card on the HDMI output; with the Dragend OSD that also works while you play
  on a CRT. If the address is still a browser source in OBS, you can delete it
  there. If you play on a CRT only, without the Dragend OSD and without a capture
  card, you can no longer show the menu this way. The stream overlay and scene
  switching stay.
- **New as a beta: the Dragend OSD.** With it Dragend replaces the menu of the
  MiSTer: after power-on you are in Dragend right away, the MiSTer menu looks
  like Dragend, and HDMI and a CRT can run at the same time if you like. The
  installer asks about it, the normal variant stays the default. If you already
  have Dragend: *Scripts → Frontend_OSD_Beta*, the same script removes it again.
  The original stays on the card and takes over if something goes wrong. It is
  new and tested on few devices (manual, section 3b).
- **The presentation now runs through without a keyboard too.** Until now it
  stayed in the manual in chapter 3 for up to a quarter of an hour when no
  keyboard was connected to the MiSTer. Now it turns the pages there and moves
  on, and any button on the pad stops it there as well. It also shows the
  groups of the system menu again: when the RA achievement hunter appeared
  shortly after the start, it skipped all of them.
- **The menu is there sooner after power-on.** Dragend now shows the main page
  first and puts the system menu together right after that. The remembered game
  list and the core folders are read faster too. In one measurement the menu
  appeared about 0.6 seconds earlier.
- **The grid pages faster while you hold a direction.** The next page is now
  prepared in the short pauses between two steps, and changing the page no
  longer redraws the whole picture. In one measurement a step took 77 instead
  of 93 milliseconds on average. Covers that are not loaded yet still take a
  moment.
- **Fewer small hitches.** Once a second Dragend checks whether a MiSTer script
  is running. That took about 40 milliseconds, now it is about 4, and it waits
  while you scroll fast.
- **Arcade covers are prepared like the others.** Because of a mistake Arcade
  was left out until now.
- **Toggles in the system menu respond faster.** Dragend used to read all core
  folders again each time, now only if something has changed there.
- **Paging stops at the start and the end of the list.** It used to jump past
  the end to somewhere near the start. Entries were skipped, and in the list of
  categories it seemed to go backwards or to miss "System". This covers all
  views, in the grid and the tile wall also up/down. Single steps still wrap
  around: from the first entry, "up" takes you to the last.
- **"What does this do?" now in English too.** With Dragend set to English, the
  explanations for every item of the system menu appear in English, with the
  default and notes. They used to be in German only. On a CRT the last line of
  two explanations was cut off; that is fixed too.
- **All PDF guides now in English too.** New are the system menu explained, the
  feature list, Dragend Town for hosts and players, the server on Linux, SNES
  tracker and SMW hacks, and the hints for the secret codes. Both READMEs have
  an overview.
- **The game list is there at once when starting.** Dragend used to ask every
  game folder whether anything had changed before showing the menu. Right after
  power-on that took a good 1.5 seconds in one measurement. Now the remembered
  list appears immediately and is checked in the background. If something has
  changed, it is read as soon as you pause for a moment. If the USB drive or
  the NAS is not there yet, Dragend waits as before.
- **The dashboard scrolls a little more lightly.** When the list moves along
  while you hold the button, it is drawn in one go instead of row by row.
- **The menu appears sooner after power-on.** Before the first picture Dragend
  checked the card for every single category image. Right after power-on that
  took 2.7 seconds in one measurement. It now happens in the background.
- **No more start during shutdown.** The MiSTer also runs the autostart file
  when it shuts down or restarts, and Dragend started once more. It now
  recognises this.
- **After a script you can see how to go on.** When a script had finished
  (e.g. *Set up WiFi*), the screen stayed almost black, with a small, dark
  "press a key" at the top left. Now a clearly readable panel appears at the
  bottom: "Script finished - press any key", in red and with the code after an
  error. The script's output stays visible above it.
- **Fixed: a script from the MiSTer menu could lock up the MiSTer.** Opening
  the MiSTer menu while Dragend was running and starting a script there could
  hang until the power was cut.
- **Fixed: the menu froze shortly after starting.** If you use
  RetroAchievements: as soon as your achievements had arrived from the
  network, Dragend rebuilt the whole menu and asked every game folder for it.
  With a USB drive the pad did not respond for up to 8 seconds, then all
  presses came at once. Now only the *RA hunter* category is worked out, in
  the background.
- **Random Pick (Zufalls-Zock) tidied up on the CRT.** The hint at the bottom
  wraps to two lines there and covered "Back". Fixed for every screen margin.
  On the start page the cover now stays above the hint, and long titles wrap
  instead of disappearing under the cover. Nothing changes on HDMI.
- **The installer damaged other programs – fixed.** On installing and on every
  update it removed the Windows line endings from all `.sh` files in
  `Scripts`. Some of them are compiled programs, though, such as
  `gamesmenu.sh` and `remote.sh` (mrext) or `zaparoo.sh`. After that they no
  longer started ("Bus error"). Now it only touches its own files, and the
  update to this build already protects them. *System → Backup & help →
  First aid* lists damaged programs; they have to be downloaded again once. Thanks
  to dgoosse for the precise report (issue 2).

## v5.4 — Faster start, deleting games, netplay and shared ratings

- **Version 5.4.** Builds 411–455. README, manual, all PDFs and pictures are
  up to date; the beginner's guide now also explains the items added since
  v5.1. Outdated statements corrected, for example: Start+Select+L+R works
  with every pad, not only with Nintendo pads. The text for the GitHub release
  is in `docs/RELEASE_v5.4.md`.
- **Holiday greeting on the CRT.** On 24 and 31 December it ran right through
  the title. Fixed.
- **Deleting games is now almost instant.** Dragend takes the game out of the
  list instead of reading everything again. For arcade it remembers which
  game needs which ZIP and no longer reads all files every time.
- **The first start after an update is no longer so slow.** The update now
  prepares all parts of the program, which takes up to half a minute there.
  The menu also comes sooner after power-on, because Dragend only checks the
  logos you are about to see.
- **Ready to use sooner after power-on.** The menu comes first.
  RetroAchievements, the town, the browser admin and the stream overlay now
  start after it, one at a time.
- **Delete games on the MiSTer**, arcade included. Allow it first under
  *System → Maintenance*, then press X on the game. It goes to a bin and can
  be brought back. Save games stay, and so do ZIP files another arcade game
  needs.
- **No more black screen after power-on.** The boot logo is already there
  while Dragend loads. The intro after it is skipped, you go straight to the
  menu. Works from the second power-on.
- **Ready sooner.** The program files are read while MiSTer is still
  starting, and the half-second pause before loading is gone. The bench now
  shows where the time goes at power-on.
- **Version and build at a glance.** Shown small on the main page and under
  *System → Info*. A shows what is new there.
- **New friend message.** The main page announces it once in large type
  with the sender. After that an envelope with the number stays at the
  bottom right until you have read it.
- **Netplay rooms.** The number in the menu is now current; it often stayed
  at 0. With Town bot 2.2 it also counts GBA, Neo Geo, arcade and PC.
- **Footer.** When "2 online" went away, a piece of the button legend was
  left behind. Fixed.
- **Smoother coverflow and gallery.** While you hold the key, the second
  processor core now reads the next covers in time. Until now it was too
  late, and scrolling waited for the SD card.
- **Current measurements** in the README and in `docs/MEASUREMENTS.md`.
- **Magazine reviews from kultboy.com.** The owner agrees. Dragend now
  identifies itself there by its own name instead of as a browser. If the
  site refuses the request, Dragend says so, and the remembered page of the
  game is no longer lost.
- **Server package for Linux** (only for those who run a town). Town bot and
  netplay server move together to a small Linux computer, set up from
  Windows 11. Without internet the bot service now keeps trying instead of
  giving up after five attempts.
- **A calmer start.** The indexes Dragend uses to find the cover for each
  game are now built on the second processor core and remembered on the
  card. Only folders that have changed are built again.
- **Snow slows things down less.** Checking the picture after each step of
  the snow was needlessly expensive.
- **Faster drawing.** A step while browsing is now collected and drawn in
  one go instead of in about twenty separate calls. Every pixel is
  written only once. The picture is exactly the same as before.
- **A picture for games without a cover.** Instead of "no artwork" there
  is now an old game box with the name of the game, and for folders a
  folder in the same style. The pictures stay in memory and are there at
  once, even when browsing fast. Levels made of folders only can now be
  shown as grid, gallery and coverflow, too.
- **Arcade opens faster.** Until now Dragend sorted all versions from
  `_alternatives` again each time you opened it, which took almost two
  seconds with large collections. This is now prepared while idle and
  remembered.
- **Code tidied up.** Functions, texts and files nobody uses any more are
  gone – among them the old game catalogue of the random pick (including
  its cache file on the card) and 30 MB of build files in the repo.
  Nothing changes in use. A test reports new leftovers.
- **Clean up.** New item *System → Maintenance → "Clean up"*: finds
  covers and thumbnails of games that are gone, with number and size per
  system. Covers go to a bin first and can be brought back. If a USB
  drive or NAS is missing, everything belonging to it stays. Nothing is
  deleted by itself – when games have gone, you only get a note.
- **Faster browsing.** Without music, every button press started a
  program for the key sound, and that held Dragend up briefly each time –
  about half of the computing time per step in the tile views. Starting
  it now costs next to nothing. Also fewer card lookups, a faster page
  change in the gallery, and in the list the second core now reads the
  next cover ahead when tapping, too.
- **Background work takes a break.** Cover download, thumbnails and the
  JPG conversion stand still while you browse and continue two seconds
  after the last button.
- **Bugs fixed.** Gallery and cover flow sometimes missed the lower text
  lines; the edge of the old card stayed on the main page; letters were
  cut off at the bottom in the carousel at 720p; the dashboard in
  portrait mode and long messages on a CRT ran over the edge. The cover
  download could not be cancelled when Dragend was started at power-on.
  With some pads L2/R2 counted as pressed although nobody touched them.
- **Switching views without pop-in.** Since build 432 every page build
  stopped as soon as a button was waiting – when switching views with a
  key combination, releasing the keys was enough: one picture showed,
  the others only came when scrolling. Now only the idle redraw may stop,
  and it comes back afterwards. The category pictures of earlier views no
  longer pile up in memory either (since build 433): only those of the
  current view are protected, and at most half of the picture memory.
- **Smoother tile views.** The stutter log showed two main items in
  grid, gallery and cover flow: reading and unpacking old thumbnails
  (before build 201, zlib, about 1 MB per large cover) from the card,
  and two card lookups per tile while reading ahead. The loader thread
  now does the lookups. The old thumbnails are converted to JPG once in
  the background (lowest priority, paused during games, names and times
  kept).
- **No second load of the game list.** When the RetroAchievements data
  arrives shortly after startup (or the categories are rebuilt for any
  other reason), Dragend read the whole game list from its file again –
  770 ms measured with 41,000 games. It now stays in memory as long as
  neither the folders nor the cache file have changed. The log names the
  trigger and the duration of every rebuild.
- **Finding ROM folders by itself.** New item *System → Maintenance →
  "Find ROM folders"*, which also runs at the end of the setup assistant.
  It finds folders with other names ("Super Nintendo", "SFC", "Sega
  Genesis") or in other places (e.g. `/media/usb0/ROMs/snes`), by name or
  by the files in them. Each find is confirmed one by one, then the games
  show up in the right category. Nothing is moved.

- **Prepare thumbnails in the background.** "Prepare thumbnails" first
  offers "In the background": the frontend stays usable, thumbnails are
  made at the lowest priority, and it pauses during games. "Now, here" is
  the previous, faster way. After the background cover download the
  thumbnails follow by themselves: one setup, one click.

- **Load box art in the background.** "Download box art" and the box art
  step of the setup assistant first offer "Load in the background": the
  frontend stays usable, covers appear bit by bit, and a message comes at
  the end. While a game runs the download pauses. If it is already
  running, the item shows its progress and offers to stop it. Newcomers
  no longer have to watch thousands of covers arrive during setup.

- **Pad buttons as in the OSD.** Every pad set up in the MiSTer OSD under
  "Define joypad buttons" now works the same way in the frontend: on the
  user's 8BitDo the right button (A) confirms and the bottom one (B) goes
  back. X, Y, L2/R2 and the d-pad come from the mapping too, even when
  they sit on buttons or an unusual axis there. New switch under *System
  → Input & language*: automatic, ON or OFF. "Automatic" keeps everything
  as before if you already swapped buttons or saved pad buttons of your
  own in the frontend. The mapping file is only read.

- **Main page scrolls faster.** In the gallery every page change of the
  strip cost 110–130 ms on the user's MiSTer instead of 30–50 ms, because
  the whole picture was rebuilt. Now only the strip, the large picture
  and the text are redrawn. The Christmas decoration is only painted when
  something beneath it changed. A loader of its own fetches the category
  pictures of the chosen view in the background and does not stop when
  you scroll, so the carousel no longer reads every photo from the card
  on its first lap.

- **No more waiting for pictures when you press.** Measured on the
  user's MiSTer: after switching to the grid, the redraw loaded category
  pictures from the card for 1.9 s, and a press to the right waited
  3.4 s. A page build now stops loading as soon as a button is waiting;
  the pictures follow in the next quiet moment. Preparing the picture
  indexes in the background also pauses while drawing.

- **Clock without a jump, waiting without the clock.** If the MiSTer has
  a time zone of its own, Dragend now sets the clock in UTC and no longer
  adds its own offset. Before, the clock jumped back an hour shortly
  after start. On the MiSTer's Python such a jump froze every wait with a
  deadline for an hour: the stutter log's sampler, the input watchdog
  and the RetroAchievements polling during play. These three now wait
  jump-proof, and the log notes a jump as `UHR-SPRUNG:`.

- **Stutter log: where exactly.** Every stutter now also names the place
  in the program where Dragend was computing, and when something blocks
  everything else for more than 150 ms, a line of its own names the
  culprit. The basis for speeding up grid, gallery and start-up on
  purpose.
- **Stutter log.** With the file `/media/fat/frontend/ruckel_protokoll`
  Dragend writes, for every stutter, who was computing at that moment:
  each Dragend background task separately, the system on both cores,
  waiting for card or USB, and other programs. Without the file it costs
  nothing. The basis for fixing the occasional stutter on purpose.
- **GitHub in English, the installer as one file.** The GitHub front page
  (`README.md`) is now English, the German version is `README_DE.md` –
  each links to the other at the top. Right at the top: “Install in three
  steps” with a fixed download: *Releases → Dragend Installer*
  (`Frontend_Install.sh`), kept current by its own workflow. Copy the file
  to `/media/fat/Scripts/`, run *Scripts → Frontend Install* on the MiSTer
  – it downloads and installs everything by itself. The installer's main
  messages are now in English too.
- **The presentation now shows everything – in nine chapters.** New
  chapter 7 *Playing together: Town and netplay* (what Town and netplay
  can do and how things stand for you, then Town menu, board, Town
  window and the netplay rooms live) and chapter 8 *Everything Dragend can
  do* (an overview with your real values – RetroAchievements, attract
  mode, library, magazines and ratings, streaming, backup, secrets,
  management in the browser, Dragend PC –, then every group of the system
  menu live, first aid, disk space, network & Bluetooth, secrets and the
  CRT test pattern). View only: the presentation never presses A, joins
  no room and saves nothing.
- **Set up netplay from the town – with the pad (Town bot 2.1).** The
  owner enters `/netplay-adresse <address>:7845` once in Discord; then
  *System → Dragend Town → Set up netplay (from the town)* fetches address
  and key from the Town bot, suggests the town name, downloads and checks
  misternetplay and turns netplay on with A – no keyboard, no typing,
  nothing of it in the repo. The bot only hands the access to signed-in
  players and only encrypted (home network, Tailscale, Funnel); it always
  reads the key fresh from `netplay-server.ini`. With the town set up,
  the script asks there first; without the town nothing changes.
- **Set up netplay in one go.** New script *Scripts → Frontend Netplay
  Einrichten* (also in Dragend under *System → Scripts*, needs a
  keyboard): asks for the address, the key and your name, checks the
  server, downloads misternetplay v0.8 (or uses the zip on the card),
  checks every file against its checksum, installs them, puts the three
  lines into `netplay.ini` and turns netplay on if you want. The Town bot
  now reads `key=` like the netplay server does (from `;` or `#` on it is
  a comment).
- **Netplay with misternetplay (Town bot 2.0).** When the misternetplay
  netplay server (v0.8 or newer) runs on the same computer as the Town
  bot – easiest: put the bot EXE into the “Server” folder next to
  `netplay-server.ini` –, the bot reports open rooms and joins in the
  town channel (at most three per player in ten minutes), writes them to
  the town window and ticker, shows them on the board and with
  `/netplay`. The key is never printed, and the bot hands out no games.
  New in Dragend: *System → Dragend Town → Netplay rooms* – the open
  rooms fetched by the MiSTer's netplay program, A joins; it only appears
  with netplay cores and says what is still missing (netplay_on,
  `server=` in netplay.ini). Manual 8l-6; on Linux put the key into
  `town_bot.json` as `netplay_schluessel`.
- **Review: nothing is lost on a full card any more.** Play time, diary,
  favourites, recently played, achievements, secrets and all settings
  (views, font, background, volume, language, time zone, draw suspense,
  attract delay, button mapping …) are now written all or nothing – on a
  full SD card or a power cut the old state stays instead of an empty
  file. The same goes for the backups of MiSTer.ini and user-startup.sh
  and the covers of *Reload box art*. Also: counting titles after a start
  and the game lists of the browser management hand back CPU time in
  between (fewer stutters), and the attract mode protects save games on
  USB too (OSD "Storage: USB").
- **Town bot for Linux (bot 1.9).** Besides the Windows EXE there is now a
  Linux package (`tools/town_bot_linux_paket.py` →
  `Dragend_Town_Bot_Linux.tar.gz`) for a Raspberry Pi 2B or newer, an old
  PC or a server: `installieren.sh` creates its own Python environment,
  `start.sh` asks once for the token, `dienst_einrichten.sh` turns it into
  a systemd service that starts by itself. Token and player data are
  readable only by your own user there.
- **Attract mode: choose systems.** Under *System → Options → "Attract
  mode: systems"* each system can be turned on and off (e.g. only SNES and
  NES) – for covers and gameplay, arcade included. None chosen means: all,
  including future ones.
- **Clicking through the volume without stutter.** Every press on
  *Display & sound → Volume* deleted all menu tones and recalculated them
  in Python – seconds on the MiSTer, during which the frontend hung. Now
  the tones are calculated once per start and afterwards only rescaled
  in C (a few milliseconds), without a gap.
- **Presentation with SNES/Mega Drive, a random game, your own review
  and Dragend Town.** The game list stations and the measurement run
  through SNES or Mega Drive instead of the longest list (often arcade or
  C64). Chapter 3 starts a random SNES game – preferring one with a
  manual, a known Kultboy review and your own rating – and then shows the
  manual, the magazine review and, new, your own rating box (view only).
  Chapter 6 ends with Dragend Town: Town menu, board and Town window
  (with the Town bot; nothing is sent).
- **Attract mode with gameplay.** Under *System → Options → "Attract mode
  shows"*: covers only (as before, default), covers + gameplay (30 seconds
  of covers, then the game shown runs) or gameplay only; below it
  *"Attract gameplay per game"* from 30 seconds to 3 minutes. Only arcade
  and cartridge consoles that start without a BIOS and without input are
  played. Any button ends it, even mid-game. Nothing is recorded (play
  time, achievements, recently played), and save games stay as they were:
  anything new is removed afterwards, a changed save is written back.
- **Random pick and music switches faster.** Music on/off, music source
  and volume rebuilt all categories on every press (seconds with large
  collections) – now only the label in the system menu is refreshed. The
  random pick no longer checks every title against the played list before
  the first picture, only the drawn ones, and the three game lines have the
  same font size in every draw (long titles are shortened, the system
  stays; nothing runs past the edge any more).
- **Full run without stalls (Dragend PC 1.4).** The full run asked for all
  games without a cover of a system at once; for a large system that took
  longer than 30 seconds ("not reachable: timed out"), and meanwhile the
  frontend on the TV almost stood still. Now the search runs in short
  parts (`/api/cover_fehlend`, 400 games per request, with a pause in
  between), systems without a box art download are not searched at all,
  and while searching the MiSTer gives away processing time every 20
  games – also on the cover page and in the browser. Needs build 417 and
  Dragend PC 1.4 (release pc-v1.4).
- **Dragend PC 1.3: fetch covers and thumbnails in one run.** On the
  *Thumbnails* page **Fetch covers and compute thumbnails** fetches the
  missing covers on the PC itself (same source and matching as *Download
  box art* on the MiSTer), stores them as JPEG only in the cover folder of
  the current mode (the MiSTer stores PNG and JPEG), has the job created
  and computes the thumbnails right away – the MiSTer computes nothing. On
  the MiSTer itself everything stays as before. Needs Dragend build 416;
  Dragend PC as new release pc-v1.3.
- **Downloads with certificate check, over IPv4 and with the real
  reason.** The installer first downloads with certificate checking
  (using the certificates MiSTer or Update All bring along) and over IPv4
  only – the "first attempt failed … WITHOUT SSL certificate check"
  message on every update is gone. If it fails, the reason is shown (DNS,
  no connection, timeout, certificate including a wrong clock); without
  checking only for a certificate problem. *Download game info* and the
  box art download only ask for IPv4 (instead of "Errno 97 Address family
  not supported"), name the real error (e.g. blocked by a DNS or ad
  blocker), fall back to curl, and if GitHub cannot be reached they say
  so once instead of hundreds of lines.
- **Game info with developer, calmer start.** *Download game info* now
  also fetches **developer, publisher and series** from the libretro
  database (before only genre, year, player count). The developer shows
  in the info line and feeds the filter, "Similar games" and the retro
  quiz. A second run only downloads the new databases. With a full SD
  card the old file stays intact (a message instead of half a file), and
  a cut-off database in the cache is fetched again. After start-up the
  collection index of the shared ratings no longer computes alongside
  the controls (it waits while you press buttons and remembers the
  keys), and the town heartbeat fetches ratings and the ticker only one
  minute after start.
- **Town ticker, retro quiz of the day and thumbnails in packets.** The
  **town ticker** shows at the bottom of the main page what is going on in
  the town (who plays what, achievements, ratings, quiz, messages) – the
  next message of the last 12 hours every 8 seconds, only from 640 pixels
  width, default OFF (*System → Dragend Town* or in the browser). The
  **retro quiz of the day** (*System → Dragend Town*, also works without
  the town) asks ten questions about developer, year and genre of your
  own games – 100 points per right answer plus up to 50 speed bonus,
  four answer boxes on HDMI, a list on a CRT. The first try of the day
  counts; it goes to the channel, the town window and the list of the
  day (Discord: `/quiz`, **Town bot 1.8** – have the EXE rebuilt once).
  In the browser, finished thumbnails now go to the MiSTer **in packets**
  (up to 48 or 4 MB per request, two at once) over a connection that is
  kept open; the MiSTer reads the job only once per packet.
- **Similar games, the "never played" filter and the colour scheme in
  the browser.** In a game's context menu, **Similar games** finds up to
  20 matching games of the same system without network – by kind,
  developer, year and player count – and opens them as a list of their
  own, "Similar to …"; B goes straight back to the game you came from.
  The filter has a fifth line **Played** (*played* / *never played*, from
  your own play time); remembered as a category it rebuilds itself after
  every game. Browser management gets a **Colours** tab: your own colour
  scheme with colour pickers, preview, contrast warning, "Save and switch
  on" and export and import as a file. The filter dialog with five lines
  still fits on a CRT.
- **Shared ratings through Dragend Town.** If you share your ratings with
  the town (*System → Dragend Town → Share my ratings with the town* or in
  the browser, default OFF), you see everyone else's too – and together
  they make a **town rating** (the average from 2 ratings, from 3 with the
  stamp TOWN HIT). It is on the **game info page**; in the context menu
  **Town opinions** opens the **opinion box** (every tester with score,
  meter and verdict); **Compare tastes with a player** shows how alike
  you rate, your biggest disagreements and what they like that you don't
  know yet; the **review archive** gets a folder *Dragend Town* with town
  hits, disputed games, "Only you love it" and "Recommended by the town"
  (only games in your collection). A new rating shows up in the channel
  and the Town window, the board shows the **game of the week**, and
  Discord gets `/wertung` and `/town-hits`. The same game is recognised
  by system and name without region and version ("Turrican II (Europe)" =
  "Turrican 2"); hacks stay games of their own. Only game name, system,
  scores and verdict are sent; if you don't share you don't see other
  people's ratings, and switching off deletes yours on the bot. Needs the
  **Town bot 1.7** (have the EXE rebuilt once).

## v5.3 — Dragend Town, management in the browser and Dragend PC

- **Version 5.3.** New pictures in the README and the manual – all rendered
  straight from Dragend, with placeholder covers –, all guides as PDF
  rebuilt. **Dragend PC** has its own release on GitHub (*Dragend PC
  pc-v…*); the links in the README and the guides now point straight there
  instead of to "the latest release", which from 5.3 on is Dragend itself.
  The pictures in the manual show on GitHub again (wrong path). New
  among them: the Christmas decoration, the Town board and the Town window,
  in the README and in the guide for fellow players. The text for the
  GitHub release is in `docs/RELEASE_v5.3.md`.

- **Town board and Town window redesigned.** The board is now a scoreboard
  in the style of the rating box: who is on the MiSTer as coloured stripes
  per system, the play time of the week with gold/silver/bronze and meters,
  the RA achievements and the "player of the week" stamp. The Town window is
  a chat: events with their own symbols, messages as bubbles (your own on the
  right), day dividers, on the right who is online and your post. On a CRT it
  stays the text pages.
- **Startup faster again.** The RetroAchievements fetch only starts once the
  categories are built – with build 408 it loaded its network libraries
  right during the build and slowed it down.
- **Faster startup.** Dragend loads network and server libraries only
  when they are needed (mostly in the background after the first picture) –
  measured on a PC, the program loads about a quarter faster. The collections
  ("Discovered this year", "Quick games") now look up just their few games at
  startup instead of going through the whole collection – same result, about
  three times as fast. The bench (section A) now breaks the startup down in
  more detail.
- **Dragend Town from anywhere, with a guide for players.** The Town bot
  (1.6) can be reached from the internet through **Tailscale Funnel**, free
  and encrypted (`https`), without a router port forward. The admin sets the
  address that `/anmelden` sends with **`/town-adresse`** in Discord. Behind
  Funnel the bot only locks out whoever knocks wrong after failed attempts,
  not everyone. New: **`Dragend_Town_Mitspieler.pdf`** – everything for
  players step by step with real pictures – and the revised
  **`Dragend_Town_Einrichtung.pdf`** for the operator (both in German). With
  an `https` address, "not reachable" no longer mentions a firewall. Fixed: in
  the browser the "Remove Town bot" button carried the text of an error
  message.
- **Snow pauses while you scroll, faster game list when holding a button.**
  While you scroll, no Christmas snow falls; after about one second of rest
  it starts again at the same spots (lying snow cost about 19 ms per press
  on the device). When you hold a button in a long game list, the list now
  draws the names and side bars of the other rows in one go instead of row
  by row – exactly the same picture, just less work.
- **Town window and friend messages.** With the Town bot (1.5 or newer) the
  MiSTer gets its own **Town window** – the history like the Discord channel,
  including what is written directly in Discord – and you can write to the
  channel from there: with an attached keyboard (upper/lower case, umlauts,
  punctuation) or with a **quick message** on the pad. Plus **Post**: friend
  messages from player to player with reply, delete, block and optionally also
  as a Discord direct message. New post shows at the bottom of the main page
  as "Post: 1". Everything is off until you switch it on; messages run
  through the bot (not an encrypted messenger).
- **Town bot 1.4: visible test message, errors with a reason.** The test
  message from Dragend now also appears in the Town channel ("👋 … is
  connected to Dragend Town."), and the bot window shows every connection
  and every rejection with the time, plus the Town channel. If it fails,
  Dragend says why on the TV and in the browser: bot not reachable (window,
  address, Windows firewall), unknown key or too many failed attempts. The
  manual explains the firewall permission step by step.
- **"2 online" on the main page.** With the Town bot (version 1.3 or newer)
  the bottom right next to the clock and network icon shows how many others
  are on the MiSTer right now – with a green dot. The number arrives once a
  minute in the background; nothing is loaded while drawing, and the page is
  only redrawn when the number changes and nobody is pressing buttons.
- **Town bot 1.2: token cleaned when pasted.** On the first start under
  Windows an invisible control character could end up in the pasted token;
  the bot then stopped with "Forbidden control character detected in
  headers". The bot now removes such characters, checks the token's shape
  (three parts with dots) and asks again on nonsense. A token already saved
  is cleaned automatically on the next start. Other errors on start are
  shown in plain words instead of crashing.
- **Town bot 1.1: Windows build fixed.** Building `Dragend-Town-Bot.exe` on
  GitHub stopped already in the test step: Windows prints text there in
  cp1252, and emoji or the invisible space the bot uses to defuse
  mentions could not be printed. The bot itself now replaces such
  characters in its output instead of quitting – important for server
  and user names with emoji. The EXE is no longer under *Releases*: the
  bot is for the server admin only, who builds it by hand when needed
  (*Actions* → "Dragend Town Bot" → *Run workflow*).
- **Dragend Town with its own bot.** The new *Dragend Town Bot* (for
  testing as `Dragend-Town-Bot.exe` for Windows) keeps a pinned **live
  board** up to date in Discord – who is on the MiSTer right now, what they
  play, play time and RA achievements of the week – and answers `/wer`,
  `/bestenliste` and `/spiel`. Players get a personal key with `/anmelden`
  and enter it in the browser (*Town* tab). The board is also **on the TV**
  under *System → Dragend Town*. "Show me on the board" is a switch of its
  own, off until you turn it on.
- **Dragend Town: Discord.** On request Dragend posts into a channel of
  the Dragend Discord server: who is playing what, new RetroAchievements
  achievements and "looking for a netplay partner" (from a game's context
  menu) – with your own nickname, each switchable and off until you turn
  it on. Set up in the browser (management page, *Town* tab), switched on
  the TV under *System → Dragend Town*. The webhook address stays secret:
  shown only shortened, excluded from backups, redacted in error reports.
- **Update All from the MiSTer OSD: Dragend waits.** While a script from
  the MiSTer menu (*Scripts*) runs, Dragend draws nothing, scans no
  folders, turns the music off and leaves the buttons to the script – B
  or Esc no longer bring it back halfway. Afterwards Dragend returns like
  after a game.
- **RetroAchievements prepared:** switches for MiSTer's own achievement
  popup and start box appear as soon as an RA program knows them (none
  does yet).

- **RetroAchievements: sound and hardcore.** *Popups & display* has the
  new group **Sound & mode**: the achievement sound (built-in, off or one
  of your own from `/media/fat/achievement_sounds`) and hardcore mode. It
  only appears if your RA program knows these settings (e.g. Sute's RA
  build from v1.17).

- **Leaving a game on the pad: L+R+L2+R2.** An 8BitDo receiver in
  PlayStation Classic mode disconnects and reconnects on Select
  combinations by itself. Such pads now use **L + R + L2 + R2** (hold
  briefly) automatically. Adjustable under *System → Input & language →
  Back to frontend on the pad* (automatic / L+R+Select+Start /
  L+R+L2+R2). All other pads stay on L+R+Select+Start.

- **Pads by their OSD mapping.** The frontend now reads how you mapped a
  pad in the MiSTer OSD under *Define joypad buttons*. Pads without the
  usual Select/Start numbers (e.g. a receiver in PlayStation Classic
  mode) now work in the menus and for leaving a game. If your OSD sits on
  Select+Start, this pad uses **L + R + Select, held for one second** –
  otherwise the OSD would open too. All other pads stay as before.
- **No longer stuck in the OSD without a keyboard.** The F9 for switching
  the picture only goes to a device that can send F9 – if need be to a
  virtual keyboard of its own. After returning from a game it is repeated
  like at start-up while MiSTer still shows its menu.

- **Dragend PC: see your ROMs, cover thumbnails, copy names.** *ROMs*
  now lists the system's ROMs on the left – with search, start *On the
  TV* and *Move to trash*. *Ratings* shows a small cover thumbnail in
  front of each rating. The games *without a cover* can be selected and
  copied with Ctrl+C or a right-click (name or file name, one line per
  game). If the
  frontend on the MiSTer is older than the program, it now says so
  (instead of "Error: unknown") – then run *Frontend Install* on the
  MiSTer once more.

- **Dragend PC, redesigned.** Dark in the colours of the Dragend logo,
  bar on the left, tiles on the right, the dragon emblem as program icon.
  *Covers* now lists the games **without a cover** – choose an image or
  drop it right onto the row. New: **Arcade** among the cover systems
  and the **Ratings** section with your own ratings in magazine style.
- **The job for PC/browser no longer seems to hang.** The last phase
  (what is there already?) now has a display and is much faster.
- **Covers in the browser:** Arcade too; a cover just set counts at once.

- **Dragend PC: the build on GitHub goes through.** A check compared
  paths with "/" – on Windows, where GitHub builds the EXE, they contain
  "\". The program itself is unchanged.

- **Dragend PC – the add-on program for Windows.** One EXE to download
  (GitHub, *Releases*): compute thumbnails on all cores of the PC, drop
  cover folders and let them be matched, upload ROMs with sub-folders,
  statistics. Finds the MiSTer by itself, shows progress on the taskbar,
  keeps computing minimised if you like. No SSH, no password.

- **Compute thumbnails in the browser.** New *Thumbnails* tab in the
  browser management: create the job on the MiSTer, Start – a PC, tablet
  or phone computes the missing thumbnails (for PNG bit for bit like the
  MiSTer) and stores them. Minutes instead of hours on the MiSTer;
  stopping loses nothing. Fixed: with "sharp scaling" the PC tool scaled
  smoothly – which did not match the key.

- **Browser management: cover check and statistics.** *Covers* tab: per
  system, how many covers are there and which are missing; drop many
  images at once – matched by file name, similar names too; have missing
  ones fetched on the MiSTer with one button. *Statistics* tab: play
  time, launches, the last 30 days, top lists. Fixed: switching the
  system quickly sometimes showed the previous system's list.

- **Browser management, stage 2.** Click a game: upload your own cover
  (JPG/PNG, the old one is only kept aside), correct the display name,
  set it as favourite – the frontend redraws at once. Favourites also
  work right from the star in the list.

- **Browser management.** Switch it on under System → Maintenance, then
  open `http://<IP>:8090` in your home network: view and search ROMs per
  system, start them on the TV, upload and delete. Deleted files go to the
  drive's trash and can be restored. Home network only, PIN on request,
  default OFF.

- **Network & Bluetooth.** Under System → Maintenance: LAN and WiFi with
  IP address, network and signal, and whether a Bluetooth adapter is
  present. From there MiSTer's own wifi.sh sets up WiFi and btpair pairs a
  pad.

- **NES, SNES, GBA, 32X load again – the cause found.** The MiSTer main
  program of 3 Dec wants the launch file to carry exactly the load number
  the core assigns; Dragend wrote (like the MiSTer docs) a different one
  for NES, SNES, GBA, 32X and a few others. Now read from the cores and
  corrected – also for remembered entries. The RA core stopgap is
  therefore OFF.
- **No stutter on the main page after a game.** The title counts per
  category are remembered and no longer recounted after a game or a
  restart – only when a category's file count changes.

- **No leftover loading screen after a game.** Back in the frontend it
  still showed behind the list for every system; now the page is redrawn
  completely afterwards.

- **Loading screen per system.** About one and a half seconds of animation
  with sound before every start: tape stripes and SID-style loader music
  for the C64, a clacking floppy drive for the Amiga, cartridge or CD with
  the system name, "INSERT COIN" with a coin for arcade, a ping of its own
  for the Game Boy, an FM fanfare for the Neo Geo. Any button starts at
  once; *System → Display & sound → Loading
  screen*: ON / PICTURE ONLY / OFF.
  Everything drawn and generated by Dragend itself.

- **First aid knows SMW hacks and Zelda randomizers.** It reports
  `SMW_HACKS` and `ZELDA_MSU` when they lie next to instead of inside
  `games/SNES` or are named differently ("SMW Hacks", "Zelda
  Randomizer") – and with the SNES_Tracker core also randomizer ROMs lying
  loose in `games/SNES`. As always it only looks: nothing is moved.

- **The main page counts games, not files.** Arcade, C64 and every other
  system now show the number of titles – every game once, however many
  versions and folders it has. Counted in the background; the main page
  redraws by itself afterwards.

- **L+R+Start+Select takes you back again – now with every pad.** Since
  the MiSTer update of 3 Dec the combination no longer arrived. The
  frontend now reads it through the key state of the devices, which
  MiSTer's lock during a game does not affect: Xbox mode, D-input, Switch
  mode, wired, receiver or Bluetooth. Only pads on SNAC are not seen by
  Linux.

- **Arcade: one row per game, the version at start.** "Street Fighter II
  (World …)" and "(USA …)" are listed once, the versions from
  `_Arcade/_alternatives/` belong to them. On start the frontend asks
  which version – the one chosen last is preselected and remembered.
  Games with only one version start right away as before.

- **NES and SNES start from the frontend again – via the RA core.** As
  long as the MiSTer main program of 3 Dec does not load NES/SNES from a
  launch file (standard and netplay core), the frontend starts them with
  the RA core, which has its own main program. Option: *System → Options
  → NES/SNES via RA core (MiSTer bug): AUTO/OFF* – switch it OFF once
  MiSTer has fixed the bug. First aid shows the state.

- **First aid** (*System → Maintenance*, at the top): checks whether
  everything is in the right place – games in `games/`, games in foreign
  folders like `roms`, wrongly named system folders, arcade ROMs, covers,
  storage, internet, pad – and says in plain words what to do. Nothing is
  changed.

- **Pad in Xbox mode:** since the MiSTer Linux of 3 Dec some pads (e.g.
  8BitDo) run through the Xbox driver – then no program can see
  L+R+Start+Select during a game. The frontend detects this and says so
  once per pad, with the way back (D-input/Switch mode, OSD, F1).

- **Update All in the frontend:** *Load box art*, step 4 of the setup and
  *Check thumbnails* (for categories without covers) show the tip to take
  box art, screenshots and manuals from Update All.

- **Quotation marks, dashes, arrows** appear on screen as `"`, `-`, `>`
  instead of question marks.

- **The launch file names the exact core.** With netplay versions
  (`SNES_netplay_20261105.rbf`) next to `SNES_20260823.rbf`, the old name
  `_Console/SNES` matched both and MiSTer picked one itself. Now the newest
  normal version is written (`_Console/SNES_20260823`) – for every system.
  **Note:** that NES and SNES no longer load the game from a launch file
  since the MiSTer update of 3 Dec (or reboot the MiSTer) is caused by the
  new MiSTer main program, not by this; the RA core works.

- **Kultboy: reviews over several magazine pages, turning pages with
  L/R.** If a review spans two pages (such as Mario Kart 64 in Man!ac
  7/97), the frontend now fetches every page ("Seiten: 1 2") and shows
  them one after the other. **L/R on the pad** turn pages – even when
  zoomed in; the keyboard moves as before, Select still turns pages.

- **Thumbnails stay put when switching CRT ↔ HDMI – and can be checked
  per category.** The USB drive number (`usb0`/`usb1`) is no longer part
  of the key; what was already prepared is renamed instead of
  recomputed. The cache limit grows with the collection (with the
  coverflow, up to seven thumbnails per cover). New under *System →
  Options*: **"Check thumbnails (per category)"** – covers, ready,
  missing; A prepares what is missing.

- **Recommendation in every guide: box art, screenshots and manuals are
  best taken from Update All** (*Settings → Extra Content*: Game Artwork
  DBs and manuals). They sit exactly where the frontend looks. Now in
  the README, the manual, the PDFs (installation, beginner's guide,
  quick guide) and in the explanation of *Download box art*.

- **The snow is drawn in C and no longer flickers while you hold a
  button.** One snow frame cost 34 ms on the MiSTer – the whole tick.
  Now libdragend draws it in three passes; if a frame still gets too
  expensive, flakes are dropped instead of time for your input. While
  holding a button it briefly came back between two repeats – now it
  stays away until you let go.

- **With a background image the selection bar is only as wide as the
  text** – before, it covered the picture across the whole list.

- **Presentation:** Super Mario World runs 25 instead of 12 seconds,
  then 2 seconds more pause before the manual, and the magazine review
  stays 2 seconds longer.

- **The snow no longer pauses every few seconds.** The ROM watcher looks
  for new ROMs on card, USB and NAS every 4 s; over USB or the network
  that took up to half a second, and the frontend stood still that long.
  Now it measures in a background thread of its own – it spots new ROMs
  just as fast as before.

- **The snow now really stays while you press.** A normal button press
  already counted as "held", and scrolling with up/down did not put the
  snow back. Now it only disappears when a button is held for more than
  0.4 s (the repeat is running). And it now snows in attract mode too.

- **MiSTer background: boot logo.** Third setting under Display &
  sound: at power-on MiSTer already shows the selected boot logo, large
  and centred like in the intro – the change to Dragend is invisible,
  and the intro no longer flickers in from black. Needs MiSTer's
  background type "picture" (F1 in the MiSTer menu).

- **The Christmas snow falls more smoothly and stays while you use the
  frontend.** 30 instead of 20 frames per second, every flake moves in
  even steps (before, alternating 1 and 2 pixels – that looked like
  stutter). Single button presses no longer clear it; only holding a
  button (fast scrolling) removes it briefly. New bench section W
  measures what a snow frame and a button press with snow cost.

## v5.2 — saves kept safe, the time machine, and faster from the OSD to the frontend

- **Version 5.2.** The beginner's guide (German and English) now also
  covers *back up game saves* and *storage* (build 370).

- **Back up game saves.** System → Maintenance → *Back up game saves*
  copies `saves/` and `savestates/` to a USB stick, USB drive or NAS –
  only what changed, optionally once a week (default OFF). Nothing is
  ever deleted on the target, replaced versions move to `alt/`.
  Restoring works one save at a time with a question ("No" first); if
  the card's save is newer, Dragend asks a second time and keeps it on
  the target first.

- **Storage.** System → Maintenance → *Storage*: free space on card, USB
  and NAS (red when almost full) and how much each system takes.

- **"What does this do?" in the system menu.** The context menu (X on the
  pad, F1) shows the explanation of the marked item from the system PDF,
  on a group folder its introduction.

- The log of the early F9 now names the real measuring window (0.2 s).

- **The presentation finds Super Mario World in a subfolder too.** Build
  367 only searched the top level of the SNES list – if the game sat in
  a folder, game, manual and review were skipped. Now the presentation
  opens the folder just like with the pad; afterwards folder path and
  way back are as before.

- **The presentation now plays too.** New chapter 3 "A game – from the
  list and back": through the SNES list down to Super Mario World, the
  game for 12 seconds and back to the frontend on its own (without
  counting play time or achievements), the manual with page turning,
  the magazine review and a trip with the time machine. If something is
  missing (no SMW, no manual, Kultboy page not known yet, time machine
  not prepared), that part is skipped.
- **The early F9 hits sooner.** It now measures in 0.2 instead of 0.4
  second steps and presses at most six times – measured were 2.4 s of
  OSD, the rest depends on when MiSTer is ready.

- **The early F9 follows up.** MiSTer had the keyboard open, the F9
  arrived and still did not take. Now the fast start measures after
  every F9 whether MiSTer keeps drawing its OSD and presses again (at
  most four times) – on the same device as the frontend. The log shows
  every press and every measurement.

- **The early F9 now comes at the right moment.** In build 364 it came
  too early ("did not take, MiSTer at 103 %"): MiSTer reports "menu
  ready" before it opens the keyboard. Now the fast start waits until
  MiSTer has really opened it and presses then – the program keeps
  loading meanwhile.

- **The OSD at power-on is much shorter.** It measured 3.7 s: the F9
  that switches MiSTer's OSD away only came once the whole program was
  loaded. Now the fast start sends it at once and the start script waits
  only 0.5 s – expect about 1 s of OSD, then briefly black until the
  Dragend picture. If the early F9 did not take (MiSTer keeps drawing its
  OSD), the frontend presses as before.

- **No more getting stuck in the OSD after a game.** Dragend returns with
  one F9 – if it landed in the middle of MiSTer's restart after the game,
  it was lost and you were stuck in the OSD (the frontend holds pad and
  keyboard). Now a watch checks after every return: if the OSD stays for
  two seconds (MiSTer flat out), it sends another F9, at most three times.
- **Scrolling without a pause.** Since build 361 the ROM watch checked
  every 4 seconds – also between two steps of a held key. Now only after
  one second without input.
- **Start-up measurement fixed.** A bench in the first two minutes after
  power-on overwrote the measurement ("OSD 40 s" was the bench itself).
  Now only the first start through the fast start counts.

- **Away from the OSD sooner at power-on.** Dragend now starts through a
  fast start (`dragend_frontend.py`) that loads the program from
  Python's cache instead of compiling more than 1.6 MB of source at
  every power-on – seconds during which MiSTer's OSD was still visible.
  The installers compile in advance after an update. How long the OSD
  was really visible is now in the log and in the bench (section A,
  "Startweg"). It cannot go away entirely: MiSTer shows it before Linux
  reaches our start script.
- **MiSTer background: Dragend** (System → Display & sound): the
  picture behind MiSTer's OSD in Dragend style, logo at the bottom
  right. Only if you have no `menu.png`/`menu.jpg` of your own; your
  wallpapers stay. Visible from the next power-on.

- **ROM watch, fast.** New ROMs are in the list about 2–3 seconds after
  copying (card, USB) instead of after up to 45 seconds – Linux reports
  every new file itself (inotify), network shares are checked every 4
  instead of 20 seconds. This now also works while you are in the list
  (before only on the main page), and you stay on the same game. A ROM
  in an opened subfolder is now really re-read too (before it was
  noticed but taken from the cache). Reading starts only once nothing
  is being written any more, and only for the changed system – without
  a progress screen.

- **One entry per title – with a version choice.** A game that exists
  in several versions ("Soul Blade (USA)" and "(Europe)", "Rev 1", a
  translation) is listed only once. Context menu → "Choose version… (n)"
  shows every version; the chosen one starts right away and is in front
  next time. Hacks, randomizers and single discs stay separate entries.
  Can be switched off under System → "One entry per title", takes
  effect immediately.

- **Leftovers after returning from a game fixed.** After the "How was
  it?" question, parts of it stayed below the list, with the music
  title and a list row on top. A requested full redraw now really clears
  the screen – on the main page too.

- **Bench 31:** section V prepares the thumbnails for the comparison
  with and without reading ahead itself and states how many are on the
  card (in bench 30 they were mostly not there yet – the comparison only
  showed the cost). The arcade check report is no longer included in
  backups.

- **Faster back from a game.** The frontend's picture now comes before
  music and overlay – those took 0.77 s (median) on the device, and
  until then you still saw the MiSTer menu. The pause for MiSTer is
  unchanged. Found on the way: the radio fetched the current title from
  the network every 15 seconds, right in the main loop – a short hitch
  while scrolling, every 15 seconds. The fetch now runs alongside.

- **Grid, gallery and cover flow read ahead.** While scrolling, a
  thread already brings the covers of the next steps from the card into
  memory – the next page in the grid, the next large covers and the
  next strip in the gallery, and in the cover flow every cover in the
  size of the slot it moves to. A cover that was only on the card used
  to make a step about twice as expensive. Bench 30 measures it in
  section V (with and without).

- **Arcade check.** If an arcade game does not start, it says why: core
  there, ROM file there, every part with a matching checksum (CRC).
  Result "should start", "may start" (another version of the ROM set)
  or "will not start like this" with the reason. One game: context menu
  → Check arcade game. All: System → Maintenance → Arcade check, report
  in `frontend/arcade_pruefung.txt`. Changes nothing on the card.

- **Offline installer with the C library.** `Frontend_Install_Offline.sh`
  now copies `libdragend.so` too – like the other two installers. An
  offline installation used to get a frontend that does everything in
  Python.

- **Game list: holding past the edge without a full-screen copy.** When
  the window moves along while a key is held, only the header, the list
  block, the footer and the panel go to the screen instead of the whole
  picture; if the panel is skipped while scrolling fast, it is less than
  half. Two small leftovers fixed on the way: in portrait mode 6 pixel
  rows of the card, and during a message the card's shadow in the
  footer, stayed in the buffer. Bench 29 measures the moving window in
  section U.

- **Bring back the previous version.** If a new build does not run
  well, System → Maintenance → "Bring back the previous version"
  restores the previous one (A twice, then restart); ratings and
  settings stay. Versions are saved before every update by the
  installer and once per version by Dragend itself; the last three are
  kept. If Dragend does not start at all: MiSTer menu → Scripts →
  Frontend_Rueckfall.

- **Automatic backup.** "Backup & move" now runs by itself every week
  (when things are quiet, never during a game) and before every update;
  it can be switched off in the same list. Backups made by hand are
  never deleted.

- **The system menu explained (PDF, German).** Every entry under System
  on a card – screen excerpt, what it does, default, whether it takes
  effect at once or after a restart: `docs/Dragend_System_erklaert.pdf`.

- **Backup & move.** Under System → Maintenance, "Back up now" saves
  ratings, favorites, collections, play times, bookmarks and all
  settings into one ZIP file (`frontend/sicherung/`). Restoring (with a
  confirmation) brings back exactly that state; the current one is
  backed up first. Credentials stay out. To move, copy the ZIP to the
  same folder on the new card.

- **Report a bug.** System → Maintenance packs the log, the crash log,
  the last bench and a profile of the device into one ZIP file
  (`frontend/fehlerbericht/`) – RA name, key and passwords blacked out
  first. No SSH needed any more.

- **HD pictures for Favorites and RA Achievement Hunter too** (golden
  star with a heart, trophy in front of a target).

- **USB access re-measured.** The slow access from bench 26 (0.4 s for a
  picture folder next to the ROMs on USB) has been fixed since build 347,
  bench 27 confirms it: longest chunk 434 → 128 ms. Section P of the
  bench now lists every access outside the SD card, and startup has one
  more line instead of "not assigned".

- **HD pictures for the special categories.** In tile wall, dashboard
  and carousel, continue, recently played, custom cores, collections,
  test archive, time machine, Zufalls-Zock and System now have a picture
  in the look of the console photos instead of the beige badge. List,
  grid and gallery keep the badges.

- **Fixed: the frontend quit while scrolling in the time machine.** In a
  list that mixes arcade games (.mra) with other systems ("New in 1993"
  or "All games from 1993"), the game panel asked for the game info of a
  system that did not exist and crashed. A .mra now counts as arcade
  everywhere.

- **Zufalls-Zock: choose the systems.** Under System → Options →
  "Zufalls-Zock: systems" you switch each system on or off – if you only
  want SNES, Mega Drive, NES and Game Boy, it only draws from those.
  Default: all.

- **The music keeps playing while you read a manual.** The viewer is
  silent, so the music stays on; scripts still stop it as before.

- **Time machine: only the chosen year, read once.** A trip now shows
  only the games that came out in exactly that year – "All games from
  1991", one folder per system, your ratings from that year. The wheel
  skips years without games. The years are read only once and
  remembered (`zeitmaschine_jahre.json`), also across a restart; after
  that only new games or a system whose game info changed. A rebuild of
  the categories in the background no longer ends a trip. The travel
  effect runs as long as the whole sound (a good six seconds).

- **Badges for the test archive and the time machine**, next to the
  category list like all the others; plus the console photo for the
  Famicom Disk System in the main page styles.

- **Time travel with an effect.** Travelling with the time machine now
  flashes, a vortex spins, the year counts down to the destination,
  another flash – with its own time travel sound, the music is turned
  down meanwhile. A good six seconds (since Build 353), any button skips. The vortex
  is computed by the C module (new version 9); without the C module a
  tunnel of coloured rings. Switch under System → Statistics &
  achievements, ON by default. The sound is by AudioPapkin (pixabay.com,
  Pixabay licence, see `frontend/sfx/QUELLEN.txt`).

- **The time machine.** A new category on the main page: pick a year on
  the wheel (left/right one year, up/down ten, A travels), and Dragend
  shows the games from that year and your ratings from back then. "Back
  to the present" at the top or with B. Costs nothing unless you travel:
  the years are read on the first trip only (B cancels) and
  remembered. Can be hidden like any category, switch under System →
  Statistics & achievements, ON by default.

- **New licence: GPL-3.0-or-later** instead of MIT. Dragend stays free
  to use, modify and share – whoever shares a modified version or builds
  on it must do so under the GPL as well, with source code. Versions up
  to Build 350 stay MIT (`LICENSE_MIT_bis_Build_350.txt`).

- **Magazine reviews from kultboy.com.** In a game's context menu:
  "Magazine reviews (Kultboy)". Dragend searches Kultboy for the game,
  lists the reviews with magazine, issue and rating (those for your
  system first) and, if you like, shows the scanned magazine page – with
  zoom (fitted, 1:1, double), panning and paging. Loading happens only on
  demand, B cancels while loading; the only thing stored is which Kultboy
  page belongs to which game. Switch under System → Statistics &
  achievements, OFF by default (kultboy.com's robots.txt excludes
  programs from its image folder – switch it on once Kultboy agrees).

- **Verdict "Old but Gold"** instead of "Aged well". Ratings you
  already saved show the new text by themselves.

- **The rating box, magazine style.** Your pick from three drafts: a
  review box like in a magazine with a header band in the system's
  colour, the cover on the left with the fun rating large in a coloured
  field below it, the values on the right as segment level meters (red,
  yellow, green per step), and the stamp as a red stamp frame at the
  bottom right. On a CRT the box stays compact and readable (segments,
  stamp as text).

- **Ratings, second stage.** The rating box gets a **verdict** from a
  fixed list (A must!, For fans, Best with two, Old but Gold, Pure
  nostalgia, Too hard, Hands off), an optional **second opinion** with
  its own verdict (the game info page shows the average), and **then
  and now**: if the fun rating changed, the first value is shown next to
  the current one. New in the system menu: the **monthly issue** (game
  of the month, newly and re-tested, hits, lemon, your charts – left and
  right flip through the issues) and **Save test archive as CSV**
  (`/media/fat/frontend/bewertungen.csv`, semicolon separated, with
  accents for Excel). Second opinion and monthly issue can be switched
  off separately; the game info page now shows each category on its own
  line. In the rating box the selected row is now clearly marked (a
  band in the accent colour with a marker on the left).
- **Faster start with a USB disk.** Bench 26 measured a single look for
  an `Artwork` image folder next to the ROMs that does not even exist:
  0.4 seconds, because the disk reads the whole ROM folder for it.
  Missing and image-less folders are now remembered
  (`/media/fat/frontend/art_leer.json`) and not asked again at the next
  start; if the folder above changes, Dragend asks again, and about 20
  seconds after start it checks once more in the background (Windows
  does not record changes on FAT sticks). "Rescan game list" forgets
  these notes. Bench 27 shows in section P how many folders were
  skipped.

- **Your own ratings, magazine style.** Fun in percent as the main
  number – not an average but your verdict –, plus graphics, sound and
  controls (console), graphics, music and sound effects (computer) or
  graphics, sound and "one more credit" (arcade), difficulty and number
  of players if you like. Stamps: "Dragend hit" from 85%, "Dragend
  classic" from 90% with more than 10 hours, "Lemon" below 30%. After
  at least 5 minutes (adjustable) a slim bar asks "How was it?" –
  pre-filled from your play time, A saves, B means later, Select opens
  the full box, it goes away by itself after 6 seconds. Rate any time
  from the context menu; the rating shows before the name in the list
  and on the game info page, and the new **test archive** collects
  everything per system plus all hits. All of it can be **switched
  off** under System → Statistics & achievements; after an update it is
  off, a new installation asks in the assistant. Ratings are stored in
  `/media/fat/frontend/bewertungen.json`.

- **The presentation: Dragend in six chapters.** `--show` and `--demo`
  are now one presentation: Welcome, Your game collection, Design and
  settings, How fast is Dragend?, Your Dragend, The result. Presentation
  pages alternate with the real screens (lists, search, context menu,
  random pick, views, help, trophy room, top 10 …). Every available
  colour scheme appears as a mini interface, the active one marked; the
  settings are shown in six groups with count and current value. Speed
  is **measured on the device** – milliseconds per step, possible steps
  per second and lines per second while holding, using the same maths as
  the real controls, with no blanket rating. Controls: right/A next,
  left/B back, up/down scroll, Select restart, hold B or Esc to end; the
  first key switches from automatic to manual. Start it via System →
  Info → Presentation. Nothing on the card is changed – colour scheme
  and views are as before afterwards. `--show` still also writes the
  text report to `/tmp`.

- **Faster back from a game.** Bench 25 measured 2.0 s from the menu to
  the first picture. Saving play time and lists now runs inside the
  pause the MiSTer gets after a core instead of before it; the first
  picture is drawn while the MiSTer switches to the console; and the
  frontend notices the menu sooner (every 0.2 s instead of 0.7 s, every
  0.1 s after the exit button). The second for the MiSTer itself stays
  (build 344).
- **Leaner while a game runs.** The frontend occupied 131 MB while a
  game was running — out of the 491 MB Linux has on the MiSTer. It now
  frees most of the cover memory when a game starts; the page you come
  back to stays in memory (build 344).
- **Bench 26:** section P shows what its longest chunk of start-up work
  hangs on — filesystem or Python, with the slowest calls (build 344).
- **Measured, not claimed.** The README now gives our own numbers from
  a DE10-Nano with 41,401 games: 0.73 s to the first picture, 1.87 s
  until the categories are ready, a scroll step 19 to 39 ms. New in the
  bench (number 25): **R** measures opening the largest category, **S**
  returning from a game and **T** memory. The frontend measures every
  real return itself and writes it to the log (`RUECKKEHR:`) — with
  every step up to the first picture (build 343).
- **New: the Christmas decoration.** From December 1 to January 6 snow
  falls over the main page and the lists while idle, a warm-white
  string of lights hangs above the title, a Santa hat hangs from the
  "M" in "MiSTer", and Zufalls-Zock becomes Wichtel-Zock. The snow
  disappears with the first button press and costs nothing while you
  use the frontend. Under *System → Display & Sound → Christmas
  decoration*: automatic, always on or off (Build 342).
- **New: the beginner's guide in English** —
  `docs/Dragend_Beginners_EN.pdf`,
  the same eleven pages as the German one (Build 342).
- **Shorter pauses in the work after start-up.** Reading a large cover
  folder now also happens in small portions, collecting the pad in
  between. The bench had measured up to 450 ms in one go (Build 342).
- **Faster: the first scan over a NAS.** Over the network every access
  waits for an answer from the NAS, and the frontend used to read one
  system after the other. It now reads several systems at once (six as
  soon as a network share is mounted), and for zipped ROMs it remembers
  the table of contents — a zip is opened only once and then only again
  when it has changed. The log shows how long each system took
  (build 341).
- **Tidied up: two names no longer appear anywhere.** A contributor has
  been removed completely — boot logo, credits entry and every mention in
  the docs, changelogs and program. If you had chosen their logo as the
  boot logo, you get the Dragend logo again. And the old name of
  Zufalls-Zock has been replaced by **Zufalls-Zock** everywhere, file
  names included. Your played list, your own settings and the order of
  the main page are kept; the frontend renames the old files once on the
  first start (build 340).
- **Fixed: an umlaut in MiSTer.ini crashed the frontend at start** — it
  stayed on the "Welcome to MiSTer … login:" greeting. The cause was an
  "ä" in Windows encoding in a comment. MiSTer itself copes with that,
  and now the frontend does too: MiSTer.ini is read byte for byte and —
  at the one place that changes it — written back the same way, and the
  backup is an exact copy. The same applies to `retroachievements.cfg`:
  a special character in the password would have been damaged when an RA
  setting was toggled (build 339).
## v5.1 — computers with games, a pad that takes you back, and a start in under two seconds

- **Fixed: after toggling something in the system menu you sometimes
  landed on "Zufalls-Zock / Display & Sound" with 0 entries.** Switches
  like music source or volume rebuild the main page. If a category was
  added during that (such as the RA Achievement Hunter, once its data
  had arrived in the background), the selection pointed one category
  too early. The category is now found again by its name, and of the
  folder path whatever still exists is kept (build 338).
- **"Prepare thumbnails" no longer forgets the coverflow.** It was only
  included if it was the default or had been switched on in the same
  session. Anyone using it via the button and preparing after a restart
  never got its three cover sizes. The frontend now remembers that you
  have used it. The computer categories (C64, Amiga, Amstrad, DOS) are
  checked to be prepared as well (build 338).
- **Help updated:** "Switch view" names the coverflow, and the pad exit
  is Start+Select+L+R as it has been since build 326 (build 338).
- **New: beginner's guide** (`docs/Dragend_Einsteiger.pdf`, German):
  what the frontend can do and what every setting in the system menu
  does — for everyone who does not tinker with the MiSTer every day
  (build 338).
- **New: scroll speed 3x and 4x** (System → Display & Sound). At 2x the
  list usually already scrolls as often as your MiSTer can draw. The new
  levels get faster through distance: while you hold up/down, each step
  jumps several rows (up to four) after the short run-up. The first
  press stays one row, and at the end of the list the jump stops on the
  last entry (build 337).
- **Fixed: the first start on a fresh card showed nothing for two
  minutes.** On the first start the frontend reads the arcade folder —
  for you that took 106 s, and MiSTer's own menu stayed on screen the
  whole time. It now reads the folder without a separate query per file
  (much faster on the exFAT card), shows "Reading the arcade folder …"
  with counts, and takes over the screen while it reads (build 336).
- **Changed: box art download without the mirror source.** The queries
  to the former mirror are gone. Before downloading anything, it checks
  what Update All (Game Artwork DBs) has already put on the card and
  says so at the start; those covers are never downloaded, not even in
  "neu" mode. Everything else comes from libretro as before (build 336).
- **Fixed: start took 18 seconds (bug from build 334).** Your bench 24
  showed it: building "Collections" cost 15.6 s, 86 % of the start. The
  cause was the cover check for the attract mode — it ran over all
  41,379 games at every start, and by mistake also applied to
  collections, random roulette and the random start (F11). Now the
  attract mode only checks the games it actually draws, and everything
  else sees the whole collection again (build 335).
- **New: attract mode you can use.** OK starts the game shown,
  Left/Right switches the system (systems without covers are skipped);
  any other button just wakes it as before (build 335).
- **New: controller test** under System → Input & language: shows, per
  device, the buttons pressed right now (several at once too), what the
  frontend makes of them, and the direction of D-pad and stick. Back:
  hold a button for two seconds or press Esc (build 335).

- **Changed: "Amiga 500" instead of the AmigaVision game list.** The
  main page shows the category "Amiga 500". If AmigaVision is installed,
  entering it asks: "Start AmigaVision" (starts AmigaVision with its own
  MGL, you pick the game there) or "ADF disks (game list)". Without ADFs
  AmigaVision starts right away, without AmigaVision you go straight to
  the ADF list. Direct start of single AmigaVision games (builds
  330–333) is gone — with the 2026.04.26 release it could not be made
  reliable (build 334).
- **Attract mode only with covers.** Only games that have a cover are
  shown — on HDMI from `art_hd/`, on a CRT from `art/` or `art_hd/`,
  exactly like the picture itself (build 334).

- **AmigaVision 2026.04.26: direct start via the Amiga's start names.**
  Measured on your card: AmigaVision read `ags_boot` but did not find the
  name — in this release `games.txt` only contains display names ("1000
  Miglia"), while starting needs "1000 Miglia (OCS)[en]". Two shell
  commands on the Amiga, once, write the real start names to `MiSTer:`;
  once they are there, the frontend starts with them. Until then it
  shows exactly these commands before the start, and the computer check
  warns (build 333).

- **Fixed: AmigaVision games landed in the AmigaVision menu instead of
  the game.** AmigaVision reads the start instruction `ags_boot` from the
  Amiga drive `MiSTer:`. MiSTer decides which folder that is:
  `shared_folder` from `MiSTer.ini`, otherwise the `shared` folder in the
  home folder — searched on USB first, then the NAS, the SD card last.
  The frontend always wrote the file next to `AmigaVision.hdf`; with a
  `games/Amiga` on USB or the NAS, the Amiga never saw it. Now the folder
  is determined exactly like MiSTer does. The computer check shows it
  and reports when `AmigaVision.hdf` is not set as hard disk (build 332).

- **Fixed: Amiga games stopped at the Kickstart screen.** The Minimig
  reads Kickstart and hard disk from `config/<setname>.cfg`; without the
  matching file it starts with defaults and finds no Kickstart.
  AmigaVision entries now start exactly like AmigaVision's own MGL in
  `_Computer` (its setname and settings file are looked up, not
  assumed); ADF disks start with your `Minimig.cfg`, otherwise with
  "Amiga500" or the AmigaVision settings — only if their Kickstart
  exists. The computer check now shows settings file, Kickstart and hard
  disk (build 331).
- **0MHz: missing game files are reported.** The collection comes as one
  zip per game and must be unpacked. If an MGL's images are missing, the
  frontend says which path is missing before the start (build 331).
- **New: badges and device photos for C64, Amiga, Amstrad CPC and DOS**
  — the badges from your pixel-art sheet in the shape of all the others,
  the photos for tile wall, dashboard and carousel (build 331).

- **New: the computers with games — C64, Amiga, Amstrad CPC, DOS.**
  Four new categories as soon as the core is on the card; games are
  read as everywhere else from `games/`, USB and the NAS. C64:
  cartridges (OneLoad64), PRG and T64 run by themselves; for disks the
  frontend first shows `LOAD"*",8,1`. Amiga: every game in the
  **AmigaVision** list is its own entry and boots straight into it. DOS:
  the **0MHz** MGLs from `/media/fat/_DOS Games` are listed at the top,
  their images not twice. Amstrad: for a disk the matching `RUN"NAME`
  is shown first. Plus **computer check** under System → Maintenance:
  what is missing (core, folders, AmigaVision, boot ROMs) (build 330).

- **New: gimmick under System → Maintenance — Invade-a-Load.** The C64
  tape loader from 1987 in which you play Space Invaders starts on the
  C64 core. You bring the file yourself (`.T64` or `.PRG` in
  `/media/fat/games/C64/` or `/media/fat/frontend/gimmick/`); from a T64
  the frontend extracts the program. The menu entry only appears when
  the file and the C64 core are present (build 329).

- **Faster: page changes in grid and tile wall.** Your bench 24 shows
  that while scrolling, the grid redrew the whole screen in 6 and the
  tile wall in 4 of 58 steps — those are the page changes, the slowest
  steps at 217 and 260 ms. Now only the tiles are redrawn and sent out;
  background, header and footer stay. Checked pixel by pixel against a
  full redraw (build 328).

- **New: RA awards in the list and on the cover.** The name is prefixed
  with "M " for mastered (all achievements) and "B " for beaten (RA:
  finished); the cover gets a MASTERED, 100% or BEATEN badge; the info
  line reads e.g. "RA: 40/40 - mastered". Found along the way: the sync
  only fetched your first 100 games — now it fetches all (build 327).
- **New: session summary after a game.** If you unlocked achievements
  with the RA core, the frontend briefly shows "+3 achievements +25
  points", the new progress with a bar and the names when you come back.
  Without new achievements nothing appears (build 327).
- **New: RA profile.** Under System → RetroAchievements: points, rank,
  member since, motto, recent achievements and how many games of your
  collection are mastered, completed, beaten or started (build 327).
- **Fixed: context menu doesn't show all entries.** With X in the game
  list, entries below "Jump to letter" were off screen. The list now
  scrolls along; ^ and v at the edge show there is more above or below
  (build 327).

- **New: leave a game with the pad.** Holding **Start + Select + L + R**
  together briefly takes you back to the frontend, just like F1. Why
  this didn't work before: as soon as a game runs, MiSTer locks the
  normal pad layer, and our old check never received anything there.
  F1 goes through the raw HID layer, and your Pro Controller delivers
  its buttons there as well. Works with the Pro Controller, Joy-Con and
  pads in Switch mode (e.g. 8BitDo); Start is "+" there, Select is "−"
  (build 326).
- **New: choose your boot logo.** Under System → Display & sound you
  cycle through Dragend, **Cirdan**, random (a different
  one at every start) or plain (build 326).
- **More honest RUCKLER line.** What the frontend draws between two
  key presses used to be counted with the previous action — hence
  lines like "flip=20 (davon vsync=138)" or "zeichnen=230" at 206 ms.
  Now the numbers belong to the action itself (build 326).

- **Fixed: the pad stalls when you enter a category.** Your log:
  "RUCKLER: 956 ms … stream=224 … vorige Aktion=ok". `stream=` is the
  update for the web overlay: it asked the first game of the new list
  for genre and year and thereby loaded the whole system's game data
  once — 224 ms in which no press was read. Now a background thread
  loads it as soon as you stop pressing; genre and year show up in the
  overlay a moment later. And if an input is already waiting, it goes
  before the overlay (build 325).
- **Honest measurement: waiting in a dialog is not a stutter.** When a
  dialog waits for you during an action — the core choice when entering
  a category, for example — that time used to count as "work" in the
  RUCKLER line (in `rest=`) and in the latency. Now it is taken out and
  shown separately as "im Dialog gewartet=…". Also, "vorige Aktion: ok
  4 ms" in the EINGABE-STAU line was measured wrongly (the time for
  logging instead of processing) — it now shows the real duration
  (build 325).

- **Faster: the dashboard while scrolling.** Your bench 24 (section Q)
  shows that in 24 of 58 steps the dashboard redrew the whole screen —
  every time the list on the left scrolls along. Your log: 80–147 ms
  per step while holding. Now only the list rows are rewritten in that
  case; the panel on the right takes its fast path. Checked pixel by
  pixel against a full redraw (build 324).
- **Fixed: the main page stalls briefly after every pause.** Your log:
  "up lag 757 ms … Vorauslader 705 ms". On the main page the preloader
  recomputed the full list of category images after every key release
  — about thirty categories times four views times up to three sizes,
  each with a look at the card. Now it remembers the list and what is
  already on the card; after the first pass it only asks for what is
  missing, and it stops as soon as you press (build 324).
- **The preloader no longer builds cover directories on the side.** If
  a system's directory was still missing, it built it while working
  out the cover path — on the main loop and in one go (ARCADE 2.2 s per
  the bench). It now skips such entries; the background thread from
  build 323 builds the directory (build 324).

- **Fixed: 2.6 seconds of standstill shortly after startup.** Your log
  after build 322: not a single "SYN_DROPPED" any more — the watcher
  holds on to the input. But: "down lag 2622 ms ungelesen … Warmlauf
  2601 ms", 9.8 seconds after startup. Preparing the cover directories
  ran in the idle loop on the main thread, and a single directory read
  from the SD card cannot be split up — right after power-on it is cold
  and slow. Now that work runs in its own thread: waiting for the card
  no longer costs the controls anything, and the computing part pauses
  while you press (build 323).
- **New in the log: the view in the RUCKLER line.** Your 32 RUCKLER
  lines while holding "up" on the main page (80–110 ms) said "Seite=0"
  — which of the six views it was did not appear. Now "Ansicht=…" is
  at the end (build 323).
- **Bench 24: section Q.** Section J deliberately measures the main page
  only within the visible window. Holding a key runs past the edge, and
  then the window moves along — section Q now measures that step, per
  view, with mean, median, slowest step and number of full screens
  (build 323).

- **Fixed: the pad no longer loses input — not even while the frontend
  is busy.** Your log of 14 Nov confirmed it: within 67 seconds the
  kernel threw away the Pro Controller's input six times
  ("SYN_DROPPED"), because the main loop did not look for too long —
  while drawing, entering a category, or in the preloader. Now a
  watcher looks every 0.1 s and moves the pad's events into the buffer
  as soon as the main loop has not read it for 0.1 s. Interpretation
  still happens only in the main loop, in the same order. While a game
  runs, it rests (build 322).
- **Less noise from the pad.** Bench 22 shows what the Pro
  Controller's 162 events per second at rest consist of: a quarter each
  of X, Y, RX and RY. RX/RY is the right stick, which the frontend
  never evaluates. It is now unsubscribed in the kernel for the
  frontend (MiSTer itself still gets it) — about 40 % fewer events
  (build 322).
- **Faster: the preloader on the main thread.** It looked at every
  entry twice per box size (once for what is missing, once for
  reloading) — six passes in the coverflow. Your log: "Vorauslader
  462 ms". Now once, and it stops as soon as you press (build 322).
- **"Prepare thumbnails" includes the coverflow when you use it.** Your
  question was justified: so far only when it was set as the default
  in the menu — switching it on per category with the button did not
  get it prepared. Now it is enough to have used it in this session
  (build 322).

- **Fixed: swallowed key presses in the first seconds after startup.**
  After startup the frontend prepares the cover directories of every
  system — in the idle loop and in a background thread. A piece of
  that work, once started, ran to completion (by its own measurement
  three directories at roughly 167 ms), and nobody read the pad in the
  meantime. If the pad's queue in the kernel overflows during that
  time, the kernel throws away *everything* unread — presses and
  releases. If only the release of a direction got lost, the same
  press afterwards did nothing at all until you let go once: the
  "frozen" feeling. Three countermeasures: the preparation pauses every
  128 names and stops as soon as you press; the pad keeps being read
  during startup and long work; and if the kernel still drops something
  (SYN_DROPPED), the frontend re-reads the real state of buttons, d-pad
  and Select (build 321).
- **New in the log: how long a press had to wait.** The pad's
  timestamps now run on the same clock as the frontend, so it is known
  how long a press sat unread in the kernel — a time no measurement
  contained so far. From 150 ms there is an "EINGABE-STAU" line with
  seconds since startup and the longest work before it. *The LATENZ
  numbers in the log include this wait from now on and are not
  comparable with older logs* (build 321).
- **Leaner: the cover name comparison.** The function that maps
  "(U) [!]" and "(USA)" to the same name ran character by character in
  Python — for every file while building a directory. Now with regular
  expressions; checked against the old version on 400,000 names, the
  result is identical character for character (build 321).
- **Bench 22: two measuring errors fixed, one section added.** L.1b
  counted events with the size of a 64-bit machine (24 instead of 16
  bytes) — a third too few; now correct, for one second and split by
  type (which axis is noisy?). L.4 counted a pause of the writer thread
  only at its *end* and read the counter in the middle of the pause —
  hence the "0 pauses" in your report of 14 Nov. New: **P** measures
  the preparation work after startup per system and how long a press
  now waits at most; L counts SYN_DROPPED (build 321).

- **Fixed: sluggish pad input — the motion sensor was being read.**
  Many pads show up on the MiSTer as *two* devices: the pad itself
  and its motion sensor. Your bench of 13 Nov shows exactly that: one
  device with 320 events per second, one with **5150**. The frontend
  opened both and read and decoded every single event — on the very
  thread that draws. A device without a single button is no longer
  opened at all; a keyboard always stays. What was skipped is logged
  once and listed in the bench (section L, by name). *That it is the
  sensor is inferred from the rate — the next bench will name it*
  (build 320).
- **Faster: list view with "Cover while scrolling".** The list cover
  is 2.7 MB at 1080p and was fetched from the card inside the drawing
  path on every step — measured on your device at 87 ms during which
  no key is handled (159 instead of 72 ms per step). Now the second
  CPU core reads the covers of the *next* entries ahead of time, in
  scroll direction, and the drawing path only takes what is already
  in memory. When tapping, every cover is there; with the key fully
  held the second core cannot fetch every one — the column then stays
  empty for some entries until you slow down or let go. How many that
  is on your device is measured by the new bench section O
  (build 320).
- **Fixed: the write thread never paused while scrolling.** Since
  build 301 it is supposed to stop while a key is held. Your bench
  says in section L.4: 69 jobs, **0 pauses**. The reason: the two
  light drawing paths — the very ones that run while scrolling —
  never told the image cache that navigation is going on. It only
  learned about it when idle and on a full page rebuild (build 320).
- **Faster: the tile wall.** Each of the eighteen tiles is a card
  with a shadow, and each got a template of its own — in a store with
  four slots. So the tile wall evicted and rebuilt its templates on
  every step (full rebuild 244 ms; the grid 78 ms). Tiles in one row
  now share a template: three instead of eighteen, and none is
  rebuilt during a step (build 320).
- **Faster: the dashboard.** Every step fetched 3.4 MB of background
  and painted over it at once — only so that the rectangle for the
  screen update ended up in a list. And the whole image field was
  cleared although the photo covers a quarter of it at most. Both are
  gone (build 320).
- **Precaution against hitches: garbage collection.** In its largest
  stage Python's garbage collector walks every managed object of the
  program, in the middle of whatever step is running. The standing
  stock — game tree, indexes, the program itself — is now frozen
  after start-up and no longer walked. *To be honest: it is not
  measured that your hitches come from there.* It is the one cause
  that fits "no matter which direction" and that the bench could not
  rule out so far. Section N measures it now, and the RUCKLER line in
  the log names the collections (build 320).
- **Bench: two new sections, and devices by name.** **N** measures
  garbage collection without and with freezing, including every
  single collection during 120 scroll steps. **O** holds the key in
  list view with covers and puts three runs side by side: as before,
  now, and now at the old pace — with the number of steps in which
  the cover was not there yet. Section L names every open input
  device and lists the skipped ones (build 320).
- **Smaller: JPEG covers are unpacked more frugally.** While
  unpacking, the finished image was pushed through memory three extra
  times — 2.7 MB each time for the list view cover. Now once. The
  result is byte for byte the same (build 320).
- **Faster: the coverflow gets its covers prepared.** Every cover
  appears there in **three sizes** in turn — far neighbour, near
  neighbour, centre. None of them was ever on a preparation list: the
  prewarmer did not know the view and computed the *list* box
  instead, which the coverflow never asks for. Now each idle pause
  prepares the next twenty covers in all three sizes (build 319).
- **Faster: tile wall, dashboard and carousel.** The three new main
  pages were missing from the prewarmer altogether — every image was
  cold at first sight, up to three per step in the carousel. On your
  device a cold image costs a measured 11 ms to read plus unpacking.
  The same goes for the neighbour strip of the main-page **gallery**,
  which had been on no list since build 124. The three classic views
  are still all prepared, plus the one you are in (build 319).
- **Faster: every scroll step in every view that draws a card.** For
  each jump into the C library the frontend needs the buffer's
  address and remembers it — in a store with six slots that was
  emptied *completely* on overflow. Since the card is copied from a
  template it needs four of them alone. Counted: the store was
  emptied at least once in **every** step, with 7 to 13 pointers
  rebuilt per step. Now: zero (build 319).
- **Faster: a game's name is normalised once per step instead of up
  to eight times.** If a cover is not found under the exact name, a
  comparison name is built — anew each time for cover, screenshot,
  metadata, description and manual. On your device that costs a
  measured 0.45 ms per call (build 319).
- **Bench: every view is measured — and none under the wrong name.**
  Tile wall, dashboard, carousel and coverflow were missing. Worse:
  since build 318 the report would have shown a line "Haupt
  coverflow" carrying the numbers of the *list*. On a CRT, HD-only
  views now say "not available" instead of a number (build 319).
- **Bench: hitches get a line of their own.** There used to be one
  mean per view, and a hitch is exactly what a mean averages away.
  Now: median, fastest and slowest step, the number of **full-screen
  flips** and of rebuilt pointers. On its first run the new line
  exposed a flaw in the bench itself: since build 219 every game-list
  line carried **one full rebuild in thirty steps** in its mean —
  about three milliseconds no scroll step ever cost (build 319).
- **Bench: "Rest in Python" is measured instead of subtracted.** The
  line was called that but was a difference against a cost model —
  nobody ever timed the copier itself. And next to "called with
  cutout 16 of 20" the reason is now counted: did the cover box
  change size, or was the buffer declared invalid (build 319).
- **Manual:** the reference in section 12.1 pointed to a note that
  says nothing about the scaler limit — it now points to section 8.

## v5.0 — six main-page views, console photos, core management, and a bench that presses the keys itself

- **New: the coverflow is a view of its own in the game list.** It
  used to hang on a second switch (*Gallery style*) - now **list,
  grid, gallery and coverflow** sit on one switch as equals, which
  also makes the classic gallery plainly reachable again. On a CRT the
  key skips the coverflow; a setting made in build 313 is carried over
  once at the next start (build 318).
- **Fixed: left/right was capped in the new views.** The repeat rate
  has a slow floor for page jumps (four steps per second). Tile wall,
  dashboard and carousel were missing from the table that says which
  direction moves a page - so they counted as a page jump, even though
  left/right is the cheapest move there is in those views. That table
  now exists only **once** (build 318).

- **Fixed: the new main pages were steered like a list.** Tile wall,
  dashboard and carousel were missing from the direction-key mapping
  and fell through to the default. The controls now follow the shape:
  the **tile wall** like the grid (up/down a whole row, left/right one
  neighbour), the **carousel** like the gallery (left/right one
  neighbour), the **dashboard** like the list (build 317).
- **Fixed: "0 entries" for categories with subfolders.** Only the
  entries directly in the node were counted - anyone keeping their
  ROMs in subfolders got a zero. Counting is now recursive, using the
  same number the setup wizard reports (build 317).
- **Fixed: hitches while scrolling the tile wall.** Counting happened
  per category the first time it became visible, i.e. in the middle
  of a key press. Now it happens once for all of them - and that is
  measured to be **nine times cheaper**: 0.041 ms instead of 0.365 ms
  for a collection of 32,500 entries (build 317).

- **Fixed: two views mixed together while scrolling the main page.**
  Reported as "both views overlap", and more precisely "when I scroll
  down the list view and it starts again at the top". The light draw
  path of the classic category list asked only about the **view**, not
  about the **style** introduced in build 314 — with the view on
  "list" and the style on "tile wall" it considered itself
  responsible, painted two list rows into the middle of the tile wall
  and reported "done". The new test now walks all the way round
  through all four styles with real key steps and compares every frame
  (build 315).
- **New: the netplay core as a third choice.** Where you used to pick
  between the standard core and the RetroAchievements core, the
  netplay version now appears too — if one is on the card. The screen
  also appears when there is *only* a netplay version and no RA core
  at all. Recognised: `SNES_netplay.rbf`,
  `SNES_Netplay_20260220.rbf`, `SNES_20260110_netplay.rbf`, and the
  same inside a folder with "netplay" in its name (build 315).
- **New: three more console photos** — 32X, Virtual Boy and a
  computer. That makes 20 (build 315).
- **New: the main page has six views instead of three.** On **one**
  switch (*System -> Display & Sound -> "Main page view"*, or F10):
  list, grid, gallery - and the new **tile wall**, **dashboard** and
  **carousel**. The three new ones need an HDMI picture; on a CRT the
  key skips them (builds 314/316).
  - **Tile wall** - every category as a labelled card, 6x3 at 1080p.
    Below each picture the name, the entry count and a bar showing how
    large the category is relative to the largest one.
  - **Dashboard** - the category list with counts on the left, a panel
    for the selected category on the right: the console large, the
    name, three number boxes (entries, folders, favourites) and the
    same bar.
  - **Carousel** - the selected category large in the centre, its
    neighbours smaller to the left and right, wrapping around just
    like the buttons do.
- **Fixed: one switch too many.** Build 314 put the three new views on
  their own entry *above* the view - two switches, one silently
  overruling the other. That produced two reported bugs: "both views
  overlap" and "it stays in list view but the controls behave like the
  grid". Now there are six values on one switch, and a setting made in
  build 314/315 is carried over once at the next start (build 316).
- **New: console photos as the category picture.** 17 cut-out console
  photos under `frontend/sysart_foto`, used by the three new main
  pages. Categories without a photo — favourites, continue, Game Gear
  … — keep their badge; the three classic views stay on the badges.
  `PC-Tools/sysart_foto_convert.py` converts your own photos (build
  314).
- **Fixed: a hairline at the edge of the coverflow.** The pixel
  comparison that ships with the new carousel's test found **5,014**
  stale pixels in the build-313 coverflow: the right-hand neighbour
  and the text column cleared their areas *after* the large card and
  reached into its drop shadow. Now everything is cleared first and
  drawn afterwards, the large card last (build 314).
- **New: the gallery as a coverflow (design 6), HDMI only.** The
  selected cover large in the centre, its two neighbours smaller to
  the left and right, with title, data and description centred below —
  the first data line in the system colour. Switchable in the system
  menu under *Gallery style*; on a CRT the classic gallery stays, even
  with the switch set (build 313).
- **Why it is a switch and not a replacement.** The classic gallery
  pages its neighbour strip, so the strip mostly stands still and one
  step redraws **one** image (build 125). A coverflow cannot do that:
  every cover moves one slot and changes size — **five** images
  instead of one. What that costs on the device is for the bench to
  measure; until then the default stays "classic". Honest estimate:
  55–65 ms per step instead of 45.8, and the repeat rate adapts by
  itself since build 302 (build 313).

- **The core selection now shows everything — and can be filtered.**
  It used to list only systems with *several* builds; anyone wanting
  to know which system has **no core at all** on the card never found
  out. The **filter button** now cycles three lists: *all*, *several
  builds* (the old list) and *without core*. The footer counts along:
  "48 of 48 systems — 7 with several builds, 12 without core"
  (build 312).
- **And what the row gained.** A gap now reads **"no core on the
  card"** instead of "automatic" — which would promise that something
  starts anyway. Systems with a RetroAchievements build are marked
  **[RA]**. With exactly one build its file name is shown instead of
  "automatic", and the `< >` arrows only appear where there is
  actually something to cycle through (build 312).

- **New: the info page — one per game.** It sits at the top of the
  context menu (X on the pad, F1): the cover large on the left, title,
  system, year, genre and player count in the system colour on the
  right, with the description below; underneath, developer, play time,
  launches, the core build that starts this game, and whether a manual
  exists. Any button goes back. **Not a single new source** — all of it
  was already there, it just never stood together on one page
  (build 311).
- **And what is not on it.** Anything a game has no data for gets no
  line at all: "Developer: unknown" is worse than nothing. The page
  loads nothing and writes nothing — it only reads what is already in
  memory (build 311).

- **New: a core build for *one specific* game.** The context menu (X on
  the pad, F1) now has "Core build for this game…" at the top whenever
  more than one build of that core is on the card. A single game can
  then launch with a different build **without switching the whole
  system over** — exactly the case the core selection came from: the
  NeXT core ships four builds side by side, with names like
  `scsi_dma_csr_fix`. The first line is always "automatic" and names
  what would apply instead; a `*` marks what applies now (build 310).
- **And the safety rule holds here too.** A remembered build only
  applies while its file exists — if `update_all` clears it away, the
  launch falls back to the system choice instead of pointing nowhere.
  The choice stays **remembered**: if the file comes back, it applies
  again. It is keyed by ROM path, not display name — two games can
  share a name, but not a path (build 310).

- **New: core overview in the system menu — what is installed, and how
  old is it?** A read-only page listing *every* installed core with its
  version and its age in days, sortable by age, name or folder (OK
  switches). Anything older than a year is highlighted — because that
  is the question you open this page with. It sits right below the core
  selection: there you pick a version, here you see which ones you have
  at all (build 309).
- **And what was deliberately *not* built.** Showing "update available"
  would mean evaluating the MiSTer downloader's databases and
  re-implementing its version logic — exactly the second source of
  truth the frontend has ruled out since build 174. A display that says
  "update available" and is wrong is worse than none. The overview
  therefore reads **only the file names on your own card**, and says so
  on the page (build 309).
- **Bench 20 confirmed build 307 on the device.** The new section M
  delivered on its first run: on a direction change mid-burst it
  previously took up to **424 ms** for the other direction to take
  effect — now **81 ms**. Six alternating rounds with 39 key presses:
  39 draw steps in 1394.6 ms before, **8 in 296.7 ms** now. And across
  all 18 runs the distance travelled matched the key count exactly:
  **not a single press was lost** (build 308, measured with bench 20).

- **The bench now presses keys itself — and measures where the stalls
  come from.** User request: *"I want you to build key presses into the
  bench and scroll the list view 5-8 times down, 5-8 times up,
  alternating."* The new **section M** does exactly that. What matters
  is *how*: the presses go through a pipe that behaves like a real
  input device as far as the frontend is concerned — `select()`, the
  bundled read, the translation and the collapsing all run
  **unchanged**. What gets measured is the frontend, not a stand-in.
  Every run happens twice, once with and once without the collapsing
  from build 307 — so his device produces an **A/B comparison** instead
  of a claim (build 308).
- **Plus a balance check that comes before any speed number.** After
  each burst, section M verifies that the cursor moved exactly as far
  as keys were pressed, that the buffer is empty and that nothing is
  still pending. A swallowed key press would be a worse fault than the
  one build 307 fixed — and nearly invisible in daily use, because
  nobody counts (build 308).

- **Fixed: ten quick taps now become one jump.** User report: *"if I
  press up 10 times quickly and then press down again, it sometimes
  gets stuck."* A list step costs a measured **46.57 ms** — so ten taps
  within a few tenths of a second arrive faster than they can be drawn.
  They piled up and were then worked off **one at a time**: about half
  a second of drift in which the list keeps moving by itself — and the
  other direction sat *behind* the remaining nine. **Collapsing is not
  discarding:** someone who taps ten times wants to move ten entries
  and gets them, just in *one* step. Instead of eleven draw steps until
  the other direction takes effect, it is now **two** (build 307).
- **And what must not happen in the process.** If something else sits
  behind the identical steps — the other direction, an OK, a back —, it
  is **put back** and delivered *first* next time, ahead of any due
  repeat. Two OKs in a row are **two decisions** and are never
  collapsed. And with nothing queued the check costs nothing: it reads
  only from the buffer already in hand — no device access, no waiting.
  That the final position stays identical is computed, not asserted:
  for lists up to 31,199 entries, every step width, both directions
  (build 307).
- **The suspicion from build 306 is cleared — and the measurement was
  worth it.** The new part 1b reports **0 events per second** for all
  three devices: they are silent when nobody presses anything. There is
  no continuous stream, so a dedicated input thread is *not* the
  answer. It would have been the largest intervention into the most
  fragile part of the project — for nothing. *A measurement that
  refutes a guess is worth just as much as one that confirms it*
  (build 307).
- **The 7 ms open since three builds are now named.** The build 305
  hook delivered on its first run: of the big card's 7.84 ms the bytes
  explain 3.65 ms, the template is **never** rebuilt (0.09 ms), slicing
  costs 0.16 ms — and **3.95 ms sit in Python around the copies**. Not
  the area, not memory bandwidth, not the cache: the *preparation*.
  That is the next lever (build 307).

- **Fixed: input events are now read in bundles.** Until now the
  frontend fetched **exactly one event per system call**. But a held key
  delivers bundles, and a pad with motion sensors sends constantly —
  the source has said so verbatim since build 280: *"the motion sensors
  send constantly, and none of their events is an action."* Each one
  cost its own system call, **on the very thread that also draws**:
  after a 55 ms step a whole pile is waiting, and it had to be fetched
  one piece at a time before the real keypress behind it became
  visible. Now one call fetches up to 64 events — measured: **one**
  system call for eleven events instead of eleven. It is exactly the
  technique `flush()` has used elsewhere for a long time (build 306).
- **And what must not get lost in the process.** If an action is found
  in the middle of a bundle, the **remainder is kept** and looked at
  *first* next time — before any waiting and before any due repeat.
  Otherwise a key release behind a keypress would fall away, which is
  verbatim the bug from build 276: *"if I hold down and then let go
  after 2-3 seconds, it keeps scrolling by itself."* Three guarantees
  hang on this, all three tested (build 306).
- **Two of my own measurements have been lying for months — fixed.**
  - `Open input devices 0` appeared in **every** report. The bench read
    a field that never existed (`devs` instead of `devices`), and
    `getattr()` dutifully returns the empty default. Worse than the
    wrong number: part 1 of the same section measures "one look without
    waiting" — and with no device the code takes the branch for *no*
    device at all. So what was measured was the empty path, not the
    cost of looking at his pads. In precisely the section meant to
    explain input latency.
  - The build 305 hook was **dead code**: everything present, just
    never installed — my build script had applied a `str.replace()` to
    a pattern that no longer existed, and that silently does nothing.
    Hence the missing breakdown of the 7.08 ms. Now `test_bench.py`
    checks that **every** hook is also assigned — fifteen checked
    (build 306).
- **New in the bench (19): how chatty are the devices?** Part 1b counts
  how many raw events arrive per second with **nobody** pressing
  anything — per device and in total, plus the conversion "at a 55 ms
  step, N are waiting on average". **This is the number that decides
  the next step:** if it is zero, the delay comes from step duration
  alone; if it is large, the event stream never stops, and then input
  needs a **thread of its own**. That is deliberately *not* built yet —
  it is the largest intervention into the most fragile part of the
  project, and the number that would justify it did not exist until
  today (build 306).

- **Fixed: the gallery never used the cover cutout — zero of twenty
  steps.** Section K ran in full for the first time in bench 18 and
  says it verbatim: *"called with cutout 0 of 20 times"*. And the cause
  is not a reason but an **order**: the card was drawn, and the cover
  was fetched *afterwards*. If you do not yet know where the cover
  goes, you cannot leave out its area. **Build 234** already made
  exactly that swap for the boxart column — in the gallery it never
  happened, and because the cutout never applied there, nobody ever
  noticed it was missing. Now fixed in both galleries (games and
  categories): measured **0.51 MB less per card = 1.31 ms** on his
  device, and the saving is exactly the cover's area — no more. **The
  image is byte-for-byte identical**, compared across 8,294,400 bytes,
  not asserted (build 305).
- **Correction to build 303.** It said the card is bound by memory
  bandwidth and there is only one lever: fewer bytes. For the **list
  view** that is wrong. There the cutout applies in *every* step (20 of
  20), and then the bytes explain only **38 %** of the cost: 9.63 ms
  measured against 3.65 ms explained by the 1.06 MB. The guess was
  right only for the case without the cutout — and section K found that
  one right next to it (build 305).
- **Bench 19.** Section K breaks down the missing 6 ms with the same
  tool that already settled such a gap in build 270: time spent
  creating the card template (and **how often** it is rebuilt instead
  of found), time spent slicing it, and the remainder in Python. The
  first suspect is the slicing — it is cached by cover size, and that
  changes from game to game. **Not guessed, not built**: the next
  report says which of the three it is (build 305).
- **And two checks against the build 304 bug.** The bench losing a
  section is survivable — it is built that way. Damaging the thing it
  measures is not, and that is exactly what the report does not show:
  the following sections merely say "skipped". The check now looks **at
  the object instead of the text** — after the run every hooked helper
  must be the original function again, and a card must still draw.
  Counter-check run: with the bug put back, the check goes red
  (build 305).

- **Fixed: a mistake of mine knocked out two measurement sections of
  the bench.** The report read `SECTION K ABORTED: TypeError:
  'staticmethod' object is not callable` — and because the restore
  branch made the same mistake, the drawing surface stayed broken for
  the **rest of the run**: four of six views in section L went down
  with it, and part 4 — the very proof build 303 was about — reported
  "not queryable". Cause: I assigned a helper as a `staticmethod` to an
  **instance** instead of plain; the protocol that turns it back into a
  function only runs via the class. Fixed, and the restore now
  **removes** the entry instead of overwriting it (build 304).
- **And why my test did not catch it.** `test_bench.py` contains the
  right check ("no section was aborted") and it was **green**. The
  reason is not in the test: the device runs **Python 3.9.6**, the
  development container **3.13** — and from 3.10 on such an object is
  callable. *A test is only as good as the machine it runs on.* There
  is a gate against it now: each of the 254 Python files is parsed
  against language version **3.9**, no `staticmethod` may be assigned
  to anything but a class, and a short named list of functions that did
  not exist in 3.9 is blocked. The counter-check was run — with the bug
  put back, the test goes red and names file and line (build 304).
- **Another mistake of my own, found by thinking it through.** The new
  byte line reported `cards 2.94 MB` for the list view — and the
  question at issue could *not* be answered from it: what was counted
  was the area the card occupies, which is the same whether or not
  anything is saved. A number that looks the same under both answers
  does not answer the question. Area **and** actually moved bytes are
  both printed now, and the report distinguishes three cases — because
  the first version wrote "100 % saved" at 0 bytes moved, and nothing
  was saved there (build 304).
- **Startup got measurably faster.** For the record, from his report:
  **1825 → 1498 ms** (−18 %), and the prefetch states it itself:
  *"prefetch ran 533 ms, of which startup still waited 0 ms — 533 of
  533 ms were carried by the F9 deadline (100 %)"*. Reading the game
  list dropped from 538 to 185 ms (build 303, confirmed on the device).

- **Startup is faster: reading the game list now runs during a wait in
  which nothing used to happen.** From a user's report: `F9 injected
  218 ms` and `remainder of the MiSTer deadline waited out 247 ms` —
  **465 ms of pure sleeping**, and right next to it `of which
  scan_games() 538 ms`, the single largest item of the whole 1825 ms
  startup. Same pattern as build 292, one floor up: *the time stays,
  the idleness does not.* Reading is now kicked off **before** the F9
  goes out and runs during those 465 ms — sleeping releases the lock,
  and the device has two cores. **All the caution sits in one
  restriction:** the prefetch only takes the fast path (fingerprint
  matches → list from the cache) and gives up at the first doubt.
  Waiting for USB or a network share and the progress bar stay on the
  normal path, because they **draw** — and drawing from a thread while
  the console is being taken over and the first frame is not up yet
  would be the kind of bug you never find again. The report states how
  much of it the wait actually carried; a large remainder there means
  it did *not* work (build 303).
- **Two of my own measurements measured nothing — fixed.** This is the
  honest part of this build:
  - `Write worker pauses 0` appeared in two consecutive reports, and
    the text below it said why: nobody holds a key while benchmarking.
    For two builds it was therefore unknown whether build 301's pause
    does anything in practice. The sequence is now reproduced — first
    page slowly (the worker gets jobs), then hold the key — and the
    report reads the result in three cases, because "0 pauses" can
    mean three different things.
  - `NO C call — the filling runs in Python here` appeared on the
    largest item of a list step, and that was **wrong**, not empty:
    the measurement hooked the C filler, but since build 299 the card
    is **copied** from a template, i.e. through the row copier — which
    was not hooked. Counted out, the template hits in 7 of 7 cases. A
    measurement that does not know half the paths does not return an
    empty value, it returns a false one (build 303).
- **What came out of it, and what was deliberately *not* built.** The
  list view's card moves **2.83 MB per step**; with his own figure
  (2.55 ms per MB) that is 7.28 ms predicted against 7.85 measured —
  **it is bound by memory bandwidth**, not by a slow path. So there is
  exactly one lever: fewer bytes. The cutout from builds 234/244
  decides **60 to 82 percent** of it. Whether it is passed while
  scrolling cannot be settled in the container — the test harness has
  no covers. And because the right remedy flips direction with that
  very number (on a full card, filling saves ~2.4 ms; with the cutout
  active, copying is 0.6 ms better), nothing is **guessed** here. The
  report now states it; the fix follows from that (build 303).
- **Bench 18.** Section J states the **bytes** per step for restore,
  blit, cards and flip — until now it printed rows for some and
  megabytes for others: three items, two units, no total. Now in one
  unit, with the device's price beside it and with "= x screens per
  step". Plus a new constant that is the reason the arithmetic did not
  add up before: filling writes N bytes (2.1 ms/MB), copying reads N
  *and* writes N (2.55 ms/MB) (build 303).

- **Fixed: the scroll speed setting had no effect over wide stretches.**
  Below the measured time sat a rigid 40 ms lower bound, and it took
  back every step above 1.0 wherever a step is cheaper than 40 ms. From
  a user's report at setting **2.0**, section L: *grid list — step
  20.32 ms, needed 23.37 ms, **floor 40.00 ms***; the same picture in
  the main menu. **25 steps per second where 43 were deliverable.** The
  bitter part: the cheaper a step got across builds, the more vanished
  behind that bound — the improvements of builds 296 to 301 were
  measurably there and still not felt while scrolling. Now the measured
  time (plus reserve) is the lower bound, limited downwards only by the
  frame rate. On his device that is **+71 % steps per second** in the
  grid, +63 % in the main menu. **At 1.0 nothing changes**, and
  left/right in the list stays at 250 ms — there the limit is reading,
  not the device (build 302).
- **Fixed: a single expensive step wrecked the rhythm for half a
  second.** What counted was a rolling average — and an average is the
  wrong quantity here: what is wanted is not the mean but the deadline
  by which a step is *almost always* done. A mean is by definition too
  tight half the time; the 15 % reserve on top was meant to cover that,
  but his spread is a factor of three (mean 20.32 ms, largest
  60.43 ms). On top of that, since build 297 a **single** outlier
  dragged the average halfway along: computed, **23.37 → 46.43 ms
  (+99 %) and 30 cheap steps to recover**. Now the second largest of
  the last eight measurements counts. An outlier moves **nothing at
  all** (previously +99 %), two do move it, and a lasting slowdown is
  picked up after **two** steps instead of three (build 297) or eight
  (build 93). **Both guarantees at once were not available with an
  average** — there, "reacts fast" and "cannot be hijacked" are the
  same screw turned in two directions (build 302).
- **A note on honesty:** the two points belong together, necessarily.
  The closer the floor sits to the real delivery time, the more any
  oscillation shows — the first point alone would have made scrolling
  **more** uneven, not better. And what this build does *not* claim:
  that a step got cheaper. It did not; nor was it more expensive than
  before (build 216: 67 ms per grid step, now 20 ms). This was about
  when input is polled, not how long drawing takes (build 302).
- **Bench 17.** Section L now feeds the **real** measured gaps into the
  calculation instead of the mean eight times — a mean repeated eight
  times has no spread by construction and would have hidden exactly the
  quantity at issue. New **deadline** column next to **mean**: if they
  sit together, things run calmly; if the deadline is much larger, at
  least every fourth step is expensive, and that comes from something
  running alongside (build 302).

- **Fixed: the frontend really was recomputing while you scrolled.** The
  worker thread that packs cover thumbnails and writes them to the card
  **never checked whether you were scrolling**. One thumbnail costs up
  to **709 ms** on the device, and the MiSTer has two cores sharing one
  memory bandwidth. The result, per the bench: a sideways step in the
  grid takes **22.67 ms on average but 68.08 ms at worst** — three
  times. Not slow, but **uneven**, and that is exactly how it feels.
  The worker now pauses while a key is held and resumes when you let
  go. That costs nothing: covers not yet computed are skipped while
  scrolling anyway — the worker works for later (build 301).
- **Fixed: the repeat rate asked exactly at the average step time.**
  With a scroll speed above 1.0 the 15 % safety reserve was discarded:
  a measured 46.32 ms produced a floor of 46.32 ms. Since half of all
  steps are slower than the average, every one of those piled up. The
  reserve now always applies (build 301).
- **And that explains "it was better a few builds ago".** Build 297 made
  a slowdown count after two steps instead of eight — well meant.
  Together with the worker's outliers that meant: a single 68 ms step
  raised the floor from 40 to 52 ms, and it took **six** cheap steps to
  come back. With several outliers per second the floor oscillated
  permanently. What got fixed is the **cause** (the outliers), not the
  reaction (build 301).
- **Bench section L can now be recomputed.** Before, all six views
  showed 40.00 ms — a value that can arise for two different reasons.
  It now prints the scroll speed, the reserve, all floors, and per view
  step/needed/floor/sufficient/worst, plus the worker's pauses
  (build 301).

- **Fixed: scrolling through the gallery redrew the game description on
  every step.** It is the reason the text column had to be cleared at
  full height — about 650 of the 1201 screen rows of one step. It now
  **stays away while scrolling** and appears as soon as you let go.
  Measured on the mechanism: **1.96 MB less copying per step** (53 %),
  so roughly 5 ms on the device, plus the 3 ms for drawing it. Same
  approach as the covers since build 244 — same switch, same reloader,
  no second mechanism (build 300).
- **Correction to build 299.** The speed-up of the card template quoted
  there (a factor of 2.2–3.7) was **measured in the container** and does
  not hold on the MiSTer: it helps in the gallery, not in the list. The
  DE10-Nano is memory-bandwidth-bound, the container is not. The
  template stays — it is what makes the soft shadow possible — but the
  speed claim was wrong for the list (build 300).
- **Fixed: build 299 slowed down the gallery's first build** (131 → 249
  ms on average, but the best run only 100 → 119: a one-off cost). The
  cause was the soft shadow with up to twelve steps while pre-computing.
  Now four — visibly just as soft, a quarter of the build cost
  (build 300).
- **New in the bench: section L — "How long does a key press wait?"**
  It measures the window between two looks at the input devices, the
  cost of one look, the open devices with their kind and axis count, and
  whether the requested repeat rate matches what can actually be drawn.
  That makes the joypad question measurable instead of a feeling
  (build 300).

- **Fixed: scrolling sideways in grid and gallery stuttered.** In those
  two views, left/right moves by **one** entry — and that step cost 32 ms
  (grid) and 50 ms (gallery) according to the bench. A frame lasts
  16.6 ms, so a step did not fit into one. It shows most in the gallery,
  where left/right is the only fine movement. The biggest item we could
  do anything about was the **card under the cover**: it was rebuilt from
  **47 rectangles** on every step, even though it always looks the same.
  It is now **pre-computed once per size** and only copied afterwards —
  measured in the container, a factor of 2.2 (list) to 3.7 (gallery)
  (build 299).
- **New: the cards' drop shadow is a soft gradient.** Previously a flat
  area with a hard edge. This is **the other side of the same change**:
  a gradient costs nothing more than a flat area in the scroll path,
  because both are computed once and only copied afterwards. Before, it
  would have been unthinkable — it would have multiplied those 47
  rectangles (build 299).
- **Fixed (old and invisible): at radius 0 the card ignored the cut-out**,
  so it filled the area under the cover and immediately painted over it.
  It was never visible (same colour) but it was paid for every time.
  Found by comparing the two drawing paths byte for byte (build 299).

- **Fixed: scrolling stuttered at games without box art — always at the
  same ones.** Since build 222 the frontend remembers which covers do
  *not* exist, otherwise every scroll step asks for the same missing
  files again. That memory was **thrown away blindly every 30 seconds**
  — without anything having changed on disk. After that, every entry
  without a cover cost three file accesses again. Now it first **checks
  whether the artwork folders actually changed** (folder modification
  time) and only clears then. A cover copied in later still shows up by
  itself — in fact more reliably than before, because the name indexes
  are now re-read as well (build 298).
- **Fixed: a second leak in the same place.** The cover cache's
  emergency brake discarded **everything** at 6000 entries, hits
  included. With 30,965 games that means: scrolling through a large
  system regularly wiped the whole cache, and afterwards every entry
  was cold again. The limit is now 16,000 (measured 3.3 MB) and only
  the **oldest quarter** is dropped (build 298).
- **New: hacks without their own cover show the original game's cover.**
  No database has box art for "Brutal Mario", but it has some for Super
  Mario World. A system may therefore name a **base game** — shipped
  for *SMW Hacks* and the *SNES ALTTP Tracker*, extensible via
  `/media/fat/frontend/cover_basis.txt`. Inheriting only happens where
  an entry exists: a normal SNES game without a cover **never** gets
  another game's picture. An own cover always wins. Can be turned off
  in the system menu right below the foreign sources. Side effect: all
  hacks share one cover path, so **one** thumbnail is computed for the
  whole folder instead of none — that folder now scrolls faster than
  before (build 298).

- **Fixed: scrolling fast up and then fast down stuttered and caught
  up late.** The repeat rate is tied to the measured draw time — but
  **up and down shared one measurement**, although they cost
  systematically different amounts: up goes into already-seen
  territory (covers warm, ~69 ms), down into new territory (covers
  cold, ~284 ms). After scrolling up quickly the frontend kept asking
  every ~80 ms while a step down really needed 284 ms — about four
  times more requests than could be served, and they queued up. Each
  direction is now **measured separately** (build 297).
- **And a slowdown is noticed sooner.** The running average needed
  eight steps to realize things had become more expensive — and those
  eight steps were exactly the overload. When it gets slower, the new
  value now counts four times as strongly; when it gets faster, it
  stays as gradual as before. The reason: asking too slowly goes
  unnoticed, asking too fast was the bug. A single outlier still does
  not nail the rate down — it moves it halfway and the next steps
  pull it back (build 297).

- **New: newly copied ROMs are re-read automatically.** The ROM watcher
  used to only tell you — re-reading was a manual step in the system
  menu. It now does it by itself, and only when that is safe: **only
  once nothing is changing any more** (copying over the network keeps
  changing the folder — otherwise a half-finished folder would be
  read), with input quiet, only on the main page, and **without losing
  your position**. Only the changed system is read, not the whole
  collection. Can be switched off in the system menu right below the
  watcher (build 296).
- **The pad is found faster after a cold start.** A wireless pad takes
  longer to pair than the frontend takes to start; if it appeared
  afterwards, only the next look saw it — up to three seconds later.
  While **no** pad is present, the frontend now looks every 0.4 s; once
  one is there, the normal interval applies again. The look itself is a
  single filesystem call (build 296).
- **Fixed: one check in the test suite had been red since build 275.**
  It banned any call containing "konsole_" after the exit signal, which
  from build 281 on also hit switching the console back — exactly what
  has made MiSTer start scripts from its OSD again since build 288. The
  ban now names the *writing* calls individually (build 296).

- **Fixed: pad input stuttered during the first seconds after start.**
  The preparatory work the frontend does while idle (reading picture
  folders) had been reading three directories at once instead of one
  since build 294 — half a second on the SD card, and a run once
  started goes through to the end. On top of that, it finished a whole
  system before moving to the next — but only the **cover** index holds
  up drawing; the screenshot and title index are needed solely by the
  small `R2 1/3` note, which is allowed to arrive later. Now all covers
  come first, the extras afterwards and one at a time. A single run
  costs as little as it did before build 294 (build 295).
- **The preparatory work now logs what it does.** Previously it logged
  nothing at all — searching the log for "Warmlauf" came back empty, so
  there was no way to see whether it had run (build 295).
- **New: screenshots and title screens, cycled with R2.** MiSTer's
  `update_all` offers not only covers under *Settings → Extra Content →
  Game Artwork DBs*, but screenshots and title screens too. For the
  highlighted game, **R2** cycles through those pictures — only through
  the ones that actually exist for that game. A small note such as
  `R2 1/3` then appears in the bottom left of the cover; if there is
  only one picture it does not appear and R2 says so. A screenshot
  **never** ends up in place of a cover on its own, and the switch
  deliberately does not survive a restart — it is a way of looking, not
  a setting. Your own artwork keeps priority everywhere (build 294).
- **R2 is therefore no longer the favorite button — L2 still is.** That
  costs nothing: L2 and R2 previously did exactly the same thing, R2
  was just a twin. F8 on the keyboard remains the favorite too, and
  Select+L2 as well as Select+R2 still open the filter (build 294).
- **While scrolling, the cover you just saw is now written out first.**
  The frontend used to work its write queue from the front — the cover
  from twenty steps ago — while the one from the last step waited at
  the back and often fell out before its turn. Entries are still
  dropped when you scroll faster than the card can write (nothing can
  make the SD card faster), but now the covers near where you actually
  are survive — and those are the ones that are instantly there when
  you scroll back (build 293).
- **The same cover is no longer packed twice.** Scrolling back and
  forth showed the same image twice, and it was computed and written
  twice. Identical jobs are now merged (build 293).
- **Startup now uses the wait on MiSTer instead of sitting it out.**
  After switching to console mode (F9), MiSTer has to pick the key up
  first — we wait 0.4 s for that, and that stays. It is just that
  nothing was done during it. The frontend now computes its background
  in the meantime (a measured 182 ms), so only the remainder of the
  wait is left. The promise to MiSTer is unchanged: the full 0.4 s
  still elapses before the input devices are taken back (build 292).
- **Black is only pre-warmed when a boot animation is about to play.**
  That cost about 180 ms on every start and permanently held 7.9 MB —
  for a color nobody uses without the animation. The animation runs
  once per MiSTer start; on every later start of the frontend it was
  wasted (build 292).
- **The startup report no longer leaves a remainder.** The cross-check
  reported 104 ms as "unattributed". Those lie before the startup
  proper and now have a line of their own instead of showing up as a
  leftover (build 292).
- **Startup no longer waits for the music.** The last step before the
  first picture used to be starting the music — a measured 942 ms, the
  single largest item of the whole startup, and with radio as the
  source there is a network request behind it. The screen stayed dark
  for most of a second for something you cannot see. The music start
  now runs alongside: the music begins at the same moment as before,
  the menu just arrives sooner (build 291).
- **Startup no longer waits for leftover music processes either.** A
  leftover `mpg123` is killed at startup — and we waited up to 1.1
  seconds for it before anything was on screen. Leftover processes
  happen precisely after a restart of the frontend, i.e. in the most
  common case. The wait now happens right before our own music start,
  without holding up anything else. The protection against doubled
  music is unchanged (build 291).
- **The startup report in the benchmark now says where the time goes.**
  There were 220 lines between two marks without a single one in
  between — so one item of 820 ms carried time that was not its own.
  Four new marks (watchers, console, first picture, music player)
  split it up. Fixes nothing, but shows what to tackle next
  (build 291).
- **Fixed: no keystroke reached `update_all` (or any script with a
  menu).** The menu was visible, the keys had no effect — exactly the
  symptom the manual had in v4.9: a login process reads along on tty1
  and eats the keys. Scripts now get the same console of their own
  that the manual gets. Anyone who has trouble with it can go back to
  tty1 with `/media/fat/frontend/anleitung_tty1` — the switch covers
  both (build 290).
- **Manuals are now looked for in every folder a system has, not just
  one.** The Mega Drive is called `Genesis` internally, but its ROM
  folder is `MegaDrive` — anyone keeping their manuals in
  `docs/megadrive/` got none. All of a system's names are now searched
  (they are already in the system table), case-insensitively; the
  folder named after the internal key keeps priority. Affects 30
  systems (build 289).
- **Fixed: after a manual had been opened, the console stayed on
  tty3.** The kernel explicitly refuses a console switch when the
  console in front is **both** in graphics mode and on automatic
  switching — which is exactly what happened: graphics mode for the
  viewer was reset through our own file handle, and that had been hung
  up along with the viewer (`Errno 5`). The console is now **opened
  afresh** after closing and *both* states are reset there — text mode
  and switching behaviour — and only then the switch happens, over two
  different routes (builds 286–288). The viewer (jfbview) takes over console switching, and until
  that mode is reset the kernel asks a long-dead process for
  permission before every switch — and gets none. Resetting it does
  not work through our own file handle, though: it was the viewer's
  controlling terminal and was hung up along with it (`Errno 5`). The
  console is now **opened afresh** after closing, the mode reset
  there, and only then the switch happens — over two different routes
  in case one is refused (build 286/287). From the very first moment — not only on exit, and not
  because of MiSTer. The viewer (jfbview) takes over console
  switching, and the kernel only releases that mode when the *last*
  file handle on the console is closed — and we still held it, so the
  kernel was asking a long-dead process for permission. The mode is
  now reset, then the handle closed, **then** the switch happens
  (build 286).
- **The manual's console is now released immediately.** The log showed
  that the switch back to tty1 on exit is **refused** — right after
  MiSTer reloads its menu core. No further attempt can beat a refusal,
  so the opportunity is removed instead: the console is released as
  soon as the manual is closed, and on exit **before** handing over to
  MiSTer. A console that does not exist cannot be brought to the front
  (build 285).
- **The function list now names the functions themselves, not just
  the switches.** A menu entry is not the same as a feature: "Stream
  overlay: on" does not say what the overlay is. Added: all 23
  features in the words they are described with in the source, the
  internals listed separately, and a section of its own for the **OBS
  overlay** including its port and all ten addresses — read from the
  source, not copied. Now 10 pages (build 284).
- **New: a complete list of every function and setting** —
  `docs/FUNKTIONSLISTE.md` and `docs/Dragend_Funktionsliste.pdf` (8
  pages, German). It is **generated, not written**: the system menu
  comes from exactly the code that builds the entries at runtime, and
  keys, switch files and command-line options are read from the
  source. A cross-check in both directions makes sure no entry is
  missing and none is listed that does not exist — and it runs as part
  of the test suite, so the list cannot go stale silently (build 283).
- **The console is now restored as the very last step on exit.** The
  new balance line showed that tty3 was still in front at the *end* of
  the exit path — even though it is restored at the top of it. In
  between sit the framebuffer close, the F12 and the shutdown of the
  background processes. The console switch is now the last action, and
  the manual's console is released afterwards (build 282).
- **The exit path now says what it leaves behind.** One
  `EXIT-BILANZ` line in the log names the active console, tty1's mode,
  whether a grab is still held on the input devices, whether the
  prewarmer has ended and whether the framebuffer is closed — plus how
  to read it. Background: MiSTer sometimes not starting scripts after
  the frontend quits had one cause in build 278, but not only that one
  (build 281).
- **Fixed: after build 278 the manual could no longer be closed.** The
  new route back to tty1 used `VT_WAITACTIVE` — a call that waits
  *indefinitely* until the console is in front. If the owner of the old
  console refuses the switch, and a program in graphics mode may do
  exactly that, it never returns: the frontend stalled in the middle of
  cleaning up. The wait is now done by hand, with a hard limit of one
  second (build 280).
- **The login greeting can no longer write into the picture.** Until
  now every countermeasure was a request to the text console: don't
  blank, don't blink, don't show a cursor — plus a reader afterwards
  that checked whether it had complied. tty1 is now in graphics mode
  while the frontend owns the screen, and there the text console draws
  nothing at all. The manual viewer has done exactly this since v4.9 —
  it was simply never done for our own screen. Handing the console to
  a script turns it off (a script has to be visible) and back on
  afterwards; it is restored in three places, and there is a switch
  (`/media/fat/frontend/textkonsole_grafik_aus`) in case the screen
  stays black (build 279).
- **Fixed: MiSTer would not start any scripts after the frontend
  quit.** After a game manual had been opened, the manual's console
  (tty3) stayed in front instead of switching back to tty1 — and
  MiSTer's scripts run on tty1. They did start, but nobody could see or
  operate them; from the outside it looked like "nothing happens any
  more", and only a cold boot helped. The switch back now checks
  whether it took effect, takes a second route if not — and the exit
  path restores the console in any case (build 278).
- **Fixed: the list kept scrolling on its own after the key was
  released.** A bug from build 276 — there, a due step was let through
  as soon as *one* event had been read, and each round reads only one
  per device. A held key delivers bundles, though, and the release sits
  at the back of one. The queue is now drained completely before the
  repeat is served (build 277).
- **Scrolling with a key held down: cause found.** If a step took longer
  than 150 ms, the gap to the next one counted as a *standstill* — and
  then the reloader, the warm-up, the marquee and the pulse all ran
  between two steps. That made the next step later still, widening the
  gap, and the thing fed itself. Measured: 291 ms per step on average
  (worst 1157 ms), and the visible part was the sysart lagging behind
  when left/right was held. While a key is physically held there is now
  no standstill (build 276).
- **The startup breakdown did the arithmetic wrong.** Build 275 treated
  "davon …" as a sub-item contained in the line above; it isn't — every
  mark is its own slice of time. Two real findings fell out of that: 815
  ms sat under the wrong name (two marks were in the wrong order), and
  the music start had no mark at all (build 276).
- **The bench now says where the three seconds of startup go.**
  Section A reported a single number ("start until categories ready
  2998 ms"), and that cannot answer "can the start be made faster?".
  The breakdown had existed for a long time — fifteen intermediate
  marks sit along the startup path since v3.x — but it only went to the
  log, never to the report. Now it is in the report, with percentages,
  indented sub-items and a cross-check that says so when a mark is
  missing (build 275).

---

## v4.9 — game manuals in the frontend, multi-disc games, and scrolling by numbers

Nineteen entries since v4.8 (counted), builds 256 to 274. What you
actually notice, in six lines:

- **The manual for a game, straight from the list.** If a PDF or text
  manual sits under `/media/fat/docs`, the context menu offers **Show
  manual** — read with MiSTer's own viewer, on a **console of its own**,
  with the **pad** (L/R pages) and a way out that works even when the
  viewer no longer does.
- **Multi-disc games appear as one entry in the list** — "Disc 1, 2, 3"
  becomes one game, and on launch the frontend asks which part you
  want.
- **The OBS overlay gets quieter:** the **running game's cover** next to
  the achievement wall, an **empty card disappears entirely** instead of
  sitting there as a blob, and every field can be switched off on its
  own.
- **Scrolling, by numbers rather than by feel:** a card's shape is
  computed **once** instead of every step, the **housekeeping** is out
  of the drawing path, and the category rebuild (measured at 1.6 to 5
  seconds!) now waits for quiet.
- **The ROM watch:** new ROMs get noticed while the frontend runs,
  without anything being re-read on its own.
- **The demo (`--demo`) now shows the real screens**, for four minutes —
  and a **key legend** sits in the bottom right.

**What was learned about measuring along the way**, because it shaped
this release: a number without a direction costs a coin flip (build
270), a measuring point that finds nothing today is not wasted (273),
and a bench running against a busy MiSTer measures something else than
one that has the machine to itself (272). Three of my own claims about
the new kernel died of that.


**Fixed: 1.6 seconds of standstill in the middle of scrolling — the category rebuild.**

- **The line from build 273 delivered**, straight from the device:

  ```
  HAUSARBEIT: 1630 ms - ra_kategorien=1627, mount=3 (6 x skipped because a key was held)
  ```

  **1627 of 1630 milliseconds are the category rebuild** — not the network query, not the clock, not the drive scan. The rebuild walks 31,000 games in 25 categories, and it ran **inside the drawing path**: exactly when someone is waiting for the next frame.
- **Why it runs at all:** the RA data arrives in the background, after which the categories ("RA achievement hunter") no longer match — so they are rebuilt. That is right; only the moment was wrong.
- **It now demands quiet:** only after **one second** without a key press. Nobody notices the categories being right a second later; everybody notices the picture standing still for 1.6 seconds. The same line as the prewarmer since build 73 ("as soon as input resumes it drops its list instantly").
- **Nothing is lost:** the flag stays set until the rebuild has actually run — guaranteed at the next quiet moment. And inside a category (page 1) there is still no rebuild, as before.

**Fixed: scrolling stuttered while a key was HELD — and it was not the drawing.**

- **Asked:** "pressing up or down quickly in sequence, scrolling is fine. But if I hold it down, it scrolls really laggy and stuttering. Why is that?"
- **The answer was in two lines of your log:**

  ```
  RUCKLER: 1646 ms busy (stream=1 haus=1572 zeichnen=71 rest=3)
  LATENZ-JE-AKTION: down/S0 133x Mittel 166 (max 2889)
  ```

  **1572 of 1646 milliseconds in the "housekeeping"** — against 71 ms of drawing. On average 166 ms per step instead of the 40-odd a step costs.
- **And that explains why only when holding:** the housekeeping (applying RA data, retrying the network query, syncing the clock, rebuilding categories, looking for late-mounted drives) runs **before every frame**. Pressing individually, it falls into the pause between two presses and nobody waits for it. Holding the key, it sits between every two steps.
- **It is now skipped while a key is held** — with a **two second** ceiling, so it is postponed, not abolished. All five tasks check their own clock anyway; a few hundred milliseconds later is a problem for none of them.
- **The music title's marquee keeps running** — it is the only visible part of the housekeeping, and a title frozen while scrolling would be a new fault in place of the old one.
- **And each of the five items is now measured separately:** if a round cost more than 80 ms, it writes its breakdown to the log (`HAUSARBEIT: 1572 ms - mount=1500, uhr=60 …`). "haus=1572" did not say **which** of the five — and those are four very different suspects. **I need that line next time**, then the expensive task itself gets made cheaper.


**`--bench` takes the screen first — and says whom it measured against.**

- **Reported:** "when I quit the frontend and then start the bench from PowerShell, the picture stays in the OSD menu. On the old kernel I always saw the bench running."
- **The reason had been in our own code since builds 184/185:** a single F9 does not *stick* on kernel 6.18. What makes it stick are the follow-ups in the **main loop** — which the bench never reaches, since it runs right after startup and exits afterwards.
- **And that is not cosmetic, it is a measurement error.** When MiSTer draws its own menu it runs at **90–100 % load**; when our picture is on top it sleeps at **1–2 %**. On a device with **two** cores that is the difference between having the machine and having half of it. That difference may well be part of the 15 % between the old-kernel and new-kernel reports — on 5.15 the first F9 stuck, on 6.18 it did not.
- **The bench now takes the screen first** (with the same function the boot animation uses, no second path) — so you can watch it again — **and measures MiSTer's load**. The report header then states plainly "MiSTer sleeps (1 %)" or "MiSTer BUSY (98 %) — every number below was measured against that and is not comparable to a quiet run".
- If taking the screen fails, the bench runs anyway: a measurement that does not happen because of the screen would be worse than an invisible one. Bench number 10 → **11**.


**Faster scrolling: a card's shape is computed only once.**

- **The measurement from build 270 set the direction**, and it was unambiguous: of the 13.04 ms `karte_mit_schatten` costs in the list view, **5.83 ms are inside the C filler and 7.21 ms before it, in Python**. Those 7.2 ms are the loops over the corner rows — at radius 96 some 300 iterations per card, and **twice** (shadow and card) —, the bundling, and building the tuple for C.
- **That shape does not depend on the position.** It depends on width, height, radius, offset and the skipped span — and while scrolling those never change. What is remembered now is the bundled strip list **relative to the top-left corner**; the caller adds its position (a list comprehension over some 50 tuples instead of 300 loop iterations).
- **Counted what it saves:** twenty cards now cost **two** shape builds instead of forty.
- **Proven bit-exact, not reasoned** (`tools/test_form_cache.py`): 44 shapes × 3 variants, each drawn twice — once with the cache, once without — and compared byte for byte, **with and without C**. Explicitly including all four screen edges, cards hanging half off-screen, radius 0 and 1, and the same shape at **different** positions (the real trap: if the position were remembered too, the second card would draw at the first one's place).
- **1.30× on the development machine** (0.279 → 0.215 ms per card). The Python share is small there; on the device it is 55 % of the time, so it should be worth considerably more — and **the next `--bench` says exactly that**: the "before that, in Python" line from build 270 is the number that has to drop.
- **A switch is not needed but exists:** setting `self._formcache` to `None` computes as before — that is how the test compares both paths.


**On the measuring tool: the largest unnamed item gets a direction.**

- **Nothing you notice while playing** — but the precondition for the next change making something faster rather than merely different.
- **The situation:** `karte_mit_schatten` costs 12.15 ms in the list view (old kernel) resp. 12.55 ms (new one); the cost model explains **3.64 ms** of that. About **8.5 ms are unnamed, in every scroll step, on both kernels** — unchanged since the report of 4 Oct.
- **"Unexplained" does not say WHERE**, and the two possibilities call for **opposite** remedies: if the time is in the Python preparation (the loop over the corner rows, the bundling, building the tuple), only preparing less helps; if it is inside the C call with several hundred one-row strips, merging helps. A number that leaves both open cannot be used.
- **`--bench` now splits it:** time **inside the C filler**, number of rectangles, **per rectangle**, and "before that, in Python" as the **difference** to the measured total — no second measuring point, hence no second path to the same value.
- It is measured where it happens: the C filler was **already hooked** for rows and points, it now also takes time and count.
- **To be honest about it:** the hook costs two clock reads per C call. At three calls per step that is nothing; at three hundred it would *be* the measurement — which is why the number of calls is printed right next to it. Bench number 9 → **10**.


**Faster: paging in a manual no longer costs a tenth of a second.**

- **Reported:** "L and R do work, but everything is very slow on the new kernel" — then the decisive addition: **"I just tested with the keyboard, it runs better there."**
- **That is the measurement that settles it.** The keyboard goes *straight* to the viewer, the pad goes through our path. If the keyboard is fast and the pad is not, then it is neither the viewer nor the kernel — **it is us.**
- **And it is countable, not estimated:** an injected key was held twice for 0.05 s (after press and after release), i.e. **0.1 s per page turn**, plus up to 0.05 s before our look at the pad even came round.
- **The 0.05 s are right for F9 and stay there:** MiSTer's Main has to see that key in its *own* polling — that was the hunt of builds 146–152. A key that goes to a Linux program does not need it; the kernel reads the event immediately.
- **Now: 4 ms per direction instead of 50.** That saves **92 ms per page**, plus the look at the pad every 20 ms instead of every 50. Verified **by counting**, not with a stopwatch — the harness freezes the clock, and a timing test on a stopped clock proves the opposite of what it claims.
- **What remains:** the viewer itself rasterizes a scanned page at 1920×1080, and that is a measured 14–17 % more expensive on the new kernel. This does not change that.


**Fixed, third attempt — this time with numbers from the device: the manual gets its own console, and the pad gets our own hand.**

- **Reported:** "runs a little better … but when I scroll through the manual it stops responding after a few seconds, looks frozen, crashed … I can only page with the joypad after pressing the space bar on the keyboard once."
- **The numbers refute my cause from build 267.** `free -m`: 492 MB total, 272 used, **208 available**. `dmesg`: last entry at second 174. So **no** OOM killer, **no** driver event — it was not a memory shortage. (`--cache_size=1` stays in anyway: the program's own help recommends it and it costs nothing.)
- **What is really going on:** a login process sits on `/dev/tty1`. That it sits there has been established since build 150 — "every injected F9 wakes the login process". Build 266 made it *invisible*, but not silent: it **keeps reading from the same console as the viewer**. Two readers share the keystrokes; who gets which is chance. That is exactly what the report looks like — after a few seconds (when the greeting arrives) keys stop arriving and the picture stands still, because the viewer has not crashed, it is waiting.
- **The manual now gets its own virtual console** (`tty3`), where no login process sits — the same solution every window server uses. Switched before the injected F9, switched back in every case, and if any of it fails everything runs on `tty1` as before. Escape hatch: create `/media/fat/frontend/anleitung_tty1`.
- **And the pad belongs to us now.** MiSTer's own documentation for the viewer shows the pad is not read there at all: MiSTer translates the buttons into **keys** ("btn1 - enter", "btn2 - escape", "L - pageup", "R - pagedn"). When MiSTer switches that on is not ours to decide — *that* is the space bar in your report. So the frontend does it itself: pad grabbed, keys injected. **L/R or left/right pages, up/down scrolls, A pages forward, Tab shows the table of contents.** The keyboard stays free and works directly, as always.
- **The most important part is the way out:** **B** (or Esc) sends Escape to the viewer — if it does not react, **we** end it after three seconds, a second press immediately. Nobody has to restart the device to get out of a manual any more.
- **To be honest about it:** that the login process takes the keys away is well founded, but not measured. The way out works regardless — which is exactly why it is there.


**Fixed: while paging, the viewer stopped after a few pages — and took the frontend with it.**

- **Reported:** "when I page through a manual, the frontend hangs after a few pages, no input responds any more."
- **The log was unambiguous:** the last line is the viewer starting, then **nothing** — no return code, no error. So the frontend had not crashed, it was **waiting without end**: the call only returns when the program is finished.
- **"After a few pages" is the decisive hint.** The only thing that *grows* with each page is the viewer's page cache. Jfbview's own help says: *"Cache at most N pages. If you have an older machine with limited RAM, or if you are loading huge documents … you might want to set this to a smaller number."* A DE10-Nano with 1 GB and scanned manuals at 1920×1080 is exactly that machine. The viewer now gets **`--cache_size=1`**.
- **Plus a safety net, independent of the cause:** the frontend waits at most **15 minutes**, then terminates the viewer — politely first, firmly after — and rebuilds the page. For **scripts** the limit deliberately does not apply; they are supposed to run to the end.
- **To be honest about it:** that memory *is* the cause has not been measured yet. The setting is right regardless, and the limit is right anyway.


**Fixed, second attempt: the login greeting arrived IN THE MIDDLE of reading.**

- **Reported with Builds 264 and 265 already installed:** "after a few seconds, while I am looking at the manual, the login prompt appears."
- **That proves my fix from 264 was at the wrong end.** It cleans up *after* the viewer has finished — but here the greeting appears *while* reading. Cleaning up could never catch it.
- **What actually happens:** the injected F9 wakes the login process (known since Build 150). It writes to `/dev/tty1`, and the text console paints it into **the same framebuffer** the viewer draws its PDF into. Wiping is no help — you would wipe the PDF with it.
- **Now the console stays silent while you read:** it is put into **graphics mode**, the same mechanism X11 has always used. The kernel then paints no text into the framebuffer at all; the greeting lands in the text buffer and stays invisible. The viewer writes straight into the framebuffer and notices nothing.
- **Only for image programs, not for scripts** — a script is *supposed* to show its output; in graphics mode the screen would be black.
- **It always goes back**, even if the viewer crashes: a console stuck in graphics mode would be worse than the problem. Escape hatch if it causes trouble on some device: create `/media/fat/frontend/anleitung_textmodus`.


**In the OBS overlay: an empty card now disappears entirely — plus two more switches.**

- **Your wish:** "if I want to see nothing in the overlay, no box should be shown either."
- **Exactly that.** When nothing in the card is visible any more, it goes away including border, shadow and accent edge. A box without content is a smudge without a statement.
- **The decision is made on what is REALLY visible**, not on how the switches stand: a field can be empty because the game has no such data (no cover, no genre, no playtime). Only that way is the answer right with half-set switches too.
- **Two new switches:** the **heading** can be turned off, and the **year** has its own now — it used to hang off the genre, so anyone who only wanted the year was out of luck.
- **The manual answers immediately.** "Opening manual …" is on screen before the viewer loads. It cannot be faster — after the injected F9 the frontend deliberately waits 0.4 seconds, and the viewer then has to open the PDF. What was missing was not speed but an answer.


**Fixed: the login greeting stayed on screen after reading a manual.**

- **Reported:** "when I open a manual I sometimes get stuck at the login prompt" — what helped was **F10**, that is, a full rebuild.
- **The log decided the case, against two obvious guesses:** the viewer exited cleanly (return code 0), the frontend came back, **drew** (`draw_page_items: 59 ms`) and accepted the next key presses. It had neither crashed nor blocked — the greeting was simply in the picture and stayed there.
- **Why the existing follow-up missed it:** it compares the **top 40 pixel rows**. After a console program the cursor is no longer at the top left; the greeting lands somewhere in the middle — and nobody looks there. That narrow check has been deliberate since Build 157, otherwise the flicker from Build 151 returns.
- **Now the console is wiped without looking after a console program.** The trade-off is different there: we *know* a foreign program was just on the console. Looking would mean replacing a certain answer with an incomplete measurement. The price is one rebuild after reading — nobody sees that as flicker.
- **And a little later than usual** (2.5 instead of 1.2 seconds): a script ends in a shell that keeps running; a viewer hands the console back, and only *then* does the login process speak up.
- **For every other case the old check is unchanged** — with the F9 at startup and the user's own F9 it is not established that anyone wrote at all.


**The game's manual — straight from the list.**

- **Your wish:** "while scrolling through the games in the frontend, being able to look at the manual with one key press."
- **Now in the context menu** (X on the pad): *Show manual* at the very top — but **only when there really is one** for that game and the viewer is installed. An entry that does nothing for nine games out of ten would be worse than none.
- **We ship no PDF viewer of our own.** It is displayed with the program MiSTer's own Help function uses (`/media/fat/linux/pdfviewer`, a jfbview; `glow` for text and Markdown). Both draw into the same Linux framebuffer we do, and both come with `update_all`.
- **Checked on the device before building**, which prevented three mistakes: that the viewer is there, that it copes with the kernel — and that the manuals live **in a subfolder** (`/media/fat/docs/SMS/SMS Manuals/…`) rather than in the core folder itself. A flat lookup would have said "no manual" for every game.
- **The Artwork folder is skipped** while searching — thousands of images, no manuals. The search runs once per system and is then remembered; after a rescan it runs again.
- **The name need not match exactly:** "Ace of Aces.pdf" is found for "Ace of Aces (Europe).sms", with the same fuzzy comparison as the covers.
- **Nothing is written into `/media/fat/docs`** — that folder is not ours.
- **Over the running game it cannot work.** While a core runs the picture comes from the FPGA and our framebuffer is not on screen; F12 → Help remains for that. The picture vanishing after one second during the trial run was our own frontend — exactly what the new path prevents by handing the screen over and taking it back.


**The guided tour now shows the real screens — four minutes.**

- **Your wish:** "scroll through the frontend once, show the views and every feature once — not just faded in as text."
- **That was exactly what was missing.** Random pick, trophy room, milestones, top 10, year review, diary, help, CRT test pattern, context menu and search used to appear only as a **word on a title card**. Now they actually run: ten more stations, 23 in four minutes.
- **The obstacle was that these screens are waiting loops** — they draw and wait for a human. Instead of cutting twelve proven screens open, the tour puts a **hand on the pad**: an input object that supplies the keys a presenter would press. **Not one line of those screens changed** — they do not even know they are being demonstrated.
- **Any key still aborts.** The real input is read all the way through; that promise must not stop precisely where a scripted hand is on the pad.
- **Search types itself**, letter by letter, with the on-screen picker.
- **Deliberately not included:** the RA showcase. It fetches its data live from retroachievements.org on every call — in a tour that is waiting at best and an empty screen at worst. RetroAchievements appears where the data is already on the card instead: trophy room and milestones.


**Added: covers from "Recently played", "Continue playing", Random pick, RA hunter and Collections too.**

- **The reported case:** "from the categories it works great now, but when I start games from Recently played, Continue playing, Random pick, RA hunter, Collections, no covers are shown."
- **A second cause, not the same one.** Build 260 was the cover *lookup* (the server could not find the file). This one is about the server never being told **which system** to look in: these five categories mix systems and have no system key of their own — and that is exactly the one the overlay reported, so an empty one.
- **The key now comes from the entry**, which carries it anyway. It uses `_item_syskey()`, the **same** function the frontend's own drawing path uses to find the cover of a mixed entry — no second rule, the same lesson as in Build 260.
- **Genre, year and RA progress come back with it**; they were missing there for the same reason.
- **Counter-checked:** the new test is red against the shipped v4.8 and reports exactly the empty field there.


**Fixed: covers in the OBS overlay were gone unless they were named `.art`.**

- **The reported case:** "the cover is not shown, whatever ROM I start" — grid there, frame there, image empty. Your own guess was the right one: *"or is it because we moved all the covers away from .art to PNG and JPG in the C module?"*
- **That was exactly it.** The stream server had a **second, re-built cover lookup**, and it only knew `.art`. The frontend has long read JPEG and PNG too (plus `gamelist.xml` and the external database). Anyone who had switched got `no art` — no large cover and, since Build 259, an empty frame beside the achievement wall. **The bug is older than Build 259; the wall only made it visible.**
- **The server now asks the same place the frontend asks.** There is no second lookup any more — being a second one is precisely why it drifted.
- **JPEG and PNG go out unchanged.** The browser handles both; decoding them and re-packing as PNG would be work for nothing, and noticeable work on the DE10-Nano. Only our `.art` is converted.
- **Counter-checked, and that is what makes the probe worth anything:** the same test runs against the shipped v4.8 and is red there — JPEG and PNG come back as 404, `.art` as an image. Exactly your symptom.


**Multi-disc games take one line in the list.**

- "Final Fantasy VII (Disc 1)", "(Disc 2)", "(Disc 3)" are now **one line: "Final Fantasy VII"**. On launch the frontend asks **"Which disc?"** — the same chooser as the core question, and it comes first.
- **Only what belongs together is bundled:** at least two parts, the same folder, the same remaining name. "Game (USA) (Disc 1)" and "Game (Europe) (Disc 1)" stay two entries — those are two versions, not two discs. And a lone "Game (Disc 1)" keeps its name, because the label decides which cover is found.
- **The order is right beyond nine, too:** disc 2 comes before disc 10.
- **No `.m3u` playlists — because MiSTer does not support them.** An MGL always points at exactly one file; in the MiSTer forum a core developer calls an m3u implementation "fairly awkward given how things work now". Bundling and asking at launch is therefore not the second-best way but the only one.
- **A side effect that is a gain:** a folder holding only the discs of *one* game (the rule on PSX) contains one game after bundling — and **now dissolves as well**. Instead of a folder you have to step into, the game stands in the list with its cover. Exactly the case Build 156 came from. Folders with two *different* games stay folders.
- **Mid-game swapping is still the core's job** through MiSTer's own OSD; no frontend can change that.
- Switchable under *Maintenance → Bundle multi-disc games* (on by default). The setting is part of the game list's fingerprint, so it takes effect at the next read.

**In the OBS overlay: the running game's cover next to the achievement wall.**

- New in the backend: **wall cover** with the choice *off / top / bottom / left / right*. It is the same image the game list shows, placed on that side of the tile wall.
- **It does not blink.** The achievement poll runs every 25 seconds and redraws the wall each time — but the image is only reloaded when its **address** has changed, that is, on a game change.
- It is stored like every overlay setting in `stream_config.json`, so it survives a restart.


**The ROM watch: new ROMs are noticed while the frontend runs.**

- **The problem:** you add a ROM over WinSCP or MiSTer Companion — and the frontend notices nothing until you re-read the whole game list.
- **Now it says so.** In its idle moment it looks every 20 seconds; if something changed, the system menu offers “Rescan only what changed (SNES)” — exactly the entry the storage watch already uses. **There is deliberately no second way to re-read.**
- **It never re-reads on its own.** With a large collection that takes minutes, in the middle of scrolling it would be a visible stall — and it is your decision.
- **What it costs is counted, not estimated:** *one* `getmtime()` per system, so 34 calls with 34 systems, every 20 seconds and only while idle. The test pins that ceiling down — against a mistake this project has already made: v1.32 built the same fingerprint **recursively** and had to be rolled back, because every *start* took minutes as a result.
- **So it only sees the top level** — plus the folder you are looking at. That one costs exactly one more call and is where you actually expect a change. A ROM landing in a subfolder you do not have open is noticed when you open it.
- Switchable under *Maintenance → Watch for ROM changes*.

**The button legend, bottom right.**

- Next to the network symbol and the clock you now get **"A:Open  B:Back  X:Menu  Y:Music"**. Switchable in the system menu, on by default.
- **HDMI only** — on a CRT the line is 320 pixels wide and the clock and symbol take their share. What is checked is not the display mode but the **space actually free**: a fixed HDMI test would be wrong again at half menu resolution.
- **It yields to any message.** When a status message is shown at the bottom the legend goes away and comes back on its own — two texts on top of each other are two unreadable texts.
- **And it is not in the game list**, useful as it would be there: that line already carries the song-title marquee *and* the status messages, and those two have collided before (the marquee overwrote an achievement message up to twelve times a second). A third writer on the same line would be the same mistake again.

**One button that shows what is possible — and four small things about
the list.**

- **The context menu**: **F1** on the keyboard, **X** on the pad.
  Favourite, completed, hide, search, filter, jump to letter, switch
  view, random game, random favourite. **None of it is new** — it was
  just spread across F6, F7, F8, F10, F11, Tab and four Select
  combinations. With a pad in your hand and no manual read, you found
  almost none of it.
- **Why those two keys:** in a *game* both have long done the same
  thing — back to the frontend — and *inside* the frontend both did
  nothing. So the rule fits in one sentence: **in a game, back to the
  frontend; in the frontend, the menu.** Your way out of a running game
  is unchanged, and the test checks exactly that.
- **What it shows depends on what is highlighted.** A folder gets no
  "Mark as favourite", the main page gets no filter, and without
  favourites there is no "Random favourite". A menu that shows half its
  lines only to grey them out is one disappointment per line.
- **Hide entries**: single games, whole folders, and on the main page a
  whole category. **Nothing on the card is touched** — one file appears,
  and an overview in the system menu brings it all back. For categories
  it writes into the *same* setting as "Arrange the home page", not a
  second one.
- **Scroll speed as a number** (0.5x to 2x). The value is a **factor**
  on what is measured, not a fixed number of steps: slower always works,
  **faster only up to what your device can really draw**. That is not
  caution but the lesson of Build 93 — asking for more repeats than the
  picture can deliver does not make the list faster, the surplus piles
  up and it keeps running after you let go.
- **Folders before or after the games**, **favourites first**, and the
  **game count on folders** ("Hacks [412]", counted through every
  subfolder). The count is list view only — in the grid there is only
  *one* name under the picture anyway.
- The ideas for this round came from a look at **Degauss**. The code did
  not: that project is under a non-free licence, and nothing is copied
  here.

And a lesson that is now the same for the sixth time: **three checks in
this build found in a comment what they were looking for in the code.**
One counted a fresh comment as a fourth core resolution, one tripped
over the very explanation of why *no* game is launched there, and one
hung on a spelling rather than on the promise. `nur_code()` has existed
for this since Build 211 — the note is now there too.

---

## v4.8 — the main page in your order, RetroAchievements in the stream, and a lot of measured speed

The longest gap between two releases in this project — over seventy
entries sit below this one. What you actually notice, in six lines:

- **The main page is yours.** You decide the order and the visibility of
  the categories, filters may carry a **name of your own**, and "System"
  always stays, last.
- **Scrolling is noticeably smoother**, and not by guesswork: a fifth of
  the bytes onto the screen, areas, frames, text and covers moved to C,
  peak memory during a rescan down from 55 to 24 MB. Every number
  measured on the device.
- **The stream overlay grew up:** the **achievement popup** is a moment
  rather than a notification (queue, counting points, a corner of its
  own), and beside it stands the **achievement wall** — every
  achievement of the running game as a grid, and the tile you just
  unlocked flashes.
- **MiSTer is used, not reimplemented:** its own favourites, its `.pf`
  fonts, its shadow masks, `update_all` from the menu, the core report
  "what's new", NFC tags via Zaparoo.
- **Visible polish:** your own background images, portrait mode (TATE),
  a theme editor, the draw with sound, `--demo` as a guided tour and
  `--show` as a report on the TV.
- **And the screen watchdog** pulls the picture back when MiSTer
  rebuilds the framebuffer under kernel 6.18.

Two lines of self-criticism, because they belong here: my own
**measuring tool** lied twice in this series (Build 193 and again 251)
and sent me to the wrong place each time; one scrolling diagnosis cost
four theories before the data showed it had been the cover all along.
And several of these builds fixed bugs I had introduced myself — almost
always because I measured on the development machine instead of the
MiSTer. Both are spelled out below: a tool that looks plausible and is
wrong is worse than none.

**MiSTer's own favourites, `update_all` from the menu, and an eye on
storage.**

- **MiSTer favourites**: whatever you marked as a favourite in the MiSTer
  OSD now sits **inside your favourites category** — one list, two sources.
  Yours first, MiSTer's after, duplicates only once. The entries behave like
  any other game: box art, description, play time, RetroAchievements, all of
  it works. Nothing is written into your own favourites file: remove a
  favourite in the MiSTer OSD and it is gone here too.
- **Run `update_all`**: a menu entry next to the core selection, with the
  last run in its label ("23 days ago"). It launches the existing script —
  nothing is reimplemented. There is deliberately *no* network check for
  "are updates available": that would mean rebuilding the MiSTer
  downloader's databases, a second source of truth for the most important
  files on the card.
- **Storage watch**: plug in a USB stick while the frontend runs and it
  says so. It does **not** rescan on its own — that takes minutes with
  30,000 games and stays your decision.

Two things I had to correct about my own claims while looking: the core
management from Build 174 is fully wired after all, and the **core browser
has existed all along** — System menu → *Cores*, where you pick the core
version per system with left/right, including a warning when the chosen
file was deleted by `update_all`. I checked both before building, which is
exactly why nothing here was built twice.

**Fast scrolling works again — and a number that was missing.**

- **Tile view**: "fast scrolling" had had no effect in the tile view since
  the large tiles arrived (v4.7). The cause was a single limit: a copy was
  allowed to skip the wait for the display refresh up to a quarter of the
  screen height — but a band of large tiles is a good third. The limit is
  now 40 %, measured across all eight resolutions; a full page redraw
  (84 %) still waits, because that is where the visible tear appears. With
  the switch off nothing changes: everything still waits, as before.
  The **gallery** copies the whole screen on every step and therefore still
  waits — that is its own piece of work, not a number.
- **Stutter line**: `flip=` was two things in one number, copying *and*
  waiting. It now says "davon vsync=" beside it. That mix-up sent me to the
  wrong place twice; from now on the line says which it was.
- **Bench**: new section H, the transfer matrix — what a copy into the
  framebuffer costs per size and per call, and what follows for merging
  adjacent bands. On a PC it says "not measurable" rather than inventing a
  number.

**Scrolling: a fifth of the bytes onto the screen.**

- **Rectangles instead of bands.** Until now every partial copy spanned the
  *full width*, even when only two tiles had changed — `flip_rows()` knows
  nothing about columns. Measured at 1080p per scroll step:

  | | before | now |
  |---|---|---|
  | Tile view left/right | 3.74 MB | **1.19 MB** |
  | Tile view up/down | 6.50 MB | **1.19 MB** |
  | Gallery | 7.91 MB (full screen!) | **3.71 MB** |

  The **gallery** had been copying the entire screen on every step since
  v4.2, even though it only redraws the cover, the text and two strip tiles.
  That is why "fast scrolling" never did anything there. It still waits for
  the display refresh — 3.71 MB is 47 % of the screen, and a tear across
  cover and text would be visible. The tile view, at 15 %, may skip it.
- The copying runs in C (the same function that has restored the background
  since v4.6); without `libdragend` a Python path writes bit-identical
  output. Should short rows turn out to cost more per byte on your card,
  `touch /media/fat/frontend/rechteck_flip_aus` is enough — no update. The
  number for that comes from the new **bench section I**.
  *Measured on the DE10-Nano: short rows cost only 1.2x as much in C, and a
  scroll step 3.46 instead of 18.55 ms — a factor of 5.4.*

**Clearing the background in C — the forgotten half of v4.6.**

- Before drawing, the background is restored row by row. For the box-art
  column that has run in C since v4.6; for **everything else** it still ran
  in Python — and that is exactly what happens on every scroll step: 815
  rows in the tile view, 1541 in the gallery. Both now go through the same
  C function. On the device a short row costs 2.6x as much in Python as in C
  (measured, bench section I), and clearing is close to a third of a step.
- **Bench section J** is new and says what a step *consists of*: restore,
  blit, flip and the remainder, per step, with call and row counts. Until
  now the bench only said what a step costs, not where the time goes.
- **Correction to section E**: it compared scroll blitting on the main page
  against the *full* page rebuild (83 ms). But scrolling runs the fast path,
  which stood in the same report at 60 ms. The saving was overstated by
  23 ms. E now measures the fast path itself.

**The gallery no longer waits for the display refresh.**

- The text column on the right was cleared over its **entire height** on
  every step — 1268x495 pixels, 2.39 of the 3.71 MB a step copies. That
  space was being made for the description, which while scrolling has
  deliberately not been drawn since v4.6. Now only the height that actually
  held text on the previous step is cleared: **1.74 instead of 3.71 MB**.
- A gallery step is therefore 22 % of the screen instead of 47 % — below the
  limit above which the display refresh is waited for. With "fast scrolling"
  on that saves another **12-16 ms per step** on the device. The limit itself
  is unchanged: a tear across cover and text would be visible, so the area
  was made smaller rather than the rule weaker.
- **Two bench defects fixed**, both in sections I wrote myself: section E
  died with an `IndexError` (it drew whichever page the previous section had
  left set) and its verdict was lost; section J measured the same thing three
  times on the game list because it did not select a category. And J now
  breaks the "rest" down: text, cards, description, housekeeping.

**The list view now copies only what changed, too.**

- A navigation step in the list changes two text rows on the left and the box
  art column on the right. Because a partial copy only knew about *rows*, it
  spanned everything in between — **86 % of the screen for two rows and one
  column** at 1080p. Both areas now go to the screen as rectangles:

  | | before | now |
  |---|---|---|
  | Game list, one step | 6.83 MB | **3.12 MB** |
  | Main page, one step | 5.89 MB | **1.30 MB** |

- The rectangles are only used when they cover **every row** of the previous
  strip; otherwise the old path stands. That check fired twice while building
  and each time prevented a leftover before it could appear.
- **Bench section J now measures the real step.** It used to call `draw()`,
  which for the list is the *full* rebuild — its light path is never called
  from there. The report therefore showed 132 ms for a step that does not
  exist in that form. Section B keeps its series (comparable since v4.2) and
  now says that it is the full rebuild.

**Filling areas in C — and a partial-update trap defused.**

- On the device "cards" was the largest named item of a scroll step:
  **47 ms** in the game list, 35 in the gallery, 28 on the main page — filled
  and rounded rectangles with shadows, all loops over screen rows. The large
  areas are now filled by `libdragend` (version 5).
- **Only from 256 rows up**, and that is measured: the jump into C costs
  something itself, and for small areas it costs more than the assignments it
  saves (700×900 gets 2x faster, 60×40 three times slower). The large cards
  are all above it, the many small frames below. New bench section I/3 shows
  both side by side.
- **An old `libdragend.so` no longer slows everything down.** Until now any
  version whose number did not match exactly was discarded — so updating only
  `frontend.py` meant *no* C at all, not even for scaling (a factor of 124 on
  the device). A range now applies: a version-4 library is still used fully,
  only the new function is missing.
- Way out, should it not pay off on your card:
  `touch /media/fat/frontend/flaechen_c_aus` — takes effect after a restart.
- **Bench corrections**: section J now bounces inside the visible window;
  otherwise half the steps ran as full rebuilds and the average was neither
  number. And section E finally compares like with like: the light path
  *without* the flip against blitting *without* the flip. Its "factor 2.9" in
  the last report came from counting a full-screen flip and the housekeeping
  on one side only.

**The frames — the item the area threshold missed.**

- A recording of *one* scroll step showed which areas still ran in Python
  after build 219, and they were almost all **frames**: the marker around a
  tile, the "no artwork" placeholder. Such a bar is 3 points wide and 771
  tall — a tiny area, and still 771 assignments. That is exactly what a
  threshold in *area* missed, just as the previous one in *rows* had missed
  wide flat areas.
- Now **two thresholds with OR**: many rows pay off, much area pays off, a
  little of both stays in Python. And a frame goes off as **one** call
  instead of four. Measured: 3×771 is 14× faster, a tile frame 14×, the
  placeholder frame 22×.
- Counted, not guessed — Python rows per scroll step at 1080p:

  | | before | now |
  |---|---|---|
  | Game list | 1557 | **9** |
  | Tile view | 740 | **0** |
  | Gallery | 1415 | **9** |

  On the device such a row costs about 0.009 ms, so the arithmetic says a
  good 13 ms per step in the list and 12 in the gallery. What actually
  arrives is for the bench to say, not me.
- **A rounded corner consists of two steps, not two hundred rows.** While
  measuring it turned out that the indent table of a rounding has only two
  distinct values: the 192 corner rows of the box-art card are really four
  rectangles. Vertically adjacent rows of equal width are now merged before
  they go into C — building that list had become more expensive than the
  drawing itself.
- One light scroll step on the development machine: **list 1.4–1.9×, gallery
  1.2–1.5×** faster; the tile view is within the noise here, but is the only
  one left with no Python row at all.

**The real brake: on the device, a jump into C costs a millisecond.**

- Both of these can be derived from the 29.09. report:

      C      = 1.00 ms + 0.0000057 × points
      Python = 0.25 ms + rows × (0.0080 + 0.000012 × width)

  Checked against all seven measured shapes. The first number is the
  important one: **one C call costs about a millisecond on the DE10-Nano**,
  and 0.007 on the development machine. A scroll step makes eight to
  fifteen of them — that adds up before anything is drawn.
- **Addresses and ctypes arrays are now reused.** Before every call the
  memory address was looked up again and the rectangle list written into a
  fresh C array — although it is always the same buffers, and while
  scrolling the same rectangles in the same places. Counted in the real
  draw path: 8 (list), 11 (tiles), 15 (gallery) address lookups and 2–5
  arrays per step, **all served from the cache, not a single miss**.
- **The threshold from build 220 was too low**, and the report showed it in
  black and white: `60x40 … 0.6x — used: yes`. An area that passed the
  threshold and is slower in C. The numbers now come from the device (96
  rows / 65536 points instead of 32/16384). That also keeps `853x21` in
  Python — the **row marker of the list**, twice per step, which was losing
  about 0.5 ms per call in C.
- **New in section J: `cover`.** REST sits at 38–79 ms per step and is the
  largest item everywhere. The cover lookup is now measured, including its
  accesses to the card (`os.stat`, `open`) — section G had already shown an
  `os.stat` costs 0.20 ms there. If REST stays large afterwards, the next
  item is still missing, and finding it is *the* job.
- None of this shows on the development machine (three runs: −3 % to
  +21 %, i.e. noise) — a jump costs 0.007 ms there. **The prediction is in
  the build and can be checked**: the `3x771` line in section I/3 is almost
  pure overhead and must drop, and `60x40` must now read "used: no". If it
  does not, the reasoning was wrong.

**And the corners are really round now.**

- The stop condition for the corner rounding had been inverted for a long
  time: it could only produce "fully indented" or "not at all", never
  anything in between. The cards therefore had **rectangular notches** cut
  out of their corners. It only surfaced when build 220 merged the corner
  rows — the table had just two steps.
- **It costs nothing**: the box-art card takes 0.304 instead of 0.322 ms,
  because the corner rows of a quarter circle are narrower on average than
  those of the notch. They still go off in a single C call.

**A game without cover art asked the card again on every scroll step.**

- The new item from build 221 showed it: in the game list, **20 accesses to
  the SD card per step, 13.44 ms** — right next to "cover 0.00". The
  accesses were slipping past the measurement, straight through REST.
- Reproduced and counted: an entry **without** cover art cost three
  accesses, and did so on every step again — even the tenth time on the
  same entry. Only a *hit* was ever remembered; a **no** never was, and
  with 30273 games not every one has cover art. On top of that, a second
  place asked about the very same file once more.
- Now the no is remembered just like the yes. Counted while scrolling up and
  down: **2.00 → 0.00 accesses per step**; walking forward through nothing
  but new entries, 3 → 2 (the duplicate is gone, the first one is still
  needed).
- **And the no does not stay.** While you scroll, the worker process is
  computing thumbnails onto the card — if our no about its file stayed, the
  cover would never appear. The moment you let go of the key it is dropped
  and one proper look is taken: once per release, not per step. Copy artwork
  onto the card while the frontend runs and you will see it after releasing
  the key instead of after a restart.
- **Section J now names the callers**: under the cover line it lists the
  three most frequent ones with their count per step. "Twenty accesses"
  alone does not say which.

**MiSTer's own fonts — as a second choice.**

- You wanted a different font, and your own objection was the better route:
  **MiSTer ships its OSD fonts**, and whatever sits on your card can now be
  picked here too. System menu → *Font*, right next to sharp/soft: Dragend's
  own (default), **"like the MiSTer OSD"** (reads `font=` from your
  MiSTer.ini), or any single file from `/media/fat/font`.
- **Not one font is shipped with this.** The font you linked is a
  digitisation of the German licence-plate typeface; the state never
  published a digital version, the files in circulation are re-creations
  with an unclear licence — and this package is public. So only what is
  already on *your* card is read. The same stance as with the foreign
  artwork database.
- The format fit without detours: a `.pf` is 768 bytes, 96 characters of 8
  bytes each starting at space — exactly our 8×8 table, only with the bit
  order reversed.
- **Your MiSTer.ini is only read**, never written. The test checks the file
  byte for byte afterwards.
- **Accented characters keep coming from Dragend's own font.** A `.pf` ends
  at "z"; if the rest came from there too, half the German titles would be
  question marks.
- Honestly: not every `.pf` is a text font. A few (tracker fonts, say) have
  symbols where the letters should be — you see it at once and move on.

**The update notice had been failing for nineteen builds.**

- Your log said `Build-Check fehlgeschlagen: Unterminated string` on every
  start, and your `update_check_state.json` listed **`2026-09-27-204`** as
  the last build you were told about. Together that was the diagnosis: the
  reply from GitHub was read with `read(2000)` — and the field holding the
  long build description has been several kilobytes since build 205. So
  2000 bytes were read **from the middle of a string**, and the result was
  no longer valid JSON.
- What made it nasty: the version check next to it kept working (the
  VERSION file is four bytes), and the log line looked like broken JSON
  rather than a limit set too low. The limit is now 256 kB, and on a read
  error the log names the length read **and** the limit.
- A test now checks the **actual file in the package** against the limit,
  with at least four times the headroom. That check was missing — it would
  have fired at build 205.

**And three repeat offenders in the draw path.**

- First, why they became visible at all: your device still had
  `/media/fat/frontend/profile` from an earlier debugging session, which
  runs a full cProfile around **every** page build. After deleting it the
  numbers halved: game list 97.7 → **47.2 ms** per step, main page gallery
  106.7 → **58.3**, main page list 68.3 → **28.9**. The bench now **warns in
  its header** when profiling is on, with the command to switch it off. A
  measuring instrument that hides its own state is a bad instrument.
- `_games_signature` was asking about the ROM folders **20.9 times per
  step**. It now throttles itself for eight seconds, regardless of whether
  the caller counts correctly.
- `eq_effect_enabled` read from the card once per step just to learn a
  setting nobody flips while scrolling. Now from the cache.
- The PERF log line wrote on **every** step, because a step sits above its
  20 ms threshold — and each line is a file access. It now appears at most
  once a second and says how many it swallowed.

**The main page gallery was the last blind spot.**

- It is the **only** view the rework in v4.7 never reached: every step
  pushed the **whole image** to the screen, 7.9 MB and 14.8 ms, while the
  game-list gallery next to it manages with 2.5 MB. The traces were being
  collected there all along — just never used. Now **3.92 instead of
  7.91 MB**.
- **And a tool that answers mechanically** the question I already got wrong
  once in v4.7: does the rectangle flip really cover everything that
  changed? It compares the *changed* pixels of a step against the *reported*
  rectangles; the difference is what stays on screen while the buffer looks
  correct. Back then that was 210,600 pixels, found by accident. Today: all
  six views, both resolutions, **zero uncovered pixels**.

**Cover art is now copied in C.**

- Covers and text strips needed a C function with **two** strides: a decoded
  cover sits tightly packed, the target has the screen's stride — the
  existing C copy only handles equal rasters. Both ran as a Python loop over
  the rows, and the report lists `blit` at 6–12 ms per step in **every**
  view.
- Measured on a single cover: gallery 0.31 → **0.06 ms** (4.8×), list 0.64 →
  **0.24 ms** (2.7×). It cannot be measured at step level here, and the
  reason is plain: the test rig has no cover art at all, so `blit` never
  runs there (counted: 0.0 calls per step). Your bench will tell.
- Text follows in the next build — it needs the same function but a change
  to the text cache, and that deserves care.

**The cut-out from build 234 never applied — three points too high.**

- `karten` stayed at 14.4 ms in your report after build 234, and that was no
  measurement error: the cut-out was rejected as soon as it stuck out of the
  card's straight middle rows by even one point — which in the list view is
  **always** the case (card at y=36, band from y=57, cover top at y=54).
- It is now **clipped instead of rejected**. Just as safe: what remains is a
  *subset* of what the caller promised would be painted over. On 1080p **76 %
  of the card** is skipped instead of 0 %.

**Section J now names the list view's boxart panel.**

- `cover` only hooked the grid/gallery path; in the list view the cover comes
  via `draw_art_panel()`, whose work sat nameless in `REST`. New post
  **`panel`** with its *own* share, subtracted from `REST`. Bench number 6.

**The gallery cleared a whole text column on every step — for a few lines of
text.**

- Your report lists `restore` on the main page/gallery at **12.99 ms**, the
  largest single item anywhere. A new measuring run says why: **1259×507
  points, every step** — the entire text column. On 1080p it is now
  **507 → 138 rows**.
- **The flip drops with it**, since the flip rectangles come from the
  clearing: **3.92 → 2.81 MB** per step (−28 %).
- **The coverage check caught me, rightly.** When the new caption is taller
  than the old one, its lower lines fell outside the cleared area — correct
  in the buffer, never on screen: **5184 uncovered points**. The region
  actually written is now recorded as a track by hand.

**The four visual touches — three new ones, one had been there all along.**

- **Scrollbar on the right**, **accent bars on the rows** (on every row, not
  just the selected one — the selected row's background already *is* the
  system colour), and a **hairline** between the list and the cover column.
- **Frame and shadow on the cover already exist** — since build 98 on the
  panel, since build 124 on the tiles. A second frame would just be a double
  frame; I pinned the existing one with a test instead.
- **Measured, as you asked** (`tools/diag_feinheiten.py`, each element on and
  off, interleaved, median run): **+0.04 to +0.06 ms** per scroll step in the
  list views, **nothing** in grid and gallery. Scrollbar and hairline hang on
  the *window*, not the cursor, so they are drawn only on a page build.
- **One switch for all three**: System menu → Display & Sound → Fine details.

**Your own background image — and it costs nothing while drawing.**

- System menu → Display & Sound → **Background image**. Its own page with
  folders, like masks and fonts. Put your `.png` or `.jpg` into
  **`/media/fat/frontend/backgrounds`**. It takes effect **as you move**, and
  left/right switches it on and off without losing your choice.
- **On the performance question: it costs nothing.** `fb.clear()` already
  copies a **full-screen template** — the "plain" background is not plain, it
  carries the vignette. What is in that template is irrelevant to the copy.
  Measured: **0.680 ms with a colour template, 0.667 ms with an image.** A
  test checks exactly this and goes red if it ever drifts.
- Cropped to **fill** (no bars), with a **darkening** in five steps — text on
  a photo is otherwise hard to read. That too is free: computed **once at
  load time**.
- **No image is shipped.**

**The list view with covers: three quarters of an area that was painted and
immediately painted over.**

- In your report `karten` is the largest item of a scroll step there, at
  **13.75 ms**, from only 5 calls. A new measuring run says why: **one card,
  769×945 points, in EVERY step** — with the cover landing right on top of it.
- The card now leaves that rectangle out, but only when the cover is already
  in memory, big enough, and going exactly there; otherwise it fills as
  before.
- **That the image stays identical is compared, not claimed**: 35 cases across
  five card sizes and seven cover aspect ratios, byte for byte. Here: 0.343 →
  **0.151 ms**.

**`--demo`: three minutes that show everything once.**

    python3 /media/fat/frontend/frontend.py --demo

- Nine stations: the main page in list, grid and gallery, then the biggest
  category in all three views — with covers — then the System menu, then a
  closing card. A short title card announces each station.
- **It runs the real frontend.** No separate drawing path: the same page
  builds, the same font, the same mask, your categories, your covers. Only
  the cursor moves, using the very step function the bench uses.
- **Any key aborts**, and afterwards everything is back where it was — page,
  category, entry, folder path, both views. Even when aborted mid-way.
- The length is **one number**: the stations share the total by weight.

**`--show`: the crash is gone, and it now also appears on the TV.**

- The crash: a category entry has **three** fields, I unpacked two. On the
  test bench the category list was **empty**, so the loop never ran and the
  test reported green. That was the real mistake — a test with an empty list
  does not test the loop.
- The report now also runs **on the TV**, page by page, in the current colour
  scheme. It advances on its own, any key skips ahead, back aborts.

**`--show`: the report, as opposed to the measuring instrument.**

- Five sections, built to be read out loud: your collection, what it can look
  like, what can be set (with the values in force right now), how fast it
  scrolls (ms per step and steps per second, per view), and where things live.
- **No hand-maintained feature list.** Such a list is quietly wrong after
  three builds. Everything comes from what the frontend already knows — the
  settings section is literally your System menu.
- **Measured with the same step function as the bench.** Two versions of the
  same scroll step would be two chances to drift apart. The report is also
  written to `/tmp/dragend_show.txt`.
- Also: `--help` no longer takes the single-instance lock.

**`--show` did not exist yet — now the frontend says so.**

- An unknown option used to be ignored silently and the frontend just
  started. It now reports the unknown option, prints the list of options it
  knows, and does **not** start. `--help` does the same without an error.

**Measured again: off the draw path was not enough — now it barely runs at all.**

- Your build-229 bench shows both sides. Good: REST in the gallery fell from
  **14.04 to 6.83 ms**. Bad: `cover 1.91 (davon Karte 19.68 in 22
  Zugriffen)`, against **2.83 ms** for the same accesses before — the work
  was not gone, it sat **next door** and competed for the same SD card.
- So: into the function instead of moving it again. The question is "has a
  folder **appeared**", and only the **names** are compared — yet it fetched
  a timestamp for every system folder under every base path. Around 630 file
  probes per pass, all thrown away.
- A new name can only appear if something changed at a **base path**. That is
  **13 probes instead of 630**, and the expensive pass only runs when
  something actually moved. Normally: not at all.

**Two stutters you reported — both found, both fixed.**

- Switching folders and categories could stall. Your report shows
  `20.9/Schritt _games_signature > getmtime`: roughly 630 file probes over 30
  steps, at 0.18 ms per warm `os.stat` — about **110 ms in a single step**.
  It is the ROM-folder fingerprint used to notice a late-mounted USB drive.
  It is postponed while a key is **held**, so it ran exactly when you stop
  scrolling or change category. It now runs **on its own thread**; the draw
  path gets the last known answer, at most eight seconds old.
- Entries without boxart appeared late or looked recomputed. The remembered
  "nothing there" from build 222 was thrown away at **every** standstill — so
  every time you stop, which is exactly when you look. It now lasts **up to
  30 seconds**. New artwork copied onto the card shows up within half a
  minute, and the worker still clears its own entry **immediately** when it
  finishes a thumbnail.

**The font gets the same page as the shadow mask — and the mask gets
MiSTer's four modes.**

- **Font**: System menu → *Font* now opens its own page with **folders**,
  just like the masks. At the top: the frontend's own font and "as in the
  OSD" (the one from your MiSTer.ini); below that the folder tree from
  `/media/fat/font`. The font switches **as you move** — title, list and a
  sample line (`0O 1lI 8B 5S …`) already appear in the font the bar is on.
  The old left/right cycling is gone.
- **The four mask modes**: `1x`, `2x`, `1x rotated`, `2x rotated` — the same
  four as in MiSTer's OSD. Its own line at the top of the mask page,
  left/right cycles, and the preview beside it shows the difference at once.
  At 1080p a 1× mask is so fine you can barely see it; **2× is usually what
  you want**. "Rotated" tips the pattern by 90°.
- **It costs nothing while drawing.** Both are transformations of the
  pattern table **at load time**, not per pixel. A 16×16 mask becomes 32×32
  at 2×; the C side takes up to 64×64.
- Under the hood, folder browsing now lives in **one** place
  (`fe/dateibaum.py`) and is used by both.

**The text drawer now runs in C.**

- The last big item from the 02.10. report: `text` at 15.57 ms per scroll
  step in the gallery, 31 % of the whole step. Several lines now go to C as
  **one bundle** instead of eight separate Python loops — the data lines
  under the cover and the description are the two callers.
- **The threshold is computed from device numbers**, not guessed: a C call
  costs about 1 ms on the DE10-Nano (build 221), building a strip about 3 ms
  for 1248×16 points. Break-even at ~5700 points, chosen 6000. On a CRT
  almost everything stays in Python, and rightly so — the strips are small
  there.
- **New: a text is only remembered on its second appearance.** While
  scrolling, every title occurs exactly once; menu entries and headers come
  back with every frame. Before, the one-offs evicted exactly the entries
  that would have been hit.
- What arrives on the device is for your bench to say. What is proven is
  correctness: the same text drawn both ways and compared byte for byte
  across ASCII and Latin-1, every size, and the edges.

**The shadow masks are now browsed by folder — and MiSTer's presets are in there.**

- You were right: a list of 1207 lines is not a choice. The page now shows
  **the folder structure the collection itself uses** — up/down selects,
  **OK opens a folder or takes a mask**, back goes **one level up** and only
  leaves the page at the root. Each folder says how many masks are inside,
  the path is shown under the title, and going back puts the cursor on the
  folder you came from. Folders without a single mask are left out.
- Opening the page starts you **where your current mask lives**, not at the
  top again.
- **There really was something for us in `/media/fat/Presets`.** A preset is
  a tiny INI holding a whole set of video settings, and one of its lines is
  `mask=` — naming exactly one file from your `Shadow_Masks`. So the top of
  the list now offers **MiSTer presets (recommended)**: ready-made, named
  suggestions by people who know these masks. Presets without a mask, or
  whose mask is not on the card, are dropped.
- **`/media/fat/Filters` cannot be used**, and that is not laziness: those
  are coefficients for MiSTer's **scaler** (four taps, sixteen phases,
  −128…128). They only mean something while an image is being *scaled*.
  Dragend paints straight at the screen's own resolution — there is no
  scaling stage of ours to feed them into. Scanlines in Dragend are simply a
  1×2 mask, and the collection already has those.

**MiSTer's shadow masks now sit on Dragend's own picture.**

- System menu → **Shadow mask**. Its own page, because MiSTer's collection
  holds over a thousand of them — stepping through that with left/right
  would be a punishment, not a choice. Up/down selects, **left/right turns
  the effect on and off without losing your selection**, OK keeps it.
- The mask takes effect **immediately on that page**, with a grey ramp and
  three colour bars as a preview. Picking a mask by filename and only then
  seeing it would be guesswork.
- **Not one is shipped.** Only what sits in `/media/fat/Shadow_Masks` is
  read — MiSTer's own collection, on your card. A test walks the whole
  package and reports any mask file that sneaks in.
- Reading them held a surprise: one file can contain **several patterns** for
  different screen heights. The first attempt knew only the first one and
  discarded 106 of 1207 files — precisely the elaborate ones (Sony PVM,
  Commodore 1084). Now **1207 of 1207** are read.
- **What it costs is stated here and measured.** The first attempt multiplied
  per pixel — a factor of nine over a plain copy. With a lookup table instead
  of multiplication, and a separate path for uniform pattern rows (with
  scanlines every second row is neutral, i.e. an ordinary copy), a scroll
  step costs **+0.7 to +1.6 ms** here with a fine pattern and **+0.2 to
  +0.4 ms** with scanlines. On the DE10-Nano per-pixel work is dearer —
  that is what the switch is for.

**Mixed categories no longer stall when you enter them.**

- The report was unusually precise, because it named five categories and no
  sixth: Continue Playing, RA Achievement Hunter, Collection, Discovered in
  2026, Short Games. **No** system folder — even though with 30278 games
  those are the larger ones. So it could not be the number of entries.
- What sets those five apart is a single property: their entries come from
  **different systems**. And the two name indexes a cover is found through
  are built **per system** — for a mixed category that means all of them in
  the one moment the page is first drawn. Counted in the grid view: one
  system = **1** directory pass, twelve systems = **10**. On the DE10-Nano a
  pass over a cover folder costs roughly 167 ms. That was the wait, and it
  was not in the drawing.
- Now the work happens **while nothing is going on**: as long as the cursor
  rests on a category, **one** system is prepared per idle tick. After that
  pause, entering costs **zero** passes — measured in grid and gallery view;
  the list view never had the problem (there exactly one cover hangs on the
  panel, so exactly one system).
- **One system per idle moment, not a background thread that walks them all.**
  Building an index is only partly waiting on the card; the rest is a loop
  over every file name, and that holds the GIL throughout. Build 107 already
  got caught by exactly that ("why is the main menu so sluggish after a
  restart?"). The warm-up stops the moment a key arrives.
- **Honestly:** enter a mixed category *immediately*, without resting on it,
  and you still wait — just no longer for every system. Pick it out, and you
  do not wait at all.

**Demo mode now actually shows something.**

- The report: "jiggles around in the first three rows in list view, the
  system menu and settings are not shown at all, then it just opens Random
  Play and stops there". Each point had its own cause, and two were the same
  mistake.
- **The jiggle in the first three rows**: how many rows fit the window is
  decided **while** drawing. The demo asked **before** anything had been
  drawn in the new view, and got the initial value 5 — a window of three
  rows. Now it draws first and asks after: 13 rows instead of 3.
- **The system menu**: the stop sat on the top level, which has little to
  show when there are few entries. It now descends into the fullest
  subfolder when that holds at least four entries.

**Background images appear immediately now.**

- Reported: "when I put several background images in the folder and click
  through them it always takes very long until one shows. **are they still
  being prepared? and every time anew?**" — both questions were the right
  ones to ask.
- The path was taken apart, and **a single item was 90 to 98 percent of it**:
  the dimming. Scaling 0–26 ms, cropping 2–5 ms, **dimming 214–233 ms**. And
  it was not the idea but the spelling — a **Python loop over every byte**,
  8.3 million of them at 1920×1080. The same work done in C: **14.6 times
  faster, bit-for-bit the same picture** (214 → 15 ms). On the MiSTer
  per-pixel work is dearer still; that is where the seconds were.
- **What was NOT shipped, although it was finished:** storing the prepared
  templates on the card — the suggestion in the report itself. It was built,
  with twelve passing tests. Then came the measurement: **the warm path cost
  more than the cold one** (decoding a 1080p JPEG takes 33.9 ms, re-reading
  the PNG 19.0 ms). So it came out again **before** it shipped. Instead the
  **per-part timings now go to the log**, one line per image change: after the
  change the largest item is decoding, and that depends on the format and the
  card — the number from the device decides whether anything else is needed.

**The demo is now about the settings.**

- Reported: "at the end I still see Random Play instead of a few settings
  being shown there under the category. I think that's bad!"
- **The cause was last build's heuristic.** The stop descended into the
  subfolder with the *most content*. On the test bench that is "Display &
  sound" with 27 entries — which is why the test passed. On a real card
  **Scripts and the standalone cores** count too, and 45 scripts beat 27
  settings. The demo was showing script names.
- **Five settings groups are now named explicitly** — Display & sound,
  Options, Statistics & achievements, Input & language, Maintenance — each
  with a title card saying what you can do there. If a group is missing on the
  device its stop is **skipped**; nothing is substituted. A demo that shows
  something other than what it announced is worse than one that leaves a stop
  out.
- **The time is redistributed**, exactly as asked: views from 7.8 down to
  **4.6**, settings from 1.4 up to **6.2**.
- **Every stop logs what it actually shows** (page, view, category, entry
  count, folder path). Twice in a row the demo showed something other than
  announced, and both times that was not determinable from outside — it
  depended on things that are only that way on the owner's device. One line
  per stop answers it in the next report.
- And a **correction to the last build**: "just opens Random Play" was
  attributed there to attract mode. That was wrong — `--demo` quits the
  frontend right after the demo, so the idle branch never runs again. That
  line stays as a tidy-up and is now labelled as one.

**Scrolling with covers: three fill calls fewer per step.**

- Asked: "when I go into the arcade folder with cover switching on and hold
  down to scroll, is there anything left to gain in display time or speed?"
- **The test bench was blind here.** It has no cover files — so `art` stays
  empty and the frame around the cover is never drawn. Four separate calls
  that happen on the MiSTer in *every* step appeared in no measurement. The
  diagnostic now **slips a cover in**, so the same path runs as on the device.
- The frame is now **one** call instead of four: in list view **8 → 5** fill
  calls per step. That this helps is in the owner's own bench, section I.3: a
  60×40 area costs 0.489 ms in C, a 697×3 one 0.318 ms — both *tiny* areas.
  That is not the area, that is the call. Three calls fewer are roughly
  **1.2 ms per step** on the device. What gets drawn is bit-for-bit identical,
  checked byte by byte across five geometries.
- It is exactly the move from Build 220 — which batched the tile frame and the
  *placeholder* frame. The frame around the *actual* cover was missed and has
  been running four-part ever since.

**The bench gains a section K — and loses two reporting bugs.**

- **What is not explained yet now says so.** By the cost model `karten` in
  list view should cost about 3 ms; the report says 13.81. Ten milliseconds
  with no name, every step — and not reproducible on the development machine,
  where the same step takes 1.4 ms instead of 39. So section K measures **on
  the device**, with a cover slipped in, reporting per view the number of calls
  and the **ms per call**.
- **`(davon Karte 3.35 in 0 Zugriffen)`** was not a contradiction in the
  frontend but `%d` applied to 0.7. It now prints a decimal.
- **`0.6/step _basen_merkmal > getmtime`** looked like an item. 0.6 accesses ×
  0.18 ms is **0.1 ms per step** — a single pass over the game roots spread
  across 30 steps, so Build 229's self-throttle does hold. **Nothing to fix
  here**, and without the time next to it that was not visible. Those lines
  now carry the time and are sorted by it.

**Three things the first report with section K said about the bench itself —
two of them my own mistakes.**

- **Section K ran into nothing, silently.** The report said "no image cache —
  skipped": the function that supplies the cover lives on the image cache
  itself, while the bench is deliberately handed the module. The whole section
  bailed out — with a line that reads like a device property rather than a
  programming error. Both cases are now handled.
- **The `karten` item got smaller because I looked away.** Build 241 merged
  four calls into one; `karten` fell from 13.81 to 13.02 ms — but the new call
  was in **no** counter. So part of the saving was not a saving but blindness.
  *An item that shrinks because you stop looking is worse than a large one.*
- **Section E reversed its verdict.** Two runs, same device, two days apart:
  once "marginally better (7.9 ms)", once "not worth it". Nothing had changed —
  both sides vary by about 15 percent and the threshold was sharp. Now the two
  sides are measured **alternately**, the median is taken across several
  rounds, and the **spread is printed**; if the difference is not larger than
  it, the section says "TOO CLOSE" instead of ruling. That is the honest
  answer and the more useful one: what lies in the noise, nobody notices while
  scrolling.

**And a real gap: what is the cold case made of?**

- `game list, list view, per step cold 296.82 ms` is the largest single value
  in the whole report, and what it consists of was written nowhere. Adding up
  two other sections got me to 180 ms — the remaining **116 were guesswork**.
  Whether the next piece of work belongs at the decoder or the scaler depends
  on it.
- Section B now **takes the cold pass apart itself**, on the device's real
  files at its real box sizes: decoding, scaling, remainder — each with its
  call count. The counters are released immediately afterwards; left in place,
  every following section would measure through them, and that would be a
  measurement error that looks like a finding.

**Four cosmetic additions — and what each costs is stated.**

All four sit behind the **fine-details switch** (System → Display & sound).

- **The system colour in the fine elements**: the scrollbar's runner and the
  hairline between list and cover column now take the system's tone, muted
  rather than pure. This **costs nothing** — it is a colour, and those
  elements are drawn anyway.
- **A thin accent rule under the header**, in the same colour: it tells you at
  a glance which system you are in. Costs **once per page build** and nothing
  per scroll step.
- **Rounded cover corners**: frame and cover get one shared rounding. Measured
  as **one** fill call with 16 rectangles, roughly **0.71 ms** on the MiSTer —
  and only when a cover is present; during fast scrolling the box art is
  skipped anyway. In all three views the difference is within the noise.
- **The initial letter while fast-scrolling**, large in the cover column. With
  1041 entries in Arcade it tells you where you are — and it sits exactly
  where the card is **already blank** while scrolling: no extra clearing, no
  extra flip. On release the real cover is drawn over it.

**Scrolling with covers: the card now spares the cover box.**

- Section K delivered what it was built for — the largest single item of a
  scroll step, with a name and a number: **the cover card, 8.295 ms**, out of
  a 39.42 ms step.
- **What was happening:** hold the key down with "covers immediately" on and
  the cover is skipped — yet the card was refilled completely **every step**,
  while the cover box looked exactly as it did the step before: same empty
  box, same initial letter. Only the **text** below changes.
- The card is now still drawn — corners, shadow, border, text area — but the
  **area of the cover box is spared**. The mechanism for that has existed
  since Build 234/238. Measured: filled bytes **2.71 → 0.66 MB**. By the
  bench's cost model that is **6.73 → 2.89 ms** per step on the MiSTer.
- It only applies **without** a cover: with one, the picture changes every
  step anyway, so there is nothing to save.

**And something that was finished and faster — and still is not shipped.**

- The first attempt dropped the card **entirely** and painted only the text
  block. It measured better: filled 2.71 → 0.44 MB, flipped 3.62 → **1.13
  MB**. It also required rebuilding the flip (separate bands instead of one
  span) and a report back from the panel. All of it was finished and passing.
- **Then a byte-exact test convicted it:** 69 bytes of difference between
  buffer and screen, at the card's bottom-right corner — a triangle of 17
  pixels. The surroundings of the corner rounding are *not* filled by the
  card; without the card call, whatever the previous step left stayed there.
  Exactly the kind of remnant this project has chased five times.
- Sparing the box is the smaller but **explicable** gain. The flip rebuild has
  been **removed again** — it was built for a design that no longer exists, and
  unused machinery in the flip path is precisely where you do not want it.
- **One bug caught before shipping:** the cover's identity was first keyed on
  a memory address. Python reuses the address of a collected object — two
  different covers of the same size would have shared an identity, and the
  previous game's cover would have stayed on screen. The path decides now.

**The report did not see the last build — and that was the finding.**

- After Build 244 another `--bench` ran on the device. `karte_mit_schatten`
  came in at **8.840 ms** — marginally *above* the 8.295 ms before it, even
  though the same step measures 2.71 → **0.66 MB** of filled bytes on the PC.
- **The cause is the test bench, not the build.** The section that counts fill
  calls slips a cover in on *every* call — and Build 244's spared area applies
  only when there is **none**. So the same path was measured twice, and the
  difference was noise. The same pattern as twice before: **the test bench is
  blind where it has no covers.**
- Each view now runs **twice**: once with a cover, once with the cover
  skipped — the way it behaves when scrolling fast. The check does not depend
  on any clock: if the sparing applies, the card counts about **174,000**
  filled points; if it does not, about **678,000**.

**Three numbers the report could not give before.**

- **The largest item now stands next to what its area explains.** For the
  cover card that is 2,587 rows and 0.70 MB — barely 3 ms by the device's cost
  model, 8.84 ms measured. **The gap is larger than everything Build 244 took
  out**, and it is written down before anyone optimises it away.
- **The row highlight** (`853x39`, 2.146 ms in *every* step) sits below both
  thresholds for moving a fill into C, so it stays in Python. That decision
  was never measured: 2,400 points (equally fast) and 16,384 (C clearly
  better, but for a different reason) were known. Nothing in between. The real
  callers' dimensions are measured now, and the threshold gets set **after**
  that.
- **The cold case** stood at 309 ms — 89 decoding, 47 scaling, and **173.6 ms
  "rest"**, more than the two named parts together. Thumbnails being packed
  and written in a thread *per cover* while drawing continues alongside
  explains exactly that kind of rest. Both are counted and reported
  separately now — the writing explicitly **not** subtracted, because it runs
  in parallel.

This build makes no draw path faster. It makes three places measurable where
guessing was the only option.

**Scrolling: the largest item of the flip was paid for nothing — 3.21 → 1.91 MB.**

- A scroll step in the list copied **3.21 MB** to the screen, and **2.69 MB of
  that was the box-art column as a single rectangle** — 84 %. It was
  registered *before* the panel was drawn: beforehand nobody knows what it
  will touch.
- **Since Build 244 that is no longer true.** There, fast scrolling spares the
  area of the cover box — 697×729, about 2.0 MB — because the right thing is
  already there. It was copied anyway, every step.
- The panel now reports what it actually wrote: the four strips around the box
  instead of the whole column. Measured **3.21 → 1.91 MB** per step (−40 %),
  about **2.6 ms** of a 47.7 ms step by the device's cost model.
- **The initial letter belongs in that report**, and that is where it could
  have gone wrong: it sits in the middle of the spared box and has been drawn
  along since Build 247. If its cell were missing from the report, the old
  letter would stay on screen while the buffer holds the new one — exactly the
  kind of leftover this project has chased five times.
- With a cover it stays the whole column: that is where the image goes, and it
  changes anyway. And if the panel reports nothing, it also stays the whole
  column — **an unknown area must always be the whole one.**

**The vsync figure contradicted itself.**

- The report carried two values for the same thing: section B said "the wait
  costs 16.7 ms", section H.3 reported 3.26 ms. **Both were measured
  correctly** — and both are artefacts of what ran *before* them.
- The wait is whatever is left of the frame: between 0 and one full frame
  period. Section B copies 7.9 MB first, which takes almost exactly one frame
  → it then waits almost a whole frame, the **worst** case. H.3 only waited,
  with nothing in between → two waits are exactly one frame apart, the second
  returns immediately, the **best** case.
- H.3 now measures with **distributed phase** (24 samples, varying prior work)
  and reports smallest, median and largest — and from the largest the **frame
  period**, because nobody can wait longer than one frame. That is also the
  check on the measurement itself. Section B now says "worst case" explicitly
  and points at H.3.

**And the question of which functions no test touches at all.**

- Twice in two days the same gap bit: `scan_games()` was half-converted and
  would have crashed, and the draw stood still because a call blocks. **One
  list would have found both.**
- The first draft of that list **let both of its own founding cases through**:
  it searched for the names in the tests' text, and there they appear plenty —
  but the real function was never called (once only described, once replaced by
  a stand-in). What is measured now is **what actually runs**: every test file
  runs under a profiler, and every function entered is recorded.
- The result: **1279 functions in the program, 754 entered by the suite —
  59 %.** And at the top of the untested list stood `_refresh_system_category`
  with **35 call sites** — the function that rebuilds the labels after *every*
  toggle in the system menu. It has failed there before (v1.73 hit the wrong
  category). It now has a test.
- The weighting was wrong at first too: counted globally, a helper called
  `sagen` from a diagnostic script sat on top with 96. It is counted per file
  now.

**The achievement popup can now go wherever you want it.**

- It was fixed to the **top right**. There is now a **corner** of its
  own in the backend, right below its switch — four to choose from,
  default stays top right, so anyone who never touches it notices
  nothing.
- Put it on the **left** and it enters from the left and carries the
  accent bar on its left edge. A card pointing right while entering
  from the left reads as wrong immediately, even if you cannot say why.
- It has its **own** corner, independent of the info card and the
  achievement wall. Put it deliberately on top of the card and that is
  your call — **one** exception stays: in the same corner as the *wall*
  it steps aside. The wall is tall, and the popup in the middle of it
  would be unreadable. Until Build 254 that dodge applied across the
  board; now only for the matching pair, otherwise a rule would take
  your choice away again.

**The achievement wall's visible rows no longer get lost when you switch
games.**

- **What it meant for you:** you set the wall up — size, tiles per row,
  visible rows — switch games in the running frontend, and the limit is
  gone: the wall stands at full height again and does not scroll. It
  looked as if the backend saved nothing. **It always saved** — the
  setting just was not applied.
- **The cause is an order, not a setting.** The window height is computed
  from the actual height of one tile. But it was measured **while the
  wall was still hidden** — and a hidden element has no box, so 0 comes
  back. So the "no limit" branch took over. Leaving a game clears the
  wall, i.e. hides it; on the next game the measurement happened while
  hidden. Move the slider during a *running* game and it worked at once —
  the wall was already visible. That mix is exactly what made it look
  like a saving bug.
- **Every single line was right, only their order was not** — and a text
  search would never have caught it. So the test loads the real overlay
  script and feeds it the events in the same order the server does, with
  **one** browser rule modelled: hidden means size 0. Counter-checked
  against the **shipped file from Build 254**, where it is red — a test
  that would be green on the broken version proves nothing.

**The achievement wall now shows up right at game start — and scrolls if
you want it to.**

- **The bug, and it was not in the overlay:** for a game where you have
  **no achievement yet**, the wall did not appear at all — and then did on
  the next start. The watcher that observes achievements only started if it
  **already knew** the RA game number, and that came solely from the list
  of games you had *already interacted with*. A brand-new game is not in
  it. As soon as one achievement dropped, it was — hence the "only on the
  next start".
- **Fixed at the root:** the watcher now starts as soon as
  RetroAchievements is configured and **finds the number itself** — first
  in the progress list (already at hand), then in the RA catalogue of the
  system. The catalogue is **cached permanently**, one fetch per system
  instead of per game start: the RA docs say "cache aggressively" about it
  explicitly. The lookup runs **in the background thread** — a game start
  does not wait for it.
- **Visible rows:** with 98 achievements and 12 tiles per row that is 9
  rows, half the screen height at 1080p. New slider in the backend: at 0
  everything stays as before, at 2 to 20 only that window is shown and the
  wall **scrolls slowly from top to bottom**, pausing briefly at each end
  before turning around.
- **The case that matters here:** unlock an achievement mid-scroll and the
  tile may be *outside* the window — and that flash is the whole point of
  the wall. So it **drives to that tile and holds there for three seconds**
  before carrying on.
- **The game title can be switched off**, from the backend. Off means the
  entire title row goes, star and play time included — just emptying the
  text would leave a gap and a lone star behind.

**The achievement wall: every achievement of the running game as a grid.**

- Built from a screenshot: a wall of RA achievement icons at the side,
  unlocked ones in colour, the rest greyed out, with **"74 / 98"**, the
  points and a progress bar above. Switched on in the backend, with its own
  corner and tiles-per-row. **Off by default** — it takes up space.
- **And this is the real point:** unlock an achievement and **exactly that
  one tile flashes** and flips from grey to colour. You see which one it
  was. Otherwise the wall would just be a table.
- **The data was already there.** The poll that detects new achievements
  fetches the *complete* list of the game anyway — it was only ever used for
  the difference. What is added is a hand-off, **not a second network
  request**. It is only sent when something actually changed.
- **Greying out uses a filter, not second images.** RetroAchievements does
  have its own "lock" icons, but the same colour icon plus `grayscale()`
  gives the same look — without a second kind of download and without
  depending on a naming convention I have not verified.
- **The one real catch, and it is throttled:** the very first time, ~98
  icons have to be fetched from RetroAchievements. That runs in its **own
  thread**, two at a time, half a second apart — about 25 seconds in the
  background, and the poll that detects new achievements does not stall.
  After that the icons stay on the card.
- Three cases that are easy to forget, all covered: an overlay that
  **reconnects mid-game** gets the full wall immediately (it rides along in
  the greeting packet); after returning to the menu it is **cleared**
  instead of lingering as a stale image; and on first display the 74
  already-unlocked tiles do **not** all flash in sequence.

**The achievement popup in the OBS overlay is a moment now.**

- **Several achievements in a row no longer get lost.** The second toast
  used to overwrite the first and reset the timer — in a burst you saw
  *one* of them. They now appear one after another, with a note of how many
  are still waiting ("+3 more").
- **The points count up**, from 0 to the value over 600 ms, easing out at
  the end. The number was always in the event — counting it up pulls the
  eye to where it is.
- **The entrance itself:** the card springs back instead of arriving
  linearly, the badge rotates in out of depth, and a sheen sweeps across it.
  Anyone with "reduce motion" set in their system gets the plain version
  from before.
- **And the bug that nearly happened:** the second achievement would have
  played no animation at all, because the CSS class is already applied. The
  main card solved exactly this with its `flash` class once before — the
  same way, and the test pins it down.
- **No change to the data path.** The same event, the same four fields, the
  same badge cache. The overlay runs unchanged with any existing frontend,
  and you can look at it in a browser without restarting the frontend.

**The measuring tool misled itself.**

- Two lines from the log, for **the same** drawing step:

  ```
  PERF split: bg=0 restore=3 rows=9(17) art=107 flip=16 ms
  RUCKLER:   142 ms busy (... restore=0 rows=9 art=0 flip=16 ...)
  ```

  **107 against 0, and 3 against 0.** `draw_page_items()` zeroed two
  counters at the end — after the PERF line had used them, but *before* the
  stutter line reads them. The largest item of the step therefore read **0**
  and hid inside `zeichnen=142`.
- **What that cost:** I concluded from "art=0" that the cover work could not
  be it, and went through four theories — a feedback loop in the skipping, a
  broken cache key, missing JPEG thumbnails. Then the balance line reported
  **100 % hits** and the PERF line next to it 107 ms of cover work. It was
  the cover all along.
- **And it is a repeat.** Build 193 fixed exactly this class of bug, the
  other way round: the items kept an *old* value. Its docstring has carried
  the sentence that applies again now — *"a measuring tool that looks
  plausible and is wrong is worse than none."*
- Zeroing now happens in **one** place, and the items **accumulate** within
  an action. That also removes the second impossibility: `flip=16 (of which
  vsync=53)` — the waiting arrived as a sum over the step, `flip` was the
  last call.

**`gamelist.xml` already existed — but three real gaps did too.**

- The frontend has read that source since Build 188. **Nothing is rebuilt
  here**; while checking, though, I found a bug that had been in since then:
- **The developer filter was blind to half of all collections.** The sources
  use two names for the same thing — `gameinfo.tsv` writes `developer`,
  `gamelist.xml` and the `.mra` files write `manufacturer`. Only `developer`
  was filtered on. Anyone taking metadata from a gamelist had a
  **permanently empty** filter, and so did **Arcade** — while the
  manufacturer was displayed all along. That looks like "no data", not like
  a bug, which is exactly why nobody ever reported it.
- **Entity bombs are refused.** The standard library's XML reader fetches no
  external files, but it does expand *internal* entities: ten nested ones
  become a gigabyte of text while reading. On a 1 GB device the frontend is
  then gone. Nobody builds such a file by accident — but a `gamelist.xml`
  comes from the user's own directory, and the whole rest of that reader is
  built on exactly that.

**NFC tags: Zaparoo is detected, started, and tells you the command.**

- A new system-menu item whose **label states the status** — installed,
  service entered, running. Plus a screen listing recently played games that
  names, for the selected one, the single command you write on a tag with
  the Zaparoo app: `**launch:/media/fat/games/SNES/Mario.sfc`
- **Started through the existing script path**, not a new one — the same as
  `update_all`.
- **Nothing is written.** Not into `/media/fat/zaparoo` (another program's
  config and mappings live there — the same stance as `/media/fat/docs` and
  MiSTer's own favourites file), and Zaparoo's log is not parsed. Tags are
  written with the phone app; all that was missing there is the one line,
  and it is here now.
- The old name **TapTo** counts too — anyone coming from back then still has
  the script under it.

**And after plugging in a stick, only what changed is read.**

- Since Build 213 the frontend reports a storage change — once, and then the
  message was gone. Anyone who missed it had to use "Rescan game list": the
  full scan across **all** systems, minutes at 30,000 games, for a change to
  **one** folder.
- **The mechanism for this has been sitting there finished since Build 248
  and nobody ever used it.** `scan_games()` compares the signature per
  system and reads everything unchanged from the cache — but every rescan
  path in the frontend sets `force=True`, and that switches off precisely
  that branch.
- Now the frontend remembers the reason, and the system menu **then** shows
  a second item right above the full rescan: *"Rescan only what changed
  (USB: +usb0)"*. It works without `force`. Both ways remain — one fast, one
  thorough.
- The message also says **what** arrived (USB, network drive, storage)
  instead of just "usb0". On **physical discs**: MiSTer has no support for
  optical drives. A USB drive with a CD in it appears like any other USB
  volume, and a game CD lives on the card as an image anyway — there is
  nothing of its own to detect here, and claiming more would be invented.

**The home page is yours now.**

- **System menu → Behaviour & options → "Home page: order and hide
  categories".** Left/Right shows or hides a category, Enter picks an
  entry up — Up/Down then moves it and you watch it travel. The number
  on the left says how far you have got.
- **"System" is not in the list**, deliberately: it always stays visible
  and always last. Anyone who could hide it would lock themselves out of
  the settings — and deleting the file by hand would need SSH. A
  hand-edited file cannot hide it either.
- **A newly added category stays visible** and lands at the end, before
  "System". It does not disappear just because it is not in the saved
  order yet.
- This is applied in **one** place, at the end of building the
  categories. The order is created there across ten scattered
  `insert()`/`append()` sites; rebuilding those individually would have
  been the same mistake ten times over.
- **And the place where it would have broken silently:** after every
  favourite toggle and after every game, two refresh functions put
  "Favourites", "Recently played" and "Continue" back at the front with
  a hard `insert(0, …)` — deliberately, to avoid rebuilding everything.
  Without a call there the setting would have stayed in the file and
  vanished from the screen after the first toggle.

**Remembered filters may now be called whatever you like.**

- The row from Build 143 stays **one** keypress, name automatic ("SNES /
  Platform / 1990-1994"). Below it there is now **"…or remember it under
  a name of your own"** — and for an already remembered category,
  **"Rename this category"**.
- Typing uses the **letter picker from the search**, prefilled with the
  automatic name: press twice to keep it. Here I corrected myself — the
  header of the filter file has said since Build 143 that a name picker
  would be "three screens for something that produces itself". The first
  part still holds. The second was wrong: the picker has existed since
  Build 88, with drawing for CRT *and* HDMI. Pulled out instead of
  rebuilt, it is about twenty lines.
- **Renaming only changes the name** — condition and source category
  stay, so the category still shows the same games and stays current. A
  taken name is refused *and reported*: the name is the key the frontend
  finds the category by.

**`update_all` now says what it changed.**

- Before the run, which `.rbf` files are in the core folders is written
  down; afterwards it is checked again. The difference appears at once in
  three groups: **New**, **Gone**, **Updated** (`20260603 -> 20260915`).
  The report then stays reachable as a menu item; if there is none, the
  item does not appear at all.
- **"Gone" comes right after "New", not at the end.** `update_all`
  removes old cores, and a core that has disappeared is exactly what you
  want to know when a game no longer starts.
- **No `update_all` log is read.** The card is compared with itself. A
  log reader would hang on the line format of a foreign file — the same
  second source of truth that the core management rules out. A network
  query "are there updates?" still deliberately does not exist.
- If nothing changed, the frontend says that too. Without it you stand in
  front of the old screen not knowing whether the run finished.

**And the letters while fast-scrolling are gone.**

- By request, verbatim: "please take the letters out of the list view, I
  think it's silly that they show up when I hold the key going down!"
- They were Build 243, and the reasoning back then was not wrong, but it
  was **mine**: while scrolling the title is in the highlighted row
  anyway, and whoever is operating the list reads there. A large
  character that changes every step is then noise, not a hint.
- **Not a switch, but gone** — a switchable letter would have kept three
  things that cost even those who turn it off: one text call per scroll
  step, an extra rectangle in the flip (Build 249 had just had to
  register its cell, because it sits in the middle of the omitted card
  area), and a menu item for something nobody looks for.
- Measured: the flip in list view goes from **1.91 to 1.79 MB** per
  scroll step, and in the boxart column **nothing at all** is written
  while fast-scrolling now.

**And a test that changed its verdict under load.**

- `test_cover_panel.py` used a **stopwatch** to assert that two drawing paths
  are faster than their predecessors. In the suite run it went red
  ("separate 0.640 ms, combined 0.760 ms") — green on its own, even with
  sixty predecessors. The same assertion had already been patched **twice**
  (minimum instead of mean, then 15 rounds instead of 5); a third patch of
  that kind would only have postponed it.
- What is counted now is **what the optimisation actually does**: rows and
  bytes at the framebuffer, whole numbers, identical on every device. The
  test no longer claims that fewer rows are faster — the device measured
  that (0.000576 ms per row, 2.1 ms/MB).
- **And counting revealed something immediately** that the stopwatch had
  hidden: for the shortened shadow the row **count** is the same (945 vs
  945), what is saved is the row **length** — 60 vs 2838 kB. For merging
  card and shadow it is exactly the other way round: the bytes stay the
  same, 912 loop iterations disappear. Two different savings, and the clock
  had folded both into "faster".
- **`VORSCHAU.md`** still said v3.2 and is now a slim pointer to README,
  handbook and changelog. The file stays so that old links from forums do
  not break.

**The memory peak on rescan: 55 → 24 MB at 50,000 games.**

- This had been measured for a while and never acted on: at rest a game costs
  about **500 bytes** — 50,000 ROMs are 24 MB, nothing on a 1 GB device. On a
  **rescan** it was **1158 bytes per game**, because the old tree was still in
  memory while the new one was being built, with the pickle write buffer on
  top.
- **Two changes, both small:** the old tree is released *before* the new one
  is built (36 %), and the cache is written **per system** instead of in one
  piece (together **57 %**).

| 50,000 games | peak | per entry |
|---|---|---|
| before | 55.2 MB | 1158 B |
| release only | 35.6 MB | 746 B |
| **plus per-system writing** | **23.8 MB** | **498 B** |

- Extrapolated: at 250,000 games **124 instead of 290 MB**. That moves the
  ceiling for the largest conceivable collection, and it moves it where the
  ceiling actually was — not at rest, but at the peak.
- The cache file can now read **individual systems**. On an incremental rescan
  only the **unchanged** systems are read from the file; the changed ones have
  just been read from disk and need not be held twice.
- **Your existing cache file is still read.** Without that fallback everyone
  would get one full scan after the update — minutes at 30,000 games, for
  nothing. The first write converts it.

**And something uncomfortable that surfaced on the way.**

- The function that builds the **entire game list** was **half-converted and
  broken**: three cache helpers were called but never written. The first call
  would have raised a `NameError` — a frontend with no game list.
- It was never shipped (`fe/scan.py` has not been in a ZIP since Build 230),
  so neither your device nor your repo was ever affected. But **nobody caught
  it**, and that is the real finding: **not one test had ever called
  `scan_games()`.** The suite's 124 checks walked straight past the most
  central function in the program.
- So the first check in the new test file is the cheapest one: *does it run at
  all?* Then round-trip, partial reads, the old file format, five kinds of
  corrupted file, and an aborted write — which must leave neither a `.tmp`
  corpse nor half a cache file.

**The draw actually runs now — Build 246 was broken, by a single line.**

Reported: “I don't hear the sound in random pick" and “the titles don't spin
like a wheel either". **Both were the same bug.** The draw painted one frame
and then *stood still* until a button was pressed — at which point it ended
as “skipped", and the sound with it. Cause: `read_action()` is **blocking
without a timeout**; it waits for the next input, however long that takes. I
called it without one inside the wait loop.

- It now **waits and listens in one call** — `read_action` with the frame's
  remaining time as its timeout. The wheel spins, and a button still skips.
- Plus a **0.35 s button lockout** at the start: you reach this screen by
  pressing OK, and that same press is still there on the first look at the
  input queue. Without the lockout it ended the draw immediately.
- **The test bench could not see this**, because the test had replaced
  `read_action` with a non-blocking stand-in. That stand-in now raises when
  called without a timeout — the same bug cannot come back without turning a
  test red.
- **And a second, independent reason for silence:** I had also tied the draw
  sound to the “navigation sounds" switch. Anyone who turns the scroll clicks
  off — and many do — had a silent draw. That was my own addition and wrong:
  there is now **one** switch for the whole feature, the suspense duration.
- `_play_ducked_sfx` used to return **silently** when no sound file existed.
  Now it logs a line naming both paths it looked for. Plus a probe that walks
  the whole chain and plays once at the end:
  `python3 /media/fat/frontend/sound_probe.py`.

**Writing thumbnails was occupying both cores.**

- Section B of the bench says it in one line: **590 ms of packing and writing
  per scroll step**, with the step itself at 294 ms. Over 60 steps that is 35
  seconds of background work inside 18 seconds of measured time — on a device
  with **two** cores. That explains the unnamed “rest" of 156.9 ms: it is the
  CPU time the draw loop is missing.
- The cause was **one thread per cover**. The comment in the source argued it
  “only happens on a real cache miss, not on every scroll step" — the number
  refutes that: **44 writes in 60 steps.**
- There is now **one queue and one worker thread**. Writing occupies at most
  one core and leaves the other to drawing. The queue is bounded by **bytes**
  (24 MB), and on overflow the **oldest** entry is dropped — permissible,
  because the disk cache is pure optimisation: a dropped entry only means that
  cover is recomputed next time you scroll past it.
- “Prepare thumbnails" does **not** go through the queue; it still writes
  directly and synchronously. Nothing may be dropped there — that is the whole
  point of the run.

**The rounded corners were the unexplained rest.**

- Section K reported about **5 ms** per card call that the area does not
  explain — and **independently of the card size** (list 5.40 ms, gallery
  4.93 ms, at three times the area difference). A fixed price per call, then,
  not an area problem.
- The trail was in the same report: the same dimensions cost 2.036 ms as
  `rect_rounded` and only 0.860 as `rect` — **the rounding alone is 1.18 ms.**
  One card call collects about 21 narrow strips for the four corners, and all
  of them ran in Python: 33 rows, a few thousand points — below **both**
  thresholds for moving a fill into C.
- There is now a **third threshold: the number of rectangles.** Measured, not
  guessed — section I.3 has said since Build 220: “frame of 4 bars: Python
  6.441 ms, C 0.764 ms, 8.4x". Four strips, none of which reaches a threshold
  on its own, and C is eight times faster. From four rectangles a bundle goes
  to C. Measured on the test bench: **21 Python strips per card call → zero.**

**The short path only applied in one third of the steps.**

- The control number from Build 245 delivered on its first run: 531,383
  filled points, where 174,240 (applies) or 710,410 (does not) were the
  expected values. Computed over points **and** rows, independently the same:
  **33.4 % and 33.3 %.**
- The cause was the **initial letter**: it was part of the comparison, and in
  a real arcade list it changes often (“1942", “1943", “Aero Fighters",
  “Alien Syndrome"). On the test bench every entry was called “Spiel
  000…059" — always the same letter, which is why the measurement looked
  perfect. **The same blindness as before, one level up: the test data were
  too uniform.**
- The letter is no longer part of the comparison — it is **drawn along** on
  the short path. It may be, because text with a background colour paints its
  own cell, and that cell is the same for every letter. Cost: **one character**
  instead of the whole card.
- Measured in the hardest case (letter changes in *every* step): filled bytes
  **2.86 → 0.82 MB**, the same value as with an unchanging letter. The short
  path now applies in every step.

**Random pick: the draw now runs, with sound.**

- While drawing, the titles spin across the screen like a **wheel** — slowing
  down as they go — with a **draw sound** playing. Then the three games
  appear. Adjustable under *System → Behaviour & options → “Draw
  suspense”*: `off / 1.0s / 2.0s / 3.0s / 5.0s`, default 2 seconds.
- **Why that is a setting and not a fixed value:** the draw itself takes no
  time — taking three games out of a shuffled list is a list operation. Only
  the three covers cost anything, and with a warm cache they are there in
  milliseconds. A sound “until the games appear” would have been cut off in a
  blink. The suspense phase is therefore **deliberate waiting** — and `off`
  restores exactly the previous behaviour.
- The covers are loaded **during** the phase, not after it. So it only costs
  whatever exceeds the loading time.
- **Any button skips** the draw — and is consumed doing so, so a held OK
  button does not immediately launch a game.
- The sound comes from `sfx/zufall_ziehung.mp3` and can be replaced by your
  own MP3 under the same name. Without the file the frontend generates a
  substitute — the draw is never silent. With “navigation sounds” off it runs
  without sound.

**Two things that surfaced while building it.**

- **The sound would have played into the selection screen.** The MP3 is 7.9
  seconds long, the phase lasts one to five. The existing paths always play a
  sound **to the end** — there was no way to stop one at all. Now there is, and
  it has to handle being cancelled **before** the sound has even started: it
  runs in its own thread, and with warm covers the draw is regularly over
  before the player process is up. Without that, the sound starts exactly when
  it should stop.
- **A loop no button leads out of.** The draw runs until the clock runs out.
  If the clock stood still, it would run forever. The test bench found that,
  because there the clock **does** stand still — the test ran for ten minutes
  before it was killed. There is now an upper bound on the number of frames.

**There is no watermark — and the reason belongs here.**

The wish was the system logo subtly *behind the list*. That is where the
background lives, and the scroll path restores it from its row cache — so a
logo would have to be **inside** the full-screen template, one per category,
**8.3 MB each**. Build 235 removed exactly that cost. The system logo also
already exists where there is room for it: on the category page, next to the
list. The accent rule up top stands in its place.

**And a finding about my own tooling.**

The accent rule took **three attempts**, and each looked right on inspection:
once it sat inside the first list row's band (2617 differing pixels), once it
sat correctly but *moved*, because the list position depends on the selected
entry (2737), once it fit at 1080p and sat two pixels too low at 320×240
(160). All three were found by the same tool that compares every light draw
path against a full rebuild. **It also turned out that the scrollbar runner
has the same property** — with the old grey colour that never showed. It is
now checked at all four resolutions.
- **"then it just opens Random Play and stops there"** was not a fault of the
  demo but its **consequence** — the most surprising find of this build.
  Attract mode is called "Random Play — draw a game" in the menu and starts
  after 90 idle seconds by default. The demo runs for 180 seconds with a loop
  of its own: the input clock was three minutes stale afterwards, and the
  **first** idle tick after the demo met the condition at once. The clock is
  now refreshed at the end — in one place, which also runs when a key aborts
  the demo.

**And something uncomfortable about my own work.**

- The test suite had been running **without the C library** all along — on a
  path the MiSTer never takes. The shipped `libdragend.so` is the ARM build
  for the device and does not load on a PC at all. **Four tests** were
  failing because of it with nothing wrong in the frontend, and they even
  said so verbatim ("without it this test checks nothing") — nobody read the
  line as a finding. The harness now picks the build matching the
  architecture. **This changes nothing in the frontend** and is listed only
  because the previous build shipped with four failing tests.






---

## v4.7 — the login prompt, large tiles, and what measurements disproved

Eighteen builds since v4.6. What you notice, in four lines:

- The **login prompt** that kept appearing since kernel 6.18 is found and
  gone — the guard had been looking at eight single pixels instead of whole
  rows.
- The **grid view** now shows large box art: ten tiles of 270×361 instead
  of twenty-one of 176×235.
- **Quitting the frontend** no longer lands blindly on the console; it
  hands over through MiSTer's own command channel — and tells you what to
  do if even that fails.
- **Faster** in several places, every one of them measured on real
  hardware: partial frames by a factor of 3.3, JPEG thumbnails, two
  computations moved to C.

And one line of self-criticism, because it belongs here: several of these
builds fixed faults I had introduced myself, by measuring on the
development machine instead of on the MiSTer. The differences there are not
nuances — reading the MiSTer's framebuffer is roughly a hundred times more
expensive than ordinary RAM. The bench (`--bench`) now measures exactly
those places.

**Important after updating:** run "prepare thumbnails" once. The large grid
tiles have a new size, and without it the grid will load covers as you
first page through.


**MiSTer's command table solves two old riddles at once.**

It is in the program on the card, so what MiSTer accepts on its command
channel is finally established: `fb_cmd`, `video_mode`, `load_core`,
`screenshot`, `scaled`, `volume`, `mute`, `unmute`. **There is no `menu`
command** — the OSD cannot be opened this way at all, which explains why
the "open OSD" menu entry could never be reliable on this device. But
`load_core` exists, and with it the menu core can be loaded — *that* is
MiSTer's menu. It is how the frontend has long returned from a running
game; not a new mechanism, just the existing one in a second place.

**Quitting now tries that route.** The exit log showed three injected F12s
and MiSTer at 6–7 % each time — the injection does not arrive, while F12 on
the keyboard does open the menu. So after the three F12 attempts the menu
core is loaded and MiSTer's load is checked. If the menu arrives, done; if
not, the console hint from Build 210 remains.

Deliberately an *attempt*, not a solution announced: whether `load_core`
also fetches the menu when no game is running has not been measured yet — I
had already claimed it, relying on an answer that referred to something
else. It cannot be worse than before, and the log lines will say which case
it was.

**And "open OSD" can no longer freeze.** Reported: "the music stops and the
frontend picture stays put, no OSD appears, then I pressed every key one
after another and suddenly the OSD opens."

There was a `while True` with **no timeout at all**. If the injected F12
does not arrive there is no OSD — and the process waits forever for a
return key, with music paused and the picture frozen. The "suddenly" was
the first key that happens to count as a return. Now it checks *first*
whether the OSD arrived at all: if not, the frontend is back immediately and
says that F12 on the keyboard helps. And the wait loop itself has a
timeout, so nobody gets stuck even without a load signal.

**The large grid tiles are now the default** — adopted for good on request.
At 1080p that is 10 tiles of 270×361, 79 % of the gallery size. Back to the
old 7×3 grid with `touch /media/fat/frontend/raster_klein`. Run "prepare
thumbnails" once after switching.

---

**I measured on the wrong machine — corrected here, and the bench now
measures it on the device.**

Build 209 moved the picture guard from eight pixels to twenty whole rows. I
established the cost on the development machine: 0.013 ms for 150 kB. The
profile run on the real device then showed **2 milliseconds per look**,
twice per scroll step. The difference is not the CPU but *which memory*: on
the PC that is an array in ordinary RAM, on the device it is the
framebuffer — uncached, across the bus, and worse to read than to write.

The remedy, without giving up detection: only four of the twenty probes are
inspected per look, round-robin. Every probe comes up after five looks —
several times a second while scrolling, and the login greeting stays until
something wipes it. 150 kB per look becomes 30 kB.

So this cannot repeat, there is now **bench section F**: it reads the same
number of bytes once from RAM and once from the framebuffer, states the
factor between them, and then the cost of a real guard look. The number I
got wrong now comes from the device.

**The grid can show large tiles.** The request was "the box art size like
the large ones in the gallery, maybe eight on a screen". Worked out: the
grid area at 1080p is 1652×741 points, and only *one* row of 342×456 fits
in it. With two rows the tile becomes 270×361 — 79 % of the gallery size —
and ten of those fit:

```
small   7x3 = 21 tiles,  cover 176x235
large   5x2 = 10 tiles,  cover 270x361      (gallery: 342x456)
```

So ten rather than the hoped-for eight. It is computed the way portrait has
been since Build 176: the tile *size* is fixed, not the *count*. On 720p it
becomes 180×241, on a CRT 53×71, portrait 298×397.

The price, named honestly: 270×361 is a new box size, and the thumbnail
store keys on size. Run "prepare thumbnails" once after switching it on.
Off by default:

```
touch /media/fat/frontend/raster_gross     # on
rm    /media/fat/frontend/raster_gross     # off
```

**The gallery-from-grid-tile experiment is gone** — verdict at the TV:
"looks bad". Upscaler and all branches with it; a dead switch is worse than
none.

**For quitting, the cause is now established.** Three injected F12s, MiSTer
at 6–7 % load each time, "the OSD did NOT arrive" three times. So the
instrument from Build 166 works correctly — what fails is the *injection*,
while F12 on the keyboard does open the menu. The proper fix goes through
MiSTer's own command channel, whose formats are now known; which one
fetches the menu is not yet established, so it is not built. What this
build does: the dead end becomes an instruction. If the handover finally
fails, the console says to press F12.

---

**The picture guard never found the login prompt, because it was looking
at eight single pixels.**

That is the whole explanation for a nuisance that ran from Build 198 to
208. The guard has compared correctly since Build 198 — against what we
last wrote ourselves, which is why it has no false alarms. It just looked
at *eight pixels*. A picture switched away entirely it finds at once (15
of 15 probes were foreign on the user's device). But real text is made of
thin strokes, and the chance that one of eight points lands on one is
almost nil.

The probes are now **whole rows**: up to row 96 every eight rows — a
console text line is sixteen pixels tall and can no longer slip through —
and spread over the full height below that. Instead of 32 bytes it now
inspects 150 kB, 4800 times as much picture, and one look costs a measured
0.013 ms. The test makes the case with 200 prompts at random positions:

```
found out of 200 prompts:  row guard 200,  eight points 0
```

**One wrong turn is documented rather than hidden.** I first moved the
guard into C — 150 kB per look looks expensive. The measurement says
otherwise: 0.0158 ms in C against 0.0126 ms in Python. Python is even
marginally faster, because a slice comparison on a byte array *already is*
a `memcmp`; the Python overhead is per probe, not per byte. So the C part
came back out, bindings and fallback with it — the guard now has one
implementation that cannot drift. The numbers are in the source so nobody
"optimises" it again.

**What did belong in C** are the two places Python has to touch per
*pixel* and per *row*:

| | before | now | |
|---|---|---|---|
| Counting foreign output | 0.813 ms | 0.027 ms | 31× |
| Clearing an area (340×792) | 0.276 ms | 0.070 ms | 7× |

The counting has been running mid-scroll since Build 208 — 48 rows by 512
columns is 24576 comparisons. The clearing is the item that showed up in
the log as `bg=11` out of 85 ms per scroll step. Both keep their Python
version as a fallback and as a bit-exact reference in the test.

`libdragend` is therefore version 4. An old file reports 3, is rejected
with a log line, and the work is done in Python — so a half-applied update
breaks nothing, it only gets slower.

---

**The login prompt while holding a key: the watch was never running at
exactly that moment.**

Reported: "the login prompt pops up again when I scroll down in the list
view with the key held."

The cause has been half-written in our own comment since Build 199: the
main loop's idle branch is skipped while input is pending. So while a key
is *held*, everything built against the prompt was absent. Build 199 moved
only **one** remedy onto the per-action path — rewriting the topmost rows.
And that is not enough: the login process's greeting is taller than those
rows. The watch that detects the prompt *anywhere* on screen stayed in the
idle branch. It now runs once per action too, with its own throttle —
measured as one check per twenty key steps in a second.

The delicate part is the *order*, and the source says why: the watch
compares screen against drawn picture, and while scrolling those two
diverge outside the copied band. Checked earlier, it would have read our
own not-yet-copied rows as foreign text — the Build 151 flicker, back
again. So it checks *after* the header rows are refreshed, since those
have just re-copied exactly the area it looks at.

**And the F9 finding is unambiguous: it is not our picture.** Five times
"0 pixels, threshold 120". Our picture stands untouched in our own
framebuffer; MiSTer is simply showing a different display layer. Neither
the watch nor the picture guard can ever repair that — both only know our
own memory. The switch has to go through MiSTer itself. Which way that is
will not be guessed; measurements on the device are on their way.

---

**F9 on the keyboard is now noticed — and attract mode stops building
thumbnails of its own.**

Reported: "F12 gets me to the OSD, that still works; then I press F9 and
the frontend should come back, but I'm stuck at the login prompt" — plus
the decisive addition: "if I press F12 again at the login prompt, I'm back
in the frontend."

Our own source has said since Build 150 what triggers that prompt: *any*
F9 wakes the login process on tty1, and it writes its "Welcome to MiSTer …
login:" into the very framebuffer the frontend draws into. For its **own**
F9 at startup the frontend therefore cleans up afterwards. For the
**user's** F9 that never happened, for a simple reason: F9 is deliberately
mapped to *nothing*, because MiSTer needs the key for switching the
display — so the keypress never reached the frontend at all. It is now
recorded (and still does nothing), and the same cleanup that has worked
since Build 150 is armed.

Whether that is enough is not claimed here. His log contains **not a
single line** during the whole F12/F9 sequence — neither from the standing
watch nor from the picture guard. That leaves two possibilities: the
prompt is in our framebuffer and the watch counts too few pixels, or it is
*not* there at all and MiSTer is simply showing a different display layer
with our picture intact underneath. That F12 returns to the frontend
rather than opening the OSD fits the second. On exactly this hunt I took a
wrong turn four times in Builds 146–149, because an observation became a
cause — so nothing is guessed here: the build writes the pixel count to
the log. The next log line decides.

**Attract mode takes the game list's cover box.** It used to have its own
— 50 % of the width, 72 % of the height, so 960×777 at 1080p. The
thumbnail cache carries the box size in its key, which means the screen
saver computed and wrote a private, otherwise unused thumbnail for *every*
game it showed. The cover column yields 697×771 — nearly the same height,
and height is the limit for portrait covers anyway. Visually almost
nothing changes; it now reads the file the game list already has. The
badges on the main page are unchanged.

**New, to try out: the gallery from the grid tile.** Gallery-large
(342×456) and grid tile (176×235) sit close together, a factor of 1.94. If
the gallery takes that same tile and merely shows it bigger, a second file
per game disappears and switching between the two views is warm
immediately. The price is nearest-neighbour upscaling, so a visibly
coarser picture — only your eye at the TV can decide that. Hence a switch,
**off** by default:

```
touch /media/fat/frontend/galerie_kachelquelle     # on
rm    /media/fat/frontend/galerie_kachelquelle     # off
```

Without the file everything is line for line the state of Build 206.

---

**A half-applied update no longer leaves the frontend dead with a
traceback — and the fault was in how I ship it.**

At a friend of the user's, nothing started at all after an update:

```
Traceback (most recent call last):
  File "/media/fat/frontend/frontend.py", line 218, in <module>
    from fe.settings import (
ImportError: cannot import name 'artbox_aufschub_aus' from 'fe.settings'
```

His `frontend.py` knew the name, his `fe/settings.py` did not. The name
arrived in **both** files in the same build — and my build packages only
ever contain the *changed* files. A package carrying `frontend.py` but not
the matching `fe/settings.py` is therefore only safe if every earlier
package is already installed. Skip one and you get exactly this crash.
That is not a user error, it is a packaging error of mine.

Two things against it:

**The crash is now an instruction.** A safeguard already existed — the
frontend has long compared by name whether the parts match and printed
what to do instead of crashing. It simply never got its turn: a missing
name in an import dies *before* a single line of our own code runs. A
hook at the very top of the file — ahead of the first import — now closes
that gap for all thirty-odd imports at once.

Importantly, **everything else is passed through untouched.** A genuine
programming error still looks like one — a hook that catches too much
turns every future fault into a misleading update instruction. That is
verified against a real, reconstructed mixed state on disk, not just
against the function.

**And there is a complete package again.** For anyone who did not follow
every intermediate step, a full package is the safe route; incremental
ones are for those who were there without gaps.

**The switch to JPEG made scrolling slower first — that is fixed, and the
mistake was mine.**

After the switch the measured figures were worse than before:

```
before   down/S1  69x mean  72 ms (max  192)
after    down/S1   7x mean 492 ms (max  750)
         right/S1 59x mean 265 ms (max 1831)
```

Reading was not the problem; the rewriting was. Old thumbnails are
rewritten to JPEG when read, and that goes through a helper which starts
**its own thread per call**. Its own description states expressly that
this is only acceptable because it happens "only when writing away a
freshly computed thumbnail (not on every scroll step)". That is exactly
the assumption I had broken: while scrolling, every step started a thread
that packed, JPEG-encoded and dragged a directory scan along with it. On
two weak cores that competes directly with the drawing — and for the same
SD card.

I had read that description while building and still walked into it.

Two brakes now:

- **Only at rest.** Nothing is rewritten while you are navigating. The
  move happens when there is slack anyway.
- **At most one rewrite every two seconds.** Not even at idle should this
  become a storm.

With 97,000 entries the migration thus becomes a matter of normal use over
weeks — and is meant to be unnoticeable. Reading itself is as fast as
before; only the rewriting is throttled.

**The bench now answers a question that was already answered wrongly once
— on the development machine.**

When the list rolls on while scrolling the main menu, there is no light
drawing path: a full rebuild runs, `rows=77` in the user's log. The
obvious remedy would be to shift the already drawn block up by one row in
memory and only set the newly exposed row.

That existed (build 96) and was removed again (build 102), with
measurements — and with a comment that sits there expressly "so that
nobody (myself included) builds the same idea a second time in six
months". I had just proposed it for the second time; the comment worked.

One number in it is suspicious though: **2.04 ms for a full page build**.
On the user's device the same build costs 77 ms. Those are
development-machine figures, and there the ratio between setting text and
moving memory is the other way round — text is cheap, the copy expensive.
On a weak ARM CPU it is reversed. Recomputed with the device's numbers:
**8.5 ms copy + 13 ms for two rows against 77 ms** for the full rebuild.

So what was built is *not* the feature but the measurement: a new bench
section measures the three **ingredients** separately — full rebuild,
shifting the block, one category row — and writes the arithmetic out in
the open. Each individual measurement is simple enough that its
correctness is not in question, and the decision follows from the
arithmetic instead of from a hunch. It draws into the buffer only, never
to the screen.

Locally it reproduces build 102 cleanly: the shift alone costs 0.855 ms
and is therefore **more expensive than the entire full rebuild**
(0.479 ms). Whether that also holds on the device is what the bench will
say there.

*Two mistakes of my own along the way, both caught by tests:* with a
stopped clock — the test harness freezes it — the section turned three
zeros into "it does NOT pay off", i.e. a verdict from missing data. And
with an unreadable category tree it *aborted* instead of reporting
"skipped" and leaving the rest of the report standing. Both fixed, both
now covered.

**Opening a folder was 80 % cover loading — and the cause was an
assumption that was measured correctly and then quietly went stale.**

A stutter on opening was reported: 476 ms on average, 1769 ms at worst. A
profiling run on the device broke it down:

```
_draw_page_items_impl        241 ms
  draw_art_panel             197 ms
    get_scaled               136 ms
      _thumb_cache_get       132 ms
        3x read()             66 ms   ← reading from the card
        zlib.decompress       64 ms   ← unpacking
```

The whole opening was the cover. And the comment at exactly that spot
held the assumption that had covered this for years: reading a cache file
costs **5.9 ms**. That was correctly measured back then — at the box size
of the time. At 1080p it has become 132 ms, twenty-two times as much.
Nobody did anything wrong; the number outgrew its frame along with the
covers, and because it sat there as a comment, it kept reassuring.

Thumbnails are therefore now stored as **JPEG** instead of zlib-packed
raw pixels — the file gets three times smaller, and the unpacking is done
by libjpeg in C rather than zlib against half a megabyte.

Three things deliberately *not* done across the board, all three measured
on real material (320×420, the HDMI box size):

| Image | raw | zlib | JPEG 97 |
|---|---|---|---|
| real badge `3DO.art` | 525 KB | 111 KB / 2.06 ms | 38 KB / 1.3 ms |
| smooth painted cover | 525 KB | 42 KB / 1.03 ms | 12 KB / 1.0 ms |
| noise (boundary case) | 525 KB | 363 KB / 3.10 ms | 360 KB / 3.3 ms |

- **Small images stay lossless.** Below 64 KB packed there is nothing to
  gain.
- **And it has to pay off.** The last row is why: there JPEG saves 3 of
  363 KB and unpacks more slowly. Anything that does not save at least
  half stays lossless. Both sizes are on hand when writing, so the
  decision is free.
- **Quality 97, not 92.** Measured against our own badges, because they
  are the hardest thing going through JPEG here — large areas, hard
  edges, lettering. At 92 individual edge pixels land up to 31 of 255 off,
  a faint ring you *can* find. At 97 it is at most 12 and 0.37 on
  average — below anything a screen shows. Costs 14 KB per image and is
  worth it.

**Nothing has to be rebuilt.** Both formats live in the same file and the
header decides — just as it already does for the "original fits" marker.
Old files are still read, and any large enough one is rewritten as JPEG
*on the side*. Each entry pays the old cost exactly once; with 97,000
entries that is the difference between a migration run and none at all.

Also: the cache file is read in **one** `read()` instead of three — 66 ms
in the profile.

*What I had to correct in myself:* my first test image was a generated
pattern, i.e. high-frequency noise — the worst case for JPEG, and
something no cover on earth looks like. The test reported "factor 1.1",
which would have been the wrong conclusion from the wrong image. With
real material from the repo it is 111 → 38 KB. And my first estimate of
"132 → 30 ms" was too optimistic; realistically it is about half, not a
quarter.

**A symlink loop can no longer hang the library scan.** The prompt came
from Degauss, which had to fix the same thing in v0.9.0 — but on
checking, ours was in worse shape, and *that* is the finding. The top
level had long been protected; the recursive descent was not at all:
`os.path.isdir()` follows symlinks, so a single link pointing upwards
(`games/SNES/alles -> /media/fat/games`) made the scan circle until
Python gave up. With 97,000 entries that hits the worst possible moment —
rebuilding the library.

The check is now against the **ancestors** of the current path, not
against "seen before". The difference matters: a global set would also
have skipped a folder that legitimately appears twice (two links to the
same collection), quietly swallowing games. Only what already occurred on
the way *here* is a loop. Plus a depth cap of 24 as a second belt, and
every skipped spot is logged once — a silently omitted folder is exactly
the kind of fault you notice only when games are missing.

And it costs almost nothing: `realpath()` is expensive but is only needed
for **symlinks**. An ordinary subfolder cannot form a loop; its real path
is the parent's plus the name — computable without a single system call.
In the test: twelve subfolders, exactly **one** `realpath()`, for the
starting folder. All verified against a real loop on disk, not a mock.

**And in the system menu it still appeared — because these are two
different faults.** Reported: scrolling down in System → Display & sound
still brought the login greeting. The difference is measured:

- **Takeover** — MiSTer re-initialises the framebuffer, *every* pixel
  changes. The picture guard finds that reliably with eight probes.
- **Text** — the login greeting is just a few rows of letters. In a test
  with 2669 pixels set across rows 8–48 the guard did **not** find it:
  the probes sit between the glyphs. More probes cannot cure that, it
  would stay luck.

For the text case the right remedy has existed for a long time — simply
rewrite the topmost rows regularly, without detecting anything. It only
sat in the idle branch of the main loop, and that branch is skipped as
soon as input is pending. Which is exactly why the greeting came through
while a key was **held** and never otherwise. It now also runs once per
action; the throttle lives in the method itself (four times a second,
0.8 ms), so calling it more often costs nothing.

*Its test* now computes the real block extent in the source instead of
"nearest preceding `if` plus indentation" — the old technique would have
falsely reported the new call as part of a long-finished branch. That
makes three times this one check had to be sharpened, every time for the
same reason: it estimated where it could have calculated.

**The login greeting while scrolling is a much older fault than it
looked — and the frontend now takes its picture back by itself.**

It was reported after the main menu got faster. I had three
explanations, all wrong; again a measurement decided it. The read-back
checker verifies after every frame that the framebuffer still holds what
we wrote:

```
RUECKLESER: nach 26.9 s steht in 15 von 15 Proben-Zeilen fremder
Inhalt (Zeilen 0,16,32,48,90,180,270,360) - 2 Treffer bei 109 Bildern
```

**Fifteen out of fifteen.** That is something entirely different from
the finding behind the previous repair (two rows at the top, constantly).
Nobody is writing text here — the *whole picture* is no longer ours:
rarely, about once every hundred frames, but completely. And for anyone
with `fb_terminal=1` the **Linux console is the layer underneath** —
which is why it is the login greeting that appears and not something
else.

> *Addendum, measured:* the cause given here at first was that MiSTer
> re-initialises the framebuffer during operation. **That was wrong.**
> The user's `dmesg` shows `MiSTer_fb` lines only at startup (12:47:54
> and 12:48:12), while the guard's repairs happened at 12:49:09, 12:50:39
> and 12:59:34 — not one re-initialisation among them. The real cause is
> in the `inittab`:
> `console::respawn:/sbin/agetty --nohostname -L tty1 linux`. The agetty
> on `tty1` had PID **2725** while the one on `console` had 1126 — so it
> had restarted, and a fresh agetty **clears the screen** and writes its
> greeting. Clearing the console produces no `dmesg` line, but it does
> explain why all fifteen probe rows were foreign. The guard is still
> right and still useful — it takes the picture back whoever removed it.
> Only the reasoning was guessed, and that belongs corrected rather than
> quietly replaced.

That also settles what speeding up the main menu really did: every
scroll step used to copy 804 of 1080 screen rows, so such an outage was
three quarters painted over within 80 ms and went unnoticed. Now it is
120 rows, and the rest stays while a key is held. **The fault is older**,
it was merely covered up by accident — at 85 ms per scroll step as the
involuntary price.

The remedy exploits the fact that our buffer stays intact: nothing needs
redrawing, everything just needs copying once. After every partial flip,
eight pixels on screen are checked against **what was last written** —
not against the buffer, which legitimately runs ahead of the screen, and
that distinction is the entire reason there are no false alarms. If one
pixel does not match, someone else was at work, and the picture is
copied in full. Two of the eight sit in the topmost rows, where the
greeting appears.

Measured, the check costs **0.001 ms per frame** (0.8 %). The repair
itself only happens in the real case and is capped at five times per
second — if MiSTer wipes continuously, every partial flip would
otherwise become a full-screen copy and scrolling would end up slower
than before. How often it happens appears as `BILDWAECHTER:` in the log.

So the stopgap can go again:

```
rm /media/fat/frontend/artbox_aufschub_aus
```

The guard can be switched off with
`touch /media/fat/frontend/bildwaechter_aus`.

**The latency tally now names every action separately.** It used to be
one mean across everything:

```
LATENZ-BILANZ: 125 Schritte, Mittel 126 ms, schlechtester 205 ms (right)
```

That line answers no question. It mixes a 6 ms scroll step in the main
menu with a view switch that rebuilds a whole page — and so it could not
even show whether the change below it had taken effect at all. A second
line now comes with it:

```
LATENZ-JE-AKTION: ok/S1 1x Mittel 400 (max 400) | right/S1 4x Mittel 150
                  (max 150) | down/S0 21x Mittel 6 (max 6)
```

Per action **and page**, because the same key triggers entirely
different work in the main menu and in the game list. Sorted by the
mean, not by the outlier — what is wanted is whatever is constantly too
slow. The step count is included, because a mean over two steps is not a
statement.

That is the fourth measurement I had to sharpen today, and all four had
the same cause: they summarised what you need separately.

**Plus a single switch for the deferral below.** It was reported that
the login greeting flashes up again while scrolling with a key held.
Whether that is caused by the deferral could not be measured with
"covers immediately" — that switches two things at once. Hence:

```
touch /media/fat/frontend/artbox_aufschub_aus
```

That restores exactly the pre-change behaviour in the main menu, and
nothing else. Without the file the deferral stays on.

**The main menu now scrolls noticeably more smoothly — and the very
line that measured it buried a plan of mine.** The measuring tool from
v4.6 produced this eight times in a row in the main menu, with a
direction key held down:

```
RUCKLER: 85 ms busy (zeichnen=82 rest=3
         | davon bg=11 rows=4 art=17 flip=50)
```

`rest=3` means: nothing is being waited for, computed or managed — it
is being painted. That settled the planned decoupling of input and
drawing **before** it was built. It would have gained nothing here.

The breakdown shows that all three large items have *one* cause: the
logo column on the right. It is cleared (11 ms) and redrawn (17 ms) on
every single scroll step — and because the framebuffer can only be
copied in whole screen rows, the copied strip has to span everything
between the two changed text rows on the left and that column on the
right. 120 rows become 804, and that copy is too large to still fit
into one display change: it waits for the next one (50 ms). The two
rows that scrolling is actually about cost 4 ms.

So while a key is **held**, the logo now stays as it is and is brought
up to date as soon as the cursor comes to rest — exactly how the game
list has done it since build 96. The copied strip shrinks from 804 to
120 rows and drops below the threshold above which the display change
has to be waited for at all. A **single** key press is unaffected: the
logo appears immediately there, as before. Anyone who has "covers
immediately" switched on also keeps the old behaviour.

*What nearly went wrong:* the fast page build does not clear the logo
column — it may skip that, because all badges are exactly the same size
and the new one fully covers the old. Except for a category with **no**
badge: there a narrower placeholder appears instead of an image, and
the edge of the old card would have been left behind. Until now that
could not happen, because the clearing ran on every step. The test does
the arithmetic: 58,131 pixels would have been wrong.

---

## v4.6 — Kernel 6.18, and six explanations that a measurement outlived

A release in which almost nothing was guessed. The jump to kernel 6.18
brought three faults to light, a reported twitch used up six
explanations before the right one was left, and two of the faults found
had been sitting in our own source for months — they only became
visible once someone measured.


**The login greeting that flashed up while scrolling is gone — and
this time the cause is known.** Reported after the kernel update: after
50-60 seconds the login greeting flashes through, then irregularly
again and again. Three rounds of suspicion went to the wrong place. A
measurement settled it — on request the frontend checks after every
frame whether what it wrote is still in the framebuffer:

```
RUECKLESER: nach 104.6 s steht in 2 von 7 Proben-Zeilen fremder
Inhalt (Zeilen 0,32) - 10 Treffer bei 21 Bildern
```

Ten hits in twenty-one frames, **only in rows 0 and 32** — the other
five probes stayed clean. So something does write into it, but only at
the very top: the text console that MiSTer renders itself. Our own
console machinery is thereby cleared; the greeting appeared with it
switched off too.

The remedy is the simplest one available: the top 64 rows are simply
written again, four times a second. On 1080p that is 491 KB, about
0.8 ms — and it does **not** hang off the machinery switch, because
the cause is not ours.

**And then I stopped retrofitting path by path.** First the main page
was missing, then the grid and gallery views — each time the remainder
sat at the full duration, each time another path got instrumented. Yet
there is one place every drawing path goes through, and it was already
timing itself. The line now carries `zeichnen=` as a top-level item —
complete, whatever the view — with the individual items as its
breakdown. One line now answers the question that matters: is the time
in drawing at all, or outside it?

**And it found the next gap immediately — in the main menu.** With
the new remainder in place the log showed eleven identical lines,
`82 ms busy (bg=0 restore=0 rows=0 art=0 flip=0 rest=82)`: the entire
cost unaccounted for. The main page was the only one never measured at
all — neither its fast navigation path nor its full build. That is
what the remainder is for: it reports the gap itself instead of hiding
it behind plausible numbers. Both paths now report.

**The stutter breakdown was wrong — in exactly the path that runs
while scrolling.** The log showed fourteen identical-looking lines,
`202 ms busy (… bg=20 restore=6 rows=36 art=0 flip=22)`. Those items
add up to 85 ms; where the other 117 went was written nowhere. And
three of the numbers were letter-for-letter identical across all
fourteen while the measured time varied — they were only set on a full
page build and carried over as leftovers on the fast path. The line
looked plausible and led straight to the wrong place. Now every item is
zeroed before each action, the fast path reports its own, and the line
carries a **remainder**: if that is large, the tool says so itself.

**The frontend now measures what you actually feel.** There were two
numbers — how long a draw takes, and how long processing plus drawing
take together. Neither answers the question that matters: *key pressed
— when is the picture there?* That one is in the log now, with a tally
every 30 seconds even when nothing stood out. For a **held** key it
counts from when the repeat was due, not from the moment it fired: you
are not pressing again, you are holding — and what you feel is the gap
between steps. This is the groundwork for decoupling input from
drawing; the rework follows, aimed by these numbers rather than by a
hunch.

**The covers from `gamelist.xml` are used too.** It holds not only
year and genre but the image paths as well — and those point at files
Skraper has already downloaded **and matched by the ROM file's
checksum**. That is exactly what our fuzzy name matching has always
been working around; for a curated folder it disappears entirely. The
precedence stays: your own artwork wins, then the `gamelist.xml`, then
the foreign database. An entry pointing at nothing is skipped rather
than mistaken for a cover.

**`gamelist.xml` is now read.** Anyone who has curated their ROM
folder with Skraper, ScreenScraper or a similar tool has a
`gamelist.xml` in EmulationStation format sitting there — year, genre,
player count, publisher and a description. Exactly what the frontend
otherwise assembles from its own table and the foreign database. If
it's there it gets used; if it isn't, nothing changes. No tool, no
download, no preparation. The precedence is deliberate: your own data
beats the `gamelist.xml`, which beats the foreign database — and only
gaps are filled, nothing is ever replaced. The file is read in chunks;
a list with 10,000 entries is easily 20 MB, and that does not belong
in memory all at once on a 1 GB device. Turn it off with
`touch /media/fat/frontend/gamelist_aus`.

**The bench now knows three states instead of two.** Between "cold"
(the thumbnail has to be computed) and "warm" (it's in RAM) the one
case that matters most while scrolling a large collection was missing:
**the thumbnail is on the card but no longer in memory** — evicted, or
the frontend was restarted. Read, decompress, insert. That number was
nowhere, and it is precisely the one that decides how the device feels
day to day.

**The installer was overwriting itself.** Reported by a user during
installation: `syntax error near unexpected token 'fi'`, mid-run. The
file was fine — the fault appeared only while running. The script being
executed lives in `/media/fat/Scripts`; bash reads it in chunks and
remembers its position in the file. A `cp` writes into *that same*
file, so different content suddenly sits under the remembered position.
That it only happened sometimes fits: it depended on whether the file
differed at exactly that spot. All three installers now write alongside
and rename — a rename only swaps the directory entry, leaving the
running script untouched.

**The RetroAchievements fetch ran twice at startup.** A long comment in
the source explains why that fetch was moved to a background thread: it
held the start up by as much as 3.5 seconds with the screen dark. But
the old, blocking version was still sitting forty lines above it. Both
ran. The improvement the comment describes never actually happened. It
surfaced through measurement, not through reading. Now it is what the
comment says it is.

**The frontend now notices when its own parts don't match.** On one
device `frontend.py` from build 184 sat next to an `fe/art.py` older
than build 180 — copied in by hand, that one file only. The crash came
not at startup but on the first press of an arrow key, and on screen it
looked like *"the frontend quits and I end up in the OSD"*, i.e. like a
kernel or display problem. It cost an hour of searching in entirely the
wrong place. At startup the frontend now checks once whether
`frontend.py` and the `fe/` package fit together; if something is
missing it says plainly **what** is missing, **since when** it belongs
there and **how** to fix it. It does not abort — a frontend that
refuses to start because of this check would be worse than the problem.

**The boot logo is back on kernel 6.18.** Reported as *"I see the OSD
a bit longer, then briefly the login prompt, then the frontend — the
boot logo doesn't show any more"*. The fault was not the logo but the
order: before the boot animation the frontend waits for MiSTer to hand
over the screen — painting a logo into a framebuffer nobody is looking
at is wasted time. But that handover is triggered by the F9 retries,
and those run from the main loop, which only starts *after* the boot
animation. So we waited for someone to knock while keeping our own
hand still. On 5.15 it never showed, because there the first F9
landed. The wait loop now retries by itself, and its ceiling goes from
6 to 12 seconds. Press a key and you wait not at all; get the handover
straight away and you notice nothing.

**Kernel 6.18: startup now holds on by itself.** After the MiSTer
Linux update the old report came back — *"I'm stuck in the OSD and
hear the frontend's music"* — plus a login greeting that reappeared
after 20-30 seconds of idling and stayed until the next key press. The
cause is the same as on quit: **a single F9 no longer lands reliably
on this kernel.** MiSTer re-initialises the framebuffer several times,
and knocking before that is knocking at a door that does not exist
yet. So on **kernel 6 and newer the frontend switches the console
machinery on by itself**: the F9 is repeated, a watch wipes foreign
output away, console blanking stays off. On 5.15.1 nothing changes.
Either side can be forced with `konsole_mechanik_an` or
`konsole_mechanik_aus`, and the log says which way it went.

**The twitch at full resolution disappeared with that same kernel
update.** It was never the frontend. Six explanations had been
measured and discarded before that — input leak, skipped vsync, memory
bandwidth, the cover path, a second framebuffer page and foreign
writes; the final measurement showed that over 294 seconds **not a
single byte** changed in our framebuffer while it visibly twitched.
The instruments built for it stay in place (`flip_haeppchen`,
`flip_rueckleser`, `fb_wacht.py`), all off by default.

**Hunting the twitch: four explanations ruled out.** At full
resolution MiSTer's own menu picture flashes through eight times a
minute for one or two frames, always close to a scroll step, never at
half resolution. Four theories have now been **measured and
disproved**, each of them plausible:

* *Our input reaches MiSTer and wakes it.* It wakes no more often
  while scrolling than when idle.
* *Skipped vsync.* Full frames have waited without exception since
  v2.2.
* *The memory bus is saturated by writing 7.9 MB in one go.* With the
  `flip_haeppchen` switch (16 chunks, 500 µs pause) the transfer took
  34 ms instead of 12.6 — three times as spread out, and the twitch
  was unchanged.
* *It is the covers.* It twitches in categories without a single
  cover too.

Two possibilities remain, and they exclude each other: someone
**writes** into the framebuffer, or the display layer is **switched
away**. Two tools answer that, both **off by default** and both
without any effect on the picture:

* `flip_rueckleser` — on every write the frontend remembers eight
  rows and checks on the next frame whether they are still there. A
  difference means *written*; no difference while it visibly twitches
  means *switched away*. Every 30 seconds it writes a tally to the
  log even when nothing happened — otherwise its silence would not
  say whether it found nothing or never ran, and a tool that only
  speaks on success can confirm a theory but never disprove one.
* `fb_wacht.py` — the same question without a running frontend, using
  a test pattern in the framebuffer. It also works out whether there
  is room for a second page there; on the DE10-Nano there is not,
  which rules out page flipping as well.

The chunked transfer stays as a switch so the measurement can be
reproduced: 56 combinations of sizes and chunk counts are bit-identical
to the previous path.

---

## v4.5 — CD games in folders, a C module, a PC tool

**Grid covers did not load in at 1080p.** Found through a video from
SuTe: the grid stayed nearly empty, a cover appeared only on the tile
you stopped on, a page turn emptied everything again, and the gallery
often lacked its big cover. His `--bench` showed his device is not
slower — the image chain is within 1–2 % of a second device. There
were three faults in the flow: the idle redraw painted only two tiles
in the grid, so finished covers for the others sat on the card and
never showed; a key press cancelled the jobs sent to the worker
process but left their wait markers behind, after which the main loop
redrew endlessly while idle; and the emergency brake took the worker
for hung after two seconds although it had 21 tiles to work through —
then the drawing path computed them itself, and for 100–500 ms per
tile nothing responded. At half resolution the covers are small enough
that none of these faults came into play. *Correction:* an earlier
version said here that this was the twitching. That was wrong — the
three faults are real and fixed, but the twitch also occurs in
categories without a single cover.

**The frontend measures itself: `--bench`.** Every number in this
project since build 73 was hand work — set the profile switch,
scroll, `grep PERF`, type it up. That yields numbers for one device
on one day; nothing could be compared between two machines.
`python3 frontend.py --bench` now runs one fixed sequence: startup
time (also **per game**, so 2,000 and 97,000 games stay comparable),
full page build and time per scroll step across all three views on
both pages, the raw frame transfer, and the whole image chain —
downscaling in C versus Python, packing, writing and reading a
thumbnail, decoding a PNG. The trick is in the test image: it is
**generated** rather than read from the card, and the sizes are
fixed, so two devices really do measure the same thing. What cannot
be compared in principle — a real cover file — sits in its own
section with exactly that caveat next to it. The run **writes
nothing to the SD card**; what it has to write in order to measure
goes to a temporary folder that is removed afterwards. Report on the
console and in `/tmp/dragend_bench.txt`.

**The first bench run on real hardware convicted the bench itself
first.** Five faults, all in the measuring tool, none in the
frontend — the worst: the run **did write to the card**. Drawing
computes covers, and a computed cover gets written out as a
thumbnail, so the promise in the report was untrue. During a run the
thumbnail cache now points at a temporary folder — the promise holds
again, and every device really does start cold on the cold pass.
Also: writing a thumbnail was measured at compression level 6 while
the frontend has used level 1 since build 154 (1,176 ms was reported
for something that takes half as long); the cover search expected a
list where a folder tree stands, and so reported "no cover found" on
a card with 30,064 games; the test image took 25.5 seconds, two
thirds of the whole run, purely as preparation — now about one
second; and the per-step figure lumped drawing together with
computing covers. **Cold and warm are now reported separately**,
with the honest note that cold is the upper bound and not everyday
use: while scrolling for real, the frontend skips the cover column.

**And the second run found the biggest fault — on the screen, not in
the file.** "The bench always ends up in Super Game Boy, then
nothing happens, no covers scroll." Exactly so: **which category got
measured was an accident.** The cursor stayed wherever the loop over
the main page had left it — PlayStation on the first run, Super Game
Boy with a single entry on the second. There the selection never
moves, the picture never changes, and what gets measured is a still
image. That also explains the three figures 52.98 / 52.97 / 52.99
from that run: three completely different drawing paths, identical
to the hundredth, because none of them had anything to do. The
largest category is now chosen **deliberately**, its name and entry
count appear in the report, and a too-short list gets a warning. Two
further findings: every per-step figure contained the **vsync wait**
(50.0 ms is exactly three frame periods at 60 Hz — what was measured
was the refresh rate), it is now outside the measurement and
reported once on its own; and the cache redirect only applied to the
parent process, because the prewarmer has been a **separate
process** since build 102 — it kept writing to the card while the
parent never found anything in the temporary folder. For the
measurement the drawing path now computes covers itself.

**Folders holding a single game are dissolved.** For PSX, Mega CD and
Saturn, each game usually sits in its own folder because one `.cue`
comes with several `.bin` files. That made the list nothing but folders
— and with no games in it, there was no cover art, no grid and no
gallery. Now the game itself appears in the list. Multi-disc games (two
`.cue` files in one folder) stay folders, because there you do have to
pick. Can be turned off under *System → Options*.

**A C module for the two most expensive image operations.** Scaling
cover art up and down now runs in `libdragend.so`. Measured on the
device: **102 to 143 times faster** (1888 → 18 ms). Covers no longer
trail behind while you scroll. If the library is missing, the frontend
computes in Python as before — it is an option, not a requirement.

**A Windows tool that prepares the thumbnails on your PC.** It connects
to the MiSTer over the network, renders the covers on every core your PC
has, and copies them back. Six hours on the MiSTer become minutes. Lives
in `pc_tools/`.

**Cold boot sometimes ended up in the OSD.** Two days of hunting and
four dead ends. The frontend had no way of knowing whether its own
picture was on screen at all — until it turned out that MiSTer's CPU
load says exactly that: 100 % in the OSD, 1.4 % at the console. After
that it was three lines of code.

**The login prompt stays away.** "Welcome to MiSTer / login:" could
appear at the top of the screen during normal use — while rescanning
the game list, and sometimes just sitting in the menu. The login
process on `tty1` writes into the same framebuffer as the frontend, and
until now that was only cleaned up during startup. On top of that, an
idle frontend usually transfers just a few rows at a time (marquee,
clock) — never the topmost ones, which is exactly where the prompt
sits. A watchdog now checks once a second and clears it within two.

**A race that made thumbnails disappear.** Cache cleanup deleted
leftover temporary files — including ones another thread was still
writing to. The freshly computed thumbnail was gone, "prepare
thumbnails" reported *done* anyway, and the cover still loaded in while
scrolling. A test had flagged this twice since build 119 and it could
never be reproduced; it only became visible once the C module made both
threads fast enough to reliably overtake each other.

**Quitting no longer returned to the OSD.** For two days, *Quit
frontend* left a black screen with a blinking cursor, followed by the
login greeting. Self-inflicted: while reworking the shutdown sequence
the F12 moved to the front, but clearing and releasing the framebuffer
stayed at the end — so we painted over MiSTer's freshly drawn OSD. The
screen now belongs to MiSTer from the F12 onwards, and a test pins the
order down.

**Sharp cover downscaling — for CRTs.** Until now covers were always
averaged: the better picture on HDMI, often not on a CRT, where pixel
art turns to mush. *System → Display & Sound* now switches to
nearest-neighbour — computed in C and four times cheaper than
averaging. The mode is part of the thumbnail cache key, otherwise the
old thumbnail would simply stay; both variants live side by side, so
switching back is instant.

**Core management.** When several versions of a core sit on the card
— the NeXT core easily has four, with telling names like
`scsi_dma_csr_fix` — *System → Options → Cores* now lets you pick which
one a system launches. Previously the frontend always wrote the undated
name and MiSTer decided alone. A chosen version only applies while its
file exists: `update_all` deletes old cores on every run, and a game
that silently stops launching would be the worst trade. Nothing is
downloaded here — that stays with `update_all`.

**Portrait-mounted screens (TATE), first step.** The frontend never
crashed there — it was unusable, because the layout scale depended on
height alone. At 1080×1920 that left **23 characters per line** instead
of the 68 everything is designed around, cutting every game title to a
third. Landscape still uses the height; portrait now uses the width,
the scarce side. That makes 38 characters instead of 23.

**Portrait, second step: how the area is divided.** After the first
step the frontend was usable in portrait, but the layout was still
proportioned for 16:9. Measured at 1080×1920: in the **grid view**,
**993 of 1497 pixels of height stayed empty** — two thirds of the
area the view exists for — and the tile, at 117×156, was the size it
has in landscape on a 720p screen. In the **gallery**, the data
column next to the big cover had **seven characters** instead of 52,
because the cover is sized from the height and in portrait the height
is vast. And the **cover panel** on the list was **68 %** empty
(landscape 11 %) while the list beside it cut titles at 20
characters. The grid now derives its layout from the tile size
instead of fixing it (4×5 instead of 7×3, tile 213×285, height fully
used), the gallery puts the data **below** the cover in portrait — 38
characters instead of 7 — and the list column gets 62 % of the width
instead of 52 %: 24 characters, and the cover is now proportionally
the size it has in landscape rather than larger. Landscape does not
change by a single pixel; the old measurements are pinned as fixed
numbers in the test.

**A colour scheme editor.** *System → Display & Sound → Edit your own
colour scheme*: six colours and the monochrome switch, editable with
the pad, with a preview below showing exactly the elements each colour
appears in. Up/Down picks the row, Left/Right changes it, Enter cycles
R, G and B, ESC leaves without saving. Corner radii and font sizes are
deliberately left out.

**Your own colour scheme.** *System → Display & Sound → Save current
colours as your own scheme* writes the active colours to
`frontend/theme_eigen.json` and switches to them right away. *Custom*
then appears in the normal cycle; you can fine-tune the file by hand. A
broken file simply means "no custom scheme" and never holds up startup.

**The cover cache had no memory limit.** It held 60 images — a
*count*. Since v4.4 covers load at full resolution, and a 1200×1600
scan is 7.7 MB: 60 of those would be 460 MB on a device with about
1 GB. There is now a 48 MB budget as well, built like the proven
eviction of the scaled cache. With small covers nothing changes.

**On kernel 6.18 the first F12 on quit does not land.** That is the
heart of the matter, and it is measured rather than guessed — on a
second device running 6.18.38 the log reads *"MiSTer bei 1% - das OSD
ist NICHT gekommen, fasse nach"*, and one second later *"MiSTer bei
100% - das OSD ist da"*. The frontend therefore checks MiSTer's CPU
load after the F12 to see whether the OSD really appeared, and retries
up to three times. On the old kernel this costs nothing: there the
first measurement reports 100 % straight away.

**The MiSTer Linux update of 2026-09-07 (kernel 6.18) breaks
frontends — this one included.** Rolling back to kernel 5.15.1 fixed
every reported symptom without changing a single line of the frontend.
You can spot it by `fb0: sys_fillrect: framebuffer is not in virtual
address space` in `dmesg`. Degauss, the Zaparoo Frontend and Console
Mode all had to be patched for it too. Dragend now falls back to
mapping the framebuffer through `/dev/mem` when `/dev/fb0` no longer
allows it. And `frontend/kernel_probe.py` measures, on an affected
device and in two minutes, where the problem actually is — that is how
the item above was settled. See the section in the README.

**At startup the machinery from builds 146–166 is switched off again.**
Eleven builds had piled up there; every change had a reason, but
together they got in the way more than they helped. The default is back
to: **one** F9 at startup, no watchdog, no touching the cursor or
screen blanking, boot logo straight away. Only the exit measures —
because there it is proven that one F12 is not enough.

**Nothing was deleted.** The machinery from builds 146–166 comes back
with one file: `touch /media/fat/frontend/konsole_mechanik_an`. Its
reasons were real and measured — above all "I'm in the OSD and I can
hear the frontend's music". If that returns, the answer is a command
rather than a build.

**Everything that writes to the text console goes through a single
place** (cursor, screen blanking, the watchdog against the login
prompt). It used to be six scattered ones, which made it impossible to
either inspect or switch off.

**The boot logo waits until someone can see it.** It was being drawn in
full — our framebuffer just wasn't on screen yet. It now starts once
MiSTer is demonstrably asleep.

**Startup is fast again, saved filters included.** A single saved
filter cost a measured 2.2 seconds — not the filtering itself (measured:
8 ms for 1800 games) but the tables read from the card for the first
time while doing it. That now happens in the background, while the game
list is being scanned.

**Also:** filter the list by genre, year, player count and developer
(Tab, or Select+L2/R2); game descriptions in the gallery view; eleven
German hint lines were invisible on CRT; thumbnails are written twice as
fast; scrolling no longer touches the SD card on every step.

## v4.4 — Views, artwork sources, speed

**Three views, everywhere.** Both the game list *and* the main page
switch between list, grid and gallery — permanently via the menu, or
just for the open category with F10 / Select+Y.

**ROMs inside ZIP archives** are found and launched without anything
ever being extracted.

**A second source for cover art:** if the artwork database sits under
`/media/fat/docs`, it gets used too. Your own artwork still wins. Covers
load at full resolution instead of being cut down to one box size.

**Noticeably smoother.** A real profiling run on the device turned up
four brakes: game descriptions cost 159 of 259 ms per page build, the
grid copied the whole screen on every step, each scroll step read from
the SD card five times, and downscaling a cover took twice as long as
it needed to.

**Fixes you can see:** red and blue were swapped in every thumbnail; at
half menu resolution all cover art disappeared; achievement popups were
invisible in grid and gallery; the offline installer could not find its
own package.

## v4.3 — large combined release

Rainwave internet radio as a second music source, a volume control, an
eight-step first-run wizard, SNES Tracker and SMW Hacks as their own
categories, update notifications via GitHub, the "Zufalls-Zock"
random pick, more hidden achievements and seasonal decorations.

Plus a dozen fixes — among them: `(Unl)`/`(Pirate)` ROMs were wrongly
discarded, a stale scan cache survived changes to the filter logic, and
the clock stayed wrong for the whole session if the first sync failed
and RetroAchievements was not set up.

## v4.2 — clock stayed wrong for some users

The retry for a failed time sync only ran through the RetroAchievements
mechanism — anyone without RA got no second attempt at all. There is now
an independent path.

## v4.1 — volume control

For music and menu sounds together (0/20/40/60/80/100 %), new menu entry
under *Display & Sound*. Applies to MP3 and Rainwave radio alike.
Contributed by TheRealSutefan, tested on real hardware.

## v4.0 — batch of feedback

F11 now really launches a random game instead of just moving the
selection. Titles no longer get cut off on CRT; they shrink instead. The
attract mode delay is configurable (30 s to 15 min). System menu
reorganised.

## v3.9 — batch of feedback

Games outside `/media/fat/games` are discovered dynamically (network
shares, USB numbers above 5). ROM hacks and randomizers are no longer
treated as junk. All region variants of a game stay selectable. F10 to
leave a game works reliably.

## v3.8 — Rainwave internet radio

A second music source next to local MP3s, five stations, track titles
via the public API. Feeds the stream overlay too.

## v3.3 to v3.7 — the Esc exit, in four attempts

Leaving a game did not work at all on some keyboards. Three fixes missed
because they were built on guesses rather than data. The real cause
showed up only in a log file from the affected machine: a mechanical
keyboard registers three HID interfaces under the same name, and the
keystrokes went through one other than the monitored one. All of them
are watched now.

## v3.2 — consolidated

Default boot animation, text-truncation and scrolling fixes across nine
info screens (found with actual CRT photos), trophy room rebuilt, RA
achievement showcase sped up.

## v1.1 to v3.1

The build-up phase — from the first game browser through cover art,
music, gamepad control, RetroAchievements, the playtime tracker and the
trophy room to CRT support. Listed individually in the
[archive](docs/CHANGELOG_ARCHIV.md).
