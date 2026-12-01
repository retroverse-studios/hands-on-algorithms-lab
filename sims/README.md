# sims/

The Python model of each room, in whole numbers the 6507 can match: the answer key its test compares the cartridge with. A model is not the game and is not on the cartridge. `docs/HANDOVER.md` says how they are used.

| File | Room |
|---|---|
| `sr_model.py` | Sorting race. The dice, the three kinds of shelf, the three sorts a comparison at a time, and the room's controls and clock. Run it for each sort's average comparisons on each kind of shelf, and the checks. `tools/make_sr.py` writes its text and tables into the ROM |
| `bs_model.py` | Higher or lower. The page, the pointer, halving's most guesses for each book, every page of the small books, and halving against guessing anywhere. `tools/make_bs.py` writes its text and tables into the ROM |
| `tw_model.py` | Tower of discs. The list of jobs, every tower from 1 to 15 moved, and the time at one move a second. `tools/make_tw.py` writes its text and tables into the ROM |
| `fs_model.py` | Fair shuffle. Every run of the dice for both ways, the room's dice and why they are not Sorting race's alone, and many runs of 10,000. `tools/make_fs.py` writes its text and tables into the ROM |
| `cr_model.py` | Cloakroom. The names, the hash, many runs at each number of pegs against pegs at random. `tools/make_cr.py` writes its text and tables into the ROM |
| `st_model.py` | When to stop. The order of the flats, the rule, and 4,000 runs for every number of flats and every look. `tools/make_st.py` writes its text and tables into the ROM |
| `pb_model.py` | Pack the bag. The order of best buys, greedy, every bag against a dynamic programme, how often greedy loses. `tools/make_pb.py` writes its text and tables into the ROM |
| `sq_model.py` | Squeeze the picture. The five ready-made pictures, drawing, the run-length count and its percent, and noise over 200 pictures. `tools/make_sq.py` writes its text and tables into the ROM |
| `qu_model.py` | One queue or many. Both shops minute by minute, 200 days at each level, and how long the lines get. `tools/make_qu.py` writes its text and tables into the ROM |
| `sw_model.py` | Shortest way home. The towns, Dijkstra's spread, checked against Bellman-Ford on 1,000 towns, and how many places are settled before the one asked for. `tools/make_sw.py` writes its text and tables into the ROM |
| `qj_model.py` | Quick jobs first. The three orders, each job's end, the average waits, checked against every order of 300 sets, and how much less shortest first waits. `tools/make_qj.py` writes its text and tables into the ROM |
| `dk_model.py` | The desk. The reading, the three rules for what goes back, the future's checked against every choice by brute force, and 2,000 readings at each desk size. `tools/make_dk.py` writes its text and tables into the ROM |
| `rd_model.py` | Cheapest roads. The villages, the roads shortest first, Kruskal's rule, each road's dots, checked against every network with no loop. `tools/make_rd.py` writes its text and tables into the ROM |
| `sv_model.py` | The sieve. The numbers in rows, crossed out from each prime's square, the primes, and the columns they stand in. `tools/make_sv.py` writes its text and tables into the ROM |
| `eu_model.py` | Euclid's tiles. The floor, the stick held, every cut, checked against the greatest common divisor and Euclid's steps for every floor that fits. `tools/make_eu.py` writes its text and tables into the ROM |
| `map_spec.py` | The map, room 0: its picture, regions and places. The model is the kit's, `kit/tools/map_model.py`, which writes the map's tables into the ROM from this |
