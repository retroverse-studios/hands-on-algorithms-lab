"""Check Shortest way home in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_sw.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/sw_model.py is given the same pushes and the same dice. The first
town is built the moment the player enters, from a seed the frame count
gives, so the test finds the one seed whose town is the cartridge's. The
cartridge settles places on its own clock, so after every frame the model
is moved on to the cartridge's count of places settled, and then the
state, the place asked for, every place's distance and flags (roads, the
way reached, reached, settled) and the town must be the model's. Whenever
the cartridge has caught up with its drawing, every dot of its picture
must be the model's: the roads, the places, their marks, the shortest way
and four lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import sw_model as sm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 6                            # Shortest way home's place in tools/rooms.py, from 0
DRAWN = 0x20                        # the cartridge's own bit: a mark drawn


def dots(lines):
    lit = set()
    for row, text in zip(sm.ROWS, lines):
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

    def town(self):
        z = self.z
        return ([z("WHX", i) for i in range(6)], [z("WHY", j) for j in range(4)])

    def mine(self):
        z = self.z
        return (z("WHST"), z("WHDEST"), z("WHDONE"), self.town(),
                [z("WHF", p) & ~DRAWN for p in range(sm.N)], [z("WHD", p) for p in range(sm.N)])

    def theirs(self):
        m = self.model
        return (m.state, m.dest, m.done, (m.x, m.y), m.f, m.d)

    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        if any(new):
            m.press(*new)
        try:
            m.advance(self.z("WHDONE"))
        except AssertionError as e:
            if self.wrong is None:
                self.wrong = f"frame {self.lab.n}: {self.z('WHDONE')} settled, the model {m.done}: {e}"
            return
        self.compared += 1
        a, b = self.mine(), self.theirs()
        if a != b and self.wrong is None:
            names = ("state", "place asked for", "settled", "town", "flags", "distances")
            self.wrong = f"frame {self.lab.n}: " + "; ".join(f"{k} {x}, the model's {y}" for k, x, y in zip(names, a, b) if x != y)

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
        route = z("WHST") == sm.DONE and z("WHCUR")
        return z("WHST") != sm.RUN and not (z("WHCLR") or z("WHDRAW") or z("WHMK") or z("WHTXT") or route)

    def drawn(self, what):
        for _ in range(400):
            if self.idle():
                break
            self.frame()
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(sm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | self.model.board()
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        m = self.model
        cur = self.z("cur")
        want_cur = 79 - m.y[sm.row(m.dest)]
        if cur != want_cur:
            bad.append(f"the cursor at row {79 - cur}, not the place asked for's {m.y[sm.row(m.dest)]}")
        self.r.append((not bad, what + ": every dot is the model's, and the cursor on the place asked for"
                       + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    def run(self, limit=2000):
        """Fire, and wait for the way to be found."""
        self.press(fire=True)
        n = 0
        while self.model.state == sm.RUN and n < limit:
            self.frame()
            n += 1
        return n


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_SW"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room, and the first town
    g.frames(1)
    fits = []
    for f in range(256):
        m = sm.Room(seed=f | (f | 1) << 8)
        if (m.x, m.y, m.f) == (g.town()[0], g.town()[1], [g.z("WHF", p) & ~DRAWN for p in range(sm.N)]):
            fits.append(m)
    r.append((len(fits) >= 1 and lab.z("WHST") == sm.READY,
              f"fire, and the room starts: the first town is the dice's, from the frame count ({len(fits)} seed fits)"))
    g.model = fits[0] if fits else sm.Room()
    g.frames(1)
    g.drawn("a new town, ready, the far corner asked for")

    took = g.run()
    g.drawn(f"to the far corner: {g.model.d[g.model.dest]} dots, {g.model.done} of 24 looked at")
    r.append((g.model.done == sm.N and 20 * sm.PERIOD < took < 30 * sm.PERIOD,
              f"to the far corner every place is settled first: {g.model.done} of 24, in {took} frames"))
    g.ok("the far corner")

    g.press(fire=True)                               # done: a new town
    for s in ("L", "L", "U", "U", "U", "U", "L", "L", "L", "L", "L", "R"):
        g.press(s)
    g.drawn(f"the stick moves the place asked for, to place {g.model.dest}")
    g.run()
    g.drawn(f"to place {g.model.dest}: {g.model.d[g.model.dest]} dots, {g.model.done} of 24 looked at")
    g.ok("a place near home")

    g.press(fire=True)
    for s in ("D", "D", "D", "R"):
        g.press(s)
    far = g.model.dest
    g.press(fire=True)
    g.frames(6 * sm.PERIOD)
    g.press(fire=True)                               # pause
    paused = g.model.done
    g.drawn(f"paused after {paused} places")
    g.press("R")                                     # the stick does nothing while paused
    g.frames(4 * sm.PERIOD)
    r.append((g.model.state == sm.PAUSED and 0 < paused == g.z("WHDONE") and g.model.dest == far,
              f"paused: {paused} places settled, none more while paused, and the stick leaves place {far} asked for"))
    g.press(fire=True)
    while g.model.state == sm.RUN:
        g.frame()
    g.drawn(f"to place {g.model.dest}, after a pause: {g.model.done} of 24 looked at")
    g.ok("a pause")

    rnd = random.Random(1977)
    for i in range(100):
        k = rnd.random()
        if k < 0.3:
            g.press(fire=True)
        elif k < 0.36:
            g.press(reset=True)
        else:
            g.press(rnd.choice("UDLR"))
        g.frames(rnd.randrange(1, 60))
        if i % 25 == 24:
            while g.model.state == sm.RUN:
                g.frame()
            g.drawn(f"after {i + 1} random pushes (place {g.model.dest}, {g.model.done} settled)")
    g.ok("100 random pushes")

    lab.finish(r)
    r.extend(sm.checks())
    report(r)


if __name__ == "__main__":
    main()
