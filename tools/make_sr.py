#!/usr/bin/env python3
"""Write Sorting race's tables and text into the ROM from its model.

    python3 tools/make_sr.py build/gen/sr_tab.inc

The shelf's size, the bars' sizes, the dice's masks and every line of text
are written down once, in sims/sr_model.py.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import sr_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.N == 15 and m.BAR_W == 2, "sr.inc keeps three shelves of fifteen in SA and draws bars two dots wide"
lines = [m.STATUS[m.READY], m.STATUS[m.RUN], m.STATUS[m.PAUSED], *m.WINS, m.TIE2, m.TIE3, *m.KNOB]
with open(sys.argv[1], "w") as f:
    f.write("; Sorting race's tables, from sims/sr_model.py by tools/make_sr.py. Do not edit.\n")
    f.write(f"SR_READY = {m.READY}\nSR_RUN = {m.RUN}\nSR_PAUSED = {m.PAUSED}\nSR_DONE = {m.DONE}\n")
    f.write(f"SR_TICK = {m.TICK}\nSR_NEARLY = {m.NEARLY_SWAPS}\nSR_CNT_ROW = {m.ROWS[1]}\nSR_NAME_ROW = {m.ROWS[0]}\n")
    f.write(f"SR_KNOB = {lines.index(m.KNOB[0])}\nSR_WIN = {lines.index(m.WINS[0])}\n")
    f.write(f"SrMask  .byte {b(m.MASK)}\n")
    f.write(f"SrCol   .byte {b(m.SHELF_X * s + m.BAR_W * j for s in range(3) for j in range(m.N))}\n")
    f.write(f"SrRows  .byte {b(m.BAR_DY * v for v in range(16))}\n")
    f.write(f"SrHigh  .byte {b(v << 4 for v in range(16))}\n")
    f.write("SrBit   .byte 1, 2, 4\n")
    f.write(f"SrBitN  .byte {b(255 - (1 << i) for i in range(8))}\n")
    f.write(f'SrPlace .byte "{"".join(m.PLACE)}"\n')
    f.write(f'SrNames .byte "{m.NAMES}"\n')
    f.write(f"SrLineLo .byte {b(f'<SrL{i}' for i in range(len(lines)))}\n")
    f.write(f"SrLineHi .byte {b(f'>SrL{i}' for i in range(len(lines)))}\n")
    for i, t in enumerate(lines):
        assert len(t) == 24
        f.write(f'SrL{i:<5} .byte "{t}"\n')
print("Sorting race's tables")
