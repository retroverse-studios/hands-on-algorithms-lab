#!/usr/bin/env python3
"""Write One queue or many's tables and text into the ROM from its model.

    python3 tools/make_qu.py build/gen/qu_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import qu_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.TILLS == 4 and m.ROOM == 16 and len(m.SERVE) == 16 and m.SEEN * 3 + 12 <= 96
with open(sys.argv[1], "w") as f:
    f.write("; One queue or many's tables, from sims/qu_model.py by tools/make_qu.py. Do not edit.\n")
    f.write(f"QU_READY = {m.READY}\nQU_RUN = {m.RUN}\nQU_PAUSED = {m.PAUSED}\nQU_DONE = {m.DONE}\n")
    f.write(f"QU_START_LEVEL = {m.START_LEVEL}\nQU_START_SPEED = {m.START_SPEED}\nQU_DAY = {m.DAY}\n")
    f.write(f"QU_ROOM = {m.ROOM}\nQU_SEEN = {m.SEEN}\nQU_REFRESH = {m.REFRESH}\n")
    f.write(f"QuChance .byte {b(m.CHANCE)}\n")
    f.write(f"QuPeriod .byte {b(p for _, p in m.SPEEDS)}\n")
    f.write(f"QuServe .byte {b(m.SERVE)}\n")
    packed = [m.KIND[2 * j] | m.KIND[2 * j + 1] << 4 for j in range(128)]   # two kinds a byte, the even one low
    f.write("QuKind\n" + "".join(f"        .byte {b(packed[i:i + 16])}\n" for i in range(0, 128, 16)))
    rows = (m.ROWS[0], m.ROWS[1], m.ROWS[2], m.ROWS[2], m.ROWS[3], m.ROWS[3], m.ROWS[4], m.ROWS[4])
    f.write(f"QuTextRow .byte {b(rows)}\nQuTextCol .byte 16, 16, 6, 12, 0, 12, 0, 12\n")
    f.write("QuStatus\n" + "".join(f'        .byte "{m.STATUS[s].ljust(24)}"\n' for s in (m.READY, m.RUN, m.PAUSED)))
    f.write("".join(f'        .byte "{v.ljust(24)}"\n' for v in m.VERDICT))
    f.write("QuSpeed\n" + "".join(f'        .byte "{n.ljust(12)}"\n' for n, _ in m.SPEEDS))
    f.write("QuLevelT\n" + "".join(f'        .byte "{(str(lv) + "% BUSY").ljust(12)}"\n' for lv in m.LEVELS))
    # the words that do not change, drawn once after clearing: text, row, column
    fixed = (("FOUR LINES  WAIT", m.ROWS[1], 0), ("ONE LINE    WAIT", m.ROWS[0], 0), ("MINUTE", m.ROWS[2], 0), ("PEOPLE", m.ROWS[2], 18))
    off = [sum(len(t) for t, _, _ in fixed[:i]) for i in range(len(fixed))]
    f.write('QuLabels .byte "' + "".join(t for t, _, _ in fixed) + '"\n')
    f.write(f"QuLabOff .byte {b(off)}\nQuLabLen .byte {b(len(t) for t, _, _ in fixed)}\n")
    f.write(f"QuLabRow .byte {b(r for _, r, _ in fixed)}\nQuLabCol .byte {b(c for _, _, c in fixed)}\n")
print("One queue or many's tables")
