#!/usr/bin/env python3
"""Write Quick jobs first's tables and text into the ROM from its model.

    python3 tools/make_qj.py build/gen/qj_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import qj_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
assert len(m.FIRST) == m.JOBS[-1] == 7 and m.MAX_LEN == 6 and len(m.ROWS) == 6 and m.BAR_H == 5
TPL = ("clock", "ready", "run", "paused", "done", "knob")
with open(sys.argv[1], "w") as f:
    f.write("; Quick jobs first's tables, from sims/qj_model.py by tools/make_qj.py. Do not edit.\n")
    f.write(f"QJ_READY = {m.READY}\nQJ_RUN = {m.RUN}\nQJ_PAUSED = {m.PAUSED}\nQJ_DONE = {m.DONE}\n")
    f.write(f"QJ_START_N = {m.START_N}\nQJ_NJOBS = {len(m.JOBS)}\nQJ_MINUTE = {m.MINUTE}\n")
    f.write(f"QJ_X0 = {m.X0}\nQJ_MAXS = {m.MAX_SCALE}\nQJ_MARK = {m.MARK}\n")
    for i, t in enumerate(TPL):
        f.write(f"QJ_L_{t.upper()} = {i + 3}\n")
    f.write(f"QjJobs  .byte {b(m.JOBS)}\n")
    f.write(f"QjFirst .byte {b(m.FIRST)}\n")
    f.write(f"QjRow   .byte {b(m.ROWS)}\n")
    f.write(f"QjTop   .byte {b(m.BAR_TOP)}\n")
    f.write(f"QjBit   .byte {b(1 << k for k in range(8))}\n")
    names = [w.ljust(24) for w in m.WAYS] + [m.LINES[t] for t in TPL]
    f.write("QjTplLo .byte " + ", ".join(f"<QjT{i}" for i in range(len(names))) + "\n")
    f.write("QjTplHi .byte " + ", ".join(f">QjT{i}" for i in range(len(names))) + "\n")
    for i, t in enumerate(names):
        f.write(f'QjT{i}    .byte "{t}"\n')
print("Quick jobs first's tables")
