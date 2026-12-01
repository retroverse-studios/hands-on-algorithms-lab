# Decision log

The live record of what is settled and what is not. Add to it. Do not rewrite history in it.

"Accepted" means Michael chose it. "Proposed" means the docs assume it and he has not yet said yes. "Open" means nobody has chosen.

## 1. A third cartridge, for algorithms, in a sibling folder

**Status:** Accepted, 2026-11-29 and 2026-11-30. Michael asked whether sorting belonged "in another cartiage (we have this on AI and the other Secrurtiy)", and whether to make "Another siblin folder with the ideas and I start that in another thread?". Then: "lets start on hands-on-algorithms-lab cartiage".

So: sorting and the like are here; the travelling salesman stays in Hands-on AI Lab as Shortest route, since it is AI search.

## 2. The name: Hands-on Algorithms Lab

**Status:** Accepted, 2026-11-30, in the folder's name Michael used: `hands-on-algorithms-lab`. The menu's title is HANDS-ON ALGORITHMS LAB.

Asked again the same day, before the GitHub repository was made: "should we pick a cooler/better name first or is hands-on-algorithms good title". The advice was to keep it, for a series of three, and put the swagger in a tagline; Michael: "agree the tag line will suffice". The tagline is "Every problem has a trick. On a machine from 1977."

He also asked whether "hands-on" misleads, since the rooms are a showcase with light interaction, meant to be taken away and used on real problems: "is hands on miss leading". The answer given: hands-on as a museum exhibit is, push the stick and watch what happens, and the landing page says so. Whether to rename `ai-on-the-2600` (the folder; its repository is already `hands-on-ai-lab`) is his, and open.

## 3. Algorithms for everyday life, not a course

**Status:** Accepted in spirit, 2026-11-29: "now iport CS algorithms or something (somethign cooler that CS Algorights) Algorithsm for LIfe or something". Each room is an everyday problem first and its algorithm second. Nothing is named after the book *Algorithms to Live By*, whose ground this shares.

## 4. Built on the lab kit, shared with the other two labs

**Status:** Accepted, as for Hands-on Security Lab (its decision 2). The framework is `../atari-lab-kit`. This cartridge keeps a copy in `kit/`, never edited in place.

## 5. No processor in the cartridge

**Status:** Accepted for these cartridges, 2026-11-29, in Hands-on AI Lab's decision 8: "so long as not using ARM, let's give this the best experience." Any bank switching and any amount of RAM. Paddles, SaveKey and AtariVox are allowed.

## 6. The house rules

**Status:** Proposed, 2026-11-30. Accepted for Hands-on AI Lab as its decision 17, and assumed in the security lab: one idea per room, playable in 90 seconds, a named "wait, what?" moment, a spec per room. `01-plan.md` lists them.

## 7. The ten rooms on the menu, and a page for each until it is built

**Status:** Proposed, 2026-11-30. The ten are the ones suggested to Michael on 2026-11-29; he did not pick among them. Until a room is built, its entry opens a page saying what it will be and NOT BUILT YET, so the cartridge can be shown from the first day and the menu is the plan.

## 8. 128K, the 3E format, like the other two

**Status:** Proposed, 2026-11-30. 64 slices of 2K, four used. Plenty of room; the kit's tools and the browser player already handle it.

## 9. Which room first

**Status:** Taken as Sorting race, 2026-11-30, and built. Michael: "PLease read this spec and start build the cartiage and room." He named no room, so the one proposed here was built. If he wanted another first, Sorting race still stands as a room.

Fair shuffle is the smallest, if a quick second room is wanted.

## 12. How Sorting race is played

**Status:** Proposed, 2026-11-30, in building it. Not yet seen by Michael. `docs/rooms/sorting-race.md` has all of it.

- Three shelves side by side, fifteen bars each, the same order on each. All three sorts go at one comparison a tick, 7.5 ticks a second, so the race is in comparisons, not in the 6507's time.
- Three kinds of shelf on the knob: shuffled, nearly sorted, backwards. No "in order" kind: nearly sorted makes the point and is less of a trick.
- Bubble sort stops at a pass with no swap. Insertion sort swaps a bar leftwards. Quicksort is the plain one, Lomuto's partition with the first bar as pivot, smaller pile first.
- No sound yet.

