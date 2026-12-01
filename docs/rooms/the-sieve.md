# The sieve: room specification

**Status, 2026-12-01:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, the browser player or on a console. The model is `sims/sv_model.py`, the code `src/rooms/sv.inc`, the test `tests/test_sv.py`. Room 14, in the lake (decision 25). Its help page is in its own slice.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**Eratosthenes's sieve, for the prime numbers.** The numbers from 1, in rows. The first number not crossed out, 2, is prime: cross out its multiples. The next not crossed out, 3, is prime: cross out its multiples. And so on. No number is ever divided by anything; the primes are what is left.

## The "wait, what?" moment

> Two things, one after the other. The sieve stops early: crossing out can start at a prime's square, so once a prime's square is past the last number, everything left is prime, and 780 numbers need only the primes to 23. And when it is done, look down the rows: in rows of 6, every prime after 3 stands in one of two columns.

From the model (`python3 sims/sv_model.py`):

| In a row | Numbers | Primes | Crossing out needs only | The primes not dividing the width stand in |
|---|---|---|---|---|
| 6 | 156 | 36 | 2, 3, 5, 7, 11 | 2 columns: 1, 5 |
| 10 | 260 | 55 | 2 to 13 | 4 columns: 1, 3, 7, 9 |
| 12 | 312 | 64 | 2 to 17 | 4 columns: 1, 5, 7, 11 |
| 30 | 780 | 137 | 2 to 23 | 8 columns: 1, 7, 11, 13, 17, 19, 23, 29 |

Why the columns: in rows of 6, a number in column 2, 3, 4 or 6 is a multiple of 2 or of 3. Only columns 1 and 5 are left. Rows of 30 take out 2, 3 and 5 the same way.

## The screen

The kit's 96 by 80 picture, in its one colour.

- **The numbers**, from 1, in rows of the chosen width, 26 rows, each number 3 dots across and 2 rows down, the rows centred. A number not yet known is its two top dots; crossed out, dark; a prime found, the two dots under lit too, a block of four. 1 is never lit.
- **Row 54**: `UP TO 780  PRIMES 137`.
- **The status line**: `FIRE: SIEVE`, then `SIEVING FROM 2`, `CROSSING OUT THE  7S`; at the end, while the rest are marked, `29X29 > 780: REST PRIME`; then `ROWS OF 30: LOOK DOWN`. `PAUSED. FIRE: GO ON` when paused.
- **The knob line**: `NUMBERS IN A ROW 30`.

Screenshots from the checker's emulator: `assets/sieve-six.png`, `assets/sieve-thirty.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Ready or paused: sieve. Sieving: pause. Done: sieve again |
| Up, down | Numbers in a row: 6, 10, 12, 30. Ready. Only when ready or done |
| RESET | Ready, the numbers drawn again |
| SELECT | Back to the map |

The room starts in rows of 6. A prime is looked for every 30 frames; rows of 6 take about 3 seconds, rows of 30 about 7.

## How it is built

- **The picture is the sieve.** A number's top dots are lit until it is crossed out, and the room reads them back (`PicGet`) to find the next prime. So 780 numbers need no memory of their own: the variables are 47 bytes (`src/rooms/sv_zp.inc`).
- **Walking the numbers** keeps a number, its row and its column, and moves them on together; crossing out moves on by the prime, taking the row's width off the column as often as it needs. Only a prime's square is placed by dividing: the square less one, by the width, 16 bits by 8.
- **No dice.** The room is the same every time.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `SvText` | Half a line, built and drawn | 2,523 cycles, 39.4 ticks | 42 |
| `SvFind` | Four numbers looked at, or a prime found and its square placed | 1,882 cycles, 29.4 ticks | 33 |
| `SvGrid` | Five numbers drawn | 1,623 cycles, 25.4 ticks | 28 |
| `SvRest` | Four numbers of the rest marked | 1,438 cycles, 22.5 ticks | 25 |
| `SvCross` | Four multiples crossed out | 1,350 cycles, 21.1 ticks | 24 |

Measured with `make run`, 3,600 frames: rows of 6, 10, 12 and 30, 2026-12-01. Every frame 262 lines. Ten numbers drawn a unit measured 47.9 ticks, past what a spell can give, so units are of four and five.

- **Space**: the room is in slice 17, with 568 bytes free, its help page with it. It added nothing to the fixed slice.
- **Text and tables** come from the model through `tools/make_sv.py`; its help page from `tools/rooms.py`, as `help_sv.inc`.

## The test

`tests/test_sv.py`, about 2 minutes. The model gets the same pushes. After every frame the width and the state must be the model's: about 11,600 frames. Whenever the cartridge has finished its work, the primes counted and every dot must be the model's once the primes to the cartridge's prime are crossed out. It sieves rows of 6 prime by prime, every width start to end, a pause part way, again, RESET while sieving, and 100 random pushes. The model checks that its picture's rule, dark if the number's smallest factor has been crossed out, is the sieve crossing from each prime's square.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a note for each prime found, and a chime when the rest are marked. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The numbers are not written: at 3 dots a number there is no room. The player sees the pattern, not 97.
- The player cannot cross out a number by hand, or choose a width of their own.
