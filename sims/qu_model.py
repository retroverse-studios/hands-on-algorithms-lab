#!/usr/bin/env python3
"""One queue or many: the answer key for the room in src/rooms/qu.inc.

    python3 sims/qu_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_qu.py marks the cartridge against. It is not the game.

Two shops, four tills each, and the same shoppers come to both, at the
same minutes, each taking the same time at a till. Shop A has one line
for all four tills: whoever is first goes to the next till free. Shop B
has a line at each till: a shopper joins the shortest and stays in it.
The wait is the minutes spent in a line, not at the till: added up minute
by minute (everyone in a line waits a minute more), and divided by the
shoppers so far.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr_model import Dice           # noqa: E402  Sorting race's dice, byte for byte as the 6507 rolls them

TILLS = 4
SERVE = (2, 3, 4, 5, 6, 7, 8, 9, 3, 4, 5, 6, 20, 24, 28, 32)   # minutes at a till, by kind of shopper: a few with big trolleys
MEAN = sum(SERVE) / len(SERVE)      # 10.375
LEVELS = (80, 90, 95)               # how busy, in percent
CHANCE = tuple(round(lv / 100 * TILLS / MEAN * 256) for lv in LEVELS)   # out of 256, a shopper arrives this minute
START_LEVEL = 0
SPEEDS = (("SLOW", 15), ("FAST", 2), ("FLAT OUT", 0))  # name, frames a minute; 0: as many as there is time for
START_SPEED = 1
DAY = 3000                          # minutes the shops are open
ROOM = 16                           # a line at a till of shop B holds this many
KIND_SEED = 0x1977                  # the kinds of shopper, a table of 256 made once from the dice
SEEN = 28                           # shoppers drawn in a line; more are counted, not drawn
REFRESH = 8                         # frames between redraws of the numbers, while open
READY, RUN, PAUSED, DONE = 1, 2, 3, 4   # the room's states. 0 is its help page
ROWS = (40, 48, 56, 64, 72)         # shop A, shop B, the clock, status, knob
STATUS = {READY: "FIRE: OPEN THE SHOPS", RUN: "OPEN.     FIRE: PAUSE", PAUSED: "PAUSED.   FIRE: GO ON"}
VERDICT = ("CLOSED. ONE LINE WINS", "CLOSED. FOUR LINES WIN", "CLOSED. A DRAW")


def kinds():
    d = Dice(KIND_SEED)
    return [d.roll() & 15 for _ in range(256)]


KIND = kinds()


def tenths(total, n):
    """total / n in tenths, rounded half up."""
    q, r = divmod(10 * total, n)
    return q + (2 * r >= n)


class Room:
    def __init__(self, seed=1):
        self.dice = Dice(seed)
        self.level = START_LEVEL
        self.speed = START_SPEED
        self.fresh()

    def fresh(self):
        """Both shops empty and shut, the clock at 0. Where the table of kinds starts, from the dice."""
        self.state = READY
        self.off = self.dice.roll()
        self.t = 0
        self.n = 0                  # shoppers so far
        self.a_line = 0             # shop A's one line: the last a_line shoppers to come
        self.a_till = [0] * TILLS   # minutes left at each till
        self.b_line = [[] for _ in range(TILLS)]   # shop B: each line's kinds of shopper, first first
        self.b_till = [0] * TILLS
        self.wait_a = self.wait_b = 0

    def press(self, stick="", fire=False, reset=False):
        """New pushes, at the start of a frame."""
        if reset:
            self.fresh()
        elif fire:
            if self.state == RUN:
                self.state = PAUSED
            elif self.state == DONE:
                self.fresh()
            else:
                self.state = RUN
        elif ("U" in stick or "D" in stick) and self.state != RUN:
            lv = self.level + (1 if "U" in stick else -1)
            if 0 <= lv < len(LEVELS):
                self.level = lv
                self.fresh()
        elif "L" in stick and self.speed > 0:
            self.speed -= 1
        elif "R" in stick and self.speed < len(SPEEDS) - 1:
            self.speed += 1

    def minute(self):
        for k in range(TILLS):      # the tills work
            if self.a_till[k]:
                self.a_till[k] -= 1
            if self.b_till[k]:
                self.b_till[k] -= 1
        if self.dice.roll() < CHANCE[self.level]:   # a shopper comes
            kind = KIND[(self.n + self.off) & 255]
            self.n += 1
            self.a_line += 1
            heads = [len(self.b_line[k]) + (self.b_till[k] > 0) for k in range(TILLS)]
            k = heads.index(min(heads))
            if len(self.b_line[k]) < ROOM:
                self.b_line[k].append(kind)
        for k in range(TILLS):      # free tills take the next shopper
            if not self.a_till[k] and self.a_line:
                self.a_till[k] = SERVE[KIND[(self.n - self.a_line + self.off) & 255]]
                self.a_line -= 1
            if not self.b_till[k] and self.b_line[k]:
                self.b_till[k] = SERVE[self.b_line[k].pop(0)]
        self.wait_a += self.a_line
        self.wait_b += sum(len(x) for x in self.b_line)
        self.t += 1
        if self.t == DAY:
            self.state = DONE

    def advance(self, t):
        """The cartridge keeps its own clock: move on to its minute."""
        while self.t < t:
            assert self.state == RUN, "a minute while shut"
            self.minute()

    def waits(self):
        """Shop A's and shop B's average wait, in tenths of a minute; None before anyone comes."""
        if not self.n:
            return None, None
        return tenths(self.wait_a, self.n), tenths(self.wait_b, self.n)

    def lines(self):
        wa, wb = self.waits()
        show = lambda w: f"WAIT {w // 10:>4}.{w % 10}" if w is not None else "WAIT      -"
        if self.state == DONE:        # the minutes waited, all told: the same shoppers, so the same as the averages
            status = VERDICT[0 if self.wait_a < self.wait_b else 1 if self.wait_b < self.wait_a else 2]
        else:
            status = STATUS[self.state]
        out = ["ONE LINE".ljust(12) + show(wa).ljust(12),
               "FOUR LINES".ljust(12) + show(wb).ljust(12),
               f"MINUTE {self.t:>5}" + f"{self.n:>5} PEOPLE".ljust(12),
               status.ljust(24),
               f"{LEVELS[self.level]}% BUSY".ljust(12) + SPEEDS[self.speed][0].ljust(12)]
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self):
        """The dots: each till a box 8 dots wide, its bottom row always lit and
        its top two lit while busy; each shopper in a line 2 dots by 2 rows,
        3 dots apart, the first nearest the tills."""
        lit = set()
        for shop, tills, top in ((0, self.a_till, 0), (1, self.b_till, 20)):
            for k in range(TILLS):
                rows = (top + 4 * k, top + 4 * k + 1, top + 4 * k + 2) if tills[k] else (top + 4 * k + 2,)
                lit |= {(x, y) for x in range(8) for y in rows}
        def line(n, row):
            return {(12 + 3 * i + x, row + y) for i in range(min(n, SEEN)) for x in (0, 1) for y in (0, 1)}
        lit |= line(self.a_line, 6)
        for k in range(TILLS):
            lit |= line(len(self.b_line[k]), 20 + 4 * k)
        return lit


def day(level, seed):
    m = Room(seed)
    m.level = level
    m.fresh()
    m.state = RUN
    longest = [0, 0]
    while m.state == RUN:
        m.minute()
        longest = [max(longest[0], m.a_line), max(longest[1], *(len(x) for x in m.b_line))]
    return m.waits(), longest, m.n


def checks():
    r = []
    r.append((all(c < 256 for c in CHANCE), f"busy {LEVELS}: a shopper comes in a minute {CHANCE} times in 256, "
              f"at {MEAN} minutes a shopper: {', '.join(f'{c * MEAN / TILLS / 2.56:.1f}%' for c in CHANCE)} busy"))
    means, b_most = [], 0
    for lv in range(len(LEVELS)):
        res = [day(lv, s) for s in range(1, 201)]
        a = sum(w[0] for w, _, _ in res) / len(res) / 10
        b = sum(w[1] for w, _, _ in res) / len(res) / 10
        wins = sum(w[0] < w[1] for w, _, _ in res)
        means.append(a)
        full = max(lg[0] for _, lg, _ in res)
        b_most = max(b_most, max(lg[1] for _, lg, _ in res))
        r.append((a < b, f"{LEVELS[lv]}% busy, 200 days of {DAY} minutes: one line waits {a:.1f} minutes on average, "
                  f"four lines {b:.1f}; one line wins {wins} days of 200; its longest line {full}"))
    r.append((b_most < ROOM, f"shop B's lines are never full: the longest is {b_most}, and a line holds {ROOM}"))
    r.append((means[2] > 2.5 * means[0], f"95% busy waits {means[2] / means[0]:.1f} times as long as 80%, not a little longer"))
    return r


if __name__ == "__main__":
    m = Room(seed=0x1234)
    m.state = RUN
    for _ in range(600):
        m.minute()
    print("\n".join(m.lines()))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
