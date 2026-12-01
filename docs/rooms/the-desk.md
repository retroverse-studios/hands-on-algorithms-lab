# The desk: room specification

**Status, 2026-12-01:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, the browser player or on a console. The model is `sims/dk_model.py`, the code `src/rooms/dk.inc`, the test `tests/test_dk.py`. Room 12, in the town (decision 25). The first room whose help page is in its own slice, drawn with `HelpHere`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Caching: which book goes back to the shelf.** A reader asks for books, one at a time, from a shelf of twelve, A to L. A desk holds a few. A book on the desk is a moment's work; any other is a trip to the shelf, and if the desk is full, a book on it goes back to make room. Three desks, the same asks, three rules for which goes back:

- **Oldest out**: the book that came to the desk first.
- **Least recent**: the book used longest ago. It looks back.
- **The future**: the book that will be wanted furthest ahead, or one never wanted again. Only a desk that knows the future can do it, and no rule can make fewer trips (Bélády's rule).

## The "wait, what?" moment

> Least recent only looks back, and still comes within a trip of the desk that knows the future, once the desk holds what the reader is working on. Make the desk too small, and it is the worst of the three.

RESET's reading, 40 asks:

| Desk | Oldest out | Least recent | The future |
|---|---|---|---|
| 2 books | 22 trips | 25 | 17 |
| 3 books | 16 | 11 | 10 |
| 4 books | 12 | 9 | 9 |

The reader works on three books at a time, so a desk of two cannot hold them: least recent sends back exactly the book about to be wanted again. From the model (`python3 sims/dk_model.py`), 2,000 readings as the room deals them:

| Desk | Oldest out | Least recent | The future |
|---|---|---|---|
| 2 books | 18.6 | 18.2 | 14.1 |
| 3 books | 12.8 | 11.4 | 8.9 |
| 4 books | 10.0 | 8.8 | 7.5 |

The model checks the future's rule against every possible choice of what to send back, by brute force, on 100 readings of 12 asks at every desk size: it is always the fewest trips.

## The reading

The reader works on a topic of three books, chosen by the dice from the twelve. Each ask is one of the three, unless the dice say any book, one ask in eight. Every 10 asks, one of the three changes. So most asks are for a few books, and the few drift: the pattern that makes a desk, or a cache, worth having.

## The screen

The kit's 96 by 80 picture, in its one colour, nearly all text.

- **Row 0**: `ASKED 16 OF 40  BOOK I`, the asks done and the last book asked for.
- **Row 8**: `COMING G I D G D F F G`, the next eight asks. The future's desk sees all of them, and more.
- **Each desk**, at rows 16, 32 and 48: its rule and its trips, `LEAST RECENT  TRIPS  7`; under it, at rows 22, 38 and 54, the desk, `DESK  I  D [H]`, the book just fetched in brackets and an empty place as a dash; and under that, its trips as a bar, 2 dots a trip, so the three can be compared at a glance.
- **The status line**: `FIRE: START READING`, `READING. FIRE: PAUSE`, `PAUSED. FIRE: GO ON`; done, least recent against the future: `RECENT AS GOOD AS FUTURE` (the same trips), `RECENT NEARLY AS GOOD` (1 or 2 more) or `FUTURE BEATS RECENT`.
- **The knob line**: `DESK HOLDS 3 BOOKS`.

Screenshots from the checker's emulator: `assets/desk-reading.png`, `assets/desk-done.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Ready or paused: read. Reading: pause. Done: a new reading, and read |
| Up, down | The desk: 2, 3 or 4 books. The same reading again, ready. Only when ready or done |
| RESET | RESET's reading, ready |
| SELECT | Back to the map |

The room starts with RESET's reading and a desk of three. An ask comes every 12 frames: a reading takes 8 seconds.

## How it is built

- **Variables**, all 85 bytes a room has (`src/rooms/dk_zp.inc`). The 40 asks are kept two to a byte; the desks are 4 places each.
- **Each ask**, each desk is a unit. On the desk: nothing to fetch. If not, a trip: into an empty place, the first from the left; or oldest out sends back in turn; or least recent looks back along the asks, and the future on, eight asks a unit, marking each book of the desk as it is met. The last one met goes back; if some are never met again, the first of those. The model's rule is the same, tie for tie.
- **A new reading** is made five asks a unit from Sorting race's dice, seeded from the frame count on entering; RESET's is from seed 420, chosen so that each desk size tells its part of the story, and kept in the ROM.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `DkText` | Half a line, built and drawn | 2,628 cycles, 41.1 ticks | 44 |
| `DkStep` | A desk's step, or eight asks looked along | 1,578 cycles, 24.7 ticks | 28 |
| `DkDeal` | Five asks made | 1,364 cycles, 21.3 ticks | 26 |
| `HelpHere` | Half a line of the help page | 1,644 cycles, 25.7 ticks | 32, the kit's for text |

Measured with `make run`, 4,200 frames: RESET's reading at every desk size and five new readings, 2026-12-01. Every frame 262 lines. The longest text is the line of books coming.

- **Space**: the room is in slice 15, with 261 bytes free, its help page with it. It added nothing to the fixed slice; `HelpHere` was added there for it and for the rooms after it (39 bytes, decision 25).
- **Text and tables** come from the model through `tools/make_dk.py`; its help page from `tools/rooms.py`, as `help_dk.inc`.

## The test

`tests/test_dk.py`, about 2 and a half minutes. The model gets the cartridge's seed and the same pushes. After every frame the desk size and the state must be the model's, and once a reading is made, its forty books: about 14,000 frames. Whenever the drawing has caught up, each desk's books and trips, and every dot, must be the model's after the cartridge's asks. It reads RESET's reading start to end, the same reading at desks of two and four, a new reading with a pause, 10 more readings, RESET while reading, and 100 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a click for each trip to the shelf, and a chime at the last ask. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The player cannot be the reader, or choose what goes back.
- The future's desk sees the whole reading; the line of books coming shows only eight.
