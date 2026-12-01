#!/usr/bin/env python3
"""Cheapest roads: the answer key for the room in src/rooms/rd.inc.

    python3 sims/rd_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_rd.py marks the cartridge against. It is not the game.

A few villages, and the council will pay for roads so that every village
can reach every other, as little road as possible. Kruskal's rule: take
the shortest road not yet looked at; build it, unless the villages it joins
are already joined some other way, when it would only make a loop. Stop
when every village is joined. It always takes one road fewer than there are
villages, and it is the least road any network can be: a greedy rule that,
unlike Pack the bag's, never loses.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr_model import Dice           # noqa: E402  Sorting race's dice, byte for byte as the 6507 rolls them

VILLAGES = (5, 6, 7, 8)             # up and down choose
START_N = 3                         # 8
X0, XR = 3, 89                      # a village's column: X0 + 0-89
Y0, YR = 3, 51                      # and row: Y0 + 0-51
APART = 6                           # villages are at least this far apart, across or down
FIRST_SEED = 0x0B1D                 # RESET's villages
STEP = 30                           # frames a road
ROWS = (58, 64, 72)                 # the count, status, knob
READY, RUN, PAUSED, DONE = 1, 2, 3, 4   # the room's states. 0 is its help page
LINES = {
    "count":  "ROADS   OF    LENGTH    ",
    "ready":  "FIRE: BUILD ROADS       ",
    "run":    "SHORTEST ROAD FIRST     ",
    "loop":   "SHORTEST LEFT: A LOOP   ",
    "paused": "PAUSED. FIRE: GO ON     ",
    "done":   "JOINED:   ROADS, NO LOOP",
    "knob":   "VILLAGES                ",
}


def upto(dice, i):
    """A number from 0 to i, every one as likely: roll, keep the bits that
    reach i, and roll again until it fits."""
    mask = (1 << i.bit_length()) - 1
    while True:
        r = dice.roll() & mask
        if r <= i:
            return r


def deal(dice):
    """Eight villages, each re-rolled until it is APART from every one before it."""
    vs = []
    while len(vs) < VILLAGES[-1]:
        x = X0 + upto(dice, XR)
        y = Y0 + upto(dice, YR)
        if all(max(abs(x - a), abs(y - b)) >= APART for a, b in vs):
            vs.append((x, y))
    return tuple(vs)


FIRST = deal(Dice(FIRST_SEED))


def d2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def roads(vs):
    """Every road, shortest first: by squared length, then by its villages."""
    n = len(vs)
    return sorted((d2(vs[i], vs[j]), i, j) for i in range(n) for j in range(i + 1, n))


def kruskal(vs):
    """The roads looked at, in order, each built or a loop, until all are joined."""
    comp = list(range(len(vs)))
    out, built = [], 0
    for d, i, j in roads(vs):
        if built == len(vs) - 1:
            break
        if comp[i] != comp[j]:
            old, new = comp[j], comp[i]
            comp = [new if c == old else c for c in comp]
            built += 1
            out.append((i, j, True))
        else:
            out.append((i, j, False))
    return out


def length(vs, i, j):
    """A road's length in dots, rounded down: the cartridge's square root."""
    return math.isqrt(d2(vs[i], vs[j]))


def line(a, b):
    """The dots of a road from village a to b, in order: a step along the
    longer way each dot, and along the shorter when twice what has built up
    reaches the longer."""
    (x, y), (x1, y1) = a, b
    adx, ady = abs(x1 - x), abs(y1 - y)
    sx, sy = (1 if x1 > x else -1), (1 if y1 > y else -1)
    major, minor = max(adx, ady), min(adx, ady)
    across = adx >= ady
    pts, err = [(x, y)], 0
    for _ in range(major):
        if across:
            x += sx
        else:
            y += sy
        err += minor
        if 2 * err >= major:
            if across:
                y += sy
            else:
                x += sx
            err -= major
        pts.append((x, y))
    assert (x, y) == (x1, y1)
    return pts


def box(v):
    x, y = v
    return {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy}


class Room:
    def __init__(self, seed=1):
        self.dice = Dice(seed)
        self.n = START_N
        self.first()

    def first(self):
        self.all = FIRST
        self.state = READY

    @property
    def vs(self):
        return self.all[:VILLAGES[self.n]]

    def press(self, stick="", fire=False, reset=False):
        if reset:
            self.first()
        elif fire:
            if self.state in (READY, PAUSED):
                self.state = RUN
            elif self.state == RUN:
                self.state = PAUSED
            else:                               # done: new villages, and go
                self.all = deal(self.dice)
                self.state = RUN
        elif ("U" in stick or "D" in stick) and self.state in (READY, DONE):
            n = self.n + (1 if "U" in stick else -1)
            if 0 <= n < len(VILLAGES):
                self.n = n
                self.all = deal(self.dice)
                self.state = READY

    def finish(self):
        assert self.state == RUN
        self.state = DONE

    def lines(self, k):
        """The three lines after k roads looked at."""
        L, vs = LINES, self.vs
        looked = kruskal(vs)[:k]
        built = sum(b for _, _, b in looked)
        total = sum(length(vs, i, j) for i, j, b in looked if b)
        count = L["count"][:6] + str(built) + L["count"][7:11] + str(len(vs) - 1) + L["count"][12:21] + f"{total:>3}"
        if self.state == DONE:
            status = L["done"][:8] + str(built) + L["done"][9:]
        elif self.state == RUN:
            status = L["loop"] if looked and not looked[-1][2] else L["run"]
        else:
            status = L[{READY: "ready", PAUSED: "paused"}[self.state]]
        knob = L["knob"][:9] + str(len(vs)) + L["knob"][10:]
        out = [count, status, knob]
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self, k):
        """The villages, each road built so far, solid, and each loop skipped, every other dot."""
        vs = self.vs
        lit = set()
        for v in vs:
            lit |= box(v)
        for i, j, b in kruskal(vs)[:k]:
            pts = line(vs[i], vs[j])
            lit |= set(pts if b else pts[::2])
        return lit


def every_tree(n):
    """Every network of n villages with n - 1 roads and no loop, by Pruefer's sequences."""
    import itertools
    for seq in itertools.product(range(n), repeat=n - 2):
        degree = [1] * n
        for s in seq:
            degree[s] += 1
        edges = []
        for s in seq:
            leaf = min(v for v in range(n) if degree[v] == 1)
            edges.append((leaf, s))
            degree[leaf] -= 1
            degree[s] -= 1
        u, w = [v for v in range(n) if degree[v] == 1]
        edges.append((u, w))
        yield edges


