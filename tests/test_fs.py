"""Check Fair shuffle in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_fs.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/fs_model.py is given the same pushes. The cartridge shuffles as many
pairs a frame as it has time for, so after every frame the model is moved on
to the number of pairs the cartridge has done, and the twelve counts, the
state, the chosen order, the redraw clock and the riffle's sound must then
be the model's. At the end of a run of
ten thousand the dice must be where the model's are. RESET throws away a
pair half done, so there the model takes the dice from the cartridge.
Whenever the cartridge has caught up with its drawing, every dot of its
picture must be the model's: the bars, the two lines at a fair share, and
five lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import fs_model as fm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 9                            # Fair shuffle's place in tools/rooms.py, from 0


def dots(lines):
    lit = set()
    for row, text in zip(fm.ROWS, lines):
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
        self.heard = 0

    def z(self, name, i=0):
        return self.lab.z(name, i)

    def w16(self, name, i=0):
        return self.z(name, i) | self.z(name, i + 1) << 8

    def dice(self):
        return (self.w16("FSEED"), self.w16("FW"), self.z("FBITS"), self.z("FNB"))

    def model_dice(self):
        d = self.model.dice
        return (d.seed, d.w, d.bits, d.left)

    def fail(self, what):
        if self.wrong is None:
            self.wrong = f"frame {self.lab.n}: {what}"

    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        if any(new):
            m.press(*new)
            if new[2]:                              # RESET: the pair half done is thrown away
                d = m.dice
                d.lo, d.hi = self.z("FSEED"), self.z("FSEED", 1)
                d.w, d.bits, d.left = self.w16("FW"), self.z("FBITS"), self.z("FNB")
        m.clock()
        t = self.w16("FT")
        if t < m.total:
            self.fail(f"{t} pairs shuffled, fewer than the model's {m.total}")
            return
        if t > m.total and m.state != fm.RUN:
            self.fail(f"{t} pairs shuffled while the model is not shuffling, at {m.total}")
            return
        m.advance(t)
        self.compared += 1
        tia, reg = self.lab.m.tia, self.lab.sym
        snd = tuple(tia[reg[k]] for k in ("AUDC0", "AUDF0", "AUDV0"))
        if not snd[2]:
            snd = (None, None, 0)
        else:
            self.heard += 1
        mine = (self.z("FST"), self.z("FSEL"), [self.z("FCL", i) | self.z("FCH", i) << 8 for i in range(12)],
                self.z("FREF"), self.z("FSND"), snd)
        theirs = (m.state, m.sel, m.counts, m.ref, m.snd, m.sound())
        if mine != theirs:
            names = ("state", "order", "counts", "clock", "riffle", "sound")
            self.fail("; ".join(f"{n} {a}, the model's {b}" for n, a, b in zip(names, mine, theirs) if a != b))
        if m.state == fm.DONE and self.dice() != self.model_dice():
            self.fail(f"the dice at the end {self.dice()}, the model's {self.model_dice()}")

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
        return z("FST") != fm.RUN and not (z("FCLR") or z("FFIX") or z("FBD") or z("FTXT"))

    def drawn(self, what):
        for _ in range(300):
            if self.idle():
                break
            self.frame()
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(fm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | self.model.bars()
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        if self.z("cur") != 79 - fm.CUR_ROW:
            bad.append(f"the cursor is on row {79 - self.z('cur')}")
        self.r.append((not bad, what + ": every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    def run(self):
        """Fire, and shuffle until the run of ten thousand is done. Frames taken."""
        self.press(fire=True)
        n = 6
        while self.model.state != fm.DONE and n < 6000:
            self.frame()
            n += 1
        return n


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_FS"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.model = fm.Room(lab.z("frame"))
    r.append((lab.z("FST") == fm.READY, "fire, and the room starts"))
    g.drawn("ready, nothing counted")

    n = g.run()
    g.drawn("ten thousand shuffles each way")
    c = g.model.counts
    h = [fm.height(x) for x in c]
    fair = fm.fair_row()
    r.append((g.model.total == fm.RUNS, f"a run of 10,000 takes {n} frames, {n / 60:.0f} seconds"))
    r.append((all(h[i] < fair for i in (0, 4, 5)) and all(h[i] > fair for i in (1, 2, 3)) and all(abs(x - fair) <= 1 for x in h[6:]),
              f"on the cartridge, the obvious way: {', '.join(f'{o} {x}' for o, x in zip(fm.ORDERS, c[:6]))}; "
              f"Fisher-Yates: {', '.join(str(x) for x in c[6:])}. Bars {h[:6]} and {h[6:]} against the line at {fair}"))
    g.ok("a run of ten thousand")
    r.append((g.heard > 400 and lab.m.tia[lab.sym["AUDV0"]] == 0,
              f"the riffle sounded on {g.heard} frames of the run, and is quiet at its end"))
    r.append((lab.text(64, G).startswith(fm.WORD[fm.DONE]), f"the status line at the end: {lab.text(64, G)!r}"))

    for _ in range(2):
        g.press("R")
    g.drawn("right twice: BAC")
    g.press("L")
    g.press("L")
    g.press("L")
    g.drawn("left three times, round to CBA")
    r.append((lab.text(72, G).startswith("CBA OBVIOUS"), f"the knob line: {lab.text(72, G)!r}"))
    g.ok("choosing an order")

    g.press(fire=True)                               # after a run: count again
    g.frames(200)
    r.append((lab.text(64, G).startswith(fm.WORD[fm.RUN]), f"shuffling, it says so: {lab.text(64, G)!r}"))
    g.press(fire=True)                               # pause
    g.drawn("paused part way")
    r.append((lab.text(64, G).startswith(fm.WORD[fm.PAUSED]) and lab.m.tia[lab.sym["AUDV0"]] == 0,
              f"paused, and quiet: {lab.text(64, G)!r}"))
    g.press(fire=True)
    g.frames(100)
    g.press(reset=True)                              # RESET while shuffling
    g.drawn("RESET while shuffling")
    g.press(fire=True)
    g.frames(150)
    g.ok("again, pause, RESET")

    rnd = random.Random(1977)
    for i in range(80):
        k = rnd.random()
        if k < 0.3:
            g.press(fire=True)
        elif k < 0.4:
            g.press(reset=True)
        elif k < 0.7:
            g.press(rnd.choice("LR"))
        g.frames(rnd.randrange(1, 40))
        if i % 20 == 19:
            if lab.z("FST") == fm.RUN:
                g.press(fire=True)
            g.drawn(f"after {i + 1} random pushes ({g.model.total} shuffled)")
    g.ok("80 random pushes")

    lab.finish(r)
    r.extend(fm.checks())
    report(r)


if __name__ == "__main__":
    main()
