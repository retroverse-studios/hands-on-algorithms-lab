"""Check Higher or lower in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_bs.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/bs_model.py is given the same pushes. After every frame in which the
cartridge has no page still to pick, its book, pointer, count, range,
page, the page the pointer is on, the log of guesses and the dice must be
the model's. Whenever it has caught up with its drawing, every dot of its
picture must be the model's: ten lines of text and the pointer's bar, and
the cursor under the pointer's slot, or hidden once the page is found.

Then the room's moment, on the cartridge: pressing fire and nothing else
finds the page in at most 20 guesses for a million pages, 21 for two
million and 22 for four.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import bs_model as bm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 1                            # Higher or lower's place in tools/rooms.py, from 0


def dots(lines):
    lit = set()
    for row, text in zip(bm.ROWS, lines):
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

    def w24(self, name, i=0):
        return self.z(name, i) | self.z(name, i + 1) << 8 | self.z(name, i + 2) << 16

    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        if any(new):
            m.press(*new)
        if self.z("BNEW"):
            return
        self.compared += 1
        n = self.z("BLN")
        mine = (self.z("BST"), self.z("BSZ"), self.z("BSLOT"), self.z("BCNT"), self.w24("BLO"), self.w24("BHI"),
                self.w24("BSEC"), self.w24("BG"), [(self.w24("BLOG", 3 * i), self.z("BLOGW", i)) for i in range(n)],
                self.z("BSEED") | self.z("BSEED", 1) << 8)
        theirs = (m.state, m.size, m.slot, m.count, m.lo, m.hi, m.secret, m.guess_page(), m.log, m.dice.seed)
        if mine != theirs and self.wrong is None:
            names = ("state", "book", "slot", "count", "lo", "hi", "page", "pointer's page", "log", "dice")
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
        return not (z("BNEW") or z("BCLR") or z("BFIX") or z("BPH") or z("BTX") or z("BTX", 1))

    def drawn(self, what):
        for _ in range(300):
            if self.idle():
                break
            self.frame()
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(bm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        expect = dots(want) | bm.Room.bar()
        if lit != expect:
            bad.append(f"{len(lit ^ expect)} dots differ from the model's, such as {sorted(lit ^ expect)[:4]}")
        cur = 0xFF if self.model.state == bm.FOUND else 79 - bm.CUR_ROW
        if self.z("cur") != cur:
            bad.append(f"the cursor is {self.z('cur')}, not {cur}")
        self.r.append((not bad, what + ": every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    def halve(self):
        """Press fire, and nothing else, until the page is found. The guesses it took."""
        for _ in range(30):
            if self.model.state == bm.FOUND:
                break
            self.press(fire=True)
            self.frames(4)
        return self.model.count


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_BS"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.model = bm.Room(lab.z("frame"))
    g.frames(2)
    r.append((lab.z("BST") == bm.READY, "fire, and the room starts"))
    g.drawn("a million pages, nothing guessed")

    g.press(fire=True)
    g.drawn("one guess, at the middle")
    n = g.halve()
    g.drawn("found by halving")
    r.append((n <= 20, f"a million pages, fire only: found page {g.model.secret:,} in {n} guesses"))
    g.ok("a game of halving")

    g.press(fire=True)                               # another page; the pointer moved
    g.press("L")
    g.press("L")
    g.drawn("the pointer two slots left")
    g.press(fire=True)
    for _ in range(9):
        g.press("R")
    g.drawn("the pointer walked to the right end")
    g.press(fire=True)
    g.press(fire=True)
    g.press("L")
    g.drawn("guesses off the middle")
    g.press(reset=True)
    g.drawn("RESET: another page")
    g.ok("the pointer, and RESET")

    most = {}
    for size, name in ((3, "two million"), (4, "four million"), (0, "a hundred"), (1, "a thousand"), (2, "a million")):
        while g.model.size != size:
            g.press("U")
        counts = []
        for _ in range(4 if size != 2 else 3):
            g.press(reset=True)
            counts.append(g.halve())
        most[size] = max(counts)
        g.drawn(f"{name} pages, the last of {len(counts)} games found by halving")
    r.append((all(most[i] <= bm.MOST[i] for i in most),
              "on the cartridge, fire only, never more than halving's most: "
              + ", ".join(f"{bm.SIZES[i]:,} pages {most[i]} (most {bm.MOST[i]})" for i in sorted(most))))
    g.ok("every size of book")

    rnd = random.Random(1977)
    for i in range(150):
        k = rnd.random()
        if k < 0.35:
            g.press(fire=True)
        elif k < 0.4:
            g.press(reset=True)
        elif k < 0.5:
            g.press(rnd.choice("UD"))
        else:
            g.press(rnd.choice("LR"))
        if rnd.random() < 0.2:
            g.frames(rnd.randrange(1, 20))
        if i % 50 == 49:
            g.drawn(f"after {i + 1} random pushes ({g.model.count} guesses, {g.model.hi - g.model.lo + 1:,} pages left)")
    g.ok("150 random pushes")

    lab.finish(r)
    r.extend(bm.checks())
    report(r)


if __name__ == "__main__":
    main()
