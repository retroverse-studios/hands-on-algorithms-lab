#!/usr/bin/env python3
"""Quick jobs first: the answer key for the room in src/rooms/qj.inc.

    python3 sims/qj_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_qj.py marks the cartridge against. It is not the game.

A few jobs are waiting, each a few minutes long, and one person does them
one at a time. Each job waits from the start until it is done. The same
jobs are done three ways, one row each: as they came, longest first, and
shortest first. All three end at the same minute, since the work is the
same; but shortest first's jobs are done sooner, and its average wait is
the smallest of any order.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr_model import Dice           # noqa: E402  Sorting race's dice, byte for byte as the 6507 rolls them

JOBS = (3, 4, 5, 6, 7)              # jobs a set: up and down choose
START_N = 2                         # 5 jobs
MAX_LEN = 6                         # a job takes 1-6 minutes
FIRST = (6, 1, 5, 2, 3, 4, 2)       # RESET's jobs: the first JOBS[n] of these
MINUTE = 15                         # frames a minute
X0 = 2                              # the first dot of a row of jobs
MAX_SCALE = 8                       # dots a minute at most
WAYS = ("AS THEY CAME", "LONGEST FIRST", "SHORTEST FIRST")
TEXT_ROWS = (0, 18, 36)             # each way's line
BAR_TOP = (7, 25, 43)               # its jobs: a box 5 rows tall
BAR_H = 5
MARK = 2                            # a job done: a tick 2 rows tall, this far under its box
ROWS = (0, 18, 36, 54, 64, 72)      # the three ways, the clock, status, knob
READY, RUN, PAUSED, DONE = 1, 2, 3, 4   # the room's states. 0 is its help page
LINES = {
    "clock":  "MINUTE     OF           ",
    "ready":  "FIRE: START THE JOBS    ",
    "run":    "WORKING. FIRE: PAUSE    ",
    "paused": "PAUSED. FIRE: GO ON     ",
    "done":   "SAME END, LESS WAITING  ",
    "knob":   "JOBS                    ",
}


def put(line, at, n, width=3):
    s = f"{n:>{width}}"
    return line[:at] + s + line[at + width:]


def orders(jobs):
    """Each way's order: as they came; longest first; shortest first. A job
    moves ahead only of one strictly longer (or shorter), so ties keep the
    order they came in, as the cartridge's insertion sort does."""
    n = len(jobs)
    return (list(range(n)), sorted(range(n), key=lambda k: -jobs[k]), sorted(range(n), key=lambda k: jobs[k]))


def ends(jobs, order):
    """The minute each job of `order` is done, in that order."""
    out, t = [], 0
    for k in order:
        t += jobs[k]
        out.append(t)
    return out


def wait10(jobs, order):
    """Ten times the average wait, rounded down: what the cartridge shows as WAIT xx.x."""
    return 10 * sum(ends(jobs, order)) // len(jobs)


