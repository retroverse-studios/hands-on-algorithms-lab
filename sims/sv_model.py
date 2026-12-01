#!/usr/bin/env python3
"""The sieve: the answer key for the room in src/rooms/sv.inc.

    python3 sims/sv_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_sv.py marks the cartridge against. It is not the game.

Eratosthenes's sieve. The numbers from 1, in rows. Take the first number
not crossed out, 2: it is prime; cross out its multiples. Take the next
not crossed out, 3: prime; cross out its multiples. And so on. Crossing a
prime's multiples can start at its square, as the smaller ones are crossed
already; so once a prime's square is past the last number, every number
left is prime, and the sieve stops early. Laid in rows of 6, every prime
after 3 falls in two columns; in rows of 30, in eight.
"""
import math, os, sys

WIDTHS = (6, 10, 12, 30)            # numbers in a row: up and down choose
START_W = 0                         # rows of 6
ROWS_N = 26                         # rows of numbers
PITCH_X, PITCH_Y = 3, 2             # a number's place: 3 dots across, 2 rows down
STEP = 30                           # frames between primes
ROWS = (54, 64, 72)                 # the count, status, knob
READY, RUN, PAUSED, DONE = 1, 2, 3, 4   # the room's states. 0 is its help page
LINES = {
    "count":  "UP TO      PRIMES       ",
    "ready":  "FIRE: SIEVE             ",
    "start":  "SIEVING FROM 2          ",
    "cross":  "CROSSING OUT THE   S    ",
    "rest":   "  X   >    : REST PRIME ",
    "paused": "PAUSED. FIRE: GO ON     ",
    "done":   "ROWS OF   : LOOK DOWN   ",
    "knob":   "NUMBERS IN A ROW        ",
}


def x0(w):
    """The first dot of a row: the rows centred."""
    return (96 - PITCH_X * w) // 2


def place(n, w):
    """Number n's place: the column of its first dot, and its row."""
    return x0(w) + PITCH_X * ((n - 1) % w), PITCH_Y * ((n - 1) // w)


def primes_to(n):
    return [k for k in range(2, n + 1) if all(k % d for d in range(2, math.isqrt(k) + 1))]


def smallest_factor(n):
    return next(d for d in range(2, n + 1) if n % d == 0)


class Room:
    def __init__(self):
        self.w = START_W
        self.state = READY

    @property
    def width(self):
        return WIDTHS[self.w]

    @property
    def n(self):
        return ROWS_N * self.width

    def press(self, stick="", fire=False, reset=False):
        if reset:
            self.state = READY
        elif fire:
            if self.state in (READY, PAUSED):
                self.state = RUN
            elif self.state == RUN:
                self.state = PAUSED
            else:                               # done: sieve again
                self.state = RUN
        elif ("U" in stick or "D" in stick) and self.state in (READY, DONE):
            w = self.w + (1 if "U" in stick else -1)
            if 0 <= w < len(WIDTHS):
                self.w = w
                self.state = READY

    def finish(self):
        assert self.state == RUN
        self.state = DONE

    def last_needed(self):
        """The last prime whose multiples are crossed out: the last with its square in."""
        return max(p for p in primes_to(self.n) if p * p <= self.n)

    def found(self, p):
        """Primes marked, once every prime to p is crossed out (and once done, all)."""
        if self.state == DONE:
            return primes_to(self.n)
        return [q for q in primes_to(self.n) if q <= p]

    def lines(self, p):
        """The three lines once the primes to p are crossed out."""
        L, n = LINES, self.n
        count = L["count"][:6] + f"{n:>3}" + L["count"][9:18] + f"{len(self.found(p)):>3}" + L["count"][21:]
        if self.state == DONE:
            status = L["done"][:8] + f"{self.width:>2}" + L["done"][10:]
        elif self.state == RUN:
            if p == 0:
                status = L["start"]
            elif p * p > n:                     # the sweep: p is the first prime past the square root
                status = f"{p:>2}" + L["rest"][2:3] + f"{p:<2}" + L["rest"][5:8] + f"{n:>3}" + L["rest"][11:]
            else:
                status = L["cross"][:17] + f"{p:>2}" + L["cross"][19:]
        else:
            status = L[{READY: "ready", PAUSED: "paused"}[self.state]]
        knob = L["knob"][:17] + f"{self.width:>2}" + L["knob"][19:]
        out = [count, status, knob]
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self, p):
        """Every number from 2: crossed out (dark) if its smallest factor is a
        prime to p; else a prime found (2 by 2) or not yet known (2 by 1)."""
        lit, w = set(), self.width
        found = set(self.found(p))
        for k in range(2, self.n + 1):
            f = smallest_factor(k)
            if f != k and f <= p:
                continue
            x, y = place(k, w)
            lit |= {(x, y), (x + 1, y)}
            if k in found:
                lit |= {(x, y + 1), (x + 1, y + 1)}
        return lit


def checks():
    r = []
    for w in WIDTHS:
        n = ROWS_N * w
        ps = primes_to(n)
        need = [p for p in ps if p * p <= n]
        cols_big = sorted({(p - 1) % w for p in ps if w % p})
        r.append((True, f"rows of {w}: {n} numbers, {len(ps)} primes; crossing out needs only {need}; "
                  f"the primes not dividing {w} stand in {len(cols_big)} columns: {[c + 1 for c in cols_big]}"))
    # in rows of 6 the primes after 3 are in two columns; in rows of 30, after 5, in eight
    ok6 = {(p - 1) % 6 for p in primes_to(ROWS_N * 6) if p > 3} == {0, 4}
    ok30 = {(p - 1) % 30 for p in primes_to(ROWS_N * 30) if p > 5} == {0, 6, 10, 12, 16, 18, 22, 28}
    r.append((ok6 and ok30, "every prime after 3 is in two of the six columns; after 5, in eight of the thirty"))
    # the board's rule is the sieve's: crossed out from p * p in steps of p
    fine = True
    for w in WIDTHS:
        m = Room()
        m.w = WIDTHS.index(w)
        n = m.n
        crossed = set()
        for p in primes_to(n):
            if p * p > n:
                break
            crossed |= set(range(p * p, n + 1, p))
            lit = m.board(p)
            for k in range(2, n + 1):
                x, y = place(k, w)
                fine &= ((x, y) in lit) == (k not in crossed)
    r.append((fine, "the picture's rule (dark if its smallest factor is crossed) is the sieve, crossing from p x p in steps of p"))
    return r


if __name__ == "__main__":
    m = Room()
    m.state = DONE
    print("\n".join(m.lines(m.last_needed())))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
