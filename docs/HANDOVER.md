# Handover: Hands-on Algorithms Lab

Written 2026-11-30, when the folder was set up from the session that builds Hands-on AI Lab, and brought up to date the same day when Sorting race was built. For whoever picks this up next, person or AI. Michael Borck sets the direction and decides.

## What exists

Four folders side by side in `/Volumes/Crucial X9/Projects/retroverse/`:

| Folder | What |
|---|---|
| `atari-lab-kit` | The framework: the frame, the 96 by 80 picture, text, cursor, menu or map, multiply, a cycle-exact 6507, test tools. Its manual is `KIT.md`. On GitHub as `retroverse-studios/atari-lab-kit` |
| `hands-on-ai-lab` (was `ai-on-the-2600`) | Hands-on AI Lab: thirteen rooms, live at hands-on-ai.retroverse.studio. On GitHub as `retroverse-studios/hands-on-ai-lab` |
| `hands-on-security-lab` | Hands-on Security Lab: five rooms, at hands-on-security.retroverse.studio |
| `hands-on-algorithms-lab` | **This one.** Fifteen rooms, all built, on a map of four regions: Sorting race, Higher or lower, Pack the bag, When to stop, One queue or many, Cloakroom, Shortest way home, Squeeze the picture, Tower of discs, Fair shuffle, Quick jobs first, The desk, Cheapest roads, The sieve and Euclid's tiles |

In this folder:

