#!/usr/bin/env python3
"""Fair shuffle: the answer key for the room in src/rooms/fs.inc.

    python3 sims/fs_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_fs.py marks the cartridge against. It is not the game.

Three cards, A, B and C, shuffled ten thousand times two ways, and each of
the six orders they can come out in counted. The obvious way swaps each
card with any of the three: 27 runs of the dice, equally likely, for 6
orders, and 27 does not share out into 6, so some orders come up more.
Fisher-Yates swaps each card, from the last, with one not yet passed: 3
times 2 runs, one for each order.

The dice are Sorting race's 16-bit xorshift with a Weyl sequence added: a
16-bit count stepped by $9E37 each roll, whose high byte is added to the
roll. The xorshift alone goes round its 65,535 seeds in about one run of
10,000, so its counts came out several times too even: no use in a room
about chance. Together they go round once in about 4.3 billion.

Each roll gives four draws, two bits at a time from the bottom. A number
from 0 to 2 is a draw, and another if it was 3. One from 0 to 1 is a draw's
low bit.
"""

import random, statistics, sys
from sr_model import Dice, entry_seed, xorshift     # Sorting race's dice, and its seed

STEP = 0x9E37                       # the Weyl sequence's step: odd, so it visits all 65,536


class Dice2(Dice):
    def __init__(self, seed, w=0):
        super().__init__(seed)
        self.w = w

    def roll(self):
        h = super().roll()
        self.w = (self.w + STEP) & 0xFFFF
        return (h + (self.w >> 8)) & 0xFF


class Draws(Dice2):
    """The room's dice: four draws of two bits from each roll."""

    def __init__(self, seed, w=0):
        super().__init__(seed, w)
        self.bits, self.left = 0, 0

    def upto(self, i):
        while True:
            if self.left == 0:
                self.bits, self.left = self.roll(), 4
            r = self.bits & 3
            self.bits >>= 2
            self.left -= 1
            if i == 1:
                r &= 1
            if r <= i:
                return r


ORDERS = ("ABC", "ACB", "BAC", "BCA", "CAB", "CBA")
RUNS = 10000                        # shuffles of each way in a run
BAR_MAX = 20                        # rows a bar may grow
OBV_BASE, FY_BASE = 29, 36          # the obvious way's bars grow up from row 28, Fisher-Yates's down from row 37
BAR_X, BAR_W = 16, 11               # a bar under each label: 16 dots apart, 11 wide
FAIR = RUNS // 6
REFRESH = 8                         # frames between redraws of the changing numbers while shuffling

READY, RUN, PAUSED, DONE = 1, 2, 3, 4   # the room's states. 0 is its help page
ROWS = (0, 30, 58, 64, 72)          # the picture rows of its five lines of text
TOP = "OBVIOUS WAY: 27 RUNS    "
LABELS = "ABC ACB BAC BCA CAB CBA "
BOTTOM = "FISHER-YATES: 6 RUNS    "
WORD = {READY: "FIRE: GO  ", RUN: "SHUFFLING ", PAUSED: "PAUSED    ", DONE: "FINISHED  "}   # the status line's first ten
RIFFLE = (8, 2, 3, 2)               # each redraw while shuffling, a burst of noise: AUDC0, AUDF0, AUDV0, frames
CUR_ROW = 35                        # the cursor, under the chosen order's label
CUR_DX = 5


def height(count):
    """A bar's rows for a count: count x 5 / 512, which puts a fair share of 10,000 at 16."""
    return min(BAR_MAX, count * 5 >> 9)


def four(c):
    """A count as the knob line shows it: the last four of five places, right-aligned."""
    return f"{c:>5}"[1:]


def fair_row():
    return height(FAIR)


def order(a):
    return ORDERS.index("".join("ABC"[c] for c in a))


