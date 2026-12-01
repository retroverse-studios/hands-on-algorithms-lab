# Shortest way home: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/sw_model.py`, the code `src/rooms/sw.inc`, the test `tests/test_sw.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Dijkstra's algorithm: the shortest way, by spreading nearest first.** From home, settle the nearest place not yet settled, then look along its roads and note any place now reached by a shorter way. The first time a place is settled, the way to it is the shortest there is.

This is one trip, home to one place. It is not the travelling salesman of Hands-on AI Lab (its Shortest route room), which looks for the shortest tour through every place. The help page has no room to say so; this spec and the landing page do.

## The "wait, what?" moment

> Ask for the far corner, and the spread settles every other place in town before it gets there. Ask for a place two roads from home, and it is done after a handful.

From the model (`python3 sims/sw_model.py`), 1,000 towns each:

| Asked for | Places looked at, of 24 | The way, on average |
|---|---|---|
| The far corner | 24, every time | 110 dots |
| The fourth place of the third row | 16.2 on average | |

Dijkstra's distances are checked against Bellman-Ford's (every road, again and again) for all 1,000 towns, and a place's distance never changes once it is settled.

On the cartridge, in the test: the far corner, 118 dots, 24 of 24 looked at, in 354 frames; a place near home, 6 of 24; after a pause, 20 of 24.

## The screen

The kit's 96 by 80 picture, in its one colour.

```
=--=--=----=---=      places at uneven spacings; roads across and down
|  |     |  |  |      a reached place: 3 dots above and below it
=--=  =--=--=  =      a settled place: a 5 by 5 box round it as well
|     |     |  |      the shortest way, once found: a second line beside it
NEAREST NOW:  41 DOTS
LOOKED AT 10 OF 24
SPREADING, NEAREST FIRST
 31 ROADS   24 PLACES
```

- **The town**: 6 places across and 4 down. Columns 11 to 18 dots apart and rows 11 to 14, from the dice, so roads differ in length; a road is as long as it is drawn. Every place keeps its road left, its road up, or both (from the dice; the top row only left, the left column only up), so every place can be reached and some roads are missing.
- **Home** is the top left place. The place asked for has the kit's cursor on it.
- **Row 50**: while spreading, the distance of the place just settled; when done, the way's length.
- **Row 57**: places looked at (settled) of 24.
- **The status line**, and **the knob line**: roads and places.

Screenshots from the checker's emulator: `assets/home-help.png`, `home-ready.png`, `home-spreading.png`, `home-done.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room, and a town. Then: spread, pause, go on. Done: a new town |
| Stick | Before the spread: which place to find the way to (not home) |
| RESET | A new town |
| SELECT | Back to the menu |

The room starts with the far corner asked for. A place is settled every 15 frames, four a second.

## How it is built

- **Variables**, 85 bytes, all a room has (`src/rooms/sw_zp.inc`): the town's columns and rows, each place's flags and distance, the dice. A place's flags: its roads left and up (bits 0 and 1), the way it was reached (bits 2 to 4), its mark drawn (bit 5, the cartridge's own), reached (6), settled (7).
- **Distances fit a byte**: by the roads back toward home, every place is at most 91 + 44 dots away.
- **The priority queue** is a scan of all 24 places for the nearest reached and not settled; ties go to the first.
- **Drawing**: roads with `PicSpan` and `PicVert`; a settled place's box in the settling unit; a reached place's mark in a unit of its own (`SwMark`), which keeps the settling unit short.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `SwSettle` | The scan, the place settled and boxed, its roads looked along | 1,986 cycles, 31.0 ticks | 35 |
| `SwText` | Half a line, built and drawn | 2,555 cycles, 40.0 ticks | 44 |
| `SwPlace` | A place of a new town and its roads back | 1,122 cycles, 17.5 ticks | 20 |
| `SwMark` | A reached place found and marked | 982 cycles, 15.3 ticks | 18 |
| `SwRoute` | A road of the shortest way drawn again | 570 cycles, 8.9 ticks | 12 |

A new town (`SwTown`, 32.4 ticks) is made at once on fire or RESET, first in the frame's work. Measured with `make run`, twelve towns spread to the far corner, 2026-11-30. Every frame 262 lines.

- **Space**: the room's slice has 388 bytes free. Nothing added to the fixed slice, which has 183 free.
- **Text and tables** come from the model through `tools/make_sw.py`.

## The test

`tests/test_sw.py`, about 40 seconds. The first town is built the moment the player enters, so the test finds the one seed, from the frame count, whose town is the cartridge's. After every frame the model is moved on to the cartridge's count of places settled, and the state, the place asked for, the town, and every place's flags and distance must be the model's. Whenever the drawing has caught up, every dot must be the model's and the cursor on the place asked for. It spreads to the far corner, to a place near home, with a pause (nothing settles while paused, and the stick does nothing), and 100 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a click as each place is settled, and a chime when the place asked for is. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- Road lengths are not written on the map: the picture is to scale instead.
- The places are dots where roads meet until reached; the marks are small.
