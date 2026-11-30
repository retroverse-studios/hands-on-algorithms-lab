# Room ideas

**Status, 2026-11-30:** ten rooms are on the menu. Sorting race, Higher or lower and Fair shuffle are built (`rooms/sorting-race.md`, `rooms/higher-or-lower.md`, `rooms/fair-shuffle.md`); the other seven are not. Each menu entry opens a page saying what its room will be. Apart from those three, nothing below has been modelled yet: the numbers are what the models must confirm first.

Every room is an everyday problem and the algorithm that solves it. The house rules (`01-plan.md`) apply: one idea, playable in 90 seconds, a named "wait, what?" moment.

## On the menu

| # | Room | The everyday problem | The algorithm | What you see | The "wait, what?" to check |
|---|---|---|---|---|---|
| 1 | **Sorting race** | Putting a shelf of records in order | Bubble, insertion and quick sort | Three shelves of bars side by side, sorting the same shuffle, each with its count of comparisons | The winner depends on the shelf. On a shelf that is already nearly in order, insertion sort finishes almost at once and a plain quicksort is at its slowest |
| 2 | **Higher or lower** | Finding a word in a dictionary | Binary search | A range of pages that halves with each guess | 20 guesses find one word in a million. Double the dictionary and it takes one more guess |
| 3 | **Pack the bag** | Packing a bag that can only hold so much | Knapsack: greedy, then the best | Items as blocks of weight and value; a bag filling | Taking the best value for its weight first looks clever and loses. The best bag can leave out the "best" item |
| 4 | **When to stop** | Flat hunting: say yes or no to each, and no going back | Optimal stopping: look at the first 37%, then take the next better one | Flats arriving one at a time, a running tally of how often you got the very best | The rule gets the very best about 37% of the time, and that does not fall as the list grows from 10 to 100 |
| 5 | **One queue or many** | Queues at the shop | Queueing: one shared line or a line per till | Shoppers arriving at random, tills, waits | One shared line cuts the average wait. And going from 80% busy to 95% busy makes the wait several times longer, not a little longer |
| 6 | **Cloakroom** | Hanging coats so they can be found again | Hashing | Pegs, coats, and the ticket number worked out from the name | With 365 pegs, two coats want the same peg after about 23 coats, far sooner than people guess |
| 7 | **Shortest way home** | Finding the quickest way across town | Dijkstra's algorithm | A map of roads; a frontier spreading out from home, nearest first | The first time the spread reaches a place, that route is the shortest. It has to look at nearly everything closer than home first |
| 8 | **Squeeze the picture** | Making a file smaller | Run-length encoding, on the console's own picture | Draw on the screen; the encoded size goes up and down | A plain picture shrinks to a fraction. Noise comes out *bigger* than the picture it encodes |
| 9 | **Tower of discs** | Moving a stack one piece at a time | Recursion: the Towers of Hanoi | Three pegs; the console solving it, the depth of its working shown | Each disc more doubles the moves. 20 discs at a move a second take about 12 days |
| 10 | **Fair shuffle** | Shuffling a deck fairly | The Fisher-Yates shuffle, against the obvious way | Bars counting how often each order of three cards comes up | The obvious way (swap each card with any card) makes 27 outcomes for 6 orders, so some orders come up more. The bars are uneven; Fisher-Yates's are flat |

## Notes on fit

- **Sorting race** is the showcase: the most to look at, and the one people expect. 32 bars a shelf fit the kit's 96 by 64 picture, three shelves across or one shelf with three counts. The sorts are short loops; the counts are what matter.
- **Fair shuffle** is the smallest and its moment is the sharpest. A good first room if Sorting race needs a kernel of its own.
- **Squeeze the picture** works on the picture the kit already keeps in cartridge RAM, and the player draws with the kit's cursor.
- **Tower of discs**: the 6507's stack is 12 bytes in this kit, so the recursion is kept in cartridge RAM as a list of what is left to do. That is itself worth showing.
- **Shortest way home** and the AI lab's Shortest route (the travelling salesman) are different problems. The help pages should say so.

## More, later

Not on the menu, kept for when a room is cut or the menu grows:

- **The desk** (caching): which books to keep on the desk and which to send back to the shelf. Least recently used, and why it is nearly as good as knowing the future.
- **Do the quick jobs first** (scheduling): shortest job first makes the average wait smallest.
- **Throwing darts** (Monte Carlo): pi from random dots in a square.
- **The sieve** (Eratosthenes): the primes falling out of a grid.
- **Greatest common divisor** (Euclid): two lengths of tile, and the biggest square that tiles both.

## Overlap with Hands-on AI Lab

Hands-on AI Lab's plan (`../hands-on-ai-lab/docs/03-lab-plan.md`, "Chance") has rooms that are as much about algorithms as about AI, and none of them is built yet: **Darts for pi** (Monte Carlo, the same as Throwing darts above), **Peg board** (Galton's board) and **Random walkers**. Which cartridge they go on is open (decision 10). Until it is settled, build none of them here without checking the AI lab's plan first.