def checks():
    r = []
    # the cheapest network of all, by trying every one, on small sets
    d = Dice(0x1977)
    fine = True
    for t in range(40):
        vs = deal(d)[:VILLAGES[t % 3]]
        n = len(vs)
        k = kruskal(vs)
        mine = sum(d2(vs[i], vs[j]) ** 0.5 for i, j, b in k if b)
        best = min(sum(d2(vs[a], vs[b]) ** 0.5 for a, b in tree) for tree in every_tree(n))
        fine &= abs(mine - best) < 1e-9 and sum(b for _, _, b in k) == n - 1
    r.append((fine, "on 40 sets of 5 to 7 villages, against every network with no loop (by Pruefer's sequences): "
              "shortest first, skipping loops, is the least road, and has one road fewer than villages"))
    # the line reaches its end, every way round
    ok = all(line((a, b), (c, e))[-1] == (c, e) and len(line((a, b), (c, e))) == max(abs(c - a), abs(e - b)) + 1
             for a in (3, 50, 92) for b in (3, 30, 54) for c in (3, 47, 92) for e in (3, 21, 54) if (a, b) != (c, e))
    r.append((ok, "a road's dots run from one village to the other, one a step along the longer way"))
    vs = FIRST
    k = kruskal(vs)
    r.append((sum(b for _, _, b in k) == 7, f"RESET's eight villages {vs}: {len(k)} roads looked at, "
              f"{sum(not b for _, _, b in k)} loops skipped, length {sum(length(vs, i, j) for i, j, b in k if b)} dots"))
    for n in VILLAGES:
        d = Dice(0x2600)
        looked = skipped = 0
        for _ in range(500):
            k = kruskal(deal(d)[:n])
            looked += len(k)
            skipped += sum(not b for _, _, b in k)
        r.append((True, f"{n} villages, 500 sets: {looked / 500:.1f} roads looked at of {n * (n - 1) // 2}, "
                  f"{skipped / 500:.1f} of them loops"))
    return r


if __name__ == "__main__":
    m = Room()
    m.state = DONE
    print("\n".join(m.lines(len(kruskal(m.vs)))))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
