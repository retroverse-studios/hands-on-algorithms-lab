# Cloakroom: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/cr_model.py`, the code `src/rooms/cr.inc`, the test `tests/test_cr.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Hashing, and how soon two things collide.** A coat's peg is worked out from its owner's name, so it is found again at once without looking at every peg. But two names can give the same peg, and that happens far sooner than people guess.

## The "wait, what?" moment

> 365 pegs. How many coats before two names want the same peg? Most people guess a hundred or more. The console's runs average about 24.

With pegs chosen at random the first clash comes, on average, at coat 24.6 of 365, and the chance of one passes a half at 23 coats (the birthday problem). Halve the pegs and it comes only about a third sooner: on average 9.5 coats for 50 pegs, 13.2 for 100, 18.4 for 200. That is the square root at work.

From the model (`python3 sims/cr_model.py`), 2,000 runs each, with the room's own names and hash:

| Pegs | First clash, on average | At random | Latest of the 2,000 |
|---|---|---|---|
| 50 | 9.5 | 9.5 | 27 |
| 100 | 13.7 | 13.2 | 42 |
| 200 | 19.5 | 18.4 | 58 |
| 365 | 23.2 | 24.6 | 70 |

On the cartridge, in the test: 41 runs nonstop at 365 pegs, first clash at coat 24.2 on average.

## The screen

The kit's 96 by 80 picture, in its one colour.

```
. . . . . . . . . . . . . . . . . . . . . . . .    pegs, 24 a row: a dot each
. . = . . . . . = . . . . . . . . . . . . . . .    a coat hangs under its peg
. . . . . . = . . . . . . . . . . . . . . . . .    the clash's peg is solid
COAT  15    JONO PEG  50
  3 RUNS    AVERAGE  13
MOKO HAS IT. FIRE: AGAIN
365 PEGS    ONE RUN
```

- **Pegs**: peg k (from 0) is at row k / 24, place k mod 24. A peg is a dot; its cell is 4 dots wide and 3 rows tall, so 365 pegs fill rows 0 to 47.
- **A coat**: 3 dots by 2 rows under its peg. **The clash**: the peg's own row is filled as well.
- **Row 50**: the last coat: how many so far, its name, its peg (from 1).
- **Row 57**: the runs counted and the coats a run, rounded.
- **The status line**: ready, hanging, or whose the peg already was. **The knob line**: pegs and speed.

Screenshots from the checker's emulator: `assets/cloak-help.png`, `cloak-ready.png`, `cloak-clash.png`.

## Names and the hash

256 names of two syllables, the first from BA BE BO DA DE DI JO KA LE LI MA MO NA RO SA TE, the second from NA RA LA MI NE RI SA TO NO RO LI KO DA VI BE LO: name n is first n / 16, second n mod 16. The hash is the usual simple one for words (djb2): start at 5381, and for each letter multiply by 33 and add the letter, in 16 bits. The peg is that number's remainder after dividing by the pegs.

A run takes the names in the order first, first + step, first + 2 steps ..., counting round 256. The step is odd, so no name comes twice. Both come from the dice at the start of each run: Sorting race's xorshift, seeded from the frame count when the player enters the room.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Ready, or after a clash: a new run |
| Up, down | Pegs: 50, 100, 200, 365. Not while hanging. Clears the runs counted |
| Left | One run at a time, a coat every 10 frames |
| Right | Nonstop: a coat every 2 frames, and a new run 90 frames after each clash |
| RESET | Clears the pegs and the runs counted |
| SELECT | Back to the menu |

The room starts with 365 pegs, one run at a time.

## How it is built

- **Variables**, 42 bytes (`src/rooms/cr_zp.inc`). Which pegs are taken is not kept in variables: the picture keeps it, and `PicGet`, in the fixed slice, reads back the dot at the left of a coat's top row.
- **The remainder** without division: take away the pegs times 1,024, 512 ... 1, whenever it fits, but never a multiple bigger than 16 bits; the largest that fits stands in for the bigger ones (`tools/make_cr.py`). Checked for every 16-bit number and every number of pegs.
- **Whose peg it was** is found after a clash by hashing the run's earlier names again, one a unit, until one gives the same peg.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `CrHang` | A coat: its name hashed, its peg read, drawn | 1,946 cycles, 30.4 ticks | 34 |
| `CrText` | Half a line, built and drawn | 2,718 cycles, 42.5 ticks | 45 |
| `CrGridRow` | A row of 24 empty pegs | 1,623 cycles, 25.4 ticks | 27 |
| `CrSearch` | One earlier name hashed again | 1,427 cycles, 22.3 ticks | 25 |

Measured with `make run`, 4,000 frames: runs at every number of pegs, one at a time and nonstop, 2026-11-30. Every frame 262 lines.

- **Space**: the room's slice has about 390 bytes free. `PicGet` took the fixed slice to 183.
- **Text and tables** come from the model through `tools/make_cr.py`.

## The test

`tests/test_cr.py`, about 3 minutes. The model gets the cartridge's seed when the room is entered, and the same pushes. After every frame the model is moved on to the cartridge's count of runs and coats, and the state, the pegs, the speed, the last coat and its peg, the runs and the coats counted must be the model's: about 10,700 frames. Whenever the drawing has caught up, every dot must be the model's, and whose peg it was. It runs five runs at 365 pegs, one at each other size, 6,000 frames nonstop, and 100 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a click as each coat is hung, and a buzz when two want one peg. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The player does not type names; the console picks them. A run could in principle reach coat 256, the count's limit; the model's longest in 8,000 runs is 70.
- The average is of the room's own 256 names, which share pegs a little more often than names at random would at 100 and 200 pegs, and a little less at 365.