## 13. Fair shuffle next, and how it is played

**Status:** Fair shuffle taken as the second room, 2026-11-30. Michael: "Let keep working through the list of algorithmns for this cartigage. What the next room?" The plan's order is smallest first, and Fair shuffle is first in it. How it plays is proposed, not yet seen by Michael; `docs/rooms/fair-shuffle.md` has all of it.

- Three cards, ten thousand pairs of shuffles, the obvious way and Fisher-Yates from the same dice, side by side: the obvious way's bars grow up, Fisher-Yates's down, from one row of labels.
- The bars' scale is fixed, so a fair share ends at the dotted line. Scaling them to the shuffles so far is the obvious next change, if the gap should show sooner.
- **Slow is fine, as long as it shows it is working.** Michael, 2026-11-30: "I am okay with slow, but is there some visualy indication that something is happening?" So the status line says SHUFFLING (or PAUSED, FINISHED, FIRE: GO), and a short riffle of noise plays at each redraw of the numbers.
- **Its dice add a Weyl sequence to Sorting race's xorshift.** The xorshift alone repeats within one run of 10,000 and made the counts far too even (`docs/sources.md`). Sorting race keeps the plain xorshift: it rolls a few dozen times a shelf.

## 14. A public GitHub repository, and a landing page

**Status:** Accepted, 2026-11-30. Michael: "Plubic", then "go". The repository is `retroverse-studios/hands-on-algorithms-lab`. The address is to be `hands-on-algorithms.retroverse.studio` ("we will go with <name>.retroverse.studio"), on GitHub Pages; its DNS record is for whoever keeps retroverse.studio's.

The landing page follows Hands-on AI Lab's: a painting in the manner of a 1981 box, the real screens under it, the player, the rooms as boxes on a shelf. Michael: "Perhaps copy the ai-on-the-2600 Clasic over the top artworks etc."

## 15. Higher or lower next, and how it is played

**Status:** Higher or lower taken as the third room, 2026-11-30. Michael: "go", after being told it was next, and "Can we keep adding". How it plays is proposed, not yet seen by him; `docs/rooms/higher-or-lower.md` has all of it.

- The console picks a page; the player guesses with a pointer on the pages still possible, sixteen slots, and fire. The pointer goes back to the middle after each guess, so fire alone is binary search, and a player who moves it can see what that costs.
- Five books: 100, 1,000, a million, two million, four million pages. The knob line gives halving's most guesses for each: 7, 10, 20, 21, 22.

## 16. Tower of discs next, and how it is played

**Status:** Tower of discs taken as the fourth room, 2026-11-30. Michael: "Please push to github abd keep adding rooms". How it plays is proposed, not yet seen by him; `docs/rooms/tower-of-discs.md` has all of it.

- The console solves it, by recursion kept as its own list of jobs; the player chooses the discs (1 to 15) and the speed (1, 10, 60 a second, flat out). No moving discs by hand: in Michael's words the labs are "to showcase with some light interactions".
- The line under the board gives the time at one move a second, so one disc more is seen to double it.

## 17. Lines or flicker, chosen in Settings

**Status:** Accepted, 2026-11-30. Michael's Stella, on a Dell monitor running at 30 Hz, showed only every other pair of letters: the kit drew half the picture a frame, and the screen showed every other frame. Michael: "I think the issues was the del monitor. If I use the apple laptop screen no black bards", then "Can we havea. setting page, to let the user chose line or flicker".

- A Settings entry, last on the menu. Up: lines, down: flicker. Lines at power on.
- To make room in the fixed slice for both kernels, the kit gained switches to leave out its multiply and shaded squares, which this cartridge does not use. Michael chose that over lines only or flicker only: "Add a kit switch". Kit commits c280a4f and 1e6e188.
- The table of rooms moved to the menu's slice (`ROOMTAB_SLICE`), which the rooms still to come need anyway.

**Update, 2026-12-01:** the choice moved to the map's aerial, and the Settings room is gone (decision 24). Lines are still the default.

