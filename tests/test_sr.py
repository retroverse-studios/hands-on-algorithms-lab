"""Check Sorting race in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_sr.py        (after make)

The room is driven with the joystick, as a player would. The model in
sims/sr_model.py is given the same pushes. After every frame in which the
cartridge has finished dealing and has made this tick's comparisons, its
three shelves, every sort's working, the counts, the places, the state and
the dice must be the model's. Whenever it has caught up with its drawing,
every dot of its picture must be the model's: the bars and four lines of
text.

Then the room's moment, on the cartridge: a nearly sorted shelf, where
insertion sort finishes first and quicksort last, and a backwards one,
where all three tie at 105.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import sr_model as sm               # noqa: E402
import rooms                        # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
ITEM = 0                            # Sorting race's place in tools/rooms.py, from 0


def dots(lines):
    """The dots of lines of text, as the kit draws them: a character is 3 wide, 4 apart."""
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

    def settled(self):
        return self.z("SDEAL") == 0 and self.z("STP") == 0

    def mine(self):
        z = self.z
        a = [[z("SA", 15 * s + j) & 15 for j in range(sm.N)] for s in range(3)]
        stack = tuple((z("SQS", i) >> 4, z("SQS", i) & 15) for i in range(z("SQSP")))
        return (z("SST"), z("SKIND"), z("STCK"), z("SSEED") | z("SSEED", 1) << 8, a,
                [z("SCNT", i) for i in range(3)], [z("SPL", i) for i in range(3)],
                (z("SBI"), z("SBEND"), z("SBSW") != 0), (z("SII"), z("SIJ")),
                (z("SQLO"), z("SQHI"), z("SQK"), z("SQM"), stack))

    def theirs(self):
        m = self.model
        b, i, q = m.sorts
        return (m.state, m.kind, m.tck, m.dice.seed, [s.a for s in m.sorts], m.counts(), m.place,
                b.state(), i.state(), q.state())

    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        m.frame(*new)
        if not self.settled():
            return
        self.compared += 1
        mine, theirs = self.mine(), self.theirs()
        if mine != theirs and self.wrong is None:
            names = ("state", "kind", "clock", "dice", "shelves", "counts", "places", "bubble", "insertion", "quick")
            diff = [f"{n} {a}, the model's {b}" for n, a, b in zip(names, mine, theirs) if a != b]
            self.wrong = f"frame {self.lab.n}: " + "; ".join(diff)

    def press(self, stick="", fire=False, reset=False):
        """A push for 3 frames, then 3 let go."""
        for _ in range(3):
            self.frame(stick, fire, reset)
        for _ in range(3):
            self.frame()

    def frames(self, n):
        for _ in range(n):
            self.frame()

    def ok(self, what):
        self.r.append((self.wrong is None, what + f": the model's, every settled frame ({self.compared})"
                       + (f". NOT: {self.wrong}" if self.wrong else "")))
        self.wrong = None
        self.compared = 0

    def idle(self):
        z = self.z
        return self.settled() and not (z("SCLR") or z("SHELP") or z("SBD") or z("STXT"))

    def drawn(self, what):
        for _ in range(300):
            if self.idle():
                break
            self.frame()
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(sm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        if lit != dots(want) | self.model.bars():
            diff = lit ^ (dots(want) | self.model.bars())
            bad.append(f"{len(diff)} dots differ from the model's, such as {sorted(diff)[:4]}")
        if any(self.z("SA", i) >> 4 != self.z("SA", i) & 15 for i in range(45)):
            bad.append("a bar's drawn worth is not its worth")
        self.r.append((not bad, what + ": every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    def race(self):
        """Fire, and run until the race is over."""
        self.press(fire=True)
        for _ in range(sm.TICK * 110):
            if self.model.state == sm.DONE:
                break
            self.frame()


def main():
    g = Room()
    lab, r = g.lab, g.r
    map_spec.enter(lab, ITEM + 1)
    lab.frames(40)
    page = [lab.text(row, G) for row in rooms.rows(ITEM)]
    r.append((lab.z("room") == lab.sym["ROOM_SR"] and page == rooms.page(ITEM),
              f"from the station's list, it opens on its help page: {page[0].strip()!r} ... {page[-1].strip()!r}"))

    lab.frame(fire=True)                             # fire: into the room
    g.model = sm.Room(lab.z("frame"))
    r.append((lab.z("SST") == sm.READY, "fire, and the room starts"))
    g.frames(3)
    g.drawn("the first shelf, shuffled")
    g.ok("dealing it")

    g.race()
    g.drawn("a shuffled race, over")
    c, p = g.model.counts(), g.model.place
    r.append((g.model.state == sm.DONE and lab.text(64, G) == g.model.status(),
              f"shuffled: bubble {c[0]}, insertion {c[1]}, quicksort {c[2]}: {lab.text(64, G).strip()!r}"))
    g.ok("a shuffled race")

    g.press("D")                                     # nearly sorted
    g.drawn("a nearly sorted shelf")
    g.press(fire=True)
    g.frames(sm.TICK * 10 + 3)
    g.press(fire=True)                               # pause in the middle
    g.drawn("paused in the middle of the race")
    g.frames(30)
    r.append((lab.z("SST") == sm.PAUSED and lab.text(64, G) == sm.STATUS[sm.PAUSED], "paused, nothing moves"))
    g.race()
    g.drawn("a nearly sorted race, over")
    c, p = [lab.z("SCNT", i) for i in range(3)], [lab.z("SPL", i) for i in range(3)]
    r.append((p[1] == 1 and p[2] == 3 and c[1] < 20 and c[2] > 4 * c[1],
              f"nearly sorted, on the cartridge: insertion {c[1]} and first, bubble {c[0]}, quicksort {c[2]} and last"))
    g.ok("a nearly sorted race, paused once")

    g.press("D")                                     # backwards
    g.race()
    g.drawn("a backwards race, over")
    c = [lab.z("SCNT", i) for i in range(3)]
    r.append((c == [105, 105, 105] and lab.text(64, G) == sm.TIE3,
              f"backwards, on the cartridge: {c}, {lab.text(64, G).strip()!r}"))
    g.ok("a backwards race")

    g.press("D")                                     # down from backwards: round to shuffled
    g.drawn("down from backwards")
    r.append((lab.text(72, G) == sm.KNOB[0], f"down from backwards is shuffled: {lab.text(72, G).strip()!r}"))
    g.press("U")                                     # and up from shuffled: round to backwards
    g.drawn("up from shuffled")
    r.append((lab.text(72, G) == sm.KNOB[2], f"up from shuffled is backwards: {lab.text(72, G).strip()!r}"))
    g.press("D")
    g.press(fire=True)
    g.frames(sm.TICK * 20)
    g.press(reset=True)                              # RESET in the middle of a race: dealt again
    g.drawn("RESET in the middle of a race")
    g.ok("the knob, RESET")

    rnd = random.Random(1977)
    for i in range(150):
        k = rnd.random()
        if k < 0.3:
            g.press(fire=True)
        elif k < 0.4:
            g.press(reset=True)
        elif k < 0.6:
            g.press(rnd.choice("UD"))
        g.frames(rnd.randrange(1, 40))
        if i % 50 == 49:
            g.drawn(f"after {i + 1} random pushes ({sm.KINDS[g.model.kind].lower()}, counts {g.model.counts()})")
    g.ok("150 random pushes")

    lab.finish(r)
    res, _ = sm.checks()
    r.extend(res)
    report(r)


if __name__ == "__main__":
    main()
