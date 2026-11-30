"""The rooms planned for the cartridge, and their menu and help pages.

    python3 tools/rooms.py OUT_FOLDER     writes cart_menu.inc and help.inc there

One place for the menu's names and each room's page, so the cartridge and
its test read the same words. Until a room is built its entry opens Soon,
which shows the page below. When a room is built, it gets its own room
number in src/cart_rooms.inc, and an entry in BUILT here: the name of that
number, and a help page saying how to play, which the room shows first.
"""
import os, sys

TITLE = " HANDS-ON ALGORITHMS LAB"
NOT_YET = ("NOT BUILT YET", "SELECT FOR THE MENU")
ROWS = (0, 16, 24, 32, 40, 56, 72)      # where a Soon page's seven lines go
HELP_ROWS = (0, 16, 24, 32, 48, 56, 64) # and a built room's: three lines on it, three on how to play

# (the menu's name, four lines saying what the room will be)
ROOMS = [
    ("SORTING RACE", ("BUBBLE, INSERTION AND", "QUICK SORT THE SAME", "SHELF SIDE BY SIDE,", "COUNTING EVERY COMPARE.")),
    ("HIGHER OR LOWER", ("FIND ONE WORD IN A", "MILLION. HALVE THE", "PAGES EACH GUESS: 20", "GUESSES AT MOST.")),
    ("PACK THE BAG", ("WHAT IN THE BAG IS", "WORTH MOST? GRAB THE", "BEST VALUE FIRST, THEN", "SEE WHAT THE BEST IS.")),
    ("WHEN TO STOP", ("FLATS COME ONE AT A", "TIME. SAY NO OR TAKE", "IT. LOOK AT 37% FIRST,", "THEN TAKE A BETTER ONE.")),
    ("ONE QUEUE OR MANY", ("SHOPPERS ARRIVE AT", "RANDOM. ONE LINE FOR", "FOUR TILLS, OR A LINE", "EACH: WHICH WAITS LESS?")),
    ("CLOAKROOM", ("HANG A COAT ON THE PEG", "ITS TICKET SAYS, AND", "FIND IT AGAIN AT ONCE.", "THAT IS HASHING.")),
    ("SHORTEST WAY HOME", ("A MAP OF ROADS. SPREAD", "OUT FROM HOME, NEAREST", "FIRST, AND EVERY ROUTE", "FOUND IS THE SHORTEST.")),
    ("SQUEEZE THE PICTURE", ("A PICTURE AS RUNS: 12", "DARK, 3 LIGHT, 7 DARK.", "DRAW, AND WATCH IT", "SHRINK, OR GROW.")),
    ("TOWER OF DISCS", ("MOVE THE TOWER A DISC", "AT A TIME, NEVER BIG", "ON SMALL. ONE DISC MORE", "DOUBLES THE MOVES.")),
    ("FAIR SHUFFLE", ("SHUFFLE A DECK TEN", "THOUSAND TIMES. THE", "OBVIOUS WAY FAVOURS", "SOME ORDERS. COUNT THEM.")),
    ("SETTINGS", ("LINES OR FLICKER.", "", "", "")),
]

