"""Check Quick jobs first in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_qj.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/qj_model.py is given the same pushes and the same dice. After every
frame the jobs, how many, and the state must be the model's; when the
cartridge's clock reaches the end, the model is done too. Whenever the
cartridge has finished drawing, every dot of its picture must be the
model's at the cartridge's minute: each way's boxes, filled to the minute,
the ticks under the jobs done, and six lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import qj_model as qm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 10                           # Quick jobs first's place in tools/rooms.py, from 0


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
        if self.z("QJST") == qm.DONE and m.state == qm.RUN:
            m.finish()
        self.compared += 1
        z = self.z
        n = qm.JOBS[z("QJN")] if z("QJN") < len(qm.JOBS) else 0
        mine = (tuple(z("QJLEN", k) for k in range(n)), z("QJN"), z("QJST"))
        theirs = (m.jobs, m.n, m.state)
        if mine != theirs and self.wrong is None:
            names = ("jobs", "how many", "state")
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
        return not (z("QJCLR") or z("QJSORT") or z("QJBX") < 3 or z("QJFILL") or z("QJAVGD")
                    or z("QJTXT") or z("QJHALF"))

    def done(self):
        for _ in range(1000):
            if self.idle():
                return
            self.frame()

    def finish(self):
        """Until the clock reaches the end."""
        for _ in range(2000):
            if self.z("QJST") == qm.DONE and self.idle():
                return
            self.frame()

    def drawn(self, what):
        self.done()
        t = self.z("QJT")
        bad = []
        if not 0 <= t <= self.model.total or (self.model.state == qm.DONE) != (t == self.model.total):
            bad.append(f"the minute {t} of {self.model.total}, state {self.model.state}")
        want = self.model.lines(t)
        bad += [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
                for row, text in zip(qm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | self.model.board(t)
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + f", minute {t}: every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_QJ"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.frame()
    g.model = qm.Room(seed=g.z("QJSEED") | g.z("QJSEED", 1) << 8)
    g.frame()
    g.drawn("ready: RESET's five jobs")

    g.press(fire=True)                               # go
    n0 = lab.n
    for i in range(4):
        for _ in range(50):
            g.frame()
        g.drawn(f"working, {lab.n - n0} frames in")
    g.finish()
    g.drawn(f"RESET's five jobs, done in {lab.n - n0} frames ({(lab.n - n0) / 60:.1f} s)")
    want = [qm.WAYS[w].ljust(15) + f"WAIT{a // 10:>3}.{a % 10}" for w, a in
            enumerate(qm.wait10(qm.FIRST[:5], o) for o in qm.orders(qm.FIRST[:5]))]
    r.append(([lab.text(row, G) for row in qm.ROWS[:3]] == want,
              "and its waits: " + "; ".join(lab.text(row, G).split("  ")[-1].strip() for row in qm.ROWS[:3])
              + f"; {lab.text(qm.ROWS[4], G).strip()!r}"))
    g.ok("RESET's jobs, start to end")

    g.press(fire=True)                               # done: new jobs, and go
    for _ in range(40):
        g.frame()
    g.press(fire=True)                               # pause
    g.drawn("new jobs, paused")
    for _ in range(60):
        g.frame()
    g.drawn("still paused")
    g.press(fire=True)                               # go on
    g.finish()
    g.drawn("new jobs, done")
    g.ok("new jobs, a pause")

    for stick, what in (("U", "six"), ("U", "seven"), ("U", "still seven"), ("D", "six"), ("D", "five"),
                        ("D", "four"), ("D", "three"), ("D", "still three")):
        g.press(stick)
        g.drawn(f"{what} jobs, new, ready")
    g.press(reset=True)
    g.drawn("RESET: three of the first jobs")
    g.press(fire=True)
    g.finish()
    g.drawn("three jobs, done")
    for _ in range(4):
        g.press("U")
    g.press(fire=True)
    g.finish()
    g.drawn("seven jobs, done")
    g.ok("how many jobs, from three to seven")

    for i in range(12):                              # new jobs, run to the end, again and again
        g.press(fire=True)
        g.finish()
        if i % 4 == 3:
            g.drawn(f"new jobs {i + 1}, done")
    g.ok("12 more sets")

    g.press(fire=True)
    for _ in range(30):
        g.frame()
    g.press(reset=True)
    g.drawn("RESET while working: the first jobs, ready")
    g.ok("RESET while working")

    rnd = random.Random(1977)
    for i in range(100):
        k = rnd.random()
        if k < 0.4:
            g.press(fire=True)
        elif k < 0.5:
            g.press(reset=True)
        else:
            g.press(rnd.choice("UDLR"))
        for _ in range(rnd.randrange(1, 90)):
            g.frame()
        if i % 20 == 19:
            g.drawn(f"after {i + 1} random pushes")
    g.ok("100 random pushes")

    lab.finish(r)
    r.extend(qm.checks())
    report(r)


if __name__ == "__main__":
    main()
