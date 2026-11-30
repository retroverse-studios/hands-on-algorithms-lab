#!/usr/bin/env python3
"""Tower of discs: the answer key for the room in src/rooms/tw.inc.

    python3 sims/tw_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_tw.py marks the cartridge against. It is not the game.

A tower of discs on the left peg, biggest at the bottom, to be moved to the
right peg a disc at a time, never a bigger disc on a smaller. The console
does it by recursion: to move a tower of n, move the n - 1 above the bottom
disc to the spare peg, move the bottom disc, then move the n - 1 back on
top of it. That takes 2^n - 1 moves: one disc more doubles the work.

The 6507's stack is too small for recursion that deep, so the console keeps
its own list of jobs still to do, each "move a tower of n from here to
there". The model keeps the same list, the same way.
"""
import sys

MAX = 15                            # discs the picture holds
START = 4                           # the tower the room starts with
SPEEDS = (("1 A SECOND", 60), ("10 A SECOND", 6), ("60 A SECOND", 1), ("FLAT OUT", 0))  # name, frames a move; 0: as fast as it can
START_SPEED = 1
PEG_X = (16, 48, 80)                # the pegs' columns. Disc k is 2k + 1 dots wide
BASE_ROW = 56                       # the board
POLE_TOP = 9
DISC_PITCH = 3                      # a disc is 2 rows, then a row of gap
REFRESH = 4                         # frames between redraws of the count of moves, running flat out
DONE_LINE = "DONE IN 2^N - 1 MOVES"

READY, RUN, PAUSED, DONE = 1, 2, 3, 4   # the room's states. 0 is its help page
ROWS = (0, 58, 64, 72)              # the moves, the time at one a second, status, knob
STATUS = {READY: "FIRE: GO  UP/DOWN: DISCS", RUN: "MOVING.   FIRE: PAUSE   ", PAUSED: "PAUSED.   FIRE: GO ON   "}


def moves(n):
    return (1 << n) - 1


def at_one_a_second(seconds):
    """How long, said the way a person would: to the nearest minute, hour, day or year."""
    for unit, size in (("YEAR", 365 * 86400), ("DAY", 86400), ("HOUR", 3600), ("MINUTE", 60), ("SECOND", 1)):
        if seconds >= size:
            v = round(seconds / size)
            return f"{v} {unit}" + ("S" if v != 1 else "")
    return "0 SECONDS"


def disc_rows(level):
    """The two rows of a disc at this level, 0 the bottom."""
    bottom = BASE_ROW - 1 - DISC_PITCH * level
    return (bottom - 1, bottom)


class Room:
    def __init__(self):
        self.n = START
        self.speed = START_SPEED
        self.fresh()

    def fresh(self):
        """The whole tower on the left peg, nothing done."""
        self.pegs = [list(range(self.n, 0, -1)), [], []]     # bottom first
        self.jobs = [(self.n, 0, 2)]                        # the list of jobs: the last is done first
        self.moved = 0
        self.deepest = 1
        self.state = READY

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
            n = self.n + (1 if "U" in stick else -1)
            if 1 <= n <= MAX:
                self.n = n
                self.fresh()
        elif "L" in stick and self.speed > 0:
            self.speed -= 1
        elif "R" in stick and self.speed < len(SPEEDS) - 1:
            self.speed += 1

    def move(self):
        """Take jobs off the list until one is a single disc, and move it."""
        while True:
            n, f, t = self.jobs.pop()
            if n == 1:
                break
            via = 3 - f - t
            self.jobs += [(n - 1, via, t), (1, f, t), (n - 1, f, via)]
            self.deepest = max(self.deepest, len(self.jobs))
        disc = self.pegs[f].pop()
        assert not self.pegs[t] or self.pegs[t][-1] > disc, "a bigger disc on a smaller"
        self.pegs[t].append(disc)
        self.moved += 1
        if not self.jobs:
            self.state = DONE

    def advance(self, moved):
        """The cartridge moves on its own clock, which waits for the tower to be
        drawn, so the model is moved on to the cartridge's count of moves."""
        while self.moved < moved:
            assert self.state == RUN
            self.move()

    def lines(self):
        status = DONE_LINE if self.state == DONE else STATUS[self.state]
        out = [f"MOVE {self.moved:>7,}" + f" OF {moves(self.n):>6,}".ljust(12),
               "1 A SECOND: " + at_one_a_second(moves(self.n)).ljust(12),
               status.ljust(24),
               f"{self.n:>2} DISCS".ljust(12) + SPEEDS[self.speed][0].ljust(12)]
        assert all(len(x) == 24 for x in out), out
        return out

    def board(self):
        """The dots of the board, the pegs and the discs."""
        lit = {(x, BASE_ROW) for x in range(96)}
        for p, cx in enumerate(PEG_X):
            lit |= {(cx, y) for y in range(POLE_TOP, BASE_ROW)}
            for level, k in enumerate(self.pegs[p]):
                for y in disc_rows(level):
                    lit |= {(x, y) for x in range(cx - k, cx + k + 1)}
        return lit


def checks():
    r = []
    for n in range(1, MAX + 1):
        m = Room()
        m.n = n
        m.fresh()
        m.state = RUN
        while m.state == RUN:
            m.move()
        if m.moved != moves(n) or m.pegs != [[], [], list(range(n, 0, -1))]:
            r.append((False, f"{n} discs: {m.moved} moves, pegs {m.pegs}"))
            break
        deepest = m.deepest
    else:
        r.append((True, "1 to 15 discs: every tower moved to the right peg, never a bigger disc on a smaller, in exactly 2^n - 1 moves"))
    r.append((deepest <= 2 * MAX, f"the list of jobs is never more than {deepest} long, for 15 discs"))
    t = {n: at_one_a_second(moves(n)) for n in (3, 10, 11, 15, 20, 64)}
    r.append((t[20] == "12 DAYS" and t[10] == "17 MINUTES" and t[11] == "34 MINUTES",
              "at one move a second: " + "; ".join(f"{n} discs {moves(n):,} moves, {v.lower()}" for n, v in t.items())))
    r.append((all(moves(n + 1) == 2 * moves(n) + 1 for n in range(1, 64)), "one disc more: twice the moves, and one"))
    return r


if __name__ == "__main__":
    m = Room()
    m.state = RUN
    for _ in range(5):
        m.move()
    print("\n".join(m.lines()), m.pegs)
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
