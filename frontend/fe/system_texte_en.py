# -*- coding: utf-8 -*-
"""Die englischen Texte fuer "Was macht das?" im Systemmenue (Build 462).

Bis Build 461 lagen sie in tools/system_erklaert_en.py und standen nur in
der PDF "The system menu explained". Jetzt zeigt sie auch das Frontend,
wenn es auf Englisch steht (fe/system_texte.py, in_sprache()). Geladen
werden sie erst beim ersten Aufruf.

Reihenfolge, Marken und Aktionen kommen aus fe/system_texte.py, hier steht
nur die Uebersetzung. Schluessel ist die erste Aktion (kinds) des deutschen
Eintrags. Fehlt eine, bricht gruppen() ab, und tools/test_doku_englisch.py
wird rot - das Frontend zeigt dann an dieser Stelle den deutschen Text. Die
Namen sind die des englischen Menues (fe/translations.py), ohne den
wechselnden Zustand.

FELDER: Name, Erklaerung, Vorgabe (None = eine Aktion), Bedingung.
"""
import fe.system_texte as SE

TITEL = "The system menu explained"

GRUPPEN = {
    # Build 492: die Ordner der einfachen Ansicht
    "sys_einf_look": (
        "Appearance",
        "Colours, background, and how the main page and lists look."),
    "sys_einf_picture": (
        "Picture, sound & buttons",
        "TV or CRT, music, volume, controller and language."),
    "sys_einf_games": (
        "Games & covers",
        "Download covers and texts, find new games, choose cores."),
    "sys_einf_net": (
        "Network & phone",
        "Wi-Fi and Bluetooth, and using Dragend from a phone or PC."),
    "sys_einf_town": (
        "Town & achievements",
        "Play and chat with others, RetroAchievements and what you play "
        "most."),
    "sys_einf_system": (
        "System & help",
        "Start, updates, backup, and help when something does not work."),
    "sys_group_look": (
        "Appearance",
        "What Dragend looks like: colours, font, background and "
        "effects."),
    "sys_group_lists": (
        "Lists & main page",
        "What is in the lists, in which order, and how they move."),
    "sys_group_picture": (
        "Picture & CRT",
        "The output to TV and CRT: which one, margins and test pattern."),
    "sys_group_sound": (
        "Music & sound",
        "Everything you hear: music, volume and navigation sounds."),
    "sys_group_covers": (
        "Covers & game data",
        "Pictures and texts for the games: download, prepare, check."),
    "sys_group_games": (
        "Games & cores",
        "What is on the card and what it starts with."),
    "sys_group_attract": (
        "Attract & random",
        "When nobody presses anything, and when you cannot decide."),
    "sys_group_input": (
        "Input & language",
        "Buttons, pads and the language of the interface."),
    "sys_group_net": (
        "Network & stream",
        "The connection to the outside: Wi-Fi, browser management, "
        "stream."),
    "sys_group_start": (
        "Start & updates",
        "What happens at power-on, and how new versions get onto the "
        "card."),
    "sys_group_help": (
        "Backup & help",
        "So that nothing gets lost, and when something is stuck."),
    "sys_group_ra": (
        "RetroAchievements",
        "Achievements from retroachievements.org: progress, profile and "
        "the popups that MiSTer itself shows."),
    "sys_group_town": (
        "Dragend Town",
        "Chat, write messages and see who is around and what they play. To "
        "sign up you only need the address of the town and a nickname, "
        "Discord is not required. After that, Dragend Town is on the main "
        "page as well. Only what you switch on is reported."),
    "sys_group_stats": (
        "Statistics & achievements",
        "What Dragend keeps count of while you play – and your own "
        "ratings in the style of a games magazine."),
    "sys_group_info": (
        "Info",
        "Help, setup and a few things to discover."),
    "sys_direkt": (
        "Directly under System",
        "Without a folder, at the bottom of the system menu."),
}

