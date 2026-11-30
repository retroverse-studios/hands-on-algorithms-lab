#!/usr/bin/env python3
"""Sorting race: the answer key for the room in src/rooms/sr.inc.

    python3 sims/sr_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_sr.py marks the cartridge against. It is not the game.

Three shelves of fifteen bars, the same order on each. Bubble sort,
insertion sort and quicksort each sort one, all at the same pace: one
comparison of two bars each a tick. Whoever has made the fewest
comparisons when its shelf is in order finishes first. The kind of shelf
decides who that is.
"""
import random, sys

N = 15                              # bars on a shelf, worth 1 to 15
SORTS = ("BUBBLE", "INSERTION", "QUICK")
KINDS = ("SHUFFLED", "NEARLY SORTED", "BACKWARDS")
NEARLY_SWAPS = 2                    # a nearly sorted shelf: in order, then two pairs of neighbours swapped
TICK = 8                            # frames between comparisons
BAR_DY = 3                          # rows of bar for each point of worth
BAR_W = 2                           # dots across a bar; they stand side by side
SHELF_X = 32                        # dots from one shelf to the next
BASE_Y = 63                         # the row the bars stand on
MASK = (0, 1, 3, 3, 7, 7, 7, 7, 15, 15, 15, 15, 15, 15, 15)   # the dice for a number 0 to i

READY, RUN, PAUSED, DONE = 1, 2, 3, 4  # the room's states. 0 is its help page
ROWS = (0, 8, 64, 72)               # the picture rows of its four lines of text
NAMES = "BUBBLE  INSERT  QUICK   "
PLACE = ("    ", "1ST ", "2ND ", "3RD ")
STATUS = {READY: "FIRE: GO  UP/DOWN: SHELF",
          RUN: "RACING.  FIRE: PAUSE    ",
          PAUSED: "PAUSED.  FIRE: GO ON    "}
WINS = ("BUBBLE SORT WINS        ", "INSERTION SORT WINS     ", "QUICKSORT WINS          ")
TIE2 = "A TIE FOR FIRST PLACE   "
TIE3 = "A THREE-WAY TIE         "
KNOB = tuple(("SHELF: " + k).ljust(24) for k in KINDS)


# ---------------------------------------------------------------- the dice
class Dice:
    """John Metcalf's 16-bit xorshift (7, 9, 8), as the 6507 does it: each roll
    is the new high byte. Written byte by byte as the cartridge's code is."""

    def __init__(self, seed):
        self.lo, self.hi = seed & 0xFF, seed >> 8

    def roll(self):
        lo, hi = self.lo, self.hi
        a = lo >> 1 | (hi & 1) << 7      # lda hi / lsr / lda lo / ror
        c = lo & 1
        a ^= hi                          # eor hi
        hi = a                           # sta hi
        a, c = a >> 1 | c << 7, a & 1    # ror
        a ^= lo                          # eor lo
        lo = a                           # sta lo
        a ^= hi                          # eor hi
        hi = a                           # sta hi
        self.lo, self.hi = lo, hi
        return hi

    def upto(self, i):
        """A number from 0 to i, every one as likely: roll until one fits."""
        while True:
            r = self.roll() & MASK[i]
            if r <= i:
                return r

    @property
    def seed(self):
        return self.hi << 8 | self.lo


def xorshift(x):
    x ^= (x << 7) & 0xFFFF
    x ^= x >> 9
    x ^= (x << 8) & 0xFFFF
    return x


def entry_seed(frame):
    """The dice's seed, from the kit's frame count on the frame fire leaves the help page."""
    return (0xAC ^ frame) << 8 | (0xE1 ^ frame)


def deal(kind, dice):
    """A shelf of the kind asked for. Shuffled is Fisher-Yates, from the top down."""
    a = list(range(1, N + 1))
    if kind == 0:
        for i in range(N - 1, 0, -1):
            j = dice.upto(i)
            a[i], a[j] = a[j], a[i]
    elif kind == 1:
        last = None
        for _ in range(NEARLY_SWAPS):
            p = dice.upto(N - 2)
            while p == last:            # the same pair twice would put it back
                p = dice.upto(N - 2)
            a[p], a[p + 1] = a[p + 1], a[p]
            last = p
    else:
        a.reverse()
    return a


