#!/usr/bin/env python3
"""Write Higher or lower's tables and text into the ROM from its model.

    python3 tools/make_bs.py build/gen/bs_tab.inc

The books' sizes, the dice's masks, where each line goes and every word of
text are written down once, in sims/bs_model.py.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import bs_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.SLOTS == 16 and m.LOG == 6 and len(m.ROWS) == 10 and max(m.SIZES) < 10_000_000
POW = [10 ** p for p in range(6, 0, -1)]
with open(sys.argv[1], "w") as f:
    f.write("; Higher or lower's tables, from sims/bs_model.py by tools/make_bs.py. Do not edit.\n")
    f.write(f"BS_READY = {m.READY}\nBS_FOUND = {m.FOUND}\nBS_MIDDLE = {m.MIDDLE}\nBS_NSIZES = {len(m.SIZES)}\n")
    f.write(f"BS_BAR_ROW = {m.BAR_ROW}\nBS_TICK_TOP = {m.TICK_TOP}\nBS_BIG_TOP = {m.BIG_TOP}\nBS_END_BOTTOM = {m.END_BOTTOM}\n")
    f.write(f"BS_CUR_ROW = {m.CUR_ROW}\nBS_SLOT_X = {m.SLOT_X}\nBS_START = {m.START}\n")
    for name, xs in (("BsN", m.SIZES), ("BsMask", m.MASKS)):
        f.write(f"{name}0 .byte {b(x & 255 for x in xs)}\n{name}1 .byte {b(x >> 8 & 255 for x in xs)}\n{name}2 .byte {b(x >> 16 for x in xs)}\n")
    f.write(f"BsPow0  .byte {b(p & 255 for p in POW)}\nBsPow1  .byte {b(p >> 8 & 255 for p in POW)}\nBsPow2  .byte {b(p >> 16 for p in POW)}\n")
    f.write(f"BsRow   .byte {b(m.ROWS)}\n")
    words = [f"  {w}".ljust(12) for w in m.WORDS] + [" " * 12]
    f.write("BsWord\n" + "".join(f'        .byte "{w}"\n' for w in words))
    f.write(f'BsLeftR .byte " PAGES LEFT "\nBsLeft1 .byte " PAGE LEFT  "\nBsFire  .byte " FIRE: GUESS"\nBsFound .byte "FOUND IT IN "\nBsGuesses .byte " GUESSES."\n')
    f.write("BsKnob\n" + "".join(f'        .byte "{m.knob(i)}"\n' for i in range(len(m.SIZES))))
print("Higher or lower's tables")