TEXTE = {
    # -- RetroAchievements ------------------------------------------------
    "ra_status": (
        "RetroAchievements: account",
        "Shows the RA name Dragend is connected with and fetches the "
        "progress again. If it is not set up yet, it says “not set up”: "
        "that takes two lines – RA name and web API key – in "
        "/media/fat/frontend/retroachievements.cfg.",
        None, None),
    "ra_toggle": (
        "Show achievements",
        "Pauses progress, badges and RA lists in Dragend. Games with an "
        "RA-capable core still start as usual.",
        "ON", "if an RA account is set up"),
    "ra_profil": (
        "RA profile",
        "Your points (hardcore, softcore, true points), your rank, how many "
        "games of your collection are mastered or started, and the latest "
        "achievements. Without a network at least the numbers of your "
        "collection.",
        None, "if RetroAchievements is set up and on"),
    "ra_settings": (
        "Popups & display",
        "Sets the popups MiSTer itself shows for an achievement – and sound "
        "and hardcore, if your RA program knows them. This depends on "
        "MiSTer's own file /media/fat/retroachievements.cfg; Dragend only "
        "changes the one line in question and never creates the file.",
        None, "in this form if RA is set up in MiSTer itself"),
    # -- Dragend Town -----------------------------------------------------
    "town_anmelden": (
        "Sign up for the town / My access",
        "Enter the address of the town (from whoever runs it) and a nickname, "
        "with the pad or a keyboard, and choose what others may see. Dragend "
        "creates the key itself. If you are already signed up, you can sign "
        "up again or sign off here: signing off deletes your data in the "
        "town. The Town bot has to be 2.4 or newer.",
        None, None),
    "town_test": (
        "Send test message / set up",
        "If the town is set up, this sends a test message – with the Town "
        "bot it checks the connection. Otherwise it shows the way via Discord: "
        "open the browser management (http://<MiSTer>:8090), tab “Town”, and "
        "enter the webhook address, or the server and key from /anmelden. "
        "Both are secret and are blacked out in the error report.",
        None, None),
    "town_quiz": (
        "Retro quiz of the day",
        "Ten questions from the data of your games: developer, year, genre. "
        "A right answer gives 100 points, being quick up to 50 more. New "
        "questions every day; the first attempt of the day counts, after "
        "that it is practice. With the town, the result goes on the list of "
        "the day (Discord: /quiz). Needs downloaded game info.",
        None, None),
    "netplay_einrichten": (
        "Set up netplay",
        "Fetches the address and key of the netplay server from the Town bot "
        "(2.1 or newer), suggests your town name, downloads misternetplay "
        "v0.8, checks every file and enters everything in netplay.ini – with "
        "the pad, no keyboard. Then netplay_on if you like (restart). The "
        "key is never shown. Without the town: Scripts → Frontend Netplay "
        "Einrichten (with a keyboard).",
        None, "with the Town bot"),
    "netplay_raeume": (
        "Netplay rooms",
        "Shows the open rooms of your netplay server (misternetplay v0.8 or "
        "newer): who is waiting, with which game. A joins – Dragend starts "
        "the room file created by MiSTer's netplay program, just like "
        "Netplay → Join in the MiSTer menu. If something is missing "
        "(netplay_on, server= in netplay.ini), it says what. Also works "
        "without the town.",
        None, "if there are netplay cores on the card"),
    "town_spielt": (
        "Post “now playing”",
        "When a game starts, Dragend writes “<nickname> is playing <game> "
        "(<system>)” to the channel. The same game is announced at most "
        "every 15 minutes; the presentation announces nothing.",
        "OFF", "if the town is set up"),
    "town_erfolge": (
        "Post RA achievements",
        "When you unlock a RetroAchievements achievement in a game, it "
        "appears in the channel with its points. Needs an RA account set up "
        "in Dragend.",
        "OFF", "if the town is set up"),
    "town_netplay_an": (
        "Netplay search in context menu",
        "Adds “Look for netplay partner (Discord)” to the context menu of "
        "every game. It writes “<nickname> is looking for a netplay partner: "
        "<game>” to the channel – that is where you can make arrangements.",
        "OFF", "if the town is set up"),
    "town_tafel": (
        "Who is on the MiSTer",
        "Asks the Town bot who is on the MiSTer right now and what they are "
        "playing, plus the leaderboards of the week (play time and RA "
        "achievements). Refreshes every 30 seconds; any button goes back.",
        None, "with the Town bot (server and key from /anmelden)"),
    "town_tafel_an": (
        "Show me on the board",
        "Sends the Town bot a sign of life every minute – “in the menu”, or "
        "the game if “now playing” is on too. Switching it off takes you off "
        "the board at once.",
        "OFF", "with the Town bot"),
    "town_ticker_an": (
        "Ticker on the main page",
        "The bottom of the main page shows what is going on in the town: who "
        "is playing what, achievements, ratings, quiz and messages – every 8 "
        "seconds the next message of the last 12 hours, not your own. Only "
        "from 640 pixels width (HDMI); fetched once a minute.",
        "OFF", "with the Town bot"),
    "town_fenster": (
        "History & messages",
        "On the left the chat, including what is written directly in "
        "Discord, on the right who is playing what and which achievements "
        "were earned. Left/Right switches. A or a letter on the keyboard writes "
        "to the channel, the pad offers quick messages. Y opens the Post. "
        "Also in the context menu.",
        None, "with the Town bot"),
    "town_post": (
        "Post",
        "Messages from player to player: read, reply, delete, block someone "
        "or unblock them again. New messages are shown at the bottom of the "
        "main page. The messages go through the Town bot – whoever runs it "
        "could read them.",
        None, "with the Town bot"),
    "town_post_an": (
        "Receive messages",
        "Only when this is on can others write to you and you to them. "
        "Switching it off takes you off the list of recipients.",
        "OFF", "with the Town bot"),
    "town_dm_an": (
        "Also as Discord message",
        "Also sends every friend message as a direct message in Discord – "
        "handy when you are not at the MiSTer.",
        "OFF", "if friend messages are on"),
    "town_wertungen_an": (
        "Share my ratings",
        "Your ratings go to the Town bot, and you see those of the others: "
        "the town rating (average, from 2 ratings) on the info page, “Town "
        "opinions” in the context menu, the folder “Dragend Town” in the "
        "test archive and the game of the week on the board. Only game "
        "name, system and percentages are sent. If you don't share, you "
        "don't see others' ratings; switching off deletes yours on the "
        "bot.",
        "OFF", "with the Town bot (1.7 or newer) and ratings switched on"),
    "town_vergleich": (
        "Compare tastes",
        "Pick a player: how many games you have both rated, how similar your "
        "tastes are (100 % means: always the same rating), where you are "
        "furthest apart – and what they like that is in your collection and "
        "you have not rated yet.",
        None, "if ratings are shared"),
    # -- Statistiken ------------------------------------------------------
    "top10_time": (
        "Top 10: most played",
        "The ten games with the longest total play time. Loading times and "
        "aborted starts don't count.",
        None, None),
    "top10_launches": (
        "Top 10: most launched",
        "The ten games you have started most often.",
        None, None),
    "milestones": (
        "My achievements",
        "Dragend's own milestones – play time, starts, systems discovered, "
        "games completed – with progress, plus hidden achievements that only "
        "reveal what they were about once you have them. Independent of "
        "RetroAchievements.",
        None, None),
    "trophy_room": (
        "My trophy room",
        "Your profile on one page: the most played game in big with its "
        "cover, your favourite system and your numbers.",
        None, None),
    "year_review": (
        "Year in review",
        "The current year in numbers: play time, starts, different games and "
        "systems, the most played game and what you discovered this year.",
        None, None),
    "diary": (
        "Game diary",
        "Your play sessions of the last few days, sorted by day – what you "
        "played, when and for how long.",
        None, None),
    "wertungen": (
        "Ratings",
        "Rate games like the magazines used to: fun in percent, graphics, "
        "sound and more if you like. When off, nothing of it is visible; "
        "ratings already given are kept. You rate a game from the context "
        "menu (X on the pad) → Rate.",
        "OFF", None),
    "wertung_fragen": (
        "Ask after playing",
        "After a longer round a slim bar at the bottom asks “How was it?” – "
        "with a suggestion based on your play time. A saves, B means "
        "“later”.",
        "ON", "if ratings are on"),
    "wertung_fragen_ab": (
        "Ask after … minutes",
        "After how many minutes of play the question appears: 5, 10 or 20.",
        "5 minutes", "if ratings are on"),
    "wertung_liste": (
        "Rating in lists",
        "Shows your own percentage next to the game in the game list.",
        "ON", "if ratings are on"),
    "wertung_kategorien": (
        "Rating categories",
        "Besides fun, “all” also asks for graphics, sound and the categories "
        "of the system; “fun only” just for the one number.",
        "all", "if ratings are on"),
    "wertung_stempel": (
        "Rating stamps",
        "Stamps like in a magazine: from 85 % “Dragend hit”, from 90 % with "
        "more than 10 hours “Dragend classic”, below 30 % “lemon”.",
        "ON", "if ratings are on"),
    "wertung_zweit": (
        "Second opinion",
        "A second fun rating with a verdict of its own – for someone you "
        "play with. The info page then shows the average.",
        "OFF", "if ratings are on"),
    "wertung_heft": (
        "Monthly issue",
        "Sums up your ratings every month like the issue of a magazine: game "
        "of the month, newly tested and re-tested, hits, the lemon and your "
        "charts.",
        "ON", "if ratings are on"),
    "wertung_monatsheft": (
        "Read the monthly issue",
        "Opens the issues – left and right turn through the months.",
        None, "if ratings and the monthly issue are on"),
    "wertung_csv": (
        "Save test archive (CSV)",
        "Writes all ratings as a table to "
        "/media/fat/frontend/bewertungen.csv – separated by semicolons and "
        "with special characters intact, so that Excel opens it directly.",
        None, "if ratings are on"),
    "kultboy_an": (
        "Magazine reviews (Kultboy)",
        "The context menu of a game shows the reviews from old German games "
        "magazines – magazine, issue, rating and the scanned page. The only "
        "thing stored is which Kultboy page belongs to which game.",
        "OFF", None),
    "zeitmaschine_an": (
        "Time machine",
        "The time machine category: pick a year and see the games of your "
        "collection that were released in exactly that year – with the "
        "ratings you gave them.",
        "ON", None),
    "zeitreise_effekt_an": (
        "Time travel effect",
        "Flash, vortex, rattling year counter and sound when the time machine "
        "travels. Any button skips it; when off, the journey starts at once.",
        "ON", None),
    # -- Anzeige & Sound ----------------------------------------------------
    "crtmenu": (
        "Menu video: HDMI / CRT",
        "Switches the menu between HDMI and a CRT (15 kHz) by writing the "
        "[Menu] block in MiSTer.ini (with a backup). If no button is pressed "
        "for 20 seconds after the change, Dragend switches back by itself.",
        "HDMI", None),
    "pakete": (
        "Layout packages",
        "Seven ready-made combinations of colors and views, tried on right "
        "on the main page. Left and right switch, A takes it, B puts "
        "everything back. Your previous look stays in the selection.",
        None, None),
    "theme": (
        "Color theme",
        "Goes through the colour themes: dark, light, retro green, midnight "
        "blue, cinema, neon, paper, amber, your own "
        "and the secret ones you have unlocked. The accent colours of the "
        "systems stay.",
        "dark", None),
    "theme_eigen_speichern": (
        "Save colours as your own scheme",
        "Takes the active scheme as the basis for your own and switches it "
        "on.",
        None, None),
    "theme_eigen_bearbeiten": (
        "Edit your own colour scheme",
        "The colour editor: change every colour live and see it at once in a "
        "preview line. “Save and activate” stores it. More convenient with "
        "colour pickers, contrast warning, export and import: in the browser "
        "(browser management, tab “Colours”).",
        None, None),
    "sfx": (
        "Navigation sounds",
        "Short clicks when moving, confirming and going back – they play "
        "alongside the music.",
        "ON", None),
    "dragend_logo": (
        "Boot logo",
        "Which logo appears at start: one of those supplied, a random one "
        "each time, or neutral without a logo.",
        "Dragend", None),
    "menu_bild": (
        "MiSTer background",
        "The picture MiSTer shows after switching on until Dragend takes "
        "over: the Dragend look (logo bottom right) or the chosen boot logo, "
        "large and centred as in the intro – then MiSTer's picture blends "
        "into Dragend. Only with MiSTer's background type “picture” (F1 in "
        "the MiSTer menu). It writes menu.png – never over your own menu.png "
        "or menu.jpg; wallpapers stay.",
        "MiSTer's own", None),
    "fast_scroll": (
        "Fast scroll",
        "Dragend does not wait for the screen refresh while scrolling – every "
        "step comes faster. In return you may briefly see tearing; at rest "
        "the picture is as clean as ever.",
        "OFF", None),
    "cover_sofort": (
        "Cover while scrolling",
        "In the list view the cover also appears while you scroll, not only "
        "at rest – as in the gallery. If you hold the button down all the "
        "way, the column stays empty for a moment for some games.",
        "OFF", None),
    "scharf_verkleinern": (
        "Shrink covers",
        "“soft” averages the pixels when shrinking, “sharp” keeps the pixel "
        "look – often the nicer picture on a CRT. The thumbnails are "
        "computed again as you scroll.",
        "soft", None),
    "schrift": (
        "Font",
        "Dragend's own font, the font of the MiSTer OSD or a particular one "
        "from /media/fat/font – with a sample line to compare. Umlauts "
        "always come from Dragend's own.",
        "Dragend's own", None),
    "feinheiten": (
        "Fine details",
        "Scrollbar, accent bars and divider. They are drawn with the page, "
        "not with every scroll step.",
        "ON", None),
    "hintergrund": (
        "Background",
        "Your own picture behind the list – from "
        "/media/fat/frontend/backgrounds (PNG or JPEG), dimmed so that the "
        "text stays readable. Costs nothing while scrolling.",
        "none", None),
    "masken": (
        "Shadow mask",
        "Lays one of MiSTer's masks (Shadow_Masks, presets) over the picture "
        "as a grid – the CRT look of the cores, in the menu too. Four modes: "
        "1x, 2x, each also rotated.",
        "none", None),
    "ansicht": (
        "Game list view",
        "List, grid, gallery or coverflow (HDMI only). Also directly with F10 "
        "or Select+Y on the pad.",
        "list", None),
    "ansicht_haupt": (
        "Main page view",
        "List, grid, gallery, tile wall, dashboard or carousel. Also with "
        "F10 on the main page, Dragend remembers both.",
        "list", None),
    "scroll_tempo": (
        "Scroll speed",
        "0.5x to 4x while holding a button. It only gets as fast as your "
        "device can draw; 3x and 4x therefore jump several rows per step.",
        "1x", None),
    "ordner_zuerst": (
        "Folders: first / last",
        "Whether folders come before or after the games in the list.",
        "first", None),
    "favoriten_zuerst": (
        "Favourites first",
        "Gathers the favourites of a folder at its beginning.",
        "OFF", None),
    "ordner_zahlen": (
        "Game count on folders",
        "Shows on each folder how many games are in it – counted through all "
        "subfolders, e.g. “Hacks [412]”. List view only.",
        "ON", None),
    "tastenlegende": (
        "Button legend",
        "“A:Open B:Back X:Menu Y:Music” at the bottom right, in the lists "
        "also “L2:Favorite” – only on HDMI and only if there is room.",
        "ON", None),
    "versteckt": (
        "Hidden entries",
        "Everything you have hidden from the context menu – bring it back "
        "one by one or all at once. Hiding never deletes anything on the "
        "card.",
        None, None),
    "overscan_x": (
        "Side margin",
        "Distance to the left and right edge of the screen in percent – for "
        "CRTs that cut off the sides.",
        "7 %", None),
    "overscan_y": (
        "Top/bottom margin",
        "Distance to the top and bottom edge of the screen in percent – for "
        "CRTs that cut off top and bottom.",
        "5 %", None),
    "fremdquellen": (
        "Foreign artwork",
        "Fills in missing covers and game data from the MiSTer database under "
        "/media/fat/docs (e.g. from Update All). Your own covers are never "
        "replaced.",
        "ON", None),
    "cover_basis": (
        "Cover from the base game",
        "Hacks without a cover of their own show that of the original – all "
        "Super Mario World hacks, for example, the cover of Super Mario "
        "World.",
        "ON", None),
    "fb_size": (
        "Menu resolution",
        "Sets a half or quarter resolution chosen earlier back to full. Only "
        "shown while such a value is in MiSTer.ini.",
        None, None),
    "pulse_effect": (
        "Selection glow",
        "The selection slowly brightens and dims. When off: a calm "
        "bar with a line in the system colour.",
        "ON", None),
    "weihnachten": (
        "Christmas decoration",
        "Snow, fairy lights, Santa hat and “Santa's Pick”, the festive "
        "Random Pick. "
        "“automatic” decorates from 1 December to 6 January, plus “always "
        "on” and “off”. No snow falls while you scroll; after about a second "
        "of rest it starts again.",
        "automatic", None),
    "ladebild": (
        "Loading screen",
        "Before a game starts, a small animation with sound and the cover "
        "of the game for a good one and a half seconds, in the style of the "
        "system: stripes on the C64, a disk drive on the Amiga, a "
        "cartridge, a CD case or a coin slot. Any button starts at once. "
        "“PICTURE ONLY” is without sound.",
        "ON", None),
    "eq_effect": (
        "Equalizer bars",
        "Small animated bars next to the title of the music playing.",
        "ON", None),
    "track_marquee": (
        "Scrolling music title",
        "The title of the current song scrolls along; when off, it stands "
        "still.",
        "ON", None),
    "stream_overlay": (
        "Stream overlay",
        "A page for OBS that shows in the stream what is selected right now "
        "– cover, title, system, play time, RetroAchievements. Plus input "
        "display, timer, death counter and chat vote. Set it up in the "
        "browser at :8080/admin.",
        "OFF", None),
    "music": (
        "Music",
        "Background music on or off. It pauses by itself when a game starts. "
        "Y on the pad or F5: next song.",
        "on", None),
    "music_source": (
        "Music source",
        "Your own MP3s from /media/fat/music or the internet radio Rainwave "
        "with five channels (Game, OCReMix, Covers, Chiptune, All).",
        "MP3", None),
    "volume": (
        "Volume",
        "For music and click sounds together, in steps of 20 % – 0 % is "
        "silent.",
        "100 %", None),
    # -- Optionen -------------------------------------------------------------
    "crt_test": (
        "CRT test pattern",
        "A service test pattern as on real CRTs: geometry frame, grid, centre "
        "cross and colour bars. Any button goes back.",
        None, None),
    "thumb_prewarm": (
        "Prepare thumbnails",
        "Computes all cover thumbnails once, so that scrolling is smooth "
        "everywhere afterwards. Since build 436 in the background by "
        "default: the frontend stays usable, and it pauses while you play. "
        "Doing it right here is faster, but you have to wait: "
            "minutes to hours, depending on the collection.",
        None, None),
    "thumb_pruefen": (
        "Check thumbnails",
        "Shows for each category how many covers there are and whether their "
        "thumbnails for the current mode (CRT or HDMI) are already on the SD "
        "card. If something is missing, A prepares exactly that. Both modes "
        "are stored separately and are kept when you switch.",
        None, None),
    "thumb_auftrag": (
        "Thumbnail job for the PC",
        "The same work, handed over to a PC: only writes the job file; the "
        "program pc_tools/dragend_miniaturen.py then does the computing on "
        "the PC.",
        None, None),
    "curated": (
        "Known games only (database)",
        "Only shows games that are found in the database. Hacks and unknown "
        "files disappear from the list.",
        "OFF", None),
    "rom_filter": (
        "Hide beta, demo, Japan-only",
        "A tidier list without pre-release versions and purely Japanese "
        "releases. When off, every ROM from your folders appears. The list is "
        "read in again afterwards.",
        "OFF", None),
    "einzelordner": (
        "Folders with one game",
        "If a folder contains just one game, it is shown as a game – with "
        "cover, grid and gallery – instead of a folder. The list is read in "
        "again afterwards.",
        "as a game", None),
    "hauptseite": (
        "Order and hide categories",
        "Sort and hide categories: left/right shows or hides, Enter picks up "
        "an entry and drops it somewhere else. “System” always stays visible "
        "and last.",
        None, None),
    "zaparoo": (
        "Zaparoo (NFC tags)",
        "Starts games with an NFC card using the separate project Zaparoo. "
        "The line shows the status; inside are your recently played games "
        "with the line you write to a tag.",
        None, None),
    "core_neu": (
        "Core updates: what is new",
        "What the last update_all run changed: new, removed and updated "
        "cores.",
        None, "if there is a report"),
    "cores": (
        "Choose the core per system",
        "If there are several versions of a core on the card, you choose for "
        "each system which one starts. “automatic” takes the newest. The "
        "filter button shows all, several versions or systems without a "
        "core.",
        "automatic", None),
    "core_uebersicht": (
        "Core overview",
        "All installed cores with folder, version and age in days; anything "
        "older than a year is highlighted. OK changes the sorting.",
        None, None),
    "stelle_an": (
        "Remember where you stopped",
        "Leave a game with the pad combination or Esc and Dragend remembers "
        "the spot, with a picture. At the next start you choose “Continue” "
        "or “Start over”. Works with NES, SNES, PSX, Game Boy, GBA, DS and "
        "Master System and uses savestate slot 4 if it is free.",
        "ON", None),
    "eigen_liste": (
        "Own settings per game",
        "The games you switched to own settings in the context menu. "
        "Buttons, filters and core options then apply to that one game "
        "only. This is where you switch it off again.",
        None, None),
    "ra_umgehung": (
        "NES/SNES via RA core",
        "A stopgap from build 378 for the MiSTer main program of 3 December "
        "2026. Since build 385 the frontend writes the load number it asks "
        "for, and NES and SNES load with the normal core again. On AUTO the "
        "frontend still starts them with the RA core.",
        "OFF", None),
    "osd_beta": (
        "Dragend OSD (beta)",
        "Dragend replaces the MiSTer menu, on HDMI and a CRT at the same time "
        "if you like. Switch it on and off here. The first time it is set "
        "up, which needs the internet. The original stays on the card. To "
        "remove it completely: Scripts, Frontend_OSD_Beta.",
        "OFF", None),
    "update_all": (
        "Run update_all",
        "Starts MiSTer's existing update_all (cores and firmware). The line "
        "shows the last run; if update_all is missing, it says so.",
        None, None),
    "attract": (
        "Attract mode",
        "After a while without input it shows games with their covers one "
        "after another. OK starts the one shown, left/right changes the "
        "system, any other button wakes it up.",
        "ON", None),
    "attract_delay": (
        "Attract starts after",
        "How long without input until the screensaver starts – from 30 "
        "seconds to 15 minutes.",
        "1.5 minutes", None),
    "attract_art": (
        "Attract shows",
        "Covers only (as before), covers and gameplay in turns (30 seconds of "
        "covers, then a game runs) or gameplay only. Only arcade games and "
        "cartridge consoles that start without BIOS and input are played. "
        "Any button ends it; play time, achievements and saves are not "
        "touched.",
        "covers only", None),
    "attract_spielzeit": (
        "Gameplay per game",
        "How long a game runs in attract mode: 30 seconds to 3 minutes. Many "
        "games only show their own demo after 20 to 60 seconds – below that "
        "you often just see the title screen.",
        "1 minute", "if attract mode shows gameplay"),
    "attract_systeme": (
        "Attract systems",
        "Which systems attract mode shows – covers and gameplay. Each system "
        "can be on or off, for example just SNES and NES. If none is chosen, "
        "it shows all of them – including ones added later.",
        "all", None),
    "ziehung_spannung": (
        "Draw suspense",
        "How long the titles spin with sound like on a wheel in Random Pick "
        "(the random game draw): off, 1, 2, 3 or 5 seconds. Any button skips "
        "it.",
        "2 seconds", None),
    "zufall_systeme": (
        "Random Pick systems",
        "Which systems Random Pick (the random game draw) picks from. If "
        "none is chosen, it picks from all of them – including ones added "
        "later.",
        "all", None),
    "timezone": (
        "Timezone",
        "The offset to UTC in half hours (e.g. UTC+1 for German winter time, "
        "UTC+2 for summer time). Dragend fetches the time from the network "
        "itself – MiSTer has no battery-backed clock.",
        "UTC", None),
    "network_wait": (
        "Wait for NAS",
        "At start, waits for the network and until the ROM folders stop "
        "changing – for ROMs on a NAS. If there is a network share in "
        "MiSTer's startup, Dragend switches this on by itself "
        "(“auto-detected”).",
        "automatic", None),
    "autostart": (
        "Autostart",
        "Whether Dragend starts together with the MiSTer. Without autostart "
        "you start it with Scripts → Frontend_Start.",
        "ON after installation", None),
    # -- Eingabe & Sprache --------------------------------------------------------
    "language": (
        "Language",
        "German or English – for all texts in the frontend.",
        "chosen during setup", None),
    "remap": (
        "Configure buttons",
        "An assistant asks for the buttons one after another – keyboard or "
        "pad. Esc cancels without changing anything.",
        None, None),
    "remap_reset": (
        "Restore default buttons",
        "Sets all buttons back to the factory settings.",
        None, None),
    "pad_wie_osd": (
        "Pad buttons as in the OSD",
        "Every pad set up in the MiSTer OSD under “Define joypad buttons” "
        "works the same way in the frontend: A confirms, B goes back, plus "
        "d-pad and L2/R2 from there. On automatically – unless you have "
        "already swapped buttons in the frontend or use your own pad "
        "layout.",
        "automatic", None),
    "y_favorit": (
        "Y button in lists",
        "What Y on the pad does in the lists: the next music track or the "
        "favorite. With “favorite”, L2 changes the track there. The main "
        "page, Select + Y and the keyboard stay as they are.",
        "music", None),
    "swap_ok_back": (
        "Swap confirm/cancel",
        "For pads where A and B are the other way round than expected – one "
        "switch instead of the whole button setup.",
        "OFF", None),
    "pad_ausstieg": (
        "Exit on the pad",
        "Which buttons lead from the game back to the frontend: "
        "L+R+Select+Start or L+R+L2+R2. With automatic, pads in PlayStation "
        "Classic mode use the shoulder buttons – their receiver signs in "
        "again on Select combinations.",
        "automatic", None),
    "padtest": (
        "Controller test",
        "Shows for each device which button is pressed right now. Holding a "
        "button for 2 seconds or Esc goes back.",
        None, None),
    # -- Info -----------------------------------------------------------------------
    "vorfuehrung": (
        "Presentation",
        "Dragend in nine chapters, live with the real frontend – including a "
        "SNES game played for a moment, manual, magazine review, your own "
        "review and time machine; plus Dragend Town, netplay and everything "
        "else Dragend can do: every group of the system menu, first aid, "
        "storage, network, secrets, test pattern. Runs by itself or with "
        "next/back. Afterwards everything is as before.",
        None, None),
    "help": (
        "Help / overview",
        "The buttons and features at a glance.",
        None, None),
    "version": (
        "Dragend v… - Build …",
        "Version and build on your card. A shows what is new in this build.",
        None, None),
    "setup_wizard": (
        "Run setup wizard again",
        "The setup wizard: language, screen, timezone, RetroAchievements, box "
        "art, game info and finding the games. Every step can be skipped.",
        None, None),
    "secrets": (
        "Secrets",
        "Your frontend level and the secrets you have found. The codes only "
        "work with a keyboard on the main page – none is given away here.",
        None, None),
    "credits": (
        "Credits",
        "Who built Dragend and who helped.",
        None, None),
    "update_check": (
        "Check for updates",
        "Asks at start whether there is a new version and offers to install "
        "it. Since build 357 Dragend backs up the running version before "
        "every update.",
        "ON", None),
    # -- Wartung ----------------------------------------------------------------------
    "menue_einfach": (
        "Show fewer settings",
        "Shows only the most important entries of the system menu, in six "
        "folders. \"Show all settings\" brings back the rest. Hidden "
        "settings keep working as set, and \"Find a setting\" always finds "
        "everything.",
        "on with new cards, otherwise off", None),
    "osd": (
        "Open MiSTer OSD",
        "Opens MiSTer's own menu – settings and button definitions. X on the "
        "pad goes back.",
        None, None),
    "erste_hilfe": (
        "First aid",
        "Checks whether everything is in the right place: games in the folder "
        "games, games in other folders such as “roms”, wrongly named system "
        "folders, arcade ROMs, covers, storage and internet. For every "
        "finding it says what to do. Nothing is changed.",
        None, None),
    "netzwerk": (
        "Network & Bluetooth",
        "Shows LAN and Wi-Fi with IP address, for Wi-Fi also network and "
        "signal, and whether a Bluetooth adapter is detected. From here you "
        "start MiSTer's own wifi.sh to set up Wi-Fi and btpair to pair a "
        "pad.",
        None, None),
    "verwaltung": (
        "Browser management",
        "A page on your home network (the address is in the line, port 8090): "
        "view ROMs by system, start them on the TV, upload and delete – "
        "deleted ones go to the trash of the drive and can be restored. "
        "Only reachable from your home network.",
        "OFF", None),
    "verwaltung_pin": (
        "Browser PIN",
        "Protects the browser management with four digits. Switching it on "
        "draws a new PIN, which is shown here; the browser asks for it once. "
        "Five wrong attempts lock it for a minute.",
        "OFF", None),
    "handy": (
        "Phone page",
        "Shows a QR code for your phone. The page behind it searches all "
        "games, arcade and zipped ROMs included, and starts them on the TV. "
        "It belongs to the browser management: same switch, same PIN.",
        None, None),
    "romwacht": (
        "Watch for ROM changes",
        "Notices at once when something is added to or missing from the ROM "
        "folders (Linux reports it); network drives are checked every 4 "
        "seconds in quiet moments.",
        "ON", None),
    "romwacht_auto": (
        "Re-read changes automatically",
        "Reads a changed system in again by itself – 2 seconds after copying, "
        "even in the open list; you stay on the same game.",
        "ON", "if watching for ROM changes is on"),
    "multidisc": (
        "Bundle multi-disc games",
        "Games with several discs (PSX, Mega CD, Saturn) are one entry; at "
        "start Dragend asks “Which disc?”.",
        "ON", None),
    "versionen": (
        "One entry per title",
        "If a game exists in several versions (USA, Europe, Rev 1 …), it "
        "appears once in the list. The others: context menu → Choose version "
        "– the chosen one starts and comes first next time. The same goes "
        "for arcade games with the versions from _alternatives – there you "
        "are asked at start which one. Hacks stay entries of their own.",
        "ON", None),
    "nachscan": (
        "Rescan only what changed",
        "Only reads the systems that have changed – after plugging in a USB "
        "stick that takes seconds instead of minutes.",
        None, "after a reported change to storage or ROMs"),
    "rescan": (
        "Rescan game list",
        "Reads all game folders in again – SD card, USB and network – and "
        "also forgets the image folders remembered as empty. With large "
        "collections this takes a while.",
        None, None),
    "thumb_clear": (
        "Clear thumbnails",
        "Deletes the precomputed small covers, separately for CRT and HDMI. "
        "The original covers stay; the thumbnails are created again as you "
        "scroll.",
        None, None),
    "arbeitskopien": (
        "JPEG working copies",
        "While preparing thumbnails, puts a JPEG copy next to every PNG cover "
        "– that makes preparing about five times faster.",
        "OFF", None),
    "rom_suche": (
        "Find ROM folders",
        "Finds ROM folders with other names (“Super Nintendo”, “SFC”) or in "
        "other places (e.g. /media/usb0/ROMs/snes) – by name or by the files. "
        "Every find is confirmed one by one and remembered; nothing is "
        "moved. Also runs at the end of the setup.",
        None, None),
    "boxart_download": (
        "Download covers",
        "Downloads missing covers: first what MiSTer already has (Update All, "
        "art packs), then from the internet (Dragend's web host, Libretro, "
        "GitHub). Best suited are box "
        "art, screenshots and manuals from Update All (Settings → Extra "
        "Content) – they are exactly where the frontend looks. Since build "
        "435 in the background if you like: the frontend stays usable, and "
        "the download pauses while you play.",
        None, None),
    "gameinfo_download": (
        "Download game info",
        "Downloads year, genre, number of players, developer, publisher and "
        "series for your games (libretro database). A second run only "
        "fetches missing databases.",
        None, None),
    "redraw": (
        "Redraw display",
        "Reads the screen size again and redraws everything – in case the "
        "picture is shifted or the wrong size after a change in the MiSTer "
        "OSD.",
        None, None),
    "invade_a_load": (
        "Invade-a-Load (C64)",
        "The C64 tape loader of 1987 in which you play Space Invaders while "
        "the game loads. Not supplied.",
        None, "if the file and the C64 core are on the card"),
    "computer_check": (
        "Computer check",
        "Shows for C64, Amiga, CPC and DOS what is there and what is missing: "
        "core, game folder, settings, Kickstart, boot ROMs.",
        None, None),
    "arcade_check": (
        "Arcade check",
        "Checks every arcade game: core there, ROM file there, every part "
        "with the right checksum. Shows which ones won't start like that and "
        "why; everything is in frontend/arcade_pruefung.txt. Changes "
        "nothing. For a single game: context menu → Check arcade game.",
        None, None),
    "sicherung": (
        "Backup & move to a new card",
        "Ratings, favourites, collections, play times, markers and settings "
        "in a ZIP – without passwords and keys. Restore by pressing A twice, "
        "then restart. Automatically every week and before every update.",
        "automatic ON", None),
    "spielstaende": (
        "Back up game saves",
        "Copies saves/ and savestates/ to a USB stick, a USB drive or a NAS – "
        "only what has changed. Nothing is ever deleted on the target; "
        "replaced versions move to “alt” (old). Automatically every week if "
        "you like. Restoring is done one by one and with a question, so that "
        "a newer save is never overwritten.",
        "automatic OFF", None),
    "speicherplatz": (
        "Storage overview",
        "How much is free on SD card, USB and NAS, and how much each system "
        "uses – largest first. Counting runs in the background; it only "
        "reads.",
        None, None),
    "aufraeumen": (
        "Clean up",
        "Looks for covers and thumbnails of games that no longer exist and "
        "shows number and size for each system. Covers go to a bin first "
        "and can be brought back until you empty it. If a USB drive or NAS "
        "is missing, its systems are skipped. Games and /media/fat/docs are "
        "not touched.",
        None, None),
    "rom_loeschen_an": (
        "Delete games",
        "When allowed, X on a game offers “Delete game”, for arcade too. It "
        "goes to a bin first. Games with several parts go completely, "
        "saves stay. Arcade files that another game needs are left in place.",
        "OFF", None),
    "rom_papierkorb": (
        "Game bin",
        "Bring back deleted games or delete them for good. Only emptying it "
        "frees the space.",
        None, None),
    "rueckfall": (
        "Bring back the previous version",
        "If a new build does not run well, the previous version comes back "
        "(A twice, then restart). Ratings and settings stay. If Dragend does "
        "not start at all any more: MiSTer menu → Scripts → "
        "Frontend_Rueckfall.",
        None, None),
    "fehlerbericht": (
        "Report a bug",
        "Packs log, crash log, the last benchmark and a profile of the device "
        "into a ZIP in frontend/fehlerbericht – names, keys and passwords "
        "blacked out. Best done right after the error.",
        None, None),
    "reboot": (
        "Restart MiSTer",
        "Restarts the whole MiSTer – with autostart, Dragend is back "
        "afterwards.",
        None, None),
    "quit": (
        "Quit Dragend",
        "Quits Dragend after a question and returns to the MiSTer menu.",
        None, None),
}