# ---------------------------------------------------------------- the sorts
# Each is a machine that makes one comparison a step and does what follows
# from it. done is set by the step that finds the shelf in order.
class Bubble:
    """Pass along the shelf swapping neighbours out of order. Each pass leaves
    the biggest left at the end, so the next stops one sooner; a pass with no
    swap means the shelf is in order."""

    def __init__(self, a):
        self.a, self.i, self.end, self.swapped, self.done, self.count = a, 0, N - 1, False, False, 0

    def step(self):
        a, i = self.a, self.i
        self.count += 1
        if a[i + 1] < a[i]:
            a[i], a[i + 1] = a[i + 1], a[i]
            self.swapped = True
        self.i += 1
        if self.i == self.end:
            self.end -= 1
            if not self.swapped or self.end == 0:
                self.done = True
            self.i, self.swapped = 0, False

    def state(self):
        return (self.i, self.end, self.swapped)


class Insertion:
    """Take each bar in turn and swap it leftwards past every bigger bar."""

    def __init__(self, a):
        self.a, self.i, self.j, self.done, self.count = a, 1, 1, False, 0

    def step(self):
        a, j = self.a, self.j
        self.count += 1
        if a[j] < a[j - 1]:
            a[j], a[j - 1] = a[j - 1], a[j]
            self.j -= 1
            if self.j:
                return
        self.i += 1
        self.j = self.i
        if self.i == N:
            self.done = True

    def state(self):
        return (self.i, self.j)


class Quick:
    """The plain quicksort: the first bar of a stretch is the pivot. Each bar
    after it is compared with it, and those smaller are swapped to the front
    (Lomuto's way); then the pivot goes between the two piles, where it
    stays. The smaller pile is done next and the bigger kept for later, so
    no more than three stretches ever wait."""

    def __init__(self, a):
        self.a, self.stack, self.done, self.count = a, [], False, 0
        self.lo, self.hi, self.k, self.m = 0, N - 1, 1, 0
        self.deepest = 0

    def step(self):
        a = self.a
        self.count += 1
        if a[self.k] < a[self.lo]:
            self.m += 1
            a[self.m], a[self.k] = a[self.k], a[self.m]
        self.k += 1
        if self.k <= self.hi:
            return
        lo, hi, m = self.lo, self.hi, self.m
        a[lo], a[m] = a[m], a[lo]
        left, right = (lo, m - 1), (m + 1, hi)
        big = lambda r: r[1] - r[0] >= 1
        if big(left) and big(right):
            small, large = (left, right) if m - lo <= hi - m else (right, left)
            self.stack.append(large)
            nxt = small
        elif big(left):
            nxt = left
        elif big(right):
            nxt = right
        elif self.stack:
            nxt = self.stack.pop()
        else:
            self.done = True
            return
        self.deepest = max(self.deepest, len(self.stack))
        self.lo, self.hi = nxt
        self.k, self.m = self.lo + 1, self.lo

    def state(self):
        return (self.lo, self.hi, self.k, self.m, tuple(self.stack))


def race(shelf):
    """Run the three to the end. Their counts, and their places."""
    sorts = [S(list(shelf)) for S in (Bubble, Insertion, Quick)]
    place = [0, 0, 0]
    while not all(place):
        before = sum(1 for p in place if p)
        for n, s in enumerate(sorts):
            if not s.done:
                s.step()
                if s.done:
                    place[n] = before + 1
    assert all(s.a == sorted(shelf) for s in sorts)
    return [s.count for s in sorts], place, sorts


# ---------------------------------------------------------------- the room
class Room:
    """The room from its help page on, a frame at a time."""

    def __init__(self, frame):
        self.dice = Dice(entry_seed(frame))
        self.kind = 0
        self.fresh()

    def fresh(self):
        """A new shelf of this kind, and nobody started."""
        self.shelf = deal(self.kind, self.dice)
        self.sorts = [S(list(self.shelf)) for S in (Bubble, Insertion, Quick)]
        self.place = [0, 0, 0]
        self.state = READY
        self.tck = TICK

    def frame(self, stick="", fire=False, reset=False):
        """One frame. stick, fire and reset: new pushes this frame."""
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
            self.kind = (self.kind + (-1 if "U" in stick else 1)) % len(KINDS)
            self.fresh()
        if self.state == RUN:
            self.tck -= 1
            if self.tck == 0:
                self.tck = TICK
                self.tick()

    def tick(self):
        before = sum(1 for p in self.place if p)
        for n, s in enumerate(self.sorts):
            if not s.done:
                s.step()
                if s.done:
                    self.place[n] = before + 1
        if all(self.place):
            self.state = DONE

    def counts(self):
        return [s.count for s in self.sorts]

    def status(self):
        if self.state != DONE:
            return STATUS[self.state]
        first = [n for n in range(3) if self.place[n] == 1]
        return WINS[first[0]] if len(first) == 1 else TIE2 if len(first) == 2 else TIE3

    def lines(self):
        cnt = "".join(f"{c:<4}{PLACE[p]}" for c, p in zip(self.counts(), self.place))
        out = [NAMES, cnt, self.status(), KNOB[self.kind]]
        assert all(len(x) == 24 for x in out), out
        return out

    def bars(self):
        """The dots of the three shelves."""
        lit = set()
        for s, srt in enumerate(self.sorts):
            for j, v in enumerate(srt.a):
                x = SHELF_X * s + BAR_W * j
                lit |= {(x + dx, BASE_Y - dy) for dx in range(BAR_W) for dy in range(BAR_DY * v)}
        return lit


