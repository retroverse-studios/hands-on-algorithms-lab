#!/usr/bin/env python3
"""Write When to stop's tables and text into the ROM from its model.

    python3 tools/make_st.py build/gen/st_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import st_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
F, L = m.FLATS, m.LOOKS
assert len(F) == 3 and len(L) == 6 and [m.spacing(n) for n in F] == [8, 4, 2]
at, hts = [], []
for n in F:
    at.append(len(hts))
    hts += [0] + [m.height(n, r) for r in range(1, n + 1)]
with open(sys.argv[1], "w") as f:
    f.write("; When to stop's tables, from sims/st_model.py by tools/make_st.py. Do not edit.\n")
    f.write(f"ST_READY = {m.READY}\nST_RUN = {m.RUN}\nST_DONE = {m.DONE}\n")
    f.write(f"ST_START_FLATS = {m.START_FLATS}\nST_START_LOOK = {m.START_LOOK}\nST_PERIOD = {m.PERIOD}\nST_PAUSE = {m.PAUSE}\n")
    f.write(f"ST_BEST_ROW = {m.BEST_ROW}\nST_TAKEN_ROW = {m.TAKEN_ROWS[0]}\nST_LOOK_ROW = {m.LOOK_ROW}\n")
    f.write(f"StFlats .byte {b(F)}\nStShift .byte 3, 2, 1\nStLeft  .byte {b(m.left(n) for n in F)}\n")
    f.write(f"StLookK .byte {b(m.look(n, l) for n in F for l in range(len(L)))}   ; flats looked at, 6 a number of flats\n")
    f.write(f"StHtAt  .byte {b(at)}\nStHt    .byte {b(hts)}   ; a bar's rows, by rank, from rank 0\n")
    f.write(f"StMask  .byte {b(m.mask(i) for i in range(max(F)))}\n")
    f.write(f"StTextRow .byte {b(r for r in m.ROWS for _ in (0, 1))}\n")
    f.write("StStatus\n" + "".join(f'        .byte "{m.STATUS[k].ljust(24)}"\n' for k in ("ready", "look", "wait", "taken", "done")))
    f.write("StKnobF\n" + "".join(f'        .byte "{f"{n:>2} FLATS".ljust(12)}"\n' for n in F))
    f.write("StKnobP\n" + "".join(f'        .byte "{f"LOOK AT {p:>2}%".ljust(12)}"\n' for p in L))
    f.write('StWords .byte "TOOK THE  BEST RUNSBEST STNDRDTH"   ; 0 TOOK THE, 9 BEST, 14 RUNS, 19 BEST, 24 the endings\n')
print("When to stop's tables")
