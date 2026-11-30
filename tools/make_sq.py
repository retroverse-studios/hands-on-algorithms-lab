#!/usr/bin/env python3
"""Write Squeeze the picture's tables and text into the ROM from its model.

    python3 tools/make_sq.py build/gen/sq_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import sq_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
h = list(reversed(m.house()))                   # the room counts down: the last entry is drawn first
assert len(h) < 256 and m.W == 96 and m.H == 48 and len(m.PICTURES) == 5
with open(sys.argv[1], "w") as f:
    f.write("; Squeeze the picture's tables, from sims/sq_model.py by tools/make_sq.py. Do not edit.\n")
    f.write(f"RL_START = {m.START}\nRL_REPEAT = {m.REPEAT}\nRL_X0 = {m.START_X}\nRL_Y0 = {m.START_Y}\n")
    f.write(f"RlUnits .byte {b(m.units(p) for p in range(5))}\n")
    f.write(f"RlHRow  .byte {b(r for r, _, _, _ in h)}\n")
    f.write(f"RlHX0   .byte {b(a for _, a, _, _ in h)}\n")
    f.write(f"RlHX1   .byte {b(c for _, _, c, _ in h)}\n")
    f.write(f"RlHOn   .byte {b(int(on) for _, _, _, on in h)}\n")
    f.write(f"RlTextRow .byte {b(r for r in m.ROWS for _ in (0, 1))}\n")
    f.write('RlRawL  .byte "RAW         "\n')
    f.write(f'RlRawR  .byte "{f"{m.RAW:>5} BYTES".ljust(12)}"\n')
    f.write('RlSqL   .byte "SQUEEZED    "\n')
    f.write('RlCntT  .byte "COUNTING...             "\n')
    f.write('RlPicL  .byte "PICTURE     "\n')
    f.write("RlNames\n" + "".join(f'        .byte "{n.ljust(12)}"\n' for n in m.PICTURES))
    f.write('RlWords .byte " BYTES% OF THE RAW SIZE    %: BIGGER THAN RAW   "   ; 0 BYTES, 6 OF THE, 15 RAW SIZE, 27 BIGGER, 36 THAN RAW\n')
print("Squeeze the picture's tables")
