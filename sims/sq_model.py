#!/usr/bin/env python3
"""Squeeze the picture: the answer key for the room in src/rooms/sq.inc.

    python3 sims/sq_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_sq.py marks the cartridge against. It is not the game.

The top 48 rows of the console's picture, 96 dots across, are a canvas:
4,608 dots, 576 bytes kept plainly, a dot a bit. Run-length encoding keeps
it as runs instead: read across the rows in order, from the top, and write
how many dark dots, then how many light, then dark, each count a byte. A
run longer than 255 is written as 255, a run of 0 of the other colour, and
the rest. The first run is dark, and may be 0. A plain picture is a few
long runs and squeezes to a fraction; noise is runs of one or two dots,
and comes out bigger than the 576 bytes it squeezes.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr_model import Dice           # noqa: E402  Sorting race's dice, byte for byte as the 6507 rolls them

W, H = 96, 48                       # the canvas: picture rows 0 to 47
RAW = W * H // 8                    # 576 bytes, a dot a bit
PICTURES = ("BLANK", "HOUSE", "STRIPES", "BARS", "NOISE")
START = 1                           # the house
REPEAT = 12                         # frames a direction is held before the cursor moves every frame
ROWS = (50, 57, 64, 72)             # raw, squeezed, status, knob
START_X, START_Y = 48, 24


def house():
    """The house, as spans drawn in order: (row, first dot, last dot, lit)."""
    s = []
    for k in range(14):                                     # the roof
        s.append((10 + k, 46 - 2 * k, 49 + 2 * k, True))
    s += [(r, 58, 61, True) for r in range(12, 18)]         # the chimney
    s += [(r, 28, 67, True) for r in range(24, 46)]         # the walls
    s += [(r, 44, 51, False) for r in range(34, 46)]        # the door
    s += [(r, x, x + 7, False) for r in range(28, 32) for x in (32, 56)]   # two windows
    s.append((46, 0, 95, True))                             # the ground
    return s


def units(pic):
    """Units of work to make picture pic: a span of the house, or a row."""
    return (0, len(house()), H, H, H)[pic]


def rle_bytes(lit):
    """The squeezed size of the canvas whose lit dots are the set lit."""
    n, c, run = 0, False, 0
    for y in range(H):
        for x in range(W):
            d = (x, y) in lit
            if d == c:
                run += 1
                if run == 256:              # 255, then 0 of the other colour
                    n += 2
                    run = 1
            else:
                n += 1
                c, run = d, 1
    return n + 1                            # the last run


def percent(n):
    """The squeezed size as a percent of the raw, rounded: (25n + 72) // 144."""
    return (25 * n + 72) // 144


class Room:
    def __init__(self, seed=1):
        self.dice = Dice(seed)
        self.pic = START
        self.x, self.y = START_X, START_Y
        self.hold = 0
        self.prev = set()                   # the directions held last frame
        self.mode = True                    # fire paints; False: it rubs out
        self.make()

    def make(self):
        """The ready-made picture, drawn as the cartridge draws it."""
        lit = set()
        if self.pic == 1:
            for row, a, b, on in house():
                span = {(x, row) for x in range(a, b + 1)}
                lit = lit | span if on else lit - span
        elif self.pic == 2:
            lit = {(x, y) for y in range(H) if not y & 4 for x in range(W)}
        elif self.pic in (3, 4):
            for y in range(H - 1, -1, -1):  # the bottom row first, as the cartridge counts down
                for col in range(12):
                    byte = 0xF0 if self.pic == 3 else self.dice.roll()
                    lit |= {(8 * col + b, y) for b in range(8) if byte & (0x80 >> b)}
        self.lit = lit

    def frame(self, stick="", fire=False, fire_new=False, reset_new=False, busy=False):
        """One frame's controls. busy: the cartridge is still making a picture."""
        held = {d for d in "UDLR" if d in stick}
        new, self.prev = held - self.prev, held
        if reset_new and not busy:
            self.pic = (self.pic + 1) % len(PICTURES)
            self.make()
            return
        self.hold = min(255, self.hold + 1) if held else 0
        move = held if self.hold >= REPEAT else new
        if "U" in move and self.y > 0:
            self.y -= 1
        if "D" in move and self.y < H - 1:
            self.y += 1
        if "L" in move and self.x > 0:
            self.x -= 2
        if "R" in move and self.x < W - 2:
            self.x += 2
        if fire and not busy:
            if fire_new:
                self.mode = (self.x, self.y) not in self.lit
            dots = {(self.x, self.y), (self.x + 1, self.y)}
            self.lit = self.lit | dots if self.mode else self.lit - dots

    def lines(self):
        n = rle_bytes(self.lit)
        p = percent(n)
        status = f"{p:>3}% OF THE RAW SIZE" if p <= 100 else f"{p:>3}%: BIGGER THAN RAW"
        out = ["RAW".ljust(12) + f"{RAW:>5} BYTES".ljust(12),
               "SQUEEZED".ljust(12) + f"{n:>5,} BYTES".ljust(12),
               status.ljust(24),
               "PICTURE".ljust(12) + PICTURES[self.pic].ljust(12)]
        assert all(len(x) == 24 for x in out), out
        return out


def checks():
    r = []
    sizes = {}
    for pic in range(len(PICTURES)):
        m = Room(seed=0x1977)
        m.pic = pic
        m.make()
        sizes[PICTURES[pic]] = rle_bytes(m.lit)
    r.append((sizes["BLANK"] == 37, f"blank: {sizes['BLANK']} bytes, 4,608 dark dots as 18 runs of 255 with a 0 after each, and the rest"))
    r.append((sizes["HOUSE"] < RAW // 2, f"the house: {sizes['HOUSE']} bytes, {percent(sizes['HOUSE'])}% of the raw {RAW}"))
    r.append((sizes["STRIPES"] < 100 and sizes["BARS"] > RAW, f"stripes across: {sizes['STRIPES']} bytes; the same stripes turned to bars: {sizes['BARS']} bytes, "
              f"{percent(sizes['BARS'])}%: the direction of reading matters"))
    noise = []
    for seed in range(1, 201):
        m = Room(seed=seed * 331 & 0xFFFF or 1)
        m.pic = 4
        m.make()
        noise.append(rle_bytes(m.lit))
    mean = sum(noise) / len(noise)
    r.append((min(noise) > RAW, f"noise: {min(noise):,} to {max(noise):,} bytes over 200 pictures, {mean:,.0f} on average, "
              f"{percent(round(mean))}% of the raw: always bigger"))
    r.append((all(percent(n) == (100 * n + RAW // 2) // RAW for n in range(4700)),
              "the percent, (25n + 72) / 144, is the squeezed size over 576, rounded half up"))
    return r


if __name__ == "__main__":
    m = Room(seed=0x1234)
    print("\n".join(m.lines()))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