def obvious(dice):
    """Swap each card in turn with any of the three."""
    a = [0, 1, 2]
    for i in range(3):
        j = dice.upto(2)
        a[i], a[j] = a[j], a[i]
    return order(a)


def fisher_yates(dice):
    """From the last card down, swap each with one at or before it."""
    a = [0, 1, 2]
    for i in (2, 1):
        j = dice.upto(i)
        a[i], a[j] = a[j], a[i]
    return order(a)


class Room:
    """The room from its help page on. The cartridge shuffles as many pairs a
    frame as it has time for, so the model is moved on by shuffles, not frames."""

    def __init__(self, frame):
        self.dice = Draws(entry_seed(frame))
        self.sel = 0
        self.clear()

    def clear(self):
        self.counts = [0] * 12      # the obvious way's six orders, then Fisher-Yates's
        self.total = 0
        self.state = READY
        self.ref = REFRESH          # frames to the next redraw of the numbers, and riffle
        self.snd = 0                # frames of the riffle left

    def clock(self):
        """Once a frame, after the pushes and before the shuffling."""
        if self.snd:
            self.snd -= 1
        if self.state == RUN:
            self.ref -= 1
            if self.ref == 0:
                self.ref = REFRESH
                self.snd = RIFFLE[3]

    def sound(self):
        """Channel 0 at the end of the frame: (AUDC0, AUDF0, AUDV0), volume 0 for none."""
        return RIFFLE[:3] if self.snd else (None, None, 0)

    def press(self, stick="", fire=False, reset=False):
        """New pushes, at the start of a frame, before that frame's shuffles."""
        if reset:
            self.clear()
        elif fire:
            if self.state == RUN:
                self.state = PAUSED
                self.snd = 0
            elif self.state == DONE:
                self.clear()
                self.state = RUN
            else:
                self.state = RUN
        elif "L" in stick:
            self.sel = (self.sel - 1) % 6
        elif "R" in stick:
            self.sel = (self.sel + 1) % 6

    def shuffle(self):
        """One shuffle each way, the obvious first, from the same dice. The
        cartridge rolls once a unit, and counts both when the pair is done."""
        self.counts[obvious(self.dice)] += 1
        self.counts[6 + fisher_yates(self.dice)] += 1
        self.total += 1
        if self.total == RUNS:
            self.state = DONE
            self.snd = 0

    def advance(self, total):
        while self.total < total:
            assert self.state == RUN
            self.shuffle()

    def lines(self):
        s = self.sel
        out = [TOP, LABELS, BOTTOM, f"{WORD[self.state]}{self.total:>5} OF {RUNS}",
               f"{ORDERS[s]} OBVIOUS {four(self.counts[s])} FY {four(self.counts[6 + s])}"]
        assert all(len(x) == 24 for x in out), out
        return out

    def bars(self):
        """The dots of the twelve bars and the two dotted lines at a fair share."""
        lit = set()
        for k in range(6):
            for n, way in ((k, -1), (6 + k, 1)):
                base = OBV_BASE if way < 0 else FY_BASE
                for step in range(1, height(self.counts[n]) + 1):
                    lit |= {(BAR_X * k + x, base + way * step) for x in range(BAR_W)}
        for row in (OBV_BASE - fair_row(), FY_BASE + fair_row()):
            lit |= {(x, row) for x in range(0, 96, 2)}
        return lit


