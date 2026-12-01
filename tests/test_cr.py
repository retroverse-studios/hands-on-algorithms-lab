"""Check Cloakroom in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_cr.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/cr_model.py is given the same pushes and the same dice. The cartridge
hangs coats on its own clock, so after every frame the model is moved on
to the cartridge's count of runs and coats, and then the state, the
pegs, the speed, the last coat, the runs and the coats counted must be
the model's. Whenever the cartridge has caught up with its drawing, every
dot of its picture must be the model's: the pegs, the coats, the clash and
four lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import cr_model as cm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 5                            # Cloakroom's place in tools/rooms.py, from 0


def dots(lines):
    lit = set()
    for row, text in zip(cm.ROWS, lines):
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
        try:
            m.advance(self.z("CRSTART"), self.z("CRJ"))
        except AssertionError as e:
            if self.wrong is None:
                self.wrong = f"frame {self.lab.n}: {self.z('CRSTART')} runs started and {self.z('CRJ')} coats; the model {m.started} and {len(m.coats)}: {e}"
            return
        self.compared += 1
        z = self.z
        mine = (z("CRST"), z("CRP"), z("CRSPD"), z("CRRUNS"), z("CRTOT") | z("CRTOT", 1) << 8,
                z("CRLAST") if z("CRJ") else None, z("CRPEG") | z("CRPEG", 1) << 8 if z("CRJ") else None)
        theirs = (m.state, m.p, m.speed, m.runs, m.total,
                  m.coats[-1] if m.coats else None, cm.peg(m.coats[-1], m.pegs) if m.coats else None)
        if mine != theirs and self.wrong is None:
            names = ("state", "pegs", "speed", "runs", "coats counted", "last coat", "its peg")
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
        return z("CRST") != cm.RUN and not (z("CRCLR") or z("CRGRID") or z("CRSRCH") or z("CRTXT"))

    def drawn(self, what):
        for _ in range(400):
            if self.idle():
                break
            self.frame()
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(cm.ROWS, want) if self.lab.text(row, G) != text]
        if self.z("CRST") == cm.CLASH and self.z("CRWHO") != self.model.who:
            bad.append(f"whose peg: {cm.name(self.z('CRWHO'))}, the model's {cm.name(self.model.who)}")
        lit = self.lab.picture()
        expect = dots(want) | self.model.board()
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + ": every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    def run(self, limit=3000):
        """Fire, and wait for the clash."""
        self.press(fire=True)
        n = 0
        while self.model.state == cm.RUN and n < limit:
            self.frame()
            n += 1


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_CR"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.frames(1)
    g.model = cm.Room(seed=g.z("CRSEED") | g.z("CRSEED", 1) << 8)
    g.frames(1)
    r.append((lab.z("CRST") == cm.READY, "fire, and the room starts"))
    g.drawn("365 pegs, ready")

    for i in range(5):
        g.run()
        g.drawn(f"365 pegs, run {i + 1}: a clash at coat {len(g.model.coats)}")
    g.ok("five runs, one at a time")

    for p in (2, 1, 0):
        g.press("D")
        g.drawn(f"{cm.PEG_CHOICES[p]} pegs, ready")
        g.run()
        g.drawn(f"{cm.PEG_CHOICES[p]} pegs: a clash at coat {len(g.model.coats)}")
    g.ok("200, 100 and 50 pegs")

    for _ in range(3):
        g.press("U")
    g.press("R")
    g.press(fire=True)
    g.frames(6000)
    runs = g.model.runs
    g.press("L")
    while g.model.state == cm.RUN:
        g.frame()
    g.drawn(f"nonstop at 365 pegs, {g.model.runs} runs")
    avg = g.model.total / g.model.runs
    r.append((runs >= 20 and 18 < avg < 30, f"nonstop for 6,000 frames: {g.model.runs} runs, the first clash at coat {avg:.1f} on average"))
    g.ok("nonstop")

    rnd = random.Random(1977)
    for i in range(100):
        k = rnd.random()
        if k < 0.3:
            g.press(fire=True)
        elif k < 0.36:
            g.press(reset=True)
        else:
            g.press(rnd.choice("UDLR"))
        g.frames(rnd.randrange(1, 40))
        if i % 25 == 24:
            g.press("L")
            while g.model.state == cm.RUN:
                g.frame()
            g.drawn(f"after {i + 1} random pushes ({g.model.pegs} pegs, {g.model.runs} runs)")
    g.ok("100 random pushes")

    lab.finish(r)
    r.extend(cm.checks())
    report(r)


if __name__ == "__main__":
    main()