VOM_GERAET = [
    ("Cores", "All FPGA cores found, grouped by type (consoles, computers, "
              "arcade …). An entry starts the core without a game."),
    ("Standalone", "Independent programs from their folders on the card."),
    ("Scripts", "Everything from /media/fat/Scripts – including "
                "Frontend_Start, Frontend_Install and the emergency exit "
                "Frontend_Rueckfall."),
]

MARKEN = {
    "sofort": ("takes effect at once", "sofort"),
    "neustart": ("after a restart", "neustart"),
    "netz": ("needs network", "netz"),
    "hdmi": ("HDMI only", "hdmi"),
    "bedingt": ("not always shown", "bedingt"),
}


def _uebersetzt(x):
    """Ein Eintrag aus fe/system_texte.py auf Englisch. KeyError, wenn die
    Uebersetzung fehlt, ValueError, wenn sie nicht dazu passt."""
    k = x["kinds"][0]
    titel, text, vorgabe, bedingt = TEXTE[k]
    if (vorgabe is None) != (x.get("vorgabe") is None):
        raise ValueError("%s: Vorgabe passt nicht zum Deutschen" % k)
    if (bedingt is None) != ("bedingt" not in x.get("marken", ())):
        raise ValueError("%s: Bedingung passt nicht" % k)
    y = dict(x, titel=titel, text=text, vorgabe=vorgabe)
    if bedingt:
        y["bedingt"] = bedingt
    return y


