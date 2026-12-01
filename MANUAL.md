# Hands-on Algorithms Lab: the manual

Ten everyday problems and the algorithms that solve them, each one a room you can play with in about ninety seconds, on an Atari 2600. Every number on the screen is worked out by the console itself, while you watch.

## Where it came from

It began with a question while Hands-on AI Lab was being built: where do sorting algorithms belong? Not in the AI lab, and not in its sibling, Hands-on Security Lab. The answer was a third cartridge, and a better pitch than a course in computer science: algorithms for everyday life. Putting a shelf in order. Finding a word in a dictionary. Packing a bag. Choosing a queue. Each room is one of those problems, the trick people found for it, and a moment where the obvious answer turns out wrong.

Hands-on means what it means in a museum: push the stick and see what happens. Take the idea away and use it on a real problem.

There is no processor in the cartridge. The console's own 6507, running at 1.19 MHz with 128 bytes of memory of its own, does every sum: every comparison of every sort, every shuffle, every roll of the dice. The cartridge is 128K, in the format called 3E, which homebrew programmers built from Tigervision's bank switching of 1982. Most cartridges sold in the console's lifetime were 2K or 4K.

## Getting started

**What you need.** Any one of:

- An Atari 2600 or 7800 with a flash cartridge that runs the 3E format, such as an UnoCart, a PlusCart or a Harmony. Copy `hands-on-algorithms-lab.bin` to it and choose it.
- Stella, the emulator, with the cartridge type set to 3E.
- A web browser: [hands-on-algorithms.retroverse.studio](https://hands-on-algorithms.retroverse.studio/).

A joystick in the left port is all it needs.

**The map.** The cartridge opens on a map of four regions. You are the walker, starting at the station.

| | On the map | On a region's list |
|---|---|---|
| Joystick | Walk | Up, down: choose a room. Left: back to the map |
| Fire | Open the region's list of rooms | Go into the room chosen |
| Select | | Back to the map |
| Reset | Start again: the walker at the station, nothing seen | |

The bottom two lines say where you are and what fire does there. Three places are not regions:

- **The station** lists every room, A to Z. Teachers: this is the quick way to send a class to one room.
- **The signpost** takes you to a room you have not been into yet.
- **The aerial** changes how the picture is drawn: lines, steady but with a fine dark line between rows, or flicker, solid but shimmering. Lines is where it starts. Choose whichever looks better on your screen or projector.

Each room you visit fills in its hut on the map and gets a star on its region's list, so you can see what you have explored. All of it is forgotten when the console is switched off.

**In every room.** Each room opens on a help page saying what it is and how to drive it. Fire starts it. Select always comes back to the map, with the walker where you left it. Reset starts the room's experiment again, or deals a new one. Each room's help page has its own controls; most use up and down for the size of the problem and fire to run and pause.

## The regions

The regions group the rooms by the kind of problem they solve, and are a good order for a demonstration.

| Region | What its rooms have in common | Rooms |
|---|---|---|
| **The town** | Sorting and finding: putting things in order so they can be found again | Sorting race, Higher or lower, Cloakroom |
| **The market** | Choosing well: deciding with too little time or too little room | Pack the bag, When to stop, One queue or many |
| **The mountains** | Getting there: a long job done as small steps | Shortest way home, Tower of discs |
| **The lake** | Chance and codes: randomness done right, and squeezing a picture | Fair shuffle, Squeeze the picture |

## A walk through the history

The rooms were chosen as everyday problems, not as a history, but every one of their ideas is older than the console they run on here, and half are older than the computer. Taken in order of when each first appeared, they run from an astronomer choosing a wife to a bug found in 2006.

| Year | Who | The idea | Room |
|---|---|---|---|
| 1613 | Johannes Kepler | Choosing among eleven candidates one at a time: the problem behind optimal stopping | When to stop |
| 1883 | Édouard Lucas | The Tower of Hanoi, sold as a toy with a legend of 64 golden discs | Tower of discs |
| 1897 | G. B. Mathews | Splitting numbers to fit a limit: the first study of what became the knapsack problem | Pack the bag |
| 1909 | Agner Krarup Erlang | Telephone calls arrive at random, and the arithmetic of waiting | One queue or many |
| 1938 | Ronald Fisher and Frank Yates | A fair shuffle, done with pencil, paper and a table of random numbers | Fair shuffle |
| 1946 | John Mauchly | Binary search, first mentioned, in lectures on the first electronic computers | Higher or lower |
| 1953 | Hans Peter Luhn | Hashing: work out where a thing goes from the thing itself | Cloakroom |
| 1956 | Edward Friend | Sorting by exchange, later called bubble sort | Sorting race |
| 1956 | Edsger Dijkstra | The shortest way, nearest place first, thought of in twenty minutes in a café | Shortest way home |
| 1957 | George Dantzig | The greedy rule for a bag: best value for its weight first | Pack the bag |
| 1959 | Tony Hoare | Quicksort, thought of in Moscow and written in London | Sorting race |
| 1960 | Martin Gardner | The "game of googol" in *Scientific American*, and its answer: look at 37%, then leap | When to stop |
| 1964 | Richard Durstenfeld | Fisher and Yates's shuffle, made a computer program | Fair shuffle |
| 1966 | Solomon Golomb | Run-length encodings | Squeeze the picture |
| 1977 | | **The Atari 2600 goes on sale** | |
| 1980 | CCITT | The fax machine's standard: every page sent as run lengths | Squeeze the picture |
| 1992 | | **Atari stops making the 2600** | |
| 1999 | Reliable Software Technologies | An online poker site's shuffle found to be predictable | Fair shuffle |
| 2006 | Joshua Bloch | A bug in binary search, in Java's own library for nine years | Higher or lower |

**As a course.** The regions are one order for a set of lessons; the table is another. Kepler and Lucas need nothing but paper. Erlang, Fisher and Yates are what statisticians did before computers. Mauchly, Luhn, Friend, Dijkstra and Hoare are the first programmers finding out what a computer is good at, and the last three rows are what happens when those ideas meet the real world.

## The rooms

Each room below has the one thing it shows, something to try first, and where its idea came from. Its help page on the screen has its controls.

### The town: sorting and finding

**Sorting race.** Bubble, insertion and quick sort race on the same shelf of fifteen bars, one comparison each a tick. *Try:* race a shuffled shelf, and quicksort wins nine times in ten. Then push up or down to NEARLY SORTED and race again. Insertion sort is done in about 16 comparisons; quicksort, the champion, comes last at about 90, still checking a shelf that already looks sorted.

*Its story.* Edward Friend described bubble sort in 1956 as "sorting by exchange"; the name came later, in print by 1962. Donald Knuth's verdict: it "seems to have nothing to recommend it, except a catchy name". Tony Hoare thought of quicksort in 1959 as a student in Moscow, working on translating Russian by machine: the words of a sentence had to be put in order before they could be looked up in a dictionary on tape. He thought of bubble sort first and turned it down. Back in London at Elliott Brothers, he told his boss he knew a faster sort than the one he had just been asked to write, and was bet sixpence he did not. He won the sixpence.

**Higher or lower.** The console picks a page of a book; guess, and it says higher or lower. *Try:* press fire and nothing else: every guess lands in the middle of what is left, and any page of a million takes 20 guesses at most. Push up for two million pages, and the most it can need is 21. Then move the pointer and guess somewhere else, and count what it costs.

*Its story.* Binary search is the way a dictionary is used, and it was first mentioned for computers by John Mauchly in 1946, in the Moore School lectures where the builders of the first electronic computers taught the next ones. Writing it correctly took much longer: a version right for every length of list was not published until about 1960. In *Programming Pearls* Jon Bentley reported that when he set professional programmers to write one, only about one in ten got it right. In 2006 Joshua Bloch found that Bentley's own version, and the one in Java's library, broke on lists of over a billion: adding the two ends together to find the middle overflowed. It had been there nine years.

**Cloakroom.** Each coat's peg is worked out from its owner's name, so it is found again at once without searching. *Try:* before pressing fire, guess: with 365 pegs, how many coats before two names want the same peg? Most people say a hundred or more. The console's runs average about 24. Push down to 50 pegs: about 10.

*Its story.* Working out a thing's place from the thing itself is hashing. Hans Peter Luhn suggested it in an IBM memo in January 1953, and Gene Amdahl, Elaine Boehme, Nathaniel Rochester and Arthur Samuel had the same idea at IBM at about the same time. The name was slow to follow: Knuth notes that nobody was "rash enough to use such an undignified word in print until 1967". The clash is the birthday problem: in a room of 23 people, two more likely than not share a birthday. It is credited to the mathematician Harold Davenport, and was in print by 1939. Every hash table has to plan for the clash, because it comes so soon.

### The market: choosing well

**Pack the bag.** Eight things and a bag that holds only so many kilos. The greedy rule takes the best value for its weight first; then the console tries all 256 bags. *Try:* with the first things (Reset brings them back), greedy's bag is worth less than the best, and the best bag leaves the best buy at home. Press fire for new things: greedy loses about a quarter of the time.

*Its story.* G. B. Mathews studied the problem in 1897, as a question about splitting numbers, and George Dantzig gave the greedy rule in 1957. It looks too simple to be hard, and it is hard: with many things and exact weights, no one knows a way to find the best bag that is always quick. In 1978 Ralph Merkle and Martin Hellman built a code on it, trusting that hardness. Adi Shamir broke it in 1982: their bags had a hidden shape that made them easy after all.

**When to stop.** Flats come one at a time, and there is no going back to one you turned down. Look at the first 37% and take none, then take the next one better than all of them. *Try:* hold fire and let it run hundreds of times. The count of how often it got the very best settles near 37%. Push up to 48 flats: still about 37%.

*Its story.* In 1611 the astronomer Johannes Kepler's first wife died, and over two years he considered eleven candidates for the second. He was drawn to the fifth, but friends talked him into proposing to the fourth, who turned him down. He married the fifth, Susanna Reuttinger, in October 1613, and described it all in a letter. The puzzle reached the public in Martin Gardner's column in *Scientific American* in February 1960, as the "game of googol". The answer, look at about 37% (one in e) and then leap, holds however long the list.

**One queue or many.** The same shoppers come to two shops of four tills: one with a single line, one with a line at each till. *Try:* press fire and let a day run. The single line waits less, every day, though the shoppers in the other shop chose the shortest line. Then push up from 80% busy to 95%: everyone waits about three times as long. A little busier, a lot more waiting.

*Its story.* Agner Krarup Erlang worked for the Copenhagen Telephone Company, and in 1909 showed that calls arrive at random in a pattern that can be counted on: the start of queueing theory. The unit of telephone traffic is named after him. David Kendall gave queues their shorthand in 1953, and John Little proved in 1961 that the number waiting is the arrival rate times the wait. The single snaking line is now in banks, post offices and airports, for the reason the room shows.

### The mountains: getting there

**Shortest way home.** The quickest way across a town of roads: spread out from home, settling the nearest place first. The first time a place is settled, the way to it is the shortest. *Try:* choose the far corner and press fire. The spread settles all 24 places before it gets there. Press Reset for a new town, choose a place near home, and it is done after a handful.

*Its story.* In 1956 Edsger Dijkstra needed a problem to show off a new computer in Amsterdam, the ARMAC, that people who were not mathematicians would understand: the shortest way between two Dutch cities. He worked it out sitting on a café terrace with his fiancée, Ria, after shopping: "a twenty-minute invention", without pencil and paper. He published it three years later, in three pages. Every route planner since starts from it.

**Tower of discs.** Move the tower to the right peg a disc at a time, never a big disc on a small one. The console solves it by recursion: to move a tower, move the tower above the bottom disc out of the way, move the bottom disc, then move that tower back on top. *Try:* set ten discs at full speed: about 10 seconds. Push up to eleven: 20. The line under the board says how long at a move a second; twenty discs would take twelve days.

*Its story.* The French mathematician Édouard Lucas sold it as a toy in 1883, under the name of "Professor N. Claus, of Siam": an anagram of Lucas d'Amiens. The box told a legend of priests in a temple at Benares moving a tower of 64 golden discs, and when they finished, the world would end. At a move a second that takes 2 to the 64th power less one moves: about 585 billion years.

### The lake: chance and codes

**Fair shuffle.** Three cards shuffled ten thousand times, two ways. The obvious way swaps each card with any card: 27 equally likely runs for 6 orders, and 27 will not share out into 6. Fisher and Yates swap each card with one at or before it: 6 runs for 6 orders. *Try:* press fire and wait for the bars. The obvious way's are uneven, three orders a quarter more common than the others, every time. Fisher and Yates's sit level on the line.

*Its story.* Ronald Fisher and Frank Yates gave their shuffle in 1938, in a book of tables for scientists, to be done with pencil and a table of random numbers. Richard Durstenfeld made it a computer program in 1964, and Knuth's books spread it. The obvious way kept being used anyway. In 1999 programmers at Reliable Software Technologies found that an online poker site shuffled with it, and made the shuffle's random numbers from the time of day: from the two cards in their hand and the first three on the table, they could work out every other player's hand as the game was played.

**Squeeze the picture.** Making a file smaller, on the console's own picture: keep it as runs of dark and light, 12 dark, 3 light, 7 dark, instead of dot by dot. *Try:* the house squeezes to 22% of the raw 576 bytes. Draw with the stick and fire and watch the size move. Press Reset until you reach the noise: about 400%, four times bigger than the picture it squeezes.

*Its story.* Solomon Golomb wrote on run-length encodings in 1966, and in 1967 A. H. Robinson and Colin Cherry in London used runs to squeeze television pictures. The fax machine's standard of 1980 sends every page as run lengths, which is why a page of text faxes quickly and a photograph slowly. Apple's MacPaint, in 1984, saved its pictures the same way. Every squeezer has the room's catch: nothing can make every file smaller, and the ones it cannot shrink, it grows.

## For teachers

- **Ninety seconds a room** is the aim: the help page, one push, and the room's *Try* above. Ask the class to guess first: how many coats before two want one peg, who wins on a nearly sorted shelf, which shop waits less. The guesses are the lesson.
- **The station** is the fastest way to a room by name. The signpost is a good way to end a lesson.
- **Stars and huts** last until the console is switched off, or Reset on the map clears them for the next class.
- **Projectors:** if the picture shimmers or looks striped, walk to the aerial and switch.
- **Every number is the console's.** Nothing on the screen is a stored answer. Each room was checked against a Python model of the same idea, exactly, and the models are in the repository's `sims/` folder for students who want to look inside. Run one with `python3 sims/sr_model.py` and it prints the numbers this manual quotes.
- **Away from the screen.** Several rooms work with things in the classroom: a pack of cards for Sorting race and Fair shuffle, a dictionary for Higher or lower, coins of different sizes for Tower of discs, a birthday count of the class for Cloakroom.

## Credits

Made by Michael Borck at RetroVerse Studios, with the lab kit shared with Hands-on AI Lab and Hands-on Security Lab. The code, the tools that check it, the documents and the painting were made with generative AI under his direction. `docs/sources.md` lists where every number and every date in this manual came from. The 96 by 80 picture comes from [B3/S23](https://retroverse-studios.github.io/b3s23/). The browser player is Stellerator, from 6502.ts, by Christian Speckner.

Atari is a trademark of its owner, which has no connection with this project.
