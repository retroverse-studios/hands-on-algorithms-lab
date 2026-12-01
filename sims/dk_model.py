#!/usr/bin/env python3
"""The desk: the answer key for the room in src/rooms/dk.inc.

    python3 sims/dk_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_dk.py marks the cartridge against. It is not the game.

A reader asks for books, one at a time, from a shelf of twelve. A desk
holds a few. A book on the desk is a moment's work; any other is a trip to
the shelf, and if the desk is full, a book on it goes back to make room.
Which? Three desks answer three ways: the book that came first (oldest
out), the book used longest ago (least recent), and the book that will be
wanted furthest in the future, which only a desk that knows the future can
do and is the best possible. Least recent, which only looks back, comes
close to the future, once the desk holds what the reader is working on.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr_model import Dice           # noqa: E402  Sorting race's dice, byte for byte as the 6507 rolls them

BOOKS = 12                          # A to L
N = 40                              # books asked for in a reading
TOPIC = 3                           # the books the reader is working on
SHIFT = 10                          # every 10 asks, one of them changes
DESKS = (2, 3, 4)                   # books a desk holds: up and down choose
START_D = 1                         # 3
STEP = 12                           # frames an ask
WAYS = ("OLDEST OUT", "LEAST RECENT", "THE FUTURE")
EMPTY = 0xFF
ROWS = (0, 8, 16, 32, 48, 22, 38, 54, 64, 72)   # asked, coming, three names, three desks, status, knob
BAR_TOP = (28, 44, 60)              # each desk's trips: 2 dots a trip, 2 rows
READY, RUN, PAUSED, DONE = 1, 2, 3, 4   # the room's states. 0 is its help page
LINES = {
    "ready":  "FIRE: START READING     ",
    "run":    "READING. FIRE: PAUSE    ",
    "paused": "PAUSED. FIRE: GO ON     ",
    "same":   "RECENT AS GOOD AS FUTURE",
    "near":   "RECENT NEARLY AS GOOD   ",
    "beats":  "FUTURE BEATS RECENT     ",
    "knob":   "DESK HOLDS   BOOKS      ",
}
FIRST_SEED = 420                    # RESET's reading: chosen so each desk size tells its story


def letter(b):
    return chr(ord("A") + b)


def deal(dice):
    """A reading: the reader works on three books, mostly, and now and then
    asks for any; every SHIFT asks one of the three changes."""
    topic = [dice.upto(BOOKS - 1) for _ in range(TOPIC)]
    out = []
    for i in range(N):
        if i and i % SHIFT == 0:
            k = dice.upto(TOPIC - 1)        # which of the three, then the new book: the cartridge's order
            topic[k] = dice.upto(BOOKS - 1)
        if dice.roll() & 7:
            out.append(topic[dice.upto(TOPIC - 1)])
        else:
            out.append(dice.upto(BOOKS - 1))
    return tuple(out)


FIRST = deal(Dice(FIRST_SEED))


def victim(way, desk, req, i, fifo):
    """The slot to send back, at ask i, the desk full."""
    if way == 0:
        return fifo
    if way == 1:                    # the one whose last use is longest ago
        last = [max(j for j in range(i) if req[j] == b) for b in desk]
        return last.index(min(last))
    nxt = [next((j for j in range(i + 1, len(req)) if req[j] == b), N) for b in desk]
    return nxt.index(max(nxt))      # furthest wanted; never again counts furthest, the first such


def play(req, d, upto=N):
    """Each desk after `upto` asks: (desk, trips, the slot just changed or None)."""
    out = []
    for way in range(3):
        desk, trips, fifo, new = [EMPTY] * d, 0, 0, None
        for i in range(upto):
            b = req[i]
            new = None
            if b in desk:
                continue
            trips += 1
            if EMPTY in desk:
                s = desk.index(EMPTY)
            else:
                s = victim(way, desk, req, i, fifo)
                if way == 0:
                    fifo = (fifo + 1) % d
            desk[s] = b
            new = s
        out.append((desk, trips, new))
    return out


class Room:
    def __init__(self, seed=1):
        self.dice = Dice(seed)
        self.d = START_D
        self.first()

    def first(self):
        self.req = FIRST
        self.state = READY

    def press(self, stick="", fire=False, reset=False):
        if reset:
            self.first()
        elif fire:
            if self.state in (READY, PAUSED):
                self.state = RUN
            elif self.state == RUN:
                self.state = PAUSED
            else:                               # done: a new reading, and go
                self.req = deal(self.dice)
                self.state = RUN
        elif ("U" in stick or "D" in stick) and self.state in (READY, DONE):
            d = self.d + (1 if "U" in stick else -1)
            if 0 <= d < len(DESKS):
                self.d = d                      # the same reading, again
                self.state = READY

    def finish(self):
        assert self.state == RUN
        self.state = DONE

    def lines(self, i):
        """The ten lines after i asks."""
        L = LINES
        res = play(self.req, DESKS[self.d], i)
        asked = f"ASKED {i:>2} OF {N}" + (f"  BOOK {letter(self.req[i - 1])}" if i else "")
        coming = "COMING" + "".join(" " + letter(b) for b in self.req[i:i + 8])
        out = [asked.ljust(24), coming.ljust(24)]
        out += [f"{WAYS[w]:<14}TRIPS{res[w][1]:>3}".ljust(24) for w in range(3)]
        for desk, trips, new in res:
            s = "DESK "
            for k, b in enumerate(desk):
                c = "-" if b == EMPTY else letter(b)
                s += f"[{c}]" if k == new else f" {c} "
            out.append(s.ljust(24))
        if self.state == DONE:
            gap = res[1][1] - res[2][1]
            out.append(L["same"] if gap == 0 else L["near"] if gap <= 2 else L["beats"])
        else:
            out.append(L[{READY: "ready", RUN: "run", PAUSED: "paused"}[self.state]])
        out.append(L["knob"][:11] + str(DESKS[self.d]) + L["knob"][12:])
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self, i):
        """Each desk's bar: 2 dots a trip, the second a gap."""
        lit = set()
        for w, (desk, trips, new) in enumerate(play(self.req, DESKS[self.d], i)):
            lit |= {(2 * t, y) for t in range(trips) for y in (BAR_TOP[w], BAR_TOP[w] + 1)}
        return lit


