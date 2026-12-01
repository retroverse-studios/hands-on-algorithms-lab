# Quick jobs first: room specification

**Status, 2026-12-01:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, the browser player or on a console. The model is `sims/qj_model.py`, the code `src/rooms/qj.inc`, the test `tests/test_qj.py`. Room 11, in the market (decision 25).

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Scheduling: shortest job first.** A few jobs are waiting, each a few minutes long, and one person does them one at a time. Each job waits from the start until it is done. The same jobs are done three ways, a row each: as they came, longest first, and shortest first. Doing the quick jobs first makes the average wait the smallest of any order.

## The "wait, what?" moment

> All three rows finish at the same minute: the work is the same. But the shortest-first row's jobs are done sooner, and its average wait is the smallest. Order alone changed it.

RESET's five jobs, 6, 1, 5, 2 and 3 minutes, all end at minute 17:

| Order | Average wait |
|---|---|
| As they came | 11.2 minutes |
| Longest first | 12.8 |
| Shortest first | 7.6 |

From the model (`python3 sims/qj_model.py`), 2,000 sets of jobs dealt as the room deals them:

| Jobs | Shortest first waits less than as they came | and than longest first |
|---|---|---|
| 3 | 14% | 24% |
| 5 | 19% | 31% |
| 7 | 21% | 35% |

The more jobs, the more it matters. The model checks, against every possible order of 300 random sets, that shortest first waits least and longest first most, and that every order ends at the same minute.

The price, for a second look: in the shortest-first row the longest job is always done last, so the one who brought it waits the whole time.

## The screen

The kit's 96 by 80 picture, in its one colour.

- **Three rows**, one a way, at rows 0, 18 and 36: its name, then `DONE    3` while working, or `WAIT 11.2` once all are done, the average wait to a tenth of a minute, rounded down.
- **Each way's jobs**, as boxes 5 rows tall under its name, from dot 2, each as wide as its minutes at the scale less one dot, so the boxes stand apart. The scale is the most dots a minute that fit 92 dots, and at most 8: the longest set, 42 minutes, is 2 dots a minute.
- **As the clock runs**, the inside of each row's current job fills a minute at a time, all three rows together, and a tick 2 rows tall goes under each job as it is done. The ticks of shortest first bunch at the left.
- **Row 54**: `MINUTE   9 OF  17`.
- **The status line**: `FIRE: START THE JOBS`, `WORKING. FIRE: PAUSE`, `PAUSED. FIRE: GO ON`, then `SAME END, LESS WAITING`.
- **The knob line**: `JOBS  5`.

Screenshots from the checker's emulator: `assets/jobs-working.png`, `assets/jobs-done.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Ready or paused: go. Working: pause. Done: new jobs, and go |
| Up, down | How many jobs: 3 to 7. New jobs, ready. Only when ready or done |
| RESET | RESET's jobs, as many as chosen, ready |
| SELECT | Back to the map |

The room starts with RESET's five jobs, ready. A minute is 15 frames: five jobs take about 4 seconds.

## How it is built

- **Variables**, 83 bytes (`src/rooms/qj_zp.inc`): the jobs, the two sorted orders, each way's job, start, end and sum, the averages, and a line of text built whole.
- **The orders** are insertion sorts in one unit: a job moves ahead only of one strictly shorter (longest first) or longer (shortest first), so equal jobs keep the order they came in, as the model's stable sort does.
- **Each way** keeps the job it is on, that job's start and end in minutes, and the sum of the minutes its jobs were done. The average is ten times the sum over the jobs, by a 16 by 8 bit division.
- **New jobs** come from Sorting race's dice, seeded from the frame count on entering: 1 to 6 minutes, rolled until one fits.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `QjText` | Half a line, built and drawn | 2,292 cycles, 35.8 ticks | 38 |
| `QjSort` | The orders, the total, the scale | 1,932 cycles, 30.2 ticks | 38 |
| `QjBox` | A job's box | 1,857 cycles, 29.0 ticks | 36 |
| `QjAvg` | The three averages | 1,521 cycles, 23.8 ticks | 26 |
| `QjFill` | A way's minute, and its tick | 1,479 cycles, 23.1 ticks | 27 |

Measured with `make run`, 4,200 frames: RESET's jobs, three and seven jobs, new jobs, 2026-12-01. Every frame 262 lines. The sort and the box are asked for more than measured: the sort for an order worse than any seen, the box for the widest, at 8 dots a minute.

- **Space**: the room is in slice 14, with 501 bytes free. It added nothing to the fixed slice. Its help page is the eleventh and last in the kit's help slice, which has 101 bytes left.
- **Text and tables** come from the model through `tools/make_qj.py`.

## The test

`tests/test_qj.py`, about 2 and a half minutes. The model gets the cartridge's seed and the same pushes. After every frame the jobs, how many, and the state must be the model's: about 11,000 frames. Whenever the drawing has caught up, every dot must be the model's at the cartridge's minute. It runs RESET's jobs start to end, new jobs with a pause, every number of jobs, 12 more sets, RESET while working, and 100 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a click as each job is done, and a chime when all three rows end. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The player cannot choose the order. A fourth row, the player's own, would let them try to beat shortest first, and fail.
- Jobs all wait from the start. With jobs arriving through the day, shortest first is still the best rule for the average if a job can be stopped for a shorter one that comes in; the room does not show that.