def gruppen():
    """Wie SE.GRUPPEN, auf Englisch. Meldet, was fehlt oder zuviel ist."""
    raus, benutzt = [], set()
    for schluessel, _name, _intro, eintraege in SE.GRUPPEN:
        name, intro = GRUPPEN[schluessel]
        neu = []
        for x in eintraege:
            neu.append(_uebersetzt(x))
            benutzt.add(x["kinds"][0])
        raus.append((schluessel, name, intro, neu))
    fremd = set(TEXTE) - benutzt
    if fremd:
        raise ValueError("ohne deutschen Eintrag: " + ", ".join(sorted(fremd)))
    return raus


# -- Fuer das Frontend: dieselben Aufrufe wie in fe/system_texte.py ----------
_NACH_KIND = None


def erklaerung_zu(kind):
    """(Gruppenname, Eintrag) zur Aktion `kind` - oder None. Anders als
    gruppen() ueberspringt das, was nicht passt."""
    global _NACH_KIND
    if _NACH_KIND is None:
        m = {}
        for schluessel, _name, x in SE.alle_eintraege():
            try:
                treffer = (GRUPPEN[schluessel][0], _uebersetzt(x))
            except (KeyError, ValueError):
                continue
            for k in x["kinds"]:
                m.setdefault(k, treffer)
        _NACH_KIND = m
    return _NACH_KIND.get(kind)


def gruppe_zu(schluessel):
    """(Name, Einleitung) oder None"""
    return GRUPPEN.get(schluessel)
