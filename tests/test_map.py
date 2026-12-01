"""Check the map, room 0, in the cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_map.py        (after make)

The map is the kit's (kit/KIT.md, "Opening on a map"), its picture and
regions sims/map_spec.py. The kit's kit/tools/maptest.py walks it beside the
kit's model: every region and its list both ways round, into a room from
each and back with SELECT, the signpost, the aerial, every room from the
station's list, the corners and RESET. After every push every dot, both
text lines, the cursor and the rooms visited must be the model's. Then
every room, entered from the station's list, opens on its help page.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from maptest import MapTest         # noqa: E402
from make_font import G             # noqa: E402
import map_spec                     # noqa: E402
import rooms                        # noqa: E402


def main():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-algorithms-lab.bin"),
              os.path.join(ROOT, "build", "hands-on-algorithms-lab.sym"))
    t = MapTest(lab, map_spec.SPEC)
    try:
        t.tour()
    except Exception:
        print("stopped at frame", lab.n, "room", t.z("room"), "job", t.z("MJOB"), "screen", t.z("MSCREEN"),
              "walker", t.z("MAPX"), t.z("MAPY"), "model", t.m.screen, t.m.bx, t.m.by)
        raise
    r = t.results
    pages = []
    spec = map_spec.SPEC
    for room in spec.az:
        t.walk(*spec.middle(spec.ALL))              # the station's list, down to the room
        t.push("F")
        while spec.az[t.m.sel] != room:
            t.push("D")
        lab.press(fire=True)
        t.m.fire()
        lab.frames(60)
        i = room - 1
        page = [lab.text(row, G) for row in rooms.rows(i)]
        if lab.z("room") != room or lab.z("room") != lab.sym[rooms.room(i)] or page != rooms.page(i):
            pages.append(f"{rooms.ROOMS[i][0]}: room {lab.z('room')}, {page[0].strip()!r}")
        lab.press(select=True)
        t.m.open()
        t.settle()
    r.append((not pages, f"each of the {len(map_spec.SPEC.az)} rooms, from the station's list, opens on its help page"
              + ("" if not pages else ". NOT: " + "; ".join(pages[:3]))))
    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
