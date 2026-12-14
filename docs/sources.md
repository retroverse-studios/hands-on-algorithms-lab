# Sources

Where each claim in this folder comes from, and how it was read.

## 1. Measured

| Claim | Where it comes from |
|---|---|
| The cartridge builds to 131,072 bytes. The menu's title and three pages; each of the ten entries opens its page, word for word as `tools/rooms.py` has it; SELECT goes back from each; every frame 262 lines; no read or write out of bounds | `tests/test_scaffold.py` in the kit's 6507, run 2026-11-30 |
| The menu and Sorting race's page look as they should | Screenshots from the atari-2600 checker's emulator (6502.ts, `--cart 3E`), frames 60 and 180, looked at by Claude, 2026-11-30. Not Stella, not Gopher2600, not a console |
| Free space: menu slice 1,266 bytes, help pages 278, Soon 2,013, fixed slice 399 | dasm's output, 2026-11-30 |
| Free space after Sorting race: its slice 246 bytes, fixed slice 285; its variables end at $F0 | dasm's output, 2026-11-30 |
| Sorting race: the cartridge's shelves, sorts, counts, places, clock and dice are the model's on about 13,000 frames, and every dot of its picture is the model's whenever drawn; nearly sorted puts insertion first and quicksort last, backwards ties all three at 105, on the cartridge | `tests/test_sr.py` in the kit's 6507, 2026-11-30 |
| Sorting race's units: deal 10.2 ticks, a comparison 5.3, a bar 23.3, a piece of text 27.9 at most | `make run`, 1,300 frames, 2026-11-30. The deal's worst case is worked out from the model, not measured: `docs/rooms/sorting-race.md` |
| Sorting race on screen: the help page, a shelf ready, racing, and the end of a shuffled and a nearly sorted race | Screenshots from the atari-2600 checker's emulator (`--cart 3E`), two frames laid over each other with `kit/tools/look.py`, looked at by Claude, 2026-11-30. In `assets/` |
| Fair shuffle: the cartridge's twelve counts, state and chosen order are the model's after every frame (about 4,700), its dice the model's at the end of a run, and every dot of its picture the model's whenever drawn. A run of 10,000 takes 2,142 frames, 36 seconds; the riffle's sound registers are the model's every frame, sounding on 534 frames of a run; at its end the obvious way's bars were 14, 17, 18, 18, 14, 14 rows and Fisher-Yates's 15 to 16, against a fair line at 16 | `tests/test_fs.py` in the kit's 6507, 2026-11-30 |
| Fair shuffle's units: a bar 18.2 ticks, a piece of text 30.2, a piece drawn once 25.4; a roll 62 cycles and a count 98 | `make run` over a whole run, 2026-11-30 |
| Fair shuffle on screen: help page, ready, a run part way, a run done; and the riffle's register writes, 2 frames on in every 8 while shuffling | Screenshots from the atari-2600 checker's emulator, two frames laid over each other, looked at by Claude, 2026-11-30. In `assets/` |
| Higher or lower: the cartridge's book, pointer, count, range, page, pointer's page, log and dice are the model's on about 4,500 frames, and every dot of its picture the model's whenever drawn. Fire alone, on the cartridge: 100 pages 7 guesses at most, 1,000 10, a million 20, two million 21, four million 22, in 3 or 4 games each | `tests/test_bs.py` in the kit's 6507, 2026-11-30 |
| Higher or lower's units: building half a line 40.5 ticks, a piece of the bar 16.7, the controls with a guess 16.0, a try at a page 3.2 | `make run`, a game of 21 guesses, 2026-11-30 |
| Higher or lower on screen: help page, guessing with the pointer moved, found | Screenshots from the atari-2600 checker's emulator, two frames laid over each other, looked at by Claude, 2026-11-30. In `assets/` |
| Tower of discs: the cartridge's discs on every peg, count, state, size and speed are the model's on about 6,600 frames, and every dot of its picture the model's whenever drawn. One a second: 10 moves in 600 frames. Flat out: 10 discs 586 frames, 11 discs 1,171 | `tests/test_tw.py` in the kit's 6507, 2026-11-30 |
| Tower of discs' units: a move 46.5 ticks, half a line 44.0, a pole 19.2, a disc 14.3 | `make run`, 2026-11-30 |
| Tower of discs on screen: help page, a tower of 7 ready, moving, done | Screenshots from the atari-2600 checker's emulator, two frames laid over each other, looked at by Claude, 2026-11-30. In `assets/` |
| The map: every dot, both text lines, the cursor, the walker, the screen, the rooms visited and lines or flicker are the kit's model's after every push, through every region and list, the signpost, the aerial, every room and RESET; each room opens on its help page from the station's list; drawn 18 frames after power on | `tests/test_map.py` in the kit's cycle-exact 6507, 2026-12-01 |
| The map's units: a row of the picture 14.0 ticks, a hut 2.8, the walker 24.0, moving it 18.7, a text step 26.4 | `make run`, 700 frames, 2026-12-01 |
| The map on screen: at power on, standing in the town, the town's list | Screenshots from the atari-2600 checker's emulator (`--cart 3E`), lines, frames 60, 240 and 320, looked at by Claude, 2026-12-01. In `assets/` |
| The browser player in `play/` runs the ROM and shows the menu | `kit/tools/check_page.py` in headless Chrome, 2026-11-30 |
| Quick jobs first: RESET's five jobs wait 11.2, 12.8 and 7.6 minutes on average; shortest first waits 14% to 21% less than as they came over 2,000 sets; shortest first is the least of every order and longest first the most, all ending at the same minute | `sims/qj_model.py`, against every order of 300 sets; the cartridge matches it dot for dot in `tests/test_qj.py`, 2026-12-01 |
| The desk: RESET's reading takes 22, 25 and 17 trips with a desk of two, 16, 11 and 10 with three, 12, 9 and 9 with four; the future's rule is the fewest trips of any choice | `sims/dk_model.py`, the future checked by brute force on 100 readings of 12 asks; `tests/test_dk.py`, 2026-12-01 |
| Cheapest roads: shortest first, skipping loops, is the least road of any network with no loop, with one road fewer than villages; RESET's eight villages take 12 roads looked at, 5 skipped, 139 dots | `sims/rd_model.py`, against every such network by Pruefer's sequences for 40 sets of 5 to 7 villages; `tests/test_rd.py`, 2026-12-01 |
| The sieve: 36, 55, 64 and 137 primes to 156, 260, 312 and 780; the primes needed to cross out; in rows of 6 the primes after 3 stand in two columns, in rows of 30 the primes after 5 in eight | `sims/sv_model.py`, by trial division; `tests/test_sv.py`, 2026-12-01 |
| The four new rooms, their help pages and the map with fourteen rooms look as they should | Screenshots from the atari-2600 checker's emulator, looked at by Claude, 2026-12-01. Not Stella, not a console. That emulator shows one frame of 260 lines at power on (frame 51), in the ROM before these rooms too; the 6507 model counts 262 on every frame |
| Euclid's tiles: every floor's last square is the greatest common divisor, and its steps Euclid's division steps; 89 by 55 is the only floor that fits that takes 9, the most; 84 by 36 is 2 squares of 36 and 3 of 12 | `sims/eu_model.py`, every floor from 10 by 10 to 92 by 56; `tests/test_eu.py`, 2026-12-01 |
| Every room and the map make their sounds at their moments, and channel 1 is quiet whenever the sound's frames are counted out | `tests/test_sound.py` in the kit's 6507, the registers read after every frame, 2026-12-01. Heard by no person yet: the pitches are chosen, not listened to |

