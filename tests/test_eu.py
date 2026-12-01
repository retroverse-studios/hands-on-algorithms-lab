"""Check Euclid's tiles in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_eu.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/eu_model.py is given the same stick every frame, pushed and held, for
the floor's size and its repeat. After every frame the floor and the state
must be the model's; when the cartridge has cut the last square, the model
is done too. Whenever the cartridge has finished its work, what is left of
the floor, the steps, and every dot of its picture must be the model's
after the cartridge's cuts: the outline, the cuts, the tiles' corners, and
three lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import eu_model as qm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 14                           # Euclid's tiles's place in tools/rooms.py, from 0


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
        m.frame(stick, new[0], new[1], new[2])
        if self.z("EUST") == qm.DONE and m.state == qm.RUN:
            m.finish()
        self.compared += 1
        z = self.z
        mine = (z("EUA"), z("EUB"), z("EUST"))
        theirs = (m.a, m.b, m.state)
        if mine != theirs and self.wrong is None:
            names = ("across", "down", "state")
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
        return not (z("EUCLR") or z("EUPH") or z("EUCUT") or z("EUTXT"))

    def hold(self, stick, n):
        for _ in range(n):
            self.frame(stick)
        for _ in range(3):
            self.frame()

    def done(self):
        for _ in range(1000):
            if self.idle():
                return
            self.frame()

    def finish(self):
        """Until the clock reaches the end."""
        for _ in range(2000):
            if self.z("EUST") == qm.DONE and self.idle():
                return
            self.frame()

    def drawn(self, what):
        self.done()
        m = self.model
        c = self.z("EUC")
        cuts = qm.cuts(m.a, m.b)
        bad = []
        if not 0 <= c < len(cuts) or (m.state == qm.DONE) != (c == len(cuts) - 1 and self.z("EUW") == self.z("EUH")):
            bad.append(f"{c} cuts of {len(cuts) - 1}, state {m.state}")
        else:
            _, k, q, s = cuts[c]
            if (self.z("EUK"), self.z("EUQ"), self.z("EUS")) != (k, q, s):
                bad.append(f"step {self.z('EUK')}, {self.z('EUQ')} of {self.z('EUS')}; the model's {k}, {q} of {s}")
        want = m.lines(min(c, len(cuts) - 1))
        bad += [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
                for row, text in zip(qm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | m.board(min(c, len(cuts) - 1))
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + f", {m.a} by {m.b}, {c} cuts: every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_EU"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.frame()
    g.model = qm.Room()
    g.frame()
    g.drawn("ready: RESET's floor")

    g.press(fire=True)                               # cut
    n0 = lab.n
    g.finish()
    g.drawn(f"RESET's floor, done in {lab.n - n0} frames")
    r.append((lab.text(qm.ROWS[1], G).strip() == "12 BY 12 TILES FIT BOTH", f"and {lab.text(qm.ROWS[1], G).strip()!r}"))
    g.ok("RESET's floor, start to end")

    for _ in range(5):                               # 89 by 55, a push at a time
        g.press("R")
    for _ in range(19):
        g.press("D")
    g.drawn("89 by 55, ready")
    g.press(fire=True)
    n0 = lab.n
    seen = set()
    while g.z("EUST") != qm.DONE:
        g.frame()
        if g.idle() and g.z("EUC") not in seen and g.z("EUC") % 3 == 1:
            seen.add(g.z("EUC"))
            g.drawn("89 by 55, cutting")
    g.finish()
    g.drawn(f"89 by 55, done in {lab.n - n0} frames")
    r.append((lab.text(qm.ROWS[0], G).strip() == "FLOOR 89 BY 55  STEPS  9" and lab.text(qm.ROWS[1], G).strip() == "ONLY 1 BY 1 FITS BOTH",
              f"and {lab.text(qm.ROWS[0], G).strip()!r}, {lab.text(qm.ROWS[1], G).strip()!r}"))
    g.ok("89 by 55, a push at a time")

    g.hold("L", 60)                                  # the stick held
    g.drawn("left held for a second")
    g.hold("U", 200)
    g.drawn("up held to the least")
    g.hold("R", 400)
    g.drawn("right held to the most")
    g.hold("D", 30)
    g.press(fire=True)
    for _ in range(40):
        g.frame()
    g.press(fire=True)
    g.drawn("paused part way")
    g.hold("D", 30)
    g.drawn("the stick does nothing while paused")
    g.press(fire=True)
    g.finish()
    g.drawn("done after a pause")
    g.press(fire=True)
    g.finish()
    g.drawn("done: fire cuts the same floor again")
    g.ok("the stick held, a pause, again")

    g.press(fire=True)
    for _ in range(30):
        g.frame()
    g.press(reset=True)
    g.drawn("RESET while cutting: 84 by 36, ready")
    g.ok("RESET while cutting")

    rnd = random.Random(1977)
    for k in range(100):
        x = rnd.random()
        if x < 0.3:
            g.press(fire=True)
        elif x < 0.4:
            g.press(reset=True)
        elif x < 0.7:
            g.press(rnd.choice("UDLR"))
        else:
            g.hold(rnd.choice("UDLR"), rnd.randrange(5, 50))
        for _ in range(rnd.randrange(1, 120)):
            g.frame()
        if k % 20 == 19:
            g.drawn(f"after {k + 1} random pushes")
    g.ok("100 random pushes and holds")

    lab.finish(r)
    r.extend(qm.checks())
    report(r)


if __name__ == "__main__":
    main()
