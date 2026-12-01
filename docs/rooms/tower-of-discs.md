# Tower of discs: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/tw_model.py`, the code `src/rooms/tw.inc`, the test `tests/test_tw.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Recursion, and what it costs.** A tower of discs is to be moved from the left peg to the right, a disc at a time, never a bigger disc on a smaller. The console solves it the way the puzzle is always explained: to move a tower of n, move the n − 1 above the bottom disc out of the way, move the bottom disc across, then move the n − 1 back on top. That takes 2ⁿ − 1 moves, so one disc more doubles the work.

## The "wait, what?" moment

> Flat out, a tower of 10 takes the console 10 seconds. Push up once, to 11, and it takes 20. The line under the board says how long at one move a second: 10 discs 17 minutes, 15 discs 9 hours.

From the model (`python3 sims/tw_model.py`), at one move a second:

| Discs | Moves | Time |
|---|---|---|
| 3 | 7 | 7 seconds |
| 10 | 1,023 | 17 minutes |
| 11 | 2,047 | 34 minutes |
| 15 | 32,767 | 9 hours |
| 20 | 1,048,575 | 12 days |
| 64, the legend's | 18,446,744,073,709,551,615 | 585 billion years |

The room goes up to 15 discs, the most the picture holds; the help and this table carry the rest. On the cartridge, flat out: 10 discs in 586 frames, 11 in 1,171, 2.00 times as long.

## The screen

The kit's 96 by 80 picture, in its one colour.

```
MOVE      40 OF    127
   |          |          |         three poles
   |         _|_         |
  ___       _____       ___        discs: disc k is 2k + 1 dots wide
____________________________       the board
1 A SECOND: 2 MINUTES
MOVING.   FIRE: PAUSE
 7 DISCS    10 A SECOND
```

- **The count**, row 0: moves made, out of 2ⁿ − 1.
- **Three poles** at dot columns 16, 48 and 80, from row 9 to 55, and the board on row 56.
- **Discs**, 2 rows tall and a row apart, the bottom one on rows 54 and 55.
- **Row 58**: how long the whole tower takes at one move a second.
- **The status line**, and **the knob line**: discs and speed.

Screenshots from the checker's emulator, two frames laid over each other: `assets/tower-help.png`, `tower-ready.png`, `tower-moving.png`, `tower-done.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Then: start, pause, go on. Done: a fresh tower |
| Up, down | Discs, 1 to 15. Not while moving. A fresh tower |
| Left, right | Speed: 1 a second, 10 a second, 60 a second, flat out. Any time |
| RESET | A fresh tower |
| SELECT | Back to the menu |

The room starts with 4 discs at 10 a second.

## The recursion

The 6507's stack has 12 bytes in this kit, far too few for recursion 15 deep. So the console keeps its own list of jobs in zero page, `TSTK`: each byte a tower to move, its size in the high four bits, the peg it is on and the peg it goes to in the low four. To make a move it takes the last job off the list. A single disc, it moves. A tower of n, from f to t, it puts back as three: n − 1 from the spare peg to t; 1 from f to t; n − 1 from f to the spare, last, so it is done first. The list is never more than 29 long, for 15 discs. Any correct recursion makes the same moves in the same order; the model keeps the same list the same way.

## How it is built

- **Variables**, 83 bytes from `ROOMZP` to `$F0` (`src/rooms/tw_zp.inc`): the peg of each disc, the height of each peg, the list of jobs, the count.
- **Drawing**: `PicSpan`, in the fixed slice, lights or puts out a row of dots from one column to another, a byte at a time; `PicVert` lights a column of dots. A move puts out the disc's two rows on its peg, lights the pole through them again, and lights two rows on the other peg.
- **The clock** waits until a fresh tower is drawn. At 1, 10 or 60 a second a move is due every 60, 6 or 1 frames and comes first in the frame; flat out, moves fill whatever time is left, and the count is drawn again every 4 frames.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `TwMove` | One move, with the jobs it unfolds first | 2,979 cycles, 46.5 ticks: the first move of 15, unfolding 14 jobs | 49 |
| `TwText` | Half a line, built and drawn: the count with its comma | 2,817 cycles, 44.0 ticks | 47 |
| `TwBoard` | The board, or a pole | 1,232 cycles, 19.2 ticks | 22 |
| `TwFirst` | A disc of a fresh tower | 915 cycles, 14.3 ticks | 16 |

Measured with `make run`, a tower of 15 flat out for 2,100 frames and one of 7 to the end, 2026-11-30. Every frame 262 lines. Flat out is about 1.75 moves a frame: 15 discs take about five minutes.

- **Space**: the room's slice has 522 bytes free. The fixed slice had 32 bytes free after `PicSpan` and `PicVert`; Settings' changes made it 215 (`docs/rooms/settings.md`). Later rooms should still draw with these first.
- **Text and tables** come from the model through `tools/make_tw.py`.

## The test

`tests/test_tw.py`, about 65 seconds. After every frame the model is moved on to the cartridge's count of moves, and the discs on every peg, the heights, the state, the tower's size and the speed must be the model's: about 6,600 frames. Whenever the drawing has caught up, every dot must be the model's. It runs a tower of 4 to the end, one move a second for ten seconds (10 moves), 60 a second, towers of 10 and 11 flat out to the end, 1,200 frames of 15, a tower of 1, and 120 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a click for each disc moved, and a chime when the tower is across. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The player cannot move discs by hand; the console does all of it. The list of jobs is not shown.
- The status line at the end says 2^N − 1, not the number of discs.