- `make` builds `build/hands-on-algorithms-lab.bin`, 128K, cartridge type 3E. `make test` passes in about 4 minutes, most of it the rooms' tests.
- **The map** is room 0, where the cartridge opens (decision 24, `docs/rooms/the-map.md`). Its code and model are the kit's (`KIT_MAP`, `kit/KIT.md`, "Opening on a map"); this cartridge's own part is `sims/map_spec.py`, the picture, the four regions and the station, signpost and aerial. The Makefile writes the map's tables and picture from it. `tests/test_map.py` walks it beside the kit's model with the kit's `maptest.py`. Every room's test comes in by the station's list (`enter` in `sims/map_spec.py`). The aerial holds lines or flicker; the cartridge has both of the kit's kernels (`KIT_DISPLAY_SWITCH`), leaves out the kit's multiply and shaded squares (`KIT_NO_MULTIPLY`, `KIT_NO_CELLS`), and keeps its table of rooms beside the map's picture in slice 1 (`ROOMTAB_SLICE`). **The fixed slice has 58 bytes free**, slice 0 (the map) 40, slice 3 is empty, and slices 19 to 62 are empty.
- `tools/rooms.py` is the list of rooms: each room's name and help page, and its number, its place there from 1. The Makefile writes `help.inc` from it into `build/gen/`, and the map and the tests read it, so the words are in one place.
- **Sorting race** is built: `src/rooms/sr.inc`, `sims/sr_model.py`, `tests/test_sr.py`, `docs/rooms/sorting-race.md`, and `SortBar` in `src/cart_fixed.inc`. Its help page is in `BUILT` in `tools/rooms.py`.
- **Higher or lower** is built: `src/rooms/bs.inc`, `sims/bs_model.py`, `tests/test_bs.py`, `docs/rooms/higher-or-lower.md`.
- **Tower of discs** is built: `src/rooms/tw.inc`, `sims/tw_model.py`, `tests/test_tw.py`, `docs/rooms/tower-of-discs.md`, and `PicSpan` and `PicVert` in `src/cart_fixed.inc`. Still, a later room draws with `PicSpan`, `PicVert`, `PicOr` and the kit's routines before it adds its own to the fixed slice.
- **Pack the bag** is built: `src/rooms/pb.inc`, `sims/pb_model.py`, `tests/test_pb.py`, `docs/rooms/pack-the-bag.md`, in slice 10. It added nothing to the fixed slice. It multiplies small numbers by shift and add in its own slice, as the kit's multiply is left out.
- **Squeeze the picture** is built: `src/rooms/sq.inc`, `sims/sq_model.py`, `tests/test_sq.py`, `docs/rooms/squeeze-the-picture.md`, in slice 11. It added nothing to the fixed slice: it draws with the kit's `Plot`, `Unplot` and cursor, and reads the picture with `PicGet`. Its variables start `RL`, as `SQ` names are already the kit's.
- **One queue or many** is built: `src/rooms/qu.inc`, `sims/qu_model.py`, `tests/test_qu.py`, `docs/rooms/one-queue-or-many.md`, in slice 12. Its variables take all 85 bytes a room has, to $F3; `ZPEND` in `src/main.asm` now names them for the tests' stack check. Nothing added to the fixed slice. Its text unit borrows the kit's multiply pointers (`pSL` to `pDH`) as scratch, safe because it does not draw.
- **Shortest way home** is built: `src/rooms/sw.inc`, `sims/sw_model.py`, `tests/test_sw.py`, `docs/rooms/shortest-way-home.md`, in slice 13. Its variables take all 85 bytes a room has, and start `WH` (`HM` and `SW` names are the TIA's and RIOT's). Nothing added to the fixed slice. Its first town is built when the player enters, so its test finds the seed by trying every frame count.
- **When to stop** is built: `src/rooms/st.inc`, `sims/st_model.py`, `tests/test_st.py`, `docs/rooms/when-to-stop.md`. Its bars are drawn with Sorting race's `SortBar`; it added nothing to the fixed slice. Its variables are 84 of the 85 bytes a room has.
- **Cloakroom** is built: `src/rooms/cr.inc`, `sims/cr_model.py`, `tests/test_cr.py`, `docs/rooms/cloakroom.md`, and `PicGet` in `src/cart_fixed.inc`, which reads a byte of the picture back.
- **Fair shuffle** is built: `src/rooms/fs.inc`, `sims/fs_model.py`, `tests/test_fs.py`, `docs/rooms/fair-shuffle.md`, and `PicOr` in `src/cart_fixed.inc`. Its dice are not Sorting race's alone: read "The dice" in its spec before reusing either for a room that rolls tens of thousands of times.
- **Quick jobs first** is built: `src/rooms/qj.inc`, `sims/qj_model.py`, `tests/test_qj.py`, `docs/rooms/quick-jobs-first.md`, in slice 14. Its help page is the eleventh and last in the help slice.
- **The desk** is built: `src/rooms/dk.inc`, `sims/dk_model.py`, `tests/test_dk.py`, `docs/rooms/the-desk.md`, in slice 15. Its variables take all 85 bytes; the 40 asks are kept two to a byte. The first room whose help page is in its own slice, drawn by `HelpHere` in `src/cart_fixed.inc` (decision 25).
- **Cheapest roads** is built: `src/rooms/rd.inc`, `sims/rd_model.py`, `tests/test_rd.py`, `docs/rooms/cheapest-roads.md`, in slice 16, with 85 bytes free. It draws diagonal roads with its own line routine, six dots a unit, and finds square roots in a table of squares.
- **The sieve** is built: `src/rooms/sv.inc`, `sims/sv_model.py`, `tests/test_sv.py`, `docs/rooms/the-sieve.md`, in slice 17. The picture is its memory: it reads a number's dots back with `PicGet` to know whether it is crossed out.
- **Euclid's tiles** is built: `src/rooms/eu.inc`, `sims/eu_model.py`, `tests/test_eu.py`, `docs/rooms/euclids-tiles.md`, in slice 18. The stick, pushed or held, sets the floor; the model is given the stick every frame for the repeat.
- **Sound** (decision 26): one sound at a time on channel 1, its frames in `SNDT`, the kit's spare multiply byte `pDH+1`. `src/cart_sound.inc` has the macros (`CLICK`, `NOTE`, `CHIME`, `BUZZ`, `STEP`) and `SND_TICK`, which every room's work starts with; `SndPlay` and `SndTick` are in `src/cart_fixed.inc`; the map's sound wraps the kit's map in `src/map_sound.inc`. A new room: `SND_TICK` at the top of its work, and its sounds at its moments. `tests/test_sound.py` checks every room is heard and goes quiet. Fair shuffle's riffle is its own, on channel 0.
- `kit/` is a copy of the lab kit, at kit b124819: the map (`KIT_MAP`), and `check_page.py` finding the picture beside a side panel. **Do not edit it here.**
- `docs/00-original-concept.md` is Michael's words; `docs/ideas.md` the rooms; `docs/01-plan.md` the plan; `docs/decisions.md` what is settled; `docs/sources.md` where claims come from.
- The browser player is in `play/`, with its controls in a panel beside the picture as Hands-on AI Lab's and Wake Diver's have them, and runs (`make release`, then `kit/tools/check_page.py`). Screenshots in `assets/`.
- On GitHub, public, as `retroverse-studios/hands-on-algorithms-lab`. The landing page is `index.html`, after Hands-on AI Lab's, with the player in the page itself and its controls beside it, as Wake Diver's has it (the same code as `play/index.html`: change both), for `hands-on-algorithms.retroverse.studio` (`CNAME`); its painting and how it was made are in `art/README.md`. When a room is built, its box on the shelf in `index.html` goes from "Not built yet" to a screenshot, and its tag names its region on the map.

