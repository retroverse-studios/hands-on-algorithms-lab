# Pack the bag: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/pb_model.py`, the code `src/rooms/pb.inc`, the test `tests/test_pb.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**A greedy rule against trying everything: the knapsack problem.** Eight things, each with a weight and a worth, and a bag that holds only so many kilos. Greedy takes the best value for its weight first, then the next best, whatever still fits. The console then tries every one of the 256 bags that eight things make, and keeps the best.

## The "wait, what?" moment

> Greedy took the best buy first and still lost. The best bag left the best buy at home.

The first things (RESET's) are chosen so that greedy loses at every size of bag, and the best bag leaves out the best buy every time:

| Bag | Greedy | Best |
|---|---|---|
| 10 kg | worth 12 | worth 15, without the best buy |
| 15 kg | 11 kg, worth 18 | 14 kg, worth 21, without the best buy |
| 20 kg | worth 25 | worth 28, without the best buy |

The best buy is 2 kg worth 4. Greedy takes it, then the next best buys, and is left with kilos it cannot use.

From the model (`python3 sims/pb_model.py`), on 2,000 sets of things dealt as the room deals them:

| Bag | Greedy loses | The best leaves out the best buy |
|---|---|---|
| 10 kg | 23% | 3% |
| 15 kg | 26% | 2% |
| 20 kg | 24% | 1% |

On the cartridge, in the test: greedy lost 7 of 31 packings at 15 kg.

## The screen

The kit's 96 by 80 picture, in its one colour.

- **The things**, rows 0 to 15: thing k in a place 12 dots wide, 1 dot wide a kilo and 2 rows tall a point of worth. A line on row 17 under the best buy, drawn when greedy starts.
- **Row 19** the kilos of each thing, **row 25** the worth, under it.
- **Row 32**, greedy: `GREEDY   11 KG  WORTH 18`; its bag on rows 38 to 43.
- **Row 45**, the best: `BEST     14 KG  WORTH 21`; its bag on rows 51 to 56. A bag's outline is 4 dots a kilo inside; each thing in it is 4 dots a kilo less one, in the order taken.
- **Row 58**, the tally: `GREEDY LOST   7 OF  31`.
- **The status line**: `GREEDY: BEST BUY FIRST`, then `TRYING 140 OF 256`, then `BEST LEAVES OUT BEST BUY`, `GREEDY LOSES. FIRE: MORE` or `GREEDY IS BEST THIS TIME`.
- **The knob line**: `BAG HOLDS 15 KG`.

Screenshots from the checker's emulator: `assets/bag-help.png`, `bag-packing.png`, `bag-done.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Once packed: eight new things |
| Up, down | The bag: 10, 15, 20 kg. The same things packed again; the tally starts again |
| RESET | The first things again; the tally starts again |
| SELECT | Back to the menu |

The room starts with the first things and a 15 kg bag, and packs at once. Fire while packing does nothing.

## How it is built

- **Variables**, 80 bytes (`src/rooms/pb_zp.inc`): the things, their order, both bags, the tally, and a line of text built whole.
- **Best buy first** without division: thing a is the better buy if its worth times b's kilos is more than b's worth times its kilos; the products are under 81, made by shift and add. The order is an insertion sort, one thing a unit; equal buys keep their places.
- **Greedy** steps every 15 frames, so the player sees it take the best buys one by one. **Every bag** is then tried, 8 a frame, the count on the status line every 8 frames: about half a second. The best is the first bag with the most worth that fits.
- **New things** come from Sorting race's dice, seeded from the frame count when the player enters the room: kilos 1 to 9 (rolled until one fits), then worth 1 to 8.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `PbTry` | Eight bags tried | 2,578 cycles, 40.3 ticks | 44 |
| `PbBag` | A bag's outline | 2,529 cycles, 39.5 ticks | 43 |
| `PbThingRow` | A row of the things | 2,380 cycles, 37.2 ticks | 40 |
| `PbText` | Half a line, built and drawn | 2,327 cycles, 36.4 ticks | 40 |
| `PbGreedy` | Greedy's step, drawn in its bag | 2,138 cycles, 33.4 ticks | 36 |
| `PbSortStep` | A thing put in order | 2,084 cycles, 32.6 ticks | 38 |
| `PbBestSeg` | A thing drawn in the best bag | 2,059 cycles, 32.2 ticks | 35 |

Measured with `make run`, 4,000 frames: the first things at every bag, new things, RESET, 2026-11-30. Every frame 262 lines.

- **Space**: the room is in slice 10, with 400 bytes free. It added nothing to the fixed slice (183 bytes free).
- **Text and tables** come from the model through `tools/make_pb.py`.

## The test

`tests/test_pb.py`, about 2 minutes. The model gets the cartridge's seed and the same pushes. After every frame the things, the bag, whether it is packed, and the tally must be the model's: about 9,300 frames. Whenever the drawing has caught up, every dot must be the model's, and the best bag. It packs the first things at every bag, 30 new sets of things, RESET, and 80 random pushes. The model checks trying all 256 bags against a dynamic programme on 300 random sets.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a click as greedy takes each thing; once every bag is tried, a buzz if greedy lost, a chime if it was as good. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The player cannot choose the things or pack the bag by hand.
- When greedy ties the best, the best bag shown is the first found, which may differ from greedy's.
