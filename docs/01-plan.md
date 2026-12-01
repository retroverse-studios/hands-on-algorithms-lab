# Hands-on Algorithms Lab: the plan

**Status, 2026-12-01:** the cartridge builds and its tests pass. Ten rooms, all built, on a map of four regions (decision 24, `rooms/the-map.md`).

## What it is

A third lab cartridge for the Atari 2600, sibling to Hands-on AI Lab and Hands-on Security Lab. Each room is an everyday problem and the algorithm that solves it: sorting a shelf, finding a word, packing a bag, choosing a flat, a queue at the shop. "Algorithms for life", in Michael's words, rather than a computer science course.

No processor in the cartridge. The console's 6507 does every sum. It is built on the lab kit (`kit/`, from `../atari-lab-kit`), which the other two labs share.

## House rules

From AI Toys and Security Toys, and held by every room in the other two labs:

1. **One idea per room.** If it needs a tutorial, it is too big.
2. **Playable in 90 seconds** from cold, by someone who read no instructions.
3. **A named "wait, what?" moment**: the instant the misconception breaks, written in the room's spec. If the build does not produce it, the room is not finished.
4. **A spec per room** in `docs/rooms/`, enough to rebuild it, with the numbers it must reproduce.
5. **A Python model per room** in `sims/`, in whole numbers the 6507 can match, and a test that compares the cartridge with it exactly.
6. **Name a room for what the player sees**, and give the technical name in its help page and spec. Learned in the AI lab, where "One neuron" confused.

## The rooms

`ideas.md` has the ten on the menu, what each shows, and the moment each must produce, with five more for later. `tools/rooms.py` holds their names and pages.

## Order of work

1. **The scaffold.** Done 2026-11-30: the menu, a page for each room, `tests/test_scaffold.py`.
2. **Sorting race**, as the showcase. Done 2026-11-30: `rooms/sorting-race.md`.
3. The rest, smallest first: Fair shuffle (done 2026-11-30: `rooms/fair-shuffle.md`), Higher or lower (done 2026-11-30: `rooms/higher-or-lower.md`), Tower of discs (done 2026-11-30: `rooms/tower-of-discs.md`), Cloakroom (done 2026-11-30: `rooms/cloakroom.md`), When to stop (done 2026-11-30: `rooms/when-to-stop.md`), Pack the bag (done 2026-11-30: `rooms/pack-the-bag.md`), Squeeze the picture (done 2026-11-30: `rooms/squeeze-the-picture.md`), One queue or many (done 2026-11-30: `rooms/one-queue-or-many.md`), and Shortest way home (done 2026-11-30: `rooms/shortest-way-home.md`): all ten.
4. **The map**, in place of the menu. Done 2026-12-01: `rooms/the-map.md`.
5. A landing page and a browser player, as the other labs have. The player is in `play/`, from the kit's `templates/play/`, and runs (2026-11-30). The landing page is live at hands-on-algorithms.retroverse.studio, with the player in the page (2026-12-01).
6. **The manual**, `MANUAL.md`, with the history of each idea. Done 2026-12-01.
7. **Four more rooms**, one a region (decision 25): Quick jobs first, The desk, Cheapest roads, The sieve. Done 2026-12-01.
8. **Euclid's tiles**, then sound (decision 26). Euclid's tiles done 2026-12-01.

## How a room is built

As in the other two labs, and in this order. `HANDOVER.md` says more.

1. A Python model in `sims/`, in whole numbers, with the "wait, what?" moment checked as numbers.
2. The 6507 code in `src/rooms/`, in units of work each measured with `make run`.
3. A test that drives the room by joystick and compares it with the model exactly.
4. A look at the screen in a second emulator.
5. The spec in `docs/rooms/`.
6. In `tools/rooms.py` its name and help page, its room number in `src/main.asm` and `src/cart_rooms.inc` (its place in `tools/rooms.py`), and a hut in a region of `sims/map_spec.py`.
