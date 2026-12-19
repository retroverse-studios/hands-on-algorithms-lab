# How AI was used to make Hands-on Algorithms Lab

Some people in the Atari 2600 scene would rather not play or support cartridges made with AI. This page is here so they can decide with the facts in front of them.

## What generative AI models did

- Wrote the code: the 6507 assembly for the map and the fifteen rooms in [`src/`](src/), their sounds, and the generators in [`tools/`](tools/) that write each room's text and tables into the ROM.
- Wrote the tools that check it: a Python model of each room in [`sims/`](sims/) and the tests in [`tests/`](tests/).
- Wrote the documents: the README, the manual ([`MANUAL.md`](MANUAL.md)), the plan, room specifications, decisions and sources in [`docs/`](docs/), and the landing page.
- Made the painting on the landing page, with a generative image model run on my own machine. [`art/README.md`](art/README.md) has the prompt and seed.
- Looked at screenshots of the rooms from an emulator, in addition to my own play. Where the README says a room "has been seen" in an emulator, that is a model looking at a screenshot.

The lab kit in [`kit/`](kit/) is a copy of [atari-lab-kit](https://github.com/retroverse-studios/atari-lab-kit), which I also made with generative AI models.

## What I did

I set the direction and decide what goes in. The idea is mine, and [`docs/00-original-concept.md`](docs/00-original-concept.md) has it in my words. [`docs/decisions.md`](docs/decisions.md) records what I settled.

I check the work by playing it. I do not review the code line by line; the automated checks below do that job. I am a long-time watcher of the 2600 scene, not a 2600 expert.

## The song

*The Next One Better*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the manual, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

- The tools the cartridge is built and run with: the [dasm](https://dasm-assembler.github.io/) assembler, and the browser player, [Stellerator](https://github.com/6502ts/6502.ts) by Christian Speckner (`play/LICENSE-stellerator.md`).
- The algorithms. The manual's "A walk through the history" names the people behind each room's idea, from Euclid and Eratosthenes to Joshua Bloch in 2006, among them Édouard Lucas, Agner Krarup Erlang, Ronald Fisher and Frank Yates, Edsger Dijkstra, Joseph Kruskal, Tony Hoare and László Bélády.

## How the work is checked

- I have played Hands-on Algorithms Lab in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, at each stage as it was built. I also have an UnoCart and a Wi-Fi cartridge, and will test on those next.
- `make test` runs each room's Python model, then drives the cartridge with the joystick in the kit's cycle-exact model of the 6507 and compares the two exactly: the room's state after each frame and every dot of its picture.
- The same tests cover the map and every help page, and `tests/test_sound.py` reads the sound registers after every frame. That checks what is sent to the sound chip.
- `kit/tools/check_page.py` checks in headless Chrome that the browser player runs the ROM.
- The models that wrote the code also wrote these checks.
- [`docs/sources.md`](docs/sources.md) says where each number and date came from. Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/hands-on-algorithms-lab/issues) or send a pull request.

## The project history

Most commits carry a co-author line that names the model which helped: 16 of the 18 so far. The two that do not only add and remove the `CNAME` file. Treat the whole of Hands-on Algorithms Lab as made with AI help.