## 18. Cloakroom next, and how it is played

**Status:** Cloakroom taken as the fifth room, 2026-11-30. Michael: "please commit and push, then continue". How it plays is proposed, not yet seen by him; `docs/rooms/cloakroom.md` has all of it.

- The console hangs coats until two names want one peg, and says whose it was. The player chooses the pegs (50, 100, 200, 365) and one run or nonstop, and guesses.
- Names are two syllables from two lists of sixteen, so 256 of them, all different; the hash is djb2, the usual simple one for words.

## 19. When to stop, and the rest without stopping

**Status:** When to stop built as the sixth room, 2026-11-30. Michael: "PLease commit, push and then build all five withough stopping". So the last five rooms are built one after another, each pushed when its tests pass, and Michael looks at them together. How When to stop plays is proposed, not yet seen by him; `docs/rooms/when-to-stop.md` has all of it.

- The console applies the rule; the player chooses the flats (12, 24, 48) and how many to look at first (0% to 75%), and holds fire to run it nonstop and watch the count of "took the best" settle near 37%.
- The flats are bars, in the order they come; the line over the first part marks the ones looked at.

## 20. Pack the bag, as the seventh room

**Status:** Built 2026-11-30, under decision 19 (Michael: "build all five withough stopping"). How it plays is proposed, not yet seen by him; `docs/rooms/pack-the-bag.md` has all of it.

- Eight things, so 256 bags to try; a bag of 10, 15 or 20 kg. Greedy packs first, slowly enough to watch, then every bag is tried.
- The first things are chosen, by a search with the model, so that greedy loses at every bag and the best bag leaves out the best buy. Fire deals new things, and a tally keeps how often greedy lost.
- Kilos and worth each get a line of numbers under the things: one line of "kilos/worth" ran together.

## 21. Squeeze the picture, as the eighth room

**Status:** Built 2026-11-30, under decision 19 (Michael: "build all five withough stopping"). How it plays is proposed, not yet seen by him; `docs/rooms/squeeze-the-picture.md` has all of it.

- The canvas is the top 48 rows of the console's own picture, 576 bytes raw. The player draws with the kit's cursor; fire held draws, and started on a lit dot it rubs out.
- RESET gives five ready-made pictures in turn, so the moment is quick to reach: blank, a house, stripes across, the same as bars down, and noise. Stripes and bars show that the direction of reading matters.
- The count starts again whenever the picture changes, and only a count that finished without a change is shown.

## 22. One queue or many, as the ninth room

**Status:** Built 2026-11-30, under decision 19 (Michael: "build all five withough stopping"). How it plays is proposed, not yet seen by him; `docs/rooms/one-queue-or-many.md` has all of it.

- The same shoppers come to both shops: the same minutes, the same time at a till. Shop B's shoppers join the shortest line, as people who can see the lines would; picking a line at random would make the one line look better still, and less fair.
- A few shoppers have big trolleys (20 to 32 minutes among mostly 2 to 9), which is what makes a line at each till lose.
- A day is 3,000 minutes, so a day ends with a verdict; over 200 days the one line won every one, at every level.

## 23. Shortest way home, as the tenth room

**Status:** Built 2026-11-30, under decision 19 (Michael: "build all five withough stopping"). How it plays is proposed, not yet seen by him; `docs/rooms/shortest-way-home.md` has all of it.

- A town of 24 places, six by four at uneven spacings, roads drawn to scale so a road's length is what the eye sees; no numbers on the map.
- Every place keeps its road left, up or both, so the town is never cut in two and some roads are missing.
- The player chooses where to go with the stick before the spread; the spread stops when that place is settled, and the way is drawn. The far corner, the start, is always last, so the help says "nearest place first" and the player can see it.
- One trip, not the travelling salesman's tour of Hands-on AI Lab: said in the spec and on the landing page, as the help page has no room.

## 24. The cartridge opens on a map of four regions

**Status:** Accepted, 2026-12-01. Michael: "Have a look at hands-on-ai, we have a title screen that is a map of regsions, where each regions groups similar theme ideas. Should we do something like that for this, some sor of map or chart with regions mountions, lakes or something each iwth differ algorith, keep track of what we seen, password given at end to record etc." Asked whether the four regions were right, whether to keep a password, and whether the map should go into the kit: "1. Yes, 2. Forgotten 3. Yes".

