"""Check One queue or many in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_qu.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/qu_model.py is given the same pushes and the same dice. The cartridge
keeps its own clock, so after every frame the model is moved on to the
cartridge's minute, and then everything in both shops must be the model's:
the state, how busy, the speed, the minute, the shoppers, every till, the
one line, each of the four lines shopper by shopper, and the minutes
waited. Whenever the cartridge has caught up with its drawing, every dot
of its picture must be the model's: the tills, the lines and five lines of
text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import qu_model as qm               # noqa: E402
from sr_model import Dice           # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 4                            # One queue or many's place in tools/rooms.py, from 0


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

    def num(self, name, n):
        return sum(self.z(name, i) << 8 * i for i in range(n))

    def mine(self):
        z = self.z
        lines = []
        for k in range(4):
            q = [z("QUBQ", 8 * k + p // 2) >> (4 * (p & 1)) & 15 for p in range(z("QUBL", k))]
            lines.append(q)
        return (z("QUST"), z("QULVL"), z("QUSPD"), self.num("QUTIME", 2), self.num("QUN", 2), z("QUAL"),
                [z("QUAT", k) for k in range(4)], [z("QUBT", k) for k in range(4)], lines,
                self.num("QUWA", 3), self.num("QUWB", 3))

    def theirs(self):
        m = self.model
        return (m.state, m.level, m.speed, m.t, m.n, m.a_line, m.a_till, m.b_till, m.b_line, m.wait_a, m.wait_b)

    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        if any(new):
            m.press(*new)
        t = self.num("QUTIME", 2)
        if t < m.t or (t > m.t and m.state != qm.RUN):
            if self.wrong is None:
                self.wrong = f"frame {self.lab.n}: minute {t}, the model at {m.t}, {'open' if m.state == qm.RUN else 'shut'}"
            return
        m.advance(t)
        self.compared += 1
        mine, theirs = self.mine(), self.theirs()
        if mine != theirs and self.wrong is None:
            names = ("state", "busy", "speed", "minute", "shoppers", "one line", "A's tills", "B's tills", "B's lines", "A waited", "B waited")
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
        z, m = self.z, self.model
        busy = sum(1 << k for k in range(4) if m.a_till[k]) | sum(1 << (4 + k) for k in range(4) if m.b_till[k])
        drawn = (z("QUDA") == min(m.a_line, qm.SEEN) and [z("QUDB", k) for k in range(4)] == [len(x) for x in m.b_line]
                 and z("QUDT") == busy)
        return z("QUST") != qm.RUN and not z("QUCLR") and not z("QUTXT") and drawn

    def drawn(self, what):
        for _ in range(400):
            if self.idle():
                break
            self.frame()
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(qm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | self.model.board()
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + ": every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    def to(self, level=None, speed=None):
        """Shut, then this busy and this speed."""
        if self.model.state == qm.RUN:
            self.press(fire=True)
        while level is not None and self.model.level != level:
            self.press("U" if self.model.level < level else "D")
        while speed is not None and self.model.speed != speed:
            self.press("R" if self.model.speed < speed else "L")

    def day(self, limit=20000):
        """Open, and wait for closing time. The frames it took."""
        self.press(fire=True)
        n = 6
        while self.model.state != qm.DONE and n < limit:
            self.frame()
            n += 1
        return n


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_QU"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.frames(1)
    g.model = qm.Room()
    g.model.dice = Dice(g.num("QUSEED", 2))          # the cartridge's dice, and where its table starts
    g.model.off = g.z("QUOFF")
    g.frames(1)
    r.append((lab.z("QUST") == qm.READY, "fire, and the room starts"))
    g.drawn("80% busy, ready")

    g.press(fire=True)                               # fast: a minute every 2 frames
    t0 = g.model.t
    g.frames(400)
    rate = g.model.t - t0
    st = lab.text(qm.ROWS[3], G)
    r.append((st == qm.STATUS[qm.RUN].ljust(24), f"open, the status line: {st.strip()!r}"))
    g.press(fire=True)
    g.drawn(f"80% busy, fast, paused at minute {g.model.t}")
    r.append((190 <= rate <= 205, f"fast: {rate} minutes in 400 frames"))
    g.to(speed=0)
    g.press(fire=True)
    t0 = g.model.t
    g.frames(300)
    rate = g.model.t - t0
    g.press(fire=True)
    g.drawn(f"slow, paused at minute {g.model.t}")
    r.append((18 <= rate <= 21, f"slow: {rate} minutes in 300 frames"))
    g.ok("fast and slow")

    days = {}
    for lv in (0, 2):
        g.press(reset=True)
        g.to(lv, 2)
        g.press(fire=True)
        g.frames(120)
        st = lab.text(qm.ROWS[3], G)
        r.append((st == qm.STATUS[qm.RUN].ljust(24), f"{qm.LEVELS[lv]}% busy, flat out, the status line: {st.strip()!r}"))
        g.press(fire=True)
        frames = 126 + g.day()          # open: 6 frames for the push, 120, then the rest of the day
        g.drawn(f"{qm.LEVELS[lv]}% busy, flat out, closed")
        wa, wb = g.model.waits()
        days[lv] = (wa, wb)
        r.append((wa < wb, f"{qm.LEVELS[lv]}% busy, a day of {qm.DAY} minutes flat out in {frames} frames ({frames / 60:.0f} s): "
                  f"{g.model.n} shoppers; one line waits {wa / 10:.1f} minutes on average, four lines {wb / 10:.1f}"))
    r.append((days[2][0] > 1.5 * days[0][0], f"95% busy: one line waits {days[2][0] / days[0][0]:.1f} times as long as at 80%"))
    g.ok("a day at 80% and at 95% busy")

    g.press(fire=True)                               # closed: a fresh day
    g.to(1, 1)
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
            if g.model.state == qm.RUN:
                g.press(fire=True)
            g.drawn(f"after {i + 1} random pushes ({qm.LEVELS[g.model.level]}% busy, minute {g.model.t})")
    g.ok("100 random pushes")

    lab.finish(r)
    r.extend(qm.checks())
    report(r)


if __name__ == "__main__":
    main()