def checks():
    r = []
    # every run of the dice, for each way
    obv, fy = [0] * 6, [0] * 6
    for i in range(3):
        for j in range(3):
            for k in range(3):
                a = [0, 1, 2]
                for p, q in enumerate((i, j, k)):
                    a[p], a[q] = a[q], a[p]
                obv[order(a)] += 1
    for j in range(3):
        for k in range(2):
            a = [0, 1, 2]
            a[2], a[j] = a[j], a[2]
            a[1], a[k] = a[k], a[1]
            fy[order(a)] += 1
    r.append((obv == [4, 5, 5, 5, 4, 4], "the obvious way: 27 runs, giving " + ", ".join(f"{o} {n}" for o, n in zip(ORDERS, obv))))
    r.append((fy == [1] * 6, "Fisher-Yates: 6 runs, one for each order"))
    r.append((height(round(RUNS * 4 / 27)) == 14 and height(round(RUNS * 5 / 27)) == 18 and fair_row() == 16,
              f"at 10,000: 4 in 27 is {round(RUNS * 4 / 27)}, {height(round(RUNS * 4 / 27))} rows; 5 in 27 is {round(RUNS * 5 / 27)}, "
              f"{height(round(RUNS * 5 / 27))} rows; a fair share {FAIR}, {fair_row()} rows"))

    # many runs of 10,000: where do the bars end, and do the counts scatter as chance does?
    rnd = random.Random(1977)
    lo_ok = hi_ok = fy_ok = 0
    obv_ends, fy_ends, dev_fy, dev_obv = set(), set(), [], []
    trials = 60
    for _ in range(trials):
        d = Draws(rnd.randrange(1, 65536), rnd.randrange(65536))
        c = [0] * 12
        for _ in range(RUNS):
            c[obvious(d)] += 1
            c[6 + fisher_yates(d)] += 1
        h = [height(x) for x in c]
        lo_ok += all(h[n] < fair_row() for n in (0, 4, 5))
        hi_ok += all(h[n] > fair_row() for n in (1, 2, 3))
        fy_ok += all(abs(x - fair_row()) <= 1 for x in h[6:])
        obv_ends |= set(h[:6])
        fy_ends |= set(h[6:])
        dev_fy += [x - RUNS / 6 for x in c[6:]]
        dev_obv += [c[n] - RUNS * (4 if n in (0, 4, 5) else 5) / 27 for n in range(6)]
    r.append((lo_ok == hi_ok == fy_ok == trials,
              f"{trials} runs of 10,000: every time, the obvious way's ABC, CAB and CBA end under the line and ACB, BAC and BCA over it "
              f"(heights {sorted(obv_ends)}), and every Fisher-Yates bar ends within a row of it (heights {sorted(fy_ends)})"))
    want_fy = RUNS * (1 / 6) * (5 / 6)
    want_obv = statistics.mean(RUNS * p * (1 - p) for p in (4 / 27, 5 / 27, 5 / 27, 5 / 27, 4 / 27, 4 / 27))
    v_fy, v_obv = statistics.pvariance(dev_fy, 0), statistics.pvariance(dev_obv, 0)
    r.append((0.7 < v_fy / want_fy < 1.4 and 0.7 < v_obv / want_obv < 1.4,
              f"the counts scatter as chance does: Fisher-Yates's spread {v_fy:.0f} against {want_fy:.0f}, the obvious way's {v_obv:.0f} against {want_obv:.0f}"))
    old = []
    for _ in range(trials):
        d = Dice(rnd.randrange(1, 65536))
        c = [0] * 6
        for _ in range(RUNS):
            obvious(d)
            c[fisher_yates(d)] += 1
        old += [x - RUNS / 6 for x in c]
    v_old = statistics.pvariance(old, 0)
    r.append((v_old / want_fy < 0.3, f"why the Weyl sequence: with the xorshift alone, Fisher-Yates's spread is {v_old:.0f}, far too even"))
    x, w, d, ok = 1, 0, Dice2(1), True
    for _ in range(5000):
        x = xorshift(x)
        w = (w + STEP) & 0xFFFF
        ok &= d.roll() == ((x >> 8) + (w >> 8)) & 0xFF
    r.append((ok, "a roll is the xorshift's new high byte plus the Weyl count's"))
    return r


if __name__ == "__main__":
    m = Room(0x3C)
    m.state = RUN
    m.advance(RUNS)
    print("\n".join(m.lines()))
    print("counts:", m.counts, "heights:", [height(c) for c in m.counts])
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
