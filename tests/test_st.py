"""Check When to stop in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_st.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/st_model.py is given the same pushes and the same dice. The cartridge
brings flats on its own clock, so after every frame the model is moved on
to the cartridge's count of runs and flats, and then the state, the
flats, the look, the order of the flats, the flat taken and the runs
counted must be the model's. Whenever the cartridge has caught up with its
drawing, every dot of its picture must be the model's: the bars, the
marks, the line over the flats looked at, and four lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import st_model as sm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 3                            # When to stop's place in tools/rooms.py, from 0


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
            m.advance(self.z("STSTART"), self.z("STARR"))
        except AssertionError as e:
            if self.wrong is None:
                self.wrong = f"frame {self.lab.n}: {self.z('STSTART')} runs started and {self.z('STARR')} flats; the model {m.started} and {m.arrived}: {e}"
            return
        self.compared += 1
        z = self.z
        dealt = z("STDEAL") == 0
        mine = (z("STST"), z("STF"), z("STL"), z("STK"), z("STRUNS"), z("STBEST"),
                None if z("STTAKE") == 255 else z("STTAKE"),
                [z("STR", i) for i in range(m.n)] if m.state != sm.READY and dealt else None)
        theirs = (m.state, m.f, m.l, m.k, m.runs, m.best, m.taken if m.state != sm.READY else None,
                  m.ranks if m.state != sm.READY and dealt else None)
        if mine != theirs and self.wrong is None:
            names = ("state", "flats", "look", "looked at", "runs", "best", "taken", "order")
            self.wrong = f"frame {self.lab.n}: " + "; ".join(f"{k} {a}, the model's {b}" for k, a, b in zip(names, mine, theirs) if a != b)

    def press(self, stick="", fire=False, reset=False):
        for _ in range(3):
            self.frame(stick, fire, reset)
        for _ in range(3):
            self.frame()

    def frames(self, n, fire=False):
        for _ in range(n):
            self.frame(fire=fire)

    def ok(self, what):
        self.r.append((self.wrong is None, what + f": the model's, every frame ({self.compared})"
                       + (f". NOT: {self.wrong}" if self.wrong else "")))
        self.wrong = None
        self.compared = 0

    def idle(self):
        z = self.z
        return z("STST") != sm.RUN and not (z("STCLR") or z("STDEAL") or z("STBRK") or z("STTXT"))

    def drawn(self, what):
        for _ in range(600):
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
        self.r.append((not bad, what + ": every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    def run(self, limit=3000):
        """Fire, and wait for the run to end."""
        self.press(fire=True)
        n = 0
        while self.model.state == sm.RUN and n < limit:
            self.frame()
            n += 1


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_ST"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.frames(1)
    g.model = sm.Room(seed=g.z("STSEED") | g.z("STSEED", 1) << 8)
    g.frames(1)
    r.append((lab.z("STST") == sm.READY, "fire, and the room starts"))
    g.drawn("24 flats, look at 37%, ready")

    for i in range(4):
        g.run()
        g.drawn(f"24 flats, run {i + 1}: took the {g.model.place()} best")
    g.ok("four runs, one at a time")

    for stick, what in (("U", "48 flats"), ("L", "48 flats, look at 25%"), ("D", "24 flats, 25%"),
                        ("D", "12 flats, 25%"), ("L", "12 flats, 10%"), ("L", "12 flats, 0%")):
        g.press(stick)
        g.drawn(what + ", ready")
        g.run()
        g.drawn(what + f": took the {g.model.place()} best")
    g.ok("every number of flats, and four looks")

    g.press("U")
    for _ in range(3):
        g.press("R")
    g.drawn("24 flats, look at 37%, ready")
    g.frames(6000, fire=True)                        # fire held: nonstop, as fast as it can
    while g.model.state == sm.RUN:
        g.frame()
    g.drawn(f"nonstop, 24 flats, look at 37%: {g.model.runs} runs")
    rate = g.model.best / g.model.runs
    r.append((g.model.runs >= 60 and 0.25 < rate < 0.50,
              f"fire held for 6,000 frames: {g.model.runs} runs, the best taken in {g.model.best} ({rate:.0%})"))
    g.ok("nonstop")

    g.press("U")
    g.frames(3000, fire=True)
    while g.model.state == sm.RUN:
        g.frame()
    g.drawn(f"nonstop, 48 flats, look at 37%: {g.model.runs} runs, {g.model.best / g.model.runs:.0%} the best")
    g.ok("nonstop at 48")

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
            g.drawn(f"after {i + 1} random pushes ({g.model.n} flats, {sm.LOOKS[g.model.l]}%, {g.model.runs} runs)")
    g.ok("100 random pushes")

    lab.finish(r)
    r.extend(sm.checks())
    report(r)


if __name__ == "__main__":
    main()
