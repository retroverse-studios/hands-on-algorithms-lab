# Sorting race: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator and in Stellerator in headless Chrome; not yet in Stella, Gopher2600 or on a console. The model is `sims/sr_model.py`, the code `src/rooms/sr.inc`, the test `tests/test_sr.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Which way of sorting is fastest depends on what you are sorting.** Three sorts race on the same shelf, at the same pace: one comparison of two bars each a tick. The one that needs fewest comparisons for this shelf finishes first, and the order changes with the shelf.

## The "wait, what?" moment

> Turn the shelf to NEARLY SORTED and race. Insertion sort is done in about 16 comparisons. Quicksort, the one that won the shuffled race, comes last, at about 90. Halfway through, its shelf already looks sorted, and it keeps going.

Two more, from the same idea:

> On a shuffled shelf quicksort wins nearly every time, and bubble sort takes about twice as long as it.

> On a BACKWARDS shelf all three tie, at 105 comparisons each: 15 × 14 / 2, every pair compared once, the worst any of them can do.

From the model, 3,000 shelves of each kind (`python3 sims/sr_model.py`):

| Shelf | Bubble | Insertion | Quicksort | Who finishes first |
|---|---|---|---|---|
| Shuffled | 99 | 64 | 46 | Quicksort 94% of the time, insertion 7% (ties count for both) |
| Nearly sorted | 28 | 16 | 93 | Insertion every time, alone. Quicksort last every time |
| Backwards | 105 | 105 | 105 | All three, every time |
| In order (not a choice in the room) | 14 | 14 | 105 | Bubble and insertion |

## The screen

The kit's 96 by 80 picture, in its one colour.

```
BUBBLE  INSERT  QUICK
27  2ND 16  1ST 91  3RD
[ fifteen bars ][ fifteen bars ][ fifteen bars ]
INSERTION SORT WINS
SHELF: NEARLY SORTED
```

- **The names**, row 0, over their shelves.
- **The counts**, row 8: comparisons made, and the place once a sort has finished.
- **Three shelves**, 32 dots apart. Fifteen bars each, worth 1 to 15, each 2 dots wide and 3 rows tall for each point of worth, standing on row 63. Every shelf starts in the same order.
- **The status line**, row 64: what fire does, or who won.
- **The knob line**, row 72: the kind of shelf.

Screenshots from the checker's emulator, two frames laid over each other as the eye sees them: `assets/sort-help.png`, `sort-ready.png`, `sort-racing.png`, `sort-shuffled-over.png`, `sort-nearly.png`, `sort-insertion-done.png`, `sort-nearly-over.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Then: race, pause, go on. After a race: a new shelf of the same kind |
| Up, down | The kind of shelf: shuffled, nearly sorted, backwards, round. Deals a new one. Not while racing |
| RESET | Deal again, the same kind |
| SELECT | Back to the menu |

## The rules

**A tick** is 8 frames, 7.5 a second. Each sort not yet finished makes one comparison in it, and does what follows from it: a swap, the end of a pass, a new stretch. A race is over within 105 ticks, 14 seconds.

**Bubble sort.** Compare each bar with the next, and swap them if out of order. Each pass leaves the biggest left at the end, so the next pass stops one sooner. A pass with no swap means the shelf is in order.

**Insertion sort.** Take each bar from the second on, and swap it leftwards past every bigger bar. One comparison finds it in place.

**Quicksort**, the plain one. The first bar of a stretch is the pivot. Each bar after it is compared with it, and those smaller are swapped to the front pile (Lomuto's partition). After the last, the pivot is swapped between the piles, where it stays. The smaller pile is done next and the bigger waits on a stack, so no more than three stretches ever wait (the model never sees more than two). The plain quicksort is what most people write first, and on a shelf nearly in order the first bar is nearly always the smallest, so every split takes off one bar.

**Places.** A sort that finishes on a tick is placed one after those finished before that tick, so two finishing together share a place.

**The shelves.** Shuffled: in order, then Fisher-Yates from the top down, each bar swapped with one from 0 to itself, every one as likely (roll, keep the bits under the next power of two, roll again if too big). Nearly sorted: in order, then two pairs of neighbours swapped, never the same pair twice. Backwards: 15 down to 1.

**The dice.** John Metcalf's 16-bit xorshift (7, 9, 8), whose roll is the new high byte. The model does it byte by byte as the 6507 does, and checks that it is the xorshift and goes round all 65,535 seeds. The seed is `$ACE1` with the kit's frame count, on the frame fire leaves the help page, exclusive-ored into both bytes: a different first shelf most times. No frame gives 0.

## How it is built

- **Variables**, 83 bytes from `ROOMZP` to `$F0` (`src/rooms/sr_zp.inc`). The three shelves are 45 bytes: each bar's worth in its low four bits and the worth it is drawn at in its high four. The sorts change the low bits; the drawing catches up a bar a unit and copies them up. So a sort may swap four bars in a tick (quicksort's last comparison of a stretch) without drawing in the same unit.
- **SortBar**, in the fixed slice (`src/cart_fixed.inc`), grows or shrinks one bar by the rows between its old and new height, 22 cycles a row, reading through 3E's read port and writing through its write port.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `SrDeal` | One phase of a deal: fill the shelf (and the two nearly-sorted swaps), one bar of the shuffle, or the copy to the other two shelves | 653 cycles, 10.2 ticks | 21 ticks. Worked out, not measured: at most 14 rolls for one bar of a shuffle (about 850 cycles) and 12 for a nearly sorted shelf with its fill (about 1,220), over every seed (`sims/sr_model.py`) |
| `SrStep` | One sort's comparison | 338 cycles, 5.3 ticks | 8 |
| `SrBar` | Find a bar not drawn at its worth, and draw it | 1,492 cycles, 23.3 ticks | 26 |
| `SrText` | A count with its place, or half the status or knob line | 1,786 cycles, 27.9 ticks | 34 |
| `SrNamesHalf` | Half the names line | 1,610 cycles, 25.2 ticks | 34 |

Measured with `make run` on 1,300 frames of a shuffled race, a change of kind and a RESET, 2026-11-30. Every frame 262 lines.

- **Space**: the room's slice has 246 bytes free; the fixed slice 285 after SortBar.
- **Text** comes from the model through `tools/make_sr.py`, which writes `build/gen/sr_tab.inc`: the lines, the masks, the bars' columns and heights.

## The test

`tests/test_sr.py`, about 50 seconds. The room is driven with the joystick and the model given the same pushes. On every frame where the cartridge has finished dealing and making the tick's comparisons, its three shelves, each sort's working (bubble's place and pass end, insertion's two places, quicksort's stretch, pile and waiting stack), the counts, the places, the state, the kind, the clock and the dice must be the model's: about 13,000 frames compared. Whenever it has caught up with its drawing, every dot of the picture must be the model's bars and four lines of text. It runs a shuffled race, a nearly sorted one paused in the middle, a backwards one, the knob round both ways, RESET mid-race, and 150 random pushes. On the cartridge itself: nearly sorted puts insertion first and quicksort last; backwards ties all three at 105.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a note for each sort as it finishes, higher for first; no click for each comparison. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The cursor is not used. The comparisons being made are not marked; only their results show.
- No choice of speed, and no "already in order" shelf.
