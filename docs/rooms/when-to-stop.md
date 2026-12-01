# When to stop: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/st_model.py`, the code `src/rooms/st.inc`, the test `tests/test_st.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Optimal stopping.** Flats come one at a time, each better or worse than the others, and a flat said no to is gone. The rule: look at the first part of them and take none; then take the first one better than every flat seen so far; if none comes, you are left with the last.

## The "wait, what?" moment

> Look at the first 37% and take none. The rule then gets the very best flat about 37% of the time, and it hardly changes whether there are 12 flats or 48.

From the model (`python3 sims/st_model.py`), 4,000 runs for each:

| Flats | Look at 0% | 10% | 25% | 37% | 50% | 75% |
|---|---|---|---|---|---|---|
| 12 | 8% | 26% | 38% | 40% | 37% | 22% |
| 24 | 5% | 22% | 35% | 38% | 36% | 23% |
| 48 | 2% | 25% | 36% | 38% | 36% | 23% |

Taking the first flat (look at 0%) gets the best only once in n. On the cartridge, in the test, fire held: 24 flats, 165 runs, the best taken 40% of the time; 48 flats, 66 runs, 41%.

## The screen

The kit's 96 by 80 picture, in its one colour.

```
TOOK THE BEST                 the result, when a run is done
 29 RUNS    BEST  24%         the runs, and how often the best was taken
            =                 the best flat's mark, row 14
 ___        #                 the taken flat's mark, rows 16-18
 ______                       a line over the flats looked at, row 20
 | || ||| | ||| |             the flats as bars, in the order they came
FIRE: AGAIN
24 FLATS    LOOK AT 37%
```

- **The bars** are 2 dots wide and stand on row 63; the best flat's is 42 rows tall, the worst's 1. 12 flats are 8 dots apart, 24 are 4, 48 are 2.
- **The line** over the flats looked at, row 20, drawn before the run.
- **The taken flat**: three rows over its bar, drawn when it is taken. **The best**: one row, drawn at the end.
- **Row 0**: "TOOK THE BEST", or "TOOK THE 3RD BEST". **Row 7**: runs counted, and the percent that took the best.
- **The status line**: ready, looking, waiting for one better, taken, done. **The knob line**: flats and look.

Screenshots from the checker's emulator: `assets/stop-help.png`, `stop-ready.png`, `stop-running.png`, `stop-done.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Ready or done: a run, a flat every 6 frames |
| Fire, held | As many flats a frame as there is time for, and a new run 20 frames after each |
| Up, down | Flats: 12, 24, 48. Not during a run. Clears the runs counted |
| Left, right | Look at 0%, 10%, 25%, 37%, 50%, 75%, rounded to whole flats. Not during a run. Clears the runs counted |
| RESET | Clears the runs counted |
| SELECT | Back to the menu |

The room starts with 24 flats, looking at 37%.

## How it is built

- **Variables**, 84 bytes (`src/rooms/st_zp.inc`), 48 of them the flats' ranks in the order they come.
- **The order**: Fisher-Yates from the last place down, each place swapped with one from 0 to itself, rolled with Sorting race's dice until a roll fits; a place a unit. The dice are seeded from the frame count when the player enters the room.
- **Bars** with `SortBar`, Sorting race's, which grows a 2-dot bar on row 63; marks and the line with `PicSpan`. No new code in the fixed slice.
- **The percent**: best × 100 by shifts, then divided by the runs, rounded half up.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `StArrive` | A flat: taken or not, its bar; the last ends the run, marks the best and counts it | 2,463 cycles, 38.5 ticks | 42 |
| `StText` | Half a line, built and drawn | 2,884 cycles, 45.1 ticks | 50 |
| `StDeal` | A place of the shuffle | 473 cycles, 7.4 ticks | 20: rolls until one fits, so it allows 27 |
| `StLine` | The line over the flats looked at | 531 cycles, 8.3 ticks | 12 |

Measured with `make run`, 3,600 frames: one run, then fire held for 2,000 frames, then 48 flats, 2026-11-30. Every frame 262 lines.

- **Space**: the room's slice has about 310 bytes free. The fixed slice is unchanged, 183 bytes free.
- **Text and tables** come from the model through `tools/make_st.py`.

## The test

`tests/test_st.py`, about 6 minutes. The model gets the cartridge's seed and the same pushes. After every frame the model is moved on to the cartridge's count of runs and flats, and the state, the flats, the look, the order of the flats, the flat taken, the runs and the best must be the model's: about 14,500 frames. Whenever the drawing has caught up, every dot must be the model's. It runs four runs of 24, a run for each number of flats and four looks, fire held for 6,000 frames at 24 and 3,000 at 48, and 100 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a click as each flat comes, and a chime at the end of a run. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The player does not choose flat by flat; the rule does. A room where the player says yes or no would show how hard it is to beat 37%.
- Runs are counted up to 255.
