"""Check Squeeze the picture in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_sq.py        (after make)

The room is driven with the joystick and RESET, as a player would, and the
model in sims/sq_model.py is given the same pushes and the same dice. After
every frame the cursor, the picture chosen and the brush must be the
model's. Whenever the cartridge has made its picture and counted it, every
dot must be the model's: the canvas, and four lines of text with the
squeezed size and its percent.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import sq_model as sm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 7                            # Squeeze the picture's place in tools/rooms.py, from 0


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

    def busy(self):
        return bool(self.z("RLCLR") or self.z("RLMK"))

    def frame(self, stick="", fire=False, reset=False):
        fire_new, reset_new = fire and not self.held[1], reset and not self.held[2]
        self.held = (stick, fire, reset)
        busy = self.busy()
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        m.frame(stick, fire, fire_new, reset_new, busy)
        self.compared += 1
        z = self.z
        mine = (z("RLX"), z("RLY"), z("RLPIC"), bool(z("RLMODE")), z("cur"))
        theirs = (m.x, m.y, m.pic, m.mode, 79 - m.y)
        if mine != theirs and self.wrong is None:
            names = ("x", "y", "picture", "paints", "cursor row")
            self.wrong = f"frame {self.lab.n}: " + "; ".join(f"{k} {a}, the model's {b}" for k, a, b in zip(names, mine, theirs) if a != b)

    def press(self, stick="", fire=False, reset=False, hold=3):
        for _ in range(hold):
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
        return not (z("RLCLR") or z("RLMK") or z("RLDIRTY") or z("RLPDUE") or z("RLTXT")) and z("RLROW") == 0xFF

    def drawn(self, what):
        n = 0
        while not self.idle() and n < 600:
            self.frame()
            n += 1
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(sm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | self.model.lit
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + f": every dot is the model's ({want[1][12:].strip()}, {want[2].strip()}; ready {n} frames on)"
                       + (". NOT: " + "; ".join(bad[:3]) if bad else "")))
        return int(want[1][12:17].replace(",", ""))


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_SQ"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.held = ("", True, False)
    g.model = sm.Room(seed=g.z("RLSEED") | g.z("RLSEED", 1) << 8)
    g.frames(1)
    sizes = {"HOUSE": g.drawn("the house")}
    for name in sm.PICTURES[2:] + sm.PICTURES[:1]:
        g.press(reset=True)
        sizes[name] = g.drawn(f"RESET: {name.lower()}")
    g.ok("RESET through the five pictures")
    r.append((sizes["NOISE"] > sm.RAW > sizes["HOUSE"] and sizes["BLANK"] == 37,
              "on the cartridge: " + ", ".join(f"{k.lower()} {v:,}" for k, v in sizes.items()) + f" bytes, of a raw {sm.RAW}"))

    for _ in range(6):                               # draw on the blank: a line across, then up
        g.press("R")
    for _ in range(20):
        g.frame("R", fire=True)
    g.frame()
    for _ in range(30):
        g.frame("U", fire=True)
    g.frames(2)
    g.drawn("a line drawn on the blank")
    g.press("L", hold=30)                            # held: the cursor runs
    g.press(fire=True)                               # on a lit dot? rub it out, or paint
    g.drawn("the cursor held left, and fire once")
    g.press("R", fire=False, hold=4)
    g.ok("drawing")

    g.press(reset=True)                              # the house again
    g.drawn("RESET: the house again")
    for _ in range(4):
        g.frame("D", fire=True)                      # rub out from a lit dot, or paint
    for _ in range(12):
        g.frame("D", fire=True)
    g.frames(2)
    g.drawn("drawn on the house")
    for _ in range(80):
        g.frame("U")
    g.frames(2)
    for _ in range(80):
        g.frame("R" if _ % 2 else "L")
    g.ok("the edges")

    rnd = random.Random(1977)
    for i in range(150):
        k = rnd.random()
        if k < 0.08:
            g.press(reset=True)
        elif k < 0.5:
            stick = rnd.choice(["U", "D", "L", "R", "UL", "DR", "UR", "DL"])
            for _ in range(rnd.randrange(1, 25)):
                g.frame(stick, fire=rnd.random() < 0.6)
            g.frame()
        else:
            g.press(rnd.choice("UDLR"), fire=rnd.random() < 0.5, hold=rnd.randrange(1, 20))
        if i % 50 == 49:
            g.drawn(f"after {i + 1} random pushes ({sm.PICTURES[g.model.pic].lower()})")
    g.ok("150 random pushes")

    lab.finish(r)
    r.extend(sm.checks())
    report(r)


if __name__ == "__main__":
    main()
