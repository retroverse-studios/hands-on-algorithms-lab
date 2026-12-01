#!/usr/bin/env python3
"""Write The desk's tables and text into the ROM from its model.

    python3 tools/make_dk.py build/gen/dk_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import dk_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.N == 40 and m.BOOKS == 12 and m.TOPIC == 3 and m.SHIFT == 10 and len(m.ROWS) == 10 and max(m.DESKS) <= 4
packed = [m.FIRST[2 * k] | m.FIRST[2 * k + 1] << 4 for k in range(m.N // 2)]
TPL = ("ready", "run", "paused", "same", "near", "beats", "knob")
names = ([f"{w:<14}TRIPS".ljust(24) for w in m.WAYS] + [m.LINES[t] for t in TPL]
         + ["ASKED    OF 40  BOOK    ", "COMING".ljust(24), "DESK".ljust(24)])
with open(sys.argv[1], "w") as f:
    f.write("; The desk's tables, from sims/dk_model.py by tools/make_dk.py. Do not edit.\n")
    f.write(f"DK_READY = {m.READY}\nDK_RUN = {m.RUN}\nDK_PAUSED = {m.PAUSED}\nDK_DONE = {m.DONE}\n")
    f.write(f"DK_N = {m.N}\nDK_SHIFT = {m.SHIFT}\nDK_START_D = {m.START_D}\nDK_NDESK = {len(m.DESKS)}\nDK_STEP = {m.STEP}\n")
    for i, t in enumerate(TPL):
        f.write(f"DK_L_{t.upper()} = {i + 3}\n")
    f.write(f"DK_L_ASKED = {len(names) - 3}\nDK_L_COMING = {len(names) - 2}\nDK_L_DESK = {len(names) - 1}\n")
    f.write(f"DkDesks .byte {b(m.DESKS)}\n")
    f.write(f"DkFirst .byte {b(packed)}\n")
    f.write(f"DkRow   .byte {b(m.ROWS)}\n")
    f.write(f"DkBar   .byte {b(m.BAR_TOP)}\n")
    f.write(f"DkBit   .byte {b(1 << k for k in range(8))}\n")
    f.write("DkTplLo .byte " + ", ".join(f"<DkT{i}" for i in range(len(names))) + "\n")
    f.write("DkTplHi .byte " + ", ".join(f">DkT{i}" for i in range(len(names))) + "\n")
    for i, t in enumerate(names):
        assert len(t) == 24, t
        f.write(f'DkT{i}    .byte "{t}"\n')
print("The desk's tables")
