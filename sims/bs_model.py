#!/usr/bin/env python3
"""Higher or lower: the answer key for the room in src/rooms/bs.inc.

    python3 sims/bs_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_bs.py marks the cartridge against. It is not the game.

The console picks a page of a book, 100 pages to four million. You guess:
a pointer on the pages still possible, sixteen slots from first to last,
and fire. The console says HIGHER or LOWER, and only those pages are left.
The pointer goes back to the middle after each guess, so pressing fire and
nothing else is halving: binary search. Halving finds any page of a million
in 20 guesses at most, and a book twice the size takes one guess more.
"""
import random, sys
from sr_model import Dice, entry_seed     # Sorting race's dice and seed: a few rolls a game

SIZES = (100, 1000, 1_000_000, 2_000_000, 4_000_000)
MASKS = tuple((1 << n.bit_length()) - 1 for n in SIZES)   # the dice's bits for a page: the next power of two
START = 2                           # the book the room starts with: a million pages
SLOTS = 16                          # the pointer's slots: 1-15 between the first page left (0) and the last (16)
MIDDLE = 8
LOG = 6                             # guesses shown

READY, FOUND = 1, 2                 # the room's states. 0 is its help page
HIGHER, LOWER, RIGHT = 0, 1, 2      # what a guess is told
WORDS = ("HIGHER", "LOWER ", "FOUND!")
ROWS = (0, 6, 12, 18, 24, 30, 48, 56, 64, 72)   # six guesses, the range, pages left, status, knob
BAR_ROW, TICK_TOP, BIG_TOP, END_BOTTOM = 44, 41, 39, 47     # the pointer's bar: a line, slot ticks, and taller ones
CUR_ROW = 46                        # the pointer itself, the kit's cursor, under its slot
SLOT_X = 6                          # dots from one slot to the next


def most(n, slot=MIDDLE):
    """The most guesses it can take for n pages, always guessing at this slot."""
    count = 0
    while n > 0:
        span = n - 1
        g = span * slot >> 4
        n = max(g, span - g)
        count += 1
    return count


MOST = tuple(most(n) for n in SIZES)


def commas(v):
    return f"{v:,}"


def knob(i):
    return f"{commas(SIZES[i]):>9} PAGES  MOST {MOST[i]:>2}"


class Room:
    """The room from its help page on, a push at a time."""

    def __init__(self, frame):
        self.dice = Dice(entry_seed(frame))
        self.size = START
        self.new_game()

    def new_game(self):
        n = SIZES[self.size]
        while True:
            r = (self.dice.roll() | self.dice.roll() << 8 | self.dice.roll() << 16) & MASKS[self.size]
            if r < n:
                break
        self.secret = r + 1
        self.lo, self.hi = 1, n
        self.slot = MIDDLE
        self.count = 0
        self.log = []                   # (page, word), oldest first, the last LOG
        self.state = READY

    def guess_page(self):
        return self.lo + ((self.hi - self.lo) * self.slot >> 4)

    def press(self, stick="", fire=False, reset=False):
        """New pushes this frame."""
        if reset:
            self.new_game()
        elif fire:
            if self.state == FOUND:
                self.new_game()
                return
            g = self.guess_page()
            self.count = min(255, self.count + 1)
            if g == self.secret:
                word = RIGHT
                self.state = FOUND
                self.lo = self.hi = g
            elif self.secret > g:
                word = HIGHER
                self.lo = g + 1
            else:
                word = LOWER
                self.hi = g - 1
            self.log = (self.log + [(g, word)])[-LOG:]
            self.slot = MIDDLE
        elif "U" in stick or "D" in stick:
            self.size = (self.size + (1 if "U" in stick else -1)) % len(SIZES)
            self.new_game()
        elif "L" in stick:
            if self.state == READY and self.slot > 1:
                self.slot -= 1
        elif "R" in stick:
            if self.state == READY and self.slot < SLOTS - 1:
                self.slot += 1

    def lines(self):
        out = []
        first = self.count - len(self.log) + 1
        for i in range(LOG):
            if i < len(self.log):
                g, w = self.log[i]
                n = first + i
                out.append(f"{n:>3}{commas(g):>9}" + f"  {WORDS[w]}".ljust(12))
            else:
                out.append(" " * 24)
        out.append(f"{commas(self.lo):<12}{commas(self.hi):>12}")
        left = self.hi - self.lo + 1
        out.append(f"{commas(left):>12}" + (" PAGE LEFT  " if left == 1 else " PAGES LEFT "))
        if self.state == FOUND:
            out.append("FOUND IT IN " + f"{self.count:>3} GUESSES.")
        else:
            out.append(f"{commas(self.guess_page()):>11}?" + " FIRE: GUESS")
        out.append(knob(self.size))
        assert all(len(x) == 24 for x in out), out
        return out

    @staticmethod
    def bar():
        """The pointer's bar, drawn once: a line, a tick at each slot, taller ones at the quarters and the ends."""
        lit = {(x, BAR_ROW) for x in range(96)}
        for k in range(1, SLOTS):
            top = BIG_TOP if k % 4 == 0 else TICK_TOP
            lit |= {(SLOT_X * k, y) for y in range(top, BAR_ROW)}
        lit |= {(x, y) for x in (0, 95) for y in range(BIG_TOP, END_BOTTOM + 1)}
        return lit