## 2. Remembered, to be checked by each room's model

These are the "wait, what?" moments in `ideas.md`. They are standard results, written from memory on 2026-11-30 and not yet looked up or computed. Each room's model must reproduce its number before the room is built.

| Claim | What will check it |
|---|---|
| Binary search finds one of a million in at most 20 guesses (2^20 = 1,048,576) | **Confirmed** by `sims/bs_model.py`, 2026-11-30: halving's most is 7 for 100 pages, 10 for 1,000, 20 for a million, 21 for two million, 22 for four million; every page of the two small books played. Over 2,000 games of a million pages, halving averages 19.0, a slot picked at random each time 24.3 |
| Run-length encoding of the canvas: the house 125 bytes (22%), stripes across 37, bars down 1,153 (200%), noise about 2,300 (400%) of a raw 576 | **Confirmed** by `sims/sq_model.py` and on the cartridge by `tests/test_sq.py`, 2026-11-30: the same sizes, dot for dot. Noise over 200 pictures in the model, 2,230 to 2,416. Run-length encoding itself is the standard idea, remembered, not read for this project |
| Optimal stopping: look at the first n/e (about 37%), then take the next better; it gets the very best about 37% of the time, near enough whatever n is | **Confirmed** by `sims/st_model.py`, 2026-11-30, 4,000 runs each: looking at 37% takes the best 40% of the time for 12 flats, 38% for 24 and 48; no other look of 0, 10, 25, 50 or 75% does clearly better. Sampled, not counted over every order. The limit 1/e is the standard result for the secretary problem, remembered, not read for this project |
| With 365 pegs the chance of a shared peg passes a half at 23 coats (the birthday problem) | The room's model, exactly |
| Taking the best value for its weight first (greedy) can lose to the best bag, and the best bag can leave out the best buy | **Confirmed** by `sims/pb_model.py`, 2026-11-30: RESET's things do both at every bag; on 2,000 dealt sets greedy loses 23% to 26% of the time. Trying all 256 bags checked against a dynamic programme on 300 sets |
| The Towers of Hanoi take 2^n − 1 moves: 1,048,575 for 20 discs, about 12 days at a move a second | **Confirmed** by `sims/tw_model.py`, 2026-11-30: every tower of 1 to 15 moved by the room's recursion in exactly 2^n − 1 moves; 20 discs 12 days, 64 discs 585 billion years at a move a second |
| The obvious shuffle of 3 cards (swap each with any of the 3) has 27 equally likely runs for 6 orders, so it cannot be fair; Fisher-Yates has 6 for 6 | **Confirmed** by `sims/fs_model.py` listing every run, 2026-11-30: the obvious way gives ABC 4, ACB 5, BAC 5, BCA 5, CAB 4, CBA 4 of 27; Fisher-Yates 1 of 6 each |
| Sorting race's 16-bit xorshift is too even for 10,000 shuffles: across 60 runs Fisher-Yates's counts spread 192 about a fair share where chance gives 1,389, because a run takes more rolls than its 65,535 seeds. With a Weyl sequence added, 1,515 | `sims/fs_model.py`, 2026-11-30. Measured in the model, not on the cartridge |
| Queue waits grow out of proportion as the tills get busier, and one shared line beats a line per till | The room's model, by simulation with the same arrivals for both |
| A plain quicksort (first item as the pivot) is at its slowest on a shelf already in order; insertion sort at its fastest | **Confirmed** by `sims/sr_model.py`, 2026-11-30: in order, bubble 14, insertion 14, quicksort 105. Nearly sorted (two neighbour swaps), averages over 3,000 shelves: insertion 16, bubble 28, quicksort 93, insertion first and quicksort last every time. Shuffled: bubble 99, insertion 64, quicksort 46. Backwards: 105 each |

