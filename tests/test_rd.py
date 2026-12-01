"""Check Cheapest roads in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_rd.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/rd_model.py is given the same pushes and the same dice. After every
frame the number of villages and the state must be the model's, and once
the villages are made, where they are; when every village is joined on the
cartridge, the model is done too. Whenever the cartridge has finished
drawing, the roads built and skipped, the length, the groups, and every dot
of its picture must be the model's after the cartridge's roads: the
villages, each road solid or dotted, and three lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import rd_model as qm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 12                           # Cheapest roads's place in tools/rooms.py, from 0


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
        if self.z("RDST") == qm.DONE and m.state == qm.RUN:
            m.finish()
        self.compared += 1
        z = self.z
        mine = (z("RDN"), z("RDST"))
        theirs = (m.n, m.state)
        if z("RDGEN") == 8:
            mine += (tuple((z("RDX", k), z("RDY", k)) for k in range(8)),)
            theirs += (m.all,)
        if mine != theirs and self.wrong is None:
            names = ("villages", "state", "where")
            self.wrong = f"frame {self.lab.n}: " + "; ".join(f"{k} {a}, the model's {b}" for k, a, b in zip(names, mine, theirs) if a != b)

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
        return not (z("RDCLR") or z("RDGEN") < 8 or z("RDBOX") or z("RDPH") or z("RDTXT"))

    def done(self):
        for _ in range(1000):
            if self.idle():
                return
            self.frame()

    def finish(self):
        """Until the clock reaches the end."""
        for _ in range(2000):
            if self.z("RDST") == qm.DONE and self.idle():
                return
            self.frame()

    def drawn(self, what):
        self.done()
        m = self.model
        k = self.z("RDBUILT") + self.z("RDREJ")
        looked = qm.kruskal(m.vs)
        bad = []
        if not 0 <= k <= len(looked) or (m.state == qm.DONE) != (k == len(looked)):
            bad.append(f"{k} roads looked at of {len(looked)}, state {m.state}")
        part = looked[:k]
        want = (sum(b for _, _, b in part), sum(not b for _, _, b in part),
                sum(qm.length(m.vs, i, j) for i, j, b in part if b))
        mine = (self.z("RDBUILT"), self.z("RDREJ"), self.z("RDLEN") | self.z("RDLEN", 1) << 8)
        if mine != want:
            bad.append(f"built, skipped, length {mine}, the model's {want}")
        groups = [self.z("RDC", v) for v in range(len(m.vs))]
        joined = {(a, b) for a in range(len(m.vs)) for b in range(len(m.vs)) if groups[a] == groups[b]}
        comp = list(range(len(m.vs)))
        for i, j, b in part:
            if b:
                old = comp[j]
                comp = [comp[i] if c == old else c for c in comp]
        if joined != {(a, b) for a in range(len(m.vs)) for b in range(len(m.vs)) if comp[a] == comp[b]}:
            bad.append(f"groups {groups}, the model's {comp}")
        want = m.lines(k)
        bad += [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
                for row, text in zip(qm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | m.board(k)
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + f", {k} roads: every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_RD"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.frame()
    g.model = qm.Room(seed=g.z("RDSEED") | g.z("RDSEED", 1) << 8)
    g.frame()
    g.drawn("ready: RESET's eight villages")

    g.press(fire=True)                               # build
    n0 = lab.n
    for k in range(4):
        for _ in range(70):
            g.frame()
        g.drawn(f"building, {lab.n - n0} frames in")
    g.finish()
    g.drawn(f"RESET's villages, joined in {lab.n - n0} frames ({(lab.n - n0) / 60:.1f} s)")
    r.append((lab.text(qm.ROWS[1], G) == "JOINED: 7 ROADS, NO LOOP",
              f"and {lab.text(qm.ROWS[0], G).strip()!r}, {g.z('RDREJ')} loops skipped; {lab.text(qm.ROWS[1], G).strip()!r}"))
    g.ok("RESET's villages, start to end")

    for stick, what in (("D", "seven"), ("D", "six"), ("D", "five"), ("D", "still five")):
        g.press(stick)
        if what != "still five":
            g.drawn(f"{what} new villages, ready")
            g.press(fire=True)
            g.finish()
        g.drawn(f"{what} villages, joined")
    for stick, what in (("U", "six"), ("U", "seven"), ("U", "eight"), ("U", "still eight")):
        g.press(stick)
        g.drawn(f"{what} villages" + (", up does nothing" if what == "still eight" else ", new, ready"))
    g.ok("every number of villages")

    g.press(fire=True)                               # build, then pause part way
    for _ in range(100):
        g.frame()
    g.press(fire=True)
    g.drawn("paused part way")
    for _ in range(60):
        g.frame()
    g.drawn("still paused")
    g.press(fire=True)
    g.finish()
    g.drawn("joined after a pause")
    g.ok("a pause")

    for k in range(12):                              # new villages, start to end
        g.press(fire=True)
        g.finish()
        if k % 4 == 3:
            g.drawn(f"new villages {k + 1}, joined")
    g.ok("12 more sets of villages")

    g.press(fire=True)
    for _ in range(80):
        g.frame()
    g.press(reset=True)
    g.drawn("RESET while building: the first villages, ready")
    g.ok("RESET while building")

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
