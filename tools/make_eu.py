#!/usr/bin/env python3
"""Write Euclid's tiles' tables and text into the ROM from its model.

    python3 tools/make_eu.py build/gen/eu_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import eu_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert len(m.ROWS) == 3 and m.A_MAX + m.X0 < 96 and m.B_MAX + m.Y0 < m.ROWS[0]
TPL = ("count", "ready", "paused", "one", "knob")
with open(sys.argv[1], "w") as f:
    f.write("; Euclid's tiles' tables, from sims/eu_model.py by tools/make_eu.py. Do not edit.\n")
    f.write(f"EU_READY = {m.READY}\nEU_RUN = {m.RUN}\nEU_PAUSED = {m.PAUSED}\nEU_DONE = {m.DONE}\n")
    f.write(f"EU_A0 = {m.FIRST[0]}\nEU_B0 = {m.FIRST[1]}\nEU_AMIN = {m.A_MIN}\nEU_AMAX = {m.A_MAX}\n")
    f.write(f"EU_BMIN = {m.B_MIN}\nEU_BMAX = {m.B_MAX}\nEU_X0 = {m.X0}\nEU_Y0 = {m.Y0}\nEU_STEP = {m.STEP}\n")
    f.write(f"EU_REP1 = {m.REPEAT_FIRST}\nEU_REP = {m.REPEAT}\nEU_GRID = {m.GRID_MIN}\n")
    for i, t in enumerate(TPL):
        f.write(f"EU_L_{t.upper()} = {i}\n")
    f.write(f"EuRow   .byte {b(m.ROWS)}\n")
    f.write("EuTplLo .byte " + ", ".join(f"<EuT{i}" for i in range(len(TPL))) + "\n")
    f.write("EuTplHi .byte " + ", ".join(f">EuT{i}" for i in range(len(TPL))) + "\n")
    for i, t in enumerate(TPL):
        assert len(m.LINES[t]) == 24
        f.write(f'EuT{i}    .byte "{m.LINES[t]}"\n')
print("Euclid's tiles' tables")