# ---------------------------------------------------------------- the checks
def checks():
    r = []
    d = Dice(1)
    x, ok = 1, True
    for _ in range(70000):
        d.roll()
        x = xorshift(x)
        ok &= d.seed == x
    seen, x = set(), 1
    while x not in seen:
        seen.add(x)
        x = xorshift(x)
    r.append((ok and len(seen) == 65535, f"the dice are the xorshift (7, 9, 8), byte by byte, and go round all {len(seen)} seeds"))
    r.append((all(entry_seed(f) for f in range(256)), "no frame gives the seed 0, which would stick"))

    # every seed: how many rolls one bar of a shuffle takes at most, for the
    # time a unit of the deal needs, and the most a nearly sorted shelf takes
    most, one, near = 0, 0, 0
    for s in range(1, 65536):
        d = Dice(s)
        n = 0
        for i in range(N - 1, 0, -1):
            k = 0
            while True:
                k += 1
                v = d.roll() & MASK[i]
                if v <= i:
                    break
            n += k
            one = max(one, k)
        most = max(most, n)
        d = Dice(s)
        k, last = 0, None
        for _ in range(NEARLY_SWAPS):
            while True:
                k += 1
                p = d.roll() & 15
                if p <= N - 2 and p != last:
                    break
            last = p
        near = max(near, k)
    r.append((one <= 14 and near <= 12, f"over every seed, one bar of a shuffle takes {one} rolls at most, a whole shuffle {most}, and a nearly sorted shelf {near}"))

    back, place, _ = race(list(range(N, 0, -1)))
    r.append((back == [105, 105, 105] and place == [1, 1, 1],
              f"backwards: {back} comparisons, a three-way tie at the worst any of them can do, 15 x 14 / 2"))
    fwd, place, _ = race(list(range(1, N + 1)))
    r.append((fwd == [14, 14, 105], f"in order already: bubble {fwd[0]}, insertion {fwd[1]}, quicksort {fwd[2]}"))

    rnd = random.Random(1977)
    stats = {}
    deepest = 0
    for kind in range(3):
        tot, wins, quick_last = [0, 0, 0], [0, 0, 0], 0
        seeds = [rnd.randrange(1, 65536) for _ in range(3000)]
        for s in seeds:
            c, place, sorts = race(deal(kind, Dice(s)))
            deepest = max(deepest, sorts[2].deepest)
            for n in range(3):
                tot[n] += c[n]
                wins[n] += place[n] == 1
            quick_last += c[2] >= max(c)
        stats[kind] = ([t / len(seeds) for t in tot], [w / len(seeds) for w in wins], quick_last / len(seeds))
    avg, wins, _ = stats[0]
    r.append((wins[2] > 0.8 and avg[2] < avg[1] < avg[0],
              f"shuffled: on average bubble {avg[0]:.0f}, insertion {avg[1]:.0f}, quicksort {avg[2]:.0f}; quicksort first {wins[2]:.0%} of the time"))
    avg, wins, last = stats[1]
    r.append((wins[1] == 1 and wins[0] == 0 and last == 1 and avg[1] < 20 and avg[2] > 85,
              f"nearly sorted: insertion {avg[1]:.0f}, bubble {avg[0]:.0f}, quicksort {avg[2]:.0f}; insertion alone first every time, quicksort last every time"))
    r.append((deepest <= 3, f"quicksort keeps at most {deepest} stretches waiting, of the three it has room for"))

    m = Room(0x3C)
    m.frame(fire=True)
    for _ in range(TICK * 200):
        m.frame()
    c = m.counts()
    r.append((m.state == DONE and max(c) * TICK <= 200 * TICK, f"a race run in the room ends: {c}, {m.status().strip()}"))
    return r, stats


if __name__ == "__main__":
    m = Room(0x3C)
    print("first shelf:", m.shelf)
    res, stats = checks()
    for kind in range(3):
        avg, wins, last = stats[kind]
        print(f"  {KINDS[kind]:<14} averages " + ", ".join(f"{s} {a:.1f}" for s, a in zip(SORTS, avg))
              + "; first: " + ", ".join(f"{w:.0%}" for w in wins))
    bad = 0
    for ok, text in res:
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