def checks():
    r = []
    r.append((MOST == (7, 10, 20, 21, 22),
              "halving's most guesses: " + ", ".join(f"{commas(n)} pages {m}" for n, m in zip(SIZES, MOST))
              + ". Twice the book, one guess more"))
    # every page of the two small books, played by pressing fire only
    for i in (0, 1):
        n = SIZES[i]
        worst = 0
        for s in range(1, n + 1):
            lo, hi, c = 1, n, 0
            while True:
                g = lo + ((hi - lo) * MIDDLE >> 4)
                c += 1
                if g == s:
                    break
                lo, hi = (g + 1, hi) if s > g else (lo, g - 1)
            worst = max(worst, c)
        r.append((worst == MOST[i], f"every page of {commas(n)}, found by halving in {worst} at most"))
    # the average, by halving, against guessing at a random slot each time
    rnd = random.Random(1977)
    for i in (2, 4):
        n, half, rand = SIZES[i], [], []
        for _ in range(2000):
            s = rnd.randrange(1, n + 1)
            for pick, out in ((lambda: MIDDLE, half), (lambda: rnd.randrange(1, SLOTS), rand)):
                lo, hi, c = 1, n, 0
                while True:
                    g = lo + ((hi - lo) * pick() >> 4)
                    c += 1
                    if g == s:
                        break
                    lo, hi = (g + 1, hi) if s > g else (lo, g - 1)
                out.append(c)
        r.append((max(half) <= MOST[i] and sum(rand) > sum(half),
                  f"{commas(n)} pages, 2,000 games: halving takes {sum(half) / 2000:.1f} on average and {max(half)} at most; "
                  f"a slot picked at random each time, {sum(rand) / 2000:.1f} and {max(rand)}"))
    edge = max(most(n, 1) for n in SIZES)
    r.append((edge < 255, f"always guessing at the first slot, the most guesses is {edge}: a byte holds the count"))
    m = Room(0x3C)
    for _ in range(MOST[2]):
        if m.state != FOUND:
            m.press(fire=True)
    r.append((m.state == FOUND, f"pressing fire only finds page {commas(m.secret)} in {m.count}"))
    rolls = 0
    for f in range(256):
        d = Dice(entry_seed(f))
        for i in range(len(SIZES)):
            k = 0
            while True:
                k += 3
                v = (d.roll() | d.roll() << 8 | d.roll() << 16) & MASKS[i]
                if v < SIZES[i]:
                    break
            rolls = max(rolls, k)
    r.append((rolls <= 15, f"picking a page takes {rolls} rolls at most, from every starting seed"))
    return r


if __name__ == "__main__":
    m = Room(0x3C)
    m.press("R"), m.press("R"), m.press(fire=True), m.press(fire=True)
    print("\n".join(m.lines()))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
