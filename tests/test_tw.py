"""Check Tower of discs in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_tw.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/tw_model.py is given the same pushes. The cartridge moves on its own
clock, which waits for the tower to be drawn, so after every frame the
model is moved on to the cartridge's count of moves, and then the discs on
every peg, the count, the state, the tower's size and the speed must be the
model's. Whenever the cartridge has caught up with its drawing, every dot
of its picture must be the model's: the board, the poles, the discs and
four lines of text.

Then the clock: one move a second is one every 60 frames. And the moment,
on the cartridge: flat out, a tower of 11 takes about twice as long as 10.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import tw_model as tm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 8                            # Tower of discs' place in tools/rooms.py, from 0


def dots(lines):
    lit = set()
    for row, text in zip(tm.ROWS, lines):
        for c, ch in enumerate(text):
            for y, bits in enumerate(G[ch]):
                lit |= {(4 * c + x, row + y) for x, b in enumerate(bits) if b == "#"}
    return lit


class Room:
    def __init__(self):
        self.lab = Lab(ROM, SYM)
        self.model = None
        self.r = []
        self.wrong = None
        self.held = ("", True, False)
        self.compared = 0

    def z(self, name, i=0):
        return self.lab.z(name, i)

    def moved(self):
        return self.z("TMOV") | self.z("TMOV", 1) << 8

    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        if any(new):
            m.press(*new)
        c = self.moved()
        if c < m.moved or (c > m.moved and m.state != tm.RUN):
            if self.wrong is None:
                self.wrong = f"frame {self.lab.n}: {c} moves, the model at {m.moved} and {'moving' if m.state == tm.RUN else 'not moving'}"
            return
        m.advance(c)
        self.compared += 1
        n = self.z("TN")
        pegs = [sorted((k + 1 for k in range(n) if self.z("TPEG", k) == p), reverse=True) for p in range(3)]
        mine = (self.z("TST"), n, self.z("TSPD"), pegs, [self.z("THT", p) for p in range(3)])
        theirs = (m.state, m.n, m.speed, m.pegs, [len(p) for p in m.pegs])
        if mine != theirs and self.wrong is None:
            names = ("state", "discs", "speed", "pegs", "heights")
            self.wrong = f"frame {self.lab.n}: " + "; ".join(f"{k} {a}, the model's {b}" for k, a, b in zip(names, mine, theirs) if a != b)

    def press(self, stick="", fire=False, reset=False):
        for _ in range(3):
            self.frame(stick, fire, reset)
        for _ in range(3):
            self.frame()

    def frames(self, n):
        for _ in range(n):
            self.frame()

    def ok(self, what):
        self.r.append((self.wrong is None, what + f": the model's, every frame ({self.compared})"
                       + (f". NOT: {self.wrong}" if self.wrong else "")))
        self.wrong = None
        self.compared = 0

    def idle(self):
        z = self.z
        return z("TST") != tm.RUN and not (z("TCLR") or z("TFIX") or z("TDR") or z("TTXT") or z("TDUE"))

    def drawn(self, what):
        for _ in range(400):
            if self.idle():
                break
            self.frame()
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(tm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | self.model.board()
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + ": every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    def to(self, n=None, speed=None):
        """Stopped, then this many discs and this speed."""
        if self.model.state == tm.RUN:
            self.press(fire=True)
        while n is not None and self.model.n != n:
            self.press("U" if self.model.n < n else "D")
        while speed is not None and self.model.speed != speed:
            self.press("R" if self.model.speed < speed else "L")

    def run(self, limit=40000):
        """Fire, and wait for the tower to be moved. The frames it took, from fire."""
        self.press(fire=True)
        n = 6
        while self.model.state != tm.DONE and n < limit:
            self.frame()
            n += 1
        return n


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_TW"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.model = tm.Room()
    g.frames(2)
    r.append((lab.z("TST") == tm.READY, "fire, and the room starts"))
    g.drawn("a tower of 4, ready")

    g.run()
    g.drawn("4 discs moved, 10 a second")
    r.append((g.model.moved == 15 and lab.text(64, G) == tm.DONE_LINE.ljust(24), f"4 discs: {g.model.moved} moves, {lab.text(64, G).strip()!r}"))
    g.ok("a tower of 4")

    g.press(fire=True)                               # done: a fresh tower
    g.to(5, 0)
    g.press(fire=True)
    m0, f0 = g.model.moved, lab.n
    g.frames(600)
    rate = g.model.moved - m0
    g.press(fire=True)
    g.drawn("5 discs, 1 a second, paused after ten seconds")
    r.append((9 <= rate <= 11, f"one a second: {rate} moves in 600 frames"))
    g.to(speed=2)
    g.press(fire=True)
    g.frames(120)
    g.press(fire=True)
    g.drawn("60 a second, paused")
    g.ok("the speeds")

    times = {}
    for n in (10, 11):
        g.press(reset=True)
        g.to(n, 3)
        g.drawn(f"a tower of {n}, flat out, ready")
        times[n] = g.run()
        g.drawn(f"a tower of {n} moved")
    r.append((g.model.moved == 2047 and 1.8 < times[11] / times[10] < 2.2,
              f"flat out, on the cartridge: 10 discs {times[10]} frames ({times[10] / 60:.0f} s), "
              f"11 discs {times[11]} frames ({times[11] / 60:.0f} s): {times[11] / times[10]:.2f} times as long"))
    g.ok("towers of 10 and 11, flat out")

    g.press(fire=True)
    g.to(15, 3)
    g.drawn("a tower of 15, the most")
    g.press(fire=True)
    g.frames(1200)
    g.press(fire=True)
    g.drawn(f"15 discs, {g.model.moved:,} moves in")
    g.to(1)
    g.run()
    g.drawn("1 disc: 1 move")
    g.ok("the biggest tower, and the smallest")

    rnd = random.Random(1977)
    for i in range(120):
        k = rnd.random()
        if k < 0.3:
            g.press(fire=True)
        elif k < 0.38:
            g.press(reset=True)
        else:
            g.press(rnd.choice("UDLR"))
        g.frames(rnd.randrange(1, 30))
        if i % 40 == 39:
            if g.model.state == tm.RUN:
                g.press(fire=True)
            g.drawn(f"after {i + 1} random pushes ({g.model.n} discs, {g.model.moved} moves)")
    g.ok("120 random pushes")

    lab.finish(r)
    r.extend(tm.checks())
    report(r)


if __name__ == "__main__":
    main()
