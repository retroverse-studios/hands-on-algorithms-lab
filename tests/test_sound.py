"""Check the cartridge's sound in the kit's cycle-exact 6507 (decision 26).

    python3 tests/test_sound.py        (after make)

Sound is not in the rooms' models: what is checked here is that it is made
where it should be and stops when it should. One sound at a time plays on
channel 1, its frames counted in SNDT (src/cart_sound.inc). After every
frame, in the map and in every room: if SNDT is 0, channel 1 is quiet; if
not, it is at SND_VOL. Then the map must make its footstep and its note as
a list opens, and every room the sounds of its moments, each heard as the
tone and pitch it was given.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
import map_spec                     # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")
VOL = 6
CLICK, STEP, CHIME, BUZZ = (8, 2), (8, 28), (4, 12), (1, 24)

# Each room: its number's name, what to push, how long to play, and the sounds it must make
# (a tone and pitch; None for "any note"). "F" is fire pressed every so many frames.
ROOMS = [
    ("ROOM_SR", 1, 900, [(4, 10), (4, 14), (4, 18)]),     # a note for each place: 1st, 2nd, 3rd
    ("ROOM_BS", 25, 900, [CHIME]),                        # fire and nothing else: found
    ("ROOM_PB", 400, 900, [CLICK, BUZZ]),                 # greedy takes; RESET's things, greedy loses
    ("ROOM_ST", 0, 900, [CLICK, CHIME]),                  # flats come; done
    ("ROOM_QU", 0, 6000, [CHIME]),                        # closing time
    ("ROOM_CR", 0, 1500, [CLICK, BUZZ]),                  # coats hung; a clash
    ("ROOM_SW", 0, 900, [CLICK, CHIME]),                  # places settled; there
    ("ROOM_SQ", 1, 120, [CLICK]),                         # fire held: the pen
    ("ROOM_TW", 0, 1500, [CLICK, CHIME]),                 # discs moved; done
    ("ROOM_QJ", 0, 600, [CLICK, CHIME]),                  # jobs done; all done
    ("ROOM_DK", 0, 900, [CLICK, CHIME]),                  # trips; done
    ("ROOM_RD", 0, 900, [(4, 10), BUZZ, CHIME]),          # a road; a loop; joined
    ("ROOM_SV", 0, 900, [(4, 10), CHIME]),                # a prime; done
    ("ROOM_EU", 0, 300, [CLICK, CHIME]),                  # a cut; the tile
]


class Ear:
    def __init__(self, lab):
        self.lab = lab
        self.heard = set()
        self.wrong = None
        self.frames = 0

    def frame(self, **kw):
        lab = self.lab
        lab.frame(**kw)
        self.frames += 1
        t = lab.z("pDH", 1)
        tia, sym = lab.m.tia, lab.sym
        vol = tia[sym["AUDV1"]]
        if (vol != 0 if t == 0 else vol != VOL) and self.wrong is None:
            self.wrong = f"frame {lab.n}: SNDT {t}, AUDV1 {vol}"
        if vol:
            self.heard.add((tia[sym["AUDC1"]], tia[sym["AUDF1"]]))

    def press(self, **kw):
        for _ in range(3):
            self.frame(**kw)
        for _ in range(3):
            self.frame()


def main():
    r = []
    total = 0

    lab = Lab(ROM, SYM)                              # the map
    ear = Ear(lab)
    for _ in range(60):
        ear.frame()
    for _ in range(20):
        ear.frame(stick="L")
    walked = STEP in ear.heard
    for _ in range(20):
        ear.frame(stick="R")
    for _ in range(40):
        ear.frame()
    ear.press(fire=True)                             # at the station: the list
    for _ in range(20):
        ear.frame()
    listed = (4, 14) in ear.heard
    ear.press(stick="L")                             # back to the map
    for _ in range(20):
        ear.frame()
    back = (12, 14) in ear.heard
    r.append((walked and listed and back and ear.wrong is None,
              f"the map: a footstep as the walker moves {walked}, a note as a list opens {listed}, a lower one back {back}"
              + (f". NOT: {ear.wrong}" if ear.wrong else "")))
    total += ear.frames
    lab.finish(r)

    for name, push, frames, want in ROOMS:
        lab = Lab(ROM, SYM)
        room = lab.sym[name]
        map_spec.enter(lab, room)
        ear = Ear(lab)
        for _ in range(40):
            ear.frame()
        ear.press(fire=True)                         # into the room
        for _ in range(40):
            ear.frame()
        if name == "ROOM_PB":
            pass                                     # it packs at once
        elif name == "ROOM_SQ":
            for _ in range(30):
                ear.frame(fire=True)                 # the pen held down
        else:
            ear.press(fire=True)                     # start
        for k in range(frames):
            if push and name not in ("ROOM_SQ", "ROOM_PB") and k % push == push - 1:
                ear.press(fire=True)
            else:
                ear.frame()
        missing = [w for w in want if w not in ear.heard]
        ok = not missing and ear.wrong is None and lab.z("room") == room
        r.append((ok, f"{name[5:]}: heard {sorted(ear.heard)}" + (f". MISSING {missing}" if missing else "")
                  + (f". NOT: {ear.wrong}" if ear.wrong else "")))
        total += ear.frames
        lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
