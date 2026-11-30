# Hands-on Algorithms Lab

An Atari 2600 cartridge of everyday problems and the algorithms that solve them, built on the lab kit shared with Hands-on AI Lab and Hands-on Security Lab. Michael Borck sets the direction and decides.

**Read `docs/HANDOVER.md` before doing anything.** It says where things stand, what to read, and how the rooms are made.

- `kit/` is a copy of `../atari-lab-kit`. Never edit it here. Change the kit in its own repository, test it there, and copy it in with `python3 ../atari-lab-kit/tools/vendor.py .`. Other sessions may be working on the kit at the same time: look at its `git status` before changing it, one change at a time.
- `kit/KIT.md` is the manual for writing a room. Its last section lists mistakes already made once.
- Every room: a Python model in `sims/` first, then the 6507 code in measured units of work, then a test that compares the two exactly, then a spec in `docs/rooms/`.
- `tools/rooms.py` holds the menu's names and every room's page.
- `make` builds, `make test` checks, `make run ARGS="..."` runs frame by frame with a profiler.
- Record decisions in `docs/decisions.md` in Michael's words, and where claims come from in `docs/sources.md`.
- Commit and push only when Michael asks. There is no GitHub repository yet: ask before making one, and whether it is public.
