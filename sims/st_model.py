#!/usr/bin/env python3
"""When to stop: the answer key for the room in src/rooms/st.inc.

    python3 sims/st_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_st.py marks the cartridge against. It is not the game.

Flats come one at a time, each a score, all different. Say no to a flat
and it is gone. The rule: look at the first part of them, saying no to
every one; then take the first flat better than all seen so far; if none
comes, take the last. Look at about 37% of them (1 / e) and the rule takes
the very best flat about 37% of the time, however many flats there are.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr_model import Dice           # noqa: E402  Sorting race's dice, byte for byte as the 6507 rolls them

FLATS = (12, 24, 48)                # how many flats a run
START_FLATS = 1                     # 24
LOOKS = (0, 10, 25, 37, 50, 75)     # the percent to look at first
START_LOOK = 3                      # 37%
PERIOD = 6                          # frames a flat, one run at a time; fire held: as fast as it can
PAUSE = 20                          # fire held: frames after a run before the next
HEIGHT = 42                         # the best flat's bar, in rows
BASE = 63                           # bars stand on this row
BEST_ROW = 14                       # the best flat's mark: one row
TAKEN_ROWS = (16, 17, 18)           # the taken flat's mark: three rows
LOOK_ROW = 20                       # a line over the flats looked at, just above the bars
READY, RUN, DONE = 1, 2, 3          # the room's states. 0 is its help page
ROWS = (0, 7, 64, 72)               # the result, the runs, the status, the knob
STATUS = {"ready": "FIRE: GO. HOLD: NONSTOP", "look": "LOOKING. SAYING NO.", "wait": "TAKE ONE BETTER THAN ALL",
          "taken": "TAKEN. SEE THE REST.", "done": "FIRE: AGAIN"}


def look(n, f):
    """Flats looked at: the percent of n, rounded half up."""
    return (n * LOOKS[f] * 2 + 100) // 200


def height(n, rank):
    """Bar of the flat with this rank, 1 the worst, n the best: 1 to 44 rows."""
    return (rank * HEIGHT + n - 1) // n


def spacing(n):
    return 96 // n


def left(n):
    """The first bar's left dot: bars are 2 dots wide, at even columns."""
    return 2 if spacing(n) == 8 else 0


def x(n, i):
    return left(n) + i * spacing(n)


def ordinal(k):
    if 11 <= k % 100 <= 13:
        return f"{k}TH"
    return f"{k}" + {1: "ST", 2: "ND", 3: "RD"}.get(k % 10, "TH")


def mask(i):
    return (1 << i.bit_length()) - 1


def percent(best, runs):
    q, r = divmod(best * 100, runs)
    return q + (2 * r >= runs)