## 3. Read

| Claim | How it was read |
|---|---|
| The kit's contract, routines and timings | `kit/KIT.md`, kit f2d37a9 |
| *Algorithms to Live By*, by Brian Christian and Tom Griffiths (2016), covers optimal stopping, sorting, caching, scheduling and more as everyday problems | Remembered. Named so that this cartridge does not copy its title. Not read for this project |
| One shared line waits less than a line at each till, and waits grow steeply as a shop nears full use | The room's model, `sims/qu_model.py`, 200 days at each level. The general result is standard queueing theory (pooled servers; waiting time rising as 1 / (1 − utilisation)), remembered, not read for this project |
| Dijkstra's algorithm gives the shortest distances when no road is negative, and a place's distance is final when it is settled | The room's model, `sims/sw_model.py`, checked against Bellman-Ford on 1,000 towns. The algorithm is E. W. Dijkstra's (1959), remembered, not read for this project |
| No rule for what goes back makes fewer trips than sending back the book wanted furthest in the future (Belady's rule, 1966) | Remembered; the model checks it by brute force on short readings |
| With every job waiting from the start, shortest first gives the least average wait (Smith's rule, 1956); with jobs arriving, shortest remaining time first, stopping a job for a shorter one, does | Remembered, not read for this project. The first half is checked by the model against every order |
| Kruskal's rule gives a least spanning tree | Remembered; the model checks it against every tree on small sets |

## 4. The manual's history

Each date, name and story in `MANUAL.md`, "A walk through the history" and "Its story", checked on the web on 2026-12-01 by a research agent working for Claude, against the sources below. Read through the agent's report, not first hand. What it could not confirm is left out of the manual.

| Claim | Source |
|---|---|
| Friend's "sorting by exchange", 1956; "bubble sort" in print by 1962 (Iverson); Knuth's "nothing to recommend it, except a catchy name" | Owen Astrachan, "Bubble Sort: An Archaeological Algorithmic Analysis", users.cs.duke.edu/~ola/bubble/bubble.html, citing Friend, *J. ACM* 3 (1956) and Knuth, *TAOCP* vol. 3 |
| Quicksort thought of in Moscow, 1959, for machine translation; bubble sort thought of first and turned down; coded at Elliott Brothers, London; the sixpence bet | Hoare's oral history, Computer History Museum, 2006 (archive.computerhistory.org, 102658017); Hoare, "The Emperor's Old Clothes", Turing Lecture, 1980. Published as Algorithms 63 and 64, *CACM* 4(7), 1961 |
| Binary search first mentioned by Mauchly in the Moore School lectures, 1946; a version correct for every length about 1960 (Lehmer) | Wikipedia, "Binary search algorithm", citing Knuth, *TAOCP* vol. 3, 6.2.1 |
| About one in ten professional programmers wrote a correct binary search | Bentley, *Programming Pearls*, column 4, through quotations, not the book itself |
| Bloch's bug: `(low + high) / 2` overflowing, in java.util.Arrays for about nine years, and in Bentley's own version | Joshua Bloch, "Extra, Extra: Read All About It: Nearly All Binary Searches and Mergesorts are Broken", Google Research blog, 2 June 2006 |
| Hashing: Luhn's IBM memo, January 1953; Amdahl, Boehme, Rochester and Samuel at about the same time; "hash" first in print 1967, and Knuth's "undignified word" | Knuth, *TAOCP* vol. 3, 6.4, history, as quoted at gwern.net |
| The birthday problem: 23 people for better than even, credited to Harold Davenport, in print by 1939 | Wikipedia, "Birthday problem"; the 50.7% recomputed |
| Mathews, "On the partition of numbers", 1897; George Dantzig's greedy rule, *Operations Research* 5(2), 1957 | Wikipedia, "Knapsack problem", citing both. The story that Tobias Dantzig named the problem is folklore (Cacchiani and others, 2022) and is not in the manual |
| Merkle and Hellman's knapsack code, 1978, broken by Shamir, 1982 | J. C. Lagarias, on the attack, dept.math.lsa.umich.edu/~lagarias/doc/1218attack.pdf |
| Kepler's eleven candidates, 1611 to 1613: friends pressed him to the fourth, who refused; he married the fifth, Susanna Reuttinger, in October 1613. Gardner's "game of googol", *Scientific American*, February 1960 | Thomas Ferguson, "Who Solved the Secretary Problem?", *Statistical Science* 4(3), 1989 |
| Erlang at the Copenhagen Telephone Company, 1909 paper on random calls; Kendall's notation, 1953; Little's law, 1961 | MacTutor, "Agner Krarup Erlang"; Kendall, *Ann. Math. Stat.* 24(3), 1953; Little, *Operations Research* 9(3), 1961 |
| Dijkstra in 1956, for the ARMAC, on a café terrace with his fiancée after shopping, "a twenty-minute invention", without pencil and paper; published 1959, *Numerische Mathematik* 1, pages 269 to 271 | Dijkstra's interview with Philip Frana, 2001, in *CACM* 53(8), 2010, as quoted by David Gries, courses.cs.cornell.edu/cs2110/2017sp/online/shortestPath/01shortestPathHistory.pdf |
| Lucas's tower, 1883, sold as by "Professor N. Claus, of Siam"; the legend of 64 golden discs at Benares on the box; 2^64 − 1 moves, about 585 billion years at one a second | Paul Stockmeyer's translation of the 1883 leaflet, cs.wm.edu/~pkstoc/page_1.html; the years computed |
| Fisher and Yates, 1938; Durstenfeld, Algorithm 235, *CACM* 7(7), 1964; Knuth | Wikipedia, "Fisher–Yates shuffle" |
| The online poker shuffle, 1999: the obvious way, seeded from the time of day; five known cards gave away the deck | Arkin and others, Reliable Software Technologies, "How We Learned to Cheat at Online Poker", 1999, at datamation.com |
| Golomb, "Run-length encodings", *IEEE Trans. Information Theory* 12(3), 1966; Robinson and Cherry, television, *Proc. IEEE* 55(3), 1967; fax Group 3 run lengths, CCITT T.4, 1980; PackBits and MacPaint, 1984 | Wikipedia, "Run-length encoding"; Apple Technical Note TN1023 |
| The unit of telephone traffic, the erlang, is named after Erlang | Remembered, not checked |
| Shortest job first: Wayne E. Smith, "Various optimizers for single-stage production", *Naval Research Logistics Quarterly* 3, 1956, by swapping neighbours; Linus Schrage, *Operations Research* 16(3), 1968, for shortest remaining time; *Algorithms to Live By*, chapter 5, "Scheduling" | econpapers.repec.org record of Smith's paper; arXiv 1304.6188 on Smith's ratio; pubsonline.informs.org, Schrage's letter; Wikipedia, "Algorithms to Live By", for its chapters |
| Atlas, Manchester and Ferranti, Tom Kilburn, inaugurated 7 December 1962: the one-level store, and its "learning program" sending back the page it guessed would go unused longest | IEEE Milestone, "Atlas Computer and the Invention of Virtual Memory", ethw.org |
| László Bélády at IBM Yorktown Heights, *IBM Systems Journal* 5(2), 1966; left Hungary after 1956, a draughtsman in Cologne and Paris, joined IBM in 1961; the anomaly, with Nelson and Shedler, *CACM* 12(6), 1969 | IEEE Computer Society pioneer page, history.computer.org/pioneers/belady.html; the 1969 paper at cacm.acm.org |
| Borůvka, 1926, asked in winter 1925/26 by Jindřich Saxel of the West Moravian power company about south-west Moravia; Jarník, 1930; Kruskal, *Proc. AMS* 7(1), 1956; Prim, *Bell System Technical Journal* 36(6), 1957; Dijkstra, 1959; Saxel executed in 1941; the company later offered Borůvka a job | Nešetřil and Nešetřilová, "The Origins of Minimal Spanning Tree Algorithms: Borůvka and Jarník", *Documenta Math.* ISMP volume, 2012, from Borůvka's memoir |
| Eratosthenes, c. 276 to c. 194 BC, head of the library at Alexandria, the Earth measured from shadows at Syene and Alexandria; the sieve known from Nicomachus, *Introduction to Arithmetic*, book 1, chapter 13 | MacTutor, "Eratosthenes"; MathWorld, "Sieve of Eratosthenes". How near his measure was is argued over, and the manual does not say |
| RSA, April 1977, in Martin Gardner's *Scientific American* column of August 1977; Clifford Cocks at GCHQ, his note of 20 November 1973, made public 18 December 1997 | Gardner's column, at math.upenn.edu; GCHQ's page on James Ellis; Bruce Schneier, "The Secret Story of Non-Secret Encryption", 1998 |
| Atlas kept the rest on a drum; Prim's work was for telephone networks; padlocks in web browsers use codes like RSA | Remembered, not checked |
| Euclid's *Elements*, Book VII, propositions 1 and 2 for numbers, Book X, 2 and 3 for lengths, about 300 BC; perhaps Eudoxus's before (Knuth) | D. E. Joyce's Elements, mathcs.clarku.edu, VII.2; Knuth, *TAOCP* vol. 2, first edition, p. 294, as quoted by W. S. Brown, 1971 |
| Knuth: "the granddaddy of all algorithms, because it is the oldest nontrivial algorithm that has survived to the present day" | *TAOCP* vol. 2, 4.5.2, a later edition than the first, through a quotation; not seen in the book |
| Lamé, *Comptes rendus* 19, 1844: fewer steps than five times the digits of the smaller number, the worst neighbouring Fibonacci numbers; Léger knew it in 1837 and Finck proved it in 1841 | MacTutor, "Lamé"; Shallit, *Historia Mathematica* 21, 1994, through his talk at cs.uwaterloo.ca |
| RSA's key made with a version of Euclid's algorithm | Rivest, Shamir and Adleman, 1978, at people.csail.mit.edu/rivest/Rsapaper.pdf |

## 5. The manual's opening

"What an algorithm is" and "The same ideas in other cartridges", added 2026-12-14, are argument, not history, and were not looked up. Their two dated remarks, Euclid and Kepler, are in section 4. The other labs' room names were read from those labs' manuals.