## Read, in this order

1. `kit/KIT.md`. All of it. It is the contract for a room, and its last section is a list of mistakes already made once.
2. `docs/ideas.md`, then `docs/01-plan.md`.
3. One finished room in the AI lab, with its model and test, to see the pattern whole. The Chaos game is the shortest: `../hands-on-ai-lab/src/rooms/chaos.inc`, `sims/chaos_model.py`, `tests/test_chaos.py`, `docs/rooms/chaos-game.md`. For a room that animates a long piece of work cut into passes, the security lab's Crack Time: `../hands-on-security-lab/src/rooms/ct.inc`.
4. The atari-2600 skill, if working as Claude: its checker runs ROMs without a window (`--cart 3E` for these), and its `gotchas.md` holds what was learned the hard way.

## How a room is made

Every room in the other two labs went through the same steps, and every bug found was found by them.

1. **A Python model first**, in `sims/`, in whole numbers the 6507 can do exactly. Its "wait, what?" moment is checked as numbers before any 6507 code exists. `docs/sources.md` lists the numbers each model must confirm.
2. **The 6507 code**, in units of work that each fit the time left in a frame. Each unit's longest time is measured with `make run`, never guessed. Add the room's routines to `WATCH` in the Makefile.
3. **A test that drives the room with the joystick** in the kit's 6507 and compares its variables and picture with the model's, exactly, plus every frame 262 lines.
4. **A look at the screen** in a second emulator, because the 6507 model draws nothing.
5. **The room's spec** in `docs/rooms/`, with what was measured.
6. **Wire it in**: its name and help page in `tools/rooms.py`, a slice and its room number (its place in `tools/rooms.py`, from 1) in `src/main.asm` and `src/cart_rooms.inc`, and a hut in a region of `sims/map_spec.py`, with Michael choosing the region. A region holds seven at most.

## Things to know

- **The kit is shared**, and other sessions work on the other labs at the same time. A change to the kit is made in `../atari-lab-kit`: look at its `git status` first, change one thing, `make test` there, commit, add a line to its `CHANGES.md`, then copy it in here with `python3 ../atari-lab-kit/tools/vendor.py .`. `make test` here fails if `kit/` was edited in place.
- **A room has 86 bytes of memory**, `ROOMZP` to `$F3`, and a 2K slice; more slices and cartridge RAM by the patterns in the AI lab (Tiny GPT uses seven slices). The low bytes of `pSL`, `pSH`, `pDL`, `pDH` are scratch; **never their high bytes**, which the kit sets once and the multiply needs. Breaking that once in the AI lab broke every room that multiplies, after a visit.
- **The help slice holds eleven pages**, 101 bytes free. Rooms 12 on keep their page in their own slice: `tools/rooms.py` writes it as `help_xx.inc`, the room includes it, and draws it with `HelpHere` (decision 25). The Makefile lists each such file.
- **A room with a kernel of its own cannot show a help page in the same room**: the kit's picture is not drawn. The security lab's Defence in Depth is two rooms for that reason.
- **Michael's rules for these cartridges**: no ARM or other processor in the cartridge; any bank switching is fine; paddles, SaveKey and AtariVox are welcome. He owns an UnoCart, a PlusCart and a Harmony.
- **Record as you go**: `docs/decisions.md` for what Michael decides, in his words; `docs/sources.md` for where each claim comes from and whether it was measured, read or remembered.
- **Writing**: plain words, no dashes for punctuation, say what is built and what is not.
- **Commit and push only when Michael asks.** Ask before making a GitHub repository, and whether it is public.

## Next tasks, suggested

1. Michael plays the rooms and the map, in Stella and on a console, with the play testers' notes, and says what to change. The map's picture is a first try.
2. No more rooms are planned: decisions 25 and 26 added the last five. The one idea left, darts, is Hands-on AI Lab's.
3. `MANUAL.md` is the player's and teacher's manual, with each idea's history; its dates and stories are checked in `docs/sources.md`, section 4. A new room gets an entry there, with its story, and a row in its table of years.