class Room:
    def __init__(self, seed=1):
        self.dice = Dice(seed)
        self.f = START_FLATS
        self.l = START_LOOK
        self.fresh()

    @property
    def n(self):
        return FLATS[self.f]

    @property
    def k(self):
        return look(self.n, self.l)

    def fresh(self):
        self.state = READY
        self.ranks = []
        self.arrived = 0
        self.taken = None
        self.runs = 0
        self.best = 0
        self.started = 0

    def upto(self, i):
        while True:
            r = self.dice.roll() & mask(i)
            if r <= i:
                return r

    def new_run(self):
        """A fresh order of flats: Fisher-Yates, from the last place down."""
        n = self.n
        self.ranks = list(range(1, n + 1))
        for i in range(n - 1, 0, -1):
            j = self.upto(i)
            self.ranks[i], self.ranks[j] = self.ranks[j], self.ranks[i]
        self.arrived = 0
        self.taken = None
        self.seen = 0               # the best rank seen so far
        self.state = RUN
        self.started = (self.started + 1) & 255

    def press(self, stick="", fire=False, reset=False):
        """New pushes, at the start of a frame."""
        if reset:
            self.fresh()
        elif fire:
            if self.state != RUN:
                self.new_run()
        elif self.state != RUN and stick:
            f, l = self.f, self.l
            if "U" in stick:
                f += 1
            elif "D" in stick:
                f -= 1
            elif "L" in stick:
                l -= 1
            elif "R" in stick:
                l += 1
            if (f, l) != (self.f, self.l) and 0 <= f < len(FLATS) and 0 <= l < len(LOOKS):
                self.f, self.l = f, l
                self.fresh()

    def arrive(self):
        """The next flat. Looking: no. After: the first better than all seen is taken."""
        i = self.arrived
        r = self.ranks[i]
        if self.taken is None and i >= self.k and r > self.seen:
            self.taken = i
        self.seen = max(self.seen, r)
        self.arrived += 1
        if self.arrived == self.n:
            if self.taken is None:
                self.taken = i      # none better came: the last
            self.state = DONE
            if self.runs < 255:
                self.runs += 1
                self.best += self.place() == 1

    def place(self):
        """The taken flat's place: 1 the best."""
        return self.n + 1 - self.ranks[self.taken]

    def advance(self, started, arrived):
        """The cartridge runs on its own clock: move on to its count of runs
        started and flats arrived."""
        while (self.started, self.arrived) != (started, arrived):
            if self.state == RUN:
                self.arrive()
            else:
                assert self.state == DONE, "a run the model was not asked for"
                self.new_run()

    def phase(self):
        if self.state == READY:
            return "ready"
        if self.state == DONE:
            return "done"
        if self.taken is not None:
            return "taken"
        return "look" if self.arrived < self.k else "wait"

    def lines(self):
        if self.state == DONE:
            p = self.place()
            result = "TOOK THE BEST" if p == 1 else f"TOOK THE {ordinal(p)} BEST"
        else:
            result = ""
        runs = f"{self.runs:>3} RUN{'' if self.runs == 1 else 'S'}".ljust(12) + \
            ("BEST " + (f"{percent(self.best, self.runs):>3}%" if self.runs else "  -"))
        knob = f"{self.n:>2} FLATS".ljust(12) + f"LOOK AT {LOOKS[self.l]:>2}%"
        out = [s.ljust(24) for s in (result, runs, STATUS[self.phase()], knob)]
        assert all(len(s) == 24 for s in out), out
        return out

    def board(self):
        n = self.n
        lit = set()
        if self.k:
            lit |= {(c, LOOK_ROW) for c in range(x(n, 0), x(n, self.k - 1) + 2)}
        for i in range(self.arrived):
            h = height(n, self.ranks[i])
            lit |= {(x(n, i) + d, y) for d in (0, 1) for y in range(BASE + 1 - h, BASE + 1)}
        if self.taken is not None and self.state != READY:
            lit |= {(x(n, self.taken) + d, y) for d in (0, 1) for y in TAKEN_ROWS}
        if self.state == DONE:
            b = self.ranks.index(n)
            lit |= {(x(n, b) + d, BEST_ROW) for d in (0, 1)}
        return lit


def checks():
    r = []
    rates = {}
    for f, n in enumerate(FLATS):
        m = Room(seed=0x1977)
        m.f = f
        row = []
        for l in range(len(LOOKS)):
            m.l = l
            m.fresh()
            got = 0
            for _ in range(4000):
                m.new_run()
                while m.state == RUN:
                    m.arrive()
                got += m.place() == 1
            row.append(got / 4000)
        rates[n] = row
        r.append((True, f"{n} flats, the best taken, looking at " +
                  ", ".join(f"{p}%: {v:.0%}" for p, v in zip(LOOKS, row)) + " (4,000 runs each)"))
    r.append((all(abs(rates[n][3] - 0.37) < 0.04 for n in FLATS),
              "looking at 37% takes the very best about 37% of the time, for 12, 24 or 48 flats"))
    r.append((all(max(rates[n]) == rates[n][3] or abs(max(rates[n]) - rates[n][3]) < 0.02 for n in FLATS),
              "no other look is clearly better than 37%"))
    r.append((ordinal(1) == "1ST" and ordinal(12) == "12TH" and ordinal(23) == "23RD" and ordinal(42) == "42ND", "1ST, 12TH, 23RD, 42ND"))
    r.append((all(1 <= height(n, k) <= HEIGHT for n in FLATS for k in range(1, n + 1)) and height(48, 48) == HEIGHT,
              "every bar 1 to 42 rows"))
    return r


if __name__ == "__main__":
    m = Room(seed=0x1234)
    m.new_run()
    while m.state == RUN:
        m.arrive()
    print("\n".join(m.lines()))
    print([look(n, f) for n in FLATS for f in range(len(LOOKS))])
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
