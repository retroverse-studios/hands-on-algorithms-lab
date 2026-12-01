"""Check The sieve in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_sv.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/sv_model.py is given the same pushes. After every frame the width of
the rows and the state must be the model's; when the cartridge has marked
the last prime, the model is done too. Whenever the cartridge has finished
its work, the primes counted and every dot of its picture must be the
model's once the primes to the cartridge's are crossed out: every number
crossed out, found prime, or not yet known, and three lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import sv_model as qm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 13                           # The sieve's place in tools/rooms.py, from 0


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
        if self.z("SVST") == qm.DONE and m.state == qm.RUN:
            m.finish()
        self.compared += 1
        z = self.z
        mine = (z("SVW"), z("SVST"))
        theirs = (m.w, m.state)
        if mine != theirs and self.wrong is None:
            names = ("width", "state")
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
        return not (z("SVCLR") or z("SVPH") or z("SVTXT"))

    def done(self):
        for _ in range(1000):
            if self.idle():
                return
            self.frame()

    def finish(self):
        """Until the clock reaches the end."""
        for _ in range(2000):
            if self.z("SVST") == qm.DONE and self.idle():
                return
            self.frame()

    def drawn(self, what):
        self.done()
        m = self.model
        p = self.z("SVP")
        bad = []
        if p and (p not in qm.primes_to(m.n) or (p * p > m.n) != (m.state == qm.DONE)):
            bad.append(f"the prime {p}, state {m.state}")
        if self.z("SVCNT") != len(m.found(p)) or (self.z("SVN") | self.z("SVN", 1) << 8) != m.n:
            bad.append(f"primes counted {self.z('SVCNT')}, the model's {len(m.found(p))}")
        want = m.lines(p)
        bad += [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
                for row, text in zip(qm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | m.board(p)
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + f", primes to {p} crossed out: every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_SV"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.frame()
    g.model = qm.Room()
    g.frame()
    g.drawn("ready: rows of 6")

    g.press(fire=True)                               # sieve
    n0 = lab.n
    seen = set()
    while g.z("SVST") != qm.DONE:
        g.frame()
        if g.idle() and g.z("SVP") not in seen:
            seen.add(g.z("SVP"))
            g.drawn(f"rows of 6, sieving, {lab.n - n0} frames in")
    g.finish()
    g.drawn(f"rows of 6, done in {lab.n - n0} frames ({(lab.n - n0) / 60:.1f} s)")
    r.append((lab.text(qm.ROWS[0], G).strip() == "UP TO 156  PRIMES  36",
              f"and {lab.text(qm.ROWS[0], G).strip()!r}; {lab.text(qm.ROWS[1], G).strip()!r}"))
    g.ok("rows of 6, start to end")

    for stick, what in (("U", "10"), ("U", "12"), ("U", "30"), ("U", "still 30")):
        g.press(stick)
        g.drawn(f"rows of {what}" + (": up does nothing" if what == "still 30" else ", ready"))
        if what != "still 30":
            g.press(fire=True)
            n0 = lab.n
            g.finish()
            g.drawn(f"rows of {what}, done in {lab.n - n0} frames")
    for stick in "DDDD":
        g.press(stick)
        g.drawn(f"down to rows of {qm.WIDTHS[g.model.w]}, ready")
    g.ok("every width of row")

    g.press("U")
    g.press("U")
    g.press("U")                                     # rows of 30: pause part way
    g.press(fire=True)
    for _ in range(150):
        g.frame()
    g.press(fire=True)
    g.drawn("rows of 30, paused part way")
    for _ in range(90):
        g.frame()
    g.drawn("still paused")
    g.press(fire=True)
    g.finish()
    g.drawn("done after a pause")
    g.press(fire=True)                               # done: again
    g.finish()
    g.drawn("again")
    g.ok("a pause, and again")

    g.press(fire=True)
    for _ in range(100):
        g.frame()
    g.press(reset=True)
    g.drawn("RESET while sieving: ready")
    g.ok("RESET while sieving")

    rnd = random.Random(1977)
    for k in range(100):
        x = rnd.random()
        if x < 0.4:
            g.press(fire=True)
        elif x < 0.5:
            g.press(reset=True)
        else:
            g.press(rnd.choice("UDLR"))
        for _ in range(rnd.randrange(1, 150)):
            g.frame()
        if k % 20 == 19:
            g.drawn(f"after {k + 1} random pushes")
    g.ok("100 random pushes")

    lab.finish(r)
    r.extend(qm.checks())
    report(r)


if __name__ == "__main__":
    main()
