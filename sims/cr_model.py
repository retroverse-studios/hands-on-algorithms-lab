#!/usr/bin/env python3
"""Cloakroom: the answer key for the room in src/rooms/cr.inc.

    python3 sims/cr_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_cr.py marks the cartridge against. It is not the game.

Coats come to a cloakroom one at a time, each with its owner's name. The
peg is worked out from the name, by a hash: start at 5381, and for each
letter multiply by 33 and add the letter (16 bits), then take the
remainder after dividing by the number of pegs. The same name always gives
the same peg, so a coat is found again at once. But two names can give the
same peg, and that happens far sooner than people guess: with 365 pegs,
after about 24 coats on average. That is the birthday problem.
"""
import os, sys
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr_model import Dice           # noqa: E402  Sorting race's dice, byte for byte as the 6507 rolls them

PEG_CHOICES = (50, 100, 200, 365)
START_PEGS = 3                      # 365
SPEEDS = (("ONE RUN", 10), ("NONSTOP", 2))   # name, frames a coat
START_SPEED = 0
WAIT = 90                           # nonstop: frames after a clash before the next run
ACROSS = 24                         # pegs a row; a peg is 4 dots wide and 3 rows tall
FIRST = ("BA", "BE", "BO", "DA", "DE", "DI", "JO", "KA", "LE", "LI", "MA", "MO", "NA", "RO", "SA", "TE")
SECOND = ("NA", "RA", "LA", "MI", "NE", "RI", "SA", "TO", "NO", "RO", "LI", "KO", "DA", "VI", "BE", "LO")
READY, RUN, CLASH = 1, 2, 3         # the room's states. 0 is its help page
ROWS = (50, 57, 64, 72)             # the coat, the runs, the status, the knob
STATUS = {READY: "FIRE: HANG COATS", RUN: "HANGING COATS..."}


def name(n):
    """Name n, 0-255: two syllables."""
    return FIRST[n >> 4] + SECOND[n & 15]


def hash16(s):
    h = 5381
    for c in s:
        h = (h * 33 + ord(c)) & 0xFFFF
    return h


def peg(n, pegs):
    """The peg of name n, numbered from 0."""
    return hash16(name(n)) % pegs


def average(total, runs):
    q, r = divmod(total, runs)
    return q + (2 * r >= runs)


