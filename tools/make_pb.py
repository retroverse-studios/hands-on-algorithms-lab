#!/usr/bin/env python3
"""Write Pack the bag's tables and text into the ROM from its model.

    python3 tools/make_pb.py build/gen/pb_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import pb_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert m.N == 8 and m.MAX_W == 9 and m.MAX_V == 8 and len(m.LIMITS) == 3 and len(m.ROWS) == 7
TPL = ("greedy", "best", "tally", "packing", "trying", "leaves", "loses", "same", "knob")
with open(sys.argv[1], "w") as f:
    f.write("; Pack the bag's tables, from sims/pb_model.py by tools/make_pb.py. Do not edit.\n")
    f.write(f"PB_GREEDY = {m.GREEDY}\nPB_SEARCH = {m.SEARCH}\nPB_DONE = {m.DONE}\n")
    f.write(f"PB_START_LIMIT = {m.START_LIMIT}\nPB_GAP = {m.GAP}\nPB_TRIES = {m.TRIES}\n")
    f.write(f"PB_BASE = {m.THING_BASE}\nPB_MARK = {m.MARK_ROW}\nPB_BAGX = {m.BAG_X}\n")
    for i, t in enumerate(TPL):
        f.write(f"PB_L_{t.upper()} = {i}\n")
    f.write(f"PbLimits .byte {b(m.LIMITS)}\n")
    f.write(f"PbFirstW .byte {b(w for w, v in m.FIRST)}\nPbFirstV .byte {b(v for w, v in m.FIRST)}\n")
    f.write(f"PbBagTop .byte {b(t for t, _ in m.BAGS)}\nPbBagBot .byte {b(bt for _, bt in m.BAGS)}\n")
    f.write(f"PbRow   .byte {b(m.ROWS)}\n")
    f.write(f"PbBit   .byte {b(1 << k for k in range(8))}\n")
    f.write("PbTplLo .byte " + ", ".join(f"<PbT{i}" for i in range(len(TPL))) + "\n")
    f.write("PbTplHi .byte " + ", ".join(f">PbT{i}" for i in range(len(TPL))) + "\n")
    for i, t in enumerate(TPL):
        f.write(f'PbT{i}    .byte "{m.LINES[t]}"\n')
print("Pack the bag's tables")