def scale(total):
    """Dots a minute: as many as fit 92 dots, and at most MAX_SCALE."""
    return min(MAX_SCALE, 92 // total)


def deal(dice, n):
    return tuple(dice.upto(MAX_LEN - 1) + 1 for _ in range(n))


class Room:
    def __init__(self, seed=1):
        self.dice = Dice(seed)
        self.n = START_N
        self.first()

    def first(self):
        self.jobs = FIRST[:JOBS[self.n]]
        self.state = READY

    def press(self, stick="", fire=False, reset=False):
        if reset:
            self.first()
        elif fire:
            if self.state in (READY, PAUSED):
                self.state = RUN
            elif self.state == RUN:
                self.state = PAUSED
            else:                               # done: new jobs, and go
                self.jobs = deal(self.dice, JOBS[self.n])
                self.state = RUN
        elif ("U" in stick or "D" in stick) and self.state in (READY, DONE):
            n = self.n + (1 if "U" in stick else -1)
            if 0 <= n < len(JOBS):
                self.n = n
                self.jobs = deal(self.dice, JOBS[n])
                self.state = READY

    def finish(self):
        """The cartridge's clock has reached the last job's end."""
        assert self.state == RUN
        self.state = DONE

    @property
    def total(self):
        return sum(self.jobs)

    def lines(self, t):
        """The six lines at minute t."""
        L = LINES
        out = []
        for w, o in enumerate(orders(self.jobs)):
            if self.state == DONE:
                a = wait10(self.jobs, o)
                field = f"WAIT{a // 10:>3}.{a % 10}"
            else:
                field = f"DONE{sum(e <= t for e in ends(self.jobs, o)):>5}"
            out.append(WAYS[w].ljust(15) + field)
        out.append(put(put(L["clock"], 7, t), 14, self.total))
        out.append(L[{READY: "ready", RUN: "run", PAUSED: "paused", DONE: "done"}[self.state]])
        out.append(put(L["knob"], 5, JOBS[self.n], 2))
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self, t):
        """The dots at minute t: each job a box, filled for the minutes done,
        and a tick under each job done."""
        s = scale(self.total)
        lit = set()
        for w, o in enumerate(orders(self.jobs)):
            top, bot = BAR_TOP[w], BAR_TOP[w] + BAR_H - 1
            start = 0
            for k in o:
                end = start + self.jobs[k]
                xl, xr = X0 + start * s, X0 + end * s - 2
                lit |= {(x, y) for x in range(xl, xr + 1) for y in (top, bot)}
                lit |= {(x, y) for x in (xl, xr) for y in range(top, bot + 1)}
                lo, hi = max(xl + 1, X0 + start * s), min(xr - 1, X0 + min(end, t) * s - 1)
                lit |= {(x, y) for x in range(lo, hi + 1) for y in range(top + 1, bot)}
                if end <= t:
                    lit |= {(xr, bot + MARK), (xr, bot + MARK + 1)}
                start = end
        return lit


def checks():
    r = []
    import itertools
    # shortest first is the least average wait of every order; longest first the most
    d = Dice(0x1977)
    fine = True
    for _ in range(300):
        jobs = deal(d, JOBS[d.upto(4)])
        waits = [sum(ends(jobs, p)) for p in itertools.permutations(range(len(jobs)))]
        o = orders(jobs)
        fine &= sum(ends(jobs, o[2])) == min(waits) and sum(ends(jobs, o[1])) == max(waits)
        fine &= ends(jobs, o[0])[-1] == ends(jobs, o[1])[-1] == ends(jobs, o[2])[-1] == sum(jobs)
    r.append((fine, "on 300 random sets, against every order: shortest first waits least, longest first most, and all end at the same minute"))
    # RESET's jobs
    for n in range(len(JOBS)):
        jobs = FIRST[:JOBS[n]]
        a = [wait10(jobs, o) for o in orders(jobs)]
        r.append((a[2] < a[0] < a[1], f"RESET's {JOBS[n]} jobs {jobs}: average wait as they came {a[0] / 10}, "
                  f"longest first {a[1] / 10}, shortest first {a[2] / 10}"))
    # how much less, as the room deals
    for n in range(len(JOBS)):
        d = Dice(0x2600)
        came = short = long_ = 0
        for _ in range(2000):
            jobs = deal(d, JOBS[n])
            o = orders(jobs)
            came += sum(ends(jobs, o[0]))
            long_ += sum(ends(jobs, o[1]))
            short += sum(ends(jobs, o[2]))
        r.append((short < came < long_, f"{JOBS[n]} jobs, 2,000 deals: shortest first waits {100 - 100 * short / came:.0f}% less "
                  f"than as they came, and {100 - 100 * short / long_:.0f}% less than longest first"))
    # the picture fits
    worst = max(scale(t) * t for t in range(JOBS[0], JOBS[-1] * MAX_LEN + 1))
    r.append((worst <= 92 and scale(JOBS[-1] * MAX_LEN) >= 2, f"the longest set fits: {JOBS[-1] * MAX_LEN} minutes at "
              f"{scale(JOBS[-1] * MAX_LEN)} dots a minute; no row is over 92 dots"))
    return r


if __name__ == "__main__":
    m = Room()
    m.state = DONE
    print("\n".join(m.lines(m.total)))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
