#!/usr/bin/env python3
"""Pack the bag: the answer key for the room in src/rooms/pb.inc.

    python3 sims/pb_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_pb.py marks the cartridge against. It is not the game.

Eight things, each with a weight and a value, and a bag that holds only so
many kilos. Greedy packs the best value for its weight first, then the
next, taking whatever still fits. The best bag is found by trying every
one of the 256 bags that can be made from eight things. Greedy looks
clever and often loses; and the best bag can leave out the best buy.
"""
import os, sys
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr_model import Dice           # noqa: E402  Sorting race's dice, byte for byte as the 6507 rolls them

N = 8                               # things
LIMITS = (10, 15, 20)               # what the bag holds, in kilos
START_LIMIT = 1                     # 15
FIRST = ((2, 4), (9, 5), (5, 8), (4, 6), (8, 8), (5, 7), (6, 7), (6, 6))   # (weight, value): RESET's things
MAX_W, MAX_V = 9, 8                 # a thing weighs 1-9 kilos and is worth 1-8
GAP = 15                            # frames between greedy's steps
TRIES = 8                           # bags tried a frame
SLOT = 12                           # a thing's place across: dots
THING_BASE = 15                     # things stand on this row, 2 rows a point of value
MARK_ROW = 17                       # a line under the best buy
BAG_X = 8                           # a bag's inside starts at this dot, 4 dots a kilo
BAGS = ((38, 43), (51, 56))         # greedy's bag and the best bag: top and bottom rows
ROWS = (19, 25, 32, 45, 58, 64, 72) # kilos, worth, greedy, best, the tally, status, knob
GREEDY, SEARCH, DONE = 1, 2, 3      # the room's states. 0 is its help page
LINES = {
    "greedy": "GREEDY      KG  WORTH   ",
    "best":   "BEST        KG  WORTH   ",
    "tally":  "GREEDY LOST     OF      ",
    "packing": "GREEDY: BEST BUY FIRST  ",
    "trying": "TRYING     OF 256       ",
    "leaves": "BEST LEAVES OUT BEST BUY",
    "loses":  "GREEDY LOSES. FIRE: MORE",
    "same":   "GREEDY IS BEST THIS TIME",
    "knob":   "BAG HOLDS    KG         ",
}


def put(line, at, n):
    """A number, right-aligned in three places ending at `at` + 2."""
    s = f"{n:>3}"
    return line[:at] + s + line[at + 3:]


def better(a, b):
    """Thing a is the better buy than thing b: more value for its weight."""
    (wa, va), (wb, vb) = a, b
    return va * wb > vb * wa


def order(things):
    """Best buy first, by insertion: a thing moves ahead only of a worse buy."""
    o = list(range(len(things)))
    for i in range(1, len(o)):
        j = i
        while j > 0 and better(things[o[j]], things[o[j - 1]]):
            o[j], o[j - 1] = o[j - 1], o[j]
            j -= 1
    return o


def greedy(things, limit):
    """The things greedy takes, in the order it takes them."""
    took, w = [], 0
    for k in order(things):
        if w + things[k][0] <= limit:
            took.append(k)
            w += things[k][0]
    return took


def weigh(things, mask):
    w = sum(things[k][0] for k in range(N) if mask >> k & 1)
    v = sum(things[k][1] for k in range(N) if mask >> k & 1)
    return w, v


def best(things, limit, upto=256):
    """The best of bags 0 to upto - 1 (a bit a thing): the first with the most value that fits."""
    bm, bw, bv = 0, 0, 0
    for m in range(upto):
        w, v = weigh(things, m)
        if w <= limit and v > bv:
            bm, bw, bv = m, w, v
    return bm, bw, bv


def deal(dice):
    return tuple((dice.upto(MAX_W - 1) + 1, dice.upto(MAX_V - 1) + 1) for _ in range(N))