- **The map replaces the menu as room 0.** A walker crosses the land. Each region holds the rooms of one theme, and fire on a region lists its rooms on one screen.
- **The four regions:** the town, Sorting and finding (Sorting race, Higher or lower, Cloakroom); the market, Choosing well (Pack the bag, When to stop, One queue or many); the mountains, Getting there (Shortest way home, Tower of discs); the lake, Chance and codes (Fair shuffle, Squeeze the picture). New rooms join a region, where there are gaps.
- **Rooms visited are marked**, as a filled hut on the map and a star on the list, with a count for each region. **No password:** the marks are forgotten when the console is switched off, or when RESET is pressed on the map.
- **The station** lists every room A to Z, for a teacher; the walker starts there. **The signpost** goes to a room not yet seen. **The aerial** holds lines or flicker, and Settings is gone (decision 17).
- **The map is the kit's.** Hands-on AI Lab's map was moved into the kit with each lab's picture and regions given to it as a description in Python (`KIT_MAP`, `kit/KIT.md`, "Opening on a map"), and this cartridge is the first to use the kit's. Hands-on AI Lab keeps its own until it moves over.
- The rooms are numbered by their place in `tools/rooms.py`, from 1, as the kit's map needs; Soon, the room for entries not yet built, is gone, as every room is built.

`rooms/the-map.md`.

## 25. Four more rooms, one for each region, and then enough

**Status:** Accepted, 2026-12-01. Asked "Other rooms or do we have enough", Claude suggested three or four more, to fill the two regions that hold two rooms each, and then to stop: The desk (caching) for the town, Quick jobs first (scheduling) for the market, Cheapest roads (a minimum spanning tree) for the mountains, and the sieve or Euclid's tiles for the lake. Michael: "Commit and push, then add the last few rooms".

- **The four:** Quick jobs first in the market, The desk in the town, Cheapest roads in the mountains, and The sieve in the lake. The sieve over Euclid's tiles, chosen by Claude, as it has more to see: primes are the start of codes, so it belongs in Chance and codes. Each region then holds three or four rooms, fourteen in all.
- **Help pages past the eleventh** are kept in their room's own slice and drawn by `HelpHere` in `src/cart_fixed.inc`, as Hands-on AI Lab's later rooms keep theirs; the kit's help slice holds eleven. No change to the kit.
- The ideas left after these are in `ideas.md`; Darts for pi stays with Hands-on AI Lab (decision 10).

## 26. Euclid's tiles, then sound

**Status:** Accepted, 2026-12-01. Told that Euclid's tiles was the one idea left, sound still to add, Michael: "Let add Euclid's tile, then sound".

- **Euclid's tiles** is the fifteenth room, in the lake beside The sieve, as both are about how numbers are made: placed there by Claude, Michael to move it if he likes. The player sets a floor with the stick; fire cuts the biggest square, again, and the last square is the biggest tile that fits both lengths.
- **Then sound**, to every room and the map, designed by Claude: one sound at a time on channel 1, a click when something happens, a note for a step forward, a buzz when the obvious loses or two things clash, a chime when the room's moment has come. Its frames are counted in the kit's spare multiply byte (`pDH+1`, free with `KIT_NO_MULTIPLY`), ticked from every room's work and from a wrapper round the kit's map, so the kit is not changed. Fair shuffle keeps its riffle on channel 0. Each room's sounds are in its spec; `src/cart_sound.inc` has them all.

## 10. Darts for pi, Peg board and Random walkers: which cartridge

**Status:** Open, 2026-11-30. They are in Hands-on AI Lab's plan, unbuilt, and closer to this cartridge's subject. `ideas.md`, "Overlap with Hands-on AI Lab".

## 11. Worked on in its own session

**Status:** Accepted, 2026-11-30. Michael: "PLease document hand-on-algorithms in a sibling folder and I will work on that in a different session." Hands-on AI Lab carries on in the session that set this folder up.
