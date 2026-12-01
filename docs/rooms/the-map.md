# The map: specification of room 0

**Status, 2026-12-01:** built, from decision 24, and passes its test. Seen in the atari-2600 checker's emulator and the browser player (`kit/tools/check_page.py`); not yet in Stella or on a console. The map's code and model are the kit's (`kit/src/kit_map.inc`, `kit/tools/map_model.py`, `kit/KIT.md`, "Opening on a map"). This cartridge's own part is `sims/map_spec.py`: the picture, the regions and the places. The test is `tests/test_map.py`.

## What it is for

**Finding the rooms.** The menu showed four rooms at a time, so the rooms in its middle went unfound. The map puts the rooms in four regions, one theme each, every region's list on one screen, and the region tells the player what kind of problem a room is before it is opened. Hands-on AI Lab opened on islands first (its decision 52); this is the same map on land.

## The screen

![The map, the walker at the station](../../assets/map.png)

- **Four regions**, each a picture with its name under it and a hut for each of its rooms. A hut fills in once its room has been visited.
- **The signpost**, between the town and the mountains: a room not yet seen.
- **The aerial**, under the mountains: the picture, lines or flicker.
- **The station**, bottom right, where the walker starts: every room, A to Z.
- **The walker**: six dots, and the cursor, white, for a head.
- **The status line** says where the walker is: the region's theme, `STATION: EVERY ROOM`, `SIGNPOST: SOMEWHERE NEW`, `AERIAL: THE PICTURE`, or elsewhere `HANDS-ON ALGORITHMS LAB`.
- **The knob line** says what fire does there: `FIRE: GO IN  SEEN 0 OF 3`, `FIRE: THE LIST, A TO Z`, `FIRE: A ROOM NOT SEEN`, `LINES. FIRE: FLICKER`. Elsewhere, `SEEN  4 OF 10 ROOMS`.

The regions, as Michael agreed them:

| On the map | Theme, on the status line and the list | Rooms |
|---|---|---|
| Town | `SORTING AND FINDING` | Sorting race, Higher or lower, Cloakroom |
| Market | `CHOOSING WELL` | Pack the bag, When to stop, One queue or many |
| Mountains | `GETTING THERE` | Shortest way home, Tower of discs |
| Lake | `CHANCE AND CODES` | Fair shuffle, Squeeze the picture |

![Standing in the town](../../assets/map-town.png) ![The town's list](../../assets/map-list.png)

**A list** has the theme on top, its rooms below, seven a page, with a star by each room visited and the cursor by the one chosen. The status line says `SEEN 1 OF 3`, or on the station's list `PAGE 1 OF 2`.

## Controls

| Control | On the map | On a list |
|---|---|---|
| Stick | Walks: a dot a push, and every other frame while held | Up, down: the room chosen, round from the bottom to the top. Left: back to the map |
| Fire | Into a region's list, or the station's; the signpost goes to a room not yet seen; the aerial switches the picture | Into the room chosen |
| Select | Nothing | Back to the map |
| Reset | Start again: nothing seen, the walker at the station | Nothing |

In a room, SELECT comes back to the map, the walker where it was.

## Lines or flicker

The aerial holds the one setting there is, which until the map was the Settings room (decision 17). The kit can draw the picture two ways (`kit/KIT.md`, "Scanlines, not flicker"):

- **Lines**, at power on. Every dot on every frame, each row of the picture two thin scanlines.
- **Flicker**. Half the picture on one frame, half on the next: solid letters, but a screen that shows fewer than 60 frames a second shows only half of them, and so does an emulator without frame blending (phosphor). Michael's Dell monitor ran at 30 Hz, and Stella on it showed every other pair of letters. That is why lines are the default.

The choice holds in every room until the console is switched off.

## What is remembered

The rooms visited and where the walker is, until the console is switched off or RESET is pressed on the map (decision 24: no password). They are kept in the cartridge's RAM bank 2, which no room uses.

## The numbers

- The map is drawn in 18 frames after power on.
- Units, measured with `make run`: a row of the picture 14.0 ticks, a hut 2.8, the walker 24.0, moving it 18.7, a step of a text line 26.4 at most (building a room's line, its name read from the picture's slice, 20.1). Each asks for the kit's ask: 16, 5, 38, 21 and 35.
- Slice 0 holds the map's code and tables, 159 bytes free. Slice 1 holds its picture, the rooms' names and the table of rooms, 1,003 free. The fixed slice gave the kit 69 bytes for the map and has 121 left.
- The map's variables are 70 bytes, the fewest of any room's.

## Must reproduce

`tests/test_map.py` walks the map with the joystick beside the kit's model, by the kit's `kit/tools/maptest.py`. After every push, once the map has finished drawing, every dot of the picture, both text lines, the cursor, the walker, the screen, the rooms visited and the picture's choice are the model's. It goes into each region's list and down and up it both ways round, into a room from each and back with SELECT, uses the signpost three times, switches the picture at the aerial and back, goes down the station's list over both pages, visits every room, uses the signpost with every room seen, pushes the walker into two corners, and presses RESET. Then each room, from the station's list, opens on its help page, word for word. Every frame is 262 lines.

Every room's own test now goes in the way a teacher would: fire at the station, down the list to the room, fire (`enter` in `sims/map_spec.py`).

## Not yet

- **Sound**: a footstep, and a chime at a hut.
- **The picture is a first try.** The houses touch the signpost, and the lower left corner is empty. Michael to look.
