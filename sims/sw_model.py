#!/usr/bin/env python3
"""Shortest way home: the answer key for the room in src/rooms/sw.inc.

    python3 sims/sw_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_sw.py marks the cartridge against. It is not the game.

A town of 24 places, six across and four down, at uneven spacings, with
roads between neighbours, across and down; some roads are missing. A road
is as long as it is drawn, in dots. Dijkstra's algorithm finds the
shortest way from home, the top left place, to every other: it settles the
nearest place not yet settled, then looks along that place's roads and
notes any place it now reaches by a shorter way. The first time a place is
settled, the way to it is the shortest. To settle a far place it settles
nearly everything closer first.

This is one trip, home to one place. It is not the travelling salesman
of Hands-on AI Lab, which looks for the shortest tour of every place.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr_model import Dice           # noqa: E402  Sorting race's dice, byte for byte as the 6507 rolls them

ACROSS, DOWN = 6, 4
N = ACROSS * DOWN
HOME = 0
START_DEST = N - 1                  # the far corner
X0, Y0 = 2, 2                       # the top left place
X_STEP, X_MORE = 11, 7              # columns 11 to 18 dots apart: the roll's low three bits
Y_STEP, Y_MORE = 11, 3              # rows 11 to 14 apart: the low two bits
PERIOD = 15                         # frames between places settled
FAR = 255                           # not reached yet
LEFT, UP = 1, 2                     # a place's roads: to its left neighbour, to the one above
FROM_LEFT, FROM_RIGHT, FROM_UP, FROM_DOWN = 1, 2, 3, 4   # the way a place was reached, in bits 2-4
REACHED, SETTLED = 0x40, 0x80
READY, RUN, PAUSED, DONE = 1, 2, 3, 4   # the room's states. 0 is its help page
ROWS = (50, 57, 64, 72)             # the distance, the places looked at, status, knob
STATUS = {READY: "FIRE: GO  STICK: WHERE", RUN: "SPREADING, NEAREST FIRST",
          PAUSED: "PAUSED.   FIRE: GO ON", DONE: "SHORTEST. FIRE: NEW TOWN"}


def col(p):
    return p % ACROSS


def row(p):
    return p // ACROSS


class Room:
    def __init__(self, seed=1):
        self.dice = Dice(seed)
        self.dest = START_DEST
        self.town()

    # ------------------------------------------------------------ the town
    def town(self):
        """A new town from the dice, and nothing settled."""
        d = self.dice
        self.x = [X0]
        for _ in range(ACROSS - 1):
            self.x.append(self.x[-1] + X_STEP + (d.roll() & X_MORE))
        self.y = [Y0]
        for _ in range(DOWN - 1):
            self.y.append(self.y[-1] + Y_STEP + (d.roll() & Y_MORE))
        self.f = [0] * N
        for p in range(1, N):
            if row(p) == 0:
                self.f[p] = LEFT
            elif col(p) == 0:
                self.f[p] = UP
            else:                   # one or both of its roads back toward home: never cut off
                self.f[p] = (LEFT, UP, LEFT | UP, LEFT | UP)[d.roll() & 3]
        self.d = [FAR] * N
        self.d[HOME] = 0
        self.f[HOME] |= REACHED
        self.done = 0               # places settled
        self.last = None            # the last place settled
        self.state = READY

    def roads(self):
        return sum(bin(f & 3).count("1") for f in self.f)

    def neighbours(self, p):
        """(the place, the road's length, the way it is reached from p), left, right, up, down."""
        i, j = col(p), row(p)
        out = []
        if i > 0 and self.f[p] & LEFT:
            out.append((p - 1, self.x[i] - self.x[i - 1], FROM_RIGHT))
        if i < ACROSS - 1 and self.f[p + 1] & LEFT:
            out.append((p + 1, self.x[i + 1] - self.x[i], FROM_LEFT))
        if j > 0 and self.f[p] & UP:
            out.append((p - ACROSS, self.y[j] - self.y[j - 1], FROM_DOWN))
        if j < DOWN - 1 and self.f[p + ACROSS] & UP:
            out.append((p + ACROSS, self.y[j + 1] - self.y[j], FROM_UP))
        return out

    # ------------------------------------------------------------ the controls
    def press(self, stick="", fire=False, reset=False):
        """New pushes, at the start of a frame."""
        if reset:
            self.town()
        elif fire:
            if self.state == DONE:
                self.town()
            elif self.state == RUN:
                self.state = PAUSED
            else:
                self.state = RUN
        elif stick and self.state == READY:
            i, j = col(self.dest), row(self.dest)
            if "L" in stick:
                i -= 1
            elif "R" in stick:
                i += 1
            elif "U" in stick:
                j -= 1
            elif "D" in stick:
                j += 1
            p = j * ACROSS + i
            if 0 <= i < ACROSS and 0 <= j < DOWN and p != HOME:
                self.dest = p

    # ------------------------------------------------------------ Dijkstra
    def settle(self):
        """The nearest place reached and not settled: settled, and its roads looked along."""
        best = None
        for p in range(N):          # ties: the first
            if self.f[p] & (REACHED | SETTLED) == REACHED and (best is None or self.d[p] < self.d[best]):
                best = p
        u = best
        self.f[u] |= SETTLED
        self.done += 1
        self.last = u
        for q, length, way in self.neighbours(u):
            nd = self.d[u] + length
            if not self.f[q] & REACHED:
                self.f[q] = (self.f[q] & 3) | REACHED | way << 2
                self.d[q] = nd
            elif not self.f[q] & SETTLED and nd < self.d[q]:
                self.f[q] = (self.f[q] & 3) | REACHED | way << 2
                self.d[q] = nd
        if u == self.dest:
            self.state = DONE

    def advance(self, done):
        """The cartridge settles on its own clock: move on to its count."""
        while self.done < done:
            assert self.state == RUN, "a place settled while not spreading"
            self.settle()

    def route(self):
        """The places from the destination back home."""
        p, out = self.dest, [self.dest]
        while p != HOME:
            way = self.f[p] >> 2 & 7
            p = {FROM_LEFT: p - 1, FROM_RIGHT: p + 1, FROM_UP: p - ACROSS, FROM_DOWN: p + ACROSS}[way]
            out.append(p)
        return out

    # ------------------------------------------------------------ what is shown
    def lines(self):
        if self.state == DONE:
            a = f"HOME TO HERE: {self.d[self.dest]:>3} DOTS"
        elif self.done:
            a = f"NEAREST NOW: {self.d[self.last]:>3} DOTS"
        else:
            a = ""
        b = f"LOOKED AT {self.done:>2} OF {N}"
        knob = f"{self.roads():>3} ROADS".ljust(12) + f"{N} PLACES"
        out = [x.ljust(24) for x in (a, b, STATUS[self.state], knob)]
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self):
        """The dots: roads as lines, a place as a dot; reached, a 3 by 3 with
        its middle row the road's; settled, a 5 by 5 box round it as well;
        the shortest way, once found, a second line beside the roads."""
        lit = set()
        for p in range(N):
            i, j = col(p), row(p)
            x, y = self.x[i], self.y[j]
            lit.add((x, y))
            if self.f[p] & LEFT and i > 0:
                lit |= {(a, y) for a in range(self.x[i - 1], x + 1)}
            if self.f[p] & UP and j > 0:
                lit |= {(x, b) for b in range(self.y[j - 1], y + 1)}
            if self.f[p] & REACHED:
                lit |= {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 1)}
            if self.f[p] & SETTLED:
                lit |= {(x + a, y + b) for a in range(-2, 3) for b in (-2, 2)}
                lit |= {(x + a, y + b) for a in (-2, 2) for b in range(-2, 3)}
        if self.state == DONE:
            r = self.route()
            for p, q in zip(r, r[1:]):
                (x1, y1), (x2, y2) = sorted(((self.x[col(p)], self.y[row(p)]), (self.x[col(q)], self.y[row(q)])))
                if y1 == y2:
                    lit |= {(a, y1 + 1) for a in range(x1, x2 + 1)}
                else:
                    lit |= {(x1 + 1, b) for b in range(y1, y2 + 1)}
        return lit


