#!/usr/bin/env python3
"""Write Shortest way home's tables and text into the ROM from its model.

    python3 tools/make_sw.py build/gen/sw_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import sw_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.ACROSS == 6 and m.DOWN == 4 and m.HOME == 0
with open(sys.argv[1], "w") as f:
    f.write("; Shortest way home's tables, from sims/sw_model.py by tools/make_sw.py. Do not edit.\n")
    f.write(f"SW_READY = {m.READY}\nSW_RUN = {m.RUN}\nSW_PAUSED = {m.PAUSED}\nSW_DONE = {m.DONE}\n")
    f.write(f"SW_N = {m.N}\nSW_ACROSS = {m.ACROSS}\nSW_START_DEST = {m.START_DEST}\nSW_PERIOD = {m.PERIOD}\nSW_FAR = {m.FAR}\n")
    f.write(f"SW_X0 = {m.X0}\nSW_Y0 = {m.Y0}\nSW_X_STEP = {m.X_STEP}\nSW_X_MORE = {m.X_MORE}\nSW_Y_STEP = {m.Y_STEP}\nSW_Y_MORE = {m.Y_MORE}\n")
    f.write(f"SW_LEFT = {m.LEFT}\nSW_UP = {m.UP}\nSW_REACHED = {m.REACHED}\nSW_SETTLED = {m.SETTLED}\n")
    f.write(f"SW_FROM_LEFT = {m.FROM_LEFT}\nSW_FROM_RIGHT = {m.FROM_RIGHT}\nSW_FROM_UP = {m.FROM_UP}\nSW_FROM_DOWN = {m.FROM_DOWN}\n")
    f.write(f"SwCol   .byte {b(m.col(p) for p in range(m.N))}\n")
    f.write(f"SwRow   .byte {b(m.row(p) for p in range(m.N))}\n")
    f.write(f"SwTextRow .byte {b(r for r in m.ROWS for _ in (0, 1))}\n")
    f.write("SwStatus\n" + "".join(f'        .byte "{m.STATUS[s].ljust(24)}"\n' for s in (m.READY, m.RUN, m.PAUSED, m.DONE)))
    words = (("NEAREST", "NEAREST NOW:"), ("HOME", "HOME TO HERE"), ("COLON", ": "), ("LOOKED", "LOOKED AT "),
             ("OF", " OF 24"), ("ROADS", " ROADS"), ("PLACES", f"{m.N} PLACES"), ("DOTS", " DOTS"))
    at = 0
    for name, w in words:
        f.write(f"SWW_{name} = {at}\nSWW_{name}_N = {len(w)}\n")
        at += len(w)
    assert at < 256
    f.write('SwWords .byte "' + "".join(w for _, w in words) + '"\n')
print("Shortest way home's tables")