def checks():
    r = []
    # the future against every choice, exactly, on short readings
    d = Dice(0x2600)
    exact = True
    for _ in range(100):
        full = deal(d)
        req = full[:12]
        for size in DESKS:
            best = [99]

            def go(i, desk, trips):
                if trips >= best[0]:
                    return
                if i == len(req):
                    best[0] = trips
                    return
                b = req[i]
                if b in desk:
                    go(i + 1, desk, trips)
                elif len(desk) < size:
                    go(i + 1, desk + (b,), trips + 1)
                else:
                    for k in range(size):
                        go(i + 1, desk[:k] + (b,) + desk[k + 1:], trips + 1)
            go(0, (), 0)
            # the future, looking only within these 12
            desk, trips = [], 0
            for i, b in enumerate(req):
                if b in desk:
                    continue
                trips += 1
                if len(desk) < size:
                    desk.append(b)
                    continue
                nxt = [next((j for j in range(i + 1, len(req)) if req[j] == x), 99) for x in desk]
                desk[nxt.index(max(nxt))] = b
            exact &= trips == best[0]
    r.append((exact, "on 100 readings of 12, every desk size: the future's trips are the fewest any choice can make"))
    res = [play(FIRST, s) for s in DESKS]
    r.append((res[1][1][1] - res[1][2][1] <= 2 < res[1][0][1] - res[1][2][1],
              "RESET's reading, " + "; ".join(f"desk of {s}: trips " + ", ".join(f"{WAYS[w].lower()} {res[k][w][1]}" for w in range(3))
                                             for k, s in enumerate(DESKS)) + ". Letters: " + "".join(letter(b) for b in FIRST)))
    for k, s in enumerate(DESKS):
        d = Dice(0x2600)
        tot = [0, 0, 0]
        for _ in range(2000):
            res = play(deal(d), s)
            for w in range(3):
                tot[w] += res[w][1]
        r.append((tot[2] <= tot[1] <= tot[0], f"desk of {s}, 2,000 readings of {N}: trips on average, oldest out {tot[0] / 2000:.1f}, "
                  f"least recent {tot[1] / 2000:.1f}, the future {tot[2] / 2000:.1f}"))
    return r


if __name__ == "__main__":
    m = Room()
    m.state = DONE
    print("\n".join(m.lines(N)))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