# The rooms built: their place on the menu, the name of their room number in
# src/main.asm, and six lines under the title.
BUILT = {
    0: ("ROOM_SR", ("BUBBLE, INSERTION AND", "QUICK SORT, ONE COMPARE", "A TICK EACH. WHO WINS?",
                    "UP, DOWN: THE SHELF.", "RESET: DEAL IT AGAIN.", "FIRE: START THE RACE.")),
    1: ("ROOM_BS", ("A WORD IS ON ONE PAGE OF", "A MILLION. GUESS, AND I", "SAY HIGHER OR LOWER.",
                    "LEFT, RIGHT: WHERE.", "UP, DOWN: BOOK SIZE.", "FIRE: GUESS THERE.")),
    2: ("ROOM_PB", ("GREEDY TAKES THE BEST", "VALUE FOR ITS WEIGHT", "FIRST. IS THAT BEST?",
                    "UP, DOWN: BAG SIZE.", "RESET: THE FIRST THINGS.", "FIRE: NEW THINGS.")),
    3: ("ROOM_ST", ("FLATS COME ONE BY ONE.", "SAY NO TO THE FIRST FEW,", "THEN TAKE A BETTER ONE.",
                    "UP, DOWN: FLATS.", "LEFT, RIGHT: HOW LONG.", "FIRE: GO. HOLD: NONSTOP.")),
    4: ("ROOM_QU", ("SAME SHOPPERS, 2 SHOPS.", "TOP: ONE LINE FOR ALL.", "BELOW: A LINE A TILL.",
                    "UP, DOWN: HOW BUSY.", "LEFT, RIGHT: HOW FAST.", "FIRE: OPEN, OR PAUSE.")),
    5: ("ROOM_CR", ("A NAME GIVES ITS COAT A", "PEG. HOW MANY COATS TILL", "TWO WANT ONE? GUESS.",
                    "UP, DOWN: HOW MANY PEGS.", "LEFT, RIGHT: NONSTOP.", "FIRE: HANG COATS.")),
    7: ("ROOM_SQ", ("A PICTURE AS RUNS: 12", "DARK, 3 LIGHT, 7 DARK...", "HOW SMALL DOES IT GET?",
                    "STICK: MOVE. FIRE: DRAW.", "FIRE ON A DOT: RUB OUT.", "RESET: ANOTHER PICTURE.")),
    6: ("ROOM_SW", ("SPREAD FROM HOME, THE", "NEAREST PLACE FIRST, TO", "FIND THE SHORTEST WAY.",
                    "STICK: WHERE TO GO.", "FIRE: SPREAD, OR PAUSE.", "RESET: A NEW TOWN.")),
    8: ("ROOM_TW", ("MOVE THE TOWER TO THE", "RIGHT, A DISC AT A TIME,", "NEVER BIG ON SMALL.",
                    "UP, DOWN: DISCS.", "LEFT, RIGHT: HOW FAST.", "FIRE: START, OR PAUSE.")),
    10: ("ROOM_SET", ("THE PICTURE IS DRAWN IN", "  LINES: ALL, EACH FRAME", "  FLICKER: HALF A FRAME",
                      "FLICKER NEEDS A 60 HZ", "SCREEN, OR HALF IS LOST.", "UP, DOWN: CHOOSE.")),
    9: ("ROOM_FS", ("SHUFFLE 3 CARDS 10,000", "TIMES. THE OBVIOUS WAY:", "SWAP EACH WITH ANY CARD.",
                    "LEFT, RIGHT: AN ORDER.", "RESET: COUNT AGAIN.", "FIRE: SHUFFLE, OR PAUSE.")),
}


def check(s, n, what):
    if len(s) > n or any(not 32 <= ord(c) <= 95 for c in s):
        sys.exit(f"{what}: {s!r} is over {n} characters or has one the font lacks")
    return s


def page(i):
    name, lines = ROOMS[i]
    if i in BUILT:
        lines = BUILT[i][1]
    else:
        lines = lines + NOT_YET
    return [check(name.center(24), 24, "title")] + [check(l, 24, name).ljust(24) for l in lines]


def rows(i):
    return HELP_ROWS if i in BUILT else ROWS


def room(i):
    """The name of the room number entry i opens."""
    return BUILT[i][0] if i in BUILT else "ROOM_SOON"


def menu_name(i):
    return check(ROOMS[i][0], 22, "menu name").ljust(22)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    n = len(ROOMS)
    with open(os.path.join(out, "cart_menu.inc"), "w") as f:
        f.write("; Written by tools/rooms.py. The menu's title (24 characters) and its entries (22).\n")
        f.write(f'MenuTitle .byte "{check(TITLE, 24, "title").ljust(24)}"\n')
        f.write("ItemLo  .byte " + ", ".join(f"<I{i}" for i in range(n)) + "\n")
        f.write("ItemHi  .byte " + ", ".join(f">I{i}" for i in range(n)) + "\n")
        f.write("MenuRoom .byte " + ", ".join(room(i) for i in range(n)) + "\n")
        for i in range(n):
            f.write(f'I{i:<6} .byte "{menu_name(i)}"\n')
        f.write(f"        IF NITEMS != {n}\n            ECHO \"NITEMS is not {n}, the rooms in tools/rooms.py\"\n            ERR\n        ENDIF\n")
    with open(os.path.join(out, "help.inc"), "w") as f:
        f.write("; Written by tools/rooms.py. A help page for each menu entry, in its order:\n")
        f.write("; seven picture rows, then seven lines of 24 characters.\n")
        f.write("HelpLo  .byte " + ", ".join(f"<Help{i}" for i in range(n)) + "\n")
        f.write("HelpHi  .byte " + ", ".join(f">Help{i}" for i in range(n)) + "\n")
        for i in range(n):
            f.write(f"Help{i}\n        .byte " + ", ".join(str(r) for r in rows(i)) + "\n")
            for line in page(i):
                f.write(f'        .byte "{line}"\n')


if __name__ == "__main__":
    main()
