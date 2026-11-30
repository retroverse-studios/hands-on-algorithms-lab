# Settings: room specification

**Status, 2026-11-30:** built, and passes its test. Seen in the atari-2600 checker's emulator; not yet in Stella, Gopher2600, the browser player or on a console. The model is `sims/set_model.py`, the code `src/rooms/set.inc`, the test `tests/test_set.py`.

## What it is for

One setting: how the picture is drawn. The kit can draw it two ways (`kit/KIT.md`, "Scanlines, not flicker"):

- **Lines**, at power on. Every dot on every frame. Each row of the picture is two thin scanlines, the even 8-dot strips on the top one and the odd strips on the bottom, so pairs of letters sit a scanline apart in turn.
- **Flicker**. Half the strips on one frame, half on the next, at 30 Hz each. Solid letters, but a screen that shows fewer than 60 frames a second shows only half of them, and so does an emulator without frame blending (phosphor).

Michael's Dell monitor ran at 30 Hz, and Stella on it showed every other pair of letters. That is why lines are the default and flicker a choice.

## The screen

A help page from `tools/rooms.py`, and a mark on the choice:

```
        SETTINGS
THE PICTURE IS DRAWN IN
> LINES: ALL, EACH FRAME
  FLICKER: HALF A FRAME

FLICKER NEEDS A 60 HZ
SCREEN, OR HALF IS LOST.
UP, DOWN: CHOOSE.
```

## Controls

| Control | What it does |
|---|---|
| Up | Lines |
| Down | Flicker |
| SELECT | Back to the menu |

The picture changes on the next frame, so the player sees the difference at once. Fire, RESET, left and right do nothing. The choice is the kit's variable `flicker` (0 lines, 1 flicker) and lasts in every room until the console is switched off.

## How it is built

- **Variables**: two bytes, the half lines of the page drawn and which line the mark is on.
- **Units**: a half line of the page (`HelpStep`, asked `TEXT_TICKS`, 32), then the mark: `SetMarks` draws "> " in front of the choice and "  " in front of the other, 634 cycles, 9.9 ticks, asked 11. Measured with `make run`, 2026-11-30.
- **Space**: the room is in slice 1, which held the multiply's tables until the kit could leave them out. To have both kernels the cartridge leaves out the kit's multiply and shaded squares (`KIT_NO_MULTIPLY`, `KIT_NO_CELLS`), which no room uses, and keeps its table of rooms in the menu's slice (`ROOMTAB_SLICE`). The fixed slice has 215 bytes free.

## The test

`tests/test_set.py`: the menu's eleventh entry opens Settings; after each push the kit's `flicker` and every dot of the page are the model's; fire and RESET change nothing; the choice lasts through SELECT and into Tower of discs; Settings again shows the mark where it was. `tests/test_scaffold.py` checks the page from the menu with the rest.

## Not done

- Not kept when the console is switched off: the 2600 has nowhere to keep it.
- Not tested in Stella, or on a television, by Claude. Lines were checked a frame at a time in the atari-2600 checker's emulator, and flicker two frames at a time.