def shortest(m):
    """Every place's shortest distance by Bellman-Ford: every road, again and again."""
    d = [FAR * 10] * N
    d[HOME] = 0
    for _ in range(N):
        for p in range(N):
            for q, length, _ in m.neighbours(p):
                d[q] = min(d[q], d[p] + length)
    return d


def checks():
    r = []
    ok, looked, far = True, [], []
    m = Room(seed=0x1977)
    for _ in range(1000):
        m.town()
        m.dest = START_DEST
        m.state = RUN
        settled_at = {}
        while m.state == RUN:
            m.settle()
            settled_at[m.last] = m.d[m.last]
        looked.append(m.done)
        far.append(m.d[START_DEST])
        # finish the spread, then every distance against Bellman-Ford's, and
        # every place's distance fixed the moment it was settled
        while m.done < N:
            m.settle()
            settled_at[m.last] = m.d[m.last]
        if m.d != shortest(m) or any(settled_at[p] != m.d[p] for p in range(N)) or max(m.d) > 200:
            ok = False
            break
    r.append((ok, "1,000 towns: every place reached, and Dijkstra's distances are Bellman-Ford's; "
              "a place's distance never changes once it is settled; none is over 200 dots"))
    mid = 2 * ACROSS + 3                     # the fourth place of the third row
    m2 = Room(seed=0x2600)
    mids = []
    for _ in range(1000):
        m2.town()
        m2.dest = mid
        m2.state = RUN
        while m2.state == RUN:
            m2.settle()
        mids.append(m2.done)
    r.append((True, f"to the far corner: all 24 places looked at, every time, the way {sum(far) / len(far):.0f} dots long on average; "
              f"to the fourth place of the third row: {sum(mids) / len(mids):.1f} looked at on average"))
    r.append((min(looked) == N and sum(mids) / len(mids) > 12, "a far place needs nearly everything closer settled first"))
    return r


if __name__ == "__main__":
    m = Room(seed=0x1234)
    m.state = RUN
    while m.state == RUN:
        m.settle()
    print("\n".join(m.lines()), "x", m.x, "y", m.y, "route", m.route())
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
