#!/usr/bin/env python3
"""Settings: the answer key for the room in src/rooms/set.inc.

    python3 sims/set_model.py          the checks

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_set.py marks the cartridge against. It is not the game.

One setting: how the kit draws the picture. LINES draws every dot on every
frame, each row as two thin scanlines. FLICKER draws half the dots on one
frame and half on the next, so the letters are solid, but a screen that
shows fewer than 60 frames a second, or an emulator without frame
blending, shows only half of them. The kit's variable flicker holds the
choice: 0 for lines, which is what the console starts with.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import rooms                        # noqa: E402

ITEM = 10                           # Settings' place on the menu, from 0
LINES, FLICKER = 0, 1               # the kit's flicker: 0 lines, else flicker
MARK_ROWS = (24, 32)                # the rows of LINES and FLICKER on the page
MARK = "> "                         # the choice's mark, in columns 0 and 1


class Room:
    def __init__(self, flicker=LINES):
        self.flicker = flicker      # the kit's, kept from room to room

    def press(self, stick=""):
        if "U" in stick:
            self.flicker = LINES
        elif "D" in stick:
            self.flicker = FLICKER

    def lines(self):
        """The page, with the mark on the choice: (row, text) for each line."""
        out = list(zip(rooms.rows(ITEM), rooms.page(ITEM)))
        for i, (row, text) in enumerate(out):
            if row in MARK_ROWS:
                mine = MARK_ROWS.index(row) == self.flicker
                out[i] = (row, (MARK if mine else "  ") + text[2:])
        return out


def checks():
    r = []
    m = Room()
    page = dict(m.lines())
    r.append((page[24].startswith("> LINES") and page[32].startswith("  FLICKER"),
              "at power on the mark is on LINES"))
    m.press("D")
    page = dict(m.lines())
    r.append((m.flicker == FLICKER and page[32].startswith("> FLICKER") and page[24].startswith("  LINES"),
              "down: FLICKER"))
    m.press("U")
    r.append((m.flicker == LINES, "up: LINES"))
    return r


if __name__ == "__main__":
    m = Room()
    print("\n".join(t for _, t in m.lines()))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
