# Euclid's tiles: room specification

**Status, 2026-12-01:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, the browser player or on a console. The model is `sims/eu_model.py`, the code `src/rooms/eu.inc`, the test `tests/test_eu.py`. Room 15, in the lake (decision 26). Its help page is in its own slice.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Euclid's algorithm, for the greatest common divisor, as tiles.** A floor, a dots across and b down. Cut off the biggest square that fits, and again from what is left, until what is left is itself a square. That last square is the biggest square tile that fits both lengths exactly: their greatest common divisor. Each of Euclid's steps cuts as many squares of one size as fit, which is one division with a remainder.

## The "wait, what?" moment

> Of every floor the screen can hold, the one that takes the most steps is 89 by 55: two neighbours in the Fibonacci numbers. Every step cuts just one square, the next Fibonacci number down, and the squares curl like a shell, all the way to two of 1 by 1.

From the model (`python3 sims/eu_model.py`), every floor from 10 by 10 to 92 by 56:

| Floor | Steps | Squares | The tile |
|---|---|---|---|
| 84 by 36 (RESET's) | 2: 2 of 36, 3 of 12 | 5 | 12 |
| 89 by 55 | 9: one each of 55, 34, 21, 13, 8, 5, 3, 2, then 2 of 1 | 10 | 1 |
| 91 by 56 | 5 | 6 | 7 |
| 90 by 15 | 1: 6 of 15 | 6 | 15 |
| 64 by 48 | 2 | 4 | 16 |

89 by 55 is the only floor that takes 9 steps. The model checks every floor's last square against Python's greatest common divisor and its steps against Euclid's division steps.

## The screen

The kit's 96 by 80 picture, in its one colour.

- **The floor**, its outline from dot 2 across and row 0 down, a dots across and b down, so a + 1 dots wide.
- **Each cut**, a line down (a square cut off the left) or across (off the top) of what is left, one every 15 frames.
- **Done**, if the tile is 3 or more, a dot at every corner of the tiles over the whole floor: the tile fits both ways.
- **Row 58**: `FLOOR 84 BY 36  STEPS  2`, the steps so far.
- **The status line**: `FIRE: CUT SQUARES`; cutting, the step's squares, `2 SQUARES OF 36`; `PAUSED. FIRE: GO ON`; done, `12 BY 12 TILES FIT BOTH`, or `ONLY 1 BY 1 FITS BOTH`.
- **The knob line**: `STICK: SIZE. TRY 89X55`.

Screenshots from the checker's emulator: `assets/tiles-84.png`, `assets/tiles-fibonacci.png`.

## Controls

| Control | What it does |
|---|---|
| Stick | Ready or done: right and left the floor a dot wider or narrower, 10 to 92; down and up a dot taller or shorter, 10 to 56. Held, again after 12 frames, then every 3 |
| Fire | From the help page: into the room. Ready or paused: cut. Cutting: pause. Done: cut the same floor again |
| RESET | 84 by 36, ready |
| SELECT | Back to the map |

The player sets the floor: this room has no dice.

## How it is built

- **Variables**, 49 bytes (`src/rooms/eu_zp.inc`): the floor, what is left of it (its corner, width and height), the step, its squares and their side, and a line of text built whole.
- **A step** begins when what is left turns the other way, wider to taller or back. Its squares are the longer side over the shorter, by subtraction.
- **A cut** is one `PicVert` or `PicSpan`, the line between the square cut off and what is left.
- **The stick held** steps the floor after 12 frames and every 3 after, from the kit's `joy`; the model is given the stick every frame to repeat it the same way.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `EuText` | Half a line, built and drawn | 2,487 cycles, 38.9 ticks | 41 |
| `EuCut` | A cut, and the next step | 1,624 cycles, 25.4 ticks | 28 |
| `EuSide` | A side of the floor | 1,509 cycles, 23.6 ticks | 26 |
| `EuGrid` | Eight corners of the tiles | 1,193 cycles, 18.6 ticks | 21 |

Measured with `make run`, 2,400 frames: RESET's floor, the floor 56 down, and a narrow one, 2026-12-01. Every frame 262 lines.

- **Space**: the room is in slice 18, with 686 bytes free, its help page with it. It added nothing to the fixed slice.
- **Text and tables** come from the model through `tools/make_eu.py`; its help page from `tools/rooms.py`, as `help_eu.inc`.

## The test

`tests/test_eu.py`, about a minute and a half. The model gets the same stick, pushed and held, every frame. After every frame the floor and the state must be the model's: about 9,500 frames. Whenever the cartridge has finished its work, the step, its squares and their side, and every dot must be the model's after the cartridge's cuts. It cuts RESET's floor, sets 89 by 55 a push at a time and cuts it, holds the stick each way to the limits, pauses, cuts again, RESETs while cutting, and makes 100 random pushes and holds.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a click for each square cut, and a chime when the last square is the tile. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The tiles are shown by their corners, not drawn whole.
- Nothing shows that a step is a division; the status line says how many squares, and the count line counts the steps.
