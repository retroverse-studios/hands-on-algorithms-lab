"""Check Settings in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_set.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/set_model.py is given the same pushes. After each push the kit's
variable flicker must be the model's, and once the page is drawn, every
dot of the picture must be the model's: the page and the mark on the
choice. The choice must last through SELECT and into another room, and
every frame must be 262 lines whichever way the picture is drawn.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import set_model as sm              # noqa: E402
import rooms                        # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym")


def dots(lines):
    lit = set()
    for row, text in lines:
        for c, ch in enumerate(text):
            for y, bits in enumerate(G[ch]):
                lit |= {(4 * c + x, row + y) for x, b in enumerate(bits) if b == "#"}
    return lit


def main():
    lab = Lab(ROM, SYM)
    r = []
    m = sm.Room()

    def drawn(what):
        lab.frames(30)
        want = m.lines()
        ok = lab.z("flicker") == m.flicker
        bad = [f"row {row} reads {lab.text(row, G)!r}, the model's {text!r}"
               for row, text in want if lab.text(row, G) != text]
        lit = lab.picture()
        if lit != dots(want):
            bad.append(f"{len(lit ^ dots(want))} dots differ from the model's")
        r.append((ok and not bad, f"{what}: flicker {lab.z('flicker')}, the model's {m.flicker}; every dot the model's"
                  + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    lab.frames(40)
    r.append((lab.z("flicker") == sm.LINES, "at power on the picture is drawn in lines"))
    for _ in range(sm.ITEM):
        lab.press("D")
    lab.press(fire=True)
    r.append((lab.z("room") == lab.sym["ROOM_SET"], "the menu's eleventh entry opens Settings"))
    drawn("its page, the mark on LINES")

    for stick in ("D", "D", "U", "U", "D", "L", "R"):
        lab.press(stick)
        m.press(stick)
        drawn(f"after {stick}")
    lab.press(fire=True)
    lab.press(reset=True)
    drawn("fire and RESET change nothing")

    lab.press(select=True)
    lab.frames(40)
    r.append((lab.z("room") == 0 and lab.z("flicker") == sm.FLICKER, "SELECT: back to the menu, still flicker"))
    for _ in range(8):
        lab.press("D")
    lab.press(fire=True)
    lab.frames(10)
    lab.frame(fire=True)
    lab.frames(120)
    r.append((lab.z("room") == lab.sym["ROOM_TW"] and lab.z("flicker") == sm.FLICKER,
              "into Tower of discs, still flicker"))

    lab.press(select=True)
    lab.frames(40)
    for _ in range(sm.ITEM):
        lab.press("D")
    lab.press(fire=True)
    m = sm.Room(sm.FLICKER)
    drawn("Settings again: the mark on FLICKER")
    lab.press("U")
    m.press("U")
    drawn("up: back to lines")

    lab.finish(r)
    r.extend(sm.checks())
    report(r)


if __name__ == "__main__":
    main()
