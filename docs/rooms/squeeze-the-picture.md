# Squeeze the picture: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/sq_model.py`, the code `src/rooms/sq.inc`, the test `tests/test_sq.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Run-length encoding: a file is made smaller by saying how long each run is.** The console's own picture is the file. Kept plainly, a dot a bit, the top 48 rows are 576 bytes. Kept as runs, "12 dark, 3 light, 7 dark ...", a plain picture is a few long runs and a handful of bytes. But a picture of noise is runs of one or two dots, a byte each, and comes out bigger than the picture it squeezes.

## The "wait, what?" moment

> The house squeezes to 22% of the raw size. Noise squeezes to 400%: four times bigger. And stripes across squeeze to 6%, while the same stripes turned on their side, as bars, double.

From the model (`python3 sims/sq_model.py`) and the cartridge, which agree:

| Picture | Squeezed | Of the raw 576 |
|---|---|---|
| Blank | 37 bytes | 6% |
| The house | 125 bytes | 22% |
| Stripes, 4 rows each, across | 37 bytes | 6% |
| Bars, 4 dots each, down | 1,153 bytes | 200% |
| Noise, half the dots lit at random | 2,230 to 2,416 bytes over 200 pictures, 2,307 on average | about 400% |

The direction matters because the runs are read across the rows: stripes across are long runs, bars down are runs of four.

## The encoding

Read across the rows from the top, left to right. Each run of dots of one colour is a byte holding its length. Runs alternate dark and light, and the first is dark, so a picture that starts lit starts with a run of 0. A run longer than 255 is written as 255, then a run of 0 of the other colour, then the rest. So a blank canvas is 18 runs of 255, each with a 0 after it, and a run of 18: 37 bytes.

The percent is the squeezed size over 576, rounded half up, worked out as (25n + 72) / 144.

## The screen

The kit's 96 by 80 picture, in its one colour.

```
   the canvas: rows 0 to 47, all 96 dots
RAW           576 BYTES      row 50
SQUEEZED      125 BYTES      row 57
 22% OF THE RAW SIZE         or "COUNTING...", or "400%: BIGGER THAN RAW"
PICTURE     HOUSE
```

The cursor is the kit's: white, 2 dots wide. Screenshots from the checker's emulator: `assets/squeeze-help.png`, `squeeze-house.png`, `squeeze-bars.png`, `squeeze-noise.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Then, held, it draws under the cursor, 2 dots at a time. Pressed on a lit dot, it rubs out instead, for as long as it is held |
| Stick | Moves the cursor: a row, or 2 dots across, a push; held for 12 frames, every frame |
| RESET | The next ready-made picture: blank, the house, stripes, bars, noise (new noise each time). Not while one is being made |
| SELECT | Back to the menu |

The room starts with the house and the cursor in the middle.

## How it is built

- **Variables**, 46 bytes (`src/rooms/sq_zp.inc`).
- **Making a picture**: the canvas is cleared a column a unit (`ClearCol`), then made a unit at a time: the house is 63 spans, lit or put out, drawn with `PicSpan` from a table the model writes; stripes a row with `PicSpan`; bars and noise a row of twelve bytes with `PicOr`, noise rolling Sorting race's dice for each byte, from the bottom row up.
- **Drawing**: the kit's `Plot` and `Unplot`, two dots a frame. `PicGet`, in the fixed slice, reads the dot under the cursor when fire is pressed.
- **The count** starts again from the top whenever the picture changes, half a row (six bytes, read with `PicGet`) a unit, a dot at a time. It takes about 30 frames. Only a count that finished without a change is shown, so while fire is held the number waits, and the status line says COUNTING.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `RlCount` | Half a row counted | 2,128 cycles, 33.2 ticks | 40 |
| `RlText` | Half a line, built and drawn | 2,722 cycles, 42.5 ticks | 46 |
| `RlMake` | A row of noise, or a span | 1,724 cycles, 26.9 ticks | 30 |
| `RlPct` | The percent, after a count | 1,124 cycles, 17.6 ticks | 21 |

The controls (`RlInput`, 6.3 ticks at most) run first in the frame without asking. Measured with `make run`, 1,800 frames: every picture, and drawing, 2026-11-30. Every frame 262 lines.

- **Space**: the room is in slice 11, with 440 bytes free. It added nothing to the fixed slice, which has 183 bytes free.
- **Text and tables** come from the model through `tools/make_sq.py`.

## The test

`tests/test_sq.py`, about 25 seconds. The model gets the cartridge's seed when the room is entered, and the same pushes, and is told whether the cartridge is still making a picture. After every frame the cursor, the cursor's row as the kernel draws it, the picture chosen and the brush must be the model's: about 2,900 frames. Whenever the picture is made and counted, every dot must be the model's, which checks the squeezed size and the percent. It goes through the five pictures with RESET, draws a line on the blank, holds the stick, rubs out on the house, runs into the edges, and makes 150 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a click while the pen is on the picture. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The squeezed picture is counted, not kept: the room does not decode it back, so it does not show that nothing is lost.
- Drawing is one brush, 2 dots wide.
