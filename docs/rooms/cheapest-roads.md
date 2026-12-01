# Cheapest roads: room specification

**Status, 2026-12-01:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, the browser player or on a console. The model is `sims/rd_model.py`, the code `src/rooms/rd.inc`, the test `tests/test_rd.py`. Room 13, in the mountains (decision 25). Its help page is in its own slice.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**A minimum spanning tree, by Kruskal's rule.** A few villages, and the council will pay for roads so that every village can reach every other, with as little road as possible. Take the shortest road not yet looked at. Build it, unless the two villages it joins are already joined some other way, when it would only make a loop: skip it. Stop when every village is joined.

## The "wait, what?" moment

> The rule is greedy, the shortest road first, and it is the cheapest network there is, every time. In the market (Pack the bag), the same kind of rule loses a quarter of the time. Here it cannot lose. And however the villages lie, it ends with one road fewer than there are villages.

The model checks it against every network with no loop, made by Prüfer's sequences, for 40 sets of 5 to 7 villages: shortest first, skipping loops, is always the least road.

RESET's eight villages: 12 roads looked at, 5 skipped as loops, 7 built, 139 dots of road. From the model (`python3 sims/rd_model.py`), 500 sets as the room deals them:

| Villages | Roads there could be | Looked at, on average | Of them, loops skipped |
|---|---|---|---|
| 5 | 10 | 5.1 | 1.1 |
| 6 | 15 | 7.1 | 2.1 |
| 7 | 21 | 9.3 | 3.3 |
| 8 | 28 | 11.5 | 4.5 |

Most roads are never looked at: once every village is joined, the rule stops.

## The screen

The kit's 96 by 80 picture, in its one colour.

- **The villages**, rows 2 to 55: each a box of 8 dots round its place.
- **Each road looked at**, drawn from its first village to its second: solid if built, every other dot if skipped as a loop. The skipped roads stay, so the player can see what the rule turned down and why.
- **Row 58**: `ROADS 5 OF 7  LENGTH  76`: roads built, roads needed, and the length built in dots, each road's rounded down.
- **The status line**: `FIRE: BUILD ROADS`, then `SHORTEST ROAD FIRST`, or `SHORTEST LEFT: A LOOP` after a road is skipped, `PAUSED. FIRE: GO ON`, and once all are joined `JOINED: 7 ROADS, NO LOOP`.
- **The knob line**: `VILLAGES 8`.

Screenshots from the checker's emulator: `assets/roads-building.png`, `assets/roads-done.png`.

## Controls

| Control | What it does |
|---|---|
| Fire | From the help page: into the room. Ready or paused: build. Building: pause. Joined: new villages, and build |
| Up, down | Villages: 5 to 8. New villages, ready. Only when ready or joined |
| RESET | RESET's villages, as many as chosen, ready |
| SELECT | Back to the map |

The room starts with RESET's eight villages. A road is looked at every 30 frames: half a second, so each can be seen.

## How it is built

- **Variables**, 83 bytes (`src/rooms/rd_zp.inc`): the villages, their groups, the last road looked at and the shortest found so far, the road being drawn, and a line of text built whole.
- **Villages** come from Sorting race's dice, seeded from the frame count on entering, a column 3 to 92 and a row 3 to 54, each rolled again until it is at least 6 dots from every village before it, across or down. Eight are always made; fewer villages use the first of them. RESET's are from seed 0x0B1D, kept in the ROM.
- **The shortest road not yet looked at** is found again for each road, without a list of roads: every pair of villages is looked at, seven a unit, and the shortest after the last one looked at kept. Roads are put in order by their squared length, then by their villages, so two of the same length are taken in a fixed order, the model's. Squares come from a table of 0 to 102; there is no multiply.
- **Groups**: each village has a group, at first its own. A road whose villages have the same group is a loop; a road built puts every village of one group into the other.
- **Length**: a road's length is the square root of its squared length, rounded down, found a bit at a time in the table of squares.
- **Drawing a road**: a step along the longer way each dot, and along the shorter whenever twice what has built up reaches the longer; six dots a unit. The model draws the same dots.
- **Units**, each started only with time for its longest:

| Unit | What | Longest measured | Asked for |
|---|---|---|---|
| `RdText` | Half a line, built and drawn | 2,280 cycles, 35.6 ticks | 38 |
| `RdLine` | Six dots of a road | 1,474 cycles, 23.0 ticks | 26 |
| `RdScan` | Seven roads looked at | 1,086 cycles, 17.0 ticks | 21 |
| `RdBox` | A village's box | 749 cycles, 11.7 ticks | 14 |
| `RdDecide` | The shortest built or skipped | 714 cycles, 11.2 ticks | 15 |
| `RdGen` | A village made | 422 cycles, 6.6 ticks | 12 |

Measured with `make run`, 3,600 frames: RESET's villages, five and eight villages, new villages, 2026-12-01. Every frame 262 lines. Twelve dots a unit measured 44.5 ticks, too near a spell's end, so a unit draws six.

- **Space**: the room is in slice 16, with 85 bytes free, its help page and table of squares with it. It added nothing to the fixed slice.
- **Text and tables** come from the model through `tools/make_rd.py`; its help page from `tools/rooms.py`, as `help_rd.inc`.

## The test

`tests/test_rd.py`, about 3 minutes of computing. The model gets the cartridge's seed and the same pushes. After every frame the number of villages and the state must be the model's, and once made, where the villages are: about 13,000 frames. Whenever the drawing has caught up, the roads built and skipped, the length, which villages are joined, and every dot must be the model's after the cartridge's roads. It builds RESET's villages start to end, every number of villages, a pause part way, 12 more sets, RESET while building, and 100 random pushes.

## Not done

- Sound is one sound at a time, on channel 1 (decision 26, `src/cart_sound.inc`): a note for each road built, a buzz for each loop skipped, and a chime when every village is joined. Not in the model; `tests/test_sound.py` checks it is heard, and stops.
- The player cannot build their own network to try to beat the rule.
- The villages have no names on the screen, so the status line cannot say which road made a loop.
