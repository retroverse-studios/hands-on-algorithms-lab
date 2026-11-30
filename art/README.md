# Art: Hands-on Algorithms Lab

The painting at the top of the landing page (`index.html`), in the manner of a 1981 video game box, as Hands-on AI Lab's is. It is deliberately grander than anything on the cartridge: the page puts the real screens straight under it.

| File | What |
|---|---|
| `assets/art/hero.jpg` | **The one on the page.** Tall glowing crystal pillars on an orange plain under a starry sky, the tallest in the middle. Prompt B, seed 11 |

## How it was made

With a generative image model run on the author's own machine: limn, with the SDXL model `juggernautXL_v9`, at 1344 by 768, as Hands-on AI Lab's paintings were made (its `art/README.md`). The model cannot spell, so the prompts ask for no lettering and all type is set by the page. The PNG master is not kept; the seed below makes it again. Made 2026-11-30.

    limn -m juggernautXL_v9 -s 1344x768 --seed 11 \
      --negative "text, letters, numbers, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime, robot, android, person, man, woman, face, window, plants, television, keyboard" \
      -o b-11.png \
      "1981 vintage video game box art, epic airbrushed science fiction painting: a colossal row of glowing crystal pillars standing side by side on a dark plain, arranged in order from tiny to towering, each pillar taller than the one before like a giant staircase, glowing orange and green light, a vast black starry sky, a whirlwind of hundreds of blank white playing cards swirling up into the sky like a flock of birds, immense scale, heroic low angle, deep shadows, rich saturated gouache and airbrush, 1980s pulp science fiction paperback cover illustration"

The prompt asked for pillars in order of height and a storm of playing cards, for Sorting race and Fair shuffle. The model painted neither: it made the pillars grand and symmetric, which was kept anyway. Seeds 23 and 333 of the same prompt put small human figures in despite the negative prompt, and were not used. A second prompt (a tornado of cards beside a staircase of monoliths, a console in the foreground; seeds 11, 23, 333) and a first try (seed 47, which painted mostly the console and a television) were not used either.

The painting is under CC BY-NC-SA 4.0 with the documents: `LICENSE-DOCS`.
