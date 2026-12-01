#!/usr/bin/env python3
"""Write The sieve's tables and text into the ROM from its model.

    python3 tools/make_sv.py build/gen/sv_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import sv_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.PITCH_X == 3 and m.PITCH_Y == 2 and len(m.ROWS) == 3 and max(m.WIDTHS) * m.ROWS_N < 1000
TPL = ("count", "ready", "start", "cross", "rest", "paused", "done", "knob")
with open(sys.argv[1], "w") as f:
    f.write("; The sieve's tables, from sims/sv_model.py by tools/make_sv.py. Do not edit.\n")
    f.write(f"SV_READY = {m.READY}\nSV_RUN = {m.RUN}\nSV_PAUSED = {m.PAUSED}\nSV_DONE = {m.DONE}\n")
    f.write(f"SV_START_W = {m.START_W}\nSV_NW = {len(m.WIDTHS)}\nSV_STEP = {m.STEP}\n")
    for i, t in enumerate(TPL):
        f.write(f"SV_L_{t.upper()} = {i}\n")
    f.write(f"SvW     .byte {b(m.WIDTHS)}\n")
    f.write(f"SvX0    .byte {b(m.x0(w) for w in m.WIDTHS)}\n")
    f.write(f"SvNLo   .byte {b(m.ROWS_N * w & 255 for w in m.WIDTHS)}\nSvNHi   .byte {b(m.ROWS_N * w >> 8 for w in m.WIDTHS)}\n")
    f.write(f"SvRow   .byte {b(m.ROWS)}\n")
    f.write("SvTplLo .byte " + ", ".join(f"<SvT{i}" for i in range(len(TPL))) + "\n")
    f.write("SvTplHi .byte " + ", ".join(f">SvT{i}" for i in range(len(TPL))) + "\n")
    for i, t in enumerate(TPL):
        assert len(m.LINES[t]) == 24
        f.write(f'SvT{i}    .byte "{m.LINES[t]}"\n')
print("The sieve's tables")
