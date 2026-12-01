#!/usr/bin/env python3
"""Write Cheapest roads' tables and text into the ROM from its model.

    python3 tools/make_rd.py build/gen/rd_tab.inc
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import rd_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.VILLAGES[-1] == 8 and m.XR == 89 and m.YR == 51 and len(m.ROWS) == 3
ROOT = math.isqrt(m.XR ** 2 + m.YR ** 2)     # the longest road
assert ROOT < 128
TPL = ("count", "ready", "run", "loop", "paused", "done", "knob")
with open(sys.argv[1], "w") as f:
    f.write("; Cheapest roads' tables, from sims/rd_model.py by tools/make_rd.py. Do not edit.\n")
    f.write(f"RD_READY = {m.READY}\nRD_RUN = {m.RUN}\nRD_PAUSED = {m.PAUSED}\nRD_DONE = {m.DONE}\n")
    f.write(f"RD_START_N = {m.START_N}\nRD_NN = {len(m.VILLAGES)}\nRD_STEP = {m.STEP}\n")
    f.write(f"RD_X0 = {m.X0}\nRD_XR = {m.XR}\nRD_Y0 = {m.Y0}\nRD_YR = {m.YR}\nRD_APART = {m.APART}\nRD_ROOT = {ROOT}\n")
    for i, t in enumerate(TPL):
        f.write(f"RD_L_{t.upper()} = {i}\n")
    f.write(f"RdVill  .byte {b(m.VILLAGES)}\n")
    f.write(f"RdFirstX .byte {b(x for x, y in m.FIRST)}\nRdFirstY .byte {b(y for x, y in m.FIRST)}\n")
    f.write(f"RdRow   .byte {b(m.ROWS)}\n")
    f.write(f"RdSqLo  .byte {b(k * k & 255 for k in range(ROOT + 1))}\n")
    f.write(f"RdSqHi  .byte {b(k * k >> 8 for k in range(ROOT + 1))}\n")
    f.write("RdTplLo .byte " + ", ".join(f"<RdT{i}" for i in range(len(TPL))) + "\n")
    f.write("RdTplHi .byte " + ", ".join(f">RdT{i}" for i in range(len(TPL))) + "\n")
    for i, t in enumerate(TPL):
        assert len(m.LINES[t]) == 24
        f.write(f'RdT{i}    .byte "{m.LINES[t]}"\n')
print("Cheapest roads' tables")
