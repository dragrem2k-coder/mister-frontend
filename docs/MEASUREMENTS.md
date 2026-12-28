# Measurements

Taken with the built-in bench (`python3 frontend.py --bench`, see the
[README](../README.md#measure-it-yourself---bench)).

Deutsch: [MESSUNG.md](MESSUNG.md)

## Builds 464 and 465 (2026-12-26)

The same DE10-Nano, measured under Dragend OSD, test 22. Three or four runs per
build.

| | before | after |
|---|---|---|
| Holding a button in the grid, average time per step (build 464) | 92 to 94 ms | **76 to 78 ms** |
| the same, median | 86 to 88 ms | 65 to 69 ms |
| Checking whether a script is running (once per second) | 39 to 44 ms | 4 ms |
| Power-on: Dragend's share until the first menu picture (build 465) | 3.03 s | **2.41 s** |

After the first menu picture Dragend spends another 0.6 to 0.7 s on the system
menu. Grid pages whose covers are not loaded yet still take 100 to 260 ms. The
gallery is as fast as before.

## Power-on, build 453 (2026-12-24)

Bench 36, the same DE10-Nano, 40,183 games in 29 categories. Counted from
the moment MiSTer's menu is ready. One power-on each:

| | Build 451 | Build 453 |
|---|---|---|
| Dragend's boot logo is up | 1.9 s | 2.4 s |
| Dragend ready to use | 10.5 s | **7.2 s** |

| Where the time goes (build 453, cold) | |
|---|---|
| Loading modules | 1,021 ms |
| Game list (`scan_games`) | 948 ms |
| First menu picture | 1,098 ms |
| Queueing logos to load | 404 ms |

The first start after the update to build 452 took 15.3 s, 7.5 s of it for
the modules. Since build 453 the update compiles them itself.

Start from the running system, everything in memory: 2,083 ms until the
categories are ready (0.052 ms per game; build 447: 3,040 ms). Cover flow
with the key held, covers from the card: 39.6 ms per step (build 451; build
447: 49.6 ms).

## As of build 447 (2026-12-23)

DE10-Nano, Linux 6.18.38-MiSTer, Python 3.9.6, 1920×1080, libdragend
version 10, 40,183 games in 29 categories (bench 34, one run).

| Comparable between devices (generated 1200×1600 image) | |
|---|---|
| Downscale to 578×770, area average (C) | 126.1 ms |
| Downscale to 578×770, nearest (C) | 20.6 ms |
| Downscale to 176×235, area average (C) | 42.6 ms |
| Downscale to 176×235, nearest (C) | 4.0 ms |
| **C versus Python** | **×135** |
| Pack and write / read and unpack a 578×770 thumbnail | 730 ms / 94 ms |
| Read and decode a 1200×1600 PNG | 276 ms |
| Copy a full screen (7.9 MB) | 13.8 ms |

| Depends on the collection | |
|---|---|
| Startup until categories are ready | 3,040 ms (0.076 ms per game) |
| Preparation after startup (cover indexes, 56,588 entries) | 1.1 s, 0.5 s of it in the main process; 6.7 s the first time |
| Opening a category with 1,259 entries | 231 ms, then 123 ms |
| Returning from a game, from the exit button (median of 20) | 2,549 ms |

| Scroll step, covers in memory (median) | Main page | Game list |
|---|---|---|
| List | 9.0 ms | 28.3 ms |
| Grid | 11.2 ms | 13.2 ms |
| Gallery | 19.6 ms | 24.2 ms |
| Tile wall / coverflow | 15.6 ms | 23.5 ms |
| Dashboard | 19.0 ms | – |
| Carousel | 30.4 ms | – |

Everything below is the first measurement from September. It stays here
for comparison.

## Device (first measurement, build 179)

| | |
|---|---|
| Hardware | DE10-Nano |
| System | Linux 5.15.1-MiSTer (armv7l), Python 3.9.6 |
| Display | 1920×1080 |
| C module | libdragend version 3 |
| Collection | 30,064 games in 22 categories |
| As of | build 179, 2026-09-21 |

## Image chain — comparable between devices

Computed on a **generated** 1200×1600 test image, independent of what
is on the card. Three runs:

| | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Downscale to 578×770, area average (C) | 114.50 ms | 111.70 ms | 112.13 ms |
| Downscale to 578×770, nearest (C) | 26.65 ms | 26.13 ms | 26.21 ms |
| Downscale to 176×235, area average (C) | 45.98 ms | 44.28 ms | 44.56 ms |
| Downscale to 176×235, nearest (C) | 3.89 ms | 3.81 ms | 3.93 ms |
| **C versus Python** | **×121** | **×123** | **×124** |

The three runs agree within **2 %**.

578×770 is the cover column box at 1080p, 176×235 a grid tile.
"Nearest" is sharp downscaling for CRTs (*System → Covers & game data → Advanced*) —
4.3 times cheaper than smooth averaging for the large box, 11 times for
the tile.

| Thumbnail cache (run 3) | |
|---|---|
| Pack and write a 578×770 thumbnail | 694 ms |
| Read and unpack a 578×770 thumbnail | 90 ms |
| Read and decode a 1200×1600 PNG | 259 ms |

## Startup

| | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Startup until categories are ready | 3,411 ms | 3,525 ms | 3,482 ms |
| **per game** | **0.114 ms** | **0.117 ms** | **0.116 ms** |

Depends on the collection, hence also given per game.

## Scrolling

Run 3, measured in the Arcade category (1027 entries), per step,
**without** waiting for the display refresh:

| Game list | cover has to be computed | cover already in memory |
|---|---|---|
| List | 264 ms | 79 ms |
| Grid | 72 ms | 50 ms |
| Gallery | 183 ms | 104 ms |

| Main page | cold | warm |
|---|---|---|
| List | 50 ms | 32 ms |
| Grid | 44 ms | 42 ms |
| Gallery | 77 ms | 74 ms |

**When reading this:** "cover has to be computed" is the upper bound.
While scrolling for real, the frontend skips the cover column during
fast scrolling and computes only when you stop. After *Prepare
thumbnails*, everyday use lies between the two columns.

| Frame transfer | |
|---|---|
| Copy the whole frame (7.9 MB) | 12.6 ms |
| Waiting for the display refresh (60 Hz) | +13.0 ms |

## How these numbers came about

The first two runs mostly found faults **in the measuring tool** —
among other things, the bench initially measured whatever category it
happened to land in, once a category with a single entry, i.e. a still
image. The scrolling figures above therefore come from run 3 only. The
image chain was never affected, because it does not depend on the
collection — hence all three runs there.

Measurements from other devices, resolutions or collection sizes are
welcome: run `--bench` and send `/tmp/dragend_bench.txt`.
