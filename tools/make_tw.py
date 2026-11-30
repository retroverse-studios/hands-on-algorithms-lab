#!/usr/bin/env python3
"""Write Tower of discs' tables and text into the ROM from its model.

    python3 tools/make_tw.py build/gen/tw_tab.inc

The pegs' places, the speeds and every word of text are written down once,
in sims/tw_model.py.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import tw_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.MAX == 15 and m.DISC_PITCH == 3 and len(m.SPEEDS) == 4
with open(sys.argv[1], "w") as f:
    f.write("; Tower of discs' tables, from sims/tw_model.py by tools/make_tw.py. Do not edit.\n")
    f.write(f"TW_READY = {m.READY}\nTW_RUN = {m.RUN}\nTW_PAUSED = {m.PAUSED}\nTW_DONE = {m.DONE}\n")
    f.write(f"TW_START = {m.START}\nTW_START_SPEED = {m.START_SPEED}\nTW_BASE_ROW = {m.BASE_ROW}\nTW_POLE_TOP = {m.POLE_TOP}\n")
    f.write(f"TW_REFRESH = {m.REFRESH}\n")
    f.write(f"TwPegX  .byte {b(m.PEG_X)}\n")
    f.write(f"TwPeriod .byte {b(p for _, p in m.SPEEDS)}\n")
    f.write(f"TwRow   .byte {b(m.disc_rows(level)[0] for level in range(m.MAX))}   ; a disc's top row at each level\n")
    f.write(f"TwTextRow .byte {b(r for r in m.ROWS for _ in (0, 1))}   ; each half line's row\n")
    tot = [m.moves(n) for n in range(m.MAX + 1)]
    f.write(f"TwTotLo .byte {b(t & 255 for t in tot)}\nTwTotHi .byte {b(t >> 8 for t in tot)}\n")
    f.write('TwHalf1 .byte "1 A SECOND: "\n')
    f.write("TwTime\n" + "".join(f'        .byte "{m.at_one_a_second(m.moves(n)).ljust(12)}"\n' for n in range(1, m.MAX + 1)))
    f.write("TwStatus\n" + "".join(f'        .byte "{m.STATUS[s]}"\n' for s in (m.READY, m.RUN, m.PAUSED)))
    f.write(f'        .byte "{m.DONE_LINE.ljust(24)}"\n')
    f.write("TwSpeed\n" + "".join(f'        .byte "{name.ljust(12)}"\n' for name, _ in m.SPEEDS))
    f.write('TwDiscs .byte " DISCS      "\n')
    f.write('TwOf   .byte " OF "\n')
print("Tower of discs' tables")
