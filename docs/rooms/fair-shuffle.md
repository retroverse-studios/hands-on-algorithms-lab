# Fair shuffle: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/fs_model.py`, the code `src/rooms/fs.inc`, the test `tests/test_fs.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**A shuffle can look random and still not be fair.** Three cards, A, B and C, are shuffled ten thousand times two ways, and each of the six orders they can come out in is counted.

- **The obvious way**: take each card in turn and swap it with any of the three. Three swaps, three choices each: 27 runs of the dice, each as likely. 27 runs cannot share out evenly among 6 orders, so some orders must come up more often than others.
- **Fisher-Yates**: from the last card down, swap each with one at or before it. Three choices, then two: 6 runs, one for each order.

## The "wait, what?" moment

> After ten thousand shuffles the obvious way's bars are not level. ABC, CAB and CBA end under the dotted line, ACB, BAC and BCA over it, by about a quarter. Fisher-Yates's six sit on the line. Every run: it is not bad luck.

The title over the bars says why: OBVIOUS WAY: 27 RUNS, FISHER-YATES: 6 RUNS.

From the model (`python3 sims/fs_model.py`):

| | Every run of the dice | Out of 10,000, expected | Bar |
|---|---|---|---|
| Obvious: ABC, CAB, CBA | 4 of 27 each | 1,481 | 14 rows |
| Obvious: ACB, BAC, BCA | 5 of 27 each | 1,852 | 18 rows |
| Fisher-Yates: each order | 1 of 6 | 1,667 | 16 rows, the dotted line |

In 60 runs of 10,000 with different dice, the obvious way's ABC, CAB and CBA ended under the line and ACB, BAC and BCA over it every time (13 to 15 rows, and 17 to 19), and every Fisher-Yates bar ended within a row of it (15 to 17).

## The screen

The kit's 96 by 80 picture, in its one colour.

```
OBVIOUS WAY: 27 RUNS
 ...........[bars grow up]...........   dotted line at a fair share
ABC ACB BAC BCA CAB CBA
 ...........[bars grow down].........   dotted line at a fair share
FISHER-YATES: 6 RUNS
SHUFFLING  2550 OF 10000
ABC OBVIOUS  398 FY  434
```

- **Six orders**, labelled across the middle (row 30). Over each label, the obvious way's bar grows up from row 28; under it, Fisher-Yates's grows down from row 37. 11 dots wide, 16 apart.
- **A bar's height** is its count × 5 / 512 rows, at most 20, so a fair share of 10,000 (1,666) is 16 rows. The scale is fixed, so the bars grow as the run goes and the gap between them shows most at the end.
- **Two dotted lines** at 16 rows: where every bar of a fair shuffle ends.
- **The status line**: what it is doing (FIRE: GO, SHUFFLING, PAUSED, FINISHED), and pairs of shuffles done, out of 10,000.
- **The knob line**: the order under the cursor, and its two counts.
- **The cursor**, a white dot under the chosen order's label.

Screenshots from the checker's emulator, two frames laid over each other as the eye sees them: `assets/shuffle-help.png`, `shuffle-ready.png`, `shuffle-running.png`, `shuffle-done.png`.

## While it shuffles

A run is slow, 36 seconds, so the room shows it is working. The status line says SHUFFLING, and its count climbs about 37 at a time every 8 frames, with the chosen order's two counts. At each of those redraws a short burst of noise plays, a riffle: channel 0, `AUDC0` 8 (white noise), `AUDF0` 2, `AUDV0` 3, for 2 frames. It stops on pause, at the end of a run, on RESET and on leaving the room. The bars grow a row whenever a count earns one: some bar every fifth of a second or so once they start, about 2 seconds in.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Then: shuffle, pause, go on. After 10,000: count again from nothing |
| Left, right | The order the knob line shows, round the six |
| RESET | Count again from nothing |
| SELECT | Back to the menu |

## The dice

