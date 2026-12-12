# Hands-on Algorithms Lab

A cartridge for the Atari 2600 of everyday problems and the algorithms that solve them: sorting a shelf, finding a word in a dictionary, packing a bag, knowing when to stop looking, queueing at the shop. Each room is one idea you can play with.

It is the third lab cartridge, beside [Hands-on AI Lab](https://hands-on-ai.retroverse.studio/) and Hands-on Security Lab, and is built on the same framework, the lab kit. No processor in the cartridge: the console's 6507 does every sum.

**Play it in a browser: [hands-on-algorithms.retroverse.studio](https://hands-on-algorithms.retroverse.studio/)**.

**The manual: [MANUAL.md](MANUAL.md).** How to play, the map, something to try in each room, and where each idea came from, from Kepler choosing a wife in 1613 to a bug in binary search found in 2006.

**Status, 2026-12-01:** fifteen rooms, all built, on a map of four regions (decisions 25 and 26 added the last five), with sound: a footstep on the map, and in each room a click, a note, a buzz or a chime at its moments.

The cartridge opens on a map: a town, a market, mountains and a lake, each holding the rooms of one theme. Walk to a region and press fire for its rooms. Huts fill in for the rooms you have visited. The station lists every room A to Z, the signpost takes you to a room you have not seen, and the aerial chooses how the picture is drawn: lines, at power on, draw every dot on every frame and look right on any screen; flicker gives solid letters, but needs a screen at 60 Hz, or an emulator's phosphor.

- **Sorting race**: bubble, insertion and quick sort race on the same shelf of fifteen bars, one comparison each a tick. Quicksort wins on a shuffled shelf; on a nearly sorted one insertion sort finishes in about 16 and quicksort comes last, at about 90. It passes its test. The cartridge has been played in Stella, in the browser and on a real Atari 2600 from a Harmony cartridge.

- **Higher or lower**: the console picks a page of a book, you guess and it says higher or lower. Press fire and nothing else and that is halving: any page of a million in 20 guesses at most, and a book twice the size takes one more. It passes its test, and has been seen in one emulator.
- **Tower of discs**: the Towers of Hanoi, solved by the console by recursion, up to 15 discs. Flat out, 10 discs take 10 seconds and 11 take 20: one disc more doubles it. It passes its test, and has been seen in one emulator.
- **Fair shuffle**: three cards shuffled ten thousand times two ways. The obvious way (swap each card with any card) has 27 runs of the dice for 6 orders, and its bars end a quarter apart; Fisher-Yates's sit level. A run takes 36 seconds, with a riffle of noise and the word SHUFFLING to show it is working. It passes its test, and has been seen in one emulator.
- **Pack the bag**: the knapsack problem. Greedy takes the best value for its weight first; the console then tries all 256 bags of eight things. Greedy loses about a quarter of the time, and with the first things the best bag leaves out the best buy. It passes its test, and has been seen in one emulator.
- **When to stop**: optimal stopping. Flats come one at a time; look at the first 37% and take none, then take the next better than all of them. It gets the very best about 37% of the time, for 12, 24 or 48 flats. It passes its test, and has been seen in one emulator.
- **Cloakroom**: hashing. Each coat's peg is worked out from its owner's name. With 365 pegs, two names want the same peg after about 24 coats on average, where most people guess far more. It passes its test, and has been seen in one emulator.
- **Squeeze the picture**: run-length encoding, on the console's own picture. Draw with the cursor, or press RESET for a ready-made picture, and see the size of the picture kept as runs. The house squeezes to 22% of the raw 576 bytes; noise comes out at about 400%, bigger than the raw. It passes its test, and has been seen in one emulator.
- **One queue or many**: queueing. The same shoppers come to two shops of four tills, one with a single line and one with a line at each till. The single line waits less every day; at 95% busy the waits are about three times those at 80%. It passes its test, and has been seen in one emulator.
- **Shortest way home**: Dijkstra's algorithm. A town of 24 places and roads drawn to scale; the spread from home settles the nearest place first, and the first time it settles a place, that way is the shortest. To the far corner it settles all 24 first. It passes its test, and has been seen in one emulator.
- **Quick jobs first**: scheduling. The same jobs three ways, as they came, longest first and shortest first; all end at the same minute, and shortest first waits least: 7.6 minutes on average with the first five jobs, against 11.2 as they came. It passes its test, and has been seen in one emulator.
- **The desk**: caching. Three desks of the same few books send back the oldest, the least recently used, or the one the future wants last. Least recent comes within a trip of the future once the desk holds the reader's topic, and is the worst of the three when it cannot. It passes its test, and has been seen in one emulator.
- **Cheapest roads**: a minimum spanning tree, by Kruskal's rule. The shortest road left is built unless it makes a loop; it ends with one road fewer than villages, and is the least road of any network. It passes its test, and has been seen in one emulator.
- **The sieve**: Eratosthenes's, with the console's picture as the sieve. 780 numbers need only the primes to 23; in rows of 6 the primes after 3 stand in two columns. It passes its test, and has been seen in one emulator.
- **Euclid's tiles**: the greatest common divisor. The player sets a floor with the stick, and fire cuts the biggest square, again; the last is the biggest tile that fits both lengths. 89 by 55, two Fibonacci numbers, takes the most steps of any floor on the screen, 9. It passes its test, and has been seen in one emulator.

`docs/ideas.md` has the ideas left.

## Build and check

Needs dasm and Python 3 with Pillow.

```
make            # build/hands-on-algorithms-lab.bin, 128K, cartridge type 3E
make test       # the map, every page and every room, in a cycle-exact 6507
make release    # copy the ROM to downloads/ for the browser player
make run ARGS="--frames 300 fire@60 fire@120"    # frame by frame, with a profiler
```

To play in a browser: `make release`, then `python3 -m http.server` in this folder, and open `http://localhost:8000/play/`. `python3 kit/tools/check_page.py` checks in headless Chrome that the player runs the ROM. In another emulator, tell it the cartridge type: 3E.

## Layout

| Path | What |
|---|---|
| `src/` | The cartridge: `main.asm`, the room table, and the rooms in `src/rooms/` |
| `tools/rooms.py` | The rooms' names and help pages |
| `tools/make_*.py` | Each built room's text and tables, written into the ROM from its model |
| `play/`, `downloads/` | The browser player (Stellerator, by Christian Speckner: `play/LICENSE-stellerator.md`), and the ROM it plays |
| `index.html`, `assets/`, `art/` | The landing page; the cartridge's screenshots and the painting; how the painting was made |
| `tests/` | Tests that drive the cartridge with the joystick in the kit's 6507 |
| `sims/` | Each room's Python model, the answer key its test checks against |
| `docs/` | The concept, the ideas, the plan, decisions, sources, and a spec per room |
| `kit/` | A copy of the lab kit. Not edited here |

## Credits

Michael Borck sets the direction and decides. The code and documents were written with generative AI, and are checked by the tests beside them. [`AI-USE.md`](AI-USE.md) has the full account. Code under the MIT licence; documents under CC BY-NC-SA 4.0.
