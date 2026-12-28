DRAGEND OSD - BETA 4                                (Deutsch: LIESMICH.txt)

Dragend replaces the menu of the MiSTer: after power-on you are in Dragend
right away, the MiSTer menu looks like Dragend, and HDMI and a CRT can run at
the same time if you like. All menu entries are those of the original.

This is a BETA: new and tested on few devices. The original stays on the card
and takes over if something goes wrong.

SETTING IT UP
  Scripts > Frontend_Install asks you about it. If you already have Dragend:
  Scripts > Frontend_OSD_Beta. The MiSTer restarts afterwards.
  Updates come with every Dragend update. Your switches are kept.

BACK TO THE ORIGINAL
  - Just for now: set System > Start & updates > Dragend OSD to OFF, or run
    Scripts > Dragend_OSD_Test.
  - No longer at power-on: set System > Start & updates > Dragend OSD at
    power-on to OFF, or run Scripts > Dragend_OSD_Autostart.
  - Remove it completely: Scripts > Frontend_OSD_Beta. Dragend itself, your
    games and settings stay.
  - EMERGENCY, on a PC: delete the folder dragend_osd on the SD card. After
    that the MiSTer starts as always. What is left in user-startup.sh and in
    MiSTer.ini does no harm.

THE SCRIPTS (the first four switch on when run once and off the next time)
  Dragend_OSD_Test         switch over until the next power-off
  Dragend_OSD_Autostart    start right into Dragend at power-on. Already
                           switched on when you set it up.
  Dragend_OSD_Sofort       skip the normal menu completely as well. Off by
                           default, see INSTANT START.
  Dragend_OSD_Roehre       add Dragend's own picture on the CRT. Off by
                           default, then it does not slow HDMI down.
  Dragend_OSD_Bench        measures Dragend under the OSD, see BENCHMARK
  Dragend_OSD_Vorfuehrung  shows Dragend's presentation

THE SWITCHES IN THE MENU
  System > Start & updates: Dragend OSD, at power-on, skip the original menu.
  System > Picture & CRT > Menu video: where Dragend appears.
      HDMI         only there
      HDMI + CRT   two pictures, each in its own resolution
      CRT only     Dragend's CRT mode with 320x240, the MiSTer restarts for
                   this. If no button is pressed for 20 seconds afterwards, it
                   goes back to HDMI by itself.
  Below that, whenever they have an effect: Sharper CRT (640), Soft fades on
  the CRT, CRT: selection glides, Fade in covers.
  "What does this do?" in the context menu explains every entry.

THE MISTER MENU
  F12, the menu button on the pad, or System > "Open MiSTer OSD" in Dragend.
  It lies on top of Dragend as a panel and starts with the settings. Left:
  volume and INI, right: the cores. B, Esc or F12 goes back one level. After
  five minutes without a button it closes by itself.

AUTOSTART
  One line in /media/fat/linux/user-startup.sh, the old file is kept next to
  it as user-startup.sh.dragend_osd_sicherung. At power-on the normal menu
  appears for a moment, then it switches over.
  If it fails once, the original starts the next time. After the third failure
  in a row the autostart is off. If you switch off again within the first 20
  seconds, you also get the original once.

INSTANT START (off by default)
  Switching it on adds this to the end of MiSTer.ini:
      [MENU]
      ; Dragend-OSD: ohne das Original-Menue starten. ...
      main=dragend_osd/start/MiSTer
  This is a normal MiSTer feature. At power-on Dragend's logo then appears
  right away. OFF removes exactly this block again. The old file is kept as
  MiSTer.ini.dragend_osd_sicherung.
  If a start fails, the original starts, at the latest at the next power-on.

CRT AND HDMI AT THE SAME TIME
  The CRT is connected to the analogue output. MiSTer.ini must not contain
  vga_scaler=1 for the menu. HDMI leads, the CRT follows shortly after. A few
  pages appear there only as a scaled-down HDMI picture. A separate menu.rbf in
  this folder makes this possible, the original stays untouched.

NETPLAY
  Netplay cores get the netplay program by themselves if netplay_on has been
  run once. The core starts a second time for this. The list of open rooms in
  Dragend stays empty. Join inside the core: OSD > Netplay > Join.

NEWER MISTER PROGRAM
  Update All renews the main program of the MiSTer, not the one in the Dragend
  OSD. If yours is newer, Dragend tells you once, and System > Start &
  updates shows it in the line Dragend OSD. It keeps working, only new MiSTer
  features are missing until the next Dragend OSD.

WHEN THE NORMAL OSD APPEARS
  - on a CRT at the analogue output and with Direct Video
  - with a rotated OSD
  - when a core cannot show a frame buffer
  - in "Video processing", so that you see filters on the real picture
  - for short messages during a game
  - after leaving a core with its own main program (MiSTer_RA)

BENCHMARK
  Dragend_OSD_Bench.sh restarts Dragend, then it measures by itself. Please do
  not press anything, any button stops it.
    Part 1  Dragend's own benchmark, HDMI only, about eight minutes. Result in
            /tmp/dragend_bench.txt, gone after power-off.
    Part 2  what the CRT costs HDMI, only if it is switched on, about seven
            minutes. Result in dragend_osd/bench_beide.txt.
  Options: "hdmi" only part 1, "roehre" only part 2, "kurz" part 2 with the
  selected views only. The results are in German.

SWITCHING OFF SINGLE PARTS
  Create an empty file in this folder and restart Dragend:
    effekte_aus       time machine and random pick as in normal Dragend
    netplay_aus       do not switch over netplay cores
    miniaturen_getrennt  second process makes CRT thumbnails only
    flott_aus         do not move the bar first in lists
    weich_aus         no soft fade for covers on HDMI
    blende_aus        no soft fades on the CRT
    gleiten_aus       the selection on the CRT jumps
    crt_320           CRT with 320 instead of 640 pixels
    ohne_vorladen     load nothing in advance at power-on
    ohne_pause        the main program takes no breaks
    f9_warten         wait for the answer of the menu at power-on
    speicher_langsam  the old, slower way to the CRT picture
    standbild         a still picture behind the menu during a game

WHAT IS NOT CHANGED
  /media/fat/MiSTer, /media/fat/menu.rbf and the files of Dragend. MiSTer.ini
  only if you switch on the instant start or choose "CRT only".

REPORTING A PROBLEM
  Get these three files before you switch off, they are gone afterwards:
  /tmp/dragend_osd.log  /tmp/dragend_zwei.log  /tmp/dragend_osd_wechsel.log

LICENCE
  GPL-3.0-or-later, based on Main_MiSTer (MiSTer-devel), commit 5aed6c8
  "Release 20261203". All changes are in quelltext/dragend_osd.patch, the
  starter in quelltext/starter.c, the library in quelltext/zwei.c. It is built
  with quelltext/uebersetzen.sh and quelltext/linken.sh. Original:
  https://github.com/MiSTer-devel/Main_MiSTer
  The menu.rbf is built from Menu_MiSTer (Release 20261203, GPL-2.0-or-later)
  with quelltext/menu_rbf.patch. Original:
  https://github.com/MiSTer-devel/Menu_MiSTer
