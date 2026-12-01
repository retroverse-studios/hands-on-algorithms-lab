"""The map the cartridge opens on: four regions of rooms (decision 24).

    python3 sims/map_spec.py                    the checks
    python3 sims/map_spec.py OUT [preview.png]  and map_tables.inc, map_pic.inc in OUT

The map is the kit's (kit/KIT.md, "Opening on a map"), and so is its model,
kit/tools/map_model.py. This file is what is Hands-on Algorithms Lab's own:
the picture, the regions and their rooms, and the places. A walker moves
over the land; fire on a region lists its rooms.

    Town        Sorting and finding: Sorting race, Higher or lower, Cloakroom,
                The desk
    Market      Choosing well: Pack the bag, When to stop, One queue or many,
                Quick jobs first
    Mountains   Getting there: Shortest way home, Tower of discs, Cheapest roads
    Lake        Chance and codes: Fair shuffle, Squeeze the picture, The sieve,
                Euclid's tiles

The station lists every room A to Z, the signpost goes somewhere not yet
seen, and the aerial switches the picture between lines and flicker.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import map_model as mm              # noqa: E402
import rooms                        # noqa: E402

# A room's number is its place in tools/rooms.py, from 1 (src/main.asm).
NAMES = {i + 1: name for i, (name, _) in enumerate(rooms.ROOMS)}
R = {name: n for n, name in NAMES.items()}

REGIONS = [
    ("SORTING AND FINDING", [R["SORTING RACE"], R["HIGHER OR LOWER"], R["CLOAKROOM"], R["THE DESK"]]),
    ("CHOOSING WELL", [R["PACK THE BAG"], R["WHEN TO STOP"], R["ONE QUEUE OR MANY"], R["QUICK JOBS FIRST"]]),
    ("GETTING THERE", [R["SHORTEST WAY HOME"], R["TOWER OF DISCS"], R["CHEAPEST ROADS"]]),
    ("CHANCE AND CODES", [R["FAIR SHUFFLE"], R["SQUEEZE THE PICTURE"], R["THE SIEVE"], R["EUCLID'S TILES"]]),
]
TOWN, MARKET, MOUNTAINS, LAKE = range(4)


def line(pic, x0, y0, x1, y1, step=1):
    """A straight line of dots, every step-th lit."""
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(0, n + 1, step):
        pic.add((x0 + round(i * (x1 - x0) / n), y0 + round(i * (y1 - y0) / n)))


def house(pic, x, y, w=7):
    """A house of width w (odd), its floor at row y: a roof, walls, a door."""
    h = w // 2
    for i in range(h + 1):                          # the roof
        pic.add((x + h - i, y - 4 - h + i))
        pic.add((x + h + i, y - 4 - h + i))
    for yy in range(y - 4, y + 1):
        pic.add((x, yy))
        pic.add((x + w - 1, yy))
    line(pic, x, y - 4, x + w - 1, y - 4)
    pic.add((x + h, y))
    pic.add((x + h, y - 1))


def stall(pic, x, y):
    """A market stall, its counter at row y: a striped awning, two posts, the counter."""
    for xx in range(x, x + 9):
        pic.add((xx, y - 6))
        if xx % 2 == 0:
            pic.add((xx, y - 5))
    for yy in range(y - 4, y + 1):
        pic.add((x, yy))
        pic.add((x + 8, yy))
    line(pic, x, y - 1, x + 8, y - 1)


def peak(pic, x, y, h):
    """A mountain of height h, its foot centred on x at row y, snow on top."""
    for i in range(h + 1):
        pic.add((x - i, y - h + i))
        pic.add((x + i, y - h + i))
    for i in range(1, 3):
        for xx in range(x - i + 1, x + i):
            if (xx + i) % 2 == 0:
                pic.add((xx, y - h + i))


def build():
    pic = set()
    huts = {}

    def hut(room, x, y):
        mm.clear(pic, x - 2, y - 2, x + 2, y + 2)
        pic.update(mm.ring(x, y))
        huts[room] = (x, y)

    # The town: houses, top left.
    for x, y, w in ((2, 14, 7), (11, 14, 9), (22, 14, 7), (31, 14, 7)):
        house(pic, x, y, w)
    # The mountains: top right.
    for x, y, h in ((66, 24, 14), (84, 24, 11)):
        peak(pic, x, y, h)
    # The market: stalls, bottom left.
    for x, y in ((3, 46), (15, 46), (27, 46)):
        stall(pic, x, y)
    # The lake: an oval shore and a few waves, bottom middle.
    cx, cy, rx, ry = 54, 44, 14, 9
    for x in range(cx - rx - 1, cx + rx + 2):
        for y in range(cy - ry - 1, cy + ry + 2):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 0.85 <= d <= 1.08:
                pic.add((x, y))
    for x, y in ((46, 40), (56, 38), (60, 48), (48, 49)):
        pic.update({(x, y + 1), (x + 1, y), (x + 2, y + 1), (x + 3, y)})
    # The huts.
    hut(R["SORTING RACE"], 5, 20)
    hut(R["HIGHER OR LOWER"], 14, 20)
    hut(R["CLOAKROOM"], 23, 20)
    hut(R["THE DESK"], 32, 20)
    hut(R["PACK THE BAG"], 5, 36)
    hut(R["WHEN TO STOP"], 14, 36)
    hut(R["ONE QUEUE OR MANY"], 23, 36)
    hut(R["QUICK JOBS FIRST"], 32, 36)
    hut(R["SHORTEST WAY HOME"], 66, 19)
    hut(R["TOWER OF DISCS"], 85, 20)
    hut(R["CHEAPEST ROADS"], 76, 8)
    hut(R["FAIR SHUFFLE"], 51, 44)
    hut(R["SQUEEZE THE PICTURE"], 61, 42)
    hut(R["THE SIEVE"], 44, 44)
    hut(R["EUCLID'S TILES"], 56, 49)
    # The labels.
    mm.text(pic, "TOWN", 11, 26)
    mm.text(pic, "MOUNTAINS", 57, 26)
    mm.text(pic, "MARKET", 7, 50)
    mm.text(pic, "LAKE", 47, 56)
    # The signpost: a post and two boards, between the town and the mountains.
    for y in range(8, 24):
        pic.add((46, y))
    line(pic, 41, 10, 50, 10)
    line(pic, 41, 13, 50, 13)
    pic.update({(40, 11), (40, 12), (51, 11), (51, 12), (42, 11), (42, 12), (49, 11), (49, 12)})
    line(pic, 41, 10, 41, 13)
    line(pic, 50, 10, 50, 13)
    mm.text(pic, "?", 44, 16)
    # The aerial: a mast with its rungs, and its waves.
    for y in range(36, 46):
        pic.add((79, y))
        pic.add((81, y))
    for y in range(36, 46, 3):
        pic.add((80, y))
    pic.update({(79, 35), (80, 34), (81, 35)})
    for d in (3, 5):
        pic.update({(80 - d, 35 - d // 2), (80 + d, 35 - d // 2), (80 - d, 37 - d // 2), (80 + d, 37 - d // 2)})
    # The station: a platform, rails and a little building, bottom right.
    for x in range(74, 96):
        pic.add((x, 63))
        if x % 3 == 0:
            pic.add((x, 62))
        pic.add((x, 61))
        pic.add((x, 57))
    for y in range(48, 57):
        pic.add((84, y))
        pic.add((94, y))
    line(pic, 84, 48, 94, 48)
    line(pic, 85, 47, 93, 47)
    pic.update(mm.ring(89, 52))                     # its clock
    pic.add((89, 51))
    return pic, huts


ART, HUTS = build()
SPEC = mm.Spec(
    title="HANDS-ON ALGORITHMS LAB",
    names=NAMES,
    regions=REGIONS,
    art=ART, huts=HUTS,
    boxes=[(1, 1, 37, 30), (1, 32, 37, 62), (55, 1, 94, 31), (39, 33, 70, 62),
           (72, 47, 95, 63), (39, 5, 53, 22), (73, 32, 88, 45)],
    start=(78, 53),
    walker=[(0, 0), (-1, 1), (0, 1), (1, 1), (-1, 2), (1, 2)],
    limits=(1, 94, 1, 61),
    places=(("STATION: EVERY ROOM", "FIRE: THE LIST, A TO Z"),
            ("SIGNPOST: SOMEWHERE NEW", "FIRE: A ROOM NOT SEEN"),
            ("AERIAL: THE PICTURE", ("LINES. FIRE: FLICKER", "FLICKER. FIRE: LINES"))),
)


def enter(lab, room):
    """Into `room` from power on, as a teacher would: fire at the station,
    where the walker starts, down its list A to Z to the room, and fire."""
    lab.frames(60)                                  # the map drawn
    lab.press(fire=True)
    lab.frames(20)                                  # the list open
    for _ in range(SPEC.az.index(room)):
        lab.press("D")
    lab.press(fire=True)


if __name__ == "__main__":
    bad = [t for ok, t in mm.checks(SPEC) if not ok]
    for ok, t in mm.checks(SPEC):
        print(("ok    " if ok else "FAIL  ") + t)
    if len(sys.argv) > 1:
        out = sys.argv[1]
        os.makedirs(out, exist_ok=True)
        mm.write(SPEC, os.path.join(out, "map_tables.inc"), os.path.join(out, "map_pic.inc"), "sims/map_spec.py")
        if len(sys.argv) > 2:
            mm.preview(sys.argv[2], mm.Map(SPEC).picture())
    sys.exit(1 if bad else 0)