Sorting race's 16-bit xorshift, with a **Weyl sequence** added: a 16-bit count stepped by `$9E37` each roll, whose high byte is added to the roll. Each roll gives four draws of two bits, from the bottom. A number 0 to 2 is a draw, and another draw if it was 3. A number 0 to 1 is a draw's low bit.

The Weyl sequence is there because the model caught a problem before any 6507 code was written: a run of 10,000 pairs takes more rolls than the xorshift's whole cycle of 65,535 seeds, so the counts came out nearly exactly even, with about a seventh of the scatter real chance gives. In a room about fairness that would have shown Fisher-Yates's bars too level to be true. With the Weyl count the cycle is about 4.3 billion rolls, and the scatter is chance's: across 60 runs, Fisher-Yates's counts spread 1,515 about a fair share (chance: 1,389), the obvious way's 1,329 (chance: 1,385). `sims/fs_model.py` checks both, and keeps the plain xorshift's 192 as the reason.

The seed is the same as Sorting race's: `$ACE1` with the frame count of the frame fire leaves the help page. The Weyl count starts at 0.

## How it is built

- **Variables**, 66 bytes from `ROOMZP` to `$DE` (`src/rooms/fs_zp.inc`). Twelve counts of two bytes, twelve drawn heights, the cards, the dice and their leftover bits.
- **Shuffling** (`FsShuffle`) goes a draw at a time and checks the time after each, so it never waits on the dice: a draw that is too big is drawn again, in the next spell if need be. A pair of shuffles may be cut anywhere and goes on where it stopped. Both ways are counted together when Fisher-Yates's second swap is done, so the counts always hold whole pairs.
- **Bars** grow a row at a time (`FsBar`), and only when a count earns its bar a new row. `PicOr` in the fixed slice lights the dots of a byte in one row: a whole byte and three dots of the next make a bar's row.
- **The numbers** are drawn again every 8 frames while shuffling, each time with the riffle. The state's word is drawn when the state changes.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| A draw, in `FsShuffle` | One draw, and at the end of a pair the counting: a roll (62 cycles), two orders, two counts (98 each), the cards put back | 6.9 ticks, measured on the first version, a roll a unit | 9 |
| `FsBar` | Find a bar shorter than its count, and grow it a row | 1,162 cycles, 18.2 ticks | 21 |
| `FsText` | The shuffles done, or the chosen order's name or one of its counts | 1,936 cycles, 30.2 ticks | 34 |
| `FsFixed` | A half line of fixed text, or a dotted line | 1,627 cycles, 25.4 ticks | 34 |

Measured with `make run` over a whole run of 10,000, 2026-11-30. Every frame 262 lines. About 4.7 pairs a frame: **a run takes 2,142 frames, 36 seconds.**

- **Space**: the room's slice has 757 bytes free; the fixed slice 238 after `PicOr`.
- **Text and tables** come from the model through `tools/make_fs.py`.

## The test

`tests/test_fs.py`, about 45 seconds. The cartridge shuffles as many pairs a frame as it has time for, so after every frame the model is moved on to the cartridge's number of pairs, and the twelve counts, the state, the chosen order, the redraw clock and the riffle's three sound registers must be the model's. The riffle sounded on 534 of a run's frames, and was silent when paused and at the end. At the end of a run the dice must be where the model's are. RESET throws away a pair half done, so there the test takes the dice from the cartridge. Whenever the drawing has caught up, every dot must be the model's: bars, dotted lines and text, and the cursor on its row. It runs a whole run of 10,000, the knob round both ways, pause, RESET while shuffling, and 80 random pushes.

## Not done

- **The bars' scale is fixed**, so for the first half of a run the bars are short and the gap is hard to see. Scaling to the shuffles done so far (a fair share always 16 rows) would show it from early on, at the cost of bars that shrink as well as grow.
- 36 seconds for 10,000 is slow to watch, and Michael is content with that (decision 13). Fewer shuffles, or a faster draw, would shorten it.
- No deck bigger than three cards. With four, the obvious way has 256 runs for 24 orders.
