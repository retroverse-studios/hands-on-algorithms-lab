"""Check Pack the bag in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_pb.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/pb_model.py is given the same pushes and the same dice. After every
frame the things, the bag, the state and the tally must be the model's;
when the cartridge has tried every bag, the model counts the packing too.
Whenever the cartridge has finished drawing, every dot of its picture must
be the model's: the things, the mark under the best buy, both bags and
what is in them, and seven lines of text.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import pb_model as pm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 2                            # Pack the bag's place in tools/rooms.py, from 0


def dots(lines):
    lit = set()
    for row, text in zip(pm.ROWS, lines):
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
        if self.z("PBST") == pm.DONE and m.state != pm.DONE:
            m.finish()
        self.compared += 1
        z = self.z
        things = tuple((z("PBW", k), z("PBV", k)) for k in range(pm.N))
        mine = (things, z("PBLIM"), z("PBST") == pm.DONE, z("PBLOST"), z("PBN"))
        theirs = (m.things, m.limit, m.state == pm.DONE, m.lost, m.packed)
        if mine != theirs and self.wrong is None:
            names = ("things", "bag", "done", "lost", "packed")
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
        return (z("PBST") == pm.DONE and z("PBBDR") >= 8 and not
                (z("PBCLR") or z("PBIROW") or z("PBBAGS") or z("PBTXT") or z("PBHALF")))

    def done(self):
        for _ in range(1000):
            if self.idle():
                return
            self.frame()

    def drawn(self, what):
        self.done()
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(pm.ROWS, want) if self.lab.text(row, G) != text]
        g, gw, gv, bm, bw, bv = self.model.result()
        if self.z("PBBM") != bm:
            bad.append(f"the best bag {self.z('PBBM'):08b}, the model's {bm:08b}")
        lit = self.lab.picture()
        expect = dots(want) | self.model.board()
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        self.r.append((not bad, what + ": every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_PB"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.frames = lambda n: [g.frame() for _ in range(n)]
    g.frame()
    g.model = pm.Room(seed=g.z("PBSEED") | g.z("PBSEED", 1) << 8)
    g.frame()
    n0 = lab.n
    g.drawn("the first things, a 15 kg bag")
    r.append((lab.text(64, G) == pm.LINES["leaves"], f"and the best bag leaves out the best buy: {lab.text(64, G)!r}, "
              f"packed in {lab.n - n0} frames ({(lab.n - n0) / 60:.1f} s)"))
    for stick, what in (("U", "20 kg"), ("D", "15 kg"), ("D", "10 kg"), ("U", "15 kg")):
        g.press(stick)
        g.drawn(f"the first things, a {what} bag")
    g.ok("the first things, every bag")

    for i in range(30):
        g.press(fire=True)
        g.done()
        if i % 6 == 5:
            g.drawn(f"new things, {i + 1}: greedy lost {g.model.lost} of {g.model.packed}")
    r.append((g.z("PBN") == 31 and 0 < g.z("PBLOST") < 31, f"31 packings at 15 kg on the cartridge: greedy lost {g.z('PBLOST')}"))
    g.ok("30 new sets of things")

    g.press(reset=True)
    g.drawn("RESET: the first things again, nothing counted")
    g.ok("RESET")

    rnd = random.Random(1977)
    for i in range(80):
        k = rnd.random()
        if k < 0.4:
            g.press(fire=True)
        elif k < 0.5:
            g.press(reset=True)
        else:
            g.press(rnd.choice("UDLR"))
        for _ in range(rnd.randrange(1, 60)):
            g.frame()
        if i % 20 == 19:
            g.drawn(f"after {i + 1} random pushes ({pm.LIMITS[g.model.limit]} kg, lost {g.model.lost} of {g.model.packed})")
    g.ok("80 random pushes")

    lab.finish(r)
    r.extend(pm.checks())
    report(r)


if __name__ == "__main__":
    main()
