"""Check The desk in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_dk.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/dk_model.py is given the same pushes and the same dice. After every
frame the desk size and the state must be the model's, and once a reading
is made, its forty books; when the cartridge reaches the last ask, the
model is done too. Whenever the cartridge has finished drawing, each desk's
books and trips, and every dot of its picture, must be the model's after
the cartridge's asks: the three bars and ten lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import dk_model as qm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 11                           # The desk's place in tools/rooms.py, from 0


def dots(lines):
    lit = set()
    for row, text in zip(qm.ROWS, lines):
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

    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        if any(new):
            m.press(*new)
        if self.z("DKST") == qm.DONE and m.state == qm.RUN:
            m.finish()
        self.compared += 1
        z = self.z
        mine = (z("DKD"), z("DKST"))
        theirs = (m.d, m.state)
        if z("DKGEN") == qm.N:
            mine += (self.req(),)
            theirs += (m.req,)
        if mine != theirs and self.wrong is None:
            names = ("desk size", "state", "books")
            self.wrong = f"frame {self.lab.n}: " + "; ".join(f"{k} {a}, the model's {b}" for k, a, b in zip(names, mine, theirs) if a != b)

    def req(self):
        return tuple(self.z("DKREQ", k // 2) >> (4 * (k & 1)) & 15 for k in range(qm.N))

    def press(self, stick="", fire=False, reset=False):
        for _ in range(3):
            self.frame(stick, fire, reset)
        for _ in range(3):
            self.frame()

    def ok(self, what):
        self.r.append((self.wrong is None, what + f": the model's, every frame ({self.compared})"
                       + (f". NOT: {self.wrong}" if self.wrong else "")))
        self.wrong = None
        self.compared = 0

    def idle(self):
        z = self.z
        return not (z("DKCLR") or z("DKGEN") < qm.N or z("DKSTEP") or z("DKTXT") or z("DKTXT", 1) or z("DKHALF"))

    def done(self):
        for _ in range(1000):
            if self.idle():
                return
            self.frame()

    def finish(self):
        """Until the clock reaches the end."""
        for _ in range(2000):
            if self.z("DKST") == qm.DONE and self.idle():
                return
            self.frame()

    def drawn(self, what):
        self.done()
        i = self.z("DKI")
        m = self.model
        bad = []
        if not 0 <= i <= qm.N or (m.state == qm.DONE) != (i == qm.N):
            bad.append(f"ask {i}, state {m.state}")
        size = qm.DESKS[m.d]
        for w, (desk, trips, new) in enumerate(qm.play(m.req, size, i)):
            mine = ([self.z("DKDESK", 4 * w + k) for k in range(size)], self.z("DKTRIP", w))
            if mine != (desk, trips):
                bad.append(f"{qm.WAYS[w]}: desk {mine[0]}, trips {mine[1]}; the model's {desk}, {trips}")
        want = m.lines(i)
        bad += [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
                for row, text in zip(qm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | m.board(i)
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + f", ask {i}: every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_DK"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.frame()
    g.model = qm.Room(seed=g.z("DKSEED") | g.z("DKSEED", 1) << 8)
    g.frame()
    g.drawn("ready: RESET's reading, a desk of three")

    g.press(fire=True)                               # read
    n0 = lab.n
    for k in range(4):
        for _ in range(90):
            g.frame()
        g.drawn(f"reading, {lab.n - n0} frames in")
    g.finish()
    g.drawn(f"RESET's reading, done in {lab.n - n0} frames ({(lab.n - n0) / 60:.1f} s)")
    trips = [g.z("DKTRIP", w) for w in range(3)]
    r.append((trips == [qm.play(qm.FIRST, 3)[w][1] for w in range(3)],
              f"and its trips: oldest out {trips[0]}, least recent {trips[1]}, the future {trips[2]}; {lab.text(qm.ROWS[8], G).strip()!r}"))
    g.ok("RESET's reading, start to end")

    for stick, what in (("D", "two"), ("U", "three"), ("U", "four"), ("U", "still four")):
        g.press(stick)
        g.drawn(f"the same reading, a desk of {what}" + (": up does nothing" if what == "still four" else ", ready"))
        if what in ("two", "four"):
            g.press(fire=True)
            g.finish()
            g.drawn(f"the same reading, a desk of {what}, done: {lab.text(qm.ROWS[8], G).strip()!r}")
    g.ok("every desk size")

    g.press(fire=True)                               # done: a new reading, and go
    for _ in range(100):
        g.frame()
    g.press(fire=True)                               # pause
    g.drawn("a new reading, paused")
    for _ in range(60):
        g.frame()
    g.drawn("still paused")
    g.press(fire=True)
    g.finish()
    g.drawn("a new reading, done")
    g.ok("a new reading, a pause")

    for k in range(10):                              # new readings, start to end
        g.press(fire=True)
        g.finish()
        if k % 3 == 2:
            g.drawn(f"new reading {k + 1}, done")
    g.ok("10 more readings")

    g.press(fire=True)
    for _ in range(50):
        g.frame()
    g.press(reset=True)
    g.drawn("RESET while reading: the first books, ready")
    g.ok("RESET while reading")

    rnd = random.Random(1977)
    for k in range(100):
        x = rnd.random()
        if x < 0.4:
            g.press(fire=True)
        elif x < 0.5:
            g.press(reset=True)
        else:
            g.press(rnd.choice("UDLR"))
        for _ in range(rnd.randrange(1, 120)):
            g.frame()
        if k % 20 == 19:
            g.drawn(f"after {k + 1} random pushes")
    g.ok("100 random pushes")

    lab.finish(r)
    r.extend(qm.checks())
    report(r)


if __name__ == "__main__":
    main()
