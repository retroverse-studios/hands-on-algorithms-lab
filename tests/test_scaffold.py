"""Check the cartridge's frame in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_scaffold.py        (after make)

The menu's title and its pages, then every entry: fire opens its room, on
the page tools/rooms.py has for it, word for word (a built room's help
page, or what a room not built yet will be, or Settings' page), and SELECT goes back to the
menu. Every frame 262 lines.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import rooms                        # noqa: E402
import set_model                    # noqa: E402

LINE_ROWS = (24, 32, 40, 48)        # the menu's four entries a page


def main():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin"),
              os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym"))
    r = []
    n = len(rooms.ROOMS)
    pages = (n + 3) // 4
    lab.frames(40)
    r.append((lab.text(0, G) == rooms.TITLE, f"the menu's title: {lab.text(0, G)!r}"))
    shown = [lab.text(row, G).rstrip() for row in LINE_ROWS]
    want = [("> " if i == 0 else "  ") + rooms.ROOMS[i][0] for i in range(4)]
    r.append((shown == want, f"four rooms on its first page: {shown}"))
    r.append((lab.text(8, G) == f"UP OR DOWN   PAGE 1 OF {pages}", f"the hint: {lab.text(8, G)!r}"))

    for i in range(n):
        if i:
            lab.press("D")
            lab.frames(20)
        mark = lab.text(LINE_ROWS[i % 4], G).rstrip()
        lab.press(fire=True)
        lab.frames(60)
        page = [lab.text(row, G) for row in rooms.rows(i)]
        want = rooms.page(i)
        if i == set_model.ITEM:         # Settings marks its choice on its page
            want = [t for _, t in set_model.Room(lab.z("flicker")).lines()]
        r.append((lab.z("room") == lab.sym[rooms.room(i)] and page == want,
                  f"entry {i + 1}, {mark!r}: its page, {page[0].strip()!r} ... {page[-2].strip()!r}"))
        lab.press(select=True)
        lab.frames(40)
        if lab.z("room") != 0 or lab.text(0, G) != rooms.TITLE:
            r.append((False, f"SELECT from entry {i + 1} goes back to the menu"))
            break
        for _ in range(i):              # the menu opens at the first entry: back to this one
            lab.press("D")
        lab.frames(30)
    else:
        r.append((True, f"SELECT from each of the {n} goes back to the menu"))
    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
