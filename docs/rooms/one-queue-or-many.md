# One queue or many: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/qu_model.py`, the code `src/rooms/qu.inc`, the test `tests/test_qu.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Queueing.** Two shops with four tills each, and the same shoppers come to both, at the same minutes, each taking the same time at a till. Shop A has one line for all four tills: whoever is first goes to the next till free. Shop B has a line at each till: a shopper joins the shortest and stays in it. One line waits less. And how busy the shops are matters far more than people expect.

## The "wait, what?" moment

> Every day, the one line waits less than the four, though the four shoppers chose well. And at 95% busy, everyone waits about three times as long as at 80%: a little busier, a lot more waiting.

From the model (`python3 sims/qu_model.py`), 200 days of 3,000 minutes at each level:

| Busy | One line waits, on average | Four lines | One line wins |
|---|---|---|---|
| 80% | 4.9 minutes | 5.9 minutes | 200 days of 200 |
| 90% | 9.5 | 10.9 | 200 of 200 |
| 95% | 14.9 | 16.5 | 200 of 200 |

95% busy waits 3.0 times as long as 80%. On the cartridge, in the test, one day each, flat out: 80% busy, 901 shoppers, one line 3.8 minutes and four lines 4.7; 95% busy, 1,068 shoppers, 9.2 and 10.9.

Four lines lose because a till can stand empty while another has a line, and because a shopper who chose a line cannot leave it when someone ahead has a big trolley. Choosing the shortest line, as these shoppers do, narrows the gap; choosing any line would widen it.

## The shoppers

- **When they come**: each minute, a shopper comes with a chance out of 256 from the dice: 79, 89 or 94, for 80, 90 or 95% busy.
- **How long at a till**: one of 16 kinds, minutes 2, 3, 4, 5, 6, 7, 8, 9, 3, 4, 5, 6, 20, 24, 28, 32: mostly quick, a few with big trolleys, 10.375 on average. A shopper's kind comes from a table of 256 made once from the dice (`KIND_SEED`), in the order shoppers come, from a place the dice choose for each day.
- **The wait** is the minutes spent in a line, not at a till: each minute, everyone in a line waits a minute more; the average is all those minutes over the shoppers so far.
- **A day** is 3,000 minutes. Then the shops close and the status line says which line won, on the minutes waited all told.

## The screen

The kit's 96 by 80 picture, in its one colour.

```
###  ..........              shop A: four tills, and one line between them
###
###  ..                      shop B: four tills, a line at each
###  ...
###  .
###  ..
ONE LINE    WAIT   15.6
FOUR LINES  WAIT   16.3
MINUTE  3000 1090 PEOPLE
CLOSED. ONE LINE WINS
95% BUSY    FLAT OUT
```

- **Tills**: 8 dots wide, 3 rows tall, four to a shop, 4 rows apart: shop A's from row 0, shop B's from row 20. The bottom row is always lit; the top two are lit while the till is busy.
- **Lines**: each shopper 2 dots by 2 rows, 3 dots apart from dot 12, the first nearest the tills. Shop A's one line is on rows 6 and 7; shop B's line k on rows 20 + 4k and the next. A line shows its first 28 shoppers; the model's longest line in 600 days is 36, in shop A at 95%.
- **Text**, rows 40 to 72: each shop's average wait to a tenth of a minute, the minute and the shoppers so far, the status line and the knob line.

Screenshots from the checker's emulator: `assets/queue-help.png`, `queue-ready.png`, `queue-open.png`, `queue-closed.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Then: open, pause, go on. Closed: a fresh day |
| Up, down | How busy: 80, 90, 95%. Not while open. A fresh day |
| Left, right | Speed: slow (a minute every 15 frames), fast (every 2), flat out |
| RESET | A fresh day |
| SELECT | Back to the menu |

The room starts at 80% busy, fast. Flat out, a day takes about 32 seconds.

## How it is built

- **Variables**: all 85 bytes a room has (`src/rooms/qu_zp.inc`). Shop A's line is always the last shoppers to come, so it is kept as a length: the first in it came QUN − QUAL, and its kind is in the table. Shop B's lines keep each shopper's kind, 4 bits, 16 to a line; the model's longest line in shop B in 600 days is 10.
- **The picture** is kept as drawn in a few bytes (each line's length drawn, the tills drawn busy), and `QuDraw` puts right one thing a unit, a till or the shopper at the end of a line. Not flat out, a minute waits until the picture has caught up.
- **The averages**: the minutes waited times 10, over the shoppers, rounded half up, by shift and subtract. The result is under 65,536, so 16 steps do it, not 24.
- **Text**: the words that never change ("ONE LINE    WAIT", "MINUTE", "PEOPLE") are drawn once after clearing; the numbers are drawn again every 8 frames while open, but only once all the text waiting is drawn, so the status line is never kept waiting.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `QuMinute` | A minute in both shops | 1,688 cycles, 26.4 ticks | 30 (flat out) |
| `QuText` | A piece of text, built and drawn: a wait with its division | 2,888 cycles, 45.1 ticks | 47 |
| `QuName` | Words that never change | 2,140 cycles, 33.4 ticks | 47 |
| `QuDraw` | One thing drawn again | 835 cycles, 13.0 ticks | 16 |

Not flat out, the minute comes in the frame's first work spell with the controls, untimed: `QuClock`, with it, 23.4 ticks at most, of the spell's 62. Measured with `make run`, 5,000 frames at every speed and two levels, 2026-11-30. Every frame 262 lines.

- **Space**: the room is in slice 12, with about 135 bytes free; its table of kinds is two to a byte. Nothing was added to the fixed slice: 183 bytes free.
- **Text and tables** come from the model through `tools/make_qu.py`.

## The test

`tests/test_qu.py`, about 80 seconds. The model gets the cartridge's dice and the table's start when the room is entered, and the same pushes. After every frame the model is moved on to the cartridge's minute, and then the state, how busy, the speed, the minute, the shoppers, every till, the one line, each of the four lines shopper by shopper and the minutes waited must be the model's: about 8,400 frames. Whenever the drawing has caught up, every dot must be the model's. It checks fast (200 minutes in 400 frames) and slow (20 in 300), the status line while open, a whole day at 80% and at 95% flat out, and 100 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a chime at closing time. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- Shoppers in shop B never change lines, and no one leaves a line. A shopper who finds every line of shop B full would not join shop B; the model shows this never happens.
- The wait counts only time in a line. A shopper's own time at the till is the same in both shops.
