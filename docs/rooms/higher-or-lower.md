# Higher or lower: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/bs_model.py`, the code `src/rooms/bs.inc`, the test `tests/test_bs.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Halving finds anything fast, and a bigger book hardly slows it.** The console picks a page; you guess, and it says HIGHER or LOWER. Guess in the middle of the pages still possible, every time, and each guess throws away half of them. That is binary search, the way anyone finds a word in a dictionary.

## The "wait, what?" moment

> A book of a million pages, and pressing fire and nothing else finds the page in 20 guesses at most. Push up for two million: the knob line says MOST 21. Four million: 22. Twice the book, one guess more.

From the model (`python3 sims/bs_model.py`):

| Pages | Most guesses, halving | Average, halving | Average, a slot picked at random each time |
|---|---|---|---|
| 100 | 7 | | |
| 1,000 | 10 | | |
| 1,000,000 | 20 | 19.0 | 24.3 (40 at most, in 2,000 games) |
| 2,000,000 | 21 | | |
| 4,000,000 | 22 | 20.9 | 26.8 (41 at most) |

Every page of the 100- and 1,000-page books was played by halving and none took more than 7 and 10. On the cartridge, fire alone never took more than halving's most, in 3 or 4 games of every size.

## The screen

The kit's 96 by 80 picture, in its one colour.

```
 13  736,938  HIGHER         the last six guesses: number, page, answer
 14  736,999  LOWER
 15  736,968  LOWER
 16  736,953  HIGHER
 17  736,960  LOWER
 18  736,956  FOUND!
|_|_|_|_|_|_|_|_|_|_|_|_|_|_|_|   the pointer's bar: sixteen slots
736,956            736,956     the first and last page still possible
            1 PAGE LEFT
FOUND IT IN  18 GUESSES.       or: 730,469? FIRE: GUESS
1,000,000 PAGES  MOST 20       the book, and halving's most
```

- **The log**, rows 0 to 30: the last six guesses.
- **The pointer's bar**, rows 39 to 47: a line from the first page still possible to the last, a tick at each of slots 1 to 15 (taller at 4, 8 and 12), and the kit's cursor under the chosen slot. The pointer's page is first + (last − first) × slot / 16, rounded down: slot 8 is the middle.
- **The range** (row 48) and **pages left** (row 56).
- **The status line**: the page the pointer is on, or how many guesses it took.
- **The knob line**: the size of the book, and the most guesses halving can need for it.

Screenshots from the checker's emulator, two frames laid over each other: `assets/search-help.png`, `search-guessing.png`, `search-found.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Then: guess the page the pointer is on. Once found: another page |
| Left, right | Move the pointer, slots 1 to 15. It goes back to the middle after each guess |
| Up, down | The size of the book: 100, 1,000, 1,000,000, 2,000,000, 4,000,000 pages, round. A new page |
| RESET | A new page, the same book |
| SELECT | Back to the menu |

## The rules

- **The page** is rolled from Sorting race's xorshift: three rolls, low byte first, kept to the bits of the next power of two (127 for 100 pages ... 4,194,303 for four million), rolled again if not under the size, then one added. No roll is thrown away more than 12 times in a row from any starting seed (the model checks all 256).
- **A guess** at page g: the same as the page, FOUND; the page above it, HIGHER and the first page left is g + 1; below, LOWER and the last is g − 1. The count stops at 255; always guessing at the first slot, the worst there is, takes 202 at most.
- **The seed** is Sorting race's: `$ACE1` with the frame count of the frame fire leaves the help page.

## How it is built

- **Variables**, 79 bytes from `ROOMZP` to `$EC` (`src/rooms/bs_zp.inc`). Pages are 24-bit numbers. The log keeps six pages and their answers.
- **The pointer's page** is worked out (`BsPreview`) whenever the pointer moves or the range changes: the pages left times the slot, by four shifts and adds, over 16.
- **Text** is built a half line at a time into a 12-byte buffer, then drawn: building a seven-digit number with its commas, by taking away powers of ten, is a unit of its own.
- **The bar** is drawn once, a piece a unit: the line with `PicOr`, the ticks with the kit's `Plot`.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `BsBuild` | Half a line built: a page with its commas | 2,594 cycles, 40.5 ticks | 43 |
| `DrawStr` | Half a line drawn | 24.8 ticks | 34 |
| `BsBarPiece` | The line, a tick, or an end of the bar | 1,067 cycles, 16.7 ticks | 20 |
| `BsInput` | The controls, and a guess with its new range and pointer's page | 1,025 cycles, 16.0 ticks | runs first in the frame, with about 55 ticks free |
| `BsPick` | One try at a page: three rolls | 203 cycles, 3.2 ticks | 5 a try |

Measured with `make run` over a game of 21 guesses, 2026-11-30. Every frame 262 lines. A guess redraws nine lines, about 36 units, which takes a few frames.

- **Space**: the room's slice has 351 bytes free.
- **Text and tables** come from the model through `tools/make_bs.py`.

## The test

`tests/test_bs.py`, about 40 seconds. On every frame with no page still to pick (about 4,500), the book, pointer, count, range, page, pointer's page, log and dice must be the model's. Whenever the drawing has caught up, every dot must be the model's: ten lines of text and the bar, and the cursor under its slot, or hidden once found. It plays a game by halving, moves the pointer both ways to the ends, RESET, 3 or 4 games by halving of every size, and 150 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a chime when the page is found. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The log shows six guesses; a long game scrolls the first ones away.
- The book is pages, not words: the help page says a word is on one of them.
