#!/usr/bin/env python3
"""Euclid's tiles: the answer key for the room in src/rooms/eu.inc.

    python3 sims/eu_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_eu.py marks the cartridge against. It is not the game.

A floor, a dots across and b down. Cut off the biggest square that fits,
and again from what is left, until what is left is a square: that last
square is the biggest tile that fits both lengths exactly, their greatest
common divisor. Each step of Euclid's algorithm cuts as many squares of one
size as fit. Two neighbouring Fibonacci numbers, 89 and 55, take the most
steps of any floor that fits the screen, and their squares curl like a shell.
"""
import math, os, sys

FIRST = (84, 36)                    # RESET's floor
A_MIN, A_MAX = 10, 92               # across
B_MIN, B_MAX = 10, 56               # down
X0, Y0 = 2, 0                       # the floor's top left dot
STEP = 15                           # frames a square
REPEAT_FIRST, REPEAT = 12, 3        # the stick held: a step after 12 frames, then every 3
GRID_MIN = 3                        # the tiles are shown when they are this big or more
ROWS = (58, 64, 72)                 # the count, status, knob
READY, RUN, PAUSED, DONE = 1, 2, 3, 4   # the room's states. 0 is its help page
RIGHT, LEFT, DOWN, UP = 0x80, 0x40, 0x20, 0x10   # the kit's stick bits
LINES = {
    "count":  "FLOOR    BY     STEPS   ",
    "ready":  "FIRE: CUT SQUARES       ",
    "paused": "PAUSED. FIRE: GO ON     ",
    "one":    "ONLY 1 BY 1 FITS BOTH   ",
    "knob":   "STICK: SIZE. TRY 89X55  ",
}


def cuts(a, b):
    """Every cut, in order: (the line's dots, the step, its squares, their side)
    after it; and before any, the first step. The last square needs no cut."""
    x = y = 0
    w, h = a, b
    k = 1
    s, q = (h, w // h) if w >= h else (w, h // w)
    out = [((), k, q, s)]
    while w != h:
        if w > h:                       # a square at the left: a line down
            line = tuple((X0 + x + h, Y0 + y + j) for j in range(h + 1))
            x += h
            w -= h
            new = w < h
        else:                           # a square at the top: a line across
            line = tuple((X0 + x + i, Y0 + y + w) for i in range(w + 1))
            y += w
            h -= w
            new = h < w
        if new:
            k += 1
            s, q = (h, w // h) if w >= h else (w, h // w)
        out.append((line, k, q, s))
    return out


def steps(a, b):
    """Euclid's division steps: how many remainders, to the last."""
    n = 0
    while b:
        a, b = b, a % b
        n += 1
    return n


class Room:
    def __init__(self):
        self.a, self.b = FIRST
        self.state = READY
        self.rep = 0

    def frame(self, held="", new="", fire=False, reset=False):
        """One frame's controls, as the cartridge reads them: RESET, then
        fire, then the stick, pushed or held."""
        if reset:
            self.a, self.b = FIRST
            self.state = READY
            return
        if fire:
            self.state = {READY: RUN, PAUSED: RUN, RUN: PAUSED, DONE: RUN}[self.state]
            return
        if self.state not in (READY, DONE):
            return
        bits = {"R": RIGHT, "L": LEFT, "D": DOWN, "U": UP}
        newb = sum(v for c, v in bits.items() if c in new)
        heldb = sum(v for c, v in bits.items() if c in held)
        if newb:
            self.rep = REPEAT_FIRST
            self.act(newb)
        elif heldb:
            self.rep -= 1
            if self.rep == 0:
                self.rep = REPEAT
                self.act(heldb)

    def act(self, b):
        """The first way pushed, right, left, down, up: the floor one dot bigger or smaller."""
        if b & RIGHT:
            self.a = min(A_MAX, self.a + 1)
        elif b & LEFT:
            self.a = max(A_MIN, self.a - 1)
        elif b & DOWN:
            self.b = min(B_MAX, self.b + 1)
        else:
            self.b = max(B_MIN, self.b - 1)
        self.state = READY

    def finish(self):
        assert self.state == RUN
        self.state = DONE

    @property
    def g(self):
        return math.gcd(self.a, self.b)

    def lines(self, c):
        """The three lines after c cuts."""
        L = LINES
        _, k, q, s = cuts(self.a, self.b)[c]
        count = L["count"][:6] + f"{self.a:>2}" + L["count"][8:12] + f"{self.b:>2}" + L["count"][14:22] + f"{k:>2}"
        if self.state == DONE:
            g = self.g
            status = L["one"] if g == 1 else f"{g} BY {g} TILES FIT BOTH".ljust(24)
        elif self.state == RUN:
            status = f"{q} SQUARE{'S' if q > 1 else ''} OF {s}".ljust(24)
        else:
            status = L[{READY: "ready", PAUSED: "paused"}[self.state]]
        out = [count, status, L["knob"]]
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self, c):
        """The floor's outline, the first c cuts, and once done, the tiles' corners."""
        a, b = self.a, self.b
        lit = {(X0 + i, Y0 + j) for i in range(a + 1) for j in (0, b)}
        lit |= {(X0 + i, Y0 + j) for i in (0, a) for j in range(b + 1)}
        for line, _, _, _ in cuts(a, b)[1:c + 1]:
            lit |= set(line)
        if self.state == DONE and self.g >= GRID_MIN:
            g = self.g
            lit |= {(X0 + i, Y0 + j) for i in range(0, a + 1, g) for j in range(0, b + 1, g)}
        return lit


def checks():
    r = []
    fine = True
    for a in range(A_MIN, A_MAX + 1):
        for b in range(B_MIN, B_MAX + 1):
            c = cuts(a, b)
            fine &= c[-1][1] == steps(max(a, b), min(a, b)) and c[-1][3] == math.gcd(a, b)
    r.append((fine, "every floor from 10 by 10 to 92 by 56: the last square's side is the greatest common divisor, "
              "and the steps are Euclid's division steps"))
    most = max(steps(max(a, b), min(a, b)) for a in range(A_MIN, A_MAX + 1) for b in range(B_MIN, B_MAX + 1))
    who = [(a, b) for a in range(A_MIN, A_MAX + 1) for b in range(B_MIN, B_MAX + 1) if steps(max(a, b), min(a, b)) == most]
    r.append(((89, 55) in who, f"the most steps of any floor is {most}, by {who}: neighbours in the Fibonacci numbers"))
    for a, b in ((84, 36), (89, 55), (91, 56), (85, 56), (90, 15), (64, 48)):
        c = cuts(a, b)
        r.append((True, f"{a} by {b}: {c[-1][1]} steps, {len(c)} squares, the tile {math.gcd(a, b)}; "
                  "squares " + ", ".join(f"{q} of {s}" for _, k, q, s in
                                         [x for i, x in enumerate(c) if i == 0 or x[1] != c[i - 1][1]])))
    return r


if __name__ == "__main__":
    m = Room()
    m.state = DONE
    print("\n".join(m.lines(len(cuts(*FIRST)) - 1)))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