class Room:
    def __init__(self, seed=1):
        self.dice = Dice(seed)
        self.p = START_PEGS
        self.speed = START_SPEED
        self.fresh()

    @property
    def pegs(self):
        return PEG_CHOICES[self.p]

    def fresh(self):
        """No coats, no runs counted."""
        self.state = READY
        self.coats = []             # the names hung, in order
        self.taken = {}             # peg: the name on it
        self.who = None             # at a clash: the name already on the peg
        self.runs = 0
        self.total = 0
        self.started = 0            # runs started since the room was fresh

    def new_run(self):
        """Two rolls: the step through the names (odd, so no name comes twice)
        and the first name."""
        self.step = self.dice.roll() | 1
        self.next = self.dice.roll()
        self.first = self.next
        self.coats, self.taken, self.who = [], {}, None
        self.state = RUN
        self.started = (self.started + 1) & 255

    def press(self, stick="", fire=False, reset=False):
        """New pushes, at the start of a frame."""
        if reset:
            self.fresh()
        elif fire:
            if self.state != RUN:
                self.new_run()
        elif ("U" in stick or "D" in stick) and self.state != RUN:
            p = self.p + (1 if "U" in stick else -1)
            if 0 <= p < len(PEG_CHOICES):
                self.p = p
                self.fresh()
        elif "L" in stick:
            self.speed = 0
        elif "R" in stick:
            self.speed = 1

    def hang(self):
        """The next coat. Its peg free: hung. Taken: a clash, and the run ends."""
        n = self.next
        self.next = (n + self.step) & 255
        self.coats.append(n)
        k = peg(n, self.pegs)
        if k in self.taken:
            self.who = self.taken[k]
            self.state = CLASH
            if self.runs < 255:
                self.runs += 1
                self.total += len(self.coats)
        else:
            self.taken[k] = n

    def advance(self, started, coats):
        """The cartridge runs on its own clock: move on to its count of runs
        started and coats hung in this run."""
        while (self.started, len(self.coats)) != (started, coats):
            if self.state == RUN:
                assert len(self.coats) < coats or self.started != started
                self.hang()
            else:
                assert self.state == CLASH and self.speed == 1, "a run the model was not asked for"
                self.new_run()

    def lines(self):
        if self.coats:
            n = self.coats[-1]
            coat = f"COAT {len(self.coats):>3}".ljust(12) + f"{name(n)} PEG {peg(n, self.pegs) + 1:>3}"
        else:
            coat = ""
        tally = f"{self.runs:>3} RUN{"" if self.runs == 1 else "S"}".ljust(12) + "AVERAGE " + (f"{average(self.total, self.runs):>3}" if self.runs else "  -")
        status = f"{name(self.who)} HAS IT. FIRE: AGAIN" if self.state == CLASH else STATUS[self.state]
        knob = f"{self.pegs:>3} PEGS".ljust(12) + SPEEDS[self.speed][0]
        out = [x.ljust(24) for x in (coat, tally, status, knob)]
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self):
        """The dots: a peg is a dot; a coat hangs under it, 3 dots by 2 rows;
        the peg of a clash is drawn as a solid 3 by 3."""
        lit = set()
        for k in range(self.pegs):
            r, c = divmod(k, ACROSS)
            lit.add((4 * c + 1, 3 * r))
        for k in self.taken:
            r, c = divmod(k, ACROSS)
            lit |= {(4 * c + x, 3 * r + y) for x in range(3) for y in (1, 2)}
        if self.state == CLASH:
            r, c = divmod(peg(self.coats[-1], self.pegs), ACROSS)
            lit |= {(4 * c + x, 3 * r) for x in range(3)}
        return lit


def expected(pegs):
    """Coats hung, on average, until the first clash, if pegs were chosen at random."""
    e, p = Fraction(0), Fraction(1)
    for k in range(1, pegs + 2):            # the k-th coat is the first to clash
        q = Fraction(k - 1, pegs)
        e += k * p * q
        p *= 1 - q
    return e


def checks():
    r = []
    names = [name(n) for n in range(256)]
    r.append((len(set(names)) == 256 and all(len(s) == 4 for s in names), "256 names, all different, four letters each"))
    # every run must end in a clash: with 256 names each number of pegs has two names on one peg
    r.append((all(len({peg(n, p) for n in range(256)}) < 256 for p in PEG_CHOICES), "for every number of pegs, two of the 256 names share a peg"))
    # many runs, as the room makes them
    for p in PEG_CHOICES:
        m = Room(seed=0x1977)
        m.p = PEG_CHOICES.index(p)
        m.fresh()
        runs = []
        for _ in range(2000):
            m.new_run()
            while m.state == RUN:
                m.hang()
            runs.append(len(m.coats))
        mean = sum(runs) / len(runs)
        e = float(expected(p))
        r.append((abs(mean - e) < 0.08 * e, f"{p} pegs: the first clash at coat {mean:.1f} on average over 2,000 runs; "
                  f"at random it would be {e:.1f}; the most {max(runs)}"))
    m = Room()
    m.new_run()
    while m.state == RUN:
        m.hang()
    r.append((m.who is not None and m.who != m.coats[-1], f"a clash is two different names: {name(m.coats[-1])} and {name(m.who)}"))
    return r


if __name__ == "__main__":
    m = Room(seed=0x1234)
    m.new_run()
    while m.state == RUN:
        m.hang()
    print("\n".join(m.lines()))
    print(f"half of 365 is 182; the chance of a clash by 23 coats is "
          f"{1 - float(__import__('math').prod(Fraction(365 - k, 365) for k in range(23))):.3f}")
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
