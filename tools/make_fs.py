#!/usr/bin/env python3
"""Write Fair shuffle's tables and text into the ROM from its model.

    python3 tools/make_fs.py build/gen/fs_tab.inc

The orders, the bars' places, the run's length and every line of text are
written down once, in sims/fs_model.py.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import fs_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.BAR_X == 16 and m.BAR_W == 11, "fs.inc draws a bar as a whole byte and three dots of the next"
assert m.REFRESH > 0 and m.RUNS < 65536
# the text: (row, column, characters). 0-8 are drawn once; 9-12 change.
pieces = [(m.ROWS[0], 0, m.TOP[:12]), (m.ROWS[0], 12, m.TOP[12:]),
          (m.ROWS[1], 0, m.LABELS[:12]), (m.ROWS[1], 12, m.LABELS[12:]),
          (m.ROWS[2], 0, m.BOTTOM[:12]), (m.ROWS[2], 12, m.BOTTOM[12:]),
          (m.ROWS[3], 0, None), (m.ROWS[3], 16, f"OF {m.RUNS}"), (m.ROWS[4], 16, " FY "),
          (m.ROWS[3], 10, None), (m.ROWS[4], 0, None), (m.ROWS[4], 12, None), (m.ROWS[4], 20, None)]
CHANGING = {6: ("FsWord", 10), 9: ("FBUF", 6), 10: ("FsKnob", 12), 11: ("FBUF+1", 4), 12: ("FBUF+1", 4)}   # where the changing pieces come from
lens = [len(t) if t else CHANGING[i][1] for i, (_, _, t) in enumerate(pieces)]
ptr = [f"FsT{i}" if t else CHANGING[i][0] for i, (_, _, t) in enumerate(pieces)]
with open(sys.argv[1], "w") as f:
    f.write("; Fair shuffle's tables, from sims/fs_model.py by tools/make_fs.py. Do not edit.\n")
    f.write(f"FS_READY = {m.READY}\nFS_RUN = {m.RUN}\nFS_PAUSED = {m.PAUSED}\nFS_DONE = {m.DONE}\n")
    f.write(f"FS_RUNS = {m.RUNS}\nFS_REFRESH = {m.REFRESH}\nFS_BAR_MAX = {m.BAR_MAX}\n")
    f.write(f"FS_OBV_BASE = {m.OBV_BASE}\nFS_FY_BASE = {m.FY_BASE}\nFS_FAIR = {m.fair_row()}\n")
    f.write(f"FS_CUR_ROW = {m.CUR_ROW}\nFS_CUR_DX = {m.CUR_DX}\nFS_NFIX = 11\n")
    f.write(f"FS_STEP_LO = {m.STEP & 255}\nFS_STEP_HI = {m.STEP >> 8}\n")
    # the order three cards are in, from the first two: ORDERS index of a0 * 3 + a1
    ordt = [m.ORDERS.index("ABC"[a0] + "ABC"[a1] + "ABC"[3 - a0 - a1]) if a0 != a1 else 0 for a0 in range(3) for a1 in range(3)]
    f.write(f"FsOrd   .byte {b(ordt)}\n")
    f.write("FsCardI .byte 0, 1, 2, 2, 1          ; the card each roll of a pair swaps: the obvious way's three, then Fisher-Yates's two\n")
    f.write("FsMaskS .byte 3, 3, 3, 3, 1          ; and the bits it keeps of a roll\n")
    f.write("FsMaxS  .byte 2, 2, 2, 2, 1          ; and the most it may be\n")
    f.write(f"FsPRow  .byte {b(p[0] for p in pieces)}\n")
    f.write(f"FsPCol  .byte {b(p[1] for p in pieces)}\n")
    f.write(f"FsPLen  .byte {b(lens)}\n")
    f.write(f"FsPLo   .byte {b(f'<({q})' for q in ptr)}\n")
    f.write(f"FsPHi   .byte {b(f'>({q})' for q in ptr)}\n")
    for i, (_, _, t) in enumerate(pieces):
        if t:
            f.write(f'FsT{i:<5} .byte "{t}"\n')
    f.write(f"FS_NOISE_C = {m.RIFFLE[0]}\nFS_NOISE_F = {m.RIFFLE[1]}\nFS_NOISE_V = {m.RIFFLE[2]}\nFS_NOISE_N = {m.RIFFLE[3]}\n")
    f.write("FsWord\n")
    for st in (m.READY, m.RUN, m.PAUSED, m.DONE):
        assert len(m.WORD[st]) == 10 and st == (m.READY, m.RUN, m.PAUSED, m.DONE).index(st) + 1
        f.write(f'        .byte "{m.WORD[st]}"\n')
    f.write("FsKnob\n")
    for o in m.ORDERS:
        f.write(f'        .byte "{o} OBVIOUS "\n')
print("Fair shuffle's tables")
