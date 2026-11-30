#!/usr/bin/env python3
"""Write Cloakroom's tables and text into the ROM from its model.

    python3 tools/make_cr.py build/gen/cr_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import cr_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
P = m.PEG_CHOICES
assert len(P) == 4 and max(P) * 128 < 65536 and m.ACROSS == 24
with open(sys.argv[1], "w") as f:
    f.write("; Cloakroom's tables, from sims/cr_model.py by tools/make_cr.py. Do not edit.\n")
    f.write(f"CR_READY = {m.READY}\nCR_RUN = {m.RUN}\nCR_CLASH = {m.CLASH}\n")
    f.write(f"CR_START_PEGS = {m.START_PEGS}\nCR_START_SPEED = {m.START_SPEED}\nCR_WAIT = {m.WAIT}\n")
    f.write(f"CrPeriod .byte {b(t for _, t in m.SPEEDS)}\n")
    f.write(f"CrPegsLo .byte {b(p & 255 for p in P)}\nCrPegsHi .byte {b(p >> 8 for p in P)}\n")
    f.write(f"CrRows  .byte {b((p + 23) // 24 for p in P)}     ; rows of pegs\n")
    # the remainder by taking away the pegs times 1024, 512 ... 1, but never
    # more than fits 16 bits: the largest that fits stands in for the bigger ones
    mod = [p << min(k, max(j for j in range(17) if p << j < 65536)) for p in P for k in range(10, -1, -1)]
    f.write(f"CrModLo .byte {b(v & 255 for v in mod)}   ; 11 a number of pegs\n")
    f.write(f"CrModHi .byte {b(v >> 8 for v in mod)}\n")
    f.write(f"CrModAt .byte {b(11 * i for i in range(len(P)))}\n")
    f.write(f"CrTextRow .byte {b(r for r in m.ROWS for _ in (0, 1))}\n")
    f.write("CrFirst .byte " + ", ".join(f'"{s}"' for s in m.FIRST) + "\n")
    f.write("CrSecond .byte " + ", ".join(f'"{s}"' for s in m.SECOND) + "\n")
    f.write("CrStatus\n" + "".join(f'        .byte "{m.STATUS[s].ljust(24)}"\n' for s in (m.READY, m.RUN)))
    f.write("CrSpeed\n" + "".join(f'        .byte "{n.ljust(12)}"\n' for n, _ in m.SPEEDS))
    f.write('CrWords .byte "COAT  RUNSAVERAGE  PEGS PEG "   ; 0 COAT, 5 RUNS, 10 AVERAGE, 18 PEGS, 23 PEG\n')
    f.write('        .byte " HAS IT. FIRE: AGAIN"           ; 28\n')
print("Cloakroom's tables")