class Room:
    def __init__(self, seed=1):
        self.dice = Dice(seed)
        self.limit = START_LIMIT
        self.things = FIRST
        self.lost = self.packed = 0
        self.start()

    def start(self):
        """Pack these things: greedy, then every bag."""
        self.state = GREEDY

    def press(self, stick="", fire=False, reset=False):
        if reset:
            self.things = FIRST
            self.lost = self.packed = 0
            self.start()
        elif fire:
            if self.state == DONE:
                self.things = deal(self.dice)
                self.start()
        elif "U" in stick or "D" in stick:
            limit = self.limit + (1 if "U" in stick else -1)
            if 0 <= limit < len(LIMITS):
                self.limit = limit
                self.lost = self.packed = 0
                self.start()

    @property
    def cap(self):
        return LIMITS[self.limit]

    def result(self):
        g = greedy(self.things, self.cap)
        gw = sum(self.things[k][0] for k in g)
        gv = sum(self.things[k][1] for k in g)
        bm, bw, bv = best(self.things, self.cap)
        return g, gw, gv, bm, bw, bv

    def finish(self):
        """The cartridge has tried every bag: counted."""
        assert self.state != DONE
        self.state = DONE
        _, _, gv, _, _, bv = self.result()
        if self.packed < 255:
            self.packed += 1
            self.lost += gv < bv

    def lines(self):
        """Once packed: the six lines."""
        g, gw, gv, bm, bw, bv = self.result()
        L = LINES
        kilos = "".join(f" {w} " for w, v in self.things)
        worth = "".join(f" {v} " for w, v in self.things)
        if gv < bv:
            status = L["leaves"] if not bm >> order(self.things)[0] & 1 else L["loses"]
        else:
            status = L["same"]
        out = [kilos, worth, put(put(L["greedy"], 8, gw), 21, gv), put(put(L["best"], 8, bw), 21, bv),
               put(put(L["tally"], 12, self.lost), 19, self.packed), status, put(L["knob"], 9, self.cap)]
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self):
        """Once packed: the dots of the things, the mark, the bags and what is in them."""
        lit = set()
        for k, (w, v) in enumerate(self.things):
            lit |= {(SLOT * k + 1 + x, THING_BASE - y) for x in range(w) for y in range(2 * v)}
        w0 = self.things[order(self.things)[0]][0]
        k0 = order(self.things)[0]
        lit |= {(SLOT * k0 + 1 + x, MARK_ROW) for x in range(w0)}
        right = BAG_X + 4 * self.cap
        g, _, _, bm, _, _ = self.result()
        for (top, bottom), took in zip(BAGS, (g, [k for k in range(N) if bm >> k & 1])):
            lit |= {(x, y) for x in range(BAG_X - 1, right + 1) for y in (top, bottom)}
            lit |= {(x, y) for x in (BAG_X - 1, right) for y in range(top, bottom + 1)}
            u = 0
            for k in took:
                w = self.things[k][0]
                lit |= {(BAG_X + 4 * u + x, y) for x in range(4 * w - 1) for y in range(top + 1, bottom)}
                u += w
        return lit


def checks():
    r = []
    o = order(FIRST)
    ok = True
    notes = []
    for i, cap in enumerate(LIMITS):
        g = greedy(FIRST, cap)
        gv = sum(FIRST[k][1] for k in g)
        bm, bw, bv = best(FIRST, cap)
        notes.append(f"{cap} kg: greedy {gv}, best {bv}" + (", leaving out the best buy" if not bm >> o[0] & 1 else ""))
        ok &= gv < bv
    r.append((ok and not best(FIRST, 15)[0] >> o[0] & 1, "RESET's things, greedy loses at every size: " + "; ".join(notes)))
    # brute force against a plain dynamic programme, on many random sets
    d = Dice(0x1977)
    fine = True
    for _ in range(300):
        t = deal(d)
        for cap in LIMITS:
            dp = [0] * (cap + 1)
            for w, v in t:
                for c in range(cap, w - 1, -1):
                    dp[c] = max(dp[c], dp[c - w] + v)
            fine &= best(t, cap)[2] == dp[cap]
            fine &= all(t[order(t)[i]][1] * t[order(t)[i + 1]][0] >= t[order(t)[i + 1]][1] * t[order(t)[i]][0] for i in range(N - 1))
    r.append((fine, "on 300 random sets: trying all 256 bags finds the dynamic programme's best, and the order is best buy first"))
    # how often greedy loses, as the room deals
    for cap in LIMITS:
        d = Dice(0x2600)
        lost = out = 0
        for _ in range(2000):
            t = deal(d)
            g = greedy(t, cap)
            gv = sum(t[k][1] for k in g)
            bm, bw, bv = best(t, cap)
            lost += gv < bv
            out += gv < bv and not bm >> order(t)[0] & 1
        r.append((True, f"{cap} kg: greedy loses {lost / 20:.0f}% of 2,000 deals; the best leaves out the best buy in {out / 20:.0f}%"))
    return r


if __name__ == "__main__":
    m = Room()
    m.finish()
    print("\n".join(m.lines()))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
